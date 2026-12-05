"""The 7EARTH nameplate: block letters with a drop shadow.

One bitmap, two drawings.
The legacy page prints it as text (full blocks, light shade for the shadow).
The modern page draws the same cells as an SVG laid on the character grid (one cell = 1ch x 1 line),
so it does not depend on the block glyphs of whichever monospace font a theme uses.
"""

from __future__ import annotations

from html import escape

LETTERS = {
    "7": ["#######", "     ##", "    ## ", "   ##  ", "   ##  "],
    "E": ["#######", "##     ", "#####  ", "##     ", "#######"],
    "A": [" ##### ", "##   ##", "#######", "##   ##", "##   ##"],
    "R": ["###### ", "##   ##", "###### ", "##  ## ", "##   ##"],
    "T": ["########", "   ##   ", "   ##   ", "   ##   ", "   ##   "],
    "H": ["##   ##", "##   ##", "#######", "##   ##", "##   ##"],
}

GAP = 2


def bitmap(word: str = "7EARTH") -> list[str]:
    """Rows of '#' (letter), '+' (shadow) and ' '."""
    rows = [(" " * GAP).join(LETTERS[c][r] for c in word) for r in range(5)]
    w, h = len(rows[0]) + 1, len(rows) + 1
    grid = [[" "] * w for _ in range(h)]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "#":
                grid[y][x] = "#"
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "#" and grid[y + 1][x + 1] == " ":
                grid[y + 1][x + 1] = "+"
    return ["".join(r).rstrip().ljust(w) for r in grid]


def text_lines(word: str = "7EARTH") -> list[tuple[str, str]]:
    """Per row: the text, and the same row with the shadow cells only (for colouring)."""
    return [(r.replace("#", "█").replace("+", "░"), r) for r in bitmap(word)]


# A character cell in viewBox units: 0.6em wide (the advance of most monospace fonts) by 1.25em tall (one grid line).
CELL_W, CELL_H = 12, 25


def svg(word: str = "7EARTH") -> str:
    rows = bitmap(word)
    w, h = len(rows[0]), len(rows)
    rects = {"#": [], "+": []}
    for y, row in enumerate(rows):
        x = 0
        while x < w:
            ch = row[x]
            if ch in rects:
                x0 = x
                while x < w and row[x] == ch:
                    x += 1
                rects[ch].append(f'<rect x="{x0 * CELL_W}" y="{y * CELL_H}" width="{(x - x0) * CELL_W}" height="{CELL_H}"/>')
            else:
                x += 1
    return (
        f'<svg class="nameplate" role="img" aria-label="{escape(word)}" viewBox="0 0 {w * CELL_W} {h * CELL_H}" '
        f'preserveAspectRatio="none" style="--cols:{w};--rows:{h}" xmlns="http://www.w3.org/2000/svg">'
        f'<title>{escape(word)}</title>'
        f'<g class="shadow">{"".join(rects["+"])}</g><g class="ink">{"".join(rects["#"])}</g></svg>'
    )


if __name__ == "__main__":
    for line, _ in text_lines():
        print(line)
