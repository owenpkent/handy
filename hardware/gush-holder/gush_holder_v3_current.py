"""Gush 2 holder v3: a stand for the Lovense Gush 2 shaped like the Handy holder.

Same form as hardware/handy-holder/: a rounded D-shaped loaf, 130 x 129 x 81 mm, with a straight-walled
channel along its whole length whose floor slopes at 30 deg. The pod lies in the channel with its
closed end low, against a domed stop under a solid hump, and its opening end high, flush with the
far end face. The channel walls are straight above the pod's axis, so the pod lifts straight out.

Build (from the repo root):  blender -b --python hardware/gush-holder/gush_holder_v3_current.py -- hardware/gush-holder/gush_holder_v3_current
Axes:   X across the pod, Y along the channel (toward the opening end), Z up. Units mm.
The .blend also holds a hidden stand-in of the pod ("GushStandIn") to check the fit; it is not exported.
"""
import bpy, bmesh, sys
from math import radians, sin, cos, tan, pi
from mathutils import Vector, Matrix

# The Gush 2. From the spec sheet only; replace with caliper readings (see README).
POD_L = 106.0         # length, closed end to opening end
POD_D = 54.0          # widest diameter
OPENING_D = 33.0      # opening at the front end (stand-in only)

# Channel
CLEAR = 1.0           # per-side clearance around the pod (loose: it should lift straight out)
TILT = 30.0           # pod axis above horizontal, degrees (the Handy holder's floor is 30.0)
UNDER = 10.0          # solid under the pocket's lowest point (back of the dome)
END_INSET = 0.0       # pod's opening end this far inside the far end face (0 = flush)

# Body: a D-shaped loaf (half ellipse across X, flat on the bed, straight along Y), the Handy holder's size
BODY_W = 130.0
BODY_H = 81.0
BODY_L = 129.0
SEG = 96

R = POD_D/2 + CLEAR
t = radians(TILT)
u = Vector((0, cos(t), sin(t)))       # pod axis, back to front
n = Vector((0, -sin(t), cos(t)))      # up, perpendicular to the axis

# Place the pod's closed end (s = 0 on the axis) so the dome's lowest point is UNDER above the bed and
# the pod's opening end (at s = CLEAR + POD_L) sits END_INSET inside the far end face.
P0 = Vector((0, BODY_L/2 - END_INSET - (POD_L + CLEAR)*cos(t), UNDER + R - R*sin(t)))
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
    # reads winding, and a hull with mixed normals once came back as junk (v1 draft, flat-top build)
    loose = [g for g in res["geom_interior"] + res["geom_unused"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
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

# 1. Body: half-ellipse profile across X, straight along Y over the whole length.
y_back, y_front = -BODY_L/2, BODY_L/2
A = BODY_W/2
prof = [(A*cos(pi*i/SEG), BODY_H*sin(pi*i/SEG)) for i in range(SEG + 1)]
body = hull("GushHolder", [(x, y, z) for (x, z) in prof for y in (y_back, y_front)])
dome_rear = ax(R).y - R
assert dome_rear - y_back > 4, "no room for the stop behind the pod: lengthen BODY_L or lower TILT"
# 2. Channel above the pod axis, cut BEFORE the pocket: cut after it (as v2 did), on this longer
#    loaf the exact solver returned the channel block itself instead of the loaf minus it.
#    Channel: straight walls 2R apart, open to the top, so the pod lifts out.
#    Starts 0.5 mm in from the pocket's end (the pod's tip sits CLEAR = 1 mm in, so it still lifts
#    out); at exactly s = 0 the back face runs through the dome's pole vertex and the exact solver
#    returns junk. The material behind it stays as the back stop's upper part.
slot = [ax(s, h) + Vector((x, 0, 0)) for x in (-R, R) for s in (0.5, POD_L + 45) for h in (0.01, 150)]
boolean(body, hull("channel", slot), 'DIFFERENCE')

# 3. Pocket: domed back (sphere centred one radius in from the closed end) and a cylinder that runs
#    out past the front. Cut separately.
boolean(body, cylinder("pocket_cyl", R, R, POD_L + 60), 'DIFFERENCE')
boolean(body, sphere("pocket_dome", R, R), 'DIFFERENCE')

# Sanity checks
bm = bmesh.new(); bm.from_mesh(body.data)
nonman = [e for e in bm.edges if not e.is_manifold]
vol = bm.calc_volume()
bb = [body.matrix_world @ Vector(c) for c in body.bound_box]
print("NONMANIFOLD", len(nonman), "VOLUME_mm3", round(vol, 1),
      "BBOX", [round(max(c[i] for c in bb) - min(c[i] for c in bb), 2) for i in range(3)])
end = ax(POD_L + CLEAR)                       # opening end, on the axis
floor_end = end.z - R*cos(t)                  # pocket floor under it
cheek_top = BODY_H*(1 - (R/A)**2) ** 0.5      # where the ellipse meets the channel walls
print("POCKET_LOW_Z", round(ax(R).z - R, 2), "STOP_BEHIND_DOME", round(dome_rear - y_back, 2),
      "OPENING_END_Y", round(end.y, 2), "AXIS_Z_AT_OPENING", round(end.z, 2),
      "FLOOR_Z_AT_OPENING", round(floor_end, 2), "CHEEK_TOP_Z", round(cheek_top, 2),
      "POD_CG_Y", round(ax(POD_L/2).y, 2))
bm.free()

# Stand-in pod resting on the pocket floor (hidden, not exported), to eyeball the fit in the .blend.
P0 = P0 - n*CLEAR + u*CLEAR
pod = cylinder("GushStandIn", POD_D/2, POD_D/2, POD_L)
boolean(pod, sphere("pod_dome", POD_D/2, POD_D/2), 'UNION')
boolean(pod, cylinder("pod_opening", OPENING_D/2, POD_D/2, POD_L + 1), 'DIFFERENCE')
pod.hide_set(True); pod.hide_render = True

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.save_as_mainfile(filepath=out + ".blend")
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
bpy.ops.wm.stl_export(filepath=out + ".stl", export_selected_objects=True, global_scale=1.0, apply_modifiers=True)
print("WROTE", out)
