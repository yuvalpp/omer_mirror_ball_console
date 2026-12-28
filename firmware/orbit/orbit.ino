/*
  Orbit 3.1  -  retractable mirror ball
  Board: "ESP32 Dev Module" (Arduino-ESP32 core 3.x or 4.x). No extra libraries.

  Motor A turns the rotor, motor B turns the drum.
  Both at one speed: the ball spins in place. Drum alone: the ball goes up or down.

  First run: follow the commissioning steps in the design file. With the ball OFF
  and the drum near the middle of its travel, check directions with 'ta' and 'tb'
  in the Serial Monitor (115200 baud, line ending: newline), then set INV_* below.
  Then 'home', and 'one': the rotor must turn exactly one full turn. If it doesn't,
  GEAR_RATIO is wrong for your motors.
*/
#include <Arduino.h>
#include <WiFi.h>
#include <WebServer.h>
#include <Preferences.h>

struct Axis;

// ---------- things you may need to change ----------
const char* AP_NAME = "Orbit";
#if __has_include("secrets.h")
#include "secrets.h"                         // your own password. Git ignores this file
#else
const char* AP_PASS = "orbit-ball-31";      // public default. Copy secrets.example.h to secrets.h and change it
#endif

const float GEAR_RATIO   = 210.0;           // motor gearbox. 71 rpm at 6 V is usually 210. Check with 'one'
const int   ENC_PPR      = 7;               // pulses per motor turn on one encoder channel
bool INV_MOTOR_A = false, INV_MOTOR_B = false;   // set by 'ta' / 'tb'
bool INV_ENC_A   = false, INV_ENC_B   = false;

// ---------- pins ----------
const int PIN_A1 = 25, PIN_A2 = 26, PIN_B1 = 27, PIN_B2 = 13, PIN_SLEEP = 33;
const int PIN_EA1 = 18, PIN_EA2 = 19, PIN_EB1 = 21, PIN_EB2 = 22;
const int PIN_BUTTON = 0;                   // the BOOT button on the board

// ---------- mechanics (from the model) ----------
const float GEAR_TEETH = 114.0, PINION_TEETH = 20.0;
const float DRUM_R_MM  = 40.0;
const float MAX_LIFT_DEG = 286.0;           // the printed stop is at 290
const float MM_PER_DEG = DRUM_R_MM * PI / 180.0;
const float CNT_PER_DEG = ENC_PPR * 4.0 * GEAR_RATIO * (GEAR_TEETH / PINION_TEETH) / 360.0;

// ---------- motion ----------
const float LIFT_SPEED = 26.0;              // drum deg/s, about 18 mm/s
const float LIFT_SLOW  = 8.0;               // near the top and while homing
const float SLOW_ZONE  = 50.0;              // deg, about 35 mm: the basket enters the rotor here
const float LIFT_ACCEL = 40.0;              // deg/s^2
const float SPIN_ACCEL = 6.0;               // deg/s^2
const float SPIN_MAX_RPM = 4.0;
const uint32_t SETTLE_MS = 4000;            // let the ball stop swinging before it goes up

const int PWM_HZ = 20000, PWM_BITS = 10, PWM_FULL = 1023;
const int PWM_LIMIT = 1023;                 // normal
const int PWM_HOME  = 520;                  // weaker while homing: it runs into the stop on purpose
const float KP = 95.0, KI = 160.0;          // PWM per degree, per degree-second
const float ERR_STOP = 9.0;                 // deg behind the plan: something is stuck

enum State { S_BOOT, S_HOMING, S_DOCKED, S_DOWN_MOVE, S_PARTY, S_SETTLE, S_UP_MOVE, S_STOPPED, S_FAULT, S_TEST };
const char* STATE_NAME[] = {"boot","homing","docked","going down","party","settling","going up","stopped","fault","test"};
volatile State state = S_BOOT;
String faultText = "";

// ---------- encoders ----------
volatile int32_t cntA = 0, cntB = 0;
volatile uint8_t lastA = 0, lastB = 0;
DRAM_ATTR const int8_t QEM[16] = {0,-1,1,0, 1,0,0,-1, -1,0,0,1, 0,1,-1,0};
void IRAM_ATTR isrA() { uint8_t n = (digitalRead(PIN_EA1) << 1) | digitalRead(PIN_EA2); cntA += QEM[(lastA << 2) | n]; lastA = n; }
void IRAM_ATTR isrB() { uint8_t n = (digitalRead(PIN_EB1) << 1) | digitalRead(PIN_EB2); cntB += QEM[(lastB << 2) | n]; lastB = n; }

// ---------- one axis ----------
struct Axis {
  float target = 0;      // deg, where it should be now
  float zero = 0;        // deg, offset
  float integ = 0;
  int   pwm = 0;
  int   limit = PWM_LIMIT;
};
Axis A, B;                                   // A = rotor, B = drum. Both in degrees of the big gear.

float rawA() { int32_t c; noInterrupts(); c = cntA; interrupts(); return (INV_ENC_A ? -c : c) / CNT_PER_DEG; }
float rawB() { int32_t c; noInterrupts(); c = cntB; interrupts(); return (INV_ENC_B ? -c : c) / CNT_PER_DEG; }
float posA() { return rawA() - A.zero; }
float posB() { return rawB() - B.zero; }
float liftDeg() { return posB() - posA(); }  // 0 = docked, plus = down

float spinSpeed = 0;     // deg/s now
float spinGoal = 0;      // deg/s wanted
float liftPlan = 0;      // deg, where the lift should be now
float liftVel = 0;       // deg/s now
float liftGoal = 0;      // deg
float spinRpm = 2.0;     // the user's choice
float oneLeft = 0;       // deg left of the test turn ('one')
uint32_t stateSince = 0;
Preferences prefs;
WebServer server(80);

void drive(int p1, int p2, int pwm, bool inv) {
  if (inv) pwm = -pwm;
  // slow decay: the idle input is held high, so the motor brakes between pulses
  if (pwm >= 0) { ledcWrite(p1, PWM_FULL); ledcWrite(p2, PWM_FULL - pwm); }
  else          { ledcWrite(p1, PWM_FULL + pwm); ledcWrite(p2, PWM_FULL); }
}
void motorsOn(bool on) { digitalWrite(PIN_SLEEP, on ? HIGH : LOW); }
void brakeAll() { A.pwm = B.pwm = 0; drive(PIN_A1, PIN_A2, 0, false); drive(PIN_B1, PIN_B2, 0, false); }

void go(State s) { state = s; stateSince = millis(); Serial.printf("state: %s\n", STATE_NAME[s]); }

void holdHere() {                            // make "now" the plan, so nothing jumps
  A.target = posA(); B.target = posB(); A.integ = B.integ = 0;
  liftPlan = liftDeg(); liftGoal = liftPlan; liftVel = 0;
}
void fault(const String& why) {
  brakeAll(); spinSpeed = spinGoal = oneLeft = 0; faultText = why; go(S_FAULT); Serial.println("FAULT: " + why);
}

float approach(float v, float goal, float step) { return v < goal ? min(goal, v + step) : max(goal, v - step); }

void planLift(float dt) {                    // trapezoid towards liftGoal
  float d = liftGoal - liftPlan, top = LIFT_SPEED;
  if (state == S_HOMING) top = LIFT_SLOW;
  else if (liftPlan < SLOW_ZONE) top = d < 0 ? LIFT_SLOW : LIFT_SPEED;
  float vstop = sqrtf(2 * LIFT_ACCEL * 0.8f * fabsf(d));
  // going up: also be slow by the time the slow zone starts
  if (d < 0 && liftPlan > SLOW_ZONE) top = min(top, sqrtf(LIFT_SLOW * LIFT_SLOW + 2 * LIFT_ACCEL * 0.8f * (liftPlan - SLOW_ZONE)));
  float want = (d > 0 ? 1 : -1) * min(top, vstop);
  if (fabsf(d) < 0.05f) { want = 0; liftPlan = liftGoal; liftVel = 0; return; }
  liftVel = approach(liftVel, want, LIFT_ACCEL * dt);
  liftPlan += liftVel * dt;
}
bool liftDone() { return fabsf(liftGoal - liftPlan) < 0.06f && fabsf(liftDeg() - liftGoal) < 1.5f; }

void control(Axis& x, float pos, float ff, float dt) {
  float e = x.target - pos;
  float u = KP * e + x.integ + ff;
  float lim = x.limit;
  if (fabsf(u) < lim || u * e < 0) x.integ = constrain(x.integ + KI * e * dt, -lim, lim);
  x.pwm = (int)constrain(u, -lim, lim);
}

// Homing: raise gently until the printed stop is reached.
float homeBest = 0; uint32_t homeBestAt = 0;
void startHoming() {
  A.zero += posA(); B.zero += posB();        // call the present place zero for now
  holdHere(); spinSpeed = spinGoal = 0;
  A.limit = PWM_LIMIT; B.limit = PWM_HOME; liftGoal = -400; homeBest = 0; homeBestAt = millis();
  motorsOn(true); go(S_HOMING);
}
void homingStep() {
  float l = liftDeg();
  if (l < homeBest - 0.4f) { homeBest = l; homeBestAt = millis(); }
  if (l > 2.5) { fault("lift encoder or motor runs the wrong way"); return; }
  if (fabsf(posA() - A.target) > ERR_STOP) { fault("rotor turned while homing"); return; }
  if (l < -330) { fault("no top stop found: a line may be loose"); return; }
  if (millis() - homeBestAt > 700) {         // no progress: this is the stop
    B.zero += l;                             // now liftDeg() is 0 here
    holdHere(); B.limit = PWM_LIMIT;
    liftGoal = 1.5;                          // back off a little, so nothing stays squeezed
    prefs.putBool("ok", true); go(S_DOCKED);
  }
}

void cmdDown()  { if (state == S_DOCKED || state == S_STOPPED) { oneLeft = 0; holdHere(); motorsOn(true); liftGoal = MAX_LIFT_DEG; spinGoal = 0; go(S_DOWN_MOVE); } }
void cmdUp()    { if (state == S_PARTY || state == S_DOWN_MOVE || state == S_STOPPED) { spinGoal = 0; if (state == S_STOPPED) { holdHere(); motorsOn(true); } liftGoal = liftPlan + liftVel * fabsf(liftVel) / (1.6f * LIFT_ACCEL); go(S_SETTLE); } }
void cmdStop()  { if (state != S_FAULT && state != S_BOOT && state != S_TEST) { brakeAll(); spinSpeed = spinGoal = oneLeft = 0; holdHere(); go(S_STOPPED); } }
void cmdOne()   { if (state != S_DOCKED) { Serial.println("home first"); return; } if (oneLeft <= 0) { oneLeft = 360; Serial.println("one full turn: watch your mark"); } }
void cmdReset() { if (state == S_FAULT || state == S_STOPPED || state == S_BOOT) { faultText = ""; startHoming(); } }
void cmdSpin(float rpm) { spinRpm = constrain(rpm, -SPIN_MAX_RPM, SPIN_MAX_RPM); prefs.putFloat("rpm", spinRpm); if (state == S_PARTY) spinGoal = spinRpm * 6.0f; }

void motionStep(float dt) {                  // 200 times a second
  switch (state) {
    case S_BOOT: case S_FAULT: case S_TEST: return;
    case S_STOPPED: brakeAll(); return;
    case S_HOMING: planLift(dt); break;
    case S_DOCKED:
      planLift(dt);
      if (oneLeft > 0) spinGoal = constrain(sqrtf(1.6f * SPIN_ACCEL * oneLeft), 1.0f, 24.0f);
      break;
    case S_DOWN_MOVE:
      planLift(dt);
      if (liftDone()) { spinGoal = spinRpm * 6.0f; go(S_PARTY); }
      break;
    case S_PARTY: planLift(dt); break;
    case S_SETTLE:
      planLift(dt);
      if (spinSpeed != 0) stateSince = millis();
      if (millis() - stateSince > SETTLE_MS) { liftGoal = 1.5; go(S_UP_MOVE); }
      break;
    case S_UP_MOVE:
      planLift(dt);
      if (liftDone()) go(S_DOCKED);
      break;
  }
  spinSpeed = approach(spinSpeed, spinGoal, SPIN_ACCEL * dt);
  float turn = spinSpeed * dt;
  if (state == S_DOCKED && oneLeft > 0) {
    if (turn >= oneLeft) { turn = oneLeft; spinSpeed = spinGoal = 0; Serial.printf("turned. Real turn below 1: set GEAR_RATIO = %.0f / real turns\n", GEAR_RATIO); }
    oneLeft -= turn;
  }
  A.target += turn;
  B.target = A.target + liftPlan;
  float ffPerDeg = 16.0;                     // rough PWM per deg/s of the big gear, at 5 V
  control(A, posA(), spinSpeed * ffPerDeg, dt);
  control(B, posB(), (spinSpeed + liftVel) * ffPerDeg, dt);
  drive(PIN_A1, PIN_A2, A.pwm, INV_MOTOR_A);
  drive(PIN_B1, PIN_B2, B.pwm, INV_MOTOR_B);

  if (state == S_HOMING) { 
    // the plan must not run away from the drum while it pushes on the stop
    if (liftPlan < liftDeg() - 6) { liftPlan = liftDeg() - 6; }
    homingStep(); return;
  }
  if (fabsf(A.target - posA()) > ERR_STOP) fault("rotor is stuck");
  else if (fabsf(B.target - posB()) > ERR_STOP) fault(liftVel < 0 ? "stuck on the way up" : "drum is stuck");
}

// ---------- motor test from the Serial Monitor ----------
void test(bool a) {
  if (state != S_BOOT && state != S_STOPPED && state != S_FAULT) { Serial.println("stop first"); return; }
  go(S_TEST); motorsOn(true); brakeAll();
  float p0 = a ? rawA() : rawB(); int32_t c0 = a ? cntA : cntB;
  if (a) drive(PIN_A1, PIN_A2, 450, INV_MOTOR_A); else drive(PIN_B1, PIN_B2, 450, INV_MOTOR_B);
  delay(700); brakeAll(); delay(200);
  float p1 = a ? rawA() : rawB(); int32_t c1 = a ? cntA : cntB;
  Serial.printf("motor %c: counts %ld, big gear moved %.1f deg by the encoder\n", a ? 'A' : 'B', (long)(c1 - c0), p1 - p0);
  Serial.println("Seen from BELOW, the big gear should turn clockwise. If not: flip INV_MOTOR.");
  Serial.println("Then the number of degrees should be plus. If not: flip INV_ENC.");
  motorsOn(false); go(S_BOOT);
}

// ---------- web page ----------
const char PAGE[] PROGMEM = R"HTML(<!doctype html><html lang=he dir=rtl><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Orbit</title>
<style>body{font:18px system-ui;margin:0;background:#12161d;color:#eef2f5}main{max-width:420px;margin:auto;padding:24px}h1{font-size:26px;margin:0 0 4px}#s{color:#8fd3d8;min-height:28px;margin-bottom:18px}button{font:inherit;width:100%;padding:16px;margin:6px 0;border:0;border-radius:12px;background:#2a7a82;color:#fff}button.x{background:#c23b1e}button.g{background:#2b323d}input{width:100%;margin:14px 0 4px}</style>
<main><h1>Orbit</h1><div id=s>מתחבר…</div><button onclick="c('down')">הורד וסובב</button><button onclick="c('up')">החזר למעלה</button><button class=x onclick="c('stop')">עצור</button>
<label>מהירות סיבוב: <span id=v></span> סל״ד<input id=r type=range min=-4 max=4 step=0.5 onchange="c('spin?rpm='+this.value)" oninput="v.textContent=this.value"></label>
<button class=g onclick="c('reset')">אתחול ומציאת נקודת העליונה</button></main>
<script>const N={boot:'מחכה לאתחול',homing:'מחפש את הנקודה העליונה',docked:'למעלה','going down':'יורד',party:'מסתובב',settling:'מחכה שהכדור יירגע','going up':'עולה',stopped:'נעצר',fault:'תקלה',test:'בדיקת מנוע'};let first=1;
async function c(p){try{await fetch('/'+p,{method:'POST'})}catch(e){}u()}
async function u(){try{const j=await(await fetch('/status')).json();s.textContent=(N[j.state]||j.state)+' · '+Math.round(j.mm)+' מ״מ'+(j.fault?' · '+j.fault:'');if(first){r.value=j.rpm;v.textContent=j.rpm;first=0}}catch(e){s.textContent='אין חיבור'}}
setInterval(u,700);u()</script></html>)HTML";

void setupWeb() {
  WiFi.mode(WIFI_AP); WiFi.softAP(AP_NAME, AP_PASS);
  server.on("/", HTTP_GET, []() { server.send_P(200, "text/html; charset=utf-8", PAGE); });
  server.on("/down",  HTTP_POST, []() { cmdDown();  server.send(200, "text/plain", "ok"); });
  server.on("/up",    HTTP_POST, []() { cmdUp();    server.send(200, "text/plain", "ok"); });
  server.on("/stop",  HTTP_POST, []() { cmdStop();  server.send(200, "text/plain", "ok"); });
  server.on("/reset", HTTP_POST, []() { cmdReset(); server.send(200, "text/plain", "ok"); });
  server.on("/spin",  HTTP_POST, []() { cmdSpin(server.arg("rpm").toFloat()); server.send(200, "text/plain", "ok"); });
  server.on("/status", HTTP_GET, []() {
    char b[200]; snprintf(b, sizeof b, "{\"state\":\"%s\",\"mm\":%.1f,\"rpm\":%.1f,\"fault\":\"%s\"}", STATE_NAME[state], max(0.0f, liftDeg()) * MM_PER_DEG, spinRpm, faultText.c_str());
    server.send(200, "application/json", b);
  });
  server.begin(); Serial.printf("WiFi \"%s\", page: http://%s\n", AP_NAME, WiFi.softAPIP().toString().c_str());
}

// ---------- main ----------
uint32_t lastUs = 0;
void setup() {
  pinMode(PIN_SLEEP, OUTPUT); digitalWrite(PIN_SLEEP, LOW);      // motors off until all is ready
  Serial.begin(115200); delay(200);
  for (int p : {PIN_A1, PIN_A2, PIN_B1, PIN_B2}) ledcAttach(p, PWM_HZ, PWM_BITS);
  brakeAll();
  for (int p : {PIN_EA1, PIN_EA2, PIN_EB1, PIN_EB2}) pinMode(p, INPUT_PULLUP);
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  lastA = (digitalRead(PIN_EA1) << 1) | digitalRead(PIN_EA2); lastB = (digitalRead(PIN_EB1) << 1) | digitalRead(PIN_EB2);
  attachInterrupt(PIN_EA1, isrA, CHANGE); attachInterrupt(PIN_EA2, isrA, CHANGE);
  attachInterrupt(PIN_EB1, isrB, CHANGE); attachInterrupt(PIN_EB2, isrB, CHANGE);
  prefs.begin("orbit"); spinRpm = prefs.getFloat("rpm", 2.0);
  setupWeb();
  Serial.println("commands: ta, tb = motor test. home, one = one full turn, down, up, stop, s = status");
  // Homes by itself only after the first good homing that you started by hand.
  if (prefs.getBool("ok", false)) startHoming(); else Serial.println("first run: type 'ta' and 'tb', then 'home'");
  lastUs = micros();
}

void serialCommands() {
  static String line;
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch != '\n' && ch != '\r') { line += ch; continue; }
    line.trim();
    if (line == "ta") test(true); else if (line == "tb") test(false);
    else if (line == "home") cmdReset(); else if (line == "one") cmdOne(); else if (line == "down") cmdDown(); else if (line == "up") cmdUp(); else if (line == "stop") cmdStop();
    else if (line == "s") Serial.printf("%s  lift %.1f deg = %.0f mm  A %.1f  B %.1f  pwm %d %d  %s\n", STATE_NAME[state], liftDeg(), liftDeg() * MM_PER_DEG, posA(), posB(), A.pwm, B.pwm, faultText.c_str());
    line = "";
  }
}

void loop() {
  uint32_t now = micros();
  if (now - lastUs >= 5000) { float dt = min(0.02f, (now - lastUs) * 1e-6f); lastUs = now; motionStep(dt); }
  server.handleClient(); serialCommands();
  static bool was = true; static uint32_t at = 0; bool b = digitalRead(PIN_BUTTON);
  if (b != was && millis() - at > 50) { was = b; at = millis(); if (!b) { if (state == S_DOCKED) cmdDown(); else if (state == S_PARTY) cmdUp(); else if (state == S_FAULT || state == S_STOPPED || state == S_BOOT) cmdReset(); else cmdStop(); } }
}
