"""Local review server for a CampaignPilot run.

A development aid, not part of the submission: it lives outside ``code/`` so
``code.zip`` never ships it. Read-only, stdlib only, bound to the loopback
interface. It renders what the last run actually produced - output.csv, the
evaluator verdicts, the usage report and the per-case traces - so the decisions
can be inspected case by case.

    python tools/review_server.py [--port 8787]
"""

from __future__ import annotations

import argparse
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))

from review import views
from review.data import EVALUATION, TRACES, USAGE, Run
from review.theme import esc, shell

RUN = Run()


def _int(value: str, default: int = 1) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


class Handler(BaseHTTPRequestHandler):
    server_version = "CampaignPilotReview/2.0"

    def log_message(self, fmt, *args):  # quieter console
        sys.stderr.write("  %s\n" % (fmt % args))

    def do_GET(self):  # noqa: N802
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        route = parsed.path.rstrip("/") or "/"

        def first(name: str, default: str = "") -> str:
            return unquote(query.get(name, [default])[0])

        try:
            if route == "/":
                payload = views.overview(RUN)
            elif route == "/cases":
                payload = views.cases(
                    RUN,
                    first("q"),
                    first("sort", "case"),
                    first("order", "asc"),
                    _int(first("page", "1")),
                )
            elif route == "/case":
                payload = views.case_detail(RUN, first("id"))
            elif route == "/evaluation":
                payload = views.report(
                    EVALUATION,
                    "Evaluation",
                    "Independent evaluation",
                    "One verdict per scored case, recomputed from the supplied tables",
                    "evaluation",
                )
            elif route == "/usage":
                payload = views.report(
                    USAGE,
                    "Usage and cost",
                    "Token usage and cost",
                    "Measured for the single run that produced the submitted output",
                    "usage",
                )
            elif route == "/healthz":
                self._send(b"ok", "text/plain; charset=utf-8")
                return
            else:
                self._send(
                    shell(
                        "Not found",
                        "Page not found",
                        esc(route),
                        views.empty_state(
                            "No such page", "Use the navigation on the left."
                        ),
                        "",
                    ),
                    status=404,
                )
                return
        except Exception as exc:  # show the fault rather than a blank page
            payload = shell(
                "Error",
                "Something went wrong",
                type(exc).__name__,
                f'<div class="card panel"><pre class="json">{esc(exc)}</pre></div>',
                "",
            )
            self._send(payload, status=500)
            return
        self._send(payload)

    def _send(self, payload: bytes, content_type: str = "text/html; charset=utf-8",
              status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(payload)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8787)
    parser.add_argument("--host", default="127.0.0.1", help="loopback only by default")
    args = parser.parse_args()

    for problem in RUN.problems[:5]:
        print(f"  note: {problem}")
    traces = len(list(TRACES.glob("*.json"))) if TRACES.exists() else 0
    print(f"CampaignPilot review: {len(RUN.records)} records, {traces} traces")
    print(f"serving on http://{args.host}:{args.port}  (Ctrl+C to stop)")
    ThreadingHTTPServer((args.host, args.port), Handler).serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
