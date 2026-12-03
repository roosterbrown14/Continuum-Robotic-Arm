# Continuum Robotic Arm: modular tendon-driven arm with a 3-finger adaptive gripper

A flexible robot arm made of identical, snap-together triangular segments. Three tendons, 120 deg apart, are driven by
three stepper motors in the base and bend the arm in any direction. A fourth motor (a servo in the base) closes an
underactuated three-finger gripper through a Bowden cable running down the arm's neutral axis. Control is an Arduino Uno
with a joystick, and there is a two-channel emergency stop.

> **Status: design and analysis.** Not yet built or tested. Every performance figure is an **estimate** from an
> analytical or numerical model (labelled throughout). One 2-D finite-element analysis was actually run (scikit-fem).
> No physical tests and no 3-D FEA or CFD have been performed.

![Medium arm bent](renders/medium_bent.png)

| Bending | Gripper | Modular assembly |
|---|---|---|
| ![bend](animations/bending_directions.gif) | ![grip](animations/gripper_operation.gif) | ![assembly](animations/modular_assembly.gif) |

## Specifications (estimates)

| | Short | Medium | Long |
|---|---|---|---|
| Segments / joints | 4 / 5 | 8 / 9 | 12 / 13 |
| Length, adapter to fingertips | 235 mm | 315 mm | 395 mm |
| Bend range (commanded) | 71 deg | 128 deg | 160 deg |
| Max horizontal reach | 155 mm | 222 mm | 277 mm |
| **Recommended safe payload** | **147 g** | **73 g** | **34 g** |
| Model max payload | 293 g | 146 g | 67 g |
| Repeatability / uncompensated accuracy | 0.9 / 2.6 mm | 2.9 / 24 mm | 7.2 / 93 mm |
| Base tipping safety factor (rated load) | 45 | 13 | 13 |
| Cost (purchased + filament, CAD) | ~$266 | ~$272 | ~$278 |

Gripper:
* fingertip force about 1.3 N per finger with the arm straight, 0.65 N at a 128 deg bend;
* friction grasp of about 330 g (straight) and 160 g (128 deg);
* opening about 60 mm.

Adding segments buys bend range and reach but costs payload and accuracy steeply. The arm cannot be lengthened without
limit (16 segments: under 10 g payload). See `charts/segments_vs_payload_flexibility_accuracy.png`.

## Design in brief

* **Segment:**
  * one printed part: a triangular disc with a 14 mm ball on top and a slit socket underneath, locked with a PETG clip;
  * three flared tendon-guide bushings at r 26 mm;
  * three restoring springs (2 N/mm) at r 15 mm, giving an isotropic bending stiffness;
  * 15 deg conical stop per joint.
* **Drive:** NEMA 17 + TMC2209 steppers (selected over geared DC motors and servos: `charts/actuator_comparison.png`).
  Each has a 6 mm spool and a spring-loaded idler that holds 8 N pretension; a microswitch on the idler provides the
  calibration reference and slack detection.
* **Gripper:** palm, floating tri-yoke (force equaliser), two-phalanx fingers with elastic return and replaceable TPU or
  silicone pads.
* **Control:** joystick direction sets the bend direction and deflection sets the bend angle. Tendon lengths come from
  exact joint geometry, with coordinated, acceleration-limited stepper motion. Full derivation: [docs/math.md](docs/math.md).

## Repository map

| Path | Contents |
|---|---|
| `armlib/` | Python source: kinematics, CadQuery parts (`cadparts.py`), assembly (`arm.py`), analysis, charts, BOM, build |
| `cad/stl`, `cad/step` | 26 printable parts (STL + STEP), all watertight and within 245 mm |
| `cad/step/assemblies` | STEP assembly of the medium arm + per-part STEP of the commercial reference models |
| `cad/assemblies` | assembled straight and bent STL for each configuration + interactive 3D viewers (`*_viewer.html`) |
| `cad/exploded` | exploded STL for each configuration |
| `renders/` | straight, bent and exploded renders; base internals |
| `animations/` | bending directions, gripper operation, modular assembly (GIF) |
| `drawings/` | dimensioned print sheet of every printed part; section through the joints |
| `charts/` | all analysis charts |
| `data/` | configuration results, segment sweep, masses, printed-part table, validation |
| `simulations/` | FEA script, assumptions and results (finger link) |
| `firmware/continuum_arm/` | Arduino sketch + `arm_math.h` (host-tested) |
| `electronics/` | power distribution diagram, pin table, current budget |
| `bom/` | purchased and printed BOMs for each configuration (CSV + Markdown) |
| `docs/` | engineering report, math, assembly guide, printing and tolerances, calibration, testing guide, safety and FMEA |
| `tests/` | pytest suite |
| `tools/` | `build.py` (regenerate everything), `validate.py` (interference check) |

## Build, test, upload

```bash
python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
python tools/build.py              # CAD, renders, animations, analysis, charts, BOM (~20-30 min)
python tools/validate.py           # assembly interference check, 12 poses
python simulations/scripts/fea_finger_link.py
pytest -q
arduino-cli lib install AccelStepper
arduino-cli compile --fqbn arduino:avr:uno firmware/continuum_arm
```

## Documentation

* [Engineering report](docs/engineering-report.md): requirements, rationale, analysis, results, limitations
* [Mathematics](docs/math.md): joystick to bend to tendon displacement, and statics
* [Assembly guide](docs/assembly-guide.md) · [Printing and tolerances](docs/printing-and-tolerances.md) ·
  [Calibration](docs/calibration.md) · [Testing guide](docs/testing-guide.md) · [Safety and FMEA](docs/safety.md)
* [BOM](bom/README.md) · [Electronics](electronics/README.md)

## Limitations

* Nothing built or measured. Spring rate, friction, tendon stiffness and motor torques are assumed typical values.
* The constant-curvature control model ignores gravity, so absolute accuracy for medium and long arms is tens of mm until
  a correction table or tip sensing is added. Repeatability is much better.
* The FEA is 2-D, for one part only. Other stresses are hand estimates (all low).
* Torsion about the arm axis is not modelled.

## Future work

Gravity-compensated kinematics, a wrist IMU for closed-loop correction, tendon load cells, PTFE-lined guides, cast
silicone fingers, and a second independently driven section for S-curves.

## License

MIT. See [LICENSE](LICENSE).
