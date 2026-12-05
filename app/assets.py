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
