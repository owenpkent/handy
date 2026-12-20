# Gush 2 holder

A 3D-printed stand that holds the Lovense Gush 2 (the BLE toy android-v2 drives, see
[LOVENSE.md](../../android-v2/docs/LOVENSE.md)) so it can be used hands-free on a bed or lap. Printed
on a Bambu Lab X1C, 0.4 mm nozzle.

The layout follows the 3D-printing repo's convention (`W:\dev\3D-printing`): the current model is
`gush_holder_vN_current.*` (`.py` build script, `.stl`, and the `.blend` the script writes), older
versions are in `versions/` as `gush_holder_vN.*`, and `CHANGELOG.md` says what changed and why. To
make a new version, copy the current files into `versions/` without `_current`, `git mv` them to the
new number, change the constants, rebuild, check the geometry, and add the changelog entry.

## Current: v15 (ready to print, not yet printed)

![v15](gush_holder_v15_iso.png)

Views: [three-quarter](gush_holder_v15_iso.png), [side](gush_holder_v15_side.png).

v15 is v13 with the stopper end cut flat (Owen: the stopper end was too thick and kept the toy too
far away). In v13 the "5 mm" stopper had 40 to 48 mm of rock behind it along the toy's axis; now a
plane square to the axis cuts the rock off at the stopper's outer face, so the toy's low end is
5 mm from the outside. That face leans back 30° and prints without supports. (v14 slimmed the side
walls instead, the wrong end; it is in `versions/`.)

v7's sculptural low-poly rock (references in [REFERENCES.md](REFERENCES.md); `SEED` picks the rock),
refitted to the Gush 2 at Owen's size: 104 long, 73 tall, 50 wide at its waist (mid-length), 53
toward both ends. The toy is not a round tube
(v7 assumed 54 mm round) but an upright oval: an open silicone shell, bore 33 mm, mouth along the top
(see [../gush2-device/](../gush2-device/)). It lies mouth up, back end (the tall end) down a 30° ramp,
in a smooth U channel shaped like the lower half of its section, whose width follows the toy's
outline (hugging the waist, a little looser at the ends), and rests on a U-shaped stopper at the
low end, 32 mm tall from the channel floor to the bottom of its notch (a 42 mm round hole through
the lip; the arms beside it reach the toy's mid-height); the high end stands clear of the rock. The walls are straight
above the axis, so the toy lifts straight out. Every edge sharper than 20° is rounded 2 mm (rock seams, channel rims, stopper, hole rims), the
bed edge has a 0.4 mm chamfer against elephant's foot, a voxel remesh (0.3 mm) fuses it all into
one clean solid, and 300 smoothing passes on that surface (bed kept flat) soften every edge and
corner to a pebble-like finish.

Measured from the STL with `W:\dev\3D-printing\tools\stl_check.py`:

| | |
|---|---|
| Overall | 130.7 x 109.9 x 83.9 mm (X across, Y up the ramp, Z up) |
| Channel | 52 mm wide at the waist (toy 50 + 1 mm per side), 57 at both ends (toy 53 + 2 per side); floor 37.5 mm below the axis, sloping 30° |
| Stopper | 5 mm thick along the axis, with nothing behind it (v13: 40 to 48 mm of rock), 32 mm tall at the notch (`STOPPER_H`; 31.3 at its rounded inner edge), arms 38.5 mm |
| Walls | 25 to 36 mm thick across the middle of the channel (z 30 to 60); at the toy's axis height 20 to 23 mm near the low end, 10 to 15 mid-length |
| Toy | section centre 48 mm above the bed at the low end, 101 mm at the high end |
| Fit | the device model sits in it with 3.8 mm³ of overlap (`CLASH_mm3`; the smoothing nudges the floor-to-stopper corner in) |

**The fit is only as good as the device model.** 104 long, 73 tall, 50 at the waist, 53 at both ends
and the 32 mm stopper are Owen's figures; the front height and the mouth are estimates in [../gush2-device/](../gush2-device/).

Print as exported, flat side down (the bed face is 60 cm², flat at z = 0; v13: 105, the end cut takes the rest). **No supports**: apart
from the 0.4 mm bed chamfer, no surface faces down steeper than 45° (checked on the STL). PLA or
PETG, 0.2 mm layers, 3 walls, 10 to 15% gyroid: it is 445 cm³ solid, so sparse infill keeps it to roughly
150 to 190 g. A brim is not needed. The STL is about 67k
triangles (3.4 MB), from the remesh.

Rebuild from the repo root (Blender 5.1):

```sh
blender -b --python hardware/gush-holder/gush_holder_v15_current.py -- hardware/gush-holder/gush_holder_v15_current
```

The script prints `NONMANIFOLD` (should be 0), a `STEP` line per boolean, `CLASH_mm3`, and `THICK`
lines (wall and floor thickness by ray casts). With `DRAFT=1` set it skips the rounds, remesh and
smoothing (the slow part, several minutes) for a quick check of the shape's numbers; write a draft
to a scratch path, not over the current files. To check for
stray sheets, count surface crossings on vertical lines through the STL: an odd count is a sheet. The
`.blend` also holds a hidden stand-in (`GushStandIn`), the device model's STL placed in the channel;
it is not exported. For shaded renders:

```sh
blender -b hardware/gush-holder/gush_holder_v15_current.blend --python hardware/gush-holder/render_shaded.py -- W:/dev/handy/hardware/gush-holder/gush_holder_v15
```

## Fresh design: concepts

[concepts/](concepts/) has four rough alternatives (upright cup, adjustable angle, lap saddle, ring
on a post) to compare before one becomes the next version. They model the toy with one closed end, which it does not have (it is open at both ends). See its README and
[gush_concepts.png](concepts/gush_concepts.png).
