# -*- coding: utf-8 -*-
"""23편 세트B 면 겹침 점검: 서로 다른 덩어리의 면이 같은 방향, 평면 거리 0.03 미만, 실제 다각형으로 겹치면 보고.
gr_set_coplanar_check.py 와 달리 부모·모서리 둥글림까지 적용한 모습에서, 모든 방향의 면을, 감싸는 상자가 아닌 다각형으로 본다.

    blender -b --python dr_setb_check.py -- <engine_root> <set> [look]
"""
import math
import os
import sys
from collections import defaultdict

argv = sys.argv[sys.argv.index("--") + 1:]
eng, nm = argv[0], argv[1]
R = os.path.join(eng, "bounce", "render")
sys.path[:0] = [R, os.path.join(eng, "blender")]
import bpy  # noqa: E402
import sets as S  # noqa: E402

TOL = 0.03
bpy.ops.wm.read_factory_settings(use_empty=True)
S.build(nm, bpy.context.scene, S.look_for(nm, argv[2] if len(argv) > 2 else None))
bpy.context.scene.frame_set(1)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
P, part = [], 0
for ob in bpy.context.scene.objects:
    if ob.type != "MESH":
        continue
    ev = ob.evaluated_get(dg)
    me, M = ev.to_mesh(), ev.matrix_world
    if len(me.polygons) > 30000:                          # 한 장 지형 (자기끼리는 안 겹침)
        print("skip terrain", ob.name)
        continue
    par = list(range(len(me.vertices)))

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for e in me.edges:
        a, b = (find(i) for i in e.vertices)
        par[a] = b
    N = M.to_3x3().inverted().transposed()
    for f in me.polygons:
        if f.area < 1e-3:
            continue
        P.append(((part, find(f.vertices[0])), (N @ f.normal).normalized(), [M @ me.vertices[i].co for i in f.vertices], ob.name))
    part += 1


def overlap(a, b, n):
    u = n.orthogonal().normalized()
    v = n.cross(u)
    A, B = ([(p.dot(u), p.dot(v)) for p in q] for q in (a, b))
    for Q in (A, B):
        for (x0, y0), (x1, y1) in zip(Q, Q[1:] + Q[:1]):
            L = math.hypot(x1 - x0, y1 - y0)
            if L < 1e-7:
                continue
            ax, ay = (y0 - y1) / L, (x1 - x0) / L
            pa, pb = ([x * ax + y * ay for x, y in q] for q in (A, B))
            if max(pa) <= min(pb) + 0.01 or max(pb) <= min(pa) + 0.01:
                return False
    return True


CELL = 3.0
grid = defaultdict(list)
for i, (_, n, vs, _) in enumerate(P):
    lo = [int(min(v[k] for v in vs) // CELL) for k in range(3)]
    hi = [int(max(v[k] for v in vs) // CELL) for k in range(3)]
    if (hi[0] - lo[0] + 1) * (hi[1] - lo[1] + 1) * (hi[2] - lo[2] + 1) > 4000:
        print("skip huge face", P[i][3])
        continue
    for x in range(lo[0], hi[0] + 1):
        for y in range(lo[1], hi[1] + 1):
            for z in range(lo[2], hi[2] + 1):
                grid[x, y, z].append(i)
hits = {}
for L in grid.values():
    for ii, i in enumerate(L):
        a = P[i]
        for j in L[ii + 1:]:
            b = P[j]
            if a[0] == b[0] or a[1].dot(b[1]) < 0.9995 or abs(a[1].dot(b[2][0] - a[2][0])) > TOL or (i, j) in hits:
                continue
            if overlap(a[2], b[2], a[1]):
                c = sum(a[2], a[2][0] * 0) / len(a[2])
                hits[i, j] = (a[3], b[3], tuple(round(v, 2) for v in c), tuple(round(v, 2) for v in a[1]))
print("OVERLAP", nm, "faces", len(P), "hits", len(hits))
seen = set()
for h in hits.values():
    if h[:2] not in seen and len(seen) < 25:
        seen.add(h[:2])
        print("   ", h)
