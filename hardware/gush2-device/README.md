# Lovense Gush 2: device model

A reference model of the Gush 2 itself, the BLE toy android-v2 drives (see
[LOVENSE.md](../../android-v2/docs/LOVENSE.md)). Use it to check holder fits
([../gush-holder/](../gush-holder/)) and to show the device in renders. It is not meant for printing.

![front](gush2_device_v1_front.png)

## Shape

From Lovense's product renders and the Gush 2 Motion user manual (same body as the Gush 2):

- A soft silicone body, waisted along its length (wider at both ends), with a squarish rounded
  cross-section (a superellipse, exponent 3.2) and rounded rims round both end faces.
- A tunnel along the full length, **open at both ends**, with a flared mouth and textured rings just
  inside each opening.
- On the front face: a long stadium-shaped window holding the oscillating pad (with the LOVENSE
  logo, not modelled), a round power button with its LED near one end, and two magnetic charging
  pins at the other end of the window. CE and WEEE marks below them (not modelled).
- Two removable elastic bands (not modelled) loop round the body to set the fit (28 to 52 mm).

## Dimensions

| | Value | Source |
|---|---|---|
| Length | 106 mm | spec sheet |
| Width at the ends | 54 mm | spec sheet |
| Opening | 33 mm | spec sheet |
| Fit range | 28 to 52 mm diameter | Lovense FAQ |
| Width at the waist | 49 mm | estimate, from the front render |
| Thickness (front to back) | 50 mm | estimate; not published. Measure it |
| Pad window | 68 x 21 mm, 1.6 mm deep | estimate |
| Power button | 8 mm, 14 mm from its end | estimate |
| Volume | 144 cm³ | from the model; at silicone's density plus the motor and battery this is in line with the published 195 g |

All estimates are constants at the top of `gush2_device_v1_current.py`. A caliper reading of the
thickness, the waist width and the corner shape would make the model, and every holder fit
checked against it, much more trustworthy.

## Files

- `gush2_device_v1_current.py`: the build script. From the repo root:
  `blender -b --python hardware/gush2-device/gush2_device_v1_current.py -- hardware/gush2-device/gush2_device_v1_current`
- `gush2_device_v1_current.stl`: the body only (what a holder must fit). Y along the tunnel,
  X across, Z through the thickness with the front face up, centred on the origin.
- `gush2_device_v1_current.blend`: body plus coloured pad, button and pins.
- `render_device.py`: shaded renders, `gush2_device_v1_front.png` and `gush2_device_v1_end.png`.

The source pictures are Lovense's and are not kept in the repo:
https://www.lovense.com/gush-2-motion-remote-controlled-penis-vibrator and the user manual at
https://cdn.lovense.com/UploadFiles/web/productpage/gush2motion/Gush_2_motion_User_Manual.pdf

## Fit against the holder

With these estimates the body's corners reach 29.7 mm from the tunnel axis at the flared ends
(28.2 mm at the waist). The gush-holder v7 channel is a round U of 28 mm radius, so **the device as
modelled does not fit v7**; the channel needs the device's squarish section (plus clearance), not a
circle.
