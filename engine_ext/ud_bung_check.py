"""붕붕이 크기, 앉는 자리, 거의 겹친 면 점검.  python ud_bung_check.py <engine_root> [이름...]"""
import math, os, sys
from collections import Counter
R = os.path.join(sys.argv[1], "bounce", "render")
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), R, os.path.join(sys.argv[1], "bounce", "core")]
import bpy
import numpy as np
from mathutils import Vector, kdtree
import proplib
import ud_bung as M


def tag(o):
    while o and (o.name.split(".")[0] in ("p",) or not o.name.split(".")[0].replace("_o", "").isidentifier() or o.type == "MESH"):
        o = o.parent
    return o.name.split(".")[0] if o else "?"


for n, kd in M.KINDS.items():
    if len(sys.argv) > 2 and n not in sys.argv[2:]:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    proplib._MATS.clear()
    k = proplib.Kit("p")
    M.BUILDERS[n](k)
    sc = bpy.context.scene
    N = M.LEN.get(kd[0], 48)
    if kd[0] in ("fly", "up"):
        q = next(o for o in k.root.children_recursive if o.name.startswith("ud_torso_o"))
        for f in range(1, 25, 3):
            sc.frame_set(f); bpy.context.view_layer.update()
            p = q.matrix_world @ Vector(M.SEAT)
            up = (q.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized(); fw = (q.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
            print("SEAT", n, f, [round(v, 3) for v in p], "앞들림", round(math.degrees(math.asin(fw.z)), 1), "옆기울기", round(math.degrees(math.asin(up.x)), 1), flush=True)
    lo, hi, bad = np.full(3, 1e9), np.full(3, -1e9), Counter()
    for f in (1, N // 4 + 1, N // 2 + 1, N * 3 // 4 + 1):
        sc.frame_set(f); bpy.context.view_layer.update()
        A = []
        for oi, o in enumerate(k.root.children_recursive):
            if o.type != "MESH" or abs(o.matrix_world.determinant()) < 1e-6:
                continue
            m = np.array(o.matrix_world)
            c = np.empty(len(o.data.polygons) * 3); o.data.polygons.foreach_get("center", c)
            nn = np.empty_like(c); o.data.polygons.foreach_get("normal", nn)
            c = c.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
            nn = nn.reshape(-1, 3) @ np.linalg.inv(m[:3, :3]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-12
            t = tag(o)
            if t not in ("fire", "core", "smoke"):
                lo, hi = np.minimum(lo, c.min(0)), np.maximum(hi, c.max(0))
            if f == 1 and t not in ("fire", "core", "smoke", "ud_all"):
                A += [(oi, t, o.material_slots[0].name if o.material_slots else "", a, b) for a, b in zip(c, nn) if a[2] > 0.02]
        if f == 1:
            kd_ = kdtree.KDTree(len(A))
            for i, a in enumerate(A):
                kd_.insert(a[3], i)
            kd_.balance()
            for i, a in enumerate(A):
                for co, j, d in kd_.find_range(a[3], 0.06):
                    b = A[j]
                    if j > i and a[0] != b[0] and abs(a[4] @ b[4]) > 0.998 and abs((a[3] - b[3]) @ a[4]) < 0.012:
                        bad[tuple(sorted(((a[1], a[2][:12]), (b[1], b[2][:12]))))] += 1
    print(n, "lo", lo.round(2), "hi", hi.round(2), "겹침", sum(bad.values()), bad.most_common(4), flush=True)
