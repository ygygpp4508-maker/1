# -*- coding: utf-8 -*-
"""22편 소품 여러 개를 한 장면에 늘어놓고 2초(48프레임) 움직임 점검: 각자 ±35도 돌고 카메라가 다가감.
    blender -b --python cl_motion_sheet.py -- <engine_root> <outdir> <한 칸 크기> <이름[:배율]> ...   (한 줄 최대 4개)
"""
import math
import os
import sys

A = sys.argv[sys.argv.index("--") + 1:]
eng, outd, cell, items = A[0], A[1], float(A[2]), A[3:]
sys.argv = ["blender", "--", eng, outd, "none"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cl_proptest as P  # noqa: E402  (장면·빛 준비 함수만 씀)
from mathutils import Vector  # noqa: E402

sc, cam = P.setup()
import cl_props as G  # noqa: E402
import proplib  # noqa: E402
proplib._MATS.clear()
nc = min(4, len(items))
nr = -(-len(items) // nc)
flat = os.environ.get("TOP") == "1"
for i, it in enumerate(items):
    n, _, s = it.partition(":")
    k = proplib.Kit("prop_" + n)
    G.BUILDERS[n](k)
    r = k.root
    s = float(s or 1)
    r.scale = (s, s, s)
    z = 0.0
    if G.SIZES.get(n, {}).get("hand"):
        r.rotation_euler.x, z = math.radians(80), 2.2 * s
    elif n.startswith(("skill", "rank", "sky", "hit", "wipe", "atk", "big", "ink_core")):
        z = cell * 0.45
    r.location = (-(i % nc - (nc - 1) / 2) * cell, -(i // nc) * cell * 1.5, z)
    z0 = 0.0
    for f in range(1, 49):
        r.rotation_euler.z = z0 + math.radians(35 * math.sin(2 * math.pi * (f - 1) / 47))
        r.keyframe_insert("rotation_euler", frame=f, index=2)
W = nc * cell
c = Vector((0, -(nr - 1) * cell * 0.75, cell * 0.35))
d = W * 1.45 + nr * cell * 0.3
e = math.radians(50 if flat else 20)
for f in range(1, 49):
    q = d * (1 - 0.12 * (f - 1) / 47)
    cam.location = c + Vector((0, math.cos(e), math.sin(e))) * q
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f)
sc.render.resolution_x, sc.render.resolution_y = 800, int(os.environ.get("RY", "500"))
sc.eevee.taa_render_samples = 8
if os.environ.get("SHADOW", "1") == "0":                             # 면 깜빡임만 빨리 볼 때
    sc.eevee.use_shadows = False
sc.frame_start, sc.frame_end = (int(v) for v in os.environ.get("FR", "1-48").split("-"))
os.makedirs(outd, exist_ok=True)
sc.render.filepath = outd + "/"
P.bpy.ops.render.render(animation=True)
