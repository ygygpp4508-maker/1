"""괴물 크기, 머리 위 자리, 면 겹침 점검.  python yg_mon_check.py <engine_root>"""
import math, os, sys
R = os.path.join(sys.argv[1], "bounce", "render")
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), R, os.path.join(sys.argv[1], "bounce", "core")]
import bpy, numpy as np
from mathutils import Vector
import proplib, yg_mon as M
from collections import defaultdict
FR = dict(sleep=(1,), wake=(1, 8, 20, 36), snort=(8, 12, 16), bloom=(1, 20, 48), run=(1, 7, 13, 19))
for n, kd in M.KINDS.items():
    if len(sys.argv) > 2 and n not in sys.argv[2:]: continue
    bpy.ops.wm.read_factory_settings(use_empty=True); proplib._MATS.clear()
    k = proplib.Kit("p"); M.BUILDERS[n](k); sc = bpy.context.scene
    hd = next(o for o in k.root.children_recursive if o.name.startswith("yg_head"))
    seat = Vector(M.SEAT) - Vector([float(v) for v in M.HC])
    if kd == "run":
        for f in range(1, 25, 3):
            sc.frame_set(f); bpy.context.view_layer.update(); p = hd.matrix_world @ seat; print("SEAT", f, [round(v, 2) for v in p], "기울기", round(math.degrees(hd.matrix_world.to_euler().x), 1))
    for f in FR.get(kd, (1, 13)):
        sc.frame_set(f); bpy.context.view_layer.update()
        lo, hi, bad, G = np.full(3, 1e9), np.full(3, -1e9), 0, defaultdict(list)
        for oi, o in enumerate(k.root.children_recursive):
            if o.type != "MESH" or abs(o.matrix_world.determinant()) < 1e-9: continue
            m = np.array(o.matrix_world); V = np.array([v.co for v in o.data.vertices]) @ m[:3, :3].T + m[:3, 3]
            st = o.parent and o.parent.name.startswith("ygst_")
            if not st: lo, hi = np.minimum(lo, V.min(0)), np.maximum(hi, V.max(0))
            for p in o.data.polygons:
                if p.area < 0.02: continue
                P = V[list(p.vertices)]; nn = np.cross(P[1] - P[0], P[2] - P[0]); l = np.linalg.norm(nn)
                if l < 1e-6: continue
                nn /= l; nn = nn if tuple(np.round(nn, 3)) > (0, 0, 0) else -nn
                if P[:, 2].max() < 0.12: continue
                c = P.mean(0); G[tuple(np.round(c / 0.6).astype(int))].append((oi, nn, float(nn @ c), c, math.sqrt(p.area)))
        for L in G.values():
            for i in range(len(L)):
                for j in range(i):
                    a, b = L[i], L[j]
                    if a[0] != b[0] and abs(a[1] @ b[1]) > 0.9995 and abs(a[2] - b[2]) < 0.03 and np.linalg.norm(a[3] - b[3]) < 0.4 * (a[4] + b[4]): bad += 1
        print(n, f, "lo", lo.round(1), "hi", hi.round(1), "겹침", bad, flush=True)
