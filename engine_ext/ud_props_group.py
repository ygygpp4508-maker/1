# -*- coding: utf-8 -*-
"""30편 소품 여러 개를 한 화면에 모아 2초 움직임 점검 (모션 블러 0.5, 카메라 천천히 다가감).

    blender -b --python ud_props_group.py -- <engine_root> <outdir> <묶음 이름>      -> <outdir>/grp_<묶음>/%04d.png"""
import math
import os
import sys

A = sys.argv[sys.argv.index("--") + 1:]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [A[0], A[1], "none"]          # ud_props_test 의 도우미만 씀
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ud_props_test as MT  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

M, GRP = MT.M, A[2]
# 이름, 위치, yaw, 크기 / 카메라 자리, 보는 곳 / 바닥 색, 높이, 프레임 수, 화면
G = {
    "ads": ([("ud_ad", (8.2, 0, 0.3), 0, 1), ("ud_ad_refund", (0, -1, 0.3), 0, 1), ("ud_ad_new", (-8.2, 0, 0.3), 0, 1)], (0, 24, 5), (0, 0, 4.6), MT.WOODF, 0, 24, (1280, 620)),
    "box": ([("ud_box_lid", (7.4, -1, 0), 10, 1), ("ud_box_things", (0, 2.5, 0), 0, 1), ("ud_phone", (-6.6, 1.5, 0), 0, 1), ("ud_price", (-7.5, -8, 0), 0, 1)], (0, 20, 13), (0, 0, 1.8), MT.WOODF, 0, 24, (1280, 700)),
    "yard": ([("ud_laundry_burnt", (5.4, 0, 0), 0, 1), ("ud_laundry", (-5.4, 0, 0), 0, 1), ("ud_tags", (0, -4, 4.6), 0, 1), ("ud_newbox", (0, 5, 2.6), 0, 1), ("ud_goldbag", (2.6, 5, 0), 0, 1), ("ud_ad_hand", (-2.6, 5, 0.3), 0, 1)], (0, 22, 6), (0, 0, 3.9), MT.GRASS, 0, 48, (1280, 760)),
    "race": ([("ud_goal", (0, -7, 0), 0, 1), ("ud_confetti", (0, -1, 0), 0, 1), ("ud_spark", (0, 0, 0.5), 0, 1), ("ud_podium", (0, -2, 0), 0, 1), ("ud_coins", (4.6, 2, 0), 0, 1), ("ud_dust", (-5.5, 1, 0), 0, 0.8), ("ud_boomring", (0, 0, 0), 0, 0.9)], (0, 22, 6), (0, 0, 4.2), MT.GRASS, 0, 48, (1000, 900)),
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
