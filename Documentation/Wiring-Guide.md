# Wiring guide

Pins, cables and fitting only. To install and run the software, see [Getting-Started.md](Getting-Started.md).

Wire and test everything **on the bench first**, then fit it into the printed case.

## Rules

- **Unplug power before changing any wire.**
- **The RC522 and R503 get 3.3 V only.** 5 V can destroy them.
- Use only the UNO-style headers, and go by the labels printed on the board. The 40-pin Raspberry Pi header and the carrier headers belong to the Linux chip; don't use them.

## Pin map

![Wiring diagram: VENTUNO Q, R503, RC522 and beacon](Wiring-Diagram.png)

| VENTUNO Q pin | Goes to |
|---|---|
| D0 (RX) | R503 yellow (data out of the sensor) |
| D1 (TX) | R503 green (data into the sensor) |
| D3 (PWM) | Beacon R |
| D5 (PWM) | Beacon G |
| D6 (PWM) | Beacon B |
| D9 | RC522 RST |
| D10 | RC522 SDA (NSS) |
| D11 | RC522 MOSI |
| D12 | RC522 MISO |
| D13 | RC522 SCK |
| 3.3V | RC522 3.3V, R503 red, R503 white (three wires, one pin) |
| GND | RC522 GND, R503 black, beacon pin marked VCC |

Leave unconnected: RC522 IRQ and R503 blue. Split the 3.3 V pin with a lever connector or a soldered lead.

R503 wire colours can vary. Check them against the sheet that came with your sensor.

### Beacon

1. **The pin marked VCC goes to GND.** The label is wrong on our SunFounder board: a bench test lit it with VCC on ground and 3.3 V on a colour pin. Both sketches have `COMMON_ANODE = false` to match. Never wire this pin to 3.3V or 5V.
2. **Are there small black resistors on the LED board?** If there are none, put a 220 Ω resistor in each of the R, G and B wires.

SunFounder has labelled colours differently between versions. If the wrong colour lights, swap the wires.

## Display and power

| Cable | From | To |
|---|---|---|
| HDMI (right-angle adapter at each end) | VENTUNO Q HDMI | Display HDMI |
| USB cable that comes with the display | VENTUNO Q USB-A | Display USB-C (power and touch) |
| Power | USB-C **PD** supply, 60 W or more, 9 V to 20 V | VENTUNO Q USB-C |
| Ethernet (optional) | Rear RJ45 | VENTUNO Q Ethernet |

- **A plain 5 V USB charger or a USB-A to USB-C cable will not start the board.** The red Fault LED blinks.
- **Rear USB-C extension:** its drawing lists 32 AWG conductors and gives no current rating. The datasheet measured peaks of 16 to 34 W over USB-C, so it may carry well over 1 A. Do all bench work with the supply plugged directly into the board. Then run through the extension with the case open for 30 minutes and feel the cable and both plugs. If anything gets warm, or the board resets, replace it with one rated for 3 A or more, or power the board through its barrel jack (12 V, 5 A).
- **Test the display before closing the case.** You should see the desktop at 1024×600, and touch should move the pointer.

## Wiring order

Wire and test one part at a time, with the power off each time you change a wire:

1. Nothing connected: board and app only
2. RC522
3. R503
4. Beacon
5. Display (HDMI and USB)

[Getting-Started.md](Getting-Started.md) has the test and the expected result for each part, and how to install and run both apps.

## Fitting into the case

- Plug in the HDMI and Ethernet before lowering the cover, and leave slack so the VENTUNO Q can drop out on its bottom cover.
- The R503 and RC522 leads run from the right module through the harness passage. Keep them away from the RC522 antenna, and keep the SPI leads short: if reads become unreliable in the case, shorten those first.
- Leave enough beacon lead to set the housing cover aside.
- Check the fan turns freely and no cable can reach it.
