"""Gush 2 holder v5: v4's layout in a low-poly industrial style, every edge softened.

Same layout as v4 (and the Handy holder, hardware/handy-holder/): a loaf 130 x 129 x 81 mm with a
straight-walled channel along its length, floor sloping 30 deg, rising to a hump at the high end.
The Gush 2 is a tube, open at both ends; it points down the ramp and rests on a U-shaped lip at the
low end, with a hole along the axis through the lip and the hump so both ends stay clear.

The style: the body is a faceted D (a few flat planes instead of a curve) with chamfered ends, the
channel is a 16-sided prism with a flat floor facet and straight walls above, the end holes are 12-sided, and a
the body's edges are rounded 3 mm and the rims of every cut 1 mm (bed edges stay square).

Build (from the repo root):  blender -b --python hardware/gush-holder/gush_holder_v5_current.py -- hardware/gush-holder/gush_holder_v5_current
Axes:   X across the pod, Y along the channel (up the ramp, toward the hump), Z up. Units mm.
        s runs along the pod axis from the low end (s = 0) to the high end (s = POD_L).
The .blend also holds a hidden stand-in of the pod ("GushStandIn") to check the fit; it is not exported.
"""
import bpy, bmesh, sys
from math import radians, sin, cos, pi
from mathutils import Vector, Matrix

# The Gush 2. From the spec sheet only; replace with caliper readings (see README).
POD_L = 106.0         # length, end to end
POD_D = 54.0          # outside diameter
OPENING_D = 33.0      # bore, open at both ends

# Channel and lip
CLEAR = 1.0           # clearance from the tube to each channel facet
TILT = 30.0           # pod axis above horizontal, degrees (the Handy holder's floor is 30.0)
UNDER = 16.0          # channel floor's lowest point (at the lip) above the bed
LIP_T = 5.0           # lip thickness along the axis
LIP_HOLE = 42.0       # lip and hump hole, across the flats: the 33 mm bore plus 4.5 mm all round
CH_SIDES = 16         # channel prism sides; a flat facet at the bottom and one on each side at axis height
HOLE_SIDES = 12

# Body: a faceted D across X (half profile, x >= 0, bed to top), straight along Y, chamfered ends
PROFILE = [(65.0, 0.0), (65.0, 16.0), (57.0, 50.0), (40.0, 72.0), (22.0, 81.0)]
BODY_L = 129.0
END_CHAMFER = 8.0     # the end faces are inset this much at their edges (45 deg chamfer)

# Softening. Two passes, both with clamp-overlap OFF: with it on, Blender shrank the whole bevel to
# fit the narrowest gap and it came out near zero (first v5 build).
BODY_ROUND = 3.0      # round on the faceted body's own edges, applied before any cut
CUT_ROUND = 1.0       # round on the edges the cuts leave (channel and hole rims)
CUT_MIN_LEN = 2.0     # skip cut edges shorter than this: rounding the short ones where the hump hole
                      # meets the channel end folded a paper-thin flap there (v5 draft)
CUT_MAX_Z = 78.0      # and cut edges above this: the hump hole leaves the hump very thin at its top,
                      # where the round folded a 0.2 mm sliver (the top already has the body round)
ROUND_SEGS = 4
ROUND_ANGLE = 10.0    # edges sharper than this get rounded (the facet seams are 13 deg and up)

R = POD_D/2 + CLEAR                   # channel inradius: every facet sits CLEAR off the tube
R_CH = R / cos(pi/CH_SIDES)           # channel circumradius (its corners)
W_SLOT = R                            # channel wall half-width above the axis: in the plane of the prism's
                                      # side facet, so wall and facet are one flat face (a wall just past the
                                      # prism's corner left a 0.2 mm ledge the rim round folded over, v5 draft)
SLOT_FROM = 1.0                       # walls start this far above the axis, inside the side facet
R_HOLE = (LIP_HOLE/2) / cos(pi/HOLE_SIDES)
t = radians(TILT)
u = Vector((0, cos(t), sin(t)))       # pod axis, low end to high end
n = Vector((0, -sin(t), cos(t)))      # up, perpendicular to the axis
X = Vector((1, 0, 0))
y_low, y_high = -BODY_L/2, BODY_L/2
A = max(x for x, _ in PROFILE)
H = max(z for _, z in PROFILE)

# Place the low end (s = 0) so the channel's floor facet there is UNDER above the bed and the lip's
# top edge meets the low end face.
P0 = Vector((0, y_low + LIP_T*cos(t) + R*sin(t), UNDER + R*cos(t)))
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

def hull(name, pts):
    bm = bmesh.new()
    res = bmesh.ops.convex_hull(bm, input=[bm.verts.new(p) for p in pts])
    # drop points that ended up inside the hull, and point every face outward: the exact solver
    # reads winding
    loose = {g for g in res["geom_interior"] + res["geom_unused"] if isinstance(g, bmesh.types.BMVert)}
    bmesh.ops.delete(bm, geom=list(loose), context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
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

def round_edges(ob, offset, min_angle_deg, keep_bed=True, min_len=0.0, max_z=1e9):
    """Bevel every manifold edge sharper than min_angle_deg. Edges lying on the bed stay square, so
    the first layer stays flat."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    edges = [e for e in bm.edges if e.is_manifold and e.calc_face_angle(0.0) > radians(min_angle_deg)
             and e.calc_length() >= min_len and (e.verts[0].co.z + e.verts[1].co.z)/2 <= max_z
             and not (keep_bed and all(v.co.z < 0.01 for v in e.verts))]
    bmesh.ops.bevel(bm, geom=edges, offset=offset, offset_type='OFFSET', segments=ROUND_SEGS, profile=0.5,
                    affect='EDGES', clamp_overlap=False)
    bm.to_mesh(ob.data); bm.free()
    report(f"round_{offset}", "BEVEL", ob)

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
assert ax(s_end).y < y_high - 10, "no hump left past the pod: lengthen BODY_L or lower TILT"

# 1. Body: the faceted D at both ends, inset by END_CHAMFER at the very end faces.
full = PROFILE + [(-x, z) for x, z in PROFILE]
def inset(x, z):
    return (x*(A - END_CHAMFER)/A, z*(H - END_CHAMFER)/H)
pts = []
for y_end, sgn in ((y_low, 1), (y_high, -1)):
    pts += [(x, y_end + sgn*END_CHAMFER, z) for x, z in full]
    pts += [(inset(x, z)[0], y_end, inset(x, z)[1]) for x, z in full]
body = hull("GushHolder", pts)
report("body", "HULL", body)
round_edges(body, BODY_ROUND, ROUND_ANGLE)

# 2. Channel above the pod axis, from out through the low end face (the lip is a U under the tube's
#    lower rim, so its hole has no overhanging arch) to just past the channel's high end. Cut
#    BEFORE the channel prism (v3: cut after it, the exact solver returned the cutter itself).
slot = [ax(s, h) + X*x for x in (-W_SLOT, W_SLOT) for s in (-80.0, s_end + 0.5) for h in (SLOT_FROM, 150)]
boolean(body, hull("channel", slot), 'DIFFERENCE')

# 3. Channel below the axis: the 16-sided prism, flat floor facet, from the lip to the hump.
boolean(body, prism("channel_prism", R_CH, CH_SIDES, 0.0, s_end, flat_sides=True), 'DIFFERENCE')

# 4. Holes along the axis through the lip and the hump, so both open ends stay clear. Flat sides at
#    axis height: a corner there sat 1 mm under the walls' start and the rim round folded into it.
boolean(body, prism("lip_hole", R_HOLE, HOLE_SIDES, -80.0, 0.5, flat_sides=True), 'DIFFERENCE')
boolean(body, prism("hump_hole", R_HOLE, HOLE_SIDES, s_end - 0.5, s_end + 80.0, flat_sides=True), 'DIFFERENCE')

# 5. Soften the rims the cuts left. The pass skips the body round's own small seams (under
#    ROUND_ANGLE) and the bed edges.
round_edges(body, CUT_ROUND, 30.0, min_len=CUT_MIN_LEN, max_z=CUT_MAX_Z)
# Sanity checks
bm = bmesh.new(); bm.from_mesh(body.data)
nonman = [e for e in bm.edges if not e.is_manifold]
vol = bm.calc_volume()
bb = [body.matrix_world @ Vector(c) for c in body.bound_box]
print("NONMANIFOLD", len(nonman), "VOLUME_mm3", round(vol, 1),
      "BBOX", [round(max(c[i] for c in bb) - min(c[i] for c in bb), 2) for i in range(3)])
print("LOW_END_AXIS_Z", round(ax(0).z, 2), "HIGH_END_AXIS_Z", round(ax(s_end).z, 2),
      "CHANNEL_FLATS", round(2*R, 2), "CHANNEL_CORNERS", round(2*R_CH, 2), "SLOT_W", round(2*W_SLOT, 2),
      "LIP_RIM_ON_POD", round(POD_D/2 - LIP_HOLE/2, 2), "HUMP_DEPTH_Y", round(y_high - ax(s_end + 0.5).y, 2))
bm.free()

# Stand-in pod: a tube resting on the floor facet and the lip (hidden, not exported).
P0 = P0 - n*CLEAR                     # tube resting on the floor facet
pod = cylinder("GushStandIn", POD_D/2, 0.0, POD_L)
boolean(pod, cylinder("pod_bore", OPENING_D/2, -1.0, POD_L + 1.0), 'DIFFERENCE')
pod.hide_set(True); pod.hide_render = True

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.save_as_mainfile(filepath=out + ".blend")
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
bpy.ops.wm.stl_export(filepath=out + ".stl", export_selected_objects=True, global_scale=1.0, apply_modifiers=True)
print("WROTE", out)
