import unittest
from pathlib import Path

from app import legacy
from app.markup import Heading, ListBlock, Para, Table, inline, parse, plain
from app.assets import static_url
from app.site import Site

ROOT = Path(__file__).resolve().parent.parent


class MarkupTest(unittest.TestCase):
    def test_inline(self):
        spans = inline("a **b** *c* `d` [e](/f) [g]{.c2} <https://x.y>")
        self.assertEqual(plain(spans), "a b c d e g https://x.y")
        self.assertIn("b", spans[1].style)
        self.assertEqual([s.href for s in spans if s.href], ["/f", "https://x.y"])
        self.assertIn("c2", [s for s in spans if s.text == "g"][0].style)

    def test_blocks(self):
        meta, blocks = parse("+++\ntitle = \"T\"\n+++\n\n## Head {.x2 #h}\n\nOne.\nTwo.\n\n- a\n  b\n- c\n\n| x | y |\n|---|--:|\n| 1 | 2 |\n")
        self.assertEqual(meta["title"], "T")
        h, p, lst, t = blocks
        self.assertIsInstance(h, Heading)
        self.assertEqual((h.id, h.attrs), ("h", {"x2"}))
        self.assertEqual(plain(p.spans), "One. Two.")
        self.assertIsInstance(lst, ListBlock)
        self.assertEqual([plain(i) for i in lst.items], ["a b", "c"])
        self.assertIsInstance(t, Table)
        self.assertEqual(t.align, ["l", "r"])


class LegacyTest(unittest.TestCase):
    def test_justified_lines_are_full(self):
        text = " ".join(["word"] * 40 + ["a", "[link text](/x),", "end."] + ["filler"] * 30)
        lines = legacy.wrap(inline(text), 64)
        for ln in lines[:-1]:
            self.assertEqual(legacy.visible_len(ln), 64, ln)
        self.assertLessEqual(legacy.visible_len(lines[-1]), 64)

    def test_link_spans_words(self):
        lines = legacy.wrap(inline("see [two words](/x) here"), 64)
        self.assertIn('<A HREF="/x">two words</A>', lines[0])


class SiteTest(unittest.TestCase):
    def test_all_pages_render(self):
        site = Site(ROOT / "content", ROOT / "data", static_url)
        self.assertIn("", site.pages)
        for path in site.pages:
            for form in ("modern", "legacy"):
                html = site.render(path, form)
                self.assertTrue(html.startswith("<!"), (path, form))
        legacy_front = site.render("", "legacy")
        widths = {legacy.visible_len(ln) for ln in legacy_front.split("<PRE>\n")[1].split("\n</PRE>")[0].split("\n")}
        self.assertEqual(len(widths), 1, "every legacy line is padded to the same width")


if __name__ == "__main__":
    unittest.main()
