"""Copy the published palette files from the cvd-palette project into data/colors/.

    python tools/import_cvdpal.py [--src ../cvd-palette/data]

Only the files a visitor downloads or the site reads are copied (hex, pal, txt, png);
the search state (*.json) is only summed up in cvf/status.json: how far the search of each size has got.
The target folders are emptied first, so palettes dropped from an assortment disappear here too.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEEP = {".hex", ".pal", ".txt", ".png"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(ROOT.parent / "cvd-palette" / "data"))
    args = ap.parse_args()
    src = Path(args.src)
    dst = ROOT / "data" / "colors"
    for part in ("grayscale", "cvf"):
        out = dst / part
        if out.exists():
            shutil.rmtree(out)
        n = 0
        for f in sorted((src / part).rglob("*")):
            if f.is_file() and f.suffix in KEEP:
                target = out / f.relative_to(src / part)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, target)
                n += 1
        print(f"{part}: {n} files")
    status = cvf_status(src / "cvf")
    (dst / "cvf" / "status.json").write_text(json.dumps(status, indent=1) + "\n", encoding="utf-8")
    print("status:", {k: v["kind"] for k, v in status.items()})


def cvf_status(cdir: Path) -> dict:
    """For each size: how far the search has got.

    exact       every palette was evaluated (2 and 3 colours)
    proven      the exhaustive search is complete
    proving     the exhaustive search is running; progress is the share of its tasks done
    local       local search only; refined tells whether the best palette had the fine check
    """
    out = {}
    for d in sorted(cdir.glob("cvf??")):
        if not d.is_dir():
            continue
        n = int(d.name[3:])
        opt = cdir / f"cvf{n:02d}.optima.json"
        bf = cdir / f"cvf{n:02d}.bruteforce.json"
        st: dict = {"kind": "local"}
        if n <= 3 or not opt.exists():
            st = {"kind": "exact"}
        else:
            optima = json.loads(opt.read_text())["optima"]
            best = max(optima, key=lambda o: o["minimum"])
            st["optima"] = len(optima)
            st["refined"] = bool(best.get("refined") or best.get("bruteforce"))
            if bf.exists():
                b = json.loads(bf.read_text())
                if b.get("complete"):
                    st["kind"] = "proven"
                else:
                    st["kind"] = "proving"
                    st["progress"] = len(b["done"]) / math.ceil(b["colours"] / b["task"])
        files = [f for f in (opt, bf) if f.exists()]
        if files:
            st["updated"] = dt.date.fromtimestamp(max(f.stat().st_mtime for f in files)).isoformat()
        out[f"{n:02d}"] = st
    return out


if __name__ == "__main__":
    main()
