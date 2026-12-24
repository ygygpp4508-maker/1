# -*- coding: utf-8 -*-
"""32편 "1분 뒤가 보이는 안경" 교실 책상·의자의 기준 모양 (2026-12, 직접 모델링, 상업용 OK, 글씨 없음).
세트A(mg_class)와 소품(mg_desk)이 함께 써서 크기와 색이 똑같게 한다.

    import mg_desk_part as MD
    MD.pair(x, y, yaw=0, parent=None)       # 책상 + 의자 한 벌. (x, y) = 의자 자리 바닥 가운데, 앞 = +y
    MD.desk(x, y, yaw) / MD.chair(x, y, yaw)  # 하나씩. desk 의 (x, y) 도 의자 자리 기준

한 벌의 크기 (의자 자리 기준): 앉는 면 z 1.0, 의자 x ±0.80, y -0.90..0.68, 등받이 윗면 2.45
책상 폭 2.7 (x ±1.35), y 0.75..2.65, 윗면 z 2.6. 무릎 자리는 비어 있음. 메시는 한 번만 만들어 나눠 씀(여러 벌 놓아도 가벼움).
"""
import math

SEAT_H, DESK_TOP, DESK_Y, DESK_W, DESK_D = 1.0, 2.6, 1.70, 2.7, 1.9
WOOD, WOOD2, MOSS, MOSS_DK, CREAM, FOOT = "#dba765", "#c98f4e", "#4e7a5a", "#3c6248", "#f3e9d6", "#5a4a40"
_MESH = {}


def _slab(bm, cx, cy, cz, w, d, h, r, b, mi, plane="xy", rot=0.0):
    """모서리가 둥근 판. plane xy: 누운 판(두께 z), xz: 선 판(두께 y). r 모퉁이 반지름, b 가장자리 깎기."""
    import bmesh
    from mathutils import Matrix
    u, v, t = (w, d, h) if plane == "xy" else (w, h, d)
    r = min(r, u / 2 - 1e-3, v / 2 - 1e-3)
    n = 5
    P = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90.0 * i / n)
            P.append((sx * (u / 2 - r) + r * math.cos(a), sy * (v / 2 - r) + r * math.sin(a)))
    m = len(P)
    rings = [(b, -t / 2), (0.3 * b, -t / 2 + 0.3 * b), (0.0, -t / 2 + b), (0.0, t / 2 - b), (0.3 * b, t / 2 - 0.3 * b), (b, t / 2)]
    V = []
    for s, z in rings:
        ku, kv = (u - 2 * s) / u, (v - 2 * s) / v
        V.append([bm.verts.new((p * ku, q * kv, z)) for p, q in P])
    F = [bm.faces.new(V[0][::-1]), bm.faces.new(V[-1])]
    for A, B in zip(V, V[1:]):
        F += [bm.faces.new((A[i], A[(i + 1) % m], B[(i + 1) % m], B[i])) for i in range(m)]
    for f in F:
        f.material_index, f.smooth = mi, len(f.verts) == 4
    M = Matrix.Translation((cx, cy, cz))
    if plane == "xz":
        M = M @ Matrix.Rotation(math.radians(90 + rot), 4, "X")
    elif rot:
        M = M @ Matrix.Rotation(math.radians(rot), 4, "X")
    bmesh.ops.transform(bm, matrix=M, verts=[q for ring in V for q in ring])


def _desk_bm(bm):
    y, lx, ly = DESK_Y, DESK_W / 2 - 0.25, DESK_D / 2 - 0.27
    _slab(bm, 0, y, DESK_TOP - 0.12, DESK_W, DESK_D, 0.24, 0.20, 0.06, 0)                          # 상판
    _slab(bm, 0, y + 0.06, DESK_TOP - 0.33, DESK_W - 0.62, DESK_D - 0.50, 0.26, 0.10, 0.04, 2)      # 서랍 칸
    for s in (-1, 1):
        _slab(bm, s * lx, y + ly, 1.24, 0.24, 0.24, 2.36, 0.08, 0.04, 2)                            # 앞 기둥
        _slab(bm, s * lx, y - 0.05, 0.11, 0.30, DESK_D - 0.12, 0.22, 0.10, 0.05, 2)                  # 썰매 모양 발
    _slab(bm, 0, y + ly + 0.02, 1.20, 2 * lx - 0.10, 0.12, 1.62, 0.14, 0.035, 1, "xz")             # 크림색 앞판


def _chair_bm(bm):
    for sx in (-1, 1):
        _slab(bm, sx * 0.56, 0.44, 0.46, 0.18, 0.18, 0.92, 0.07, 0.03, 0)                            # 앞다리
        _slab(bm, sx * 0.56, -0.62, 1.10, 0.18, 0.18, 2.20, 0.07, 0.03, 0)                           # 뒷다리 겸 등받이 기둥
        _slab(bm, sx * 0.56, -0.09, 0.80, 0.12, 1.00, 0.14, 0.05, 0.03, 0)                           # 옆 가로대
    _slab(bm, 0, 0.0, SEAT_H - 0.09, 1.60, 1.36, 0.18, 0.22, 0.06, 1)                               # 앉는 판
    _slab(bm, 0, -0.75, 2.02, 1.56, 0.26, 0.82, 0.24, 0.06, 1, "xz")                               # 등받이


def _mesh(kind):
    import bmesh
    import bpy
    import proplib
    me = _MESH.get(kind)
    try:
        if me is not None and me.name:                                                                 # 장면을 새로 열면 지워짐
            return me
    except ReferenceError:
        pass
    bm = bmesh.new()
    {"desk": _desk_bm, "chair": _chair_bm}[kind](bm)
    me = bpy.data.meshes.new("mg_%s_mesh" % kind)
    bm.to_mesh(me)
    bm.free()
    for c, r in {"desk": ((WOOD, 0.5), (CREAM, 0.7), (MOSS, 0.5)), "chair": ((MOSS, 0.5), (WOOD, 0.5))}[kind]:
        me.materials.append(proplib._m(c, r))
    _MESH[kind] = me
    return me


def _put(kind, x, y, yaw, parent):
    import bpy
    ob = bpy.data.objects.new("mg_" + kind, _mesh(kind))
    bpy.context.scene.collection.objects.link(ob)
    ob.location, ob.rotation_euler = (x, y, 0), (0, 0, math.radians(yaw))
    md = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    md.keep_sharp = True
    if parent is not None:
        ob.parent = parent
    return ob


def desk(x=0.0, y=0.0, yaw=0.0, parent=None):
    return _put("desk", x, y, yaw, parent)


def chair(x=0.0, y=0.0, yaw=0.0, parent=None):
    return _put("chair", x, y, yaw, parent)


def pair(x=0.0, y=0.0, yaw=0.0, parent=None):
    return [desk(x, y, yaw, parent), chair(x, y, yaw, parent)]
