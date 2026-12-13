"""Inline SVG charts.

No charting dependency and no network: each function returns an SVG string
drawn from values the caller measured. Every series is labelled in text as well
as coloured, so colour is never the only carrier of meaning, and each chart
exposes a title and accessible description.
"""

from __future__ import annotations

from typing import List, Optional, Sequence, Tuple

from .theme import esc

Series = Sequence[Tuple[str, float, str]]  # label, value, css colour variable


def _tooltip(text: str) -> str:
    return f"<title>{esc(text)}</title>"


def legend(series: Series, formatter=lambda v: f"{v:,.0f}") -> str:
    items = "".join(
        f'<span><i class="swatch" style="background:{color}"></i>'
        f"{esc(label)} <strong>{esc(formatter(value))}</strong></span>"
        for label, value, color in series
        if value is not None
    )
    return f'<div class="legend">{items}</div>'


def donut(series: Series, centre_value: str, centre_label: str, size: int = 190) -> str:
    """A ring chart. Segments are drawn as dashed strokes on one circle."""
    total = sum(max(0.0, value) for _, value, _ in series)
    if total <= 0:
        return '<p class="panel-note">No value to chart.</p>'
    radius = size / 2 - 18
    circumference = 2 * 3.141592653589793 * radius
    offset = 0.0
    segments: List[str] = []
    for label, value, color in series:
        if value <= 0:
            continue
        length = circumference * (value / total)
        segments.append(
            f'<circle cx="{size/2}" cy="{size/2}" r="{radius}" fill="none" stroke="{color}" '
            f'stroke-width="19" stroke-dasharray="{length:.3f} {circumference - length:.3f}" '
            f'stroke-dashoffset="{-offset:.3f}" transform="rotate(-90 {size/2} {size/2})" '
            f'stroke-linecap="butt">'
            f"{_tooltip(f'{label}: {value:,.2f} ({value / total * 100:.1f}%)')}</circle>"
        )
        offset += length
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}" role="img" '
        f'aria-label="{esc(centre_label)}: {esc(centre_value)}">'
        f'<circle cx="{size/2}" cy="{size/2}" r="{radius}" fill="none" '
        f'stroke="var(--border)" stroke-width="19"/>'
        f"{''.join(segments)}"
        f'<text x="{size/2}" y="{size/2 - 2}" text-anchor="middle" '
        f'style="font-size:21px;font-weight:650;fill:var(--text-primary);'
        f'font-variant-numeric:tabular-nums">{esc(centre_value)}</text>'
        f'<text x="{size/2}" y="{size/2 + 16}" text-anchor="middle" '
        f'style="font-size:10.5px;fill:var(--text-muted);letter-spacing:.06em;'
        f'text-transform:uppercase">{esc(centre_label)}</text>'
        f"</svg>"
    )


def hbars(series: Series, formatter=lambda v: f"{v:,.0f}", width: int = 460) -> str:
    """Horizontal bars with the label and value as text beside each bar."""
    rows = [(label, value, color) for label, value, color in series if value is not None]
    if not rows:
        return '<p class="panel-note">Nothing to chart.</p>'
    peak = max((value for _, value, _ in rows), default=0) or 1
    row_height, gap, label_w, value_w = 26, 10, 170, 66
    bar_w = max(80, width - label_w - value_w - 16)
    height = len(rows) * (row_height + gap)
    parts: List[str] = []
    for index, (label, value, color) in enumerate(rows):
        y = index * (row_height + gap)
        length = max(2.0, bar_w * (value / peak)) if value > 0 else 0
        parts.append(
            f'<text x="0" y="{y + 17}" style="font-size:12.5px;fill:var(--text-secondary)">'
            f"{esc(label)}</text>"
            f'<rect x="{label_w}" y="{y + 3}" width="{bar_w}" height="18" rx="5" '
            f'fill="var(--bg)"/>'
            f'<rect x="{label_w}" y="{y + 3}" width="{length:.2f}" height="18" rx="5" '
            f'fill="{color}">{_tooltip(f"{label}: {formatter(value)}")}</rect>'
            f'<text x="{label_w + bar_w + 10}" y="{y + 17}" '
            f'style="font-size:12.5px;font-weight:600;fill:var(--text-primary);'
            f'font-variant-numeric:tabular-nums">{esc(formatter(value))}</text>'
        )
    return (
        f'<svg width="100%" height="{height}" viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="{esc("; ".join(f"{l} {formatter(v)}" for l, v, _ in rows))}">'
        f"{''.join(parts)}</svg>"
    )


def histogram(
    buckets: Sequence[Tuple[str, int]],
    color: str = "var(--viz-allocated)",
    width: int = 520,
    height: int = 170,
) -> str:
    """A distribution across the run. Not a time series: the run has no history."""
    if not buckets:
        return '<p class="panel-note">Nothing to chart.</p>'
    peak = max((count for _, count in buckets), default=0) or 1
    pad_l, pad_b, pad_t = 34, 30, 10
    plot_w = width - pad_l - 10
    plot_h = height - pad_b - pad_t
    slot = plot_w / len(buckets)
    bar_w = max(6.0, slot * 0.68)
    bars: List[str] = []
    for index, (label, count) in enumerate(buckets):
        bar_h = (count / peak) * plot_h
        x = pad_l + index * slot + (slot - bar_w) / 2
        y = pad_t + plot_h - bar_h
        bars.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{bar_w:.2f}" height="{max(bar_h,1):.2f}" '
            f'rx="4" fill="{color}">{_tooltip(f"{label}: {count} cases")}</rect>'
            f'<text x="{x + bar_w/2:.2f}" y="{height - 10}" text-anchor="middle" '
            f'style="font-size:10px;fill:var(--text-muted)">{esc(label)}</text>'
        )
    gridlines = "".join(
        f'<line x1="{pad_l}" y1="{pad_t + plot_h * f:.1f}" x2="{width - 10}" '
        f'y2="{pad_t + plot_h * f:.1f}" stroke="var(--border)" stroke-width="1"/>'
        for f in (0, 0.5, 1)
    )
    labels = "".join(
        f'<text x="{pad_l - 7}" y="{pad_t + plot_h * f + 4:.1f}" text-anchor="end" '
        f'style="font-size:10px;fill:var(--text-muted);font-variant-numeric:tabular-nums">'
        f"{int(peak * (1 - f))}</text>"
        for f in (0, 0.5, 1)
    )
    return (
        f'<svg width="100%" height="{height}" viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="Distribution across the run">'
        f"{gridlines}{labels}{''.join(bars)}</svg>"
    )


def sparkbar(values: Sequence[float], color: str = "var(--viz-allocated)",
             width: int = 112, height: int = 24) -> str:
    """A compact distribution strip for a KPI card.

    The run is a single batch, so there is no history to trend. This shows the
    spread across cases and is captioned as a distribution, never as a trend.
    """
    if not values:
        return ""
    peak = max(values) or 1
    slot = width / len(values)
    bar_w = max(1.4, slot * 0.72)
    parts = []
    for index, value in enumerate(values):
        if value <= 0:
            # An empty band is drawn as empty. Giving it a minimum height would
            # make nothing look like something.
            continue
        bar_h = max(3.0, (value / peak) * height)
        parts.append(
            f'<rect x="{index * slot:.2f}" y="{height - bar_h:.2f}" '
            f'width="{bar_w:.2f}" height="{bar_h:.2f}" rx="1" fill="{color}" '
            f'opacity="0.85"/>'
        )
    baseline = (
        f'<line x1="0" y1="{height - 0.5}" x2="{width}" y2="{height - 0.5}" '
        f'stroke="var(--border)" stroke-width="1"/>'
    )
    return (
        f'<svg class="kpi-spark" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="Distribution across cases, lowest band on the left">'
        f'{baseline}{"".join(parts)}</svg>'
    )


def stacked_rule(series: Series, width: int = 520, height: int = 14) -> str:
    """One stacked proportion bar, for share-of-total figures."""
    total = sum(max(0.0, v) for _, v, _ in series) or 1
    x = 0.0
    parts: List[str] = []
    for label, value, color in series:
        if value <= 0:
            continue
        w = width * (value / total)
        parts.append(
            f'<rect x="{x:.2f}" y="0" width="{w:.2f}" height="{height}" fill="{color}">'
            f"{_tooltip(f'{label}: {value:,.2f} ({value / total * 100:.1f}%)')}</rect>"
        )
        x += w
    return (
        f'<svg width="100%" height="{height}" viewBox="0 0 {width} {height}" '
        f'style="border-radius:{height//2}px;overflow:hidden;display:block" role="img" '
        f'aria-label="{esc("; ".join(f"{l} {v:,.0f}" for l, v, _ in series))}">'
        f'<rect width="{width}" height="{height}" fill="var(--bg)"/>{"".join(parts)}</svg>'
    )
