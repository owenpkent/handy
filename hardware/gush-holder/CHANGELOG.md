# Gush holder changelog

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
