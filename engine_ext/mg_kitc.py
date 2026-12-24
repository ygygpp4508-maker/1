# -*- coding: utf-8 -*-
"""32편 "1분 뒤가 보이는 안경" 세트C(축제 준비 중인 강당) 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

지어낸 학교: 실제 학교·상표의 디자인을 따르지 않음. 글씨 없음.
render/ 에 복사해서 setlib/mg_gym·mg_gymdoor 가 import 한다. import 되면 LOOKS 에 룩을 등록한다. (31편 kw_kita·kw_kitb, 26편 gp_kitc 필요)

룩: mg_gym_day mg_gym_dim mg_gym_fest mg_gymdoor_day
햇살: 화면 왼쪽(+x) 벽만 그림자를 만들어, 해가 높은 창 모양 그대로 바닥에 떨어진다. 나머지 벽·천장은 그림자를 만들지 않는다.
반짝임 방지: 붙는 부품은 0.06 이상 띄우거나 파묻음. 가는 선·작은 점·반투명 재질 없음.
"""
import math

import gp_kitc as GP
import kw_kita as W
import sets as S

K, M, glow, sky_glow = W.K, W.M, W.glow, W.sky_glow
X, CEIL, BEAM = 12.4, 22.0, 20.9                      # 옆벽 안쪽 면, 천장, 들보 아랫면
BEAMS = (-11.0, -1.0, 9.0, 19.0, 29.0, 39.0)          # 들보 y (별의 밧줄은 y -1 들보에 닿음)
WINS = (-6.0, 4.0, 14.0, 24.0, 34.0)                  # 옆벽 높은 창 y
PEN = ("#e8663c", "#f6c445", "#4e9a78", "#5c9fd0", "#f3a0a8")

_DOF = ((22.0, 0.0), (12.0, 2.0), (6.0, 4.5))
_DAY = [(-0.2, "#cfe8f4"), (0.0, "#c4e4f6"), (0.12, "#9ad2f4"), (0.35, "#6cbaf0"), (1.0, "#4a9fe4")]
_DUSK = [(-0.2, "#f49a64"), (0.0, "#f28c58"), (0.12, "#e4704e"), (0.35, "#b0506a"), (1.0, "#5c3c78")]
_EVE = [(-0.2, "#f8b890"), (0.0, "#f4a888"), (0.12, "#d08aa0"), (0.35, "#7a6cb0"), (1.0, "#3c4a90")]


def _look(name, mood, **k):
    d = dict(sat=1.08, contrast=0.05, lift=(0.006, 0.004, 0.0), bloom=0.32, bloom_threshold=0.92, bloom_size=0.55, haze=None, dof=_DOF, mg=mood,
             sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False))
    d.update(k)
    S.LOOKS[name] = d


_look("mg_gym_day", "day", exposure=0.02, ambient=dict(color="#e2dcd8", strength=0.66), sky=_DAY, clouds=[(0.5, "#e8f2f8"), (0.75, "#ffffff")])
_look("mg_gym_dim", "dim", exposure=0.1, sat=1.12, contrast=0.08, lift=(0.012, 0.0, 0.01), bloom=0.4, bloom_threshold=0.88,
      ambient=dict(color="#9c86a8", strength=0.5), sky=_DUSK, clouds=[(0.5, "#f6a068"), (0.75, "#ffc890")])
_look("mg_gym_fest", "fest", exposure=0.08, sat=1.1, lift=(0.012, 0.005, 0.0), bloom=0.5, bloom_threshold=0.86, bloom_size=0.62,
      ambient=dict(color="#e6d2cc", strength=0.6), lights=1.0, sky=_EVE, clouds=[(0.5, "#f0a898"), (0.75, "#ffd0a8")])
_look("mg_gymdoor_day", "door", exposure=0.02, ambient=dict(color="#e2dcd8", strength=0.64), sky=_DAY, clouds=[(0.5, "#e8f2f8"), (0.75, "#ffffff")])

MOOD = {
    "day": dict(fill=("#fff4e4", 0.62), top=("#fff0dc", 420.0), key=("#fff0d8", 1.1), sun=("#ffe2a4", 3.4, 42.0)),
    "dim": dict(fill=("#f0c8c0", 0.5), top=("#d8a0a0", 200.0), key=("#ffb488", 1.15), sun=("#ff8a4a", 4.2, 33.0)),
    "fest": dict(fill=("#fff0dc", 0.6), top=("#ffe4bc", 460.0), key=("#ffdcae", 1.1), sun=None),
    "door": dict(fill=("#fff2e0", 0.66), top=("#fff0dc", 420.0), key=("#fff0d8", 1.0), sun=None),
}


def mats():
    return dict(
        wall=M("mg_wall", "#efe3cc", 0.9, spec=0.12), green=M("mg_green", "#4e7a5a", 0.75, spec=0.2), trim=M("mg_trim", "#a8713e", 0.55, spec=0.3),
        beam=M("mg_beam", "#b57c48", 0.65, spec=0.2), beam2=M("mg_beam2", "#94602f", 0.65, spec=0.2), white=M("mg_white", "#fbf6ea", 0.6, spec=0.2),
        drape=M("mg_drape", "#2f6248", 0.95, spec=0.05), drape2=M("mg_drape2", "#275540", 0.95, spec=0.05), gold=M("mg_gold", "#e4ac3c", 0.45, spec=0.5),
        floor=K.planks("mg_floor", ("#dcb07c", "#d5a772", "#e2b987"), 1.7, 0.5, seam="#bd8c58"),
        ceil=K.planks("mg_ceilm", ("#d8b48a", "#d0aa7e", "#dfbd95"), 2.4, 0.9, seam="#b88c5c"),
        stage=K.planks("mg_stagem", ("#b98350", "#b07a48", "#c18c5a"), 1.9, 0.5, axis="y", seam="#8c5c32"))


def still(*obs):
    """그림자를 던지지 않게."""
    for o in obs:
        o.visible_shadow = False
    return obs


# ------------------------------------------------------------------ 벽과 창
def arch(w, h, n=20):
    """아치 구멍 선 (+u 아래 → 꼭대기 → -u 아래). 폭 w, 높이 h, 위는 반원."""
    r = w / 2
    return [(r, 0.0)] + [(r * math.cos(math.pi * k / n), h - r + r * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(-r, 0.0)]


def wall(name, axis, face, n, a0, a1, z1, holes, m, t=1.0, shadows=False):
    """아치 창이 뚫린 두꺼운 벽. axis "x" = 벽이 x 로 뻗음(면 y=face), "y" = y 로 뻗음(면 x=face). n = 방 안쪽 방향(±1).
    holes [(가운데, 폭, 아래 z, 위 z, 아치인지)]."""
    P = (lambda u, d, z: (u, face - n * d, z)) if axis == "x" else (lambda u, d, z: (face - n * d, u, z))
    B = K.Batch(name)

    def box(u0, u1, za, zb):
        if u1 - u0 < 1e-3 or zb - za < 1e-3:
            return
        p, q = P((u0 + u1) / 2, t / 2, (za + zb) / 2), (u1 - u0, t, zb - za)
        B.box(p, q if axis == "x" else (q[1], q[0], q[2]), m)
    u = a0
    for c, w, za, zb, ar in sorted(holes):
        box(u, c - w / 2, -0.4, z1)
        box(c - w / 2, c + w / 2, -0.4, za)
        if ar:
            pts = arch(w, zb - za)[1:-1]
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                r = [[P(c + xb, d, za + yb), P(c + xa, d, za + ya), P(c + xa, d, z1), P(c + xb, d, z1)] for d in (0.0, t)]
                W.loft(B, r if (n > 0) == (axis == "y") else [g[::-1] for g in r], m)
        else:
            box(c - w / 2, c + w / 2, zb, z1)
        u = c + w / 2
    box(u, a1, -0.4, z1)
    return B.build(shadows=shadows)


def frame(B, axis, face, n, c, w, za, zb, m, sill=None, mull=True):
    """아치 창틀: 벽 구멍보다 안으로 들어온 굵은 띠 + 십자 창살 + 창턱."""
    P = (lambda u, d, z: (u, face + n * d, z)) if axis == "x" else (lambda u, d, z: (face + n * d, u, z))
    a, b = arch(w - 0.7, zb - za - 0.35), arch(w + 0.7, zb - za + 0.35)
    r = [[P(c + p[0], -0.75, za + p[1]), P(c + p[0], 0.2, za + p[1]), P(c + q[0], 0.2, za + q[1]), P(c + q[0], -0.75, za + q[1])] for p, q in zip(a, b)]
    W.loft(B, r if (n > 0) == (axis == "x") else [g[::-1] for g in r], m)
    if mull:
        zc = (za + zb) / 2 + 0.6
        for du, dz, zz in ((0.3, zb - za - 0.3, (za + zb) / 2 - 0.1), (w - 0.5, 0.3, zc)):
            s = (du, 0.34, dz) if axis == "x" else (0.34, du, dz)
            d = -0.42 if du < 1 else -0.36
            B.box(P(c, d, zz), s, m)
    if sill:
        B.box(P(c, 0.12, za - 0.06), (w + 1.3, 0.95, 0.4) if axis == "x" else (0.95, w + 1.3, 0.4), sill)


# ------------------------------------------------------------------ 축제 장식
def swag(x0, x1, y, z, sag, i0=0, n=9, w=1.15, h=1.5, bulbs=False, rope=None):
    """벽에서 벽으로 늘어진 굵은 줄 + 큰 색 삼각 깃발 (천). bulbs 면 깃발 사이마다 켜진 둥근 전구."""
    q = lambda t: (x0 + (x1 - x0) * t, y, z - sag * 4 * t * (1 - t))                              # noqa: E731
    G = K.SB("mg_swag")
    W.tube(G, [q(k / 12) for k in range(13)], 0.11, rope or M("mg_rope", "#f7ecd4", 0.9, spec=0.05), 14, 3)
    G.build(shadows=False)
    B = K.Batch("mg_pen")
    for k in range(n):
        t = (k + 0.5) / n
        a, b, c = q(t - 0.5 * w / abs(x1 - x0)), q(t + 0.5 * w / abs(x1 - x0)), q(t)
        L = [a, b] if a[0] < b[0] else [b, a]
        r = [[(L[0][0], y + d, L[0][2] - 0.02), (c[0] - 0.07, y + d, c[2] - h), (c[0] + 0.07, y + d, c[2] - h), (L[1][0], y + d, L[1][2] - 0.02)] for d in (-0.05, 0.05)]
        W.loft(B, [g[::-1] for g in r], M("mg_pen%d" % ((k + i0) % 5), PEN[(k + i0) % 5], 0.9, spec=0.06))
    B.build(shadows=False)
    if bulbs:
        G = K.SB("mg_bulb")
        for k in range(n + 1):
            p = q(min(0.985, max(0.015, k / n)))
            W.ball(G, (p[0], y, p[2] - 0.42), 0.3, 0.3, 0.34, glow("#ffd27a", 2.6), 24, 14)
        G.build(shadows=False)


def lantern(G, x, y, z, r, c, on, m, top=None):
    """둥근 종이 등: 가로 주름 네 줄, 위아래 나무 고리. top 이 있으면 그 높이까지 굵은 줄."""
    mt = glow(c, 1.5) if on else M("mg_lan" + c[1:], c, 0.85, spec=0.08)
    n = 24
    W.lathe(G, x, y, [(r * (math.sin(math.pi * (0.1 + 0.8 * k / n)) * (1 + 0.045 * math.cos(10 * math.pi * k / n))), z + r * 0.95 * -math.cos(math.pi * (0.1 + 0.8 * k / n))) for k in range(n + 1)], mt, 40)
    for s in (-1, 1):
        W.cyl(G, (x, y, z + s * 0.9 * r - 0.09), (0, 0, 1), 0.36 * r, 0.2, m["trim"], sides=28)
    if top:
        K.capsule(G, (x, y, z + 0.9 * r), (x, y, top), 0.07, m["beam2"], 12)


def balloons(G, x, y, s=1.0, k=0):
    """바닥에 모아 둔 큰 풍선 몇 개."""
    for i, (dx, dy, dz, r) in enumerate(((0.0, 0.0, 0.8, 0.8), (0.2, 1.4, 0.68, 0.68), (0.1, 0.65, 1.9, 0.66))):
        W.ball(G, (x + dx * s, y + dy * s, dz * s), r * s, r * s, r * s * 1.06, M("mg_bal%d" % ((i + k) % 5), PEN[(i + k) % 5], 0.35, spec=0.45), 30, 18)


def carton(x, y, yaw, m, s=1.0, k=0):
    """열린 장식 상자: 두꺼운 종이 벽, 안에 색 천 뭉치."""
    c, v = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    T = lambda a, b, z: (x + (a * c - b * v) * s, y + (a * v + b * c) * s, z * s)                  # noqa: E731
    cb = M("mg_carton", "#c99a62", 0.9, spec=0.06)
    B = K.Batch("mg_box")
    B.box(T(0, 0, 0.14), (1.7 * s, 1.5 * s, 0.28 * s), cb, yaw)
    for a, b, w, d in ((0, 0.68, 1.7, 0.14), (0, -0.68, 1.7, 0.14), (0.78, 0, 0.14, 1.48), (-0.78, 0, 0.14, 1.48)):
        B.box(T(a, b, 0.72), (w * s, d * s, 1.4 * s), cb, yaw)
    K.bev(B.build(), 0.03)
    G = K.SB("mg_boxin")
    for i, (a, b, r) in enumerate(((-0.35, 0.1, 0.42), (0.35, 0.15, 0.4), (0.0, -0.3, 0.44))):
        W.ball(G, T(a, b, 1.3), r * s, r * s, r * s * 0.8, M("mg_pen%d" % ((i + k) % 5), PEN[(i + k) % 5], 0.9, spec=0.06), 26, 14)
    G.build()


# ------------------------------------------------------------------ 방
def hall(m, mood, y0, y1, cut_y):
    """바닥, 천장과 들보, 옆벽과 높은 창. y0 뒷벽, y1 카메라 뒤 끝."""
    ln, cy = y1 - y0, (y0 + y1) / 2
    B = K.Batch("mg_floor")
    B.box((0.0, cy, -0.5), (2 * X + 2.0, ln + 2.0, 1.0), m["floor"])
    B.build()
    B = K.Batch("mg_ceil")
    B.box((0.0, cy, CEIL + 0.4), (2 * X + 2.0, ln + 2.0, 0.8), m["ceil"])
    B.build(shadows=False)
    for y in BEAMS:
        if y > y1:
            continue
        still(K.rbox("mg_beam", (0.0, y, (BEAM + CEIL) / 2 + 0.1), (2 * X + 0.6, 1.2, CEIL - BEAM + 0.2), m["beam"], bevel=0.12))
        B = K.Batch("mg_brace")                                                                    # 벽에서 들보로 휘어 오르는 굵은 버팀목
        for s in (-1, 1):
            pt = lambda r, k: (s * (X - 5.4 + r * math.cos(math.pi / 2 * k / 14)), BEAM - 5.6 + r * math.sin(math.pi / 2 * k / 14) * 1.03)     # noqa: E731,B023
            a, b = [pt(5.75, k) for k in range(15)], [pt(4.95, k) for k in range(15)]
            r = [[(p[0], y - 0.42, p[1]), (p[0], y + 0.42, p[1]), (q[0], y + 0.42, q[1]), (q[0], y - 0.42, q[1])] for p, q in zip(a, b)]
            W.loft(B, r if s > 0 else [g[::-1] for g in r], m["beam2"])
        B.build(shadows=False)
        for s in (-1, 1):
            with K.cut((s * X, 0.0, 0.0), (-s, 0.0, 0.0)):
                still(K.rbox("mg_post", (s * (X - 0.12), y, 7.8), (0.76, 1.1, 15.4), m["beam"], bevel=0.12))
    holes = [(y, 4.6, 8.6, 17.2, True) for y in WINS if y0 + 3 < y < y1 - 3]
    for s in (-1, 1):
        with K.cut((s * X, 0.0, 0.0), (-s, 0.0, 0.0)):
            wall("mg_side", "y", s * X, -s, y0 - 1.0, y1 + 1.0, 44.0 if s > 0 else CEIL + 0.3, holes, m["wall"], 1.0, shadows=s > 0)
            B = K.Batch("mg_wfr")
            for y, w, za, zb, _ in holes:
                frame(B, "y", s * X, -s, y, w, za, zb, m["white"], m["trim"])
            B.build(shadows=False)
            B = K.Batch("mg_wains")                                                               # 아래 초록 벽판
            B.box((s * (X - 0.02), cy, 1.95), (0.3, ln, 4.3), m["green"])
            B.box((s * (X - 0.08), cy, 4.2), (0.44, ln, 0.4), m["trim"])
            B.box((s * (X - 0.08), cy, 0.25), (0.44, ln, 0.7), m["trim"])
            B.build(shadows=False)
    return holes


def lighting(mood, ys=(3.0, 17.0)):
    md = MOOD[mood]
    K.front_fill(*md["fill"])
    S.sun(md["fill"][1] * 0.6, 14.0, 180.0, md["fill"][0], 20.0, False).name = "mg_backfill"
    for y in ys:
        a = K.area((0.0, y, 18.5), md["top"][0], md["top"][1], size=12.0)
        a.data.specular_factor = 0.2
    S.sun(md["key"][1], 50.0, 26.0, md["key"][0], 4.0, True).name = "mg_key"
    if md["sun"]:
        c, e, el = md["sun"]
        S.sun(e, el, -84.0, c, 1.2, True).name = "mg_winsun"
