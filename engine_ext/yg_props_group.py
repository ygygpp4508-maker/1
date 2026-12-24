# -*- coding: utf-8 -*-
"""29편 소품 여러 개를 한 화면에 모아 2초 움직임 점검 (모션 블러 0.5, 카메라 천천히 다가감).

    blender -b --python yg_props_group.py -- <engine_root> <outdir> <묶음 이름>      -> <outdir>/grp_<묶음>/%04d.png"""
import math
import os
import sys

A = sys.argv[sys.argv.index("--") + 1:]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [A[0], A[1], "none"]          # yg_props_test 의 도우미만 씀
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yg_props_test as MT  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

M, GRP = MT.M, A[2]
# 이름, 위치, yaw, 크기 / 카메라 자리, 보는 곳 / 바닥 색, 높이, 프레임 수, 화면
G = {
    "food": ([("yg_rice_big", (5.4, -3, 0), 0, 1), ("yg_fruit_big", (-5.2, -3, 0), 0, 1), ("yg_rice_split", (3.6, 3, 0), 0, 0.75), ("yg_fruit_split", (-3.6, 3, 0), 0, 0.75), ("yg_bowl", (0, 4.5, 0), 0, 1.3), ("yg_chili", (0.2, 1.5, 0), 0, 1.5), ("yg_dish1", (-7.4, 3.5, 0), 0, 1), ("yg_dish2", (7.4, 3.5, 0), 0, 1)],
             (0, 21, 6), (0, 0, 2.8), MT.WOODF, 0, 48, (1200, 640)),
    "field": ([("yg_mush_cut", (6.5, -8, 0), 0, 0.8), ("yg_cannon", (-6.5, -2, 0), 30, 1), ("yg_meatpile", (0.6, -5, 0), 0, 1), ("yg_boom", (-7, -7, 5), 0, 0.8), ("yg_rocks", (0, 1, 0), 0, 0.8), ("yg_petal", (0, 2, 0), 0, 1), ("yg_spark", (0, 0, 0.5), 0, 1)],
              (0, 23, 7), (0, 0, 3.6), MT.GRASS, 0, 48, (1200, 640)),
    "wind": ([("yg_wind", (0, 0, 0), 0, 1), ("yg_map", (0, -6, 0.6), 0, 1), ("yg_mush_big", (7.5, -6, 0), 0, 0.7)], (0, 20, 5), (0, 0, 4), MT.GRASS, 0, 24, (900, 700)),
    "table": ([("yg_table_long", (0, 0, 0), 0, 1)], (5, 21, 7.5), (0, 2, 1.2), MT.GRASS, 0, 24, (700, 900)),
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
