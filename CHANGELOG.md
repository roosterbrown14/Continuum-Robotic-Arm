# Changelog

## 0.1.0 (2026-12-02)

* Initial design: modular triangular segments (ball pivot + 3 restoring springs), 3-tendon stepper drive with spring
  tensioners and tension switches, Bowden-driven tri-yoke 3-finger gripper, base enclosure and joystick box.
* Kinematics (exact joint geometry), chain statics with friction, payload / accuracy / stability / gripper analysis,
  segment-count sweep, 2-D FEA of the finger link (scikit-fem).
* Arduino Uno firmware (AccelStepper), host-tested math header.
* CAD: 26 printable parts (STL/STEP), assemblies and exploded models for short / medium / long arms, renders,
  animations, drawings, interactive viewers; BOMs; docs; tests.
