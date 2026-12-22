# -*- coding: utf-8 -*-
"""여러 소품을 한 화면에 나란히 놓고 2초(48프레임) 움직임을 한 번에 점검 (소품마다 따로 도는 것보다 훨씬 빠름).
    blender -b --python nw_paper_grouptest.py -- <engine_root> <outdir> <첫프레임> <끝프레임> <name:폭:높이[:바닥 z]> ..."""
import math
import os
import sys

argv = sys.argv[sys.argv.index("--") + 1:]
eng, outd, f0, f1, items = argv[0], argv[1], int(argv[2]), int(argv[3]), argv[4:]
sys.argv = ["x", "--", eng, outd, "none"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402

import nw_paper_test as T  # noqa: E402  (엔진 경로를 먼저 잡음)
import nw_paper as G  # noqa: E402
import proplib  # noqa: E402

sc, cam = T.setup()
sc.eevee.taa_render_samples, sc.eevee.use_raytracing = 8, True
sc.render.use_motion_blur, sc.render.motion_blur_shutter = True, 0.5
COL = 4
for i, it in enumerate(items):
    n, w, h, *z = it.split(":")
    s = 4.2 / max(float(w), float(h))
    k = proplib.Kit(n)
    G.BUILDERS[n](k)
    p = bpy.data.objects.new("cell", None)
    sc.collection.objects.link(p)
    k.root.parent = p
    r, c = divmod(i, COL)
    p.location = ((COL - 1) * 2.5 - 5.0 * c, -4.0 * r, 0.3 + 5.2 * r - float(z[0] if z else 0) * s)
    p.scale = (s, s, s)
    for f in range(1, 50):
        p.rotation_euler.z = math.radians(30 * math.sin(math.tau * (f - 1) / 48))
        p.keyframe_insert("rotation_euler", frame=f, index=2)
rows = (len(items) + COL - 1) // COL
cam.data.type = "ORTHO"
cam.data.ortho_scale = 20.0
for f, x in ((1, -0.25), (48, 0.25)):
    cam.location = (x, 40, 2.6 * rows + 3.0)
    cam.rotation_euler = (math.radians(86), 0, math.radians(180))
    cam.keyframe_insert("location", frame=f)
sc.render.resolution_x, sc.render.resolution_y = 1200, 320 * rows
sc.frame_start, sc.frame_end = f0, f1
sc.render.filepath = outd + "/"
bpy.ops.render.render(animation=True)
