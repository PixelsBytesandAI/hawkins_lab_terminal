# Raised lettering: two-colour print settings

How to print crisp two-colour raised lettering on the Bambu Lab H3C, using what worked (and what failed) on the Hawkins Lab Terminal badges.

**Method in one line:** Misty Blue base on a 0.4 mm nozzle, white letters on the 0.2 mm nozzle, switched by a **height range modifier** at the exact height where the plate ends. With separate tool heads there is no purge.

---

## 1. Design rules (in Blender)

| Rule | Value | Why |
|---|---|---|
| Letter height above the surface | **0.6 mm** | 0.6 mm printed perfectly (TAP badge). 0.8 mm with thin strokes broke loose. |
| Minimum stroke width | **≥ 0.9 mm** (aim for 1 mm+) | 0.6 mm strokes raised 0.8 mm became fins taller than they were wide, and the nozzle knocked them off. |
| Font for small text | **Arial Black** below about 5 mm capitals | Arial Bold is too thin at small sizes. |
| Minimum capital height | **3.2 mm** in Arial Bold, **3.5 mm** in Arial Black | Smaller letters lose detail. |
| Letter spacing for small text | **+5–10 %** | Stops neighbouring letters merging at 0.2 mm line widths. |
| Overlap into the plate | **0.1–0.4 mm** | Letters that only touch the surface come in as loose pieces, or as non-manifold geometry. |
| Plate thickness | A **multiple of the base layer height** (for example 1.6, 2.4 or 3.0 with 0.2 mm layers) | The colour change must land on a layer boundary; see section 4. |
| Export | **One solid STL**, letters fused to the plate | Loads as one object. Colour comes from the height range, not from separate parts. |

Check every export for closed solids and **zero-area (degenerate) triangles**. Bambu Studio refused to import TC07 when 2,250 of its 3,200 triangles had zero area.

---

## 2. Printer and filament setup (Bambu Studio)

1. **Printer:** Bambu Lab H3C, in **Multi-diameter mode**. Nozzle 1 is the 0.2 Std; the others are 0.4 Std.
2. **Filaments:**
   - Filament 1: **Misty Blue PETG Basic**, on a 0.4 Std nozzle.
   - Filament 2: **White PETG**, on a **0.2 Std** nozzle. Use the PETG Basic 0.2 nozzle profile if your white is Bambu PETG Basic; Generic PETG works.
3. **Z-hop for the white filament:** click the edit icon on filament 2, open **Setting Overrides → Retraction**, tick **Z hop when retract** and set **0.4 mm**. Leave Z Hop Type on **Auto**. Save the preset, for example "PETG White 0.2 zhop".
4. **Avoid crossing walls:** this is a global setting. In Process, choose **Global → Quality**, scroll to Advanced, and tick **Avoid crossing wall**. Leave the max detour at 0.

---

## 3. Per-object setup

1. Import the STL and leave its filament on **1 (Misty Blue)**.
2. Set the object **layer height** to **0.20 mm**.
3. Right-click the object, choose **Height range Modifier**, and set the range from the **top of the plate** to the **top of the letters**.
4. In the range:
   - **Filament:** 2 (white, 0.2 mm nozzle).
   - **Frequent → Layer height:** **0.12 mm**. Check that it shows the orange lock; it can reset to 0.2 when the range is edited.
   - **Speed:** Outer wall **50**, Inner wall **80**, Top surface **60** mm/s.
5. Slice.

### Settings for the terminal parts

| Part | File | Plate top | Height range (white) | Notes |
|---|---|---|---|---|
| Front nameplate | `Print Files/Nameplate_Badge.stl` | 2.5 mm | **2.5 → 3.1** | Bambu Studio set a 0.10 mm first layer to land on 2.5. Use 0.30 if the first layer doesn't stick. |
| "1 — TAP BADGE" | `Print Files/Badge_Tap.stl` | 1.6 mm | **1.6 → 2.2** | Printed perfectly. |
| Fingerprint panel | `Print Files/Fingerprint_Panel.stl` | 3.0 mm | **3.0 → 3.6** | Lettering is part of the panel. |

---

## 4. Getting a clean colour line

The base layers must end **exactly** at the plate top. If they overshoot, you get a white skin over the whole plate face, or a blue line at the base of the letters.

- **0.20 mm layers** land on 1.6, 2.4, 3.0 and so on, but **not 2.5**. The layers go 2.4, then 2.6.
- **Never start the range below the plate top to "line it up".** Starting the nameplate range at 2.4 turned the plate's top 0.1 mm white.
- Start the range **at the plate top**. Bambu Studio usually adjusts a layer (often the first) so a layer boundary lands there.
- If it doesn't, change the object's layer height or initial layer height so the plate is a whole number of layers. For example, for a 2.5 mm plate:
  - 0.25 mm layers (10 layers); or
  - a 0.30 mm first layer plus 11 × 0.20 mm.

---

## 5. Pre-print checks (sliced preview)

- [ ] **Last blue layer** sits exactly at the plate top (1.60, 2.50 or 3.00).
- [ ] **The next layer prints only the letters**, with no white across the plate.
- [ ] Small text shows as **solid letters**, not thin outlines or broken strokes.
- [ ] Layer count is roughly right. Bambu Studio has been splitting the 0.12 mm range into finer layers (about 0.06 mm); that is fine. If you see about **0.03 mm**, the range's layer height was lost, so reset it to 0.12.
- [ ] **Filament change times: 1** per object.
- [ ] The Slicing Result shows white on the **0.2 Std** nozzle.

---

## 6. Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| Small letters knocked loose; strings and tangles on the plate | Strokes too thin for their height; PETG bonds weakly to itself; nozzle travel drags across letters | Bolder font (Arial Black), 0.6 mm height, Z-hop 0.4, avoid crossing walls, slower range speeds |
| White film over the whole plate face | Range starts below the plate top | Start the range at the plate top; adjust layer heights (section 4) |
| Blue line at the base of the letters | Last base layer overshoots the plate top | Same as above |
| STL won't import | Zero-area triangles from booleans or bevels | Clean and re-export from Blender; bevel before cutting holes |
| Letters load as separate loose objects | Letter files only touch the plate surface | Fuse the letters into the plate, with 0.1 mm or more overlap |
| Range won't take 0.12 mm | Profile limits or the range resetting | Set it in the range's Frequent tab and check for the orange lock; or set the whole object to 0.12 with a 0.16 mm first layer |
