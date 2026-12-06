"""Lovense Gush 2: a reference model of the device itself (v5: 104 long, 73 tall, 50 wide at its waist, 53 at its widest).

The Gush 2 is an open shell of soft silicone, like a seashell: a thick C in section whose two wings
curl up and nearly meet, leaving a slit along the top. It is open at both ends, ribbed inside,
with a pad of concentric rings on the inner floor near the rounded back. It is tallest at the back
(73 mm), a little lower at the front, 45 mm wide, and its opening is 33 mm. On the outside of the floor (the face it rests on)
are the pad window, the power button and the two charging pins. v1 modelled it as a closed block
with a tunnel, which it is not.

Used to check holder fits (hardware/gush-holder/) and to render the device. Not for printing.

Sources (see README.md): Owen's 104 long x 73 tall, 50 wide at the waist
mid-length and 53 at the widest (v5; v4 had a 45 waist, v3 read 45 as the overall width); Lovense's dimensioned product
render (33 mm opening), its other renders, and the Gush 2 Motion user manual. Everything not marked "Lovense" is an ESTIMATE.

Build (from the repo root):  blender -b --python hardware/gush2-device/gush2_device_v5_current.py -- hardware/gush2-device/gush2_device_v5_current
Axes:   Y along the length (back at -Y, front at +Y), X across, Z up; the slit is at the top, the
        button face at the bottom, resting on z = 0. Centred on X and Y. Units mm.
Writes the body as <out>.stl and everything, with colours, in <out>.blend.
"""
import bpy, bmesh, sys
from math import pi, cos, sin, sqrt
from mathutils import Vector, Matrix

LENGTH = 104.0        # Owen (v2 had 106 from the render)
H_BACK = 73.4         # Owen: 73 overall (the dip arc trims 0.5 off the top; 73.5 exactly emptied the body at the pad-ring cut) (v2 had 54 from the render)
H_FRONT = 64.0        # est.: height at the front, same front/back ratio as v2
W_MID = 50.0          # Owen: width at the waist, mid-length (the narrowest point)
W_BACK = 53.0         # Owen: the widest, taken to be toward the back (the taller end)
W_FRONT = 52.0        # est.: width toward the front end, before its round
TAPER_FROM = 0.2      # est.: full back height holds for this fraction of the length, then tapers
SQUARENESS = 2.6      # superellipse exponent of the outer section: 2 = ellipse, higher = squarer
BACK_ROUND = 16.0     # est.: radius of the rounded back end (seen from the side)
FRONT_ROUND = 8.0     # est.: radius of the rounded front rim

# Inside
CAV_R_BACK = 17.5     # est.: cavity radius at the back (the band adjusts the fit, 28 to 52 mm)
CAV_R_FRONT = 16.5    # Lovense: the 33 mm opening, at the front
CAV_UP = 0.12         # cavity centre above the section centre, as a fraction of the height:
                      # the floor (motor, battery) is thicker than the wings
SLIT = 9.0            # est.: mouth width between the wing lips at the cavity centre height
SLIT_TOP = 18.0       # est.: mouth width at the top: the lips curl outward, a V-shaped opening
SLIT_SHIFT = 2.5      # est.: the mouth sits a little off centre (the wings are not mirror images)
LIP_ROUND = 0.0       # the real lips are rounded, but a round here left ragged streaks where the lips cross the dip cut; 0 = off
DIP = 7.0             # est.: the wing tops dip this much toward the front (a long arc, highest at the back)
DIP_R = 160.0         # radius of that arc
RIB_PITCH, RIB_DEPTH, RIB_W = 5.0, 0.8, 2.0   # est.: ribs round the inside
RIB_FROM, RIB_TO = 24.0, 96.0                 # ribs from here to here, mm from the back (a rib at 22 straddled the cavity loft ring at 21.6 and broke the mesh)
RIB_TOP = 10.0        # ribs stop this far above the cavity centre, well clear of the rounded lips
PAD_AT = 30.0         # est.: centre of the concentric-ring pad on the inner floor, mm from the back
PAD_RINGS = (3.0, 6.0, 9.0, 12.0)             # est.: ring radii
PAD_RING_W, PAD_RING_D = 1.2, 0.8

# Outside of the floor (the face it rests on): pad window, power button, charging pins (est.)
WIN_FROM, WIN_TO, WIN_W, WIN_D = 24.0, 88.0, 20.0, 1.4   # mm from the back
BUTTON_AT, BUTTON_D = 97.0, 8.0
PIN_D, PIN_GAP, PINS_AT = 2.6, 4.5, 28.0
SEG = 72

L2 = LENGTH/2

def frac(y):                          # 0 at the back, 1 at the front
    return (y + L2)/LENGTH

def ease(u):                          # smooth taper, flat at both ends
    return u*u*(3 - 2*u)

def end_shrink(y):
    """Quarter-circle rounding at each end, BACK_ROUND at the back and FRONT_ROUND at the front."""
    d_back, d_front = y + L2, L2 - y
    for d, r in ((d_back, BACK_ROUND), (d_front, FRONT_ROUND)):
        if d < r:
            return r - sqrt(max(r*r - (r - d)**2, 0.0))
    return 0.0

def width(f):
    """Width across at fraction f of the length (0 back, 1 front), before the end rounds: W_MID at
    the middle, flat there, widening on a parabola to W_BACK and W_FRONT where the end rounds begin
    (v5: so the widest really is W_BACK; v4 reached it only at the very end, inside the round)."""
    fb, ff = BACK_ROUND/LENGTH, 1 - FRONT_ROUND/LENGTH
    if f < 0.5:
        return W_MID + (W_BACK - W_MID)*(min((0.5 - f)/(0.5 - fb), 1.0))**2
    return W_MID + (W_FRONT - W_MID)*(min((f - 0.5)/(ff - 0.5), 1.0))**2

def outer(y):
    u = ease(min(max((frac(y) - TAPER_FROM)/(1 - TAPER_FROM), 0.0), 1.0))
    h = H_BACK + (H_FRONT - H_BACK)*u
    w = width(frac(y))
    s = end_shrink(y)
    return w/2 - s, h/2 - s, h/2   # half-width, half-height, centre height (bottom stays on the bed)

def cavity(y):
    u = ease(min(max((frac(y) - TAPER_FROM)/(1 - TAPER_FROM), 0.0), 1.0))
    r = CAV_R_BACK + (CAV_R_FRONT - CAV_R_BACK)*u
    _, _, zc = outer(y)
    h = 2*zc
    return r, zc + CAV_UP*h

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
    loose = {g for g in res["geom_interior"] + res["geom_unused"] if isinstance(g, bmesh.types.BMVert)}
    bmesh.ops.delete(bm, geom=list(loose), context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, bm)

def boolean(target, ob, op, quiet=False):
    bpy.context.view_layer.objects.active = target
    mod = target.modifiers.new(ob.name, 'BOOLEAN'); mod.operation = op; mod.object = ob; mod.solver = 'EXACT'
    name = ob.name
    bpy.ops.object.modifier_apply(modifier=name)
    bpy.data.objects.remove(ob)
    if not quiet:
        bm = bmesh.new(); bm.from_mesh(target.data)
        print("STEP", name, op, "nonmanifold", sum(not e.is_manifold for e in bm.edges), "verts", len(bm.verts))
        bm.free()

def loft(name, ys, ring):
    """Closed loft through rings ring(y) -> list of points, capped at both ends."""
    bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in ring(y)] for y in ys]
    n = len(rings[0])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((r0[k], r0[(k + 1) % n], r1[(k + 1) % n], r1[k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, bm)

def outer_ring(y):
    hw, hh, zc = outer(y)
    e = 2.0/SQUARENESS
    pts = []
    for k in range(SEG):
        a = 2*pi*(k + 0.5)/SEG
        c, s = cos(a), sin(a)
        pts.append(Vector((hw*(abs(c)**e)*(1 if c >= 0 else -1), y, zc + hh*(abs(s)**e)*(1 if s >= 0 else -1))))
    return pts

def cavity_ring(y, grow=0.0):
    yy = max(-L2, min(L2, y))         # past the ends, keep the end section (the cutter runs out)
    r, zc = cavity(yy)
    r += grow
    return [Vector((r*cos(2*pi*(k + 0.5)/SEG), y, zc + r*sin(2*pi*(k + 0.5)/SEG))) for k in range(SEG)]

def colour(ob, name, rgb):
    m = bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1.0)
    ob.data.materials.clear(); ob.data.materials.append(m)

def disc(name, r, h, at, normal, segs=48):
    bm = bmesh.new()
    rot = Vector((0, 0, 1)).rotation_difference(normal).to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=h,
                          matrix=Matrix.Translation(at) @ rot)
    return obj(name, bm)

def stadium(name, y0, y1, w, z0, z1, segs=24):
    r = w/2
    pts = []
    for k in range(segs + 1):
        a = pi*k/segs
        pts.append((r*cos(a), y1 - r + r*sin(a)))
        pts.append((r*cos(a), y0 + r - r*sin(a)))
    return hull(name, [(x, y, z) for (x, y) in pts for z in (z0, z1)])

# 1. Outer body, denser rings near the rounded ends.
ys = sorted({-L2 + BACK_ROUND*(1 - cos(pi/2*i/8)) for i in range(9)}
            | {L2 - FRONT_ROUND*(1 - cos(pi/2*i/6)) for i in range(7)}
            | {-L2 + BACK_ROUND + (LENGTH - BACK_ROUND - FRONT_ROUND)*i/16 for i in range(17)})
body = loft("Gush2Body", ys, outer_ring)

# 2. Cavity, open at both ends (the cutter runs 5 mm past each end).
cys = [-L2 - 5] + [y for y in ys if -L2 < y < L2] + [L2 + 5]
boolean(body, loft("cavity", cys, cavity_ring), 'DIFFERENCE')

# 3. Slit along the top, from inside the cavity out through the wings, full length.
top = max(2*outer(y)[2] for y in ys) + 5
zm = cavity(0)[1]
boolean(body, hull("slit", [(SLIT_SHIFT + x, y, z) for y in (-L2 - 5, L2 + 5)
                            for (x, z) in ((-SLIT/2, zm), (SLIT/2, zm), (-SLIT_TOP/2, top), (SLIT_TOP/2, top))]), 'DIFFERENCE')

# 3b. Wing tops: a long shallow arc, highest at the back, dipping toward the front.
zt = 2*outer(-L2 + BACK_ROUND)[2]
cz = zt + DIP_R - DIP                 # the arc's lowest point (DIP below the top) sits at the front
cy = L2 + 10
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=192, radius1=DIP_R, radius2=DIP_R, depth=200,
                      matrix=Matrix.Translation((0, cy, cz)) @ Matrix.Rotation(pi/2, 4, 'Y'))
boolean(body, obj("dip", bm), 'DIFFERENCE')

# 4. Ribs round the inside: each a short arc a little wider than the cavity, flat-topped RIB_TOP above
#    the cavity centre (a convex cutter). Full rings cut through the rounded lips and left the mesh
#    non-manifold (v2 draft).
def rib(yc):
    r, zc = cavity(yc)
    rr = r + RIB_DEPTH
    zl = zc + RIB_TOP
    pts = []
    for y in (yc - RIB_W/2, yc + RIB_W/2):
        for k in range(SEG):
            a = 2*pi*(k + 0.5)/SEG
            x, z = rr*cos(a), zc + rr*sin(a)
            if z <= zl:
                pts.append((x, y, z))
        xs = sqrt(max(rr*rr - (zl - zc)**2, 0.0))
        pts += [(-xs, y, zl), (xs, y, zl)]
    return hull("rib", pts)

y = -L2 + RIB_FROM
while y <= -L2 + RIB_TO:
    boolean(body, rib(y), 'DIFFERENCE', quiet=True)
    y += RIB_PITCH
bm = bmesh.new(); bm.from_mesh(body.data)
print("STEP ribs nonmanifold", sum(not e.is_manifold for e in bm.edges), "verts", len(bm.verts)); bm.free()

# 5. Concentric-ring pad on the inner floor near the back: annular grooves cut straight down.
yp = -L2 + PAD_AT
r_c, z_c = cavity(yp)
floor_z = z_c - r_c
for rr in PAD_RINGS:
    groove = disc("pad_out", rr + PAD_RING_W/2, 8.0, Vector((0, yp, floor_z + 4.0 - PAD_RING_D)), Vector((0, 0, 1)))
    boolean(groove, disc("pad_in", rr - PAD_RING_W/2, 9.0, Vector((0, yp, floor_z + 4.0 - PAD_RING_D)), Vector((0, 0, 1))), 'DIFFERENCE', quiet=True)
    boolean(body, groove, 'DIFFERENCE', quiet=True)
bm = bmesh.new(); bm.from_mesh(body.data)
print("STEP pad_rings nonmanifold", sum(not e.is_manifold for e in bm.edges), "verts", len(bm.verts)); bm.free()

# 6. Pad window recessed into the outside of the floor (the face it rests on).
boolean(body, stadium("window", -L2 + WIN_FROM, -L2 + WIN_TO, WIN_W, -5.0, WIN_D), 'DIFFERENCE')

# 7. Round the mouth's lips, last: any exact cut after this round tripped on it (5 non-manifold edges,
#    v2 draft), and the ribs stop below the lips, so nothing cut later would touch it.
bm = bmesh.new(); bm.from_mesh(body.data)
lips = [] if LIP_ROUND <= 0 else [e for e in bm.edges if e.is_manifold and e.calc_face_angle(0.0) > 0.6
        and min(v.co.z for v in e.verts) > zm + RIB_TOP + 2 and abs((e.verts[0].co.y + e.verts[1].co.y)/2) < L2 - 12]   # not near the rounded ends: it tore spikes there
bmesh.ops.bevel(bm, geom=lips, offset=LIP_ROUND, offset_type='OFFSET', segments=4, profile=0.5,
                affect='EDGES', clamp_overlap=False)
bm.to_mesh(body.data); bm.free()
bm = bmesh.new(); bm.from_mesh(body.data)
print("STEP lips BEVEL edges", len(lips), "nonmanifold", sum(not e.is_manifold for e in bm.edges)); bm.free()

bm = bmesh.new(); bm.from_mesh(body.data)
print("BODY nonmanifold", sum(not e.is_manifold for e in bm.edges), "volume_cm3", round(bm.calc_volume()/1000, 1))
bb = [Vector(c) for c in body.bound_box]
print("BBOX", [round(max(c[i] for c in bb) - min(c[i] for c in bb), 2) for i in range(3)],
      "H_back_at_round", round(2*outer(-L2 + BACK_ROUND)[2], 1), "H_front", round(2*outer(L2 - FRONT_ROUND)[2], 1),
      "floor_under_pad", round(floor_z, 1), "W_mid", round(2*outer(0.0)[0], 2), "wall_at_back_side", round(outer(-L2 + BACK_ROUND)[0] - cavity(-L2 + BACK_ROUND)[0], 1))
bm.free()

# 8. Details as separate coloured parts (not in the body STL).
pad = stadium("Gush2Pad", -L2 + WIN_FROM + 1, -L2 + WIN_TO - 1, WIN_W - 2, 0.2, WIN_D - 0.3)
btn = disc("Gush2Button", BUTTON_D/2, 1.0, Vector((0, -L2 + BUTTON_AT, 0.1)), Vector((0, 0, 1)))
pins = [disc("Gush2Pin", PIN_D/2, 0.8, Vector((sx*PIN_GAP/2, -L2 + PINS_AT, 0.3)), Vector((0, 0, 1)), 24) for sx in (-1, 1)]
colour(body, "silicone", (0.05, 0.36, 0.38))
colour(pad, "pad", (0.42, 0.30, 0.86))
colour(btn, "button", (0.10, 0.46, 0.48))
for p in pins:
    colour(p, "pin", (0.82, 0.82, 0.85))

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.save_as_mainfile(filepath=out + ".blend")
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
bpy.ops.wm.stl_export(filepath=out + ".stl", export_selected_objects=True, global_scale=1.0, apply_modifiers=True)
print("WROTE", out)
