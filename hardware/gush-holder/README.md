# Gush 2 holder

A 3D-printed stand that holds the Lovense Gush 2 (the BLE toy android-v2 drives, see
[LOVENSE.md](../../android-v2/docs/LOVENSE.md)) so it can be used hands-free on a bed or lap. Printed
on a Bambu Lab X1C, 0.4 mm nozzle.

The layout follows the 3D-printing repo's convention (`W:\dev\3D-printing`): the current model is
`gush_holder_vN_current.*` (`.py` build script, `.stl`, and the `.blend` the script writes), older
versions are in `versions/` as `gush_holder_vN.*`, and `CHANGELOG.md` says what changed and why. To
make a new version, copy the current files into `versions/` without `_current`, `git mv` them to the
new number, change the constants, rebuild, check the geometry, and add the changelog entry.

## Current: v21 (ready to print, not yet printed)

![v21](gush_holder_v21_iso.png)

Views: [three-quarter](gush_holder_v21_iso.png), [side](gush_holder_v21_side.png), [low end close-up](gush_holder_v21_low_end.png).

v13's rock, unchanged, with the toy near its low edge (Owen: rest the toy closer to the edge, keep the
rock's shape). The toy, channel and stopper slide 20 mm down the 30° ramp (`SLIDE`, the most before
the floor nears the bed: its lowest point is 3.5 mm up) and 10 mm level toward the edge (`LEVEL`). In
v13 the toy's low end had 40 to 48 mm of rock beyond it; now the rock there is trimmed 20 mm above
the channel floor (`STOPPER_ROCK_TOP`) and the stopper is its own piece, shaped like a lower lip:
12 mm thick along the axis (`STOPPER_T`), 30 mm tall at the middle (`STOPPER_TOP`), its top arcing
8 mm lower toward the walls (`STOPPER_DROP`), every edge rounded 6 mm (`STOPPER_R`), and its outer
side sloping down and out to the bed (`STOPPER_APRON` 8 mm, `STOPPER_FLARE` 4 mm wider each side). The channel runs straight out through
the rock's high side (`CHANNEL_RUNOUT`), so there is no hump hole. History: v14 slimmed the side
walls and v15 cut the rock flat (both the wrong fix); v16 moved the toy 15 mm level and looked sharp
and mangled (a crumpled stopper peak, a notch at the high end); v17 cleaned that up with a 24 mm
stopper; v18 moves the toy 5 mm back from the edge for a 30 mm stopper; v19 smooths the low end (Owen: rough,
"almost mouth like", and he likes the mouth look): every edge there now gets the same 2 mm round as
the rest, plus 200 extra smoothing passes on the first 25 mm along the axis; v20 replaces the
trimmed-rock stopper, whose square inner top corner looked like a hook from the side (Owen: "this
part needs work"), with a rounded block; v21 shapes that block into a lip that grows out of the rock (Owen: "should
look organic"). All are in `versions/`.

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
| Overall | 130.7 x 130.4 x 83.8 mm (X across, Y up the ramp, Z up) |
| Channel | 52 mm wide at the waist (toy 50 + 1 mm per side), 57 at both ends (toy 53 + 2 per side); floor 37.5 mm below the axis, sloping 30° |
| Stopper | a lip 12 mm thick, 30 mm above the channel floor at the middle (`STOPPER_TOP`; the toy's thick floor under its bore is 28 mm in the device model), 22 at the walls, R6 edges, apron to the bed, on rock trimmed at 20 mm; along the axis 21 mm thick at 5 mm up, 23 at 15, 13 at 25, 8 at 28 (v13: 40 to 48) |
| Walls | 19 to 22 mm thick at the toy's axis height mid-length; near the low end the rock is below the axis, so only the floor and stopper hold it there |
| Toy | section centre 38.5 mm above the bed at the low end, 91 mm at the high end; floor 3.5 mm above the bed at its lowest |
| Fit | the device model sits in it with 11.6 mm³ of overlap (`CLASH_mm3`; the smoothing nudges the rims in by under a millimetre, against soft silicone) |

**The fit is only as good as the device model.** 104 long, 73 tall, 50 at the waist, 53 at both ends
and the 32 mm stopper are Owen's figures; the front height and the mouth are estimates in [../gush2-device/](../gush2-device/).

Print as exported, flat side down (the bed face is 110 cm², flat at z = 0). **No supports**: apart
from the 0.4 mm bed chamfer, no surface faces down steeper than 45° (checked on the STL: 1.4 mm² of decimation specks in all). PLA or
PETG, 0.2 mm layers, 3 walls, 10 to 15% gyroid: it is 569 cm³ solid, a bulky part, so sparse infill keeps it
to roughly 200 to 250 g. A brim is not needed. The STL is about 77k
triangles (3.8 MB), from the remesh.

Rebuild from the repo root (Blender 5.1):

```sh
blender -b --python hardware/gush-holder/gush_holder_v21_current.py -- hardware/gush-holder/gush_holder_v21_current
```

The script prints `NONMANIFOLD` (should be 0), a `STEP` line per boolean, `CLASH_mm3`, and `THICK`
lines (wall and floor thickness by ray casts). With `DRAFT=1` set it skips the rounds, remesh and
smoothing (the slow part, several minutes) for a quick check of the shape's numbers; write a draft
to a scratch path, not over the current files. To check for
stray sheets, count surface crossings on vertical lines through the STL: an odd count is a sheet. The
`.blend` also holds a hidden stand-in (`GushStandIn`), the device model's STL placed in the channel;
it is not exported. For shaded renders:

```sh
blender -b hardware/gush-holder/gush_holder_v21_current.blend --python hardware/gush-holder/render_shaded.py -- W:/dev/handy/hardware/gush-holder/gush_holder_v21
```

## Fresh design: concepts

[concepts/](concepts/) has four rough alternatives (upright cup, adjustable angle, lap saddle, ring
on a post) to compare before one becomes the next version. They model the toy with one closed end, which it does not have (it is open at both ends). See its README and
[gush_concepts.png](concepts/gush_concepts.png).
