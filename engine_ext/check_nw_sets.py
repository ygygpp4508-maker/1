# -*- coding: utf-8 -*-
"""세트 면 겹침 점검: 서로 다른 덩어리의 같은 방향 면이 0.03 미만으로 가까우면서 실제로 겹치면 보고 (모서리 둥글림 전 모양, 회전한 물체 포함).

    /tmp/bvenv/bin/python check_nw_sets.py <engine_root> <set,...>
"""
import math
import os
import sys
from collections import defaultdict

ENG = sys.argv[1]
sys.path[:0] = [os.path.join(ENG, "bounce", "render"), os.path.join(ENG, "blender")]
import bpy  # noqa: E402
import bmesh  # noqa: E402
import sets as S  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

TOL = 0.03


def overlap(a, b, n):
    u = n.orthogonal().normalized()
    v = n.cross(u)
    A, B = [[(p.dot(u), p.dot(v)) for p in q] for q in (a, b)]
    for P in (A, B):
        for i in range(len(P)):
            (x0, y0), (x1, y1) = P[i], P[(i + 1) % len(P)]
            L = math.hypot(x1 - x0, y1 - y0)
            if L < 1e-6:
                continue
            ax, ay = -(y1 - y0) / L, (x1 - x0) / L
            pa, pb = [x * ax + y * ay for x, y in A], [x * ax + y * ay for x, y in B]
            if max(pa) <= min(pb) + 0.015 or max(pb) <= min(pa) + 0.015:
                return False
    return True


for name in sys.argv[2].split(","):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S.build(name, bpy.context.scene, S.look_for(name))
    bpy.context.view_layer.update()
    F, pid = defaultdict(list), 0
    cnt = 0
    AV, AF = [], []
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH":
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.transform(ob.matrix_world)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bm.faces.ensure_lookup_table()
        o = len(AV)
        bm.verts.index_update()
        AV += [v.co.copy() for v in bm.verts]
        AF += [[o + v.index for v in f.verts] for f in bm.faces]
        seen = {}
        for f in bm.faces:
            if f.index not in seen:
                pid += 1
                st = [f]
                seen[f.index] = pid
                while st:
                    for e in st.pop().edges:
                        for h in e.link_faces:
                            if h.index not in seen:
                                seen[h.index] = pid
                                st.append(h)
        for f in bm.faces:
            f.normal_update()
            n = f.normal.copy()
            if f.calc_area() < 4e-3 or n.z < -0.9:          # 아랫면은 안 보임
                continue
            c = f.calc_center_median()
            cnt += 1
            F[(round(n.x, 1), round(n.y, 1), round(n.z, 1))].append((n.dot(c), seen[f.index], n, [v.co.copy() for v in f.verts], ob.name + "/" + ob.data.materials[0].name, c))
        bm.free()
    TREE = BVHTree.FromPolygons(AV, AF)

    def buried(p):                                          # 다른 덩어리 속에 묻힌 면 (안 보임)
        h = TREE.ray_cast(p[5] + p[2] * 0.045, p[2])
        return h[0] is not None and h[1].dot(p[2]) > 0.0
    hits = {}
    for L in F.values():
        L.sort(key=lambda q: q[0])
        for i, a in enumerate(L):
            for b in L[i + 1:]:
                if b[0] - a[0] > (0.031 if max(abs(q) for q in a[2]) > 0.9999 else 1.5):
                    break
                if a[1] == b[1] or a[2].dot(b[2]) < 0.9995 or abs((b[5] - a[5]).dot(a[2])) > TOL:
                    continue
                if overlap(a[3], b[3], a[2]) and not (buried(a) and buried(b)):
                    hits.setdefault((a[4], b[4]), []).append(tuple(round(q, 2) for q in a[5]) + tuple(round(q, 1) for q in a[2]))
    print("CHECK", name, "faces", cnt, "pairs", len(hits), "hits", sum(map(len, hits.values())))
    for k, v in sorted(hits.items(), key=lambda q: -len(q[1]))[:25]:
        print("   ", k, len(v), v[:2])
