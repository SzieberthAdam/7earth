"""A local preview server: the same addresses and pages as the static build (app/build.py), made on request.

The site itself is static and lives on GitHub Pages; this server is for writing.
With --dev the pages are made again whenever a content file, the palette data or a static file changes.
"""

from __future__ import annotations

import logging

from aiohttp import web

from .assets import STATIC, favicon_ico, favicon_svg, static_stamp, static_url
from .site import Site

log = logging.getLogger("7earth")
SITE = web.AppKey("site", Site)
DEV = web.AppKey("dev", bool)


def _site(request: web.Request) -> Site:
    site = request.app[SITE]
    if request.app[DEV]:
        if site.stale():
            log.info("content changed, rebuilding")
            site.build()
        # The pages carry the fingerprints of the static files, so a changed stylesheet needs new pages.
        stamp = static_stamp()
        if stamp != getattr(site, "static_stamp", None):
            site.static_stamp = stamp
            site.cache.clear()
    return site


def _page(request: web.Request, path: str, form: str, mode: str | None = None) -> web.Response:
    site = _site(request)
    path = path.strip("/")
    if path.endswith(".html"):
        path = path[:-5]
    if path == "index":
        path = ""
    html = site.render(path, form, mode)
    status = 200
    if html is None:
        html, status = site.not_found(form, mode), 404
    return web.Response(text=html, status=status, content_type="text/html", charset="utf-8",
                        headers={"Cache-Control": "no-cache"})


async def page(request: web.Request) -> web.Response:
    return _page(request, request.match_info.get("path", ""), "modern")


async def legacy_page(request: web.Request) -> web.Response:
    return _page(request, request.match_info.get("path", ""), "legacy")


async def legacy_light_page(request: web.Request) -> web.Response:
    return _page(request, request.match_info.get("path", ""), "legacy", "light")


async def favicon(request: web.Request) -> web.Response:
    color = _site(request).icon
    if request.path.endswith(".svg"):
        return web.Response(text=favicon_svg(color), content_type="image/svg+xml")
    return web.Response(body=favicon_ico(color), content_type="image/x-icon")


async def robots(request: web.Request) -> web.Response:
    return web.Response(text="User-agent: *\nDisallow:\n")


def create_app(content, data, dev: bool = False) -> web.Application:
    app = web.Application()
    app[SITE] = Site(content, data, static_url)
    app[DEV] = dev
    app.router.add_get("/robots.txt", robots)
    app.router.add_get("/favicon.svg", favicon)
    app.router.add_get("/favicon.ico", favicon)
    app.router.add_static("/static/", STATIC)
    app.router.add_static("/files/", data / "colors")
    app.router.add_get("/legacy/light", legacy_light_page)
    app.router.add_get("/legacy/light/{path:.*}", legacy_light_page)
    app.router.add_get("/legacy", legacy_page)
    app.router.add_get("/legacy/{path:.*}", legacy_page)
    app.router.add_get("/{path:.*}", page)
    return app
