# 7earth

The international, English-language pages of SZIEBERTH Ádám: a newspaper set on a character grid.

The site is static: a Python build makes every page as an HTML file, and GitHub Pages serves them at <https://7earth.xyz/>.
See [PAGES.md](PAGES.md) for the setup.

## Two forms of every page

Every page is written once, in Markdown, and built in two forms.

- **Modern**: semantic HTML laid on a character grid, after the idea of [The Monospace Web](https://owickstrom.github.io/the-monospace-web/).
  Every box is a whole number of cells, 1ch wide and one line (`--lh`) tall.
  Headings can be set at double or triple size (`{.x2}`, `{.x3}`), and then each letter takes 2×2 or 3×3 cells.
  Add `?grid` to an address to see the grid.
- **Legacy**: the form of the old site, one `<PRE>` of hard-wrapped, justified lines of 64 columns, coloured with `<FONT COLOR>`.
  It works in Lynx, Links, ELinks, w3m and browsers without CSS.
  The lines are no longer broken by hand: the renderer wraps and justifies the same source.
  Every line is padded to the same width, so `<CENTER>` puts the block in the middle with its lines aligned.

The legacy form is at `/legacy/…` (the dark issue) and `/legacy/light/…` (the light issue).
A static host cannot choose the form by the browser, so the modern pages link to the legacy ones, and the modern HTML stays readable in text browsers as well.

## Layout

```text
app/
  build.py         the static build: python -m app.build [--out _site]
  __main__.py      local preview: python -m app [--dev] [--port 8080]
  server.py        the preview server, with the same addresses as the build
  assets.py        static file addresses with fingerprints
  site.py          content in, pages out; front page and article layouts
  markup.py        the Markdown dialect, parsed into blocks
  modern.py        blocks to grid HTML
  legacy.py        blocks to hard-wrapped <PRE> lines
  masthead.py      the 7EARTH nameplate (text for legacy, SVG on the grid for modern)
  palettes.py      GRAYSCALE and CVF data, and the widgets that show them
  static/          CSS, fonts, the grid and mode scripts
content/           the articles; index.md holds the front page settings
data/colors/       palette files copied from the cvd-palette project
tools/             import_cvdpal.py
tests/
.github/workflows/ pages.yml: test, build and publish on every push to main
```

## Writing

An article is a Markdown file in `content/` with TOML front matter:

```text
+++
title = "A palette for every eye"
short = "CVF palettes"        # name in the top bar
deck = "One-sentence summary under the title."
section = "Palettes"          # the kicker above the title
date = 2026-12-04
rank = 1                      # front page order; 1 is the lead story
tags = ["Palettes"]           # topics: the top row and /archive/<topic>
excerpt = 3                   # paragraphs of the lead story on the front page
theme = "paper"               # optional: font and colours
paper = "cvf"                 # optional: background from a palette ("cvf" or "grayscale")
+++
```

Besides ordinary Markdown:

- `## Heading {.x2 .c2 #anchor}`: size, colour (`c1`–`c5`), anchor.
- `[text]{.c4}`: coloured text.
- `::: cvf-table`, `::: grayscale-table`: the palette tables.

The front page is built from the articles: the topics on top, the lead story (rank 1) with its excerpt, the others as teasers in the right-hand column.
`/archive` lists every article, newest first, and `/archive/<topic>` those of one topic.
A page with `hidden = true` (like `about.md`, linked from the top right of the front page) stays off the front page and the archive.

The top left of the front page names the issue: MODERN DARK ISSUE, MODERN LIGHT ISSUE, OLD DARK ISSUE or OLD LIGHT ISSUE.
MODERN and OLD lead to the other form, in the same mode; DARK and LIGHT switch the mode.
The modern form follows the browser's colour scheme until the reader chooses; the choice is kept in the browser (`localStorage`, `static/js/mode.js`).
The old form needs no JavaScript: its dark issue is under `/legacy/`, its light issue under `/legacy/light/`, and DARK and LIGHT are links between them.

The page backgrounds are black and white, except where an article asks for a palette's paper with `paper` in its front matter.
`paper = "cvf"` gives the means of the two darkest and of the two lightest colours of the current CVF16.01 (dark 000032, light FEF580 on 2026-12-05); the CVF size pages use it too.
`paper = "grayscale"` gives the same from GRAYSCALE16 (dark 0C0C0C, light F3F3F3).
The shadow of the nameplate is the middle colour of CVF03.01.
All of them are computed from the palette data at build time.

## Themes and fonts

A theme is a block of CSS variables in `app/static/css/site.css`: `--font` and the colours.
The default, `paper`, is IBM Plex Mono (OFL) in regular, bold, italic and bold italic, dark ink on light paper, swapped under `prefers-color-scheme: dark`.
To add a theme, add the font's `@font-face` and a `[data-theme="name"]` block, then set `theme = "name"` in an article.

The nameplate and the colour swatches are drawn as cells, not as block glyphs, so they stay on the grid in any font.

## Palette data

```bash
python tools/import_cvdpal.py
```

copies the published files (hex, pal, txt, png) from `../cvd-palette/data` into `data/colors/`.
The tables and the CVF size pages are built from them.

## Build, preview and tests

```bash
python -m app.build
```

writes the whole site into `_site/`; it needs only the Python standard library (3.11 or newer).

```bash
pip install -r requirements.txt
python -m app --dev --port 8137
```

starts a local preview with the same addresses, at <http://127.0.0.1:8137/>.
With `--dev` the pages are made again whenever a content, data or static file changes; changes to the Python code need a restart.

```bash
python -m unittest
```

## Licence

- The code (`app/`, `tools/`, `tests/`, the workflow): [MIT](LICENSE).
- The articles in `content/`: [CC BY 4.0](content/LICENSE).
- The palette files in `data/colors/`: [CC0 1.0](data/colors/LICENSE), public domain.
- IBM Plex Mono in `app/static/fonts/`: [SIL Open Font License 1.1](app/static/fonts/ibmplexmono-OFL.txt).
- Quotations in the articles belong to their authors.
