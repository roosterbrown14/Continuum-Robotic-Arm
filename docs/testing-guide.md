# Testing guide

None of the tests below has been carried out for this repository. They are the procedures that would turn the
estimates into measured results. Record the data in `data/measured/` and label it **measured**.

## Bench checks (no arm fitted)

| # | Test | Pass criterion |
|---|---|---|
| 1 | Firmware compiles and uploads | `arduino-cli compile --fqbn arduino:avr:uno firmware/continuum_arm` succeeds |
| 2 | E-stop, hardware pole | pressing it removes VMOT (measure 0 V at the shield) |
| 3 | E-stop, sense pole | serial prints `# E-STOP`; unplugging the E-stop lead also triggers it |
| 4 | Tension switches | each switch reads closed (0) at 8 N +- 1 N (hanging mass) |
| 5 | Joystick | centre reading within +-20 counts of 512; full deflection reaches the commanded limit |
| 6 | Gripper servo | sweeps open to closed with the pot; no stall at the end points |

## Arm tests

| # | Test | Method | Compare with |
|---|---|---|---|
| 7 | Neutral calibration repeatability | calibrate 5 times; measure tip position with a dial gauge / camera | repeatability estimate |
| 8 | Bend vs command | calibration.md section 4 | `analysis.tip_position` |
| 9 | Hysteresis | approach a target bend from both sides; measure the difference | hysteresis term of the error budget |
| 10 | Tendon tension | inline luggage scale or load cell at a tensioner, at full bend, with and without payload | `charts/tendon_tension_and_motor_torque.png` |
| 11 | Payload | add masses in 10 g steps at the gripper until steps are lost or the tip sags more than 20 mm | payload estimate |
| 12 | Base stability | full bend toward an edge with the rated payload; tilt test with a spring scale | stability SF |
| 13 | Gripper force | grip a kitchen-scale probe (pad force) and a load cell (pull-out) at 0 / 90 / 128 deg arm bend | `charts/gripper_force.png` |
| 14 | Endurance | 1000 random joystick moves; inspect guides, tendons, sockets | no fraying, no socket play > 0.3 mm |

## Software tests (run here)

`pytest -q` runs:
* the kinematics tests;
* the analysis sanity checks;
* the mesh validity checks (watertight, within 245 mm);
* the firmware-math host test, which compiles `arm_math.h` with g++ and checks it against Python.
