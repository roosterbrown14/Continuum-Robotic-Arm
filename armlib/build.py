"""Generate every deliverable: CAD (STL / STEP), assemblies, exploded models, renders, animations, drawings,
analysis data, charts, BOM, validation."""
from __future__ import annotations

import csv
import io
import json
import math
from pathlib import Path

import cadquery as cq
import imageio.v2 as imageio
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh

from . import analysis as A
from . import charts, drawings, export, render
from .arm import Arm
from .cadparts import PRINT
from .geometry import CQ, cq_of, mesh_of
from .kinematics import CONFIGS, G0, theta_limit

ROOT = Path(__file__).resolve().parents[1]
RHO_PLA = 1.24e-3            # g / mm^3
FILL = 0.55                  # effective solid fraction of a 40 % infill, 4-wall part (estimate)

# printable parts: (file name, builder, params, effective fill, qty per medium arm, subsystem)
PRINTABLE = [
    ("segment", "segment", {}, 0.60, 8, "arm"),
    ("socket_clip", "socket_clip", {}, 1.0, 9, "arm"),
    ("spring_seat", "spring_seat", {}, 1.0, 54, "arm"),
    ("tendon_guide", "tendon_guide", {}, 1.0, 24, "arm"),
    ("base_adapter", "base_adapter", {}, 0.60, 1, "arm"),
    ("wrist_adapter_tapered", "wrist_adapter", {}, 0.60, 1, "arm"),
    ("calibration_jig_half_4seg", "calib_jig", {}, 0.40, 2, "arm"),
    ("gripper_palm", "palm", {}, 0.55, 1, "gripper"),
    ("gripper_yoke", "yoke", {}, 1.0, 1, "gripper"),
    ("finger_proximal", "finger_proximal", {}, 0.60, 3, "gripper"),
    ("finger_distal", "finger_distal", {}, 0.60, 3, "gripper"),
    ("finger_pad_proximal_TPU", "finger_pad", dict(L=21.0, w=8.0), 0.5, 3, "gripper"),
    ("finger_pad_distal_TPU", "finger_pad", dict(L=13.0, w=3.6), 0.5, 3, "gripper"),
    ("motor_spool", "spool", {}, 1.0, 3, "drive"),
    ("motor_mount_nema17", "motor_mount", {}, 0.55, 3, "drive"),
    ("tensioner_body", "tensioner_body", {}, 0.55, 3, "drive"),
    ("tensioner_slider", "tensioner_slider", {}, 1.0, 3, "drive"),
    ("servo_mount", "servo_mount", {}, 0.50, 1, "drive"),
    ("servo_spool", "servo_spool", {}, 1.0, 1, "drive"),
    ("base_tray", "base_tray", {}, 0.30, 1, "base"),
    ("base_top_plate", "base_top", {}, 0.40, 1, "base"),
    ("maintenance_panel", "maintenance_panel", {}, 0.35, 2, "base"),
    ("cable_duct_60", "cable_duct", dict(L=60.0), 0.40, 1, "base"),
    ("cable_duct_40", "cable_duct", dict(L=40.0), 0.40, 1, "base"),
    ("joystick_enclosure", "joystick_box", {}, 0.35, 1, "joystick"),
    ("joystick_base_plate", "joystick_lid", {}, 0.40, 1, "joystick"),
]


def _dir(*p):
    d = ROOT.joinpath(*p)
    d.mkdir(parents=True, exist_ok=True)
    return d


def masses():
    """Mass inputs for the analysis, from CAD volumes (grams)."""
    v = lambda n, **k: abs(mesh_of(CQ(n, **k)).volume)
    seg = (v("segment") * 0.60 + v("socket_clip") + 3 * v("tendon_guide")) * RHO_PLA
    jhw = 6 * v("spring_seat") * RHO_PLA + 3 * 0.5                         # 6 seats + 3 springs (~0.5 g, 0.85 mm wire)
    wrist = v("wrist_adapter") * 0.60 * RHO_PLA + 0.4
    grip = ((v("palm") * 0.55 + v("yoke") + 3 * (v("finger_proximal") + v("finger_distal")) * 0.60) * RHO_PLA
            + 3 * (v("finger_pad", L=21.0, w=8.0) + v("finger_pad", L=13.0, w=3.6)) * 0.5 * 1.2e-3 + 6 * 0.9 + 3 * 1.0)
    base_parts = (v("base_tray") * 0.30 + v("base_top") * 0.40 + 2 * v("maintenance_panel") * 0.35 + 3 * v("motor_mount") * 0.55
                  + 3 * v("tensioner_body") * 0.55 + 3 * v("spool") + v("servo_mount") * 0.5 + v("base_adapter") * 0.6) * RHO_PLA
    base = base_parts + 3 * 280 + 55 + 60 + 30 + 40                        # steppers, servo, Uno + shield + drivers, buck, switches
    m = dict(segment=seg / 1000, joint_hw=jhw / 1000, wrist=wrist / 1000, gripper=grip / 1000, base=base / 1000)
    A.set_masses(m)
    return {k: round(x * 1000, 1) for k, x in m.items()}


def export_printables(log):
    stl, step = _dir("cad", "stl"), _dir("cad", "step")
    rows, val = [], {}
    for name, b, kw, fill, qty, sub in PRINTABLE:
        spec = CQ(b, **kw)
        m = mesh_of(spec).copy()
        m.apply_translation([-m.bounds.mean(0)[0], -m.bounds.mean(0)[1], -m.bounds[0][2]])
        m.export(stl / f"{name}.stl")
        cq.exporters.export(cq.Workplane().add(cq_of(spec)), str(step / f"{name}.step"))
        ext = np.sort(m.extents)[::-1]
        grams = abs(m.volume) * fill * RHO_PLA * (1.2 / 1.24 if "TPU" in name else 1)
        ps = PRINT.get(b, {})
        rows.append(dict(file=name, builder=b, subsystem=sub, qty_medium=qty, bbox_mm=" x ".join(f"{x:.1f}" for x in ext),
                         watertight=bool(m.is_watertight), fits_245=bool(ext.max() <= 245.0), grams_each=round(grams, 1),
                         material=ps.get("material", "PLA"), layer_mm=ps.get("layer_mm", 0.2), walls=ps.get("walls", 3),
                         infill_pct=ps.get("infill_pct", 20), orientation=ps.get("orientation", ""), supports=ps.get("supports", "none"),
                         notes=ps.get("notes", "")))
        val[name] = dict(watertight=bool(m.is_watertight), fits_245=bool(ext.max() <= 245.0), extents=ext.round(1).tolist())
    log(f"  {len(rows)} printable parts exported")
    return rows, val


def analysis_tables(log):
    out = {}
    T_allow, parts = A.allowable_tension()
    for nm, n in CONFIGS.items():
        nj = n + 1
        th_mech, th_safe = A.theta_limits(nj)
        pay = A.payload_capacity(nj)
        acc = A.accuracy_budget(nj)
        sf, sf_th = A.base_stability(nj, pay, A.MASS["base"])
        lim = theta_limit(n)
        reach = max(abs(A.tip_position(t, 0.0, nj)[0]) for t in np.linspace(0, th_safe, 60))
        T_full = max(A.motor_tensions(th_safe, math.radians(p), nj, pay).max() for p in (90, 150, 210, 270))
        out[nm] = dict(n_seg=n, n_joint=nj, length_mm=round(nj * G0.pitch + 30 + 105, 1), theta_mech_deg=round(math.degrees(th_mech), 1),
                       theta_safe_deg=round(math.degrees(th_safe), 1), theta_cmd_deg=round(math.degrees(lim), 1), reach_mm=round(reach, 1),
                       payload_g=round(pay * 1000), safe_payload_g=round(pay * 500), T_max_N=round(T_full, 1), T_allow_N=round(T_allow, 1),
                       motor_torque_Nm=round(T_full * G0.r_spool / 1000 / A.P0.spool_eff, 3),
                       repeatability_mm=round(acc["repeatability"], 2), accuracy_mm=round(acc["accuracy"], 1),
                       budget={k: round(float(v), 3) for k, v in acc.items()}, base_sf=round(sf, 1) if math.isfinite(sf) else None,
                       tendon_travel_mm=round(float(np.abs(__import__("armlib.kinematics", fromlist=["x"]).tendon_displacements(lim, math.radians(90), nj)).max()), 1),
                       arm_mass_g=round(1000 * (n * (A.MASS["segment"] + A.MASS["joint_hw"]) + A.MASS["wrist"] + A.MASS["gripper"]), 1))
        log(f"  {nm}: payload {out[nm]['payload_g']} g, safe bend {out[nm]['theta_safe_deg']} deg, rep {out[nm]['repeatability_mm']} mm")
    sweep = []
    for n in range(2, 17, 2):
        nj = n + 1
        th_mech, th_safe = A.theta_limits(nj)
        pay = A.payload_capacity(nj, None, G0, A.P0, 8)
        acc = A.accuracy_budget(nj)
        reach = max(abs(A.tip_position(t, 0.0, nj)[0]) for t in np.linspace(0, th_safe, 40))
        sweep.append(dict(n_seg=n, payload_g=round(pay * 1000, 1), safe_payload_g=round(pay * 500, 1), theta_mech_deg=round(math.degrees(th_mech), 1),
                          theta_safe_deg=round(math.degrees(th_safe), 1), reach_mm=round(reach, 1),
                          repeatability_mm=round(acc["repeatability"], 2), accuracy_mm=round(acc["accuracy"], 2)))
    return out, sweep, parts


# ------------------------------------------------------------------ renders / animations
def _fig_frame(arm, title, sub, view=(22, -55), bounds=None, explode=0.0, steps=None, highlight=None, size=(7.2, 6.4), dpi=85, zoom=1.0):
    fig = plt.figure(figsize=size, dpi=dpi)
    ax = fig.add_subplot(111, projection="3d")
    polys, cols = render.collect(arm, 0.0, explode, steps=steps, highlight_step=highlight)
    render.draw(ax, polys, cols, bounds)
    if zoom != 1.0:
        ax.set_box_aspect(tuple(ax.get_box_aspect()), zoom=zoom)
    ax.view_init(*view)
    fig.text(0.02, 0.97, title, fontsize=10, weight="bold", va="top")
    fig.text(0.02, 0.925, sub, fontsize=8, color="#555", va="top")
    fig.subplots_adjust(0, 0, 1, 1)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor="white")
    plt.close(fig)
    buf.seek(0)
    return imageio.imread(buf)


def _bounds_for(arm_factory, poses):
    pts = []
    for th, ph, g in poses:
        a = arm_factory(th, ph, g)
        pts.append(render.collect(a, 0.0)[0])
    return np.concatenate(pts)


def animations(log):
    an = _dir("animations")
    # 1. directional bending (medium, gripper only + arm; base hidden for speed via base=False, joystick=False)
    lim = theta_limit(8)
    mk = lambda th, ph, g: Arm("medium", (th, ph, g), base=False, joystick=False)
    bnd = _bounds_for(mk, [(lim, 0, 0), (lim, math.pi, 0), (lim, math.pi / 2, 0), (lim, -math.pi / 2, 0), (0, 0, 0)])
    frames = []
    seq = [(lim * s, 0.0) for s in np.linspace(0, 1, 6)] + [(lim, ph) for ph in np.linspace(0, 2 * math.pi, 19)[1:]] + \
          [(lim * s, 0.0) for s in np.linspace(1, 0, 6)[1:]]
    for th, ph in seq:
        frames.append(_fig_frame(mk(th, ph, 0.0), "Directional bending (medium, 8 segments)",
                                 f"theta {math.degrees(th):5.1f} deg, phi {math.degrees(ph) % 360:5.1f} deg", bounds=bnd, zoom=1.35))
    imageio.mimsave(an / "bending_directions.gif", frames, duration=0.12, loop=0)
    # 2. gripper operation: close-up (arm hidden)
    mkg = lambda g: Arm("short", (0.0, 0.0, g), base=False, joystick=False)
    hide = {"segment", "arm", "spring", "tendon"}
    bnd = np.concatenate([render.collect(mkg(g), 0.0, hide=hide)[0] for g in (0.0, 1.0)])
    frames = []
    for g in list(np.linspace(0, 1, 10)) + list(np.linspace(1, 0, 10))[1:]:
        fig = plt.figure(figsize=(6.4, 6.0), dpi=90)
        ax = fig.add_subplot(111, projection="3d")
        polys, cols = render.collect(mkg(g), 0.0, hide=hide)
        render.draw(ax, polys, cols, bnd)
        ax.view_init(20, -40)
        fig.text(0.02, 0.97, "Adaptive gripper: one servo, tri-yoke, 3 underactuated fingers", fontsize=10, weight="bold", va="top")
        fig.text(0.02, 0.925, f"closing {g * 100:3.0f} %  (wrist adapter + palm shown, arm hidden)", fontsize=8, color="#555", va="top")
        fig.subplots_adjust(0, 0, 1, 1)
        buf = io.BytesIO(); fig.savefig(buf, format="png", facecolor="white"); plt.close(fig); buf.seek(0)
        frames.append(imageio.imread(buf))
    imageio.mimsave(an / "gripper_operation.gif", frames, duration=0.12, loop=0)
    # 3. modular assembly (segments stacked one by one: assembly steps)
    a = Arm("short", (0.0, 0.0, 0.0), base=True, joystick=False)
    maxstep = max(p.step for p in a.parts)
    bnd = render.collect(a, 0.0, 0.6)[0]
    frames = []
    for st in range(1, maxstep + 1):
        frames.append(_fig_frame(a, "Modular assembly (short arm shown)", f"step {st}: " + ", ".join(sorted({p.desc for p in a.parts if p.step == st}))[:90],
                                 bounds=bnd, explode=0.6, steps=st, highlight=st, zoom=1.12))
    frames += [frames[-1]] * 4
    imageio.mimsave(an / "modular_assembly.gif", frames, duration=0.45, loop=0)
    log("  3 animations")


def assemblies(log):
    out_a, out_e, rnd = _dir("cad", "assemblies"), _dir("cad", "exploded"), _dir("renders")
    stepd = _dir("cad", "step", "assemblies")
    for nm, n in CONFIGS.items():
        lim = theta_limit(n)
        straight = Arm(nm, (0.0, 0.0, 0.0))
        bent = Arm(nm, (0.75 * lim, math.radians(20), 0.6))
        export.combined(straight, 0.0).export(out_a / f"{nm}_assembled_straight.stl")
        export.combined(bent, 0.0).export(out_a / f"{nm}_assembled_bent.stl")
        export.combined(straight, 0.0, explode=1.0).export(out_e / f"{nm}_exploded.stl")
        render.render(straight, rnd / f"{nm}_straight.png", 0.0, (20, -55), size=(7, 8), title=f"{straight.title}, straight")
        render.render(bent, rnd / f"{nm}_bent.png", 0.0, (20, -55), size=(8, 7), title=f"{bent.title}, bent {math.degrees(0.75 * lim):.0f} deg")
        render.render(straight, rnd / f"{nm}_exploded.png", 0.0, (18, -55), size=(8, 9), explode=1.0, title=f"{straight.title}, exploded")
        export.viewer(_PoseView(nm, [(0, 0, 0), (0.5 * lim, 0, 0.3), (lim, 0, 1.0), (lim, math.pi / 2, 1.0)]), out_a / f"{nm}_viewer.html",
                      frames=(0.0, 1 / 3, 2 / 3, 1.0))
        log(f"  {nm}: assemblies + renders")
    med = Arm("medium", (0.0, 0.0, 0.0))
    export.export_step(med, stepd)
    render.render(med, rnd / "base_internals.png", 0.0, (55, -60), size=(9, 7), title="Base internals (top plate, arm and panels hidden)",
                  hide={"segment", "arm", "wrist", "gripper", "tendon", "spring", "joystick", "base_top", "panel"})
    return med


class _PoseView:
    """Wraps Arm so export.viewer can step through poses with s in [0, 1]."""
    def __init__(self, cfg, poses):
        self.poses = poses
        self.arm = Arm(cfg, poses[0], joystick=False)
        self.title, self.slug = self.arm.title, self.arm.slug
        n = len(poses) - 1
        self.arm.pose_fn = lambda s: poses[min(int(round(s * n)), n)]
        self.parts = self.arm.parts

    def parts_at(self, s):
        return self.arm.parts_at(s)


def build_all(log=print):
    m = masses()
    log(f"  masses (g): {m}")
    rows, val = export_printables(log)
    table, sweep, tparts = analysis_tables(log)
    dd = _dir("data")
    (dd / "masses_g.json").write_text(json.dumps(m, indent=1))
    (dd / "configurations.json").write_text(json.dumps(table, indent=1))
    with open(dd / "segments_sweep.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sweep[0]))
        w.writeheader(); w.writerows(sweep)
    with open(dd / "printed_parts.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    (dd / "validation_parts.json").write_text(json.dumps(val, indent=1))
    from . import bom
    bom.write(rows, _dir("bom"))
    ch = _dir("charts")
    charts.tendon_displacement(ch / "tendon_displacement_vs_bend.png")
    charts.tension_and_torque(ch / "tendon_tension_and_motor_torque.png", {k: v["safe_payload_g"] / 1000 for k, v in table.items()})
    charts.segments_sweep(ch / "segments_vs_payload_flexibility_accuracy.png", sweep)
    charts.workspace(ch / "workspace_reach.png")
    charts.stability(ch / "base_stability.png", A.MASS["base"])
    charts.gripper(ch / "gripper_force.png")
    charts.deformation(ch / "structural_deformation_medium.png", table["medium"]["safe_payload_g"] / 1000)
    charts.accuracy_bars(ch / "positioning_error_budget.png", {k: v["budget"] for k, v in table.items()})
    charts.motor_comparison(ch / "actuator_comparison.png")
    log("  charts")
    med = assemblies(log)
    drawings.pla_sheet(_Sheet(rows), _dir("drawings") / "printed_parts_overall_dimensions.png")
    render.section(Arm("short", (0.0, 0.0, 0.0), base=False, joystick=False), _dir("drawings") / "section_arm_joints.png", 0.0,
                   title="Section through the arm axis (x-z): ball joints, springs, Bowden bore")
    animations(log)
    return table, sweep, rows, val


class _Sheet:
    def __init__(self, rows):
        from .geometry import Part
        self.title = "Continuum arm"
        self.parts = []
        for k, r in enumerate(rows):
            kw = dict(PRINTABLE[k][2])
            p = Part(r["file"], f"P{k + 1:02d}", "pla", CQ(r["builder"], **kw), np.eye(4), desc=r["file"].replace("_", " "))
            self.parts.append(p)
