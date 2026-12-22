# -*- coding: utf-8 -*-
"""25편 소품 미리보기·움직임 점검 (nw_tower.py).

    blender -b --python nw_tower_test.py -- <engine_root> <outdir> <still|spin> <name> [name ...]

still: 소품마다 3/4 앞 모습 한 장 -> <outdir>/still_<name>.png (640x640)
spin : 소품을 좌우로 ±35도 돌리고 카메라가 살짝 다가가는 48프레임(2초) -> <outdir>/spin_<name>/%04d.png (400x400)
손 소품은 칼날(+y)이 위로 오게 세워서 보여 준다. 바닥은 z = 0 의 넓은 판 (실제 세트처럼 소품 바닥과 맞닿음).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
eng, outd, mode = argv[0], argv[1], argv[2]
names = argv[3:]
PAIR = os.environ.get("WITH")                      # 같은 자리에 같이 놓을 소품 (예: nw_sendpaper 와 nw_press)
R = os.path.join(eng, "bounce", "render")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, R)
sys.path.insert(0, os.path.join(eng, "blender"))
os.makedirs(outd, exist_ok=True)


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 16
    for attr, val in (("use_shadows", True), ("use_raytracing", False), ("shadow_ray_count", 2),
                      ("shadow_step_count", 8)):
        try:
            setattr(sc.eevee, attr, val)
        except Exception:
            pass
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.52, 0.66, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    s.data.energy = 3.0
    s.data.angle = math.radians(3)
    s.rotation_euler = (math.radians(48), 0, math.radians(150 if os.environ.get("FRONT") else -35))
    sc.collection.objects.link(s)
    g = bpy.data.objects.new("ground", bpy.data.meshes.new("ground"))
    g.data.from_pydata([(-80, -80, 0), (80, -80, 0), (80, 80, 0), (-80, 80, 0)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new("gm")
    m.diffuse_color = (0.36, 0.42, 0.3, 1)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.3, 0.38, 0.24, 1)
    g.data.materials.append(m)
    sc.collection.objects.link(g)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = 50
    cam.data.clip_start = 0.05
    cam.data.clip_end = 1000
    return sc, cam


def build(name):
    import proplib
    import nw_tower as G
    proplib._MATS.clear()                                   # 장면을 새로 열 때마다 재질 캐시 비움
    proplib.BUILDERS.update(G.BUILDERS)
    k = proplib.Kit("prop_" + name)
    G.BUILDERS[name](k)
    root = k.root
    if G.SIZES.get(name, {}).get("hand"):
        hold = bpy.data.objects.new("hold", None)
        bpy.context.scene.collection.objects.link(hold)
        root.parent = hold
        if name in ("nw_none", "mu_knife_stone", "mu_logcarry"):
            root.rotation_euler = (math.radians(90), 0, 0)               # +y (우산 끝) -> 위
        return hold
    return root


def bbox(root):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    lo, hi = Vector((1e9, 1e9, 1e9)), Vector((-1e9, -1e9, -1e9))
    for o in root.children_recursive:
        if o.type not in ("MESH", "FONT"):
            continue
        oe = o.evaluated_get(dg)
        for c in oe.bound_box:
            p = oe.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, p))
            hi = Vector(map(max, hi, p))
    return lo, hi


def frame_cam(cam, lo, hi, az=28.0, el=14.0, pad=1.25):
    c = (lo + hi) / 2
    rad = (hi - lo).length / 2 * pad
    d = rad / math.tan(math.atan(18.0 / cam.data.lens))
    a, e = math.radians(az), math.radians(el)
    cam.location = c + Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * d
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    return c, d


for name in names:
    sc, cam = setup()
    root = build(name)
    if PAIR:
        import proplib
        proplib.build(PAIR).parent = root
    if os.environ.get("HEAD"):                                                 # 정수리 소품: 반지름 HEAD 인 공을 머리 대신 밑에
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=float(os.environ["HEAD"]), location=(0, 0, -float(os.environ["HEAD"])))
        bpy.ops.object.shade_smooth()
        bpy.context.object.parent = root
    sc.frame_set(int(os.environ.get("FRAME", "1")))                  # 키프레임 소품은 그 프레임 모습으로 맞춤
    lo, hi = bbox(root)
    if (lo.z < -0.55 and not os.environ.get("NOLIFT")) or bpy.data.objects.get("hold") is not None:
        root.location.z += -lo.z + (0.3 if bpy.data.objects.get("hold") is not None else 0.0)
        lo, hi = bbox(root)
    if mode == "still":
        sc.render.resolution_x = sc.render.resolution_y = int(os.environ.get("RES", "640"))
        frame_cam(cam, lo, hi, float(os.environ.get("AZ", "28")), float(os.environ.get("EL", "14")),
                  float(os.environ.get("PAD", "1.25")))
        sc.frame_set(int(os.environ.get("FRAME", "1")))
        sc.render.filepath = os.path.join(outd, "still_%s.png" % name)
        bpy.ops.render.render(write_still=True)
    else:
        sc.render.resolution_x = sc.render.resolution_y = int(os.environ.get("RES", "300"))
        sc.eevee.taa_render_samples = int(os.environ.get("SAMP", "8"))
        sc.render.use_motion_blur = True                                   # 본 렌더와 같은 조건 (모션 블러 0.5, 레이트레이싱)
        sc.render.motion_blur_shutter = 0.5
        sc.eevee.use_raytracing = os.environ.get("RT", "1") == "1"
        if os.environ.get("BOX"):                                         # 움직이는 소품: 화면에 담을 상자 크기 (가로,세로)
            bw, bh = (float(v) for v in os.environ["BOX"].split(","))
            lo, hi = Vector((-bw / 2, -1, 0)), Vector((bw / 2, 1, bh))
        c, d = frame_cam(cam, lo, hi, az=0.0, el=12.0)
        c0 = cam.location.copy()
        NF = int(os.environ.get("NF", "48"))
        for f in range(1, NF + 1):
            t = (f - 1) / (NF - 1.0)
            root.rotation_euler.z = math.radians(35 * math.sin(2 * math.pi * t))
            root.keyframe_insert("rotation_euler", frame=f, index=2)
            cam.location = c0 + (c - c0) * 0.12 * t
            cam.keyframe_insert("location", frame=f)
        sc.frame_start, sc.frame_end = 1, NF
        od = os.path.join(outd, "spin_%s" % name)
        os.makedirs(od, exist_ok=True)
        sc.render.filepath = od + "/"
        bpy.ops.render.render(animation=True)
    print("DONE", name, tuple(round(v, 2) for v in lo), tuple(round(v, 2) for v in hi))
