# -*- coding: utf-8 -*-
"""26편 "졸업 사진 속 모르는 아이" 세트B 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 게임·애니·영화의 장소를 따르지 않음. 글씨 없음.
render/ 에 복사해서 setlib/gp_corr.py, gp_stair.py, gp_belfry.py 가 import 한다. import 되면 LOOKS 에 아래 룩을 등록한다.

룩 (밤이지만 인물은 또렷하게, 두근두근한 푸른빛)
- gp_corr_night / gp_stair_night / gp_belfry_night

반짝임 방지: 붙는 부품은 0.04 이상 띄우거나 파묻음, 벽돌·널 줄눈은 재질 안에서만 굵게, 반투명 재질 없음.
"""
import math

import cl_kit as C
import mu_kitc as K
import sets as S

M, glow, ball, cyl, light, area, loft, oval, rbox = K.M, K.glow, K.ball, K.cyl, K.light, K.area, K.loft, K.oval, K.rbox
Batch, SB, Nodes, cut, wall_open, window_frame = K.Batch, K.SB, K.Nodes, K.cut, K.wall_open, K.window_frame
planks, brick_mat, tile_mat, front_fill, smooth, bev, cached, drive = K.planks, K.brick_mat, K.tile_mat, K.front_fill, K.smooth, K.bev, K.cached, K.drive

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_SKY = [(-0.2, "#3c5fa4"), (0.0, "#38599e"), (0.12, "#294684"), (0.4, "#182c62"), (1.0, "#0d1a46")]
_CL = [(0.5, "#22397a"), (0.75, "#34509a")]

S.LOOKS["gp_corr_night"] = dict(
    exposure=0.34, sat=1.08, contrast=0.06, lift=(0.0, 0.003, 0.014),
    bloom=0.42, bloom_threshold=0.86, bloom_size=0.6,
    haze=dict(color="#2c4688", start=26.0, scale=90.0, max=0.6), dof=_DOF,
    sun=dict(energy=3.4, elev=37.0, az=76.0, color="#bcd4ff", angle=1.6),
    ambient=dict(color="#5a74b4", strength=0.66), night=True, no_stars=True, sky=_SKY, clouds=_CL)
S.LOOKS["gp_stair_night"] = dict(
    exposure=0.34, sat=1.08, contrast=0.06, lift=(0.004, 0.002, 0.012),
    bloom=0.42, bloom_threshold=0.86, bloom_size=0.6, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False),
    ambient=dict(color="#5c70ac", strength=0.62), night=True, no_stars=True, sky=_SKY, clouds=_CL)
S.LOOKS["gp_belfry_night"] = dict(
    exposure=0.32, sat=1.08, contrast=0.06, lift=(0.0, 0.003, 0.014),
    bloom=0.44, bloom_threshold=0.86, bloom_size=0.6,
    haze=dict(color="#34549a", start=60.0, scale=190.0, max=0.66), dof=_DOF,
    sun=dict(energy=3.0, elev=33.0, az=158.0, color="#bcd4ff", angle=1.8),
    ambient=dict(color="#5c76b8", strength=0.66), night=True, no_stars=True, sky=_SKY, clouds=_CL)


def beam(B, p0, p1, w, h, m):
    """두 점을 잇는 네모 들보. w: 가로 폭 (수평), h: 두께."""
    from mathutils import Vector
    a, b = Vector(p0), Vector(p1)
    d = (b - a).normalized()
    s = d.cross(Vector((0, 0, 1)))
    s = Vector((1, 0, 0)) if s.length < 1e-3 else s.normalized()
    u = s.cross(d).normalized()
    vs, fs = B.parts.setdefault(m, ([], []))
    o = len(vs)
    for p in (a, b):
        for (i, j) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            vs.append(tuple(p + s * (i * w / 2) + u * (j * h / 2)))
    fs += [tuple(o + i for i in f) for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]


def arch_wall(B, axis, face, n, a0, a1, z1, holes, m, thick=1.0, z0=-0.2, trim=None, seg=18):
    """아치 창이 뚫린 벽 한 장. axis 'x': 안쪽 면 y=face / 'y': 안쪽 면 x=face, n 안쪽 방향.
    holes [(가운데, 폭, 창턱 z, 아치 시작 z)]. trim: 안쪽 면에 둘러 붙는 두꺼운 테 재질."""
    P = lambda u, d, z: (u, face - n * d, z) if axis == "x" else (face - n * d, u, z)                       # noqa: E731
    vs, fs = B.parts.setdefault(m, ([], []))

    def quad(a, b, c, d, L=(vs, fs)):
        o = len(L[0])
        L[0].extend((a, b, c, d))
        L[1].append((o, o + 1, o + 2, o + 3))

    def slab(u0, u1, lo0, lo1, hi0, hi1):                                  # 앞뒤 면만
        for d in (0.0, thick):
            quad(P(u0, d, lo0), P(u1, d, lo1), P(u1, d, hi1), P(u0, d, hi0))
    u = a0
    for (c, w, s0, s1) in sorted(holes):
        r = w / 2
        slab(u, c - r, z0, z0, z1, z1)
        slab(c - r, c + r, z0, z0, s0, s0)
        A = [(c - r * math.cos(math.pi * k / seg), s1 + r * math.sin(math.pi * k / seg)) for k in range(seg + 1)]
        for (ua, za), (ub, zb) in zip(A, A[1:]):
            slab(ua, ub, za, zb, z1, z1)
        ring = [(c - r, s0)] + A + [(c + r, s0)]
        for (ua, za), (ub, zb) in zip(ring, ring[1:] + ring[:1]):          # 구멍 안쪽 면
            quad(P(ua, 0, za), P(ub, 0, zb), P(ub, thick, zb), P(ua, thick, za))
        if trim:
            T = B.parts.setdefault(trim, ([], []))
            t, d0, d1 = 0.42, -0.16, 0.2
            out = [(c - r - t, s0)] + [(c - (r + t) * math.cos(math.pi * k / seg), s1 + (r + t) * math.sin(math.pi * k / seg)) for k in range(seg + 1)] + [(c + r + t, s0)]
            inn = [(c + (q[0] - c) * (r - 0.06) / r, s1 + (q[1] - s1) * (r - 0.06) / r if q[1] > s1 else q[1]) for q in ring]
            for i in range(len(out) - 1):
                (oa, oza), (ob, ozb), (ia, iza), (ib, izb) = out[i], out[i + 1], inn[i], inn[i + 1]
                quad(P(oa, d0, oza), P(ob, d0, ozb), P(ib, d0, izb), P(ia, d0, iza), T)
                quad(P(oa, d0, oza), P(ob, d0, ozb), P(ob, d1, ozb), P(oa, d1, oza), T)
                quad(P(ia, d0, iza), P(ib, d0, izb), P(ib, d1, izb), P(ia, d1, iza), T)
            ctr = P(c, 0.18, s0 - 0.14)
            B.box(ctr, (w + 1.3, 1.1, 0.36) if axis == "x" else (1.1, w + 1.3, 0.36), trim)                  # 창턱
        u = c + r
    slab(u, a1, z0, z0, z1, z1)
    for uu in (a0, a1):
        quad(P(uu, 0, z0), P(uu, thick, z0), P(uu, thick, z1), P(uu, 0, z1))


def moon(x, y, z, r):
    G = SB("gp_moon")
    ball(G, (x, y, z), r, r * 0.15, r, glow("#fff4cf", 1.7), 64, 32)
    G.build(shadows=False)


def lantern(x, y, z, wall_dir, power=420.0):
    """벽에 건 작은 등 (굵은 테, 따뜻한 빛). wall_dir: 벽에서 방 쪽 방향."""
    m = M("gp_lamp_iron", "#3a3f52", 0.45, spec=0.5)
    dx, dy = wall_dir
    B = Batch("gp_lantern")
    cyl(B, (x - dx * 0.2, y - dy * 0.2, z + 1.3), (dx, dy, 0.0), 0.13, 1.5, m, sides=12)
    lx, ly = x + dx * 1.15, y + dy * 1.15
    B.cone((lx, ly, z + 0.72), 0.62, 0.14, 0.5, m, sides=20)
    B.cone((lx, ly, z - 0.62), 0.5, 0.5, 0.2, m, sides=20)
    ball(B, (lx, ly, z + 0.12), 0.42, 0.42, 0.62, glow("#ffd078", 3.2), 20, 12)
    smooth(B.build(shadows=False))
    light((lx, ly, z + 0.1), "#ffc46e", power, 0.5)


def bell(cx, cy, z0, h=5.0, clapper=True):
    """낡은 청동 종 (글씨 없음). z0 아래 끝, 높이 h. 소품 gp_bell_ring 도 이 함수를 쓰면 같은 모양."""
    k = h / 5.0

    def mk(nm):
        n = Nodes(nm, 0.42, 0.5)
        n.b.inputs["Metallic"].default_value = 0.35
        return n.done(n.blotch("#bf8a48", "#96895a", 0.42))                 # 청동 + 넓은 푸른 녹 얼룩
    br = cached("gp_bell_bronze", mk)
    dk, band = M("gp_bell_in", "#5a4a34", 0.7), M("gp_bell_band", "#d6a256", 0.38, spec=0.5)
    B = Batch("gp_bell")
    ring = lambda r, z: oval(cx, cy, z0 + z * k, r * k, r * k, 64)                                        # noqa: E731
    prof = ((2.62, 0.0), (2.66, 0.16), (2.56, 0.4), (2.26, 0.85), (2.0, 1.4), (1.84, 2.1), (1.74, 2.9), (1.64, 3.5), (1.42, 4.0), (1.05, 4.32), (0.5, 4.5), (0.1, 4.54))
    loft(B, [ring(r, z) for r, z in prof], br, False, True)
    loft(B, [ring(r, z) for r, z in ((2.62, 0.0), (2.34, 0.06), (2.0, 0.85), (1.6, 2.1), (1.4, 3.4), (0.7, 4.1), (0.1, 4.2))], dk, False, True)
    for r, z in ((2.36, 0.78), (1.76, 3.02)):                              # 도톰한 띠 (글씨 없음)
        loft(B, [ring(r - 0.12, z - 0.14), ring(r + 0.06, z - 0.1), ring(r + 0.06, z + 0.1), ring(r - 0.18, z + 0.16)], band, False, False)
    cyl(B, (cx, cy, z0 + 4.4 * k), (0, 0, 1), 0.42 * k, 0.75 * k, dk, sides=24)
    if clapper:
        cyl(B, (cx, cy, z0 + 0.2 * k), (0, 0, 1), 0.13 * k, 4.0 * k, dk, sides=12)
        ball(B, (cx, cy, z0 + 0.1 * k), 0.46 * k, 0.46 * k, 0.5 * k, M("gp_bell_clap", "#6b5a44", 0.5), 24, 14)
    return smooth(B.build(), 50)


def town(rng, gz, r0, r1, n, name="gp_town", gap=0.0):
    """멀리 내려다보이는 밤 마을: 단순한 박공집 + 크고 따뜻한 창 불빛."""
    B = Batch(name)
    wl = [M("gp_tn_w%d" % i, c, 0.9) for i, c in enumerate(("#6f82b8", "#7c8cc0", "#6476ac"))]
    rf = [M("gp_tn_r%d" % i, c, 0.9) for i, c in enumerate(("#3c4a86", "#4a4c8a", "#35527e"))]
    win = glow("#ffd27a", 2.4)
    done, tries = [], 0
    while len(done) < n and tries < n * 60:
        tries += 1
        a, r = rng.uniform(0, 2 * math.pi), math.sqrt(rng.uniform(r0 * r0, r1 * r1))
        x, y = r * math.cos(a), r * math.sin(a)
        if any(math.hypot(x - p, y - q) < 13.5 for p, q in done):
            continue
        done.append((x, y))
        w, h = rng.uniform(7, 9.5), rng.uniform(5, 9)
        yaw = math.degrees(a) + 90 + rng.uniform(-14, 14)                    # 창이 가운데(종탑)를 봄
        i = len(done) % 3
        B.box((x, y, gz + h / 2 - 1), (w, w * 0.85, h + 2), wl[i], yaw)
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        L = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, gz + z)                                # noqa: E731
        vs, fs = B.parts.setdefault(rf[i], ([], []))
        o, hw, hd = len(vs), w / 2 + 0.7, w * 0.425 + 0.7
        vs += [L(-hw, -hd, h - 0.3), L(hw, -hd, h - 0.3), L(hw, hd, h - 0.3), L(-hw, hd, h - 0.3), L(-hw, 0, h + 3.2), L(hw, 0, h + 3.2)]
        fs += [(o, o + 1, o + 5, o + 4), (o + 2, o + 3, o + 4, o + 5), (o, o + 4, o + 3), (o + 1, o + 2, o + 5), (o + 3, o + 2, o + 1, o)]
        for side in (1, -1):
            for u in ((-w * 0.24, w * 0.24) if len(done) % 4 else (w * 0.2,)):
                B.box(L(u, side * (w * 0.425 + 0.06), h * 0.52), (1.7, 0.4, 2.0), win, yaw)
    B.build(shadows=False)


def stars(rng, n, el=(12, 50)):
    """굵은 별 몇 개 (사방)."""
    B = Batch("gp_stars")
    m = glow("#fff2c4", 1.8)
    for i in range(n):
        a, e = 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / n, math.radians(rng.uniform(*el))
        R = 700.0
        C.star(B, (R * math.cos(a) * math.cos(e), R * math.sin(a) * math.cos(e), R * math.sin(e)), rng.uniform(6.0, 9.5), m, rot=rng.uniform(0, 1))
    B.build(shadows=False)
