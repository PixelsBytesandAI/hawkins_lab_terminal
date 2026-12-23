# Print guide

How to print every part. The STLs are in [`Print Files/`](../Print%20Files), in millimetres and already turned the right way up.

`Hawkins_Lab_Terminal.3mf` is our Bambu Studio project with all the parts laid out on six plates for a Bambu Lab H3C. Check its settings against your own printer and filament before you slice.

**Print the [test coupons](../Test%20Coupons/README.md) first.** The fits were tuned to one printer and one brand of PETG.

## Default settings

These are for a 0.4 mm nozzle. Every part fits a 256 × 256 mm bed.

| Setting | Value |
|---|---|
| Layer height | 0.20 mm (0.12–0.16 mm for the bezel and badges) |
| Walls | 4 |
| Top / bottom layers | 5 / 4 |
| Infill | 15–20% gyroid, or 30% for the bases and bottom covers |
| Supports | Off, except where noted |
| Material | PETG, except the feet (TPU) |

## Colours

| Colour | Parts |
|---|---|
| Gray | Display housing, bases, bottom covers, joiners, scan platform, fingerprint pod, RFID carrier |
| Misty Blue | Bezel, RFID pad, fingerprint panel, beacon adapter, rear connector panel, badge plates |
| White | Raised lettering |
| Translucent gray | Beacon dome. It lets the red, green and blue LED colours show better than a red dome does |

## Parts

| File | Size (mm) | Orientation | Notes |
|---|---|---|---|
| `Display_Housing_Body.stl` | 220 × 177 × 142 | Upright, open bottom down | Use a brim. See [Housing](#housing) |
| `Display_Housing_Cover.stl` | 220 × 145 × 54 | Rear face down | |
| `Base_Left.stl` | 224 × 210 × 8 | Upside down | 30% infill |
| `Base_Right.stl` | 130 × 210 × 8 | Upside down | 30% infill. Clear any loose strands from the seam sockets |
| `Base_Joiner_1.stl`, `Base_Joiner_2.stl` | 24 × 30 × 3 | Countersinks up | |
| `Bottom_Cover_Left.stl` | 189 × 175 × 17 | Flat side down | 30% infill. Holds the VENTUNO Q |
| `Bottom_Cover_Right.stl` | 108 × 163 × 3 | Countersinks up | 30% infill |
| `Scan_Platform.stl` | 130 × 180 × 27 | Upside down | |
| `Fingerprint_Pod.stl` | 84 × 57 × 83 | On its rear face | **Needs supports:** small tree supports inside the sloped top. Use a brim |
| `RFID_Carrier.stl` | 76 × 90 × 6 | Pocket up | |
| `RFID_Pad_Insert.stl` | 100 × 70 × 3 | Icon up | Fill the engraved icon with paint, or change filament at the recess floor |
| `Fingerprint_Panel.stl` | 70 × 65 × 3.6 | Lettering up | Use a 5 mm brim, or the edges can lift |
| `Display_Bezel.stl` | 190 × 130 × 3 | Front face down | |
| `Display_Adapter_Frame.stl` | Two strips, 168 long | Flat, engraved side down | See [Display adapter](#display-adapter) |
| `Rear_Connector_Panel.stl` | 88 × 44 × 2.5 | Outer face down | The plastic beside the RJ45 screw holes is very thin. It may print open, and the socket's flange covers it |
| `Beacon_Adapter.stl` | 44 × 44 × 17 | Seat up | |
| `Beacon_Dome.stl` | 40 × 40 × 48 | Open end down | Translucent gray PETG. 2 walls, 0% infill, 3–4 top layers for an even glow |
| `Nameplate_Badge.stl` | 124 × 26 × 3.1 | Lettering up | White from 2.5 mm |
| `Badge_Tap.stl` | 59.3 × 9 × 2.2 | Lettering up | White from 1.6 mm |
| `Foot_TPU.stl` | 15 × 15 × 4.8 | Pad down | Print six, slowly, in TPU |

For the two-colour lettering, see [Raised-Lettering-Print-Settings.md](Raised-Lettering-Print-Settings.md). On the fingerprint panel, white starts at 3.0 mm.

## Housing

- The housing is a **body** and a removable **back cover**. The first version was one piece, and its tall supports fell over about seven hours into the print.
- Both pieces are designed to print without supports. We added a few to the body as a precaution, so printing it with none is untested.
- The cover drops into place and is held by four screws at the back corners. Leave enough slack in the cables to set it aside while it's still plugged in.

## Display adapter

The case was designed for a different 7-inch display. The Elecrow Display-C has the same size glass, but its mounting holes are in different places. Two printed strips adapt it.

**Lay the housing face down, then:**

1. Place the bottom strip, engraved side up, on the bottom two posts. Fix it with two **M3 × 6 countersunk** screws. Longer screws could push through the front of the case.
2. Lay the top strip, engraved side up, across the top two posts. Its holes sit about 1.6 mm above the centres of the posts. That's correct.
3. Lay the display glass-down on top, with its ears over the holes in the strips.
4. Fit four **M3 × 6 pan head** screws through the ears. The top two go through the strip into the posts, and may need to be M3 × 8.

If the ears are thinner than 1.2 mm, use washers on the bottom two so the screws don't reach the case wall.

## Suggested order

1. Test coupons
2. Bases and bottom covers, so you can test-fit the electronics early
3. Scan platform, fingerprint pod and RFID carrier
4. Blue parts and the dome
5. Housing cover, then the housing body, which is the longest print
6. Badges and feet

## Assembly screws

| Joint | Screw | Qty |
|---|---|---|
| Left bottom cover to base | M3 × 8 countersunk | 6 |
| Right bottom cover to base | M3 × 8 countersunk | 6 |
| Joiner plates across the seam | M3 × 8 countersunk | 8 |
| Nameplate | M3 × 8 countersunk | 2 |
| Fingerprint panel to pod | M3 × 8 countersunk | 4 |
| Housing body to left base, from below | M3 × 12 countersunk | 6 |
| Scan platform to right base, from below | M3 × 12 countersunk | 5 |
| Back cover to housing body | M3 × 10 countersunk | 4 |
| Beacon adapter to housing, under the dome | M3 × 20 countersunk | 2 |
| Display adapter, bottom strip | M3 × 6 countersunk | 2 |
| Display to adapter strips | M3 × 6 pan head | 4 |
| VENTUNO Q to bottom cover | M3 × 6 pan head | 4 |
| LED board to beacon adapter | M3 × 6 pan head | 2 |
| Rear connector panel | M3 × 8 pan head | 4 |
| RFID carrier to platform | M3 × 8 pan head | 4 |
| Fingerprint pod to platform, from inside | M3 × 10 pan head | 4 |

- The R503 and the USB-C socket use their own nuts. The RJ45 socket uses its own two 4-40 screws.
- The feet push in. Glue the TAP BADGE plate into its pocket with a little CA glue or thin double-sided tape.
- Screws cut their own thread in the plastic, so stop as soon as they're snug.
