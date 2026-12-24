"""19편 세트 면 겹침(같은 평면 겹침) 정밀 점검: 서로 다른 덩어리(메시 섬)의 면이 같은 방향(내적 > 0.999)·평면 거리 0.03 미만이고
평면 위에서 실제로 겹치는 넓이가 0.0005 넘으면 보고 (gr_set_coplanar_check 는 상자 겹침이라 둥근 면 이웃을 잘못 잡음 -> 볼록 다각형 자르기로 실제 넓이 계산).
모든 방향 면 (둥근 벽·기운 면 포함). 바닥(z=0) 아래 면과 땅에 닿은 밑면은 안 보이므로 뺌.

    blender -b --python tw_coplanar_check.py -- <engine_root> tw_plaza,tw_hall[+키] ...
"""
import os
import sys
from collections import defaultdict

argv = sys.argv[sys.argv.index("--") + 1:]
eng, names = argv[0], argv[1].split(",")
R = os.path.join(eng, "bounce", "render")
sys.path.insert(0, R)
sys.path.insert(0, os.path.join(eng, "blender"))
import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import sets as S  # noqa: E402

TOL = 0.03


def clip(subj, clipper):
    """Sutherland-Hodgman (2D, clipper 는 볼록, 반시계)."""
    out = subj
    n = len(clipper)
    for i in range(n):
        a, b = clipper[i], clipper[(i + 1) % n]
        inp, out = out, []
        if not inp:
            break

        def inside(p):
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

        def inter(p, q):
            x1, y1, x2, y2 = p[0], p[1], q[0], q[1]
            x3, y3, x4, y4 = a[0], a[1], b[0], b[1]
            den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
            if abs(den) < 1e-12:
                return q
            t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
            return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
        for j in range(len(inp)):
            p, q = inp[j - 1], inp[j]
            if inside(q):
                if not inside(p):
                    out.append(inter(p, q))
                out.append(q)
            elif inside(p):
                out.append(inter(p, q))
    return out


def area(poly):
    s = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i - 1]
        x2, y2 = poly[i]
        s += x1 * y2 - x2 * y1
    return s / 2


for nm in names:
    base, *keys = nm.split("+")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lk = S.look_for(base)
    lk.update({k: True for k in keys})
    S.build(base, bpy.context.scene, lk)
    bpy.context.view_layer.update()
    polys = []
    pid = 0
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH" or len(ob.data.polygons) > 200000:
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.transform(ob.matrix_world)
        bm.faces.ensure_lookup_table()
        seen = {}
        for f in bm.faces:
            if f.index in seen:
                continue
            stack = [f]
            seen[f.index] = pid
            while stack:
                g = stack.pop()
                for e in g.edges:
                    for h in e.link_faces:
                        if h.index not in seen:
                            seen[h.index] = pid
                            stack.append(h)
            pid += 1
        for f in bm.faces:
            n = f.normal.copy()
            if n.length < 0.5 or f.calc_area() < 1e-4:
                continue
            if max(v.co.z for v in f.verts) <= 0.001:          # 바닥 윗면(0) 아래는 안 보임
                continue
            if n.z < -0.5 and max(v.co.z for v in f.verts) < 0.05:   # 땅에 닿은 밑면
                continue
            polys.append((seen[f.index], n, n.dot(f.verts[0].co), [v.co.copy() for v in f.verts], ob.name))
        bm.free()
    buckets = defaultdict(list)
    for p in polys:
        n = p[1]
        buckets[(round(n.x * 10), round(n.y * 10), round(n.z * 10), round(p[2] / 0.6))].append(p)
    hits, rep = 0, []
    keys = list(buckets.keys())
    done = set()
    for key in keys:
        L = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for dd in (-1, 0, 1):
                        k2 = (key[0] + dx, key[1] + dy, key[2] + dz, key[3] + dd)
                        if k2 >= key:
                            L += [(k2, p) for p in buckets.get(k2, [])]
        A = buckets[key]
        for a in A:
            n = a[1]
            # 평면 좌표축
            t = Vector((1, 0, 0)) if abs(n.x) < 0.9 else Vector((0, 1, 0))
            u = n.cross(t).normalized()
            v = n.cross(u).normalized()
            pa = [(c.dot(u), c.dot(v)) for c in a[3]]
            if area(pa) < 0:
                pa = pa[::-1]
            for (k2, b) in L:
                if a is b or a[0] == b[0] or (id(b), id(a)) in done:
                    continue
                if n.dot(b[1]) < 0.999 or abs(a[2] - b[2]) > TOL + 0.5:
                    continue
                cb_ = sum((c for c in b[3]), Vector()) / len(b[3])
                if abs(n.dot(cb_) - a[2]) > TOL:                         # b 의 가운데가 a 평면에서 TOL 안
                    continue
                done.add((id(a), id(b)))
                pb = [(c.dot(u), c.dot(v)) for c in b[3]]
                if area(pb) < 0:
                    pb = pb[::-1]
                ov = clip(pa, pb)
                if len(ov) >= 3 and abs(area(ov)) > 5e-4:
                    hits += 1
                    if True:
                        c = [round(sum(x[i] for x in a[3]) / len(a[3]), 2) for i in range(3)]
                        cb = [round(sum(x[i] for x in b[3]) / len(b[3]), 2) for i in range(3)]
                        rep.append((a[4], b[4], c, cb, [round(x, 2) for x in n], round(abs(area(ov)), 4)))
    print("COPLANAR", nm, "faces", len(polys), "hits", hits)
    cnt = defaultdict(int)
    for r in rep:
        cnt[(r[0].split(".")[0], r[1].split(".")[0], tuple(r[4]))] += 1
    for k, v in sorted(cnt.items(), key=lambda kv: -kv[1]):
        print("   pair", k, v)
    for r in sorted(rep, key=lambda r: -r[5])[:int(os.environ.get("NREP", "25"))]:
        print("   ", r)
