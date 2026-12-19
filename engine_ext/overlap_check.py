# -*- coding: utf-8 -*-
"""겹침 검사 (11편): OVERLAP=1 로 렌더하면 그림 대신 프레임마다
몸(배우) ↔ 다른 몸, 몸 ↔ 지형지물/소품 메시가 서로 파고드는지 BVH 로 검사해 overlap.json 으로 남긴다.

닿기만 하는 면(발바닥-바닥)은 잡지 않도록 배우 메시는 SHRINK 만큼 안쪽으로 줄여서 본다.
"""
import json
import os

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SHRINK = float(os.environ.get("OV_SHRINK", "0.04"))


def _bvh(ob, dg, shrink):
    ev = ob.evaluated_get(dg)
    try:
        me = ev.to_mesh()
    except RuntimeError:
        return None, None
    if me is None or len(me.vertices) == 0:
        ev.to_mesh_clear()
        return None, None
    bm = bmesh.new()
    bm.from_mesh(me)
    ev.to_mesh_clear()
    bm.transform(ob.matrix_world)
    bm.normal_update()
    if shrink:
        for v in bm.verts:
            v.co -= v.normal * shrink
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    lo = Vector((min(v.co.x for v in bm.verts), min(v.co.y for v in bm.verts), min(v.co.z for v in bm.verts)))
    hi = Vector((max(v.co.x for v in bm.verts), max(v.co.y for v in bm.verts), max(v.co.z for v in bm.verts)))
    t = BVHTree.FromBMesh(bm)
    vs = [v.co.copy() for v in bm.verts]
    bm.free()
    return (t, vs), (lo, hi)


def _hit(a, b):
    return all(a[0][i] <= b[1][i] and b[0][i] <= a[1][i] for i in range(3))


def run(scene, rigs, held, holes, outdir):
    dg = bpy.context.evaluated_depsgraph_get()
    actor_objs = {}
    for n, rig in rigs.items():
        actor_objs[n] = [o for o in rig["collection"].objects if o.type == "MESH"]
        for objs, _t0, _t1 in held.get(n, []):
            actor_objs[n] += [o for o in objs if o.type == "MESH"]
    owned = {o.name for v in actor_objs.values() for o in v}
    for n, (_root, objs) in holes.items():
        owned |= {o.name for o in objs}
    others = [o for o in scene.objects if o.type == "MESH" and o.name not in owned]
    cache = {}
    print("OV objects", {n: len(v) for n, v in actor_objs.items()}, "set", len(others))
    out = []
    step = scene.frame_step
    for f in range(scene.frame_start, scene.frame_end + 1, step):
        scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        A = {}
        for n, objs in actor_objs.items():
            A[n] = []
            for o in objs:
                if o.hide_render:
                    continue
                t, bb = _bvh(o, dg, SHRINK)
                if t:
                    A[n].append((o.name, t, bb))
        S = []
        for o in others:
            if o.hide_render:
                continue
            key = (o.name, tuple(round(x, 4) for r in o.matrix_world for x in r))
            if key not in cache:
                cache[key] = _bvh(o, dg, 0.0)
            t, bb = cache[key]
            if t:
                S.append((o.name, t, bb))
        hits = []
        names = list(A)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                for na, ta, ba in A[a]:
                    for nb, tb, bb in A[b]:
                        if _hit(ba, bb) and ta[0].overlap(tb[0]):
                            hits.append(["actor", a, na, b, nb])
        for a in names:
            for na, ta, ba in A[a]:
                for ns, ts, bs in S:
                    if _hit(ba, bs) and ta[0].overlap(ts[0]):
                        hits.append(["set", a, na, ns, ns])
        gaps = []
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                best = (99.0, "", "")
                for na, ta, ba in A[a]:
                    for nb, tb, bb in A[b]:
                        if not _hit((ba[0] - Vector((1, 1, 1)), ba[1] + Vector((1, 1, 1))), bb):
                            continue
                        for v in ta[1]:
                            r = tb[0].find_nearest(v)
                            if r[0] is not None and r[3] < best[0]:
                                best = (r[3], na, nb)
                if best[0] < 1.0:
                    gaps.append([a, b, round(best[0] + 2 * SHRINK, 3), best[1], best[2]])
        out.append({"frame": f, "hits": hits, "gaps": gaps})
        print("OV", f, len(hits), sorted({(h[0], h[1], h[3]) for h in hits})[:6])
    os.makedirs(outdir, exist_ok=True)
    json.dump(out, open(os.path.join(outdir, "overlap.json"), "w"), ensure_ascii=False)
    print("OVERLAP done ->", os.path.join(outdir, "overlap.json"))


def coplanar(scene, rigs, held, outdir, frame=1, eps=0.004):
    """같은 평면에 겹친 면 (z-fighting = 반짝임) 찾기: 서로 다른 메시의 면이 거의 같은 평면에서 겹치면 보고."""
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    faces = []   # (obj name, normal, d, center, bbox)
    for o in scene.objects:
        if o.type != "MESH" or o.hide_render:
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        if me is None:
            continue
        mw = o.matrix_world
        n3 = mw.to_3x3().inverted().transposed()
        for p in me.polygons:
            if p.area < 1e-4:
                continue
            vs = [mw @ me.vertices[i].co for i in p.vertices]
            nn = (n3 @ p.normal).normalized()
            c = sum(vs, Vector()) / len(vs)
            lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
            hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
            faces.append((o.name, nn, nn.dot(c), lo, hi, c))
        ev.to_mesh_clear()
    # bucket by rounded plane
    from collections import defaultdict
    B = defaultdict(list)
    for f in faces:
        n = f[1]
        key = (round(n.x, 2), round(n.y, 2), round(n.z, 2), round(f[2] / eps))
        B[key].append(f)
    hits = defaultdict(int)
    EX = {}
    for key, L0 in list(B.items()):
        L1 = B.get(key[:3] + (key[3] + 1,), [])
        if len(L0) + len(L1) < 2:
            continue
        pairs = [(L0[i], L0[j]) for i in range(len(L0)) for j in range(i + 1, len(L0))] + [(x, y) for x in L0 for y in L1]
        for a, b in pairs:
            if True:
                if a[0] == b[0] or a[1].dot(b[1]) < 0.999 or abs(a[1].dot(b[5] - a[5])) > eps:
                    continue
                ov = [min(a[4][k], b[4][k]) - max(a[3][k], b[3][k]) for k in range(3)]
                n = a[1]
                # overlap area in plane: require positive overlap on the two axes most perpendicular to normal
                axes = sorted(range(3), key=lambda k: abs(n[k]))[:2]
                if all(ov[k] > 0.02 for k in axes):
                    hits[tuple(sorted((a[0], b[0])))] += 1
                    EX.setdefault(tuple(sorted((a[0], b[0]))), []).append([a[0][-5:]] + [round(x, 3) for x in a[5]] + [b[0][-5:]] + [round(x, 3) for x in b[5]] + [round(x, 3) for x in b[1]] + [round(x, 4) for x in (a[2], b[2])])
    out = sorted(([a, b, c] for (a, b), c in hits.items()), key=lambda x: -x[2])
    json.dump(out, open(os.path.join(outdir, "coplanar.json"), "w"), ensure_ascii=False)
    for r in out[:60]:
        print("CP", r, EX[(r[0], r[1])][:3])
    print("COPLANAR done", len(out))
