"""Model access, usage accounting, and an offline fallback.

The agent calls a model only for judgement the data cannot settle on its own:
reading a creative, designing a test, and writing the client-facing rationale.
Every arithmetic claim it repeats has already been computed deterministically.

Usage is metered per call so ``evaluation/usage_report.md`` reflects the real
run rather than an estimate.
"""

from __future__ import annotations

import base64
import hashlib
import json
import mimetypes
import os
import random
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

DEFAULT_MODEL = "claude-opus-5"
DEFAULT_API_VERSION = "2023-06-01"
DEFAULT_BASE_URL = "https://api.anthropic.com"

# USD per million tokens. Override with CAMPAIGNPILOT_PRICE_IN / _OUT when a
# deployment prices differently.
PRICING_USD_PER_MTOK: Dict[str, Dict[str, float]] = {
    "claude-opus-5": {"input": 5.0, "output": 25.0, "cache_write": 6.25, "cache_read": 0.5},
    "claude-sonnet-5-5": {"input": 3.0, "output": 15.0, "cache_write": 3.75, "cache_read": 0.3},
    "claude-haiku-5-5": {"input": 1.0, "output": 5.0, "cache_write": 1.25, "cache_read": 0.1},
}


def _price_for(model: str) -> Dict[str, float]:
    for prefix, table in PRICING_USD_PER_MTOK.items():
        if model.startswith(prefix):
            return table
    return {"input": 0.0, "output": 0.0, "cache_write": 0.0, "cache_read": 0.0}


@dataclass
class CallRecord:
    model: str
    provider: str
    purpose: str
    input_tokens: int = 0
    output_tokens: int = 0
    cache_creation_tokens: int = 0
    cache_read_tokens: int = 0
    attempts: int = 1
    billed: bool = True
    from_cache: bool = False
    error: Optional[str] = None

    @property
    def cost_usd(self) -> float:
        if not self.billed:
            return 0.0
        price = _price_for(self.model)
        return (
            self.input_tokens * price["input"]
            + self.output_tokens * price["output"]
            + self.cache_creation_tokens * price["cache_write"]
            + self.cache_read_tokens * price["cache_read"]
        ) / 1_000_000.0


@dataclass
class UsageLedger:
    """Attempted and billed calls, tokens, cache hits, and attributable cost."""

    records: List[CallRecord] = field(default_factory=list)
    attempted_calls: int = 0
    cache_hits: int = 0

    def record(self, call: CallRecord) -> None:
        self.records.append(call)

    @property
    def billed_calls(self) -> int:
        return sum(1 for r in self.records if r.billed)

    @property
    def input_tokens(self) -> int:
        return sum(r.input_tokens for r in self.records)

    @property
    def output_tokens(self) -> int:
        return sum(r.output_tokens for r in self.records)

    @property
    def cache_creation_tokens(self) -> int:
        return sum(r.cache_creation_tokens for r in self.records)

    @property
    def cache_read_tokens(self) -> int:
        return sum(r.cache_read_tokens for r in self.records)

    @property
    def total_tokens(self) -> int:
        return (
            self.input_tokens
            + self.output_tokens
            + self.cache_creation_tokens
            + self.cache_read_tokens
        )

    @property
    def cost_usd(self) -> float:
        return sum(r.cost_usd for r in self.records)

    def by_model(self) -> Dict[str, Dict[str, float]]:
        grouped: Dict[str, Dict[str, float]] = {}
        for record in self.records:
            bucket = grouped.setdefault(
                record.model,
                {
                    "provider": record.provider,
                    "calls": 0,
                    "input_tokens": 0,
                    "output_tokens": 0,
                    "cache_creation_tokens": 0,
                    "cache_read_tokens": 0,
                    "cost_usd": 0.0,
                },
            )
            bucket["calls"] += 1
            bucket["input_tokens"] += record.input_tokens
            bucket["output_tokens"] += record.output_tokens
            bucket["cache_creation_tokens"] += record.cache_creation_tokens
            bucket["cache_read_tokens"] += record.cache_read_tokens
            bucket["cost_usd"] += record.cost_usd
        return grouped

    def to_dict(self, requests_in_run: int) -> dict:
        denominator = max(1, requests_in_run)
        return {
            "requests_in_run": requests_in_run,
            "attempted_calls": self.attempted_calls,
            "billed_calls": self.billed_calls,
            "cache_hits": self.cache_hits,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "cache_creation_tokens": self.cache_creation_tokens,
            "cache_read_tokens": self.cache_read_tokens,
            "total_tokens": self.total_tokens,
            "total_cost_usd": round(self.cost_usd, 6),
            "avg_tokens_per_request": round(self.total_tokens / denominator, 2),
            "avg_cost_per_request_usd": round(self.cost_usd / denominator, 6),
            "by_model": {
                model: {**stats, "cost_usd": round(stats["cost_usd"], 6)}
                for model, stats in self.by_model().items()
            },
        }


class ResponseCache:
    """Content-addressed disk cache, so a rerun costs nothing for unchanged work."""

    def __init__(self, directory: Optional[Path]):
        self.directory = Path(directory) if directory else None
        if self.directory:
            self.directory.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def key(payload: dict) -> str:
        blob = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
        return hashlib.sha256(blob).hexdigest()[:32]

    def get(self, key: str) -> Optional[dict]:
        if not self.directory:
            return None
        path = self.directory / f"{key}.json"
        if not path.is_file():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None

    def put(self, key: str, value: dict) -> None:
        if not self.directory:
            return
        path = self.directory / f"{key}.json"
        try:
            path.write_text(
                json.dumps(value, ensure_ascii=False), encoding="utf-8"
            )
        except OSError:
            pass


class OfflineModel:
    """Stand-in used when no API key is configured.

    It makes no network call and books nothing, so a run against it reports zero
    model calls honestly instead of inventing usage. The agent falls back to its
    deterministic narrative in this mode.
    """

    provider = "none (deterministic fallback)"
    model = "none"
    available = False

    def __init__(self, ledger: UsageLedger):
        self.ledger = ledger

    def complete_json(self, **_kwargs) -> Tuple[Optional[dict], CallRecord]:
        record = CallRecord(
            model="none",
            provider=self.provider,
            purpose=_kwargs.get("purpose", "unspecified"),
            billed=False,
        )
        return None, record


class AnthropicModel:
    """Anthropic Messages API over httpx, with caching, retries and vision."""

    provider = "Anthropic"
    available = True

    def __init__(
        self,
        ledger: UsageLedger,
        model: str = DEFAULT_MODEL,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        cache: Optional[ResponseCache] = None,
        max_retries: int = 4,
        timeout_s: float = 120.0,
        max_output_tokens: int = 2000,
    ):
        import httpx  # imported lazily so the offline path needs no dependency

        self.ledger = ledger
        self.model = model
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")
        self.base_url = (
            base_url or os.environ.get("ANTHROPIC_BASE_URL") or DEFAULT_BASE_URL
        ).rstrip("/")
        self.cache = cache
        self.max_retries = max_retries
        self.max_output_tokens = max_output_tokens
        self._client = httpx.Client(timeout=timeout_s)

    def close(self) -> None:
        self._client.close()

    @staticmethod
    def image_block(path: str) -> Optional[dict]:
        file_path = Path(path)
        if not file_path.is_file():
            return None
        media_type = mimetypes.guess_type(str(file_path))[0] or "image/jpeg"
        if not media_type.startswith("image/"):
            return None
        data = base64.standard_b64encode(file_path.read_bytes()).decode("ascii")
        return {
            "type": "image",
            "source": {"type": "base64", "media_type": media_type, "data": data},
        }

    def complete_json(
        self,
        system: str,
        user_text: str,
        purpose: str,
        images: Optional[List[str]] = None,
        prefill: str = "{",
        temperature: float = 0.0,
        cache_system: bool = True,
    ) -> Tuple[Optional[dict], CallRecord]:
        content: List[dict] = []
        for image_path in images or []:
            block = self.image_block(image_path)
            if block:
                content.append(block)
        content.append({"type": "text", "text": user_text})

        system_blocks = [{"type": "text", "text": system}]
        if cache_system:
            system_blocks[0]["cache_control"] = {"type": "ephemeral"}

        body = {
            "model": self.model,
            "max_tokens": self.max_output_tokens,
            "temperature": temperature,
            "system": system_blocks,
            "messages": [
                {"role": "user", "content": content},
                {"role": "assistant", "content": [{"type": "text", "text": prefill}]},
            ],
        }

        cache_key = ResponseCache.key({"body": body, "purpose": purpose}) if self.cache else ""
        if self.cache:
            hit = self.cache.get(cache_key)
            if hit is not None:
                self.ledger.cache_hits += 1
                record = CallRecord(
                    model=self.model,
                    provider=self.provider,
                    purpose=purpose,
                    billed=False,
                    from_cache=True,
                )
                self.ledger.record(record)
                return hit.get("parsed"), record

        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": DEFAULT_API_VERSION,
            "content-type": "application/json",
        }

        last_error: Optional[str] = None
        for attempt in range(1, self.max_retries + 1):
            self.ledger.attempted_calls += 1
            try:
                response = self._client.post(
                    f"{self.base_url}/v1/messages", headers=headers, json=body
                )
            except Exception as exc:  # network failure: retry, nothing billed
                last_error = f"{type(exc).__name__}: {exc}"
                _backoff(attempt)
                continue

            if response.status_code in (429, 500, 502, 503, 529):
                last_error = f"HTTP {response.status_code}"
                _backoff(attempt)
                continue
            if response.status_code >= 400:
                last_error = f"HTTP {response.status_code}: {response.text[:300]}"
                break

            payload = response.json()
            usage = payload.get("usage", {})
            record = CallRecord(
                model=payload.get("model", self.model),
                provider=self.provider,
                purpose=purpose,
                input_tokens=usage.get("input_tokens", 0),
                output_tokens=usage.get("output_tokens", 0),
                cache_creation_tokens=usage.get("cache_creation_input_tokens", 0) or 0,
                cache_read_tokens=usage.get("cache_read_input_tokens", 0) or 0,
                attempts=attempt,
            )
            text = "".join(
                block.get("text", "")
                for block in payload.get("content", [])
                if block.get("type") == "text"
            )
            parsed = _parse_json(prefill + text)
            if parsed is None:
                record.error = "unparseable JSON"
            self.ledger.record(record)
            if self.cache and parsed is not None:
                self.cache.put(cache_key, {"parsed": parsed})
            return parsed, record

        record = CallRecord(
            model=self.model,
            provider=self.provider,
            purpose=purpose,
            billed=False,
            attempts=self.max_retries,
            error=last_error,
        )
        self.ledger.record(record)
        return None, record


def _backoff(attempt: int) -> None:
    time.sleep(min(20.0, (2 ** (attempt - 1)) + random.random()))


def _parse_json(text: str) -> Optional[dict]:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[-1]
        text = text.rsplit("```", 1)[0]
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        try:
            return json.loads(text[start : end + 1])
        except json.JSONDecodeError:
            return None
    return None


def build_model(ledger: UsageLedger, args) -> object:
    """Pick the model backend from configuration, never from guesswork."""
    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if getattr(args, "offline", False) or not api_key:
        return OfflineModel(ledger)
    cache_dir = Path(args.cache_dir) if getattr(args, "cache_dir", None) else None
    return AnthropicModel(
        ledger=ledger,
        model=getattr(args, "model", DEFAULT_MODEL),
        api_key=api_key,
        cache=ResponseCache(cache_dir) if cache_dir else None,
        max_output_tokens=getattr(args, "max_output_tokens", 2000),
    )
