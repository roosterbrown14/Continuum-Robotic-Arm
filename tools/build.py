"""Regenerate every deliverable:  python tools/build.py   (~15-25 min, mostly renders and animations)."""
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from armlib.build import build_all   # noqa: E402

if __name__ == "__main__":
    t = time.time()
    table, sweep, rows, val = build_all()
    for k, v in table.items():
        print(f"{k:7s} payload {v['payload_g']:4d} g (safe {v['safe_payload_g']}), bend {v['theta_safe_deg']} deg, reach {v['reach_mm']} mm, "
              f"repeat {v['repeatability_mm']} mm, accuracy {v['accuracy_mm']} mm, base SF {v['base_sf']}")
    bad = [r["file"] for r in rows if not (r["watertight"] and r["fits_245"])]
    print("invalid printable parts:", bad)
    print(f"BUILD DONE in {time.time() - t:.0f} s")
