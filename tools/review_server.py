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
import csv
import html
import json
import re
import sqlite3
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Dict, List, Optional
from urllib.parse import parse_qs, unquote, urlparse

REPO = Path(__file__).resolve().parent.parent
OUTPUT_CSV = REPO / "output.csv"
TRACES = REPO / "code" / "evaluation" / "traces"
EVALUATION = REPO / "code" / "evaluation" / "evaluation.md"
USAGE = REPO / "code" / "evaluation" / "usage_report.md"
REQUESTS_CSV = REPO / "dataset" / "marketing_requests.csv"
SCOPES_DB = REPO / "dataset" / "case_scopes.sqlite"

csv.field_size_limit(10 ** 7)

JSON_COLUMNS = (
    "allocations_json",
    "decision_metrics_json",
    "creative_recommendations_json",
    "comparisons_json",
    "evidence_refs_json",
)

STYLE = """
:root{--bg:#0f1115;--panel:#161a21;--line:#262c36;--ink:#e6e9ef;--dim:#9aa4b2;
--accent:#7aa2f7;--good:#7fd1a4;--warn:#e0af68;--bad:#f7768e;--mono:ui-monospace,
SFMono-Regular,Menlo,Consolas,monospace}
@media(prefers-color-scheme:light){:root{--bg:#f7f8fa;--panel:#fff;--line:#e3e6ea;
--ink:#1b1f26;--dim:#5d6672;--accent:#2d5bd7;--good:#1a7f4b;--warn:#8a5a00;--bad:#b42318}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 ui-sans-serif,
system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
header{position:sticky;top:0;z-index:5;background:var(--panel);
border-bottom:1px solid var(--line);padding:14px 22px;display:flex;gap:18px;
align-items:baseline;flex-wrap:wrap}
header h1{margin:0;font-size:16px;letter-spacing:.2px}
header nav{display:flex;gap:16px;font-size:14px}
main{max-width:1180px;margin:0 auto;padding:26px 22px 70px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:12px;
margin:0 0 26px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.card .k{color:var(--dim);font-size:12px;text-transform:uppercase;letter-spacing:.7px}
.card .v{font-size:25px;font-weight:600;margin-top:5px}
.good{color:var(--good)}.warn{color:var(--warn)}.bad{color:var(--bad)}
table{width:100%;border-collapse:collapse;background:var(--panel);
border:1px solid var(--line);border-radius:10px;overflow:hidden;font-size:14px}
th,td{padding:9px 12px;text-align:left;border-bottom:1px solid var(--line);
vertical-align:top}
th{color:var(--dim);font-size:12px;text-transform:uppercase;letter-spacing:.6px;
font-weight:600}
tbody tr:last-child td{border-bottom:none}
tbody tr:hover{background:rgba(122,162,247,.07)}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
code,.mono{font-family:var(--mono);font-size:13px}
.sec{margin:30px 0 10px;font-size:13px;color:var(--dim);text-transform:uppercase;
letter-spacing:.8px}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:10px;
padding:16px 18px;margin-bottom:14px}
pre{margin:0;white-space:pre-wrap;word-break:break-word;font-family:var(--mono);
font-size:13px;line-height:1.5}
.pill{display:inline-block;padding:2px 9px;border-radius:99px;font-size:12px;
border:1px solid var(--line);color:var(--dim)}
.pill.ok{color:var(--good);border-color:currentColor}
.pill.no{color:var(--bad);border-color:currentColor}
input[type=search]{background:var(--panel);border:1px solid var(--line);
color:var(--ink);border-radius:8px;padding:8px 12px;font:inherit;min-width:260px}
.muted{color:var(--dim)}
.prose h1{font-size:22px;margin:0 0 14px}.prose h2{font-size:17px;margin:26px 0 10px}
.prose h3{font-size:15px;margin:20px 0 8px}
.prose table{margin:12px 0}
.rationale{line-height:1.65}
.kv{display:grid;grid-template-columns:auto 1fr;gap:4px 16px;font-size:14px}
.kv dt{color:var(--dim)}.kv dd{margin:0}
"""


def esc(value) -> str:
    return html.escape("" if value is None else str(value))


def page(title: str, body: str, active: str = "") -> bytes:
    def nav(href: str, label: str, key: str) -> str:
        weight = ' style="font-weight:600"' if key == active else ""
        return f'<a href="{href}"{weight}>{label}</a>'

    document = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><style>{STYLE}</style></head><body>
<header><h1>CampaignPilot &middot; run review</h1><nav>
{nav('/', 'Cases', 'cases')}
{nav('/evaluation', 'Evaluation', 'evaluation')}
{nav('/usage', 'Usage &amp; cost', 'usage')}
</nav><span class="muted mono" style="margin-left:auto;font-size:12px">read-only</span>
</header><main>{body}</main></body></html>"""
    return document.encode("utf-8")


class Run:
    """The artifacts of the last run, loaded once."""

    def __init__(self):
        self.records: List[Dict[str, str]] = []
        self.parsed: Dict[str, Dict] = {}
        self.questions: Dict[str, Dict[str, str]] = {}
        self.scopes: Dict[str, Dict[str, object]] = {}
        self.errors: List[str] = []
        self.load()

    def load(self) -> None:
        if not OUTPUT_CSV.exists():
            self.errors.append(
                "output.csv is not present. Run `python code/main.py` first."
            )
            return
        with OUTPUT_CSV.open(encoding="utf-8", newline="") as handle:
            self.records = list(csv.DictReader(handle))
        for row in self.records:
            case_id = row.get("case_id", "")
            fields: Dict[str, object] = {}
            for column in JSON_COLUMNS:
                raw = row.get(column) or ""
                try:
                    fields[column] = json.loads(raw) if raw.strip() else []
                except json.JSONDecodeError as exc:
                    fields[column] = []
                    self.errors.append(f"{case_id}: {column} did not parse ({exc})")
            self.parsed[case_id] = fields
        if SCOPES_DB.exists():
            # Placement names are dataset context, not part of the record: the
            # published contract carries only scope_id inside an allocation.
            connection = sqlite3.connect(f"file:{SCOPES_DB}?mode=ro", uri=True)
            connection.row_factory = sqlite3.Row
            for row in connection.execute("select * from case_scopes"):
                self.scopes.setdefault(row["scope_id"], dict(row))
            connection.close()
        if REQUESTS_CSV.exists():
            with REQUESTS_CSV.open(encoding="utf-8", newline="") as handle:
                for row in csv.DictReader(handle):
                    self.questions[row["case_id"]] = row

    def trace(self, case_id: str) -> Optional[Dict]:
        path = TRACES / f"{case_id}.json"
        if not path.exists():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return None

    # ---------------------------------------------------------- summaries

    @property
    def funded_cases(self) -> int:
        return sum(
            1 for cid in self.parsed if self.parsed[cid]["allocations_json"]
        )

    @property
    def total_allocated(self) -> float:
        total = 0.0
        for fields in self.parsed.values():
            for allocation in fields["allocations_json"]:
                total += float(allocation.get("allocation_usd") or 0)
        return total

    @property
    def total_unallocated(self) -> float:
        return sum(float(r.get("unallocated_budget_usd") or 0) for r in self.records)

    def evaluator_summary(self) -> Dict[str, str]:
        if not EVALUATION.exists():
            return {}
        text = EVALUATION.read_text(encoding="utf-8")
        found: Dict[str, str] = {}
        for label, pattern in (
            ("evaluated", r"Cases evaluated: \*\*(\d+)\*\*"),
            ("pass", r"\nPass: \*\*(\d+)\*\*"),
            ("fail", r"Fail \(one or more objective violations\): \*\*(\d+)\*\*"),
            ("traps", r"traps caught: \*\*(\d+)\*\*"),
            ("held_back", r"held back in error: \*\*(\d+)\*\*"),
        ):
            match = re.search(pattern, text)
            if match:
                found[label] = match.group(1)
        return found


RUN = Run()


# ----------------------------------------------------------------- views


def view_cases(query: str = "") -> bytes:
    summary = RUN.evaluator_summary()
    needle = query.strip().lower()
    rows = []
    for row in RUN.records:
        case_id = row["case_id"]
        fields = RUN.parsed[case_id]
        request = RUN.questions.get(case_id, {})
        haystack = " ".join(
            [case_id, row.get("rationale", ""), request.get("question", "")]
            + [a.get("ad_variant_id", "") for a in fields["allocations_json"]]
        ).lower()
        if needle and needle not in haystack:
            continue
        allocations = fields["allocations_json"]
        funded = sum(float(a.get("allocation_usd") or 0) for a in allocations)
        rows.append(
            f"<tr><td><a href='/case?id={esc(case_id)}'><code>{esc(case_id)}</code></a></td>"
            f"<td class='num'>{len(allocations)}</td>"
            f"<td class='num'>${funded:,.2f}</td>"
            f"<td class='num'>${float(row.get('unallocated_budget_usd') or 0):,.2f}</td>"
            f"<td class='num'>{len(fields['decision_metrics_json'])}</td>"
            f"<td class='num'>{len(fields['creative_recommendations_json'])}</td>"
            f"<td class='num'>{len(fields['comparisons_json'])}</td>"
            f"<td class='num'>{len(fields['evidence_refs_json'])}</td></tr>"
        )

    cards = [
        ("Records", f"{len(RUN.records)}", ""),
        ("Cases with funding", f"{RUN.funded_cases}", ""),
        ("Allocated", f"${RUN.total_allocated:,.0f}", ""),
        ("Unallocated", f"${RUN.total_unallocated:,.0f}", ""),
    ]
    if summary:
        cards.append(("Evaluator pass", summary.get("pass", "-"), "good"))
        fail = summary.get("fail", "0")
        cards.append(("Evaluator fail", fail, "good" if fail == "0" else "bad"))
        cards.append(("Traps caught", summary.get("traps", "-"), ""))

    card_html = "".join(
        f"<div class='card'><div class='k'>{esc(k)}</div>"
        f"<div class='v {cls}'>{esc(v)}</div></div>"
        for k, v, cls in cards
    )
    problems = (
        "<div class='panel'><strong class='bad'>Problems</strong><ul>"
        + "".join(f"<li class='mono'>{esc(e)}</li>" for e in RUN.errors[:20])
        + "</ul></div>"
        if RUN.errors
        else ""
    )
    body = f"""
<div class="cards">{card_html}</div>{problems}
<form method="get" action="/" style="margin-bottom:14px">
  <input type="search" name="q" value="{esc(query)}"
         placeholder="Filter by case, ad variant or rationale text">
</form>
<div class="sec">{len(rows)} of {len(RUN.records)} records</div>
<table><thead><tr><th>Case</th><th class="num">Allocations</th>
<th class="num">Funded</th><th class="num">Unallocated</th><th class="num">Metrics</th>
<th class="num">Creative</th><th class="num">Comparisons</th><th class="num">Evidence</th>
</tr></thead><tbody>{''.join(rows) or '<tr><td colspan=8 class=muted>No match.</td></tr>'}
</tbody></table>"""
    return page("Cases", body, "cases")


def json_panel(label: str, payload) -> str:
    if not payload:
        return (
            f"<div class='sec'>{esc(label)}</div>"
            f"<div class='panel muted'>Empty, as the record states.</div>"
        )
    return (
        f"<div class='sec'>{esc(label)}</div><div class='panel'><pre>"
        f"{esc(json.dumps(payload, indent=2))}</pre></div>"
    )


def view_case(case_id: str) -> bytes:
    if case_id not in RUN.parsed:
        return page("Not found", f"<div class='panel'>No record for "
                                 f"<code>{esc(case_id)}</code>.</div>", "cases")
    row = next(r for r in RUN.records if r["case_id"] == case_id)
    fields = RUN.parsed[case_id]
    request = RUN.questions.get(case_id, {})
    trace = RUN.trace(case_id)

    def placement(scope_id: str) -> str:
        scope = RUN.scopes.get(scope_id)
        if not scope:
            return "<span class='muted'>not in case_scopes</span>"
        place = scope.get("region") or scope.get("country")
        parts = [esc(v) for v in (place, scope.get("audience")) if v]
        if not scope.get("eligible"):
            parts.append("<span class='pill no'>not eligible</span>")
        return " &middot; ".join(parts) if parts else "<span class='muted'>-</span>"

    allocation_rows = "".join(
        f"<tr><td><code>{esc(a.get('ad_variant_id'))}</code></td>"
        f"<td><code>{esc((a.get('scope') or {}).get('scope_id'))}</code></td>"
        f"<td>{placement((a.get('scope') or {}).get('scope_id', ''))}</td>"
        f"<td class='num'>${float(a.get('allocation_usd') or 0):,.2f}</td></tr>"
        for a in fields["allocations_json"]
    )
    allocations = (
        "<table><thead><tr><th>Ad variant</th><th>Scope</th>"
        "<th>Placement <span class='muted' style='text-transform:none;font-weight:400'>"
        "(from case_scopes, not the record)</span></th>"
        "<th class='num'>Allocation</th></tr></thead>"
        f"<tbody>{allocation_rows}</tbody></table>"
        if allocation_rows
        else "<div class='panel muted'>Nothing funded on this case.</div>"
    )

    request_html = ""
    if request:
        request_html = "<div class='sec'>The request</div><div class='panel'><dl class='kv'>" + "".join(
            f"<dt>{esc(k.replace('_', ' '))}</dt><dd>{esc(v)}</dd>"
            for k, v in request.items()
            if k != "case_id" and v
        ) + "</dl></div>"

    solver_html = ""
    if trace:
        detail = (trace.get("decision") or {}).get("solver") or {}
        notes = (trace.get("decision") or {}).get("notes") or []
        if detail:
            disagreed = detail.get("cross_check_disagreement")
            pill = (
                "<span class='pill no'>cross-check disagreed</span>"
                if disagreed
                else "<span class='pill ok'>cross-check agreed</span>"
            )
            solver_html = (
                "<div class='sec'>Solver</div><div class='panel'>"
                f"<dl class='kv'>"
                f"<dt>policy</dt><dd><code>{esc(detail.get('policy'))}</code></dd>"
                f"<dt>status</dt><dd>{esc(detail.get('status'))} {pill}</dd>"
                f"<dt>binding constraints</dt><dd class='mono'>"
                f"{esc(', '.join(detail.get('binding_constraints') or []) or 'none')}</dd>"
                f"<dt>expected outcomes</dt><dd>{esc(detail.get('expected_outcomes'))}</dd>"
                f"<dt>options compiled</dt><dd>{esc(detail.get('options_compiled'))}"
                f" &middot; <span class='muted'>{esc(detail.get('options_rejected'))}"
                f" rejected</span></dd></dl>"
                + ("<ul style='margin:12px 0 0'>"
                   + "".join(f"<li>{esc(n)}</li>" for n in notes) + "</ul>" if notes else "")
                + "</div>"
            )

    body = f"""
<div style="display:flex;align-items:baseline;gap:14px;flex-wrap:wrap">
  <h1 style="margin:0;font-size:21px"><code>{esc(case_id)}</code></h1>
  <a class="muted" href="/">&larr; all cases</a>
</div>
<div class="sec">Allocations &middot; unallocated
  ${float(row.get('unallocated_budget_usd') or 0):,.2f}</div>
{allocations}
{solver_html}
<div class="sec">Rationale</div>
<div class="panel rationale">{esc(row.get('rationale'))}</div>
{json_panel('Decision metrics', fields['decision_metrics_json'])}
{json_panel('Creative recommendations', fields['creative_recommendations_json'])}
{json_panel('Comparisons', fields['comparisons_json'])}
{json_panel('Evidence refs', fields['evidence_refs_json'])}
{request_html}
"""
    return page(case_id, body, "cases")


def render_markdown(text: str) -> str:
    """A small renderer for the two generated reports: headings, tables, lists."""
    out: List[str] = []
    rows: List[str] = []
    in_list = False

    def flush_table() -> None:
        nonlocal rows
        if not rows:
            return
        cells = [
            [c.strip() for c in r.strip().strip("|").split("|")] for r in rows
        ]
        header = cells[0]
        data = [c for c in cells[1:] if not set("".join(c)) <= set("-: ")]
        out.append("<table><thead><tr>" + "".join(
            f"<th>{inline(h)}</th>" for h in header
        ) + "</tr></thead><tbody>" + "".join(
            "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in data
        ) + "</tbody></table>")
        rows = []

    def inline(fragment: str) -> str:
        safe = esc(fragment)
        safe = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", safe)
        safe = re.sub(r"`(.+?)`", r"<code>\1</code>", safe)
        return safe

    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("|"):
            rows.append(stripped)
            continue
        flush_table()
        if stripped.startswith("#"):
            if in_list:
                out.append("</ul>")
                in_list = False
            level = min(len(stripped) - len(stripped.lstrip("#")), 4)
            out.append(f"<h{level}>{inline(stripped.lstrip('# '))}</h{level}>")
        elif stripped.startswith("- "):
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{inline(stripped[2:])}</li>")
        elif not stripped:
            if in_list:
                out.append("</ul>")
                in_list = False
        else:
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append(f"<p>{inline(stripped)}</p>")
    flush_table()
    if in_list:
        out.append("</ul>")
    return "".join(out)


def view_report(path: Path, title: str, key: str) -> bytes:
    if not path.exists():
        return page(
            title,
            f"<div class='panel muted'>{esc(path.name)} is not present. "
            f"Run <code>python code/main.py</code> first.</div>",
            key,
        )
    body = f"<div class='panel prose'>{render_markdown(path.read_text(encoding='utf-8'))}</div>"
    return page(title, body, key)


class Handler(BaseHTTPRequestHandler):
    server_version = "CampaignPilotReview/1.0"

    def log_message(self, fmt, *args):  # quieter console
        sys.stderr.write("  %s\n" % (fmt % args))

    def do_GET(self):  # noqa: N802
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        route = parsed.path.rstrip("/") or "/"
        try:
            if route == "/":
                payload = view_cases(unquote(query.get("q", [""])[0]))
            elif route == "/case":
                payload = view_case(unquote(query.get("id", [""])[0]))
            elif route == "/evaluation":
                payload = view_report(EVALUATION, "Evaluation", "evaluation")
            elif route == "/usage":
                payload = view_report(USAGE, "Usage and cost", "usage")
            elif route == "/healthz":
                payload = b"ok"
            else:
                self.send_error(404, "No such page")
                return
        except Exception as exc:  # show the fault rather than a blank page
            payload = page("Error", f"<div class='panel'><strong class='bad'>"
                                    f"{esc(type(exc).__name__)}</strong>"
                                    f"<pre>{esc(exc)}</pre></div>")
        self.send_response(200)
        self.send_header(
            "Content-Type",
            "text/plain; charset=utf-8" if route == "/healthz" else "text/html; charset=utf-8",
        )
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8787)
    parser.add_argument("--host", default="127.0.0.1", help="loopback only by default")
    args = parser.parse_args()

    if RUN.errors:
        for error in RUN.errors[:5]:
            print(f"  note: {error}")
    print(f"CampaignPilot review: {len(RUN.records)} records, "
          f"{len(list(TRACES.glob('*.json'))) if TRACES.exists() else 0} traces")
    print(f"serving on http://{args.host}:{args.port}  (Ctrl+C to stop)")
    ThreadingHTTPServer((args.host, args.port), Handler).serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
