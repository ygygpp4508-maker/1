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
    "dog": ([("ac_dog_sit", (2.9, 0.6, 0), 0, 1), ("ac_dog_run", (0.9, -0.6, 0), -60, 1), ("ac_dog_happy", (-1.2, 0.4, 0), 10, 1), ("ac_dog_lick", (-3.4, 0.6, 0), 0, 1), ("ac_dog_held", (4.6, -0.5, 1.3), 0, 1)],
            (0, 11, 2.8), (0.4, 0, 1.15), MT.GRASS, 0, 48, (1100, 620)),
    "sign": ([("ac_age_roll", (3.3, -3, 8.2), 0, 1), ("ac_count2", (-3.4, -3, 8.2), 0, 1), ("ac_calendar_flip", (3.6, -3, 3.1), 0, 1), ("ac_achoo", (-3, 0, 3), 0, 1)], (0, 20, 6), (0, 0, 5.0), MT.WOODF, 0, 72, (1000, 900)),
    "wind": ([("ac_yearwind", (0, 0, 0), 0, 1), ("ac_note_big", (0, -4, 0.3), 0, 1)], (0, 18, 5), (0, 0, 4.4), MT.GRASS, 0, 24, (900, 900)),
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
