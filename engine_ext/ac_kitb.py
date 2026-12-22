# -*- coding: utf-8 -*-
"""27편 "재채기하면 1년이 지나가요" 세트B 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 학교·집·상표의 디자인을 따르지 않음. 글씨·로고 없음.
render/ 에 복사해서 setlib/ac_class·ac_home 이 import 한다. import 되면 LOOKS 에 룩을 등록한다 (24편 mu_kitc, 26편 gp_kitc 부품 재사용).

룩: ac_class_13(노란 벽, 봄 햇살) ac_class_14(연두 벽) ac_class_16(차분한 하늘빛 벽) ac_home_day
반짝임 방지: 바닥 무늬는 재질 안에서 색만 바꿈. 붙는 부품은 0.04 이상 띄우거나 파묻음. 반투명 재질 없음.
"""
import math

import gp_kitc as K
import sets as S

M, glow, ball, cyl, light, area, loft, oval, rbox = K.M, K.glow, K.ball, K.cyl, K.light, K.area, K.loft, K.oval, K.rbox
Batch, SB, Nodes, window_frame, cached = K.Batch, K.SB, K.Nodes, K.window_frame, K.cached
front_fill, ceil_mat, cut, wall_open, capsule, pot_plant = K.front_fill, K.ceil_mat, K.cut, K.wall_open, K.capsule, K.pot_plant
bev, smooth, planks, star, noise, flower, curtain = K.bev, K.smooth, K.planks, K.star, K.noise, K.flower, K.curtain
desk_set, tile_mat = K.K.desk_set, K.K.tile_mat

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_SKY = [(0.0, "#eaf5fa"), (0.1, "#c4e6f8"), (0.35, "#86c6f0"), (0.8, "#569ee4")]
_CLOUDS = [(0.5, "#e6eff6"), (0.75, "#ffffff")]


def _klass(year, **k):
    d = dict(exposure=0.08, sat=1.07, contrast=0.05, lift=(0.006, 0.003, 0.0),
             bloom=0.28, bloom_threshold=0.94, bloom_size=0.55, haze=None, dof=_DOF,
             sun=dict(energy=3.5, elev=36.0, az=112.0, color="#ffe8bc", angle=2.0),
             ambient=dict(color="#dcdee6", strength=0.7), year=year, sky=_SKY, clouds=_CLOUDS)
    d.update(k)
    S.LOOKS["ac_class_%d" % year] = d


_klass(13)
_klass(14, sun=dict(energy=3.3, elev=40.0, az=112.0, color="#fff0cc", angle=2.0))
_klass(16, exposure=0.02, sat=0.98, bloom=0.22, lift=(0.002, 0.003, 0.008),
       sun=dict(energy=2.1, elev=30.0, az=112.0, color="#ffeedc", angle=4.0),
       ambient=dict(color="#ccd4e8", strength=0.72),
       sky=[(0.0, "#eef1f4"), (0.1, "#d6e2ee"), (0.35, "#a9c6e0"), (0.8, "#7fa8d2")])
S.LOOKS["ac_home_day"] = dict(
    exposure=0.08, sat=1.07, contrast=0.05, lift=(0.006, 0.003, 0.0),
    bloom=0.28, bloom_threshold=0.94, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=3.2, elev=50.0, az=160.0, color="#ffe8c0", angle=2.0),
    ambient=dict(color="#dadeea", strength=0.72), sky=_SKY, clouds=_CLOUDS)


def poly(B, pts, y0, y1, m):
    """(x, z) 다각형을 y0(뒤)..y1(앞, +y) 두께로 민 판. pts 는 +y 에서 봐서 어느 방향이든 됨."""
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))
    if a > 0:                                      # 앞면(+y) 법선이 +y 가 되도록 (x,z) 시계 방향으로
        pts = pts[::-1]
    vs, fs = B.parts.setdefault(m, ([], []))
    o, n = len(vs), len(pts)
    vs += [(x, y1, z) for x, z in pts] + [(x, y0, z) for x, z in pts]
    fs.append(tuple(range(o, o + n)))
    fs.append(tuple(reversed(range(o + n, o + 2 * n))))
    for i in range(n):
        j = (i + 1) % n
        fs.append((o + j, o + i, o + n + i, o + n + j))


def disc(cx, cz, rx, rz, n=36, a0=0.0, a1=360.0):
    full = abs(a1 - a0) >= 359.9
    k = n if full else n + 1
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(k)]


def blade(B, p, a, L, w, lean, m, thick=0.045):
    """굵은 잎 한 장 (밑동 p 에서 각도 a 쪽으로 휘어짐)."""
    rings = []
    for t, q in ((0.0, 0.35), (0.25, 0.8), (0.55, 1.0), (0.82, 0.62), (1.0, 0.12)):
        out, up = lean * L * t * t, L * t * (1.0 - 0.25 * lean * t)
        c = (p[0] + math.cos(a) * out, p[1] + math.sin(a) * out, p[2] + up)
        ring = []
        for j in range(12):
            e, f = math.cos(2 * math.pi * j / 12) * w * q, math.sin(2 * math.pi * j / 12) * thick
            ring.append((c[0] - math.sin(a) * e - math.cos(a) * f, c[1] + math.cos(a) * e - math.sin(a) * f, c[2] + 0.4 * f))
        rings.append(ring)
    loft(B, rings, m)


def pot(B, x, y, z, s, color):
    pm = M("ac_pot_" + color[1:], color, 0.55)
    loft(B, [oval(x, y, z + h * s, r * s, r * s, 32) for r, h in ((0.36, -0.02), (0.44, 0.1), (0.52, 0.78), (0.58, 0.8), (0.58, 0.98), (0.47, 0.98), (0.45, 0.8))], pm, True, False)
    loft(B, [oval(x, y, z + h * s, r * s, r * s, 32) for r, h in ((0.46, 0.7), (0.46, 0.86))], M("ac_soil", "#6a4c3a", 0.95, spec=0.05), True, True)


def sprout(B, x, y, z, s, color, a=0.0):
    """갓 나온 새싹 화분."""
    g, g2 = M("ac_green", "#7cc05c", 0.7, spec=0.15), M("ac_green2", "#96d070", 0.7, spec=0.15)
    pot(B, x, y, z, s, color)
    capsule(B, (x, y, z + 0.8 * s), (x, y, z + 1.42 * s), 0.07 * s, g, 14)
    for q, m in ((0.0, g), (math.pi, g2)):
        blade(B, (x, y, z + 1.36 * s), a + q, 0.62 * s, 0.2 * s, 1.0, m, 0.06 * s)


def tulip(B, x, y, z, s, color, bloom, a=0.4):
    """한 해 자란 튤립 화분."""
    g, g2 = M("ac_green3", "#5fae5a", 0.7, spec=0.15), M("ac_green", "#7cc05c", 0.7, spec=0.15)
    fm = M("ac_tul_" + bloom[1:], bloom, 0.65)
    pot(B, x, y, z, s, color)
    for k, (dx, h) in enumerate(((-0.2, 1.95), (0.2, 2.2))):
        px = x + dx * s
        capsule(B, (px, y, z + 0.8 * s), (px + dx * 0.4 * s, y, z + h * s), 0.06 * s, g, 14)
        cx = px + dx * 0.4 * s
        loft(B, [oval(cx, y, z + (h + t) * s, r * s, r * s, 24) for r, t in ((0.06, -0.06), (0.24, 0.04), (0.3, 0.24), (0.25, 0.46), (0.12, 0.6), (0.02, 0.64))], fm)
    for k in range(3):
        blade(B, (x, y, z + 0.8 * s), a + k * 2.1, 1.15 * s, 0.17 * s, 0.6, g2 if k % 2 else g, 0.05 * s)


def blossom_tree(B, x, y, z, s, cols, bark, rng):
    """창밖 봄꽃 나무: 굵은 줄기 + 큰 꽃 덩어리."""
    cyl(B, (x, y, z - 0.5), (0, 0, 1), 0.55 * s, 5.0 * s, bark, sides=14, r1=0.36 * s)
    for k, (dx, dy, dz, r) in enumerate(((0, 0, 6.6, 2.7), (2.0, 0.4, 5.6, 2.0), (-2.0, 0.2, 5.8, 2.1), (0.6, 1.2, 7.9, 1.9), (-1.1, 0.8, 7.5, 1.7))):
        r *= rng.uniform(0.92, 1.08)
        ball(B, (x + dx * s, y + dy * s, z + dz * s), r * s, r * s, r * 0.88 * s, cols[k % len(cols)], 24, 13)


def home_floor(name, split, y0):
    """넓은 나무 마루. x < split, y < y0 인 부엌 자리는 큰 타일 (재질 안에서만 나눔, 경계에 굵은 문턱 색)."""
    def mk(nm):
        n = Nodes(nm, 0.5, 0.3)
        i = n.math("FLOOR", n.math("DIVIDE", n.x, 1.8))
        a = n.math("GREATER_THAN", n.math("FLOORED_MODULO", i, 2.0), 0.5)
        b = n.math("GREATER_THAN", n.math("FLOORED_MODULO", i, 3.0), 1.5)
        col = n.mix(b, n.mix(a, "#b98256", "#b17a4e"), "#c18b60")
        dx, dy = n.math("SUBTRACT", n.x, 4.6), n.math("MULTIPLY", n.math("SUBTRACT", n.y, -2.2), 1.45)      # 소파 앞 타원 깔개
        r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", dx, dx), n.math("MULTIPLY", dy, dy)))
        for rad, cc in ((3.7, "#f4e6cc"), (3.2, "#86b7a4"), (2.3, "#f4e6cc")):
            col = n.mix(n.math("LESS_THAN", r, rad), col, cc)
        t = 1.9
        p = n.math("ADD", n.math("FLOOR", n.math("DIVIDE", n.math("SUBTRACT", n.x, split), t)), n.math("FLOOR", n.math("DIVIDE", n.math("SUBTRACT", n.y, y0), t)))
        tl = n.mix(n.math("GREATER_THAN", n.math("FLOORED_MODULO", p, 2.0), 0.5), "#f3e8d4", "#e2d0b2")

        def box(e):
            return n.math("MULTIPLY", n.math("LESS_THAN", n.x, split + e), n.math("LESS_THAN", n.y, y0 + e))
        col = n.mix(box(0.16), col, "#8f6242")
        col = n.mix(box(-0.16), col, tl)
        return n.done(col)
    return cached(name, mk)


def chair(x, y, m, m2, face=0.0):
    """낮은 식탁 의자 (앉는 면 1.0, +y 를 봄)."""
    B = Batch("ac_chl")
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((x + sx * 0.58, y + sy * 0.46, 0.44), (0.2, 0.2, 0.9), m)
        B.box((x + sx * 0.58, y - 0.76, 1.62), (0.2, 0.16, 1.5), m)
        B.box((x + sx * 0.58, y - 0.62, 0.8), (0.1, 0.36, 0.14), m)
    bev(B.build(), 0.04)
    rbox("ac_chs", (x, y, 0.92), (1.62, 1.38, 0.16), m2, bevel=0.07)
    rbox("ac_chb", (x, y - 0.78, 2.1), (1.58, 0.28, 0.8), m2, bevel=0.12)
