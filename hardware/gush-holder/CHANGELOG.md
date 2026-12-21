# Gush holder changelog

## v23 (2026-12-20, not printed)

Started from `versions/gush_holder_v13.py`. Kept the rock's rings, jitter, seed, 30° slope,
0.3 mm remesh and 300 smoothing passes. Moved the toy and channel 23 mm horizontally toward
the low edge and 9 mm down. At 15 mm up the toy's end, the rock beyond it along the axis
now measures 21.6 mm, down from 47.8 mm in v13.

The stopper is still part of the rock. A single U cut sweeps along the floor, up the toy's
end and over the crest on a 10 mm radius (`ROLL_R`). The contact face wraps into each wall
on a 15 mm radius (`WRAP_R`). This keeps the two sides connected to the centre in the side
view and leaves a rounded contact in the [cutaway](gush_holder_v23_section.png). At the high
end the U continues out through the rock. The first draft had a tiny fold where the outer
arc ended. Extending the arc through 150° carries it past the rock, and the build now checks
for self-intersections before export.

The finished stopper reaches 31.96 mm in the middle. All 45 axial sections at 1 mm intervals
from x = -22 to +22 mm have a single crest. The STL is one closed shell, 130.71 × 127.48 ×
83.68 mm, 568.6 cm³, 76,884 triangles, zero non-manifold edges and zero self-intersections.
The outside vertices beyond 36 mm either side of centre are within 0.06 mm of the v13 surface
in both directions. The bed face is about 105 cm², with 1.2 mm² of isolated overhangs steeper
than 45° above the chamfer.

The v6 stand-in overlaps the smoothed floor by 11.6 mm³ at the nominal placement. It clears
the finished mesh at 0.065 mm up from that floor and 0.001 mm away from the end face.
`render_shaded.py` now also renders the bare stopper and a cutaway along the centre.

## v22 (2026-12-20, not printed)

Owen: start again from v13, not v21. Keep v13's look and its rock, rest the toy closer to the low
edge, and keep v13's stopper style (the rock itself beyond the toy's end, no added lip), but rounded
and smooth, with no sharp or hook-like corner where the toy's end meets the top.

v13's script with v18's placement (`SLIDE` 20 down the ramp, `LEVEL` 10 toward the low edge) and
v17's channel runout (`CHANNEL_RUNOUT` 80, no hump hole). Built that way, the rock left beyond the
toy's end makes a crest that is sharp where its face against the toy meets the rock's outer surface:
the hook from v16 to v19. v22 rounds it with a morphological opening on a signed distance grid
(Blender's grid nodes: erode `OPEN_R` 6 mm, then dilate 6 mm), so every convex edge there becomes a
6 mm round and concave ones (the channel floor) are untouched. It is blended in only round the low
end: full up to the toy's end, fading out by 18 mm along the axis (`OPEN_S0`, `OPEN_S1`) and below
8 to 16 mm up (`OPEN_Z0`, `OPEN_Z1`), so the bed edge and the rest of the rock stay as v13. That grid
step replaces v13's voxel remesh; the 300 smoothing passes and the decimate follow as before. v13's
second, stopper-only 2 mm round is folded into the one 2 mm pass (v19 found the split left creases).

The opening only removes material, so the fit can only loosen. Its cost: the stopper is lower. In
the middle it now reaches 28.5 mm above the channel floor (built without the opening: 32, with the
hook); the toy's thick floor under its bore is 28 in the device model. The U notch (lip hole) stays
as in v13 but no longer cuts anything, since its bottom is 32 up.

Measured: 130.7 x 127.5 x 83.5 mm, 566 cm³, NONMANIFOLD 0, bed 105 cm², 1.5 mm² of down-facing
specks steeper than 45° (as v13), `CLASH_mm3` 12.9. Stopper along the axis 20.7, 16.8, 14.4, 10.8,
4.7 mm at 5, 15, 20, 25, 28 mm up. Walls at mid-length 19 and 22 mm.

Build notes: Field to Grid only fills the narrow band's active voxels and reads the rest as outside,
so the first draft came out as a hollow shell one band deep (350 cm³). The mixed grid is now
unioned with the body shrunk to just inside the band, which fills the core. In Blender 5.1 a
positive SDF Grid Offset grows the surface, and the SDF Grid Boolean union takes both grids on one
multi-input socket. `render_shaded.py` now also writes the low-end close-up (`_low_end.png`).

## v21 (2026-12-20, not printed)

Owen on v20: blend the bar into the walls, and "should look organic". v20's bar stood on the rock
like a towel bar, a knob from the side. Two drafts failed: shoulders ramping the bar's ends into
the walls came out as boxy blocks, and a long apron stuck out as a flat tongue. v21 shapes the
block itself into a lower lip: the hull now runs through nine stations across, its top arcing
`STOPPER_DROP` (8 mm) lower toward the walls; it is 12 mm thick with 6 mm rounds; and its outer side
slopes down and out to the bed (`STOPPER_APRON` 8 mm, `STOPPER_FLARE` 4 mm wider each side). Because
the apron reaches past the rock's foot, the stopper joins whole and the body is cut at the bed
(a foot clipped above the bed would leave a sliver of overhang); the bevel folded a few vertices up
to 0.4 mm under the bed where the apron meets the rock's foot, so they are snapped back onto it
after the decimate. Still a small dimple where the lip meets each wall.

Measured: 130.7 x 130.4 x 83.8 mm, 577 cm³, NONMANIFOLD 0, bed 110 cm², 1.4 mm² of down-facing specks
steeper than 45°, `CLASH_mm3` 11.6. Stopper along the axis 20.7, 22.7, 12.8, 7.9 mm at 5, 15, 25,
28 mm up.

## v20 (2026-12-20, not printed)

Owen on v19, pointing at the stopper from the side: "this part needs work". The stopper was the
rock left beyond the toy's end, trimmed level; its face against the toy (square to the 30° axis)
met the trim in a sharp corner that read as a hook over the low wall. Rounding it failed five ways
(filleted trim corners, a 40° plane bevel, 700 end-smoothing passes, a 45° flared trim, a sphere
scoop, a 6 mm bevel on that edge: no change, a step left, a dent, or spikes), so v20 rebuilds it:
the rock beyond the toy is trimmed 20 mm above the channel floor (`STOPPER_ROCK_TOP`) and a block
is added on top, the hull of eight 5 mm spheres (`STOPPER_R`): 10 mm thick along the axis
(`STOPPER_T`), up to 30 mm above the floor, 2 mm wider than the channel each side (`STOPPER_SIDE`),
its foot sunk 15 mm into the base (`STOPPER_FOOT`) and clipped 0.3 mm above the bed. The lip hole
and the v17 trim are gone. The U loft now starts 1 mm before the toy's end, inside the block. (A
draft that ran it out through the low face left five non-manifold edges where two cutters met, and
with one long cutter it cut a notch through the base at the bed.)

Measured: 130.7 x 126.5 x 83.5 mm, 569 cm³, NONMANIFOLD 0, bed 105 cm², 1.4 mm² of down-facing specks
steeper than 45°, `CLASH_mm3` 11.6. Stopper along the axis about 20.7, 16.8, 10.0, 7.8 mm at 5, 15,
25, 28 mm up (draft build).

## v19 (2026-12-20, not printed)

Owen on v18: "looks rough at the end, almost mouth like"; keep the shape (he likes the mouth look),
make it smoother. v18 left the low end's edges (axially before `LIP_S`) unbevelled, so they were
creases with crinkled corners, and the left channel wall had a rough patch there. v19 rounds every
edge in one 2 mm pass, the low end included (the separate smaller stopper round, `LIP_R`, was for
v13's 5 mm stopper and is gone), and adds 200 more smoothing passes on the first 25 mm along the
axis (`END_RELAX_ITER`, `END_RELAX_TO`; weight fading over 15 mm and near the bed). Shape and
placement as v18.

Measured: 130.7 x 127.4 x 83.5 mm, 569 cm³, NONMANIFOLD 0, bed 105 cm², 1.0 mm² of down-facing specks
steeper than 45°, `CLASH_mm3` 11.6. Stopper along the axis 20.7, 16.8, 11.6, 8.9 mm at 5, 15, 25,
28 mm up.

## v18 (2026-12-20, not printed)

Owen picked the taller stopper: the toy moves 5 mm back from the low edge (`LEVEL` 10, v17 15), and
the stopper is trimmed 30 mm above the channel floor (`STOPPER_TOP`, v17 24). The rock behind it is
now 21, 17, 12 and 9.5 mm thick along the axis at 5, 15, 25 and 28 mm up (v17: 16, 11, 5.6, none).
The stopper's edges are no longer bevelled (`LIP_R` 0, was 2): where the trimmed top met the channel
walls and the rock's seams, the bevel folded and left a nick at each corner; the smoothing passes
round those edges on their own.

Measured: 130.7 x 127.7 x 83.5 mm, 569 cm³, NONMANIFOLD 0, bed 105 cm², 1.1 mm² of down-facing specks
steeper than 45°, `CLASH_mm3` 11.6.

Build notes: a box trim reaching 6 mm past the channel walls, ending flush with the channel's low
end (s = 0), left a ragged sliver along the stopper's top; a trim whose sides followed the U's
polygon changed nothing. Neither was the cause; the bevel was.

## v17 (2026-12-20, not printed)

Owen on v16: "looks sharp, mangled". Two places. The stopper was whatever rock lay beyond the toy's
end: a peak where two facets met, with a crumpled tip. And the channel now ended inside the rock, so
the hump hole bored a sharp notch and crescent rims through the high side. v17 trims the stopper
straight across 24 mm above the channel floor (`STOPPER_TOP`; the rock behind it is 5.6 mm thick at
25, 2 at 30), and runs the channel 80 mm on past the toy's high end (`CHANNEL_RUNOUT`), straight out
of the rock, with no hump hole (it sat inside the runout). `LOFT_SECTIONS` 70 keeps the old spacing.
Rock, toy placement and finish as v16.

Measured: 130.7 x 127.5 x 83.4 mm, 577 cm³, NONMANIFOLD 0, bed 105 cm², 1.2 mm² of down-facing
specks steeper than 45°, `CLASH_mm3` 12.9. Stopper 16 and 11.3 mm thick at 5 and 15 mm up.

## v16 (2026-12-20, not printed, sharp)

Owen: keep the rock's shape, just rest the toy closer to the edge: moved down the ramp, with a thin
stopper lip at the edge. v13's rock, unchanged; the toy, channel, stopper and holes move together.
Down the ramp alone stops at 20 mm (`SLIDE`), where the channel floor is 3.5 mm above the bed, and
that still left 20 to 28 mm of rock beyond the toy's end. So they also move 15 mm level toward the
edge (`LEVEL`; 25 left no stopper above 15 mm up). v14's slimming and v15's flat cut are reverted.

Measured: 130.7 x 127.5 x 83.3 mm, 582 cm³, NONMANIFOLD 0, bed face 105 cm², nothing down-facing
steeper than 45° but 1.4 mm² of decimation specks. Rock beyond the toy's end along its axis, at 5,
15 and 25 mm up the end face: 16, 11.3, 5.6 mm (v13: 40.7, 47.8, 43.1). The stopper ends about 30 mm
up in the middle and 15 to 20 mm at the sides (the rock's edge is lower than `STOPPER_H`). Toy centre
38.5 mm above the bed at the low end (v13: 48). `CLASH_mm3` 12.9 (v13: 3.8), the smoothed rims.

## v15 (2026-12-20, not printed, reverted)

Owen: v14 fixed the wrong end; the problem is the stopper. In v13 the stopper was 5 mm thick only
on paper: along the toy's axis there were 40 to 48 mm of rock behind it (measured by ray casts), so
the toy's low end sat that far in from the outside. v15 is v13 again with one more cut: a plane
square to the axis at the stopper's outer face (`LIP_T` past the toy's low end) takes off all the
rock beyond it. The stopper is now 5.0 mm thick along the axis at 5, 15 and 25 mm above the floor,
with nothing behind it. The cut face leans back 30° from vertical (its normal 30° below horizontal),
so it still needs no supports. v14's slimming and lower toy are reverted.

Measured: 130.7 x 109.9 x 83.9 mm (v13: 130.7 x 127.5 x 83.9), 445 cm³ (v13: 586), NONMANIFOLD 0,
`CLASH_mm3` 3.8 (as v13). Bed face 60 cm² (v13: 105). Nothing down-facing steeper than 45° apart from
the bed chamfer.

## v14 (2026-12-20, not printed, reverted)

Owen: the part holding the toy is too thick and keeps it too far away. The rock is slimmed to hug
the channel: rings 44 to 47 across instead of 64 to 67, leaning further toward the high end
(`LEAN` 0.30, v13 0.12) so the slim rock still follows the toy up the ramp, and its low side
pulled in to the stopper (`LOW_FACE_Y` -40, v13 -50). The toy sits 10 mm lower (`UNDER` 6, v13 16).
Channel, stopper, holes and finish are unchanged.

Measured: 91.7 x 107.5 x 76.1 mm (v13: 130.7 x 127.5 x 83.9), 240 cm³ (v13: 586), NONMANIFOLD 0,
`CLASH_mm3` 1.7. Walls beside the toy at its axis height 8 to 11 mm at the low end and 6 to 10.5 at
mid-length (v13: 25 to 36); floor 12.7 mm under the low end. Toy centre 38.5 mm above the bed at the
low end (v13: 48). Bed face 60 cm² (v13: 105). Down-facing surfaces steeper than 45°: 1.2 mm² of
decimation specks in all, so still no supports.

Build notes: the script now prints `THICK` lines (ray-cast wall and floor thickness), and
`DRAFT=1` skips the slow finish for quick shape checks. The first slim try (rings 42 to 45 across)
left one wall 2.2 mm thick at mid-length, from the rock's jitter.

## v13 (2026-12-05, not printed)

"Smooth more." v12 plus 300 smoothing passes (factor 0.5) on the 0.3 mm remeshed surface, before
the decimate. Flat facets stay flat; every edge and corner rounds out to several mm, so it reads as a
soft pebble rather than a cut rock. Vertices below 1.5 mm are held (weight ramping to full by 3 mm),
so the bed face stays flat and the bottom edge does not curl up into an overhang.

Measured: 130.7 x 127.5 x 83.9 mm, 586 cm³, NONMANIFOLD 0, no sheets, nothing down-facing steeper
than 45° except the 0.4 mm bed chamfer. Stopper still 32 mm (31.3 at its rounded inner edge).
`CLASH_mm3` 3.8: the smoothing nudges the concave corner between the channel floor and the stopper
in by under a millimetre, against soft silicone.

Build note: a 4 mm bevel instead (on every edge over 10°) crumpled the rock's small facets into
creases; smoothing the remeshed surface is what works.

## v12 (2026-12-05, not printed)

"Smooth edges, optimize for printing." Same shape as v11. All the cuts now come first and the
rounding last: every edge sharper than 20° is rounded 2 mm (v11: 1 mm on edges over 30°, with the
stopper, the hole rims and the top of the hump left sharp), and the bed edge gets a 0.4 mm chamfer
against elephant's foot. The bevel alone folds a few thin slivers where rounds meet, so a 0.3 mm
voxel remesh then rebuilds the surface as one clean solid, decimated to 5% (66k triangles).

Print check on the STL: no down-facing surface steeper than 45° except the 0.4 mm bed chamfer, so no
supports; bed face 105 cm², flat. 131.3 x 128.1 x 84.6 mm, 587 cm³, NONMANIFOLD 0, no sheets,
`CLASH_mm3` 0.1.

Build notes: 0.6 mm of bed chamfer folded a sliver at the high end, so it is 0.4. Rounding only
edges over 2 mm long (as before) left the lofted channel's rim ragged, so every edge is rounded now.

## v11 (2026-12-05, not printed)

Owen: the toy is 53 wide toward both ends, not just the back. The front of the channel is now 57
like the back (v10: 56); device model v6. Otherwise v10. Measured: 132.0 x 128.8 x 85.3 mm,
volume 590 cm³, NONMANIFOLD 0, no sheets, `CLASH_mm3` 0.1.

## v10 (2026-12-05, not printed)

Owen: the stopper should be 32 mm tall, and the toy is probably 50 at its narrowest and 53 at its
widest (device model v5). The stopper is now set by `STOPPER_H`, channel floor to the bottom of the
lip notch: the 42 mm lip hole sits so its lowest point is 32 up (v9: 25, centred on the estimated
bore). The channel is 52 at the waist, 57 at the back and 56 at the front. The toy's full width is
now reached where its end rounds begin (16 mm from the back, 8 from the front), in the device
model and the channel alike.

Measured from the STL: 132.0 x 128.8 x 85.3 mm, volume 590 cm³, NONMANIFOLD 0, no sheets,
`CLASH_mm3` 0.1.

Build note: rounded, the stopper's edges made the lip-hole cut return an empty body (or a
non-manifold one), so edges before 5 mm along the axis (`LIP_KEEP_S`) stay crisp.

## v9 (2026-12-05, not printed)

Owen: the toy gets narrower in the middle, and the 45 mm was measured there. So 45 is the waist,
not the overall width, and the ends are wider (device model v4: 50 at the back, 48 at the front,
both estimates). The channel's width now follows that outline: 47 mm at the waist (1 mm per side)
and 52 mm at both ends (2 mm per side, looser because the end widths are guesses), held at 52 for
the first 8 mm so its walls meet the low-end slot flush. The walls stay vertical, so the toy still
lifts straight out. The channel is a loft of 42 sections instead of one convex hull.

Measured from the STL: 132.0 x 128.5 x 86.3 mm, volume 600 cm³, NONMANIFOLD 0, no sheets in the
vertical-line scan, `CLASH_mm3` 0.1 against device model v4. `gush_holder_v9_top.png` is the view
from straight above.

## v8 (2026-12-05, not printed)

Owen measured the Gush 2 at 104 x 45 x 73 mm (long x wide x tall), so it is an upright oval, not
v7's 54 mm round tube (device model v3 in `../gush2-device/`). The rock outside is unchanged (seed
7). The channel is now the lower half of the toy's section (a superellipse, exponent 2.6, like the
device model) plus 1 mm, 47 mm wide and 37.5 mm deep below the axis, running straight up into the
walls. The lip and hump holes (42 mm) are centred on the bore, 8.7 mm above the section centre at
the back (low) end and 3.2 mm at the front, instead of on the section centre. The stand-in is now
the device model's STL, back end down, and the build prints `CLASH_mm3` (0.1, tessellation only).

Measured from the STL: 132.0 x 128.6 x 86.3 mm, lip rim 24 mm under the toy, walls about 36 mm at
mid height. Volume 607 cm³. NONMANIFOLD 0.

Build notes, from drafts of this version:
- The first v8 left a zero-thickness sheet across the middle of the channel (Owen saw it as a plane
  over the top): the slot's floor, 1 mm above the axis, survived the U cut. The U cutter now runs
  straight up to the top and the slot only covers the low end (to 2 mm past it). Check for sheets by
  counting surfaces on vertical lines through the STL: an odd count is a sheet.
- The U cutter is no longer dissolved after the hull: its first floor points sit within 0.004 mm of
  the wall, and merging them bent the wall 0.03 mm off the slot's, which the rim round folded into
  a sliver and which made the lip-hole cut fail outright.

## v7 (2026-11-29, not printed)

"Make the inside smooth": the outside is v6's low-poly rock unchanged (seed 7), but the channel is
now a smooth round U instead of a 16-sided prism, and the lip hole is round instead of 12-sided.
The U is one convex cutter (a 96-segment half circle under the axis running straight up into the
walls), so there is no seam between floor and walls for the edge round to fold over. Its walls
overlap the slot walls from 1 to 3 mm above the axis, in the same plane.

Measured from the STL: 132.0 x 125.9 x 84.4 mm, channel 56.0 mm wide (tube 54 + 1 mm per side),
lip 4.8 mm thick at z 20, lip hole 42 mm round. Volume 568 cm³. NONMANIFOLD 0. The slice scan's
only hits are lines meeting a shared edge (three identical values that move when the line moves),
not flaps.

`gush_holder_v7_iso.png` and `gush_holder_v7_side.png` are shaded renders.

## v6 (2026-11-29, not printed)

v5 "doesn't look cool": its facets ran the full length, so it read as a boxy extrusion. After
collecting references ([REFERENCES.md](REFERENCES.md)), Owen picked the sculptural low-poly
direction. The body is now a "rock": the convex hull of jittered points on six stacked rings
(seed 7), leaning toward the high end, with irregular triangular facets that each catch the light
differently. The layout is v5's: the tube points down a 30° ramp in a clean 16-sided channel, onto
a U lip, with a 42 mm hole through the lip. The tube's high end now stands clear of the rock, so
the hump hole cuts nothing.

Measured from the STL: 132.0 x 125.8 x 84.4 mm, channel 56.0 mm across its side facets, lip 4.8 mm
thick at z 20, channel walls at least 2.7 mm (at the low tip, z 35) and 10 to 13 mm at z 45 across
the low end. Volume 565 cm³. NONMANIFOLD 0, no zero-width crossings in the slice scan.

Build notes, from drafts of this version:
- A 1.5 mm round on the rock before the cuts made near-flat slivers on its shallow seams, and the
  channel cut came out non-manifold (7 edges). There is no pre-cut round now; the 1 mm pass after
  the channel rounds every edge sharper than 30°, rock seams included.
- Rounded, the lip hole's rim folded a paper-thin sheet where it leaves the rock's slanted face, so
  the end holes are cut after the round and keep crisp rims.
- The first rock leaned 0.18 mm/mm and left 1.2 mm channel walls at the low end; it now leans 0.12
  with wider middle rings.

`gush_holder_v6_iso.png` and `gush_holder_v6_side.png` are shaded renders.

## v5 (2026-11-29, not printed)

Restyled on request: "smooth edges, low poly industrial design". The layout is v4's (tube pointing
down a 30° ramp onto a U lip, hump at the high end, 42 mm holes at both ends). The form changes:

- The body is a faceted D (five flat planes per side instead of a curve), with 8 mm chamfers round
  both end faces.
- The channel is a 16-sided prism, flat floor facet, its side facets in the same plane as the
  straight walls above the axis. The end holes are 12-sided, flat at axis height.
- Edges are rounded in two passes: 3 mm on the body's own edges before any cut, then 1 mm on the
  rims the cuts leave. Edges on the bed stay square so the first layer is flat.

Measured from the STL: 130.0 x 129.0 x 81.0 mm, channel 56.0 mm across its side facets at z 45, 60
and 75, lip 4.8 mm thick at z 20, lip hole and hump hole 42 mm across the flats, hump walls 19.1 to
33.5 mm off centre at z 75. Volume 868 cm³. NONMANIFOLD 0, and no zero-width or odd crossings in
2,700 slice lines (every 0.5 mm of height, 34 lines).

Build notes, all from drafts of this version:
- A Bevel modifier with clamp-overlap on shrank the whole bevel to fit the narrowest gap: it came
  out near zero. Both passes run `bmesh.ops.bevel` with clamp off.
- Rounding cut rims folded paper-thin flaps wherever a cut left a sliver: a channel prism corner at
  axis height 0.2 mm inside the walls, the same with the 12-sided hole 1 mm under the walls' start,
  and short edges where the hump hole meets the channel end. Fixed by putting flat facets at axis
  height, skipping cut edges under 2 mm, and skipping cut edges above 78 mm (the hump is very thin
  at its top). The slice scan for zero-width crossings is what found them; NONMANIFOLD stayed 0.

`gush_holder_v5_iso.png` and `gush_holder_v5_side.png` are shaded renders (`render_shaded.py`).

## v4 (2026-11-29, not printed)

Two changes, both from Owen. (1) Flip the pod so it points down the ramp, with the hump at the
high end as on the Handy holder. (2) The Gush 2 is **open at both ends** (a tube, 54 mm outside,
33 mm bore), not an egg with one closed end, which v1 to v3 assumed.

So the pocket is now a plain cylinder with flat ends (no dome). The pod rests on a U-shaped lip at the
low end: gravity pushes it down the ramp onto the lip. The lip is open on top, like the channel, so
its hole has no overhanging arch to print. There is a 42 mm hole along the axis through the lip and
through the hump, so both open ends stay clear (4.5 mm all round past the 33 mm bore). The channel
now runs out through the low end face.

Measured from the STL: 130.0 x 129.0 x 80.7 mm, channel 56.0 mm wide at z 45 and 60, lip 4.8 mm
thick at z 20, lip rim under the pod 6 mm wide (radius 21 to 27), hump 17.6 mm deep past the pod
with the axis hole through it (hump walls 19.1 to 24.5 mm off centre at z 75), lip hole reaching
5.4 mm above the bed at the low face. Pod axis at 40 mm (low end) to 94 mm (high end); the top of
the pod stands above the loaf. Volume 815 cm³. NONMANIFOLD 0.

`gush_holder_v4_vs_handy.png` shows v4 beside the Handy holder.

## v3 (2026-11-29, not printed)

Made more like the Handy holder, on request: v2 was a short block (73 mm deep, flat-cut top) with
the pod overhanging its front. v3 takes the Handy holder's form and size: a rounded D-shaped loaf,
130 x 129 x 81 mm, with the channel along its whole length. The pod's opening end is now flush with
the far end face, and the material behind its closed end is a solid block 33 mm deep. The pocket's
lowest point dropped from 14 to 10 mm above the bed, so the pod sits deeper. There is no flat top
any more: the cheeks follow the curve up to the channel at 73 mm.

Measured from the STL: 130.0 x 129.0 x 81.0 mm, channel 56.0 mm wide at z 50 and 70, cheek walls
4.7 mm thick at z 70, pocket floor 10 mm above the bed, block behind the dome 33.5 mm deep at z 30.
Volume 765 cm³. NONMANIFOLD 0.

Build note: on this longer loaf, cutting the channel after the pocket (as v2 did) made Blender's
exact boolean return the channel block itself instead of the loaf minus it. The channel is now cut
first, then the pocket.

`versions/gush_holder_v3_vs_handy.png` shows v3 beside the Handy holder (made by `render_compare.py`).

## v2 (2026-11-29, not printed)

Dropped the strap slot: the base under the channel is now solid. Nothing else changed.

Measured from the STL: 124 x 72.7 x 68.0 mm, channel 56.0 mm wide, pocket floor's lowest point
14 mm above the bed, solid from the bed up to the pocket floor at every point checked (z 3 and 9
across the full width). Volume 369 cm³. NONMANIFOLD 0.

## v1 (2026-11-29, not printed: replaced by v2 the same day)

First version: a stand for the Lovense Gush 2, styled after `hardware/handy-holder/` (a D-shaped loaf with
a straight-walled 30° channel). Built from the spec sheet only (106 mm long, 54 mm wide, 33 mm
opening), not from a measured pod.

Measured from the STL: 124 x 72.7 x 68.0 mm overall, a channel 56.0 mm wide at every height, the
pocket floor's lowest point 14 mm above the bed, a 6.7 mm back stop, 7.7 mm flat cheek tops, and a
27 x 4 mm strap tunnel at z 7 to 11 with 3 mm of floor above it. NONMANIFOLD 0.

Build notes: the channel cut must not start exactly at the pocket's end (s = 0). There its back face
runs through the dome's pole vertex and Blender's exact boolean returned junk (136 non-manifold
edges, geometry up to z 284). It starts at s = 0.5 instead. The script prints each boolean's
non-manifold count and z range (`STEP` lines) to catch this kind of failure.
