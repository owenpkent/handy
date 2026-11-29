# Gush 2 holder

A 3D-printed stand that holds the Lovense Gush 2 (the BLE toy android-v2 drives, see
[LOVENSE.md](../../android-v2/docs/LOVENSE.md)) so it can be used hands-free on a bed or lap. Printed
on a Bambu Lab X1C, 0.4 mm nozzle.

The layout follows the 3D-printing repo's convention (`W:\dev\3D-printing`): the current model is
`gush_holder_vN_current.*` (`.py` build script, `.stl`, and the `.blend` the script writes), older
versions are in `versions/` as `gush_holder_vN.*`, and `CHANGELOG.md` says what changed and why. To
make a new version, copy the current files into `versions/` without `_current`, `git mv` them to the
new number, change the constants, rebuild, check the geometry, and add the changelog entry.

## Current: v6 (not printed)

![v6](gush_holder_v6_iso.png)

A sculptural low-poly holder, like a cut rock (references in [REFERENCES.md](REFERENCES.md)). The
body is the convex hull of jittered points on stacked rings, so its facets are irregular triangles
that each catch the light differently; `SEED` at the top of the script picks the rock. The Gush 2 is
a tube, **open at both ends** (54 mm outside, 33 mm bore). It points down a 30° ramp in a clean
16-sided channel and rests on a U-shaped lip at the low end, which gravity holds it against. A
42 mm hole through the lip keeps the low opening clear; the high end stands clear of the rock. The
walls are straight above the axis, so the tube lifts straight out. Edges sharper than 30° are
rounded 1 mm; the end-hole rims and the bed edges stay crisp.

Measured from the STL with `W:\dev\3D-printing\tools\stl_check.py`:

| | |
|---|---|
| Overall | 132.0 x 125.8 x 84.4 mm (X across, Y up the ramp, Z up) |
| Channel | 56.0 mm across its side facets (tube 54 + 1 mm per side), floor sloping 30° |
| Lip | U-shaped, 4.8 mm thick, 6 mm of rim under the tube; 42 mm hole across the flats |
| Walls | at least 2.7 mm (the low tip), 10 to 13 mm at mid height across the low end |
| Tube | axis 40 mm above the bed at the low end, 94 mm at the high end |
**The fit is a guess.** It was built from the spec sheet (106 mm long, 54 mm across, 33 mm opening)
and from Owen's note that the toy is open at both ends. Before printing for real, measure the tube
with calipers (outside diameter, bore, length, round or oval in section) and set `POD_D`,
`OPENING_D` and `POD_L` at the top of the script.
Print as exported, flat side down. No supports: the channel walls are vertical, the lip and end holes are open on top, and the outside
leans in. PLA or PETG, 3 walls, 10 to 15% gyroid (565 cm³ solid, a bulky part, not a lever; the Handy holder is the same size).

Rebuild from the repo root (Blender 5.1):

```sh
blender -b --python hardware/gush-holder/gush_holder_v6_current.py -- hardware/gush-holder/gush_holder_v6_current
```

The script prints `NONMANIFOLD` (should be 0) and a `STEP` line per boolean. The `.blend` also holds
a hidden stand-in of the pod (`GushStandIn`) to check the fit; it is not exported. For shaded renders:

```sh
blender -b hardware/gush-holder/gush_holder_v6_current.blend --python hardware/gush-holder/render_shaded.py -- W:/dev/handy/hardware/gush-holder/gush_holder_v6
```

## Fresh design: concepts

[concepts/](concepts/) has four rough alternatives (upright cup, adjustable angle, lap saddle, ring
on a post) to compare before one becomes the next version. They model the toy with one closed end, which it does not have (it is open at both ends). See its README and
[gush_concepts.png](concepts/gush_concepts.png).
