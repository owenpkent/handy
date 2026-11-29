"""Shaded Workbench renders of the Gush 2 device model (colours come from the .blend's materials).

Run from the repo root:
  blender -b hardware/gush2-device/gush2_device_v1_current.blend --python hardware/gush2-device/render_device.py -- <absolute out_prefix>
Writes <out_prefix>_front.png (three-quarter view of the front face) and <out_prefix>_end.png (into the tunnel).
"""
import bpy, sys
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.cavity_type = 'BOTH'
sh.show_shadows = False; sh.show_specular_highlight = True
sc.render.resolution_x, sc.render.resolution_y = 1400, 1000
sc.unit_settings.scale_length = 1.0
cam_data = bpy.data.cameras.new("cam"); cam_data.lens = 85; cam_data.clip_end = 5000
cam = bpy.data.objects.new("cam", cam_data); sc.collection.objects.link(cam); sc.camera = cam

def shoot(pos, name):
    cam.location = pos
    cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f"{out}_{name}.png"
    bpy.ops.render.render(write_still=True)
    print("RENDERED", sc.render.filepath)

shoot(Vector((170, 120, 300)), "front")
shoot(Vector((90, 330, 60)), "end")
