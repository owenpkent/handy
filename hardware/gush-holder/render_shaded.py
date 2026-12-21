"""Shaded Workbench render of a holder .blend (holder plus its hidden GushStandIn).

Run from the repo root:
  blender -b hardware/gush-holder/gush_holder_vN_current.blend --python hardware/gush-holder/render_shaded.py -- <out_prefix>
Writes _iso.png, _side.png, _low_end.png, _stopper.png (bare) and _section.png (cutaway).
"""
import bpy, bmesh, sys
from math import radians
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
holder = bpy.data.objects["GushHolder"]
pod = bpy.data.objects.get("GushStandIn")
if pod:
    pod.hide_set(False); pod.hide_render = False

def material(name, rgb):
    m = bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1.0); return m
holder.data.materials.clear(); holder.data.materials.append(material("holder", (0.16, 0.42, 0.62)))
if pod:
    pod.data.materials.clear(); pod.data.materials.append(material("pod", (0.95, 0.62, 0.18)))

sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.cavity_type = 'BOTH'
sh.show_shadows = True; sh.show_specular_highlight = True
sc.render.resolution_x, sc.render.resolution_y = 1400, 1000
sc.render.film_transparent = False
sc.world = sc.world or bpy.data.worlds.new("w")
sc.unit_settings.scale_length = 1.0   # render in plain units; the mesh is in mm

cam_data = bpy.data.cameras.new("cam"); cam_data.lens = 70; cam_data.clip_end = 5000
cam = bpy.data.objects.new("cam", cam_data); sc.collection.objects.link(cam); sc.camera = cam
target = Vector((0, 0, 45))

def shoot(pos, name, aim=target):
    cam.location = pos
    cam.rotation_euler = (aim - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f"{out}_{name}.png"
    bpy.ops.render.render(write_still=True)
    print("RENDERED", sc.render.filepath)

shoot(Vector((330, -300, 260)), "iso")
shoot(Vector((520, 0, 60)), "side")
shoot(Vector((170, -260, 140)), "low_end", Vector((0, -45, 30)))
if pod:
    pod.hide_render = True
shoot(Vector((99, -202, 205)), "stopper", Vector((0, -36, 28)))

# A side view hides the contact under the near wall. Cut both meshes at their shared
# X = 0 centre plane for this last view only. The source .blend stays intact.
def section_mesh(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=(0, 0, 0),
                           plane_no=(1, 0, 0), clear_outer=True, dist=0.00001)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = ob.data.copy()
    bm.to_mesh(mesh)
    bm.free()
    return mesh

originals = {ob: ob.data for ob in (holder, pod) if ob is not None}
try:
    for ob in originals:
        ob.hide_render = False
        ob.data = section_mesh(ob)
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = 89
    shoot(Vector((240, -33, 27)), "section", Vector((0, -33, 27)))
finally:
    for ob, original in originals.items():
        if ob.data != original:
            cut = ob.data
            ob.data = original
            bpy.data.meshes.remove(cut)
