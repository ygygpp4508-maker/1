# -*- coding: utf-8 -*-
"""36편 "밤마다 한 명이 가짜로 바뀌는 대피소" 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 상표·작품의 디자인을 닮지 않은 창작 소품. 글자 없음 (숫자 모양도 직접 만듦, 글꼴 안 씀).

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (fk_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay.

반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 띄우거나 둥근 면으로. 가는 선·촘촘한 무늬·반투명 재질 없음. 사라짐은 크기 0.
통조림은 모든 소품이 _can 하나를 같이 쓴다 (모양·색이 어디서나 같음).
"""
import math
import random

import dr_props as D
import game_props as G
import gp_props as P
import tw_props as T
import yg_props as Y

_plate, _prism, _round_rect, _lathe, _mesh = G._plate, G._prism, G._round_rect, G._lathe, G._mesh
_keys, _pivot = T._keys, T._pivot
_cyc, _ease, _spark_shape = D._cyc, P._ease, P._spark_shape
_curve, _stube, _blob, _crisp, _bevel, _ramp, _paint, _polar, _steam, _noise = Y._curve, Y._stube, Y._blob, Y._crisp, Y._bevel, Y._ramp, Y._paint, Y._polar, Y._steam, Y._noise
shift_keys = T.shift_keys
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
WHITE, CREAM = "#ffffff", "#fff1d2"
CAN, CAN_DK = "#e8893a", "#c96d22"
STEEL, STEEL_DK = "#c3c9d0", "#959da8"
CONC, CONC_DK, CONC_IN = "#8f9aa8", "#6c7787", "#1b2230"
WOOD, WOOD_DK, WOOD_HI = "#b98452", "#8c5d36", "#d3a06c"
SNOW, SNOW_DK = "#f4f8ff", "#cfdcee"
ROPE = "#d8322f"
SKIN, SKIN_S = "#f3c6a5", "#f6cfb0"
TEAL, KNIT, FUR = "#2f7f86", "#d23c36", "#fbf0dc"
INK, RED = "#2b3550", "#d3402f"
GOLD = "#ffd257"
LEAF, LEAF_DK = "#6fb845", "#4a9135"


# ================================================================== 숫자 (직접 만든 둥근 획)
def _arc(cx, cz, rx, rz, a0, a1, n=20):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


_DIGIT = {                                                    # 높이 1, 오른쪽이 +. (너비, [획])
    "0": (0.67, [_arc(0, 0.5, 0.215, 0.382, 0, 360, 40)]),
    "1": (0.44, [[(-0.10, 0.72), (0.05, 0.875), (0.05, 0.125)]]),
    "8": (0.66, [_arc(0, 0.69, 0.175, 0.19, 0, 360, 32), _arc(0, 0.315, 0.215, 0.197, 0, 360, 36)]),
    "9": (0.66, [_arc(0, 0.64, 0.20, 0.235, 0, 360, 36), _curve([(0.20, 0.64), (0.195, 0.44), (0.12, 0.235), (-0.05, 0.125)], 6)]),
}


def _digit(k, ch, H, col):
    r, B = 0.118, []
    for st in _DIGIT[ch][1]:
        for (x0, z0), (x1, z1) in zip(st, st[1:]):
            n = max(1, int(math.hypot(x1 - x0, z1 - z0) / 0.02))
            B += [(-(x0 + (x1 - x0) * i / n), z0 + (z1 - z0) * i / n) for i in range(n)]
        B.append((-st[-1][0], st[-1][1]))
    return _blob(k, [(x * H, 0, z * H, r * H, 0.8 * r * H, r * H) for x, z in B], col, voxel=0.02 * H, smooth=9, rough=0.5)


def _number(k, txt, H, col, cx, y, z):
    """가운데 맞춤 숫자 (cx = 가운데 x, z = 아래)."""
    W = [_DIGIT[c][0] * H for c in txt]
    x = cx + sum(W) / 2
    for c, w in zip(txt, W):
        _pivot(k, "d" + c, (x - w / 2, y, z), lambda kk, c=c: _digit(kk, c, H, col))
        x -= w


# ================================================================== 통조림 (이 영상 어디서나 같은 모양)
CAN_R, CAN_H = 0.5, 1.12                                      # s = 1 일 때


def _dot(k, R, r, cz, col, t):
    """원통 앞면(+y)에 붙은 둥근 딱지 (겉면에서 t 만큼 도톰, 가장자리는 둥글게 파묻힘)."""
    n = 64
    rows = [(0.0, t), (0.35, t), (0.65, t), (0.88, t), (0.97, 0.72 * t), (1.0, -0.06 * R)]
    V, F = [(0.0, R + rows[0][1], cz)], []
    for q, h in rows[1:]:
        for i in range(n):
            x, z = q * r * math.cos(TAU * i / n), q * r * math.sin(TAU * i / n)
            a = x / R
            V.append(((R + h) * math.sin(a), (R + h) * math.cos(a), cz + z))
    for i in range(n):
        F.append((0, 1 + i, 1 + (i + 1) % n))
        for j in range(len(rows) - 2):
            a, b = 1 + j * n, 1 + (j + 1) * n
            F.append((a + i, b + i, b + (i + 1) % n, a + (i + 1) % n))
    return _mesh(k, V, F, col, 0.55)


def _can(k, s=1.0, lid=True, sides=64):
    """통통한 통조림: 은회색 통, 감빛 주황 넓은 띠, 크림색 동그라미 하나 (원점 = 바닥 가운데, 지름 1.06 s, 높이 1.12 s)."""
    R, H = CAN_R * s, CAN_H * s
    top = [(0.445 * s, H - 0.10 * s), (0.30 * s, H - 0.10 * s), (0.27 * s, H - 0.065 * s), (0.22 * s, H - 0.065 * s), (0.19 * s, H - 0.10 * s), (0, H - 0.10 * s)] if lid else [(0.445 * s, H - 0.24 * s), (0, H - 0.24 * s)]
    _crisp(_lathe(k, [(0, 0.05 * s), (0.44 * s, 0.05 * s), (0.47 * s, 0.0), (0.52 * s, 0.0), (0.535 * s, 0.03 * s), (0.535 * s, 0.075 * s), (0.47 * s, 0.12 * s), (0.47 * s, H - 0.12 * s), (0.535 * s, H - 0.075 * s), (0.535 * s, H - 0.03 * s), (0.515 * s, H), (0.465 * s, H)] + top, STEEL, sides=sides, rough=0.32), 35)
    _crisp(_lathe(k, [(0.44 * s, 0.17 * s), (R + 0.005 * s, 0.17 * s), (R + 0.022 * s, 0.195 * s), (R + 0.022 * s, H - 0.195 * s), (R + 0.005 * s, H - 0.17 * s), (0.44 * s, H - 0.17 * s)], CAN, sides=sides, rough=0.5), 35)
    _dot(k, R + 0.022 * s, 0.265 * s, H / 2, CREAM, 0.045 * s)


def _box_b(k, dim, loc, col, b=0.05, rough=0.7, rot=(0, 0, 0)):
    return _bevel(k.box(dim, loc, col, rot=rot, rough=rough, bevel=0.0), b)


# ================================================================== 클로즈업: 선반
PX, ROW, CS = 1.36, 1.95, 1.16                                # 칸 폭, 줄 높이, 통조림 크기


def _shelf(k, cols, rows, W=None):
    """찬 청회색 뒷판과 나무 선반 rows 줄 (원점 = 바닥 가운데). 줄 윗면 z 목록(위 -> 아래)을 돌려줌."""
    W = W or cols * PX + 0.30
    H = rows * ROW + 0.35
    _bevel(_plate(k, W + 0.5, H, 0.25, "#5d6b7e", 0, -1.05, H / 2, 0.12, 0.9), 0.05)
    for s in (1, -1):
        _box_b(k, (0.28, 1.75, H + 0.12), (s * (W / 2 + 0.26), -0.10, H / 2 + 0.06), WOOD_DK, 0.07)
    Z = []
    for j in range(rows):
        z = (rows - 1 - j) * ROW + 0.30
        _box_b(k, (W + 0.20, 1.66, 0.24), (0, -0.08, z - 0.12), WOOD, 0.06)
        Z.append(z)
    return Z


def _grid(n, cols, Z):
    """n 개를 화면 왼쪽 위부터 채움 -> [(x, z)]. 덜 찬 줄은 가운데로."""
    out = []
    for i in range(n):
        j, c = divmod(i, cols)
        m = min(cols, n - j * cols)
        out.append((((m - 1) / 2 - c) * PX, Z[j]))
    return out


def fk_shelf8(k):
    """선반 위 통조림 여덟 개 (4개씩 두 줄, 폭 6.2, 높이 4.3, 원점 = 바닥 가운데)."""
    for x, z in _grid(8, 4, _shelf(k, 4, 2)):
        _pivot(k, "can", (x, -0.02, z), lambda kk: _can(kk, CS))


BEAT = (2, 6, 10, 14, 18, 21, 25, 29, 33)                    # 효과음 fk_canrow 의 박자


def fk_shelf_go(k):
    """통조림 아홉 개(3개씩 세 줄)가 화면 왼쪽 위부터 하나씩 톡톡 사라짐 (2 6 10 14 18 21 25 29 33 프레임, 36 에 빈 선반. 폭 5.0, 높이 6.3)."""
    for i, (x, z) in enumerate(_grid(9, 3, _shelf(k, 3, 3))):
        p = _pivot(k, "can", (x, -0.02, z), lambda kk: _can(kk, CS))
        f = BEAT[i]                                           # 소리(fk_canrow)와 같은 때에 톡
        _keys(p, "location", [(1, (x, -0.02, z)), (f - 0.5, (x, -0.02, z)), (f + 1, (x, 0.08, z + 0.24)), (f + 3, (x, 0.12, z + 0.70))], "LINEAR")
        _keys(p, "scale", [(1, (1, 1, 1)), (f - 0.5, (1, 1, 1)), (f, (1.12, 1.12, 0.86)), (f + 1, (0.90, 0.90, 1.05)), (f + 2, (0.50,) * 3), (f + 3, (0,) * 3)], "LINEAR")


def fk_count15(k):
    """통조림 열다섯: 위 칸 여덟(4+4), 아래 칸 일곱(4+3). 2 6 10 14 18 21 25 프레임에 아래 일곱 개가 하나씩 앞으로 톡 나오며 뒤 동그라미가 밝게 빛남 (폭 6.2, 높이 8.9)."""
    W = 4 * PX + 0.30
    gap = 0.75                                                # 위 칸과 아래 칸 사이
    H = 4 * ROW + 0.35 + gap
    _bevel(_plate(k, W + 0.5, H, 0.25, "#46546a", 0, -1.35, H / 2, 0.12, 0.9), 0.05)
    for s in (1, -1):
        _box_b(k, (0.28, 2.05, H + 0.12), (s * (W / 2 + 0.26), -0.25, H / 2 + 0.06), WOOD_DK, 0.07)
    Z = [(3 - j) * ROW + 0.30 + (gap if j < 2 else 0) for j in range(4)]
    for z in Z:
        _box_b(k, (W + 0.20, 1.96, 0.24), (0, -0.23, z - 0.12), WOOD, 0.06)
    _box_b(k, (W + 0.20, 2.0, 0.42), (0, -0.20, Z[1] - 0.24 - gap / 2 + 0.02), CAN_DK, 0.10, 0.6)     # 두 칸을 가르는 굵은 띠
    for x, z in _grid(8, 4, Z[:2]):
        _pivot(k, "can", (x, -0.42, z), lambda kk: _can(kk, 1.0))
    for i, (x, z) in enumerate(_grid(7, 4, Z[2:])):
        f = BEAT[i] - 1                                       # 2 .. 25 에 톡, 32 에 끝
        d = _pivot(k, "glow", (x, -0.62, z + 0.86), lambda kk: _bevel(_plate(kk, 1.33, 1.60, 0.10, GOLD, 0, 0, 0, 0.64, 0.6, 0.45), 0.03))
        _keys(d, "scale", [(1, (0,) * 3), (f + 0.5, (0,) * 3), (f + 2, (0.8,) * 3), (f + 4, (1.06,) * 3), (f + 6, (1,) * 3)], "LINEAR")
        p = _pivot(k, "can", (x, -0.42, z), lambda kk: _can(kk, 1.0))
        _keys(p, "location", [(1, (x, -0.42, z)), (f + 0.5, (x, -0.42, z)), (f + 2, (x, -0.24, z + 0.16)), (f + 4, (x, 0.0, z + 0.14)), (f + 6, (x, 0.10, z)), (f + 7, (x, 0.10, z))], "LINEAR")
        _keys(p, "scale", [(1, (1, 1, 1)), (f + 0.5, (1, 1, 1)), (f + 3, (1.05,) * 3), (f + 6, (1.05, 1.05, 0.97)), (f + 7, (1.03,) * 3)], "LINEAR")


# ================================================================== 클로즈업: 손목의 끈
def _rr_ring(w, d, r, n=6):
    """둥근 네모 둘레 점들 (xy, 닫힘)."""
    P_ = _round_rect(w, d, r, n)
    return P_ + [P_[0]]


def _loop(k, pts, r, col, sides=16):
    """닫힌 고리 관 (이음매 없음)."""
    n = len(pts)
    V, F = [], []
    from mathutils import Vector
    Q = [Vector(p) for p in pts]
    for i in range(n):
        t = (Q[(i + 1) % n] - Q[i - 1]).normalized()
        u = (Vector((0, 0, 1)) - t * t.z).normalized()
        v = t.cross(u)
        for j in range(sides):
            a = TAU * j / sides
            V.append(tuple(Q[i] + (u * math.cos(a) + v * math.sin(a)) * r))
    for i in range(n):
        for j in range(sides):
            F.append((i * sides + j, i * sides + (j + 1) % sides, ((i + 1) % n) * sides + (j + 1) % sides, ((i + 1) % n) * sides + j))
    return _mesh(k, V, F, col, 0.75)


def _slab_v(k, w, d, z0, z1, r, col, rough=0.6, b=0.10):
    """세운 둥근 네모 기둥 (z0 ~ z1)."""
    return _bevel(_prism(k, _round_rect(w, d, r, 8), z1 - z0, col, "xy", (z0 + z1) / 2, rough), b)


def _arm(k, w, skin, sleeve, cuff, zc, zw, zt, thumb):
    """아래에서 올라온 팔 하나 (원점 = 팔 가운데 바닥, 폭 w). zc 소매 끝, zw 손목 가운데, zt 손끝. 손은 이 세계 인물처럼 둥근 네모."""
    d = 0.92 * w
    _slab_v(k, 1.22 * w, 1.22 * d, 0.0, zc - 0.10, 0.30 * w, sleeve, 0.9)
    _blob(k, [(x, y, zc, 0.20 * w) for x, y in _round_rect(1.10 * w, 1.10 * d, 0.32 * w, 5)] + [(x, y, zc, 0.20 * w) for t in (0.33, 0.66) for (x, y) in [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(_round_rect(1.10 * w, 1.10 * d, 0.32 * w, 5), _round_rect(1.10 * w, 1.10 * d, 0.32 * w, 5)[1:] + _round_rect(1.10 * w, 1.10 * d, 0.32 * w, 5)[:1])]], cuff, voxel=0.05 * w, smooth=5, rough=0.95)
    # 손: 통통한 손바닥 + 살짝 굽은 네 손가락 + 엄지 (한 덩어리로 이음)
    B, zp = [], zt - 0.88 * w                                 # zp = 손가락 뿌리
    for j in range(22):                                       # 손목 -> 손바닥
        z = zc - 0.25 + (zp - zc + 0.25) * j / 21
        q = 0.62 + 0.30 * _ease((z - zw - 0.05) / 0.75)
        for x in (-0.28, -0.21, -0.14, -0.07, 0.0, 0.07, 0.14, 0.21, 0.28):
            B.append((x * w * q / 0.62 * 0.78, 0, z, 0.21 * w * q / 0.62, 0.30 * w * (0.80 + 0.12 * q), 0.24 * w))
    for i, (x, h, a) in enumerate(((0.355, 0.62, 9), (0.120, 0.74, 3), (-0.118, 0.70, -3), (-0.350, 0.54, -10))):
        x, a = thumb * x, thumb * a                           # 검지가 엄지 쪽
        for j in range(18):
            u = j / 17.0
            L = h * w * u
            B.append((x * w + math.sin(math.radians(a)) * L, 0.02 * w + 0.26 * w * u * u, zp + 0.02 * w + L * (1 - 0.10 * u), 0.136 * w * (1 - 0.08 * u), 0.140 * w * (1 - 0.08 * u), 0.14 * w))
    for j in range(16):
        u = j / 15.0
        B.append((thumb * (0.30 + 0.40 * u) * w, (0.06 + 0.20 * u) * w, zp - 0.46 * w + 0.58 * w * u, 0.165 * w * (1 - 0.10 * u), 0.165 * w * (1 - 0.10 * u), 0.16 * w))
    _blob(k, B, skin, voxel=0.028 * w, smooth=10, rough=0.6)


RT = 0.125                                                    # 끈 굵기 (반지름)


def _wrists(k):
    """두 팔과 손목에 두 번씩 감긴 끈. 큰 손(화면 왼쪽)·작은 손(화면 오른쪽)."""
    _pivot(k, "big", (1.42, 0, 0), lambda kk: _arm(kk, 1.75, SKIN, TEAL, FUR, 2.05, 2.95, 5.35, 1), rot=(0, -5, 0))
    _pivot(k, "small", (-1.36, 0, 0), lambda kk: _arm(kk, 1.28, SKIN_S, KNIT, FUR, 2.25, 2.95, 4.70, -1), rot=(0, 5, 0))
    for cx, w, rot in ((1.42, 1.75, -5), (-1.36, 1.28, 5)):
        def r_(kk, w=w):
            for i, z in enumerate((2.84, 3.07)):
                O = _round_rect(0.80 * w + 1.5 * RT, 0.74 * w + 1.5 * RT, 0.30 * w, 8)
                _loop(kk, [(x, y, z + 0.05 * math.sin(math.atan2(y, x) + 2 * i)) for x, y in O], RT, ROPE)
        _pivot(k, "tie", (cx, 0, 0), r_, rot=(0, rot, 0))


KN = (0.18, 0.98, 2.88)                                       # 매듭 자리


def _cords(k):
    """두 손목에서 매듭까지 이어진 끈 (조금 늘어짐)."""
    for a in ([(0.60, 0.52, 3.02), (0.48, 0.80, 2.98), KN], [(0.62, 0.50, 2.80), (0.45, 0.76, 2.76), KN], [(-0.72, 0.38, 3.0), (-0.42, 0.72, 2.98), KN], [(-0.72, 0.38, 2.80), (-0.40, 0.72, 2.72), KN]):
        _stube(k, a, RT, ROPE, n=8, sides=16, rough=0.75)


def fk_wrist(k):
    """크고 작은 두 손목을 이은 빨간 끈, 대충 묶은 매듭 (폭 4.6, 높이 5.4, 원점 = 바닥 가운데)."""
    _wrists(k)
    _cords(k)
    x, y, z = KN
    _pivot(k, "knot", (x, y + 0.04, z), lambda kk: _stube(kk, [(0.22, 0.0, 0.16), (0.02, 0.16, 0.22), (-0.24, 0.08, 0.04), (-0.10, 0.14, -0.20), (0.18, 0.18, -0.10), (0.20, 0.20, 0.12), (-0.05, 0.24, 0.10), (-0.20, 0.12, -0.12)], 0.135, ROPE, n=8, sides=16, rough=0.75))
    _stube(k, [(x + 0.10, y + 0.16, z - 0.08), (x + 0.34, y + 0.26, z - 0.36), (x + 0.30, y + 0.22, z - 0.78), (x + 0.52, y + 0.20, z - 1.02)], [RT, RT, RT, 0.135], ROPE, n=8, sides=16, rough=0.75)
    _stube(k, [(x - 0.08, y + 0.16, z - 0.06), (x - 0.30, y + 0.28, z - 0.10), (x - 0.52, y + 0.24, z - 0.42)], [RT, RT, 0.135], ROPE, n=8, sides=16, rough=0.75)


def fk_wrist_bow(k):
    """fk_wrist 와 같은 구도, 끈이 아주 예쁜 나비매듭 (폭 4.6, 높이 5.4)."""
    _wrists(k)
    _cords(k)
    x, y, z = KN
    y += 0.22

    def bow(kk):
        for s in (1, -1):
            L = _curve([(s * 0.06, 0, 0.02), (s * 0.42, 0.10, 0.40), (s * 0.95, 0.16, 0.56), (s * 1.22, 0.14, 0.20), (s * 1.02, 0.18, -0.14), (s * 0.50, 0.14, -0.10), (s * 0.06, 0.02, -0.02)], 8)
            G._tube(kk, L, 0.15, ROPE, sides=18, rough=0.75)
            _stube(kk, [(s * 0.05, 0.03, -0.08), (s * 0.26, 0.12, -0.46), (s * 0.34, 0.12, -0.92), (s * 0.58, 0.12, -1.26)], [0.13, 0.14, 0.145, 0.16], ROPE, n=8, sides=18, rough=0.75)
        _polar(kk, lambda a, b, c: 1 / math.sqrt((a / 0.27) ** 2 + (b / 0.23) ** 2 + (c / 0.29) ** 2), "#ee4a40", (0, 0.12, 0), 48, 24, rough=0.7)
    _pivot(k, "bow", (x, y, z), bow)


# ================================================================== 클로즈업: 금 간 천장, 장부
def _puffs(k, items, col, name="grain", rough=0.95, emit=0.0):
    """items = [(크기, 자리 키 [(f, xyz)], 크기 키 [(f, s)], cyc)]: 둥근 알갱이들."""
    for i, (r, L, S, cyc) in enumerate(items):
        p = _pivot(k, name, L[0][1], lambda kk, i=i, r=r: kk.sphere(1.0, (0, 0, 0), col[i % len(col)], scale=(r, 0.9 * r, 0.85 * r), rough=rough, emit=emit))
        _keys(p, "location", L, "LINEAR", cyc=cyc)
        _keys(p, "scale", [(f, (s,) * 3) for f, s in S], "LINEAR", cyc=cyc)


CRK = [(0.25, 8.0), (-0.15, 7.0), (0.55, 6.1), (0.05, 5.2), (0.45, 4.3), (-0.35, 3.4), (0.10, 2.4), (-0.30, 1.3), (0.05, 0.0)]
BR = [(0.05, 5.2), (-0.95, 4.75), (-1.55, 5.15), (-2.35, 4.6), (-3.2, 4.85)]                       # 옆으로 뻗은 가지 (화면 오른쪽)


def fk_crack(k):
    """천장 콘크리트 판의 굵은 금이 1 -> 12 에 쩍 벌어지고 눈가루가 떨어짐 (폭 6.4, 높이 8, 세운 판이 +y 를 봄, 가루는 96 프레임까지)."""
    _bevel(_plate(k, 6.2, 7.8, 0.2, CONC_IN, 0, -0.75, 4.0, 0.05, 0.95), 0.03)
    W = 3.2
    b = BR
    pcs = [("L", CRK + [(W, 0.0), (W, 8.0)], (0.30, 0.10, 0), (0, 5, 2.2)),                       # 화면 왼쪽
           ("RT", CRK[:4] + b[1:] + [(-W, 8.0)], (-0.22, 0.05, 0.16), (0, -4, -2.0)),
           ("RB", CRK[3:][::-1] + b[1:] + [(-W, 0.0)], (-0.30, 0.22, -0.12), (3, -6, 1.6))]
    r = random.Random(4)
    for nm, O, mv, rt in pcs:
        cx, cz = sum(p[0] for p in O) / len(O), sum(p[1] for p in O) / len(O)
        A = sum(O[i - 1][0] * O[i][1] - O[i][0] * O[i - 1][1] for i in range(len(O)))
        O = O if A > 0 else O[::-1]
        p = _pivot(k, "pc" + nm, (cx, 0, cz), lambda kk: _prism(kk, [(x - cx, z - cz) for x, z in O], 0.9, CONC, "xz", 0.0, rough=0.95))
        for x, z in {"L": ((2.55, 7.3), (2.55, 4.0), (2.55, 0.7), (1.35, 5.6), (1.35, 2.3)), "RT": ((-2.55, 7.3), (-1.2, 6.9)), "RB": ((-2.55, 3.9), (-2.55, 0.7), (-1.35, 2.3))}[nm]:
            _bo = _pivot(k, "bolt", (0, 0, 0), lambda kk: _crisp(_lathe(kk, [(0, -0.1), (0.24, -0.1), (0.24, 0.05), (0.20, 0.09), (0.12, 0.09), (0.10, 0.03), (0, 0.03)], CONC_DK, sides=40, rough=0.9), 40), rot=(-90, 0, 0))
            _bo.parent, _bo.location = p, (x - cx, 0.48, z - cz)
        E = [(1, 0.0), (2, 0.0), (3, 0.30), (4, 0.24), (6, 0.42), (8, 0.92), (10, 1.06), (12, 1.0)]
        _keys(p, "location", [(f, (cx + mv[0] * e, mv[1] * e, cz + mv[2] * e)) for f, e in E], "LINEAR")
        _keys(p, "rotation_euler", [(f, tuple(a * e for a in rt)) for f, e in E], "LINEAR", deg=True)
    # 금에서 떨어지는 눈가루와 부스러기
    it = []
    for i in range(30):
        x, z = CRK[1 + i % 7] if i % 3 else BR[1 + i % 3]
        x += r.uniform(-0.12, 0.12)
        q = 0.11 + 0.17 * r.random()
        y = 0.72 + 0.25 * r.random()
        L, S = [(1, (x, y, z))], [(1, 0.0)]
        f = 4 + 0.95 * i
        while f < 96:
            h = z + 0.3
            n = 15 + 4 * r.random()
            L += [(f - 0.5, (x, y, z)), (f + 0.35 * n, (x + 0.05, y + 0.1, z - 0.18 * h)), (f + 0.7 * n, (x + 0.08, y + 0.15, z - 0.58 * h)), (f + n, (x + 0.1, y + 0.2, z - 1.0 * h))]
            S += [(f - 0.5, 0.0), (f + 2, 1.0), (f + n - 2, 1.0), (f + n, 0.0)]
            f += n + 9 + 5 * r.random()
        it.append((q, L, S, False))
    _puffs(k, it, (SNOW, SNOW, "#a9b4c2"), rough=0.95, emit=0.08)


def fk_paper(k):
    """식량 장부: 8, 9, 10, 11 이 크게 적힌 네 줄, 줄마다 그 수만큼 동그라미 (늘어난 것은 붉은색. 폭 5.8, 높이 7.4)."""
    W, H = 5.4, 6.9
    _bevel(_plate(k, W + 0.4, H + 0.3, 0.30, WOOD_DK, 0, -0.20, H / 2 + 0.15, 0.25, 0.8), 0.07)
    _bevel(_plate(k, W, H - 0.1, 0.14, "#fbf3dd", 0, 0.05, H / 2 + 0.10, 0.12, 0.9), 0.03)                  # 앞면 y 0.12
    _bevel(_plate(k, 1.7, 0.55, 0.42, STEEL_DK, 0, 0.12, H + 0.12, 0.16, 0.35), 0.07)
    rh = 1.52
    for j, n in enumerate((8, 9, 10, 11)):
        z = H - 0.62 - rh * (j + 0.5)
        _number(k, str(n), 1.18, INK, 1.80, 0.16, z - 0.59)
        if j:
            _stube(k, [(W / 2 - 0.3, 0.13, z + rh / 2), (0, 0.13, z + rh / 2), (-W / 2 + 0.3, 0.13, z + rh / 2)], 0.05, "#c9b892", n=4, sides=12, rough=0.9)
        for i in range(n):
            a, c = divmod(i, 6)
            _pivot(k, "dot", (0.78 - 0.60 * c, 0.12, z + 0.30 - 0.60 * a), lambda kk: _polar(kk, lambda dx, dy, dz: 1 / math.sqrt((dx / 0.235) ** 2 + (dy / 0.11) ** 2 + (dz / 0.235) ** 2), CAN if i < 8 else RED, (0, 0, 0), 40, 20, rough=0.55))


# ================================================================== 입김
def _cloud(k, r):
    """통통한 구름 덩이 (지름 약 2.3 r). 위는 하얗고 아래는 옅은 하늘색이라 밝은 벽 앞에서도 모양이 보임."""
    B = [(0, 0, 0, r), (0.62 * r, 0.12 * r, -0.10 * r, 0.66 * r), (-0.60 * r, 0.05 * r, 0.02 * r, 0.70 * r), (0.22 * r, 0.10 * r, 0.58 * r, 0.62 * r), (-0.30 * r, 0.0, -0.42 * r, 0.56 * r)]
    ob = _blob(k, B, WHITE, voxel=0.09 * r, smooth=4, rough=1.0)
    _paint(ob, lambda x, y, z: _ramp([(0.0, "#a9c4e2"), (0.42, "#e2eefb"), (0.75, "#ffffff"), (1.0, "#ffffff")], 0.5 + 0.42 * z / r + 0.10 * y / r), rough=1.0, emit=0.42)


# 덩이: 반지름, 나오는 프레임, 끝 자리 (x 옆, y 앞, z 위), 사라지기 시작
_PUFF = ((0.40, 1, (1.62, 0.95, 0.92), 22), (0.32, 4, (1.10, 0.85, 0.36), 20), (0.23, 7, (0.70, 0.70, 0.02), 18))


def _breath(k, side, loop):
    """입 앞에서 덩이 셋이 피어나 볼 옆으로 흘러가며 커졌다가, 작아지며 사라짐 (1 -> 28)."""
    for i, (r, f0, (x, y, z), f1) in enumerate(_PUFF):
        p = _pivot(k, "breath%d" % i, (0, 0.1, 0), lambda kk: _cloud(kk, r), rot=(0, 25 * i, 0))
        L, S = [(1, (0, 0.12, 0))], [(1, 0.0)]
        for f in range(f0, 29):
            u = (f - f0) / (28.0 - f0)
            e = 1 - (1 - u) ** 2.2                            # 후 하고 빨리 나와 천천히 떠오름
            L.append((f, (side * x * e, 0.12 + y * e, z * e ** 1.5 + 0.10 * u)))
            a = 0.25 + 0.75 * _ease((f - f0) / 9.0)
            s = a * (1 - _ease((f - f1) / (28.0 - f1)) if f > f1 else 1.0)
            S.append((f, 0.0 if f == f0 or s < 0.03 else s))
        S[-1] = (28, 0.0)
        if loop:
            L += [(29, (0, 0.12, 0)), (49, (0, 0.12, 0))]
            S += [(29, 0.0), (49, 0.0)]
        seen = {}
        _keys(p, "location", sorted({f: v for f, v in L}.items()), "LINEAR", cyc=loop)
        for f, v in S:
            seen[f] = v
        _keys(p, "scale", [(f, (v,) * 3) for f, v in sorted(seen.items())], "LINEAR", cyc=loop)


def fk_breath(k):
    """하얀 입김 (48 반복: 1 -> 28 에 피었다 사라지고 쉼. 원점 = 입, 앞으로 0.9, 화면 왼쪽 볼 옆으로 1.6 흘러감)."""
    _breath(k, 1, True)


def fk_breath_r(k):
    """fk_breath 의 좌우 반대 (화면 오른쪽으로 흘러감)."""
    _breath(k, -1, True)


def fk_breath1(k):
    """하얀 입김 한 번만 (1 -> 28, 화면 왼쪽으로)."""
    _breath(k, 1, False)


def fk_breath1_r(k):
    """하얀 입김 한 번만 (1 -> 28, 화면 오른쪽으로)."""
    _breath(k, -1, False)


# ================================================================== 눈, 가루, 꽃잎 (48 반복)
def _drift(k, n, seed, shape, spot, path, turns=1, name="flake", P0=48, pop=0.10, laps=1):
    """알갱이 n 개가 P0 프레임(laps 번)마다 path 를 따라 흐름. spot(r, i) -> 정보, path(정보, u) -> (x, y, z). 처음과 끝은 크기 0."""
    r = random.Random(seed)
    for i in range(n):
        q, ph = spot(r, i), (i * 0.5698) % 1.0
        p = _pivot(k, name + "%d" % i, (0, 0, 0), lambda kk, i=i: shape(kk, i, r))
        a0, ax = [r.uniform(-180, 180) for _ in range(3)], r.choice((1, -1))
        m = 24 * laps
        L, S, A = [], [], []
        for j in range(m + 1):
            u = (laps * j / m + ph) % 1.0
            f = 1 + j * P0 / m
            L.append((f, path(q, u)))
            s = _ease(min(1.0, u / pop, (1 - u) / pop))
            S.append((f, (0.0 if s < 0.12 else s,) * 3))
            A.append((f, (a0[0] + ax * 360 * turns * j / m, a0[1], a0[2] + 360 * turns * j / m)))
        # 되돌아가는 칸에서는 꼭 크기 0 (화면을 가로질러 날아가지 않게)
        for j in range(m):
            if (laps * (j + 1) / m + ph) % 1.0 < (laps * j / m + ph) % 1.0:
                S[j], S[j + 1] = (S[j][0], (0.0,) * 3), (S[j + 1][0], (0.0,) * 3)
        if m and S[0][1][0] != S[-1][1][0]:
            S[0], S[-1] = (S[0][0], (0.0,) * 3), (S[-1][0], (0.0,) * 3)
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", S, "LINEAR", cyc=True)
        if turns:
            _keys(p, "rotation_euler", A, "LINEAR", cyc=True, deg=True)


def _snowball(k, r, col=SNOW, emit=0.25):
    k.sphere(1.0, (0, 0, 0), col, scale=(r, r, 0.9 * r), rough=1.0, emit=emit)


def fk_snowfall(k):
    """함박눈 눈송이 24개 (48 반복, 폭 12, 깊이 -3 ~ 4, 높이 0 ~ 10, 살랑살랑 내려옴)."""
    _drift(k, 24, 5, lambda kk, i, r: _snowball(kk, 0.13 + 0.09 * ((i * 7) % 5) / 4),
           lambda r, i: (-5.6 + 11.2 * ((i * 0.7548) % 1.0), -3 + 7 * r.random(), r.random(), 0.35 + 0.3 * r.random()),
           lambda q, u: (q[0] + q[3] * math.sin(TAU * (u + q[2])), q[1], 10.2 - 10.2 * u), 0)


def fk_storm(k):
    """옆으로 몰아치는 굵은 눈발 40개 (48 반복, 폭 14, 깊이 -3 ~ 4, 높이 0.3 ~ 10.5, 화면 왼쪽 위에서 오른쪽 아래로)."""
    def fl(kk, i, r):
        L, w = 0.34 + 0.30 * ((i * 5) % 7) / 6, 0.10 + 0.05 * ((i * 3) % 4) / 3
        _pivot(kk, "f", (0, 0, 0), lambda q: q.sphere(1.0, (0, 0, 0), SNOW, scale=(L, w, w), rough=1.0, emit=0.30), rot=(0, -15, 0))
    _drift(k, 40, 8, fl, lambda r, i: (1.6 + 8.9 * ((i * 0.7548) % 1.0), -3 + 7 * ((i * 0.3287) % 1.0), r.random()),
           lambda q, u: (7.3 - 14.6 * u, q[1], max(0.25, q[0] + 1.4 - 3.9 * u + 0.18 * math.sin(TAU * (2 * u + q[2])))), 0, pop=0.08, laps=2)


def fk_dust(k):
    """천장에서 떨어지는 콘크리트 가루와 조각 (48 반복, 폭 8, 깊이 -1.5 ~ 2.5, 높이 9 -> 0)."""
    def bit(kk, i, r):
        if i % 3 == 0:
            q = 0.17 + 0.10 * r.random()
            _bevel(kk.box((2 * q, 1.6 * q, 1.4 * q), (0, 0, 0), CONC if i % 2 else CONC_DK, rough=0.95, bevel=0.0), 0.35 * q)
        else:
            _snowball(kk, 0.09 + 0.08 * r.random(), ("#dfe5ec", "#b9c2ce")[i % 2], 0.05)
    _drift(k, 26, 12, bit, lambda r, i: (-3.9 + 7.8 * ((i * 0.7548) % 1.0), -1.5 + 4 * r.random(), 0.0), lambda q, u: (q[0], q[1], 9.0 - 8.9 * (0.25 * u + 0.75 * u * u)), 1, "grain", pop=0.09)


def fk_petals(k):
    """꽃잎 18장 (48 반복, 폭 11, 깊이 -3 ~ 4, 높이 9 -> 0.3, 팔랑팔랑)."""
    def petal(kk, i, r):
        s = 0.19 + 0.05 * (i % 3)
        n, V = 14, []
        for sg in (1, -1):                                    # 오목한 잎 (도톰, 끝이 살짝 갈라짐)
            V.append((0, 0, 0.03 * sg * s))
            for a in range(2 * n):
                b = TAU * a / (2 * n)
                q = s * (1 - 0.16 * max(0.0, math.cos(b)) ** 12)
                V.append((1.25 * q * math.cos(b), 0.85 * q * math.sin(b), 0.32 * s + 0.12 * sg * s))
        m = 2 * n + 1
        F = [(0, 1 + a, 1 + (a + 1) % (2 * n)) for a in range(2 * n)] + [(m, m + 1 + (a + 1) % (2 * n), m + 1 + a) for a in range(2 * n)]
        F += [(1 + a, m + 1 + a, m + 1 + (a + 1) % (2 * n), 1 + (a + 1) % (2 * n)) for a in range(2 * n)]
        _mesh(kk, V, F, ("#ffc2d4", "#ff9fbd", "#ffe0e8")[i % 3], 0.8, 0.12)
    _drift(k, 18, 21, petal, lambda r, i: (-5.2 + 10.4 * ((i * 0.7548) % 1.0), -3 + 7 * r.random(), r.random(), 0.5 + 0.5 * r.random()),
           lambda q, u: (q[0] + q[3] * math.sin(TAU * (u + q[2])) - 0.8 * u, q[1], 9.0 - 8.7 * u), 1)


def fk_spark(k):
    """반짝 별 10개 (48 반복, 폭 6, 높이 5, 두께 거의 없음, 원점 = 바닥 가운데)."""
    r = random.Random(3)
    for i in range(10):
        x, z = -2.6 + 5.2 * ((0.2 + i * 0.7548) % 1.0), 0.5 + 4.1 * ((0.6 + i * 0.5698) % 1.0)
        R = 0.36 + 0.26 * r.random()
        p = _pivot(k, "spark_%d" % i, (x, -0.4 + 0.8 * r.random(), z), lambda kk: _spark_shape(kk, R, ("#fff3b8", "#ffffff")[i % 2], 1.2, th=0.16))
        ph = ((7 * i) % 10) / 10.0

        def s_(u, ph=ph):
            v = (u + ph) % 1.0
            e = _ease(v / 0.18) if v < 0.18 else 1 - _ease((v - 0.18) / 0.34)
            return (0.0 if v > 0.52 or e < 0.06 else e,) * 3
        _cyc(p, "scale", s_, 48)


def fk_steam(k):
    """그릇에서 오르는 김 (48 반복, 원점 = 그릇 윗면 가운데, 폭 1.6, 높이 2.4)."""
    _steam(k, ((-0.35, 0.05, 0.0), (0.30, -0.1, 0.36), (0.0, 0.1, 0.70)), 0.05, 2.0, 0.26)


def fk_bang(k):
    """문을 두드릴 때 울리는 굵은 충격선 여덟 (1 -> 14 한 번, 원점 = 맞은 자리, 지름 4.6, +y 를 봄)."""
    for i in range(8):
        a = 22.5 + 45 * i
        L = 1.0 if i % 2 else 0.74
        def w(kk):
            _bevel(_prism(kk, [(-0.05, 0.0), (0.05, 0.0), (0.19, 0.72 * L), (0.13, 0.95 * L), (0.0, 1.02 * L), (-0.13, 0.95 * L), (-0.19, 0.72 * L)][::-1], 0.16, "#ffd257", "xz", 0.0, rough=0.6, emit=0.55), 0.03)
        d = _pivot(k, "arm", (0, 0, 0), lambda kk: None, rot=(0, a, 0))
        p = _pivot(k, "spark_b", (0, 0, 0.5), w)
        p.parent = d
        _keys(p, "location", [(1, (0, 0, 0.45)), (3, (0, 0, 0.75)), (6, (0, 0, 1.05)), (10, (0, 0, 1.22)), (14, (0, 0, 1.30))], "LINEAR")
        _keys(p, "scale", [(1, (0.0,) * 3), (2, (0.75, 1, 0.6)), (4, (1.12, 1, 1.1)), (7, (1, 1, 1)), (10, (0.62, 1, 0.72)), (13, (0.18, 1, 0.3)), (14, (0,) * 3)], "LINEAR")


# ================================================================== 세트 소품
def fk_slab(k):
    """천장 판이 1 -> 10 에 쿵 내려앉음 (폭 9, 깊이 -2.4 ~ 3.4, 두께 1.1. 아래 면 z 9 -> 5.9, 12 에 살짝 튀고 15 에 멈춤)."""
    O = [(-4.5, -2.2), (-2.6, -2.45), (-0.4, -2.1), (1.9, -2.4), (4.4, -2.1), (4.6, 0.2), (4.25, 1.7), (4.5, 3.1), (2.7, 3.45), (1.3, 3.05), (-0.6, 3.4), (-2.3, 3.1), (-3.6, 3.4), (-4.55, 2.9), (-4.25, 1.2), (-4.6, -0.4)]

    def b(kk):
        _bevel(_prism(kk, O, 1.0, CONC, "xy", 0.5, rough=0.95), 0.10)
        for x in (-3.3, -1.1, 1.1, 3.3):                      # 앞 모서리로 삐져나온 굵은 철근 (끝이 휨)
            q = 0.18 * math.sin(5 * x)
            _stube(kk, [(x, 2.6, 0.55), (x, 3.7, 0.55), (x + 0.10, 4.0, 0.55 + 0.25 * (1 if q > 0 else -0.6)), (x + 0.22, 4.12, 0.55 + 0.55 * (1 if q > 0 else -0.6))], 0.085, "#9a6a4c", n=6, sides=14, rough=0.8)
        for x, y, r in ((-3.0, 1.9, 0.75), (-2.2, 1.2, 0.55), (0.3, 0.6, 0.95), (1.2, 1.6, 0.6), (3.2, 2.0, 0.7)):         # 위에 얹힌 눈 더미
            kk.sphere(1.0, (x, y, 0.98), SNOW, scale=(1.35 * r, r, 0.62 * r), rough=1.0)
    p = _pivot(k, "slab", (0, 0, 9.0), b)
    _keys(p, "location", [(1, (0, 0, 9.0)), (3, (0, 0, 8.75)), (5, (0, 0, 8.1)), (7, (0, 0, 7.2)), (9, (0, 0, 6.3)), (10, (0, 0, 5.9)), (12, (0, 0, 6.02)), (14, (0, 0, 5.9)), (15, (0, 0, 5.9))], "LINEAR")
    _keys(p, "rotation_euler", [(1, (0, 0, 0)), (5, (0, 2.0, 0)), (9, (0, 0.8, 0)), (10, (0, 0, 0)), (12, (0, -0.5, 0)), (14, (0, 0, 0)), (15, (0, 0, 0))], "LINEAR", deg=True)


BW, BD, BH = 2.7, 1.9, 1.62                                   # 통조림 상자


def _crate(k, lid):
    """굵은 나무 상자: 앞뒤 판 둘, 옆 판, 귀퉁이 기둥, 앞에 통조림 색 동그라미 표시."""
    for z in (0.44, 1.18):
        for s in (1, -1):
            _box_b(k, (BW - 0.10, 0.14, 0.66), (0, s * (BD / 2 - 0.12), z), WOOD, 0.05)
            _box_b(k, (0.14, BD - 0.38, 0.66), (s * (BW / 2 - 0.12), 0, z), WOOD, 0.05)
    for sx in (1, -1):
        for sy in (1, -1):
            _box_b(k, (0.36, 0.36, BH - 0.02), (sx * (BW / 2 - 0.16), sy * (BD / 2 - 0.16), BH / 2 - 0.01), WOOD_DK, 0.06)
    _box_b(k, (BW - 0.42, BD - 0.42, 0.14), (0, 0, 0.13), WOOD_DK, 0.04)
    if lid:
        for i in range(3):
            _box_b(k, (BW + 0.10, 0.60, 0.16), (0, (i - 1) * 0.67, BH + 0.08), WOOD_HI, 0.05)
    for s in (1, -1):                                         # 표시: 감빛 동그라미 안에 크림색 동그라미
        _pivot(k, "mark", (0, s * (BD / 2 - 0.02), 0.80), lambda kk: (_crisp(_lathe(kk, [(0, -0.06), (0.50, -0.06), (0.50, 0.05), (0.46, 0.08), (0, 0.08)], CAN, sides=56, rough=0.6), 40), _crisp(_lathe(kk, [(0, 0.0), (0.255, 0.0), (0.255, 0.13), (0.22, 0.155), (0, 0.155)], CREAM, sides=48, rough=0.6), 40)), rot=(-90 * s, 0, 0))


def fk_box(k):
    """통조림 상자 (폭 2.8, 깊이 2.0, 높이 1.8, 쌓을 때 z 간격 1.80)."""
    _crate(k, True)


def fk_box_open(k):
    """열린 통조림 상자, 통조림 네 개가 위로 보임 (폭 2.7, 깊이 1.9, 높이 2.1)."""
    _crate(k, False)
    _box_b(k, (BW - 0.46, BD - 0.46, 0.12), (0, 0, 1.23), WOOD_DK, 0.03)
    for i, x in enumerate((0.76, 0.253, -0.253, -0.76)):
        _pivot(k, "can", (x, 0.30 if i % 2 else -0.30, 1.30), lambda kk: _can(kk, 0.72))


def _bowl(k, R=0.60, soup="#e6a24a", col="#e9e2d2", rim=TEAL, bits=True):
    """둥근 그릇과 수프 (원점 = 바닥, 지름 2R, 높이 약 0.95R)."""
    _crisp(_lathe(k, [(0, 0), (0.42 * R, 0), (0.46 * R, 0.04 * R), (0.46 * R, 0.10 * R), (0.74 * R, 0.26 * R), (0.95 * R, 0.56 * R), (1.0 * R, 0.88 * R), (0.96 * R, 0.93 * R), (0.90 * R, 0.88 * R), (0.84 * R, 0.60 * R), (0, 0.60 * R)], col, sides=64, rough=0.45), 45)
    k.torus(0.965 * R, 0.075 * R, (0, 0, 0.90 * R), rim, seg=64, ring=14, rough=0.4)
    _crisp(_lathe(k, [(0, 0.5 * R), (0.80 * R, 0.5 * R), (0.80 * R, 0.70 * R), (0.74 * R, 0.73 * R), (0, 0.74 * R)], soup, sides=48, rough=0.3), 40)
    if bits:
        for a, c in ((20, "#f07a35"), (150, LEAF), (265, "#f07a35")):
            k.sphere(1.0, (0.40 * R * math.cos(math.radians(a)), 0.40 * R * math.sin(math.radians(a)), 0.75 * R), c, scale=(0.17 * R, 0.14 * R, 0.10 * R), rough=0.5)


def _spoon(k, L=1.0, col=STEEL):
    """숟가락 (z 방향, 원점 = 머리 아래 끝, 앞 +y)."""
    _stube(k, [(0, 0, 0.24 * L), (0, 0.02, 0.5 * L), (0, 0, 0.97 * L)], [0.05 * L, 0.042 * L, 0.062 * L], col, n=6, sides=14, rough=0.3)
    k.sphere(1.0, (0, 0, 0.15 * L), col, scale=(0.125 * L, 0.05 * L, 0.16 * L), rough=0.3)


def fk_pots(k):
    """저녁 식탁: 그릇 여섯, 가운데 냄비와 국자, 통조림 넷 (폭 7.2, 깊이 1.9, 원점 = 식탁 윗면 가운데)."""
    for i, x in enumerate((3.15, 2.25, 1.45, -1.45, -2.25, -3.15)):
        y = (-0.35, 0.50, -0.60, -0.60, 0.50, -0.35)[i]
        _pivot(k, "bowl", (x, y, 0), lambda kk: _bowl(kk, 0.50, ("#e6a24a", "#d9783a")[i % 2], rim=(TEAL, "#c65a45")[i % 2]), rot=(0, 0, 50 * i))
    def pot(kk):
        _crisp(_lathe(kk, [(0, 0), (0.60, 0), (0.70, 0.08), (0.72, 0.80), (0.78, 0.84), (0.78, 0.92), (0.66, 0.92), (0.64, 0.66), (0, 0.66)], "#4a5568", sides=64, rough=0.4), 40)
        _crisp(_lathe(kk, [(0, 0.5), (0.60, 0.5), (0.60, 0.74), (0, 0.76)], "#e6a24a", sides=48, rough=0.3), 40)
        for s in (1, -1):
            _stube(kk, [(s * 0.68, -0.22, 0.60), (s * 0.95, -0.18, 0.64), (s * 1.0, 0, 0.65), (s * 0.95, 0.18, 0.64), (s * 0.68, 0.22, 0.60)], 0.065, "#39424f", n=6, sides=12, rough=0.4)
        _stube(kk, [(0.10, -0.1, 0.60), (0.30, -0.25, 1.15), (0.48, -0.35, 1.60)], [0.07, 0.06, 0.08], WOOD_HI, n=6, sides=14, rough=0.7)
    _pivot(k, "pot", (0, 0.15, 0), pot, rot=(0, 0, 0))
    for x, y in ((2.32, -0.62), (-2.32, -0.62), (1.28, 0.66), (-1.28, 0.66)):
        _pivot(k, "can", (x, y, 0), lambda kk: _can(kk, 0.52))


def _loaf(k):
    ob = _blob(k, [(-0.62 + 0.155 * i, 0, 0.30, 0.34, 0.38, 0.32) for i in range(9)], "#d9903f", voxel=0.04, smooth=6, rough=0.7)
    _paint(ob, lambda x, y, z: _ramp([(0, "#f3d29a"), (0.35, "#dd9a48"), (1, "#b96a22")], 0.1 + 1.2 * z + 0.12 * _noise(3 * x, 3 * y, 3 * z)), rough=0.65)
    for i in range(4):
        _pivot(k, "cut", (-0.51 + 0.34 * i, 0.02, 0.605), lambda kk: kk.sphere(1.0, (0, 0, 0), "#f7dfae", scale=(0.055, 0.21, 0.05), rough=0.8), rot=(0, 0, 24))


def _cake(k):
    """딸기 얹은 봄 케이크."""
    _crisp(_lathe(k, [(0, 0), (0.98, 0), (1.05, 0.05), (1.05, 0.10), (0, 0.10)], "#f4ecdf", sides=64, rough=0.4), 40)
    _crisp(_lathe(k, [(0, 0.06), (0.78, 0.06), (0.80, 0.10), (0.80, 0.42), (0, 0.42)], "#f0c987", sides=64, rough=0.8), 40)
    _crisp(_lathe(k, [(0, 0.40), (0.84, 0.40), (0.88, 0.46), (0.88, 0.70), (0.80, 0.79), (0, 0.79)], "#fff6ea", sides=64, rough=0.7), 50)
    for i in range(7):
        a = TAU * i / 7
        k.sphere(1.0, (0.56 * math.cos(a), 0.56 * math.sin(a), 0.92), "#e8433f", scale=(0.15, 0.15, 0.18), rough=0.35)
    k.sphere(1.0, (0, 0, 0.93), "#e8433f", scale=(0.17, 0.17, 0.21), rough=0.35)


def _cabbage(k, r):
    k.sphere(r, (0, 0, 0.92 * r), "#b9dd7c", rough=0.7)
    for i in range(5):
        a = 360 / 5 * i
        _pivot(k, "lf", (0, 0, 0.9 * r), lambda kk: _polar(kk, lambda dx, dy, dz: 1 / math.sqrt((dx / (0.80 * r)) ** 2 + ((dy) / (0.16 * r)) ** 2 + (dz / (0.86 * r)) ** 2), ("#8cc653", "#76b344")[i % 2], (0, 0.98 * r, -0.06 * r), 40, 20, rough=0.7), rot=(0, 0, a))


def _carrot(k, L=0.85):
    """누운 당근 (x 방향, 원점 = 바닥)."""
    _stube(k, [(-0.5 * L, 0, 0.13), (0, 0, 0.15), (0.40 * L, 0, 0.17), (0.5 * L, 0, 0.17)], [0.035, 0.115, 0.165, 0.10], "#f28a32", n=8, sides=20, rough=0.6)
    for a in (-24, 0, 24):
        _pivot(k, "tp", (0.48 * L, 0, 0.18), lambda kk: kk.sphere(1.0, (0.20, 0, 0), LEAF, scale=(0.22, 0.065, 0.06), rough=0.7), rot=(0, -12 - abs(a) / 3, a))


def fk_feast(k):
    """봄 잔치 음식과 통조림 가득 (폭 8.2, 깊이 2.2, 높이 1.9, 원점 = 식탁 윗면 가운데)."""
    # 화면 왼쪽부터: 통조림 탑, 빵, 수프, 케이크, 샐러드, 당근과 양배추, 통조림 탑
    for sx, s in ((3.45, 0.66), (-3.45, 0.66)):
        for i, (x, z) in enumerate(((0.38, 0), (-0.38, 0), (0.0, 1.12 * s))):
            _pivot(k, "can", (sx + x, -0.42, z), lambda kk: _can(kk, s))
    _pivot(k, "bread", (1.86, -0.42, 0.10), lambda kk: (_bevel(_prism(kk, _round_rect(1.78, 0.95, 0.2, 6), 0.12, WOOD_DK, "xy", -0.03, rough=0.7), 0.03), _loaf(kk)), rot=(0, 0, -6), scale=0.82)
    _pivot(k, "cake", (0, -0.10, 0), lambda kk: _cake(kk), scale=0.95)
    _pivot(k, "salad", (-1.95, -0.40, 0), lambda kk: (_bowl(kk, 0.74, LEAF_DK, "#d9a066", WOOD_DK, False), [kk.sphere(1.0, (0.42 * math.cos(2.4 * i) * (i > 0), 0.42 * math.sin(2.4 * i) * (i > 0), 0.66 + (0.16 if i == 0 else 0.03 * (i % 3))), (LEAF, "#9ad15e", "#ee5a48")[i % 3], scale=(0.24, 0.21, 0.17), rough=0.6) for i in range(9)]))
    for i, x in enumerate((1.45, 2.75, -1.35)):
        _pivot(k, "soup", (x, 0.62, 0), lambda kk: _bowl(kk, 0.40, ("#e6a24a", "#d9783a", "#e6a24a")[i], rim=(TEAL, "#c65a45", "#c65a45")[i]), rot=(0, 0, 70 * i))
    _pivot(k, "cab", (-2.35, 0.66, 0), lambda kk: _cabbage(kk, 0.36))
    for x, y, a in ((-3.15, 0.55, 12), (-3.3, 0.88, -6)):
        _pivot(k, "car", (x, y, 0), lambda kk: _carrot(kk, 0.8), rot=(0, 0, a))
    _pivot(k, "can", (3.68, 0.58, 0), lambda kk: _can(kk, 0.52))
    for i, (x, y) in enumerate(((0.64, 1.02), (-0.60, 1.03))):
        _pivot(k, "apple", (x, y - 0.08, 0), lambda kk: (kk.sphere(1.0, (0, 0, 0.21), ("#e2463c", "#f2b33d")[i], scale=(0.23, 0.23, 0.21), rough=0.35), _stube(kk, [(0, 0, 0.36), (0.02, 0, 0.45), (0.05, 0, 0.52)], 0.03, "#6d4526", n=4, sides=10, rough=0.8)))


def _shovel(k, L=4.2):
    """삽 (z 방향, 날이 아래, 원점 = 날 끝, 앞 +y 가 오목한 쪽)."""
    V, F, nu, nv = [], [], 12, 16
    for sg in (1, -1):
        for j in range(nv + 1):
            v = j / nv
            w = 0.52 * math.sqrt(min(1.0, max(0.0, 1 - (1 - min(1.0, v / 0.55)) ** 2.2))) * (1 - 0.10 * v)
            for i in range(nu + 1):
                u = -1 + 2 * i / nu
                V.append((max(0.02, w) * u, 0.20 * u * u * (0.4 + 0.6 * v) - 0.06 * v + sg * 0.035, 1.25 * v))
    n = (nu + 1) * (nv + 1)
    for s in (0, 1):
        F += [(s * n + j * (nu + 1) + i, s * n + j * (nu + 1) + i + 1, s * n + (j + 1) * (nu + 1) + i + 1, s * n + (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    B = [j * (nu + 1) for j in range(nv)] + [nv * (nu + 1) + i for i in range(nu)] + [(nv - j) * (nu + 1) + nu for j in range(nv)] + [nu - i for i in range(nu)]
    F += [(B[i], B[(i + 1) % len(B)], n + B[(i + 1) % len(B)], n + B[i]) for i in range(len(B))]
    _crisp(_mesh(k, V, F, "#8fa3b5", 0.35), 50)
    _stube(k, [(0, -0.02, 0.82), (0, -0.05, 1.3), (0, -0.05, 1.62)], [0.06, 0.135, 0.13], "#6f8496", n=6, sides=20, rough=0.4)
    _stube(k, [(0, -0.05, 1.45), (0, -0.05, 2.6), (0, -0.05, L - 0.32)], 0.095, WOOD_HI, n=6, sides=18, rough=0.7)
    _stube(k, [(0.34, -0.05, L - 0.09), (0.30, -0.05, L - 0.30), (0, -0.05, L - 0.42), (-0.30, -0.05, L - 0.30), (-0.34, -0.05, L - 0.09)], 0.085, WOOD_DK, n=6, sides=14, rough=0.7)
    _stube(k, [(0.42, -0.05, L - 0.09), (0, -0.05, L - 0.08), (-0.42, -0.05, L - 0.09)], 0.115, "#c65a45", n=6, sides=16, rough=0.6)


def fk_shovels(k):
    """눈 더미에 꽂힌 삽 두 자루 (폭 3.6, 깊이 2.0, 높이 4.3)."""
    ob = _blob(k, [(0, 0, 0.0, 1.45, 0.85, 0.72), (0.95, 0.10, 0.0, 0.85, 0.70, 0.50), (-0.95, 0.05, 0.0, 0.90, 0.72, 0.56), (0.1, 0.55, 0.0, 0.9, 0.5, 0.34)], SNOW, voxel=0.06, smooth=8, rough=1.0)
    _paint(ob, lambda x, y, z: _ramp([(0, "#c3d3e8"), (0.5, "#e8f0fb"), (1, "#ffffff")], 0.15 + 1.1 * z), rough=1.0)
    _pivot(k, "s1", (0.62, 0.0, 0.05), lambda kk: _shovel(kk, 4.2), rot=(-4, 13, 8))
    _pivot(k, "s2", (-0.62, -0.05, 0.05), lambda kk: _shovel(kk, 3.7), rot=(-3, -14, -10))


# ================================================================== 손 소품
def fk_can(k):
    """통조림 (손 소품, 지름 0.85, 높이 0.9, 원점 = 바닥, 손 위에 얹힘)."""
    _can(k, 0.80)


def fk_can_open(k):
    """숟가락 꽂힌 열린 통조림 (손 소품, 뚜껑은 뒤로 젖혀짐, 원점 = 바닥)."""
    s = 0.80
    _can(k, s, lid=False)
    _crisp(_lathe(k, [(0, 0.80 * s), (0.44 * s, 0.80 * s), (0.44 * s, 0.93 * s), (0.36 * s, 0.965 * s), (0, 0.98 * s)], "#f0b04c", sides=48, rough=0.35), 40)
    for a, c in ((200, "#f07a35"), (320, LEAF), (80, "#f07a35")):
        k.sphere(1.0, (0.22 * s * math.cos(math.radians(a)), 0.22 * s * math.sin(math.radians(a)), 0.985 * s), c, scale=(0.10 * s, 0.09 * s, 0.07 * s), rough=0.5)
    _pivot(k, "lid", (0, -0.50 * s, CAN_H * s), lambda kk: _crisp(_lathe(kk, [(0, -0.02), (0.44 * s, -0.02), (0.46 * s, 0.0), (0.46 * s, 0.03), (0.40 * s, 0.045), (0.36 * s, 0.02), (0, 0.02)], STEEL, center=(0, 0.46 * s, 0), sides=56, rough=0.32), 40), rot=(104, 0, 0))
    _pivot(k, "sp", (-0.10, 0.02, 0.50), lambda kk: _spoon(kk, 1.05), rot=(6, -20, 0))


def fk_note(k):
    """식량 장부판 (손 소품, 폭 1.5, 높이 1.95, 감빛 동그라미 여섯과 굵은 줄 셋, 원점 = 아래 가운데, 앞 +y)."""
    _bevel(_plate(k, 1.5, 1.9, 0.12, WOOD_DK, 0, -0.03, 0.95, 0.12, 0.8), 0.035)
    _bevel(_plate(k, 1.30, 1.62, 0.09, "#fbf3dd", 0, 0.045, 0.88, 0.06, 0.9), 0.02)
    _bevel(_plate(k, 0.62, 0.24, 0.24, STEEL_DK, 0, 0.055, 1.82, 0.08, 0.35), 0.04)
    for j in range(3):
        z = 1.40 - 0.44 * j
        for i in range(2):
            _pivot(k, "dot", (0.44 - 0.28 * i, 0.09, z), lambda kk: _polar(kk, lambda a, b, c: 1 / math.sqrt((a / 0.115) ** 2 + (b / 0.055) ** 2 + (c / 0.115) ** 2), CAN, (0, 0, 0), 32, 16, rough=0.55))
        _stube(k, [(-0.06, 0.095, z), (-0.28, 0.095, z), (-0.50, 0.095, z)], 0.048, INK, n=4, sides=12, rough=0.7)


def fk_torch(k):
    """손전등 (손 소품, 길이 1.5, 앞(+y)으로 비춤, 원점 = 손잡이 가운데)."""
    def b(kk):
        _crisp(_lathe(kk, [(0, -0.62), (0.15, -0.62), (0.19, -0.57), (0.19, 0.38), (0.33, 0.62), (0.36, 0.66), (0.36, 0.86), (0.31, 0.88), (0.29, 0.80), (0, 0.80)], "#e2a72e", sides=56, rough=0.4), 40)
        _crisp(_lathe(kk, [(0, 0.70), (0.255, 0.70), (0.255, 0.85), (0.16, 0.90), (0, 0.92)], "#fff6cf", sides=48, rough=0.3, emit=2.2), 50)
        for z in (-0.40, 0.30):
            kk.torus(0.19, 0.045, (0, 0, z), "#3c4454", seg=48, ring=12, rough=0.6)
    _pivot(k, "t", (0, 0, 0), b, rot=(-90, 0, 0))
    _box_b(k, (0.13, 0.26, 0.10), (0, 0.10, 0.21), "#c65a45", 0.03)


def fk_shovel(k):
    """삽 (손 소품, 길이 4.0, 날이 아래, 원점 = 날 끝)."""
    _shovel(k, 4.0)


def fk_bowl(k):
    """수프 그릇 (손 소품, 지름 1.25, 김 없음, 원점 = 바닥, 손 위에 얹힘)."""
    _bowl(k, 0.60)


# ------------------------------------------------------------------ 목록
NAMES = ("fk_shelf8 fk_shelf_go fk_count15 fk_wrist fk_wrist_bow fk_crack fk_paper fk_breath fk_breath_r fk_breath1 fk_breath1_r "
         "fk_snowfall fk_storm fk_dust fk_slab fk_box fk_box_open fk_pots fk_feast fk_spark fk_shovels fk_petals fk_steam fk_bang "
         "fk_can fk_can_open fk_note fk_torch fk_shovel fk_bowl").split()
_NS_PART = ("steam", "breath", "flake", "spark_")             # 김·눈발·빛은 그림자를 안 만듦


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
        for o in k.root.children_recursive:
            q, ns = o, False
            while q is not None and not ns:
                ns = q.name.startswith(_NS_PART)
                q = q.parent
            if ns:
                o.visible_shadow = False
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}

_R90 = (-90.0, 0.0, 0.0)
SIZES = {
    "fk_shelf8": dict(size=(6.3, 1.9, 4.4)), "fk_shelf_go": dict(size=(4.9, 1.9, 6.4)), "fk_count15": dict(size=(6.3, 2.2, 9.1)),
    "fk_wrist": dict(size=(4.8, 2.6, 5.4)), "fk_wrist_bow": dict(size=(4.8, 2.6, 5.4)), "fk_crack": dict(size=(6.9, 2.0, 8.2)), "fk_paper": dict(size=(5.8, 0.7, 7.5)),
    "fk_breath": dict(size=(2.2, 1.5, 1.6)), "fk_breath_r": dict(size=(2.2, 1.5, 1.6)), "fk_breath1": dict(size=(2.2, 1.5, 1.6)), "fk_breath1_r": dict(size=(2.2, 1.5, 1.6)),
}
SIZES.update({
    "fk_snowfall": dict(size=(12.4, 7.0, 10.4)), "fk_storm": dict(size=(14.6, 7.0, 10.6)), "fk_dust": dict(size=(8.2, 4.2, 9.2)), "fk_slab": dict(size=(9.2, 6.6, 1.6)),
    "fk_box": dict(size=(2.8, 2.0, 1.8)), "fk_box_open": dict(size=(2.7, 1.9, 2.1)), "fk_pots": dict(size=(7.2, 2.2, 1.7)), "fk_feast": dict(size=(8.4, 2.3, 1.9)),
    "fk_spark": dict(size=(6.2, 1.0, 5.0)), "fk_shovels": dict(size=(3.8, 2.2, 4.3)), "fk_petals": dict(size=(12.0, 7.0, 9.2)), "fk_steam": dict(size=(1.6, 0.8, 2.6)), "fk_bang": dict(size=(4.6, 0.2, 4.6)),
    "fk_can": dict(size=(0.86, 0.86, 0.9), hand=True, grip=(0.0, 0.50, -0.95), hold_rot=_R90),
    "fk_can_open": dict(size=(0.95, 0.95, 1.6), hand=True, grip=(0.0, 0.50, -0.95), hold_rot=_R90),
    "fk_note": dict(size=(1.5, 0.3, 1.95), hand=True, grip=(0.0, 0.05, -1.12), hold_rot=_R90),
    "fk_torch": dict(size=(0.72, 1.55, 0.72), hand=True, grip=(0.0, 0.0, -1.15), hold_rot=_R90),
    "fk_shovel": dict(size=(1.0, 0.4, 4.1), hand=True, grip=(0.0, -2.2, -0.75), hold_rot=_R90),
    "fk_bowl": dict(size=(1.3, 1.3, 0.62), hand=True, grip=(0.0, 0.50, -0.95), hold_rot=_R90),
})
