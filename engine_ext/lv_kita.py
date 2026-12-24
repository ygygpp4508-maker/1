# -*- coding: utf-8 -*-
"""32편 "레벨이 거꾸로 내려가는 용사" 세트A(빵 굽는 언덕 마을·큰 나무 언덕) 공용 부품 + 룩 (engine_ext, 2026-12).

전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음, 글씨·상표 없음, 지어낸 양식).
render/ 에 복사해서 setlib/lv_village·lv_hill 이 import 한다. import 되면 LOOKS 에 룩을 등록한다. (28편 pk_kita, 29편 yg_kita 필요)

룩: lv_village_day lv_village_sun lv_hill_day lv_hill_sun
움직임(풍차·굴뚝 연기·꽃·그네)은 프레임 식 드라이버라 어느 프레임부터 렌더해도 이어진다 (48프레임 반복).
반짝임 방지: 붙는 부품은 0.04 이상 띄우거나 파묻음. 가는 선·작은 점·반투명 재질 없음.
"""
import math
import random

import pk_kita as PK
import sets as S
import yg_kita as YG

K, D = PK.K, PK.D
M, glow, SB, Batch, ball, cyl, loft, oval, rbox = K.M, K.glow, K.SB, K.Batch, K.ball, K.cyl, K.loft, K.oval, K.rbox
drive, lathe, curve, tube, torus, steam, sky_glow, Stamp = K.drive, PK.lathe, PK.curve, PK.tube, PK.torus, PK.steam, D.sky_glow, YG.Stamp

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_DAY = dict(
    exposure=0.02, sat=1.1, contrast=0.06, lift=(0.0, 0.0, 0.0),
    bloom=0.24, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#cfe8f4", start=55.0, scale=300.0, max=0.72), dof=_DOF,
    sun=dict(energy=2.9, elev=48.0, az=38.0, color="#fff1d6", angle=2.0),
    ambient=dict(color="#b4cdf0", strength=0.7),
    sky=[(0.0, "#e4f5f8"), (0.08, "#b4e2f8"), (0.28, "#5cb2f0"), (0.8, "#2f82de")],
    clouds=[(0.55, "#dcebf4"), (0.8, "#ffffff")])
_SUN = dict(
    exposure=0.1, sat=1.03, contrast=0.05, lift=(0.010, 0.004, 0.006),
    bloom=0.42, bloom_threshold=0.88, bloom_size=0.6,
    haze=dict(color="#ffc48c", start=50.0, scale=260.0, max=0.72), dof=_DOF,
    sun=dict(energy=2.5, elev=36.0, az=46.0, color="#ffd49a", angle=3.0),
    ambient=dict(color="#d2a8b8", strength=0.72), no_stars=True,
    sky=[(0.0, "#fff0b8"), (0.06, "#ffd68c"), (0.18, "#ffae7e"), (0.42, "#e6909c"), (1.0, "#8f74bc")],
    clouds=[(0.6, "#ffb896"), (0.85, "#ffe6bc")])
for _s in ("village", "hill"):
    S.LOOKS["lv_%s_day" % _s] = dict(_DAY, lv="day")
    S.LOOKS["lv_%s_sun" % _s] = dict(_SUN, lv="sun")


def P(name, color, rough=0.88, spec=0.1):
    return M(name, color, rough, spec=spec)


ease = lambda a, b, v: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, (v - a) / (b - a))))      # noqa: E731


# ------------------------------------------------------------------ 땅
def lawn(name, c1, c2, c3, dirt=None, paths=(), plaza=None, edge=0.35):
    """풀밭: 넓고 부드러운 세 초록 얼룩 + (선택) 흙길. paths = [(점 목록, 반너비)], plaza = (x, y, rx, ry). 길은 재질 안에서만."""
    n = K.Nodes(name, 0.95, 0.05)
    mm = n.math
    sn = lambda v, k, p: mm("SINE", mm("ADD", mm("MULTIPLY", v, k), p))                              # noqa: E731
    a = mm("ADD", mm("MULTIPLY", sn(n.x, 0.23, 0.4), sn(n.y, 0.19, 1.1)), mm("MULTIPLY", sn(n.x, 0.071, 2.0), 0.6))
    b = mm("ADD", mm("MULTIPLY", sn(n.x, 0.31, 2.2), sn(n.y, 0.37, 0.3)), mm("MULTIPLY", sn(n.y, 0.11, 0.7), 0.5))
    col = n.mix(D.ramp01(n, a, -0.15, 0.55), c1, c2)
    col = n.mix(D.ramp01(n, b, 0.25, 0.75), col, c3)
    dist = None
    if plaza:
        px, py, rx, ry = plaza
        u, v = mm("DIVIDE", mm("SUBTRACT", n.x, px), rx), mm("DIVIDE", mm("SUBTRACT", n.y, py), ry)
        r = mm("POWER", mm("ADD", mm("POWER", mm("ABSOLUTE", u), 3.0), mm("POWER", mm("ABSOLUTE", v), 3.0)), 1.0 / 3.0)
        dist = mm("MULTIPLY", mm("SUBTRACT", r, 1.0), min(rx, ry))
    for pts, w in paths:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            dx, dy = x1 - x0, y1 - y0
            t = mm("DIVIDE", mm("ADD", mm("MULTIPLY", mm("SUBTRACT", n.x, x0), dx), mm("MULTIPLY", mm("SUBTRACT", n.y, y0), dy)), dx * dx + dy * dy)
            t = mm("MINIMUM", mm("MAXIMUM", t, 0.0), 1.0)
            ex, ey = mm("SUBTRACT", n.x, mm("ADD", mm("MULTIPLY", t, dx), x0)), mm("SUBTRACT", n.y, mm("ADD", mm("MULTIPLY", t, dy), y0))
            q = mm("SUBTRACT", mm("SQRT", mm("ADD", mm("MULTIPLY", ex, ex), mm("MULTIPLY", ey, ey))), w)
            dist = q if dist is None else mm("MINIMUM", dist, q)
    if dist is not None:
        wob = mm("ADD", mm("MULTIPLY", sn(n.x, 0.8, 0.2), 0.2), mm("MULTIPLY", sn(n.y, 0.6, 1.9), 0.2))
        dist = mm("ADD", dist, wob)
        soil = n.mix(D.ramp01(n, a, -0.3, 0.6), dirt[0], dirt[1])
        col = n.mix(D.ramp01(n, dist, -0.75, -0.6), soil, n.mix(D.ramp01(n, dist, edge - 0.1, edge + 0.1), dirt[2], col))
    return n.done(col)


def smoothpath(pts, sub=4):
    """점들을 지나는 매끈한 길 중심선."""
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for k in range(sub):
            t = k / sub
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    return out + [tuple(pts[-1])]


# ------------------------------------------------------------------ 둥근 상자, 아치
def pillow(B, x, y, z, w, d, h, m, sq=7.0, e=0.08, seg=36):
    """모서리가 둥근 상자. (x, y) 가운데, z 바닥."""
    loft(B, [oval(x, y, z, w / 2 - e, d / 2 - e, seg, sq), oval(x, y, z + e, w / 2, d / 2, seg, sq),
             oval(x, y, z + h - e, w / 2, d / 2, seg, sq), oval(x, y, z + h, w / 2 - e, d / 2 - e, seg, sq)], m)


def arch(B, x, y0, y1, z, w, h, m, e=0.05, seg=16):
    """위가 둥근 판 (문·창). y0 → y1 로 두께, 앞(+y)은 y1."""
    def ring(y, k):
        a = w / 2 - k
        pts = [(x + a, y, z + k)] + [(x + a * math.cos(math.pi * i / seg), y, z + h - w / 2 + a * math.sin(math.pi * i / seg)) for i in range(seg + 1)] + [(x - a, y, z + k)]
        return pts[::-1]
    loft(B, [ring(y0, 0.0)[::1], ring(y1 - e, 0.0), ring(y1, e)], m)


# ------------------------------------------------------------------ 집
WALLS = (("#f0c67c", "#e2ae62"), ("#f3d08e", "#e4b56e"), ("#ecbb74", "#d9a25a"))
ROOFS = (("#ee8038", "#d9682c"), ("#e87048", "#cf5a38"), ("#f29a42", "#dc8030"))


def roofcap(B, rx, ry, z, h, c, over=0.75, tiers=6, sq=3.6):
    """둥근 지붕: 도톰한 켜가 층층이 겹친 돔. 켜마다 아래로 살짝 덮임."""
    a, b = P("lv_roof" + c[0][1:], c[0], 0.8, 0.15), P("lv_roof" + c[1][1:], c[1], 0.8, 0.15)
    prof = lambda t: (math.cos(t * math.pi / 2) ** 0.72, math.sin(t * math.pi / 2))                  # noqa: E731
    for i in range(tiers):
        t0, t1 = i / tiers, (i + 1.25) / tiers
        r0, h0 = prof(t0)
        r1, h1 = prof(min(1.0, t1))
        X, Y, q = rx + over, ry + over, 2.0 + (sq - 2.0) * (1 - t0)
        lift = 0.16
        loft(B, [oval(0, 0, z + h * h0 - 0.16, X * r0 - 0.16, Y * r0 - 0.16, 44, q), oval(0, 0, z + h * h0 - 0.10, X * r0 + 0.10, Y * r0 + 0.10, 44, q),
                 oval(0, 0, z + h * h0 + 0.12, X * r0 + 0.14, Y * r0 + 0.14, 44, q),
                 oval(0, 0, z + h * (h0 * 0.5 + h1 * 0.5) + lift, X * (r0 * 0.45 + r1 * 0.55) + 0.12, Y * (r0 * 0.45 + r1 * 0.55) + 0.12, 44, q),
                 oval(0, 0, z + h * h1 + 0.05, max(0.05, X * r1), max(0.05, Y * r1), 44, q)], a if i % 2 == 0 else b)
    ball(B, (0, 0, z + h + 0.12), 0.42, 0.42, 0.42, b, 22, 14)


def window(B, x, y, z, w, h, lit, box=None, rng=None):
    """아치 창: 돌 테 + 나무 살 + 유리 + (선택) 꽃 상자."""
    fr, st = P("lv_frame", "#8a5230", 0.7, 0.2), P("lv_trim", "#fbe6b8", 0.9)
    gl = glow("#ffd98a", 1.5) if lit else P("lv_glass", "#7fb4cf", 0.3, 0.5)
    arch(B, x, y - 0.3, y + 0.14, z - 0.22, w + 0.5, h + 0.46, st)
    arch(B, x, y - 0.2, y + 0.21, z, w, h, gl, 0.02)
    pillow(B, x, y + 0.2, z + 0.03, 0.17, 0.2, h - 0.1, fr, 5, 0.03, 20)
    pillow(B, x, y + 0.19, z + h * 0.42, w - 0.04, 0.17, 0.17, fr, 5, 0.03, 20)
    pillow(B, x, y + 0.26, z - 0.36, w + 0.8, 0.5, 0.26, st, 5, 0.05, 24)
    if box:
        pillow(B, x, y + 0.52, z - 0.44, w + 0.5, 0.62, 0.5, fr, 5, 0.06, 24)
        lf = P("lv_leaf1", "#5da44a", 0.9)
        for k in range(5):
            u = x + (w + 0.2) * (k / 4 - 0.5)
            ball(B, (u, y + 0.55, z + 0.12), 0.26, 0.26, 0.22, lf, 14, 9)
            ball(B, (u + 0.03, y + 0.66, z + 0.3), 0.19, 0.19, 0.17, P("lv_fl" + box[k % len(box)][1:], box[k % len(box)], 0.85), 14, 9)


def door(B, x, y, z, w, h, col, seam):
    st, br = P("lv_trim", "#fbe6b8", 0.9), P("lv_brass", "#dca545", 0.4, 0.5)
    arch(B, x, y - 0.3, y + 0.16, z - 0.1, w + 0.64, h + 0.42, st)
    arch(B, x, y - 0.2, y + 0.25, z, w, h, P("lv_door" + col[1:], col, 0.75, 0.2), 0.04)
    for k in (-1, 1):
        pillow(B, x + k * w * 0.2, y + 0.24, z + 0.25, 0.12, 0.12, h - 0.8, P("lv_door" + seam[1:], seam, 0.8), 4, 0.02, 16)
    ball(B, (x + w * 0.34, y + 0.34, z + h * 0.45), 0.13, 0.13, 0.13, br, 16, 10)


def stones(B, rx, ry, h, rng, c, n=16, sq=5.0):
    """벽에 드문드문 박힌 도톰한 돌."""
    m = P("lv_stone" + c[1:], c, 0.9)
    for k in range(n):
        a, z = 2 * math.pi * (k * 0.381966 % 1.0), rng.uniform(0.7, h - 0.7)
        ca, sa = math.cos(a), math.sin(a)
        x, y = rx * math.copysign(abs(ca) ** (2 / sq), ca), ry * math.copysign(abs(sa) ** (2 / sq), sa)
        side = abs(x) / rx > abs(y) / ry
        w = rng.uniform(0.34, 0.5)
        ball(B, (x * (0.99 if side else 1), y * (1 if side else 0.99), z), 0.13 if side else w, w if side else 0.13, 0.22, m, 18, 11)


def house(seed, rx=3.1, ry=2.6, h=4.2, rh=3.4, lit=False, wide=False):
    """벌꿀색 돌집 (원점 바닥 가운데, 앞 +y): 둥근 벽 + 켜켜이 덮인 주황 돔 지붕 + 아치 문 + 창 + 굴뚝."""
    def fn(B):
        rng = random.Random(seed)
        w, r = WALLS[seed % 3], ROOFS[(seed // 2) % 3]
        wm, base = P("lv_wall" + w[0][1:], w[0], 0.92), P("lv_base", "#c9a878", 0.92)
        loft(B, [oval(0, 0, -1.6, rx, ry, 48, 5.0), oval(0, 0, h + 0.5, rx, ry, 48, 5.0)], wm)
        loft(B, [oval(0, 0, -1.75, rx + 0.24, ry + 0.24, 48, 5.0), oval(0, 0, 0.42, rx + 0.24, ry + 0.24, 48, 5.0), oval(0, 0, 0.58, rx + 0.1, ry + 0.1, 48, 5.0)], base)
        stones(B, rx, ry, h, rng, w[1])
        dx = rng.choice((-1, 1)) * rx * 0.36
        fl = (("#ff7a7a", "#ffd85e"), ("#ffffff", "#ff9ab8"), ("#ffb03a", "#ff6f91"))[seed % 3]
        door(B, dx, ry, 0.35, 1.6, 2.9, ("#4f8f8a", "#a8503a", "#5a78b0")[seed % 3], ("#3b7470", "#863c2c", "#466094")[seed % 3])
        pillow(B, dx, ry + 0.75, -0.2, 2.3, 1.2, 0.46, base, 5, 0.08)
        window(B, -dx * 1.15, ry, 1.75, 1.35, 1.7, lit, fl)
        for s in (-1, 1):                                                                 # 옆 창
            G = _Turn(B, s)
            window(G, 0.0, rx, 1.8, 1.25, 1.6, lit)
        roofcap(B, rx, ry, h, rh, r)
        cx, cy = -dx * 1.3, -ry * 0.25                                                      # 굴뚝
        fn.chimney = (cx, cy, h + rh + 1.7)                                                 # 연기 자리 (원점 기준)
        pillow(B, cx, cy, h + 0.8, 1.05, 1.05, rh + 0.5, P("lv_chim", "#d8a468", 0.92), 5, 0.06)
        pillow(B, cx, cy, h + rh + 1.2, 1.4, 1.4, 0.42, base, 5, 0.1)
        pillow(B, cx, cy, h + rh + 1.58, 0.72, 0.72, 0.16, P("lv_soot", "#5a4038", 0.95, 0.03), 5, 0.03)
    return fn


class _Turn:
    """parts 를 감싸 옆벽(±x)에 앞면 부품을 붙임: (x, y, z) → s 쪽 옆면. parts 에 바로 돌려 넣음."""

    def __init__(self, B, s):
        self.B, self.s, self.parts = B, s, _TurnParts(B, s)


class _TurnParts:
    def __init__(self, B, s):
        self.B, self.s = B, s

    def setdefault(self, m, d):
        vs, fs = self.B.parts.setdefault(m, d)
        return _TurnVerts(vs, self.s), fs


class _TurnVerts:
    def __init__(self, vs, s):
        self.vs, self.s = vs, s

    def _t(self, p):
        return (p[1], -p[0], p[2]) if self.s > 0 else (-p[1], p[0], p[2])

    def __len__(self):
        return len(self.vs)

    def append(self, p):
        self.vs.append(self._t(p))

    def extend(self, ps):
        self.vs.extend(self._t(p) for p in ps)


def loaf(B, x, y, z, s, a=0.0):
    """동그란 시골빵: 둥근 몸 + 굵은 칼집 두 줄."""
    c, d = P("lv_loaf", "#d98a3c", 0.75, 0.15), P("lv_loaf2", "#f6d79a", 0.9)
    ball(B, (x, y, z + 0.5 * s), 1.0 * s, 0.8 * s, 0.6 * s, c, 26, 16)
    for k in (-1, 0, 1):
        ball(B, (x + 0.45 * k * s, y + 0.05 * s, z + (1.0 - 0.1 * abs(k)) * s), 0.12 * s, 0.42 * s, 0.13 * s, d, 14, 9)


# ------------------------------------------------------------------ 나무·풀·꽃·울타리
def tree(seed, cols=("#4f9a48", "#62ad54", "#78bd5e"), tall=1.0, trunk="#8a5c3c"):
    """몽실몽실한 나무 (높이 약 8): 굵은 줄기 + 큰 덩어리 여럿, 위쪽이 밝음."""
    def fn(B):
        rng = random.Random(seed)
        tr = P("lv_trunk" + trunk[1:], trunk, 0.9)
        tube(B, [(0, 0, -0.8), (0.1, 0, 1.2), (-0.05, 0, 3.0 * tall), (0.1, 0, 4.6 * tall)], 0.48, tr, 16, 5)
        for a in (0.6, 2.7, 4.6):
            K.capsule(B, (0, 0, 2.4 * tall), (1.3 * math.cos(a), 1.2 * math.sin(a), 4.0 * tall), 0.24, tr, 12)
        ms = [P("lv_tree" + c[1:], c, 0.95, 0.04) for c in cols]
        z0 = 5.0 * tall
        for k in range(17):
            if k < 7:
                a, q, z, r, m = k * 0.9 + rng.uniform(-0.2, 0.2), rng.uniform(1.5, 1.9), z0 - 0.5 + rng.uniform(-0.3, 0.3), rng.uniform(1.15, 1.4), ms[0]
            elif k < 13:
                a, q, z, r, m = k * 1.05, rng.uniform(1.0, 1.35), z0 + 0.95 + rng.uniform(-0.2, 0.3), rng.uniform(1.15, 1.4), ms[1]
            else:
                a, q, z, r, m = k * 1.6, rng.uniform(0.3, 0.75), z0 + 2.1 + rng.uniform(-0.2, 0.2), rng.uniform(0.95, 1.2), ms[2]
            ball(B, (q * math.cos(a), q * math.sin(a), z), r, r, r * 0.88, m, 24, 14)
        ball(B, (0, 0, z0 + 0.6), 2.0, 2.0, 1.7, ms[0], 28, 16)
    return fn


def poplar(seed, cols=("#5da552", "#74b75e")):
    """길쭉한 나무 (높이 약 9)."""
    def fn(B):
        rng = random.Random(seed)
        cyl(B, (0, 0, -0.8), (0, 0, 1), 0.34, 2.6, P("lv_trunk8a5c3c", "#8a5c3c", 0.9), sides=16)
        for k in range(7):
            t = k / 6
            r = 1.35 * math.sin(math.pi * (0.24 + 0.68 * t)) + 0.1
            ball(B, (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 2.0 + 6.2 * t), r, r, r * 0.95, P("lv_tree" + cols[k % 2][1:], cols[k % 2], 0.95, 0.04), 24, 14)
    return fn


def bush(seed, cols=("#5aa04c", "#70b45a"), flower=None):
    def fn(B):
        rng = random.Random(seed)
        for k in range(8):
            a, q = k * 0.8, 0.95 if k < 6 else 0.3
            r = rng.uniform(0.62, 0.82)
            ball(B, (q * 1.2 * math.cos(a), q * 0.8 * math.sin(a), 0.42 if k < 6 else 0.95), r, r, r * 0.9, P("lv_tree" + cols[k % 2][1:], cols[k % 2], 0.95, 0.04), 20, 12)
        if flower:
            for k in range(9):
                a, z = k * 2.4, 0.5 + 0.12 * k
                q = 1.15 * math.sqrt(max(0.05, 1 - (z / 1.75) ** 2))
                ball(B, (1.45 * q * math.cos(a), 1.12 * q * math.sin(a) + 0.12, z), 0.2, 0.2, 0.2, P("lv_fl" + flower[1:], flower, 0.85), 14, 9)
    return fn


def tuft(seed, cols=("#6fb04e", "#86c25c"), n=8):
    def fn(B):
        rng = random.Random(seed)
        for k in range(n):
            a = 2 * math.pi * k / n + rng.uniform(-0.3, 0.3)
            YG.blade(B, 0.14 * math.cos(a), 0.14 * math.sin(a), a, rng.uniform(0.6, 1.05), 0.11, rng.uniform(0.35, 0.75), P("lv_gr" + cols[k % 2][1:], cols[k % 2], 0.9))
    return fn


def flowers(seed, col, core="#ffd24a"):
    """굵은 꽃 세 송이 묶음: 둥근 꽃잎 다섯 + 가운데 + 잎."""
    def fn(B):
        rng = random.Random(seed)
        st, pt, cr = P("lv_gr6fb04e", "#6fb04e"), P("lv_fl" + col[1:], col, 0.85), P("lv_core" + core[1:], core, 0.85)
        for k in range(3):
            a = 2.1 * k + rng.uniform(-0.3, 0.3)
            x, y, z = 0.42 * math.cos(a), 0.36 * math.sin(a), rng.uniform(0.75, 1.15)
            K.capsule(B, (x * 0.4, y * 0.4, -0.1), (x, y, z), 0.07, st, 10)
            for j in range(5):
                b = 2 * math.pi * j / 5 + k
                ball(B, (x + 0.19 * math.cos(b), y + 0.07, z + 0.19 * math.sin(b)), 0.15, 0.09, 0.15, pt, 14, 9)
            ball(B, (x, y + 0.13, z), 0.12, 0.1, 0.12, cr, 14, 9)
        for a in (0.4, 2.6, 4.4):
            YG.blade(B, 0.0, 0.0, a, 0.7, 0.13, 0.7, st)
    return fn


def fence(B, pts, hfn, m, h=1.35, gap=2.4):
    """굵은 나무 울타리: 둥근 말뚝 + 가로대 두 줄. pts 는 꺾은선."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(round(L / gap)))
        P_ = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)]
        for x, y in P_:
            K.capsule(B, (x, y, hfn(x, y) - 0.4), (x, y, hfn(x, y) + h), 0.2, m, 14)
        for (a, b), (c, d) in zip(P_, P_[1:]):
            for z in (0.45, 0.98):
                K.capsule(B, (a, b, hfn(a, b) + z), (c, d, hfn(c, d) + z), 0.115, m, 12)


def rockball(B, x, y, z, s, m, rng):
    for k in range(3):
        a = k * 2.2 + rng.uniform(0, 1)
        q = 0 if k == 0 else 0.75 * s
        r = s * (0.8 if k == 0 else rng.uniform(0.4, 0.55))
        ball(B, (x + q * math.cos(a), y + q * math.sin(a), z + 0.3 * r), r, r * 0.9, r * 0.72, m, 18, 11)


# ------------------------------------------------------------------ 풍차, 우물, 수레
def windmill(x, y, z, s, lit=False):
    """언덕 위 풍차 (높이 약 11): 날개 네 장이 48프레임에 90도 돌아 이어짐."""
    B = SB("lv_mill")
    w, t = P("lv_wallf3d08e", "#f3d08e", 0.92), P("lv_trim", "#fbe6b8", 0.9)
    lathe(B, x, y, [(2.3 * s, z - 2.0 * s), (2.2 * s, z), (1.95 * s, z + 3.0 * s), (1.55 * s, z + 6.6 * s), (1.5 * s, z + 7.0 * s)], w, 40)
    lathe(B, x, y, curve([(2.0 * s, z + 6.7 * s), (2.05 * s, z + 7.0 * s), (1.6 * s, z + 8.0 * s), (0.85 * s, z + 8.9 * s), (0.06 * s, z + 9.2 * s)], 4), P("lv_roofee8038", "#ee8038", 0.8, 0.15), 40)
    arch(B, x, y + 1.6 * s, y + 2.3 * s, z, 1.3 * s, 2.5 * s, P("lv_doora8503a", "#a8503a", 0.75))
    arch(B, x, y + 1.2 * s, y + 1.95 * s, z + 4.0 * s, 0.9 * s, 1.3 * s, glow("#ffd98a", 1.4) if lit else P("lv_glass", "#7fb4cf", 0.3, 0.5))
    cyl(B, (x, y + 1.0 * s, z + 7.3 * s), (0, 1, 0), 0.3 * s, 1.75 * s, P("lv_frame", "#8a5230", 0.7), sides=24)
    ball(B, (x, y + 2.8 * s, z + 7.3 * s), 0.45 * s, 0.35 * s, 0.45 * s, P("lv_frame", "#8a5230", 0.7), 22, 14)
    B.build()
    B = SB("lv_sail")
    fr, cl = P("lv_frame", "#8a5230", 0.7), P("lv_sailc", "#fff0d0", 0.9)
    for k in range(4):
        a = math.pi / 2 * k + 0.35
        u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        q = lambda r, e, yy: ((u[0] * r + v[0] * e) * s, yy * s, (u[1] * r + v[1] * e) * s)           # noqa: E731
        K.capsule(B, q(0, 0, 0), q(4.9, 0, 0), 0.15 * s, fr, 14)
        rg = []
        for r in (1.1, 1.2, 4.6, 4.7):
            e = 0.06 if r in (1.1, 4.7) else 0.0
            rg.append([q(r, -0.2 + e, -0.22 + e), q(r, 1.15 - e, -0.22 + e), q(r, 1.15 - e, -0.06 - e), q(r, -0.2 + e, -0.06 - e)])
        loft(B, rg, cl)
    for o in K.smooth(B.build(), 35):
        o.location = (x, y + 2.62 * s, z + 7.3 * s)
        drive(o, "rotation_euler", "-frame*pi/96", 1)


def well(x, y, z):
    """돌 우물: 둥근 돌 두 켜 + 나무 기둥 + 작은 주황 지붕 + 두레박."""
    B = SB("lv_well")
    st = [P("lv_wst%d" % i, c, 0.92) for i, c in enumerate(("#d9b888", "#c9a474", "#e4c79a"))]
    lathe(B, x, y, [(1.5, z - 0.3), (1.5, z + 1.2), (1.08, z + 1.2), (1.08, z + 0.3), (0.05, z + 0.3)], P("lv_wcore", "#a8865c", 0.95), 40)
    for row in range(3):
        for k in range(11):
            a = 2 * math.pi * (k + 0.5 * (row % 2)) / 11
            ball(B, (x + 1.5 * math.cos(a), y + 1.5 * math.sin(a), z + 0.26 + 0.44 * row), 0.42, 0.42, 0.25, st[(k + row) % 3], 18, 11)
    torus(B, (x, y, z + 1.42), 1.38, 0.24, st[2], "z", 44, 12)
    wd = P("lv_frame", "#8a5230", 0.7)
    for s in (-1, 1):
        K.capsule(B, (x + 1.42 * s, y, z + 0.6), (x + 1.42 * s, y, z + 4.0), 0.18, wd, 16)
    K.capsule(B, (x - 1.7, y, z + 3.3), (x + 1.7, y, z + 3.3), 0.16, wd, 16)
    cyl(B, (x - 0.55, y, z + 3.3), (1, 0, 0), 0.34, 1.1, P("lv_rope", "#d8b57a", 0.95), sides=24)
    K.capsule(B, (x, y + 0.3, z + 3.2), (x, y + 0.3, z + 2.45), 0.07, P("lv_rope", "#d8b57a", 0.95), 10)
    lathe(B, x, y + 0.3, [(0.05, z + 1.72), (0.36, z + 1.74), (0.46, z + 2.42), (0.38, z + 2.42), (0.3, z + 1.9), (0.05, z + 1.88)], wd, 28)
    a, b = P("lv_roofee8038", "#ee8038", 0.8, 0.15), P("lv_roofd9682c", "#d9682c", 0.8, 0.15)
    for i in range(3):
        r = 2.25 - 0.7 * i
        lathe(B, x, y, [(r - 0.15, z + 3.72 + 0.5 * i), (r, z + 3.78 + 0.5 * i), (r - 0.05, z + 3.98 + 0.5 * i), (r - 0.75, z + 4.42 + 0.5 * i), (0.05, z + 4.5 + 0.5 * i)], a if i % 2 == 0 else b, 40)
    ball(B, (x, y, z + 5.55), 0.24, 0.24, 0.24, b, 18, 11)
    K.smooth(B.build(), 50)


def cart(x, y, z, yaw):
    """밀가루 자루와 빵을 실은 손수레 (앞 +y)."""
    wd, dk, sk = P("lv_cartw", "#b0713e", 0.75, 0.15), P("lv_frame", "#8a5230", 0.7), P("lv_sack", "#f0dfba", 0.95)

    def fn(B):
        pillow(B, 0, 0, 1.0, 3.6, 1.9, 0.26, wd, 7, 0.05)
        for s in (-1, 1):
            pillow(B, 0, s * 0.9, 1.2, 3.6, 0.2, 0.7, wd, 6, 0.05)
            pillow(B, s * 1.72, 0, 1.2, 0.2, 1.7, 0.7, wd, 6, 0.05)
            torus(B, (0.3, s * 1.22, 0.92), 0.8, 0.13, dk, "y", 36, 10)
            for k in range(3):
                a = math.pi * k / 3
                K.capsule(B, (0.3 - 0.75 * math.cos(a), s * 1.22, 0.92 - 0.75 * math.sin(a)), (0.3 + 0.75 * math.cos(a), s * 1.22, 0.92 + 0.75 * math.sin(a)), 0.08, dk, 10)
            ball(B, (0.3, s * 1.27, 0.92), 0.2, 0.17, 0.2, dk, 16, 10)
            K.capsule(B, (1.6, s * 0.6, 1.1), (3.2, s * 0.6, 1.5), 0.1, dk, 12)
        K.capsule(B, (-1.4, 0.0, 1.0), (-1.4, 0.0, 0.05), 0.12, dk, 12)
        for px, py, r in ((-0.95, 0.1, 0.72), (0.35, -0.1, 0.78)):
            ball(B, (px, py, 1.85), r, r * 0.9, r, sk, 24, 15)
            ball(B, (px, py, 1.85 + r * 1.02), 0.24, 0.24, 0.26, sk, 16, 10)
            torus(B, (px, py, 1.85 + r * 0.9), 0.2, 0.07, P("lv_rope", "#d8b57a", 0.95), "z", 20, 8)
        loaf(B, 1.15, 0.2, 1.3, 0.5)
    st = Stamp("lv_cart", fn)
    st.place(x, y, z, 1.0, math.radians(yaw))
    st.close()


# ------------------------------------------------------------------ 먼 풍경
def far(lk, rng, hills, sun_xz=None, castle=(66.0, -430.0, 92.0, 1.0), clouds=True, front=True):
    """겹겹 언덕 → 먼 산 → 산 위의 작은 검은 마왕성 → 뭉게구름. hills = [(y, 높이, 폭, 색, 씨앗)]."""
    sun = lk.get("lv") == "sun"
    for i, (y, h0, amp, c, sd) in enumerate(hills):
        YG.ridge("lv_far%d" % i, y, h0, amp, sd, P("lv_farm%d" % i, c, 0.98, 0.02), -420.0, 420.0, 60.0 if y > -200 else 90.0)
        if front:
            YG.ridge("lv_farf%d" % i, 40.0 - y, h0 * 0.85, amp, sd + 2.3, P("lv_farm%d" % i, c, 0.98, 0.02), -420.0, 420.0, 60.0 if y > -200 else 90.0, back=-1.0)
    if castle:
        x, y, z, s = castle
        mt = P("lv_cmt", "#a47f9c" if sun else "#7f97c4", 0.98, 0.02)
        lathe_m = K.SB("lv_cmount")
        for dx, r, h in ((0.0, 95.0, 0.0), (-88.0, 80.0, -34.0), (84.0, 78.0, -28.0)):
            q = [(r, -10.0), (r * 0.72, (z + h) * 0.32), (r * 0.42, (z + h) * 0.68), (r * 0.2, (z + h) * 0.92), (r * 0.13, z + h), (0.1, z + h + 0.5)]
            lathe(lathe_m, x + dx, y - abs(dx) * 0.3, curve(q, 4), mt, 48)
        lathe_m.build(shadows=False)
        B = K.SB("lv_castle")                                                             # 작은 마왕성: 검자주 탑 다섯 + 뾰족 지붕 + 주홍 창 하나
        dk, dk2 = sky_glow("lv_cdark", "#5a3450" if sun else "#3f3560", 1.0), sky_glow("lv_cdark2", "#472844" if sun else "#30284c", 1.0)      # 안개를 먹지 않아 멀리서도 검게 보임
        cyl(B, (x, y, z - 3 * s), (0, 0, 1), 9.5 * s, 9 * s, dk2, sides=28)
        for dx, dy, r, h in ((0.0, 0.0, 3.6, 21.0), (-6.4, 2.0, 2.4, 13.5), (6.6, 2.0, 2.5, 15.5), (-3.2, 6.0, 1.9, 9.5), (3.6, 6.0, 1.9, 10.5)):
            cyl(B, (x + dx * s, y + dy * s, z), (0, 0, 1), r * s, h * s, dk, sides=24)
            cyl(B, (x + dx * s, y + dy * s, z + h * s - 0.2), (0, 0, 1), r * 1.45 * s, r * 2.9 * s, dk2, sides=24, r1=0.05)
        B.build(shadows=False)
        G = K.SB("lv_castlew")
        ball(G, (x, y + 3.7 * s, z + 15.0 * s), 1.1 * s, 0.5 * s, 1.7 * s, sky_glow("lv_cwin", "#ff7a48", 1.3), 18, 12)
        G.build(shadows=False)
    if clouds:
        G = K.SB("lv_clouds")
        cm = YG.cloud_mat("lv_cloudm", "#fff0d2" if sun else "#ffffff", "#f7a48c" if sun else "#c4dcf0")
        for x, z, s in ((-70.0, 190.0, 22.0), (92.0, 262.0, 26.0), (-20.0, 318.0, 17.0), (-190.0, 250.0, 34.0), (215.0, 170.0, 32.0), (-330.0, 180.0, 40.0), (350.0, 270.0, 44.0), (10.0, 420.0, 30.0), (-150.0, 420.0, 30.0), (150.0, 400.0, 27.0)):
            if not (sun and sun_xz and abs(x - 0.7 * sun_xz[0]) < 60 and abs(z - 0.7 * sun_xz[1]) < 50):     # 해를 가리는 구름은 뺌
                YG.cloud(G, x, -640.0, z, s, cm, rng)
            if front:
                YG.cloud(G, -x * 1.1, 680.0, z, s, cm, rng)
        G.build(shadows=False)
    if sun and sun_xz:
        G = K.SB("lv_sun")
        ball(G, (sun_xz[0], -900.0, sun_xz[1]), 46.0, 4.0, 46.0, sky_glow("lv_sunm", "#fff2b4", 1.6), 64, 32)
        G.build(shadows=False)
