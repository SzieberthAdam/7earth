"""The site: content files and palette data in, finished pages (modern and legacy) out."""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field, replace
from html import escape
from pathlib import Path

from . import legacy, masthead, modern
from .markup import Heading, ListBlock, Para, Quote, Rule, Span, Table, Widget, parse, slugify, span
from .palettes import Palettes, expand, paper, plate_shadow, status_text


@dataclass
class Page:
    path: str  # '' is the front page
    meta: dict
    blocks: list = field(default_factory=list)

    @property
    def title(self) -> str:
        return self.meta.get("title", "")


def long_date(d: dt.date) -> str:
    """Dates are ISO 8601 everywhere: 2026-12-04."""
    return d.isoformat()


def _relink(items: list, fn) -> list:
    """The same blocks with every link passed through fn (legacy pages keep their visitors on legacy pages)."""
    def sp(spans):
        return [replace(s, href=fn(s.href)) if s.href else s for s in spans]
    out = []
    for b in items:
        if isinstance(b, (Heading, Para)):
            b = replace(b, spans=sp(b.spans))
        elif isinstance(b, Quote):
            b = replace(b, spans=sp(b.spans), cite=sp(b.cite))
        elif isinstance(b, ListBlock):
            b = replace(b, items=[sp(i) for i in b.items])
        elif isinstance(b, Table):
            b = replace(b, header=[sp(c) for c in b.header], rows=[[sp(c) for c in r] for r in b.rows])
        out.append(b)
    return out


def legacy_href(href: str, root: str = "/legacy") -> str:
    """A site address as a legacy page links to it: /about becomes /legacy/about (or /legacy/light/about)."""
    if href.startswith("/") and not href.startswith(("/files/", "/static/", "/legacy/")):
        return root + href
    return href


class Site:
    def __init__(self, content: Path, data: Path, static_url):
        self.content = content
        self.data = data
        self.static_url = static_url  # path -> versioned URL
        self.pages: dict[str, Page] = {}
        self.cache: dict[tuple[str, str], str] = {}
        self.stamp = 0.0
        self.build()

    # -- loading ---------------------------------------------------------------

    def _mtime(self) -> float:
        files = list(self.content.rglob("*.md"))
        m = max((f.stat().st_mtime for f in files), default=0.0)
        return max(m, self.palettes.mtime() if hasattr(self, "palettes") else 0.0)

    def stale(self) -> bool:
        return self._mtime() != self.stamp

    def build(self) -> None:
        self.palettes = Palettes(self.data / "colors")
        pages: dict[str, Page] = {}
        for f in sorted(self.content.glob("*.md")):
            meta, blocks = parse(f.read_text(encoding="utf-8"))
            path = "" if f.stem == "index" else meta.get("slug", f.stem)
            pages[path] = Page(path, meta, self._expand(blocks))
        for n, pals in sorted(self.palettes.cvf.items()):
            path = f"cvf/{n:02d}"
            prev_n, next_n = n - 1, n + 1
            nav = [span("← Collection", href="/cvf-palettes#collection")]
            if prev_n in self.palettes.cvf:
                nav += [span("  ·  "), span(f"CVF{prev_n:02d}", href=f"/cvf/{prev_n:02d}")]
            if next_n in self.palettes.cvf:
                nav += [span("  ·  "), span(f"CVF{next_n:02d}", href=f"/cvf/{next_n:02d}")]
            intro = Para([span(
                (f"{len(pals)} palettes of {n} colours, best first. " if len(pals) > 1
                 else f"One palette of {n} colours. ") +
                "Each palette is shown as normal vision sees it, as the three dichromacies see it in simulation, "
                "and in grey, from the vision that tells its colours apart best to the one that does worst. "
                "The number on the right is the smallest CIEDE2000 difference between any two "
                "of its colours in that vision.")])
            pages[path] = Page(path, {
                "title": f"CVF{n:02d}",
                "deck": f"Colour vision friendly palettes of {n} colours.",
                "section": "Palettes",
                "date": pages.get("cvf-palettes", Page("", {})).meta.get("date"),
                "theme": "paper",
                "paper": "cvf",
                "hidden": True,
            }, [Para(nav), intro, *self._size_note(n), Para([span(status_text(self.palettes.status.get(n)))]),
                *self._expand([Widget("cvf-size", [str(n)])])])
        self.pages = pages
        self.papers = paper(self.palettes)  # kind -> (dark, light) page colours
        self.shadow = plate_shadow(self.palettes)
        self.icon = self.shadow or "#C700EF"  # the site icon is a square of the nameplate's shadow colour
        for path, page in self._archive_pages().items():
            pages[path] = page
        self.cache.clear()
        self.stamp = self._mtime()

    @staticmethod
    def _size_note(n: int) -> list:
        if n != 2:
            return []
        return [Para([span(
            "CVF02 is trivial, and it is here only for reference: the two end colours of every CVF palette "
            "are pure black and pure white, so the palette of two colours is just these two.")])]

    def _expand(self, blocks: list) -> list:
        out = []
        for b in blocks:
            out.extend(expand(b, self.palettes) if isinstance(b, Widget) else [b])
        return out

    @property
    def front(self) -> Page:
        return self.pages[""]

    def stories(self) -> list[Page]:
        """The articles on the front page, in the order of their rank."""
        items = [p for p in self.pages.values() if p.path and not p.meta.get("hidden")]
        return sorted(items, key=lambda p: (p.meta.get("rank", 99), p.title))

    def topics(self) -> list[tuple[str, str]]:
        """(slug, name) of every tag, the most used first."""
        count: dict[str, int] = {}
        names: dict[str, str] = {}
        for p in self.stories():
            for t in p.meta.get("tags", []):
                count[slugify(t)] = count.get(slugify(t), 0) + 1
                names.setdefault(slugify(t), t)
        return [(k, names[k]) for k in sorted(count, key=lambda k: -count[k])]

    def _archive_pages(self) -> dict[str, Page]:
        """/archive lists every article, newest first; /archive/<topic> only those of one topic."""
        topics = self.topics()
        posts = sorted(self.stories(), key=lambda p: (-(p.meta["date"].toordinal() if isinstance(p.meta.get("date"), dt.date) else 0),
                                                      p.meta.get("rank", 99)))
        out = {}
        for slug, name in [("", "")] + topics:
            nav = [span("Topics: ", "muted")]
            for k, (s2, n2) in enumerate([("", "All")] + topics):
                if k:
                    nav.append(span("  ·  ", "muted"))
                nav.append(span(n2, "b") if s2 == slug else span(n2, href="/archive" + (f"/{s2}" if s2 else "")))
            blocks: list = [Para(nav)]
            for p in posts:
                tags = p.meta.get("tags", [])
                if slug and slug not in [slugify(t) for t in tags]:
                    continue
                d = p.meta.get("date")
                info = [span(d.isoformat() if isinstance(d, dt.date) else "", "muted")]
                for t in tags:
                    info += [span("  ·  ", "muted"), span(t, href=f"/archive/{slugify(t)}")]
                # A rule between the entries, the title at double size: each entry stands apart.
                blocks += [Rule(), Para(info), Heading(3, [span(p.title, href=f"/{p.path}")], {"x2"}, p.path),
                           Para([span(p.meta.get("deck", ""))], {"deck"})]
            path = "archive" + (f"/{slug}" if slug else "")
            out[path] = Page(path, {"title": f"Archive: {name}" if name else "Archive",
                                    "deck": "Every article, the newest first.", "section": "Archive",
                                    "hidden": True, "nobyline": True}, blocks)
        return out

    def edition_date(self) -> dt.date:
        dates = [p.meta["date"] for p in self.stories() if isinstance(p.meta.get("date"), dt.date)]
        return max(dates) if dates else dt.date.today()

    # -- rendering -------------------------------------------------------------

    def render(self, path: str, form: str, mode: str | None = None) -> str | None:
        """form 'modern' or 'legacy'. mode matters for legacy pages only: 'light' for the light issue
        (under /legacy/light/), anything else for the dark one (under /legacy/).
        The modern pages follow the browser, or the reader's choice kept in the browser (static/js/mode.js)."""
        mode = "light" if form == "legacy" and mode == "light" else None
        key = (path, form, mode)
        if key not in self.cache:
            page = self.pages.get(path)
            if page is None:
                return None
            self._mode = mode
            if form == "legacy":
                with legacy.palette(legacy.LIGHT if mode == "light" else legacy.COLORS):
                    html = self._legacy_front() if path == "" else self._legacy_article(page)
            else:
                html = self._modern_front() if path == "" else self._modern_article(page)
            self.cache[key] = html
        return self.cache[key]

    def not_found(self, form: str, mode: str | None = None) -> str:
        mode = "light" if form == "legacy" and mode == "light" else None
        self._mode = mode
        page = Page("404", {"title": "Not found", "deck": "There is no page at this address.",
                            "section": "Errata", "nobyline": True},
                    [Para([span("Try the "), span("front page", href="/"), span(".")])])
        if form == "legacy":
            with legacy.palette(legacy.LIGHT if mode == "light" else legacy.COLORS):
                return self._legacy_article(page)
        return self._modern_article(page)

    # modern ---------------------------------------------------------------------

    def _byline(self, page: Page, html: bool = True) -> str:
        author = self.front.meta.get("author", "")
        d = page.meta.get("date")
        parts = [f"By {escape(author)}"] if author else []
        if isinstance(d, dt.date):
            text = d.isoformat()
            parts.append(f'<time datetime="{d.isoformat()}">{text}</time>' if html else text)
        return " · ".join(parts)

    def _paper(self, page: Page) -> tuple[str, str]:
        """(dark, light) background of a page: its front matter's paper, or black and white."""
        return self.papers.get(page.meta.get("paper", "plain"), self.papers["plain"])

    def _modern_shell(self, page: Page, body: str, path: str, cls: str) -> str:
        fm = self.front.meta
        title = escape(page.title) if page.path else escape(fm.get("title", "7earth"))
        if page.path:
            title += " — " + escape(fm.get("title", "7earth"))
        desc = escape(page.meta.get("deck", ""))
        theme = escape(page.meta.get("theme", fm.get("theme", "paper")))
        dark, light = self._paper(page)
        shadow = f" --plate-shadow: {self.shadow};" if self.shadow else ""
        return f"""<!doctype html>
<html lang="en" data-theme="{theme}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="stylesheet" href="{self.static_url('css/site.css')}">
<link rel="alternate" type="text/html" href="/legacy/{escape(path)}" title="Legacy text version">
<script src="{self.static_url('js/grid.js')}" defer></script>
<style>:root {{ --paper-dark: {dark}; --paper-light: {light};{shadow} }}</style>
<script>try {{ var m = localStorage.getItem("mode"); if (m) document.documentElement.dataset.mode = m; }} catch (e) {{}}</script>
<script src="{self.static_url('js/mode.js')}" defer></script>
</head>
<body class="{cls}">
{body}
<footer class="foot">
<p><span>© {self.edition_date().year} {escape(fm.get("author", ""))}</span><span><a href="{escape(fm.get("github", ""))}">GitHub</a></span></p>
</footer>
</body>
</html>
"""

    def _topbar(self) -> str:
        fm = self.front.meta
        return (f'<header class="top"><a class="brand" href="/">{escape(fm.get("title", "7earth")).upper()}</a>'
                f'<nav>{self._topic_links()}</nav></header>')

    def _topic_links(self) -> str:
        return "".join(f'<a href="/archive/{escape(s)}">{escape(n)}</a>' for s, n in self.topics())

    def _modern_article(self, page: Page) -> str:
        m = page.meta
        head = [f'<p class="kicker">{escape(m.get("section", ""))}</p>' if m.get("section") else "",
                f'<h1 class="x3">{escape(page.title)}</h1>',
                f'<p class="deck">{escape(m["deck"])}</p>' if m.get("deck") else "",
                f'<p class="byline">{self._byline(page)}</p>' if not m.get("nobyline") else ""]
        body = (self._topbar() + '\n<main><article class="story">\n<header class="story-head">'
                + "".join(head) + "</header>\n" + modern.blocks(page.blocks, 1) + "\n</article></main>")
        cls = "article archive" if page.path.split("/")[0] == "archive" else "article"
        return self._modern_shell(page, body, page.path, cls)

    def _excerpt(self, page: Page) -> list:
        n = page.meta.get("excerpt", 2)
        out = []
        for b in page.blocks:
            if isinstance(b, Para):
                out.append(b)
                if len(out) >= n:
                    break
            elif out:
                break
        return out

    @staticmethod
    def _paragraphs(page: Page, most: int = 12) -> list:
        """The paragraphs of an article, without its headings, tables and the like: the text a teaser runs on with,
        as far as the rail has room (static/js/grid.js ends it at a sentence)."""
        return [b for b in page.blocks if isinstance(b, Para)][:most]

    def _modern_front(self) -> str:
        fm = self.front.meta
        stories = self.stories()
        d = self.edition_date()
        head = f"""<header class="front-head">
<div class="ears"><span class="issue"><a class="to-legacy" href="/legacy/" title="The old HTML version">Modern</a> <a class="is-dark" href="#light" data-mode="light" title="Switch to light">dark</a><a class="is-light" href="#dark" data-mode="dark" title="Switch to dark">light</a> issue</span><a href="/about">What on earth is 7earth?</a></div>
<div class="plate">{masthead.svg(fm.get("title", "7earth").upper())}</div>
<p class="motto">{escape(fm.get("motto", ""))}</p>
<div class="dateline"><span>{escape(fm.get("issue", ""))}</span><span><time datetime="{d.isoformat()}">{long_date(d)}</time></span><span><a href="/archive">All articles →</a></span></div>
</header>"""
        lead, rest = (stories[0], stories[1:]) if stories else (None, [])
        parts = ['<main class="front">']
        if lead:
            lm = lead.meta
            parts.append(f"""<article class="lead">
<p class="kicker">{escape(lm.get("section", ""))}</p>
<h2 class="x3"><a href="/{escape(lead.path)}">{escape(lead.title)}</a></h2>
<p class="deck">{escape(lm.get("deck", ""))}</p>
<p class="byline">{self._byline(lead)}</p>
<div class="cols">{modern.blocks(self._excerpt(lead))}</div>
<p class="more"><a href="/{escape(lead.path)}">Continued: the full story →</a></p>
</article>""")
        if rest:
            parts.append('<aside class="rail">')
            for p in rest:
                pm = p.meta
                parts.append(f"""<article class="teaser">
<p class="kicker">{escape(pm.get("section", ""))}</p>
<h3 class="x2"><a href="/{escape(p.path)}">{escape(p.title)}</a></h3>
<p class="deck">{escape(pm.get("deck", ""))}</p>
<div class="body">{modern.blocks(self._paragraphs(p))}</div>
<p class="more"><a href="/{escape(p.path)}">Read →</a></p>
</article>""")
            parts.append("</aside>")
        parts.append("</main>")
        return self._modern_shell(self.front, head + "\n" + "\n".join(parts), "", "frontpage")

    # legacy ---------------------------------------------------------------------

    def _legacy_shell(self, title: str, lines: list[str], page: Page) -> str:
        # <CENTER> centres every line of the <PRE> on its own, so every line is padded to the same width:
        # the block then stands in the middle with its lines aligned on the left, in any browser.
        width = max(legacy.WIDTH, *(legacy.visible_len(ln) for ln in lines))
        lines = [ln + " " * (width - legacy.visible_len(ln)) for ln in lines]
        dark, light = self._paper(page)
        c = dict(legacy.LIGHT, bg=light) if self._mode == "light" else dict(legacy.COLORS, bg=dark)
        return f"""<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN"
   "http://www.w3.org/TR/html4/loose.dtd">
<HTML lang="en">
<HEAD>
<META http-equiv="Content-Type" content="text/html;charset=UTF-8">
<TITLE>{escape(title)}</TITLE>
<LINK REL="shortcut icon" HREF="/favicon.ico">
<STYLE type="text/css">
a {{ color: {c["link"]}; text-decoration: none; }}
a:hover {{ color: {c["h1"]}; }}
body {{ background-color: {c["bg"]}; color: {c["fg"]}; }}
pre {{ font-family: monospace; font-size: large; }}
</STYLE>
</HEAD>
<BODY BGCOLOR="{c["bg"]}" TEXT="{c["fg"]}" LINK="{c["link"]}" VLINK="{c["link"]}" ALINK="{c["h1"]}">
<CENTER><NOBR><PRE>
""" + "\n".join(lines) + "\n</PRE></NOBR></CENTER>\n</BODY>\n</HTML>\n"

    @property
    def _root(self) -> str:
        """Where the legacy pages of the current issue live: the dark issue under /legacy, the light one under /legacy/light."""
        return "/legacy/light" if self._mode == "light" else "/legacy"

    def _modern_link(self, path: str) -> str:
        """The modern page; from the light issue it asks for the light mode (static/js/mode.js keeps it)."""
        return f"/{escape(path)}" + ("?mode=light" if self._mode == "light" else "")

    def _legacy_nav(self, path: str) -> str:
        r = self._root
        return (f'[ <A HREF="{r}/">Front page</A> ]  [ <A HREF="{r}/archive">Archive</A> ]'
                f'  [ <A HREF="{self._modern_link(path)}">Modern version</A> ]')

    def _legacy_topics(self) -> str:
        return legacy.font("muted", "  ·  ").join(
            f'<A HREF="{self._root}/archive/{escape(s)}">{escape(n.upper())}</A>' for s, n in self.topics())

    def _legacy_foot(self) -> list[str]:
        fm = self.front.meta
        return ["", legacy.font("muted", "─" * legacy.WIDTH),
                _spread(legacy.font("muted", f"© {self.edition_date().year} {escape(fm.get('author', ''))}"),
                        f'<A HREF="{escape(fm.get("github", ""))}">GitHub</A>', legacy.WIDTH)]

    def _legacy_article(self, page: Page) -> str:
        m = page.meta
        w = legacy.WIDTH
        brand = escape(self.front.meta.get("title", "7earth").upper())
        lines = [self._legacy_nav(page.path), "",
                 legacy.font("h1", f"<B>{brand}</B>") + legacy.font("muted", " ── " + escape(m.get("section", "").upper())),
                 "", ""]
        head = [Heading(1, [span(page.title)])]
        if m.get("deck"):
            head.append(Para([span(m["deck"])], {"deck"}))
        lines += legacy.blocks(head, w)
        if not m.get("nobyline"):
            lines += ["", legacy.font("muted", self._byline(page, html=False))]
        lines += [legacy.font("muted", "─" * w), ""]
        lines += legacy.blocks(_relink(page.blocks, lambda h: legacy_href(h, self._root)), w)
        lines += self._legacy_foot()
        return self._legacy_shell(f"{page.title} — {self.front.meta.get('title', '7earth')}", lines, page)

    def _legacy_front(self) -> str:
        fm = self.front.meta
        w = legacy.WIDTH
        d = self.edition_date()
        light = self._mode == "light"
        r = self._root
        issue = (f'<A HREF="{self._modern_link("")}">OLD</A> '
                 + ('<A HREF="/legacy/">LIGHT</A>' if light else '<A HREF="/legacy/light/">DARK</A>')
                 + " ISSUE")
        lines = [_spread(issue, f'<A HREF="{r}/about">WHAT ON EARTH IS 7EARTH?</A>', w), ""]
        plate = masthead.text_lines(fm.get("title", "7earth").upper())
        pad = " " * ((w - len(plate[0][0])) // 2)
        shade = self.shadow or legacy.PALETTE["muted"]
        for text, raw in plate:
            row = ""
            for ch, kind in zip(text, raw):
                row += f'<FONT COLOR="{shade}">{ch}</FONT>' if kind == "+" else ch
            lines.append(pad + row.replace(f'</FONT><FONT COLOR="{shade}">', ""))
        lines.append("")
        motto = fm.get("motto", "")
        lines.append(" " * ((w - len(motto)) // 2) + legacy.font("h2", f"<I>{escape(motto)}</I>"))
        left, mid, right = escape(fm.get("issue", "")), long_date(d).upper(), f'<A HREF="{r}/archive">ALL ARTICLES -&gt;</A>'
        gap = w - legacy.visible_len(left + mid + right)
        lines += [legacy.font("muted", "═" * w),
                  left + " " * (gap // 2) + mid + " " * (gap - gap // 2) + right,
                  legacy.font("muted", "═" * w), ""]
        stories = self.stories()
        for k, p in enumerate(stories):
            pm = p.meta
            href = f"{r}/{p.path}"
            if k == 0:
                lines.append(legacy.font("muted", escape(pm.get("section", "").upper())))
                lines += legacy.blocks([Heading(1, [span(p.title, href=href)])], w)
                lines.append("")
                lines += legacy.blocks([Para([span(pm.get("deck", ""))], {"deck"})], w)
                lines.append("")
                lines += legacy.blocks(_relink(self._excerpt(p), lambda h: legacy_href(h, r)), w)
                lines += ["", _right(f'<A HREF="{href}">Continued: the full story -&gt;</A>', w)]
            else:
                lines += ["", ""] + legacy.blocks([Heading(2, [span(pm.get("section", "") or "News")])], w) + [""]
                lines.append(legacy.render_spans([span(p.title, "b", href=href)]))
                lines += legacy.blocks([Para([span(pm.get("deck", ""))])], w)
                lines.append(_right(f'<A HREF="{href}">Read -&gt;</A>', w))
        lines += self._legacy_foot()
        return self._legacy_shell(fm.get("title", "7earth"), lines, self.front)


def _right(html: str, width: int) -> str:
    return " " * (width - legacy.visible_len(html)) + html


def _spread(left: str, right: str, width: int) -> str:
    return left + " " * max(1, width - legacy.visible_len(left) - legacy.visible_len(right)) + right
