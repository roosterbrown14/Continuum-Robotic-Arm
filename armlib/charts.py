"""Engineering charts.  Every chart is an analytical / numerical estimate (no physical test, no FEA)."""
from __future__ import annotations

import math
from dataclasses import replace

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from . import analysis as A
from .kinematics import CONFIGS, G0, PHI_T, tendon_displacements, theta_limit
from .style import AXIS, CRIT, SERIES, TEXT, TEXT2, style

NOTE = "Estimate (analytical model, not measured)."
CFG = list(CONFIGS.items())          # [(name, n_seg)]


def _save(fig, path):
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def tendon_displacement(path):
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.3), dpi=140)
    for k, (nm, n) in enumerate(CFG):
        th = np.linspace(0, (n + 1) * G0.alpha_max, 60)
        ex = np.array([tendon_displacements(t, math.radians(90), n + 1) for t in th])
        li = np.array([tendon_displacements(t, math.radians(90), n + 1, exact=False) for t in th])
        axs[0].plot(np.degrees(th), ex[:, 0], color=SERIES[k], lw=2, label=f"{nm}: tendon A (inside), exact")
        axs[0].plot(np.degrees(th), li[:, 0], color=SERIES[k], lw=1, ls="--")
        axs[0].plot(np.degrees(th), ex[:, 1], color=SERIES[k], lw=1.2, alpha=0.6)
        axs[1].plot(np.degrees(th), ex.sum(axis=1), color=SERIES[k], lw=2, label=nm)
    axs[0].set_xlabel("total bend angle theta (deg), bending toward tendon A"); axs[0].set_ylabel("tendon length change (mm)")
    style(axs[0], "Tendon displacement vs bending angle", "solid = exact joint geometry, dashed = linear  -r_t theta cos(phi_i - phi);"
          " faint = tendons B, C")
    axs[0].legend(frameon=False, fontsize=7.5)
    axs[1].set_xlabel("total bend angle theta (deg)"); axs[1].set_ylabel("sum of the 3 length changes (mm)")
    style(axs[1], "Second-order slack (sum of displacements)", "Taken up by the spring tensioners; the firmware uses the exact form")
    axs[1].legend(frameon=False, fontsize=8)
    _save(fig, path)


def tension_and_torque(path, payloads):
    T_allow, parts = A.allowable_tension()
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.3), dpi=140)
    for k, (nm, n) in enumerate(CFG):
        th = np.linspace(0, A.theta_limits(n + 1)[1], 14)
        for m, ls in ((0.0, ":"), (payloads[nm], "-")):
            T = [max(A.motor_tensions(t, math.radians(p), n + 1, m).max() for p in (90, 150, 270)) for t in th]
            axs[0].plot(np.degrees(th), T, color=SERIES[k], lw=2 if ls == "-" else 1.2, ls=ls,
                        label=f"{nm}, {'rated ' + format(m * 1000, '.0f') + ' g' if m else 'no payload'}")
            axs[1].plot(np.degrees(th), np.array(T) * G0.r_spool / 1000 / A.P0.spool_eff, color=SERIES[k], lw=2 if ls == "-" else 1.2, ls=ls)
    axs[0].axhline(T_allow, color=CRIT, ls="--", lw=1)
    axs[0].text(2, T_allow + 0.4, f" allowable {T_allow:.1f} N (motor, SF 1.5)", color=CRIT, fontsize=7.5)
    axs[0].set_xlabel("total bend angle (deg), worst direction"); axs[0].set_ylabel("max tendon tension at the motor (N)")
    style(axs[0], "Tendon tension vs bend (incl. friction)", NOTE)
    axs[0].legend(frameon=False, fontsize=7)
    hold = A.P0.stepper_hold
    axs[1].axhline(hold, color=AXIS, lw=1); axs[1].text(2, hold + 0.005, " NEMA 17 holding torque", fontsize=7.5, color=TEXT2)
    axs[1].axhline(hold * A.P0.stepper_usable, color=CRIT, ls="--", lw=1)
    axs[1].text(2, hold * A.P0.stepper_usable + 0.005, " usable at low speed (1/16 microstep)", fontsize=7.5, color=CRIT)
    axs[1].set_xlabel("total bend angle (deg)"); axs[1].set_ylabel("motor torque (N m)")
    style(axs[1], "Motor torque requirement", f"Spool radius {G0.r_spool:.0f} mm")
    _save(fig, path)


def segments_sweep(path, rows):
    n = np.array([r["n_seg"] for r in rows])
    fig, axs = plt.subplots(1, 3, figsize=(16, 4.3), dpi=130)
    axs[0].plot(n, [r["payload_g"] for r in rows], "o-", color=SERIES[0], lw=2, ms=4, label="max payload (model)")
    axs[0].plot(n, [r["safe_payload_g"] for r in rows], "o-", color=SERIES[1], lw=2, ms=4, label="recommended safe payload (50 %)")
    axs[0].set_xlabel("number of segments"); axs[0].set_ylabel("payload (g)")
    style(axs[0], "Adding segments: payload", "Whole safe bend range, worst direction. " + NOTE)
    axs[0].legend(frameon=False, fontsize=8)
    axs[1].plot(n, [r["theta_mech_deg"] for r in rows], "o-", color=SERIES[0], lw=2, ms=4, label="mechanical max bend")
    axs[1].plot(n, [r["theta_safe_deg"] for r in rows], "o-", color=SERIES[1], lw=2, ms=4, label="usable (clear of the base)")
    axs[1].plot(n, [r["reach_mm"] / 2 for r in rows], "o-", color=SERIES[2], lw=2, ms=4, label="max horizontal reach / 2 (mm)")
    axs[1].set_xlabel("number of segments"); axs[1].set_ylabel("deg  |  mm / 2")
    style(axs[1], "Adding segments: flexibility and reach", "15 deg per joint mechanical stop")
    axs[1].legend(frameon=False, fontsize=8)
    axs[2].plot(n, [r["repeatability_mm"] for r in rows], "o-", color=SERIES[0], lw=2, ms=4, label="repeatability (step, hysteresis, play)")
    axs[2].plot(n, [r["accuracy_mm"] for r in rows], "o-", color=SERIES[3], lw=2, ms=4, label="absolute accuracy, uncompensated")
    axs[2].set_yscale("log")
    axs[2].set_xlabel("number of segments"); axs[2].set_ylabel("tip error (mm, log)")
    style(axs[2], "Adding segments: positioning accuracy", "At 60 % of the usable bend, no payload")
    axs[2].legend(frameon=False, fontsize=8)
    for ax in axs:
        for nm, ns in CFG:
            ax.axvline(ns, color=AXIS, lw=0.7, ls=":")
    _save(fig, path)


def workspace(path):
    fig, ax = plt.subplots(figsize=(8.5, 6.2), dpi=140)
    for k, (nm, n) in enumerate(CFG):
        lim = A.theta_limits(n + 1)[1]
        th = np.linspace(-lim, lim, 120)
        tips = np.array([A.tip_position(abs(t), 0.0 if t >= 0 else math.pi, n + 1) for t in th])
        ax.plot(tips[:, 0], tips[:, 2], color=SERIES[k], lw=2, label=f"{nm} ({n} seg): tip envelope, +-{math.degrees(lim):.0f} deg")
        for t in np.linspace(0, lim, 5):
            pts = [np.array([0, 0, 0])] + [p for _, p in A.mass_points(t, 0.0, n + 1, 0.0)][:-1]
            pts = np.array(pts)
            ax.plot(pts[:, 0], pts[:, 2], color=SERIES[k], lw=0.8, alpha=0.5)
    ax.add_patch(plt.Rectangle((-120, -11 - 89), 240, 89, color="#dddddd"))
    ax.text(0, -60, "base enclosure", ha="center", fontsize=8, color=TEXT2)
    ax.set_aspect("equal"); ax.set_xlabel("x (mm), bend plane"); ax.set_ylabel("z (mm) above the base adapter")
    style(ax, "Workspace (gripper fingertip centre) in a bend plane", "Constant-curvature poses; thin lines = arm shape at 0-100 % bend")
    ax.legend(frameon=False, fontsize=8, loc="lower left")
    _save(fig, path)


def stability(path, base_mass):
    fig, ax = plt.subplots(figsize=(7.2, 4.3), dpi=140)
    pay = np.linspace(0, 0.4, 9)
    for k, (nm, n) in enumerate(CFG):
        sf = [min(A.base_stability(n + 1, m, base_mass)[0], 50) for m in pay]
        ax.plot(pay * 1000, sf, color=SERIES[k], lw=2, label=nm)
    ax.axhline(1.0, color=CRIT, ls="--", lw=1); ax.text(5, 1.3, " tipping", color=CRIT, fontsize=8)
    ax.set_yscale("log"); ax.set_xlabel("payload (g)"); ax.set_ylabel("tipping safety factor (log, capped at 50)")
    style(ax, f"Base stability (base {base_mass:.2f} kg, 240 mm footprint)", "Dynamic factor 1.5 on the arm moment. " + NOTE)
    ax.legend(frameon=False, fontsize=8)
    _save(fig, path)


def gripper(path):
    th = np.linspace(0, math.radians(160), 40)
    r = [A.gripper_force(t) for t in th]
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.2), dpi=140)
    axs[0].plot(np.degrees(th), [x["T_palm"] for x in r], color=SERIES[0], lw=2, label="cable tension at the palm")
    axs[0].plot(np.degrees(th), [x["T_finger"] for x in r], color=SERIES[1], lw=2, label="per-finger tendon (yoke split)")
    axs[0].set_xlabel("arm bend (deg)"); axs[0].set_ylabel("tension (N)")
    style(axs[0], "Gripper cable tension vs arm bend", "Bowden friction grows with the bend (capstan, mu 0.15). " + NOTE)
    axs[0].legend(frameon=False, fontsize=8)
    axs[1].plot(np.degrees(th), [x["F_tip"] for x in r], color=SERIES[0], lw=2, label="fingertip force per finger (N)")
    axs[1].plot(np.degrees(th), [x["hold_mass_kg"] * 1000 / 100 for x in r], color=SERIES[2], lw=2, label="friction grip capacity (x100 g)")
    axs[1].set_xlabel("arm bend (deg)"); axs[1].set_ylabel("N   |   x100 g")
    style(axs[1], "Gripper force", "3 fingers, silicone mu 0.8 assumed; return elastic subtracted")
    axs[1].legend(frameon=False, fontsize=8)
    _save(fig, path)


def deformation(path, payload_rated):
    n = CONFIGS["medium"] + 1
    lim = A.theta_limits(n)[1]
    pay = np.linspace(0, payload_rated * 1.5, 7)
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.2), dpi=140)
    for k, frac in enumerate((0.3, 0.6, 0.9)):
        th = frac * lim
        st, mo = [], []
        for m in pay:
            b = A.accuracy_budget(n, m, th)
            st.append(b["stretch"]); mo.append(b["model"])
        axs[0].plot(pay * 1000, st, color=SERIES[k], lw=2, label=f"{frac * 100:.0f} % bend")
        axs[1].plot(pay * 1000, mo, color=SERIES[k], lw=2, label=f"{frac * 100:.0f} % bend")
    axs[0].set_xlabel("payload (g)"); axs[0].set_ylabel("tip deflection (mm)")
    style(axs[0], "Medium arm: deflection from tendon stretch", "EA 5 kN braided UHMWPE (assumed). " + NOTE)
    axs[1].set_xlabel("payload (g)"); axs[1].set_ylabel("tip error (mm)")
    style(axs[1], "Medium arm: gravity redistribution of joint angles", "Discrete chain model with spring joints and stops")
    for ax in axs:
        ax.legend(frameon=False, fontsize=8)
    _save(fig, path)


def accuracy_bars(path, budgets):
    keys = ["quantisation", "hysteresis", "clearance", "stretch", "model"]
    fig, ax = plt.subplots(figsize=(8.5, 4.3), dpi=140)
    x = np.arange(len(budgets))
    w = 0.15
    for k, key in enumerate(keys):
        ax.bar(x + (k - 2) * w, [b[key] for b in budgets.values()], w, color=SERIES[k], label=key)
    ax.set_yscale("log"); ax.set_xticks(x); ax.set_xticklabels(list(budgets))
    ax.set_ylabel("tip error contribution (mm, log)")
    style(ax, "Positioning error budget (60 % of usable bend, no payload)",
          "quantisation / hysteresis / clearance = repeatability; stretch + model = uncompensated systematic error")
    ax.legend(frameon=False, fontsize=8, ncol=3)
    _save(fig, path)


MOTORS = [
    # option, torque (N m at the spool), cost CAD each, control accuracy, travel, notes
    ("Geared DC + encoder (N20 / 25GA)", 0.25, 18, 2, 5, "needs 3 encoder interrupts (Uno has 2) and PID"),
    ("NEMA 17 stepper + TMC2209", 0.22, 22, 4, 5, "open-loop steps + homing / tension switch; CNC shield"),
    ("Positional servo (MG996R)", 0.50, 12, 3, 1, "180 deg only: 19-31 mm of tendon at r 6-10 mm < 61-88 mm needed"),
    ("Continuous servo + pot", 0.50, 15, 1, 5, "no position feedback without an added encoder"),
]


def motor_comparison(path):
    fig, ax = plt.subplots(figsize=(11, 3.4), dpi=130)
    ax.axis("off")
    cols = ["Option", "Usable torque (N m)", "Cost (CAD)", "Accuracy (1-5)", "Travel (1-5)", "Note"]
    cell = [[m[0], f"{m[1]:.2f}", f"{m[2]}", str(m[3]), str(m[4]), m[5]] for m in MOTORS]
    tb = ax.table(cellText=cell, colLabels=cols, loc="center", cellLoc="left", colWidths=[0.22, 0.1, 0.07, 0.08, 0.07, 0.46])
    tb.auto_set_font_size(False); tb.set_fontsize(8); tb.scale(1, 1.6)
    for (r, c), cl in tb.get_celld().items():
        cl.set_edgecolor("#dddddd")
        if r == 0:
            cl.set_text_props(weight="bold")
        if r == 2:
            cl.set_facecolor("#e8f1fc")
    ax.set_title("Actuator comparison (selected: stepper, highlighted). Torque / cost typical; scores are engineering judgement",
                 loc="left", fontsize=10, color=TEXT, weight="bold")
    _save(fig, path)
