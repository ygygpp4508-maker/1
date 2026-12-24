# -*- coding: utf-8 -*-
"""24편 섬 소품 여러 개를 한 화면에 모아 2초 움직임 점검 (모션 블러 0.5, 카메라 천천히 다가감).

    blender -b --python mu_isle_group.py -- <engine_root> <outdir> <묶음 이름>      -> <outdir>/grp_<묶음>/%04d.png"""
import math
import os
import sys

A = sys.argv[sys.argv.index("--") + 1:]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [A[0], A[1], "none"]          # mu_isle_test 의 도우미만 씀
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mu_isle_test as MT  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

M, GRP = MT.M, A[2]
# 이름, 위치, yaw, 크기 / 카메라 자리, 보는 곳 / 바닥 색, 높이, 프레임 수, 화면
G = {
    "land": ([("mu_boar", (6.4, 1, 0), -35, 1), ("mu_boar_run", (1.6, 0.5, 0), -65, 1), ("mu_coconut", (-1.2, 4.2, 0), 0, 1), ("mu_bigleaf", (-6.4, 0.5, 0), 0, 1),
              ("mu_tally", (3.2, 6.4, 0), 0, 0.8), ("mu_mug", (-2.8, 4.6, 0), 0, 1.4), ("mu_boat", (-3.6, -5.5, 0), 55, 1), ("mu_pct_3", (4.6, -5, 6.6), 0, 0.9),
              ("mu_pct_100", (-4.4, -6, 7.4), 0, 0.9), ("mu_rps_rock", (8.8, -2, 5.4), 0, 0.8), ("mu_rps_paper", (0.2, -3, 6), 0, 0.8), ("mu_rps_scissors", (-8.6, -2, 5.4), 0, 0.8)],
             (0, 25, 8.5), (0, 0, 3.4), MT.SAND, 0, 48, (1280, 800)),
    "sea": ([("mu_fish_swim", (4.6, 7, -0.55), 0, 1), ("mu_fish_jump", (-0.6, 8, -0.55), 0, 1), ("mu_splash", (-5.4, 8, 0), 0, 1), ("mu_splash_big", (-7, -5, 0), 0, 1),
             ("mu_ship", (6, -10, 0), 60, 0.8)], (0, 27, 9.5), (0, 0, 2.6), MT.SEA, 0, 48, (1280, 800)),
    "wave": ([("mu_wave_big", (0, -4, 0), 0, 1)], (0, 27, 6), (0, 0, 5.6), MT.SEA, 0, 36, (900, 900)),
    "storm": ([("mu_rain", (0, 0, 0), 0, 1), ("mu_leaves", (0, 0, 0), 0, 1)], (0, 21, 5), (0, 0, 6), MT.SAND, 0, 48, (720, 1000)),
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
sc.frame_start, sc.frame_end = int(os.environ.get("START", "1")), nf
od = os.path.join(A[1], "grp_" + GRP)
os.makedirs(od, exist_ok=True)
sc.render.filepath = od + "/"
bpy.ops.render.render(animation=True)
print("DONE", GRP)
