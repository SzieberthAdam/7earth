"""Copy the published palette files from the cvd-palette project into data/colors/.

    python tools/import_cvdpal.py [--src ../cvd-palette/data] [--status-only]

Only the files a visitor downloads or the site reads are copied (hex, pal, txt, png);
the search state (*.json) is only summed up in cvf/status.json: how far the search of each size has got.
The target folders are emptied first, so palettes dropped from an assortment disappear here too.
--status-only writes cvf/status.json again and copies nothing.

The size of each search space (how many palettes of N colours there are: one colour from each free grey level)
is counted with the cvdpal package of the cvf-palettes project, found next to the data folder; it needs NumPy.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEEP = {".hex", ".pal", ".txt", ".png"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(ROOT.parent / "cvd-palette" / "data"))
    ap.add_argument("--status-only", action="store_true", help="write cvf/status.json only")
    args = ap.parse_args()
    src = Path(args.src)
    dst = ROOT / "data" / "colors"
    for part in () if args.status_only else ("grayscale", "cvf"):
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
    status = cvf_status(src / "cvf", spaces(src.parent, [int(k) for k in _sizes(src / "cvf")]))
    (dst / "cvf" / "status.json").write_text(json.dumps(status, indent=1) + "\n", encoding="utf-8")
    print("status:", {k: v["kind"] for k, v in status.items()})


def _sizes(cdir: Path) -> list[str]:
    return [d.name[3:] for d in sorted(cdir.glob("cvf??")) if d.is_dir()]


def spaces(project: Path, sizes: list[int]) -> dict[int, int]:
    """How many palettes of each size there are: the product of the numbers of colours of the free grey levels
    (black and white are fixed). 116,137 for CVF03, about 1.7e67 for CVF16."""
    sys.path.insert(0, str(project))
    import numpy as np
    from cvdpal import cvf, grayscale
    counts = np.bincount(cvf.all_grays().ravel().astype(np.int64), minlength=256)
    return {n: math.prod(int(counts[g]) for g in grayscale.optimal_palette(n)[1:-1]) for n in sizes}


def _optima(path: Path) -> tuple[int, bool]:
    """How many optima a file holds, and whether the best had the fine check (refined) or came from the
    exhaustive search.  The .npz (cvdpal.cvf.save_state) holds ``minimum`` and ``flags``, one bit per mark of
    ("polished", "refined", "bruteforce"); the old JSON a list of optima with the marks as keys."""
    if path.suffix == ".npz":
        import numpy as np
        with np.load(path, allow_pickle=False) as z:
            mins, flags = z["minimum"], z["flags"]
        if not len(mins):
            return 0, False
        return len(mins), bool(int(flags[int(mins.argmax())]) & 0b110)
    optima = json.loads(path.read_text())["optima"]
    best = max(optima, key=lambda o: o["minimum"])
    return len(optima), bool(best.get("refined") or best.get("bruteforce"))


def _runs(path: Path) -> int:
    """How many local searches (climbs) were counted for the size: from 2026-12-05 on, the earlier ones are not."""
    from cvdpal import cvf  # on sys.path since spaces()
    return cvf.load_counts(path).get("runs", 0)


def cvf_status(cdir: Path, space: dict[int, int] | None = None) -> dict:
    """For each size: how far the search has got.

    exact       every palette was evaluated (2 and 3 colours)
    proven      the exhaustive search is complete
    proving     the exhaustive search is running; progress is the share of its tasks done
    local       local search only; refined tells whether the best palette had the fine check

    optima is the number of good palettes saved (local optima and their close variants), runs the local searches
    counted, space the number of possible palettes of the size.
    """
    out = {}
    for d in sorted(cdir.glob("cvf??")):
        if not d.is_dir():
            continue
        n = int(d.name[3:])
        opt = cdir / f"cvf{n:02d}.optima.npz"
        if not opt.exists():
            opt = cdir / f"cvf{n:02d}.optima.json"  # the format before 2026-12-13
        bf = cdir / f"cvf{n:02d}.bruteforce.json"
        st: dict = {"kind": "local"}
        if n <= 3 or not opt.exists():
            st = {"kind": "exact"}
        else:
            count, refined = _optima(opt)
            st["optima"] = count
            st["refined"] = refined
            if runs := _runs(opt):
                st["runs"] = runs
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
        if space and n in space:
            st["space"] = space[n]
        out[f"{n:02d}"] = st
    return out


if __name__ == "__main__":
    main()
