# -*- coding: utf-8 -*-
"""41편 "범인이 탐정을 고용했다" 클로즈업 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 상표·작품의 디자인을 닮지 않은 창작 소품. 글자 없음.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (yr_close_install.py). vt_close.py (40편) 의 도우미를 쓴다.
원점 = 바닥 가운데, 폭 6, 높이 7 안 (yr_c_sun 만 폭 12). 앞 = +y (카메라 쪽), 앞에서 보면 +x 가 화면 왼쪽. 장면 첫 프레임 = 1.
반짝임 방지: 같은 방향 면은 0.04 이상 띄우거나 둥근 면으로. 가는 선·촘촘한 무늬·반투명 없음. 유리는 불투명한 깎은 면.
"""
import math

import game_props as G
import vt_close as C

_mesh, _lathe, _plate, _keys, _pivot, _ease = C._mesh, C._lathe, C._plate, C._keys, C._pivot, C._ease
_curve, _stube, _blob, _crisp, _bevel, _ramp, _paint = C._curve, C._stube, C._blob, C._crisp, C._bevel, C._ramp, C._paint
_box_b, _extr, _puffy, _closed, _sleeve, _bevel3 = C._box_b, C._extr, C._puffy, C._closed, C._sleeve, C._bevel3
TAU = 2 * math.pi

PINK, PINK_HI, PINK_DK = "#f2b8c0", "#ffd9dd", "#d98a98"
PRINT = "#7c8fb8"
STAR, STAR_HI, STAR_DK = "#e8b53a", "#ffd970", "#a9761c"
PJ, PJ_DK, PJ_HI = "#b9c6ee", "#94a4d8", "#d3dcf8"
ICE, ICE_W, ICE_M, ICE_DK = "#8fd3ea", "#f2fbff", "#6dbbdc", "#2f6f9c"
HEART = "#ffc73a"
HAT, HAT_DK, HAT_HI = "#6b2a5b", "#451839", "#8a3f77"
GLOVE, MOSS, MOSS_DK = "#f4ead2", "#6e7f56", "#4e5c3c"
SKIN, INK = "#f6cbab", "#2d2738"
CARA, CARA_DK = "#c08a4e", "#94632f"
WOOD, WOOD_HI, WOOD_DK = "#9a6a4a", "#a87858", "#6b442e"
PLUM = "#5a3550"
BERRY = "#a43a58"                                             # yr_props 의 전시 받침대 방석과 같은 붉은색


# ================================================================== 도우미
def _view(k, fn, z=3.3, a=60, y=0.0):
    """위에서 내려다본 바닥: 안쪽 좌표 +y (발끝) 는 화면 위, +z (바닥의 위) 는 카메라 쪽, +x 는 화면 오른쪽."""
    return _pivot(k, "view", (0, y, z), fn, rot=(a, 0, 180))


def _floor(k, W=5.9, D=6.6):
    """굵은 판 마루 한 조각 (윗면 z 0)."""
    n = 4
    w = W / n
    for i in range(n):
        _box_b(k, (w - 0.03, D, 0.34), ((i - (n - 1) / 2) * w, 0, -0.17), (WOOD, WOOD_HI)[i % 2], 0.05)
    k.box((W - 0.2, D - 0.2, 0.2), (0, 0, -0.26), WOOD_DK, rough=0.9)


def _slab(k, O, h, col, z=0.0, bev=0.05, rough=0.8):
    """(x, y) 외곽선을 z 에 눕힌 두께 h 의 판."""
    return _pivot(k, "slab", (0, 0, z), lambda q: _extr(q, [(-x, y) for x, y in O], 0.0, h, col, bev, rough), rot=(90, 0, 180))


def _ell(cx, cy, rx, ry, rot=0.0, n=48, egg=0.0):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    L = []
    for i in range(n):
        a = TAU * i / n
        x, y = rx * math.cos(a) * (1 + egg * math.sin(a)), ry * math.sin(a)
        L.append((cx + c * x - s * y, cy + s * x + c * y))
    return L


def _bunny_print(k, s=1.0, z=0.08):
    """토끼 발자국: 동그란 발바닥 앞(+y)에 길쭉한 귀 두 개. 길이 약 3.6 s."""
    for O in (_ell(0, -0.55, 1.05, 1.20), _ell(0.52, 1.42, 0.36, 0.86, -13), _ell(-0.52, 1.42, 0.36, 0.86, 13)):
        _slab(k, [(x * s, y * s) for x, y in O], 0.08, PRINT, z - 0.08 + 0.02, 0.03, 0.9)


def _star(k, r=1.0, T=0.17):
    """별 단추: 끝이 둥근 다섯 갈래 별 (앞 = +y, 원점 = 가운데, 뒷면 y -T). 구멍 둘."""
    P = []
    for i in range(10):
        a = math.pi / 2 + TAU * i / 10
        q = r if i % 2 == 0 else 0.60 * r
        if i % 2 == 0:
            P += [(q * math.cos(a + d), q * math.sin(a + d)) for d in (-0.13, 0.13)]
        else:
            P.append((q * math.cos(a), q * math.sin(a)))
    O = _closed(P, 6)
    ob = _extr(k, O, -T * r, T * r, STAR, 0.10 * r, 0.32)
    _paint(ob, lambda x, y, z: _ramp([(0, STAR_DK), (0.45, STAR), (1, STAR_HI)], 0.48 + 0.9 * y / r + 0.25 * z / r), rough=0.32)
    ob = _extr(k, [(0.70 * x, 0.70 * z) for x, z in O], 0, (T + 0.09) * r, STAR_HI, 0.06 * r, 0.32)
    for s in (1, -1):
        k.sphere(1.0, (s * 0.17 * r, (T + 0.09) * r, 0), "#7a5212", scale=(0.095 * r, 0.05 * r, 0.095 * r), rough=0.8)


# ------------------------------------------------------------------ 토끼 슬리퍼
def _slipper(k, leg=True, L=6.0):
    """토끼 슬리퍼 (바닥 z 0, 앞코 +y, 길이 3 + 귀). leg: 발목 잠옷이 뒤로 뻗음."""
    B = []
    for j in range(17):
        u = j / 16.0
        y = -1.45 + 2.55 * u
        w = 0.42 + 0.30 * _ease(u * 1.5)
        h = 0.42 + 0.24 * _ease((u - 0.35) / 0.45)
        B += [((-1 + 2 * i / 6) * w, y, 0.20 + h - 0.12 * abs(-1 + 2 * i / 6) ** 2, 0.42, 0.45, h) for i in range(7)]
    ob = _blob(k, B, PINK, voxel=0.06, smooth=8, rough=0.95)
    _paint(ob, lambda x, y, z: _ramp([(0, PINK_DK), (0.4, PINK), (1, "#f9cdd2")], 0.10 + 0.62 * z), rough=0.95)
    _slab(k, _ell(0, -0.12, 1.12, 1.92, egg=0.10), 0.22, "#fff3ea", 0.0, 0.07)
    # 귀: 앞코에서 앞으로, 살짝 위로
    for s in (1, -1):
        def ear(q):
            _puffy(q, _ell(0, 0.62, 0.34, 0.80), (0, 0.62), 0.20, PINK, 0.95)
            _puffy(q, _ell(0, 0.66, 0.18, 0.54), (0, 0.66), 0.10, "#fff0f0", 0.95, y=0.15)
        _pivot(k, "ear", (s * 0.46, 1.36, 0.95), ear, rot=(-68, 0, -13 * s))
    # 얼굴 (앞코 위)
    for s in (1, -1):
        k.sphere(1.0, (s * 0.44, 0.86, 1.47), INK, scale=(0.13, 0.17, 0.10), rough=0.3)
        k.sphere(1.0, (s * 0.41, 0.91, 1.565), "#ffffff", scale=(0.05, 0.055, 0.035), rough=0.3, emit=0.4)
        k.sphere(1.0, (s * 0.78, 0.50, 1.36), "#ee8f9f", scale=(0.18, 0.13, 0.07), rough=0.95)
    k.sphere(1.0, (0, 0.62, 1.53), "#c9596d", scale=(0.13, 0.10, 0.09), rough=0.6)
    for s in (1, -1):
        _stube(k, [(0, 0.55, 1.545), (s * 0.12, 0.40, 1.54), (s * 0.27, 0.45, 1.53)], [0.045] * 3, "#c9596d", 5, sides=12, rough=0.8)
    # 발목 둘레 털
    a = [TAU * i / 40 for i in range(40)]
    C.F._loop(k, [(0.70 * math.cos(t), -0.62 + 0.74 * math.sin(t), 1.10 + 0.10 * math.sin(t)) for t in a], 0.20, "#fff3ea")
    if leg:
        pr = [(0, -0.2), (0.52, -0.2), (0.66, 0.05), (0.80, 0.16), (0.86, 0.30), (0.80, 0.46), (0.74, 0.55), (0.80, 1.4), (0.90, L), (0, L)]
        k.sphere(1.0, (0, -0.60, 0.95), SKIN, scale=(0.52, 0.55, 0.50), rough=0.6)
        _pivot(k, "leg", (0, -0.78, 1.18), lambda q: _paint(_crisp(_lathe(q, pr, PJ, sides=56, rough=0.95), 60), lambda x, y, z: _ramp([(0, PJ_DK), (0.6, PJ), (1, PJ_HI)], 0.55 + 0.35 * -y), rough=0.95), rot=(80, 0, 0))


def yr_c_feet(k):
    """위에서 내려다본 토끼 슬리퍼 두 짝과 잠옷 발목. 화면 오른쪽 발끝이 까딱 (1 -> 12 뒤 멈춤)."""
    def b(q):
        _pivot(q, "f0", (-1.42, 0, 0), lambda e: _slipper(e), rot=(0, 0, 5))
        # 뒤꿈치를 축으로 앞코만 들림
        t = _pivot(q, "f1", (1.42, -1.45, 0), lambda e: _pivot(e, "in", (0, 1.45, 0), lambda g: _slipper(g)), rot=(0, 0, -5))
        A = [(1, 0), (2, 3), (3, 8), (4, 12), (5, 13), (6, 9), (7, 3), (8, 1), (9, 5), (10, 5), (11, 1.5), (12, 0), (13, 0)]
        _keys(t, "rotation_euler", [(f, (a, 0, -5)) for f, a in A], "LINEAR", deg=True)
    _view(k, b, 3.55, 62)


# ------------------------------------------------------------------ 발자국
def yr_c_print1(k):
    """마루 위 토끼 발자국 하나 크게 (움직임 없음)."""
    _view(k, lambda q: (_floor(q), _pivot(q, "p", (0, -0.25, 0), lambda e: _bunny_print(e, 1.52))), 3.05, 62)


def _boot(k):
    """큰 장화를 위에서 봄 (바닥 z 0, 앞코 +y, 길이 5)."""
    B = []
    for j in range(19):
        u = j / 18.0
        y = -2.0 + 3.95 * u
        w = 0.62 + 0.38 * _ease((u - 0.15) / 0.5)
        h = 0.60 - 0.10 * u
        B += [((-1 + 2 * i / 6) * w, y, 0.30 + h - 0.16 * abs(-1 + 2 * i / 6) ** 2, 0.46, 0.46, h) for i in range(7)]
    ob = _blob(k, B, "#7a5238", voxel=0.075, smooth=8, rough=0.7)
    _paint(ob, lambda x, y, z: _ramp([(0, "#4e3222"), (0.5, "#7a5238"), (1, "#9a6c4a")], 0.05 + 0.55 * z), rough=0.7)
    _slab(k, _ell(0, 0.0, 1.46, 2.55, egg=0.12), 0.30, "#3c2a24", 0.0, 0.08)
    for y in (0.45, -0.15):                                   # 끈 둘
        _stube(k, [(1.34, y, 0.85), (0.8, y, 1.40), (0, y, 1.54), (-0.8, y, 1.40), (-1.34, y, 0.85)], [0.14] * 5, "#d9b98a", 5, sides=16, rough=0.8)
    pr = [(0, 0), (0.90, 0), (1.05, 0.10), (1.12, 0.35), (1.05, 0.60), (0.94, 0.70), (1.0, 1.6), (1.12, 3.9), (1.12, 6.0), (0, 6.0)]
    _pivot(k, "leg", (0, -1.20, 1.05), lambda q: _crisp(_lathe(q, pr, MOSS, sides=56, rough=0.95), 60), rot=(80, 0, 0))


def yr_c_print(k):
    """토끼 발자국(화면 왼쪽) 옆에 큰 장화가 내려와 나란히 섬 (1 -> 12 뒤 멈춤)."""
    def b(q):
        _floor(q)
        _pivot(q, "p", (-1.55, -0.15, 0), lambda e: _bunny_print(e, 0.92))
        t = _pivot(q, "boot", (1.30, 0.20, 0.03), _boot)
        A = [(1, 4.6), (2, 4.3), (3, 3.8), (4, 3.1), (5, 2.3), (6, 1.5), (7, 0.75), (8, 0.2), (9, 0.0), (10, 0.10), (11, 0.03), (12, 0), (13, 0)]
        _keys(t, "location", [(f, (1.36 + 0.22 * h, 0.15 - 0.42 * h, 0.03 + 0.42 * h)) for f, h in A], "LINEAR")
        _keys(t, "scale", [(8, (1, 1, 1)), (9, (1.03, 1.03, 0.95)), (11, (1, 1, 1))], "LINEAR")
    _view(k, b, 3.05, 62)


# ------------------------------------------------------------------ 장갑 손
def _glove(k, s=1, col=GLOVE, cuff=True, L=5.0):
    """마디가 굽는 통통한 손 (손바닥 +z, 손끝 +y, 원점 = 손바닥 가운데, 엄지는 s x 쪽). 돌려주는 값: 굽히는 축 목록."""
    B = []
    for j in range(17):
        y = -1.55 + 2.85 * j / 16
        w = 1.12 + 0.18 * math.sin(math.pi * min(1, max(0, (j - 1) / 15.0)))
        for i in range(13):
            x = (-1 + 2 * i / 12) * w
            d = min(1.0, (x / 1.25) ** 2 + (y / 1.6) ** 2)
            B.append((x, y, -0.42 + 0.22 * d, 0.36, 0.36, 0.40))
    for j in range(12):
        B += [(x, -1.6 - 0.06 * j, -0.36, 0.40, 0.4, 0.44) for x in (-0.62, -0.3, 0, 0.3, 0.62)]
    _blob(k, B, col, voxel=0.06, smooth=8, rough=0.75)

    def seg(q, L, r, r1):
        _blob(q, [(0, L * j / 9.0, 0, r + (r1 - r) * j / 9.0, r + (r1 - r) * j / 9.0, r + (r1 - r) * j / 9.0) for j in range(10)], col, voxel=0.055, smooth=3, rough=0.75)
    J = []
    for x, L1, L2, a in ((1.05, 0.98, 0.82, -7), (0.36, 1.12, 1.00, -2), (-0.36, 1.10, 0.96, 3), (-1.03, 0.92, 0.74, 9)):
        box = []

        def one(q, L1=L1, L2=L2):
            seg(q, L1, 0.37, 0.355)
            box.append(_pivot(q, "j2", (0, L1, 0), lambda e: seg(e, L2, 0.355, 0.33)))
        p = _pivot(k, "j1", (s * x, 1.30, -0.20), one, rot=(0, 0, a * s))
        J.append((p, box[0], a * s))
    th = _pivot(k, "thumb", (s * 1.05, -0.75, -0.18), lambda q: seg(q, 1.45, 0.41, 0.36), rot=(6, 0, -42 * s))
    if cuff:
        _pivot(k, "cuff", (0, -1.85, -0.36), lambda q: _lathe(q, [(0.80, -0.22), (1.06, -0.20), (1.16, 0), (1.06, 0.20), (0.80, 0.22)], "#fffaf0", sides=56, rough=0.8, scale=(1.0, 0.80, 1.0)), rot=(90, 0, 0))
        _pivot(k, "arm", (0, -2.15, -0.36), lambda q: _sleeve(q, L, MOSS, 1.12, MOSS_DK, 1.08))
    return J, th


def yr_c_fist(k):
    """크림색 장갑 주먹이 천천히 펴지며 (1 -> 18) 손바닥 위의 별 단추가 보임. 뒤로 멈춤."""
    def b(q):
        J, th = _glove(q)
        st = _pivot(q, "star", (0, 0.48, 0.14), lambda e: _star(e, 0.90), rot=(90, 0, 180 + 12))
        _keys(st, "scale", [(1, (0.45,) * 3), (5, (0.45,) * 3), (12, (1,) * 3), (19, (1,) * 3)], "LINEAR")
        T = [(1, 0), (3, 0.0), (5, 0.05), (7, 0.16), (9, 0.33), (11, 0.54), (13, 0.75), (15, 0.91), (17, 0.99), (18, 1.0), (19, 1.0)]
        for i, (p, p2, a) in enumerate(J):
            K1, K2 = [], []
            for f, u in T:
                v = _ease(min(1.0, max(0.0, u * 1.24 - 0.08 * (3 - i))))
                K1.append((f, (88 - 78 * v, 0, a * v)))
                K2.append((f, (100 - 88 * v, 0, 0)))
            _keys(p, "rotation_euler", K1, "LINEAR", deg=True)
            _keys(p2, "rotation_euler", K2, "LINEAR", deg=True)
        _keys(th, "rotation_euler", [(f, (40 - 34 * _ease(min(1, u * 1.5)), 0, 58 - 100 * _ease(min(1, u * 1.5)))) for f, u in T], "LINEAR", deg=True)
    _pivot(k, "v", (0, 0, 3.75), b, rot=(68, 0, 180), scale=1.15)


def yr_c_glove(k):
    """크림색 장갑 두 손이 손바닥을 펴 보임 (1 -> 10 뒤 멈춤). 반짝이는 유리 가루가 손바닥에만."""
    for s in (1, -1):
        def b(q, s=s):
            J, th = _glove(q, s, L=4.6)
            for p, p2, a in J:
                _keys(p, "rotation_euler", [(1, (50, 0, a)), (4, (44, 0, a)), (8, (12, 0, a * 1.3)), (10, (8, 0, a * 1.4)), (11, (8, 0, a * 1.4))], "LINEAR", deg=True)
                _keys(p2, "rotation_euler", [(1, (60, 0, 0)), (4, (52, 0, 0)), (8, (14, 0, 0)), (10, (10, 0, 0)), (11, (10, 0, 0))], "LINEAR", deg=True)
            th.rotation_euler = (math.radians(14), 0, math.radians(-24 * s))
            for i in range(13):
                a, r = 2.4 * i, 0.30 * math.sqrt(i + 0.3)
                x, y = r * math.cos(a) * 0.92, 0.05 + r * math.sin(a) * 1.05
                d = min(1.0, (x / 1.25) ** 2 + (y / 1.6) ** 2)
                _pivot(q, "bit", (x, y, 0.03 + 0.20 * d), lambda e: _gem(e, 0.13 + 0.05 * (i % 3), i), rot=(25 * (i % 3), 20 * (i % 4), 40 * i))
        t = _pivot(k, "hand", (s * 1.60, 0, 4.0), lambda q: _pivot(q, "roll", (0, 0, 0), b), rot=(70, 0, 180), scale=0.82)
        r = t.children[0]
        A = [(1, 178), (2, 172), (3, 155), (4, 126), (5, 90), (6, 55), (7, 26), (8, 8), (9, -3), (10, 0), (11, 0)]
        _keys(r, "rotation_euler", [(f, (0, s * a, s * 5)) for f, a in A], "LINEAR", deg=True)


# ------------------------------------------------------------------ 유리
def _facets(k, V, Fc, cols, pick, rough=0.18, emit=0.12):
    """깎은 유리처럼 보이는 불투명한 면들. pick(i, 가운데) = 색 번호."""
    L = [[] for _ in cols]
    for i, f in enumerate(Fc):
        c = [sum(V[j][a] for j in f) / len(f) for a in range(3)]
        L[pick(i, c)].append(f)
    for col, F in zip(cols, L):
        if F:
            ix = {}
            for f in F:
                for j in f:
                    ix.setdefault(j, len(ix))
            _mesh(k, [V[j] for j in ix], [tuple(ix[j] for j in f) for f in F], col, rough, emit, smooth=False)


GLASS = (ICE, ICE_W, ICE_M, "#b9e6f5")


def _pk(i, c):
    return (0, 3, 0, 1, 2, 0, 3)[(i * 5 + int(7 * abs(c[0]) + 3 * c[2] + 20)) % 7]


def _gem(k, r, seed=0):
    """작은 유리 알갱이."""
    n = 5
    V = [(0, 0, 0.8 * r), (0, 0, -0.6 * r)] + [(r * (0.8 + 0.3 * ((i * 3 + seed) % 3) / 2) * math.cos(TAU * i / n), r * (0.8 + 0.3 * ((i + seed) % 2)) * math.sin(TAU * i / n), 0.1 * r * ((i + seed) % 3 - 1)) for i in range(n)]
    Fc = [(0, 2 + i, 2 + (i + 1) % n) for i in range(n)] + [(1, 2 + (i + 1) % n, 2 + i) for i in range(n)]
    _facets(k, V, Fc, GLASS, lambda i, c: (i + seed) % 4, emit=0.25)


def _leaf(k, O, c, T, cols=GLASS, off=0):
    """깃: 외곽선 O (x, z) 를 도톰하게 깎은 판."""
    n = len(O)
    V = [(c[0], T, c[1]), (c[0], -T, c[1])]
    for sg in (1, -1):
        V += [(c[0] + 0.55 * (x - c[0]), sg * 0.8 * T, c[1] + 0.55 * (z - c[1])) for x, z in O]
    V += [(x, 0, z) for x, z in O]
    Fc = []
    for sd in (0, 1):
        a = 2 + sd * n
        for i in range(n):
            j = (i + 1) % n
            q = [(sd, a + i, a + j), (a + i, 2 + 2 * n + i, 2 + 2 * n + j, a + j)]
            Fc += [t if sd else t[::-1] for t in q]
    _facets(k, V, Fc, cols, lambda i, c_: (0, 1, 3, 0, 2)[(i // 2 + i + off) % 5])


BODY = (((0, 0, 0), (1.42, 1.50, 1.38)), ((0, 0.42, 1.42), (1.02, 1.00, 0.98)), ((0, -1.05, 0.15), (0.70, 1.0, 0.62)))
MID = (0, 0.15, 0.55)


def _surf(d):
    """새 몸의 가운데에서 d 쪽으로 겉면까지의 점."""
    m = math.sqrt(sum(a * a for a in d))
    d = [a / m for a in d]
    best = 0.0
    for c, r in BODY:
        o = [(MID[i] - c[i]) / r[i] for i in range(3)]
        e = [d[i] / r[i] for i in range(3)]
        A, B, D = sum(a * a for a in e), sum(a * b for a, b in zip(o, e)), sum(a * a for a in o) - 1
        q = B * B - A * D
        if q > 0:
            best = max(best, (-B + math.sqrt(q)) / A)
    return tuple(MID[i] + d[i] * best for i in range(3))


def _ico(sub):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    V, Fc = [tuple(v.co) for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    return V, Fc


# 조각 가운데의 방향 (0 = 가슴 조각)
SEED = [(0, 1.0, -0.28), (0.9, 0.55, -0.1), (-0.9, 0.55, -0.1), (0.75, 0.55, 1.0), (-0.75, 0.6, 1.0), (0, -0.2, 1.2), (0.5, 0.5, -1.0), (-0.6, 0.4, -1.0), (0.9, -0.8, 0.1), (-0.9, -0.8, 0.1), (0, -0.7, -0.9)]


def _bird(k, real=True, cracked=False):
    """유리새 (앞 = +y, 원점 = 몸 가운데, 바닥 z -1.38, 정수리 2.4). 돌려주는 값: 움직일 축."""
    D, Fc = _ico(3)
    V = [_surf(d) for d in D]
    R = {}
    if not cracked:
        _facets(k, V, Fc, GLASS, _pk)
    else:
        cell = []
        for f in Fc:
            c = [sum(D[j][a] for j in f) for a in range(3)]
            m = math.sqrt(sum(a * a for a in c))
            cell.append(max(range(len(SEED)), key=lambda s: sum(a * b for a, b in zip(c, SEED[s])) / m / math.sqrt(sum(a * a for a in SEED[s]))))
        _facets(k, V, [f for f, c in zip(Fc, cell) if c], GLASS, _pk)
        ed = {}
        for i, f in enumerate(Fc):
            for a, b in zip(f, f[1:] + f[:1]):
                ed.setdefault((min(a, b), max(a, b)), []).append(cell[i])
        E = [e for e, c in ed.items() if len(set(c)) > 1]
        for a, b in E:                                        # 굵은 금
            _stube(k, [V[a], tuple((p + q) / 2 for p, q in zip(V[a], V[b])), V[b]], [0.058] * 3, ICE_DK, 1, sides=8, rough=0.6)
        for j in {j for e in E for j in e}:
            k.sphere(0.058, V[j], ICE_DK, rough=0.6)
        # 가슴 구멍 속의 어두운 안쪽
        _mesh(k, [tuple(MID[i] + 0.86 * (v[i] - MID[i]) for i in range(3)) for v in V], Fc, "#24567c", 0.8)

        def piece(q):
            F0 = [f for f, c in zip(Fc, cell) if c == 0]
            used = sorted({j for f in F0 for j in f})
            ix = {j: n for n, j in enumerate(used)}
            c = _surf(SEED[0])
            P = [tuple((V[j][i] - c[i]) * 0.985 + (0.03 if i == 1 else 0) for i in range(3)) for j in used]
            _facets(q, P, [tuple(ix[j] for j in f) for f in F0], GLASS, _pk)
            n = len(P)
            bd = [e for e in ed if ed[e].count(0) == 1 and len(ed[e]) == 2]
            Q = P + [(x * 0.93, y - 0.20, z * 0.93) for x, y, z in P]
            _mesh(q, Q, [tuple(n + ix[j] for j in f[::-1]) for f in F0] + [(ix[a], ix[b], n + ix[b], n + ix[a]) for a, b in bd], ICE_M, 0.3, 0.1, smooth=False)
        R["piece"] = _pivot(k, "piece", _surf(SEED[0]), piece)
        R["at"] = _surf(SEED[0])
    for s in (1, -1):                                         # 눈
        x, y, z = _surf((s * 0.50, 0.86, 1.02))
        k.sphere(1.0, (x, y, z), INK, scale=(0.19, 0.13, 0.23), rough=0.2)
        k.sphere(1.0, (x - 0.02 * s, y + 0.115, z + 0.08), "#ffffff", scale=(0.07, 0.04, 0.08), rough=0.3, emit=0.5)
    x, y, z = _surf((0, 1.0, 0.72))
    up = [(0, 0.0), (0.30, 0.0), (0.24, 0.22), (0.02, 0.60), (0, 0.62)]
    R["up"] = _pivot(k, "beak1", (0, y - 0.10, z + 0.04), lambda q: _pivot(q, "c", (0, 0, 0), lambda e: _crisp(_lathe(e, up, "#f0a63a", sides=7, rough=0.35, scale=(1, 0.62, 1)), 20), rot=(-90, 0, 0)))
    R["lo"] = _pivot(k, "beak2", (0, y - 0.10, z - 0.10), lambda q: _pivot(q, "c", (0, 0, 0), lambda e: _crisp(_lathe(e, [(a * 0.82, b * 0.80) for a, b in up], "#d98a28", sides=7, rough=0.35, scale=(1, 0.55, 1)), 20), rot=(-90, 0, 0)))
    W = [(0.0, 0.55), (0.55, 0.62), (1.10, 0.40), (1.60, -0.05), (1.95, -0.62), (1.30, -0.52), (0.95, -0.72), (0.55, -0.62), (0.10, -0.35)]
    for s in (1, -1):
        R["w%d" % s] = _pivot(k, "wing", (s * 1.34, 0.42, 0.18), lambda q: _leaf(q, W, (0.75, -0.02), 0.17, off=s + 1), rot=(0, 0, -90 + 24 * s))
    T = [(0.18, 0.0), (0.42, 0.95), (0.44, 1.75), (0.0, 2.30), (-0.44, 1.75), (-0.42, 0.95), (-0.18, 0.0)]
    for i, a in enumerate((-40, 0, 40)):
        _pivot(k, "tail", (0, -1.72 - 0.04 * abs(i - 1), 0.42), lambda q: _pivot(q, "t", (0, 0, 0), lambda e: _leaf(e, T, (0, 1.15), 0.15, off=i), rot=(0, a, 0)), rot=(24, 0, 0))
    for x, z, r in ((0, 0.62, 0), (0.20, 0.42, 28), (-0.20, 0.42, -28)):      # 머리 깃
        p = _surf((0.0, 0.1, 1.0))
        _pivot(k, "crest", (x * 0.7, p[1] - 0.05, p[2] - 0.12), lambda q: _leaf(q, [(0.12, 0), (0.15, z * 0.6), (0, z), (-0.15, z * 0.6), (-0.12, 0)], (0, z * 0.5), 0.08, off=2), rot=(14, r, 0))
    if real:
        x, y, z = _surf((0, 1.0, -0.42))

        def heart(q):
            H = []
            for i in range(60):
                t = TAU * i / 60
                H.append((0.040 * 16 * math.sin(t) ** 3, 0.040 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))))
            _puffy(q, H, (0, 0.05), 0.27, HEART, 0.25, 0.55)
        R["heart"] = _pivot(k, "heart", (0, y - 0.02, z), heart, rot=(-8, 0, 0))
    return R


def _cushion(k, w=1.9, h=0.55, col=PLUM):
    """둥근 방석 (바닥 z 0)."""
    _crisp(_lathe(k, [(0, 0), (0.80 * w, 0), (0.97 * w, 0.14 * h), (w, 0.42 * h), (0.95 * w, 0.75 * h), (0.75 * w, h), (0.35 * w, 0.93 * h), (0, 0.88 * h)], col, sides=72, rough=0.95), 60)
    k.torus(0.985 * w, 0.075, (0, 0, 0.45 * h), STAR, seg=72, ring=14, rough=0.4)


def _sing(R, f0, n, cyc=False):
    """부리를 벌렸다 다무는 노래 (24 프레임에 세 번)."""
    KU, KL = [], []
    for f in range(f0, f0 + n + 1, 2):
        u = (f - f0) / 24.0
        o = 0.30 + 0.70 * (0.5 - 0.5 * math.cos(TAU * u * 3)) * (0.75 + 0.25 * math.sin(TAU * u))
        KU.append((f, (24 * o, 0, 0)))
        KL.append((f, (-26 * o, 0, 0)))
    if f0 > 1:
        KU, KL = [(1, (0, 0, 0)), (f0 - 3, (0, 0, 0))] + KU, [(1, (0, 0, 0)), (f0 - 3, (0, 0, 0))] + KL
    _keys(R["up"], "rotation_euler", KU, "LINEAR", cyc=cyc, deg=True)
    _keys(R["lo"], "rotation_euler", KL, "LINEAR", cyc=cyc, deg=True)


def yr_c_bird(k):
    """진짜 유리새: 방석 위에서 금빛 심장이 뛰고 부리를 벌려 노래함 (48 반복)."""
    _cushion(k, 2.35, 0.85, BERRY)
    R = {}
    b = _pivot(k, "bird", (0, 0, 0.72), lambda q: _pivot(q, "b", (0, 0, 1.36 * 1.46), lambda e: R.update(_bird(e)), rot=(0, 0, -20), scale=1.46))
    _sing(R, 1, 48, True)
    H, S = [], []
    for f in range(1, 50):
        u = ((f - 1) % 24) / 24.0
        p = math.exp(-((u - 0.16) / 0.07) ** 2) + 0.65 * math.exp(-((u - 0.40) / 0.08) ** 2)
        H.append((f, (1 + 0.20 * p,) * 3))
        a = 0.5 - 0.5 * math.cos(TAU * 2 * (f - 1) / 48.0)
        S.append((f, (1 - 0.012 * a, 1 - 0.012 * a, 1 + 0.03 * a)))
    _keys(R["heart"], "scale", H, "LINEAR", cyc=True)
    _keys(b, "scale", S, "LINEAR", cyc=True)
    for s in (1, -1):
        _keys(R["w%d" % s], "rotation_euler", [(f, (0, 0, -90 + 24 * s + s * 9 * (0.5 - 0.5 * math.cos(TAU * (f - 1) / 12.0)))) for f in range(1, 50, 2)], "LINEAR", cyc=True, deg=True)


def yr_c_fall(k):
    """가짜 유리새가 받침대에서 떨어져 (8 에 바닥에 닿음) 조각으로 흩어짐 (1 -> 14 뒤 멈춤)."""
    def b(k):
        X = 1.75
        import yr_props                                       # 전시 받침대(yr_stand)와 똑같은 모양, 방석 윗면이 새 발밑에 오게 키움
        _pivot(k, "stand", (X, 0, 0), yr_props._stand).scale = (1.20, 1.20, 1.50)
        p = _pivot(k, "bird", (X, 0, 4.92), lambda q: _bird(q, False), scale=0.95)
        A = [(1, X, 4.92, 0), (2, X - 0.15, 5.02, 8), (3, X - 0.50, 5.05, 22), (4, X - 1.0, 4.85, 42), (5, X - 1.55, 4.35, 66), (6, X - 2.05, 3.55, 92), (7, X - 2.5, 2.45, 118), (8, X - 2.9, 1.42, 140)]
        _keys(p, "location", [(f, (x, 0.1 * (f - 1), z)) for f, x, z, a in A], "LINEAR")
        _keys(p, "rotation_euler", [(f, (0, -a, 0)) for f, x, z, a in A], "LINEAR", deg=True)
        _keys(p, "scale", [(1, (0.95,) * 3), (8, (0.95,) * 3), (9, (0,) * 3), (10, (0,) * 3)], "LINEAR")
        cx, cy = X - 2.9, 0.75
        for i in range(16):
            a = TAU * i / 16 * 3.0 + 0.4 * (i // 5)
            r = 0.45 + 1.45 * ((i * 7) % 16) / 15.0
            sz = 0.74 - 0.026 * i
            ex, ey = max(-2.75, min(0.75, cx + 1.15 * r * math.cos(a))), max(-0.6, cy + 0.95 * r * math.sin(a))
            q = _pivot(k, "sh%d" % i, (ex, ey, 0.2), lambda e: _gem(e, sz, i))
            z1 = 0.42 * sz
            hz = 1.0 + 1.5 * ((i * 5) % 7) / 6.0
            L = [(1, (cx, cy, 1.0)), (8, (cx, cy, 1.0))]
            for f in range(9, 15):
                u = (f - 8) / 6.0
                v = 1 - (1 - u) ** 1.6
                L.append((f, (cx + (ex - cx) * v, cy + (ey - cy) * v, 1.0 * (1 - u) + z1 * u + 4 * hz * u * (1 - u) * 0.75)))
            L.append((15, L[-1][1]))
            _keys(q, "location", L, "LINEAR")
            _keys(q, "scale", [(1, (0,) * 3), (8, (0,) * 3), (9, (1,) * 3), (15, (1,) * 3)], "LINEAR")
            _keys(q, "rotation_euler", [(1, (0, 0, 0)), (8, (0, 0, 0)), (14, (360 * (1 if i % 2 else -1), 180 * (i % 3 - 1), 50 * i)), (15, (360 * (1 if i % 2 else -1), 180 * (i % 3 - 1), 50 * i))], "LINEAR", deg=True)
    _pivot(k, "all", (0, 0, 0), b, scale=0.90)


def yr_c_puzzle(k):
    """조각을 맞춘 가짜 새에 마지막 가슴 조각이 다가가 맞음 (1 -> 16 뒤 멈춤). 다 맞춰도 심장이 없고 그냥 하늘색."""
    _cushion(k, 2.35, 0.85, "#4c5f8f")
    R = {}
    _pivot(k, "bird", (0, 0, 0.72 + 1.36 * 1.46), lambda q: R.update(_bird(q, False, True)), rot=(0, 0, -12), scale=1.46)
    x, y, z = R["at"]
    T = [(1, 1.0), (3, 0.93), (5, 0.76), (7, 0.55), (9, 0.35), (11, 0.19), (13, 0.08), (14, 0.03), (15, -0.012), (16, 0.0), (17, 0.0)]
    _keys(R["piece"], "location", [(f, (x - 1.0 * u, y + 1.55 * u, z - 0.55 * u)) for f, u in T], "LINEAR")
    _keys(R["piece"], "rotation_euler", [(f, (12 * u, 0, 24 * u)) for f, u in T], "LINEAR", deg=True)


# ------------------------------------------------------------------ 언 발
def yr_c_ice(k):
    """맨발 두 개가 푸르게 꽁꽁 얼어 발끝에 서리와 눈가루, 덜덜 떪 (48 반복). 발바닥이 앞을 봄."""
    def icicle(q, x, y, z, r, L):
        pr = [(0, -L), (0.16 * r, -0.96 * L), (0.55 * r, -0.62 * L), (0.88 * r, -0.25 * L), (r, 0), (0.7 * r, 0.12), (0, 0.16)]
        _pivot(q, "ic", (x, y, z), lambda e: _lathe(e, pr, "#d8f1fb", sides=24, rough=0.15, emit=0.2))
    _bevel3(k, (5.8, 2.2, 0.75), (0, -0.2, 0.95), "#a8584e")
    for s in (1, -1):
        _box_b(k, (0.55, 0.9, 0.62), (s * 2.2, -0.2, 0.31), WOOD_DK, 0.08)
    TOE = ((-0.78, 3.95, 0.45), (-0.11, 4.00, 0.335), (0.40, 3.86, 0.305), (0.82, 3.65, 0.28), (1.16, 3.38, 0.255))
    for s in (1, -1):
        def foot(q, s=s):
            B = []
            for j in range(40):
                u = j / 39.0
                z = 0.62 + 2.50 * u
                w = 0.50 - 0.08 * math.sin(math.pi * min(1, u * 1.6)) + 0.40 * _ease((u - 0.35) / 0.5)
                B += [(s * 0.10 * math.sin(math.pi * u) + (-1 + 2 * i / 10) * w, -0.16 * math.sin(math.pi * u), z, 0.40, 0.46, 0.42) for i in range(11)]
            ob = _blob(q, B, "#bcd8f0", voxel=0.06, smooth=8, rough=0.5)
            tint = lambda x, y, z: _ramp([(0, "#f3c6b2"), (0.35, "#d9cfe2"), (0.7, "#a9cdee"), (1, "#8fbfea")], (z - 0.4) / 3.9)   # noqa: E731
            _paint(ob, tint, rough=0.5)
            for i, (x, z, r) in enumerate(TOE):               # 동글동글한 발가락
                ob = _blob(q, [(s * x, 0.10, z - 0.07 * j, r, r * 1.02, r) for j in range(5)], "#8fbfea", voxel=0.05, smooth=4, rough=0.5)
                _paint(ob, tint, rough=0.5)
                # 발끝에 얇게 얹힌 서리
                a = 0.80 * r
                _blob(q, [(s * x + a * math.sin(t) * math.cos(p), 0.10 + a * math.sin(t) * math.sin(p), z + a * math.cos(t) + 0.03, 0.27 * r + 0.045, 0.27 * r + 0.045, 0.27 * r + 0.03)
                          for t, n in ((0, 1), (0.42, 8), (0.80 + 0.10 * (i % 2), 14)) for p in [TAU * m / n for m in range(n)]], "#f4fbff", voxel=0.045, smooth=5, rough=0.95)
            for x, z, r in ((-0.55, 2.95, 0.10), (0.30, 3.02, 0.12), (0.72, 2.62, 0.09), (-0.20, 2.45, 0.08), (0.12, 1.75, 0.09)):   # 볼록한 눈가루
                q.sphere(1.0, (s * x, 0.40 - 0.16 * math.sin(math.pi * (z - 0.62) / 2.5), z), "#f4fbff", scale=(r, 0.09, r), rough=0.95)
        p = _pivot(k, "foot", (s * 1.36, 0.1, 1.17), foot, rot=(0, 5 * s, 0), scale=1.0)
        _keys(p, "rotation_euler", [(f, (0, 5 * s + (0, 2.6, 0, -2.6)[(f // 2 + (s > 0)) % 4] * (0.65 + 0.35 * math.cos(TAU * (f - 1) / 48)), 0)) for f in range(1, 50, 2)], "LINEAR", cyc=True, deg=True)
        for i in range(2):                                    # 받침 앞의 작은 고드름
            icicle(k, s * (0.75 + 1.35 * i), 0.92, 0.72, 0.15, 0.40 + 0.14 * ((i + (s > 0)) % 2))
    _blob(k, [(x, 0.62, 1.32 + 0.03 * math.sin(3 * x), 0.30, 0.34, 0.10) for x in [-2.55 + 0.17 * i for i in range(31)]], "#f4fbff", voxel=0.06, smooth=6, rough=0.95)   # 받침 위 눈


# ------------------------------------------------------------------ 잠옷과 별 단추
def yr_c_button(k):
    """잠옷 앞: 별 단추 셋, 위에서 셋째 자리는 비고 실밥만. 손의 단추가 다가가 딱 맞음 (1 -> 14 뒤 멈춤)."""
    ob = _crisp(_lathe(k, [(0, 0.02), (2.62, 0.02), (2.76, 0.12), (2.80, 0.45), (2.68, 1.8), (2.60, 3.6), (2.66, 5.4), (2.60, 6.6), (2.45, 6.95), (0, 6.98)], PJ, sides=120, rough=0.95, scale=(1.0, 0.36, 1.0)), 60)
    ob.location.y = -0.98
    _paint(ob, lambda x, y, z: _ramp([(0, PJ_DK), (0.6, PJ), (1, PJ_HI)], 0.15 + 0.62 * y / 0.98 * 2.7 * 0.36 + 0.07 * math.sin(1.1 * z + 2.0 * x)), rough=0.95)
    _bevel3(k, (1.45, 0.24, 6.92), (0, -0.02, 3.49), PJ_HI)   # 앞단
    for s in (1, -1):                                         # 깃과 외투 자락
        O = [(s * 0.12, 5.95), (s * 0.55, 6.96), (s * 2.05, 6.96), (s * 1.95, 6.25), (s * 1.15, 5.30)]
        _extr(k, O, -0.05, 0.27, PJ, 0.10, 0.95)
        co = _closed([(s * 3.0, 0.15), (s * 2.02, 0.12), (s * 1.98, 1.2), (s * 2.10, 2.6), (s * 2.02, 4.0), (s * 1.96, 5.4), (s * 2.0, 6.85), (s * 3.0, 6.85), (s * 3.0, 5.4), (s * 3.0, 4.0), (s * 3.0, 2.6), (s * 3.0, 1.2)], 6)
        _extr(k, co, -1.5, 0.16, CARA, 0.16, 0.95)
        lp = _closed([(s * 1.74, 6.80), (s * 1.60, 5.9), (s * 1.70, 4.9), (s * 2.0, 3.7), (s * 2.42, 4.7), (s * 2.74, 5.35), (s * 2.56, 5.75), (s * 2.72, 6.80)], 6)
        _extr(k, lp, 0.10, 0.42, CARA_DK, 0.11, 0.95)
    Z = (5.05, 3.75, 2.45, 1.05)
    for i, z in enumerate(Z):
        if i != 2:
            _pivot(k, "st", (0, 0.24, z), lambda q: _star(q, 0.58))
    z = Z[2]
    def thread(q):                                            # 실밥
        for a, l in ((35, 0.42), (-25, 0.36), (160, 0.34)):
            a = math.radians(a)
            _stube(q, [(0, 0, 0), (0.5 * l * math.sin(a), 0.14, 0.5 * l * math.cos(a)), (l * math.sin(a) + 0.05, 0.11, l * math.cos(a))], [0.05, 0.045, 0.04], "#e07a5a", 4, sides=10, rough=0.9)
    t = _pivot(k, "thread", (0, 0.06, z), thread)
    _keys(t, "scale", [(1, (1, 1, 1)), (10, (1, 1, 1)), (12, (0.45, 0.6, 0.45)), (15, (0.45, 0.6, 0.45))], "LINEAR")   # 단추 뒤로 눌려 숨음

    def hand(q):                                              # 원점 = 단추 가운데, 팔은 화면 오른쪽 아래로
        _star(q, 0.58)
        _pivot(q, "grab", (0, 0, 0), grab, rot=(0, 58, 0))

    def grab(q):
        B = []
        for x, r in ((-0.36, 0.24), (0.36, 0.26)):            # 엄지와 검지가 별 아래 두 갈래를 잡음
            for j in range(14):
                u = j / 13.0
                B.append((x * (1 + 1.05 * math.sin(math.pi * 0.62 * u)), 0.10 + 0.24 * u, -0.52 - 1.35 * u, r + 0.05 * u, r + 0.04 * u, r))
        for j in range(12):
            u = j / 11.0
            B += [((-1 + 2 * i / 6) * (0.62 - 0.12 * u), 0.42, -2.0 - 1.3 * u, 0.36, 0.38, 0.34) for i in range(7)]
        for i, zz in enumerate((-1.86, -2.22, -2.56)):        # 접힌 손가락 셋
            B += [(-0.78 + 0.13 * j, 0.80 + 0.05 * math.sin(math.pi * j / 7), zz - 0.05 * j, 0.205, 0.20, 0.205) for j in range(8)]
        _blob(q, B, SKIN, voxel=0.05, smooth=5, rough=0.6)
        _pivot(q, "arm", (0, 0.42, -3.15), lambda e: _sleeve(e, 4.5, CARA, 0.92, CARA_DK, 1.1), rot=(90, 0, 0))
    p = _pivot(k, "hand", (0, 0.24, z), hand)
    T = [(1, 1.0), (2, 0.98), (4, 0.86), (6, 0.64), (8, 0.40), (10, 0.19), (11, 0.10), (12, 0.04), (13, -0.0), (14, 0.0), (15, 0.0)]
    _keys(p, "location", [(f, (-1.75 * u, 0.24 + 1.10 * max(0.0, u) ** 0.8, z - 1.0 * u)) for f, u in T], "LINEAR")
    _keys(p, "rotation_euler", [(f, (0, 22 * u, 0)) for f, u in T], "LINEAR", deg=True)


# ------------------------------------------------------------------ 시장 모자
def _hat(k, lid=True):
    """아주 높은 원통 모자 (바닥 z 0, 높이 5.3). lid 가 False 면 뚜껑 자리가 비어 있음."""
    _crisp(_lathe(k, [(0, 0.10), (2.0, 0.06), (2.75, 0.22), (2.92, 0.40), (2.86, 0.54), (2.6, 0.50), (1.98, 0.40), (1.90, 0.50), (1.90, 0.60)], HAT, sides=96, rough=0.75), 50)
    H = 4.95
    pr = [(1.90, 0.45), (1.86, 1.6), (1.86, 3.0), (1.96, H), (1.90, H + 0.06), (1.76, H), (1.70, 3.2), (0, 3.2)]
    ob = _crisp(_lathe(k, pr, HAT, sides=96, rough=0.75), 50)
    _paint(ob, lambda x, y, z: _ramp([(0, HAT_DK), (0.5, HAT), (1, HAT_HI)], (0.55 - 0.16 * x + 0.05 * y) if math.hypot(x, y) > 1.8 else 0.1), rough=0.75)
    _lathe(k, [(1.80, 0.62), (1.99, 0.66), (2.03, 1.02), (1.99, 1.40), (1.80, 1.44)], STAR, sides=96, rough=0.35)


def _lid(k):
    """모자 뚜껑 (원점 = 뒤쪽 경첩, 뚜껑은 +y 로)."""
    _pivot(k, "l", (0, 1.98, 0), lambda q: (_crisp(_lathe(q, [(0, 0.03), (1.92, 0.03), (2.06, 0.10), (2.08, 0.24), (1.98, 0.36), (1.2, 0.44), (0, 0.46)], HAT_HI, sides=96, rough=0.75), 50), _lathe(q, [(0, -0.03), (1.62, -0.03), (1.62, 0.10)], STAR_DK, sides=72, rough=0.7)))


def yr_c_hat(k):
    """시장 모자가 들썩들썩하고 뚜껑이 달싹거림 (48 반복)."""
    L = []

    def b(q):
        _hat(q)
        L.append(_pivot(q, "lid", (0, -1.98, 5.03), _lid))
    p = _pivot(k, "hat", (0, 0, 0), b)
    K, S, R, Q = [], [], [], []
    for f in range(1, 50):
        u = ((f - 1) % 24) / 24.0
        s = 1 if (f - 1) % 48 < 24 else -1
        h = max(0.0, math.sin(TAU * u * 2)) * (1.0 if u < 0.5 else 0.45) if u < 0.75 else 0.0
        q = 0.05 * math.exp(-((u - 0.04) / 0.05) ** 2) + 0.05 * math.exp(-((u - 0.29) / 0.05) ** 2) + 0.05 * math.exp(-((u - 1.04) / 0.05) ** 2)
        K.append((f, (0, 0, 0.42 * h)))
        S.append((f, (1 + 0.5 * q, 1 + 0.5 * q, 1 - q)))
        R.append((f, (0, 3.2 * h * s, 0)))
        Q.append((f, (13 * h, 0, 0)))
    _keys(p, "location", K, "LINEAR", cyc=True)
    _keys(p, "scale", S, "LINEAR", cyc=True)
    _keys(p, "rotation_euler", R, "LINEAR", cyc=True, deg=True)
    _keys(L[0], "rotation_euler", Q, "LINEAR", cyc=True, deg=True)


def yr_c_hat_open(k):
    """모자 뚜껑이 통 열리고 진짜 유리새가 솟아올라 노래함 (1 -> 14). 노래와 심장은 134 까지 이어짐."""
    H = 0.80                                                  # 새까지 높이 7 안에 들게 모자를 줄임
    R, L = {}, []

    def b(q):
        _hat(q)
        L.append(_pivot(q, "lid", (0, -1.98, 5.03), _lid))
        R["b"] = _pivot(q, "bird", (0, 0.1, 3.0), lambda e: R.update(_bird(e)), scale=0.98)
    p = _pivot(k, "hat", (0, 0, 0), b, scale=H)
    A = [(1, 0), (2, 0), (3, 6), (4, 30), (5, 66), (6, 100), (7, 122), (8, 130), (9, 126), (10, 121), (12, 124), (14, 123), (15, 123)]
    _keys(L[0], "rotation_euler", [(f, (a, 0, 0)) for f, a in A], "LINEAR", deg=True)
    Z = [(1, 3.0), (4, 3.0), (5, 3.5), (6, 4.4), (7, 5.35), (8, 6.1), (9, 6.5), (10, 6.62), (11, 6.5), (12, 6.3), (13, 6.22), (14, 6.25)]
    Z += [(14 + 3 * j, 6.25 + 0.07 * math.sin(TAU * j / 8)) for j in range(1, 41)]
    _keys(R["b"], "location", [(f, (0, 0.1, z)) for f, z in Z], "LINEAR")
    _keys(R["b"], "scale", [(1, (0.80, 0.80, 0.80)), (5, (0.80, 0.80, 0.86)), (8, (0.92, 0.92, 1.06)), (10, (1.0, 1.0, 0.97)), (12, (0.98,) * 3), (14, (0.98,) * 3)], "LINEAR")
    _keys(p, "scale", [(1, (H, H, H)), (2, (1.03 * H, 1.03 * H, 0.93 * H)), (4, (0.985 * H, 0.985 * H, 1.04 * H)), (7, (H, H, H)), (8, (H, H, H))], "LINEAR")
    _sing(R, 10, 124)
    HT = [(1, (1, 1, 1))]
    for j in range(5):
        HT += [(14 + 24 * j + d, (s,) * 3) for d, s in ((0, 1), (4, 1.20), (7, 1.03), (10, 1.13), (14, 1.0), (23, 1.0))]
    _keys(R["heart"], "scale", HT, "LINEAR")
    for s in (1, -1):                                         # 솟을 때 날개를 접고, 나와서 파닥
        W = [(1, -38), (7, -38), (9, 34), (11, 18), (13, 36), (15, 22)] + [(15 + 4 * j, 22 + (14 if j % 2 else 0)) for j in range(1, 30)]
        _keys(R["w%d" % s], "rotation_euler", [(f, (0, 0, -90 + 24 * s + s * a)) for f, a in W], "LINEAR", deg=True)


# ------------------------------------------------------------------ 해돋이
def yr_c_sun(k):
    """눈 산 위로 해가 떠오름 (1 -> 40 뒤 멈춤). 폭 12, 높이 9."""
    def ridge(y, P, h0, cols, amp, seed, D=1.7):
        """봉우리 P [(x, 높이, 반폭)] 를 이은 눈 산줄기."""
        nx, ny, V = 150, 26, []

        def hz(x):
            return h0 + max(0.0, max(h * max(0.0, 1.06 - math.sqrt(((x - c) / w) ** 2 + 0.012)) ** 1.12 for c, h, w in P))
        for j in range(ny + 1):
            v = j / ny
            for i in range(nx + 1):
                x = -6 + 12.0 * i / nx
                g = amp * math.sin(2.1 * x + seed + 5 * v) * math.sin(3.7 * v + 1.3 * x)
                V.append((x, y + D * (1 - v) + g * math.sin(math.pi * v), hz(x) * (1 - (1 - v) ** 1.35)))
        Fc = [(j * (nx + 1) + i + 1, j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1) for j in range(ny) for i in range(nx)]
        ob = _mesh(k, V, Fc, cols[1], 0.95)
        _paint(ob, lambda x, yy, z: _ramp([(0, cols[0]), (0.42, cols[0]), (0.50, cols[1]), (1, cols[2])], 0.20 + 0.62 * z / (h0 + max(p[1] for p in P)) + 0.10 * math.sin(3.1 * x + seed)), rough=0.95)
        k.box((11.98, 0.1, h0 * 0.9), (0, y - 0.08, h0 * 0.45), cols[0], rough=0.95)
    ridge(-1.9, ((-4.2, 3.0, 2.6), (-1.6, 2.2, 2.0), (1.9, 2.3, 2.1), (4.4, 3.4, 2.7)), 1.6, ("#7d86bd", "#e9dcec", "#fff0e2"), 0.10, 0.4)
    ridge(0.0, ((-5.4, 1.7, 2.4), (-2.6, 1.2, 2.0), (0.5, 0.9, 2.2), (3.2, 1.3, 2.0), (5.8, 1.9, 2.2)), 1.0, ("#93a0d2", "#e4e6f6", "#fdf4f2"), 0.08, 2.0, 1.5)
    ob = _blob(k, [(x, 2.0, 0.15 + 0.20 * math.sin(0.9 * x + 1), 0.9, 1.1, 0.75) for x in [-5.1 + 0.2 * i for i in range(52)]], "#e8ecfa", voxel=0.12, smooth=8, rough=0.95)
    for x, h in ((-4.6, 1.9), (-3.6, 1.4), (3.9, 1.5), (4.9, 2.1)):
        for j in range(3):
            _crisp(_lathe(k, [(0, 0), (0.62 - 0.15 * j, 0.0), (0.58 - 0.15 * j, 0.10), (0.06, 0.52 * h - 0.06 * j), (0, 0.54 * h - 0.06 * j)], ("#4d6a86", "#5d7c96", "#e8eefb")[j], sides=32, rough=0.95), 50).location = (x, 2.1, 0.62 + 0.30 * h * j)

    def sun(q):
        q.sphere(1.0, (0, 0, 0), "#ffcf5a", scale=(1.55, 0.5, 1.55), rough=0.9, emit=1.0)
        _pivot(q, "halo", (0, -0.6, 0), lambda e: _crisp(_lathe(e, [(0, 0), (2.05, 0), (2.10, 0.06), (2.05, 0.12), (0, 0.12)], "#ffb27a", sides=96, rough=0.9, emit=0.9), 40), rot=(-90, 0, 0))
        for i in range(12):
            a = TAU * i / 12
            r = 0.34 if i % 2 == 0 else 0.24
            _pivot(q, "ray", (0, -0.55, 0), lambda e: _blob(e, [(0, 0, 2.62 + 0.06 * j, 0.15, 0.12, 0.15) for j in range(int(r * 26))], "#ffd98a", voxel=0.05, smooth=2, rough=0.9, emit=0.9), rot=(0, 30 * i, 0))
        return a
    p = _pivot(k, "sun", (0.1, -3.4, 0), sun)
    K, R = [], []
    for f in range(1, 42):
        u = min(1.0, (f - 1) / 39.0)
        e = 1 - (1 - u) ** 1.8
        K.append((f, (0.1, -3.4, -2.6 + 7.9 * e)))
        R.append((f, (0, 26 * e, 0)))
    _keys(p, "location", K, "LINEAR")
    _keys(p, "rotation_euler", R, "LINEAR", deg=True)


# ------------------------------------------------------------------ 목록
NAMES = ("yr_c_print1 yr_c_fist yr_c_feet yr_c_button yr_c_hat_open yr_c_print yr_c_ice yr_c_glove yr_c_bird yr_c_fall yr_c_puzzle yr_c_hat yr_c_sun").split()
_NS_PART = ("sun", "view_glow")                               # 해는 그림자를 안 만듦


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
SIZES = {n: dict(size=(12.0, 6.0, 9.0) if n == "yr_c_sun" else (6.0, 4.0, 7.0)) for n in NAMES}
