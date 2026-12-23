# Test coupons

Small prints that each check one fit. Print them before the full parts, with the **same printer, filament and settings** you'll use for the real thing.

The STLs are in millimetres and already laid out for printing. Print TC09a in TPU, and TC12 in the filament you'll use for the dome.

In the pictures, beige is the printed coupon, green is a circuit board, grey is metal, black is a sensor or panel part, and red is the dome (we printed ours in translucent gray). Some pictures show an earlier version of the coupon, so trust the STL if they differ.

| Coupon | Checks | Pass when | What we found |
|---|---|---|---|
| TC01 | Scale | The cube measures 20 mm on each side, give or take 0.2 | 19.9 × 19.9 × 20.0 |
| TC02 | Screw holes | See [TC02 holes](#tc02-holes) | All good |
| TC03 | Display corner post | An M3 × 6 screw holds the board down and the glass touches the wall | The first version used M2 and pulled loose, so it's now M3 |
| TC04 | Bezel window | The whole picture shows, with no silver border | Good |
| TC05a, TC05b | Base seam | The tab slides in by hand and both pieces lie flat | The first tab printed in mid-air, so it now sits on the bed |
| TC06a, b, c | Reading a badge through 1.5, 2.0 and 2.5 mm of plastic | 10 taps out of 10 | All three work. The real pad uses 2.0 mm |
| TC07 | Fingerprint panel | The R503 fits, its nut tightens and the panel lies flat | The edges lifted until we added a brim |
| TC08 | Rear connector panel | The Ethernet and USB-C sockets fit | The first Ethernet cut-out was too small. It's now 21.6 × 20.9 mm |
| TC08b | USB-C through the panel and rear wall | The nut clamps both firmly | Optional. We didn't print this one |
| TC09a, TC09b | TPU foot | It pushes in snugly and doesn't slide | Good |
| TC10 | RFID carrier | The RC522 drops in flat with its pins through the open end | The first pocket was too tight, so it's now 62.4 mm long |
| TC11 | Beacon adapter | The LED board's holes line up and the cable isn't pinched | The first cable hole was too small, so it's now a longer slot |
| TC12 | Beacon dome ring | It sits snugly in TC11 and glows evenly | Good |

## TC02 holes

From left to right:

| Hole | Used for | Check |
|---|---|---|
| 2.8 mm | M3 screws into plastic | The screw goes in firmly by hand and doesn't strip |
| 3.4 mm | M3 clearance | The screw slides through |
| 3.4 mm, countersunk underneath | Covers, joiners and nameplate | The screw head sits flush |
| 2.1 mm | M2, not used in the final design | |
| 3.2 mm | 4-40 screws for the Ethernet socket | The screw slides through |

## Pictures

| | |
|---|---|
| ![TC02, hole 3 from underneath](images/TC02_hole3.jpg) TC02, hole 3 from underneath | ![TC03, display board corner on its post](images/TC03.jpg) TC03 |
| ![TC04, bezel frame](images/TC04.jpg) TC04 | ![TC05, seam tab and socket](images/TC05.jpg) TC05 |
| ![TC05, second print](images/TC05_print2_photo.jpg) TC05, our second print | ![TC06, badge, pad and reader](images/TC06.jpg) TC06 |
| ![TC07, fingerprint sensor and screws](images/TC07.jpg) TC07 | ![TC08 and TC08b with connectors](images/TC08.jpg) TC08 and TC08b |
| ![TC09, foot over its recess](images/TC09.jpg) TC09 | ![TC10, RC522 over the carrier](images/TC10.jpg) TC10 |
| ![TC11 and TC12, beacon assembly](images/TC11_TC12.jpg) TC11 and TC12 | |

If a hole is too tight or too loose on your printer, adjust your slicer's hole compensation, or change the model before you print the big parts.
