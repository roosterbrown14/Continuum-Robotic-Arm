# Joystick, bending and tendon displacement: the mathematics

Implemented identically in `armlib/kinematics.py` (Python) and `firmware/continuum_arm/arm_math.h` (Arduino). The
test `tests/test_firmware_math.py` compiles the header on the host and checks the two agree to 0.002 mm.

## 1. Arm description

* n joints (n = segments + 1: base adapter to segment 1, ..., last segment to the wrist adapter).
* Each joint is a ball pivot midway across a gap g = 14 mm between the top face of one disc and the bottom face of the next.
* Three tendons pass through every disc at radius r_t = 26 mm, at angles phi_A = 90 deg, phi_B = 210 deg,
  phi_C = 330 deg. They are anchored in the wrist adapter and wound on spools (radius r_s = 6 mm) in the base.
* A bend is described by two numbers: the **total bend angle theta** (sum of all joint tilts) and the **bend direction
  phi** (azimuth, measured from +x in the base plane).

**Constant-curvature assumption:** every joint tilts by the same angle alpha = theta / n, all toward phi. This holds when
the joint springs are equal and gravity and friction are small. Where it fails, see section 6.

## 2. Joystick to bend

The joystick gives (jx, jy) in [-1, 1] after centring with the calibrated rest values.

```
m      = sqrt(jx^2 + jy^2)
if m < d:  theta = 0                                  (radial deadzone d = 0.08)
m'     = min(1, (m - d) / (1 - d))
m''    = (1 - e) m' + e m'^3                          (expo e = 0.3: finer control near straight)
theta  = theta_max * m''
phi    = atan2(jy, jx)
```

Pushing the stick in a direction bends the arm toward that direction. How far it is pushed sets how much it bends
(position control, not velocity control).

`theta_max` is 95 % of the mechanical limit n x 15 deg. For the long arm it is also capped at 160 deg so the gripper
cannot reach the base (see `analysis.theta_limits`):

| Arm | Segments | Joints | Mechanical limit | Commanded limit |
|---|---|---|---|---|
| short | 4 | 5 | 75 deg | 71 deg |
| medium | 8 | 9 | 135 deg | 128 deg |
| long | 12 | 13 | 195 deg | 160 deg |

The firmware rate-limits the bend **as a vector** b = theta (cos phi, sin phi), at 0.9 rad/s. When the stick is swept
across the centre, the arm then passes smoothly through straight instead of swinging round at full bend.

## 3. Exact tendon length across one joint

Work in the bending plane of one joint. The pivot is at the origin. The lower disc's top face is at z = -g/2 and the
upper disc's bottom face is at z = +g/2 before tilting. Tendon i sits at a radial offset along the bend direction of

```
a_i = r_t cos(phi_i - phi)
```

Its offset perpendicular to the bend plane does not change when the joint tilts, so only `a_i` matters. Tilting the upper
disc by alpha toward +a moves the upper hole from (a, +g/2) to

```
( a cos(alpha) + (g/2) sin(alpha),  -a sin(alpha) + (g/2) cos(alpha) )
```

The tendon chord runs from the lower hole (a, -g/2) to this point:

```
dx = a (cos(alpha) - 1) + (g/2) sin(alpha)
dz = -a sin(alpha) + (g/2)(1 + cos(alpha))
l_i(alpha) = sqrt(dx^2 + dz^2)
```

## 4. Whole-arm tendon displacement and motor steps

```
dL_i(theta, phi) = n * ( l_i(theta / n) - g )            (negative = tendon shorter = wound in)
steps_i          = round( -dL_i / (2 pi r_s) * 3200 )     (200 steps x 1/16 microstepping)
```

**Small-angle form.** For small alpha, `l - g ~= -a alpha`, so

```
dL_i ~= -r_t * theta * cos(phi_i - phi)
```

Each tendon's length change is a cosine of the angle between the tendon and the bend direction. Bending toward tendon A
shortens A by r_t theta and lengthens B and C by r_t theta / 2 each. With a 6 mm spool, one motor revolution changes a
tendon by 37.7 mm. The medium arm at 128 deg needs about 58 mm on the inside tendon (about 1.5 turns).

**Second-order slack.** In the exact form the three changes do not sum to zero: their sum is slightly negative and grows
with theta^2 (`charts/tendon_displacement_vs_bend.png`). The firmware commands the exact lengths, and the spring
tensioners absorb what is left (model error, tendon stretch).

## 5. Inverse direction (for reference)

Given measured displacements dL_A, dL_B, dL_C, the small-angle bend is

```
theta cos(phi) = -(2 / (3 r_t)) * sum_i dL_i cos(phi_i)
theta sin(phi) = -(2 / (3 r_t)) * sum_i dL_i sin(phi_i)
```

This works because the sums of cos^2 and sin^2 over three tendons 120 deg apart are each 3/2.

## 6. Where the model is wrong (and by how much)

* **Gravity:** the base joints carry more moment than the tip joints, so the springs let them bend more. The real shape is
  not a constant-curvature arc. The discrete chain model in `armlib/analysis.py` (`gravity_redistribution`) puts the
  resulting tip error at roughly 2 / 20 / 90 mm (short / medium / long) at 60 % bend. That is the largest error term for
  the longer arms (`charts/positioning_error_budget.png`).
* **Friction:** each tendon slides over every disc it passes, so the tension falls toward the tip (capstan law). This
  produces hysteresis on direction reversal.
* **Tendon stretch:** braided UHMWPE stretches about 4 % at break. The load-dependent stretch is uncompensated.

Possible improvements, not implemented here: a per-pose correction table measured with the arm, or tip sensing (an IMU
in the wrist) for closed-loop correction.

## 7. Tendon tension needed (statics)

For each joint, the moment the tendons must supply is the spring moment plus the moment of everything above that joint
(gravity), taken about the pivot. With three pull-only tendons, two moment equations leave one free parameter: adding
equal tension to all three changes almost nothing. The analysis picks the solution whose slackest tendon is at the 8 N
pretension. In the worst direction (30 deg off a tendon) the largest tension is

```
T_max = T_pre + (2 / 3) * (M / r_t) * sqrt(3)  ~=  T_pre + 1.155 M / r_t
```

Each motor tension is then the largest joint tension along its tendon, multiplied by exp(mu x wrap) for friction.
