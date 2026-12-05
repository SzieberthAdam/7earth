"""Blocks to modern HTML: semantic markup, laid on the character grid by static/css/site.css."""

from __future__ import annotations

from html import escape

from .markup import Code, Heading, Image, ListBlock, Para, Quote, Rule, Span, Table

TAGS = (("b", "strong"), ("i", "em"), ("code", "code"))
CLASSES = ("c1", "c2", "c3", "c4", "c5", "muted")


def spans(items: list[Span]) -> str:
    out = []
    for s in items:
        if "swatch" in s.style:
            c = escape(s.color or "")
            out.append(f'<span class="sw" style="color:{c};background:{c}" title="{c}">{s.text}</span>')
            continue
        h = escape(s.text)
        for key, tag in TAGS:
            if key in s.style:
                h = f"<{tag}>{h}</{tag}>"
        cls = [c for c in CLASSES if c in s.style]
        if cls:
            h = f'<span class="{" ".join(cls)}">{h}</span>'
        if s.href:
            h = f'<a href="{escape(s.href)}">{h}</a>'
        out.append(h)
    return "".join(out)


def _cls(attrs) -> str:
    return f' class="{" ".join(sorted(attrs))}"' if attrs else ""


def blocks(items: list, heading_offset: int = 0) -> str:
    out = []
    for b in items:
        if isinstance(b, Heading):
            lv = min(b.level + heading_offset, 6)
            idattr = f' id="{escape(b.id)}"' if b.id else ""
            out.append(f"<h{lv}{idattr}{_cls(b.attrs)}>{spans(b.spans)}</h{lv}>")
        elif isinstance(b, Para):
            out.append(f"<p{_cls(b.attrs)}>{spans(b.spans)}</p>")
        elif isinstance(b, ListBlock):
            tag = "ol" if b.ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{spans(i)}</li>" for i in b.items) + f"</{tag}>")
        elif isinstance(b, Table):
            def row(cells, cell):
                return "<tr>" + "".join(
                    f'<{cell} class="a{b.align[k] if k < len(b.align) else "l"}">{spans(c)}</{cell}>'
                    for k, c in enumerate(cells)) + "</tr>"
            out.append('<div class="table"><table><thead>' + row(b.header, "th") + "</thead><tbody>"
                       + "".join(row(r, "td") for r in b.rows) + "</tbody></table></div>")
        elif isinstance(b, Code):
            out.append(f'<pre class="{escape(b.lang or "text")}"><code>{escape(b.text)}</code></pre>')
        elif isinstance(b, Quote):
            cite = f"<footer>— {spans(b.cite)}</footer>" if b.cite else ""
            out.append(f"<blockquote><p>{spans(b.spans)}</p>{cite}</blockquote>")
        elif isinstance(b, Rule):
            out.append("<hr>")
        elif isinstance(b, Image):
            out.append(f'<figure><img src="{escape(b.src)}" alt="{escape(b.alt)}"></figure>')
    return "\n".join(out)
