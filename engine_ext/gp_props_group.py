# -*- coding: utf-8 -*-
"""26편 소품 여러 개를 한 화면에 모아 2초 움직임 점검 (모션 블러 0.5, 카메라 천천히 다가감).

    blender -b --python gp_props_group.py -- <engine_root> <outdir> <묶음 이름>      -> <outdir>/grp_<묶음>/%04d.png"""
import math
import os
import sys

A = sys.argv[sys.argv.index("--") + 1:]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [A[0], A[1], "none"]          # gp_props_test 의 도우미만 씀
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gp_props_test as MT  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

M, GRP = MT.M, A[2]
# 이름, 위치, yaw, 크기 / 카메라 자리, 보는 곳 / 바닥 색, 높이, 프레임 수, 화면
G = {
    "act": ([("gp_box_open", (2.6, 3, 0), -10, 1), ("gp_dust", (-3.6, 2, -1.5), 0, 0.9), ("gp_door_slam", (6.6, -3, 0), 0, 0.9), ("gp_steps3", (-3.2, -4, 7.4), 0, 0.9), ("gp_flashpop", (1.6, -2, 6.4), 0, 1),
             ("gp_box", (-3.4, -0.5, 0), 20, 0.9)], (0, 22, 11), (0, 0, 3.4), MT.WOODF, 0, 48, (1100, 860)),
    "loop": ([("gp_star_big", (5.2, 0, 3.6), 0, 1), ("gp_bell_ring", (-4.8, -3, 1.2), 0, 0.95), ("gp_num30", (6, -4, 9.4), 0, 0.75), ("gp_num31", (0.2, -4, 9.4), 0, 0.75), ("gp_num32", (-5.6, -4, 9.4), 0, 0.75),
              ("gp_confetti", (0, 0, 0), 0, 1)], (0, 24, 6), (0, 0, 5.4), MT.GRASS, 0, 48, (1100, 860)),
    "still": ([("gp_diploma_big", (4.2, -2, 0.2), 0, 0.85), ("gp_camera_old", (-3.4, -1, 0), 28, 1.1), ("gp_door", (-7.2, -3, 0), 0, 0.9)], (0, 21, 6), (-0.6, 0, 3), MT.WOODF, 0, 48, (1100, 800)),
    "hand": ([("gp_diploma", (2.7, 0, 0.05), 0, 1), ("gp_diploma_flat", (1.2, -0.6, 1.5), 0, 1), ("gp_star", (0.6, 0.6, 0.05), 0, 1), ("gp_flash", (-0.6, 0.6, 0.5), 30, 1), ("gp_bouquet", (-1.9, 0, 0.0), 0, 1),
              ("gp_match", (1.5, 1.4, 0), 0, 0.8)], (0, 7.6, 2.6), (0.3, 0, 1.2), MT.GRASS, 0, 48, (1100, 800)),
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
