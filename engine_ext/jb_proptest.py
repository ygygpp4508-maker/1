# -*- coding: utf-8 -*-
"""21편 소품 미리보기·움직임 점검 (jb_props.py).

    blender -b --python jb_proptest.py -- <engine_root> <outdir> <still|spin|grid> <name> [name ...]

still: 소품마다 3/4 앞 모습 한 장 -> <outdir>/still_<name>.png (640x640)
spin : 소품을 좌우로 ±35도 돌리고 카메라가 살짝 다가가는 48프레임(2초) -> <outdir>/spin_<name>/%04d.png (400x400)
grid : 여러 소품을 계단식 바닥에 한꺼번에 놓고 한 번에 렌더 (프레임당 고정 시간이 커서 하나씩보다 훨씬 빠름).
       칸마다 크기를 맞추고 spin 과 같은 돌기 + 다가가기. 칸 크기 CELL(300), 열 COLS(6), 프레임 FRAMES("1-48" 이나 "24").
       -> <outdir>/%04d.png, 칸 자리는 <outdir>/cells.json {이름: [x0, y0, x1, y1]} (1프레임 기준)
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
    s.rotation_euler = (math.radians(48), 0, math.radians(-35))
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
    import jb_props as G
    proplib._MATS.clear()                                   # 장면을 새로 열 때마다 재질 캐시 비움
    proplib.BUILDERS.update(G.BUILDERS)
    k = proplib.Kit("prop_" + name)
    G.BUILDERS[name](k)
    root = k.root
    if G.SIZES.get(name, {}).get("hand"):
        hold = bpy.data.objects.new("hold", None)
        bpy.context.scene.collection.objects.link(hold)
        root.parent = hold
        if name in ("umbrella_yellow",):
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


def grid():
    """소품 여러 개를 계단식 바닥(뒤 줄일수록 높음)에 놓고 한 화면에 렌더. 해는 카메라 쪽에서 비춤."""
    import json
    import proplib
    import jb_props as G
    sc, cam = setup()
    bpy.data.objects.remove(bpy.data.objects["ground"])
    bpy.data.objects["sun"].rotation_euler = (math.radians(-48), 0, math.radians(-30))
    proplib._MATS.clear()
    cell, cols = int(os.environ.get("CELL", "300")), int(os.environ.get("COLS", "6"))
    f0, _, f1 = os.environ.get("FRAMES", "1-48").partition("-")
    f0, f1, nf = int(f0), int(f1 or f0), 48
    rows = -(-len(names) // cols)
    el = math.radians(14)
    dy, dz = 1.5, (1.0 - 1.5 * math.sin(el)) / math.cos(el)                    # 화면에서 줄 간격이 1 이 되는 계단
    gm = bpy.data.materials["gm"]
    spots = {}
    for i, name in enumerate(names):
        c, rw = i % cols, i // cols
        k = proplib.Kit("prop_" + name)
        G.BUILDERS[name](k)
        lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
        for f in (1, 6, 12, 18, 24, 36, 48):
            sc.frame_set(f)
            a, b = bbox(k.root)
            if a.x < 1e8:
                lo, hi = Vector(map(min, lo, a)), Vector(map(max, hi, b))
        w = 2 * max(abs(lo.x), abs(hi.x), abs(lo.y) * 0.6, abs(hi.y) * 0.6)
        s = 0.8 / max(w, (hi.z - lo.z) * 1.05)
        base = Vector((-(c - (cols - 1) / 2.0), -rw * dy, rw * dz))
        if not G.SIZES[name].get("hand") and lo.z >= -0.001:
            zoff = 0.0                                                           # 바닥 소품은 계단 면에 딱 맞닿음
        else:
            zoff = -lo.z * s + 0.04
        hold = bpy.data.objects.new("turn", None)
        sc.collection.objects.link(hold)
        hold.location = base + Vector((0, 0, zoff))
        hold.scale = (s, s, s)
        k.root.parent = hold
        for f in range(1, nf + 1):
            hold.rotation_euler.z = math.radians(35 * math.sin(2 * math.pi * (f - 1) / (nf - 1.0)))
            hold.keyframe_insert("rotation_euler", frame=f, index=2)
        spots[name] = base
    for rw in range(rows):
        bm = bpy.data.meshes.new("step")
        X, y0, y1, z, zb = cols * 0.5 + 6, -rw * dy + 0.75, -rw * dy - 0.75, rw * dz, rw * dz - dz
        if rw == rows - 1:
            y1 -= 12
        if rw == 0:
            y0, zb = y0 + 3, z - 3
        bm.from_pydata([(-X, y0, z), (X, y0, z), (X, y1, z), (-X, y1, z), (-X, y0, zb), (X, y0, zb)], [],
                       [(0, 3, 2, 1), (0, 1, 5, 4)])
        ob = bpy.data.objects.new("step", bm)
        bm.materials.append(gm)
        sc.collection.objects.link(ob)
    ctr = Vector((0, -(rows - 1) * dy / 2, (rows - 1) * dz / 2 + 0.42))
    cam.data.lens = 150
    cam.data.sensor_fit = "HORIZONTAL"
    d = cols * cam.data.lens / 36.0
    d0 = Vector((0, math.cos(el), math.sin(el)))
    cam.data.clip_start = 1.0
    cam.rotation_euler = (-d0).to_track_quat("-Z", "Y").to_euler()
    for f in (1, nf):
        cam.location = ctr + d0 * d * (1.06 - 0.06 * (f - 1) / (nf - 1.0))
        cam.keyframe_insert("location", frame=f)
    sc.render.resolution_x, sc.render.resolution_y = cols * cell, rows * cell
    sc.eevee.taa_render_samples = int(os.environ.get("SAMP", "8"))
    from bpy_extras.object_utils import world_to_camera_view
    sc.frame_set(f0)
    W, H = cols * cell, rows * cell
    cells = {}
    for n, b in spots.items():
        p = world_to_camera_view(sc, cam, b + Vector((0, 0, 0.42)))
        x, y = p.x * W, (1 - p.y) * H
        cells[n] = [int(x - cell / 2), int(y - cell / 2), int(x + cell / 2), int(y + cell / 2)]
    json.dump(cells, open(os.path.join(outd, "cells.json"), "w"), ensure_ascii=False)
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(outd, "%04d.png" % f)
        bpy.ops.render.render(write_still=True)


if mode == "grid":
    grid()
    names = []
for name in names:
    sc, cam = setup()
    root = build(name)
    sc.frame_set(int(os.environ.get("FRAME", "1")))                  # 키프레임 소품은 그 프레임 모습으로 맞춤
    lo, hi = bbox(root)
    if lo.z < 0.0 or bpy.data.objects.get("hold") is not None:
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
