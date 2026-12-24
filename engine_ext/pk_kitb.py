# -*- coding: utf-8 -*-
"""28편 "해적왕의 보물 상자" 세트B(동굴) 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 게임·애니·영화의 장소나 석상을 따르지 않음. 글씨 없음. 무늬는 직접 만든 파도와 별.
render/ 에 복사해서 setlib/pk_bridge.py, pk_vaultf.py, pk_vaultg.py 와 소품 pk_bridge_prop.py 가 import 한다.

룩: pk_bridge_blue(푸른 바다 동굴) pk_vault_front(달빛, 돌 앞면) pk_vault_gold(횃불빛, 황금 등) pk_vault_dark(횃불을 들기 전, 황금이 어둠 속)
룩 키: pk_bridge_blue+broken 이면 y -5 보다 뒤의 널빤지가 없음 (소품 pk_bridge_fall 과 함께, 또는 다 무너진 뒤).
반짝임 방지: 붙는 부품은 0.06 이상 띄우거나 파묻음, 줄눈은 재질 안에서만 굵게, 반투명 재질 없음.
"""
import math
import random

from mathutils import Vector, noise

import dr_kitb as D
import gp_kitb as G
import mu_kitb as U
import mu_kitc as K
import sets as S

M, glow, ball, cyl, light, area, rbox = K.M, K.glow, K.ball, K.cyl, K.light, K.area, K.rbox
Batch, SB, Nodes, cut, cached, drive, front_fill = K.Batch, K.SB, K.Nodes, K.cut, K.cached, K.drive, K.front_fill
Shape, Geo, put, tube, orb, steps, ss = D._Door, U.Geo, U.put, U.tube, U.orb, U.steps, U.smooth01

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_SKY = [(-0.2, "#2c5a94"), (0.0, "#2a5490"), (0.12, "#1f4078"), (0.4, "#142a5a"), (1.0, "#0c1940")]
_CL = [(0.5, "#1c356e"), (0.75, "#28488a")]

S.LOOKS["pk_bridge_blue"] = dict(
    exposure=0.3, sat=1.1, contrast=0.06, lift=(0.0, 0.004, 0.014),
    bloom=0.4, bloom_threshold=0.88, bloom_size=0.6,
    haze=dict(color="#3f86b8", start=34.0, scale=110.0, max=0.6), dof=_DOF,
    sun=dict(energy=1.5, elev=52.0, az=28.0, color="#d8f0ff", angle=3.0),
    ambient=dict(color="#5f92c4", strength=0.7), night=True, no_stars=True, sky=_SKY, clouds=_CL)
S.LOOKS["pk_vault_front"] = dict(
    exposure=0.42, sat=1.0, contrast=0.07, lift=(0.0, 0.003, 0.012),
    bloom=0.42, bloom_threshold=0.88, bloom_size=0.6,
    haze=dict(color="#3a5a9a", start=36.0, scale=130.0, max=0.5), dof=_DOF,
    sun=dict(energy=1.7, elev=46.0, az=30.0, color="#eef2ff", angle=3.0),
    ambient=dict(color="#8494bc", strength=0.62), night=True, no_stars=True, sky=_SKY, clouds=_CL)
S.LOOKS["pk_vault_gold"] = dict(
    exposure=0.12, sat=1.04, contrast=0.06, lift=(0.01, 0.005, 0.0),
    bloom=0.46, bloom_threshold=0.86, bloom_size=0.62,
    haze=None, dof=_DOF, gold=1.0,
    sun=dict(energy=1.5, elev=40.0, az=26.0, color="#fff0d8", angle=3.0),
    ambient=dict(color="#dcb48c", strength=0.66), night=True, no_stars=True, sky=_SKY, clouds=_CL)
S.LOOKS["pk_vault_dark"] = dict(
    exposure=0.26, sat=1.04, contrast=0.07, lift=(0.0, 0.003, 0.014),
    bloom=0.36, bloom_threshold=0.9, bloom_size=0.6,
    haze=dict(color="#34528e", start=36.0, scale=130.0, max=0.5), dof=_DOF, gold=0.0,
    sun=dict(energy=0.35, elev=50.0, az=28.0, color="#c4d8ff", angle=3.0),
    ambient=dict(color="#5a72ac", strength=0.42), night=True, no_stars=True, sky=_SKY, clouds=_CL)


# ------------------------------------------------------------------ 출렁다리 널빤지 (세트와 소품이 같은 것을 씀)
Y0, Y1, PITCH, CUT = -34.0, 14.0, 2.0, -5.0
PLANK_COLS = ("#a87648", "#986840", "#b48354")


def plank_list():
    """[(번호, y 가운데, 기울기 도, 색 번호, 길이)] 뒤(-y)에서 앞으로 24장."""
    r = random.Random(2801)
    return [(i, Y0 + PITCH * (i + 0.5), r.uniform(-1.1, 1.1), r.randrange(3), 7.5 + r.uniform(-0.25, 0.25)) for i in range(int((Y1 - Y0) / PITCH))]


def plank_mesh(name, col, L):
    """윗면 z 0, 두께 0.36, 폭(y) 1.78. 두 줄의 굵은 못머리."""
    d = Shape()
    d.prism([(-L / 2, -0.36), (L / 2, -0.36), (L / 2, 0.0), (-L / 2, 0.0)], -0.89, 0.89, M("pk_plank%d" % col, PLANK_COLS[col], 0.72, spec=0.2), bevel=0.07)
    return d.done(name)


# ------------------------------------------------------------------ 돌 병사
STONE = ("#9a9da4", "#7f838c")


def gold_mat(lk, name="pk_gold", col="#ffc02e", dark="#c98a1c", e=0.43):
    """황금. 횃불 룩에서만 스스로 조금 빛남 (어느 각도에서도 금빛)."""
    on = lk.get("gold")
    if not on:                                                                                         # 달빛 룩에서는 그냥 어두운 돌 (금인 줄 알 수 없게)
        return M(name + "_off", "#5d626e" if name == "pk_gold" else "#686d79", 0.92, spec=0.1)

    def mk(nm):
        n = Nodes(nm, 0.3, 0.6)
        n.b.inputs["Metallic"].default_value = 0.35
        m = n.done(n.blotch(col, dark, 0.55))
        if on:
            n.b.inputs["Emission Color"].default_value = S.hexcol(col)
            n.b.inputs["Emission Strength"].default_value = e * on
        return m
    return cached(name, mk)


def gem_mat(lk, i):
    c = ("#ff3b5c", "#2fa8ff", "#36d98a", "#b566ff")[i % 4]
    if not lk.get("gold"):
        return M("pk_gem_off", "#565b67", 0.9, spec=0.1)
    return cached("pk_gem%d" % (i % 4), lambda nm: S.mat(nm, c, 0.14, emit=0.5, spec=0.8))


def _rr(w, z0, z1, r, n=5):
    """둥근 네모 테두리 (x, z)."""
    out = []
    for cx, cz, a0 in ((w / 2 - r, z1 - r, 0), (-w / 2 + r, z1 - r, 90), (-w / 2 + r, z0 + r, 180), (w / 2 - r, z0 + r, 270)):
        out += [(cx + r * math.cos(math.radians(a0 + 90 * k / n)), cz + r * math.sin(math.radians(a0 + 90 * k / n))) for k in range(n + 1)]
    return out[::-1]


def _star(cx, cz, R, q=0.5):
    return [(cx + (R if k % 2 == 0 else R * q) * math.sin(math.pi * k / 5), cz + (R if k % 2 == 0 else R * q) * math.cos(math.pi * k / 5)) for k in range(10)]


def _gem(d, x, z, r, y, m, sides=8):
    """등(-y)으로 볼록한 각진 보석."""
    import bmesh
    bm = bmesh.new()
    rows = []
    for rr, yy in ((r, y + 0.1), (r, y), (r * 0.62, y - r * 0.42)):
        rows.append([bm.verts.new((x + rr * math.cos(2 * math.pi * (k + 0.5) / sides), yy, z + rr * math.sin(2 * math.pi * (k + 0.5) / sides))) for k in range(sides)])
    for a, b in zip(rows, rows[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(rows[-1])
    bm.faces.new(rows[0][::-1])
    d._add(bm, m)


def soldier_mesh(name, lk, v):
    """돌 병사 (높이 약 7.4, 앞 +y). 앞과 옆은 못생긴 회색 돌, 등에는 몸보다 좁은 두꺼운 황금 판과 보석 (앞에서는 안 보임).
    v 0..2: 못생긴 얼굴 세 가지."""
    st = cached("pk_stone", lambda nm: (lambda n: n.done(n.blotch(STONE[0], STONE[1], 0.5)))(Nodes(nm, 0.93, 0.12)))
    dk = M("pk_stone_dk", "#666a74", 0.95, spec=0.1)
    lt = M("pk_stone_lt", "#b2b5ba", 0.9, spec=0.12)
    au, au2 = gold_mat(lk), gold_mat(lk, "pk_gold2", "#ffd968", "#eaa92c", 0.43)
    d = Shape()
    # ---- 돌 몸 (앞, 옆, 뒤 테)
    d.prism(_rr(3.0, -0.2, 0.62, 0.1), -1.3, 1.3, dk, bevel=0.1)                                     # 받침
    d.prism([(-1.2, 0.5), (1.2, 0.5), (1.02, 2.9), (-1.02, 2.9)], -0.82, 0.8, st, bevel=0.16)          # 치마 같은 갑옷 아래
    d.prism([(-1.02, 2.6), (1.02, 2.6), (1.42, 4.3), (1.3, 5.0), (-1.3, 5.0), (-1.42, 4.3)], -0.92, 0.95, st, bevel=0.22)   # 몸통
    d.prism(_rr(2.36, 2.52, 3.0, 0.12), -1.0, 1.04, dk, bevel=0.08)                                   # 허리띠
    for s in (-1, 1):
        d.sphere((s * 1.42, 0.0, 4.62), 0.66, st)                                                      # 어깨
        d.prism([(s * 1.5 - 0.36, 2.9), (s * 1.5 + 0.36, 2.9), (s * 1.5 + 0.4, 4.6), (s * 1.5 - 0.4, 4.6)], -0.4, 0.5, st, bevel=0.14)
        d.prism(_rr(0.84, 2.74, 3.5, 0.2), 0.2, 1.5, st, bevel=0.14, xf=lambda c, s=s: (c.x + s * 1.02 - s * 0.35 * max(0.0, c.y - 0.2), c.y, c.z))    # 앞으로 모은 주먹
    d.prism(_rr(0.5, 0.75, 4.3, 0.12), 1.32, 1.72, dk, bevel=0.1)                                      # 앞에 짚은 뭉툭한 돌칼
    d.prism(_rr(1.7, 3.75, 4.12, 0.12), 1.26, 1.78, lt, bevel=0.1)
    # ---- 못생긴 머리
    d.prism(_rr(2.3, 4.85, 6.9, 0.55), -0.95, 0.9, st, bevel=0.28)
    d.prism(_rr(2.62, 6.35, 7.0, 0.28), -1.02, 1.12, dk, bevel=0.16)                                   # 납작한 투구 챙
    d.prism(_rr(1.7, 6.75, 7.45, 0.34), -0.8, 0.8, dk, bevel=0.2)
    big, small, nx, mz = ((0.42, 0.27, 0.1, 0.0), (0.3, 0.44, -0.12, 0.05), (0.37, 0.36, 0.0, -0.04))[v]
    pup = M("pk_stone_eye", "#3a4050", 0.9, spec=0.1)
    for sx, r in ((-0.52, big), (0.52, small)):
        d.sphere((sx, 0.86, 5.98), r, lt)
        d.sphere((sx * 0.9, 0.86 + r * 0.72, 5.95), r * 0.46, pup)
    d.sphere((nx, 1.02, 5.62), 0.36, st)                                                               # 감자코
    d.sphere((nx + 0.2, 1.1, 5.5), 0.22, st)
    d.sphere((nx - 0.2, 1.1, 5.5), 0.22, st)
    t = (0.12, -0.14, 0.05)[v]
    d.prism([(-0.72, 5.02 - t + mz), (0.72, 5.02 + t + mz), (0.72, 5.3 + t + mz), (-0.72, 5.3 - t + mz)], 0.7, 1.02, pup, bevel=0.06)      # 삐뚤어진 입
    for q in ((-0.3, 0.32), (0.34,), (-0.05,))[v]:
        d.prism([(q - 0.14, 5.1 + mz), (q + 0.14, 5.1 + mz), (q + 0.12, 5.36 + mz), (q - 0.12, 5.36 + mz)], 0.86, 1.12, lt, bevel=0.05)    # 뻐드렁니
    # ---- 황금 등 (몸 뒤로 도톰하게)
    d.prism([(-1.0, 0.72), (1.0, 0.72), (0.86, 2.42), (-0.86, 2.42)], -1.02, -0.7, au, bevel=0.12)
    for x in (-0.58, 0.0, 0.58):                                                                        # 굵은 주름
        d.prism([(x - 0.17, 0.86), (x + 0.17, 0.86), (x + 0.14, 2.3), (x - 0.14, 2.3)], -1.16, -0.9, au2, bevel=0.08)
    d.prism(_rr(2.0, 2.6, 2.94, 0.12), -1.18, -0.85, au2, bevel=0.08)
    d.prism([(-0.94, 3.06), (0.94, 3.06), (1.2, 4.24), (1.08, 4.84), (-1.08, 4.84), (-1.2, 4.24)], -1.14, -0.75, au, bevel=0.14)
    d.prism(_star(0.0, 3.98, 0.78), -1.3, -1.0, au2, bevel=0.05)
    _gem(d, 0.0, 3.98, 0.27, -1.36, gem_mat(lk, v))
    for s in (-1, 1):
        d.sphere((s * 1.42, -0.32, 4.62), 0.43, au2)                                                   # 어깨 뒤와 팔 뒤
        d.prism(_rr(0.5, 3.0, 4.1, 0.1), -0.52, -0.3, au, bevel=0.05, xf=lambda c, s=s: (c.x + s * 1.5, c.y, c.z))
        _gem(d, s * 0.84, 4.34, 0.2, -1.2, gem_mat(lk, v + 1))
        _gem(d, s * 0.7, 2.77, 0.15, -1.26, gem_mat(lk, v + 2))
    _gem(d, 0.0, 2.77, 0.17, -1.26, gem_mat(lk, v + 3))
    d.prism(_rr(1.92, 5.06, 6.22, 0.36), -1.16, -0.8, au, bevel=0.16)                                    # 뒤통수
    d.prism(_rr(2.2, 6.44, 6.88, 0.18), -1.24, -0.9, au2, bevel=0.1)
    _gem(d, 0.0, 5.66, 0.32, -1.22, gem_mat(lk, v + 1))
    d.prism(_rr(1.3, 6.98, 7.32, 0.15), -1.0, -0.7, au, bevel=0.1)
    me = d.done(name)
    for p in me.polygons:                                                                              # 둥근 곳은 매끈하게, 모서리와 보석은 또렷하게
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(28.0))
    return me


def soldiers(lk, face):
    """양옆 두 줄씩, 한 줄 8명. face +1: 앞이 +y (앞면이 보임) / -1: 앞이 -y (황금 등이 보임)."""
    import bpy
    ms = [soldier_mesh("pk_soldier%d" % v, lk, v) for v in range(3)]
    n = 0
    for row, ax in enumerate((7.0, 10.7)):
        for sd in (-1, 1):
            for i in range(8):
                y = -21.0 + i * 4.8 + (2.4 if row else 0.0)
                ob = S._link(bpy.data.objects.new("pk_sold", ms[(i * 2 + row + (sd > 0)) % 3]))
                ob.location = (sd * ax, y * face, 0.0)
                turn = math.radians(20.0) * sd                                                           # 길 쪽으로 살짝 돌려 세워 얼굴(f) / 황금 등(g)이 잘 보이게
                ob.rotation_euler = (0.0, 0.0, turn if face > 0 else math.pi + turn)
                k = 1.12 if row else 1.0                                                                 # 뒷줄은 조금 더 큼
                ob.scale = (k, k, k)
                n += 1
    return n


# ------------------------------------------------------------------ 방 (두 세트가 같은 방을 앞뒤로 돌려 씀)
WX, CEIL = 14.6, 19.0


def stone_wall(name, axis):
    return K.brick_mat(name, ("#8e93a4", "#999eae", "#848999"), "#6a7082", 4.4, 2.5, 0.16, axis)


def path_floor(name="pk_floor"):
    """바닥 한 장: 가운데 길은 밝은 큰 판석, 옆은 어두운 돌 (재질 안에서 섞음)."""
    def mk(nm):
        n = Nodes(nm, 0.8, 0.22)
        t = 5.0
        qx, qy = n.math("DIVIDE", n.math("ADD", n.x, 2.5), t), n.math("DIVIDE", n.y, t)
        a = n.math("ADD", n.math("FLOOR", qx), n.math("FLOOR", qy))
        chk = n.math("GREATER_THAN", n.math("FLOORED_MODULO", a, 2.0), 0.5)
        side = n.mix(chk, "#7c8294", "#717789")
        mid = n.mix(chk, "#b2b5c0", "#a6a9b6")
        ax = n.math("ABSOLUTE", n.x)
        col = n.mix(n.math("LESS_THAN", ax, 4.6), side, mid)
        for q in (qx, qy):
            f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", q, 1.0), 0.5))
            col = n.mix(n.math("GREATER_THAN", f, 0.5 - 0.08 / t), col, "#646a80")
        col = n.mix(n.between(ax, 4.6, 5.1), col, "#c2b48c")                                             # 길 가장자리 띠
        return n.done(col)
    return cached(name, mk)


def ceiling(hy, r, m):
    """달 구멍이 뚫린 천장. (0, hy) 에 울퉁불퉁한 둥근 구멍."""
    N = 48
    rad = [r * (1 + 0.09 * math.sin(3 * a + 1) + 0.06 * math.sin(7 * a)) for a in (2 * math.pi * k / N for k in range(N))]
    inn = [(rad[k] * math.cos(2 * math.pi * k / N), hy + rad[k] * math.sin(2 * math.pi * k / N)) for k in range(N)]
    q = r + 3.0

    def sq(a):
        c, s = math.cos(a), math.sin(a)
        f = q / max(abs(c), abs(s))
        return (c * f, hy + s * f)
    out = [sq(2 * math.pi * k / N) for k in range(N)]
    g = Geo()
    g.add([(x, y, CEIL) for x, y in out] + [(x, y, CEIL) for x, y in inn] + [(x * 1.12, hy + (y - hy) * 1.12, CEIL + 1.2) for x, y in inn],
          [(k, (k + 1) % N, N + (k + 1) % N, N + k) for k in range(N)] + [(N + k, N + (k + 1) % N, 2 * N + (k + 1) % N, 2 * N + k) for k in range(N)], m)
    y0, y1, X = -40.0, 40.0, WX + 1.0
    for x0, xx1, a, b in ((-X, X, y0, hy - q), (-X, X, hy + q, y1), (-X, -q, hy - q, hy + q), (q, X, hy - q, hy + q)):
        if b > a:
            g.add([(x0, a, CEIL), (xx1, a, CEIL), (xx1, b, CEIL), (x0, b, CEIL)], [(3, 2, 1, 0)], m)
    ob = put(g.mesh("pk_ceil"), 0, 0)
    for p in ob.data.polygons:
        p.use_smooth = False
    return ob


def moonbeam(at, to, deg, power, col="#e6eeff"):
    """가운데 길만 비추는 둥근 달빛 (병사 줄에는 닿지 않음)."""
    import bpy
    ld = bpy.data.lights.new("pk_beam", "SPOT")
    ld.energy, ld.color, ld.spot_size, ld.spot_blend, ld.shadow_soft_size = power, S.hexcol(col)[:3], math.radians(deg), 0.6, 0.8
    ob = S._link(bpy.data.objects.new("pk_beam", ld))
    ob.location = at
    ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    return ob


def emblem(y, z, R, m, m2, n=1):
    """벽에 새긴 둥근 돌 무늬: 별 하나와 파도 두 줄 (직접 만든 무늬). n 방 안쪽 방향."""
    import bpy
    d = Shape()
    circ = [(R * math.cos(2 * math.pi * k / 48), R * math.sin(2 * math.pi * k / 48)) for k in range(48)]
    inn = [(x * 0.84, zz * 0.84) for x, zz in circ]
    d.ring(circ, inn, -0.3, 0.5, m, bevel=0.1)
    d.prism([(x * 0.86, zz * 0.86) for x, zz in circ], -0.3, 0.16, m2, bevel=0.0)
    d.prism(_star(0.0, R * 0.28, R * 0.42), 0.0, 0.42, m, bevel=0.07)
    for zc in (-0.3, -0.56):
        w = R * math.sqrt(0.62 - zc * zc)
        up = [(w * (2 * k / 24 - 1), R * (zc + 0.07 * math.sin(k * math.pi / 3)) + R * 0.05) for k in range(25)]
        d.prism(up[::-1] + [(x, zz - R * 0.11) for x, zz in up], 0.0, 0.4, m, bevel=0.05)
    ob = S._link(bpy.data.objects.new("pk_emblem", d.done("pk_emblem")))
    ob.location, ob.rotation_euler = (0.0, y, z), (0.0, 0.0, 0.0 if n > 0 else math.pi)


def vault(lk, face):
    """face +1: 상자 끝이 -y (pk_vaultf) / -1: 입구 끝이 -y (pk_vaultg)."""
    bx, by = stone_wall("pk_wall_x", "x"), stone_wall("pk_wall_y", "y")
    trim, dark = M("pk_trim", "#b4b8c4", 0.85, spec=0.15), M("pk_pillar", "#9a9fae", 0.88, spec=0.12)
    YE, YB = -29.0, 24.0                                                                                # 화면 안쪽 끝 / 카메라 쪽 벽
    S.plane("pk_vfloor", -WX - 1.5, YE - 1.6, WX + 1.5, YB + 26.0, 0.0, path_floor())
    # ---------------- 화면 안쪽 끝 벽
    B = Batch("pk_vend")
    if face > 0:
        B.box((0.0, YE - 0.5, CEIL / 2), (2 * WX + 2.0, 1.0, CEIL + 0.4), bx)
        B.build()
        emblem(YE, 9.4, 4.3, trim, dark)
    else:
        G.arch_wall(B, "x", YE, 1, -WX - 1.0, WX + 1.0, CEIL + 0.1, [(0.0, 8.0, -0.15, 6.4)], bx, thick=2.2, trim=trim, z0=-0.2)
        B.build()
        T = Batch("pk_vtunnel")                                                                         # 입구 굴: 푸른 빛이 새는 어두운 안쪽
        tm = M("pk_tunnel", "#3d5c8c", 0.95, spec=0.08)
        for sx in (-1, 1):
            T.box((sx * 5.2, YE - 8.0, 5.0), (1.6, 12.0, 11.4), tm)
        T.box((0.0, YE - 8.0, 11.5), (12.0, 12.0, 1.2), tm)
        T.box((0.0, YE - 14.4, 5.0), (12.0, 0.8, 11.6), glow("#3a86b8", 0.55))
        T.box((0.0, YE - 8.0, -0.4), (9.4, 13.0, 0.72), M("pk_tunnel_f", "#56709c", 0.9))
        T.build()
        light((0.0, YE - 6.0, 5.0), "#8cd0ff", 260.0, 1.0)
    # ---------------- 옆벽 + 굵은 기둥
    ys = [-26.6, -14.6, -2.6, 9.4, 21.4]
    for sd in (-1, 1):
        with cut((sd * (WX - 0.2), 0.0, 0.0), (-sd, 0.0, 0.0)):
            B = Batch("pk_vside")
            B.box((sd * (WX + 0.5), (YE + YB) / 2, CEIL / 2), (1.0, YB - YE + 2.0, CEIL + 0.4), by)
            B.build()
            for y in ys:
                rbox("pk_vpil", (sd * (WX - 0.35), y, CEIL / 2), (1.5, 2.3, CEIL - 0.2), dark, bevel=0.16)
                rbox("pk_vpilb", (sd * (WX - 0.45), y, 0.7), (2.0, 2.9, 1.5), trim, bevel=0.16)
                rbox("pk_vpilt", (sd * (WX - 0.45), y, CEIL - 1.3), (2.0, 2.9, 1.2), trim, bevel=0.16)
    with cut((0.0, YB - 0.2, 0.0), (0.0, -1.0, 0.0)):
        B = Batch("pk_vfront")
        B.box((0.0, YB + 0.5, CEIL / 2), (2 * WX + 2.0, 1.0, CEIL + 0.4), bx)
        B.build()
    # ---------------- 천장, 들보, 달
    hy = -19.0 * face
    with cut((0.0, 0.0, CEIL - 0.1), (0.0, 0.0, -1.0)):
        ceiling(hy, 4.4, M("pk_ceil", "#66718f", 0.95, spec=0.08))
        for y in ys[1:4] + ([ys[4]] if face > 0 else [ys[0]]):
            if abs(y - hy) > 6.2:
                rbox("pk_vbeam", (0.0, y, CEIL - 0.5), (2 * WX - 0.6, 1.7, 1.3), dark, bevel=0.16)
    if face > 0:
        G.moon(3.0, -400.0, 158.0, 10.0)
    n = soldiers(lk, face)
    return n
