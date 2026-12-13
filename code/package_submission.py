#!/usr/bin/env python3
"""Stage and build the three December submission artifacts.

    python code/package_submission.py

Builds, at the repository root:

  code.zip              the runnable solution, prompts, tests, README,
                        evaluation/evaluation.md, evaluation/usage_report.md
                        and the scored agent traces
  chat_transcript.zip   log.txt and agent-trace.zip at the archive root

`output.csv` is produced by `python code/main.py` and is never touched here.

Staging excludes the supplied dataset, caches, virtual environments, editor
files, `.git/`, and any earlier submission archive. Nothing is overwritten
without being moved aside first.
"""

from __future__ import annotations

import argparse
import shutil
import sys
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
STAGE = REPO_ROOT / "submission-stage"
CODE_ZIP = REPO_ROOT / "code.zip"
TRACE_DIR = REPO_ROOT / "agent-trace"
TRACE_ZIP = REPO_ROOT / "agent-trace.zip"
TRANSCRIPT_ZIP = REPO_ROOT / "chat_transcript.zip"

EXCLUDE_DIRS = {
    "__pycache__",
    ".git",
    ".pytest_cache",
    ".mypy_cache",
    ".venv",
    "venv",
    "node_modules",
    ".cache",
}
EXCLUDE_SUFFIXES = {".pyc", ".pyo", ".zip"}
EXCLUDE_NAMES = {".DS_Store", "Thumbs.db", ".env"}


def _keep(path: Path) -> bool:
    if any(part in EXCLUDE_DIRS for part in path.parts):
        return False
    if path.name in EXCLUDE_NAMES or path.name.startswith(".env"):
        return False
    if path.suffix in EXCLUDE_SUFFIXES:
        return False
    return True


def _move_aside(path: Path) -> None:
    if path.exists():
        backup = path.with_name(path.name + ".previous")
        if backup.exists():
            if backup.is_dir():
                shutil.rmtree(backup)
            else:
                backup.unlink()
        path.rename(backup)
        print(f"  moved aside: {path.name} -> {backup.name}")


def stage_code() -> list[Path]:
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)

    source = REPO_ROOT / "code"
    staged: list[Path] = []
    for item in sorted(source.rglob("*")):
        if not item.is_file() or not _keep(item.relative_to(source)):
            continue
        target = STAGE / item.relative_to(source)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(item, target)
        staged.append(target.relative_to(STAGE))
    return staged


def build_zip(archive: Path, root: Path, members: list[Path]) -> None:
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        for member in members:
            bundle.write(root / member, member.as_posix())


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--skip-transcript",
        action="store_true",
        help="build code.zip only",
    )
    args = parser.parse_args(argv)

    problems: list[str] = []

    print("Staging code.zip")
    staged = stage_code()

    required = [
        Path("README.md"),
        Path("main.py"),
        Path("requirements.txt"),
        Path("evaluation/evaluation.md"),
        Path("evaluation/usage_report.md"),
    ]
    for item in required:
        if item not in staged:
            problems.append(f"code.zip is missing {item.as_posix()}")
    traces = [p for p in staged if p.parts[:1] == ("evaluation",) and p.parts[1:2] == ("traces",)]
    if not traces:
        problems.append("code.zip carries no scored agent traces")

    leaked = [
        p
        for p in staged
        if p.suffix in {".sqlite", ".csv"} and p.parts[:1] != ("tests",)
    ]
    if leaked:
        problems.append(f"dataset-like files leaked into the stage: {leaked[:5]}")

    if problems:
        print("\nFAIL")
        for problem in problems:
            print(f"  - {problem}")
        print("\nRun `python code/main.py` first, then package again.")
        return 1

    _move_aside(CODE_ZIP)
    build_zip(CODE_ZIP, STAGE, staged)
    print(f"  wrote {CODE_ZIP.name} with {len(staged)} files "
          f"({CODE_ZIP.stat().st_size / 1024:.0f} KiB), {len(traces)} traces")

    if args.skip_transcript:
        return _report_output_csv()

    print("\nStaging chat_transcript.zip")
    log = REPO_ROOT / "log.txt"
    if not log.is_file():
        print("  FAIL: log.txt is missing. It must sit beside AGENTS.md.")
        return 1

    if TRACE_DIR.is_dir():
        members = [
            p.relative_to(REPO_ROOT)
            for p in sorted(TRACE_DIR.rglob("*"))
            if p.is_file() and _keep(p.relative_to(REPO_ROOT))
        ]
        if not members:
            print(f"  WARNING: {TRACE_DIR.name}/ is empty; see agent_trace_instructions.md")
        _move_aside(TRACE_ZIP)
        build_zip(TRACE_ZIP, REPO_ROOT, members)
        print(f"  wrote {TRACE_ZIP.name} with {len(members)} files")
    elif not TRACE_ZIP.is_file():
        print(
            f"  WARNING: neither {TRACE_DIR.name}/ nor {TRACE_ZIP.name} exists.\n"
            f"  Export the coding sessions into agent-trace/<tool-name>/ first - see\n"
            f"  agent_trace_instructions.md - then run this script again."
        )
        return 1

    _move_aside(TRANSCRIPT_ZIP)
    with zipfile.ZipFile(TRANSCRIPT_ZIP, "w", zipfile.ZIP_DEFLATED) as bundle:
        bundle.write(log, "log.txt")
        bundle.write(TRACE_ZIP, "agent-trace.zip")
    with zipfile.ZipFile(TRANSCRIPT_ZIP) as bundle:
        names = bundle.namelist()
    print(f"  wrote {TRANSCRIPT_ZIP.name} with root entries: {names}")
    if sorted(names) != ["agent-trace.zip", "log.txt"]:
        print("  FAIL: the transcript archive must hold exactly log.txt and agent-trace.zip")
        return 1

    return _report_output_csv()


def _report_output_csv() -> int:
    output = REPO_ROOT / "output.csv"
    print()
    if output.is_file():
        rows = output.read_text(encoding="utf-8").count("\n") - 1
        print(f"output.csv present: {rows} data records "
              f"({output.stat().st_size / 1024:.0f} KiB). Verify it with "
              f"`python code/validate_output.py`.")
    else:
        print("output.csv is missing. Run `python code/main.py`.")
        return 1
    print("\nUpload code.zip, output.csv and chat_transcript.zip to their slots.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
