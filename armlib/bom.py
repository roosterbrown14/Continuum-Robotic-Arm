"""Bills of materials (purchased + manufactured) for the short / medium / long arms.  Canadian retail ESTIMATES
(late 2026), not quotes.  No product links are given: none of these listings was verified for this repository."""
from __future__ import annotations

import csv
import math
from pathlib import Path

from .kinematics import CONFIGS, G0

COLS = ["Part ID", "Component", "Description", "Dimensions (mm)", "Material", "Qty", "Unit cost (CAD)", "Total cost (CAD)",
        "Supplier", "Product link", "Manufacturing / purchasing notes"]
FILAMENT_CAD_PER_KG = {"PLA": 25.0, "PETG": 28.0, "TPU": 40.0}


def purchased(n_seg):
    nj = n_seg + 1
    springs = 3 * nj
    tendon_m = 3 * (0.4 + nj * G0.pitch / 1000 + 0.3) + 1.0          # 3 tendons + spare
    return [
        ("E01", "Arduino Uno R3 (compatible)", "ATmega328P board", "68.6 x 53.4", "-", 1, 18.0, "electronics retailer", "Genuine Arduino ~$38"),
        ("E02", "CNC Shield V3", "3-axis stepper shield for Uno (step/dir + endstop headers)", "-", "-", 1, 8.0, "electronics retailer", ""),
        ("E03", "TMC2209 stepper driver module", "StepStick format, set to 1/16, Vref for ~0.9 A RMS", "15 x 20", "-", 3, 9.0, "electronics retailer",
         "A4988 works (louder, $3)"),
        ("M01", "NEMA 17 stepper, 40 mm", "17HS4401 class: 1.8 deg, ~0.40 N m holding, 1.5-1.7 A, 5 mm D-shaft", "42 x 42 x 40", "-", 3, 16.0,
         "electronics retailer", "Check the shaft has a D flat"),
        ("M02", "Servo, MG996R class", "metal gear, ~1 N m stall at 6 V", "40.5 x 20 x 38", "-", 1, 12.0, "electronics retailer", ""),
        ("E04", "12 V 5 A power adapter", "regulated, 5.5 x 2.1 mm barrel", "-", "-", 1, 22.0, "electronics retailer", "Current budget in electronics/README.md"),
        ("E05", "Buck converter 5 A (XL4015)", "set to 6.0 V for the servo", "51 x 26", "-", 1, 6.0, "electronics retailer", "Adjust before connecting the servo"),
        ("E06", "E-stop, 22 mm latching mushroom, NC", "2-pole: NC #1 breaks 12 V to the drivers, NC #2 to the Uno sense input", "22 mm hole",
         "-", 1, 9.0, "electronics retailer", "Must be latching (twist to release)"),
        ("E07", "Rocker switch KCD1", "12 V 6 A main power", "19 x 13 cut-out", "-", 1, 1.5, "electronics retailer", ""),
        ("E08", "Panel DC jack 5.5 x 2.1", "", "11 mm hole", "-", 1, 2.0, "electronics retailer", ""),
        ("E09", "Thumb joystick module (KY-023 type)", "2-axis analog + push", "34 x 26", "-", 1, 3.0, "electronics retailer", ""),
        ("E10", "10 k linear potentiometer + knob", "gripper control", "7 mm bush", "-", 1, 2.0, "electronics retailer", ""),
        ("E11", "12 mm momentary push button", "CAL / home", "12 mm hole", "-", 1, 1.0, "electronics retailer", ""),
        ("E12", "Miniature microswitch with lever", "tension switch on each tensioner", "12.8 x 5.8 x 6.5", "-", 3, 1.0, "electronics retailer", ""),
        ("E13", "Wire and connectors", "22 AWG hook-up kit, 18 AWG power, Dupont, 6-core 2 m joystick cable", "-", "-", 1, 22.0,
         "electronics retailer", ""),
        ("H01", "623ZZ bearing", "3 x 10 x 4 idlers", "10 x 4", "steel", 3, 1.0, "bearing supplier", ""),
        ("H02", "Compression spring, joint", "6 mm OD, ~0.85 mm wire, 21 mm free, ~2 N/mm (MEASURE the rate)", "6 x 21", "spring steel",
         springs + 6, 0.35, "spring assortment / custom", f"{springs} for {n_seg} segments + spares"),
        ("H03", "Compression spring, tensioner", "8 mm OD, 20 mm free, ~1 N/mm", "8 x 20", "spring steel", 3, 0.5, "assortment", ""),
        ("H04", "Braided UHMWPE line 50 lb", "0.4-0.5 mm tendons and gripper cable (100 m spool)", "0.5 dia", "UHMWPE", 1, 15.0, "fishing store",
         f"~{tendon_m:.1f} m used"),
        ("H05", "PTFE tube 4 / 2 mm", "Bowden sheath for the gripper cable; optional tendon guides", "4 OD", "PTFE", 1, 6.0, "3D-printer supplier", "1 m"),
        ("H06", "Crimp sleeves 1.0 mm", "tendon terminations and travel-limit stop beads", "-", "copper", 1, 5.0, "fishing store", "pack"),
        ("H07", "Steel dowel pin 3 x 16", "finger joints", "3 x 16", "steel", 6, 0.6, "hardware", ""),
        ("H08", "M3 hardware kit", "socket screws 6-20 mm, nuts, M3 x 4 grub screws, washers", "-", "steel", 1, 15.0, "hardware", ""),
        ("H09", "Elastic cord 1 mm / small rubber bands", "finger return", "-", "rubber", 1, 3.0, "craft store", ""),
        ("H10", "Ballast: steel washers / plate", "~0.5 kg in the base pocket (optional, recommended for the long arm)", "25 x 25 stack",
         "steel", 1, 5.0, "hardware", ""),
        ("H11", "Rubber feet", "self-adhesive", "12 dia", "rubber", 4, 0.5, "hardware", ""),
    ]


def write(rows_printed, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    pr_index = {r["file"]: r for r in rows_printed}
    summary = []
    md = ["# Bills of materials\n", "Canadian retail **estimates** (late 2026), not quotes. Product links are omitted: no listing was "
          "verified for this repository. Purchased and manufactured (printed) parts are listed separately.\n"]
    for cfg, n in CONFIGS.items():
        nj = n + 1
        items = purchased(n)
        tot_p = sum(q * u for (_, _, _, _, _, q, u, _, _) in items)
        # printed quantities scale with the segment count
        qty = {"segment": n, "socket_clip": n + 1, "spring_seat": 6 * nj, "tendon_guide": 3 * n,
               "calibration_jig_half_4seg": 2 * math.ceil(n / 4)}
        prows, grams = [], {"PLA": 0.0, "PETG": 0.0, "TPU": 0.0}
        for k, r in enumerate(rows_printed):
            q = qty.get(r["file"], r["qty_medium"])
            mat = "TPU" if "TPU" in r["material"] else ("PETG" if r["material"].startswith("PETG") else "PLA")
            g = r["grams_each"] * q
            grams[mat] += g
            cost = g / 1000 * FILAMENT_CAD_PER_KG[mat]
            prows.append([f"P{k + 1:02d}", r["file"], f"{r['subsystem']}: {r['orientation']}", r["bbox_mm"], r["material"], q,
                          f"{cost / max(q, 1):.2f}", f"{cost:.2f}", "printed in-house", "",
                          f"{r['grams_each']} g each; {r['layer_mm']} mm layers, {r['walls']} walls, {r['infill_pct']} % infill, supports: {r['supports']}"])
        tot_f = sum(grams[m] / 1000 * FILAMENT_CAD_PER_KG[m] for m in grams)
        with open(out / f"bom_{cfg}_purchased.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(COLS)
            for (pid, comp, desc, dims, mat, q, u, sup, note) in items:
                w.writerow([pid, comp, desc, dims, mat, q, f"{u:.2f}", f"{q * u:.2f}", sup, "", note])
        with open(out / f"bom_{cfg}_printed.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(COLS); w.writerows(prows)
        summary.append((cfg, n, tot_p, tot_f, grams))
        md += [f"## {cfg.capitalize()} arm ({n} segments)\n", f"Purchased about **${tot_p:.0f}**, filament about **${tot_f:.0f}** "
               f"(PLA {grams['PLA']:.0f} g, PETG {grams['PETG']:.0f} g, TPU {grams['TPU']:.0f} g). Total about **${tot_p + tot_f:.0f} CAD**.\n",
               f"### Purchased\n", "| " + " | ".join(COLS) + " |", "|" + "---|" * len(COLS)]
        md += ["| " + " | ".join(str(x) for x in [pid, comp, desc, dims, mat, q, f"{u:.2f}", f"{q * u:.2f}", sup, "", note]) + " |"
               for (pid, comp, desc, dims, mat, q, u, sup, note) in items]
        md += ["", "### Manufactured (printed)\n", "| " + " | ".join(COLS) + " |", "|" + "---|" * len(COLS)]
        md += ["| " + " | ".join(str(x) for x in r) + " |" for r in prows]
        md.append("")
    md.insert(2, "| Arm | Segments | Purchased (CAD) | Filament (CAD) | Total (CAD) |\n|---|---|---|---|---|\n" +
              "\n".join(f"| {c} | {n} | {p:.0f} | {f:.0f} | {p + f:.0f} |" for c, n, p, f, _ in summary) + "\n")
    md += ["## Alternatives\n", "* Drivers: A4988 instead of TMC2209 (cheaper, louder, no StealthChop).",
           "* Motors: 48 mm NEMA 17 (~0.5 N m) adds ~30 % tension headroom (more payload) for ~$4 more each.",
           "* Tendon guides: 6 mm lengths of 4/2 mm PTFE tube instead of printed bushings (lower friction, mu ~0.08).",
           "* Pads: cast silicone (Shore 20-30A) in a printed mould instead of TPU, for more grip on smooth objects."]
    (out / "README.md").write_text("\n".join(md) + "\n")
    return summary
