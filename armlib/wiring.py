"""Wiring and power-distribution diagrams (matplotlib block diagrams)."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from .style import TEXT, TEXT2, CRIT

RED, BLK, YEL, BLU, GRN, ORG = "#c0392b", "#222222", "#d4a017", "#2471a3", "#1e8449", "#d35400"


def _box(ax, x, y, w, h, title, lines=(), fc="#f4f6f7"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.15", fc=fc, ec="#555", lw=1))
    ax.text(x + w / 2, y + h - 0.25, title, ha="center", va="top", fontsize=9, weight="bold", color=TEXT)
    for i, l in enumerate(lines):
        ax.text(x + 0.15, y + h - 0.65 - 0.32 * i, l, ha="left", va="top", fontsize=7, family="monospace", color=TEXT)


def _wire(ax, pts, c, lw=1.8, label=None, lpos=0.5):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=c, lw=lw, solid_capstyle="round")
    if label:
        i = max(0, min(len(pts) - 2, int(lpos * (len(pts) - 1))))
        ax.text((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2 + 0.12, label, fontsize=6.5, color=c, ha="center")


def power_diagram(path):
    fig, ax = plt.subplots(figsize=(14, 7.5), dpi=130)
    ax.set_xlim(0, 21); ax.set_ylim(0, 11); ax.axis("off")
    _box(ax, 0.3, 7.6, 3.2, 2.2, "12 V 5 A adapter", ["5.5 x 2.1 barrel", "panel jack (rear)"], "#fdebd0")
    _box(ax, 4.4, 7.6, 3.0, 2.2, "Rocker switch", ["main power", "6 A"], "#f4f6f7")
    _box(ax, 8.3, 7.6, 3.6, 2.2, "E-STOP (NC, latching)", ["pole 1: 12 V to drivers", "pole 2: sense -> A3"], "#fadbd8")
    _box(ax, 13.0, 6.6, 4.4, 3.6, "CNC Shield V3 on Uno", ["VMOT 12 V -> 3 x TMC2209", "X/Y/Z: tendons A/B/C", "EN D8, endstops D9-D11",
                                                          "D12 servo signal", "A0-A5 inputs"], "#eaf2f8")
    _box(ax, 18.2, 7.2, 2.6, 3.0, "3 x NEMA 17", ["~0.9 A RMS each", "(TMC2209 Vref)"], "#eaf2f8")
    _box(ax, 4.4, 3.6, 3.0, 2.4, "Buck XL4015", ["12 V -> 6.0 V", "5 A, servo only"], "#f4f6f7")
    _box(ax, 8.3, 3.6, 3.6, 2.4, "Gripper servo", ["MG996R class", "signal D12 (Uno)", "GND common"], "#eaf2f8")
    _box(ax, 13.0, 1.0, 4.4, 4.2, "Inputs", ["A0/A1 joystick X/Y", "A2 joystick push (HOLD)", "A4 gripper pot", "A5 CAL button",
                                             "D9-D11 tension switches", "A3 E-stop sense (NC)"], "#e9f7ef")
    ax.text(8.3, 3.2, "Servo supply is NOT cut by the E-stop: the gripper keeps\nholding (firmware freezes it); drivers lose power.", fontsize=7, color=CRIT)
    _box(ax, 0.3, 3.6, 3.2, 2.4, "Arduino Uno", ["barrel jack 12 V", "(or USB when testing)", "5 V logic to shield"], "#f5eef8")
    _wire(ax, [(3.5, 8.7), (4.4, 8.7)], RED, 3, "+12 V")
    _wire(ax, [(7.4, 8.7), (8.3, 8.7)], RED, 3)
    _wire(ax, [(11.9, 8.7), (13.0, 8.7)], RED, 3, "VMOT (cut by E-stop)")
    _wire(ax, [(17.4, 8.7), (18.2, 8.7)], BLU, 2.4, "A+ A- B+ B-")
    _wire(ax, [(5.9, 7.6), (5.9, 6.0)], RED, 2, "+12 V (after switch)")
    _wire(ax, [(7.4, 4.8), (8.3, 4.8)], ORG, 2.4, "6 V")
    _wire(ax, [(11.9, 4.4), (13.0, 6.9)], YEL, 1.2, "signal D12")
    _wire(ax, [(10.1, 7.6), (10.1, 6.5), (13.0, 2.0)], GRN, 1.2, "E-stop pole 2 -> A3")
    _wire(ax, [(4.8, 7.6), (4.8, 6.7), (1.9, 6.7), (1.9, 6.0)], RED, 1.2, "Uno barrel 12 V (after switch)")
    ax.text(10.5, 10.75, "Power distribution and control (all grounds common)", ha="center", fontsize=12, weight="bold", color=TEXT)
    ax.text(0.3, 0.3, "Current budget at 12 V: steppers ~1.5 A (TMC2209 chopper, 3 x 0.9 A RMS), servo up to 2.5 A at 6 V (~1.4 A at 12 V), "
            "logic 0.1 A: ~3 A peak -> 5 A adapter.", fontsize=8, color=TEXT2)
    fig.savefig(path, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def pin_table(path):
    rows = [("D2 / D5", "X step / dir", "tendon A motor (90 deg)"), ("D3 / D6", "Y step / dir", "tendon B motor (210 deg)"),
            ("D4 / D7", "Z step / dir", "tendon C motor (330 deg)"), ("D8", "driver enable", "LOW = enabled"),
            ("D9 / D10 / D11", "X- / Y- / Z- endstop", "tension switches A / B / C (closed = tensioned)"),
            ("D12", "SpnEn header", "gripper servo signal"), ("A0 / A1", "Abort / Hold header", "joystick X / Y"),
            ("A2", "Resume header", "joystick push: HOLD toggle"), ("A3", "CoolEn header", "E-stop sense (NC to GND)"),
            ("A4", "SDA pin", "gripper potentiometer wiper"), ("A5", "SCL pin", "CAL button to GND")]
    fig, ax = plt.subplots(figsize=(9, 3.6), dpi=130)
    ax.axis("off")
    tb = ax.table(cellText=rows, colLabels=["Uno pin", "CNC shield", "Function"], loc="center", cellLoc="left", colWidths=[0.2, 0.25, 0.55])
    tb.auto_set_font_size(False); tb.set_fontsize(8.5); tb.scale(1, 1.5)
    for (r, c), cl in tb.get_celld().items():
        cl.set_edgecolor("#dddddd")
        if r == 0:
            cl.set_text_props(weight="bold")
    ax.set_title("Pin assignment (Arduino Uno + CNC Shield V3)", loc="left", fontsize=11, weight="bold")
    fig.savefig(path, facecolor="white", bbox_inches="tight")
    plt.close(fig)
