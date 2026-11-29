# Gush holder changelog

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
