"""Convert the HTML produced by the guide builders (doc1..doc4) into GitHub-flavoured Markdown.

Handles only the tag/class vocabulary used in common.py. Inline <svg> figures are written to
separate .svg files (GitHub does not render inline SVG) and referenced as images.
"""
import re
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

VOID = {"br", "img", "meta", "link", "hr", "input"}


class Node:
    def __init__(self, tag, attrs=None, parent=None):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs or {}), parent, []

    @property
    def cls(self):
        return self.attrs.get("class", "").split()


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root")
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def find(node, pred):
    for c in node.children:
        if isinstance(c, Node):
            if pred(c):
                return c
            r = find(c, pred)
            if r:
                return r
    return None


def text_of(node):
    return "".join(c if isinstance(c, str) else text_of(c) for c in node.children)


class Converter:
    def __init__(self, asset_dir: Path, asset_prefix: str, stem: str):
        self.asset_dir, self.asset_prefix, self.stem = asset_dir, asset_prefix, stem
        self.svgs = []

    # ---------- inline ----------
    def inline(self, node, in_table=False):
        out = []
        for c in node.children:
            if isinstance(c, str):
                out.append(re.sub(r"\s+", " ", c))
                continue
            t = c.tag
            inner = self.inline(c, in_table)
            if t in ("b", "strong"):
                out.append(f"**{inner.strip()}**" if inner.strip() else "")
            elif t in ("i", "em"):
                out.append(f"*{inner.strip()}*" if inner.strip() else "")
            elif t == "code":
                out.append(f"`{text_of(c)}`")
            elif t == "br":
                out.append("<br>" if in_table else "  \n")
            elif t == "a":
                out.append(f"[{inner}]({c.attrs.get('href', '')})")
            elif t == "span" and "tag" in c.cls:
                out.append(f" `{inner.strip()}`")
            elif t in ("ul", "ol") and in_table:
                out.append("<br>".join("• " + self.inline(li, True).strip() for li in c.children if isinstance(li, Node)))
            elif t == "img" and "data-svg" in c.attrs:
                out.append(self.svg_ref(int(c.attrs["data-svg"])))
            else:
                out.append(inner)
        s = "".join(out)
        return s.replace("|", "\\|") if in_table else s

    def svg_ref(self, i):
        name = f"{self.stem}-fig{i+1}.svg"
        return f"![Figure {i+1}]({self.asset_prefix}{name})"

    # ---------- blocks ----------
    def block(self, node, depth=0):
        out = []
        for c in node.children:
            if isinstance(c, str):
                if c.strip():
                    out.append(re.sub(r"\s+", " ", c).strip() + "\n\n")
                continue
            out.append(self.element(c, depth))
        return "".join(out)

    def element(self, c, depth):
        t, cls = c.tag, c.cls
        if t in ("style", "head", "title", "script"):
            return ""
        if t == "div" and "cover" in cls:
            k = find(c, lambda n: "kicker" in n.cls)
            h1 = find(c, lambda n: n.tag == "h1")
            sub = find(c, lambda n: "sub" in n.cls)
            chips = [self.inline(n).strip() for n in c.children if isinstance(n, Node) and "chips" in n.cls
                     for n in n.children if isinstance(n, Node)]
            title = self.inline(h1).replace("  \n", " ").strip()
            s = f"# {title}\n\n"
            if k:
                s += f"*{self.inline(k).strip()}*\n\n"
            if sub:
                s += f"{self.inline(sub).strip()}\n\n"
            if chips:
                s += " · ".join(f"`{x}`" for x in chips) + "\n\n"
            return s + "---\n\n"
        if t == "h2":
            num = find(c, lambda n: "num" in n.cls)
            title = "".join(x if isinstance(x, str) else ("" if "num" in x.cls else self.inline(x)) for x in c.children).strip()
            n = text_of(num).strip() if num else ""
            return f"## {n + '. ' if n else ''}{title}\n\n"
        if t in ("h3", "h4", "h5"):
            return "#" * int(t[1]) + " " + self.inline(c).strip() + "\n\n"
        if t == "p":
            s = self.inline(c).strip()
            return s + "\n\n" if s else ""
        if t in ("ul", "ol"):
            return self.list_(c, depth) + "\n"
        if t == "pre":
            return "```\n" + unescape(text_of(c)).rstrip() + "\n```\n\n"
        if t == "table":
            return self.table(c)
        if t == "img" and "data-svg" in c.attrs:
            return self.svg_ref(int(c.attrs["data-svg"])) + "\n\n"
        if t == "div":
            if "callout" in cls:
                ttl = find(c, lambda n: "t" in n.cls)
                body = Node("div")
                body.children = [x for x in c.children if x is not ttl]
                inner = self.block(body).strip()
                lines = [f"**{self.inline(ttl).strip()}**", ""] + inner.splitlines()
                return "\n".join("> " + l if l else ">" for l in lines) + "\n\n"
            if "caption" in cls:
                return f"*{self.inline(c).strip()}*\n\n"
            if "toc" in cls:
                items = []
                for d in (x for x in c.children if isinstance(x, Node)):
                    num = next((x for x in d.children if isinstance(x, Node)), None)
                    rest = Node("span"); rest.children = [x for x in d.children if x is not num]
                    items.append(f"- **{text_of(num).strip()}** {self.inline(rest).strip()}\n" if num else f"- {self.inline(d).strip()}\n")
                return "".join(items) + "\n"
            if "legend" in cls:
                return " · ".join(f"`{self.inline(d).strip()}`" for d in c.children if isinstance(d, Node)) + "\n\n"
            if "qa" in cls:
                q = find(c, lambda n: "q" in n.cls)
                a = find(c, lambda n: "a" in n.cls)
                spans = [x for x in q.children if isinstance(x, Node)]
                num, question, tag = (text_of(spans[0]).strip(), self.inline(spans[1]).strip(), text_of(spans[2]).strip())
                return f"### {num}. {question}\n`{tag}`\n\n" + self.block(a)
            if "poc" in cls:
                hd = find(c, lambda n: "hd" in n.cls)
                parts = [x for x in hd.children if isinstance(x, Node)]
                s = f"### {text_of(parts[0]).strip()}: {text_of(parts[1]).strip()}\n*Level: {text_of(parts[2]).strip()}*\n\n"
                bd = find(c, lambda n: "bd" in n.cls)
                return s + self.block(bd)
            if "card" in cls:
                return self.block(c)
            return self.block(c, depth)
        return self.block(c, depth)

    def list_(self, node, depth):
        out, i = [], 0
        for li in node.children:
            if not isinstance(li, Node) or li.tag != "li":
                continue
            i += 1
            bullet = f"{i}." if node.tag == "ol" else "-"
            text_parts, sub = [], []
            for x in li.children:
                if isinstance(x, Node) and x.tag in ("ul", "ol"):
                    sub.append(self.list_(x, depth + 1))
                else:
                    tmp = Node("span"); tmp.children = [x]
                    text_parts.append(self.inline(tmp))
            out.append("   " * depth + f"{bullet} {''.join(text_parts).strip()}\n" + "".join(sub))
        return "".join(out)

    def table(self, node):
        rows = []
        for tr in self.iter_tag(node, "tr"):
            cells = [self.inline(td, True).strip() for td in tr.children if isinstance(td, Node) and td.tag in ("td", "th")]
            rows.append(cells)
        if not rows:
            return ""
        w = max(len(r) for r in rows)
        rows = [r + [""] * (w - len(r)) for r in rows]
        s = "| " + " | ".join(rows[0]) + " |\n|" + "---|" * w + "\n"
        s += "".join("| " + " | ".join(r) + " |\n" for r in rows[1:])
        return s + "\n"

    def iter_tag(self, node, tag):
        for c in node.children:
            if isinstance(c, Node):
                if c.tag == tag:
                    yield c
                else:
                    yield from self.iter_tag(c, tag)


def convert(html: str, md_path: Path, asset_dir: Path, asset_prefix="assets/"):
    stem = md_path.stem
    asset_dir.mkdir(parents=True, exist_ok=True)
    body = html.split("<body>", 1)[1].rsplit("</body>", 1)[0]
    body = re.sub(r'<svg class="grid".*?</svg>', "", body, flags=re.S)        # decorative cover graphic
    svgs = re.findall(r"<svg\b.*?</svg>", body, flags=re.S)
    for i, s in enumerate(svgs):
        if "xmlns=" not in s[:200]:
            s = s.replace("<svg", '<svg xmlns="http://www.w3.org/2000/svg"', 1)
        s = s.replace('width="100%"', 'width="1000"', 1)
        (asset_dir / f"{stem}-fig{i+1}.svg").write_text(s, encoding="utf-8")
    counter = iter(range(len(svgs)))
    body = re.sub(r"<svg\b.*?</svg>", lambda m: f'<img data-svg="{next(counter)}">', body, flags=re.S)
    tb = TreeBuilder(); tb.feed(body)
    md = Converter(asset_dir, asset_prefix, stem).block(tb.root)
    md = re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"
    md += "\n---\n*This Markdown file mirrors the PDF of the same name in `pdf/guides/`.*\n"
    md_path.write_text(md, encoding="utf-8")
