"""The four pages of the review UI."""

from __future__ import annotations

import json
import re
from typing import Dict, List, Tuple
from urllib.parse import urlencode

from . import charts
from .data import Metric, Run
from .theme import esc, icon, shell

PAGE_SIZE = 50

STATUS_COLOR = {
    "confirmed": "var(--viz-confirmed)",
    "projected": "var(--viz-projected)",
    "pending": "var(--viz-pending)",
    "unavailable": "var(--viz-pending)",
}


# ----------------------------------------------------------------- pieces


def kpi_card(metric: Metric) -> str:
    if metric.value is None:
        value = '<div class="kpi-value is-muted">Not available</div>'
    else:
        value = f'<div class="kpi-value {metric.tone}">{esc(metric.value)}</div>'
    spark = charts.sparkbar(metric.spark, metric.spark_color) if metric.spark else ""
    caption = (
        '<div class="kpi-note">Share of each case&rsquo;s budget deployed, 0% to 100%. '
        "The run is one batch, so there is no trend to plot.</div>"
        if metric.spark
        else ""
    )
    return (
        f'<article class="card kpi">'
        f'<div class="kpi-head">{icon(metric.icon, 15)}{esc(metric.label)}</div>'
        f"{value}"
        f'<div class="kpi-note">{esc(metric.note)}</div>'
        f"{spark}{caption}</article>"
    )


def badge(kind: str, label: str, glyph: str = "") -> str:
    mark = icon(glyph, 12) if glyph else ""
    return f'<span class="badge badge-{kind}">{mark}{esc(label)}</span>'


def empty_state(message: str, hint: str = "") -> str:
    hint_html = (
        f'<p class="panel-note" style="margin:6px 0 0">{esc(hint)}</p>' if hint else ""
    )
    return (
        f'<div class="card empty">{icon("inbox", 30)}'
        f'<p style="margin:0;font-weight:600">{esc(message)}</p>{hint_html}</div>'
    )


def problems_panel(run: Run) -> str:
    if not run.problems:
        return ""
    items = "".join(f'<li class="mono">{esc(p)}</li>' for p in run.problems[:20])
    return (
        f'<div class="callout" role="alert">{icon("alert", 17)}<div>'
        f'<div class="callout-title">Artifacts could not be read cleanly</div>'
        f'<ul style="margin:6px 0 0;padding-left:18px">{items}</ul></div></div>'
    )


# --------------------------------------------------------------- overview


def overview(run: Run) -> bytes:
    if not run.records:
        body = problems_panel(run) + empty_state(
            "No run artifacts found",
            "Run python code/main.py from the repository root, then reload.",
        )
        return shell("Overview", "Overview", "No run to review", body, "overview")

    rollup = run.solver_rollup()
    evaluation = run.evaluation_figures()
    groups = run.evaluation_groups()
    mix = run.evidence_status_mix()

    cards = "".join(kpi_card(m) for m in run.kpis())

    budget_series = [
        ("Allocated", run.total_allocated, "var(--viz-allocated)"),
        ("Unallocated", run.total_unallocated, "var(--viz-unallocated)"),
    ]
    deployed = (
        f"{run.total_allocated / run.total_budget * 100:.0f}%" if run.total_budget else "0%"
    )
    budget_panel = (
        '<section class="card panel">'
        '<div class="panel-head"><h2 class="panel-title">Budget disposition</h2>'
        '<p class="panel-note">Every dollar is either allocated or explicitly held back.'
        "</p></div>"
        '<div style="display:flex;gap:var(--s6);align-items:center;flex-wrap:wrap">'
        + charts.donut(budget_series, deployed, "deployed")
        + '<div style="flex:1;min-width:240px">'
        + charts.hbars(budget_series, lambda v: f"${v:,.0f}")
        + charts.legend(budget_series, lambda v: f"${v:,.0f}")
        + "</div></div></section>"
    )

    status_series = [
        (name.title(), float(mix.get(name, 0)), STATUS_COLOR[name])
        for name in ("confirmed", "projected", "pending", "unavailable")
        if mix.get(name)
    ]
    evidence_panel = (
        '<section class="card panel">'
        '<div class="panel-head"><h2 class="panel-title">Evidence classification</h2>'
        '<p class="panel-note">Across every reported metric. A pending report is never '
        "read as a zero.</p></div>"
        + charts.hbars(status_series)
        + charts.legend(status_series)
        + "</section>"
    )

    policy_series = [
        (
            name.replace("_", " ").title(),
            float(count),
            "var(--viz-allocated)" if name == "VOLUME" else "var(--viz-confirmed)",
        )
        for name, count in rollup["policies"].most_common()
    ]
    disagreements = rollup["disagreements"]
    cross_check = (
        badge("approved", "Solver and greedy queue agree on every case", "check")
        if not disagreements
        else badge("rejected", f"{len(disagreements)} cases disagree", "alert")
    )
    policy_panel = (
        '<section class="card panel">'
        '<div class="panel-head"><h2 class="panel-title">Optimization policy mix</h2>'
        '<p class="panel-note">Chosen from the client objective on each request.</p></div>'
        + charts.hbars(policy_series, lambda v: f"{v:,.0f} cases")
        + f'<div style="margin-top:var(--s4)">{cross_check}</div></section>'
    )

    deployment_panel = (
        '<section class="card panel">'
        '<div class="panel-head"><h2 class="panel-title">Budget deployed per case</h2>'
        '<p class="panel-note">Distribution across the run, in ten-point bands. '
        "Not a time series.</p></div>"
        + charts.histogram(run.deployment_distribution())
        + '<p class="panel-note" style="margin-top:var(--s3)">Horizontal axis: percentage '
        "of that case&rsquo;s budget deployed. Vertical axis: number of cases.</p></section>"
    )

    rows = []
    for name, checks, violations in groups:
        state = (
            badge("approved", "Clean", "check")
            if violations == 0
            else badge("rejected", "Violations", "alert")
        )
        rows.append(
            f"<tr><td>{esc(name)}</td>"
            f'<td class="num mono">{checks:,}</td>'
            f'<td class="num mono">{violations:,}</td>'
            f"<td>{state}</td></tr>"
        )
    evaluator_panel = (
        '<section class="card panel">'
        '<div class="panel-head"><h2 class="panel-title">Independent evaluation</h2>'
        '<p class="panel-note">Recomputed from the supplied tables, not read back from '
        "the agent&rsquo;s own output.</p></div>"
        '<div class="table-wrap"><table><thead><tr><th>Check group</th>'
        '<th class="num">Checks run</th><th class="num">Violations</th><th>Status</th>'
        f'</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
        f'<div class="callout" style="margin-top:var(--s4)">{icon("alert", 17)}<div>'
        '<span class="callout-title">Subjective checks are reported separately.</span> '
        "The reasoning group is judged by a reader, so it is never folded into the "
        "objective totals.</div></div></section>"
    )

    traps = evaluation.get("traps")
    traps_note = (
        f'<div class="callout">{icon("shield", 17)}<div>'
        f'<span class="callout-title">{traps:,} planted corruptions and traps caught.'
        "</span> Cutoff violations, pending reports read as zeros, ineligible placements "
        "and peer advertisements, each refused with a recorded reason.</div></div>"
        if traps
        else ""
    )

    body = (
        problems_panel(run)
        + f'<div class="kpis">{cards}</div>'
        + traps_note
        + budget_panel
        + f'<div class="grid-2">{evidence_panel}{policy_panel}</div>'
        + deployment_panel
        + evaluator_panel
    )
    subtitle = (
        f"{len(run.records):,} scored requests &middot; "
        f"{len(run.traces):,} execution traces &middot; read from the last run"
    )
    actions = '<a class="btn btn-secondary" href="/cases">View allocations</a>'
    return shell("Overview", "Run overview", subtitle, body, "overview", actions)


# ------------------------------------------------------------------ cases

SORTS = {
    "case": ("Case", lambda run, cid: cid),
    "funded": ("Funded", lambda run, cid: run.funded_usd(cid)),
    "unallocated": ("Unallocated", lambda run, cid: run.unallocated_usd(cid)),
    "budget": ("Budget", lambda run, cid: run.budget_usd(cid)),
    "allocations": ("Lines", lambda run, cid: len(run.allocations(cid))),
}


def sort_header(column: str, label: str, sort: str, order: str, query: str,
                numeric: bool = False) -> str:
    next_order = "desc" if (sort == column and order == "asc") else "asc"
    mark = ""
    if sort == column:
        mark = icon("arrow-up" if order == "asc" else "arrow-down", 12)
    params = urlencode({"q": query, "sort": column, "order": next_order, "page": 1})
    sorted_attr = ""
    if sort == column:
        sorted_attr = f' aria-sort="{"ascending" if order == "asc" else "descending"}"'
    classes = ' class="num"' if numeric else ""
    return (
        f"<th{classes}{sorted_attr}>"
        f'<a href="/cases?{params}">{esc(label)}{mark}</a></th>'
    )


def cases(run: Run, query: str, sort: str, order: str, page: int) -> bytes:
    if not run.records:
        return shell(
            "Allocations",
            "Allocations",
            "No run to review",
            empty_state("No run artifacts found", "Run python code/main.py, then reload."),
            "cases",
        )

    needle = query.strip().lower()
    case_ids: List[str] = []
    for row in run.records:
        case_id = row["case_id"]
        if needle:
            request = run.requests.get(case_id, {})
            allocations = run.allocations(case_id)
            haystack = " ".join(
                [case_id, row.get("rationale", ""), request.get("question", "")]
                + [a.get("ad_variant_id", "") for a in allocations]
                + [(a.get("scope") or {}).get("scope_id", "") for a in allocations]
            ).lower()
            if needle not in haystack:
                continue
        case_ids.append(case_id)

    key = SORTS.get(sort, SORTS["case"])[1]
    case_ids.sort(key=lambda cid: key(run, cid), reverse=(order == "desc"))

    total = len(case_ids)
    pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
    page = max(1, min(page, pages))
    window = case_ids[(page - 1) * PAGE_SIZE : page * PAGE_SIZE]

    rows = []
    for case_id in window:
        allocations = run.allocations(case_id)
        funded = run.funded_usd(case_id)
        unallocated = run.unallocated_usd(case_id)
        budget = funded + unallocated
        solver = (run.traces.get(case_id, {}).get("decision") or {}).get("solver") or {}
        if solver.get("cross_check_disagreement"):
            state = badge("rejected", "Disagreement", "alert")
        elif not allocations:
            state = badge("review", "Nothing funded", "alert")
        elif unallocated > 0:
            state = badge("review", "Partly held", "inbox")
        else:
            state = badge("approved", "Fully deployed", "check")
        variants = ", ".join(a.get("ad_variant_id", "") for a in allocations[:3])
        if len(allocations) > 3:
            variants += f" +{len(allocations) - 3}"
        unallocated_color = "var(--orange-dark)" if unallocated else "var(--text-muted)"
        policy = str(solver.get("policy", "")).replace("_", " ").title()
        rows.append(
            f'<tr><td><a href="/case?id={esc(case_id)}"><code>{esc(case_id)}</code></a></td>'
            f'<td class="mono" style="color:var(--text-secondary)">'
            f'{esc(variants) or "&mdash;"}</td>'
            f"<td>{esc(policy)}</td>"
            f'<td class="num mono">${budget:,.2f}</td>'
            f'<td class="num mono" style="color:var(--green-primary);font-weight:600">'
            f"${funded:,.2f}</td>"
            f'<td class="num mono" style="color:{unallocated_color}">${unallocated:,.2f}</td>'
            f'<td class="num mono">{len(allocations)}</td>'
            f"<td>{state}</td></tr>"
        )

    header = (
        sort_header("case", "Case", sort, order, query)
        + "<th>Ad variants</th><th>Policy</th>"
        + sort_header("budget", "Budget", sort, order, query, True)
        + sort_header("funded", "Funded", sort, order, query, True)
        + sort_header("unallocated", "Unallocated", sort, order, query, True)
        + sort_header("allocations", "Lines", sort, order, query, True)
        + "<th>Status</th>"
    )

    if rows:
        table = (
            f'<div class="table-wrap"><table><thead><tr>{header}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>'
        )
    else:
        table = empty_state(
            "No case matches that filter", "Clear the search box to see every record."
        )

    def pager_link(target: int, label: str, disabled: bool) -> str:
        if disabled:
            return f'<span class="btn btn-secondary" aria-disabled="true">{label}</span>'
        params = urlencode({"q": query, "sort": sort, "order": order, "page": target})
        return f'<a class="btn btn-secondary" href="/cases?{params}">{label}</a>'

    pager = ""
    if pages > 1:
        pager = (
            '<nav class="pager" aria-label="Pagination">'
            f'<span class="page-of">Page {page} of {pages}</span>'
            f'{pager_link(1, "First", page == 1)}'
            f'{pager_link(page - 1, "Previous", page == 1)}'
            f'{pager_link(page + 1, "Next", page == pages)}'
            f'{pager_link(pages, "Last", page == pages)}</nav>'
        )

    clear = '<a class="btn btn-secondary" href="/cases">Clear</a>' if query else ""
    toolbar = (
        '<form class="toolbar" method="get" action="/cases" role="search">'
        '<label class="visually-hidden" for="q">Filter cases</label>'
        f'<input class="field" id="q" type="search" name="q" value="{esc(query)}" '
        'style="min-width:300px" '
        'placeholder="Filter by case, ad variant, scope or rationale">'
        f'<input type="hidden" name="sort" value="{esc(sort)}">'
        f'<input type="hidden" name="order" value="{esc(order)}">'
        f'<button class="btn btn-primary" type="submit">{icon("search", 15)}Filter</button>'
        f"{clear}"
        f'<span class="spacer result-count">{total:,} of {len(run.records):,} records'
        "</span></form>"
    )

    subtitle = "One row per scored request, with what it funded and what it held back"
    return shell("Allocations", "Allocations", subtitle, toolbar + table + pager, "cases")


# ------------------------------------------------------------- case detail


def formula_block(entry: Dict, objective: str) -> str:
    """The arithmetic behind one reported metric, using the record's own numbers."""
    primary = entry.get("primary") or {}
    spend = entry.get("spend_usd")
    outcomes = entry.get("qualifying_outcomes")
    value = primary.get("value")
    name = str(primary.get("name") or objective)
    ad = entry.get("ad_variant_id", "")

    if name == "cost_per_outcome" and spend and outcomes:
        body = (
            "CPO&nbsp;=&nbsp;S&nbsp;/&nbsp;Q<br>"
            f"<em>= ${spend:,.2f} / {outcomes:,}</em> = "
            f'<span class="formula-result">${value:,.2f}</span>'
        )
    elif name == "net_value" and value is not None:
        body = (
            "NV&nbsp;=&nbsp;Q&nbsp;(V&nbsp;&minus;&nbsp;I)&nbsp;&minus;&nbsp;S<br>"
            f"<em>as recorded for {esc(ad)}</em> = "
            f'<span class="formula-result">${value:,.2f}</span>'
        )
    elif name == "max_confirmed_outcomes" and value is not None:
        body = (
            "Q&nbsp;=&nbsp;confirmed qualifying outcomes<br>"
            f'<span class="formula-result">{value:,.0f}</span>'
        )
    elif value is not None:
        body = f'{esc(name)} = <span class="formula-result">{value:,}</span>'
    else:
        body = "<em>Not measurable from the evidence available at the cutoff.</em>"

    secondary = entry.get("secondary") or {}
    if secondary.get("value") is not None and secondary.get("limit") is not None:
        meets = secondary.get("meets_limit")
        verdict = (
            "inside the limit"
            if meets is True
            else "outside the limit"
            if meets is False
            else "undecidable at the cutoff"
        )
        body += (
            f"<br>{esc(secondary.get('name', 'secondary'))} = "
            f"{secondary['value']:g}% &nbsp;{esc(str(secondary.get('operator', '')))}&nbsp;"
            f"{secondary['limit']:g}% &rarr; "
            f'<span class="formula-result">{verdict}</span>'
        )
    return (
        f'<div class="formula"><div class="formula-name">{esc(ad)} &middot; '
        f'{esc(name.replace("_", " "))}</div>'
        f'<div class="formula-body">{body}</div></div>'
    )


def timeline(run: Run, case_id: str, trace: Dict) -> str:
    retrieved = trace.get("retrieved") or {}
    solver = (trace.get("decision") or {}).get("solver") or {}
    fields = run.parsed.get(case_id, {})

    if solver:
        optimize = (
            f'{solver.get("options_compiled", 0)} options compiled, '
            f'{solver.get("options_rejected", 0)} ruled out; solved '
            f'{str(solver.get("policy", "n/a")).replace("_", " ").lower()} to '
            f'{esc(str(solver.get("status", "n/a")))}'
        )
        validate = "binding: " + (
            ", ".join(solver.get("binding_constraints") or []) or "none"
        )
    else:
        optimize = "solved on the deterministic queue"
        validate = "constraints re-checked in exact integer arithmetic"

    steps: List[Tuple[str, str, str]] = [
        (
            "database",
            "Retrieve",
            f'{len(retrieved.get("client_scopes") or []):,} client placements, '
            f'{len(retrieved.get("eligible_scopes") or []):,} eligible, '
            f'{len(retrieved.get("delivery_ids") or []):,} deliveries read at the cutoff',
        ),
        (
            "sigma",
            "Measure",
            f'{len(retrieved.get("outcome_report_ids") or []):,} outcome reports and '
            f'{len(retrieved.get("secondary_report_ids") or []):,} secondary reports '
            f'pooled into {len(retrieved.get("candidates") or []):,} candidates',
        ),
        ("sliders", "Optimize", optimize),
        ("lock", "Validate", validate),
        (
            "image",
            "Inspect creative",
            f'{len(fields.get("creative_recommendations_json") or []):,} creative '
            "recommendations produced",
        ),
        (
            "split",
            "Compare experiments",
            f'{len(retrieved.get("completed_comparisons") or []):,} completed comparisons '
            f'reconstructed, {len(fields.get("comparisons_json") or []):,} reported',
        ),
        (
            "file",
            "Narrate",
            f'{len(fields.get("evidence_refs_json") or []):,} evidence citations; '
            f'{esc(str(trace.get("narrative_source", "deterministic")))} narrative',
        ),
    ]
    items = "".join(
        f'<li><span class="dot">{icon(glyph, 13)}</span>'
        f'<div class="step">{esc(step)}</div>'
        f'<div class="detail">{detail}</div></li>'
        for glyph, step, detail in steps
    )
    return f'<ol class="timeline">{items}</ol>'


def json_panel(label: str, payload) -> str:
    if not payload:
        return (
            f'<h3 class="section-label">{esc(label)}</h3>'
            '<div class="card panel"><p class="panel-note" style="margin:0">'
            "Empty, as the record states.</p></div>"
        )
    return (
        f'<h3 class="section-label">{esc(label)}</h3>'
        f'<pre class="json">{esc(json.dumps(payload, indent=2))}</pre>'
    )


def case_detail(run: Run, case_id: str) -> bytes:
    if case_id not in run.parsed:
        return shell(
            "Not found",
            "Case not found",
            f"No record for {case_id}",
            empty_state(f"No record for {case_id}", "Check the case id and try again."),
            "cases",
        )
    row = next(r for r in run.records if r["case_id"] == case_id)
    fields = run.parsed[case_id]
    request = run.requests.get(case_id, {})
    trace = run.traces.get(case_id, {})
    solver = (trace.get("decision") or {}).get("solver") or {}
    funded = run.funded_usd(case_id)
    unallocated = run.unallocated_usd(case_id)

    allocation_rows = []
    for allocation in fields["allocations_json"]:
        scope_id = (allocation.get("scope") or {}).get("scope_id", "")
        place, audience, _ = run.placement(scope_id)
        where = " &middot; ".join(esc(v) for v in (place, audience) if v) or (
            '<span style="color:var(--text-muted)">not in case_scopes</span>'
        )
        allocation_rows.append(
            f'<tr><td><code>{esc(allocation.get("ad_variant_id"))}</code></td>'
            f"<td><code>{esc(scope_id)}</code></td><td>{where}</td>"
            f'<td class="num mono" style="font-weight:600">'
            f'${float(allocation.get("allocation_usd") or 0):,.2f}</td>'
            f'<td>{badge("approved", "Funded", "check")}</td></tr>'
        )

    if allocation_rows:
        allocations_block = (
            '<div class="table-wrap"><table><thead><tr><th>Ad variant</th><th>Scope</th>'
            '<th>Placement <span style="text-transform:none;font-weight:400;'
            'color:var(--text-muted)">(from case_scopes, not the record)</span></th>'
            '<th class="num">Allocation</th><th>Status</th></tr></thead>'
            f'<tbody>{"".join(allocation_rows)}</tbody></table></div>'
        )
    else:
        allocations_block = empty_state(
            "Nothing funded on this case",
            "The rationale below records why every option was held back.",
        )

    money_series = [
        ("Allocated", funded, "var(--viz-allocated)"),
        ("Unallocated", unallocated, "var(--viz-unallocated)"),
    ]
    money = (
        '<section class="card panel">'
        '<div class="panel-head"><h2 class="panel-title">Budget</h2></div>'
        + charts.stacked_rule(money_series)
        + charts.legend(money_series, lambda v: f"${v:,.2f}")
        + "</section>"
    )

    solver_block = ""
    if solver:
        disagreed = solver.get("cross_check_disagreement")
        verdict = (
            badge("rejected", "Cross-check disagreed", "alert")
            if disagreed
            else badge("approved", "Cross-check agreed", "check")
        )
        binding = ", ".join(solver.get("binding_constraints") or []) or "none"
        warning = (
            f'<div class="callout" style="margin-top:var(--s4)">{icon("alert", 17)}<div>'
            '<span class="callout-title">The two methods disagree on this case.</span> '
            "The verified solver result stands and the case is flagged for review."
            "</div></div>"
            if disagreed
            else ""
        )
        solver_block = (
            '<section class="card panel">'
            '<div class="panel-head"><h2 class="panel-title">Optimization</h2>'
            '<p class="panel-note">HiGHS mixed-integer solve, re-verified in exact '
            "integer arithmetic.</p></div>"
            '<dl class="kv">'
            f'<dt>Policy</dt><dd><code>{esc(solver.get("policy"))}</code></dd>'
            f'<dt>Solver status</dt><dd>{esc(solver.get("status"))} &nbsp;{verdict}</dd>'
            f'<dt>Binding constraints</dt><dd class="mono">{esc(binding)}</dd>'
            f'<dt>Projected outcomes</dt><dd class="mono">'
            f'{esc(solver.get("expected_outcomes"))}</dd>'
            f'<dt>Options</dt><dd>{esc(solver.get("options_compiled"))} compiled, '
            f'{esc(solver.get("options_rejected"))} ruled out</dd></dl>'
            f"{warning}</section>"
        )

    why_unfunded = (trace.get("decision") or {}).get("why_unfunded") or {}
    held_block = ""
    if why_unfunded:
        items = "".join(
            f"<li><code>{esc(scope)}</code> &mdash; {esc(reason)}</li>"
            for scope, reason in sorted(why_unfunded.items())
        )
        held_block = (
            f'<div class="callout">{icon("inbox", 17)}<div>'
            '<span class="callout-title">Placements held back</span>'
            f'<ul style="margin:6px 0 0;padding-left:18px">{items}</ul></div></div>'
        )

    objective = str(trace.get("objective") or request.get("objective") or "")
    metrics = fields["decision_metrics_json"]
    formulas = "".join(formula_block(entry, objective) for entry in metrics[:8])
    maths_block = ""
    if formulas:
        more = (
            f'<p class="panel-note">Showing the first 8 of {len(metrics)} reported '
            "metrics; the full set is below.</p>"
            if len(metrics) > 8
            else ""
        )
        maths_block = (
            '<section class="card panel">'
            '<div class="panel-head"><h2 class="panel-title">Measurement</h2>'
            '<p class="panel-note">Recomputed from the supplied tables as of the cutoff.'
            "</p></div>"
            f"{formulas}{more}</section>"
        )

    timeline_block = ""
    if trace:
        timeline_block = (
            '<section class="card panel">'
            '<div class="panel-head"><h2 class="panel-title">Agent execution</h2>'
            '<p class="panel-note">What the recorded trace shows for this case.</p></div>'
            f"{timeline(run, case_id, trace)}</section>"
        )

    request_block = ""
    if request:
        items = "".join(
            f"<dt>{esc(k.replace('_', ' '))}</dt><dd>{esc(v)}</dd>"
            for k, v in request.items()
            if k != "case_id" and v
        )
        request_block = (
            '<h3 class="section-label">The request</h3>'
            f'<section class="card panel"><dl class="kv">{items}</dl></section>'
        )

    body = (
        money
        + '<h3 class="section-label">Allocations</h3>'
        + allocations_block
        + held_block
        + solver_block
        + maths_block
        + '<h3 class="section-label">Rationale</h3>'
        + f'<section class="card panel"><p style="margin:0">{esc(row.get("rationale"))}</p>'
        "</section>"
        + timeline_block
        + json_panel("Decision metrics", metrics)
        + json_panel("Creative recommendations", fields["creative_recommendations_json"])
        + json_panel("Comparisons", fields["comparisons_json"])
        + json_panel("Evidence references", fields["evidence_refs_json"])
        + request_block
    )

    subtitle = f"${funded:,.2f} funded &middot; ${unallocated:,.2f} unallocated"
    if trace.get("as_of"):
        subtitle += f" &middot; cutoff {esc(trace.get('as_of'))}"
    actions = (
        f'<a class="btn btn-secondary" href="/cases">{icon("arrow-left", 15)}'
        "All allocations</a>"
    )
    return shell(case_id, case_id, subtitle, body, "cases", actions)


# ----------------------------------------------------------------- reports


def render_markdown(text: str) -> str:
    out: List[str] = []
    rows: List[str] = []
    in_list = False

    def inline(fragment: str) -> str:
        safe = esc(fragment)
        safe = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", safe)
        safe = re.sub(r"`(.+?)`", r"<code>\1</code>", safe)
        return safe

    def flush_table() -> None:
        nonlocal rows
        if not rows:
            return
        cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
        header = cells[0]
        data = [c for c in cells[1:] if not set("".join(c)) <= set("-: ")]
        numeric = [
            index
            for index in range(len(header))
            if data
            and all(
                index < len(r)
                and r[index].strip()
                and re.fullmatch(r"\**[\$\d.,%\s]+\**", r[index])
                for r in data
            )
        ]
        head = "".join(
            f'<th class="num">{inline(h)}</th>' if i in numeric else f"<th>{inline(h)}</th>"
            for i, h in enumerate(header)
        )
        body = "".join(
            "<tr>"
            + "".join(
                f'<td class="num mono">{inline(c)}</td>'
                if i in numeric
                else f"<td>{inline(c)}</td>"
                for i, c in enumerate(r)
            )
            + "</tr>"
            for r in data
        )
        out.append(
            f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead>'
            f"<tbody>{body}</tbody></table></div>"
        )
        rows = []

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


def report(path, title: str, heading: str, subtitle: str, active: str) -> bytes:
    if not path.exists():
        return shell(
            title,
            heading,
            subtitle,
            empty_state(
                f"{path.name} is not present",
                "Run python code/main.py from the repository root, then reload.",
            ),
            active,
        )
    body = (
        '<section class="card panel prose">'
        f"{render_markdown(path.read_text(encoding='utf-8'))}</section>"
    )
    return shell(title, heading, subtitle, body, active)
