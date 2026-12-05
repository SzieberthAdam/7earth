"""A small Markdown dialect, parsed into blocks that both renderers (modern and legacy) understand.

The source follows the author's Markdown protocol: one sentence per line, blank lines between blocks.
Consecutive lines of a paragraph are joined with a space.

Blocks
    # Heading {.x3 .c2 #id}    levels 1-3, optional attributes: x2/x3 size, c1-c5 colour, center, anchor
    paragraph                  lines joined
    - item / 1. item           one paragraph per item, continuation lines indented
    | a | b |                  pipe tables (second line is the separator)
    ```lang ... ```            verbatim block
    > quote                    one paragraph; a last line "> — Name" is the source
    ---                        rule
    ![alt](src)                image on a line of its own
    ::: name args              widget, expanded by the site (palette tables and the like)

Inline
    **bold**  *italic*  `code`  [text](url)  <https://url>  [text]{.c2}
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# Inline
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Span:
    text: str
    style: frozenset = frozenset()  # 'b', 'i', 'code', 'swatch', or a colour class 'c1'..'c5', 'muted'
    href: str | None = None
    color: str | None = None  # swatches: '#RRGGBB'


def span(text, *style, href=None, color=None) -> Span:
    return Span(text, frozenset(style), href, color)


_INLINE = re.compile(
    r"(?P<code>`[^`]+`)"
    r"|(?P<auto><https?://[^>\s]+>)"
    r"|(?P<link>\[(?P<ltext>(?:[^\[\]]|\[[^\]]*\])+)\](?:\((?P<href>[^)\s]+)\)|\{\.(?P<cls>[\w-]+)\}))"
    r"|(?P<b>\*\*(?P<btext>.+?)\*\*)"
    r"|(?P<i>(?<![\w*])\*(?P<itext>[^*\s](?:[^*]*[^*\s])?)\*(?![\w*]))"
)


def inline(text: str, style: frozenset = frozenset(), href: str | None = None) -> list[Span]:
    out: list[Span] = []
    pos = 0
    for m in _INLINE.finditer(text):
        if m.start() > pos:
            out.append(Span(text[pos:m.start()], style, href))
        if m["code"]:
            out.append(Span(m["code"][1:-1], style | {"code"}, href))
        elif m["auto"]:
            url = m["auto"][1:-1]
            out.append(Span(url, style, url))
        elif m["link"]:
            if m["href"]:
                out.extend(inline(m["ltext"], style, m["href"]))
            else:
                out.extend(inline(m["ltext"], style | {m["cls"]}, href))
        elif m["b"]:
            out.extend(inline(m["btext"], style | {"b"}, href))
        elif m["i"]:
            out.extend(inline(m["itext"], style | {"i"}, href))
        pos = m.end()
    if pos < len(text):
        out.append(Span(text[pos:], style, href))
    return out


def plain(spans: list[Span]) -> str:
    return "".join(s.text for s in spans)


# ---------------------------------------------------------------------------
# Blocks
# ---------------------------------------------------------------------------

@dataclass
class Heading:
    level: int
    spans: list[Span]
    attrs: set = field(default_factory=set)
    id: str = ""


@dataclass
class Para:
    spans: list[Span]
    attrs: set = field(default_factory=set)  # 'deck', 'center', 'muted', 'small'


@dataclass
class ListBlock:
    ordered: bool
    items: list[list[Span]]


@dataclass
class Table:
    header: list[list[Span]]
    rows: list[list[list[Span]]]
    align: list[str]  # 'l', 'r', 'c'


@dataclass
class Code:
    text: str
    lang: str = ""


@dataclass
class Quote:
    spans: list[Span]
    cite: list[Span] = field(default_factory=list)  # a last line starting with an em dash


@dataclass
class Rule:
    pass


@dataclass
class Image:
    alt: str
    src: str


@dataclass
class Widget:
    name: str
    args: list[str]


_ATTRS = re.compile(r"\s*\{((?:\s*[.#][\w-]+)+)\s*\}\s*$")


def _attrs(text: str) -> tuple[str, set]:
    """Trailing {.class #id} attributes; the id comes back as '#name'."""
    m = _ATTRS.search(text)
    if not m:
        return text, set()
    return text[:m.start()], {a.lstrip(".") for a in m.group(1).split()}


def slugify(text: str) -> str:
    s = re.sub(r"[^\w\s-]", "", text.lower())
    return re.sub(r"[\s_]+", "-", s).strip("-")


_LIST = re.compile(r"^(?P<mark>[-*]|\d+\.)\s+(?P<text>.*)$")
_IMG = re.compile(r"^!\[(?P<alt>[^\]]*)\]\((?P<src>[^)\s]+)\)$")


def parse(source: str) -> tuple[dict, list]:
    """Front matter (TOML between +++ lines) and the blocks."""
    meta: dict = {}
    lines = source.replace("\r\n", "\n").split("\n")
    if lines and lines[0].strip() == "+++":
        end = lines.index("+++", 1)
        meta = tomllib.loads("\n".join(lines[1:end]))
        lines = lines[end + 1:]
    return meta, parse_blocks(lines)


def parse_blocks(lines: list[str]) -> list:
    blocks: list = []
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1
            continue
        if s.startswith("```"):
            lang = s[3:].strip()
            j = i + 1
            while j < n and not lines[j].strip().startswith("```"):
                j += 1
            blocks.append(Code("\n".join(lines[i + 1:j]), lang))
            i = j + 1
            continue
        if s.startswith("#"):
            level = len(s) - len(s.lstrip("#"))
            text, attrs = _attrs(s[level:].strip())
            ids = [a[1:] for a in attrs if a.startswith("#")]
            attrs = {a for a in attrs if not a.startswith("#")}
            blocks.append(Heading(min(level, 3), inline(text), attrs, ids[0] if ids else slugify(text)))
            i += 1
            continue
        if s.startswith(":::"):
            parts = s[3:].split()
            blocks.append(Widget(parts[0], parts[1:]))
            i += 1
            continue
        if re.fullmatch(r"-{3,}|\*{3,}", s):
            blocks.append(Rule())
            i += 1
            continue
        if m := _IMG.match(s):
            blocks.append(Image(m["alt"], m["src"]))
            i += 1
            continue
        if s.startswith("|"):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            align = []
            for c in rows[1]:
                c = c.replace(" ", "")
                align.append("c" if c.startswith(":") and c.endswith(":") else "r" if c.endswith(":") else "l")
            blocks.append(Table([inline(c) for c in rows[0]], [[inline(c) for c in r] for r in rows[2:]], align))
            continue
        if s.startswith(">"):
            text = []
            while i < n and lines[i].strip().startswith(">"):
                text.append(lines[i].strip()[1:].strip())
                i += 1
            cite = inline(text.pop()[1:].strip()) if len(text) > 1 and text[-1].startswith("—") else []
            blocks.append(Quote(inline(" ".join(text)), cite))
            continue
        if m := _LIST.match(s):
            ordered = m["mark"][0].isdigit()
            items: list[list[str]] = []
            while i < n:
                cur = lines[i]
                if not cur.strip():
                    # A blank line ends the list unless the next line is another item.
                    if i + 1 < n and _LIST.match(lines[i + 1].strip()):
                        i += 1
                        continue
                    break
                if (mm := _LIST.match(cur.strip())) and not cur.startswith((" ", "\t")):
                    items.append([mm["text"]])
                elif cur.startswith((" ", "\t")) and items:
                    items[-1].append(cur.strip())
                else:
                    break
                i += 1
            blocks.append(ListBlock(ordered, [inline(" ".join(t)) for t in items]))
            continue
        text = []
        while i < n and lines[i].strip() and not _starts_block(lines[i].strip()):
            text.append(lines[i].strip())
            i += 1
        joined, attrs = _attrs(" ".join(text))
        blocks.append(Para(inline(joined), attrs))
    return blocks


def _starts_block(s: str) -> bool:
    return s.startswith(("#", "```", ":::", "|", ">")) or bool(_LIST.match(s)) or bool(re.fullmatch(r"-{3,}", s))
