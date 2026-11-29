"""Lovense Gush 2: a reference model of the device itself, from photos and the user manual.

Used to check holder fits (hardware/gush-holder/) and to render the device. Not a replica of every
detail: no logo text, no sleeve texture beyond the entrance rings.

Sources (see README.md): Lovense's product renders and the Gush 2 Motion user manual (same body
as the Gush 2), plus the spec sheet. Only the length (106), the end width (54) and the opening (33)
are published; every other number here is an ESTIMATE from the pictures, marked "est.".

Build (from the repo root):  blender -b --python hardware/gush2-device/gush2_device_v1_current.py -- hardware/gush2-device/gush2_device_v1_current
Axes:   Y along the tunnel (length), X across (width), Z through the thickness; the front face (pad
        window, button, charge pins) faces +Z. Centred on the origin. Units mm.
Writes the body as <out>.stl (what a holder has to fit) and everything, with colours, in <out>.blend.
"""
import bpy, bmesh, sys
from math import pi, cos, sin, sqrt
from mathutils import Vector, Matrix

# Body
LENGTH = 106.0        # spec sheet
END_W = 55.6          # flare constant: gives the spec sheet's 54 mm at the widest point, just inside the end round
WAIST_W = 49.0        # est.: the sides are slightly concave in the front view
THICK = 50.0          # est.: front to back (not published; measure it)
SQUARENESS = 3.2      # superellipse exponent of the cross-section: 2 = ellipse, higher = squarer
END_ROUND = 7.0       # est.: radius of the rounded rim round each end face

# Tunnel (open at both ends)
TUNNEL_D = 33.0       # spec sheet: the opening
TUNNEL_Z = 0.0        # est.: tunnel centre offset toward the front face
FLARE = 3.0           # est.: entrance flare depth; the mouth is FLARE mm wider in radius
RINGS = (5.0, 8.0, 11.0)  # est.: depths of the textured rings seen inside each opening
RING_DEPTH = 0.8      # est.: how far each ring is cut into the sleeve

# Front face details (all est., scaled from the front render: 106 mm = the body's height there)
PAD_FROM, PAD_TO = 27.0, 95.0   # pad window along the length, mm from the button end
PAD_W = 21.0          # pad window width
PAD_RECESS = 1.6      # window depth
BUTTON_AT = 14.0      # power button centre, mm from the button end
BUTTON_D = 8.0
PIN_D, PIN_GAP = 2.6, 4.5       # the two magnetic charge pins, at the lower end of the window
SEG = 64

L2 = LENGTH/2

def half_width(y):
    """Flared ends, waisted middle (parabolic), shrunk by the end round near each end face."""
    f = (y/L2)**2
    return WAIST_W/2 + (END_W - WAIST_W)/2*f

def end_shrink(y):
    d = L2 - abs(y)                   # distance from the nearer end face
    if d >= END_ROUND:
        return 0.0
    return END_ROUND - sqrt(max(END_ROUND**2 - (END_ROUND - d)**2, 0.0))

def section(y, k):
    a = 2*pi*k/SEG
    c, s = cos(a), sin(a)
    e = 2.0/SQUARENESS
    w = half_width(y) - end_shrink(y)
    t = THICK/2 - end_shrink(y)
    return Vector((w*(abs(c)**e)*(1 if c >= 0 else -1), y, t*(abs(s)**e)*(1 if s >= 0 else -1)))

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

def boolean(target, ob, op):
    bpy.context.view_layer.objects.active = target
    mod = target.modifiers.new(ob.name, 'BOOLEAN'); mod.operation = op; mod.object = ob; mod.solver = 'EXACT'
    name = ob.name
    bpy.ops.object.modifier_apply(modifier=name)
    bpy.data.objects.remove(ob)
    bm = bmesh.new(); bm.from_mesh(target.data)
    print("STEP", name, op, "nonmanifold", sum(not e.is_manifold for e in bm.edges))
    bm.free()

def along_y(name, r0, r1, y0, y1, z=0.0, segs=96):
    bm = bmesh.new()
    m = Matrix.Translation((0, (y0 + y1)/2, z)) @ Matrix.Rotation(-pi/2, 4, 'X') @ Matrix.Rotation(pi/segs, 4, 'Z')
    # local +Z -> world -Y after the rotation, so radius1 sits at y1 and radius2 at y0
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r0, depth=abs(y1 - y0), matrix=m)
    return obj(name, bm)

def stadium(name, y0, y1, w, z0, z1, segs=24):
    """A stadium (two half circles joined by straight sides) along Y, from y0 to y1, as a prism z0..z1."""
    r = w/2
    pts = []
    for k in range(segs + 1):
        a = pi*k/segs
        pts.append((r*cos(a), y1 - r + r*sin(a)))           # far end: upper half circle
        pts.append((r*cos(a), y0 + r - r*sin(a)))           # near end: lower half circle
    return hull(name, [(x, y, z) for (x, y) in pts for z in (z0, z1)])
def colour(ob, name, rgb):
    m = bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1.0)
    ob.data.materials.clear(); ob.data.materials.append(m)

# 1. Body: lofted superellipse rings, denser near the ends for the end round.
ys = sorted({-L2 + d for d in (0.0, 0.4, 1.2, 2.4, 4.0, 5.6, 7.0)} | {L2 - d for d in (0.0, 0.4, 1.2, 2.4, 4.0, 5.6, 7.0)}
            | {-L2 + LENGTH*i/14 for i in range(1, 14)})
bm = bmesh.new()
rings = [[bm.verts.new(section(y, k)) for k in range(SEG)] for y in ys]
for r0, r1 in zip(rings, rings[1:]):
    for k in range(SEG):
        bm.faces.new((r0[k], r0[(k + 1) % SEG], r1[(k + 1) % SEG], r1[k]))
bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
body = obj("Gush2Body", bm)

# 2. Tunnel, open at both ends, with a flared mouth and textured rings inside each opening.
R = TUNNEL_D/2
boolean(body, along_y("tunnel", R, R, -L2 - 5, L2 + 5, TUNNEL_Z), 'DIFFERENCE')
for sgn in (-1, 1):
    mouth, inner = sgn*(L2 + 0.5), sgn*(L2 - FLARE)
    boolean(body, along_y("flare", R + FLARE, R, min(mouth, inner), max(mouth, inner), TUNNEL_Z) if sgn < 0
            else along_y("flare", R, R + FLARE, min(mouth, inner), max(mouth, inner), TUNNEL_Z), 'DIFFERENCE')
    for d in RINGS:
        yc = sgn*(L2 - d)
        boolean(body, along_y("ring", R + RING_DEPTH, R + RING_DEPTH, yc - 0.6, yc + 0.6, TUNNEL_Z), 'DIFFERENCE')

# 3. Pad window: a stadium recess in the front face, running along the length.
top = THICK/2
y_btn_end = L2                        # the button end is +Y
w0, w1 = y_btn_end - PAD_TO, y_btn_end - PAD_FROM
boolean(body, stadium("pad_window", w0, w1, PAD_W, top - PAD_RECESS, top + 5), 'DIFFERENCE')

bm = bmesh.new(); bm.from_mesh(body.data)
print("BODY nonmanifold", sum(not e.is_manifold for e in bm.edges), "volume_cm3", round(bm.calc_volume()/1000, 1))
bb = [Vector(c) for c in body.bound_box]
print("BBOX", [round(max(c[i] for c in bb) - min(c[i] for c in bb), 2) for i in range(3)],
      "WAIST_W", WAIST_W, "THICK", THICK, "TUNNEL_D", TUNNEL_D)
bm.free()

# 4. Details as separate coloured parts (not in the body STL): the oscillating pad in the window,
#    the power button, the two charge pins.
pad = stadium("Gush2Pad", w0 + 1.0, w1 - 1.0, PAD_W - 2.0, top - PAD_RECESS - 0.2, top - 0.5)
btn = along_y("Gush2Button", BUTTON_D/2, BUTTON_D/2, 0, 1, 0, 48)
btn.matrix_world = Matrix.Translation((0, y_btn_end - BUTTON_AT, top - 0.4)) @ Matrix.Rotation(pi/2, 4, 'X')
pins = []
for sx in (-1, 1):
    p = along_y("Gush2Pin", PIN_D/2, PIN_D/2, 0, 1, 0, 24)
    p.matrix_world = Matrix.Translation((sx*PIN_GAP/2, w0 + 4.5, top - 0.3)) @ Matrix.Rotation(pi/2, 4, 'X')
    pins.append(p)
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
