# Lovense Gush 2: device model

A reference model of the Gush 2 itself, the BLE toy android-v2 drives (see
[LOVENSE.md](../../android-v2/docs/LOVENSE.md)). Use it to check holder fits
([../gush-holder/](../gush-holder/)) and to show the device in renders. It is not meant for printing.

![three quarter](gush2_device_v6_three_quarter.png)

## Shape (v6)

The Gush 2 is an **open shell of soft silicone**, like a seashell: a thick C in section whose two
wings curl up and nearly meet, leaving a mouth along the top. It is open at both ends, ribbed
inside, with a pad of concentric rings on the inner floor near the rounded back. It is tallest at
the back and a little lower at the front. On the outside of the floor, the face it rests on, are
the pad window (with the LOVENSE logo, not modelled), the power button with its LED, and the two
magnetic charging pins. Two removable elastic bands (not modelled) loop round it to set the fit.

v1 (in `versions/`) modelled it as a closed block with a tunnel. That was wrong; Owen's picture of
Lovense's dimensioned render showed the real shape (v2). v3 keeps that shape but takes Owen's overall
size, 104 long x 45 wide x 73 tall: much taller and a little narrower than v2's 106 x 51 x 54. v4:
the 45 is the waist, mid-length, where the toy is narrowest; it widens toward both ends. v5: Owen's
better figures, 50 at the waist and 53 at the widest; v6: 53 toward both ends.

## Dimensions

| | Value | Source |
|---|---|---|
| Length | 104 mm | Owen |
| Height at the back | 73 mm | Owen |
| Width at the waist, mid-length | 50 mm | Owen |
| Width toward both ends | 53 mm | Owen |
| Opening | 33 mm | Lovense (dimensioned render) |
| Fit range | 28 to 52 mm diameter | Lovense FAQ |
| Height at the front | 64 mm | estimate (v2's front to back ratio) |
| Mouth | 9 mm between the lips at mid-height, 18 mm at the top, 2.5 mm off centre | estimate |
| Cavity | 35 mm at the back, 33 mm at the front | estimate, from the opening |
| Side wall at the cavity | 9 mm at the back | from the model |
| Floor under the ring pad | 28 mm | from the model (cavity centre kept at 62% of the height) |
| Volume | 191 cm³ | from the model |

Every estimate is a constant at the top of `gush2_device_v6_current.py`. Still worth measuring: the
front height, the mouth, and how high the opening sits (the floor under it is a guess, and at 73 mm
tall it is thick).

## Fit against the holder

gush-holder v16 is built for v6: its channel is the lower half of this section plus clearance, its
width following this outline (1 mm per side at the waist, 2 at the ends), and its stopper is the rock's
edge, about 30 mm tall in the middle (32 by `STOPPER_H`, cut lower by the rock). Its build places this STL in the channel and prints the overlap (`CLASH_mm3`, 12.9 mm³: the
surface smoothing nudges the rims in by under a
millimetre). Earlier holders: v9 had a 45 waist, v8 a straight 45 mm, v7 a round 54 mm tube.

## Files

- `gush2_device_v6_current.py`: the build script. From the repo root:
  `blender -b --python hardware/gush2-device/gush2_device_v6_current.py -- hardware/gush2-device/gush2_device_v6_current`
- `gush2_device_v6_current.stl`: the body only. Y along the length (back at -Y), X across, Z up
  with the mouth at the top and the button face on z = 0.
- `gush2_device_v6_current.blend`: body plus coloured pad, button and pins.
- `render_device.py`: shaded renders (`_three_quarter`, `_side`, `_front_end`).
- `versions/`: v1 (closed block), v2 (the render's 106 x 54 size), v3 (45 as the overall width), v4 (45 as the waist), v5 (52 at the front).

Build notes: `H_BACK` is 73.4, not 73.5: at 73.5 the exact boolean emptied the body at the pad-ring
cut (a coincident face). The lip round is off (`LIP_ROUND = 0`): every way of rounding the lips left ragged
streaks where they cross the dip cut. The ribs are flat-topped arcs that stop below the lips; full
rings cut through the lips and broke the mesh.

The source pictures are Lovense's and are not kept in the repo:
https://www.lovense.com/gush-2-motion-remote-controlled-penis-vibrator and the user manual at
https://cdn.lovense.com/UploadFiles/web/productpage/gush2motion/Gush_2_motion_User_Manual.pdf
