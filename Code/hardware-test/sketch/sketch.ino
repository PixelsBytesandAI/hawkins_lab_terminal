// Hawkins Lab Terminal - hardware test for the VENTUNO Q.
// Output and commands are in App Lab's Serial Monitor tab.
//   t = test readers   r g b w = beacon colour   o = beacon off
//   f = fade the beacon (checks PWM)
//   Whole words work too: red, green, blue, white, off, fade, test
// Badges print their ID when tapped. Fingers print when touched.
#include <Arduino_RouterBridge.h>
#include <SPI.h>
#include "MFRC522_bundled.h"
#include <Adafruit_Fingerprint.h>

const int PIN_R = 3, PIN_G = 5, PIN_B = 6, PIN_RC_RST = 9, PIN_RC_SS = 10;
const bool COMMON_ANODE = false;   // tested on this beacon: pin marked VCC is really ground

MFRC522 rfid(PIN_RC_SS, PIN_RC_RST);
Adafruit_Fingerprint finger(&Serial1);
bool fingerOk = false, fingerDown = false;

void led(int r, int g, int b) {
  analogWrite(PIN_R, COMMON_ANODE ? 255 - r : r);
  analogWrite(PIN_G, COMMON_ANODE ? 255 - g : g);
  analogWrite(PIN_B, COMMON_ANODE ? 255 - b : b);
}

unsigned long lastRfidCheck = 0;

// Re-initialise the RC522 and make sure its antenna is on.
void rfidStart() {
  rfid.PCD_Init();
  delay(10);
  rfid.PCD_SetAntennaGain(MFRC522::RxGain_max);
  rfid.PCD_AntennaOn();
}

// The RC522 can keep answering on SPI while its RF field has stopped
// (brown-out, glitch on the shared 3.3 V rail). Check and recover.
void rfidWatchdog() {
  if (millis() - lastRfidCheck < 5000) return;
  lastRfidCheck = millis();
  byte v = rfid.PCD_ReadRegister(MFRC522::VersionReg);
  byte tx = rfid.PCD_ReadRegister(MFRC522::TxControlReg);
  if (v == 0x00 || v == 0xFF || (tx & 0x03) != 0x03) {
    Monitor.print("RC522 stalled (version 0x");
    Monitor.print(v, HEX);
    Monitor.print(", antenna 0x");
    Monitor.print(tx, HEX);
    Monitor.println("), restarting it");
    rfidStart();
  }
}

void testReaders() {
  rfidStart();
  byte v = rfid.PCD_ReadRegister(MFRC522::VersionReg);
  Monitor.print("RC522 version 0x");
  Monitor.print(v, HEX);
  Monitor.println(v == 0x00 || v == 0xFF ? "  FAIL: check wiring" : "  OK (0x92 expected)");
  byte tx = rfid.PCD_ReadRegister(MFRC522::TxControlReg);
  Monitor.print("RC522 antenna 0x");
  Monitor.print(tx, HEX);
  Monitor.println((tx & 0x03) == 0x03 ? "  ON" : "  OFF: RF field not running");
  fingerOk = finger.verifyPassword();
  if (fingerOk) {
    finger.getParameters();
    finger.getTemplateCount();
    Monitor.print("R503 OK, capacity ");
    Monitor.print(finger.capacity);
    Monitor.print(", stored prints ");
    Monitor.println(finger.templateCount);
    finger.LEDcontrol(FINGERPRINT_LED_BREATHING, 150, FINGERPRINT_LED_BLUE);
  } else {
    Monitor.println("R503 FAIL: check power, then swap the D0 and D1 wires");
  }
}

void setup() {
  led(0, 0, 0);
  Bridge.begin();
  Monitor.begin();
  delay(1000);
  SPI.begin();
  rfidStart();
  finger.begin(57600);
  delay(200);
  Monitor.println("Hawkins hardware test. Commands: t r g b w o f");
  testReaders();
}

String cmd;
unsigned long lastChar = 0;

void runCommand(String c) {
  c.trim();
  c.toLowerCase();
  if (c.length() == 0) return;
  if (c == "t" || c == "test") testReaders();
  else if (c == "r" || c == "red") { led(255, 0, 0); Monitor.println("RED"); }
  else if (c == "g" || c == "green") { led(0, 255, 0); Monitor.println("GREEN"); }
  else if (c == "b" || c == "blue") { led(0, 0, 255); Monitor.println("BLUE"); }
  else if (c == "w" || c == "white") { led(255, 255, 255); Monitor.println("WHITE"); }
  else if (c == "o" || c == "off") { led(0, 0, 0); Monitor.println("OFF"); }
  else if (c == "f" || c == "fade") {
    for (int i = 0; i <= 255; i += 5) { led(i, 0, 0); delay(20); }
    for (int i = 255; i >= 0; i -= 5) { led(i, 0, 0); delay(20); }
    Monitor.println("Fade done");
  } else {
    Monitor.print("Unknown command: ");
    Monitor.println(c);
  }
}

void loop() {
  // Collect a whole word, then act on it (on Enter, or after a short pause).
  while (Monitor.available()) {
    char ch = Monitor.read();
    lastChar = millis();
    if (ch == '\n' || ch == '\r') { runCommand(cmd); cmd = ""; }
    else cmd += ch;
  }
  if (cmd.length() && millis() - lastChar > 300) { runCommand(cmd); cmd = ""; }
  rfidWatchdog();
  if (rfid.PICC_IsNewCardPresent() && rfid.PICC_ReadCardSerial()) {
    Monitor.print("Badge ");
    for (byte i = 0; i < rfid.uid.size; i++) {
      if (rfid.uid.uidByte[i] < 16) Monitor.print("0");
      Monitor.print(rfid.uid.uidByte[i], HEX);
    }
    Monitor.println();
    rfid.PICC_HaltA();
  }
  if (fingerOk) {
    bool down = finger.getImage() == FINGERPRINT_OK;
    if (down && !fingerDown) Monitor.println("Finger detected");
    fingerDown = down;
  }
  delay(100);
}
