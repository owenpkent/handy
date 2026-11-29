# Lovense Gush 2: device model

A reference model of the Gush 2 itself, the BLE toy android-v2 drives (see
[LOVENSE.md](../../android-v2/docs/LOVENSE.md)). Use it to check holder fits
([../gush-holder/](../gush-holder/)) and to show the device in renders. It is not meant for printing.

![three quarter](gush2_device_v2_three_quarter.png)

## Shape (v2)

The Gush 2 is an **open shell of soft silicone**, like a seashell: a thick C in section whose two
wings curl up and nearly meet, leaving a mouth along the top. It is open at both ends, ribbed
inside, with a pad of concentric rings on the inner floor near the rounded back. It is tallest at
the back and a little lower at the front. On the outside of the floor, the face it rests on, are
the pad window (with the LOVENSE logo, not modelled), the power button with its LED, and the two
magnetic charging pins. Two removable elastic bands (not modelled) loop round it to set the fit.

v1 (in `versions/`) modelled it as a closed block with a tunnel. That was wrong; Owen's picture of
Lovense's dimensioned render showed the real shape.

## Dimensions

| | Value | Source |
|---|---|---|
| Length | 106 mm | Lovense (dimensioned render) |
| Height at the back | 54 mm | Lovense (dimensioned render) |
| Opening | 33 mm | Lovense (dimensioned render) |
| Fit range | 28 to 52 mm diameter | Lovense FAQ |
| Height at the front | 47 mm | estimate |
| Width across | 50.6 mm at the back, 47 mm at the front, a 3 mm waist mid-length | estimate |
| Mouth | 9 mm between the lips at mid-height, 18 mm at the top, 2.5 mm off centre | estimate |
| Cavity | 35 mm at the back, 33 mm at the front | estimate, from the opening |
| Floor under the ring pad | 16 mm | estimate |
| Volume | 108 cm³ | from the model |

Every estimate is a constant at the top of `gush2_device_v2_current.py`. Caliper readings of the
width, the front height and the mouth would make it, and every holder checked against it, far more
trustworthy.

## Fit against the holder

The farthest point of the body's section from its centre is 28.4 mm at the back and 25.5 mm at the
front. The gush-holder v7 channel is a round U of 28 mm radius, so with these estimates the back is
about 0.4 mm tight (the silicone is soft) and the front has room.

## Files

- `gush2_device_v2_current.py`: the build script. From the repo root:
  `blender -b --python hardware/gush2-device/gush2_device_v2_current.py -- hardware/gush2-device/gush2_device_v2_current`
- `gush2_device_v2_current.stl`: the body only. Y along the length (back at -Y), X across, Z up
  with the mouth at the top and the button face on z = 0.
- `gush2_device_v2_current.blend`: body plus coloured pad, button and pins.
- `render_device.py`: shaded renders (`_three_quarter`, `_side`, `_front_end`).

Build notes: the lip round is off (`LIP_ROUND = 0`): every way of rounding the lips left ragged
streaks where they cross the dip cut. The ribs are flat-topped arcs that stop below the lips; full
rings cut through the lips and broke the mesh.

The source pictures are Lovense's and are not kept in the repo:
https://www.lovense.com/gush-2-motion-remote-controlled-penis-vibrator and the user manual at
https://cdn.lovense.com/UploadFiles/web/productpage/gush2motion/Gush_2_motion_User_Manual.pdf
