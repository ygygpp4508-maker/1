"""세트 면 겹침(같은 평면 겹침) 점검: 서로 다른 덩어리(메시 섬)의 면이 같은 방향·평면 거리 0.03 미만·2D 로 겹치면 보고."""
import sys, os, math
from collections import defaultdict
argv = sys.argv[sys.argv.index("--") + 1:]
eng, names = argv[0], argv[1].split(",")
R = os.path.join(eng, "bounce", "render"); sys.path.insert(0, R); sys.path.insert(0, os.path.join(eng, "blender"))
import bpy, bmesh
import sets as S
TOL = 0.03
for nm in names:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lk = S.look_for(nm)
    S.build(nm, bpy.context.scene, lk)
    polys = []   # (part_id, normal, d, verts2d bbox, centroid)
    pid = 0
    for ob in bpy.context.scene.objects:
        if ob.type not in ("MESH",):
            continue
        me = ob.data
        if len(me.polygons) > 200000:
            continue
        bm = bmesh.new(); bm.from_mesh(me); bm.transform(ob.matrix_world)
        bm.faces.ensure_lookup_table()
        # 섬 나누기
        seen = {}
        for f in bm.faces:
            if f.index in seen: continue
            stack = [f]; seen[f.index] = pid
            while stack:
                g = stack.pop()
                for e in g.edges:
                    for h in e.link_faces:
                        if h.index not in seen:
                            seen[h.index] = pid; stack.append(h)
            pid += 1
        for f in bm.faces:
            n = f.normal
            if n.length < 0.5 or f.calc_area() < 1e-3: continue
            if n.z < -0.5 and max(v.co.z for v in f.verts) < 0.05: continue   # 땅속 아랫면 (안 보임)
            if max(v.co.z for v in f.verts) < -0.3: continue                  # 바닥·물 아래
            d = n.dot(f.verts[0].co)
            polys.append((seen[f.index], tuple(n), d, [v.co.copy() for v in f.verts], ob.name))
        bm.free()
    buckets = defaultdict(list)
    for p in polys:
        n = p[1]
        key = (round(n[0] * 20), round(n[1] * 20), round(n[2] * 20), round(p[2] / 0.06))
        buckets[key].append(p)
    hits = 0
    rep = []
    for key, L in buckets.items():
        if len(L) < 2 or len(L) > 4000: continue
        if abs(key[0]) not in (0, 20) or abs(key[1]) not in (0, 20) or abs(key[2]) not in (0, 20): continue   # 평평한 축 방향 면만 (둥근 덩어리 교차는 움직임 점검으로)
        for i in range(len(L)):
            a = L[i]
            for j in range(i + 1, len(L)):
                b = L[j]
                if a[0] == b[0]: continue
                na, nb = a[1], b[1]
                if na[0]*nb[0]+na[1]*nb[1]+na[2]*nb[2] < 0.999: continue
                if abs(a[2] - b[2]) > TOL: continue
                # 3D bbox 겹침 (평면 위)
                lo = [max(min(v[k] for v in a[3]), min(v[k] for v in b[3])) for k in range(3)]
                hi = [min(max(v[k] for v in a[3]), max(v[k] for v in b[3])) for k in range(3)]
                ext = sorted(hi[k] - lo[k] for k in range(3))
                if ext[0] > -TOL and ext[1] > 0.02 and ext[2] > 0.02:
                    hits += 1
                    if len(rep) < 12:
                        c = [round(sum(v[k] for v in a[3]) / len(a[3]), 2) for k in range(3)]
                        rep.append((a[4], b[4], c, [round(x, 2) for x in na]))
    print("COPLANAR", nm, "faces", len(polys), "hits", hits)
    for r in rep: print("   ", r)
