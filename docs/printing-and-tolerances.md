# Printing instructions and tolerances

## General settings

* PLA for the structure, PETG for the clips and the tensioner sliders (springier, tougher), TPU 95A for the pads.
* 0.4 mm nozzle, 0.2 mm layers unless noted. Segments and spools use 0.16 mm layers for a smooth ball and drum.
* Printer must hold +-0.1 mm on holes. Print a segment first and test the fits below before printing the full set.

Per-part settings (orientation, walls, infill, supports, grams) are in `data/printed_parts.csv` and the BOM. They come
from the `PRINT` table in `armlib/cadparts.py`.

## Fits and tolerances (designed into the CAD, `TOL` in `armlib/cadparts.py`)

| Interface | Nominal | Designed clearance | Fit | If it is wrong |
|---|---|---|---|---|
| Ball (dia 14) in socket | sphere R 7.0 in R 7.1 | 0.10 mm radial | snap (0.35 mm undercut, 4 slits) + PETG clip | sand the ball / scale the socket 100.5 % |
| Tendon guide in disc | 4.3 OD in 4.2 hole | -0.05 mm | press | ream the hole 4.2 mm |
| Spring seat in pocket | 7.6 in 8.0 | 0.2 mm | slip (glue optional) | - |
| Finger pins 3 mm | 3.0 pin in 3.3 hole | 0.15 mm | running | drill 3.2 mm |
| Spool on 5 mm D-shaft | 5.0 in 5.1 + D flat | 0.05 mm | slip + M3 grub screw | - |
| Clevis / tongue | 12.7 gap for 12.0 link | 0.35 mm per side | running | - |
| Base adapter spigot | 28.0 in 28.6 | 0.3 mm | locating | - |
| Pad rail in slot | rail = slot - 0.4 | 0.2 mm per side | slide (glue for TPU) | - |
| Shaft holes, M3 | 3.4 clearance / 2.8 tap | - | - | - |

## Print orientation notes

* **Segment:** socket (cup) down on the bed, ball up. The cup's 4 slits print vertically, and the sphere top needs no
  support at 0.16 mm layers.
* **Fingers:** on their side, so the pin holes are vertical (round, strong across layers).
* **Base tray:** 240 x 240 mm needs a 250 mm-class bed (it is within the 245 mm limit). About 14 h at 0.28 mm layers.
* **Calibration jig:** flat face down, two halves per 4 segments.

## Hardware notes

* Tendons: braided UHMWPE 0.4-0.5 mm. Melt-seal the cut ends. Terminate them with a crimp sleeve in the wrist adapter's
  pocket and tighten the M3 clamp screw. At the spool, pass the tendon through the cross-hole and knot it.
* Joint springs: 6 mm OD x 21 mm free length, about 2 N/mm. Measure the rate (calibration.md section 5).
