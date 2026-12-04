# Electronics

![Power distribution](wiring/power_distribution.png)
![Pin table](wiring/pin_table.png)

## Components

| Function | Part | Notes |
|---|---|---|
| Controller | Arduino Uno R3 | default board per the project requirements |
| Motor drivers | CNC Shield V3 + 3 x TMC2209 (step/dir, 1/16) | A4988 also works |
| Arm motors | 3 x NEMA 17, 40 mm (about 0.40 N·m) | 0.9 A RMS via Vref |
| Gripper motor | MG996R-class servo | powered at 6.0 V from a 5 A buck |
| Supply | 12 V 5 A adapter, rocker switch | |
| Safety | 22 mm latching E-stop, 2 NC poles | pole 1 cuts VMOT; pole 2 is sensed on A3 |
| Inputs | thumb joystick (A0/A1, push A2), 10 k pot (A4), CAL button (A5) | joystick box on a 6-core cable |
| Feedback | 3 tension microswitches (D9-D11) | calibration reference + slack detection; steps counted in firmware |

## Current budget (estimate)

| Load | Voltage | Current |
|---|---|---|
| 3 steppers (TMC2209 chopping, 0.9 A RMS each) | 12 V | about 1.5 A average from the supply |
| Servo (stall up to about 2.5 A at 6 V) | 6 V via buck | up to about 1.4 A at 12 V |
| Uno + shield logic | 12 V barrel | 0.1 A |
| **Peak total** | 12 V | **about 3 A → 5 A adapter** |

## Firmware

`firmware/continuum_arm/` (Uno). Libraries: **AccelStepper** (`arduino-cli lib install AccelStepper`), plus Servo and
EEPROM (built in). Compile and upload:

```bash
arduino-cli compile --fqbn arduino:avr:uno firmware/continuum_arm
arduino-cli upload  --fqbn arduino:avr:uno -p /dev/ttyACM0 firmware/continuum_arm
```

Compile-checked here: 43 % flash, 29 % RAM. It has not been run on hardware.

| Feature | How |
|---|---|
| Joystick → tendon mapping | `arm_math.h`: deadzone, expo, theta/phi, exact joint geometry → steps ([math](../docs/math.md)) |
| Coordinated motion | per-move speed / acceleration scaled so all 3 motors arrive together |
| Acceleration limits | AccelStepper, 3000 steps/s²; bend vector rate-limited at 0.9 rad/s |
| Movement limits | commanded bend limit per configuration; step clamp ±9000 |
| Tendon calibration | wind in until each tension switch closes, back off 0.2 mm, zero |
| Neutral calibration | joystick centre averaged and stored in EEPROM |
| Gripper | pot → servo angle between the calibrated open / closed end points, slew-limited |
| Hold | joystick push toggles RUN / HOLD |
| E-stop | A3 high → drivers disabled, motion stopped, recalibration required |
| Fault | a tension switch open > 0.3 s → drivers disabled |
| Telemetry | serial 115200: state, step positions, theta, phi, gripper angle, fault |
