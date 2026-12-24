# -*- coding: utf-8 -*-
"""22편 헤어 확인 (ng_charview.py 바탕): 앞·옆·3/4·뒤 4방향 머리 확대.
인물 미리보기 (머리·얼굴 확대 + 전신): blender -b --python ng_charview.py -- <eng> <out.png> <name:face> ...
각 인물을 정면 얼굴 확대, 3/4 얼굴, 옆/뒤 머리, 전신으로 4장 렌더해 가로로 붙임."""
import math
import os
import shutil
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
eng, out = argv[0], argv[1]
items = argv[2:]
sys.path.insert(0, os.path.join(eng, "blender"))
import rbx_import  # noqa: E402

tiles = []
for it in items:
    name, face = (it.split(":") + ["cl_extra_neutral"])[:2]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = "Standard"
    adir = os.path.join(eng, "assets", "avatars_classic", name)
    fsrc = os.path.join(eng, "assets", "generated", "faces", face + ".png")
    tmp = "/tmp/cv_%s" % name
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(adir, tmp)
    shutil.copy(fsrc, os.path.join(tmp, "face.png"))
    rig = rbx_import.import_avatar(tmp, name)
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.58, 0.66, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    s.data.energy = 3.0
    s.data.angle = math.radians(0.8)
    s.rotation_euler = (math.radians(50), 0, math.radians(150))      # 해가 얼굴 쪽에서 비춤
    sc.collection.objects.link(s)
    bpy.context.view_layer.update()
    head = rig["parts"]["Head"].matrix_world.translation.copy()
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 400, 400
    # 엔진 좌표: 얼굴 앞은 -y (rbx_import.conv: z -> -y)
    views = [((0, 3.4, 0.3), head + Vector((0, 0, -0.5)), 34), ((3.4, 0, 0.3), head + Vector((0, 0, -0.5)), 34),
             ((2.4, 2.4, 0.6), head + Vector((0, 0, -0.5)), 34), ((0, -3.4, 0.5), head + Vector((0, 0, -0.5)), 34)]
    for k, (off, tg, lens) in enumerate(views):
        cam.data.lens = lens
        cam.location = head + Vector(off)
        cam.rotation_euler = (tg - cam.location).to_track_quat("-Z", "Y").to_euler()
        p = "/tmp/cv_%s_%d.png" % (name, k)
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        tiles.append(p)

from PIL import Image  # noqa: E402
n = len(items)
sheet = Image.new("RGB", (1600, 400 * n))
for i, p in enumerate(tiles):
    sheet.paste(Image.open(p).convert("RGB"), ((i % 4) * 400, (i // 4) * 400))
sheet.save(out)
print("wrote", out)
