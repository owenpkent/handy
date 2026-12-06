# Gush 2 holder

A 3D-printed stand that holds the Lovense Gush 2 (the BLE toy android-v2 drives, see
[LOVENSE.md](../../android-v2/docs/LOVENSE.md)) so it can be used hands-free on a bed or lap. Printed
on a Bambu Lab X1C, 0.4 mm nozzle.

The layout follows the 3D-printing repo's convention (`W:\dev\3D-printing`): the current model is
`gush_holder_vN_current.*` (`.py` build script, `.stl`, and the `.blend` the script writes), older
versions are in `versions/` as `gush_holder_vN.*`, and `CHANGELOG.md` says what changed and why. To
make a new version, copy the current files into `versions/` without `_current`, `git mv` them to the
new number, change the constants, rebuild, check the geometry, and add the changelog entry.

## Current: v9 (not printed)

![v9](gush_holder_v9_iso.png)

v7's sculptural low-poly rock (references in [REFERENCES.md](REFERENCES.md); `SEED` picks the rock),
refitted to the Gush 2 at Owen's size: 104 long, 73 tall, 45 wide at its waist (mid-length), wider
toward both ends. The toy is not a round tube
(v7 assumed 54 mm round) but an upright oval: an open silicone shell, bore 33 mm, mouth along the top
(see [../gush2-device/](../gush2-device/)). It lies mouth up, back end (the tall end) down a 30° ramp,
in a smooth U channel shaped like the lower half of its section, whose width follows the toy's
outline (hugging the waist, a little looser at the ends), and rests on a U-shaped lip at the
low end. A 42 mm hole through the lip, centred on the bore (which sits 9 mm above the section's
middle), keeps the low opening clear; the high end stands clear of the rock. The walls are straight
above the axis, so the toy lifts straight out. Cut edges are rounded 1 mm; the hole rims and the
bed edges stay crisp.

Measured from the STL with `W:\dev\3D-printing\tools\stl_check.py`:

| | |
|---|---|
| Overall | 132.0 x 128.5 x 86.3 mm (X across, Y up the ramp, Z up) |
| Channel | 47.0 mm wide at the waist (toy 45 + 1 mm per side), 52 mm at both ends (toy 48 to 50, estimated, + 2 per side); floor 37.5 mm below the axis, sloping 30° |
| Lip | 5 mm thick; 24 mm of rim under the toy's back end; 42 mm round hole on the bore |
| Walls | about 36 mm at mid height across the low end |
| Toy | section centre 48 mm above the bed at the low end, 101 mm at the high end |
| Fit | the device model sits in it with 0.1 mm³ of overlap (`CLASH_mm3`, tessellation) |

**The fit is only as good as the device model.** 104 long, 73 tall and 45 at the waist are Owen's
figures; the end widths (50 back, 48 front), the front height,
the mouth and the bore height are estimates in [../gush2-device/](../gush2-device/). Check the bore
height on the real toy before printing (it sets `BORE_UP_LOW`, the lip hole's centre).

Print as exported, flat side down. No supports: the channel walls are vertical, the lip and hole
are open on top, and the rock's lowest facets lean out only about 9°. PLA or PETG, 3 walls, 10 to
15% gyroid (600 cm³ solid, a bulky part, not a lever).

Rebuild from the repo root (Blender 5.1):

```sh
blender -b --python hardware/gush-holder/gush_holder_v9_current.py -- hardware/gush-holder/gush_holder_v9_current
```

The script prints `NONMANIFOLD` (should be 0), a `STEP` line per boolean and `CLASH_mm3`. The
`.blend` also holds a hidden stand-in (`GushStandIn`), the device model's STL placed in the channel;
it is not exported. For shaded renders:

```sh
blender -b hardware/gush-holder/gush_holder_v9_current.blend --python hardware/gush-holder/render_shaded.py -- W:/dev/handy/hardware/gush-holder/gush_holder_v9
```

## Fresh design: concepts

[concepts/](concepts/) has four rough alternatives (upright cup, adjustable angle, lap saddle, ring
on a post) to compare before one becomes the next version. They model the toy with one closed end, which it does not have (it is open at both ends). See its README and
[gush_concepts.png](concepts/gush_concepts.png).
