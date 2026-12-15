"""Build every PDF in the repo and keep a Markdown copy of each.

    python build/build.py            # everything
    python build/build.py pocs       # only POC PDFs
    python build/build.py guides     # only guide PDFs (+ their generated .md)

Guides (docs/guides/*.md) are GENERATED from the Python builders in build/ -> edit the builders.
POCs  (docs/pocs/*.md)   ARE the source -> edit the Markdown; code blocks between
      <!-- include: path --> ... <!-- /include --> markers are re-synced from the repo files.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown
from pygments.formatters import HtmlFormatter
from pypdf import PdfReader, PdfWriter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import common  # noqa: E402
import doc1_beginner, doc1_architecture, doc2_interview, doc3_playbook  # noqa: E402
import html2md  # noqa: E402

OUT_TMP = HERE / ".out"                       # intermediate HTML (git-ignored)
DOCS_GUIDES, DOCS_POCS = ROOT / "docs" / "guides", ROOT / "docs" / "pocs"
PDF_GUIDES, PDF_POCS = ROOT / "pdf" / "guides", ROOT / "pdf" / "pocs"

GUIDES = [  # (file stem, builder, include in combined guide)
    ("01-architecture-flow-and-role", doc1_beginner.build, True),
    ("02-interview-questions-and-answers", doc2_interview.build, True),
    ("03-hands-on-poc-playbook", doc3_playbook.build, True),
    ("04-architecture-advanced-reference", doc1_architecture.build, False),
]
BROWSERS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe"]
LANG_BY_EXT = {".py": "python", ".sql": "sql", ".ps1": "powershell", ".json": "json", ".ini": "ini"}


# ---------------------------------------------------------------- browser
def print_pdf(html_path: Path, pdf_path: Path, profile: str):
    browser = next((b for b in BROWSERS if Path(b).exists()), None)
    if not browser:
        sys.exit("Edge or Chrome not found")
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={profile}",
                    "--no-pdf-header-footer", "--print-to-pdf-no-header", "--virtual-time-budget=3000",
                    f"--print-to-pdf={pdf_path}", html_path.as_uri()], check=True, capture_output=True, timeout=240)
    return len(PdfReader(pdf_path).pages)


# ---------------------------------------------------------------- guides
def build_guides(profile):
    combined = []
    for stem, fn, combine in GUIDES:
        html = fn()
        hp = OUT_TMP / f"{stem}.html"
        hp.write_text(html, encoding="utf-8")
        pp = PDF_GUIDES / f"{stem}.pdf"
        n = print_pdf(hp, pp, profile)
        html2md.convert(html, DOCS_GUIDES / f"{stem}.md", DOCS_GUIDES / "assets")
        print(f"guide  {stem:<45} {n:>3} pages  + docs/guides/{stem}.md")
        if combine:
            combined.append(pp)
    w = PdfWriter()
    for p in combined:
        w.append(str(p), outline_item=p.stem.replace("-", " ").title())
    out = PDF_GUIDES / "00-complete-guide.pdf"
    with open(out, "wb") as f:
        w.write(f)
    print(f"guide  {'00-complete-guide':<45} {len(PdfReader(out).pages):>3} pages")


# ---------------------------------------------------------------- POCs
INCLUDE_RE = re.compile(r"<!-- include: (?P<path>[^ ]+?) -->\n.*?<!-- /include -->", re.S)


def sync_includes(md_path: Path) -> str:
    text = md_path.read_text(encoding="utf-8")

    def repl(m):
        rel = m.group("path")
        src = (ROOT / rel).read_text(encoding="utf-8").rstrip()
        lang = LANG_BY_EXT.get(Path(rel).suffix, "text")
        return f"<!-- include: {rel} -->\n**File: `{rel}`**\n\n```{lang}\n{src}\n```\n<!-- /include -->"

    new = INCLUDE_RE.sub(repl, text)
    if new != text:
        md_path.write_text(new, encoding="utf-8")
    return new


ALERTS = {"NOTE": ("tip", "Note"), "TIP": ("tip", "Tip"), "IMPORTANT": ("ok", "Important"),
          "WARNING": ("warn", "Warning"), "CAUTION": ("sec", "Caution")}


def md_to_html_body(md_text: str) -> str:
    md_text = re.sub(r"<!-- /?include.*?-->\n?", "", md_text)
    md_text = re.sub(r"^# .+\n", "", md_text, count=1, flags=re.M)      # H1 is shown on the cover
    html = markdown.markdown(md_text, extensions=["tables", "fenced_code", "codehilite", "sane_lists"],
                             extension_configs={"codehilite": {"guess_lang": False, "css_class": "codehilite"}})

    def alert(m):
        kind, title = ALERTS[m.group(1)]
        return f'<div class="callout {kind}"><div class="t">{title}</div><p>{m.group(2)}</div>'
    html = re.sub(r"<blockquote>\s*<p>\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(.*?)</blockquote>", alert, html, flags=re.S)
    html = re.sub(r"<blockquote>", '<div class="callout tip"><div class="t">Requirement</div>', html)
    html = html.replace("</blockquote>", "</div>")
    html = html.replace("<li>[ ] ", '<li class="task">☐ ').replace("<li>[x] ", '<li class="task">☑ ')
    return html


def pygments_css():
    try:
        return HtmlFormatter(style="github-dark").get_style_defs(".codehilite")
    except Exception:
        return HtmlFormatter(style="monokai").get_style_defs(".codehilite")


POC_EXTRA_CSS = """
.codehilite{background:#0f1b2d!important;border-radius:2mm;margin:2mm 0 3mm;border-left:3px solid #F2C811;page-break-inside:auto}
.codehilite pre{background:transparent!important;border:0;margin:0;padding:3mm 4mm;page-break-inside:auto;color:#e3ecf7}
.codehilite pre span{background:transparent!important}
.codehilite code,pre code{background:transparent!important;padding:0;border-radius:0;color:inherit;font-size:inherit}
pre{page-break-inside:auto}
h2{margin-top:7mm}
table td code,table th code{word-break:break-word}
.codehilite pre{white-space:pre-wrap;word-break:break-word}
li.task{list-style:none;margin-left:-4mm}
"""


def build_pocs(profile):
    css_extra = pygments_css() + POC_EXTRA_CSS
    for md_path in sorted(DOCS_POCS.glob("POC-*.md")):
        md_text = sync_includes(md_path)
        h1 = re.search(r"^# (.+)$", md_text, re.M).group(1)
        num, _, title = h1.partition(": ")
        meta = re.search(r"^\| Level.*\n\|[-| ]+\|\n(\|.*\|)", md_text, re.M)
        chips = [c.strip() for c in meta.group(1).strip("|").split("|")][:2] if meta else []
        cov = common.cover(f"Power BI Developer Guide · Hands-on {num}", title,
                           "Detailed technical guide: step-by-step build, code, validation, troubleshooting and interview questions.",
                           [f"Level: {chips[0]}", f"Time: {chips[1]}"] if len(chips) == 2 else [],
                           "Hands-on learning portfolio · <b>Edition: December 2026</b>")
        html = common.page(f"{num} {title}", f"{num} · {title}", cov, md_to_html_body(md_text))
        html = html.replace("</style>", css_extra + "</style>", 1)
        hp = OUT_TMP / f"{md_path.stem}.html"
        hp.write_text(html, encoding="utf-8")
        n = print_pdf(hp, PDF_POCS / f"{md_path.stem}.pdf", profile)
        print(f"poc    {md_path.stem:<45} {n:>3} pages")


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    OUT_TMP.mkdir(exist_ok=True)
    (ROOT / "prompts").mkdir(exist_ok=True)
    shutil.copy(HERE / "master_prompt.txt", ROOT / "prompts" / "master_prompt.txt")
    profile = tempfile.mkdtemp(prefix="pbi-guide-")
    try:
        if what in ("all", "guides"):
            build_guides(profile)
        if what in ("all", "pocs"):
            build_pocs(profile)
    finally:
        shutil.rmtree(profile, ignore_errors=True)


if __name__ == "__main__":
    main()
