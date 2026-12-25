# -*- coding: utf-8 -*-
"""36편 소품 여러 개를 한 화면에 모아 2초 움직임 점검 (모션 블러 0.5, 카메라 천천히 다가감).

    blender -b --python fk_props_group.py -- <engine_root> <outdir> <묶음 이름>      -> <outdir>/grp_<묶음>/%04d.png"""
import math
import os
import sys

A = sys.argv[sys.argv.index("--") + 1:]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [A[0], A[1], "none"]          # fk_props_test 의 도우미만 씀
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fk_props_test as MT  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

M, GRP = MT.M, A[2]
# 이름, 위치, yaw, 크기 / 카메라 자리, 보는 곳 / 바닥 색, 높이, 프레임 수, 화면
FL = (0.20, 0.25, 0.33)
Z0 = (0, 0, 0)
G = {
    "f": ([("fk_feast", (0, 2, 1.0), 0, 1.3), ("fk_box_open", (3.2, 2, 4.0), 0, 1.3), ("fk_note", (-0.6, 2, 4.2), 0, 1.4), ("fk_box", (-3.8, 2, 4.0), 14, 1.2)], (0, 22, 7.0), (0, 0, 3.8), FL, 0, 48, (1100, 860)),
    "a": ([("fk_shelf_go", (6.4, 0, 0), 0, 1), ("fk_count15", (0, 0, 0), 0, 1), ("fk_paper", (-6.6, 0, 0), 0, 1), ("fk_box", (4.9, 5, 0), 12, 1), ("fk_box_open", (-4.6, 5, 0), -10, 1)], (0, 27, 6.5), (0, 0, 4.2), FL, 0, 48, (1100, 860)),
    "b": ([("fk_wrist", (6.4, 1, 0), 0, 1), ("fk_wrist_bow", (-6.6, 1, 0), 0, 1), ("fk_crack", (0, -1, 0), 0, 1), ("fk_breath", (6.0, 0, 7.0), 0, 1), ("fk_breath_r", (-6.0, 0, 7.0), 0, 1), ("fk_bang", (0, 5, 1.6), 0, 0.5)], (0, 27, 6.5), (0, 0, 4.2), FL, 0, 48, (1100, 860)),
    "c": ([("fk_pots", (0, 5.5, 0), 0, 1), ("fk_feast", (0, 1.5, 1.2), 0, 1), ("fk_steam", (0, 5.6, 0.8), 0, 0.6), ("fk_shovels", (5.8, -1.5, 0), 0, 1), ("fk_slab", (0, -4.5, 0), 0, 1), ("fk_can_open", (-4.6, 0, 1), 0, 1.6), ("fk_torch", (-6.4, 0, 2), 30, 1.6), ("fk_note", (-6.0, 1, 3.4), 0, 1), ("fk_can", (4.4, 6, 0.6), 0, 1.3), ("fk_bowl", (-4.6, 6, 0.6), 0, 1.3)], (0, 24, 7.5), (0, 0, 3.6), FL, 0, 48, (1100, 860)),
    "d": ([("fk_storm", (0, 0, 0), 0, 1), ("fk_spark", (0, 4, 1), 0, 1), ("fk_dust", (0, -2, 0), 0, 1)], (0, 22, 5.5), (0, 0, 4.6), FL, 0, 48, (1100, 860)),
    "e": ([("fk_snowfall", (0, 0, 0), 0, 1), ("fk_petals", (0, 0, 0), 0, 1)], (0, 22, 5.5), (0, 0, 4.6), FL, 0, 48, (1100, 860)),
}
items, cp, look, col, gz, nf, (rx, ry) = G[GRP]
sc, cam = MT.setup(col, gz)
for v in bpy.data.objects["ground"].data.vertices:
    v.co.x *= 0.3
    v.co.y *= 0.3
sc.render.resolution_x, sc.render.resolution_y = rx, ry
for n, p, yaw, s in items:
    k = MT.proplib.Kit("prop_" + n)
    M.BUILDERS[n](k)
    k.root.location, k.root.rotation_euler, k.root.scale = p, (0, 0, math.radians(yaw)), (s,) * 3
c, c0 = Vector(look), Vector(cp)
cam.data.lens = 36
cam.rotation_euler = (c - c0).to_track_quat("-Z", "Y").to_euler()
for f in (1, nf):
    cam.location = c0 + (c - c0) * 0.08 * (f - 1) / (nf - 1.0)
    cam.keyframe_insert("location", frame=f)
sc.render.use_motion_blur, sc.render.motion_blur_shutter = True, 0.5
a = int(os.environ.get("START", "1"))
sc.frame_start, sc.frame_end = a, min(nf, a + int(os.environ.get("CHUNK", "12")) - 1)        # 12프레임씩 끊음
od = os.path.join(A[1], "grp_" + GRP)
os.makedirs(od, exist_ok=True)
sc.render.filepath = od + "/"
bpy.ops.render.render(animation=True)
print("DONE", GRP)
