# -*- coding: utf-8 -*-
"""22편 소품 미리보기·움직임 점검 (cl_props.py).

    blender -b --python tw_proptest.py -- <engine_root> <outdir> <still|spin> <name> [name ...]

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
    s.rotation_euler = (math.radians(48), 0, math.radians(float(os.environ.get("SUN", "150"))))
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
    import dr_doors as G
    proplib._MATS.clear()                                   # 장면을 새로 열 때마다 재질 캐시 비움
    proplib.BUILDERS.update(G.BUILDERS)
    k = proplib.Kit("prop_" + name)
    G.BUILDERS[name](k)
    root = k.root
    if G.SIZES.get(name, {}).get("hand"):
        hold = bpy.data.objects.new("hold", None)
        bpy.context.scene.collection.objects.link(hold)
        root.parent = hold
        if False:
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


# 여러 소품을 한 줄에 세워 한 번에 렌더 (움직임 점검): <name[*배율]> ...  -> <outdir>/<TAG>/%04d.png
sc, cam = setup()
SP, NF = float(os.environ.get("SP", "8.5")), int(os.environ.get("NF", "48"))
import proplib
import dr_doors as G
proplib._MATS.clear()
proplib.BUILDERS.update(G.BUILDERS)
roots = []
for i, it in enumerate(names):
    name, _, sca = it.partition("*")
    r = proplib.build(name)
    sca = float(sca or 1)
    h = bpy.data.objects.new("hold%d" % i, None)
    sc.collection.objects.link(h)
    r.parent = h
    h.scale = (sca,) * 3
    h.location = (((len(names) - 1) / 2 - i) * SP, 0, 4.0 if "key" in name or "handle" in name else 0.0)
    for f in range(1, NF + 1):
        h.rotation_euler.z = math.radians(35 * math.sin(2 * math.pi * (f - 1) / (NF - 1.0)))
        h.keyframe_insert("rotation_euler", frame=f, index=2)
W = len(names)
sc.render.resolution_x, sc.render.resolution_y = int(os.environ.get("PX", "260")) * W, int(int(os.environ.get("PX", "260")) * 1.25)
sc.eevee.taa_render_samples = 8
sc.render.use_motion_blur = os.environ.get("MB", "1") == "1"
sc.render.motion_blur_shutter = 0.5
sc.eevee.use_raytracing = os.environ.get("RT", "0") == "1"
cam.data.lens = 85
c = Vector((0, 0, 3.8))
d = SP * W / 2 / (18.0 / 85)
for f in range(1, NF + 1):
    cam.location = c + Vector((0, 0.978, 0.208)) * d * (1.0 - 0.1 * (f - 1) / (NF - 1.0))
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)
F = os.environ.get("FR", "1-%d" % NF).split("-")
sc.frame_start, sc.frame_end = int(F[0]), int(F[1])
sc.render.filepath = os.path.join(outd, os.environ.get("TAG", "row"), "")
bpy.ops.render.render(animation=True)
print("DONE")
