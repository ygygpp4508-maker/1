# -*- coding: utf-8 -*-
"""35편 "인간은 나 하나뿐인 로봇 학교" 세트C(강당·체육관·복도) 공용 부품 + 룩 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 완전 오리지널, 글씨·로고 없음.
render/ 에 복사해서 setlib/rs_aud·rs_gym·rs_hall 이 import 한다. import 되면 LOOKS 에 룩을 등록한다 (26·24·28편 부품 재사용).

룩: rs_aud_calm(긴장된 남보라) rs_aud_warm(정체를 밝힌 뒤 노란 빛) rs_gym_day rs_hall_day
반짝임 방지: 바닥 무늬는 재질 안의 색, 붙는 부품은 0.04 이상 띄움, 큼직한 네온만, 반투명 재질·가는 선 없음.
"""
import math

import gp_kitc as K
import mu_kita as D
import pk_kita as P
import sets as S

M, glow, ball, cyl, loft, oval, rbox = K.M, K.glow, K.ball, K.cyl, K.loft, K.oval, K.rbox
SB, Batch, Nodes, capsule, cut, bev, cached = K.SB, K.Batch, K.Nodes, K.capsule, K.cut, K.bev, K.cached
area, front_fill, ceil_mat, wall_open, planks, curtain = K.area, K.front_fill, K.ceil_mat, K.wall_open, K.planks, K.curtain
lathe, curve, tube, torus = P.lathe, P.curve, P.tube, P.torus
sky_glow, no_haze = D.sky_glow, D.no_haze
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_NOSUN = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)
_DAY = [(-0.2, "#c8f0f4"), (0.0, "#d4f4f4"), (0.1, "#a8e2f4"), (0.35, "#7cc0f0"), (0.8, "#5a92e4")]

S.LOOKS["rs_aud_calm"] = dict(
    exposure=0.18, sat=1.06, contrast=0.05, lift=(0.006, 0.005, 0.012),
    bloom=0.3, bloom_threshold=0.95, bloom_size=0.5, haze=None, dof=_DOF, sun=dict(_NOSUN),
    ambient=dict(color="#a49cd8", strength=0.6), room="aud", mood="calm", night=True, no_stars=True,
    sky=[(-0.2, "#2c2a66"), (0.0, "#34327a"), (1.0, "#1a1c4c")], clouds=[(0.5, "#34327a"), (0.75, "#4a4694")])
S.LOOKS["rs_aud_warm"] = dict(
    exposure=0.24, sat=1.07, contrast=0.04, lift=(0.010, 0.006, 0.002),
    bloom=0.32, bloom_threshold=0.95, bloom_size=0.55, haze=None, dof=_DOF, sun=dict(_NOSUN),
    ambient=dict(color="#ecd0b4", strength=0.68), room="aud", mood="warm", night=True, no_stars=True,
    sky=[(-0.2, "#6a4a7a"), (0.0, "#7a5480"), (1.0, "#3c3468")], clouds=[(0.5, "#7a5480"), (0.75, "#a87494")])
S.LOOKS["rs_gym_day"] = dict(
    exposure=0.08, sat=1.07, contrast=0.04, lift=(0.006, 0.005, 0.004),
    bloom=0.28, bloom_threshold=0.96, bloom_size=0.5, haze=None, dof=_DOF, sun=dict(_NOSUN),
    ambient=dict(color="#d4d8ec", strength=0.7), room="gym", sky=_DAY, clouds=[(0.5, "#d8f0f8"), (0.75, "#ffffff")])
S.LOOKS["rs_hall_day"] = dict(
    exposure=0.08, sat=1.07, contrast=0.04, lift=(0.006, 0.005, 0.004),
    bloom=0.28, bloom_threshold=0.96, bloom_size=0.5, haze=None, dof=_DOF, sun=dict(_NOSUN),
    ambient=dict(color="#d8d8ec", strength=0.7), room="hall", sky=_DAY, clouds=[(0.5, "#d8f0f8"), (0.75, "#ffffff")])

ORANGE, MINT, YELLOW, PINK, VIOLET, TEAL = "#ff9a3c", "#6fe3c4", "#ffd45e", "#ff8fb8", "#a78bff", "#4cc9d8"


def neon(c, e=1.1):
    return cached("rs_n_%s_%d" % (c[1:], int(e * 100)), lambda nm: S.emit_mat(nm, c, e))


def band_floor(name, cols, w, bands, rough=0.5, axis="x", rings=()):
    """넓은 널 바닥 + 굵은 띠와 고리 (모두 재질 안의 색, 두께 0).
    bands [(축, 가운데, 반폭, 색)] 축 'x'면 x 가 그 자리인 세로 띠, rings [(cx, cy, 안, 밖, 색)]."""
    def mk(nm):
        n = Nodes(nm, rough, 0.25)
        i = n.math("FLOOR", n.math("DIVIDE", n.x if axis == "x" else n.y, w))
        a = n.math("GREATER_THAN", n.math("FLOORED_MODULO", i, 2.0), 0.5)
        col = n.mix(a, cols[0], cols[1])
        for ax, c, h, cc in bands:
            d = n.math("ABSOLUTE", n.math("SUBTRACT", n.x if ax == "x" else n.y, c))
            col = n.mix(n.math("LESS_THAN", d, h), col, cc)
        for cx, cy, r0, r1, cc in rings:
            dx, dy = n.math("SUBTRACT", n.x, cx), n.math("SUBTRACT", n.y, cy)
            r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", dx, dx), n.math("MULTIPLY", dy, dy)))
            col = n.mix(n.math("MULTIPLY", n.math("GREATER_THAN", r, r0), n.math("LESS_THAN", r, r1)), col, cc)
        return n.done(col)
    return cached(name, mk)


def rpath(cx, cz, w, h, r, n=8):
    """둥근 네모 테두리 점들 (가운데 cx,cz)."""
    pts = []
    for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append((cx + sx * (w / 2 - r) + r * math.cos(a), cz + sz * (h / 2 - r) + r * math.sin(a)))
    return pts


def tube_loop(B, pts, r, m, seg=14, closed=True):
    """한 평면 위의 굵은 관. closed 면 끝이 안 보이게 이어 붙임."""
    n = len(pts)
    rings = []
    for k in range(n + 1 if closed else n):
        p, a, b = (pts[k % n], pts[(k - 1) % n], pts[(k + 1) % n]) if closed else (pts[k], pts[max(k - 1, 0)], pts[min(k + 1, n - 1)])
        t = [b[i] - a[i] for i in range(3)]
        L = math.sqrt(sum(v * v for v in t)) or 1.0
        t = [v / L for v in t]
        # 고리는 한 평면 위: 평면 법선 = 축 방향 (x 또는 y 가 일정한 쪽)
        nx = (0.0, 1.0, 0.0) if max(q[1] for q in pts) - min(q[1] for q in pts) < 1e-6 else (1.0, 0.0, 0.0)
        s = (t[1] * nx[2] - t[2] * nx[1], t[2] * nx[0] - t[0] * nx[2], t[0] * nx[1] - t[1] * nx[0])
        rings.append([tuple(p[i] + r * (math.cos(q) * s[i] + math.sin(q) * nx[i]) for i in range(3)) for q in (2 * math.pi * j / seg for j in range(seg))])
    loft(B, rings, m, cap0=not closed, cap1=not closed)


def plate(B, pts, y0, y1, m, axis="y", b=0.06):
    """둥근 네모 판 (앞 +방향으로 살짝 둥근 모서리)."""
    cx, cz = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)

    def ring(d, q):
        o = [(cx + (u - cx) * q, cz + (v - cz) * q) for u, v in pts]
        return [(u, d, v) if axis == "y" else (d, u, v) for u, v in o]
    s = 1 if y1 > y0 else -1
    loft(B, [ring(y0, 1.0), ring(y1 - s * b, 1.0), ring(y1 - s * b * 0.3, 0.985), ring(y1, 0.96)], m)


def star_pts(cx, cz, r, n=5, q=0.55):
    return [(cx + (r if k % 2 == 0 else r * q) * math.sin(math.pi * k / n), cz + (r if k % 2 == 0 else r * q) * math.cos(math.pi * k / n)) for k in range(2 * n)]


def heart_pts(cx, cz, s, n=36):
    return [(cx + s * 0.062 * 16 * math.sin(a) ** 3, cz + s * 0.062 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a) + 2.0)) for a in (2 * math.pi * k / n for k in range(n))]


def gear_pts(cx, cz, r, n=8):
    pts = []
    for k in range(n):
        for u, q in ((-0.36, 0.78), (-0.24, 1.0), (0.24, 1.0), (0.36, 0.78)):
            a = 2 * math.pi * (k + u) / n
            pts.append((cx + r * q * math.sin(a), cz + r * q * math.cos(a)))
    return pts


def bot_face(B, x, y, z, s, face, screen, eye, trim):
    """귀여운 로봇 얼굴 장식 (둥근 네모 얼굴, 화면 눈 둘, 웃는 입, 안테나 하나). y 는 붙는 면."""
    for sx in (-1, 1):
        cyl(B, (x + sx * 1.0 * s, y + 0.3 * s, z), (sx, 0, 0), 0.3 * s, 0.34 * s, trim, sides=32)
    capsule(B, (x, y + 0.3 * s, z + 0.7 * s), (x, y + 0.3 * s, z + 1.2 * s), 0.08 * s, trim, 18)
    ball(B, (x, y + 0.3 * s, z + 1.32 * s), 0.19 * s, 0.19 * s, 0.19 * s, eye, 28, 16)
    plate(B, rpath(x, z, 2.2 * s, 1.7 * s, 0.5 * s), y, y + 0.55 * s, face, b=0.12 * s)
    plate(B, rpath(x, z, 1.76 * s, 1.24 * s, 0.36 * s), y + 0.4 * s, y + 0.64 * s, screen, b=0.05 * s)
    for sx in (-1, 1):
        ball(B, (x + sx * 0.4 * s, y + 0.66 * s, z + 0.12 * s), 0.17 * s, 0.08 * s, 0.22 * s, eye, 28, 16)
    tube(B, [(x + 0.3 * s * u, y + 0.68 * s, z - 0.3 * s + 0.12 * s * u * u) for u in (-1.0, -0.5, 0.0, 0.5, 1.0)], 0.06 * s, eye, 14, 5)


def round_wall(B, y, wins, a0, a1, z1, m, thick=0.8, n=64):
    """둥근 창이 뚫린 x 방향 벽 (앞면 y, +y 를 봄). wins [(x, z, r)]. 창 둘레 네모 칸을 원까지 메움."""
    wall_open(B, "x", y, 1, a0, a1, z1, [(x, 2 * r + 1.0, z - r - 0.5, z + r + 0.5) for x, z, r in wins], m, thick=thick)
    for x, z, r in wins:
        q = [math.pi / 4 + 2 * math.pi * k / n for k in range(n)]
        s = r + 0.5
        sq = [(x + s * math.cos(a) / max(abs(math.cos(a)), abs(math.sin(a))), z + s * math.sin(a) / max(abs(math.cos(a)), abs(math.sin(a)))) for a in q]
        ci = [(x + r * math.cos(a), z + r * math.sin(a)) for a in q]
        rings = [[(u, y - d, v) for u, v in p][::-1] for p, d in ((sq, 0.0), (ci, 0.0), (ci, thick))]
        loft(B, rings, m, cap0=False, cap1=False)


def window_ring(B, x, y, z, r, m):
    """둥근 창틀: 굵은 테와 십자 살."""
    torus(B, (x, y, z), r + 0.05, 0.24, m, "y", 72, 16)
    capsule(B, (x - r, y - 0.35, z), (x + r, y - 0.35, z), 0.12, m, 18)
    capsule(B, (x, y - 0.42, z - r), (x, y - 0.42, z + r), 0.12, m, 18)


def city(y0, base=-14.0, sx=1.0):
    """창밖: 맑은 낮의 둥글둥글한 미래 도시 (큼직한 창 조금)."""
    g = lambda nm, c: no_haze(S.mat(nm, c, 0.95, emit=0.5, spec=0.02))  # noqa: E731
    cs = [g("rs_o_b%d" % i, c) for i, c in enumerate(("#8fb8e8", "#a8d8e4", "#b4a8e4", "#f4d49c", "#9cc8f0", "#f0b4c8"))]
    B, W = SB("rs_o_b"), SB("rs_o_w")
    wm = sky_glow("rs_o_win", "#fff6d0", 1.0)
    hs = (9.0, 4.0, 12.0, 6.5, 10.5, 3.0, 8.0, 13.0, 5.0, 11.0)
    for i in range(26):
        bk = i % 2
        x, y, h = sx * (-58.0 + 4.7 * i), y0 - (34.0 if bk else 20.0 + 1.5 * (i % 3)), hs[(i * 3 + bk) % 10] + (3.0 if bk else -3.0)
        r = 2.5 + 0.3 * (i % 3)
        lathe(B, x, y, [(r, base), (r, h), (r * 0.94, h + 0.9), (r * 0.72, h + 1.7), (r * 0.36, h + 2.2), (0.03, h + 2.35)], cs[(i * 5 + bk) % 6], 32)
        if not bk:
            for j in range(2):
                ball(W, (x, y + r, h - 1.4 - 3.2 * j), 0.8, 0.14, 0.95, wm, 24, 14)
    B.build(shadows=False)
    W.build(shadows=False)
    S.plane("rs_o_g", -300.0, -300.0, base + 0.5, 300.0, y0 - 6.0, g("rs_o_gr", "#a8dcc0"))


def arch(x, y, w, h, r):
    """문틀 길: 바닥에서 올라가 둥근 어깨로 넘어 내려옴 (tube_loop 에 closed=False 로 넘김)."""
    p = [(-w / 2, -0.12), (-w / 2, h * 0.4)]
    p += [(-w / 2 + r - r * math.cos(a), h - r + r * math.sin(a)) for a in (math.pi / 2 * k / 8 for k in range(9))]
    p += [(0.0, h)]
    p += [(-u, v) for u, v in p[-2::-1]]
    return [(x + u, y, v) for u, v in p]
