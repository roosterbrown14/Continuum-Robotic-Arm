# Calibration

## 1. Before first power-up

1. **Driver current:** set the TMC2209 Vref for about 0.9 A RMS (Vref about 1.27 V on common modules; check your module's
   formula). Set 1/16 microstepping with the shield jumpers (MS1/MS2 per the module's table).
2. **Buck:** adjust to 6.0 V with no load before connecting the servo.
3. **Motor direction:** with the tendons not yet wound, jog each motor (serial monitor) and check that positive steps
   **wind the tendon in**. If not, set `DIR_INVERT[i] = true` in the sketch (or reverse one coil pair).
4. **Gripper end points:** set `GRIP_OPEN` / `GRIP_CLOSED` (servo degrees) so the fingers open fully and the pads just meet
   with no object. This stops the servo stalling.

## 2. Tendon pretension (tensioners)

Each tensioner holds the tendon at about 8 N with its spring. The tension switch must close **at** that tension:

1. Hang a 0.8 kg mass (7.8 N) on the tendon at the top-plate exit, with the arm removed.
2. Turn the M3 adjuster until the switch just clicks closed.
3. Remove the mass; the switch should open.

## 3. Neutral (straight) position: every power-up and after an E-stop

1. Clip the printed calibration jig halves around the arm (one pair per 4 segments) so all segments are coaxial.
2. Centre the joystick and do not touch it.
3. Hold CAL for 2 s. For each tendon in turn, the firmware winds slowly until its tension switch closes, backs off
   0.2 mm and sets zero. It also averages the joystick centre and stores it in EEPROM.
4. Remove the jig. The serial monitor reports `# CAL done` and the arm follows the joystick.

## 4. Bend check (optional, gives measured data)

1. Command bends of 25 / 50 / 75 / 100 % toward each tendon. Photograph the arm square-on against a grid and measure the
   tip position.
2. Record the results in `data/measured/bend_check.csv` (columns: config, theta_cmd_deg, phi_cmd_deg, tip_x_mm, tip_z_mm).
   Compare with `armlib.analysis.tip_position`.
3. The difference is the real positioning error. Label it **measured** and compare it with the estimated error budget.

## 5. Spring rate (recommended)

The joint spring rate (2 N/mm) is an assumed value. Measure one spring: compress it by 4 mm with known masses and compute
k = F / x. If it differs by more than 20 %, set `spring_k` in `armlib/kinematics.py` and rebuild the analysis.
