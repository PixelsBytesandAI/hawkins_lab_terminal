# Parts and tools

What this build used. Brands are listed so you can compare specs, and equivalents are fine if the sizes match.

## Electronics

| Part | Notes |
|---|---|
| Arduino VENTUNO Q | Main board |
| Elecrow 7" LCD Display-C, 1024×600 | HDMI display with touch. Needs the two adapter strips |
| RC522 | RFID badge reader |
| R503 | Fingerprint sensor |
| RGB LED board | Beacon light. SunFounder, SKU TS0196D |

## Cables and connectors

| Part | Notes |
|---|---|
| Right-angle HDMI adapter, display end | Cable Matters combo pack, 90° and 270°, male to female |
| Right-angle HDMI adapter, VENTUNO Q end | Warmstor 4-pack, male to female. This build used the "hockey stick" shaped one |
| USB cable, display to VENTUNO Q | Power and touch. Came with the Elecrow display |
| USB-C round panel-mount extension | 22 mm hole. [Adafruit 4218](https://www.adafruit.com/product/4218) |
| RJ45 panel-mount extension | 21.6 × 20.9 mm cut-out. [Adafruit 909](https://www.adafruit.com/product/909) |
| 2 × 4-way lever connectors (PCT-214) | One for 3.3 V, one for ground. From an XHF lever nuts kit, 115 pieces |
| 26 AWG silicone wire, several colours | BNTECHGO |
| Clear spiral wrap | XHF, 1/4 inch |

## Filament

| Material | Used for |
|---|---|
| PETG in gray, Misty Blue and white | Case, panels and raised lettering. See the [print guide](Documentation/Print-Guide.md#colours) |
| Translucent gray PETG | Beacon dome, so the LED colours show clearly |
| TPU | Feet |

## Crimping

| Item | Notes |
|---|---|
| SOMELINE JST-XH and DuPont connector kit | JST-XH 2.5 mm for 30–20 AWG wire, DuPont 2.54 mm for 32–22 AWG |
| Crimping tool | SOMELINE 2530M |
| Wire stripper | SOMELINE 3018WS, with a 3D printed clip-on stop so every wire is stripped to the same length |

26 AWG wire is inside the range for both connector types.

## Screws

All M3. The holes are plain printed pilots, 2.8 mm wide, with no threaded inserts. The design was drawn for thread-forming screws, but this build used standard M3 machine screws throughout.

| Screw | Where | Qty |
|---|---|---|
| M3 × 6 countersunk | Display adapter, bottom strip. Don't go longer | 2 |
| M3 × 8 countersunk | Bottom covers (12), joiner plates (8), nameplate (2), fingerprint panel (4) | 26 |
| M3 × 10 countersunk | Housing back cover. This build used socket head screws here instead, so the heads sit proud of the surface | 4 |
| M3 × 12 countersunk | Display housing to base (6), scan platform to base (5) | 11 |
| M3 × 20 countersunk | Beacon adapter | 2 |
| M3 × 6 pan head | Display to adapter strips (4), VENTUNO Q (4), LED board (2) | 10 |
| M3 × 8 pan head | Rear connector panel (4), RFID carrier (4) | 8 |
| M3 × 10 pan head | Fingerprint pod | 4 |

The top two display screws may need to be M3 × 8.

The table counts four screws for the VENTUNO Q, but only two of the base's four holes lined up with the board, so this build used two there.

### Screw kits used

| Kit | M3 lengths included |
|---|---|
| K Kwokker flat head (countersunk) hex socket, ISO 7991, 1480 pieces | 6, 8 and 12 mm (20 each); 16, 20 and 25 mm (15 each) |
| 304 stainless hex socket head, M3 to M6, 1600 pieces | 6, 8, 10, 12 and 16 mm (40 each) |

**If you buy the same flat head kit:** it has 20 of the M3 × 8 and this build needs 26, so buy extra. It also has no countersunk M3 × 10 for the back cover.

Socket head screws from the second kit take the place of the pan head screws in the table.
