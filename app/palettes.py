"""The GRAYSCALE and CVF palettes, read from the files copied from the cvd-palette project (tools/import_cvdpal.py).

The widgets turn them into ordinary blocks (tables with colour swatches), so both renderers draw them.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from .markup import Heading, Para, Table, Span, span

VISIONS = ["normal", "protanopia", "deuteranopia", "tritanopia", "achromatopsia"]
VISION_LABEL = {
    "normal": "Normal",
    "protanopia": "Protanopia",
    "deuteranopia": "Deuteranopia",
    "tritanopia": "Tritanopia",
    "achromatopsia": "Grey",
}


@dataclass
class Palette:
    name: str  # cvf05.01
    colors: list[str]  # '#RRGGBB'
    views: dict[str, list[str]]  # vision -> simulated colours
    minima: dict[str, float]  # vision -> smallest dE2000

    @property
    def quality(self) -> float:
        return min(v for k, v in self.minima.items() if k != "achromatopsia")


@dataclass
class Gray:
    n: int
    levels: list[str]
    minimum: float


def _hex_file(p: Path) -> list[str]:
    return ["#" + ln.strip().upper() for ln in p.read_text().split() if ln.strip()]


def _report(p: Path) -> tuple[dict[str, list[str]], dict[str, float]]:
    """A cvfNN-XXXX.txt report: the colours as seen in each vision, and the smallest difference in each."""
    lines = p.read_text().splitlines()
    names = [w.strip("()* ") for w in re.split(r"\s{3,}", lines[0].split("color", 1)[1].strip())]
    views: dict[str, list[str]] = {k: [] for k in names}
    minima: dict[str, float] = {}
    for ln in lines[1:]:
        if re.match(r"\s+C\d+\s", ln):
            for k, h in zip(names, re.findall(r"#[0-9a-fA-F]{6}", ln)):
                views[k].append(h.upper())
        elif "lowest" in ln:
            for k, v in zip(names, re.findall(r"\d+\.\d+", ln)):
                minima[k] = float(v)
            break
    return views, minima


class Palettes:
    def __init__(self, root: Path):
        self.root = root
        self.gray: dict[int, Gray] = {}
        self.cvf: dict[int, list[Palette]] = {}
        self.status: dict[int, dict] = {}
        self.load()

    def load(self) -> None:
        gdir = self.root / "grayscale"
        for hx in sorted(gdir.glob("grayscale??.hex")):
            n = int(hx.stem[-2:])
            first = (gdir / f"{hx.stem}.txt").read_text().splitlines()[0]
            self.gray[n] = Gray(n, _hex_file(hx), float(first.split("->")[1]))
        cdir = self.root / "cvf"
        for d in sorted(cdir.glob("cvf??")):
            if not d.is_dir():
                continue
            n = int(d.name[3:])
            pals = []
            for hx in sorted(d.glob(f"{d.name}.??.hex")):
                views, minima = _report(hx.with_suffix(".txt"))
                pals.append(Palette(hx.stem, _hex_file(hx), views, minima))
            if pals:
                self.cvf[n] = pals
        sfile = cdir / "status.json"
        if sfile.exists():
            self.status = {int(k): v for k, v in json.loads(sfile.read_text()).items()}

    def mtime(self) -> float:
        return max((p.stat().st_mtime for p in self.root.rglob("*.hex")), default=0.0)


# ---------------------------------------------------------------------------
# Widgets
# ---------------------------------------------------------------------------

def swatches(colors: list[str]) -> list[Span]:
    return [span("██", "swatch", color=c) for c in colors]


def _num(v: float) -> list[Span]:
    return [span(f"{v:.2f}")]


def _files(base: str, stem: str) -> list[Span]:
    return [
        span("hex", href=f"{base}/{stem}.hex"), span(" "),
        span("pal", href=f"{base}/{stem}.pal"), span(" "),
        span("png", href=f"{base}/{stem}.png"),
    ]


def grayscale_table(p: Palettes) -> list:
    rows = []
    for n, g in sorted(p.gray.items()):
        stem = f"grayscale{n:02d}"
        rows.append([[span(f"{n:2d}")], swatches(g.levels), _num(g.minimum), _files("/files/grayscale", stem)])
    return [Table([[span("N")], [span("Levels")], [span("ΔE00")], [span("Files")]], rows, ["r", "l", "r", "l"])]


def _count(x: int, digits: int = 0) -> str:
    """A number of palettes: in full up to a million, then as 2e67 (or 1.65e67 with digits=2)."""
    if x < 1_000_000:
        return f"{x:,}"
    m, e = f"{x:.{digits}e}".split("e")
    return f"{m}e{int(e)}"


def status_label(st: dict | None) -> str:
    """How much of a size has been searched, against all its palettes, in a few characters (see tools/import_cvdpal.py).

    all 116,137     every palette was evaluated, or an exhaustive search ruled them all out (exact, proven)
    6 % of 4e19     an exhaustive search is running, with its share done so far
    10,414 of 2e67  local search: the good palettes saved, of all the palettes; * if the best had the fine check
    """
    if not st:
        return ""
    kind = st["kind"]
    space = _count(st["space"]) if "space" in st else "?"
    if kind in ("exact", "proven"):
        return f"all {space}"
    if kind == "proving":
        return f"{st['progress']:.0%} of {space}".replace("%", " %")
    return f"{st.get('optima', 0):,} of {space}" + ("*" if st.get("refined") else "")


def status_text(st: dict | None) -> str:
    """The same at length, for the page of the size."""
    if not st:
        return ""
    kind = st["kind"]
    n = st.get("space", 0)
    space = _count(n, 2)
    if kind == "exact":
        text = ("Exact: there is only one palette of this size." if n == 1
                else f"Exact: all {space} palettes of this size were evaluated.")
    elif kind == "proven":
        text = (f"Proven: an exhaustive search covered all {space} palettes of this size, "
                "and none of them is better than the best one shown.")
    elif kind == "proving":
        share = f"{st['progress']:.1%}".replace("%", " %")
        text = (f"Proof running: the exhaustive search has covered {share} of the {space} palettes "
                "of this size so far; the best one shown is the best found.")
    else:
        climbs = f"after at least {st['runs']:,} climbs, " if st.get("runs") else ""
        text = (f"Local search: {climbs}{st.get('optima', 0):,} good palettes are saved of the {space} "
                "possible ones of this size. "
                "That is a vanishing sample of the whole, so the best one shown is only the best found so far.")
        text += (" The best palette also had the fine check: its neighbourhood was searched with all its colours "
                 "moving at once, as far as the time limit allowed." if st.get("refined")
                 else " The fine check of the best palette's neighbourhood is still to come.")
    if st.get("updated"):
        text += f" Last searched {st['updated']}."
    return text


def cvf_table(p: Palettes) -> list:
    rows = []
    for n, pals in sorted(p.cvf.items()):
        name = f"CVF{n:02d}"
        rows.append([
            [span(name, href=f"/cvf/{n:02d}")],
            swatches(pals[0].colors),
            _num(pals[0].quality),
            [span(status_label(p.status.get(n)), "muted")],
        ])
    return [Table([[span("Size")], [span("Best palette")], [span("ΔE00")], [span("Searched")]],
                  rows, ["l", "l", "r", "r"])]


def cvf_size(p: Palettes, n: int) -> list:
    out: list = []
    base = f"/files/cvf/cvf{n:02d}"
    for pal in p.cvf.get(n, []):
        title = pal.name.upper()
        out.append(Heading(3, [span(title), span(f"  ΔE00 {pal.quality:.2f}", "muted")], set(), pal.name.replace(".", "-")))
        rows = []
        # Weakest vision last; normal vision stands out wherever it falls.
        for v in sorted((v for v in VISIONS if v in pal.views), key=lambda v: -pal.minima[v]):
            hi = ("b", "c1") if v == "normal" else ()
            rows.append([[span(VISION_LABEL[v], *hi)], swatches(pal.views[v]), [span(f"{pal.minima[v]:.2f}", *hi)]])
        out.append(Table([[span("Vision")], [span("Seen as")], [span("min")]], rows, ["l", "l", "r"]))
        hexes = " ".join(c[1:] for c in pal.colors)
        out.append(Para([span(hexes, "code")]))
        out.append(Para([span("Download: ", "muted"), *_files(base, pal.name), span(" "),
                         span("report", href=f"{base}/{pal.name}.txt")]))
    return out


def expand(widget, p: Palettes) -> list:
    if widget.name == "grayscale-table":
        return grayscale_table(p)
    if widget.name == "cvf-table":
        return cvf_table(p)
    if widget.name == "cvf-size":
        return cvf_size(p, int(widget.args[0]))
    return [Para([span(f"[unknown widget {widget.name}]")])]


def _mean(a: str, b: str) -> str:
    return "#" + "".join(f"{round((int(a[i:i + 2], 16) + int(b[i:i + 2], 16)) / 2):02X}" for i in (1, 3, 5))


def _ends(colors: list[str]) -> tuple[str, str]:
    """The mean of the two darkest and of the two lightest colours."""
    return _mean(colors[0], colors[1]), _mean(colors[-2], colors[-1])


def paper(p: Palettes) -> dict[str, tuple[str, str]]:
    """The page colours, (dark, light), for each kind of paper a page can ask for in its front matter.

    cvf        the ends of the best palette of the largest size (CVF16.01: 000000 and 000065 give 000032,
               FDEB00 and FFFFFF give FEF580)
    grayscale  the ends of the largest grey palette (GRAYSCALE16: 0C0C0C and F3F3F3)
    plain      black and white, for every other page"""
    out = {"plain": ("#000000", "#FFFFFF")}
    if p.cvf:
        out["cvf"] = _ends(p.cvf[max(p.cvf)][0].colors)
    if p.gray:
        out["grayscale"] = _ends(p.gray[max(p.gray)].levels)
    return out


def plate_shadow(p: Palettes) -> str | None:
    """The shadow of the nameplate: the middle colour of the best three-colour palette."""
    if 3 in p.cvf:
        return p.cvf[3][0].colors[1]
    return None
