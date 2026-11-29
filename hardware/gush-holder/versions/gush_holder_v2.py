"""Gush 2 holder v2: a stand that holds the Lovense Gush 2 tilted, styled after the Handy holder.

Like hardware/handy-holder/ (a D-shaped loaf with a straight-walled channel whose floor slopes at 30 deg),
the body is a D-shaped loaf and the pod lies in a channel cut down through it at TILT degrees. The
pod's closed end sits deep at the back against a domed back stop; its opening end rises out of
the front of the loaf. The channel walls are straight above the pod's axis, so the pod lifts
straight out. v2 dropped v1's strap tunnel: the base under the channel is solid.

Build (from the repo root):  blender -b --python hardware/gush-holder/gush_holder_v2_current.py -- hardware/gush-holder/gush_holder_v2_current
Axes:   X across the pod, Y toward the user (the opening end), Z up. Units mm.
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
UNDER = 14.0          # solid under the pocket's lowest point (back of the dome)
BACK = 4.0            # back stop behind the dome, at its rearmost point
CRADLE_LEN = 75.0     # body front face, measured along the axis from the pod's closed end; the rest overhangs

# Body: a D-shaped loaf (half ellipse across X, flat on the bed, straight along Y)
BODY_W = 124.0        # the Handy holder is 130
BODY_H = 82.0         # the Handy holder is 81
TOP_CAP = 68.0        # flat top: cut off above this so each cheek ends in a ledge, not a knife edge
SEG = 96

R = POD_D/2 + CLEAR
t = radians(TILT)
u = Vector((0, cos(t), sin(t)))       # pod axis, back to front
n = Vector((0, -sin(t), cos(t)))      # up, perpendicular to the axis

# Place the pod's closed end (s = 0 on the axis) so the dome's lowest point is UNDER above the bed.
P0 = Vector((0, 0, UNDER + R - R*sin(t)))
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

# 1. Body: half-ellipse profile across X, straight along Y from the back stop to the front face.
y_back = ax(R).y - R - BACK                 # dome's rearmost point, minus the back stop
y_front = ax(CRADLE_LEN).y
A = BODY_W/2
# The flat top is cut in the profile itself (a boolean cap here confused the later channel cut).
x_cap = A*(1 - (TOP_CAP/BODY_H)**2) ** 0.5
prof = [(A*cos(pi*i/SEG), BODY_H*sin(pi*i/SEG)) for i in range(SEG + 1)]
prof = [p for p in prof if p[1] < TOP_CAP] + [(x_cap, TOP_CAP), (-x_cap, TOP_CAP)]
body = hull("GushHolder", [(x, y, z) for (x, z) in prof for y in (y_back, y_front)])

# 2. Pocket: domed back (sphere centred one radius in from the closed end) and a cylinder that runs
#    out past the front. Cut separately.
boolean(body, cylinder("pocket_cyl", R, R, POD_L + 60), 'DIFFERENCE')
boolean(body, sphere("pocket_dome", R, R), 'DIFFERENCE')

# 3. Channel above the pod axis: straight walls 2R apart, open to the top, so the pod lifts out.
#    Starts 0.5 mm in from the pocket's end (the pod's tip sits CLEAR = 1 mm in, so it still lifts
#    out); at exactly s = 0 the back face runs through the dome's pole vertex and the exact solver
#    returns junk. The material behind it stays as the back stop's upper part.
slot = [ax(s, h) + Vector((x, 0, 0)) for x in (-R, R) for s in (0.5, POD_L + 60) for h in (0.01, 200)]
boolean(body, hull("channel", slot), 'DIFFERENCE')

# Sanity checks
bm = bmesh.new(); bm.from_mesh(body.data)
nonman = [e for e in bm.edges if not e.is_manifold]
vol = bm.calc_volume()
bb = [body.matrix_world @ Vector(c) for c in body.bound_box]
print("NONMANIFOLD", len(nonman), "VOLUME_mm3", round(vol, 1),
      "BBOX", [round(max(c[i] for c in bb) - min(c[i] for c in bb), 2) for i in range(3)])
front_axis = ax(CRADLE_LEN)
wall_at_front = A*(1 - (front_axis.z/BODY_H)**2) ** 0.5 - R if front_axis.z < BODY_H else -R
print("POCKET_LOW_Z", round(ax(R).z - R, 2), "BODY_Y", round(y_back, 2), round(y_front, 2),
      "FRONT_AXIS_Z", round(front_axis.z, 2), "SIDE_WALL_AT_FRONT_AXIS", round(wall_at_front, 2),
      "POD_CG_Y", round(ax(POD_L/2).y, 2),
      "CHEEK_LEDGE", round(A*(1 - (TOP_CAP/BODY_H)**2) ** 0.5 - R, 2))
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
