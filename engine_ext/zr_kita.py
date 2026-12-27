# -*- coding: utf-8 -*-
"""37편 "측정기가 고장 난 줄 알았다" 세트A(입학식 광장·성벽 측정기) 공용 부품 + 룩 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 완전 오리지널, 글씨·로고·실제 건물 없음.

render/ 에 복사해서 setlib/zr_plaza·zr_wall 이 import 한다. import 되면 LOOKS 에 룩을 등록한다. (31편 kw_kita, 36편 fk_kita·fk_kitc 필요)
룩: zr_plaza_day zr_plaza_dark zr_plaza_gold / zr_wall_off zr_wall_zero zr_wall_fill
움직임(깃발)은 프레임 식 드라이버, 48프레임 반복.
반짝임 방지: 붙는 부품은 0.06 이상 띄우거나 파묻음. 가는 선·작은 점·반투명 재질 없음.
"""
import math

import fk_kita as A
import fk_kitc as F
import sets as S

K, W, D = F.K, F.W, F.D
M, glow, SB, Batch, drive, plate = K.M, K.glow, K.SB, K.Batch, K.drive, A.plate

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
S.LOOKS["zr_plaza_day"] = dict(
    exposure=0.02, sat=1.1, contrast=0.05, lift=(0.004, 0.002, 0.0),
    bloom=0.22, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#d2eaf4", start=60.0, scale=240.0, max=0.6), dof=_DOF,
    sun=dict(energy=2.5, elev=46.0, az=-34.0, color="#fff0d6", angle=2.5),
    ambient=dict(color="#b8ceee", strength=0.7), zr="day",
    sky=[(-0.2, "#e6f5fa"), (0.0, "#def2fa"), (0.1, "#b2dff7"), (0.35, "#70baf0"), (1.0, "#4292e0")],
    clouds=[(0.58, "#dcedf8"), (0.82, "#f6fbfd")])
S.LOOKS["zr_plaza_dark"] = dict(
    exposure=0.12, sat=1.06, contrast=0.06, lift=(0.008, 0.0, 0.012),
    bloom=0.36, bloom_threshold=0.88, bloom_size=0.6,
    haze=dict(color="#7a5484", start=45.0, scale=150.0, max=0.72), dof=_DOF,
    sun=dict(energy=1.25, elev=42.0, az=-34.0, color="#ffd8d0", angle=6.0),
    ambient=dict(color="#8c78b4", strength=0.66), zr="dark", no_stars=True, lights=1.0,
    sky=[(-0.2, "#a8688c"), (0.0, "#9c6088"), (0.1, "#7c4c7c"), (0.35, "#56366a"), (1.0, "#38264e")],
    clouds=[(0.45, "#5c3c6c"), (0.75, "#8c5c84")])
S.LOOKS["zr_plaza_gold"] = dict(
    exposure=0.05, sat=1.1, contrast=0.05, lift=(0.008, 0.003, 0.0),
    bloom=0.32, bloom_threshold=0.92, bloom_size=0.6,
    haze=dict(color="#ffe0ac", start=50.0, scale=190.0, max=0.66), dof=_DOF,
    sun=dict(energy=2.7, elev=27.0, az=-42.0, color="#ffd08a", angle=3.0),
    ambient=dict(color="#c6b8dc", strength=0.68), zr="gold",
    sky=[(-0.2, "#ffecc4"), (0.0, "#ffe6b4"), (0.1, "#ffd59c"), (0.3, "#f6c8a8"), (0.6, "#b4c0dc"), (1.0, "#7fa8dc")],
    clouds=[(0.55, "#ffdcae"), (0.8, "#fff0cc")])
for _n in ("off", "zero", "fill"):
    S.LOOKS["zr_wall_" + _n] = dict(S.LOOKS["zr_plaza_day"], zr="day", cells=_n)

CREAM, WHITE, BRASS, CORAL, NAVY, ROOF, STONE = "#f3e4c4", "#fff6e6", "#cf9c46", "#ef6f5a", "#1E2A52", "#66b0dc", "#d9cbb0"


def P(color, rough=0.85, spec=0.12):
    return M("zr_" + color[1:] + ("" if rough == 0.85 else "_%d" % round(rough * 100)), color, rough, spec=spec)


def brass():
    return P(BRASS, 0.42, 0.5)


def porcelain():
    return P("#f8eccf", 0.5, 0.3)


# ------------------------------------------------------------------ 모양 도우미
def arch_pts(w, h, n=18):
    """아치 (u, z): 바닥 z 0, 폭 w, 전체 높이 h. 바깥에서 봐서 반시계."""
    r = w / 2
    return [(r, 0.0)] + [(r * math.cos(math.pi * i / n), h - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(-r, 0.0)]


def on_round(B, cx, cy, R, az, z, pts, n0, n1, m):
    """둥근 벽에 붙는 판. az 0 = +y, + 는 +x 쪽. pts = (u, z)."""
    a = math.radians(az)
    d, t = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
    K.loft(B, [[(cx + d[0] * (R + n) + t[0] * u, cy + d[1] * (R + n) + t[1] * u, z + v) for u, v in pts][::-1] for n in (n0, n1)], m)


def loop_tube(B, path, r, m, rg=10, flat=1.0):
    """xz 면의 닫힌 길 [(x, y, z)] 을 따라가는 굵은 고리 (flat: y 두께 비율)."""
    vs, fs = B.parts.setdefault(m, ([], []))
    o, n = len(vs), len(path)
    for i in range(n):
        a, b = path[i - 1], path[(i + 1) % n]
        tx, tz = b[0] - a[0], b[2] - a[2]
        q = math.hypot(tx, tz) or 1.0
        nx, nz = tz / q, -tx / q
        x, y, z = path[i]
        for k in range(rg):
            c, s = math.cos(2 * math.pi * k / rg) * r, math.sin(2 * math.pi * k / rg) * r * flat
            vs.append((x + nx * c, y + s, z + nz * c))
    for i in range(n):
        for k in range(rg):
            a, b = o + i * rg, o + ((i + 1) % n) * rg
            fs.append((a + k, b + k, b + (k + 1) % rg, a + (k + 1) % rg))


def zero(B, x, y, z, w, h, r, m, seg=28, rg=10, flat=0.6):
    """통통한 타원 0. w·h 는 바깥 크기, r 은 획 굵기의 반 (구멍도 매끈한 타원)."""
    vs, fs = B.parts.setdefault(m, ([], []))
    o = len(vs)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for k in range(rg):
            q = 2 * math.pi * k / rg
            e = r * (1 - math.cos(q))
            vs.append((x + (w / 2 - e) * math.cos(a), y + r * flat * math.sin(q), z + (h / 2 - e) * math.sin(a)))
    for i in range(seg):
        for k in range(rg):
            a, b = o + i * rg, o + ((i + 1) % seg) * rg
            fs.append((a + k, b + k, b + (k + 1) % rg, a + (k + 1) % rg))


# ------------------------------------------------------------------ 바닥
def ground(name, x0=10.2, y0=-14.0, y1=24.0, medal=True):
    """큰 판석 광장 + 둘레 잔디 (한 장, 무늬는 재질 안에서만)."""
    def mk(nm):
        n = K.Nodes(nm, 0.9, 0.12)
        w, h, g = 3.4, 2.6, 0.13
        v = n.math("DIVIDE", n.y, h)
        row = n.math("FLOOR", v)
        u = n.math("ADD", n.math("DIVIDE", n.x, w), n.math("MULTIPLY", n.math("FLOORED_MODULO", row, 2.0), 0.5))
        k = n.math("ADD", n.math("MULTIPLY", n.math("FLOOR", u), 2.0), n.math("MULTIPLY", row, 3.0))
        a = n.math("GREATER_THAN", n.math("FLOORED_MODULO", k, 5.0), 2.5)
        b = n.math("LESS_THAN", n.math("FLOORED_MODULO", k, 7.0), 1.5)
        seam = "#b9a98c"
        col = n.mix(b, n.mix(a, "#dccfb4", "#d3c5a9"), "#cbc0ac")
        for q, s in ((u, w), (v, h)):
            f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", q, 1.0), 0.5))
            col = n.mix(D.ramp01(n, f, 0.5 - g / s / 2 - 0.02 / s, 0.5 - g / s / 2 + 0.02 / s), col, seam)
        if medal:                                                                          # 가운데 둥근 무늬 (0, 5)
            d = n.math("SQRT", n.math("ADD", n.math("POWER", n.x, 2.0), n.math("POWER", n.math("SUBTRACT", n.y, 5.0), 2.0)))
            for r, c in ((6.4, "#8fbcd2"), (5.7, "#e4d8bf"), (2.6, "#8fbcd2"), (1.9, "#e4d8bf")):
                col = n.mix(D.ramp01(n, d, r - 0.03, r + 0.03), c, col)
        ax = n.math("ABSOLUTE", n.x)
        e = n.math("MAXIMUM", n.math("SUBTRACT", ax, x0), n.math("MAXIMUM", n.math("SUBTRACT", y0, n.y), n.math("SUBTRACT", n.y, y1)))
        path = n.math("SUBTRACT", ax, 3.6)                                                  # 앞뒤로 나가는 길
        e = n.math("MINIMUM", e, path)
        return n.done(n.mix(D.ramp01(n, e, -0.04, 0.04), col, n.blotch("#86b866", "#79ad5c", 0.12)))
    ax = K.steps((-260, -40, 20), (-40, 40, 4), (40, 260, 20))
    return K.grid_mesh(name, ax, ax, lambda x, y: 0.0, K.cached(name + "_m", mk))


# ------------------------------------------------------------------ 학교
def cone_roof(B, x, y, z, r, h, m, layers=3):
    """처마가 살짝 들린 고깔지붕, 층층이."""
    for i in range(layers):
        t0, t1 = i / layers, (i + 1) / layers + (0.1 if i < layers - 1 else 0.0)
        a, b = r * (1 - t0) ** 1.15 * 1.02 + 0.05, r * (1 - min(1.0, t1)) ** 1.15 * 0.96 + 0.05
        z0, z1 = z + h * t0, z + h * min(1.0, t1)
        W.lathe(B, x, y, [(a * 0.8, z0 + 0.1), (a, z0 - 0.12), (a * 1.03, z0 + 0.06), (a * 0.98, z0 + 0.26)] + W.curve([(a * 0.9, z0 + 0.5), (a * 0.52 + b * 0.42, z0 + (z1 - z0) * 0.55), (b, z1)], 4), m, 48)


def pennant(x, y, z, s, ph, m):
    """탑 꼭대기 산호색 삼각 깃발: 물결 모양으로 굳힌 도톰한 천이 깃대 둘레로 살랑임."""
    B = SB("zr_pole")
    K.capsule(B, (x, y, z - 0.6), (x, y, z + 2.9 * s), 0.11 * s, brass(), 14)
    K.ball(B, (x, y, z + 3.0 * s), 0.24 * s, 0.24 * s, 0.24 * s, brass(), 18, 11)
    B.build()
    B = SB("zr_penn")
    rows = []
    for i in range(17):
        t = i / 16
        yy, h = 0.34 * s * math.sin(t * 5.2 + ph) * t, 0.85 * s * (1 - t) + 0.05
        rows.append([(t * 3.2 * s, yy + q * 0.07 * s, c * h) for q, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    K.loft(B, rows, m)
    for o in K.smooth(B.build(), 40):
        o.location = (x, y, z + 2.0 * s)
        drive(o, "rotation_euler", "0.35+0.16*sin(frame*2*pi/48+%.2f)" % ph, 2)


def tower(B, x, y, r, h, rh, wins=(0,), rows=2, lit=False):
    """둥근 탑: 크림 몸통, 놋쇠 테, 아치 창, 하늘색 층층 고깔."""
    cr, wh, br, gl = P(CREAM, 0.9), P(WHITE, 0.85), brass(), glass(lit)
    W.lathe(B, x, y, [(r * 1.12, -0.4), (r * 1.12, 1.4), (r * 1.02, 1.8), (r, 2.0), (r, h - 1.2), (r * 1.1, h - 0.7), (r * 1.16, h - 0.2), (r * 1.16, h + 0.2), (r * 0.9, h + 0.24)], cr, 56)
    W.torus(B, (x, y, h - 1.4), r + 0.02, 0.2, br, "z", 56, 12)
    W.torus(B, (x, y, 2.3), r + 0.02, 0.16, br, "z", 56, 12)
    cone_roof(B, x, y, h + 0.3, r * 1.42, rh, P(ROOF, 0.6, 0.2))
    for k in range(rows):
        z = h - 5.6 - k * 6.0
        for az in wins:
            on_round(B, x, y, r, az + (18 if k % 2 and len(wins) > 1 else 0), z, arch_pts(2.0, 3.3), -0.5, 0.2, wh)
            on_round(B, x, y, r, az + (18 if k % 2 and len(wins) > 1 else 0), z + 0.28, arch_pts(1.4, 2.7), -0.4, 0.3, gl)


def glass(lit):
    return glow("#ffd68a", 1.25) if lit else P("#5f9cc4", 0.35, 0.45)


def school(lit=False):
    """크림색 둥근 학교: 원점 = 건물 가운데, 앞 +y. 반지름 12, 탑 셋."""
    cr, wh, br, gl, rf = P(CREAM, 0.9), P(WHITE, 0.85), brass(), glass(lit), P(ROOF, 0.6, 0.2)
    B = Batch("zr_sch")
    R = 12.0
    W.lathe(B, 0, 0, [(R + 0.7, -0.4), (R + 0.7, 1.0), (R + 0.12, 1.3), (R, 1.5), (R, 12.6), (R + 0.5, 13.0), (R + 0.9, 13.5), (R + 0.9, 14.0), (R - 1.0, 14.05)], cr, 96)
    W.torus(B, (0, 0, 12.3), R + 0.02, 0.22, br, "z", 96, 12)
    W.torus(B, (0, 0, 7.35), R + 0.02, 0.2, br, "z", 96, 12)
    W.lathe(B, 0, 0, W.curve([(R + 1.7, 14.1), (R + 1.8, 14.4), (R - 0.2, 16.2), (R - 4.0, 19.0), (6.0, 20.6), (5.0, 20.9)], 5), rf, 96)
    for az in (-66, -44, -22, 22, 44, 66):                                                 # 창 두 줄
        for z, w, h in ((2.4, 2.5, 4.2), (8.3, 2.1, 3.3)):
            on_round(B, 0, 0, R, az, z, arch_pts(w, h), -0.6, 0.22, wh)
            on_round(B, 0, 0, R, az, z + 0.3, arch_pts(w - 0.6, h - 0.6), -0.5, 0.34, gl)
        on_round(B, 0, 0, R, az + (11 if az > 0 else -11), 1.2, [(0.42, 0), (0.42, 11.6), (-0.42, 11.6), (-0.42, 0)], -0.4, 0.3, wh)
    for w, h, n1, m in ((7.4, 8.6, 0.5, wh), (6.2, 7.9, 0.66, br), (5.6, 7.5, 0.8, P("#3f7f9c", 0.7, 0.2))):      # 큰 문
        on_round(B, 0, 0, R, 0, 0.0, arch_pts(w, h, 28), -0.8, n1, m)
    for sx in (-1, 1):
        plate(B, (sx * 1.35, R + 0.76, 3.0), 1.9, 4.2, 0.2, P("#2f6a88", 0.7, 0.2), 0.3, 0.05, "y+")
        K.ball(B, (sx * 0.4, R + 1.0, 3.1), 0.2, 0.2, 0.2, br, 18, 11)
    K.smooth(B.build(), 40)
    B = SB("zr_emb")                                                                        # 문 위 놋쇠 동그라미 문장
    zero(B, 0, R + 0.5, 10.3, 2.5, 2.9, 0.36, br, 44, 12, 0.8)
    B.build()
    B = Batch("zr_tow")
    tower(B, 12.6, 1.5, 3.6, 21.0, 8.5, (-22, 30), 3, lit)
    tower(B, -12.6, 1.5, 3.6, 21.0, 8.5, (-30, 22), 3, lit)
    tower(B, 0.0, -2.0, 4.6, 28.0, 11.0, (-38, 0, 38), 1, lit)
    K.smooth(B.build(), 40)
    co = P(CORAL, 0.9)
    for x, y, z, ph in ((12.6, 1.5, 29.6, 0.4), (-12.6, 1.5, 29.6, 2.0), (0.0, -2.0, 39.0, 3.4)):
        pennant(x, y, z, 1.25, ph, co)


# ------------------------------------------------------------------ 광장 부품
def banner(x, y, h, ph, kind=0):
    """놋쇠 깃대에 걸린 세로 깃발 (산호색 천, 크림 단, 통통한 동그라미 문장). 살짝 흔들림."""
    br = brass()
    B = SB("zr_bpole")
    W.lathe(B, x, y, W.curve([(0.7, -0.1), (0.7, 0.22), (0.46, 0.42), (0.2, 0.7), (0.16, 1.4)], 4), P(STONE, 0.9), 32)
    K.capsule(B, (x, y, 0.6), (x, y, h), 0.15, br, 18)
    K.ball(B, (x, y, h + 0.22), 0.34, 0.34, 0.34, br, 24, 14)
    K.capsule(B, (x - 1.35, y + 0.3, h - 0.7), (x + 1.35, y + 0.3, h - 0.7), 0.12, br, 16)
    K.capsule(B, (x, y, h - 0.7), (x, y + 0.3, h - 0.7), 0.12, br, 14)
    B.build()
    c = P(CORAL if not kind else "#5aa9d6", 0.92, 0.06)
    B = SB("zr_ban")
    L, w = 4.8, 1.12
    rows = []
    for i in range(25):
        t = i / 24
        y0 = 0.1 * math.sin(t * 5.0 + ph) * t
        rows.append([(u * w, y0 + 0.05 * math.sin(3 * u + 4 * t) * t + q * 0.07, -L * t) for q, us in ((1, [k / 5 - 1 for k in range(11)]), (-1, [1 - k / 5 for k in range(11)])) for u in us])
    K.loft(B, rows, c)
    B2 = B
    for k in (-1, 0, 1):                                                                    # 아래 둥근 술
        K.ball(B2, (k * 0.72, 0.1 * math.sin(5.0 + ph), -L - 0.02), 0.4, 0.13, 0.46, P(WHITE, 0.92, 0.06), 20, 12)
    plate(B2, (0, 0.0, -0.32), 2.36, 0.34, 0.2, P(WHITE, 0.92, 0.06), 0.1, 0.05, "y+")
    zero(B2, 0, 0.1 * math.sin(2.1 + ph) * 0.42 + 0.1, -2.0, 1.25, 1.55, 0.2, P(WHITE, 0.92, 0.06), 32, 10, 0.55)
    for o in K.smooth(B.build(), 50):
        o.location = (x, y + 0.3, h - 0.74)
        drive(o, "rotation_euler", "0.02+0.035*sin(frame*2*pi/48+%.2f)" % ph, 0)
        drive(o, "rotation_euler", "0.03*sin(frame*2*pi/48+%.2f)" % (ph + 1.3), 2)


def garland(p0, p1, sag, n, cols):
    """굵은 줄에 달린 도톰한 삼각 깃발."""
    q = lambda t: (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, p0[2] + (p1[2] - p0[2]) * t - sag * 4 * t * (1 - t))     # noqa: E731
    B = SB("zr_gar")
    W.tube(B, [q(i / 12) for i in range(13)], 0.07, P(WHITE, 0.9), 12, 3)
    B.build()
    B = Batch("zr_garf")
    a = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    c, s = math.cos(a), math.sin(a)
    for i in range(n):
        x, y, z = q((i + 0.5) / n)
        rg = [[(x + c * u - s * v, y + s * u + c * v, z + w) for u, w in ((-0.52, 0.0), (-0.1, -1.1), (0.1, -1.1), (0.52, 0.0))] for v in (-0.06, 0.06)]
        K.loft(B, rg, P(cols[i % len(cols)], 0.92, 0.06))
    K.bev(B.build(), 0.03)


def balustrade(x, y0, y1, posts):
    """낮은 돌난간: 통통한 기둥들 + 굵은 손잡이 돌."""
    st, wh = P(STONE, 0.92), P("#e9dcc0", 0.9)
    B = Batch("zr_bal")
    L, c = y1 - y0, (y0 + y1) / 2
    plate(B, (x, c, -0.3), 0.95, L, 0.62, st, 0.12, 0.07)
    plate(B, (x, c, 1.62), 0.9, L, 0.34, wh, 0.12, 0.08)
    for y in posts:
        plate(B, (x, y, -0.3), 1.3, 1.3, 2.62, wh, 0.14, 0.08)
        K.ball(B, (x, y, 2.62), 0.52, 0.52, 0.5, st, 32, 18)
    n = int(L / 1.15)
    for i in range(n):
        y = y0 + L * (i + 0.5) / n
        if min(abs(y - q) for q in posts) > 0.95:
            W.lathe(B, x, y, W.curve([(0.24, 0.25), (0.33, 0.6), (0.3, 0.85), (0.16, 1.2), (0.22, 1.5), (0.26, 1.7)], 4), wh, 24)
    K.smooth(B.build(), 40)


def trees(spots, rng, dark=False):
    wd = P("#8a644c", 0.9)
    G = [F.leaf_mat("zr_leaf%d" % i, a, b) for i, (a, b) in enumerate((("#4c8c50", "#8cc868"), ("#458450", "#7cbc62"), ("#569658", "#9cd272")))]
    for i, (x, y, s) in enumerate(spots):
        F.round_tree("zr_tree%d" % i, x, y, 0.0, s, wd, G, rng)


def hedge(x, y, n, dx, dy, rng):
    """난간 밖 둥근 꽃덤불."""
    G = [F.leaf_mat("zr_leaf%d" % i, a, b) for i, (a, b) in enumerate((("#4c8c50", "#8cc868"), ("#458450", "#7cbc62")))]
    B = SB("zr_hedge")
    for i in range(n):
        r = rng.uniform(0.85, 1.15)
        c = (x + dx * i + rng.uniform(-0.2, 0.2), y + dy * i, 0.55 * r)
        K.ball(B, c, r, r, r * 0.95, G[i % 2], 26, 14)
        for k in range(3):
            a = 2.1 * k + i
            e = (0.62 * math.cos(a) * r, 0.62 * math.sin(a) * r, 0.68 * r)
            K.ball(B, (c[0] + e[0], c[1] + e[1], c[2] + e[2]), 0.2, 0.2, 0.18, P((CORAL, WHITE, "#ffcf6a")[(i + k) % 3], 0.9), 14, 9)
    B.build()


def city(gate_y=64.0, skip_back=False, lit=False):
    """둘레: 크림색 성벽과 둥근 탑, 앞쪽(+y)에 아치 성문, 작은 집들, 먼 언덕."""
    st, wh, br = P("#e6d8ba", 0.92), P("#f1e6cd", 0.9), brass()
    R, H = gate_y, 13.0
    B = Batch("zr_city")
    n = 120
    prof = ((-1.3, -0.4), (-1.3, H), (-1.7, H + 0.4), (-1.7, H + 1.2), (1.7, H + 1.2), (1.7, H + 0.4), (1.2, H), (1.2, -0.4))
    keep = [i for i in range(n + 1) if not (skip_back and 115 < 360.0 * i / n < 245)]
    seg, cur = [], []
    for i in keep:
        if cur and i != cur[-1] + 1:
            seg.append(cur)
            cur = []
        cur.append(i)
    seg.append(cur)
    for g in seg:
        K.loft(B, [[((R + p) * math.sin(math.radians(360.0 * i / n)), (R + p) * math.cos(math.radians(360.0 * i / n)), z) for p, z in prof] for i in g], st)
    for i in range(n):
        a = 360.0 * (i + 0.5) / n
        if skip_back and 112 < a < 248:
            continue
        on_round(B, 0, 0, -R, a + 180, H + 0.9, [(0.95, 0), (0.95, 1.9), (-0.95, 1.9), (-0.95, 0)], -1.3, 1.5, wh)
    K.smooth(B.build(), 40)
    B = Batch("zr_cityt")
    for a in (30, 62, 95, 130, 160, 200, 230, 265, 298, 330):
        if skip_back and 112 < a < 248:
            continue
        x, y = R * math.sin(math.radians(a)), R * math.cos(math.radians(a))
        W.lathe(B, x, y, [(4.2, -0.4), (4.0, 1.5), (3.8, 2.0), (3.8, 17.0), (4.4, 17.6), (4.4, 18.6), (3.5, 18.7)], wh, 40)
        cone_roof(B, x, y, 18.7, 5.0, 6.5, P(ROOF, 0.6, 0.2), 2)
    for w, h, y0, y1, m in ((13.0, 14.5, R - 2.6, R + 2.0, wh), (9.4, 11.6, R - 2.9, R - 1.0, br), (8.4, 11.0, R - 3.15, R - 1.0, P("#8f6748", 0.8))):     # 성문
        K.loft(B, [[(u, y, v) for u, v in arch_pts(w, h, 28)] for y in (y1, y0)], m)
    for z in (2.4, 6.2):
        B.box((0, R - 3.2, z), (7.6, 0.4, 0.6), br)
    K.smooth(B.build(), 40)
    walls, roofs = ("#fbeed2", "#f7dcc4", "#e6eef0", "#fdf3df"), ("#ef7f66", "#66b0dc", "#e8a65a", "#7cc0b4")
    for i, (x, y, yaw, w, d, h) in enumerate(((27, 6, 72, 8.4, 7, 5.6), (-27, 8, -72, 8.4, 7, 5.6), (26, 22, 100, 7.6, 6.5, 6.4), (-26, 24, -100, 7.6, 6.5, 6.4),
                                              (19, 37, 150, 8.4, 7, 5.6), (-19, 38, -150, 8.4, 7, 5.6), (30, -9, 60, 7.8, 6.6, 6.2), (-30, -8, -60, 7.8, 6.6, 6.2))):
        F.cottage("zr_h%d" % i, x, y, 0.0, yaw, w, d, h, walls[i % 4], roofs[i % 4], ("#8f6748", "#4f8fae", "#7fa866")[i % 3])
    hl = F.leaf_mat("zr_hill", "#7fae7c", "#a4cc90")
    B = SB("zr_hills")
    for i in range(14):
        a = 2 * math.pi * i / 14 + 0.2
        r = 135 + 22 * (i % 3)
        K.ball(B, (r * math.sin(a), r * math.cos(a), -8), 48, 40, 26 + 7 * ((i * 5) % 4), hl, 40, 20)
    B.build()


def fill(kind):
    """얼굴 채움 빛 (룩마다)."""
    K.front_fill(*{"day": ("#fff4e4", 0.55), "dark": ("#ffe0cc", 1.15), "gold": ("#ffe6c6", 0.75)}[kind])
    c, e = {"day": ("#fff0dc", 0.9), "dark": ("#e6c0d0", 0.8), "gold": ("#ffe2c0", 0.8)}[kind]
    S.sun(e, 16.0, 180.0, c, 20.0, False).data.specular_factor = 0.0                         # 반대로 볼 때의 얼굴과 성문


def gate_dress(rng):
    """성문 쪽: 큰 깃발 둘, 길가 꽃덤불, 삼각 깃발 줄."""
    for sx in (-1, 1):
        banner(sx * 9.4, 50.0, 12.5, 0.9 if sx > 0 else 2.7)
        hedge(sx * 5.3, 25.5, 11, 0.0, 2.15, rng)
    garland((9.4, 50.0, 12.0), (-9.4, 50.0, 12.0), 1.6, 13, (CORAL, WHITE, "#5aa9d6"))
