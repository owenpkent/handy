# Gush 2 holder

This stand holds the [Lovense Gush 2](../../android-v2/docs/LOVENSE.md) for hands-free use
on a bed or lap. **v23 is ready for a first test print.** The mesh and model fit have been
checked. Fit with the real device is still untested.

[Holder STL](gush_holder_v23_current.stl) · [Blender file](gush_holder_v23_current.blend) ·
[Build script](gush_holder_v23_current.py) · [First print and fit check](#first-print-and-fit-check)

## Current model, v23

![v23 with the Gush 2 stand-in](gush_holder_v23_iso.png)

[Side](gush_holder_v23_side.png) · [Low end](gush_holder_v23_low_end.png) ·
[Bare stopper](gush_holder_v23_stopper.png) · [Centre cutaway](gush_holder_v23_section.png)

v23 starts from [v13](versions/gush_holder_v13.py). The toy sits **23 mm closer to the low edge
and 9 mm lower**. The rock uses the same rings, seed, facets and pebble finish as v13. The
[side view of v13](versions/gush_holder_v13_side.png) shows the difference in placement.

The stopper is the rock left at the low end. One continuous cut shapes the channel, rises up
the end of the toy and rolls over the crest on a 10 mm radius. In plan, the contact face
curves into each wall on a 15 mm radius. The [cutaway](gush_holder_v23_section.png) shows the
round where the toy meets the top. The channel runs out through the high side to keep that
end clear.

The [v6 device model](../gush2-device/) is 104 mm long, 73 mm high at the back and 50 mm
wide at the waist, widening to 53 mm toward both ends. The channel follows the lower half
of its oval section. The walls run straight up above the axis so the toy can lift out.
The model estimates the end rounds, front height and opening position.

## Dimensions and mesh checks

| Feature | v23 |
|---|---|
| Overall | 130.7 × 127.5 × 83.7 mm (X across, Y along the base, Z up) |
| Channel | 52 mm wide at the waist, 57 mm at full width, floor 37.5 mm below the axis |
| Stopper | 31.96 mm high at the centre, measured perpendicular to the ramp |
| Rock beyond the toy | 21.6 mm along the axis at 15 mm up the end face (v13 had 47.8 mm), 16.1 mm at 25 mm up, 12.6 mm at 28 mm up |
| Walls | 19.7 and 21.6 mm thick at axis height halfway along the toy |
| Floor | 7 mm above the bed at the low end by design, 13.9 mm thick perpendicular to the ramp 10 mm up the channel |
| Mesh | One closed shell, 76,884 triangles, 569 cm³ solid volume, no non-manifold edges or self-intersections |

## First print and fit check

1. Load the [v23 holder STL](gush_holder_v23_current.stl) in millimetres, flat side down.
   Check that the slicer shows one part about 130.7 × 127.5 × 83.7 mm. The separate Gush 2
   STL is a reference for Blender.
2. On a Bambu Lab X1C with a 0.4 mm nozzle, start with PLA or PETG, 0.2 mm layers,
   3 walls and 10 to 15% gyroid infill. Try without supports or a brim. The base covers
   about 105 cm² and has a 0.4 mm chamfer. Above it, only 1.2 mm² of isolated downward-facing
   triangles exceed 45°.
3. Place the Gush 2 mouth up, with the taller end down the 30° ramp. Compare the
   [low-end view](gush_holder_v23_low_end.png) and [cutaway](gush_holder_v23_section.png).
   Check that it rests on the channel floor against the rounded stopper, both openings
   stay clear and the toy lifts straight out without catching.
4. Record the material, slicer settings and fit in the [v23 changelog entry](CHANGELOG.md).
   If the toy rocks, binds or leaves a gap at the stopper, note where and by how much.

## Rebuild and check

Run from the repo root in PowerShell with Blender 5.1 installed. The build reads the
[v6 reference STL](../gush2-device/gush2_device_v6_current.stl) and writes the current
`.blend` and holder-only `.stl`. For a draft, change the output prefix after `--`.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe' -b -t 16 --python-exit-code 1 --python hardware/gush-holder/gush_holder_v23_current.py -- hardware/gush-holder/gush_holder_v23_current
```

The [build script](gush_holder_v23_current.py) sets the placement with `EDGE_SHIFT` and `DROP`
and the two curves with `ROLL_R` and `WRAP_R`. The build stops before export on a
non-manifold edge, a self-intersection or a non-positive volume. Check the fit readings
separately when changing the geometry.

| Build output | v23 result |
|---|---|
| `NONMANIFOLD`, `SELF_INTERSECTIONS` | Both zero on the finished holder |
| `STOPPER_TOP_mm` | 31.96 mm after smoothing, from a design height of 32.1 mm |
| `THICK stopper` | 22.66, 21.64, 16.13 and 12.63 mm at 5, 15, 25 and 28 mm above the floor |
| `CLASH_mm3` | 11.6 mm³ of overlap at v13's nominal floor position because smoothing raises the floor slightly |
| `SEATED_INTERSECTIONS` | Zero with the hidden `GushStandIn` raised 0.065 mm perpendicular to the ramp and offset 0.001 mm along the axis to avoid coincident faces |

Render the five views from the same directory. The cutaway uses temporary copies of the
meshes, so the saved Blender file retains the full holder and the hidden device.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe' -b -t 16 hardware/gush-holder/gush_holder_v23_current.blend --python-exit-code 1 --python hardware/gush-holder/render_shaded.py -- "$PWD/hardware/gush-holder/gush_holder_v23"
```

## Version history

The [changelog](CHANGELOG.md) records the design decisions and measurements for each
version. The current build uses `gush_holder_vN_current` for the script, Blender file and
STL. Renders use `gush_holder_vN_<view>.png`.

For a new version, archive the previous files in [versions/](versions/) without `_current`.
Copy the chosen starting script to the new version number in this folder, rebuild, check
the mesh and fit, regenerate the views and update the changelog and current links.

The [four early concepts](concepts/) used a simplified toy with a closed end. The Gush 2
is open at both ends. Keep those [sketches](concepts/gush_concepts.png) for comparison.
