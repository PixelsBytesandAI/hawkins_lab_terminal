# Getting started

How to put the two apps on the VENTUNO Q and run them. For pins and cables, see [Wiring-Guide.md](Wiring-Guide.md).

**Contents:** [1. The two apps](#1-the-two-apps) · [2. Files on your PC](#2-files-on-your-pc) · [3. Files and storage on the VENTUNO Q](#3-files-and-storage-on-the-ventuno-q) · [4. Set up the board](#4-set-up-the-board) · [5. Run app 1: hardware-test](#5-run-app-1-hardware-test) · [6. Run app 2: hawkins-terminal](#6-run-app-2-hawkins-terminal) · [7. Start at power-on](#7-start-at-power-on) · [8. Update, back up, reset](#8-update-back-up-reset) · [9. Troubleshooting](#9-troubleshooting)

Run the commands marked `powershell` from the main folder of this repository on your PC. Steps marked **(check)** may look different in your version of App Lab.

---

## 1. The two apps

| | App 1: `hardware-test` | App 2: `hawkins-terminal` |
|---|---|---|
| Name in App Lab | Hawkins Hardware Test | Hawkins Lab Terminal |
| What it's for | Checking each part as you wire it | The finished terminal |
| Where you see it | App Lab's Serial Monitor | The 7-inch display, plus a setup page on your PC |
| Saves data? | No | Yes: users and the PIN on the board, prints in the R503 |
| Run it | First | Once every part passes app 1 |

**Only one app runs at a time.** Starting one stops the other and loads its own sketch onto the microcontroller.

## 2. Files on your PC

```
Code/
├── hardware-test.zip          IMPORT THIS FIRST
├── hawkins-terminal.zip       IMPORT THIS SECOND
├── make_zips.py               rebuilds both zips after a code change
├── hardware-test/             source of app 1
│   ├── app.yaml               app name and icon
│   ├── python/
│   │   └── main.py            does nothing: every app needs one
│   └── sketch/
│       ├── sketch.ino         the test program
│       ├── sketch.yaml        libraries to download
│       └── MFRC522_bundled.h  RFID library
└── hawkins-terminal/          source of app 2
    ├── app.yaml               app name, icon, WebUI Brick
    ├── python/
    │   ├── main.py            connects everything; your access action goes in on_grant
    │   ├── session.py         the two-stage login rules, timers and setup mode
    │   ├── store.py           saves users
    │   └── admin.py           setup page actions and PIN
    ├── sketch/
    │   ├── sketch.ino         reads the readers, drives beacon and ring
    │   ├── sketch.yaml        libraries to download
    │   └── MFRC522_bundled.h  RFID library
    ├── assets/
    │   ├── index.html         the 7-inch screen
    │   └── admin.html         the setup page
    └── tests/                 PC only, not in the zip
        ├── test_session.py    login rule tests
        └── simulator.py       try the screens with no board
```

## 3. Files and storage on the VENTUNO Q

The terminal's information lives in **three places**: the board's Linux storage, the microcontroller, and the fingerprint sensor.

```
VENTUNO Q
├── Linux side (64 GB eMMC)
│   ├── /home/arduino/ArduinoApps/          your apps
│   │   ├── hardware-test/
│   │   │   ├── app.yaml
│   │   │   ├── python/
│   │   │   ├── sketch/
│   │   │   └── .cache/                     build files, made by App Lab
│   │   └── hawkins-terminal/               the app sees this folder as /app
│   │       ├── app.yaml
│   │       ├── python/
│   │       ├── sketch/
│   │       ├── assets/                     served on port 7000
│   │       ├── data/                       made on first run: BACK THIS UP
│   │       │   ├── users.json              names, badge IDs, print slot numbers
│   │       │   └── admin_pin.txt           setup PIN
│   │       └── .cache/                     build files, safe to clear
│   └── /var/lib/arduino-app-cli/           belongs to App Lab: don't edit
│       ├── default.app                     which app starts at power-on
│       └── examples/                       Arduino's example apps
│
└── Microcontroller (STM32H5F5, 4 MB flash)
    └── the sketch of the last app you ran

R503 FINGERPRINT SENSOR (its own memory)
└── slots 1, 2, 3 ...                       the fingerprints themselves
```

| Information | Stored in | Restart / power off | Import a newer zip | Delete the app |
|---|---|---|---|---|
| Users and badge IDs | `data/users.json` | Kept | Stays with the old copy | **Lost** |
| Setup PIN | `data/admin_pin.txt` | Kept | Stays with the old copy (new copy gets a new PIN) | **Lost** |
| Fingerprints | R503 | Kept | Kept | Kept, but nobody owns them |
| Login in progress | Memory only | Cleared on purpose | Cleared | Cleared |

`users.json` holds only slot numbers, such as "Ann owns slot 1". No fingerprint is ever copied to the board. **A print is only useful with both halves: the print in the R503 and its owner in `users.json`.**

## 4. Set up the board

1. **Power:** connect a USB-C **PD** supply (60 W) directly to the board. Connect nothing else yet.
2. **Wait** about 30 seconds for Linux to start.
3. **First-time setup:** follow App Lab's prompts to name the board, set its password, join your Wi-Fi and install updates. A USB data connection or a monitor, keyboard and mouse is needed this first time.
4. **Open Arduino App Lab** on your PC. Pick the VENTUNO Q from the device list (its **Network** tab once it's on Wi-Fi) and enter the board's password.
5. **Find the board's address.** You need it for the setup page. In a terminal on the board:

   ```bash
   hostname -I
   ```

   Use the first number, for example `192.168.1.50`. Below it is written `BOARD_IP`.
6. **Optional, for the command-line steps:** from PowerShell on your PC (replace `BOARD_IP`):

   ```powershell
   ssh arduino@BOARD_IP
   ```

   Blocks marked `bash` below run in this window. Blocks marked `powershell` run on your PC.

## 5. Run app 1: hardware-test

### Install it

**In App Lab:** open **My Apps**, choose to import a `.zip` (next to the create-app button **(check)**), and pick `Code/hardware-test.zip`.

**Or by command line:**

```powershell
scp "Code/hardware-test.zip" arduino@BOARD_IP:
```

```bash
arduino-app-cli app import hardware-test.zip
```

### Run it

1. Open **Hawkins Hardware Test** and press **Run** (top right). The first run downloads libraries and takes a few minutes, so the board needs internet.

   ```bash
   arduino-app-cli app start ~/ArduinoApps/hardware-test
   ```

2. Open the **Serial Monitor** tab.

   ```bash
   arduino-app-cli monitor
   ```

3. Send `t`. With nothing wired, both readers say **FAIL**. That's correct: it proves the app runs.

| Send | It does |
|---|---|
| `t` | Tests both readers and prints the result |
| `r` `g` `b` `w` | Beacon red, green, blue, white |
| `o` | Beacon off |
| `f` | Fades the beacon red up and down |

Whole words work too: `test`, `red`, `green`, `blue`, `white`, `off`, `fade`.

### Wire and test, one part at a time

**Stop, power off, wire, power on, Run.** Don't move on until the part passes.

| Step | Wire | Do | Pass |
|---|---|---|---|
| 1 | RC522 | Send `t`, then tap a badge | `RC522 version 0x92  OK` and antenna `ON`, then `Badge` and its ID |
| 2 | R503 | Send `t`, then touch it | `R503 OK`, blue breathing ring, `Finger detected` |
| 3 | Beacon | Send `r` `g` `b` `w` `o` `f` | Each colour is right, `o` is fully off, `f` fades smoothly |
| 4 | Everything | Leave it 10 minutes, send `t` again | Both readers still OK |
| 5 | Printed pad over the RC522 | Tap the badge on the pad | The badge ID prints |
| 6 | Display (HDMI and USB) | Power on | Desktop at 1024×600, and touch moves the pointer |

## 6. Run app 2: hawkins-terminal

### Install it

Import `Code/hawkins-terminal.zip` the same way, or:

```powershell
scp "Code/hawkins-terminal.zip" arduino@BOARD_IP:
```

```bash
arduino-app-cli app import hawkins-terminal.zip
```

Both apps have `COMMON_ANODE = false`, which matches the tested beacon. If you change it in one, change it in the other.

### Run it

1. Press **Stop** on app 1. Open **Hawkins Lab Terminal** and press **Run**.

   ```bash
   arduino-app-cli app start ~/ArduinoApps/hawkins-terminal
   ```

2. **Get the setup PIN** from the app's Python log, or:

   ```bash
   cat ~/ArduinoApps/hawkins-terminal/data/admin_pin.txt
   ```

3. **On the display**, open a browser at `http://localhost:7000` and press **F11** for full screen. You should see **TAP BADGE**, with `RFID OK PRINT OK` at the bottom.

### Add the first user

1. **On your PC**, open `http://BOARD_IP:7000/admin.html` and enter the PIN. The display shows **SETUP MODE**.
2. **Reused R503 only:** if it already holds prints from another project, press **Erase every print on the reader** once. Its old prints would block enrolling the same fingers.
3. **Tap a badge.** Its ID fills in.
4. **Type a name.** To make someone set off the alarm, tick **Containment alert**. Press **Add**.
5. **Press Enroll a finger** and follow the prompts: place, lift, place the same finger again. Wait for **Fingerprint saved**.
6. **Repeat** for each person, then press **Leave setup**.

The setup page is plain HTTP, so use it only on your own network. It closes itself after 5 idle minutes.

### Test a login

| Do this | Display | Beacon |
|---|---|---|
| Nothing yet | TAP BADGE | Steady blue |
| Tap your badge | BADGE VERIFIED, SCAN FINGERPRINT | Pulsing blue |
| Scan your finger | ACCESS GRANTED | Green |
| Leave the badge on the pad | REMOVE BADGE | Steady blue |
| Tap a badge that isn't enrolled | BADGE DENIED | Flashing red |
| Your badge, someone else's enrolled finger | IDENTITY MISMATCH | Flashing red |
| Your badge, then wait 15 seconds | SESSION EXPIRED | Steady blue |
| Badge and finger of a **Containment alert** user | CONTAINMENT ALERT | Sweeping red |

We used a translucent gray dome so every colour shows. Through a red dome, green and blue will look dim. A grant shows the screen and lights but triggers nothing else until you add an action to `on_grant` in `main.py`.

## 7. Start at power-on

**The app:** use the dropdown next to **Run** and turn on the run-at-startup option, or:

```bash
arduino-app-cli properties set default ~/ArduinoApps/hawkins-terminal
```

To undo it:

```bash
arduino-app-cli properties set default none
```

**The full-screen browser (check):** this depends on which browser and desktop your board has. Find out with:

```bash
which chromium chromium-browser firefox; echo $XDG_CURRENT_DESKTOP
```

Run it in a terminal on the board's own desktop, then add that browser to the desktop's startup programs. Otherwise, open it by hand each time.

## 8. Update, back up, reset

**Back up the users** (PowerShell on your PC). This copies to your Documents folder:

```powershell
scp -r arduino@BOARD_IP:ArduinoApps/hawkins-terminal/data "$HOME\Documents\hawkins-backup"
```

Keep it private: it holds the PIN and badge IDs. It doesn't hold the fingerprints.

**Update the code without losing users.** Don't import a newer zip over an installed app: it creates a second, dated copy with no users. Copy the changed folders into the installed app instead.

1. Stop the app:

   ```bash
   arduino-app-cli app stop ~/ArduinoApps/hawkins-terminal
   ```

2. Copy the code folders (`data` is not touched):

   ```powershell
   cd Code/hawkins-terminal
   ```

   ```powershell
   scp -r app.yaml python sketch assets arduino@BOARD_IP:ArduinoApps/hawkins-terminal/
   ```

3. Start it again:

   ```bash
   arduino-app-cli app start ~/ArduinoApps/hawkins-terminal
   ```

If you edit files in App Lab on the board, copy the changes back to your PC, or the next update will overwrite them.

**Rebuild the zips** after changing code on the PC:

```powershell
py Code/make_zips.py
```

**Change the PIN:** stop the app, edit `data/admin_pin.txt` (at least 6 characters), start it again.

**Remove everyone:** on the setup page, press **Erase every print on the reader**, then **Remove** each user.

**Try the screens with no board:**

```powershell
py Code/hawkins-terminal/tests/simulator.py
```

Open `http://localhost:7000`. The top of `simulator.py` lists the fake badge and finger addresses. Press Ctrl+C to stop.

## 9. Troubleshooting

| Problem | Try |
|---|---|
| Board won't start, red Fault LED blinks | Use a USB-C PD supply, not a 5 V charger |
| Import says the app is invalid | Use the zip files in `Code`, and update App Lab's board software |
| Library or Brick not found when you press Run | Check the board has internet. In App Lab, add **Adafruit Fingerprint Sensor Library** (both apps) and **WebUI - HTML** (app 2) |
| Serial Monitor is blank | Look in App Lab, not the Arduino IDE. Stop and Run again with the tab open |
| RC522 FAIL | Check 3.3 V, GND, and D9 to D13 |
| R503 FAIL | Check red **and** white are on 3.3 V, then swap D0 and D1 |
| One beacon colour never lights | Check that colour's cable is pushed all the way in, then send `r`, `g` and `b` in the hardware test app |
| Beacon colours are reversed (off is on) | Check the beacon's VCC pin is on **GND**, and that both sketches have `COMMON_ANODE = false` |
| Display says READER ERROR | `RFID` and `PRINT` at the bottom show which reader. For both, check the sketch is running |
| Display says TERMINAL OFFLINE | The app isn't running. Press Run |
| Setup page won't open from the PC | Same network? Right address? Include `:7000/admin.html` |
| Too many wrong PINs | Wait one minute |
| Finger is "already on the reader" | Use another finger, or erase the reader |
| Sketch acts like the old version | `arduino-app-cli app clean-cache user:hawkins-terminal --force`, then Run |

The terminal app logs each badge, finger and screen change with timings. To turn that off, set `LOG_EVENTS = False` in `main.py` and `LOG_TIMING = false` in `sketch.ino`, then rebuild the zip.

See the app's log, live:

```bash
arduino-app-cli app logs ~/ArduinoApps/hawkins-terminal --follow
```

List your apps and what's running:

```bash
arduino-app-cli app list
```

```bash
arduino-app-cli app ps
```

Sources: [arduino-app-cli](https://github.com/arduino/arduino-app-cli), [App Lab release notes](https://blog.arduino.cc/2026/02/04/introducing-the-latest-arduino-app-lab-release/), [running an app at startup](https://github.com/arduino/docs-content/pull/2786), [Waveshare App Lab guide](https://docs.waveshare.com/Arduino-UNO-Q-02016/App-Lab-Usage).
