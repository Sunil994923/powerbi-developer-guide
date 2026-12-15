"""Shared styling + HTML/SVG helpers for the Power BI Developer Guide PDFs."""
import html as _html

CSS = r"""
:root{
  --ink:#1b2430; --muted:#5b6675; --brand:#0f3d6e; --brand2:#1f6fb2; --accent:#F2C811;
  --teal:#0e7c86; --line:#e2e7ef; --soft:#f5f7fb; --warn:#b54708; --warnbg:#fff4e5;
  --sec:#9b1c31; --secbg:#fdecef; --ok:#1e7b46; --okbg:#e8f6ee;
}
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:#fff;color:var(--ink);
  font-family:"Segoe UI",Calibri,Arial,sans-serif;font-size:10pt;line-height:1.5;
  -webkit-print-color-adjust:exact;print-color-adjust:exact}
@page{size:A4;margin:17mm 15mm 17mm 15mm;
  @bottom-left{content:"__FOOTER__";font:8pt "Segoe UI";color:#8a94a6}
  @bottom-right{content:"Page " counter(page) " of " counter(pages);font:8pt "Segoe UI";color:#8a94a6}}
@page :first{margin:0;@bottom-left{content:none}@bottom-right{content:none}}

/* ---------- cover ---------- */
.cover{width:210mm;height:297mm;position:relative;overflow:hidden;color:#fff;
  background:linear-gradient(155deg,#0b2a4d 0%,#0f3d6e 45%,#14588f 100%);
  padding:30mm 22mm;page-break-after:always}
.cover .bar{position:absolute;left:0;top:0;width:9mm;height:100%;background:var(--accent)}
.cover .grid{position:absolute;right:-12mm;bottom:-20mm;opacity:.13;width:110mm;height:110mm}
.cover .kicker{letter-spacing:.25em;text-transform:uppercase;font-size:9pt;color:var(--accent);font-weight:600}
.cover h1{font-size:34pt;line-height:1.1;margin:8mm 0 5mm;font-weight:700}
.cover .sub{font-size:13pt;color:#d6e4f5;max-width:150mm}
.cover .chips{margin-top:12mm;display:flex;flex-wrap:wrap;gap:3mm}
.cover .chip{border:1px solid rgba(255,255,255,.35);border-radius:20px;padding:1.5mm 4mm;font-size:9pt;color:#eaf2fb}
.cover .meta{position:absolute;left:22mm;bottom:22mm;font-size:9pt;color:#b8cbe2}
.cover .meta b{color:#fff}

/* ---------- typography ---------- */
h2{font-size:17pt;color:var(--brand);margin:0 0 3mm;padding-bottom:2mm;border-bottom:2px solid var(--line);
  display:flex;align-items:center;gap:3mm;page-break-after:avoid}
h2 .num{display:inline-flex;align-items:center;justify-content:center;min-width:9mm;height:9mm;border-radius:2mm;
  background:var(--brand);color:var(--accent);font-size:11pt;font-weight:700;padding:0 2mm}
h3{font-size:12pt;color:var(--brand2);margin:5mm 0 2mm;page-break-after:avoid}
h4{font-size:10.5pt;margin:3mm 0 1mm;color:var(--ink);page-break-after:avoid}
p{margin:0 0 2.5mm}
.lead{font-size:11pt;color:#334155;margin-bottom:4mm}
.muted{color:var(--muted)}
.small{font-size:8.5pt}
section.sec{margin-bottom:8mm}
section.sec.break{page-break-before:always}
ul,ol{margin:0 0 3mm;padding-left:5.5mm} li{margin:.6mm 0}
code{font-family:Consolas,"Cascadia Mono",monospace;font-size:8.8pt;background:#eef2f8;padding:0 1mm;border-radius:1mm}
pre{font-family:Consolas,"Cascadia Mono",monospace;font-size:8.4pt;line-height:1.45;background:#0f1b2d;color:#e3ecf7;
  padding:3mm 4mm;border-radius:2mm;white-space:pre-wrap;word-break:break-word;margin:2mm 0 3mm;page-break-inside:avoid;
  border-left:3px solid var(--accent)}
pre.light{background:var(--soft);color:var(--ink);border-left-color:var(--brand2)}

/* ---------- tables ---------- */
table{width:100%;border-collapse:collapse;margin:2mm 0 4mm;font-size:9pt;page-break-inside:auto}
thead{display:table-header-group}
tr{page-break-inside:avoid}
th{background:var(--brand);color:#fff;text-align:left;padding:2mm 2.5mm;font-weight:600}
td{padding:1.8mm 2.5mm;border-bottom:1px solid var(--line);vertical-align:top}
tbody tr:nth-child(even) td{background:#f8fafd}
td b{color:var(--brand)}

/* ---------- cards & callouts ---------- */
.cards{display:grid;grid-template-columns:repeat(var(--cols,3),1fr);gap:3mm;margin:2mm 0 4mm}
.card{border:1px solid var(--line);border-radius:2.5mm;padding:3mm 3.5mm;background:#fff;page-break-inside:avoid;
  border-top:3px solid var(--c,var(--brand2))}
.card h4{margin:0 0 1.5mm;color:var(--c,var(--brand2))}
.card ul{margin:0;padding-left:4.5mm} .card p{margin:0}
.callout{border-radius:2mm;padding:3mm 4mm;margin:3mm 0 4mm;page-break-inside:avoid;border-left:4px solid}
.callout .t{font-weight:700;margin-bottom:1mm}
.callout.tip{background:#eaf3fc;border-color:var(--brand2)} .callout.tip .t{color:var(--brand2)}
.callout.warn{background:var(--warnbg);border-color:#f79009} .callout.warn .t{color:var(--warn)}
.callout.sec{background:var(--secbg);border-color:var(--sec)} .callout.sec .t{color:var(--sec)}
.callout.ok{background:var(--okbg);border-color:var(--ok)} .callout.ok .t{color:var(--ok)}
.figure{border:1px solid var(--line);border-radius:2.5mm;padding:3mm;margin:2mm 0 2mm;page-break-inside:avoid;background:#fff}
.caption{font-size:8.5pt;color:var(--muted);text-align:center;margin:1mm 0 4mm}

/* ---------- TOC ---------- */
.toc{columns:2;column-gap:8mm;margin:2mm 0 4mm}
.toc div{break-inside:avoid;padding:1.5mm 0;border-bottom:1px dotted #cfd6e2;font-size:9.5pt}
.toc span{display:inline-block;min-width:8mm;font-weight:700;color:var(--brand2)}

/* ---------- Q&A ---------- */
.qa{border:1px solid var(--line);border-radius:2.5mm;margin:0 0 3mm;page-break-inside:avoid;overflow:hidden}
.qa .q{display:flex;gap:2.5mm;align-items:flex-start;background:var(--soft);padding:2.2mm 3mm;font-weight:600;color:var(--ink)}
.qa .n{flex:none;background:var(--brand);color:#fff;border-radius:1.5mm;font-size:8pt;padding:.4mm 1.8mm;margin-top:.4mm}
.qa .a{padding:2.2mm 3.5mm 2.5mm}
.qa .a p:last-child,.qa .a ul:last-child{margin-bottom:0}
.tag{flex:none;margin-left:auto;font-size:7.5pt;font-weight:700;letter-spacing:.04em;text-transform:uppercase;
  border-radius:10px;padding:.4mm 2.2mm;margin-top:.4mm}
.tag.T{background:#e0ecfa;color:#1f5fa0} .tag.S{background:#e3f5ef;color:#14704f}
.tag.N{background:#fff0dc;color:#a24f00} .tag.X{background:#fde3e8;color:#9b1c31}
.legend{display:flex;gap:3mm;flex-wrap:wrap;margin:1mm 0 4mm}
.legend .tag{margin:0}
.poc{border:1px solid var(--line);border-radius:2.5mm;margin:0 0 4mm;page-break-inside:avoid;overflow:hidden}
.poc .hd{display:flex;align-items:center;gap:3mm;background:linear-gradient(90deg,#0f3d6e,#1f6fb2);color:#fff;padding:2.5mm 3.5mm}
.poc .hd .id{background:var(--accent);color:#0f3d6e;font-weight:800;border-radius:1.5mm;padding:.5mm 2mm;font-size:9pt}
.poc .hd .lvl{margin-left:auto;font-size:8pt;opacity:.9}
.poc .bd{padding:3mm 3.5mm;display:grid;grid-template-columns:1fr 1fr;gap:2mm 6mm}
.poc .bd h4{margin:0 0 .8mm;font-size:9pt;color:var(--brand2);text-transform:uppercase;letter-spacing:.04em}
.poc .bd .full{grid-column:1/-1}
.poc ul{margin:0;padding-left:4.5mm}
"""

COVER_GRID = """<svg class="grid" width="160mm" height="160mm" viewBox="0 0 200 200">
<g fill="#fff">""" + "".join(
    f'<rect x="{10+i*38}" y="{200-h}" width="26" height="{h}" rx="3"/>'
    for i, h in enumerate([60, 95, 75, 140, 180])) + """</g></svg>"""


def page(title, footer, cover_html, body_html):
    css = CSS.replace("__FOOTER__", footer)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>
<style>{css}</style></head><body>{cover_html}{body_html}</body></html>"""


def cover(kicker, title, sub, chips, meta):
    chips_html = "".join(f'<span class="chip">{c}</span>' for c in chips)
    return f"""<div class="cover"><div class="bar"></div>{COVER_GRID}
<div class="kicker">{kicker}</div><h1>{title}</h1><div class="sub">{sub}</div>
<div class="chips">{chips_html}</div><div class="meta">{meta}</div></div>"""


def sec(num, title, body, brk=False):
    cls = "sec break" if brk else "sec"
    return f'<section class="{cls}"><h2><span class="num">{num}</span>{title}</h2>{body}</section>'


def tbl(headers, rows):
    th = "".join(f"<th>{h}</th>" for h in headers)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>"


def callout(kind, title, body):
    return f'<div class="callout {kind}"><div class="t">{title}</div>{body}</div>'


def cards(items, cols=3):
    out = []
    for it in items:
        title, body = it[0], it[1]
        color = it[2] if len(it) > 2 else "#1f6fb2"
        out.append(f'<div class="card" style="--c:{color}"><h4>{title}</h4>{body}</div>')
    return f'<div class="cards" style="--cols:{cols}">' + "".join(out) + "</div>"


def ul(items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def code(s, light=False):
    cls = ' class="light"' if light else ""
    return f"<pre{cls}>{_html.escape(s.strip(chr(10)))}</pre>"


def figure(svg, caption):
    return f'<div class="figure">{svg}</div><div class="caption">{caption}</div>'


# ---------------- SVG helpers ----------------
FONT = 'font-family="Segoe UI,Arial,sans-serif"'


def svg_box(x, y, w, h, title, sub="", fill="#fff", stroke="#1f6fb2", tcolor="#1b2430", ts=15, ss=11.5):
    cy = y + h / 2
    if sub:
        t = (f'<text x="{x+w/2}" y="{cy-4}" text-anchor="middle" font-size="{ts}" font-weight="600" fill="{tcolor}" {FONT}>{title}</text>'
             f'<text x="{x+w/2}" y="{cy+14}" text-anchor="middle" font-size="{ss}" fill="#5b6675" {FONT}>{sub}</text>')
    else:
        t = f'<text x="{x+w/2}" y="{cy+5}" text-anchor="middle" font-size="{ts}" font-weight="600" fill="{tcolor}" {FONT}>{title}</text>'
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>{t}'


def svg_arrow(x1, y1, x2, y2, color="#5b6675", label="", dashed=False, lx=None, ly=None):
    d = ' stroke-dasharray="6 5"' if dashed else ""
    a = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="2.2"{d} marker-end="url(#ah)"/>'
    if label:
        lx = lx if lx is not None else (x1 + x2) / 2 + 10
        ly = ly if ly is not None else (y1 + y2) / 2 + 4
        a += f'<text x="{lx}" y="{ly}" font-size="12" font-style="italic" fill="{color}" {FONT}>{label}</text>'
    return a


SVG_DEFS = """<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
<path d="M0,0 L10,5 L0,10 z" fill="#5b6675"/></marker></defs>"""
