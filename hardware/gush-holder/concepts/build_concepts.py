"""Four rough Gush 2 holder concepts, each exported with a pod stand-in, for a side-by-side look.
Run: blender -b --python build_concepts.py -- <outdir>
"""
import bpy, bmesh, sys, os
from math import radians, sin, cos, pi
from mathutils import Vector, Matrix

POD_L, POD_D, OPEN_D, CLEAR = 106.0, 54.0, 33.0, 1.0
R = POD_D/2 + CLEAR
SEG = 96
OUT = sys.argv[sys.argv.index("--") + 1]
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def obj(name, bm):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); return ob

def hull(name, pts):
    bm = bmesh.new()
    res = bmesh.ops.convex_hull(bm, input=[bm.verts.new(p) for p in pts])
    loose = {g for g in res["geom_interior"] + res["geom_unused"] if isinstance(g, bmesh.types.BMVert)}
    bmesh.ops.delete(bm, geom=list(loose), context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, bm)

def frame(p, d):
    # local Z -> direction d at point p, turned half a segment to dodge coincident vertices
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    return Matrix.Translation(p) @ rot @ Matrix.Rotation(pi/SEG, 4, 'Z')

def cyl(name, p0, p1, r, seg=SEG):
    bm = bmesh.new(); d = p1 - p0
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=d.length,
                          matrix=frame((p0 + p1)/2, d))
    return obj(name, bm)

def sph(name, c, r, d=Vector((0, 0, 1))):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=SEG, v_segments=SEG//2, radius=r, matrix=frame(c, d))
    return obj(name, bm)

def box(name, lo, hi):
    return hull(name, [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])

def boo(t, o, op):
    bpy.context.view_layer.objects.active = t
    m = t.modifiers.new(o.name, 'BOOLEAN'); m.operation = op; m.object = o; m.solver = 'EXACT'
    bpy.ops.object.modifier_apply(modifier=o.name); bpy.data.objects.remove(o)

def axis(P0, tilt_deg):
    t = radians(tilt_deg)
    return Vector((0, cos(t), sin(t))), Vector((0, -sin(t), cos(t)))

def pocket(t, P0, u, n, slot=True):
    """Pod-shaped pocket (dome + cylinder, open at the front) plus an open slot above the axis."""
    boo(t, cyl("pk_cyl", P0 + u*R, P0 + u*(POD_L + 80), R), 'DIFFERENCE')
    boo(t, sph("pk_dome", P0 + u*R, R, u), 'DIFFERENCE')
    if slot:
        pts = [P0 + u*s + n*h + Vector((x, 0, 0)) for x in (-R, R) for s in (0.5, POD_L + 80) for h in (0.01, 300)]
        boo(t, hull("pk_slot", pts), 'DIFFERENCE')

def pod(P0, u):
    """Stand-in pod, closed end at P0 + CLEAR along u, resting on the pocket floor."""
    a = P0 + u*CLEAR
    p = cyl("pod", a + u*(POD_D/2), a + u*POD_L, POD_D/2)
    boo(p, sph("pod_dome", a + u*(POD_D/2), POD_D/2, u), 'UNION')
    boo(p, cyl("pod_open", a + u*(POD_D/2), a + u*(POD_L + 1), OPEN_D/2), 'DIFFERENCE')
    return p

def export(name, *objs):
    for o in sc.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.ops.wm.stl_export(filepath=os.path.join(OUT, name + ".stl"), export_selected_objects=True)
    bm = bmesh.new(); bm.from_mesh(objs[0].data)
    print("CONCEPT", name, "nonmanifold", sum(not e.is_manifold for e in bm.edges),
          "vol_cm3", round(bm.calc_volume()/1000, 1)); bm.free()
    for o in objs: bpy.data.objects.remove(o)

# ---- A. Upright cup: pod vertical, opening up, on a wide round foot ---------------------------
FLOOR, CUP_H, WALL = 6.0, 55.0, 4.0
a = cyl("A", Vector((0, 0, 0)), Vector((0, 0, CUP_H)), R + WALL)
boo(a, cyl("foot", Vector((0, 0, 0)), Vector((0, 0, 6)), 60), 'UNION')
u = Vector((0, 0, 1)); P0 = Vector((0, 0, FLOOR))
boo(a, cyl("pk", P0 + u*R, P0 + u*200, R), 'DIFFERENCE')
boo(a, sph("pkd", P0 + u*R, R, u), 'DIFFERENCE')
boo(a, box("thumb", (-15, -60, CUP_H - 18), (15, 0, CUP_H + 1)), 'DIFFERENCE')   # finger notch to lift it out
export("A_upright_cup", a); export("A_upright_cup_pod", pod(P0, u))

# ---- B. Adjustable angle: cradle on an axle between two side plates with pin holes --------------
AX_Z, PL_T, TILT = 72.0, 6.0, 30.0
u, n = axis(None, TILT)
C = Vector((0, 0, AX_Z))                      # axle, through the pod axis at s = 40
P0 = C - u*40
b = cyl("B", P0 - u*WALL, P0 + u*75, R + WALL)
boo(b, cyl("pk", P0 + u*R, P0 + u*200, R), 'DIFFERENCE')
boo(b, sph("pkd", P0 + u*R, R, u), 'DIFFERENCE')
pts = [P0 + u*s + n*h + Vector((x, 0, 0)) for x in (-R, R) for s in (0.5, 200) for h in (0.01, 300)]
boo(b, hull("slot", pts), 'DIFFERENCE')
xs = R + WALL + 1
for sgn in (-1, 1):
    x0, x1 = sorted((sgn*xs, sgn*(xs + PL_T)))
    ring = [(x, C.y + 18*cos(2*pi*i/32), C.z + 18*sin(2*pi*i/32)) for i in range(32) for x in (x0, x1)]
    plate = hull("plate", ring + [(x, y, 0) for x in (x0, x1) for y in (-55, 55)])
    boo(plate, cyl("axle_hole", Vector((x0 - 1, C.y, C.z)), Vector((x1 + 1, C.y, C.z)), 4.2, 32), 'DIFFERENCE')
    boo(b, plate, 'UNION')
for ang in (0, 15, 30, 45, 60):               # pin holes on an arc: one per tilt setting
    a_ = radians(ang + 200)
    hp = Vector((0, C.y + 40*cos(a_), C.z + 40*sin(a_)))
    if hp.z > 12:
        boo(b, cyl("pin", Vector((-xs - PL_T - 1, hp.y, hp.z)), Vector((xs + PL_T + 1, hp.y, hp.z)), 3.2, 32), 'DIFFERENCE')
boo(b, box("base", (-xs - PL_T, -55, 0), (xs + PL_T, 55, 5)), 'UNION')
boo(b, cyl("axle", Vector((-xs - PL_T - 4, C.y, C.z)), Vector((xs + PL_T + 4, C.y, C.z)), 4.0, 32), 'UNION')
export("B_adjustable_angle", b); export("B_adjustable_angle_pod", pod(P0, u))

# ---- C. Lap saddle: arched underside to sit across the lap, pod at 30 deg on top -----------------
u, n = axis(None, 30)
c = hull("C", [(x*sx, y*sy, z) for sx in (-1, 1) for sy in (-1, 1)
               for (x, y, z) in ((75, 55, 0), (70, 50, 52), (62, 42, 58))])
boo(c, cyl("arch", Vector((0, -80, -230)), Vector((0, 80, -230)), 248), 'DIFFERENCE')   # 18 mm arch underneath
P0 = Vector((0, -40, 32 + R - R*sin(radians(30))))
pocket(c, P0, u, n)
export("C_lap_saddle", c); export("C_lap_saddle_pod", pod(P0, u))

# ---- D. Ring on a post: an open-top ring grips the pod's middle, slim post, wide foot -------------
u, n = axis(None, 30)
RC = Vector((0, 0, 66.0))                     # ring centre on the pod axis, at s = 50
P0 = RC - u*50
d = cyl("D", RC - u*11, RC + u*11, R + 5)
boo(d, cyl("ring_in", RC - u*20, RC + u*20, R), 'DIFFERENCE')
gap = [RC + u*s + n*h + Vector((x, 0, 0)) for x in (-21, 21) for s in (-20, 20) for h in (R*0.55, 80)]
boo(d, hull("gap", gap), 'DIFFERENCE')        # 42 mm gap at the top: the 54 mm pod snaps in
boo(d, cyl("post", Vector((0, 0, 0)), Vector((0, 0, RC.z - R - 2)), 10), 'UNION')
boo(d, cyl("foot", Vector((0, 0, 0)), Vector((0, 0, 6)), 62), 'UNION')
export("D_ring_post", d); export("D_ring_post_pod", pod(P0, u))
print("DONE")
