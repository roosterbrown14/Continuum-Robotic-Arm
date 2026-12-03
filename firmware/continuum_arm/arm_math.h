// arm_math.h - joystick -> bend -> tendon length -> motor steps.  Pure C++ (no Arduino calls) so the same code
// is unit-tested on the host against the Python model (tests/test_firmware_math.py).  Mirrors armlib/kinematics.py.
#pragma once
#include <math.h>

namespace arm {

// ---- geometry (mm, rad) - keep in sync with armlib/kinematics.py Geom
const float R_T = 26.0f;          // tendon channel radius
const float GAP = 14.0f;          // disc gap (ball pivot in the middle)
const float ALPHA_MAX = 15.0f * (float)M_PI / 180.0f;   // mechanical stop per joint
const float R_SPOOL = 6.0f;       // spool radius
const long STEPS_REV = 200L * 16L;
const float PHI_T[3] = {90.0f * (float)M_PI / 180.0f, 210.0f * (float)M_PI / 180.0f, 330.0f * (float)M_PI / 180.0f};

struct Bend { float theta; float phi; };

// Exact tendon chord length across one joint for radial offset a along the bend direction.
inline float jointLength(float alpha, float a) {
  float dx = a * (cosf(alpha) - 1.0f) + 0.5f * GAP * sinf(alpha);
  float dz = -a * sinf(alpha) + 0.5f * GAP * (1.0f + cosf(alpha));
  return sqrtf(dx * dx + dz * dz);
}

// Joystick (-1..1) -> bend.  Radial deadzone, expo, magnitude clipped; thetaMax = commanded limit (rad).
inline Bend joystickToBend(float jx, float jy, float thetaMax, float dead = 0.08f, float expo = 0.3f) {
  Bend b = {0.0f, 0.0f};
  float m = sqrtf(jx * jx + jy * jy);
  if (m < dead) return b;
  m = (m - dead) / (1.0f - dead);
  if (m > 1.0f) m = 1.0f;
  m = (1.0f - expo) * m + expo * m * m * m;
  b.theta = thetaMax * m;
  b.phi = atan2f(jy, jx);
  return b;
}

// Tendon length changes (mm, negative = shorter) for bend (theta, phi) spread over nJoint joints.
inline void tendonDisplacements(float theta, float phi, int nJoint, float out[3]) {
  float alpha = theta / nJoint;
  for (int i = 0; i < 3; i++) {
    float a = R_T * cosf(PHI_T[i] - phi);
    out[i] = nJoint * (jointLength(alpha, a) - GAP);
  }
}

// Steps for a tendon change: positive steps wind the tendon in (dL < 0).
inline long stepsFor(float dL) {
  float s = -dL / (2.0f * (float)M_PI * R_SPOOL) * (float)STEPS_REV;
  return (long)(s >= 0 ? s + 0.5f : s - 0.5f);
}

// Rate-limit the bend as a 2-D vector (bx, by) = theta (cos phi, sin phi) so direction changes are smooth and
// the arm never swings through a large bend when the joystick crosses the centre.
inline void rateLimit(float &bx, float &by, float tx, float ty, float maxStep) {
  float dx = tx - bx, dy = ty - by;
  float d = sqrtf(dx * dx + dy * dy);
  if (d > maxStep) { dx *= maxStep / d; dy *= maxStep / d; }
  bx += dx; by += dy;
}

}  // namespace arm
