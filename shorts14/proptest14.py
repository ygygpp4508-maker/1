# -*- coding: utf-8 -*-
"""14편 소품 점검: 소품마다 우주 배경에서 2초(48프레임) 카메라가 돌며 찍는다 (반짝임·겹침 확인용).

    /tmp/bvenv/bin/python proptest14.py <engine_root> <out_dir> [name,name,...] [WxH]
-> out_dir/<name>/####.png, out_dir/<name>.mp4
"""
import math
import os
import subprocess
import sys

ENG = sys.argv[1]
OUT = sys.argv[2]
sys.path[:0] = [os.path.join(ENG, "bounce", "render"), os.path.join(ENG, "bounce", "core")]
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import proplib  # noqa: E402
import space_props  # noqa: E402,F401

NAMES = sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[3] else list(space_props.BUILDERS)
W, H = (int(v) for v in (sys.argv[4] if len(sys.argv) > 4 else "540x960").split("x"))
FR = 48


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [e.identifier for e in
                                                              bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.fps = 24
    sc.frame_start, sc.frame_end = 1, FR
    sc.eevee.taa_render_samples = int(os.environ.get("SAMPLES", "16"))
    sc.view_settings.view_transform = "AgX" if "AgX" in [v.identifier for v in sc.view_settings.bl_rna.properties[
        "view_transform"].enum_items] else "Filmic"
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.006, 0.016, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    sc.world = w
    s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    s.data.energy = 4.0
    s.data.angle = math.radians(2)
    s.rotation_euler = (math.radians(50), 0, math.radians(-35))
    sc.collection.objects.link(s)
    f = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "SUN"))
    f.data.energy = 0.8
    f.data.color = (0.5, 0.65, 1.0)
    f.rotation_euler = (math.radians(70), 0, math.radians(150))
    sc.collection.objects.link(f)
    # 별 (작은 발광 점, 멀리)
    import random
    rnd = random.Random(1)
    me = bpy.data.meshes.new("stars")
    vs, fs = [], []
    for i in range(500):
        d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * 900
        s0 = 1.2
        b = len(vs)
        vs += [d + Vector((-s0, 0, -s0)), d + Vector((s0, 0, -s0)), d + Vector((s0, 0, s0)), d + Vector((-s0, 0, s0)),
               d + Vector((0, -s0, -s0)), d + Vector((0, s0, -s0)), d + Vector((0, s0, s0)), d + Vector((0, -s0, s0))]
        fs += [(b, b + 1, b + 2, b + 3), (b + 4, b + 5, b + 6, b + 7)]
    me.from_pydata(vs, [], fs)
    m = bpy.data.materials.new("star")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[1].default_value = 3.0
    nt.links.new(e.outputs[0], o.inputs[0])
    me.materials.append(m)
    sc.collection.objects.link(bpy.data.objects.new("stars", me))
    return sc


def bounds(root):
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in root.children_recursive:
        if ob.type not in ("MESH", "FONT"):
            continue
        ev = ob.evaluated_get(dg)
        for c in ev.bound_box:
            p = ev.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, p))
            hi = Vector(map(max, hi, p))
    return lo, hi


for name in NAMES:
    sc = reset()
    proplib._MATS.clear()
    root = proplib.build(name)
    lo, hi = bounds(root)
    c = (lo + hi) / 2
    size = hi - lo
    R = max(size.x, size.z * 1.0, size.y) * 1.25 + 2.0
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 35
    cam.data.clip_start = 0.1
    cam.data.clip_end = 5000
    sc.collection.objects.link(cam)
    sc.camera = cam
    for f in range(1, FR + 1):
        t = (f - 1) / (FR - 1)
        az = math.radians(-35 + 70 * t)                        # +y 앞에서 왼쪽 → 오른쪽으로 70도 돌기
        el = math.radians(18 - 6 * t)
        d = R * (1.0 - 0.12 * t)
        p = c + Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))) * d
        cam.location = p
        cam.rotation_euler = (c - p).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    od = os.path.join(OUT, name)
    os.makedirs(od, exist_ok=True)
    sc.render.filepath = os.path.join(od, "####")
    sc.render.image_settings.file_format = "PNG"
    sc.render.use_overwrite = False                           # 이어 그리기: 이미 있는 프레임은 건너뜀
    if os.environ.get("STILL"):                                # 설계 확인용: 1, 24, 48 프레임만
        for f in (1, 24, 48):
            sc.frame_set(f)
            sc.render.filepath = os.path.join(od, "%04d.png" % f)
            bpy.ops.render.render(write_still=True)
        print("DONE", name, tuple(round(v, 1) for v in size), flush=True)
        continue
    bpy.ops.render.render(animation=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-i", os.path.join(od, "%04d.png"), "-c:v",
                    "libx264", "-crf", "16", "-pix_fmt", "yuv420p", os.path.join(OUT, name + ".mp4")], check=True)
    print("DONE", name, tuple(round(v, 1) for v in size), flush=True)
