// continuum_arm.ino - tendon-driven continuum arm + 3-finger gripper.
// Arduino Uno + CNC Shield V3 + 3 x TMC2209 (step/dir, 1/16) + MG996R-class gripper servo.
// Libraries: AccelStepper (Mike McCauley), Servo, EEPROM.
//
// Pins (CNC Shield V3 on an Uno):
//   X/Y/Z STEP D2/D3/D4, DIR D5/D6/D7, driver ENABLE D8 (LOW = on)   -> tendons A (90 deg), B (210), C (330)
//   X-/Y-/Z- endstop D9/D10/D11  -> tension switches on the tendon tensioners (closed = tendon above threshold)
//   D12 (SpnEn)   -> gripper servo signal
//   A0 / A1       -> joystick X / Y        A2 -> joystick push (hold / freeze arm)
//   A3 (CoolEn)   -> E-stop sense: NC contact to GND (LOW = OK, HIGH = pressed or wire broken)
//   A4            -> gripper potentiometer   A5 -> CAL button (to GND)
// The E-stop ALSO breaks the 12 V supply to the drivers in hardware; firmware sensing is the second channel.
#include <AccelStepper.h>
#include <Servo.h>
#include <EEPROM.h>
#include "arm_math.h"

// ---------------- configuration: set to the number of segments fitted (4 short, 8 medium, 12 long)
#define N_SEGMENTS 8
const int N_JOINT = N_SEGMENTS + 1;                // + wrist joint
// commanded bend limit (rad): 95 % of the mechanical limit, and for the long arm the base-collision limit
const float THETA_LIMIT = min(0.95f * N_JOINT * arm::ALPHA_MAX, (N_SEGMENTS >= 12 ? 160.0f : 999.0f) * (float)M_PI / 180.0f);

const float V_MAX = 1600.0f;        // steps/s  (= 1600 / 3200 * 2 pi * 6 mm = 18.8 mm/s tendon speed)
const float A_MAX = 3000.0f;        // steps/s^2 acceleration limit
const float BEND_RATE = 0.9f;       // rad/s max change of the bend vector
const long STEP_LIMIT = 9000;       // software travel limit (~106 mm of tendon) - beyond any valid bend
const uint8_t PIN_EN = 8, PIN_SERVO = 12, PIN_JX = A0, PIN_JY = A1, PIN_JB = A2, PIN_ESTOP = A3, PIN_POT = A4, PIN_CAL = A5;
const uint8_t PIN_TENS[3] = {9, 10, 11};
const int GRIP_OPEN = 20, GRIP_CLOSED = 160;      // servo degrees (set during build, docs/calibration.md)
const bool DIR_INVERT[3] = {false, false, false}; // set so that positive steps WIND the tendon in

AccelStepper mot[3] = {AccelStepper(AccelStepper::DRIVER, 2, 5), AccelStepper(AccelStepper::DRIVER, 3, 6),
                       AccelStepper(AccelStepper::DRIVER, 4, 7)};
Servo grip;

enum State { NEED_CAL, CALIBRATING, RUN, HOLD, ESTOP, FAULT };
State state = NEED_CAL;
struct Cal { uint16_t magic; int jx0, jy0, potMin, potMax; } cal;
float bx = 0, by = 0;                // current (rate-limited) bend vector
float gripPos = GRIP_OPEN;
uint32_t tLoop = 0, tPrint = 0, slackSince[3] = {0, 0, 0};
char faultMsg[24] = "";

bool estopActive() { return digitalRead(PIN_ESTOP) == HIGH; }
bool tensionOK(int i) { return digitalRead(PIN_TENS[i]) == LOW; }    // switch closes to GND above threshold

void drivers(bool on) { digitalWrite(PIN_EN, on ? LOW : HIGH); }

void loadCal() {
  EEPROM.get(0, cal);
  if (cal.magic != 0xA12C) { cal.magic = 0xA12C; cal.jx0 = 512; cal.jy0 = 512; cal.potMin = 0; cal.potMax = 1023; }
}

float axisNorm(int raw, int centre) {
  float v = (raw - centre) / 512.0f;
  return v > 1 ? 1 : (v < -1 ? -1 : v);
}

void enterFault(const char *m) {
  strncpy(faultMsg, m, sizeof(faultMsg) - 1);
  for (int i = 0; i < 3; i++) mot[i].stop();
  drivers(false);
  state = FAULT;
}

// Calibration: the arm is held straight in the printed jig.  Each tendon is wound in slowly until its tension
// switch closes (tendon at the pretension), backed off 0.2 mm, and that point becomes zero.  The joystick centre is
// averaged and stored; the gripper pot range is taken from its current extremes if the user sweeps it.
void calibrate() {
  state = CALIBRATING;
  drivers(true);
  Serial.println(F("# CAL: arm straight in the jig; joystick centred"));
  long sx = 0, sy = 0;
  for (int k = 0; k < 64; k++) { sx += analogRead(PIN_JX); sy += analogRead(PIN_JY); delay(2); }
  cal.jx0 = sx / 64; cal.jy0 = sy / 64;
  for (int i = 0; i < 3; i++) {
    mot[i].setMaxSpeed(400); mot[i].setAcceleration(2000);
    mot[i].setCurrentPosition(0);
    mot[i].moveTo(3000);                                  // at most ~35 mm of take-up
    while (!tensionOK(i) && mot[i].distanceToGo() != 0) {
      if (estopActive()) { enterFault("estop in cal"); return; }
      mot[i].run();
    }
    if (!tensionOK(i)) { enterFault("no tension"); return; }
    mot[i].setCurrentPosition(0);
    mot[i].runToNewPosition(-arm::stepsFor(-0.2f));        // back off (release) 0.2 mm
    mot[i].setCurrentPosition(0);
  }
  EEPROM.put(0, cal);
  bx = by = 0;
  for (int i = 0; i < 3; i++) { mot[i].setMaxSpeed(V_MAX); mot[i].setAcceleration(A_MAX); }
  Serial.println(F("# CAL done"));
  state = RUN;
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_EN, OUTPUT); drivers(false);
  for (int i = 0; i < 3; i++) { pinMode(PIN_TENS[i], INPUT_PULLUP); mot[i].setPinsInverted(DIR_INVERT[i], false, false); }
  pinMode(PIN_JB, INPUT_PULLUP); pinMode(PIN_ESTOP, INPUT_PULLUP); pinMode(PIN_CAL, INPUT_PULLUP);
  grip.attach(PIN_SERVO); grip.write(GRIP_OPEN);
  loadCal();
  Serial.println(F("# continuum arm ready: hold CAL 2 s with the arm straight in the jig"));
}

void coordinatedMove(const long tgt[3]) {
  // scale each motor's speed / acceleration so all three arrive together (straight-line motion in tendon space)
  long d[3]; long dm = 1;
  for (int i = 0; i < 3; i++) { d[i] = labs(tgt[i] - mot[i].currentPosition()); if (d[i] > dm) dm = d[i]; }
  for (int i = 0; i < 3; i++) {
    float f = (float)d[i] / dm;
    mot[i].setMaxSpeed(max(50.0f, V_MAX * f));
    mot[i].setAcceleration(max(200.0f, A_MAX * f));
    mot[i].moveTo(tgt[i]);
  }
}

void loop() {
  for (int i = 0; i < 3; i++) mot[i].run();
  uint32_t now = millis();

  if (estopActive() && state != ESTOP) {                  // second channel: stop pulses, disable drivers
    for (int i = 0; i < 3; i++) { mot[i].setCurrentPosition(mot[i].currentPosition()); }
    drivers(false); state = ESTOP;
    Serial.println(F("# E-STOP"));
  }
  if (now - tLoop < 20) return;                            // 50 Hz control loop
  tLoop = now;

  static uint32_t calPress = 0;
  bool calDown = digitalRead(PIN_CAL) == LOW;
  if (calDown) { if (!calPress) calPress = now; } else calPress = 0;

  switch (state) {
    case ESTOP:
      // positions are lost once the drivers are unpowered (the springs straighten the arm): recalibrate
      if (!estopActive() && calPress && now - calPress > 2000) { calPress = 0; calibrate(); }
      break;
    case FAULT:
    case NEED_CAL:
      if (!estopActive() && calPress && now - calPress > 2000) { calPress = 0; calibrate(); }
      break;
    case RUN:
    case HOLD: {
      static bool jbPrev = false;
      bool jb = digitalRead(PIN_JB) == LOW;
      if (jb && !jbPrev) state = (state == RUN) ? HOLD : RUN;
      jbPrev = jb;
      if (state == RUN) {
        arm::Bend b = arm::joystickToBend(axisNorm(analogRead(PIN_JX), cal.jx0), axisNorm(analogRead(PIN_JY), cal.jy0), THETA_LIMIT);
        arm::rateLimit(bx, by, b.theta * cosf(b.phi), b.theta * sinf(b.phi), BEND_RATE * 0.02f);
        float th = sqrtf(bx * bx + by * by), ph = atan2f(by, bx);
        if (th > THETA_LIMIT) th = THETA_LIMIT;
        float dL[3]; long tgt[3];
        arm::tendonDisplacements(th, ph, N_JOINT, dL);
        for (int i = 0; i < 3; i++) {
          tgt[i] = arm::stepsFor(dL[i]);
          if (tgt[i] > STEP_LIMIT) tgt[i] = STEP_LIMIT;
          if (tgt[i] < -STEP_LIMIT) tgt[i] = -STEP_LIMIT;
        }
        coordinatedMove(tgt);
      }
      // slack detection: a tendon whose tension switch stays open for 300 ms has gone slack (broken / jumped)
      for (int i = 0; i < 3; i++) {
        if (tensionOK(i)) slackSince[i] = 0;
        else if (!slackSince[i]) slackSince[i] = now;
        else if (now - slackSince[i] > 300) enterFault("tendon slack");
      }
      // gripper: pot -> servo angle, slew-limited (90 deg/s)
      int pot = analogRead(PIN_POT);
      float g = GRIP_OPEN + (float)(pot - cal.potMin) / max(1, cal.potMax - cal.potMin) * (GRIP_CLOSED - GRIP_OPEN);
      g = constrain(g, min(GRIP_OPEN, GRIP_CLOSED), max(GRIP_OPEN, GRIP_CLOSED));
      gripPos += constrain(g - gripPos, -1.8f, 1.8f);
      grip.write((int)gripPos);
      break;
    }
    default: break;
  }
  if (now - tPrint > 200) {
    tPrint = now;
    Serial.print(state); Serial.print(',');
    for (int i = 0; i < 3; i++) { Serial.print(mot[i].currentPosition()); Serial.print(','); }
    Serial.print(sqrtf(bx * bx + by * by) * 57.2958f, 1); Serial.print(',');
    Serial.print(atan2f(by, bx) * 57.2958f, 1); Serial.print(',');
    Serial.print((int)gripPos); Serial.print(',');
    Serial.println(state == FAULT ? faultMsg : "");
  }
}
