"""Gush 2 holder v22: v13 again (its rock, its finish, its stopper: the rock itself beyond the toy's
end, with the U notch), with the toy resting closer to the low edge, and the stopper's top rounded.

v22: the toy, channel and notch move SLIDE mm down the 30 deg ramp and LEVEL mm level toward the low
edge (v18's placement). The rock is v13's, untouched by that. The channel runs CHANNEL_RUNOUT mm on
past the toy's high end, out of the rock, so there is no hump hole (v17). The stopper is whatever
rock is left beyond the toy's end, as in v13; where its face against the toy met the rock's outer
surface it made a sharp crest that read as a hook (v16 to v19). v22 rounds it with a morphological
opening (erode OPEN_R, dilate OPEN_R: every convex edge becomes an OPEN_R round, concave ones are
untouched) on a signed distance grid, blended in only round the low end (OPEN_S*, OPEN_Z*), so the
rest of the rock stays as v13. That grid step also replaces v13's voxel remesh.

v13: v12 smoother: the remeshed surface is relaxed RELAX_ITER times, rounding every
edge and corner further, the bed kept flat.

v12: v11 with smooth edges and print tweaks.

v12: every edge sharper than SMOOTH_ANGLE is rounded SMOOTH_R after all the cuts, the bed edge gets
a BED_CHAMFER against elephant's foot, and a voxel remesh plus decimate turns the result into one
clean solid.

v11: v10 with the front as wide as the back (53, Owen), device model v6.

v10: v9 at Owen's widths (50 at the waist, 53 at the widest) with a 32 mm stopper.

v10: the stopper (the lip at the low end) is STOPPER_H tall up the end face from the channel floor
to the lowest point of the lip notch: the 42 mm lip hole is placed by that, not centred on the bore
(v8, v9: 25 mm). Beside the notch the lip's arms reach the axis, as before.

v9:

v9: the toy is narrowest mid-length (45 mm, Owen's measurement) and wider toward both ends (50 at
the back, 48 at the front, estimates; device model v4). The channel's width now follows that
outline, CLEAR off the waist and CLEAR_END off the ends, so it hugs the toy in the middle. Its walls
stay vertical, so the toy still lifts straight out. The channel is a loft of sections along the axis
(no longer one convex hull); its width is held constant for the first FLAT_TO mm so its walls meet
the slot's in one flat face.

v8: the Gush 2 is not a round 54 mm tube (v7) but an upright oval, 45 wide and 73 tall, with its
bore 33 mm and above the section centre. The channel is now that oval's lower half (a superellipse,
like the device model) plus CLEAR, running straight up into walls; the lip and hump holes are
centred on the bore, not on the section; and the stand-in is the device model itself
(hardware/gush2-device/), back end down on the lip, so the fit can be checked against the real shape.

v7:

Same layout as v4 (and the Handy holder, hardware/handy-holder/): a loaf 130 x 129 x 81 mm with a
straight-walled channel along its length, floor sloping 30 deg, rising to a hump at the high end.
The Gush 2 is a tube, open at both ends; it points down the ramp and rests on a U-shaped lip at the
low end, with a hole along the axis through the lip and the hump so both ends stay clear.

The style: the body is a faceted D (a few flat planes instead of a curve) with chamfered ends, the
channel is a 16-sided prism with a flat floor facet and straight walls above, the end holes are 12-sided, and a
the body's edges are rounded 3 mm and the rims of every cut 1 mm (bed edges stay square).

Build (from the repo root):  blender -b --python hardware/gush-holder/gush_holder_v22_current.py -- hardware/gush-holder/gush_holder_v22_current
Axes:   X across the pod, Y along the channel (up the ramp, toward the hump), Z up. Units mm.
        s runs along the pod axis from the low end (s = 0) to the high end (s = POD_L).
The .blend also holds a hidden stand-in of the pod ("GushStandIn", the device model's STL) to check the
fit; it is not exported. The script prints CLASH_mm3, the volume where the stand-in and the holder overlap.
"""
import bpy, bmesh, sys, random, os
from math import radians, sin, cos, pi
from mathutils import Vector, Matrix

# The Gush 2, from hardware/gush2-device/ v6 (Owen's 104 long, 73 tall, 50 at the waist, 53 at both ends; the rest are
# that model's estimates).
POD_L = 104.0         # length, end to end
POD_W_MID = 50.0      # Owen: width at the waist, mid-length
POD_W_BACK = 53.0     # Owen: the widest, toward the back (low) end
POD_W_FRONT = 53.0    # Owen: and toward the front (high) end
POD_BACK_ROUND, POD_FRONT_ROUND = 16.0, 8.0   # device model: the end rounds; full width is reached where they begin
POD_H = 73.0          # height, at the back (the front is 64)
SQUARENESS = 2.6      # the device model's superellipse exponent for its section
OPENING_D = 33.0      # bore, open at both ends
STOPPER_H = 32.0      # Owen: stopper height, channel floor to the lowest point of the lip notch
DEVICE_STL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gush2-device", "gush2_device_v6_current.stl")

# Channel and lip
CLEAR = 1.0           # clearance each side at the waist, and under the toy
CLEAR_END = 2.0       # clearance each side at the ends, where the widths are estimates
FLAT_TO = 8.0         # channel width held constant from the low end to here (mm along the axis)
LOFT_SECTIONS = 40    # channel sections from FLAT_TO to the high end
TILT = 30.0           # pod axis above horizontal, degrees (the Handy holder's floor is 30.0)
UNDER = 16.0          # channel floor's lowest point (at the lip) above the bed
LIP_T = 5.0           # lip thickness along the axis
LIP_HOLE = 42.0       # lip and hump hole: the 33 mm bore plus 4.5 mm all round, centred on the bore
SMOOTH_SEGS = 96      # segments in a full circle for the smooth channel floor and lip hole
U_TOP = 3.0           # the U channel's straight walls run this far above the axis, overlapping the
                      # slot walls (which start at SLOT_FROM) so the two meet in one flat face

# Body: a sculptural low-poly "rock", the convex hull of jittered points on stacked rings. Each ring
# is (height, radius across X, radius along Y); the rings lean toward the high end so the mass sits
# under the tube. A fixed seed makes every build the same; change SEED for a different rock.
RINGS = [(0.0, 64.0, 62.0), (20.0, 67.0, 63.0), (42.0, 65.0, 60.0), (62.0, 55.0, 52.0), (78.0, 40.0, 42.0), (88.0, 18.0, 24.0)]
RING_POINTS = [9, 8, 8, 7, 6, 4]
LEAN = 0.12           # ring centre moves this far toward the high end per mm of height
JITTER_R = 0.07       # radial jitter, fraction of the ring radius
JITTER_Z = 3.0        # height jitter, mm (never on the bed ring, so the base stays flat)
SEED = 7
LOW_FACE_Y = -50.0    # where the low side of the rock is, at the tube's low end (sets the lip)

# v22: placement (v18's) and the stopper round
SLIDE = float(os.environ.get("SLIDE", "20"))   # toy, channel and notch moved this far down the ramp from v13's place
LEVEL = float(os.environ.get("LEVEL", "10"))   # and this far level, toward the low edge
CHANNEL_RUNOUT = 80.0  # the channel runs on this far past the toy's high end, out of the rock (no hump hole)
OPEN_R = float(os.environ.get("OPEN_R", "6"))  # radius of the opening round the low end, mm
OPEN_S0, OPEN_S1 = 0.0, 18.0   # along the axis: full opening up to OPEN_S0, none from OPEN_S1 (mm from the toy's low end)
OPEN_Z0, OPEN_Z1 = 8.0, 16.0   # height: none below OPEN_Z0, full from OPEN_Z1 (keeps the bed edge as v13)

# Softening. Two passes, both with clamp-overlap OFF: with it on, Blender shrank the whole bevel to
# fit the narrowest gap and it came out near zero (first v5 build).
SMOOTH_R = 2.0        # round on every edge sharper than SMOOTH_ANGLE, done last (v12; a 4 mm bevel
SMOOTH_ANGLE = 20.0   # crumpled the rock's small facets, v13 draft)
RELAX_ITER = 300      # v13: smoothing passes on the remeshed surface: widens every round to several mm
                      # (120 was a little softer than v12; 300 leaves 3.8 mm³ of overlap with the toy model)
RELAX_FACTOR = 0.5
RELAX_FROM_Z = 1.5    # verts below this are not moved (weight ramps to 1 by 2x this), so the bed stays flat
VOXEL = 0.3           # v12: voxel remesh after the rounds, mm: fuses the slivers the bevel folds into a
                      # clean solid (the bevel alone left 2 to 4 of them)
DECIMATE = 0.05       # then keep this fraction of the remesh's faces (about 66k, a 4 MB STL)
BED_CHAMFER = 0.4     # v12: 45 deg chamfer round the bed edge, against elephant's foot (0 = off; 0.6 folded a sliver at the high end)
CUT_MIN_LEN = 0.0     # skip cut edges shorter than this: rounding the short ones where the hump hole
                      # meets the channel end folded a paper-thin flap there (v5 draft)
CUT_MAX_Z = 1e9       # and cut edges above this: the hump hole leaves the hump very thin at its top,
                      # where the round folded a 0.2 mm sliver (the top already has the body round)
ROUND_SEGS = 4
ROUND_ANGLE = 10.0    # edges sharper than this get rounded (the facet seams are 13 deg and up)

def chan_half(s):
    """Channel half-width at s along the axis: the device's width there (a parabola from W_BACK or
    W_FRONT at the ends to W_MID at the middle, like the device model) plus the clearance, which
    runs on the same parabola from CLEAR at the waist to CLEAR_END at the ends."""
    f = min(max(max(s, FLAT_TO)/POD_L, 0.0), 1.0)
    fb, ff = POD_BACK_ROUND/POD_L, 1 - POD_FRONT_ROUND/POD_L
    k = min((0.5 - f)/(0.5 - fb), 1.0)**2 if f < 0.5 else min((f - 0.5)/(ff - 0.5), 1.0)**2
    end_w = POD_W_BACK if f < 0.5 else POD_W_FRONT
    return (POD_W_MID + (end_w - POD_W_MID)*k)/2 + CLEAR + (CLEAR_END - CLEAR)*k

R = chan_half(0.0)                    # channel half-width at the low end (the slot and lip use it)
HH = POD_H/2 + CLEAR                  # channel floor depth below the axis (the section centre)
W_SLOT = R                            # channel wall half-width above the axis: in the plane of the prism's
                                      # side facet, so wall and facet are one flat face (a wall just past the
                                      # prism's corner left a 0.2 mm ledge the rim round folded over, v5 draft)
SLOT_FROM = 1.0                       # walls start this far above the axis, inside the side facet
t = radians(TILT)
u = Vector((0, cos(t), sin(t)))       # pod axis, low end to high end
n = Vector((0, -sin(t), cos(t)))      # up, perpendicular to the axis
X = Vector((1, 0, 0))
y_low = LOW_FACE_Y

# Place the low end (s = 0) so the channel's floor facet there is UNDER above the bed and the lip's
# top edge meets the low end face.
P0 = Vector((0, y_low + LIP_T*cos(t) + HH*sin(t), UNDER + HH*cos(t)))
P0 = P0 - u*SLIDE - Vector((0, LEVEL, 0))   # v22: down the ramp and toward the low edge; the rock stays put
def ax(s, h=0.0):
    return P0 + u*s + n*h

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'
sc.unit_settings.scale_length = 0.001
sc.unit_settings.length_unit = 'MILLIMETERS'

def obj(name, bm):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    return ob

def hull(name, pts, dissolve=True):
    bm = bmesh.new()
    res = bmesh.ops.convex_hull(bm, input=[bm.verts.new(p) for p in pts])
    # drop points that ended up inside the hull, and point every face outward: the exact solver
    # reads winding
    loose = {g for g in res["geom_interior"] + res["geom_unused"] if isinstance(g, bmesh.types.BMVert)}
    bmesh.ops.delete(bm, geom=list(loose), context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if dissolve:
        bmesh.ops.dissolve_limit(bm, angle_limit=radians(0.5), verts=bm.verts, edges=bm.edges)
    return obj(name, bm)

def report(name, op, target):
    bm = bmesh.new(); bm.from_mesh(target.data)
    zs = [v.co.z for v in bm.verts]
    print("STEP", name, op, "nonmanifold", sum(not e.is_manifold for e in bm.edges),
          "z", round(min(zs), 1), round(max(zs), 1), "faces", len(bm.faces))
    bm.free()

def boolean(target, ob, op):
    # one boolean per piece (see the 3D-printing repo's CLAUDE.md: overlapping hulls in one operand misbehave)
    bpy.context.view_layer.objects.active = target
    mod = target.modifiers.new(ob.name, 'BOOLEAN'); mod.operation = op; mod.object = ob; mod.solver = 'EXACT'
    name = ob.name
    bpy.ops.object.modifier_apply(modifier=name)
    bpy.data.objects.remove(ob)
    report(name, op, target)

def round_edges(ob, offset, min_angle_deg, keep_bed=True, min_len=0.0, max_z=1e9, min_s=-1e9, max_s=1e9):
    """Bevel every manifold edge sharper than min_angle_deg. Edges lying on the bed stay square, so
    the first layer stays flat."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    edges = [e for e in bm.edges if e.is_manifold and e.calc_face_angle(0.0) > radians(min_angle_deg)
             and e.calc_length() >= min_len and (e.verts[0].co.z + e.verts[1].co.z)/2 <= max_z
             and min_s <= ((e.verts[0].co + e.verts[1].co)/2 - P0).dot(u) <= max_s
             and not (keep_bed and all(v.co.z < 0.01 for v in e.verts))]
    bmesh.ops.bevel(bm, geom=edges, offset=offset, offset_type='OFFSET', segments=ROUND_SEGS, profile=0.5,
                    affect='EDGES', clamp_overlap=False)
    bm.to_mesh(ob.data); bm.free()
    report(f"round_{offset}", "BEVEL", ob)

def u_channel_loft(name, rh, s0, s1, top_h):
    """The channel as a loft of sections along the axis, each the u_channel section with the
    half-width chan_half(s): a superellipse lower half running straight up into walls to top_h.
    Capped at both ends. Each section is convex; the loft is not, which is why this is not a hull."""
    half = SMOOTH_SEGS//2
    e = 2.0/SQUARENESS
    ss = [s0, FLAT_TO] + [FLAT_TO + (s1 - FLAT_TO)*i/LOFT_SECTIONS for i in range(1, LOFT_SECTIONS + 1)]
    bm = bmesh.new()
    rings = []
    for s in ss:
        rw = chan_half(s)
        ring = []
        for k in range(half + 1):
            a = pi + pi*k/half
            c, sn = cos(a), sin(a)
            ring.append(ax(s) + X*(rw*(abs(c)**e)*(1 if c >= 0 else -1)) + n*(rh*(abs(sn)**e)*(1 if sn >= 0 else -1)))
        ring += [ax(s) + X*rw + n*top_h, ax(s) + X*(-rw) + n*top_h]
        rings.append([bm.verts.new(p) for p in ring])
    m = len(rings[0])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(m):
            bm.faces.new((r0[k], r0[(k + 1) % m], r1[(k + 1) % m], r1[k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, bm)

def u_channel(name, rw, rh, s0, s1, top_h):
    """A smooth U along the pod axis: the lower half of a superellipse (half-width rw, depth rh below
    the axis, the device's SQUARENESS) running straight up into vertical walls to top_h. One convex
    cutter, so there is no seam or ledge where the floor meets the walls for the edge round to fold
    over."""
    pts = []
    half = SMOOTH_SEGS//2
    e = 2.0/SQUARENESS
    for s in (s0, s1):
        for k in range(half + 1):
            a = pi + pi*k/half                    # pi .. 2 pi: the lower half
            c, sn = cos(a), sin(a)
            pts.append(ax(s) + X*(rw*(abs(c)**e)*(1 if c >= 0 else -1)) + n*(rh*(abs(sn)**e)*(1 if sn >= 0 else -1)))
        pts += [ax(s) + X*(-rw) + n*top_h, ax(s) + X*rw + n*top_h]
    # No dissolve: the superellipse's first floor points sit within 0.004 mm of the wall plane, and
    # dissolving merged them into the wall, bending it 0.03 mm off the slot wall; the rim round then
    # folded a sliver there (v8 draft).
    return hull(name, pts, dissolve=False)

def round_hole(name, r, s0, s1, up=0.0):
    """A smooth round hole along the pod axis, its centre `up` above the axis (a fine polygon, no
    vertex at its centre height)."""
    pts = []
    for s in (s0, s1):
        for k in range(SMOOTH_SEGS):
            a = 2*pi*(k + 0.5)/SMOOTH_SEGS
            pts.append(ax(s, up) + X*(r*cos(a)) + n*(r*sin(a)))
    return hull(name, pts)

def prism(name, r_corner, sides, s0, s1, flat_sides=False):
    """A regular prism along the pod axis. By default a corner points along +X; with flat_sides a
    facet faces +X instead (and, with sides divisible by 4, the bottom is a flat facet too)."""
    phase = pi/sides if flat_sides else 0.0
    pts = []
    for s in (s0, s1):
        for k in range(sides):
            a = 2*pi*k/sides + phase
            pts.append(ax(s) + X*(r_corner*cos(a)) + n*(r_corner*sin(a)))
    return hull(name, pts)

def cylinder(name, r, s0, s1, segs=96):
    bm = bmesh.new()
    m = (Matrix.Translation(ax((s0 + s1)/2)) @ Matrix.Rotation(-(pi/2 - t), 4, 'X'))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=s1 - s0, matrix=m)
    return obj(name, bm)

s_end = POD_L + CLEAR                 # channel's high end (1 mm of axial play)

# 1. Body: the rock. Points on each ring at evenly spread angles, each nudged in angle, radius and
#    height; the bed ring sits exactly on z = 0 so the base is flat.
rng = random.Random(SEED)
pts = []
for (z, rx, ry), npts in zip(RINGS, RING_POINTS):
    off = rng.uniform(0, 2*pi)
    for k in range(npts):
        a = off + 2*pi*k/npts + rng.uniform(-0.25, 0.25)*2*pi/npts
        j = 1 + rng.uniform(-JITTER_R, JITTER_R)
        zz = z if z == 0 else z + rng.uniform(-JITTER_Z, JITTER_Z)
        pts.append((rx*j*cos(a), LEAN*zz + ry*j*sin(a), zz))
body = hull("GushHolder", pts)
report("body", "HULL", body)
# No round here: on the rock's shallow facet angles it made near-flat slivers and the channel cut
# came out non-manifold (v6 draft). The final pass rounds every edge sharper than 30 deg instead.
# 2. Channel above the pod axis, from out through the low end face (the lip is a U under the tube's
#    lower rim, so its hole has no overhanging arch) to just past the channel's high end. Cut
#    BEFORE the channel prism (v3: cut after it, the exact solver returned the cutter itself).
# v8: the slot now stops 2 mm past the low end (not 0.5: that is where the lip hole ends) and the U runs all the way up (below). When the slot
# ran the full length over a U that only reached U_TOP, the exact solver left a zero-thickness sheet
# at the slot's floor across the middle of the channel (v8 draft: a "plane" over the channel).
slot = [ax(s, h) + X*x for x in (-W_SLOT, W_SLOT) for s in (-80.0, 2.0) for h in (SLOT_FROM, 150)]
boolean(body, hull("channel", slot), 'DIFFERENCE')

# 3. Channel below the axis: the smooth U, from the lip up.
# v22: on past the toy's high end, out of the rock (v17), so the hump hole has nothing to cut
boolean(body, u_channel_loft("channel_u", HH, 0.0, s_end + CHANNEL_RUNOUT, 150.0), 'DIFFERENCE')

# 4. The hole along the axis through the lip (the U notch), so the toy's open low end stays clear.
boolean(body, round_hole("lip_hole", LIP_HOLE/2, -80.0, 0.5, -HH + STOPPER_H + LIP_HOLE/2), 'DIFFERENCE')

# 5. v12: smooth every edge last, after all the cuts, so no boolean runs on a bevelled mesh (in
#    v7 to v11 a cut after the round kept failing). SMOOTH_R on every edge sharper than SMOOTH_ANGLE:
#    the rock's seams, the channel rims, the stopper, the hole rims. Then a small chamfer round the
#    bed edge against elephant's foot. v22: one pass (v13 ran a second 2 mm pass on the stopper,
#    also 2 mm; v19 found the split left creases at the low end).
round_edges(body, SMOOTH_R, SMOOTH_ANGLE, min_len=CUT_MIN_LEN, max_z=CUT_MAX_Z)
if BED_CHAMFER > 0:
    bm = bmesh.new(); bm.from_mesh(body.data)
    bed = [e for e in bm.edges if e.is_manifold and all(v.co.z < 0.01 for v in e.verts)]
    bmesh.ops.bevel(bm, geom=bed, offset=BED_CHAMFER, offset_type='OFFSET', segments=1, profile=0.5,
                    affect='EDGES', clamp_overlap=False)
    bm.to_mesh(body.data); bm.free()
    report("bed_chamfer", "BEVEL", body)

# 6. v12: voxel remesh, then decimate. The rounds fold a few thin slivers where they meet (bevel with
#    clamp-overlap off); the remesh rebuilds the surface as one clean solid, and softens what is left
#    of any edge by about a voxel. The bed stays flat at z = 0.
# v22: done on a signed distance grid instead of the Remesh modifier, so the low end can be opened
#    on the way: grid g (the body), grid o (g eroded then dilated by OPEN_R), and the surface of
#    (1 - w) g + w o, where w is 1 round the stopper and fades to 0 along the axis and toward the bed.
#    The opening only removes material, so the toy's fit can only get looser.
BAND = int(OPEN_R/VOXEL) + 14   # narrow band, voxels each side: the opening works within it
def sdf_open(ob):
    ng = bpy.data.node_groups.new("open_low_end", 'GeometryNodeTree')
    ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = ng.nodes, ng.links
    gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
    sdf = N.new('GeometryNodeMeshToSDFGrid')
    sdf.inputs['Voxel Size'].default_value = VOXEL
    sdf.inputs['Band Width'].default_value = BAND
    L.new(gi.outputs[0], sdf.inputs['Mesh'])
    ero = N.new('GeometryNodeSDFGridOffset'); ero.inputs['Distance'].default_value = -OPEN_R
    dil = N.new('GeometryNodeSDFGridOffset'); dil.inputs['Distance'].default_value = OPEN_R
    L.new(sdf.outputs[0], ero.inputs['Grid']); L.new(ero.outputs[0], dil.inputs['Grid'])
    pos = N.new('GeometryNodeInputPosition')
    sg = N.new('GeometryNodeSampleGrid'); L.new(sdf.outputs[0], sg.inputs['Grid']); L.new(pos.outputs[0], sg.inputs['Position'])
    so = N.new('GeometryNodeSampleGrid'); L.new(dil.outputs[0], so.inputs['Grid']); L.new(pos.outputs[0], so.inputs['Position'])
    # s along the axis from the toy's low end, and height
    sub = N.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'
    L.new(pos.outputs[0], sub.inputs[0]); sub.inputs[1].default_value = P0
    dot = N.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    L.new(sub.outputs[0], dot.inputs[0]); dot.inputs[1].default_value = u
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(pos.outputs[0], sep.inputs[0])
    ws = N.new('ShaderNodeMapRange'); ws.interpolation_type = 'SMOOTHSTEP'
    L.new(dot.outputs['Value'], ws.inputs['Value'])
    ws.inputs['From Min'].default_value, ws.inputs['From Max'].default_value = OPEN_S0, OPEN_S1
    ws.inputs['To Min'].default_value, ws.inputs['To Max'].default_value = 1.0, 0.0
    wz = N.new('ShaderNodeMapRange'); wz.interpolation_type = 'SMOOTHSTEP'
    L.new(sep.outputs['Z'], wz.inputs['Value'])
    wz.inputs['From Min'].default_value, wz.inputs['From Max'].default_value = OPEN_Z0, OPEN_Z1
    w = N.new('ShaderNodeMath'); w.operation = 'MULTIPLY'
    L.new(ws.outputs['Result'], w.inputs[0]); L.new(wz.outputs['Result'], w.inputs[1])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'FLOAT'
    L.new(w.outputs[0], mix.inputs['Factor']); L.new(sg.outputs['Value'], mix.inputs['A']); L.new(so.outputs['Value'], mix.inputs['B'])
    f2g = N.new('GeometryNodeFieldToGrid'); f2g.data_type = 'FLOAT'
    f2g.grid_items.new('FLOAT', "SDF")
    L.new(sdf.outputs[0], f2g.inputs['Topology']); L.new(mix.outputs['Result'], f2g.inputs[1])
    # Field to Grid only fills the band's active voxels; the rest reads as outside, which left a
    # hollow shell one band deep (v22 draft). So union it with the body shrunk to just inside the
    # band: that fills the core, and lies deeper than anything the opening removes (at most OPEN_R).
    core = N.new('GeometryNodeSDFGridOffset'); core.inputs['Distance'].default_value = -(BAND*VOXEL - 1.5)
    L.new(sdf.outputs[0], core.inputs['Grid'])
    uni = N.new('GeometryNodeSDFGridBoolean'); uni.operation = 'UNION'
    L.new(f2g.outputs[0], uni.inputs[1]); L.new(core.outputs[0], uni.inputs[1])   # union: one multi-input
    g2m = N.new('GeometryNodeGridToMesh'); g2m.inputs['Threshold'].default_value = 0.0
    L.new(uni.outputs[0], g2m.inputs['Grid']); L.new(g2m.outputs[0], go.inputs[0])
    bpy.context.view_layer.objects.active = ob
    mod = ob.modifiers.new("open", 'NODES'); mod.node_group = ng
    bpy.ops.object.modifier_apply(modifier="open")
    report("sdf_open", "GRID", ob)
bpy.context.view_layer.objects.active = body
sdf_open(body)
# v13: relax the dense surface. Flat facets stay flat; every edge and corner rounds out further.
vg = body.vertex_groups.new(name="relax")
for v in body.data.vertices:
    w = min(max((v.co.z - RELAX_FROM_Z)/RELAX_FROM_Z, 0.0), 1.0)
    if w > 0:
        vg.add([v.index], w, 'REPLACE')
mod = body.modifiers.new("relax", 'SMOOTH'); mod.factor = RELAX_FACTOR; mod.iterations = RELAX_ITER; mod.vertex_group = "relax"
bpy.ops.object.modifier_apply(modifier="relax")
report("relax", "SMOOTH", body)
mod = body.modifiers.new("dec", 'DECIMATE'); mod.decimate_type = 'COLLAPSE'; mod.ratio = DECIMATE
bpy.ops.object.modifier_apply(modifier="dec")
report("decimate", "COLLAPSE", body)

# Sanity checks
bm = bmesh.new(); bm.from_mesh(body.data)
nonman = [e for e in bm.edges if not e.is_manifold]
vol = bm.calc_volume()
bb = [body.matrix_world @ Vector(c) for c in body.bound_box]
print("NONMANIFOLD", len(nonman), "VOLUME_mm3", round(vol, 1),
      "BBOX", [round(max(c[i] for c in bb) - min(c[i] for c in bb), 2) for i in range(3)])
print("LOW_END_AXIS_Z", round(ax(0).z, 2), "HIGH_END_AXIS_Z", round(ax(s_end).z, 2),
      "CHANNEL_W low/mid/high", round(2*R, 2), round(2*chan_half(POD_L/2), 2), round(2*chan_half(s_end), 2), "SLOT_W", round(2*W_SLOT, 2),
      "STOPPER_H", STOPPER_H)
bm.free()
# v14: material thickness by ray casts on the final mesh: the walls beside the toy at its axis height
# and the floor under it, at a few points along the axis, plus the stopper beyond the toy's low end.
from mathutils.bvhtree import BVHTree
tree = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
def thick(start, d):
    hit = tree.ray_cast(start, d)
    if hit[0] is None:
        return None
    back = tree.ray_cast(hit[0] + d*0.01, d)
    return round((back[0] - hit[0]).length, 1) if back[0] is not None else None
for s in (10.0, POD_L/2, POD_L - 10.0):
    w = chan_half(s)
    print("THICK s", s, "wall-x", thick(ax(s) + X*(w - 1), X), "wall+x", thick(ax(s) - X*(w - 1), -X),
          "floor", thick(ax(s, -HH + 1), -n), "floor_z", round(ax(s, -HH).z, 1))
for h in (5.0, 15.0, 20.0, 25.0, 28.0, 31.0, 34.0):
    print("THICK stopper at", h, "above floor: along the axis", thick(ax(1.0, -HH + h), -u))
# v22: the stopper's height in the middle: the highest point along the toy's end face that still
# has material beyond it
top = max((h/2 for h in range(0, 120) if thick(ax(1.0, -HH + h/2), -u)), default=None)
print("STOPPER_TOP_mm", top, "SLIDE", SLIDE, "LEVEL", LEVEL, "OPEN_R", OPEN_R,
      "FLOOR_LOW_Z", round(ax(0, -HH).z, 1), "LOW_AXIS_Z", round(ax(0).z, 1))

# Stand-in pod: the device model, back end down against the lip, its bottom on the channel floor
# (hidden, not exported). Device axes: Y along the length (back at -Y), Z up from its bottom face.
bpy.ops.wm.stl_import(filepath=DEVICE_STL)
pod = bpy.context.selected_objects[0]
pod.name = "GushStandIn"
place = Matrix((X.to_4d(), u.to_4d(), n.to_4d(), Vector((0, 0, 0, 1)))).transposed()
place.translation = ax(POD_L/2, -HH)   # device centre (y = 0) at s = L/2; its bottom (z = 0) resting on the floor
pod.matrix_world = place
bpy.context.view_layer.update()
# Clash check: the holder intersected with a copy of the device should be empty.
probe = body.copy(); probe.data = body.data.copy(); sc.collection.objects.link(probe)
devcopy = pod.copy(); devcopy.data = pod.data.copy(); sc.collection.objects.link(devcopy)
devcopy.data.transform(devcopy.matrix_world); devcopy.matrix_world = Matrix.Identity(4)
bpy.context.view_layer.objects.active = probe
mod = probe.modifiers.new("clash", 'BOOLEAN'); mod.operation = 'INTERSECT'; mod.object = devcopy; mod.solver = 'EXACT'
bpy.ops.object.modifier_apply(modifier="clash")
bm = bmesh.new(); bm.from_mesh(probe.data)
print("CLASH_mm3", round(abs(bm.calc_volume()), 1)); bm.free()
bpy.data.objects.remove(probe); bpy.data.objects.remove(devcopy)
pod.hide_set(True); pod.hide_render = True

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.save_as_mainfile(filepath=out + ".blend")
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
bpy.ops.wm.stl_export(filepath=out + ".stl", export_selected_objects=True, global_scale=1.0, apply_modifiers=True)
print("WROTE", out)
