"""Build the whole site as static files, for GitHub Pages or any plain web server.

    python -m app.build [--out _site] [--domain 7earth.xyz]

Every page is written as an .html file; GitHub Pages serves /about from about.html.

    /                     index.html                 modern front page
    /about                about.html                 modern pages
    /cvf/06               cvf/06.html
    /legacy/              legacy/index.html          the dark legacy issue
    /legacy/about         legacy/about.html
    /legacy/light/        legacy/light/index.html    the light legacy issue
    /static/...           the CSS, JS and fonts
    /files/...            the palette files (data/colors)
    favicon.svg, favicon.ico  the icon: a square of the middle colour of CVF03.01
    404.html, robots.txt, CNAME, .nojekyll
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from .assets import STATIC, favicon_ico, favicon_svg, static_url
from .site import Site

ROOT = Path(__file__).resolve().parent.parent


def _write(out: Path, rel: str, html: str) -> None:
    f = out / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(html, encoding="utf-8", newline="\n")


def build(out: Path, content: Path, data: Path, domain: str | None = None) -> int:
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    site = Site(content, data, static_url)
    n = 0
    for path in site.pages:
        name = f"{path}.html" if path else "index.html"
        _write(out, name, site.render(path, "modern"))
        _write(out, f"legacy/{name}", site.render(path, "legacy"))
        _write(out, f"legacy/light/{name}", site.render(path, "legacy", "light"))
        n += 3
    _write(out, "404.html", site.not_found("modern"))
    shutil.copytree(STATIC, out / "static")
    shutil.copytree(data / "colors", out / "files")
    _write(out, "favicon.svg", favicon_svg(site.icon))
    (out / "favicon.ico").write_bytes(favicon_ico(site.icon))
    _write(out, "robots.txt", "User-agent: *\nDisallow:\n")
    _write(out, ".nojekyll", "")  # serve the files as they are, without Jekyll
    if domain:
        _write(out, "CNAME", domain + "\n")
    return n


def main() -> None:
    ap = argparse.ArgumentParser(prog="python -m app.build")
    ap.add_argument("--out", default=str(ROOT / "_site"))
    ap.add_argument("--content", default=str(ROOT / "content"))
    ap.add_argument("--data", default=str(ROOT / "data"))
    ap.add_argument("--domain", default=None, help="write a CNAME file with this domain")
    args = ap.parse_args()
    n = build(Path(args.out), Path(args.content), Path(args.data), args.domain)
    print(f"{n} pages written to {args.out}")


if __name__ == "__main__":
    main()
