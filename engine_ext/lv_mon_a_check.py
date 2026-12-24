"""크기, 거의 겹친 면, 추와 사슬이 몸을 뚫는지 점검.  python lv_mon_a_check.py <engine_root> [이름...]"""
import os, sys
from collections import Counter
R = os.path.join(sys.argv[1], "bounce", "render")
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), R, os.path.join(sys.argv[1], "bounce", "core")]
import bpy
import numpy as np
from mathutils import Vector, kdtree
import proplib
import lv_mon_a as M


def tag(o):
    while o and not o.name.startswith(("lvj_", "lvs_")):
        o = o.parent
    return o.name.split(".")[0][4:] if o else "?"


for n in M.NAMES:
    if len(sys.argv) > 2 and n not in sys.argv[2:]:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    proplib._MATS.clear()
    k = proplib.Kit("p")
    M.BUILDERS[n](k)
    sc, N = bpy.context.scene, M.LEN[n]
    O = [(o, tag(o)) for o in k.root.children_recursive if o.type == "MESH"]
    for f in sorted({1, N // 4, N // 2, 3 * N // 4, N}):
        sc.frame_set(f); bpy.context.view_layer.update()
        A, lo, hi, bad = [], np.full(3, 1e9), np.full(3, -1e9), Counter()
        for oi, (o, t) in enumerate(O):
            if abs(o.matrix_world.determinant()) < 1e-6:
                continue
            m = np.array(o.matrix_world); L = len(o.data.polygons)
            c = np.empty(L * 3); o.data.polygons.foreach_get("center", c)
            q = np.empty(L * 3); o.data.polygons.foreach_get("normal", q)
            c = c.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
            q = q.reshape(-1, 3) @ np.linalg.inv(m[:3, :3]); q /= np.linalg.norm(q, axis=1)[:, None] + 1e-12
            lo, hi = np.minimum(lo, c.min(0)), np.maximum(hi, c.max(0))
            A += [(oi, t, a, b) for a, b in zip(c, q) if a[2] > 0.02]
        kd = kdtree.KDTree(len(A))
        for i, a in enumerate(A):
            kd.insert(a[2], i)
        kd.balance()
        for i, a in enumerate(A):
            for _, j, d in kd.find_range(a[2], 0.07):
                b = A[j]
                if j > i and a[0] != b[0] and abs(a[3] @ b[3]) > 0.998 and abs((a[2] - b[2]) @ a[3]) < 0.012:
                    bad[tuple(sorted((a[1], b[1])))] += 1
        print(n, f, "lo", lo.round(1), "hi", hi.round(1), "겹침", sum(bad.values()), bad.most_common(4), flush=True)
    if "lock" in n:                                                           # 몸통 상자 안으로 들어간 깊이
        w = []
        for f in range(1, N + 1):
            sc.frame_set(f); bpy.context.view_layer.update()
            inv = k.root.children_recursive[[o.name.startswith("lvo_body") for o in k.root.children_recursive].index(True)].matrix_world.inverted()
            for o, t in O:
                if t[:2] in ("ln", "wt") and t[-2:] != "_0":
                    P = np.array([inv @ (o.matrix_world @ v.co) for v in list(o.data.vertices)[::4]])
                    g = ((np.abs((P - np.array(M.LC)) / np.array(M.LR)) ** M.LP).sum(1) ** (1 / M.LP)).min()
                    w.append((round(float(g), 2), f, t))
        print("  몸통까지 (1보다 작으면 뚫음)", sorted(w)[:6], flush=True)
