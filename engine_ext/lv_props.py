# -*- coding: utf-8 -*-
"""32편 "레벨이 거꾸로 내려가는 용사" 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 게임·애니·만화·상표의 인물, 화면 표시, 무기, 로고를 닮지 않은 창작 소품. 숫자 모양도 직접 만듦 (글꼴 안 씀).

kw_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (lv_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay 또는 shift_keys(root, n).

반짝임(z-fighting) 방지: 겹치는 부품은 0.04 이상 띄우거나 둥근 면으로 만든다. 가는 선·촘촘한 무늬·반투명 재질 없음. 사라짐은 크기 0.
"""
import math
import random

import dr_props as D
import game_props as G
import gp_props as P
import tw_props as T
import yg_props as Y

_tube, _plate, _prism, _round_rect, _lathe, _mesh = G._tube, G._plate, G._prism, G._round_rect, G._lathe, G._mesh
_keys, _pivot = T._keys, T._pivot
_cyc, _sin, _ease, _spark_shape = D._cyc, D._sin, P._ease, P._spark_shape
_curve, _stube, _ring, _blob, _crisp, _bevel, _ramp, _paint, _polar = Y._curve, Y._stube, Y._ring, Y._blob, Y._crisp, Y._bevel, Y._ramp, Y._paint, Y._polar
shift_keys = T.shift_keys
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
WHITE, IVORY, CRIMSON = "#ffffff", "#f2f0ea", "#c23b4a"
GOLD, GOLD_HI, GOLD_DK = "#f0b93a", "#ffd36a", "#c08a24"
LIGHT, LIGHT_HI = "#ffd36a", "#fff1b8"                        # 레벨 불빛
NAVY, NAVY_DK = "#26305c", "#1a2144"
MAOU, MAOU_LT, FIRE, FIRE_HI = "#35283f", "#54425f", "#f0643c", "#ffb066"
WOOD, WOOD_LT, WOOD_DK = "#8a5a34", "#b98550", "#5e3a22"
STEEL, STEEL_LT, STEEL_DK = "#b9c2cc", "#e6ebf0", "#7e8792"


# ================================================================== 레벨 숫자판
def _arc(cx, cz, rx, rz, a0, a1, n=20):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# 획의 가운데 선 (높이 1, 오른쪽이 +). 값 = (너비, [획])
_DIGIT = {
    "0": (0.67, [_arc(0, 0.5, 0.215, 0.382, 0, 360, 40)]),
    "1": (0.44, [[(-0.10, 0.72), (0.05, 0.875), (0.05, 0.125)]]),
    "2": (0.64, [_arc(0, 0.675, 0.195, 0.20, 165, -30, 20) + [(-0.19, 0.125), (0.20, 0.125)]]),
    "3": (0.64, [_arc(-0.01, 0.69, 0.185, 0.185, 150, -80, 20), _arc(-0.01, 0.325, 0.205, 0.20, 80, -150, 20)]),
    "5": (0.64, [[(0.17, 0.875), (-0.15, 0.875), (-0.175, 0.54)], [(-0.175, 0.54)] + _arc(-0.01, 0.355, 0.205, 0.23, 125, -145, 24)]),
    "8": (0.66, [_arc(0, 0.69, 0.175, 0.19, 0, 360, 32), _arc(0, 0.315, 0.215, 0.197, 0, 360, 36)]),
    "9": (0.66, [_arc(0, 0.64, 0.20, 0.235, 0, 360, 36), _curve([(0.20, 0.64), (0.195, 0.44), (0.12, 0.235), (-0.05, 0.125)], 6)]),
}
_STROKE = 0.118                                               # 획 굵기의 반 (높이 1 기준)


def _digit(k, ch, H, col, emit, dep=0.8):
    """도톰하고 둥근 숫자 한 자 (원점 = 아래 가운데, 앞에서 볼 때 바로 읽힘: 화면 오른쪽 = -x)."""
    r = _STROKE
    B = []
    for st in _DIGIT[ch][1]:
        for (x0, z0), (x1, z1) in zip(st, st[1:]):
            n = max(1, int(math.hypot(x1 - x0, z1 - z0) / 0.02))
            B += [(-(x0 + (x1 - x0) * i / n), 0.0, z0 + (z1 - z0) * i / n) for i in range(n)]
        B.append((-st[-1][0], 0.0, st[-1][1]))
    return _blob(k, [(x * H, 0, z * H, r * H, dep * r * H, r * H) for x, _, z in B], col, voxel=0.02 * H, smooth=9, rough=0.42, emit=emit)


def _number(k, txt, H, col, emit, cx=0.0, y=0.0, z=0.0, gap=0.03, squash=1.0):
    """숫자 여러 자를 가운데 맞춤으로 늘어놓음."""
    W = [_DIGIT[c][0] * H for c in txt]
    tot = sum(W) + gap * H * (len(txt) - 1)
    x = tot / 2                                               # 화면 왼쪽(+x)부터
    for c, w in zip(txt, W):
        _pivot(k, "d" + c, (cx + (x - w / 2) * squash, y, z), lambda kk, c=c: _digit(kk, c, H, col, emit)).scale = (squash, 1, 1)
        x -= w + gap * H
    return tot * squash


def _loop(k, pts, r, col, sides=14, rough=0.4, emit=0.0, flat=1.0):
    """xz 면의 닫힌 곡선을 따라가는 둥근 테 (이음매 없음)."""
    n = len(pts)
    V, F = [], []
    for i in range(n):
        (xa, za), (xb, zb) = pts[i - 1], pts[(i + 1) % n]
        L = math.hypot(xb - xa, zb - za)
        nx, nz = (zb - za) / L, -(xb - xa) / L
        for s in range(sides):
            a = TAU * s / sides
            V.append((pts[i][0] + r * math.cos(a) * nx, flat * r * math.sin(a), pts[i][1] + r * math.cos(a) * nz))
    F = [(i * sides + s, i * sides + (s + 1) % sides, ((i + 1) % n) * sides + (s + 1) % sides, ((i + 1) % n) * sides + s) for i in range(n) for s in range(sides)]
    return _mesh(k, V, F, col, rough, emit)


def _star(k, R, col, th=0.32, rough=0.4, emit=0.0):
    """통통한 다섯 갈래 별 (양면, 원점 = 가운데)."""
    n = 100
    O = []
    for i in range(n):
        t = TAU * i / n
        c = math.cos(5 * (t - math.pi / 2))
        q = R * (0.76 + 0.20 * c + 0.04 * c * c)
        O.append((q * math.cos(t), q * math.sin(t)))
    V, F = [], []
    rows = [(1.0, 0.0), (0.97, 0.45), (0.86, 0.78), (0.6, 0.95), (0.3, 1.0)]
    for sg in (1, -1):
        o = len(V)
        for q, y in rows:
            V += [(x * q, sg * y * th * R, z * q) for x, z in O]
        V.append((0, sg * 1.0 * th * R, 0))
        for j in range(len(rows) - 1):
            F += [(o + j * n + i, o + j * n + (i + 1) % n, o + (j + 1) * n + (i + 1) % n, o + (j + 1) * n + i) for i in range(n)]
        F += [(o + 4 * n + i, o + 4 * n + (i + 1) % n, o + 5 * n) for i in range(n)]
    ob = _mesh(k, V, F, col, rough, emit)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


HERO_C = dict(plate=NAVY, rim=GOLD, num="#ffc845", star="#ffc845", e=0.22)
MAOU_C = dict(plate="#2d2038", rim="#d9532f", num="#ff7a48", star="#ff7a48", e=0.3)
TAG_W, TAG_H, TAG_T = 2.6, 1.4, 0.2                          # 판 폭, 높이, 두께
TAG_CZ = TAG_H / 2


def _tag_plate(k, C, W=TAG_W, H=TAG_H, star=True):
    """둥근 판과 금 테두리, 위에 작은 별 (원점 = 판 가운데)."""
    r = 0.07
    O = _round_rect(W - 2 * r, H - 2 * r, (H - 2 * r) * 0.46, 14)
    _prism(k, O, TAG_T, C["plate"], "xz", 0, rough=0.55, emit=0.10)
    _loop(k, O, 0.105, C["rim"], rough=0.35, emit=0.15, flat=1.45)
    if star:
        _pivot(k, "star", (0, 0, H / 2 + 0.03), lambda kk: _star(kk, 0.24, C["star"], 0.75, emit=C["e"]))


def _tag_num(k, txt, C, back=False, H=0.95):
    """판 앞면(또는 뒷면)에 숫자."""
    if len(txt) == 3:
        H, sq = 0.92, 1.0
    else:
        sq = 1.0
    p = _pivot(k, "num", (0, 0, 0), lambda kk: _number(kk, txt, H, C["num"], C["e"], 0.0, TAG_T / 2 + 0.035, -H / 2, squash=sq), rot=(0, 0, 180 if back else 0))
    return p


def _tag(txt, C=HERO_C):
    def f(k):
        _pivot(k, "tag", (0, 0, TAG_CZ), lambda kk: (_tag_plate(kk, C), _tag_num(kk, txt, C)))
    f.__doc__ = "레벨 숫자판 %s (폭 2.6, 높이 1.4 + 별, 원점 = 판 아래 가운데, 앞 +y)." % txt
    return f


def _tag_drop(a, b):
    def f(k):
        C = HERO_C
        p = _pivot(k, "tag", (0, 0, TAG_CZ), lambda kk: (_tag_plate(kk, C), _tag_num(kk, a, C), _tag_num(kk, b, C, back=True)))
        #        프레임, 기울기(도), 돌기(도), 높이
        K = [(1, 0, 0, 0), (2, 7, 0, 0.04), (3, -9, 0, -0.02), (4, 10, 4, 0.04), (5, -8, -6, 0.0), (6, 3, 10, 0.10), (7, 0, 42, 0.18), (8, 0, 90, 0.16), (9, 0, 138, 0.02),
             (10, 0, 170, -0.16), (11, -3, 189, -0.24), (12, 2, 187, -0.16), (13, 2, 179, -0.05), (14, -1, 176, 0.01), (15, 0, 179, 0.01), (16, 0, 180, 0)]
        _keys(p, "rotation_euler", [(f_, (0, t, y)) for f_, t, y, z in K], "LINEAR", deg=True)
        _keys(p, "location", [(f_, (0, 0, TAG_CZ + z)) for f_, t, y, z in K], "LINEAR")
    f.__doc__ = "숫자판이 덜컥 흔들리다 뒤집히며 %s -> %s (1 -> 16, 7~10 에서 바뀜)." % (a, b)
    return f


def _pops(k, f0, n=9, R0=1.0, R1=2.3, rz=0.62, f1=None, size=0.24, cols=(LIGHT_HI, LIGHT), y=0.25):
    """둘레로 튀는 반짝 별 (f0 부터 9 프레임, 그 밖에는 크기 0)."""
    for i in range(n):
        a = TAU * (i + 0.5) / n
        p = _pivot(k, "spark_%d" % i, (0, y, 0), lambda kk, i=i: _spark_shape(kk, size * (1.0 if i % 2 else 1.35), cols[i % 2], 1.2, th=0.22))
        L, S = [], []
        for f in range(f0, f0 + 11):
            t = (f - f0) / 10.0
            q = R0 + (R1 - R0) * (1 - (1 - t) ** 2.4)
            L.append((f, (q * math.cos(a), y, q * rz * math.sin(a))))
            w = _ease(t / 0.22) * (1 - _ease((t - 0.45) / 0.55))
            S.append((f, (w,) * 3))
        if f0 > 1:
            S.insert(0, (1, (0, 0, 0)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")


def lv_tag_up1(k):
    """숫자판이 튀어 오르며 0 -> 1, 반짝 (1 -> 16, 5~8 에서 바뀜)."""
    C = HERO_C

    def body(kk):
        _tag_plate(kk, C)
        _tag_num(kk, "0", C)
        _tag_num(kk, "1", C, back=True)
    p = _pivot(k, "tag", (0, 0, TAG_CZ), body)
    #    프레임, 돌기, 높이, 가로, 세로
    K = [(1, 0, 0, 1, 1), (2, 0, -0.06, 1.05, 0.93), (3, 0, -0.10, 1.09, 0.88), (4, -6, 0.12, 0.98, 1.04), (5, -45, 0.42, 0.96, 1.07), (6, -95, 0.62, 0.98, 1.05), (7, -140, 0.70, 1.0, 1.02), (8, -172, 0.64, 1.02, 1.02),
         (9, -186, 0.46, 1.06, 1.06), (10, -185, 0.22, 1.09, 1.09), (11, -181, 0.02, 1.10, 1.02), (12, -178, -0.05, 1.08, 0.97), (13, -179, 0.02, 1.02, 1.02), (14, -180, 0.04, 1.0, 1.02), (15, -180, 0.01, 1, 1), (16, -180, 0, 1, 1)]
    _keys(p, "rotation_euler", [(q[0], (0, 0, q[1])) for q in K], "LINEAR", deg=True)
    _keys(p, "location", [(q[0], (0, 0, TAG_CZ + q[2])) for q in K], "LINEAR")
    _keys(p, "scale", [(q[0], (q[3], 1, q[4])) for q in K], "LINEAR")
    _pivot(k, "pops", (0, 0, TAG_CZ + 0.35), lambda kk: _pops(kk, 6, 10, 1.1, 2.4))


CLIMB = ("1", "10", "20", "30", "50", "80", "99")


def lv_tag_climb(k):
    """1 -> 10 -> 20 -> 30 -> 50 -> 80 -> 99 로 차르륵 넘어감 (1 -> 40, 바뀌는 프레임 6, 11, 16, 21, 26, 32, 마지막에 튀며 반짝)."""
    C = HERO_C
    MID = (6, 11, 16, 21, 26, 32)                             # 옆으로 선 순간 = 숫자가 바뀌는 때
    N = []

    def body(kk):
        _tag_plate(kk, C)
        for i, t in enumerate(CLIMB):
            N.append(_tag_num(kk, t, C, back=bool(i % 2)))
    p = _pivot(k, "tag", (0, 0, TAG_CZ), body)
    for i, ob in enumerate(N):                                # 뒷면에 있는 숫자는 앞면이 바뀐 뒤에 갈아 끼움
        a = 1 if i < 2 else MID[i - 1] - 3 + 1
        b = None if i >= len(CLIMB) - 1 else MID[i] + 1
        S = [(1, 1.0 if a == 1 else 0.0)] + ([(a, 1.0)] if a > 1 else []) + ([(b, 0.0)] if b else [])
        _keys(ob, "scale", [(f, (v,) * 3) for f, v in S], "CONSTANT")
    R = [(1, 0.0), (3, 0.0)]
    for i, m in enumerate(MID):
        R += [(m - 2, 180 * i + 8), (m - 1, 180 * i + 42), (m, 180 * i + 90), (m + 1, 180 * i + 138), (m + 2, 180 * i + 172)]
    e = 180 * len(MID)
    R = sorted({f: v for f, v in R}.items()) + [(35, e + 6), (36, e + 3), (37, e - 2), (38, e), (40, e)]
    _keys(p, "rotation_euler", [(f, (0, 0, -v)) for f, v in R], "LINEAR", deg=True)
    H = {f: 0.0 for f in (1, 3)}
    for i, m in enumerate(MID):
        H.update({m: 0.10 + 0.05 * i, m + 2: 0.03 + 0.03 * i})
    H.update({32: 0.45, 34: 0.42, 35: 0.28, 36: 0.08, 37: -0.05, 38: -0.02, 39: 0.02, 40: 0.0})
    _keys(p, "location", [(f, (0, 0, TAG_CZ + z)) for f, z in sorted(H.items())], "LINEAR")
    _keys(p, "scale", [(1, (1, 1, 1)), (32, (1, 1, 1)), (34, (1.12, 1, 1.12)), (36, (1.10, 1, 1.04)), (38, (1.0, 1, 1.03)), (40, (1, 1, 1))], "LINEAR")
    _pivot(k, "pops", (0, 0, TAG_CZ + 0.25), lambda kk: _pops(kk, 32, 12, 1.1, 2.6, f1=40))


SUM_W, SUM_H = 6.0, 2.1
SUM_NX, SUM_SX = 0.95, -1.95                                  # 숫자 가운데(화면 왼쪽), 빈 자리(화면 오른쪽)


def _sum_plate(k, C):
    _tag_plate(k, C, SUM_W, SUM_H, star=False)
    _pivot(k, "star", (0, 0, SUM_H / 2 - 0.02), lambda kk: _star(kk, 0.32, C["star"], 0.6, emit=C["e"]))
    _pivot(k, "slot", (SUM_SX, TAG_T / 2 + 0.03, 0), lambda kk: (_loop(kk, _arc(0, 0, 0.66, 0.66, 0, 360, 48)[:-1], 0.085, GOLD, emit=0.15),
                                                                 kk.cyl(0.64, 0.10, (0, 0, 0), NAVY_DK, rot=(90, 0, 0), sides=48, rough=0.8, bevel=0.0)))


def _orb(k, r, emit=1.0):
    """금빛 구슬 (가운데가 밝은 둥근 덩어리)."""
    ob = _polar(k, lambda *d: r, LIGHT, (0, 0, 0), 40, 20, 0.5, emit)
    return _paint(ob, lambda x, y, z: _ramp([(-0.4, "#ffb93e"), (0.45, LIGHT), (1.0, LIGHT_HI)], (0.75 * y + 0.35 * z) / r), rough=0.5, emit=emit)


def lv_tag_sum(k):
    """합친 레벨 판: '99' 와 빈 자리 하나 (폭 6, 높이 2.1 + 별, 원점 = 아래 가운데)."""
    C = HERO_C
    _pivot(k, "tag", (0, 0, SUM_H / 2), lambda kk: (_sum_plate(kk, C), _number(kk, "99", 1.62, C["num"], C["e"], SUM_NX, TAG_T / 2 + 0.05, -0.81)))


def lv_tag_sum100(k):
    """빈 자리에 빛이 쏙 들어가며 '99' -> '100' (1 -> 16, 5 에 채워지고 8 에 바뀜)."""
    C = HERO_C
    O = {}

    def body(kk):
        _sum_plate(kk, C)
        y = TAG_T / 2 + 0.05
        O["a"] = _pivot(kk, "n99", (SUM_NX, 0, 0), lambda q: _number(q, "99", 1.62, C["num"], C["e"], 0, y, -0.81))
        O["b"] = _pivot(kk, "n100", (SUM_NX, 0, 0), lambda q: _number(q, "100", 1.55, "#ffd766", 0.35, 0, y, -0.775))
        O["o"] = _pivot(kk, "orb", (SUM_SX, 0.30, 0), lambda q: _orb(q, 0.50))
    p = _pivot(k, "tag", (0, 0, SUM_H / 2), body)
    _keys(O["o"], "location", [(1, (SUM_SX - 0.5, 1.6, 2.0)), (2, (SUM_SX - 0.4, 1.45, 1.75)), (3, (SUM_SX - 0.22, 1.1, 1.15)), (4, (SUM_SX - 0.06, 0.65, 0.4)), (5, (SUM_SX, 0.30, 0))], "LINEAR")
    _keys(O["o"], "scale", [(1, (0, 0, 0)), (2, (0.7,) * 3), (4, (1,) * 3), (5, (1.3, 0.7, 1.3)), (6, (1.12, 0.9, 1.12)), (8, (0.97, 1, 0.97)), (10, (1,) * 3)], "LINEAR")
    _keys(O["a"], "scale", [(1, (1,) * 3), (5, (1,) * 3), (6, (1.06, 1, 1.0)), (7, (0.55, 1, 0.9)), (8, (0, 0, 0))], "LINEAR")
    _keys(O["b"], "scale", [(1, (0,) * 3), (7, (0,) * 3), (8, (0.6, 1, 0.9)), (9, (1.08, 1, 1.10)), (10, (1.14, 1, 1.16)), (12, (0.98, 1, 0.98)), (14, (1.01,) * 3), (16, (1,) * 3)], "LINEAR")
    _keys(p, "scale", [(1, (1,) * 3), (4, (1,) * 3), (5, (1.03, 1, 0.97)), (7, (0.98, 1, 1.02)), (9, (1.05, 1, 1.06)), (12, (0.99, 1, 0.99)), (14, (1,) * 3)], "LINEAR")
    _pivot(k, "pops", (0, 0, SUM_H / 2), lambda kk: _pops(kk, 8, 14, 2.6, 4.2, rz=0.5, size=0.34))


for _n in "0 1 2 10 20 30 50 51 80 81 98 99".split():
    globals()["lv_tag_" + _n] = _tag(_n)
lv_tag_100 = _tag("100", MAOU_C)
lv_tag_drop, lv_tag_drop80, lv_tag_drop50, lv_tag_drop1, lv_tag_drop0 = _tag_drop("99", "98"), _tag_drop("81", "80"), _tag_drop("51", "50"), _tag_drop("2", "1"), _tag_drop("1", "0")
TAGS = ["lv_tag_" + n for n in "0 1 2 10 20 30 50 51 80 81 98 99 100 drop drop80 drop50 drop1 drop0 up1 climb sum sum100".split()]


# ================================================================== 빛 재질과 도우미
def _glow(ob, core=LIGHT_HI, mid=LIGHT, edge="#ffad33", e=1.05, a=0.35, b=0.85):
    """스스로 빛나는 불투명 재질: 마주 보는 곳은 밝고 가장자리로 갈수록 금빛."""
    import bpy
    nm = "lv_glow_%s_%s_%s_%.2f_%.2f_%.2f" % (core, mid, edge, e, a, b)
    m = bpy.data.materials.get(nm)
    if m is None:
        m = bpy.data.materials.new(nm)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out, em = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission")
        lw, rp = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeValToRGB")
        lw.inputs["Blend"].default_value = 0.5
        rp.color_ramp.interpolation = "EASE"
        el = rp.color_ramp.elements
        el[0].position, el[0].color = 0.05, (*Y._rgb(core), 1)
        el[1].position, el[1].color = b, (*Y._rgb(edge), 1)
        q = el.new(a)
        q.color = (*Y._rgb(mid), 1)
        nt.links.new(lw.outputs["Facing"], rp.inputs["Fac"])
        nt.links.new(rp.outputs["Color"], em.inputs["Color"])
        em.inputs["Strength"].default_value = e
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    ob.data.materials.clear()
    ob.data.materials.append(m)
    return ob


def _ball(k, r, sc=(1, 1, 1), loc=(0, 0, 0), **kw):
    """빛 구슬."""
    ob = _polar(k, lambda *d: r, LIGHT, (0, 0, 0), 32, 16, 0.5, 1.0)
    ob.location, ob.scale = loc, sc
    return _glow(ob, **kw)


def _one(ob, f, last):
    """프레임 f 한 장에서만 보임."""
    S = ([(1, 0.0)] if f > 1 else []) + [(f, 1.0), (f + 1, 0.0)]
    _keys(ob, "scale", [(a, (v,) * 3) for a, v in S], "CONSTANT")


# ================================================================== 불빛
def lv_mote(k):
    """금빛 불빛 구슬 (폭 0.7) + 뒤(-y)로 짧은 꼬리 덩어리 셋 (24 반복, 원점 = 구슬 가운데, 나는 쪽 +y)."""
    p = _pivot(k, "mote", (0, 0, 0), lambda kk: _ball(kk, 0.35))
    _cyc(p, "scale", lambda u: (1 + 0.06 * _sin(u, 2),) * 3, 24)
    for i, (y, r) in enumerate(((-0.52, 0.22), (-0.88, 0.155), (-1.16, 0.10))):
        q = _pivot(k, "tail", (0, y, 0), lambda kk, r=r: _ball(kk, r, (1, 1.25, 1)))
        _cyc(q, "location", lambda u, y=y, i=i: ((0.05 + 0.04 * i) * _sin(u, 1, -0.16 * (i + 1)), y, 0.05 * (i + 1) * _sin(u, 1, 0.25 - 0.16 * (i + 1))), 24)


def lv_motes(k):
    """금빛 구슬 24개가 둥글게 떠오름 (폭 10, 높이 7.5, 48 반복, 원점 = 바닥 가운데)."""
    r = random.Random(5)
    PH = [(j + 0.5) / 24 for j in range(24)]
    r.shuffle(PH)
    for i in range(24):
        a, q, R = i * 2.39996, 4.7 * math.sqrt((i + 0.6) / 24), r.uniform(0.18, 0.34)
        ph = PH[i]
        p = _pivot(k, "mote", (0, 0, 0), lambda kk, R=R: _ball(kk, R))
        L, S = [], []
        for j in range(25):
            u = ((j % 24) / 24 + ph) % 1.0
            b = a + 1.1 * (u - 0.5)
            L.append((1 + 2 * j, (q * math.cos(b) + 0.25 * math.sin(TAU * u + i), q * math.sin(b), 0.3 + 7.0 * u)))
            s = _ease(min(1.0, u / 0.16, (1 - u) / 0.22))
            S.append((1 + 2 * j, (s,) * 3))
        # 맨 위에서 맨 아래로 돌아가는 동안은 크기 0 (앞뒤 한 칸)
        _keys(p, "location", L, "LINEAR", cyc=True)
        for j in range(25):
            u = ((j % 24) / 24 + ph) % 1.0
            if u < 1 / 24 or u > 23 / 24 - 1e-6:
                S[j] = (S[j][0], (0.0,) * 3)
        _keys(p, "scale", S, "LINEAR", cyc=True)


def lv_stream(k):
    """구슬 40개가 반지름 9 에서 가운데 (0, 0, 0) 로 소용돌이치며 모여듦 (1 -> 30, 마지막 구슬이 30 에 닿음)."""
    r = random.Random(8)
    A0 = [TAU * (j + r.uniform(-0.3, 0.3)) / 40 for j in range(40)]
    r.shuffle(A0)
    for i in range(40):
        a0, R = A0[i], r.uniform(0.24, 0.42)
        R0, y0 = 9.0 * r.uniform(0.86, 1.0), r.uniform(-2.2, 2.6)
        f0 = 1 + 13.0 * i / 39.0                              # 떠나는 때
        f1 = f0 + 16.0
        p = _pivot(k, "mote", (0, 0, 0), lambda kk, R=R: _ball(kk, R))
        q = _pivot(k, "tail", (0, 0, 0), lambda kk, R=R: _ball(kk, 0.6 * R))
        for ob, lag in ((p, 0.0), (q, 1.1)):
            L, S = [], []
            for f in range(1, 31):
                t = min(1.0, max(0.0, (f - lag - f0) / (f1 - f0)))
                e = t ** 1.9
                d, b = R0 * (1 - e), a0 + 3.6 * e
                L.append((f, (d * math.cos(b), y0 * (1 - e), 0.86 * d * math.sin(b))))
                s = _ease(min(1.0, t / 0.16)) * (1 - 0.45 * _ease((t - 0.6) / 0.4)) if t < 1 else 0.0
                S.append((f, (s,) * 3))
            _keys(ob, "location", L, "LINEAR")
            _keys(ob, "scale", S, "LINEAR")


def _pillar(k, R, H, lobes, amp, seed, **kw):
    """굵은 빛 기둥: 결이 비틀려 올라가는 한 덩어리 (위로 갈수록 살짝 퍼지다 둥글게 닫힘)."""
    n, m = 96, 60
    V, F = [], []
    for j in range(m + 1):
        v = j / m
        env = (1.20 - 0.32 * _ease(v / 0.14)) * (1 + 0.16 * math.sin(math.pi * min(1.0, v / 0.8))) * max(0.0, 1 - max(0.0, (v - 0.35) / 0.65) ** 2.6)
        for i in range(n):
            a = TAU * i / n
            rr = R * max(0.004, env) * (1 + amp * math.sin(lobes * a + 9.0 * v + seed))
            V.append((rr * math.cos(a), rr * math.sin(a), H * v))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]
    F += [tuple(range(n)), tuple(m * n + i for i in range(n))]
    return _glow(_mesh(k, V, F, LIGHT, 0.5, 1.0), **kw)


def lv_beam(k):
    """하늘로 솟는 굵은 금빛 기둥 (폭 3, 높이 16, 1 -> 10 솟은 뒤 48 반복으로 일렁임, 원점 = 바닥 가운데)."""
    def body(kk):
        p = _pivot(kk, "col", (0, 0, 0), lambda q: _pillar(q, 1.36, 16.0, 3, 0.13, 0.0, a=0.22, b=0.78))
        _cyc(p, "rotation_euler", lambda u: (0, 0, 0), 48)
        _keys(p, "rotation_euler", [(1 + 4 * j, (0, 0, 10.0 * j)) for j in range(13)], "LINEAR", deg=True)       # 120 도 = 결 하나: 이음매 없음
        from tw_props import _fcurves
        for fc in _fcurves(p):                                                                  # 끝없이 같은 빠르기로 돎
            fc.extrapolation = "LINEAR"
            for md in list(fc.modifiers):
                fc.modifiers.remove(md)
        for i in range(10):
            a, ph, R = i * 2.39996, (i * 0.618) % 1.0, 0.16 + 0.05 * (i % 3)
            s_ = _pivot(kk, "mote", (0, 0, 0), lambda q, R=R: _ball(q, R))
            L, S = [], []
            for j in range(25):
                u = ((j % 24) / 24 + ph) % 1.0
                b = a + 2.4 * u
                L.append((1 + 2 * j, ((2.0 + 0.3 * math.sin(i)) * math.cos(b), 1.9 * math.sin(b), 0.6 + 11 * u)))
                S.append((1 + 2 * j, ((0.0 if u < 1 / 24 or u > 23 / 24 - 1e-6 else _ease(min(1.0, u / 0.2, (1 - u) / 0.3))),) * 3))
            _keys(s_, "location", L, "LINEAR", cyc=True)
            _keys(s_, "scale", S, "LINEAR", cyc=True)
    g = _pivot(k, "grow", (0, 0, 0), body)
    Z = (0.02, 0.10, 0.26, 0.48, 0.70, 0.88, 0.99, 1.04, 1.02, 1.0)
    W = (0.25, 0.42, 0.60, 0.80, 0.98, 1.12, 1.16, 1.08, 1.02, 1.0)
    _keys(g, "scale", [(i + 1, (w, w, z)) for i, (z, w) in enumerate(zip(Z, W))], "LINEAR")


def _ray(k, L, w, **kw):
    """끝이 둥글게 뾰족한 굵은 광선 (원점에서 +z 로)."""
    pr = _curve([(0.0, 0.0), (0.45, 0.06), (0.85, 0.22), (1.0, 0.42), (0.78, 0.68), (0.36, 0.90), (0.0, 1.0)], 8)
    ob = _lathe(k, [(max(0.0, q) * w if 0 < i < len(pr) - 1 else 0.0, z * L) for i, (q, z) in enumerate(pr)], LIGHT, sides=28, rough=0.5, emit=1.0, scale=(1, 0.6, 1))
    return _glow(ob, **kw)


def lv_burst(k):
    """큰 빛 터짐 (1 -> 14, 15 부터 안 보임, 굵은 광선 12개, 폭 약 11, 원점 = 가운데)."""
    c = _pivot(k, "core", (0, 0, 0), lambda kk: _ball(kk, 1.5, (1, 0.8, 1), a=0.5, b=0.95))
    v = (0.35, 0.95, 1.35, 1.45, 1.38, 1.24, 1.08, 0.92, 0.76, 0.60, 0.44, 0.28, 0.14, 0.05, 0.0)
    _keys(c, "scale", [(i + 1, (q,) * 3) for i, q in enumerate(v)], "LINEAR")
    for i in range(12):
        L, w = (4.2, 3.0)[i % 2], (0.44, 0.34)[i % 2]
        p = _pivot(k, "ray", (0, 0, 0), lambda kk: _ray(kk, L, w, a=0.4, b=0.95), rot=(0, 30.0 * i + 6, 0))
        d = math.radians(30.0 * i + 6)
        A, S = [], []
        for f in range(1, 16):
            t = (f - 1) / 14.0
            o = 0.5 + 2.6 * (1 - (1 - t) ** 2)
            g = _ease(t / 0.20) * (1 - _ease((t - 0.42) / 0.58))
            A.append((f, (o * math.sin(d), 0, o * math.cos(d))))
            S.append((f, (0.5 * g + 0.6 * g * g, 0.5 * g + 0.6 * g * g, g)))
        _keys(p, "location", A, "LINEAR")
        _keys(p, "scale", S, "LINEAR")


def _spiky(k, R, n, inner, th, col, seed=1, emit=1.0, y=0.0):
    """통통한 타격 별 (앞뒤가 볼록한 한 덩어리)."""
    r = random.Random(seed)
    tip = [R * r.uniform(0.80, 1.0) for _ in range(n)]
    m = 14
    O = []
    for i in range(n * m):
        s = i / m
        a, b = int(s) % n, (int(s) + 1) % n
        t = s - int(s)
        q = abs(2 * t - 1)                                    # 끝 1, 골 0
        T_ = tip[a] if t < 0.5 else tip[b]
        O.append(((inner * R + (T_ - inner * R) * q ** 1.6), TAU * s / n))
    V = [(0, y + th, 0), (0, y - th, 0)]
    rows = ((0.35, 0.92), (0.7, 0.62), (1.0, 0.12))
    N = len(O)
    F = []
    for sg in (1, -1):
        o = len(V)
        for q, h in rows:
            V += [(q * p * math.sin(a), y + sg * h * th, q * p * math.cos(a)) for p, a in O]
        F += [(0 if sg > 0 else 1, o + i, o + (i + 1) % N) for i in range(N)]
        for j in range(2):
            F += [(o + j * N + i, o + j * N + (i + 1) % N, o + (j + 1) * N + (i + 1) % N, o + (j + 1) * N + i) for i in range(N)]
    A, B = 2 + 2 * N, 2 + 5 * N
    F += [(A + i, A + (i + 1) % N, B + (i + 1) % N, B + i) for i in range(N)]
    return _mesh(k, V, F, col, 0.5, emit)


def lv_hit(k):
    """타격 별 (1 -> 8, 9 부터 안 보임, 폭 4, 원점 = 가운데)."""
    for nm, fn, d in (("a", lambda kk: _spiky(kk, 2.0, 9, 0.50, 0.12, "#ff9a3a", 3), 0), ("b", lambda kk: _spiky(kk, 1.5, 9, 0.52, 0.12, LIGHT, 3, y=0.32), 0), ("c", lambda kk: _spiky(kk, 0.95, 9, 0.56, 0.12, "#fffbe8", 3, y=0.64), 1)):
        p = _pivot(k, "hit_" + nm, (0, 0, 0), fn)
        v = (0.35, 0.95, 1.12, 1.04, 0.98, 0.80, 0.52, 0.22, 0.0)
        _keys(p, "scale", [(i + 1, (q if not d or i > 0 else 0.0, 1 if q else 0, q if not d or i > 0 else 0.0)) for i, q in enumerate(v)], "LINEAR")
        _keys(p, "rotation_euler", [(1, (0, -10, 0)), (3, (0, 0, 0)), (9, (0, 5, 0))], "LINEAR", deg=True)
    for i in range(7):
        a = TAU * (i + 0.4) / 7
        p = _pivot(k, "bit", (0, 0.3, 0), lambda kk: _ball(kk, 0.17 + 0.05 * (i % 2)))
        L, S = [], []
        for f in range(1, 10):
            t = (f - 1) / 8.0
            q = 0.8 + 2.0 * (1 - (1 - t) ** 2)
            L.append((f, (q * math.cos(a), 0.3, q * math.sin(a))))
            S.append((f, (_ease(t / 0.2) * (1 - _ease((t - 0.4) / 0.6)),) * 3))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")


def lv_dust(k):
    """발밑에서 퍼지는 둥근 먼지 구름 (1 -> 16, 17 부터 안 보임, 폭 8, 원점 = 바닥 가운데)."""
    r = random.Random(11)
    for i in range(15):
        a = TAU * i / 15 + r.uniform(-0.12, 0.12)
        R = r.uniform(0.62, 0.95)
        c = ("#efe0c6", "#e2cfb0", "#f6ecd9")[i % 3]

        def puff(kk):
            b = [(0, 0, 0, R)] + [(0.62 * R * math.cos(TAU * j / 5 + i), 0.62 * R * math.sin(TAU * j / 5 + i), R * r.uniform(-0.1, 0.5), R * r.uniform(0.5, 0.7)) for j in range(5)]
            _blob(kk, b, c, voxel=0.09, smooth=4, rough=1.0, emit=0.08)
        p = _pivot(k, "dust_%d" % i, (0, 0, 0), puff)
        far, t0 = r.uniform(2.5, 3.25), r.uniform(0, 0.12)
        L, S = [], []
        for f in range(1, 18):
            t = min(1.0, (f - 1) / 15.0)
            e = 1 - (1 - t) ** 2.6
            q = 0.7 + (far - 0.7) * e
            w = 0.0 if t >= 1 else (0.3 + 0.75 * _ease(t / 0.3)) * (1 - _ease((t - 0.42 - t0) / (0.58 - t0)))
            L.append((f, (q * math.cos(a), q * math.sin(a), 0.55 * R * w + 0.15 + 0.9 * t * t)))
            S.append((f, (w,) * 3))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")


def _crescent(k, R, a0, a1, w, th, st, emit):
    """초승달 칼자국 한 장: 각도 a0 -> a1 (도), 가운데가 가장 굵은 도톰한 띠, 바깥이 밝고 안쪽으로 색이 번짐."""
    n, m = 72, 12
    V, F = [], []
    for i in range(n + 1):
        u = i / n
        a = math.radians(a0 + (a1 - a0) * u)
        g = max(0.0, math.sin(math.pi * u ** 0.8)) ** 0.8
        for j in range(m):
            b = TAU * j / m
            q = R - 0.5 * w * g + 0.5 * w * g * math.cos(b)
            V.append((-q * math.cos(a), max(0.002, th * g) * math.sin(b), q * math.sin(a)))
    F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n) for j in range(m)]
    ob = _mesh(k, V, F, WHITE, 0.5, emit)

    def fn(x, y, z):
        u = (math.degrees(math.atan2(z, -x)) - a0) / (a1 - a0)
        g = max(0.02, max(0.0, math.sin(math.pi * min(1.0, max(0.0, u)) ** 0.8)) ** 0.8)
        return _ramp(st, (R - math.hypot(x, z)) / (w * g))
    return _paint(ob, fn, rough=0.5, emit=emit)


def _slash(k, W, st, tilt=52.0, emit=0.55):
    """1 -> 8 로 휙 지나가는 칼자국 (한 프레임에 한 장씩, 9 부터 안 보임). 원점 = 호의 가운데."""
    R = W / 2
    #       시작 각, 끝 각, 굵기
    K = [(150, 172, 0.10), (95, 172, 0.20), (42, 170, 0.27), (10, 160, 0.29), (4, 138, 0.25), (2, 108, 0.20), (1, 72, 0.14), (0, 40, 0.08)]

    def body(kk):
        for i, (a, b, w) in enumerate(K):
            _one(_pivot(kk, "cut_%d" % i, (0, 0, 0), lambda q: _crescent(q, R, a, b, w * W, 0.035 * W, st, emit)), i + 1, 8)
    _pivot(k, "tilt", (0, 0, 0), body, rot=(0, tilt, 0))


def lv_slash(k):
    """큰 초승달 칼자국 (폭 9, 세로로 비스듬히, 1 -> 8, 원점 = 호의 가운데)."""
    _slash(k, 9.0, [(0.0, "#ffffff"), (0.40, "#e6ecff"), (1.0, "#7f98e0")])


def lv_slash_gold(k):
    """금빛 초승달 칼자국 (폭 14, 1 -> 8, 원점 = 호의 가운데)."""
    _slash(k, 14.0, [(0.0, "#fff3c4"), (0.35, "#ffd25a"), (1.0, "#f08a1c")])


# ================================================================== 검
def _bladegrid(k, z0, zt, wfn, th, colfn, nx=24, nz=80, rough=0.3, emit=0.0, y=0.0):
    """검날 한 덩어리. zt(u) = 자리 u(-1..1) 에서의 끝 높이, wfn(z, 옆) = 반폭. 가운데 마루와 날을 가진 단면."""
    V, F = [], []

    def tk(u):
        u = abs(u)
        return th * (min(1.0, (1 - u) / 0.42) ** 0.9 * 0.86 + 0.14 * max(0.0, 1 - u / 0.3))
    for sg in (1, -1):
        for j in range(nz + 1):
            for i in range(nx + 1):
                u = -1 + 2 * i / nx
                z = z0 + (zt(u) - z0) * j / nz
                w = max(0.003, wfn(z, 1 if u > 0 else -1))
                V.append((u * w, y + sg * max(0.0, tk(u)) * min(1.0, w / 0.16), z))
    N = nx + 1
    O = (nz + 1) * N
    for s in (0, 1):
        F += [(s * O + j * N + i, s * O + j * N + i + 1, s * O + (j + 1) * N + i + 1, s * O + (j + 1) * N + i) for j in range(nz) for i in range(nx)]
    for j in (0, nz):
        F += [(j * N + i, j * N + i + 1, O + j * N + i + 1, O + j * N + i) for i in range(nx)]
    ob = _mesh(k, V, F, WHITE, rough, emit)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    _crisp(ob, 50)
    return _paint(ob, colfn, rough=rough, emit=emit) if colfn else ob


S_GRIP, S_G, S_TIP = 0.62, 1.24, 3.6                         # 쥐는 높이, 날밑 높이, 끝


def _sw_w(z):
    """용사의 검 반폭: 허리가 살짝 잘록하고 끝은 둥글게 모임."""
    v = (z - S_G) / (S_TIP - S_G)
    w = 0.25 - 0.035 * math.sin(math.pi * min(1.0, v / 0.55)) + 0.02 * math.sin(math.pi * min(1.0, max(0.0, (v - 0.4) / 0.6)))
    return w * math.sqrt(max(0.0, 1 - max(0.0, (v - 0.76) / 0.24) ** 1.8))


def _wing(k, s, col, dk):
    """둥근 날개 모양 날밑 한쪽: 안에서 밖으로 작아지는 깃 셋이 한 덩어리."""
    B = []
    for a, L, r in ((8, 0.62, 0.115), (38, 0.50, 0.105), (72, 0.36, 0.095)):
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
        for i in range(15):
            t = i / 14
            B.append((s * (0.10 + L * t * c), 0.0, S_G - 0.02 + L * t * d + 0.10 * t * t, r * (0.75 + 0.45 * math.sin(math.pi * min(1, t * 0.8 + 0.1)))))
    ob = _blob(k, [(x, y, z, r, 1.05 * r, r) for x, y, z, r in B], col, voxel=0.022, smooth=5, rough=0.35, emit=0.0)
    return ob


def _hilt(k, old=False):
    """손잡이 (진홍 감개), 둥근 날개 날밑, 가운데 붉은 알, 둥근 머리."""
    g, gd = ("#b3a07a", "#8a7a5a") if old else (GOLD, GOLD_DK)
    _lathe(k, _curve([(0.0, 0.0), (0.12, 0.015), (0.17, 0.10), (0.12, 0.20), (0.09, 0.22)], 5) + [(0.0, 0.22)], g, sides=32, rough=0.35)
    pr = [(0.0, 0.16), (0.10, 0.16)]
    for i in range(5):                                        # 도톰한 감개 다섯 단
        z = 0.20 + 0.18 * i
        pr += _curve([(0.105, z), (0.135, z + 0.05), (0.135, z + 0.13), (0.105, z + 0.18)], 4)[(0 if i == 0 else 1):]
    pr += [(0.10, 1.14), (0.0, 1.14)]
    _lathe(k, pr, "#7d5a55" if old else CRIMSON, sides=32, rough=0.7)
    for s in (1, -1):
        _wing(k, s, g, gd)
    k.sphere(1.0, (0, 0, S_G), g, scale=(0.21, 0.19, 0.19), rough=0.35)
    k.sphere(1.0, (0, 0.15, S_G), "#8e5a5e" if old else "#e0405a", scale=(0.115, 0.10, 0.115), rough=0.25)
    k.sphere(1.0, (0, -0.15, S_G), "#8e5a5e" if old else "#e0405a", scale=(0.115, 0.10, 0.115), rough=0.25)


def _steel(old):
    if old:
        st = [(0.0, "#a9a69c"), (0.5, "#c3c0b6"), (1.0, "#8f8a80")]
        return lambda x, y, z: _ramp(st, 0.5 + 0.35 * Y._noise(2.2 * x, 0, 1.6 * z) + 0.15 * math.sin(5 * z))
    return lambda x, y, z: _ramp([(0.0, "#ffffff"), (0.55, "#f4f6fb"), (1.0, "#cfdaf0")], 1 - min(1.0, abs(x) / 0.12) if abs(x) < 0.12 else 0.0)


def _dents(z, s):
    """이 빠진 자리 (날이 안으로 들어간 정도)."""
    q = 0.0
    for z0, sd, d, h in ((1.95, 1, 0.075, 0.085), (2.62, -1, 0.10, 0.11), (3.02, 1, 0.06, 0.07), (2.18, -1, 0.045, 0.06)):
        if sd == s:
            q += d * max(0.0, 1 - ((z - z0) / h) ** 2) ** 1.2
    return q


def lv_sword(k):
    """용사의 검 (손 소품, 길이 3.6, 흰 날 + 금빛 둥근 날개 날밑, 원점 = 손잡이 끝, 날이 위, 넓은 면 ±y)."""
    _hilt(k)
    _bladegrid(k, S_G + 0.05, lambda u: S_TIP, lambda z, s: _sw_w(z), 0.075, _steel(False))


def lv_sword_old(k):
    """이가 빠지고 빛바랜 검 (손 소품, lv_sword 와 같은 자리와 크기)."""
    _hilt(k, True)
    _bladegrid(k, S_G + 0.05, lambda u: S_TIP - 0.05, lambda z, s: _sw_w(z) - _dents(z, s), 0.07, _steel(True), nx=28, nz=150, rough=0.6)


BRK = 2.36                                                    # 부러진 높이


def _break(u):
    q = [(-1.0, 0.16), (-0.55, -0.10), (-0.15, 0.14), (0.3, -0.06), (0.65, 0.20), (1.0, 0.06)]
    for (a, b), (c, d) in zip(q, q[1:]):
        if u <= c:
            return BRK + b + (d - b) * (u - a) / (c - a)
    return BRK


def lv_sword_broken(k):
    """반 토막 난 검 (손 소품, 길이 약 2.5, 끝이 들쭉날쭉)."""
    _hilt(k, True)
    _bladegrid(k, S_G + 0.05, _break, lambda z, s: _sw_w(z) - _dents(z, s), 0.07, _steel(True), nx=40, nz=70, rough=0.6)


def lv_sword_light(k):
    """반 토막에서 굵은 금빛 날이 뻗은 검 (손 소품, 빛 날 길이 5, 전체 약 7, 24 반복 일렁임)."""
    _hilt(k, True)
    _bladegrid(k, S_G + 0.05, lambda u: BRK - 0.02, lambda z, s: _sw_w(z) - _dents(z, s), 0.07, _steel(True), nx=28, nz=60, rough=0.6)
    n, m = 48, 72

    def blade(kk):
        V = []
        for j in range(m + 1):
            v = j / m
            w = (0.30 + 0.24 * _ease(v / 0.22)) * math.sqrt(max(0.0, 1 - max(0.0, (v - 0.42) / 0.58) ** 2.3)) * (1 + 0.05 * math.sin(11 * v))
            for i in range(n):
                a = TAU * i / n
                V.append((max(0.004, w) * math.cos(a), max(0.004, 0.52 * w) * math.sin(a), 5.0 * v))
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]
        F += [tuple(range(n)), tuple(m * n + i for i in range(n))]
        _glow(_mesh(kk, V, F, LIGHT, 0.5, 1.0), core="#fff6cc", mid="#ffd86e", edge="#ffa726", a=0.20, b=0.72)
    p = _pivot(k, "light", (0, 0, 2.02), blade)
    _cyc(p, "scale", lambda u: (1 + 0.06 * _sin(u, 2), 1 + 0.06 * _sin(u, 2), 1 + 0.018 * _sin(u, 2, 0.3)), 24)
    for i in range(6):                                        # 날을 따라 오르는 불빛
        ph, s = i / 6.0, 1 if i % 2 else -1
        q = _pivot(k, "mote", (0, 0, 0), lambda kk: _ball(kk, 0.11 + 0.03 * (i % 3)))
        L, S = [], []
        for j in range(25):
            u = ((j % 24) / 24 + ph) % 1.0
            L.append((1 + j, (s * (0.70 + 0.12 * math.sin(TAU * u + i)), 0.10 * math.cos(TAU * u), 2.2 + 4.2 * u)))
            S.append((1 + j, ((0.0 if u < 1 / 24 or u > 23 / 24 - 1e-6 else _ease(min(1.0, u / 0.25, (1 - u) / 0.35))),) * 3))
        _keys(q, "location", L, "LINEAR", cyc=True)
        _keys(q, "scale", S, "LINEAR", cyc=True)


def lv_msword(k):
    """마왕의 돌 대검 (손 소품, 길이 3.43 = 키 1.75 인물이 쥐면 6, 갈라진 틈의 굵은 주홍빛, 원점 = 손잡이 끝)."""
    n = 10
    G_ = 1.18
    r = random.Random(4)
    _lathe(k, _curve([(0.0, 0.0), (0.14, 0.02), (0.19, 0.11), (0.13, 0.21), (0.10, 0.23)], 5) + [(0.0, 0.23)], MAOU_LT, sides=28, rough=0.8)
    _lathe(k, [(0.0, 0.18), (0.115, 0.18), (0.125, 0.5), (0.115, 0.8), (0.125, 1.12), (0.0, 1.12)], "#2a2030", sides=28, rough=0.9)
    _bevel(k.box((1.10, 0.36, 0.26), (0, 0, G_), MAOU_LT, rough=0.85, bevel=0.0), 0.07)
    for s in (1, -1):
        _pivot(k, "horn", (s * 0.52, 0, G_), lambda kk: _lathe(kk, [(0.0, -0.08), (0.17, -0.06), (0.17, 0.05), (0.10, 0.22), (0.0, 0.34)], MAOU_LT, sides=20, rough=0.85), rot=(0, s * 42, 0))
    k.sphere(1.0, (0, 0.19, G_), FIRE, scale=(0.11, 0.07, 0.11), rough=0.4, emit=0.9)
    k.sphere(1.0, (0, -0.19, G_), FIRE, scale=(0.11, 0.07, 0.11), rough=0.4, emit=0.9)
    # 돌 날: 큼직하게 깎인 면
    E = [(1.30, 0.40), (1.75, 0.46), (2.10, 0.42), (2.55, 0.49), (2.95, 0.42), (3.22, 0.27), (3.43, 0.04)]
    E2 = [(1.30, 0.40), (1.60, 0.43), (2.00, 0.48), (2.35, 0.42), (2.80, 0.46), (3.15, 0.30), (3.43, 0.04)]
    V, F = [], []
    for (za, wa), (zb, wb) in zip(E, E2):
        V += [(wa, 0, za), (0.52 * wa, 0.15, za), (-0.52 * wb, 0.15, zb), (-wb, 0, zb), (-0.52 * wb, -0.15, zb), (0.52 * wa, -0.15, za)]
    for j in range(len(E) - 1):
        F += [(j * 6 + i, j * 6 + (i + 1) % 6, (j + 1) * 6 + (i + 1) % 6, (j + 1) * 6 + i) for i in range(6)]
    F += [tuple(range(6)), tuple((len(E) - 1) * 6 + i for i in range(6))]
    V = [(x, y * (0.35 if z > 3.4 else 1.0), z) for x, y, z in V]
    _bevel(_crisp(_mesh(k, V, F, MAOU, 0.9), 8), 0.025)
    for sg in (1, -1):                                        # 갈라진 틈의 주홍빛: 면에서 도톰하게 솟은 굵은 줄
        _stube(k, [(0.02, sg * 0.15, 1.42), (-0.10, sg * 0.155, 1.78), (0.09, sg * 0.155, 2.08), (-0.06, sg * 0.155, 2.46), (0.05, sg * 0.15, 2.86)], [0.03, 0.055, 0.06, 0.055, 0.02], FIRE, n=5, sides=14, rough=0.5, emit=0.95)
        _stube(k, [(0.09, sg * 0.15, 2.08), (0.20, sg * 0.15, 2.26)], [0.045, 0.015], FIRE, n=5, sides=12, rough=0.5, emit=0.95)


# ================================================================== 손 소품: 마을 사람들
def _bark(k, r, L, n=11, seed=2):
    """옆으로 누운 통나무 (x 방향, 원점 = 가운데): 굵은 껍질 결과 밝은 단면."""
    N, m = n * 12, 40
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, TAU) for _ in range(3)]

    def rr(a, u):
        w = abs(math.sin(n * (a + 0.10 * math.sin(2.2 * u + ph[0])) / 2)) ** 0.6
        return r * (0.90 + 0.10 * w) * (1 + 0.02 * math.sin(1.7 * u + ph[1]))
    V = []
    for j in range(m + 1):
        x = -L / 2 + L * j / m
        for i in range(N):
            a = TAU * i / N
            q = rr(a, x)
            V.append((x, q * math.cos(a), q * math.sin(a)))
    F = [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(m) for i in range(N)]
    F += [tuple(range(N)), tuple(m * N + i for i in range(N))]
    ob = _crisp(_mesh(k, V, F, WOOD, 0.9), 50)
    _paint(ob, lambda x, y, z: _ramp([(0.86, "#5b3a24"), (0.93, "#86583a"), (1.0, "#9c6b46")], math.hypot(y, z) / r), rough=0.9)
    for s in (1, -1):                                         # 단면: 나이테는 도톰한 고리 둘
        def end(kk):
            _lathe(kk, [(0, -0.02), (0.80 * r, -0.02), (0.80 * r, 0.05), (0.76 * r, 0.08), (0, 0.08)], "#e3bd88", sides=48, rough=0.8)
            for q in (0.28, 0.56):
                kk.torus(q * r, 0.09 * r, (0, 0, 0.08), "#bd8c58", seg=40, ring=10, rough=0.8)
        _pivot(k, "end", (s * L / 2, 0, 0), end, rot=(0, 90 * s, 0))


def lv_log(k):
    """통나무 (손 소품, 길이 5, 굵기 1.1, x 방향으로 누움, 원점 = 가운데). 팔을 머리 위로 뻗으면 손바닥 위에 비스듬히 얹힘 (머리와 닿지 않게 안쪽 끝이 앞으로 나옴)."""
    _bark(k, 0.55, 5.0)
    _pivot(k, "stub", (1.35, 0.0, 0.42), lambda kk: (kk.cyl(0.17, 0.5, (0, 0, 0.12), "#86583a", sides=24, rough=0.9, bevel=0.03), kk.cyl(0.125, 0.06, (0, 0, 0.39), "#e3bd88", sides=24, rough=0.8, bevel=0.02)), rot=(28, 20, 0))
    _pivot(k, "leaf", (1.62, -0.22, 0.86), lambda kk: Y._leaf3(kk, 0.55, 0.20, "#6db84a", 0.09), rot=(0, -35, 0))


def _haft(k, L, r, col=WOOD_LT, bend=0.05):
    _stube(k, [(0, 0, 0), (bend, 0, 0.33 * L), (-0.4 * bend, 0, 0.7 * L), (0, 0, L)], [1.25 * r, r, r, 1.05 * r], col, n=8, sides=24, rough=0.75)
    k.sphere(1.0, (0, 0, 0.05), col, scale=(1.35 * r, 1.35 * r, 1.0 * r), rough=0.75)


def lv_axe(k):
    """나무꾼 도끼 (손 소품, 길이 2.75, 날은 +x 쪽, 원점 = 자루 끝)."""
    _haft(k, 2.7, 0.10)
    O = [(-0.30, 2.16), (-0.30, 2.54), (0.12, 2.55), (0.42, 2.66)] + _arc(0.28, 2.31, 0.62, 0.52, 48, -58, 16) + [(0.42, 1.94), (0.12, 2.15)]
    V, F = [], []
    n = len(O)

    def th(x):
        return 0.17 if x < 0.15 else max(0.012, 0.17 - 0.158 * (x - 0.15) / 0.68)
    for s in (1, -1):
        V += [(x, s * th(x), z) for x, z in O]
    F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    ob = _mesh(k, V, F, "#ccd3db", 0.38)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    for _ in range(2):
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.12], cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(ob.data)
    bm.free()
    _crisp(ob, 35)
    _pivot(k, "band", (0, 0, 1.0), lambda kk: _ring(kk, [(0.09, -0.12), (0.145, -0.12), (0.165, -0.06), (0.165, 0.06), (0.145, 0.12), (0.09, 0.12)], CRIMSON, sides=28, rough=0.7))


def _loaf(k, L, r, cuts, col=("#c27a34", "#e6ab5c", "#f4cf8c")):
    """길쭉한 빵 (z 방향, 원점 = 아래 끝): 통통한 몸과 비스듬한 칼집."""
    n, m = 40, 60
    V = []
    for j in range(m + 1):
        v = j / m
        q = r * max(0.004, (1 - abs(2 * v - 1) ** 3.2) ** 0.55) * (1 + 0.035 * math.sin(TAU * cuts * v))
        for i in range(n):
            a = TAU * i / n
            V.append((q * math.cos(a), 0.86 * q * math.sin(a), L * v))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]
    F += [tuple(range(n)), tuple(m * n + i for i in range(n))]
    ob = _mesh(k, V, F, col[1], 0.75)
    _paint(ob, lambda x, y, z: _ramp([(0.0, col[0]), (0.6, col[1]), (1.0, col[1])], 0.5 + 0.4 * math.sin(2.6 * z / r * 0.35 + 3 * x)), rough=0.75)
    for sg in (1, -1):
        for i in range(cuts):
            z = L * (0.20 + 0.60 * i / max(1, cuts - 1))
            _pivot(k, "cut", (0, sg * 0.76 * r, z), lambda kk: kk.sphere(1.0, (0, 0, 0), col[2], scale=(0.66 * r, 0.17 * r, 0.22 * r), rough=0.85), rot=(0, 28 * sg, 0))


def lv_bread(k):
    """긴 빵 (손 소품, 길이 2.4, 원점 = 아래 끝, 주먹으로 쥠)."""
    _loaf(k, 2.4, 0.29, 4)


def lv_tray(k):
    """둥근 빵 여섯 개를 담은 나무 쟁반 (손 소품, 폭 2.2, 원점 = 바닥, 손바닥 위에 얹힘)."""
    O = _round_rect(2.2, 1.5, 0.28, 6)
    _bevel(_prism(k, O, 0.12, WOOD_LT, "xy", 0.06, rough=0.75), 0.03)
    m, sides = len(O), 12
    V = []
    for i in range(m):
        (xa, ya), (xb, yb) = O[i - 1], O[(i + 1) % m]
        d = math.hypot(xb - xa, yb - ya)
        nx, ny = (yb - ya) / d, -(xb - xa) / d
        for s in range(sides):
            a = TAU * s / sides
            V.append((O[i][0] + 0.075 * math.cos(a) * nx, O[i][1] + 0.075 * math.cos(a) * ny, 0.17 + 0.13 * math.sin(a)))
    F = [(i * sides + s, i * sides + (s + 1) % sides, ((i + 1) % m) * sides + (s + 1) % sides, ((i + 1) % m) * sides + s) for i in range(m) for s in range(sides)]
    _mesh(k, V, F, WOOD, 0.7)
    for i in range(6):
        x, y = 0.66 * (i % 3 - 1), 0.33 * (1 if i < 3 else -1)

        def bun(kk):
            ob = _polar(kk, lambda dx, dy, dz: 0.31 * (1 + 0.02 * Y._noise(5 * dx, 5 * dy, 5 * dz)) / math.sqrt(dx * dx + dy * dy + (dz / 0.80) ** 2), "#e2a050", (0, 0, 0), 40, 24, 0.6)
            _paint(ob, lambda px, py, pz: _ramp([(-0.5, "#f3d39a"), (0.1, "#e2a050"), (1.0, "#b96c2c")], pz / 0.25), rough=0.55)
        _pivot(k, "bun", (x, y, 0.30), bun, rot=(0, 0, 60 * i))


def lv_rake(k):
    """나무 갈퀴 (손 소품, 길이 3.9, 굵은 이빨 다섯이 앞(+y)으로 굽음, 원점 = 자루 끝)."""
    _haft(k, 3.8, 0.095, "#c99a62", 0.03)
    _stube(k, [(-0.80, 0.0, 3.72), (-0.4, 0, 3.80), (0.4, 0, 3.80), (0.80, 0.0, 3.72)], 0.12, WOOD, n=8, sides=20, rough=0.75)
    for s in (1, -1):
        k.sphere(0.125, (s * 0.80, 0, 3.72), WOOD, rough=0.75)
    for i in range(5):
        x = 0.34 * (i - 2)
        _stube(k, [(x, 0.0, 3.78), (1.06 * x, 0.30, 3.80), (1.10 * x, 0.52, 3.66), (1.12 * x, 0.60, 3.40)], [0.085, 0.08, 0.072, 0.035], WOOD_LT, n=6, sides=16, rough=0.75)


def lv_pan(k):
    """방패처럼 든 큰 냄비 뚜껑 (손 소품, 지름 2.3, 볼록한 쪽과 꼭지가 앞 +y, 원점 = 뒷면 가운데)."""
    def lid(kk):
        _crisp(_lathe(kk, [(0.0, 0.0), (1.04, 0.0)] + _curve([(1.04, 0.0), (1.0, 0.10), (0.78, 0.24), (0.44, 0.34), (0.0, 0.38)], 6)[1:-1] + [(0.0, 0.38)], "#c7ced6", sides=72, rough=0.35), 50)
        _ring(kk, [(0.98, -0.06), (1.10, -0.06), (1.15, 0.0), (1.15, 0.09), (1.10, 0.15), (0.98, 0.15)], "#8f98a3", sides=72, rough=0.4, deg=60)
        kk.torus(0.62, 0.045, (0, 0, 0.292), "#a9b2bc", seg=64, ring=12, rough=0.4)
        _lathe(kk, _curve([(0.10, 0.34), (0.10, 0.46), (0.21, 0.55), (0.20, 0.68), (0.0, 0.72)], 5), CRIMSON, sides=32, rough=0.5)
    _pivot(k, "lid", (0, 0, 0), lid, rot=(-90, 0, 0))


# ================================================================== 세트 소품
DR_W, DR_S = 4.5, 8.5                                         # 문 한 짝 폭, 아치가 시작되는 높이 (꼭대기 13)


def _leafpoly(m, bot, inner, n=24):
    """문 한 짝의 외곽: 경첩 쪽이 x = 0, 맞닿는 쪽이 x = 4.5 (m 만큼 안으로 줄임)."""
    R = DR_W - m
    x1 = DR_W - inner
    P_ = [(m, bot), (x1, bot)]
    a1 = math.acos(max(-1.0, min(1.0, inner / R)))
    for i in range(n + 1):
        t = i / n
        b = a1 * (1 - t)                                      # a1 (맞닿는 쪽 위) -> 0 (경첩 쪽)
        P_.append((DR_W - R * math.cos(b), DR_S + R * math.sin(b)))
    return P_


def _doorleaf(k, s):
    """문 한 짝 (원점 = 경첩 아래, 가운데 쪽으로 뻗음). s = +1 이면 x = +4.5 에 달리는 짝."""
    def X(P_):
        return [(-s * x, z) for x, z in P_]
    _prism(k, X(_leafpoly(0.03, 0.03, 0.03)), 0.60, "#2c2136", "xz", 0, rough=0.85)
    _bevel(_prism(k, X(_leafpoly(0.45, 0.45, 0.45)), 0.84, "#46344f", "xz", 0, rough=0.85), 0.06)
    for z, h in ((1.55, 0.62), (4.75, 0.62), (7.95, 0.62)):   # 굵은 쇠 띠와 큰 못
        _bevel(k.box((4.10, 1.02, h), (-s * 2.26, 0, z), "#1f1927", rough=0.55, bevel=0.0), 0.06)
        for x in (0.75, 2.05, 3.35):
            for sg in (1, -1):
                k.sphere(1.0, (-s * x, sg * 0.51, z), "#8a6f9c", scale=(0.19, 0.13, 0.19), rough=0.45)
    for sg in (1, -1):
        # 맞닿는 쪽의 둥근 고리 손잡이와 주홍 알
        k.sphere(1.0, (-s * 3.72, sg * 0.50, 6.42), "#8a6f9c", scale=(0.30, 0.22, 0.30), rough=0.45)
        k.torus(0.46, 0.10, (-s * 3.72, sg * 0.66, 5.98), "#a58ab5", rot=(90, 0, 0), seg=48, ring=14, rough=0.4)
        # 갈라진 틈의 주홍빛 (굵은 선)
        _stube(k, [(-s * 1.2, sg * 0.42, 5.4), (-s * 1.62, sg * 0.425, 6.1), (-s * 1.30, sg * 0.425, 6.7), (-s * 1.75, sg * 0.42, 7.4)], [0.03, 0.10, 0.10, 0.03], FIRE, n=5, sides=14, rough=0.5, emit=0.9)
        _stube(k, [(-s * 2.4, sg * 0.42, 9.0), (-s * 2.05, sg * 0.425, 9.7), (-s * 2.5, sg * 0.425, 10.3), (-s * 2.30, sg * 0.42, 10.9)], [0.03, 0.10, 0.10, 0.03], FIRE, n=5, sides=14, rough=0.5, emit=0.9)
        _stube(k, [(-s * 2.75, sg * 0.42, 2.4), (-s * 2.35, sg * 0.425, 3.0), (-s * 2.7, sg * 0.425, 3.6), (-s * 2.45, sg * 0.42, 4.1)], [0.03, 0.10, 0.10, 0.03], FIRE, n=5, sides=14, rough=0.5, emit=0.9)


def _doors(k):
    return [_pivot(k, "leaf%d" % i, (s * DR_W, 0, 0), lambda kk, s=s: _doorleaf(kk, s)) for i, s in enumerate((1, -1))]


def lv_doors(k):
    """거대한 두 짝 아치문, 닫힘 (폭 9, 높이 13, 원점 = 문 아래 가운데)."""
    _doors(k)


def lv_doors_open(k):
    """두 짝 문이 방 안쪽(+y)으로 활짝 열림 (1 -> 20, 문틈에서 금빛이 새어 나옴)."""
    a = [0, 0.4, 1.2, 2.6, 5, 9, 15, 23, 33, 44, 55, 66, 76, 84.5, 91, 96, 99.5, 101.2, 101, 100]
    for p, s in zip(_doors(k), (1, -1)):
        _keys(p, "rotation_euler", [(i + 1, (0, 0, -s * v)) for i, v in enumerate(a)], "LINEAR", deg=True)

    def slit(kk):
        pr = _curve([(0.0, 0.0), (0.7, 0.03), (1.0, 0.25), (0.92, 0.6), (0.5, 0.9), (0.0, 1.0)], 8)
        _glow(_lathe(kk, [(max(0.0, q) if 0 < i < len(pr) - 1 else 0.0, 12.4 * z) for i, (q, z) in enumerate(pr)], LIGHT, sides=32, rough=0.5, emit=1.0, scale=(1, 0.3, 1)), core="#fffbe6", mid="#ffeaa6", edge=LIGHT)
    g = _pivot(k, "light", (0, -0.75, 0.2), slit)
    w = (0, 0.05, 0.10, 0.17, 0.28, 0.42, 0.52, 0.50, 0.38, 0.22, 0.08, 0.0)
    _keys(g, "scale", [(i + 1, (v, 1.0 if v else 0.0, min(1.0, 0.80 + 0.06 * i) if v else 0.0)) for i, v in enumerate(w)], "LINEAR")
    r = random.Random(3)
    for i in range(14):
        x, z, f0 = r.uniform(-2.4, 2.4), r.uniform(0.8, 9.5), 6 + (i * 5) % 7
        p = _pivot(k, "mote", (0, 0, 0), lambda kk: _ball(kk, 0.13 + 0.05 * (i % 3)))
        L, S = [], []
        for f in range(1, 27):
            t = min(1.0, max(0.0, (f - f0) / 13.0))
            L.append((f, (x * (0.25 + 0.9 * t), -0.4 + 6.0 * t ** 0.9, z + 0.8 * t)))
            S.append((f, ((_ease(min(1.0, t / 0.25, (1 - t) / 0.45)) if 0 < t < 1 else 0.0),) * 3))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")


def lv_sword_bits(k):
    """부러진 칼날 조각이 튀어 바닥에 떨어짐 (1 -> 12, 원점 = 바닥, 부러진 곳은 (0, 0, 3.4), 화면 오른쪽(-x)으로 1.9 쯤 날아감)."""
    def shard(kk):                                            # 원점 = 조각 가운데
        q = _pivot(kk, "s", (0, 0, -2.98), lambda q: _bladegrid(q, 2.36, lambda u: S_TIP - 0.05, lambda z, s: _sw_w(z) - _dents(z, s), 0.07, _steel(True), nx=28, nz=70, rough=0.6))
        return q

    def fly(p, x1, y1, z0, up, f1, rest, turn, h):
        n = f1 - 1
        L, Q = [], []
        for f in range(1, 14):
            t = min(1.0, (f - 1) / n)
            z = z0 + (h - z0) * t + 4 * up * t * (1 - t)
            if f > f1:                                        # 한 번 작게 튐
                b = min(1.0, (f - f1) / max(1, 13 - f1))
                z = h + 0.16 * math.sin(math.pi * b)
                L.append((f, (x1 * (1 + 0.08 * b), y1, z)))
                Q.append((f, tuple(a + 0.0 for a in rest)))
                continue
            L.append((f, (x1 * t, y1 * t, z)))
            Q.append((f, tuple(a - c * (1 - t) for a, c in zip(rest, turn))))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "rotation_euler", Q, "LINEAR", deg=True)
    fly(_pivot(k, "shard", (0, 0, 0), shard), -1.9, 0.9, 3.98, 1.5, 10, (90, 0, 68), (450, 0, 68), 0.08)
    for i, (x, y, up, f1) in enumerate(((0.9, 1.2, 1.0, 9), (-0.7, 1.5, 1.7, 11), (1.5, 0.5, 1.3, 10), (-1.2, -0.4, 0.8, 8))):
        def chip(kk, i=i):
            O = [(-0.15, -0.09), (0.04, -0.13), (0.17, 0.0), (0.05, 0.13), (-0.11, 0.08)]
            _bevel(_prism(kk, [(a * (1 + 0.15 * i % 2), b) for a, b in O], 0.09, "#c3c0b6", "xy", 0, rough=0.55), 0.02)
        fly(_pivot(k, "chip", (0, 0, 0), chip), x, y, 3.4, up, f1, (0, 0, 40 * i), (300 + 60 * i, 200, 90), 0.06)


def lv_table(k):
    """팔씨름 나무통 탁자 (지름 3.2, 윗면 z 2.0, 원점 = 바닥 가운데)."""
    n, N, m = 14, 14 * 10, 24
    V = []
    for j in range(m + 1):
        v = j / m
        R = 1.02 + 0.22 * math.sin(math.pi * v)
        for i in range(N):
            a = TAU * i / N
            q = R * (0.955 + 0.045 * abs(math.sin(n * a / 2)) ** 0.5)
            V.append((q * math.cos(a), q * math.sin(a), 1.80 * v))
    F = [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(m) for i in range(N)]
    F += [tuple(range(N)), tuple(m * N + i for i in range(N))]
    ob = _crisp(_mesh(k, V, F, WOOD, 0.8), 50)
    _paint(ob, lambda x, y, z: _ramp([(0.0, "#94603a"), (1.0, "#ad7546")], 0.5 + 0.5 * math.sin(math.floor(n * (math.atan2(y, x) / TAU + 1.0)) * 2.4)), rough=0.8)
    for z, R in ((0.34, 1.135), (1.46, 1.135)):
        _pivot(k, "hoop", (0, 0, z), lambda kk: _ring(kk, [(R - 0.06, -0.11), (R + 0.07, -0.11), (R + 0.10, -0.07), (R + 0.10, 0.07), (R + 0.07, 0.11), (R - 0.06, 0.11)], "#6f7782", sides=72, rough=0.45, deg=60))
    _crisp(_lathe(k, [(0, 1.78), (1.52, 1.78), (1.60, 1.83), (1.60, 1.95), (1.55, 2.0), (0, 2.0)], "#c79159", sides=72, rough=0.7), 50)


def _crown(k):
    """부러진 뿔 모양 돌 왕관 (원점 = 테 아래 가운데, 테 반지름 1.05, 높이 약 1.7)."""
    prof = [(0.84, 0.0), (1.02, 0.0), (1.10, 0.07), (1.14, 0.40), (1.10, 0.52), (0.92, 0.52), (0.88, 0.42)]
    n = 24                                                    # 돌을 깎은 듯 각진 테
    V = []
    r = random.Random(7)
    for i in range(n):
        a, w = TAU * i / n, r.uniform(0.97, 1.03)
        V += [(q * (w if j in (2, 3) else 1) * math.cos(a), q * (w if j in (2, 3) else 1) * math.sin(a), z) for j, (q, z) in enumerate(prof)]
    m = len(prof)
    F = [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)]
    _crisp(_mesh(k, V, F, MAOU_LT, 0.9), 14)
    H = [(90, 1.25, 1.0), (145, 0.85, 0.55), (200, 1.10, 1.0), (262, 0.70, 0.5), (325, 1.15, 1.0), (30, 0.80, 0.6)]     # 각도, 길이, 1 이면 온전하고 작으면 부러짐
    for a, L, cut in H:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        S, V = 9, []
        J = 9
        for j in range(J + 1):
            t = cut * j / J
            q = 0.25 * (1 - 0.93 * t)
            o = 0.99 + 0.42 * L * math.sin(1.5 * t)
            z = 0.40 + 1.15 * L * t
            for i in range(S):
                b = TAU * i / S
                e = 0.09 * math.sin(2.4 * i) if (j == J and cut < 1) else 0.0
                x_, y_ = o + q * math.cos(b), q * math.sin(b) * 1.05
                V.append((x_ * c - y_ * s, x_ * s + y_ * c, z + e))
        F = [(j * S + i, j * S + (i + 1) % S, (j + 1) * S + (i + 1) % S, (j + 1) * S + i) for j in range(J) for i in range(S)] + [tuple(range(S)), tuple(J * S + i for i in range(S))]
        _crisp(_mesh(k, V, F, "#6a5876" if cut == 1 else MAOU_LT, 0.9), 12)
    for a in (60, 118, 175, 232, 295, 355):                   # 테의 주홍 알
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.sphere(1.0, (1.11 * c, 1.11 * s, 0.25), FIRE, scale=(0.12, 0.12, 0.12), rough=0.4, emit=0.7)


def lv_crown_drop(k):
    """돌 왕관이 떨어져 데굴 구르다 멈춤 (1 -> 16, 원점 = 떨어지는 바닥, 화면 오른쪽(-x)으로 2.4 굴러가 넘어지며 똑바로 앉음, 멈춘 자리 (-2.4, -1.1))."""
    import numpy as np
    H = {}

    def tilt(kk):
        H["spin"] = _pivot(kk, "spin", (0, 0, 0), lambda q: _pivot(q, "c", (0, 0, -0.35), _crown))
    p = _pivot(k, "crown", (0, 0, 0), tilt)
    import bpy
    bpy.context.view_layer.update()
    inv = H["spin"].matrix_world.inverted()
    Q = np.array([tuple(inv @ (o.matrix_world @ v.co)) for o in H["spin"].children_recursive if o.type == "MESH" for v in o.data.vertices])
    #    프레임, 앞으로 눕기, 굴러간 각, x, 바닥에서 뜬 높이
    K = [(1, -10, 0, 0.0, 4.6), (2, -18, 0, 0.0, 4.0), (3, -32, 2, -0.03, 2.7), (4, -50, 8, -0.08, 0.0), (5, -64, 24, -0.32, 0.55), (6, -76, 44, -0.66, 0.62), (7, -82, 64, -1.02, 0.25), (8, -84, 84, -1.38, 0.0),
         (9, -82, 102, -1.70, 0.0), (10, -78, 117, -1.96, 0.0), (11, -68, 128, -2.16, 0.0), (12, -50, 135, -2.29, 0.0), (13, -24, 139, -2.36, 0.0), (14, 0, 140, -2.38, 0.0), (15, -6, 140, -2.38, 0.0), (16, 0, 140, -2.38, 0.0)]
    edge = lambda t: 1.02 * math.cos(math.radians(t)) + 0.35 * math.sin(math.radians(t))         # 바닥에 닿은 테두리의 앞뒤 자리: 그 점을 축으로 넘어짐
    L, R, S = [], [], []
    for f, t, a, x, h in K:
        ca, sa, ct, st = math.cos(math.radians(a)), math.sin(math.radians(a)), math.cos(math.radians(t)), math.sin(math.radians(t))
        y1 = Q[:, 0] * sa + Q[:, 1] * ca
        low = float((y1 * st + Q[:, 2] * ct).min())           # 가장 낮은 점이 바닥에 닿게
        L.append((f, (x, 0.0 if f < 8 else edge(-84) - edge(t), h - low + 0.015)))
        R.append((f, (t, 0, 0)))
        S.append((f, (0, 0, a)))
    _keys(p, "location", L, "LINEAR")
    _keys(p, "rotation_euler", R, "LINEAR", deg=True)
    _keys(H["spin"], "rotation_euler", S, "LINEAR", deg=True)


def lv_finish(k):
    """달리기 결승: 기둥 둘, 가슴 높이 끈, 위에 삼각 깃발 줄 (폭 9, 높이 5.4, 원점 = 바닥 가운데)."""
    for s in (1, -1):
        x = s * 4.2
        _crisp(_lathe(k, [(0, 0), (0.42, 0), (0.46, 0.08), (0.42, 0.24), (0.26, 0.32), (0, 0.32)], WOOD, center=(x, 0, 0), sides=40, rough=0.8), 50)
        for i in range(6):                                    # 두 색으로 도톰하게 감은 기둥
            z0 = 0.26 + 0.78 * i
            r = 0.165 if i % 2 else 0.215
            _crisp(_lathe(k, [(0, z0 - 0.05), (r - 0.03, z0 - 0.05), (r, z0 - 0.02), (r, z0 + 0.77), (r - 0.03, z0 + 0.80), (0, z0 + 0.80)], IVORY if i % 2 else CRIMSON, center=(x, 0, 0), sides=32, rough=0.6), 60)
        k.sphere(0.32, (x, 0, 5.12), GOLD, rough=0.4)
    n = 48

    def band(z, sag, h, th, col, y=0.0):
        V, F = [], []
        for i in range(n + 1):
            u = i / n
            x = -4.2 + 8.4 * u
            c = z - sag * 4 * u * (1 - u)
            yy = y + 0.05 * math.sin(3 * TAU * u)
            for b, d in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                V.append((x, yy + d * th / 2, c + b * h / 2))
        F = [(i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j) for i in range(n) for j in range(4)] + [(0, 1, 2, 3), (4 * n, 4 * n + 1, 4 * n + 2, 4 * n + 3)]
        _crisp(_mesh(k, V, F, col, 0.75), 40)
    band(2.65, 0.18, 0.40, 0.10, CRIMSON)
    P_ = [(-4.2 + 8.4 * i / 24, 0, 4.78 - 0.42 * 4 * (i / 24) * (1 - i / 24)) for i in range(25)]
    _tube(k, P_, 0.065, WOOD_DK, sides=14, rough=0.8)
    for i in range(7):
        u = (i + 0.5) / 7
        z = 4.78 - 0.42 * 4 * u * (1 - u)
        q = _pivot(k, "flag", (-4.2 + 8.4 * u, 0, z), lambda kk: _bevel(_prism(kk, [(-0.42, 0.05), (0.42, 0.05), (0.07, -0.86), (0.0, -0.90), (-0.07, -0.86)], 0.25, (GOLD, IVORY, CRIMSON, "#6db84a")[i % 4], "xz", 0, rough=0.75), 0.03), rot=(0, math.degrees(math.atan2(0.42 * 4 * (1 - 2 * u), 8.4)), 0))
        _cyc(q, "rotation_euler", lambda u_, i=i, a=math.degrees(math.atan2(0.42 * 4 * (1 - 2 * u), 8.4)): (9 * _sin(u_, 1, 0.13 * i), a, 0), 48, deg=True)


# ------------------------------------------------------------------ 목록
LIGHTS = "lv_mote lv_motes lv_stream lv_beam lv_burst lv_hit lv_dust lv_slash lv_slash_gold".split()
HANDS = "lv_sword lv_sword_old lv_sword_broken lv_sword_light lv_msword".split()
HANDS2 = "lv_log lv_axe lv_bread lv_tray lv_rake lv_pan".split()
SETS = "lv_doors lv_doors_open lv_sword_bits lv_table lv_crown_drop lv_finish".split()
NAMES = TAGS + LIGHTS + HANDS + HANDS2 + SETS
_NS_PART = ("spark_", "orb", "light", "mote")                                  # 빛은 그림자를 안 만듦


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
        for o in k.root.children_recursive:
            q, ns = o, name in _NOSHADOW
            while q is not None and not ns:
                ns = q.name.startswith(_NS_PART)
                q = q.parent
            if ns:
                o.visible_shadow = False
    b.__doc__ = fn.__doc__
    return b


_NOSHADOW = set(TAGS + LIGHTS)                                       # 숫자판 그림자가 얼굴·바닥에 지지 않게
BUILDERS = {n: _build(n) for n in NAMES}

_R90 = (-90.0, 0.0, 0.0)
SIZES = {n: dict(size=(2.6, 0.45, 1.62)) for n in TAGS}
SIZES.update({"lv_tag_sum": dict(size=(6.0, 0.5, 2.4)), "lv_tag_sum100": dict(size=(6.0, 0.5, 2.4))})
SIZES.update({
    "lv_mote": dict(size=(0.7, 1.6, 0.7)), "lv_motes": dict(size=(10.0, 10.0, 7.6)), "lv_stream": dict(size=(18.0, 5.0, 15.5)), "lv_beam": dict(size=(4.6, 4.6, 16.6)),
    "lv_burst": dict(size=(14.0, 2.6, 14.0)), "lv_hit": dict(size=(5.6, 0.9, 5.6)), "lv_dust": dict(size=(8.0, 8.0, 2.4)), "lv_slash": dict(size=(9.0, 0.7, 9.0)), "lv_slash_gold": dict(size=(14.0, 1.0, 14.0)),
    "lv_sword": dict(size=(1.5, 0.4, 3.6), hand=True, grip=(0.0, -0.62, -0.70), hold_rot=_R90),
    "lv_sword_old": dict(size=(1.5, 0.4, 3.55), hand=True, grip=(0.0, -0.62, -0.70), hold_rot=_R90),
    "lv_sword_broken": dict(size=(1.5, 0.4, 2.6), hand=True, grip=(0.0, -0.62, -0.70), hold_rot=_R90),
    "lv_sword_light": dict(size=(1.7, 0.6, 7.05), hand=True, grip=(0.0, -0.62, -0.70), hold_rot=_R90),
    "lv_msword": dict(size=(1.3, 0.5, 3.43), hand=True, grip=(0.0, -0.60, -0.70), hold_rot=_R90),
})
SIZES.update({
    "lv_log": dict(size=(5.0, 1.1, 1.1), hand=True, grip=(0.66, 0.46, -1.50), hold_rot=(-90.0, 0.0, 35.0)),
    "lv_axe": dict(size=(1.2, 0.4, 2.8), hand=True, grip=(0.0, -0.60, -0.70), hold_rot=_R90),
    "lv_bread": dict(size=(0.6, 0.5, 2.4), hand=True, grip=(0.0, -0.45, -0.70), hold_rot=_R90),
    "lv_tray": dict(size=(2.35, 1.65, 0.6), hand=True, grip=(0.0, 0.50, -0.95), hold_rot=_R90),
    "lv_rake": dict(size=(1.9, 0.8, 3.95), hand=True, grip=(0.0, -1.35, -0.70), hold_rot=_R90),
    "lv_pan": dict(size=(2.3, 0.8, 2.3), hand=True, grip=(0.0, 0.0, -1.06), hold_rot=_R90),
    "lv_doors": dict(size=(9.0, 1.6, 13.0)), "lv_doors_open": dict(size=(9.0, 9.2, 13.0)), "lv_sword_bits": dict(size=(4.4, 2.6, 5.5)), "lv_table": dict(size=(3.2, 3.2, 2.0)),
    "lv_crown_drop": dict(size=(5.0, 3.2, 6.4)), "lv_finish": dict(size=(9.1, 1.0, 5.45)),
})
