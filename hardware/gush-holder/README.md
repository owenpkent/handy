# Gush 2 holder

A 3D-printed stand that holds the Lovense Gush 2 (the BLE toy android-v2 drives, see
[LOVENSE.md](../../android-v2/docs/LOVENSE.md)) so it can be used hands-free on a bed or lap. Printed
on a Bambu Lab X1C, 0.4 mm nozzle.

The layout follows the 3D-printing repo's convention (`W:\dev\3D-printing`): the current model is
`gush_holder_vN_current.*` (`.py` build script, `.stl`, and the `.blend` the script writes), older
versions are in `versions/` as `gush_holder_vN.*`, and `CHANGELOG.md` says what changed and why. To
make a new version, copy the current files into `versions/` without `_current`, `git mv` them to the
new number, change the constants, rebuild, check the geometry, and add the changelog entry.

## Current: v3 (not printed)

The Handy holder's form and size ([../handy-holder/](../handy-holder/)): a rounded D-shaped loaf
with a straight-walled channel along its whole length, floor sloping 30°. The Gush 2 lies in a
half-round pocket in the channel, closed end low against a domed stop backed by a solid block,
opening end high and flush with the far end face. The walls above its axis are straight, so it
lifts straight out. [gush_holder_v3_vs_handy.png](gush_holder_v3_vs_handy.png) shows it beside the
Handy holder.

Measured from the STL with `W:\dev\3D-printing\tools\stl_check.py`:

| | |
|---|---|
| Overall | 130.0 x 129.0 x 81.0 mm (X across, Y along the channel, Z up); the Handy holder is 130 x 129 x 81 |
| Channel | 56.0 mm wide (pod 54 + 1 mm per side), floor sloping 30° |
| Pocket floor | lowest point 10 mm above the bed, under the domed closed end |
| Behind the stop | solid block 33.5 mm deep at 30 mm height |
| Cheeks | follow the curve up to the channel at 73 mm; 4.7 mm thick at 70 mm |
| Pod | fully inside the length; only the rim of its opening end rises above the far end face |
**The fit is a guess.** It was built from the spec sheet only (106 x 54 mm, 33 mm opening), read as
an egg-shaped pod 54 mm across with the opening on one end. Before printing for real, measure the
pod with calipers (widest diameter, length, round or oval in section) and set `POD_D` / `POD_L` at
the top of the script.

Print as exported, flat side down. No supports: the channel walls are vertical and the outside
leans in. PLA or PETG, 3 walls, 10 to 15% gyroid (765 cm³ solid, a bulky part, not a lever; the Handy holder is the same size).

Rebuild from the repo root (Blender 5.1):

```sh
blender -b --python hardware/gush-holder/gush_holder_v3_current.py -- hardware/gush-holder/gush_holder_v3_current
```

The script prints `NONMANIFOLD` (should be 0) and a `STEP` line per boolean. The `.blend` also holds
a hidden stand-in of the pod (`GushStandIn`) to check the fit; it is not exported.

## Fresh design: concepts

[concepts/](concepts/) has four rough alternatives (upright cup, adjustable angle, lap saddle, ring
on a post) to compare before one becomes the next version. See its README and
[gush_concepts.png](concepts/gush_concepts.png).
