# Gush 2 holder

A 3D-printed stand that holds the Lovense Gush 2 (the BLE toy android-v2 drives, see
[LOVENSE.md](../../android-v2/docs/LOVENSE.md)) so it can be used hands-free on a bed or lap. Printed
on a Bambu Lab X1C, 0.4 mm nozzle.

The layout follows the 3D-printing repo's convention (`W:\dev\3D-printing`): the current model is
`gush_holder_vN_current.*` (`.py` build script, `.stl`, and the `.blend` the script writes), older
versions are in `versions/` as `gush_holder_vN.*`, and `CHANGELOG.md` says what changed and why. To
make a new version, copy the current files into `versions/` without `_current`, `git mv` them to the
new number, change the constants, rebuild, check the geometry, and add the changelog entry.

## Current: v4 (not printed)

The Handy holder's form and size ([../handy-holder/](../handy-holder/)): a rounded D-shaped loaf
with a straight-walled channel along its length, floor sloping 30°, rising to a solid hump at the
high end. The Gush 2 is a tube, **open at both ends** (54 mm outside, 33 mm bore). It lies in the
channel pointing down the ramp and rests on a U-shaped lip at the low end, which gravity holds it
against. A 42 mm hole runs along the axis through the lip and through the hump, so both open ends
stay clear. The channel walls are straight above the axis, so the tube lifts straight out.
[gush_holder_v4_vs_handy.png](gush_holder_v4_vs_handy.png) shows it beside the Handy holder.

Measured from the STL with `W:\dev\3D-printing\tools\stl_check.py`:

| | |
|---|---|
| Overall | 130.0 x 129.0 x 80.7 mm (X across, Y up the ramp, Z up); the Handy holder is 130 x 129 x 81 |
| Channel | 56.0 mm wide (tube 54 + 1 mm per side), floor sloping 30°, open through the low end face |
| Lip | U-shaped, 4.8 mm thick, 6 mm of rim under the tube (radius 21 to 27) |
| End holes | 42 mm along the axis through the lip and the hump: 4.5 mm clear all round the 33 mm bore |
| Hump | 17.6 mm deep past the tube's high end |
| Tube | axis 40 mm above the bed at the low end, 94 mm at the high end; its top stands above the loaf |

**The fit is a guess.** It was built from the spec sheet (106 mm long, 54 mm across, 33 mm opening)
and from Owen's note that the toy is open at both ends. Before printing for real, measure the tube
with calipers (outside diameter, bore, length, round or oval in section) and set `POD_D`,
`OPENING_D` and `POD_L` at the top of the script.
Print as exported, flat side down. No supports: the channel walls are vertical, the lip and end holes are open on top, and the outside
leans in. PLA or PETG, 3 walls, 10 to 15% gyroid (815 cm³ solid, a bulky part, not a lever; the Handy holder is the same size).

Rebuild from the repo root (Blender 5.1):

```sh
blender -b --python hardware/gush-holder/gush_holder_v4_current.py -- hardware/gush-holder/gush_holder_v4_current
```

The script prints `NONMANIFOLD` (should be 0) and a `STEP` line per boolean. The `.blend` also holds
a hidden stand-in of the pod (`GushStandIn`) to check the fit; it is not exported.

## Fresh design: concepts

[concepts/](concepts/) has four rough alternatives (upright cup, adjustable angle, lap saddle, ring
on a post) to compare before one becomes the next version. They model the toy with one closed end, which it does not have (it is open at both ends). See its README and
[gush_concepts.png](concepts/gush_concepts.png).
