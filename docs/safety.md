# Safety, emergency stop and failure analysis

This is a low-force desktop arm (tendon tensions up to about 23 N, gripper fingertip force about 1-2 N). The hazards
are pinch points in the joints, gripper and spools; stored spring and tendon energy; a 12 V / 5 A supply; and tipping
of the base with long arms.

## Emergency stop (two channels)

1. **Hardware:** a 22 mm latching mushroom E-stop. Its NC pole 1 is wired in series with the 12 V supply to the stepper
   drivers (VMOT). Pressing it removes motor power regardless of the firmware.
2. **Firmware:** its NC pole 2 runs from A3 to GND. A3 reads HIGH when the button is pressed **or a wire breaks**, so the
   firmware disables the drivers (EN high), stops all motion and enters the ESTOP state.

After an E-stop the steppers are unpowered and the joint springs straighten the arm, so positions are lost. The firmware
will not move again until the E-stop is released **and** the CAL button is held for 2 s with the arm straight. The
gripper servo is not cut, so it keeps holding the object. Its command is frozen.

## Other protections

* **Mechanical travel limits:**
  * conical stops limit every joint to 15 deg;
  * a crimped stop bead on each tendon, 2 mm beyond the full-pull length, hits the tendon guide;
  * the spool flanges retain the tendon.
* **Software limits:** bend clamped to the commanded limit (section 2 of `math.md`), step targets clamped to +-9000
  steps, acceleration and speed limited.
* **Slack / broken-tendon detection:** if a tension switch stays open for more than 0.3 s while running, the firmware
  faults and disables the drivers.
* **Current limits:** TMC2209 Vref is set for about 0.9 A RMS. At that current the motor cannot pull a tendon past its
  working load with the safety factors in the analysis.
* **Electrical:** use a fused 12 V adapter. Keep all grounds common. Set the buck to 6.0 V **before** connecting the servo.

## Safe use

* Keep fingers out of the joints and the gripper while powered. The gripper is weak, but the spools in the base are
  pinch points: close the maintenance panels before running.
* Do not exceed the [rated payloads](engineering-report.md#results). Fit the ballast for the long arm.
* Do not leave the arm bent and powered for long periods. PLA creeps under sustained load.
* Replace a frayed tendon immediately. Inspect the guides for wear (the friction coefficient rises).

## FMEA (qualitative; engineering judgement, not measured data)

S = severity, O = occurrence, D = detection difficulty (1-5). RPN = S x O x D.

| Item | Failure mode | Effect | S | O | D | RPN | Mitigation |
|---|---|---|---|---|---|---|---|
| Tendon | fray / snap at a guide or knot | arm springs straight; tendons whip | 3 | 3 | 2 | 18 | flared guides, crimp terminations, SF 4, slack detection |
| Tendon | jumps off the spool / idler | slack, position lost | 2 | 2 | 2 | 8 | spool flanges, idler slot, tension switch fault |
| Ball socket | pops out under spring push when slack | segment separates | 3 | 2 | 2 | 12 | PETG lock clip, preload balanced by pretension |
| Joint stop | wears, bend exceeds 15 deg | tendon over-travel | 2 | 2 | 3 | 12 | soft limits below the stop, inspection |
| PLA segment | creep / crack at the neck | play, misalignment | 2 | 2 | 3 | 12 | stresses < 3 MPa (analysis), 4 walls, 0.16 mm layers |
| Stepper | missed steps (overload) | position drift | 2 | 3 | 3 | 18 | torque SF 1.5, re-calibrate, acceleration limits |
| Firmware | stuck in a motion loop | uncontrolled motion | 3 | 1 | 2 | 6 | hardware E-stop pole cuts VMOT |
| E-stop wiring | broken wire | E-stop ineffective | 4 | 1 | 1 | 4 | NC wiring: a break is detected as an E-stop |
| Servo | stall at closure | heat, brown-out | 2 | 3 | 2 | 12 | slew-limited command, 5 A buck, closed-angle setting |
| Base | tips with a long arm + payload | arm falls | 3 | 2 | 1 | 6 | stability SF > 1.5 at rated load; ballast pocket |
| Power | reverse polarity / short | board damage | 3 | 1 | 2 | 6 | fused adapter, keyed jack |
