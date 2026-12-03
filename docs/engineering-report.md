# Engineering report: modular tendon-driven continuum arm with a 3-finger adaptive gripper

**Status:** design and analysis only. Nothing has been built or tested. Results are labelled as one of:
* **analytical** (closed-form);
* **numerical** (the discrete chain statics model, or the 2-D finite-element run);
* **typical / assumed** (catalogue-class values that were not verified).

No measured data exists yet.

## 1. Objective and requirements

* A flexible arm bent by three independently driven tendons at 120 deg, built from identical, replaceable triangular
  segments, in short / medium / long configurations.
* Three arm motors and one gripper motor inside a PLA base; Arduino Uno; joystick control; E-stop.
* A three-finger compliant / underactuated gripper with one motor.
* Analysis of:
  * tendon tension, motor torque, bend angle, reach and payload vs length;
  * base stability and gripper force;
  * displacement vs angle, deformation and accuracy.

## 2. Architecture and design rationale

| Decision | Choice | Why |
|---|---|---|
| Joint | ball pivot (14 mm) + 3 compression springs at r 15 mm | The pivot carries the tendon compression and fixes the joint centre. The springs give a defined, isotropic bending stiffness (1.5 k r^2 = 675 N mm/rad) that spreads the bend over the joints and straightens the arm when unpowered. |
| Segment | one printed part: triangular disc + ball (top) + slit socket (bottom) + PETG lock clip | Segments snap together, so adding or removing one is a 1-minute job. Every segment is identical and replaceable. |
| Tendon routing | press-in flared guide bushings at r 26 mm on the triangle corners | Smooth, replaceable wear surfaces. A large radius gives more moment per newton. |
| Gripper actuation | Bowden cable down the central bore (neutral axis) to a servo in the base | The bore lies on the bending axis, so arm bending barely changes the cable path length. The motor stays in the base, as the spec requires. |
| Arm motors | NEMA 17 steppers, TMC2209, CNC Shield V3 | Unlimited travel (a long arm needs up to 74 mm of tendon, about 2 spool turns). Position comes from step counting, with no encoder interrupts (the Uno has only 2). Cheap and holds position (section 4.2). |
| Tension | spring-loaded 623 idler per tendon, with a microswitch | Keeps 8 N pretension and takes up the second-order slack. The switch is also the calibration reference and the slack / broken-tendon detector. |
| Travel limits | joint conical stops (15 deg), tendon stop beads, soft limits | Several independent layers. |

The modularity has limits. Each extra segment adds bend range and reach, but it costs payload, accuracy and
stiffness (section 5). The arm cannot be extended indefinitely: at 16 segments the model predicts under 10 g of payload.

## 3. Geometry and configurations

| | Short | Medium | Long |
|---|---|---|---|
| Segments / joints | 4 / 5 | 8 / 9 | 12 / 13 |
| Length, base adapter to fingertips (straight) | 235 mm | 315 mm | 395 mm |
| Mechanical bend limit (15 deg/joint) | 75 deg | 135 deg | 195 deg |
| Usable bend (gripper clear of the base) | 75 deg | 135 deg | 168 deg |
| Commanded limit (firmware) | 71 deg | 128 deg | 160 deg |
| Max horizontal reach | 155 mm | 222 mm | 277 mm |
| Max tendon travel | 33 mm | 59 mm | 74 mm |
| Arm + gripper mass | 121 g | 176 g | 232 g |

Masses come from the CAD volumes multiplied by density and estimated infill (`data/masses_g.json`).

## 4. Analysis

Methods are in [math.md](math.md) and in the `armlib/analysis.py` docstrings. Key inputs, all **assumed**:
* joint springs 2 N/mm;
* pretension 8 N, which balances the 3 x 8 N spring preload so the joints sit near zero axial load;
* guide friction mu = 0.15;
* tendon EA = 5 kN;
* NEMA 17 holding torque 0.40 N m, 55 % usable at low speed;
* spool radius 6 mm;
* motor safety factor 1.5, tendon safety factor 4 (with a 60 % knot efficiency).

### 4.1 Tendon displacement vs bend (analytical)

The exact joint geometry and the linear form `dL = -r_t theta cos(phi_i - phi)` agree within about 3 % up to 115 deg
(`charts/tendon_displacement_vs_bend.png`). The firmware uses the exact form.

### 4.2 Tendon tension and motor torque (numerical, chain statics + capstan friction)

The allowable tendon tension is 23.2 N, limited by the motor (the tendon allows 33 N). With the rated payload over the
full usable bend, the peak motor tensions are 21 / 19 / 20 N, which is 0.12-0.13 N m at the spool. That is within the
0.22 N m usable torque (`charts/tendon_tension_and_motor_torque.png`).

![Tension and torque](../charts/tendon_tension_and_motor_torque.png)

Actuator comparison (`charts/actuator_comparison.png`):
* **Positional servos** cannot supply the travel: 180 deg on a 6-10 mm spool gives 19-31 mm, but up to 74 mm is needed.
* **Geared DC motors** with encoders would need three encoder interrupts. The Uno has two, and they also need PID tuning.
* **Steppers** win on travel, holding, cost and simplicity. Their weakness (open-loop position) is covered by the
  calibration and the slack detection.

### 4.3 Payload vs arm length (numerical)

| Segments | 2 | 4 | 6 | 8 | 10 | 12 | 14 | 16 |
|---|---|---|---|---|---|---|---|---|
| Max payload (model), g | 522 | 293 | 204 | 146 | 102 | 68 | 38 | 9 |
| **Recommended safe payload (50 %), g** | 261 | **147** | 102 | **73** | 51 | **34** | 19 | 5 |
| Usable bend, deg | 45 | 75 | 105 | 135 | 149 | 168 | 181 | 190 |
| Repeatability, mm | 0.5 | 0.9 | 1.7 | 2.9 | 4.5 | 7.2 | 10.6 | 14.9 |
| Absolute accuracy (uncompensated), mm | 1.0 | 2.6 | 8.7 | 24 | 51 | 93 | 142 | 201 |

![Segments](../charts/segments_vs_payload_flexibility_accuracy.png)

The payload is the worst case over every pose in the usable range, all directions, with motor tension below the
allowable. The 50 % "safe" value leaves margin for:
* unmodelled friction;
* dynamic loads;
* PLA creep;
* the assumed spring rate and torque values.

For the short arm with a friction grip, the gripper (section 4.6) becomes the limit at large bends.

### 4.4 Structural deformation and stress

* **Tendon stretch** (EA 5 kN): adds about 2 mm of tip deflection on the medium arm at the rated payload
  (`charts/structural_deformation_medium.png`).
* **Gravity redistribution** (numerical chain model with joint springs and stops) is the dominant shape error. The base
  joints carry more moment and bend more than the constant-curvature model assumes. At 60 % bend the error is
  2 / 24 / 93 mm (short / medium / long). It is systematic and repeatable, so a measured correction table could
  compensate it (future work).
* **Stresses** are low everywhere (analytical estimates):
  * ball neck (7.5 / 4.6 mm annulus) under 60 N of tendon compression: about 2 MPa;
  * disc plate bending from the springs and tendon redirection: under 1 MPa.
* **FEA** (2-D plane-stress, scikit-fem, actually run): the proximal finger link under 4x its predicted contact load
  peaks at 2.0 MPa, a safety factor of about 10 against a 20 MPa PLA allowable
  (`simulations/results/fea_finger_link.png`, assumptions in `simulations/assumptions/`).

So PLA strength is not the limit. Creep under sustained bend and wear at the guides and sockets are the durability
concerns.

### 4.5 Base stability (analytical)

Base mass is about 1.44 kg (printed parts, three steppers, servo, electronics). The tipping safety factor about the
base edge, at the worst pose with the rated payload and a 1.5 dynamic factor, is 45 / 13 / 13 for short / medium /
long (`charts/base_stability.png`). The base is stable without ballast. The ballast pocket and rubber feet are for
desk grip and rough handling.

### 4.6 Gripper force (analytical)

A 1.0 N m-class servo used at 50 %, on a 10 mm spool, gives 50 N of cable tension. Bowden friction through the arm and
base leaves 34 N at the palm with the arm straight and 24 N at 128 deg. The tri-yoke splits it about equally to the
three fingers. With 3 mm / 6 mm tendon moment arms and the return elastic subtracted:
* the distal pinch force is about 1.3 N per finger (straight) and 0.65 N (128 deg);
* with silicone (mu 0.8) the friction grasp capacity is about 330 g (straight) and 160 g (128 deg).

These exceed the arm's rated payloads (`charts/gripper_force.png`).

The floating yoke tilts so that a finger blocked by the object lets the other two keep closing, and the two-phalanx
fingers wrap. A known weakness of single-tendon underactuated fingers is that the proximal phalanx can lose contact
(ejection) with small moment arms. Future work: a larger proximal moment arm (pulley) or a cast silicone finger.

### 4.7 Positioning accuracy (estimate)

The repeatability terms are:
* step quantisation, 0.12-0.2 mm;
* friction hysteresis;
* ball-socket clearance, 0.1 mm per joint (random walk).

The systematic terms are tendon stretch and the gravity model error. See `charts/positioning_error_budget.png`.

## 5. Effect of adding segments (summary)

* **Flexibility** grows linearly: 15 deg per joint. Usable bend saturates once the gripper can reach the base.
* **Reach** grows sub-linearly.
* **Payload** falls steeply, roughly as 1 / length^1.5. The moment arm grows, the arm's own weight grows, and friction
  grows exponentially with the total bend.
* **Accuracy** degrades faster than linearly: friction, compliance and gravity redistribution all accumulate.

Practical recommendation: medium (8 segments) is the best balance. Use long only for light tasks with ballast and
reduced bend.

## 6. Limitations and assumptions

* Nothing built, measured or tested.
* Spring rate, friction, tendon stiffness, motor torque and servo torque are assumed typical values.
* The FEA covers one part in 2-D only. No FEA of the segments (their stresses are tiny by hand calculation).
* The constant-curvature control model is uncompensated for gravity, so absolute accuracy for medium and long arms is
  poor (tens of mm) until a correction is added. Repeatability is much better.
* Torsion about the arm axis is resisted only by spring shear (not modelled).
* Prices are estimates.

## 7. Future work

Gravity-compensated kinematics (a measured lookup table or a chain model in firmware), a wrist IMU for closed-loop
tip correction, load-cell tension sensing, PTFE-lined guides, cast silicone fingers, and a second tendon section for an
S-curve.
