"""Gush 2 holder v23, built from v13. The rock, 30 degree slope and pebble finish are unchanged.
Move the toy and its channel together toward the low edge. One continuous U cut sweeps up the
rounded end of the toy, over the stopper and out of the rock. The stopper is part of the rock.

Build (from the repo root):  blender -b --python hardware/gush-holder/gush_holder_v23_current.py -- hardware/gush-holder/gush_holder_v23_current
Axes:   X across the pod, Y along the channel (up the ramp, toward the hump), Z up. Units mm.
        s runs along the pod axis from the low end (s = 0) to the high end (s = POD_L).
The .blend holds a hidden GushStandIn for checking the fit. Only the holder goes to the STL.
CLASH_mm3 uses v13's nominal placement on the mathematical floor before surface smoothing.
"""
import bpy, bmesh, sys, random, os
from math import radians, sin, cos, pi, sqrt
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

# The Gush 2, from hardware/gush2-device/ v6 (Owen's 104 long, 73 tall, 50 at the waist, 53 at both ends; the rest are
# that model's estimates).
POD_L = 104.0         # length, end to end
POD_W_MID = 50.0      # Owen: width at the waist, mid-length
POD_W_BACK = 53.0     # Owen: the widest, toward the back (low) end
POD_W_FRONT = 53.0    # Owen: and toward the front (high) end
POD_BACK_ROUND, POD_FRONT_ROUND = 16.0, 8.0   # device model: the end rounds; full width is reached where they begin
POD_H = 73.0          # height, at the back (the front is 64)
SQUARENESS = 2.6      # the device model's superellipse exponent for its section
DEVICE_STL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gush2-device", "gush2_device_v6_current.stl")

# Channel and lip
CLEAR = 1.0           # clearance at each side of the waist and extra depth below the axis
CLEAR_END = 2.0       # clearance each side at the ends, where the widths are estimates
TILT = 30.0           # pod axis above horizontal, degrees
EDGE_SHIFT = 23.0     # horizontal travel toward the low edge from v13
DROP = 9.0            # vertical travel down from v13
STOPPER_H = 32.1      # centre of the crest above the floor before smoothing
ROLL_R = 10.0         # round from the contact face over the crest, in axial section
WRAP_R = 15.0         # round into the walls in plan, following the toy's 16 mm end round
LOFT_SECTIONS = 40
SMOOTH_SEGS = 96      # segments in a full circle

# Body: a sculptural low-poly "rock", the convex hull of jittered points on stacked rings. Each ring
# is (height, radius across X, radius along Y); the rings lean toward the high end so the mass sits
# under the tube. A fixed seed makes every build the same; change SEED for a different rock.
RINGS = [(0.0, 64.0, 62.0), (20.0, 67.0, 63.0), (42.0, 65.0, 60.0), (62.0, 55.0, 52.0), (78.0, 40.0, 42.0), (88.0, 18.0, 24.0)]
RING_POINTS = [9, 8, 8, 7, 6, 4]
LEAN = 0.12           # ring centre moves this far toward the high end per mm of height
JITTER_R = 0.07       # radial jitter, fraction of the ring radius
JITTER_Z = 3.0        # height jitter, mm (never on the bed ring, so the base stays flat)
SEED = 7

# v13 finish. Clamp-overlap would shrink the whole bevel to fit the narrowest gap.
SMOOTH_R = 2.0
SMOOTH_ANGLE = 20.0
ROUND_SEGS = 4
RELAX_ITER = 300
RELAX_FACTOR = 0.5
RELAX_FROM_Z = 1.5    # verts below this are not moved (weight ramps to 1 by 2x this), so the bed stays flat
VOXEL = 0.3           # v12: voxel remesh after the rounds, mm: fuses the slivers the bevel folds into a
                      # clean solid (the bevel alone left 2 to 4 of them)
DECIMATE = 0.05       # then keep this fraction of the remesh's faces (about 66k, a 4 MB STL)
BED_CHAMFER = 0.4     # v12: 45 deg chamfer round the bed edge, against elephant's foot (0 = off; 0.6 folded a sliver at the high end)

def chan_half(s):
    """Channel half-width at s along the axis: the device's width there (a parabola from W_BACK or
    W_FRONT at the ends to W_MID at the middle, like the device model) plus the clearance, which
    runs on the same parabola from CLEAR at the waist to CLEAR_END at the ends."""
    f = min(max(s/POD_L, 0.0), 1.0)
    fb, ff = POD_BACK_ROUND/POD_L, 1 - POD_FRONT_ROUND/POD_L
    k = min((0.5 - f)/(0.5 - fb), 1.0)**2 if f < 0.5 else min((f - 0.5)/(ff - 0.5), 1.0)**2
    end_w = POD_W_BACK if f < 0.5 else POD_W_FRONT
    return (POD_W_MID + (end_w - POD_W_MID)*k)/2 + CLEAR + (CLEAR_END - CLEAR)*k

R = chan_half(0.0)
HH = POD_H/2 + CLEAR                  # channel floor depth below the axis
t = radians(TILT)
u = Vector((0, cos(t), sin(t)))       # pod axis, low end to high end
n = Vector((0, -sin(t), cos(t)))      # up, perpendicular to the axis
X = Vector((1, 0, 0))

# v13's nominal low face at Y = -50, 5 mm lip and 16 mm of floor locate the section centre.
# Only P0 moves. The hull points below stay in their original world coordinates.
P0 = Vector((0, -50.0 + 5.0*cos(t) + HH*sin(t) - EDGE_SHIFT, 16.0 + HH*cos(t) - DROP))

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

def round_edges(ob, offset, min_angle_deg):
    """Round the seams and rims, leaving the bed edge for its own chamfer."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    edges = [e for e in bm.edges if e.is_manifold and e.calc_face_angle(0.0) > radians(min_angle_deg)
             and not all(v.co.z < 0.01 for v in e.verts)]
    bmesh.ops.bevel(bm, geom=edges, offset=offset, offset_type='OFFSET', segments=ROUND_SEGS, profile=0.5,
                    affect='EDGES', clamp_overlap=False)
    bm.to_mesh(ob.data); bm.free()
    report(f"round_{offset}", "BEVEL", ob)

def u_channel_loft():
    """Sweep v13's U from the high end down the channel and back up over the stopper.

    Across the width, each strip first follows the channel floor, then rises on the contact
    face and rolls over the top. The outer strips start that climb farther up the ramp so the
    stopper wraps gently around the toy. All strips share edges, including at the crest.
    """
    bm = bmesh.new()
    half = SMOOTH_SEGS // 2
    section = []
    for k in range(half + 1):
        a = pi + pi*k/half
        c = cos(a)
        x = abs(c)**(2/SQUARENESS) * (1 if c >= 0 else -1)
        rise = 1 - abs(sin(a))**(2/SQUARENESS)
        section.append((x, rise))

    rows = []
    def row(points, share_ends=False):
        verts = [rows[-1][i] if share_ends and i in (0, half) else bm.verts.new(p)
                 for i, p in enumerate(points)]
        if rows:
            prev = rows[-1]
            for i in range(half):
                # Where the contact face tapers to a point, the last panel is a triangle.
                panel = (prev[i], prev[i+1], verts[i+1], verts[i])
                bm.faces.new(list(dict.fromkeys(panel)))
        rows.append(verts)

    # Extend the U through the high face. A separate round bore there would leave a crescent
    # above the channel after moving the toy toward the low edge.
    stations = [POD_L + 80] + [POD_L - (POD_L - POD_BACK_ROUND)*i/LOFT_SECTIONS
                                for i in range(LOFT_SECTIONS + 1)]
    for s in stations:
        row(ax(s, HH*(rise - 1)) + X*(chan_half(s)*x) for x, rise in section)

    # The channel is full width for the last POD_BACK_ROUND mm. In this region the inside
    # face follows a circular arc at each side, tangent to the centre and the channel wall.
    end = []
    for x, rise in section:
        dx = max(0, abs(x)*R - (R - WRAP_R))
        s = WRAP_R - sqrt(max(0, WRAP_R**2 - dx**2))
        # A shallow U in the crest grows steeper near the walls. Leave room there for the
        # full roll even where the channel floor has risen all the way to the axis.
        crest = STOPPER_H + (HH + ROLL_R - STOPPER_H) * rise**2
        end.append((x*R, s, HH*rise, crest))
    row(ax(s, floor - HH) + X*x for x, s, floor, crest in end)
    # Start tangent to the contact face, pass through horizontal at 90 degrees, then turn
    # down on the outside to meet the sloping rock.
    for i in range(41):
        a = radians(150)*i/40
        row((ax(s + ROLL_R*(cos(a) - 1), crest + ROLL_R*(sin(a) - 1) - HH) + X*x
             for x, s, floor, crest in end), share_ends=i == 0)
    row(ax(-80, crest - ROLL_R/2 - HH) + X*x for x, s, floor, crest in end)

    # Close above the rock. Skip the duplicate endpoints where the face tapers out.
    lids = []
    for j, verts in enumerate(rows):
        if j and verts[0] == rows[j-1][0]:
            continue
        ends = (verts[0], verts[-1])
        lid = [bm.verts.new(v.co + n*(150 - (v.co - P0).dot(n))) for v in ends]
        if lids:
            prev = lids[-1]
            bm.faces.new((prev[0], prev[1], lid[1], lid[0]))
            for k in (0, -1):
                bm.faces.new((prev[k], lid[k], verts[k], rows[j-1][k]))
        lids.append(lid)
    for j in (0, -1):
        bm.faces.new(rows[j] + list(reversed(lids[j])))
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj("channel_u", bm)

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

# 2. One cut, then v13's finish. Bevel all rims in one pass to keep the shoulders continuous.
boolean(body, u_channel_loft(), 'DIFFERENCE')
round_edges(body, SMOOTH_R, SMOOTH_ANGLE)
if BED_CHAMFER > 0:
    bm = bmesh.new(); bm.from_mesh(body.data)
    bed = [e for e in bm.edges if e.is_manifold and all(v.co.z < 0.01 for v in e.verts)]
    bmesh.ops.bevel(bm, geom=bed, offset=BED_CHAMFER, offset_type='OFFSET', segments=1, profile=0.5,
                    affect='EDGES', clamp_overlap=False)
    bm.to_mesh(body.data); bm.free()
    report("bed_chamfer", "BEVEL", body)

# 3. v13: voxel remesh, then decimate. The rounds fold a few thin slivers where they meet (bevel with
#    clamp-overlap off); the remesh rebuilds the surface as one clean solid, and softens what is left
#    of any edge by about a voxel. The bed stays flat at z = 0.
bpy.context.view_layer.objects.active = body
mod = body.modifiers.new("vox", 'REMESH'); mod.mode = 'VOXEL'; mod.voxel_size = VOXEL; mod.adaptivity = 0.0
bpy.ops.object.modifier_apply(modifier="vox")
report("voxel", "REMESH", body)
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

# Check for folded surfaces too. A fold can have two faces on every edge.
bm = bmesh.new(); bm.from_mesh(body.data)
nonman = [e for e in bm.edges if not e.is_manifold]
surface = BVHTree.FromBMesh(bm)
folds = surface.overlap(surface)
vol = bm.calc_volume()
bb = [body.matrix_world @ Vector(c) for c in body.bound_box]
print("NONMANIFOLD", len(nonman), "SELF_INTERSECTIONS", len(folds)//2, "VOLUME_mm3", round(vol, 1),
      "BBOX", [round(max(c[i] for c in bb) - min(c[i] for c in bb), 2) for i in range(3)])
if nonman or folds or vol <= 0:
    raise ValueError("Invalid holder surface")
print("LOW_END_AXIS_Z", round(ax(0).z, 2), "HIGH_END_AXIS_Z", round(ax(POD_L).z, 2),
      "CHANNEL_W low/mid/high", round(2*R, 2), round(2*chan_half(POD_L/2), 2), round(2*chan_half(POD_L), 2))
bm.free()

# Cross-section through the centre of the finished stopper, in channel coordinates.
heights = []
for i in range(-250, 1):
    hit = surface.ray_cast(ax(i/10, 50), -n)[0]
    if hit is not None:
        heights.append((hit - P0).dot(n) + HH)
print("STOPPER_TOP_mm", round(max(heights), 2))
for h in (5, 15, 25, 28):
    outside = surface.ray_cast(ax(-80, h-HH), u)[0]
    inside = surface.ray_cast(ax(20, h-HH), -u)[0]
    if outside is not None and inside is not None:
        print("THICK stopper", h, "mm up:", round((inside - outside).length, 2))

# Stand-in pod: the device model, back end down against the lip, its bottom on the channel floor
# (hidden, not exported). Device axes: Y along the length (back at -Y), Z up from its bottom face.
bpy.ops.wm.stl_import(filepath=DEVICE_STL)
pod = bpy.context.selected_objects[0]
pod.name = "GushStandIn"
place = Matrix((X.to_4d(), u.to_4d(), n.to_4d(), Vector((0, 0, 0, 1)))).transposed()
place.translation = ax(POD_L/2, -HH)   # device centre (y = 0) at s = L/2; its bottom (z = 0) resting on the floor
pod.matrix_world = place
bpy.context.view_layer.update()
# At the nominal position, smoothing the floor moves a little material into the stand-in.
probe = body.copy(); probe.data = body.data.copy(); sc.collection.objects.link(probe)
devcopy = pod.copy(); devcopy.data = pod.data.copy(); sc.collection.objects.link(devcopy)
devcopy.data.transform(devcopy.matrix_world); devcopy.matrix_world = Matrix.Identity(4)
bpy.context.view_layer.objects.active = probe
mod = probe.modifiers.new("clash", 'BOOLEAN'); mod.operation = 'INTERSECT'; mod.object = devcopy; mod.solver = 'EXACT'
bpy.ops.object.modifier_apply(modifier="clash")
bm = bmesh.new(); bm.from_mesh(probe.data)
print("CLASH_mm3", round(abs(bm.calc_volume()), 1)); bm.free()
bpy.data.objects.remove(probe); bpy.data.objects.remove(devcopy)

# The rigid v6 mesh first clears the finished floor between 0.063 and 0.065 mm up.
# Seat it there with a micron of axial separation to avoid coincident end faces.
place.translation += n*0.065 + u*0.001
pod.matrix_world = place
bm = bmesh.new(); bm.from_mesh(pod.data); bm.transform(place)
print("SEATED_INTERSECTIONS", len(surface.overlap(BVHTree.FromBMesh(bm))))
bm.free()
pod.hide_set(True); pod.hide_render = True

bpy.context.view_layer.objects.active = body
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        view = area.spaces.active.region_3d
        view.view_location = (0, 0, 40)
        view.view_distance = 235
        view.view_rotation = Vector((0.8, -1, 0.8)).to_track_quat('Z', 'Y')
out = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
if bpy.app.background:
    bpy.context.preferences.filepaths.file_preview_type = 'NONE'
bpy.ops.wm.save_as_mainfile(filepath=out + ".blend")
bpy.ops.wm.stl_export(filepath=out + ".stl", export_selected_objects=True, global_scale=1.0, apply_modifiers=True)
print("WROTE", out)
