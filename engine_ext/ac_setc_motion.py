# -*- coding: utf-8 -*-
"""세트 움직임 점검 (배우 없이, 14편~): 카메라가 천천히 움직이는 짧은 렌더로 반짝임(깜빡임)·가장자리 확인.
본 렌더와 같은 색 보정(노출·블룸·채도)을 씌운다. 키 5 스터드 회색 마네킹(크기 비교용)을 옵션으로 세운다.

    blender -b --python set_motion.py -- <engine_root> <set> <outdir> <cam0> <cam1> <tgt0> <tgt1> [frames] [WxH] [samples] [look(+키)] [lens] [dummies x,y;x,y]
"""
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
eng, set_name, outd = argv[0], argv[1], argv[2]
vec = lambda s: Vector([float(v) for v in s.split(",")])  # noqa: E731
c0, c1, t0, t1 = vec(argv[3]), vec(argv[4]), vec(argv[5]), vec(argv[6])
NF = int(argv[7]) if len(argv) > 7 else 48
W, H = [int(v) for v in (argv[8] if len(argv) > 8 else "720x1280").split("x")]
SAMP = int(argv[9]) if len(argv) > 9 else 8
LOOK = argv[10] if len(argv) > 10 and argv[10] != "-" else None
LENS = float(argv[11]) if len(argv) > 11 else 30.0
DUM = [tuple(float(v) for v in p.split(",")) for p in argv[12].split(";")] if len(argv) > 12 and argv[12] else []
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
if LOOK and "+" in LOOK:                       # 룩 이름 + 켤 키들: sp_dark+scanner_red
    _b, *_ks = LOOK.split("+")
    lk = S.look_for(set_name, _b or None)
    lk.update({k: True for k in _ks})
else:
    lk = S.look_for(set_name, LOOK)
S.build(set_name, scene, lk)
for i, (x, y) in enumerate(DUM):
    S.box("dummy%d" % i, (x, y, 2.5), (1.6, 0.9, 5.0), S.mat("dummy", "#8a8f99", 0.6), 0.0, bevel=0.0)
    S.box("dummyh%d" % i, (x, y, 5.6), (1.1, 1.1, 1.1), S.mat("dummyh", "#f0c8a0", 0.6), 0.0, bevel=0.0)
S.finish(lk)
if os.environ.get("PROPS"):
    import proplib
    for it in os.environ["PROPS"].split(";"):
        nm, xyz = it.split(":")
        k = proplib.build(nm)
        rt = getattr(k, "root", k)
        rt.location = vec(xyz)

# 본 렌더와 같은 색 보정 (blender_render.build_compositor 와 같은 순서)
ng = bpy.data.node_groups.new("comp", "CompositorNodeTree")
ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
N, L = ng.nodes, ng.links.new
cur = N.new("CompositorNodeRLayers").outputs["Image"]
if lk.get("exposure"):
    ex = N.new("CompositorNodeExposure")
    ex.inputs["Exposure"].default_value = lk["exposure"]
    L(cur, ex.inputs["Image"])
    cur = ex.outputs["Image"]
if lk.get("bloom"):
    g = N.new("CompositorNodeGlare")
    g.inputs["Type"].default_value = "Bloom"
    try:
        g.inputs["Quality"].default_value = "High"
    except Exception:
        pass
    g.inputs["Threshold"].default_value = lk.get("bloom_threshold", 0.9)
    g.inputs["Smoothness"].default_value = 0.25
    g.inputs["Strength"].default_value = lk["bloom"]
    g.inputs["Size"].default_value = lk.get("bloom_size", 0.55)
    L(cur, g.inputs["Image"])
    cur = g.outputs["Image"]
to = N.new("CompositorNodeConvertColorSpace")
to.from_color_space, to.to_color_space = "Linear Rec.709", "sRGB"
L(cur, to.inputs["Image"])
cur = to.outputs["Image"]
if abs(lk.get("sat", 1.0) - 1.0) > 1e-3:
    hs = N.new("CompositorNodeHueSat")
    hs.inputs["Saturation"].default_value = lk["sat"]
    L(cur, hs.inputs["Image"])
    cur = hs.outputs["Image"]
if abs(lk.get("contrast", 0.0)) > 1e-3:
    bc = N.new("CompositorNodeBrightContrast")
    bc.inputs["Contrast"].default_value = 100.0 * lk["contrast"]
    L(cur, bc.inputs["Image"])
    cur = bc.outputs["Image"]
back = N.new("CompositorNodeConvertColorSpace")
back.from_color_space, back.to_color_space = "sRGB", "Linear Rec.709"
L(cur, back.inputs["Image"])
L(back.outputs["Image"], N.new("NodeGroupOutput").inputs[0])
scene.compositing_node_group = ng
scene.render.use_compositing = True

os.makedirs(outd, exist_ok=True)
for f in range(int(os.environ.get('FROM', 0)), min(NF, int(os.environ.get('TO', NF)))):
    u = f / max(1, NF - 1)
    u = u * u * (3 - 2 * u)
    p = c0.lerp(c1, u)
    tg = t0.lerp(t1, u)
    cam.location = p
    cam.rotation_euler = (tg - p).to_track_quat("-Z", "Y").to_euler()
    scene.frame_set(f + 1)
    S.update_cutaways(p, tg)
    scene.render.filepath = os.path.join(outd, "%04d.png" % f)
    if os.path.exists(scene.render.filepath) and os.path.getsize(scene.render.filepath) > 1000:   # 이어서 렌더
        continue
    bpy.ops.render.render(write_still=True)
print("done", outd)
