# -*- coding: utf-8 -*-
"""30편 소품 미리보기·움직임 점검 (ud_props.py).

    blender -b --python ud_props_test.py -- <engine_root> <outdir> <still|move> <name[:프레임,프레임..]> ...

still: 정한 프레임마다 한 장 -> <outdir>/still_<name>_<프레임>.png
move : 24fps 로 NF(기본 48) 프레임, 카메라가 천천히 다가감 (모션 블러 0.5) -> <outdir>/move_<name>/%04d.png
RES(기본 480), SAMP, NF 로 크기·샘플·길이 조절."""
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
eng, outd, mode = argv[0], argv[1], argv[2]
R = os.path.join(eng, "bounce", "render")
sys.path[:0] = [R, os.path.join(eng, "bounce", "core"), os.path.join(eng, "blender")]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import proplib  # noqa: E402
import ud_props as M  # noqa: E402

os.makedirs(outd, exist_ok=True)
RES = int(os.environ.get("RES", "480"))
# 이름: (방위각, 올려본 각, 바라보는 상자 lo, hi, 바닥 색, 바닥 높이). 방위각 0 = +y 에서 봄
WOODF = (0.42, 0.27, 0.16)
GRASS, SAND, SEA = (0.33, 0.5, 0.25), (0.86, 0.7, 0.44), (0.12, 0.5, 0.68)
V = {"ud_box": (18, 10, None, GRASS, 0), "ud_box_open": (14, 14, None, GRASS, 0), "ud_box_lid": (18, 12, ((-3.4, -5.5, 0), (3.4, 2.7, 7.2)), GRASS, 0), "ud_box_things": (0, 48, None, WOODF, 0),
     "ud_ad": (0, 2, None, WOODF, -3), "ud_ad_refund": (0, 2, None, WOODF, -3), "ud_ad_new": (0, 2, None, WOODF, -3), "ud_tags": (0, 2, None, WOODF, -3), "ud_price": (6, 5, None, WOODF, 0), "ud_phone": (12, 12, None, WOODF, 0),
     "ud_laundry": (8, 3, None, GRASS, 0), "ud_laundry_burnt": (8, 3, ((-5, -1, 0), (5, 1, 6)), GRASS, 0), "ud_start": (6, 2, None, GRASS, 0), "ud_goal": (6, 2, None, GRASS, 0), "ud_coins": (10, 22, None, WOODF, 0), "ud_podium": (14, 14, None, GRASS, 0),
     "ud_confetti": (0, 3, ((-7, -1, 0), (7, 1, 11)), GRASS, 0), "ud_spark": (0, 3, ((-5.5, -1, 0), (5.5, 1, 9)), GRASS, 0), "ud_dust": (0, 6, ((-5, -1, 0), (5, 1, 4)), GRASS, 0), "ud_boomring": (0, 14, ((-5.5, -1, 0), (5.5, 1, 4)), GRASS, 0), "ud_newbox": (20, 8, ((-1.6, -1, -2.4), (1.6, 1, 2.3)), GRASS, -2.6)}


def setup(col, gz):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    proplib._MATS.clear()
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = int(os.environ.get("SAMP", "8"))
    for a, v in (("use_shadows", True), ("shadow_ray_count", int(os.environ.get("SRAY", "2"))), ("shadow_step_count", int(os.environ.get("SSTEP", "8"))), ("use_raytracing", os.environ.get("RT", "0") == "1")):
        setattr(sc.eevee, a, v)
    s_ = float(os.environ.get("SHR", "1"))                                                 # 그림자 해상도 배율 (점검용 빠른 렌더 0.25)
    sc.render.use_simplify, sc.eevee.shadow_resolution_scale = False, s_
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.62, 0.85, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.75
    s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    s.data.energy = 2.8
    s.data.angle = math.radians(3)
    s.rotation_euler = (math.radians(48), 0, math.radians(155))
    sc.collection.objects.link(s)
    g = bpy.data.objects.new("ground", bpy.data.meshes.new("ground"))
    g.data.from_pydata([(-300, -300, gz), (300, -300, gz), (300, 300, gz), (-300, 300, gz)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new("gm")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*col, 1)
    g.data.materials.append(m)
    sc.collection.objects.link(g)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = 50
    cam.data.clip_end = 1000
    sc.render.resolution_x = sc.render.resolution_y = RES
    return sc, cam


def bbox(root):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in root.children_recursive:
        if o.type in ("MESH", "FONT"):
            oe = o.evaluated_get(dg)
            for c in oe.bound_box:
                p = oe.matrix_world @ Vector(c)
                lo, hi = Vector(map(min, lo, p)), Vector(map(max, hi, p))
    return lo, hi


for it in argv[3:]:
    name, _, fs = it.partition(":")
    fs = [int(f) for f in fs.split(",")] if fs else [1]
    az, el, box, col, gz = V.get(name, (20, 8, None, GRASS, 0))
    sc, cam = setup(col, gz)
    k = proplib.Kit("prop_" + name)
    M.BUILDERS[name](k)
    sc.frame_set(fs[0])
    lo, hi = bbox(k.root)
    print("BOX", name, "lo", tuple(round(v, 2) for v in lo), "hi", tuple(round(v, 2) for v in hi), "objs", len(k.root.children_recursive), flush=True)
    if name not in V:                                                                       # 떠 있는 판·작은 소품은 바닥 위로 올림
        k.root.location.z += 0.05 - lo.z
        lo, hi = bbox(k.root)
    if box:
        lo, hi = Vector(box[0]), Vector(box[1])
    c = (lo + hi) / 2
    d = (hi - lo).length / 2 * 1.12 / math.tan(math.atan(18.0 / 50))
    a, e = math.radians(az), math.radians(el)
    cam.location = c + Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * d
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    if mode == "still":
        for f in fs:
            sc.frame_set(f)
            sc.render.filepath = os.path.join(outd, "still_%s_%02d.png" % (name, f))
            bpy.ops.render.render(write_still=True)
    else:
        nf = int(os.environ.get("NF", "48"))
        c0 = cam.location.copy()
        for f in (1, nf):
            cam.location = c0 + (c - c0) * 0.12 * (f - 1) / (nf - 1.0)
            cam.keyframe_insert("location", frame=f)
        sc.render.use_motion_blur = os.environ.get("MB", "1") == "1"
        sc.render.motion_blur_shutter = 0.5
        sc.frame_start, sc.frame_end = 1, nf
        od = os.path.join(outd, "move_%s" % name)
        os.makedirs(od, exist_ok=True)
        sc.render.filepath = od + "/"
        bpy.ops.render.render(animation=True)
    print("DONE", name, flush=True)
