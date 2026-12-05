"""The static files (CSS, JS, fonts) and their fingerprinted addresses."""

from __future__ import annotations

import hashlib
from pathlib import Path

STATIC = Path(__file__).parent / "static"

_versions: dict[str, str] = {}


def static_url(path: str) -> str:
    """A static file's URL with a fingerprint of its content (?v=...), so a changed file gets a new address."""
    f = STATIC / path
    try:
        key = f"{path}:{f.stat().st_mtime}"
    except OSError:
        return f"/static/{path}"
    if key not in _versions:
        _versions[key] = hashlib.sha1(f.read_bytes()).hexdigest()[:8]
    return f"/static/{path}?v={_versions[key]}"


def static_stamp() -> float:
    return max((f.stat().st_mtime for f in STATIC.rglob("*") if f.is_file()), default=0.0)


def favicon_svg(color: str) -> str:
    """The site icon: a plain square of one colour."""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1"><rect width="1" height="1" fill="{color}"/></svg>\n'


def favicon_ico(color: str, size: int = 32) -> bytes:
    """The same square as a Windows icon, for browsers without SVG icons (and for /favicon.ico, which old ones ask for).
    One 32-bit BMP image; written by hand, so the build needs nothing beyond the standard library."""
    import struct
    r, g, b = (int(color.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    pixels = bytes((b, g, r, 255)) * (size * size)
    mask = bytes(((size + 31) // 32) * 4 * size)  # AND mask: all opaque
    header = struct.pack("<IiiHHIIiiII", 40, size, size * 2, 1, 32, 0, len(pixels) + len(mask), 0, 0, 0, 0)
    image = header + pixels + mask
    return (struct.pack("<HHH", 0, 1, 1)
            + struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(image), 6 + 16)
            + image)
