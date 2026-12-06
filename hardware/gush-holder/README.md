# Gush 2 holder

A 3D-printed stand that holds the Lovense Gush 2 (the BLE toy android-v2 drives, see
[LOVENSE.md](../../android-v2/docs/LOVENSE.md)) so it can be used hands-free on a bed or lap. Printed
on a Bambu Lab X1C, 0.4 mm nozzle.

The layout follows the 3D-printing repo's convention (`W:\dev\3D-printing`): the current model is
`gush_holder_vN_current.*` (`.py` build script, `.stl`, and the `.blend` the script writes), older
versions are in `versions/` as `gush_holder_vN.*`, and `CHANGELOG.md` says what changed and why. To
make a new version, copy the current files into `versions/` without `_current`, `git mv` them to the
new number, change the constants, rebuild, check the geometry, and add the changelog entry.

## Current: v10 (not printed)

![v10](gush_holder_v10_iso.png)

v7's sculptural low-poly rock (references in [REFERENCES.md](REFERENCES.md); `SEED` picks the rock),
refitted to the Gush 2 at Owen's size: 104 long, 73 tall, 50 wide at its waist (mid-length), 53 at
its widest (toward the back). The toy is not a round tube
(v7 assumed 54 mm round) but an upright oval: an open silicone shell, bore 33 mm, mouth along the top
(see [../gush2-device/](../gush2-device/)). It lies mouth up, back end (the tall end) down a 30° ramp,
in a smooth U channel shaped like the lower half of its section, whose width follows the toy's
outline (hugging the waist, a little looser at the ends), and rests on a U-shaped stopper at the
low end, 32 mm tall from the channel floor to the bottom of its notch (a 42 mm round hole through
the lip; the arms beside it reach the toy's mid-height); the high end stands clear of the rock. The walls are straight
above the axis, so the toy lifts straight out. Cut edges are rounded 1 mm; the hole rims and the
bed edges stay crisp.

Measured from the STL with `W:\dev\3D-printing\tools\stl_check.py`:

| | |
|---|---|
| Overall | 132.0 x 128.8 x 85.3 mm (X across, Y up the ramp, Z up) |
| Channel | 52 mm wide at the waist (toy 50 + 1 mm per side), 57 at the back and 56 at the front (toy 53 and 52 + 2 per side); floor 37.5 mm below the axis, sloping 30° |
| Stopper | 5 mm thick, 32 mm tall at the notch (`STOPPER_H`), arms 38.5 mm; its edges are not rounded |
| Walls | about 36 mm at mid height across the low end |
| Toy | section centre 48 mm above the bed at the low end, 101 mm at the high end |
| Fit | the device model sits in it with 0.1 mm³ of overlap (`CLASH_mm3`, tessellation) |

**The fit is only as good as the device model.** 104 long, 73 tall, 50 at the waist, 53 widest and
the 32 mm stopper are Owen's figures; the front width (52), the front height and the mouth are
estimates in [../gush2-device/](../gush2-device/).

Print as exported, flat side down. No supports: the channel walls are vertical, the lip and hole
are open on top, and the rock's lowest facets lean out only about 9°. PLA or PETG, 3 walls, 10 to
15% gyroid (590 cm³ solid, a bulky part, not a lever).

Rebuild from the repo root (Blender 5.1):

```sh
blender -b --python hardware/gush-holder/gush_holder_v10_current.py -- hardware/gush-holder/gush_holder_v10_current
```

The script prints `NONMANIFOLD` (should be 0), a `STEP` line per boolean and `CLASH_mm3`. The
`.blend` also holds a hidden stand-in (`GushStandIn`), the device model's STL placed in the channel;
it is not exported. For shaded renders:

```sh
blender -b hardware/gush-holder/gush_holder_v10_current.blend --python hardware/gush-holder/render_shaded.py -- W:/dev/handy/hardware/gush-holder/gush_holder_v10
```

## Fresh design: concepts

[concepts/](concepts/) has four rough alternatives (upright cup, adjustable angle, lap saddle, ring
on a post) to compare before one becomes the next version. They model the toy with one closed end, which it does not have (it is open at both ends). See its README and
[gush_concepts.png](concepts/gush_concepts.png).
