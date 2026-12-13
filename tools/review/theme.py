"""Design tokens and the shared shell for the CampaignPilot review UI.

One source of truth for colour, spacing, radius and type. Every surface reads
these variables; no view hardcodes a hex value.

Contrast notes, measured against the surface each token is used on:

* ``--text-primary`` #102A22 on white: 15.6:1
* ``--text-secondary`` #475569 on white: 7.6:1
* ``--text-muted`` #64748B on white: 4.8:1, which clears AA for body text
* ``--green-primary`` #047857 on white: 4.9:1, and white on it: 4.9:1
* ``--orange-dark`` #C2410C on white: 5.4:1, and white on it: 5.4:1

Two palette colours do not clear a text threshold and are therefore never used
for text or for an icon that carries meaning on its own:

* ``--orange-primary`` #F97316 on white is 2.9:1. Used for chart fills, borders
  and indicator dots only, always next to a text label.
* ``--green-emerald`` #10B981 on white is 2.3:1. Used for chart fills and for
  decorative icon accents that sit beside their own text label. Where an icon
  must carry meaning alone it is drawn in ``--green-primary``.
"""

from __future__ import annotations

import html
from typing import Iterable, Optional, Sequence, Tuple

TOKENS = """
:root{
  color-scheme: light;

  /* Primary */
  --green-primary:#047857;
  --green-dark:#064E3B;
  --green-emerald:#10B981;
  --green-light:#ECFDF5;
  --green-border:#A7F3D0;

  /* Accent */
  --orange-primary:#F97316;
  --orange-dark:#C2410C;
  --orange-light:#FFF7ED;
  --orange-border:#FED7AA;

  /* Surfaces */
  --bg:#F8FAF9;
  --surface:#FFFFFF;
  --sidebar:#FFFFFF;
  --surface-hover:#F0FDF4;

  /* Type */
  --text-primary:#102A22;
  --text-secondary:#475569;
  --text-muted:#64748B;
  --border:#E2E8E5;

  /* Data visualisation */
  --viz-allocated:#047857;
  --viz-unallocated:#F97316;
  --viz-confirmed:#10B981;
  --viz-projected:#6EE7B7;
  --viz-pending:#94A3B8;
  --viz-violation:#DC2626;

  /* Spacing, on an 8px system */
  --s1:4px; --s2:8px; --s3:12px; --s4:16px; --s5:24px; --s6:32px; --s7:48px;

  /* Radius */
  --r-sm:8px; --r-md:12px; --r-lg:16px; --r-pill:999px;

  /* Elevation */
  --shadow-sm:0 1px 2px rgba(16,42,34,.05);
  --shadow-md:0 1px 3px rgba(16,42,34,.07), 0 4px 12px rgba(16,42,34,.04);

  /* Motion */
  --t-fast:150ms cubic-bezier(.4,0,.2,1);
  --t-base:200ms cubic-bezier(.4,0,.2,1);

  /* Type stack: Inter or Geist when installed, otherwise the platform UI face.
     No webfont is fetched, so the viewer works offline. */
  --font:"Inter","Geist","Inter var",system-ui,-apple-system,"Segoe UI Variable Text",
         "Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
  --mono:"Geist Mono","JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
}

*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{
  margin:0;background:var(--bg);color:var(--text-primary);
  font-family:var(--font);font-size:14px;line-height:1.55;
  font-feature-settings:"cv05" 1,"ss01" 1;
  -webkit-font-smoothing:antialiased;
}
a{color:var(--green-primary);text-decoration:none;transition:color var(--t-fast)}
a:hover{color:var(--green-dark);text-decoration:underline}
:focus-visible{outline:2px solid var(--green-primary);outline-offset:2px;border-radius:4px}
.num,td.num,th.num{text-align:right;font-variant-numeric:tabular-nums lining-nums}
.mono,code{font-family:var(--mono);font-size:.92em}
.visually-hidden{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);
  white-space:nowrap}

/* ---------------------------------------------------------------- layout */
.app{display:grid;grid-template-columns:248px 1fr;min-height:100vh}
.sidebar{
  background:var(--sidebar);border-right:1px solid var(--border);
  padding:var(--s5) var(--s3);position:sticky;top:0;height:100vh;overflow-y:auto;
  display:flex;flex-direction:column;gap:var(--s5);
}
.brand{display:flex;align-items:center;gap:var(--s3);padding:0 var(--s3)}
.brand-mark{
  width:34px;height:34px;border-radius:var(--r-sm);background:var(--green-dark);
  display:grid;place-items:center;flex:none;
}
.brand-name{font-weight:650;font-size:15px;color:var(--green-dark);letter-spacing:-.01em;
  line-height:1.2}
.brand-sub{font-size:11px;color:var(--text-muted);letter-spacing:.04em;text-transform:uppercase}
.nav{display:flex;flex-direction:column;gap:2px}
.nav-label{
  font-size:11px;letter-spacing:.07em;text-transform:uppercase;color:var(--text-muted);
  padding:0 var(--s3);margin-bottom:var(--s2);font-weight:600;
}
.nav a{
  display:flex;align-items:center;gap:var(--s3);padding:9px var(--s3);
  border-radius:var(--r-sm);color:var(--text-secondary);font-weight:500;
  transition:background var(--t-fast),color var(--t-fast);
}
.nav a:hover{background:var(--surface-hover);color:var(--green-dark);text-decoration:none}
.nav a[aria-current=page]{background:var(--green-light);color:var(--green-dark);font-weight:600}
.nav a[aria-current=page] svg{color:var(--green-primary)}
.nav svg{color:var(--green-emerald);flex:none}
.nav a:hover svg,.nav a:focus-visible svg{color:var(--green-primary)}
.nav .badge-dot{
  margin-left:auto;width:7px;height:7px;border-radius:var(--r-pill);
  background:var(--orange-primary);flex:none;
}
.sidebar-foot{margin-top:auto;padding:var(--s3);border-top:1px solid var(--border);
  font-size:12px;color:var(--text-muted);display:flex;flex-direction:column;gap:var(--s1)}

.content{min-width:0;display:flex;flex-direction:column}
.topbar{
  background:var(--surface);border-bottom:1px solid var(--border);
  padding:var(--s4) var(--s6);display:flex;align-items:center;gap:var(--s4);flex-wrap:wrap;
}
.page-title{margin:0;font-size:19px;font-weight:650;letter-spacing:-.015em}
.page-sub{color:var(--text-muted);font-size:13px;margin:2px 0 0}
.page{padding:var(--s6);max-width:1320px;width:100%}

@media (max-width:980px){
  .app{grid-template-columns:1fr}
  .sidebar{position:static;height:auto;flex-direction:row;align-items:center;
    gap:var(--s4);overflow-x:auto;border-right:none;border-bottom:1px solid var(--border);
    padding:var(--s3) var(--s4)}
  .brand-sub,.sidebar-foot,.nav-label{display:none}
  .nav{flex-direction:row;gap:var(--s1)}
  .nav a{padding:8px var(--s3);white-space:nowrap}
  .page,.topbar{padding:var(--s4)}
}
@media (max-width:560px){
  /* The label is hidden from sight but kept in the accessibility tree, and the
     icon is darkened to --green-primary because it now carries the meaning on
     its own: #10B981 is 2.3:1 on white and would fail the 3:1 threshold. */
  .nav a span:not(.badge-dot){
    position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);
    white-space:nowrap;
  }
  .nav a{padding:9px 11px}
  .nav svg{color:var(--green-primary)}
}
@media (prefers-reduced-motion:reduce){
  *,*::before,*::after{transition-duration:.01ms!important;animation-duration:.01ms!important}
}

/* ----------------------------------------------------------------- cards */
.card{
  background:var(--surface);border:1px solid var(--border);border-radius:var(--r-lg);
  box-shadow:var(--shadow-sm);
}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(224px,1fr));gap:var(--s4);
  margin-bottom:var(--s5)}
.kpi{padding:var(--s4) var(--s5);display:flex;flex-direction:column;gap:var(--s2)}
.kpi-head{display:flex;align-items:center;gap:var(--s2);color:var(--text-muted);
  font-size:11.5px;font-weight:600;letter-spacing:.06em;text-transform:uppercase}
.kpi-head svg{color:var(--green-emerald);flex:none}
.kpi-value{font-size:27px;font-weight:650;letter-spacing:-.025em;line-height:1.15;
  font-variant-numeric:tabular-nums lining-nums}
.kpi-value.is-green{color:var(--green-primary)}
.kpi-value.is-orange{color:var(--orange-dark)}
.kpi-value.is-muted{color:var(--text-muted);font-size:19px}
.kpi-note{font-size:12.5px;color:var(--text-muted);margin-top:-2px}
.kpi-spark{margin-top:var(--s1)}

/* --------------------------------------------------------------- panels */
.grid-2{display:grid;grid-template-columns:repeat(auto-fit,minmax(380px,1fr));gap:var(--s4)}
.panel{padding:var(--s5);margin-bottom:var(--s4)}
.panel-head{display:flex;align-items:baseline;gap:var(--s3);margin-bottom:var(--s4)}
.panel-title{margin:0;font-size:14.5px;font-weight:650;letter-spacing:-.01em}
.panel-note{font-size:12.5px;color:var(--text-muted);margin:0}
.section-label{
  font-size:11.5px;font-weight:600;letter-spacing:.07em;text-transform:uppercase;
  color:var(--text-muted);margin:var(--s6) 0 var(--s3);
}
.section-label:first-child{margin-top:0}

/* --------------------------------------------------------------- tables */
.table-wrap{overflow-x:auto;border:1px solid var(--border);border-radius:var(--r-lg);
  background:var(--surface);box-shadow:var(--shadow-sm)}
table{width:100%;border-collapse:collapse;font-size:13.5px}
thead th{
  background:var(--bg);color:var(--text-muted);font-size:11.5px;font-weight:600;
  letter-spacing:.06em;text-transform:uppercase;padding:10px var(--s4);text-align:left;
  border-bottom:1px solid var(--border);white-space:nowrap;position:sticky;top:0;
}
thead th a{color:inherit;display:inline-flex;align-items:center;gap:4px}
thead th a:hover{color:var(--green-dark);text-decoration:none}
tbody td{padding:10px var(--s4);border-bottom:1px solid var(--border);vertical-align:top}
tbody tr:last-child td{border-bottom:none}
tbody tr{transition:background var(--t-fast)}
tbody tr:hover{background:var(--surface-hover)}
.empty{padding:var(--s7) var(--s5);text-align:center;color:var(--text-muted)}
.empty svg{color:var(--border);margin-bottom:var(--s3)}

/* --------------------------------------------------------------- badges */
.badge{
  display:inline-flex;align-items:center;gap:5px;padding:2px 9px;border-radius:var(--r-pill);
  font-size:11.5px;font-weight:600;border:1px solid transparent;white-space:nowrap;
}
.badge-approved{background:var(--green-light);color:var(--green-dark);
  border-color:var(--green-border)}
.badge-review{background:var(--orange-light);color:var(--orange-dark);
  border-color:var(--orange-border)}
.badge-rejected{background:#FEF2F2;color:#B42318;border-color:#FECACA}
.badge-neutral{background:var(--bg);color:var(--text-muted);border-color:var(--border)}

/* -------------------------------------------------------------- buttons */
.btn{
  display:inline-flex;align-items:center;gap:var(--s2);padding:8px 15px;
  border-radius:var(--r-sm);font:inherit;font-size:13.5px;font-weight:600;
  border:1px solid transparent;cursor:pointer;
  transition:background var(--t-base),border-color var(--t-base),color var(--t-base);
}
.btn:hover{text-decoration:none}
.btn-primary{background:var(--green-dark);color:#fff}
.btn-primary:hover{background:#053527;color:#fff}
.btn-secondary{background:var(--surface);color:var(--green-primary);
  border-color:var(--green-border)}
.btn-secondary:hover{background:var(--surface-hover);color:var(--green-dark);
  border-color:var(--green-primary)}
.btn-accent{background:var(--orange-dark);color:#fff}
.btn-accent:hover{background:#9A3412;color:#fff}
.btn[aria-disabled=true],.btn:disabled{
  background:var(--bg);color:var(--text-muted);border-color:var(--border);
  cursor:not-allowed;pointer-events:none;
}

/* --------------------------------------------------------------- inputs */
.field{
  background:var(--surface);border:1px solid var(--border);color:var(--text-primary);
  border-radius:var(--r-sm);padding:8px var(--s3);font:inherit;font-size:13.5px;
  transition:border-color var(--t-fast),box-shadow var(--t-fast);
}
.field::placeholder{color:var(--text-muted)}
.field:hover{border-color:var(--green-border)}
.field:focus{outline:none;border-color:var(--green-primary);
  box-shadow:0 0 0 3px rgba(4,120,87,.12)}
.toolbar{display:flex;gap:var(--s3);align-items:center;flex-wrap:wrap;
  margin-bottom:var(--s4)}
.toolbar .spacer{margin-left:auto}
.result-count{font-size:13px;color:var(--text-muted);font-variant-numeric:tabular-nums}

/* ------------------------------------------------------------ pagination */
.pager{display:flex;gap:var(--s2);align-items:center;justify-content:flex-end;
  margin-top:var(--s4);flex-wrap:wrap}
.pager .page-of{font-size:13px;color:var(--text-muted);margin-right:var(--s2);
  font-variant-numeric:tabular-nums}

/* ------------------------------------------------------- maths container */
.formula{
  background:var(--green-light);border:1px solid var(--green-border);
  border-radius:var(--r-md);padding:var(--s4) var(--s5);margin:var(--s3) 0;
}
.formula-name{font-size:11.5px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;
  color:var(--green-dark);margin-bottom:var(--s2)}
.formula-body{font-family:var(--mono);font-size:13.5px;color:var(--text-primary);
  line-height:1.9;overflow-x:auto}
.formula-body em{color:var(--text-secondary);font-style:normal}
.formula-result{color:var(--green-dark);font-weight:650}

/* --------------------------------------------------------------- callout */
.callout{
  background:var(--orange-light);border:1px solid var(--orange-border);
  border-left:3px solid var(--orange-dark);border-radius:var(--r-md);
  padding:var(--s3) var(--s4);margin:var(--s3) 0;display:flex;gap:var(--s3);
  font-size:13.5px;color:var(--text-primary);
}
.callout svg{color:var(--orange-dark);flex:none;margin-top:2px}
.callout-title{font-weight:650;color:var(--orange-dark)}

/* -------------------------------------------------------------- timeline */
.timeline{list-style:none;margin:0;padding:0;position:relative}
.timeline::before{content:"";position:absolute;left:11px;top:14px;bottom:14px;width:2px;
  background:var(--border)}
.timeline li{position:relative;padding:0 0 var(--s4) var(--s6);min-height:28px}
.timeline li:last-child{padding-bottom:0}
.timeline .dot{
  position:absolute;left:0;top:2px;width:24px;height:24px;border-radius:var(--r-pill);
  background:var(--green-light);border:1px solid var(--green-border);
  display:grid;place-items:center;color:var(--green-primary);
}
.timeline .step{font-weight:600;font-size:13.5px}
.timeline .detail{color:var(--text-secondary);font-size:13px}

/* -------------------------------------------------------------- key/value */
.kv{display:grid;grid-template-columns:minmax(140px,auto) 1fr;gap:var(--s2) var(--s5);
  font-size:13.5px;margin:0}
.kv dt{color:var(--text-muted)}
.kv dd{margin:0;color:var(--text-primary)}

/* ----------------------------------------------------------------- code */
pre.json{
  margin:0;background:var(--bg);border:1px solid var(--border);border-radius:var(--r-md);
  padding:var(--s4);font-family:var(--mono);font-size:12.5px;line-height:1.6;
  white-space:pre-wrap;word-break:break-word;max-height:460px;overflow:auto;
}

/* ---------------------------------------------------------------- legend */
.legend{display:flex;flex-wrap:wrap;gap:var(--s3) var(--s5);font-size:12.5px;
  color:var(--text-secondary);margin-top:var(--s4)}
.legend span{display:inline-flex;align-items:center;gap:7px}
.swatch{width:10px;height:10px;border-radius:3px;flex:none}

/* ----------------------------------------------------------------- prose */
.prose{font-size:14px;line-height:1.65;color:var(--text-primary)}
.prose h1{font-size:20px;font-weight:650;margin:0 0 var(--s4);letter-spacing:-.015em}
.prose h2{font-size:16px;font-weight:650;margin:var(--s6) 0 var(--s3)}
.prose h3{font-size:14px;font-weight:650;margin:var(--s5) 0 var(--s2)}
.prose p{margin:0 0 var(--s3)}
.prose ul{margin:0 0 var(--s4);padding-left:var(--s5)}
.prose li{margin-bottom:var(--s1)}
.prose code{background:var(--green-light);border:1px solid var(--green-border);
  padding:1px 5px;border-radius:5px;color:var(--green-dark)}
.prose .table-wrap{margin:var(--s3) 0 var(--s5)}
.prose strong{font-weight:650}
"""

# Lucide icon paths, stroke width 1.75, inlined so the viewer needs no network
# and no dependency. Lucide is ISC licensed.
ICONS = {
    "gauge": '<path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/>',
    "table": '<path d="M12 3v18"/><rect width="18" height="18" x="3" y="3" rx="2"/>'
             '<path d="M3 9h18"/><path d="M3 15h18"/>',
    "shield": '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6'
              'a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5'
              'a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
    "coins": '<circle cx="8" cy="8" r="6"/><path d="M18.09 10.37A6 6 0 1 1 10.34 18"/>'
             '<path d="M7 6h1v4"/><path d="m16.71 13.88.7.71-2.82 2.82"/>',
    "wallet": '<path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3'
              'a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/>'
              '<path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/>'
              '<circle cx="12" cy="12" r="2"/>',
    "trending": '<path d="M16 7h6v6"/><path d="m22 7-8.5 8.5-5-5L2 17"/>',
    "megaphone": '<path d="m3 11 18-5v12L3 14v-3z"/>'
                 '<path d="M11.6 16.8a3 3 0 1 1-5.8-1.6"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "circle-check": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "cpu": '<path d="M12 20v2"/><path d="M12 2v2"/><path d="M17 20v2"/><path d="M17 2v2"/>'
           '<path d="M2 12h2"/><path d="M2 17h2"/><path d="M2 7h2"/><path d="M20 12h2"/>'
           '<path d="M20 17h2"/><path d="M20 7h2"/><path d="M7 20v2"/><path d="M7 2v2"/>'
           '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="8" y="8" width="8" '
           'height="8" rx="1"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 '
             '1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/>'
                '<path d="M3 5v14a9 3 0 0 0 18 0V5"/><path d="M3 12a9 3 0 0 0 18 0"/>',
    "sigma": '<path d="M18 7V5a1 1 0 0 0-1-1H6.5a.5.5 0 0 0-.4.8l4.5 6a2 2 0 0 1 0 2.4'
             'l-4.5 6a.5.5 0 0 0 .4.8H17a1 1 0 0 0 1-1v-2"/>',
    "sliders": '<path d="M4 21v-7"/><path d="M4 10V3"/><path d="M12 21v-9"/>'
               '<path d="M12 8V3"/><path d="M20 21v-5"/><path d="M20 12V3"/>'
               '<path d="M1 14h6"/><path d="M9 8h6"/><path d="M17 16h6"/>',
    "lock": '<rect width="18" height="11" x="3" y="11" rx="2"/>'
            '<path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    "image": '<rect width="18" height="18" x="3" y="3" rx="2"/><circle cx="9" cy="9" r="2"/>'
             '<path d="m21 15-3.1-3.1a2 2 0 0 0-2.8 0L6 21"/>',
    "split": '<path d="M16 3h5v5"/><path d="M8 3H3v5"/><path d="M12 22v-8.3a4 4 0 0 0-1.17-2.83'
             'L3 3"/><path d="m15 9 6-6"/>',
    "file": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/>'
            '<path d="M14 2v4a2 2 0 0 0 2 2h4"/>',
    "list": '<path d="M3 5h.01"/><path d="M3 12h.01"/><path d="M3 19h.01"/><path d="M8 5h13"/>'
            '<path d="M8 12h13"/><path d="M8 19h13"/>',
    "arrow-left": '<path d="m12 19-7-7 7-7"/><path d="M19 12H5"/>',
    "arrow-up": '<path d="m5 12 7-7 7 7"/><path d="M12 19V5"/>',
    "arrow-down": '<path d="M12 5v14"/><path d="m19 12-7 7-7-7"/>',
    "inbox": '<path d="M22 12h-6l-2 3h-4l-2-3H2"/>'
             '<path d="M5.45 5.11 2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89'
             'A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>',
    "leaf": '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 '
            '10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/>',
}


def icon(name: str, size: int = 16, cls: str = "") -> str:
    """One Lucide glyph, decorative by default: labels carry the meaning."""
    body = ICONS.get(name, "")
    class_attr = f' class="{cls}"' if cls else ""
    return (
        f'<svg{class_attr} width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true" focusable="false">{body}</svg>'
    )


def esc(value) -> str:
    return html.escape("" if value is None else str(value))


NAV: Sequence[Tuple[str, str, str, str]] = (
    ("/", "Overview", "gauge", "overview"),
    ("/cases", "Allocations", "table", "cases"),
    ("/evaluation", "Evaluation", "shield", "evaluation"),
    ("/usage", "Usage & cost", "cpu", "usage"),
)


def shell(
    title: str,
    heading: str,
    subheading: str,
    body: str,
    active: str,
    actions: str = "",
    alerts: Optional[Iterable[str]] = None,
) -> bytes:
    """The page frame: sidebar, topbar and content."""
    flagged = set(alerts or ())
    links = []
    for href, label, glyph, key in NAV:
        current = ' aria-current="page"' if key == active else ""
        dot = (
            '<span class="badge-dot" title="Needs attention"></span>'
            f'<span class="visually-hidden">needs attention</span>'
            if key in flagged
            else ""
        )
        links.append(
            f'<a href="{href}"{current} title="{label}">'
            f'{icon(glyph, 17)}<span>{label}</span>{dot}</a>'
        )

    document = f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} &middot; CampaignPilot</title>
<style>{TOKENS}</style>
</head><body>
<a class="visually-hidden" href="#main">Skip to content</a>
<div class="app">
  <aside class="sidebar">
    <div class="brand">
      <span class="brand-mark">{icon('leaf', 19, 'brand-icon')}</span>
      <span>
        <span class="brand-name">CampaignPilot</span><br>
        <span class="brand-sub">Run review</span>
      </span>
    </div>
    <nav class="nav" aria-label="Sections">
      <p class="nav-label">Analysis</p>
      {''.join(links)}
    </nav>
    <div class="sidebar-foot">
      <span>Read-only viewer</span>
      <span>Development aid, not submitted</span>
    </div>
  </aside>
  <div class="content">
    <header class="topbar">
      <div>
        <h1 class="page-title">{esc(heading)}</h1>
        <p class="page-sub">{subheading}</p>
      </div>
      <div class="spacer" style="margin-left:auto">{actions}</div>
    </header>
    <main class="page" id="main">{body}</main>
  </div>
</div>
</body></html>"""
    return document.encode("utf-8")
