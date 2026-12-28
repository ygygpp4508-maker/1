# -*- coding: utf-8 -*-
"""39편 "방패만 100개 든 기사" 클로즈업 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 상표·작품·문장의 디자인을 닮지 않은 창작 소품. 글자는 엔진의 Black Han Sans (OFL), 한글만.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (sd_close_install.py, 38편 kk_close.py 의 도우미를 씀).
원점 = 바닥 가운데, 폭 6, 높이 7 안. 앞 = +y (카메라 쪽), 앞에서 보면 +x 가 화면 왼쪽. 장면 첫 프레임 = 1.
반짝임 방지: 같은 방향 면은 0.04 이상 띄우거나 둥근 면으로. 가는 선·촘촘한 무늬·반투명 없음. 사라짐은 크기 0.
"""
import math

import game_props as G
import kk_close as K

_plate, _prism, _round_rect, _lathe, _mesh = K._plate, K._prism, K._round_rect, K._lathe, K._mesh
_keys, _pivot, _ease = K._keys, K._pivot, K._ease
_curve, _stube, _blob, _crisp, _bevel, _ramp, _paint = K._curve, K._stube, K._blob, K._crisp, K._bevel, K._ramp, K._paint
_box_b, _puffy, _closed, _text = K._box_b, K._puffy, K._closed, K._text
TAU = 2 * math.pi

TEAL, CREAM, APRI, MUST = "#3F8C8A", "#E8D3A6", "#D98A5B", "#D0A13C"      # 방패 바탕 넷 (공통 규격)
SHADE = {TEAL: ("#3F8C8A", "#4a9896", "#37807e"), CREAM: ("#E8D3A6", "#efddb6", "#dcc592"), APRI: ("#D98A5B", "#e19768", "#cd7d50"), MUST: ("#D0A13C", "#daad4b", "#c39433")}
IRON, IRON_HI, IRON_DK = "#8d857b", "#aaa298", "#6d665f"                  # 회갈색 쇠
BOARD, BOARD_HI, LETTER = "#e9c48e", "#f2d5a6", "#3A2418"                 # 이름 나무판, 새긴 글자
BACK, BACK_HI, BATTEN, STRAP = "#a3744a", "#b1825a", "#7d5433", "#5d3a26"
STEEL, BRASS, GRIP = "#c4ccd6", "#c79a45", "#6d4630"
SKIN, SKIN2, SKIN3 = "#f2c4a0", "#e3ab84", "#c98d68"
NAVY, NAVY_HI, SASH = "#34456f", "#41547f", "#d0a13c"
ARMOR, ARMOR_HI, ARMOR_DK = "#5b9693", "#7db0ab", "#447773"
SOOT = ("#5d534c", "#6b6058", "#50473f")
SUN, SUN_DK = "#ffc93c", "#f2a922"
EARTH, EARTH_HI, GRASS = "#8a6242", "#9c7350", "#7da24a"
WATER, WATER_HI, WHITE = "#6fc4e8", "#c9eefa", "#fffaf0"
CLAY, CLAY_DK, DUST = "#c07a4e", "#9c5d38", "#dcc7a4"


# ================================================================== 방패 (지름 2.6 기준, 원점 = 가운데, 앞 +y)
def _puff(k, r, col, seed=0):
    """작고 통통한 먼지 덩이 (둥근 공 넷이 뭉침)."""
    for j, (x, y, z, q) in enumerate(((0, 0, 0, 1.0), (0.85, 0.1, -0.12, 0.72), (-0.80, 0.05, -0.15, 0.66), (0.15 * (-1) ** seed, -0.05, 0.62, 0.68))):
        k.sphere(q * r, (x * r, y * r, z * r), col, rough=0.95)


def _shield(k, col, name=None):
    R, T, n = 1.20, 0.28, 5
    P = 0.5 * T
    k.cyl(R - 0.03, 0.10, (0, 0, 0), "#4d3524", rot=(90, 0, 0), sides=72)          # 널 사이로 보이는 속
    w = 2 * R / n
    for i in range(n):
        a, b = -R + i * w + 0.018, -R + (i + 1) * w - 0.018
        ar = [math.acos(max(-1, min(1, v / R))) for v in (a, b)]
        up = [ar[1] + (ar[0] - ar[1]) * j / 12 for j in range(13)]
        O = [(R * math.cos(t), R * math.sin(t)) for t in up] + [(R * math.cos(t), -R * math.sin(t)) for t in up[::-1]]
        if i in (0, n - 1):                                                       # 끝 널: 한 점으로 모임
            O = [p for j, p in enumerate(O) if j == 0 or math.hypot(p[0] - O[j - 1][0], p[1] - O[j - 1][1]) > 1e-4]
            if math.hypot(O[0][0] - O[-1][0], O[0][1] - O[-1][1]) < 1e-4:
                O = O[:-1]
        c = SHADE[col][(0, 1, 2, 0, 1)[i]]
        _bevel(_prism(k, O, P - 0.055, c, "xz", 0.055 + (P - 0.055) / 2, rough=0.75), 0.028)
        _bevel(_prism(k, O, P - 0.055, (BACK, BACK_HI)[i % 2], "xz", -0.055 - (P - 0.055) / 2, rough=0.8), 0.028)
    _pivot(k, "rim", (0, 0, 0), lambda q: K.F.Y._ring(q, [(1.30, -0.13), (1.30, 0.13), (1.26, 0.18), (1.17, 0.18), (1.13, 0.14), (1.13, -0.14), (1.17, -0.18), (1.26, -0.18)], IRON, sides=96, rough=0.45, deg=60), rot=(90, 0, 0))
    for j in range(8):
        a = TAU * (j + 0.5) / 8
        k.sphere(1.0, (1.215 * math.cos(a), 0.18, 1.215 * math.sin(a)), IRON_HI, scale=(0.062, 0.05, 0.062), rough=0.4)
    if name is None:
        _pivot(k, "boss", (0, P, 0), lambda q: _lathe(q, [(0, 0.27), (0.10, 0.262), (0.18, 0.22), (0.235, 0.14), (0.25, 0.05), (0.31, 0.045), (0.33, 0.0), (0.31, -0.03), (0, -0.03)], IRON_HI, sides=56, rough=0.4), rot=(-90, 0, 0))
    elif name:
        _name(k, name, P)
    for z in (0.52, -0.52):                                                       # 뒷면: 가로대 둘과 가죽 손잡이
        _box_b(k, (1.86, 0.12, 0.24), (0, -P - 0.05, z), BATTEN, 0.03)
    _stube(k, [(0, -P - 0.02, 0.56), (0, -P - 0.30, 0.44), (0, -P - 0.40, 0.0), (0, -P - 0.30, -0.44), (0, -P - 0.02, -0.56)], [0.10, 0.10, 0.11, 0.10, 0.10], STRAP, 6, sides=18, rough=0.85)


def _name(k, name, P):
    _bevel(_plate(k, 1.9, 0.8, 0.14, BOARD, 0, P + 0.05, 0, 0.14, 0.7), 0.035)
    for s in (1, -1):
        k.sphere(1.0, (s * 0.83, P + 0.12, 0), IRON_DK, scale=(0.055, 0.045, 0.055), rough=0.5)
    _text(k, name, 0, P + 0.13, 0, 0.74, LETTER, th=0.022, tr=0.05, rough=0.8, emit=0.0)


BIG, CZ = 5.6 / 2.6, 3.15


def _big(k, col, name, nm="sh"):
    return _pivot(k, nm, (0, 0, CZ), lambda q: _shield(q, col, name), scale=BIG)


def sd_c_mari(k):
    """"마리" 이름 방패 정면 (지름 5.6, 살구색)."""
    _big(k, APRI, "마리")


def sd_c_toto(k):
    """"토토" 이름 방패 정면 (지름 5.6, 크림색)."""
    _big(k, CREAM, "토토")


def sd_c_roan(k):
    """"로안" 이름 방패 정면 (지름 5.6, 청록). 1 -> 20 에 그을음과 먼지가 왼쪽부터 걷히며 이름이 또렷해짐."""
    _big(k, TEAL, "로안")
    R0 = 1.115 * BIG

    def sheet(q, b):                                                              # 그을음 한 겹: 화면 왼쪽(+x)부터 b 까지 걷힘
        NZ, NX = 56, 72
        V, F, C = [], [], []
        for i in range(NZ + 1):
            z = R0 * 0.997 * math.sin(math.pi / 2 * (2 * i / NZ - 1))
            xr = math.sqrt(max(0.0, R0 * R0 - z * z))
            e = min(xr, max(-xr, b + 0.20 * math.sin(2.1 * z + 0.6) + 0.11 * math.sin(4.7 * z + 2)))
            for j in range(NX + 1):
                x = -xr + (e + xr) * (1 - (1 - j / NX) ** 1.35)
                d = max(abs(x) / BIG - 0.97, abs(z) / BIG - 0.42) * BIG            # 이름판 위에서는 도톰하게 올라탐
                up = _ease(1 - d / 0.16)
                n = 0.5 + 0.25 * math.sin(1.9 * x + 1.3 * z) + 0.25 * math.sin(3.1 * z - 1.2 * x + 1)
                h = (0.075 + 0.045 * n) * _ease((e - x) / 0.20) * _ease((xr - abs(x)) / 0.10) - 0.03
                V.append((x, 0.145 * BIG + (0.292 - 0.145) * BIG * up + h, z)), C.append(n)
        m = NX + 1
        F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(NZ) for j in range(NX)]
        ob = _mesh(q, V, F, SOOT[0], 0.95)
        _paint(ob, lambda x, y, z: _ramp([(0, "#4d453f"), (0.5, "#665b53"), (1, "#857868")], 0.5 + 0.25 * math.sin(1.9 * x + 1.3 * z) + 0.25 * math.sin(3.1 * z - 1.2 * x + 1)), rough=0.95)

    def edge(f):
        return R0 + 0.35 - (2 * R0 + 0.75) * _ease((f - 2.0) / 17.0) ** 0.92
    for f in range(1, 20):
        s = _pivot(k, "soot%d" % f, (0, 0, CZ), lambda q: sheet(q, edge(f)))
        K_ = [(1, (1.0 if f == 1 else 0.0,) * 3)] + ([(f, (1.0,) * 3)] if f > 1 else []) + [(f + 1, (0.0,) * 3)]
        _keys(s, "scale", K_, "CONSTANT")
    for i in range(22):                                                           # 걷히는 자리에서 떨어지는 먼지 덩이
        f0 = 3 + 14.0 * i / 21
        z = 1.75 * math.sin(2.4 * i + 0.5)
        x = max(-2.0, min(2.1, edge(f0)))
        d = _pivot(k, "dust%d" % i, (x, 0.8, CZ + z), lambda q: _puff(q, 0.13 + 0.035 * (i % 3), ("#857868", "#6b6058", "#9a8c7a")[i % 3], i))
        D = []
        for f in range(1, 21):
            u = min(1.0, max(0.0, (f - f0) / 6.0))
            D.append((f, u, math.sin(math.pi * u) ** 0.7 if 0 < u < 1 else 0.0))
        _keys(d, "location", [(f, (x - 0.75 * u, 0.75 + 0.7 * u, CZ + z + 0.35 * u - 1.3 * u * u)) for f, u, s in D], "LINEAR")
        _keys(d, "scale", [(f, (s,) * 3) for f, u, s in D], "LINEAR")


def sd_c_names(k):
    """이름 방패 아홉 장이 3 x 3 으로 1 -> 24 에 하나씩 톡톡. 맨 끝(화면 오른쪽 아래)은 돌려 놓은 빈 뒷면."""
    N = ("마리", "토토", "하나", "두리", "만수", "보미", "달래", "산이", None)
    C = (APRI, CREAM, TEAL, MUST, APRI, TEAL, CREAM, MUST, TEAL)
    s0 = 1.94 / 2.6
    for i, (nm, c) in enumerate(zip(N, C)):
        x, z = 2.02 - 2.02 * (i % 3), 5.42 - 2.10 * (i // 3)
        p = _pivot(k, "nm%d" % i, (x, 0, z), lambda q: _pivot(q, "in", (0, 0, 0), lambda w: _shield(w, c, nm or ""), rot=(0, 0, 0 if nm else 180)), scale=s0)
        f0 = 1 + int(round(2.4 * i))
        S = ([(1, 0.0)] if f0 > 1 else []) + [(f0, 0.0 if f0 > 1 else 0.35), (f0 + 1, 0.75), (f0 + 2, 1.12), (f0 + 3, 1.05), (f0 + 4, 0.98), (f0 + 5, 1.0)]
        _keys(p, "scale", [(f, (s * s0,) * 3) for f, s in dict(S).items()], "LINEAR")


def sd_c_bram(k):
    """완성된 "브람" 방패 (겨자색). 1 -> 14 에 뒤에서 앞으로 돌아서며 보임."""
    p = _big(k, MUST, "브람")
    _keys(p, "rotation_euler", [(1, (0, 0, -180)), (2, (0, 0, -174)), (3, (0, 0, -156)), (4, (0, 0, -130)), (5, (0, 0, -100)), (6, (0, 0, -70)), (7, (0, 0, -43)), (8, (0, 0, -20)), (9, (0, 0, -4)), (10, (0, 0, 5)), (11, (0, 0, 6)), (12, (0, 0, 3.5)), (13, (0, 0, 1)), (14, (0, 0, 0))], "LINEAR", deg=True)


# ================================================================== 손
def _fist(k, skin, rc=0.2, cloth=NAVY, trim=SASH, L=3.0, arm=(0, 0, 0)):
    """막대를 쥔 주먹. 막대 = 원점을 지나는 z 축 (반지름 rc). 팔은 +x 로 나가고 손가락이 앞(+y)을 감쌈. arm = 팔 기울기(도)."""
    R = rc + 0.13
    B = []
    for i in range(4):
        z = 0.42 - 0.28 * i
        nj = max(15, int(18 * R / 0.33 * 0.6))
        for j in range(nj):
            a = math.radians(-18 + (236 if rc < 0.5 else 172) * j / (nj - 1))
            B.append((R * math.cos(a), R * math.sin(a), z - 0.02 * j / nj, 0.165, 0.165, 0.155))
    for j in range(7):                                                            # 손등
        for i in range(4):
            u = j / 6
            B.append((R + 0.04 + 0.62 * u, -0.05, (0.40 - 0.27 * i) * (1 - 0.30 * u), 0.24, 0.25, 0.22))
    for j in range(11):                                                           # 엄지
        a = math.radians(5 + 128 * j / 10)
        B.append(((R + 0.10) * math.cos(a), (R + 0.12) * math.sin(a), 0.62 - 0.10 * j / 10, 0.165, 0.165, 0.165))
    B += [(R + 0.12 + 0.05 * j, 0.0, 0.46 + 0.012 * j, 0.22) for j in range(6)]
    _blob(k, B, skin, voxel=0.036, smooth=5, rough=0.6)

    def a(q):
        _stube(q, [(-0.25, 0, 0), (0.1, 0, 0), (0.5, 0, 0)], [0.36, 0.37, 0.38], skin, 3, sides=28, rough=0.6)
        if cloth:
            _pivot(q, "sl", (0.30, 0, 0), lambda w: K._sleeve(w, L / 0.56, cloth, 0.98, trim), rot=(0, 0, 90), scale=0.56)
        else:                                                                     # 청록 쇠 팔목
            _pivot(q, "gt", (0.22, 0, 0), lambda w: _crisp(_lathe(w, [(0, 0.05), (0.50, 0.05), (0.58, 0.0), (0.62, 0.08), (0.60, 0.20), (0.50, 0.36), (0.49, 0.7), (0.56, L - 0.1), (0.50, L), (0, L)], ARMOR, sides=48, rough=0.42), 50), rot=(0, 90, 0))
            _pivot(q, "gb", (0.92, 0, 0), lambda w: w.torus(0.51, 0.075, (0, 0, 0), ARMOR_HI, seg=56, ring=12, rough=0.4), rot=(0, 90, 0))
    return _pivot(k, "arm", (R + 0.62, -0.05, -0.02), a, rot=arm)


# ================================================================== 칼과 창
def _blade(k, C, w0, col=STEEL, th=0.075, old=False, tw=0.0):
    """가운데 줄 C [(x, z)] 를 따라가는 납작한 칼날 (끝이 뾰족). 넓은 면이 앞을 향하되 tw 만큼 비틂 (도)."""
    n = len(C)
    V, F, m = [], [], 8
    ct, st = math.cos(math.radians(tw)), math.sin(math.radians(tw))
    for i, (x, z) in enumerate(C):
        a, b = C[max(0, i - 1)], C[min(n - 1, i + 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dz)
        nx, nz = -dz / l, dx / l
        u = i / (n - 1)
        w = w0 * (1 - 0.14 * u) * (1.0 if u < 0.84 else max(0.03, 1 - ((u - 0.84) / 0.16) ** 1.7))
        if old and i % 5 == 3 and 0.2 < u < 0.8:
            w *= 0.90
        t = th * min(1.0, 0.25 + (1 - u) * 6)
        for e, g in ((1, 0), (0.93, 0.35), (0, 1), (-0.93, 0.35), (-1, 0), (-0.93, -0.35), (0, -1), (0.93, -0.35)):
            p, q = e * w, g * t
            V.append((x + nx * (p * ct - q * st), p * st + q * ct, z + nz * (p * ct - q * st)))
    F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]
    F += [tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))]
    return _crisp(_mesh(k, V, F, col, 0.5 if old else 0.35), 12)


def _hilt(k, old=False):
    """자루와 날밑 (원점 = 날이 나오는 자리, 날은 +z 쪽)."""
    b = "#8f7a55" if old else BRASS
    _stube(k, [(-0.78, 0, 0.06), (-0.4, 0, -0.05), (0, 0, -0.08), (0.4, 0, -0.05), (0.78, 0, 0.06)], [0.15, 0.13, 0.17, 0.13, 0.15], b, 5, sides=22, rough=0.4)
    for s in (1, -1):
        k.sphere(0.175, (s * 0.80, 0, 0.07), b, rough=0.4)
    _stube(k, [(0, 0, -0.1), (0, 0, -0.65), (0, 0, -1.25)], [0.155, 0.17, 0.155], GRIP, 4, sides=22, rough=0.85)
    k.sphere(0.24, (0, 0, -1.40), b, rough=0.4)


def _straight(L, n=26):
    return [(0, L * i / n) for i in range(n + 1)]


def _sparks(k, c, f0, n=7, cols=(SUN, "#fff0c0", "#f59a3c"), R=1.7, seed=0):
    """굵은 불똥 (작은 네모 별)이 튀었다 사라짐."""
    for i in range(n):
        a = math.radians(-20 + 230 * i / (n - 1) + 11 * math.sin(3 * i + seed))
        r = 0.20 + 0.06 * (i % 3)
        O = [((r if j % 2 == 0 else 0.42 * r) * math.cos(TAU * j / 8), (r if j % 2 == 0 else 0.42 * r) * math.sin(TAU * j / 8)) for j in range(8)]
        p = _pivot(k, "spark%d" % i, c, lambda q: _puffy(q, O, (0, 0), 0.09, cols[i % 3], 0.5, emit=0.5, n=5))
        D = [(1, 0, 0), (f0 - 1, 0, 0), (f0, 0.25, 0.9), (f0 + 2, 0.62, 1.15), (f0 + 4, 0.86, 0.8), (f0 + 6, 1.0, 0.3), (f0 + 7, 1.05, 0)]
        q = R * (0.8 + 0.25 * (i % 2))
        _keys(p, "location", [(f, (c[0] + q * u * math.cos(a), c[1] + 0.35 * u, c[2] + q * u * math.sin(a) - 0.35 * u * u)) for f, u, s in D], "LINEAR")
        _keys(p, "scale", [(f, (s,) * 3) for f, u, s in D], "LINEAR")


SHC, SHY = (-1.12, -0.55, 3.35), -38                                             # 비스듬히 선 방패
HIT = (-1.12 + 0.62 * 0.62, -0.55 + 0.62 * 0.79, 3.35)                           # 부딪는 자리 (쇠꼭지 끝)


def _target(k, kick):
    """부딪힐 때 살짝 밀리는 청록 방패 (지름 4.2)."""
    p = _pivot(k, "sh", SHC, lambda q: _shield(q, TEAL), rot=(0, 0, SHY), scale=4.2 / 2.6)
    _keys(p, "location", [(f, (SHC[0] - 0.62 * d, SHC[1] - 0.2 * d, SHC[2])) for f, d in kick], "LINEAR")
    return p


KICK = [(1, 0), (4, 0), (5, 0.16), (6, 0.12), (7, 0.05), (8, 0.0), (9, -0.03), (10, 0)]


def _bent(A, L=3.5, n=40):
    """총 A(라디안) 만큼 활처럼 휜 가운데 줄: 손잡이에서 시작. 끝을 잇는 곧은 줄이 늘 -x 방향. -> (점들, 시작 방향각)"""
    ch = math.pi                                                                  # 화면에서 오른쪽 (-x)
    P, x, z = [(0, 0)], 0.0, 0.0
    for i in range(n):
        t = ch - A / 2 + A * (i + 0.5) / n
        x, z = x + L / n * math.cos(t), z + L / n * math.sin(t)
        P.append((x, z))
    return P, ch - A / 2


def sd_c_bend(k):
    """칼이 방패를 치고(4) 활처럼 휨 (8 에 가장 휘고 16 까지 띠용 떨다 멈춤)."""
    _target(k, KICK)
    q0 = [(1, 0, 3.0), (2, 0, 2.1), (3, 0, 0.95), (4, 0, 0.0), (5, 46, 0), (6, 92, 0), (7, 128, 0), (8, 146, 0), (9, 132, 0), (10, 115, 0), (11, 108, 0), (12, 112, 0), (13, 120, 0), (14, 125, 0), (15, 124, 0), (16, 122, 0)]
    tip = (HIT[0] + 0.03, HIT[1] + 0.10, HIT[2])
    HL, HR, ms = [], [], {}
    for f, A, off in q0:
        P, a0 = _bent(-math.radians(A))
        ex, ez = P[-1]
        d = dict(KICK).get(f, 0)
        hx, hz = tip[0] - 0.62 * d - ex + off, tip[2] - ez + 0.12 * off
        HL.append((f, (hx, tip[1], hz)))
        HR.append((f, (0, 90 - math.degrees(a0), 0)))
        if A not in ms:
            ms[A] = _pivot(k, "bl%d" % A, (0, 0, 0), lambda w: _blade(w, P, 0.34, tw=24))
        ms[A]["f"] = 1
    for A, ob in ms.items():
        del ob["f"]
        _keys(ob, "location", HL, "LINEAR")
        _keys(ob, "scale", [(f, (1.0,) * 3 if A == B else (0.0,) * 3) for f, B, _ in q0], "CONSTANT")

    AR = {}

    def hand(q):
        _hilt(q)
        _pivot(q, "fist", (0, 0, -0.66), lambda w: AR.setdefault("a", _fist(w, SKIN, 0.17, L=4.8, arm=(0, 84, 0))))
    h = _pivot(k, "hand", (0, 0, 0), hand)
    _keys(AR["a"], "rotation_euler", [(f, (0, 84 + 0.72 * A / 2, 0)) for f, A, _ in q0], "LINEAR", deg=True)
    _keys(h, "location", HL, "LINEAR"), _keys(h, "rotation_euler", HR, "LINEAR", deg=True)
    _sparks(k, (HIT[0] + 0.15, HIT[1] + 0.35, HIT[2]), 4)


def _spearhead(k):
    """창날과 물림쇠 (원점 = 자루 끝, +z 로)."""
    _lathe(k, [(0, -0.28), (0.20, -0.28), (0.215, -0.1), (0.19, 0.16), (0.12, 0.26), (0, 0.26)], BRASS, sides=36, rough=0.4)
    O = [(0, 1.45), (0.16, 1.12), (0.33, 0.72), (0.36, 0.48), (0.24, 0.28), (0.10, 0.18), (-0.10, 0.18), (-0.24, 0.28), (-0.36, 0.48), (-0.33, 0.72), (-0.16, 1.12)]
    V = [(0, 0.10, 0.6), (0, -0.10, 0.6)] + [(x, 0, z) for x, z in O]
    n = len(O)
    _crisp(_mesh(k, V, [(s, 2 + i, 2 + (i + 1) % n) for s in (0, 1) for i in range(n)], STEEL, 0.35), 12)


def _splint(k, sg, seed):
    """부러진 자루 끝의 뾰족한 나뭇결 다섯 (밝은 속살)."""
    for i in range(5):
        a = TAU * i / 5 + seed
        h = 0.26 + 0.14 * ((i * 3) % 4) / 3
        _stube(k, [(0.075 * math.cos(a), 0.075 * math.sin(a), -sg * 0.08), (0.08 * math.cos(a), 0.08 * math.sin(a), sg * 0.5 * h), (0.09 * math.cos(a), 0.09 * math.sin(a), sg * h)], [0.085, 0.06, 0.012], "#f0cd94", 3, sides=10, rough=0.8)


def sd_c_break(k):
    """창이 방패를 치고(4) 뚝 부러짐: 창날 쪽 도막은 빙글 떠서 바닥에 떨어지고(13) 조각이 튐 (18 에 다 멈춤)."""
    _target(k, KICK)
    SH = "#b98452"
    tip = (HIT[0] + 0.03, HIT[1] + 0.05, HIT[2])
    a = 8                                                                         # 창이 살짝 위로 향함
    ux, uz = -math.cos(math.radians(a)), math.sin(math.radians(a))
    X = [(1, 3.0), (2, 2.1), (3, 0.95), (4, 0.0)]

    def rear(q):                                                                  # z = 창 방향, 원점 = 부러지는 자리
        _stube(q, [(0, 0, -3.0), (0, 0, -1.5), (0, 0, 0.0)], [0.165] * 3, SH, 6, sides=26, rough=0.7)
        _splint(q, 1, 0.3)
        _pivot(q, "f1", (0, 0, -1.55), lambda w: _fist(w, SKIN2, 0.165, L=3.4, arm=(0, 78, 0)))
    r = _pivot(k, "rear", (0, 0, 0), rear)
    b0 = 2.05                                                                     # 창끝에서 부러지는 자리까지
    M = [(f, tip[0] - ux * (b0 + o), tip[2] - uz * (b0 + o), 0) for f, o in X] + [(5, tip[0] - ux * 1.72, tip[2] - uz * 1.72 - 0.05, 6), (6, tip[0] - ux * 1.75, tip[2] - uz * 1.7 - 0.28, 13), (8, tip[0] - ux * 1.95, tip[2] - uz * 1.95 - 0.55, 19), (10, tip[0] - ux * 2.0, tip[2] - uz * 2.0 - 0.50, 17), (13, tip[0] - ux * 2.0, tip[2] - uz * 2.0 - 0.52, 18)]
    _keys(r, "location", [(f, (x, tip[1], z)) for f, x, z, g in M], "LINEAR")
    _keys(r, "rotation_euler", [(f, (0, -(90 - a) + -g, 0)) for f, x, z, g in M], "LINEAR", deg=True)

    def front(q):
        _stube(q, [(0, 0, 0.0), (0, 0, 0.4), (0, 0, 0.65)], [0.165] * 3, SH, 4, sides=26, rough=0.7)
        _splint(q, -1, 0.9)
        _pivot(q, "hd", (0, 0, 0.62), _spearhead)
    p = _pivot(k, "front", (0, 0, 0), front)
    W = [(f, tip[0] - ux * (b0 + o), tip[1], tip[2] - uz * (b0 + o), -(90 - a)) for f, o in X]
    x0, z0 = W[-1][1], W[-1][3]
    fl = [(5, 0.05, 0.75, 42), (6, 0.12, 1.35, 92), (7, 0.2, 1.7, 142), (8, 0.27, 1.75, 192), (9, 0.33, 1.45, 240), (10, 0.38, 0.75, 285), (11, 0.42, -0.35, 322), (12, 0.45, -1.7, 345)]
    W += [(f, x0 + 0.3 * u, tip[1] + 2.4 * u, z0 + h, -(90 - a) + g) for f, u, h, g in fl]
    W += [(13, x0 + 0.15, tip[1] + 1.15, 0.38, 272), (14, x0 + 0.17, tip[1] + 1.18, 0.64, 279), (15, x0 + 0.19, tip[1] + 1.2, 0.62, 277), (16, x0 + 0.2, tip[1] + 1.2, 0.38, 272), (18, x0 + 0.2, tip[1] + 1.2, 0.38, 272)]
    _keys(p, "location", [(f, (x, y, z)) for f, x, y, z, g in W], "LINEAR")
    _keys(p, "rotation_euler", [(f, (0, g, 0)) for f, x, y, z, g in W], "LINEAR", deg=True)
    for i in range(9):                                                            # 나뭇조각
        an = math.radians(10 + 160 * i / 8)
        c = _pivot(k, "chip%d" % i, (x0, tip[1], z0), lambda q: _box_b(q, (0.36 - 0.03 * (i % 3), 0.13, 0.12), (0, 0, 0), ("#f0cd94", SH)[i % 2], 0.03))
        D = [(1, 0, 0), (4, 0, 0), (5, 0.18, 1), (7, 0.48, 1), (9, 0.72, 1), (12, 1.0, 0.8), (15, 1.2, 0)]
        q = 1.5 + 0.4 * (i % 3)
        _keys(c, "location", [(f, (x0 + q * u * math.cos(an), tip[1] + 0.8 * u, z0 + 1.7 * u * math.sin(an) + 0.6 * u - 1.9 * u * u)) for f, u, s in D], "LINEAR")
        _keys(c, "rotation_euler", [(f, (90 * u * (i % 2), 220 * u + 40 * i, 60 * u)) for f, u, s in D], "LINEAR", deg=True)
        _keys(c, "scale", [(f, (s,) * 3) for f, u, s in D], "LINEAR")
    _sparks(k, (HIT[0] + 0.15, HIT[1] + 0.35, HIT[2]), 4, n=5, R=1.3, seed=2)


# ================================================================== 물 따르기
def _cuphand(k):
    """컵 옆(+x)과 뒤를 받치고 네 손가락으로 앞을 감싼 손. 손가락 사이로 컵이 보임 (원점 = 컵 바닥 가운데)."""
    def rad(z):
        return 0.80 + 0.068 * z
    B = []
    for z, z1, end, w in ((1.36, 1.40, 112, 0.150), (0.985, 0.985, 128, 0.155), (0.61, 0.58, 122, 0.150), (0.25, 0.20, 100, 0.138)):
        for j in range(34):
            u = j / 33
            a = math.radians(-6 + (end + 6) * u)
            g = w * (1 + 0.07 * math.cos(TAU * 2.2 * u)) * (1 - 0.10 * u)          # 마디가 살짝 도톰, 끝은 둥글게
            zz = z + (z1 - z) * u + 0.05 * (0.8 - z) * (1 - u) ** 2
            R = rad(zz) + 0.115
            B.append((R * math.cos(a), R * math.sin(a), zz, g))
    for j in range(9):                                                            # 손바닥과 손등 (컵 옆에서 뒤로)
        a = math.radians(-62 + 66 * j / 8)
        for i in range(6):
            z = 0.26 + 1.08 * i / 5
            R = rad(z) + 0.18
            B.append((R * math.cos(a), R * math.sin(a), z, 0.20))
    for j in range(8):                                                            # 손목으로 모임
        u = j / 7
        for i in range(4):
            B.append((1.05 + 0.62 * u, -0.22 + 0.08 * u, 0.80 - 0.32 * u + (i - 1.5) * (0.30 - 0.12 * u), 0.25 - 0.01 * u))
    for j in range(12):                                                           # 엄지: 뒤에서 위로 받침
        a = math.radians(-40 - 62 * j / 11)
        B.append(((rad(1.4) + 0.13) * math.cos(a), (rad(1.4) + 0.13) * math.sin(a), 1.22 + 0.20 * j / 11, 0.165))
    _blob(k, B, SKIN, voxel=0.032, smooth=3, rough=0.6)

    def a(q):
        _stube(q, [(-0.25, 0, 0), (0.1, 0, 0), (0.5, 0, 0)], [0.36, 0.37, 0.38], SKIN, 3, sides=28, rough=0.6)
        _pivot(q, "sl", (0.30, 0, 0), lambda w: K._sleeve(w, 3.2 / 0.56, NAVY, 0.98, SASH), rot=(0, 0, 90), scale=0.56)
    _pivot(k, "arm", (1.62, -0.14, 0.50), a, rot=(0, 32, 0))


def sd_c_water(k):
    """기사가 물병에서 병사의 나무 컵으로 물을 쪼르르 (48 반복)."""
    CX, CT = 1.05, 2.72                                                           # 컵 가운데 x, 컵 위 z

    def cup(q):
        _crisp(_lathe(q, [(0, 0), (0.72, 0), (0.80, 0.08), (0.90, 1.55), (0.98, 1.66), (0.92, 1.74), (0.80, 1.70), (0.76, 1.55), (0.72, 0.9), (0, 0.9)], "#a86f42", sides=64, rough=0.7), 50)
        for z, r in ((0.34, 0.855), (1.18, 0.915)):
            q.torus(r, 0.075, (0, 0, z), "#d9b071", seg=64, ring=12, rough=0.6)
        w = _pivot(q, "wt", (0, 0, 1.42), lambda e: K._wavy(e, 0.765))
        _keys(w, "rotation_euler", [(f, (4 * math.sin(TAU * (f - 1) / 12), 5 * math.cos(TAU * (f - 1) / 12), 0)) for f in range(1, 50, 2)], "LINEAR", cyc=True, deg=True)
        _cuphand(q)
    c = _pivot(k, "cup", (CX, 0, CT - 1.74), cup)
    _keys(c, "location", [(f, (CX, 0, CT - 1.74 - 0.03 * math.sin(TAU * (f - 1) / 24))) for f in range(1, 50, 2)], "LINEAR", cyc=True)
    LX, LZ = 0.52, 4.98                                                           # 물병 주둥이

    def jug(q):                                                                   # 원점 = 주둥이 끝, 병은 -x 로 기울어 누움
        def b(e):
            _crisp(_lathe(e, [(0, 0), (0.75, 0), (0.92, 0.10), (1.22, 0.7), (1.25, 1.15), (1.0, 1.75), (0.62, 2.15), (0.55, 2.45), (0.66, 2.75), (0.62, 2.84), (0.52, 2.80), (0.44, 2.5), (0, 2.45)], CLAY, sides=72, rough=0.55), 50)
            e.torus(1.255, 0.07, (0, 0, 0.95), "#e8b98a", seg=80, ring=12, rough=0.6)
            e.torus(0.575, 0.07, (0, 0, 2.42), CLAY_DK, seg=56, ring=12, rough=0.6)
            _stube(e, [(-0.55, 0, 2.35), (-1.15, 0, 2.45), (-1.62, 0, 1.95), (-1.65, 0, 1.4), (-1.12, 0, 0.95)], [0.13, 0.15, 0.16, 0.15, 0.13], CLAY_DK, 6, sides=20, rough=0.6)
            _pivot(e, "fist", (-1.64, 0, 1.66), lambda w: _pivot(w, "m", (0, 0, 0), lambda z: _fist(z, SKIN2, 0.16, cloth=None, L=2.8, arm=(0, 10, 0)), rot=(0, 0, 0)), rot=(180, 0, 180))
        _pivot(q, "body", (0, 0, 0), lambda e: _pivot(e, "off", (-0.60, 0, -2.80), b), rot=(0, 68, 0))
    j = _pivot(k, "jug", (LX, 0, LZ), jug)
    _keys(j, "rotation_euler", [(f, (0, 1.6 * math.sin(TAU * (f - 1) / 48), 0)) for f in range(1, 50, 2)], "LINEAR", cyc=True, deg=True)
    P = _curve([(LX - 0.40, 0, LZ + 0.06), (LX + 0.10, 0, LZ + 0.02), (LX + 0.34, 0, LZ - 0.42), (CX - 0.10, 0, 3.9), (CX, 0, 3.2), (CX, 0, CT - 0.42)], 8)
    n = len(P)
    _pivot(k, "stream", (0, 0, 0), lambda q: _stube(q, P, [0.21 - 0.075 * i / (n - 1) for i in range(n)], WATER, 1, sides=22, rough=0.12, emit=0.12))
    for i in range(6):                                                            # 흘러내리는 물결 덩이
        b = _pivot(k, "drop%d" % i, P[0], lambda q: q.sphere(1.0, (0, 0, 0), ("#86cfee", "#7bcaeb")[i % 2], scale=(0.175, 0.19, 0.34), rough=0.12, emit=0.2))
        KL, KS = [], []
        for f in range(1, 50):
            u = (2 * (f - 1) / 48 + i / 6) % 1.0
            v = (0.35 * u + 0.65 * u * u) * (n - 1)
            a = min(n - 2, int(v))
            t = v - a
            s = min(1.0, u / 0.12, (1 - u) / 0.10)
            KL.append((f, tuple(P[a][c] + (P[a + 1][c] - P[a][c]) * t for c in range(3)))), KS.append((f, (max(0.0, s),) * 3))
        _keys(b, "location", KL, "LINEAR", cyc=True), _keys(b, "scale", KS, "LINEAR", cyc=True)
    for i in range(6):                                                            # 컵에서 톡톡 튀는 방울
        a, ph, r = TAU * i / 6 + 0.5, i * 0.37 % 1.0, 0.085 + 0.02 * (i % 2)
        d = _pivot(k, "dropb%d" % i, (CX, 0, CT), lambda q: q.sphere(r, (0, 0, 0), WATER, rough=0.12, emit=0.2))
        KL, KS = [], []
        for f in range(1, 50):
            u = (2 * (f - 1) / 48 + ph) % 1.0
            v = min(1.0, u / 0.5)
            KL.append((f, (CX + 0.62 * v * math.cos(a), 0.62 * v * math.sin(a), CT - 0.28 + 2.3 * v * (1 - v)))), KS.append((f, (max(0.0, min(1.0, v / 0.2, (1 - v) / 0.2)),) * 3))
        _keys(d, "location", KL, "LINEAR", cyc=True), _keys(d, "scale", KS, "LINEAR", cyc=True)


# ================================================================== 떨어지는 칼, 꽂힌 칼
def sd_c_drop(k):
    """칼이 바닥에 떨어져(6) 살짝 튀고 눕는다 (12 에 멈춤)."""
    def sw(q):
        _pivot(q, "b", (0, 0, 0), lambda w: _blade(w, _straight(3.6), 0.40, th=0.09))
        _hilt(q)
    p = _pivot(k, "sword", (0, 0, 5), lambda q: _pivot(q, "o", (0, 0, -1.05), sw))
    # 누운 자세: 날이 화면 오른쪽(-x), 넓은 면이 비스듬히 위·앞을 봄
    L = [(1, 0.55, 6.1, -38, 0), (2, 0.5, 5.75, -46, 2), (3, 0.42, 5.1, -56, 5), (4, 0.32, 4.1, -68, 9), (5, 0.2, 2.65, -82, 14), (6, 0.08, 0.91, -97, 20), (7, 0.02, 1.35, -96, 17), (8, -0.03, 1.55, -90, 14), (9, -0.05, 1.42, -84, 16), (10, -0.06, 1.03, -86, 22), (11, -0.06, 1.10, -88.5, 23), (12, -0.06, 1.03, -86, 22)]
    _keys(p, "location", [(f, (x, 0.3, z)) for f, x, z, a, b in L], "LINEAR")
    _keys(p, "rotation_euler", [(f, (-2.6 * b, a, 0)) for f, x, z, a, b in L], "LINEAR", deg=True)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        r = 0.24 + 0.05 * (i % 3)
        d = _pivot(k, "dust%d" % i, (0, 0.3, 0.2), lambda q: _puff(q, 1.15 * r, DUST, i))
        D = [(1, 0, 0), (5, 0, 0), (6, 0.3, 0.6), (8, 0.62, 1.0), (10, 0.82, 0.8), (12, 0.95, 0.4), (14, 1.0, 0)]
        _keys(d, "location", [(f, (2.5 * u * math.cos(a), 0.3 + 1.3 * u * math.sin(a), 0.22 + 0.3 * u)) for f, u, s in D], "LINEAR")
        _keys(d, "scale", [(f, (s,) * 3) for f, u, s in D], "LINEAR")


def _petal(k, col, L=0.62):
    """도톰한 해바라기 꽃잎 (눕힘, 길이 y)."""
    k.sphere(1.0, (0, 0, 0), col, scale=(0.36 * L, 0.55 * L, 0.10 * L), rough=0.7, emit=0.08)
    k.sphere(1.0, (0, 0.42 * L, 0.02 * L), col, scale=(0.20 * L, 0.34 * L, 0.075 * L), rough=0.7, emit=0.08)


def sd_c_swordgrave(k):
    """흙무더기에 꽂힌 낡은 칼 위로 해바라기 꽃잎이 천천히 떨어짐 (48 반복)."""
    _blob(k, [(2.0 * math.cos(a) * r, 1.15 * math.sin(a) * r, 0.10 + 0.42 * (1 - r), 0.85, 0.65, 0.42 + 0.22 * (1 - r)) for r in (0.0, 0.5, 1.0) for a in [TAU * i / 9 + r for i in range(9)]], EARTH, voxel=0.07, smooth=6, rough=0.95)
    for x, y, r in ((1.75, 1.15, 0.27), (-1.55, 1.30, 0.32), (0.75, 1.55, 0.19), (-2.55, 0.35, 0.24), (2.5, 0.25, 0.22)):
        _pivot(k, "st", (x, y, 0.32), lambda q: K._bevel3(q, (1.7 * r, 1.4 * r, 1.2 * r), (0, 0, 0), ("#a7a196", "#918b82")[int(10 * r) % 2]), rot=(0, 0, 40 * x))

    def sw(q):
        _pivot(q, "b", (0, 0, 0), lambda w: _blade(w, _straight(4.0), 0.42, col="#a39c92", th=0.10, old=True))
        _hilt(q, True)
        _stube(q, [(0.17, 0.10, -0.35), (0, 0.24, -0.42), (-0.18, 0.10, -0.38), (-0.10, -0.2, -0.36), (0.14, -0.18, -0.35), (0.19, 0.10, -0.36)], 0.10, "#d8643f", 5, sides=16, rough=0.9)   # 주홍 천 매듭 (십 년 전 망토 조각)
        for x1, z1 in ((0.62, 0.72), (0.30, 0.95)):
            _stube(q, [(0.12, 0.20, -0.38), (0.12 + 0.55 * (x1 - 0.12), 0.30, -0.38 + 0.35 * z1), (x1, 0.24, -0.38 + z1)], [0.10, 0.14, 0.17], "#d8643f", 5, sides=16, rough=0.9)
    _pivot(k, "sword", (0.12, 0, 4.55), sw, rot=(0, 180 - 6, 0))
    for i, (x, y, z, a, t) in enumerate(((1.35, 1.35, 0.52, 30, -25), (-0.85, 1.45, 0.50, -50, -30), (0.45, 0.95, 0.86, 80, -25), (-1.9, 0.95, 0.50, 10, -20), (2.25, 0.85, 0.42, -70, -20), (-0.35, 1.9, 0.30, 140, -25))):
        _pivot(k, "lie", (x, y, z), lambda q: _petal(q, (SUN, SUN_DK)[i % 2]), rot=(t, 6, a))
    for i in range(9):
        x0, y0, ph = (-2.35, 1.5, 0.2, 2.45, -1.2, 0.9, -0.5, 1.95, -1.9)[i], (0.6, 0.9, 1.3, 0.2, 1.1, -0.4, 0.8, -0.5, -0.4)[i], i * 0.382 % 1.0
        p = _pivot(k, "petal%d" % i, (x0, y0, 5), lambda q: _petal(q, (SUN, SUN_DK, "#ffd866")[i % 3], 0.68))
        KL, KR, KS = [], [], []
        for f in range(1, 50):
            u = ((f - 1) / 48 + ph) % 1.0
            KL.append((f, (x0 + 0.42 * math.sin(TAU * 2 * u + i), y0, 6.7 - 6.0 * u)))
            KR.append((f, (38 + 30 * math.sin(TAU * 2 * u + i + 1), 26 * math.cos(TAU * 2 * u + i), 40 * i + 50 * math.sin(TAU * u))))
            KS.append((f, (max(0.0, min(1.0, u / 0.08, (1 - u) / 0.07)),) * 3))
        _keys(p, "location", KL, "LINEAR", cyc=True), _keys(p, "rotation_euler", KR, "LINEAR", cyc=True, deg=True), _keys(p, "scale", KS, "LINEAR", cyc=True)


# ================================================================== 이름 새기기
_BR = [                                                                           # 획 (화면 좌표: u 오른쪽 +, z 위 +), "브람"
    ((-1.90, 1.08), (-1.90, 0.02)), ((-0.72, 1.08), (-0.72, 0.02)), ((-1.90, 0.58), (-0.72, 0.58)), ((-1.90, 0.06), (-0.72, 0.06)), ((-2.32, -0.72), (-0.30, -0.72)),
    ((0.36, 1.08), (1.30, 1.08)), ((1.30, 1.08), (1.30, 0.64)), ((1.30, 0.64), (0.36, 0.64)), ((0.36, 0.64), (0.36, 0.18)), ((0.36, 0.18), (1.34, 0.18)),
    ((1.86, 1.18), (1.86, -0.10)), ((1.86, 0.58), (2.34, 0.58)),
    ((0.62, -0.42), (0.62, -1.14)), ((0.62, -0.42), (1.86, -0.42)), ((1.86, -0.42), (1.86, -1.14)), ((0.62, -1.14), (1.86, -1.14))]


def _board(k, Z, Y):
    """새길 나무판과 판 옆을 잡은 왼손."""
    _bevel(_plate(k, 5.8, 3.5, 0.5, BOARD, 0, 0, Z, 0.35, 0.7), 0.06)
    for z, a, b in ((1.42, -2.2, 0.4), (-1.45, -0.6, 2.3)):                       # 굵은 나뭇결 둘
        _stube(k, [(a, Y + 0.0, Z + z), ((a + b) / 2, Y + 0.0, Z + z + 0.06), (b, Y + 0.0, Z + z)], [0.03, 0.055, 0.03], "#d7ab70", 6, sides=10, rough=0.8)
    _pivot(k, "hold", (2.92, 0.02, 2.2), lambda q: _fist(q, SKIN, 0.26, L=2.6, arm=(0, 40, 0)), rot=(0, 0, 0))   # 판 옆을 잡은 왼손


def _stroke(k, i, Y, Z, W=0.27):
    """i 번째 획 (원점 = 획의 시작점, +x 로 뻗음). -> 마디, 길이"""
    a, b = _BR[i]
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    ang = math.degrees(math.atan2(b[1] - a[1], -(b[0] - a[0])))                  # x = -u
    O = [(W / 2 * math.cos(math.radians(90 + 180 * j / 10)), W / 2 * math.sin(math.radians(90 + 180 * j / 10))) for j in range(11)] + [(L + W / 2 * math.cos(math.radians(-90 + 180 * j / 10)), W / 2 * math.sin(math.radians(-90 + 180 * j / 10))) for j in range(11)]
    return _pivot(k, "st%d" % i, (-a[0], Y + 0.0015 * i, Z + a[1]), lambda q: _prism(q, O, 0.10, LETTER, "xz", 0.0, rough=0.85), rot=(0, -ang, 0)), L


def _knife(k):
    """새김칼을 쥔 손 (칼끝 = 원점)."""
    def knife(q):                                                                 # 칼끝 = 원점, 자루 +z
        V = _blade(q, [(0, 1.05 - 1.05 * i / 12) for i in range(13)], 0.17, th=0.05)
        del V
        _lathe(q, [(0, 0.92), (0.15, 0.92), (0.17, 1.0), (0.15, 1.12), (0, 1.12)], BRASS, sides=28, rough=0.4)
        _stube(q, [(0, 0, 1.05), (0, 0, 1.6), (0, 0, 2.35)], [0.14, 0.18, 0.17], "#8c5232", 5, sides=20, rough=0.7)
        _pivot(q, "fist", (0, 0, 1.68), lambda w: _fist(w, SKIN, 0.17, L=5.2, arm=(0, 20, 0)), rot=(0, 0, 150))
    return _pivot(k, "kn", (0, 0, 0), knife, rot=(-42, -40, 0))


def _shaving(k, i, u, z, f0, Y, Z):
    """말려 떨어지는 나무밥 하나."""
    c = _pivot(k, "chip%d" % i, (-u, Y, Z + z), lambda q: _stube(q, [(0.13 * math.cos(1.5 * j), 0.035 * j, 0.13 * math.sin(1.5 * j)) for j in range(5)], [0.03, 0.06, 0.065, 0.06, 0.03], BOARD_HI, 5, sides=10, rough=0.8))
    D = [(max(1, f0 - 1), 0, 0), (f0, 0.05, 0.8), (f0 + 2, 0.35, 1), (f0 + 4, 0.7, 1), (f0 + 6, 1.0, 0.8), (f0 + 7, 1.1, 0)]
    _keys(c, "location", [(g, (-u + 0.35 * v * (-1) ** i, Y + 0.25 + 1.0 * v, Z + z + 0.6 * v - 2.4 * v * v)) for g, v, s in D], "LINEAR")
    _keys(c, "scale", [(g, (s,) * 3) for g, v, s in D], "LINEAR")


def sd_c_carve(k):
    """손이 새김칼로 나무판에 "브람" 을 새김 (한 획씩, 35 에 다 쓰고 40 에 손이 비켜나 멈춤)."""
    Z, Y, W = 3.55, 0.25, 0.27
    _board(k, Z, Y)
    tot = sum(math.hypot(b[0] - a[0], b[1] - a[1]) + 0.55 for a, b in _BR)
    f, tips = 2.0, [(1, -2.6, 1.7, 0.7)]
    for i, (a, b) in enumerate(_BR):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        f1 = f + 33.0 * 0.40 / tot
        f2 = f + 33.0 * (L + 0.55) / tot
        p, _ = _stroke(k, i, Y, Z)
        lo = W / (L + W)
        S = [(1, 0, 0)] + [(g, 0, 0) for g in (math.floor(f1),) if g > 1] + [(g, 1, max(lo, min(1.0, (g - f1) / (f2 - f1)))) for g in range(math.floor(f1) + 1, math.ceil(f2) + 1)]
        _keys(p, "scale", [(g, (c, v, v)) if v else (g, (0, 0, 0)) for g, v, c in S], "LINEAR")
        tips += [(f1, a[0], a[1], 0.0), (f2, b[0], b[1], 0.0)]
        f = f2

    def tip(g):
        for q, r in zip(tips, tips[1:]):
            if g <= r[0]:
                t = (g - q[0]) / max(1e-6, r[0] - q[0])
                lift = 0.16 * math.sin(math.pi * t) if q[3] == r[3] == 0 and math.hypot(q[1] - r[1], q[2] - r[2]) > 0 and tips.index(r) % 2 == 1 else 0
                return q[1] + (r[1] - q[1]) * t, q[2] + (r[2] - q[2]) * t, q[3] + (r[3] - q[3]) * t + lift
        t = _ease((g - tips[-1][0]) / (40 - tips[-1][0]))
        return tips[-1][1] + 2.4 * t, tips[-1][2] - 1.5 * t, 1.2 * t

    h = _knife(k)
    KL = []
    for g in range(1, 41):
        u, z, l = tip(g)
        KL.append((g, (-u, Y + 0.07 + l, Z + z)))
    _keys(h, "location", KL, "LINEAR")
    for i in range(10):
        f0 = 3 + int(3.3 * i)
        u, z, _ = tip(f0)
        _shaving(k, i, u, z, f0, Y, Z)


def sd_c_carve0(k):
    """sd_c_carve 의 앞부분만 천천히: 1 -> 47 에 "ㅂ" 의 앞 세 획까지만 사각사각 새김 (이름은 아직 안 보임, 손은 끝까지 움직임)."""
    Z, Y, W = 3.55, 0.25, 0.27
    _board(k, Z, Y)
    PL = [(0, 2, 17, 1.0), (1, 20, 33, 1.0), (2, 36, 48, 0.86)]                   # (획, 시작, 끝, 어디까지)
    SC = 6.5                                                                      # 한 번 긁는 프레임 수

    def prog(g, a, b, m):                                                         # 긁을 때만 나아감 -> (새긴 비율, 칼이 물러난 정도)
        n = max(1, round((b - a) / SC))
        c = min(n, max(0.0, (g - a) / ((b - a) / n)))
        w = c - math.floor(c) if c < n else 1.0
        return m * min(1.0, (math.floor(c) + _ease(w / 0.6)) / n if c < n else 1.0), (math.sin(math.pi * (w - 0.6) / 0.4) if 0.6 < w < 1 else 0.0)
    for i, a, b, m in PL:
        p, L = _stroke(k, i, Y, Z)
        lo = W / (L + W)
        S = [(1, (0, 0, 0))] + ([(a, (0, 0, 0))] if a > 1 else [])
        S += [(g, (max(lo, prog(g, a, b, m)[0]), 1, 1)) for g in range(a + 1, b + 1)]
        _keys(p, "scale", S, "LINEAR")

    def tip(g):
        for i, a, b, m in PL:
            (u0, z0), (u1, z1) = _BR[i]
            if g < a:                                                             # 다음 획으로 옮겨 감
                pu, pz, pf = last
                t = _ease((g - pf) / (a - pf))
                return pu + (u0 - pu) * t, pz + (z0 - pz) * t, 0.22 * math.sin(math.pi * t)
            v, bk = prog(g, a, b, m)
            L = math.hypot(u1 - u0, z1 - z0)
            q = max(0.0, v - 0.09 * bk / L)
            pos = (u0 + (u1 - u0) * q, z0 + (z1 - z0) * q)
            if g <= b:
                return pos[0], pos[1], 0.05 * bk
            last = (*pos, b)
        return last[0], last[1], 0.0
    h = _knife(k)
    T = {g: tip(g) if g > 1 else (_BR[0][0][0], _BR[0][0][1], 0.10) for g in range(1, 49)}
    _keys(h, "location", [(g, (-u, Y + 0.07 + l, Z + z)) for g, (u, z, l) in T.items()], "LINEAR")
    _keys(h, "rotation_euler", [(g, (-42 + 14 * l / 0.22, -40 + 3.0 * math.sin(TAU * g / 24), 0)) for g, (u, z, l) in T.items()], "LINEAR", deg=True)
    for i, f0 in enumerate((4, 8, 12, 16, 22, 26, 30, 37, 41, 45)):
        _shaving(k, i, T[f0][0], T[f0][1], f0, Y, Z)


# ================================================================== 여러 손이 방패를 집음
def sd_c_grab(k):
    """바닥에 누운 방패 다섯 장을 여러 손이 하나씩 집어 세워 듦 (1 -> 20 뒤 멈춤)."""
    from mathutils import Matrix
    GRAB = tuple(math.degrees(v) for v in Matrix(((0, 0, -1), (-1, 0, 0), (0, 1, 0))).to_euler())   # 막대 = 방패 윗테, 팔 = 뒤(-y), 손가락 = 위
    U = [(1.95, 0.55, 2.05, TEAL, SKIN, 1, 2), (-0.35, 0.95, 1.75, APRI, SKIN2, 0, 5), (-2.05, 0.35, 2.35, CREAM, SKIN, 3, 7), (0.95, -0.75, 4.15, MUST, SKIN3, 2, 9), (-1.15, -0.95, 4.45, TEAL, SKIN, 4, 11)]
    D0 = 2.3
    for x, y, z1, c, skin, i, t0 in U:
        s = D0 / 2.6
        R = 1.24 * s
        sh = _pivot(k, "gs%d" % i, (x, y, 0.3), lambda q: _shield(q, c), scale=s)
        h = _pivot(k, "gh%d" % i, (x, y, 0.3), lambda q: _pivot(q, "m", (0, 0, 0), lambda w: _fist(w, skin, 0.22, L=2.0), rot=GRAB), scale=0.86)
        SL, SR, HL, HR, HS = [], [], [], [], []
        for f in range(1, 21):
            g = _ease((f - t0 - 3) / 6.0)
            ov = 0.10 * math.sin(math.pi * min(1, max(0, (f - t0 - 8) / 3.0)))
            t = -84 + 84 * g                                                      # 누움(-84: 앞면이 위) -> 섬(0)
            a = math.radians(t)
            y0 = y + 0.0
            cz = 0.32 + (z1 - 0.32) * g + ov
            top = (x, y0 + math.sin(-a) * -R, cz + math.cos(a) * R)
            SL.append((f, (x, y0, cz))), SR.append((f, (-t * -1.0, 0, 0)))
            ap = _ease((f - t0) / 3.0)
            HL.append((f, (top[0], top[1] - 2.6 * (1 - ap), top[2] + 0.02 + 0.9 * (1 - ap))))
            HR.append((f, (38 * g - 6 * (1 - g), 0, 0)))
            q = _ease((f - t0 + 1.5) / 1.8)
            HS.append((f, (0.86 * q if q > 0.3 else 0.0,) * 3))
        _keys(sh, "location", SL, "LINEAR"), _keys(sh, "rotation_euler", [(f, (-v[0], v[1], v[2])) for f, v in SR], "LINEAR", deg=True)
        _keys(h, "location", HL, "LINEAR"), _keys(h, "rotation_euler", HR, "LINEAR", deg=True), _keys(h, "scale", HS, "LINEAR")


# ================================================================== 무릎
def sd_c_knees(k):
    """청록 갑옷의 두 무릎이 바닥에 툭 닿음 (7 에 닿고 12 에 멈춤, 작은 흙먼지)."""
    Z1 = 0.92

    def leg(q, s):                                                                # 원점 = 무릎
        _stube(q, [(0, 0.0, 0.2), (0, -0.05, 1.5), (-s * 0.10, -0.1, 3.4)], [0.80, 0.92, 1.05], ARMOR, 8, sides=44, rough=0.45)
        q.torus(0.93, 0.09, (0, -0.03, 1.25), ARMOR_HI, seg=64, ring=12, rough=0.4)
        q.sphere(1.0, (0, 0.18, 0.02), ARMOR_HI, scale=(0.92, 0.86, 0.90), rough=0.42)
        _pivot(q, "cop", (0, 0.92, 0.02), lambda w: _lathe(w, [(0, 0.20), (0.22, 0.19), (0.38, 0.12), (0.46, 0.0), (0.44, -0.12), (0, -0.12)], ARMOR, sides=44, rough=0.42), rot=(-90, 0, 0))
        sh = _pivot(q, "shin", (0, 0, 0), lambda w: (
            _stube(w, [(0, 0.1, 0), (0, -1.0, 0.02), (0, -2.35, -0.12)], [0.78, 0.82, 0.66], ARMOR_DK, 7, sides=40, rough=0.45),
            _blob(w, [(0, -2.4 - 0.12 * j, -0.10 - 0.02 * j, 0.62, 0.45, 0.60) for j in range(5)], "#5a3a28", voxel=0.06, smooth=4, rough=0.85)))
        return sh
    B = _pivot(k, "low", (0, 0, 0), lambda q: None)
    H = [(1, 2.35), (2, 2.28), (3, 2.05), (4, 1.70), (5, 1.30), (6, 0.98), (7, Z1 - 0.04), (8, Z1 + 0.03), (9, Z1 + 0.05), (10, Z1 + 0.02), (12, Z1)]
    for s in (1, -1):
        J = {}
        p = _pivot(k, "leg", (s * 1.28, 0, Z1), lambda q: J.setdefault("sh", leg(q, s)), rot=(0, 0, -s * 7))
        _keys(p, "location", [(f, (s * 1.28, 0.0, z + (0.05 if s < 0 and f in (4, 5) else 0))) for f, z in H], "LINEAR")
        _keys(J["sh"], "rotation_euler", [(f, (math.degrees(math.asin(min(0.9, max(0.0, (z - 0.80) / 2.45)))), 0, 0)) for f, z in H], "LINEAR", deg=True)

    def hip(q):                                                                   # 허리 아래 갑옷 치마와 허리띠, 목도리 끝
        _crisp(_lathe(q, [(0, 1.75), (1.75, 1.75), (1.82, 1.5), (1.85, 1.0), (2.15, 0.35), (2.42, -0.25), (2.40, -0.38), (2.25, -0.36), (1.6, 0.6), (0, 0.6)], ARMOR, sides=72, rough=0.45, scale=(1.0, 0.66, 1.0)), 50)
        _lathe(q, [(1.80, 1.02), (1.96, 1.05), (1.99, 1.25), (1.96, 1.45), (1.78, 1.48)], "#5a3a28", sides=72, rough=0.8, scale=(1.0, 0.68, 1.0))
        _bevel(_plate(q, 0.86, 0.62, 0.20, BRASS, 0, 1.40, 1.25, 0.16, 0.4), 0.05)
        _bevel(_plate(q, 0.42, 0.24, 0.12, "#5a3a28", 0, 1.50, 1.25, 0.08, 0.8), 0.03)
        for x, w in ((0, 1.0), (1.18, 0.92), (-1.18, 0.92)):                      # 늘어진 갑옷 조각
            _pivot(q, "tas", (x, 1.30 - 0.20 * abs(x), 0.85), lambda e: _bevel(_plate(e, w, 1.55, 0.18, ARMOR_HI, 0, 0, -0.62, 0.30, 0.42), 0.05), rot=(16, 0, -20 * x))
    h = _pivot(k, "hip", (0, 0, 5), hip)
    _keys(h, "location", [(f, (0, -0.05, z + 3.35 - (0.10 if f == 8 else 0.05 if f in (7, 9) else 0))) for f, z in H], "LINEAR")
    del B
    for i in range(10):
        s = 1 if i < 5 else -1
        a = math.radians(-10 + 200 * (i % 5) / 4)
        r = 0.21 + 0.05 * (i % 3)
        d = _pivot(k, "dust%d" % i, (s * 1.28, 0.5, 0.2), lambda q: _puff(q, 1.15 * r, DUST, i))
        D = [(1, 0, 0), (6, 0, 0), (7, 0.35, 0.6), (9, 0.65, 1.0), (11, 0.85, 0.8), (13, 0.96, 0.4), (15, 1.0, 0)]
        _keys(d, "location", [(f, (s * 1.28 + 1.45 * u * math.cos(a), 0.55 + 1.15 * u * math.sin(a), 0.20 + 0.32 * u)) for f, u, q in D], "LINEAR")
        _keys(d, "scale", [(f, (q,) * 3) for f, u, q in D], "LINEAR")


# ------------------------------------------------------------------ 목록
NAMES = "sd_c_roan sd_c_mari sd_c_toto sd_c_names sd_c_bend sd_c_break sd_c_water sd_c_drop sd_c_swordgrave sd_c_carve sd_c_carve0 sd_c_bram sd_c_grab sd_c_knees".split()
_NS_PART = ("dust", "spark", "drop", "stream", "chip", "petal")                   # 먼지·불똥·물·꽃잎은 그림자를 안 만듦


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
SIZES = {n: dict(size=(6.0, 1.4, 6.0)) for n in ("sd_c_roan", "sd_c_mari", "sd_c_toto", "sd_c_bram")}
SIZES.update({"sd_c_names": dict(size=(6.0, 0.8, 6.5)), "sd_c_bend": dict(size=(6.0, 3.4, 6.6)), "sd_c_break": dict(size=(6.0, 3.4, 6.6)), "sd_c_water": dict(size=(6.0, 3.0, 7.0)),
              "sd_c_drop": dict(size=(6.0, 3.6, 7.0)), "sd_c_swordgrave": dict(size=(6.0, 4.0, 7.0)), "sd_c_carve": dict(size=(6.0, 3.4, 6.0)), "sd_c_carve0": dict(size=(6.0, 3.4, 6.0)), "sd_c_grab": dict(size=(6.0, 5.0, 6.6)), "sd_c_knees": dict(size=(5.0, 5.0, 7.0))})
