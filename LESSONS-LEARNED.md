# Lessons learned

What went wrong, what was tight, and what to check before you build your own.

## Check your cables before you print

The housing is tight around the connectors. Plug and socket sizes vary by brand, so **measure the parts you actually bought and compare them with the model first.**

| Connection | What this build uses | Why, and what to check |
|---|---|---|
| HDMI at the display | Right-angle HDMI adapter | Only 24.5 mm between the display board and the side wall. A typical straight plug is about 38 mm long and won't fit |
| HDMI at the VENTUNO Q | Right-angle HDMI adapter, cable going up | About 39 mm behind the port, so a straight plug leaves no room for the cable to bend |
| USB to the display | The cable that came with the display | Same tight wall. If you use a different cable, check how far its plug sticks out |
| Rear USB-C | Round panel-mount extension | Needs a 22 mm hole. The nut is about 29.5 mm across. Also check its power rating, since it powers the whole terminal |
| Rear Ethernet (RJ45) | Panel-mount extension | Body measured 21.3 × 20.5 mm. The cut-out is 21.6 × 20.9 mm, so there is very little room to spare |

Angled plugs come in different directions (up, down, left, right). Check which way yours needs to point before ordering.

## Wiring

- **Sharing power and ground:** several parts need the same 3.3 V and ground pins. Two 4-way lever connectors (PCT-214) split them, one for 3.3 V and one for ground. Lift the lever, push in the stripped wire, close it, then tug to check. No soldering, and easy to redo.
- **Keep 3.3 V and ground in separate connectors**, and label them.
- **Keeping it tidy:** clear spiral wrap bundles the wires and still lets you see the colours. Wrap them after everything has been tested, not before.
- **Check every beacon colour before you film or close the case.** The red light was dark in my first demo shoot because its cable had come unplugged. Blue and green still worked, so it was easy to miss.
- **Leave slack** so the back cover can come off with its cables still attached.

### If you make your own cables

Match the connector, the crimp pins and the wire size. The wrong pins won't lock into the housing or hold the wire.

| Part | Cable |
|---|---|
| RFID reader (RC522) | DuPont, female to male |
| RGB beacon | JST-XH 4-pin female, to DuPont male |
| Fingerprint sensor (R503) | Its own wires, with male DuPont pins added |

- This build used 26 AWG silicone wire. The connector kit takes 32-22 AWG for DuPont and 30-20 AWG for JST-XH, so 26 AWG fits both.
- Use a crimp tool made for DuPont and JST-XH pins.
- **Strip every wire to the same length.** A small 3D printed stop clipped to the wire stripper made this repeatable. The final versions are for 2.0 mm and 2.6 mm of bare wire.
- Tug every crimp, then check it with a multimeter before connecting power.
- Go by the pin labels, not the wire colours. On this beacon, the pin marked VCC was actually ground.

## Printing

- **Print the test coupons first.** They caught a pocket that was too tight, a tab that printed in mid-air, screws that pulled loose and an Ethernet cut-out that was too small.
- **Avoid tall supports.** The first one-piece housing failed about seven hours in, when 150 mm tree supports fell over. The housing is now a body and a removable back cover, designed to print without supports. I still added a few to the body as a precaution, so printing it with none is untested.
- **Small raised letters need thick strokes.** The first nameplate's small text was knocked off by the nozzle. A bolder font at 0.6 mm high fixed it.

## Parts

The full list is in [PARTS-AND-TOOLS.md](PARTS-AND-TOOLS.md).

- **Count your screws before you start.** Assortment kits can run short: this build needs 26 countersunk M3 x 8 screws, and one of the kits used here has only 20.
- **Test the display as soon as it arrives.** The first one was dead. The replacement had the same size glass but different mounting holes, and the housing was already printed. Two bolt-on adapter strips solved it.
- **The VENTUNO Q doesn't line up with all four holes in the base.** I could only line up two, so two screws hold the board. Compare the hole spacing in the model with your board, and adjust the base before you print it if you want all four.
- **Same size doesn't mean same mounting holes.** Check the hole spacing before you buy a substitute.
