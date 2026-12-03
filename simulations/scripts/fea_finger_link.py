"""2-D linear-elastic plane-stress FEA (scikit-fem) of the proximal finger link, the most heavily loaded printed part
of the gripper.  This IS a finite-element analysis that was actually run; it is a simplified 2-D model (see the
assumptions in simulations/assumptions/fea_finger_link.md), not a 3-D analysis and not a test.

Run:  python simulations/scripts/fea_finger_link.py      -> simulations/results/fea_finger_link.{png,json}
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial import Delaunay
from shapely.geometry import Point, Polygon, box
from shapely.prepared import prep
from skfem import Basis, BilinearForm, ElementTriP1, ElementVector, MeshTri, condense, solve
from skfem.helpers import ddot, sym_grad, trace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from armlib.cadparts import FINGER, TOL  # noqa: E402

E, NU = 2800.0, 0.35            # MPa, printed PLA (ASSUMED, typical for 100 % in-plane perimeters)
SIGMA_ALLOW = 20.0              # MPa, design allowable (printed PLA ~ 35-50 MPa UTS in-plane; derated for creep, voids)
LOADS = dict(F_pad=5.0, F_mid=3.0, T_axial=12.0)   # N: pad contact (4x the predicted 1.3 N), distal reaction, tendon compression


def geometry():
    L, th, w, pin = FINGER["L1"], FINGER["th"], FINGER["w"], FINGER["pin"]
    r = th / 2 - 0.3
    outer = box(-th / 2 + r, -th / 2 + r, th / 2 - r, L + th / 2 - r).buffer(r, quad_segs=16)
    holes = [Point(0, 0).buffer(pin / 2 + TOL["pin_clear"], quad_segs=24), Point(0, L).buffer(pin / 2 + TOL["pin_clear"], quad_segs=24)]
    pad = box(-th / 2 - 0.5, L / 2 - (L - 14) / 2, -th / 2 + 1.7, L / 2 + (L - 14) / 2)
    shape = outer.difference(pad)
    for h in holes:
        shape = shape.difference(h)
    return shape, L, th, w


def thickness(x, z, L, w):
    """Out-of-plane thickness: full width w, reduced to w - (w/2 + 0.6) in the clevis slot at the top end."""
    return np.where(z > L - 5.0, w - (w / 2 + 0.6), w)


def mesh(shape, h=0.35):
    minx, miny, maxx, maxy = shape.bounds
    xs, ys = np.meshgrid(np.arange(minx, maxx + h, h), np.arange(miny, maxy + h, h))
    pts = np.c_[xs.ravel(), ys.ravel()]
    P = prep(shape.buffer(-h * 0.3))
    pts = pts[[P.contains(Point(p)) for p in pts]]
    bnd = []
    for ring in [shape.exterior] + list(shape.interiors):
        n = max(int(ring.length / (h * 0.7)), 8)
        bnd += [ring.interpolate(t, normalized=True).coords[0] for t in np.linspace(0, 1, n, endpoint=False)]
    pts = np.vstack([pts, np.array(bnd)])
    tri = Delaunay(pts)
    Ps = prep(shape)
    keep = [Ps.contains(Point(pts[s].mean(0))) for s in tri.simplices]
    t = tri.simplices[keep]
    used = np.unique(t)
    remap = -np.ones(len(pts), int)
    remap[used] = np.arange(len(used))
    return MeshTri(pts[used].T, remap[t].T)


def run(out_dir=ROOT / "simulations" / "results"):
    out_dir.mkdir(parents=True, exist_ok=True)
    shape, L, th, w = geometry()
    m = mesh(shape)
    basis = Basis(m, ElementVector(ElementTriP1()))
    lam = E * NU / (1 - NU ** 2)                   # plane-stress lambda*
    mu = E / (2 * (1 + NU))

    @BilinearForm
    def stiff(u, v, wp):
        t = thickness(wp.x[0], wp.x[1], L, w)
        eu, ev = sym_grad(u), sym_grad(v)
        return t * (lam * trace(eu) * trace(ev) + 2 * mu * ddot(eu, ev))

    K = stiff.assemble(basis)
    p = m.p
    nd = basis.nodal_dofs                               # shape (2, n_nodes)
    f = np.zeros(basis.N)
    # base pin: nodes on the lower hole boundary, fixed (pin bears on the hole; conservative full fixity)
    r_hole = FINGER["pin"] / 2 + TOL["pin_clear"]
    base = np.where(np.hypot(p[0], p[1]) < r_hole + 0.05)[0]
    mid = np.where(np.hypot(p[0], p[1] - L) < r_hole + 0.05)[0]
    pad = np.where((p[0] < -th / 2 + 1.75) & (p[0] > -th / 2 + 1.6) & (np.abs(p[1] - L / 2) < (L - 14) / 2 - 0.5))[0]
    if len(pad) == 0:
        pad = np.where((np.abs(p[1] - L / 2) < (L - 14) / 2) & (p[0] < -th / 2 + 2.0))[0]
    f[nd[0, pad]] += LOADS["F_pad"] / len(pad)          # contact pushes the pad outward (+x)
    upper = mid[p[1, mid] > L]                          # mid pin bears on the upper half of its hole
    f[nd[0, upper]] += LOADS["F_mid"] / len(upper)
    f[nd[1, upper]] += -LOADS["T_axial"] / len(upper)   # tendon pulls the distal link toward the palm: compression
    D = np.concatenate([nd[0, base], nd[1, base]])
    u = solve(*condense(K, f, D=D))
    # element stresses (constant strain triangles)
    ux, uz = u[nd[0]], u[nd[1]]
    t = m.t
    vm = np.zeros(t.shape[1])
    for e in range(t.shape[1]):
        xy = p[:, t[:, e]]
        Bm = np.array([[1, *xy[:, 0]], [1, *xy[:, 1]], [1, *xy[:, 2]]])
        inv = np.linalg.inv(Bm)
        dN = inv[1:, :]                                 # dN/dx, dN/dz
        exx = dN[0] @ ux[t[:, e]]; ezz = dN[1] @ uz[t[:, e]]
        gxz = dN[1] @ ux[t[:, e]] + dN[0] @ uz[t[:, e]]
        sxx = lam * (exx + ezz) + 2 * mu * exx
        szz = lam * (exx + ezz) + 2 * mu * ezz
        txz = mu * gxz
        vm[e] = math.sqrt(sxx ** 2 - sxx * szz + szz ** 2 + 3 * txz ** 2)
    # ignore the elements touching the point-loaded / fixed nodes (singular stress at idealised supports)
    near = np.isin(t, np.concatenate([base, upper])).any(axis=0)
    vm_max = float(vm[~near].max())
    vm_all = float(vm.max())
    disp = float(np.hypot(ux, uz).max())
    res = dict(model="2-D plane stress, linear elastic, CST elements (scikit-fem)", nodes=int(p.shape[1]), elements=int(t.shape[1]),
               E_MPa=E, nu=NU, loads_N=LOADS, max_von_mises_MPa=round(vm_max, 2), max_von_mises_incl_supports_MPa=round(vm_all, 2),
               max_displacement_mm=round(disp, 4), allowable_MPa=SIGMA_ALLOW, safety_factor=round(SIGMA_ALLOW / vm_max, 1))
    (out_dir / "fea_finger_link.json").write_text(json.dumps(res, indent=1))
    fig, axs = plt.subplots(1, 2, figsize=(9, 7.5), dpi=130)
    sc = 200.0
    tp = axs[0].tripcolor(p[0] + sc * ux, p[1] + sc * uz, t.T, facecolors=vm, cmap="viridis", vmax=np.percentile(vm[~near], 99.5))
    fig.colorbar(tp, ax=axs[0], label="von Mises stress (MPa)", shrink=0.8)
    axs[0].set_aspect("equal"); axs[0].set_title(f"von Mises (deformation x{sc:.0f})", fontsize=9, loc="left")
    axs[1].triplot(p[0], p[1], t.T, lw=0.15, color="#555")
    axs[1].plot(p[0, base], p[1, base], ".", color="#d03238", ms=3, label="fixed (base pin)")
    axs[1].plot(p[0, pad], p[1, pad], ".", color="#257de0", ms=3, label=f"pad load {LOADS['F_pad']} N")
    axs[1].plot(p[0, upper], p[1, upper], ".", color="#f47230", ms=3, label="distal pin reaction")
    axs[1].set_aspect("equal"); axs[1].legend(fontsize=7, loc="lower right", frameon=False)
    axs[1].set_title(f"mesh: {res['nodes']} nodes, {res['elements']} elements", fontsize=9, loc="left")
    fig.suptitle(f"Proximal finger link: FEA (2-D plane stress). Max {vm_max:.2f} MPa, SF {res['safety_factor']} vs {SIGMA_ALLOW:.0f} MPa",
                 x=0.02, ha="left", fontsize=11, weight="bold")
    fig.tight_layout()
    fig.savefig(out_dir / "fea_finger_link.png", facecolor="white")
    plt.close(fig)
    return res


if __name__ == "__main__":
    print(json.dumps(run(), indent=1))
