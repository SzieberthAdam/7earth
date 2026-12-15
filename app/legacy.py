"""Blocks to legacy HTML: one <PRE> of hard-wrapped, justified lines.

This is the form of the old site, made for every browser there is, text browsers (Lynx, Links, ELinks, w3m)
and browsers without CSS included.
The lines are no longer broken by hand: the renderer wraps and justifies the same source the modern page uses.
Colour is given with <FONT COLOR>, which browsers without CSS understand too.
"""

from __future__ import annotations

import re
from contextlib import contextmanager
from html import escape, unescape

from .markup import Code, Heading, Image, ListBlock, Para, Quote, Rule, Span, Table, plain

WIDTH = 64

# The dark palette of the old site, in colours of the CVF palettes.
COLORS = {
    "bg": "#000000",
    "fg": "#FFFFFF",
    "link": "#7196FF",
    "muted": "#7C7579",
    "h1": "#FFAA00",
    "h2": "#1694CA",
    "c1": "#FFAA00",
    "c2": "#1694CA",
    "c3": "#7196FF",
    "c4": "#F15E6B",
    "c5": "#95B1D5",
    "code": "#95B1D5",
}


# The light issue: black ink on the light paper, dark accents.
LIGHT = {
    "bg": "#FFFFFF",
    "fg": "#000000",
    "link": "#000ABD",
    "muted": "#776139",
    "h1": "#AF0500",
    "h2": "#000ABD",
    "c1": "#000ABD",
    "c2": "#1694CA",
    "c3": "#776139",
    "c4": "#AF0500",
    "c5": "#5C6A86",
    "code": "#0001AC",
}

PALETTE = COLORS  # the colours in use; palette() switches them for one page


@contextmanager
def palette(colors: dict):
    global PALETTE
    old, PALETTE = PALETTE, colors
    try:
        yield
    finally:
        PALETTE = old


def visible_len(line: str) -> int:
    """Columns a line of HTML takes on screen."""
    return len(unescape(re.sub(r"<[^>]+>", "", line)))


def font(color_key: str, html: str) -> str:
    return f'<FONT COLOR="{PALETTE[color_key]}">{html}</FONT>'


# ---------------------------------------------------------------------------
# Inline
# ---------------------------------------------------------------------------

def _style_html(s: Span) -> str:
    if "swatch" in s.style:
        return f'<FONT COLOR="{s.color}">{escape(s.text)}</FONT>'
    h = escape(s.text)
    if "b" in s.style:
        h = f"<B>{h}</B>"
    if "i" in s.style:
        h = f"<I>{h}</I>"
    if "code" in s.style:
        h = font("code", h)
    for c in ("c1", "c2", "c3", "c4", "c5", "muted"):
        if c in s.style:
            h = font(c, h)
    return h


def render_spans(items: list[Span]) -> str:
    """HTML of a run of spans; neighbours with the same link share one <A>."""
    out = []
    i = 0
    while i < len(items):
        href = items[i].href
        j = i
        while j < len(items) and items[j].href == href:
            j += 1
        inner = "".join(_style_html(s) for s in _merge(items[i:j]))
        out.append(f'<A HREF="{escape(href)}">{inner}</A>' if href else inner)
        i = j
    return "".join(out)


def _merge(items: list[Span]) -> list[Span]:
    out: list[Span] = []
    for s in items:
        if out and out[-1].style == s.style and out[-1].color == s.color:
            out[-1] = Span(out[-1].text + s.text, s.style, s.href, s.color)
        else:
            out.append(s)
    return out


def words(items: list[Span]) -> list[list[Span]]:
    """Split spans into words; a word may be made of several spans (a link followed by a comma)."""
    out: list[list[Span]] = [[]]
    for s in items:
        if "swatch" in s.style:
            out[-1].append(s)
            continue
        parts = re.split(r"( +)", s.text)
        for k, part in enumerate(parts):
            if not part:
                continue
            if part.startswith(" "):
                if out[-1]:
                    out.append([])
            else:
                out[-1].append(Span(part, s.style, s.href, s.color))
    return [w for w in out if w]


def _wlen(w: list[Span]) -> int:
    return sum(len(s.text) for s in w)


_PUNCT = re.compile(r"[.,;:!?)]$")


def wrap(items: list[Span], width: int, justify: bool = True) -> list[str]:
    """Greedy wrap, then spread the spare columns over the gaps: after punctuation first, then evenly."""
    ws = words(items)
    lines: list[list[list[Span]]] = []
    cur: list[list[Span]] = []
    used = 0
    for w in ws:
        n = _wlen(w)
        if cur and used + 1 + n > width:
            lines.append(cur)
            cur, used = [], 0
        used += (1 if cur else 0) + n
        cur.append(w)
    if cur:
        lines.append(cur)
    out = []
    for k, line in enumerate(lines):
        gaps = [1] * (len(line) - 1)
        extra = width - sum(_wlen(w) for w in line) - len(gaps)
        last = k == len(lines) - 1
        if justify and not last and gaps and extra <= len(gaps):
            for g in range(len(gaps)):
                if extra and _PUNCT.search(line[g][-1].text):
                    gaps[g] += 1
                    extra -= 1
            n = len(gaps)
            q, r = divmod(extra, n)
            for g in range(n):
                gaps[g] += q
            for e in range(r):
                gaps[(2 * e + 1) * n // (2 * r)] += 1
        seq: list[Span] = []
        for g, w in enumerate(line):
            if g:
                prev, nxt = line[g - 1][-1], w[0]
                href = prev.href if prev.href == nxt.href else None
                seq.append(Span(" " * gaps[g - 1], (prev.style & nxt.style) - {"swatch"}, href))
            seq.extend(w)
        out.append(render_spans(seq))
    return out


# ---------------------------------------------------------------------------
# Blocks
# ---------------------------------------------------------------------------

def _hanging(items: list[Span], first: str, indent: int, width: int) -> list[str]:
    lines = wrap(items, width - indent)
    return [(first if k == 0 else " " * indent) + ln for k, ln in enumerate(lines)]


def heading(b: Heading, width: int) -> list[str]:
    text = plain(b.spans)
    anchor = f'<A NAME="{escape(b.id)}"></A>' if b.id else ""
    if b.level == 1 or "x3" in b.attrs:
        lines = wrap([Span(s.text, s.style | {"b"}, s.href, s.color) for s in b.spans], width, justify=False)
        rule = "═" * min(width, max(visible_len(ln) for ln in lines))
        return [anchor + font("h1", ln) for ln in lines] + [font("muted", rule)]
    if b.level == 2 or "x2" in b.attrs:
        t = f" [ {text.upper()} ] "
        if len(t) + 4 > width:
            return [anchor + font("h1", f"<B>{escape(text.upper())}</B>")]
        left = (width - len(t)) // 2
        return [anchor + font("muted", "-" * left + " [ ") + font("h1", f"<B>{escape(text.upper())}</B>")
                + font("muted", " ] " + "-" * (width - left - len(t)))]
    return [anchor + font("h2", render_spans([Span(s.text, s.style | {"b"}, s.href, s.color) for s in b.spans]))]


def table(b: Table) -> list[str]:
    cols = max(len(b.header), *(len(r) for r in b.rows)) if b.rows else len(b.header)
    widths = [0] * cols
    for r in [b.header, *b.rows]:
        for k, c in enumerate(r):
            widths[k] = max(widths[k], len(plain(c)))

    def cell(c, k):
        pad = widths[k] - len(plain(c))
        a = b.align[k] if k < len(b.align) else "l"
        h = render_spans(c)
        if a == "r":
            return " " * pad + h
        if a == "c":
            return " " * (pad // 2) + h + " " * (pad - pad // 2)
        return h + " " * pad

    sep = font("muted", " │ ")

    def row(r):
        return sep.join(cell(r[k] if k < len(r) else [], k) for k in range(cols)).rstrip()

    top = font("muted", "═╤═".join("═" * w for w in widths))
    mid = font("muted", "─┼─".join("─" * w for w in widths))
    return [top, row(b.header), mid, *[row(r) for r in b.rows]]


def blocks(items: list, width: int = WIDTH) -> list[str]:
    out: list[str] = []
    for b in items:
        if isinstance(b, Heading):
            out.extend([""] * (2 if b.level <= 2 and out else 0))
            out.extend(heading(b, width))
        elif isinstance(b, Para):
            justify = "center" not in b.attrs
            lines = wrap(b.spans, width, justify)
            if "deck" in b.attrs:
                lines = [f"<I>{ln}</I>" for ln in lines]
            if "center" in b.attrs:
                lines = [" " * ((width - visible_len(ln)) // 2) + ln for ln in lines]
            out.extend(lines)
        elif isinstance(b, ListBlock):
            for k, item in enumerate(b.items):
                mark = f"{k + 1:>2}. " if b.ordered else "  - "
                out.extend(_hanging(item, mark, 4, width))
        elif isinstance(b, Table):
            out.extend(table(b))
        elif isinstance(b, Code):
            out.extend(font("code", escape(ln)) if ln else "" for ln in b.text.split("\n"))
        elif isinstance(b, Quote):
            out.extend(font("muted", "  │ ") + f"<I>{ln}</I>" for ln in wrap(b.spans, width - 4))
            if b.cite:
                # The bar runs down to the source line too, which stands at the right.
                cite = "— " + render_spans(b.cite)
                out.append(font("muted", "  │ ") + " " * max(0, width - 4 - visible_len(cite)) + cite)
        elif isinstance(b, Rule):
            out.append(font("muted", "─" * width))
        elif isinstance(b, Image):
            # A picture would break the block of text, so it is a link, which every browser can follow.
            out.extend(wrap([Span(f"[Picture: {b.alt}]", frozenset(), b.src)], width))
        out.append("")
    while out and out[-1] == "":
        out.pop()
    return out
