"""Gush 2 holder v4: the Handy holder's form, with the Gush 2 pointing down the ramp.

Same loaf as hardware/handy-holder/: a rounded D-shaped body, 130 x 129 x 81 mm, with a
straight-walled channel along its length whose floor slopes at 30 deg, rising to a solid hump at the
high end. The Gush 2 is a tube, open at both ends. It lies in the channel with one end low, facing
out of the low end face, and the other end high, just short of the hump. A ring-shaped lip at the
low end stops it sliding out (gravity pushes it down the ramp onto the lip). The lip is a U under
the pod's lower rim, open on top like the channel, so it prints without supports. Both the lip and the
hump have a hole along the axis wider than the pod's bore, so both openings stay clear. The channel
walls are straight above the pod's axis, so the pod lifts out.

Build (from the repo root):  blender -b --python hardware/gush-holder/gush_holder_v4_current.py -- hardware/gush-holder/gush_holder_v4_current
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
CLEAR = 1.0           # per-side clearance around the pod (loose: it should lift straight out)
TILT = 30.0           # pod axis above horizontal, degrees (the Handy holder's floor is 30.0)
UNDER = 16.0          # pocket floor's lowest point (at the lip) above the bed
LIP_T = 5.0           # lip thickness along the axis
LIP_HOLE = 42.0       # lip and hump hole diameter: the pod's 33 mm bore plus 4.5 mm all round


# Body: a D-shaped loaf (half ellipse across X, flat on the bed, straight along Y), the Handy holder's size
BODY_W = 130.0
BODY_H = 81.0
BODY_L = 129.0
SEG = 96

R = POD_D/2 + CLEAR
t = radians(TILT)
u = Vector((0, cos(t), sin(t)))       # pod axis, low end to high end
n = Vector((0, -sin(t), cos(t)))      # up, perpendicular to the axis
y_low, y_high = -BODY_L/2, BODY_L/2

# Place the opening end (s = 0) so the pocket floor there is UNDER above the bed and the lip's top
# edge meets the low end face.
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
    return obj(name, bm)

def boolean(target, ob, op):
    # one boolean per piece (see the 3D-printing repo's CLAUDE.md: overlapping hulls in one operand misbehave)
    bpy.context.view_layer.objects.active = target
    mod = target.modifiers.new(ob.name, 'BOOLEAN'); mod.operation = op; mod.object = ob; mod.solver = 'EXACT'
    name = ob.name
    bpy.ops.object.modifier_apply(modifier=name)
    bpy.data.objects.remove(ob)
    bm = bmesh.new(); bm.from_mesh(target.data)
    zs = [v.co.z for v in bm.verts]
    print("STEP", name, op, "nonmanifold", sum(not e.is_manifold for e in bm.edges),
          "z", round(min(zs), 1), round(max(zs), 1))
    bm.free()

def along_axis(s_mid):
    # local Z -> pod axis, turned half a segment so no ring vertex lies in the channel-wall plane
    return (Matrix.Translation(ax(s_mid)) @ Matrix.Rotation(-(pi/2 - t), 4, 'X')
            @ Matrix.Rotation(pi/SEG, 4, 'Z'))

def cylinder(name, r, s0, s1):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=SEG, radius1=r, radius2=r, depth=s1 - s0,
                          matrix=along_axis((s0 + s1)/2))
    return obj(name, bm)

def sphere(name, r, s):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=SEG, v_segments=SEG//2, radius=r, matrix=along_axis(s))
    return obj(name, bm)

s_end = POD_L + CLEAR                 # pocket's high end (1 mm of axial play)
assert ax(s_end).y < y_high - 10, "no hump left past the pod: lengthen BODY_L or lower TILT"

# 1. Body: half-ellipse profile across X, straight along Y over the whole length.
A = BODY_W/2
prof = [(A*cos(pi*i/SEG), BODY_H*sin(pi*i/SEG)) for i in range(SEG + 1)]
body = hull("GushHolder", [(x, y, z) for (x, z) in prof for y in (y_low, y_high)])

# 2. Channel above the pod axis, from out through the low end face (so the lip is a U under the
#    pod's lower rim and its hole has no overhanging arch to print) to just past the pocket's high
#    end. Cut BEFORE the pocket (v3: cut after it, the exact solver returned the channel block
#    itself). The 0.5 mm offset keeps its end face off the pocket's. What is left past it is the hump.
slot = [ax(s, h) + Vector((x, 0, 0)) for x in (-R, R) for s in (-80.0, s_end + 0.5) for h in (0.01, 150)]
boolean(body, hull("channel", slot), 'DIFFERENCE')

# 3. Pocket: a plain cylinder from the lip to the hump (the pod is a tube with flat ends).
boolean(body, cylinder("pocket_cyl", R, 0.0, s_end), 'DIFFERENCE')

# 4. Holes along the axis through the lip and through the hump, so both open ends stay clear.
boolean(body, cylinder("lip_hole", LIP_HOLE/2, -80.0, 0.5), 'DIFFERENCE')
boolean(body, cylinder("hump_hole", LIP_HOLE/2, s_end - 0.5, s_end + 80.0), 'DIFFERENCE')
# Sanity checks
bm = bmesh.new(); bm.from_mesh(body.data)
nonman = [e for e in bm.edges if not e.is_manifold]
vol = bm.calc_volume()
bb = [body.matrix_world @ Vector(c) for c in body.bound_box]
print("NONMANIFOLD", len(nonman), "VOLUME_mm3", round(vol, 1),
      "BBOX", [round(max(c[i] for c in bb) - min(c[i] for c in bb), 2) for i in range(3)])
hole_bottom_at_face = None
for i in range(2001):                 # where the lip hole's bottom line crosses the low end face
    s = -80 + i*0.05
    p = ax(s, -LIP_HOLE/2)
    if p.y >= y_low:
        hole_bottom_at_face = p.z; break
print("LOW_END_AXIS_Z", round(ax(0).z, 2), "LOW_END_Y", round(ax(0).y, 2),
      "HIGH_END_Y", round(ax(s_end).y, 2), "HIGH_END_AXIS_Z", round(ax(s_end).z, 2),
      "HUMP_DEPTH_Y", round(y_high - ax(s_end + 0.5).y, 2),
      "LIP_RIM_ON_POD", round(POD_D/2 - LIP_HOLE/2, 2), "OPENING_MARGIN", round((LIP_HOLE - OPENING_D)/2, 2),
      "HOLE_BOTTOM_Z_AT_FACE", round(hole_bottom_at_face, 2) if hole_bottom_at_face is not None else None,
      "POD_CG_Y", round(ax(POD_L/2).y, 2))
bm.free()

# Stand-in pod: a tube resting on the floor and the lip (hidden, not exported), to eyeball the fit.
P0 = P0 - n*CLEAR
pod = cylinder("GushStandIn", POD_D/2, 0.0, POD_L)
boolean(pod, cylinder("pod_bore", OPENING_D/2, -1.0, POD_L + 1.0), 'DIFFERENCE')
pod.hide_set(True); pod.hide_render = True
out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.save_as_mainfile(filepath=out + ".blend")
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
bpy.ops.wm.stl_export(filepath=out + ".stl", export_selected_objects=True, global_scale=1.0, apply_modifiers=True)
print("WROTE", out)
