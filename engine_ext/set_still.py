# -*- coding: utf-8 -*-
"""세트 한 장 미리보기 (배우 없이): 지형지물 품질 확인용.

    blender -b --python set_still.py -- <engine_root> <set> <out.png> <cam x,y,z> <target x,y,z> [WxH] [samples] [look] [lens]
"""
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
eng, set_name, out = argv[0], argv[1], argv[2]
cp = [float(v) for v in argv[3].split(",")]
tg = [float(v) for v in argv[4].split(",")]
W, H = [int(v) for v in (argv[5] if len(argv) > 5 else "540x960").split("x")]
SAMP = int(argv[6]) if len(argv) > 6 else 16
LOOK = argv[7] if len(argv) > 7 and argv[7] != "-" else None
LENS = float(argv[8]) if len(argv) > 8 else 30.0
R = os.path.join(eng, "bounce", "render")
sys.path.insert(0, R)
sys.path.insert(0, os.path.join(eng, "blender"))
import sets as S  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = W, H
ee = scene.eevee
ee.taa_render_samples = SAMP
for attr, val in (("use_shadows", True), ("use_raytracing", True), ("shadow_ray_count", 3), ("shadow_step_count", 12),
                  ("use_fast_gi", True), ("fast_gi_distance", 6.0), ("shadow_resolution_scale", 1.0)):
    try:
        setattr(ee, attr, val)
    except Exception:
        pass
scene.view_settings.view_transform = "Standard"
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.sensor_fit = "VERTICAL"
cam.data.sensor_height = 24.0
cam.data.lens = LENS
cam.data.clip_end = 5000
cam.location = cp
d = Vector(tg) - Vector(cp)
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
lk = S.look_for(set_name, LOOK)
S.build(set_name, scene, lk)
S.finish(lk)
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print("wrote", out)
