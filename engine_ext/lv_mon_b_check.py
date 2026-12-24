"""크기, 면 겹침, 바닥 아래로 내려간 부품 점검.  python lv_mon_b_check.py <engine_root> [이름..]"""
import math, os, sys
R = os.path.join(sys.argv[1], "bounce", "render")
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), R, os.path.join(sys.argv[1], "bounce", "core")]
import bpy, numpy as np
from collections import defaultdict
from mathutils import Vector
import proplib, lv_mon_b as M
for n in sys.argv[2:] or M.NAMES:
    bpy.ops.wm.read_factory_settings(use_empty=True); proplib._MATS.clear()
    k = proplib.Kit("p"); M.BUILDERS[n](k); sc = bpy.context.scene
    ob = [o for o in k.root.children_recursive if o.type == "MESH"]
    raw = {o: np.array([v.co for v in o.data.vertices]) for o in ob}
    big = {o: [p for p in o.data.polygons] for o in ob}
    N, bd = 48 if n == "lv_toad" else 24, None
    LOW = []
    LO, HI, BAD, HIT, seat = np.full(3, 1e9), np.full(3, -1e9), {}, 0, []
    for f in list(range(1, N + 1, 2 if N == 24 else 4)) + ([48, 100, 144] if n in ("lv_toad_flip", "lv_bird_fall") else []):
        sc.frame_set(f); bpy.context.view_layer.update(); G = defaultdict(list); bad = defaultdict(int)
        if bd and N == 24:
            p = bd.matrix_world @ Vector(M.SEAT); seat.append((f, round(p.y, 2), round(p.z, 2), round(math.degrees(bd.matrix_world.to_euler().x), 1)))
        for oi, o in enumerate(ob):
            if abs(o.matrix_world.determinant()) < 1e-9: continue
            m = np.array(o.matrix_world); V = raw[o] @ m[:3, :3].T + m[:3, 3]; LOW.append((round(float(V[:, 2].min()), 2), f, o.parent.name)) if "pile" not in o.parent.name and "puff" not in o.parent.name else None; LO, HI = np.minimum(LO, V.min(0)), np.maximum(HI, V.max(0))
            if bd and N == 24 and any(a.name.startswith(("udwin", "udwout")) for a in (o.parent, o.parent.parent) if a):
                q = V - np.array((0, seat[-1][1], seat[-1][2])); HIT += int(((abs(q[:, 0]) < 1.65) & (abs(q[:, 1]) < 0.45) & (q[:, 2] > 0.1)).sum())
            for p in big[o]:
                if p.area < 0.004: continue
                P = V[list(p.vertices)]; c = P.mean(0); nn = np.array(p.normal @ o.matrix_world.to_3x3().inverted()); nn /= np.linalg.norm(nn)
                if nn[np.argmax(abs(nn))] < 0: nn = -nn
                G[tuple(np.round(c / 0.35).astype(int))].append((oi, nn, float(nn @ c), c, math.sqrt(p.area)))
        for L in G.values():
            for i in range(len(L)):
                for j in range(i):
                    a, b = L[i], L[j]
                    if a[0] != b[0] and abs(a[1] @ b[1]) > 0.9995 and abs(a[2] - b[2]) < 0.012 and np.linalg.norm(a[3] - b[3]) < 0.4 * (a[4] + b[4]):
                        bad[tuple(sorted((ob[a[0]].parent.name, ob[b[0]].parent.name)))] += 0 if {x.parent.name.split('.')[0] for x in (ob[a[0]], ob[b[0]])} <= {'iris', 'lveye', 'lidu', 'lidd', 'swirl'} else 1
        BAD[f] = dict(bad)
    print(n, "lo", LO.round(2), "hi", HI.round(2), "겹침", {f: {k: v for k, v in b.items() if v} for f, b in BAD.items() if any(b.values())}, "바닥 아래", sorted(set(LOW))[:6], "프레임별 최저", {f: min(a for a, g, _ in LOW if g == f) for f in sorted({g for _, g, _ in LOW})}, flush=True)
    if seat: print("  SEAT", seat)
