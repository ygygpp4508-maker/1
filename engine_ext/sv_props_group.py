# -*- coding: utf-8 -*-
"""33편 소품 여러 개를 한 화면에 모아 2초 움직임 점검 (모션 블러 0.5, 카메라 천천히 다가감).

    blender -b --python sv_props_group.py -- <engine_root> <outdir> <묶음 이름>      -> <outdir>/grp_<묶음>/%04d.png"""
import math
import os
import sys

A = sys.argv[sys.argv.index("--") + 1:]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [A[0], A[1], "none"]          # sv_props_test 의 도우미만 씀
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sv_props_test as MT  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

M, GRP = MT.M, A[2]
# 이름, 위치, yaw, 크기 / 카메라 자리, 보는 곳 / 바닥 색, 높이, 프레임 수, 화면
G = {
    "close": ([("sv_shell_big", (5.6, 0, 0.1), 0, 1), ("sv_shell_out", (-0.4, 0, 0), 0, 0.95), ("sv_thermo", (-6.2, 0, 0), 0, 0.85), ("sv_clock_drop", (10.6, -1, 0), 0, 0.9), ("sv_map", (-11, 0, 0), 0, 0.85)], (0, 27, 5), (0, 0, 3.1), MT.WOODF, 0, 36, (1280, 460)),
    "beach": ([("sv_end", (3.6, 3, 0), 0, 1), ("sv_melted", (-3.6, 3.5, 0), 0, 1), ("sv_boat", (-9, -9, 0), 0, 1), ("sv_wave_in", (0, -4, 0), 0, 1), ("sv_gulls", (0, -8, 6), 0, 1), ("sv_parasol", (8.6, 1, 0), 0, 1), ("sv_shell", (0, 4.5, 0), 0, 1)], (0, 21, 11), (0, 0, 2.4), MT.SAND, 0, 48, (1280, 800)),
    "road": ([("sv_bus_out", (7.6, -4, 0), 0, 1), ("sv_bus_smoke", (0.2, -4, 2.6), 0, 1), ("sv_truck_out", (-7.6, -4, 0), 0, 1), ("sv_icebox_open", (4.5, 3, 0), 0, 1), ("sv_icebox", (1, 3, 0), 0, 1), ("sv_rabbit", (-2.4, 3, 0), 0, 1), ("sv_puddle", (-6, 4, 0), 0, 1), ("sv_drips", (-6, 4, 0), 0, 1)], (0, 27, 7), (0, 0, 3.4), MT.GRASS, 0, 48, (1280, 640)),
    "snow": ([("sv_cycle", (5, 0, 0), 0, 0.95), ("sv_truck_back", (-5, -1, 0), 0, 0.85), ("sv_snowfall", (0, 1, 0), 0, 0.9), ("sv_snowball", (0, 2, 0), 0, 0.8), ("sv_spark", (0, -2, 0), 0, 1), ("sv_aircon", (0, -3, 8), 0, 1)], (0, 25, 6), (0, 0, 4.2), MT.WOODF, 0, 80, (1100, 780)),
    "loops": ([("sv_snowfall", (0, 0, 0), 0, 1), ("sv_drips", (3, 3, 2), 0, 1), ("sv_bus_smoke", (-5, 0, 1), 0, 1), ("sv_aircon", (0, 1, 7), 0, 1)], (0, 25, 6), (0, 0, 5.4), MT.GRASS, 0, 48, (900, 800)),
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
