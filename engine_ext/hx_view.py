# -*- coding: utf-8 -*-
"""헤어 시안 렌더: blender -b --python hx_view.py -- <eng> <outdir> <name:face> ...
인물마다 정면 / 3/4 / 옆 / 뒤 4장 (머리~가슴, 긴 머리는 허리까지 보이게) -> <outdir>/<name>_<k>.png"""
import math
import os
import shutil
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
eng, outd = argv[0], argv[1]
sys.path.insert(0, os.path.join(eng, "blender"))
import rbx_import  # noqa: E402

RES = int(os.environ.get("HXRES", "420"))
for it in argv[2:]:
    name, face = (it.split(":") + ["neutral"])[:2]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = int(os.environ.get("HXS", "16"))
    sc.view_settings.view_transform = "Standard"
    adir = os.path.join(eng, "assets", "avatars_classic", name)
    tmp = "/tmp/hxv_%s" % name
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(adir, tmp)
    shutil.copy(os.path.join(eng, "assets", "generated", "faces", face + ".png"), os.path.join(tmp, "face.png"))
    rig = rbx_import.import_avatar(tmp, name)
    for ob in bpy.data.objects:                              # 머리카락 재질: 광택 (거칠기 낮춤 + 결 방향 이방성)
        if ob.type == "MESH" and ("_Hair" in ob.name):
            for m in ob.data.materials:
                b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                if b:
                    b.inputs["Roughness"].default_value = float(os.environ.get("HXROUGH", "0.32"))
                    for key in ("Specular IOR Level", "Specular"):
                        if key in b.inputs:
                            b.inputs[key].default_value = 0.6
                            break
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.82, 0.84, 0.88, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.55
    s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    s.data.energy = 3.2
    s.data.angle = math.radians(1.5)
    s.rotation_euler = (math.radians(50), 0, math.radians(-25))
    sc.collection.objects.link(s)
    if os.environ.get("HXRIM"):                               # 뒤에서 오는 테두리 빛 (참고 사진처럼 윤곽 광택)
        r = bpy.data.objects.new("rim", bpy.data.lights.new("rim", "SUN"))
        r.data.energy = float(os.environ.get("HXRIM"))
        r.data.color = (1.0, 0.85, 0.6)
        r.rotation_euler = (math.radians(-60), 0, math.radians(150))
        sc.collection.objects.link(r)
    bpy.context.view_layer.update()
    head = rig["parts"]["Head"].matrix_world.translation.copy()
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = RES, int(RES * 1.25)
    tg = head + Vector((0, 0, -0.75))
    D = 7.6
    views = [(0, 0.15), (35, 0.2), (90, 0.15), (180, 0.25)]       # 얼굴 앞은 -y
    for k, (deg, el) in enumerate(views):
        if str(k) not in os.environ.get("HXV", "0123"):
            continue
        a = math.radians(deg)
        cam.data.lens = 50
        cam.location = tg + Vector((math.sin(a) * D, math.cos(a) * D, el * D + 0.4))
        cam.rotation_euler = (tg - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(outd, "%s_%d.png" % (name, k))
        bpy.ops.render.render(write_still=True)
    print("rendered", name, flush=True)
