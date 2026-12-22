# -*- coding: utf-8 -*-
"""손 소품을 네모 인물의 손에, 이불을 앉은 인물에 맞춰 보는 점검.
    blender -b --python nw_paper_holdtest.py -- <engine_root> <outdir> <az> <name...>"""
import math
import os
import sys

argv = sys.argv[sys.argv.index("--") + 1:]
eng, outd, az, names = argv[0], argv[1], float(argv[2]), argv[3:]
sys.argv = ["x", "--", eng, outd, "still"]
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(eng, "bounce", "core")]
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import nw_paper_test as T  # noqa: E402
import proplib  # noqa: E402
import nw_paper as G  # noqa: E402

for name in names:
    sc, cam = T.setup()
    proplib._MATS.clear()
    sit = "blanket" in name
    k = proplib.Kit("man")
    s = 0.9
    z = 0.0 if sit else 2.0
    k.box((2 * s, 1 * s, 2 * s), (0, 0, (z + 1) * s), "#d9a93a")
    k.box((1.2 * s, 1.2 * s, 1.2 * s), (0, 0, (z + 2.6) * s), "#f0c9a0", bevel=0.2)
    k.box((1.35 * s, 1.35 * s, 0.5 * s), (0, -0.08, (z + 3.1) * s), "#1F6F73", bevel=0.2)
    for x in (-0.5, 0.5):
        k.box((0.96 * s, (2 if sit else 1) * s, (1 if sit else 2) * s), (x * s, 1.0 * s if sit else 0, (0.5 if sit else 1) * s), "#2c3a66")
    k.box((0.98 * s, 1 * s, 2 * s), (-1.5 * s, 0, (z + 1) * s), "#d9a93a")
    if sit:
        k.box((0.98 * s, 1 * s, 2 * s), (1.5 * s, 0, (z + 1) * s), "#d9a93a")
        p = proplib.Kit("p")
        G.BUILDERS[name](p)
    else:
        arm = bpy.data.objects.new("arm", None)
        sc.collection.objects.link(arm)
        arm.location, arm.rotation_euler, arm.scale = (1.5 * s, 0.5 * s, 3.5 * s), (math.radians(90), 0, 0), (s, s, s)
        a = proplib.Kit("a")
        a.box((0.98, 1, 2), (0, 0, 0), "#d9a93a")
        p = proplib.Kit("p")
        G.BUILDERS[name](p)
        a.root.parent = p.root.parent = arm
        g = G.SIZES[name]
        p.root.location, p.root.rotation_euler = g["grip"], tuple(math.radians(v) for v in g["hold_rot"])
    sc.frame_set(1)
    sc.render.resolution_x, sc.render.resolution_y = 360, 480
    T.frame_cam(cam, Vector((-2.4, -1, 0)), Vector((2.4, 2, 6.0 if not sit else 4.0)), az, 10, 1.0)
    sc.render.filepath = os.path.join(outd, "hold_%s_%d.png" % (name, az))
    bpy.ops.render.render(write_still=True)
    print("DONE", name)
