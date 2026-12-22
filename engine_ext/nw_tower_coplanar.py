# -*- coding: utf-8 -*-
"""25편 소품(nw_tower)마다 서로 다른 부품의 면이 같은 평면에서 겹치는 곳(반짝임 원인)을 찾는다.

    /tmp/bvenv/bin/python nw_tower_coplanar.py <engine_root> [name,...]   (name@프레임 이면 그 프레임 모습으로 점검)
면 두 개가 (1) 법선이 같은 방향, (2) 평면 거리 0.03 미만, (3) 평면 위 다각형이 실제로 겹치면 보고한다.
"""
import math
import os
import sys
from collections import defaultdict

ENG = sys.argv[1]
sys.path[:0] = [os.path.join(ENG, "bounce", "render"), os.path.join(ENG, "bounce", "core")]
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import proplib  # noqa: E402
import nw_tower as space_props  # noqa: E402

NAMES = sys.argv[2].split(",") if len(sys.argv) > 2 and sys.argv[2] else list(space_props.BUILDERS)
TOL = 0.03


def faces_of(root):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for oi, ob in enumerate(root.children_recursive):
        if ob.type not in ("MESH", "FONT"):
            continue
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        M = ev.matrix_world
        if abs(M.to_3x3().determinant()) < 1e-9:              # 크기 0 (그 프레임엔 안 보임)
            continue
        R = M.to_3x3().inverted().transposed()
        for p in me.polygons:
            if p.area < 1e-5:
                continue
            n = (R @ p.normal).normalized()
            vs = [M @ me.vertices[i].co for i in p.vertices]
            out.append((oi, ob.name, n, vs))
        ev.to_mesh_clear()
    return out


def poly_overlap(a, b, n):
    """평면에 투영한 두 볼록 다각형이 (넓이를 가지고) 겹치는지: 분리축 검사 (0.01 여유)."""
    u = n.orthogonal().normalized()
    v = n.cross(u)
    A = [(p.dot(u), p.dot(v)) for p in a]
    B = [(p.dot(u), p.dot(v)) for p in b]
    for P in (A, B):
        for i in range(len(P)):
            x0, y0 = P[i]
            x1, y1 = P[(i + 1) % len(P)]
            ax, ay = -(y1 - y0), x1 - x0
            L = math.hypot(ax, ay)
            if L < 1e-9:
                continue
            ax, ay = ax / L, ay / L
            pa = [x * ax + y * ay for x, y in A]
            pb = [x * ax + y * ay for x, y in B]
            if max(pa) <= min(pb) + 0.01 or max(pb) <= min(pa) + 0.01:
                return False
    return True


def buried(f):
    """면이 다른 닫힌 물체 속에 파묻혀 있거나(화면에 안 보임) 바닥 밑이면 True."""
    n = f[2]
    c = sum(f[3], Vector()) / len(f[3])
    if c.z < 0.005:
        return True
    pts = [c] + ([c.lerp(v, 0.9) for v in f[3]] if max((v - c).length for v in f[3]) > 0.3 else [])
    dg = bpy.context.evaluated_depsgraph_get()
    for p in pts:                                             # 큰 면은 모서리까지 모두 파묻혀야 함
        hit, loc, hn, _, ob, _ = bpy.context.scene.ray_cast(dg, p + n * 0.002, n)
        if not (hit and hn.dot(n) > 0):
            return False
    return True


bad_total = 0
for name in NAMES:
    name, _, fr = name.partition("@")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    proplib._MATS.clear()
    root = proplib.build(name)
    bpy.context.scene.frame_set(int(fr or 1))
    F = faces_of(root)
    buckets = defaultdict(list)
    for f in F:
        n = f[2]
        sg = 1
        if n.z < -1e-6 or (abs(n.z) < 1e-6 and (n.y < -1e-6 or (abs(n.y) < 1e-6 and n.x < 0))):
            n = -n
            sg = -1
        key = (round(n.x, 2), round(n.y, 2), round(n.z, 2))
        d = n.dot(f[3][0])
        buckets[key].append((d, f, sg))
    hits = []
    for key, lst in buckets.items():
        lst.sort(key=lambda e: e[0])
        for i in range(len(lst)):
            j = i + 1
            while j < len(lst) and lst[j][0] - lst[i][0] < TOL:
                fa, fb = lst[i][1], lst[j][1]
                # 같은 방향을 보는 면끼리만 (서로 맞댄 반대 방향 면은 닫힌 물체 안쪽이라 안 보임)
                if fa[0] != fb[0] and lst[i][2] == lst[j][2] and poly_overlap(fa[3], fb[3], Vector(key).normalized()) and not (buried(fa) or buried(fb)):
                    hits.append((fa[1], fb[1], tuple(round(c, 2) for c in sum(fa[3], Vector()) / len(fa[3])), tuple(round(c, 2) for c in sum(fb[3], Vector()) / len(fb[3])), key))
                j += 1
    pairs = sorted({(h[0], h[1]) for h in hits})
    bad_total += len(pairs)
    print("CHECK %-18s faces %6d  coplanar-overlap pairs: %d" % (name, len(F), len(pairs)), flush=True)
    seen = set()
    for h in hits:
        if (h[0], h[1]) in seen:
            continue
        seen.add((h[0], h[1]))
        print("    ", h, flush=True)
print("TOTAL", bad_total)
