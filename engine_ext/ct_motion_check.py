# -*- coding: utf-8 -*-
"""16편 인물 움직임 확인 (sp_motion_check.py 바탕, 카메라가 돌며 다가감) (반짝임·겹침 점검용 2초 렌더):
    blender -b --python sp_motion_check.py -- <eng> <outdir> <tag> <name:face> ...
인물 여러 명을 한 줄로 세우고 48프레임(24fps, 2초) 동안 팔·다리를 흔들고 몸을 좌우로 돌리며, 고개를 끄덕임.
-> <outdir>/<tag>/%04d.png"""
import math
import os
import shutil
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
eng, outdir, tag = argv[0], argv[1], argv[2]
items = argv[3:]
sys.path.insert(0, os.path.join(eng, "blender"))
import rbx_import  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 16
sc.view_settings.view_transform = "Standard"
W = len(items)
sc.render.resolution_x, sc.render.resolution_y = 300 * W, 500
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.46, 0.56, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
s.data.energy = 3.2
s.data.angle = math.radians(2)
s.rotation_euler = (math.radians(50), 0, math.radians(-30))
sc.collection.objects.link(s)
ground = bpy.data.objects.new("g", bpy.data.meshes.new("g"))
ground.data.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)])
mat = bpy.data.materials.new("gm")
mat.diffuse_color = (0.3, 0.32, 0.36, 1)
ground.data.materials.append(mat)
sc.collection.objects.link(ground)

HMAX = float(os.environ.get("HMAX", "1.0"))          # 무리에서 가장 큰 키 (아이들만이면 0.62)
SP = 4.6 * HMAX
for i, it in enumerate(items):
    name, face = it.split(":")
    tmp = "/tmp/mc_%s" % name
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(os.path.join(eng, "assets", "avatars_classic", name), tmp)
    shutil.copy(os.path.join(eng, "assets", "generated", "faces", face + ".png"), os.path.join(tmp, "face.png"))
    rig = rbx_import.import_avatar(tmp, name)
    root, J = rig["root"], rig["joints"]
    root.location = Vector(((i - (W - 1) / 2) * SP, 0, 0))
    h = rig["height"]
    root.scale = (h, h, h)
    ph = i * 0.7
    for f in range(1, 49):
        t = (f - 1) / 48.0 * 2 * math.pi
        root.rotation_euler = (0, 0, math.radians(35) * math.sin(t + ph))
        root.keyframe_insert("rotation_euler", frame=f)
        for pn, k in (("Left Arm", 1), ("Right Arm", -1), ("Left Leg", -1), ("Right Leg", 1)):
            if pn in J:
                amp = 55 if "Arm" in pn else 30
                J[pn].rotation_euler = (math.radians(amp * k * math.sin(2 * t + ph)), 0,
                                        math.radians(-k * 15 * max(0, math.sin(t))) if "Arm" in pn else 0)
                J[pn].keyframe_insert("rotation_euler", frame=f)
        if "Head" in J:
            J["Head"].rotation_euler = (math.radians(12 * math.sin(2 * t)), 0, math.radians(20 * math.sin(t + 1)))
            J["Head"].keyframe_insert("rotation_euler", frame=f)

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 40
tgt = bpy.data.objects.new("tgt", None)
sc.collection.objects.link(tgt)
tgt.location = Vector((0, 0, 3.0 * HMAX))
con = cam.constraints.new("TRACK_TO")
con.target = tgt
con.track_axis, con.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
D0 = SP * W * 1.35 + 6
for f in range(1, 49):                                     # 앞(+y)에서 -50도 -> +50도로 돌며 거리 1.0 -> 0.55 배로 다가감
    s = (f - 1) / 47.0
    a = math.radians(-50 + 100 * s)
    d = D0 * (1.0 - 0.45 * s)
    cam.location = Vector((d * math.sin(a), d * math.cos(a), 3.0 * HMAX + 1.5 - 0.8 * s))
    cam.keyframe_insert("location", frame=f)
F0, F1 = (int(v) for v in os.environ.get("FR", "1-48").split("-"))
sc.frame_start, sc.frame_end = F0, F1
os.makedirs(os.path.join(outdir, tag), exist_ok=True)
sc.render.filepath = os.path.join(outdir, tag, "")
sc.render.image_settings.file_format = "PNG"
bpy.ops.render.render(animation=True)
print("done", tag)
