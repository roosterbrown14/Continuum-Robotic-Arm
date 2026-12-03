"""Interference check of every arm configuration at several poses (manifold3d mesh booleans, AABB prefilter).
Intentional press fits (tendon-guide bushings in the segment holes, 0.05 mm) are listed as allowed.
    python tools/validate.py   -> data/interference.json"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from armlib.arm import Arm                    # noqa: E402
from armlib.kinematics import CONFIGS, theta_limit   # noqa: E402

TOL = 1.0   # mm^3
ALLOWED_PREFIX = [("segment", "guide")]       # press-fit bushings


def allowed(a, b):
    return any((a.startswith(x) and b.startswith(y)) or (a.startswith(y) and b.startswith(x)) for x, y in ALLOWED_PREFIX)


def check(arm):
    items = [(p.name, p.mesh) for p in arm.parts if p.kind != "tendon"]
    B = np.array([m.bounds for _, m in items])
    hits, n = [], 0
    for i in range(len(items)):
        lo, hi = B[i]
        for j in np.where(np.all(B[i + 1:, 0] < hi - 0.05, axis=1) & np.all(B[i + 1:, 1] > lo + 0.05, axis=1))[0] + i + 1:
            a, b = items[i][0], items[j][0]
            if allowed(a, b):
                continue
            n += 1
            r = trimesh.boolean.intersection([items[i][1], items[j][1]], engine="manifold")
            v = abs(r.volume) if len(r.faces) else 0.0
            if v > TOL:
                hits.append(dict(a=a, b=b, mm3=round(v, 1)))
    return n, hits


if __name__ == "__main__":
    out = {}
    for cfg, ns in CONFIGS.items():
        lim = theta_limit(ns)
        for th, ph, g in ((0.0, 0.0, 0.0), (lim, math.radians(90), 1.0), (lim, math.radians(30), 0.5), (0.5 * lim, math.radians(250), 0.0)):
            key = f"{cfg}_th{math.degrees(th):.0f}_ph{math.degrees(ph):.0f}_g{g:.1f}"
            n, hits = check(Arm(cfg, (th, ph, g)))
            out[key] = dict(pairs_checked=n, interferences=hits)
            print(f"{key:32s} pairs {n:4d}  interferences {len(hits)}", hits[:3])
    (ROOT / "data" / "interference.json").write_text(json.dumps(out, indent=1))
