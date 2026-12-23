/*
  Hawkins Lab Access Terminal - VENTUNO Q microcontroller side.

  This sketch only drives the readers and lights. It never decides who gets
  in: python/session.py does that. The R503 is only searched while Linux has
  armed it for one session, and every result carries that session's number,
  so an old result cannot be used in a new session.

  Wiring: see Wiring-Guide.md.
*/
#include <Arduino_RouterBridge.h>
#include <SPI.h>
#include "MFRC522_bundled.h"
#include <Adafruit_Fingerprint.h>

const int PIN_R = 3, PIN_G = 5, PIN_B = 6;      // beacon, all PWM
const int PIN_RC_RST = 9, PIN_RC_SS = 10;       // RC522; SPI is D11-D13
const bool COMMON_ANODE = false;   // tested on this beacon: pin marked VCC is really ground

const unsigned long BADGE_POLL_MS = 100;
const int BADGE_MISSES = 5;                     // missed polls before a badge counts as removed
const unsigned long FINGER_POLL_MS = 120;
const unsigned long HEALTH_MS = 1000;
const unsigned long ARM_LIMIT_MS = 30000;       // disarm by itself if Linux goes quiet
const unsigned long ENROLL_LIMIT_MS = 20000;    // per placement

MFRC522 rfid(PIN_RC_SS, PIN_RC_RST);
Adafruit_Fingerprint finger(&Serial1);

int bootId = 0;
bool rfidOk = false, fingerOk = false;

// ---------------- One thing at a time ----------------
// Bridge 0.4.4 can run "provide_safe" handlers on its own thread, at the same
// time as loop(). Two conversations with the R503 at once garble both: one gets
// a bad reply, the other waits out the 1 s timeout. So loop() holds this lock
// for a whole pass, and every handler takes it before touching anything.
K_MUTEX_DEFINE(hwLock);

struct HwGuard {
  HwGuard() { k_mutex_lock(&hwLock, K_FOREVER); }
  ~HwGuard() { k_mutex_unlock(&hwLock); }
};

// ---------------- Timing log (Serial Monitor) ----------------
const bool LOG_TIMING = true;       // set false once the speed problem is found
const unsigned long SLOW_MS = 150;  // report any reader call or loop pass slower than this

void logt(const String& msg) {
  if (!LOG_TIMING) return;
  Monitor.print("[");
  Monitor.print(millis());
  Monitor.print(" ms] ");
  Monitor.println(msg);
}

// Logs a call only when it was slow. Returns the time it took.
unsigned long slow(const char* what, unsigned long start) {
  unsigned long d = millis() - start;
  if (d >= SLOW_MS) logt(String("SLOW ") + what + " took " + d + " ms");
  return d;
}

// ---------------- Beacon and ring ----------------
String scene = "";
unsigned long sceneAt = 0;

void led(int r, int g, int b) {
  analogWrite(PIN_R, COMMON_ANODE ? 255 - r : r);
  analogWrite(PIN_G, COMMON_ANODE ? 255 - g : g);
  analogWrite(PIN_B, COMMON_ANODE ? 255 - b : b);
}

void ring(uint8_t mode, uint8_t colour, uint8_t speed = 0, uint8_t count = 0) {
  if (!fingerOk) return;
  unsigned long t = millis();
  uint8_t r = finger.LEDcontrol(mode, speed, colour, count);
  logt(String("ring light mode ") + mode + " colour " + colour + ": " + (millis() - t) +
       " ms, code " + r);
}

void applyRing() {
  if (scene == "finger")        ring(FINGERPRINT_LED_BREATHING, FINGERPRINT_LED_BLUE, 100);
  else if (scene == "granted")  ring(FINGERPRINT_LED_ON, FINGERPRINT_LED_BLUE);
  else if (scene == "enroll")   ring(FINGERPRINT_LED_ON, FINGERPRINT_LED_PURPLE);
  else if (scene == "denied" || scene == "alert")
                                ring(FINGERPRINT_LED_FLASHING, FINGERPRINT_LED_RED, 25, 0);
  else if (scene == "error")    ring(FINGERPRINT_LED_OFF, FINGERPRINT_LED_BLUE);
  else                          ring(FINGERPRINT_LED_ON, FINGERPRINT_LED_BLUE);   // waiting for a badge
}

void setScene(String name) {
  logt("<- scene " + name);
  scene = name;
  sceneAt = millis();
  applyRing();
}

void serviceBeacon() {
  static unsigned long last = 0;
  static int oldR = -1, oldG = -1, oldB = -1;
  unsigned long now = millis();
  if (now - last < 20) return;
  last = now;
  unsigned long t = now - sceneAt;
  int r = 0, g = 0, b = 0;
  if (scene == "finger") {
    int p = (t / 4) % 400;
    b = 20 + (p < 200 ? p : 400 - p) / 2;
  } else if (scene == "granted") {
    g = 255;
  } else if (scene == "denied") {
    r = (t / 200) % 2 ? 0 : 200;
  } else if (scene == "alert") {                // rotating-beacon sweep
    int p = t % 700;
    r = p < 350 ? 255 - p * 235 / 350 : 20 + (p - 350) * 235 / 350;
  } else if (scene == "enroll") {
    r = 70; b = 90;
  } else if (scene == "error") {
    r = (t / 1000) % 2 ? 0 : 60;
  } else {                                      // waiting for a badge: steady blue
    b = 120;
  }
  if (r != oldR || g != oldG || b != oldB) {
    led(r, g, b);
    oldR = r; oldG = g; oldB = b;
  }
}

// ---------------- Badge ----------------
String badge = "";
int misses = 0;

// Wakes the badge on every poll, so a badge resting on the pad stays "present"
// instead of looking like a new tap. Returns "" when no badge answers.
String readBadge() {
  byte atqa[2];
  byte size = sizeof(atqa);
  rfid.PCD_WriteRegister(MFRC522::TxModeReg, 0x00);
  rfid.PCD_WriteRegister(MFRC522::RxModeReg, 0x00);
  rfid.PCD_WriteRegister(MFRC522::ModWidthReg, 0x26);
  MFRC522::StatusCode s = rfid.PICC_WakeupA(atqa, &size);
  if (s != MFRC522::STATUS_OK && s != MFRC522::STATUS_COLLISION) return "";
  if (rfid.PICC_Select(&rfid.uid) != MFRC522::STATUS_OK) return "";
  String id = "";
  for (byte i = 0; i < rfid.uid.size; i++) {
    if (rfid.uid.uidByte[i] < 16) id += "0";
    id += String(rfid.uid.uidByte[i], HEX);
  }
  id.toUpperCase();
  rfid.PICC_HaltA();
  return id;
}

void serviceBadge() {
  static unsigned long last = 0;
  if (!rfidOk || millis() - last < BADGE_POLL_MS) return;
  last = millis();
  unsigned long t = millis();
  String id = readBadge();
  unsigned long d = slow("badge poll", t);
  if (id.length()) {
    misses = 0;
    if (id != badge) {
      badge = id;
      logt("badge " + badge + " read in " + d + " ms");
      Bridge.notify("badge", badge);
    }
  } else if (badge.length() && ++misses >= BADGE_MISSES) {
    badge = "";
    logt("badge gone");
    Bridge.notify("badge_gone", true);
  }
}

// ---------------- Fingerprint: verify ----------------
int armed = 0;                  // session number, 0 = not armed
bool mustLift = false;
unsigned long armedAt = 0;

unsigned long fingerAt = 0;     // when the current finger landed

void disarm() {
  if (armed) logt("<- disarm");
  armed = 0;
}

void arm(int session) {
  logt(String("<- arm ") + session);
  armed = session;
  mustLift = true;              // a finger already resting on the sensor does not count
  armedAt = millis();
}

void reportFinger(const char* result, int slot, int confidence) {
  mustLift = true;
  logt(String("finger ") + result + " slot " + slot + " confidence " + confidence +
       ", " + (millis() - fingerAt) + " ms after it landed");
  Bridge.notify("finger", armed, String(result), slot, confidence);
  if (strcmp(result, "poor") != 0) armed = 0;   // one finished scan per arming
}

void serviceVerify() {
  static unsigned long last = 0;
  if (!armed || !fingerOk) return;
  if (millis() - armedAt > ARM_LIMIT_MS) { logt("arm timed out"); disarm(); return; }
  if (millis() - last < FINGER_POLL_MS) return;
  last = millis();

  unsigned long t = millis();
  uint8_t img = finger.getImage();
  slow("finger getImage (waiting)", t);
  if (mustLift) {
    if (img == FINGERPRINT_NOFINGER) { mustLift = false; logt("finger lifted, ready to scan"); }
    return;
  }
  if (img != FINGERPRINT_OK) return;
  fingerAt = t;
  logt(String("finger landed, getImage ") + (millis() - t) + " ms");

  // The first image is often taken while the finger is still landing, so try
  // up to three times in the same placement before reporting it.
  bool searched = false;
  for (int attempt = 0; attempt < 3; attempt++) {
    if (attempt) {
      delay(250);
      t = millis();
      uint8_t again = finger.getImage();
      logt(String("  attempt ") + (attempt + 1) + ": getImage " + (millis() - t) + " ms, code " + again);
      if (again != FINGERPRINT_OK) continue;
    }
    t = millis();
    uint8_t tz = finger.image2Tz();
    logt(String("  attempt ") + (attempt + 1) + ": image2Tz " + (millis() - t) + " ms, code " + tz);
    if (tz != FINGERPRINT_OK) continue;
    t = millis();
    uint8_t r = finger.fingerSearch();          // fingerFastSearch fails on the R503
    logt(String("  attempt ") + (attempt + 1) + ": search " + (millis() - t) + " ms, code " + r);
    if (r == FINGERPRINT_OK) {
      reportFinger("match", finger.fingerID, finger.confidence);
      return;
    }
    if (r == FINGERPRINT_NOTFOUND) searched = true;
    else if (r == FINGERPRINT_PACKETRECIEVEERR) { fingerOk = false; return; }
  }
  reportFinger(searched ? "nomatch" : "poor", 0, 0);
}

// ---------------- Fingerprint: enroll ----------------
int enrollToken = 0, enrollSlot = 0, enrollStep = 0;
unsigned long enrollAt = 0;

void tellEnroll(const char* what, bool done) {
  logt(String("enroll ") + what + " (slot " + enrollSlot + ")");
  Bridge.notify("enroll", enrollToken, String(what), enrollSlot);
  if (done) enrollStep = 0;
}

void enrollStart(int token, int slot) {
  disarm();
  enrollToken = token;
  enrollSlot = slot;
  enrollStep = 1;
  enrollAt = millis();
}

void enrollCancel() { enrollStep = 0; }

void serviceEnroll() {
  static unsigned long last = 0;
  if (!enrollStep || millis() - last < FINGER_POLL_MS) return;
  last = millis();
  if (!fingerOk) { tellEnroll("error", true); return; }
  if (millis() - enrollAt > ENROLL_LIMIT_MS) { tellEnroll("timeout", true); return; }

  unsigned long t = millis();
  uint8_t img = finger.getImage();
  slow("enroll getImage", t);
  switch (enrollStep) {
    case 1:                                     // clear the sensor first
      if (img == FINGERPRINT_NOFINGER) { enrollStep = 2; enrollAt = millis(); tellEnroll("place", false); }
      break;
    case 2: {                                   // first image
      if (img != FINGERPRINT_OK || finger.image2Tz(1) != FINGERPRINT_OK) break;
      uint8_t r = finger.fingerSearch(1);
      if (r == FINGERPRINT_OK) { tellEnroll("duplicate", true); break; }
      if (r != FINGERPRINT_NOTFOUND) { tellEnroll("error", true); break; }
      enrollStep = 3; enrollAt = millis(); tellEnroll("lift", false);
      break;
    }
    case 3:
      if (img == FINGERPRINT_NOFINGER) { enrollStep = 4; enrollAt = millis(); tellEnroll("again", false); }
      break;
    case 4:                                     // second image
      if (img != FINGERPRINT_OK || finger.image2Tz(2) != FINGERPRINT_OK) break;
      if (finger.createModel() != FINGERPRINT_OK) tellEnroll("nomatch", true);
      else if (finger.storeModel(enrollSlot) != FINGERPRINT_OK) tellEnroll("error", true);
      else tellEnroll("saved", true);
      break;
  }
}

bool eraseSlot(int slot) { return finger.deleteModel(slot) == FINGERPRINT_OK; }
bool eraseAll() { return finger.emptyDatabase() == FINGERPRINT_OK; }

// ---------------- Health ----------------
void startFinger() {
  unsigned long t = millis();
  fingerOk = finger.verifyPassword();
  slow("R503 start", t);
  if (fingerOk) {
    finger.getParameters();
    applyRing();
  }
}

void startRfid() {
  // Hard reset through the RST pin. After a supply dip the RC522 can answer on
  // SPI with its antenna "on" yet detect no badge; a soft reset does not clear that.
  pinMode(PIN_RC_RST, OUTPUT);
  digitalWrite(PIN_RC_RST, LOW);
  delay(10);
  digitalWrite(PIN_RC_RST, HIGH);
  delay(50);                                    // oscillator start-up
  rfid.PCD_Init();                              // also turns the antenna on
  rfid.PCD_SetAntennaGain(MFRC522::RxGain_max); // same as hardware-test, so the pad test carries over
  byte v = rfid.PCD_ReadRegister(MFRC522::VersionReg);
  rfidOk = v != 0x00 && v != 0xFF;
}

void serviceHealth() {
  static unsigned long last = 0;
  static int tick = 0;
  if (millis() - last < HEALTH_MS) return;
  last = millis();
  tick++;

  byte v = rfid.PCD_ReadRegister(MFRC522::VersionReg);
  bool answering = v != 0x00 && v != 0xFF;
  // A power-cycled RC522 answers but has its antenna off, so check that too.
  bool antennaOn = (rfid.PCD_ReadRegister(MFRC522::TxControlReg) & 0x03) == 0x03;
  if (!answering) {
    if (rfidOk) logt(String("RC522 stopped answering (version 0x") + String(v, HEX) + ")");
    rfidOk = false;
  } else if (!rfidOk || !antennaOn) {
    logt(String("RC522 restart: ") + (rfidOk ? "antenna was off" : "was not ok"));
    startRfid();
  }
  if (!rfidOk) badge = "";

  bool wasFingerOk = fingerOk;
  unsigned long t = millis();
  if (!fingerOk) { if (tick % 2 == 0) startFinger(); }
  else if (tick % 3 == 0 && !enrollStep) {
    // One missed reply is not a dead reader: ask once more before reporting an error.
    fingerOk = finger.verifyPassword();
    if (!fingerOk) {
      logt("R503 missed one reply, asking again");
      fingerOk = finger.verifyPassword();
    }
  }
  slow("R503 health check", t);
  if (fingerOk != wasFingerOk) logt(String("R503 ") + (fingerOk ? "ok" : "NOT ANSWERING"));

  Bridge.notify("health", bootId, rfidOk, fingerOk, (int)finger.capacity, badge);
}

void setup() {
  led(0, 0, 0);
  Bridge.begin();
  Monitor.begin();
  SPI.begin();
  startRfid();
  finger.begin(57600);
  delay(200);
  startFinger();
  bootId = (int)((micros() & 0x3FFFFFFF) | 1);

  // Each handler waits for hwLock, so it never runs in the middle of a
  // conversation with a reader (see HwGuard).
  Bridge.provide_safe("scene", [](String name) { HwGuard g; setScene(name); });
  Bridge.provide_safe("arm", [](int session) { HwGuard g; arm(session); });
  Bridge.provide_safe("disarm", []() { HwGuard g; disarm(); });
  Bridge.provide_safe("enroll_start", [](int token, int slot) { HwGuard g; enrollStart(token, slot); });
  Bridge.provide_safe("enroll_cancel", []() { HwGuard g; enrollCancel(); });
  Bridge.provide_safe("erase_slot", [](int slot) { HwGuard g; return eraseSlot(slot); });
  Bridge.provide_safe("erase_all", []() { HwGuard g; return eraseAll(); });

  Monitor.print("RC522 ");
  Monitor.print(rfidOk ? "ok" : "NOT FOUND");
  Monitor.print(", R503 ");
  Monitor.println(fingerOk ? "ok" : "NOT FOUND");
}

// Runs one service and remembers the slowest one, for the 10-second summary.
unsigned long passMax = 0, passCount = 0, worstMs = 0;
const char* worstName = "";

void timed(void (*fn)(), const char* name) {
  unsigned long t = millis();
  fn();
  unsigned long d = millis() - t;
  if (d > worstMs) { worstMs = d; worstName = name; }
}

void loop() {
  HwGuard g;                    // handlers wait until this pass is over
  unsigned long t = millis();
  timed(serviceBeacon, "beacon");
  timed(serviceBadge, "badge");
  timed(serviceVerify, "finger");
  timed(serviceEnroll, "enroll");
  timed(serviceHealth, "health");
  unsigned long d = millis() - t;
  passCount++;
  if (d > passMax) passMax = d;
  if (d >= SLOW_MS) logt(String("SLOW loop pass ") + d + " ms");

  // Every 10 s: how often the loop ran and its slowest part. Bridge commands
  // (scene, arm) wait for the end of a pass, so a slow pass delays them too.
  static unsigned long summaryAt = 0;
  if (millis() - summaryAt >= 10000) {
    summaryAt = millis();
    logt(String("loop: ") + passCount + " passes in 10 s, slowest " + passMax +
         " ms, slowest part " + worstName + " " + worstMs + " ms");
    passCount = passMax = worstMs = 0;
    worstName = "";
  }
}
