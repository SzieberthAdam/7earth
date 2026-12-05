"""Local preview: python -m app [--dev] [--host 127.0.0.1] [--port 8080]

--dev makes the pages again whenever a content file, the palette data or a static file changes.
The published site is the static build: python -m app.build (see PAGES.md).
"""

from __future__ import annotations

import argparse
import logging
import os
from pathlib import Path

from aiohttp import web

from .server import create_app

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    ap = argparse.ArgumentParser(prog="python -m app")
    ap.add_argument("--dev", action="store_true", help="rebuild pages when the content changes")
    ap.add_argument("--host", default=os.environ.get("HOST", "127.0.0.1"))
    ap.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8080")))
    ap.add_argument("--content", default=str(ROOT / "content"))
    ap.add_argument("--data", default=str(ROOT / "data"))
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    app = create_app(Path(args.content), Path(args.data), dev=args.dev)
    web.run_app(app, host=args.host, port=args.port, access_log=None)


if __name__ == "__main__":
    main()
