# Hawkins Lab Terminal

A 3D-printable access terminal inspired by Hawkins National Laboratory, built around the **Arduino VENTUNO Q**. Tap a badge, scan the matching finger, and the terminal decides whether you get in.

**▶ Watch the build video:** [Can Vecna Get Past My Hawkins Lab Terminal?](https://youtu.be/WiK5iXxHYi0)

![The finished terminal, showing TAP BADGE on its screen](Documentation/images/terminal-photo.jpg)

*The finished build. We printed the beacon dome in translucent gray PETG so the LED colours show clearly. The renders show it in red.*

> Made by **Pixels & Bytes AI**. More builds on YouTube: [@PixelsBytesAI](https://www.youtube.com/@PixelsBytesAI)

This is a prop and a learning project, not a security product. Don't use it to protect anything that matters. **Build it at your own risk:** see the [disclaimer](#disclaimer).

## What it does

A login needs two things that belong to the same person: a badge and a fingerprint.

| What you do | Screen | Beacon |
|---|---|---|
| Nothing yet | TAP BADGE | Steady blue |
| Tap a badge that's set up | BADGE VERIFIED, SCAN FINGERPRINT | Pulsing blue |
| Scan the matching finger | IDENTITY VERIFIED, ACCESS GRANTED | Green |
| Tap an unknown badge | BADGE DENIED | Flashing red |
| Use someone else's saved finger | IDENTITY MISMATCH | Flashing red |
| Wait 15 seconds without scanning | SESSION EXPIRED | Steady blue |
| Log in as a user marked **Containment alert** | CONTAINMENT ALERT | Sweeping red |

A grant only changes the screen and lights. To make it do something, such as open a lock, add your action to `on_grant` in `Code/hawkins-terminal/python/main.py`.

## Repository layout

| Path | What it is |
|---|---|
| `Code/` | Two Arduino App Lab apps: a hardware test and the terminal itself |
| `Print Files/` | STLs for every printed part, plus a Bambu Studio project |
| `3D files/` | Blender source and renders |
| `Test Coupons/` | Small test prints that check each fit before the big parts |
| [Documentation/Getting-Started.md](Documentation/Getting-Started.md) | Installing and running the apps, adding users, troubleshooting |
| [Documentation/Wiring-Guide.md](Documentation/Wiring-Guide.md) | Every pin and cable |
| [Documentation/Print-Guide.md](Documentation/Print-Guide.md) | Orientation and settings for each part |
| [Documentation/Raised-Lettering-Print-Settings.md](Documentation/Raised-Lettering-Print-Settings.md) | How to print the two-colour lettering |
| [PARTS-AND-TOOLS.md](PARTS-AND-TOOLS.md) | Full parts, screws and tools list |
| [LESSONS-LEARNED.md](LESSONS-LEARNED.md) | What went wrong and what to check first |

## What you need

The main parts are below. [PARTS-AND-TOOLS.md](PARTS-AND-TOOLS.md) has the full list, including screws and cables.

- Arduino VENTUNO Q and a 60 W USB-C **PD** power supply
- Elecrow 7" LCD Display-C, 1024×600, with HDMI and touch
- RC522 RFID reader and some badges
- R503 fingerprint sensor
- SunFounder RGB LED board, for the beacon
- PETG filament for the case, translucent gray PETG for the beacon dome, and a little TPU for the feet

## Build it

1. **Read [LESSONS-LEARNED.md](LESSONS-LEARNED.md).** The case is tight around the connectors, so measure your cables before you print.
2. **Print the [test coupons](Test%20Coupons/README.md)** and check each fit with your own parts.
3. **Wire it on the bench** using the [wiring guide](Documentation/Wiring-Guide.md). Run the hardware test app after adding each part.
4. **Print the parts** using the [print guide](Documentation/Print-Guide.md).
5. **Install the terminal app** and add your users with the [getting started guide](Documentation/Getting-Started.md).
6. **Fit everything into the case** once it all works on the bench.

## Wiring

![Wiring diagram for the VENTUNO Q, R503, RC522 and RGB beacon](Documentation/Wiring-Diagram.png)

**The RC522 and R503 run on 3.3 V only.** 5 V can destroy them. On this beacon, the pin marked VCC is really ground.

## How the code works

The VENTUNO Q is two computers in one:

- **The microcontroller** runs `sketch.ino`. It reads the badge and fingerprint and drives the lights. It never decides who gets in.
- **The Linux side** runs Python. `session.py` holds the login rules and timers, `store.py` saves the users, and `admin.py` runs the setup page.

The screen is a web page the app serves to the board's own browser. Fingerprints stay inside the R503. The board only stores which slot belongs to which user.

You can try the screens on a PC with no hardware:

```
python Code/hawkins-terminal/tests/simulator.py
```

Then open `http://localhost:7000`.

## Design

![Exploded view of the terminal](3D%20files/render-exploded.jpg)

The case is split so each part fits a 256 × 256 mm bed. The back cover comes off with four screws for wiring. The Blender file is modelled in millimetres, with the cuts kept as live modifiers so you can edit them.

![Rear view with the Ethernet and USB-C openings](3D%20files/render-rear.jpg)

## Known gaps

- **VENTUNO Q mounting holes:** the four holes in the base don't all line up with the board. This build could only line up two, so the board is held by two screws. Check the base against your board before you print it.
- **Housing supports:** the housing was designed to print without supports, but we added a few to the body as a precaution. Printing it with none is untested.
- **Rear USB-C extension:** its data sheet gives no current rating. Check it for heat before you rely on it. See the [wiring guide](Documentation/Wiring-Guide.md#display-and-power).
- **Full-screen browser at power-on:** the app can start by itself, but the guide doesn't cover opening the browser automatically.

## Disclaimer

This project is shared as is, with no warranty of any kind. If you build, change or use it, you do so at your own risk. To the extent the law allows, Pixels & Bytes AI is not liable for any injury, damage, loss or malfunction that results.

The electronics, wiring and 3D-printed case haven't been safety tested or certified. Check your wiring before you power it on, use a certified power supply, and don't leave it running unattended until you trust your build.

## License

- **Code** (`Code/`): MIT License. The `MFRC522_bundled.h` files are the MFRC522 library by GithubCommunity, released into the public domain under the Unlicense.
- **3D models, renders and documentation:** [Creative Commons Attribution 4.0 (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). You can share and remix them, including commercially, as long as you give credit.

See [LICENSE](LICENSE) for the full terms.

This is an unofficial fan project. It isn't affiliated with or endorsed by Netflix or the makers of *Stranger Things*. The license covers our own work, not their names or trademarks.
