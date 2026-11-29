# Gush 2 holder

A 3D-printed stand that holds the Lovense Gush 2 (the BLE toy android-v2 drives, see
[LOVENSE.md](../../android-v2/docs/LOVENSE.md)) so it can be used hands-free on a bed or lap. Printed
on a Bambu Lab X1C, 0.4 mm nozzle.

The layout follows the 3D-printing repo's convention (`W:\dev\3D-printing`): the current model is
`gush_holder_vN_current.*` (`.py` build script, `.stl`, and the `.blend` the script writes), older
versions are in `versions/` as `gush_holder_vN.*`, and `CHANGELOG.md` says what changed and why. To
make a new version, copy the current files into `versions/` without `_current`, `git mv` them to the
new number, change the constants, rebuild, check the geometry, and add the changelog entry.

## Current: v2 (not printed)

Styled after the Handy holder ([../handy-holder/](../handy-holder/)): a D-shaped loaf with a
straight-walled channel. The Gush 2 lies tilted 30° in a half-round pocket, closed end down at the
back against a domed back stop, opening end rising out of the front. The walls above its axis are
straight, so it lifts straight out. The base under the channel is solid (v1's strap slot was
dropped).

Measured from the STL with `W:\dev\3D-printing\tools\stl_check.py`:

| | |
|---|---|
| Overall | 124 x 72.7 x 68.0 mm (X across, Y front to back, Z up) |
| Channel | 56.0 mm wide at every height (pod 54 + 1 mm per side), floor sloping 30° |
| Pocket floor | lowest point 14 mm above the bed, under the domed back |
| Back stop | 6.7 mm thick at 30 mm height |
| Cheek tops | flat at 68 mm, 7.7 mm wide beside the channel |
| Pod overhang | about 31 mm of the pod's length sticks out past the front face |

**The fit is a guess.** It was built from the spec sheet only (106 x 54 mm, 33 mm opening), read as
an egg-shaped pod 54 mm across with the opening on one end. Before printing for real, measure the
pod with calipers (widest diameter, length, round or oval in section) and set `POD_D` / `POD_L` at
the top of the script.

Print as exported, flat side down. No supports: the channel walls are vertical and the outside
leans in. PLA or PETG, 3 walls, 15% gyroid (369 cm³ solid, a bulky part, not a lever).

Rebuild from the repo root (Blender 5.1):

```sh
blender -b --python hardware/gush-holder/gush_holder_v2_current.py -- hardware/gush-holder/gush_holder_v2_current
```

The script prints `NONMANIFOLD` (should be 0) and a `STEP` line per boolean. The `.blend` also holds
a hidden stand-in of the pod (`GushStandIn`) to check the fit; it is not exported.

## Fresh design: concepts

[concepts/](concepts/) has four rough alternatives (upright cup, adjustable angle, lap saddle, ring
on a post) to compare before one becomes the next version. See its README and
[gush_concepts.png](concepts/gush_concepts.png).
