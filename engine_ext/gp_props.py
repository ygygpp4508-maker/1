# -*- coding: utf-8 -*-
"""26편 "졸업 사진 속 모르는 아이" 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 게임·애니·상표의 캐릭터·로고·UI 를 닮지 않은 창작 소품. 글씨는 Black Han Sans (OFL).

mu_raft.py / mu_isle.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (gp_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay 또는 shift_keys(root, n).

반짝임(z-fighting) 방지: 겹치는 부품은 0.04 이상 띄우거나 둥근 면으로 만든다. 가는 선·촘촘한 무늬·반투명 재질 없음. 사라짐은 크기 0.
"""
import math
import random

import dr_props as D
import game_props as G
import tw_props as T

_tube, _plate, _prism, _round_rect, _lathe, _mesh = G._tube, G._plate, G._prism, G._round_rect, G._lathe, G._mesh
_keys, _pivot, _txt = T._keys, T._pivot, T._txt
_cyc, _sin = D._cyc, D._sin
shift_keys = T.shift_keys
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
WOOD = ("#a8703f", "#9a6438", "#b57c48")
WOOD_DK, WOOD_IN = "#6e4426", "#5a3820"
IRON, IRON_LT = "#4a4e5c", "#6b7182"
GOLD, GOLD_HI, GOLD_DK = "#ffbf2e", "#fff0a8", "#d8931a"
STAR, STAR_DK = "#ffd23a", "#e79a12"
CREAM, CREAM_DK, WINE, WINE_DK, INK = "#fff1d2", "#ecd09a", "#8e2440", "#6e1a32", "#3a2b2a"
PAPER, PAPER_OLD, PAPER_EDGE = "#f1dba6", "#e7ca8c", "#bd9550"
DUST = ("#cfc7b8", "#ded7ca", "#bfb6a6")
BRONZE, BRONZE_DK, BRONZE_HI = "#a9763a", "#7d5328", "#c9954f"
WHITE = "#ffffff"
RIBBON = "#b8294a"


def _ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ================================================================== 별
def _star_outline(R, ratio=0.56, rnd=0.2, n=6, rot=0.0):
    """끝이 둥근 오각별 테두리 [(x, z)] (위가 뾰족)."""
    P = []
    for i in range(10):
        a = math.pi / 2 + TAU * i / 10 + rot
        q = R if i % 2 == 0 else R * ratio
        P.append((q * math.cos(a), q * math.sin(a)))
    out = []
    for i in range(10):
        p, a, b = P[i], P[i - 1], P[(i + 1) % 10]
        r = rnd if i % 2 == 0 else rnd * 0.55
        s = [p[j] + (a[j] - p[j]) * r * 1.5 for j in (0, 1)]
        e = [p[j] + (b[j] - p[j]) * r * 1.5 for j in (0, 1)]
        for q in range(n + 1):
            t = q / n
            out.append(tuple((1 - t) ** 2 * s[j] + 2 * t * (1 - t) * p[j] + t * t * e[j] for j in (0, 1)))
    return out


def _puff_star(k, R, th, color, y=0.0, back=0.0, rough=0.35, emit=0.0, cx=0.0, cz=0.0, both=False, ratio=0.56):
    """앞(+y)이 도톰하게 부푼 별. y = 테두리 자리, 가운데 앞면 = y + th. both 면 뒤도 똑같이 부풂."""
    O = _star_outline(R, ratio)
    n = len(O)
    rings = ((1.0, 0.0), (0.985, 0.3), (0.93, 0.56), (0.82, 0.76), (0.62, 0.9), (0.36, 0.98))
    V, F = [], []
    sides = [1, -1] if both else [1]
    st = []
    for sg in sides:
        b0 = len(V)
        for s, h in rings:
            V += [(cx + x * s, y + sg * th * h, cz + z * s) for x, z in O]
        V.append((cx, y + sg * th, cz))
        for i in range(len(rings) - 1):
            for j in range(n):
                j2 = (j + 1) % n
                F.append((b0 + i * n + j, b0 + i * n + j2, b0 + (i + 1) * n + j2, b0 + (i + 1) * n + j))
        c, b = len(V) - 1, b0 + (len(rings) - 1) * n
        F += [(b + j, b + (j + 1) % n, c) for j in range(n)]
        st.append(b0)
    if both:
        F += [(st[0] + j, st[0] + (j + 1) % n, st[1] + (j + 1) % n, st[1] + j) for j in range(n)]
    else:
        b0 = len(V)
        V += [(cx + x, y - back, cz + z) for x, z in O]
        V.append((cx, y - back, cz))
        F += [(j, (j + 1) % n, b0 + (j + 1) % n, b0 + j) for j in range(n)]
        F += [(b0 + j, b0 + (j + 1) % n, len(V) - 1) for j in range(n)]
    return _mesh(k, V, F, color, rough, emit)


def _badge(k, R):
    """별 배지: 짙은 금 테 위에 노란 별, 뒤에 둥근 핀 판. 원점 = 가운데, 앞 +y."""
    _puff_star(k, R, 0.12 * R, STAR_DK, y=0.0, back=0.14 * R, rough=0.3)
    _puff_star(k, R * 0.82, 0.2 * R, STAR, y=0.08 * R, back=0.1 * R, rough=0.28, emit=0.18)
    k.sphere(1.0, (0.26 * R, 0.235 * R, 0.3 * R), GOLD_HI, scale=(0.1 * R, 0.035 * R, 0.07 * R), rough=0.25, emit=0.5)
    k.cyl(0.3 * R, 0.1 * R, (0, -0.17 * R, 0), GOLD_DK, rot=(90, 0, 0), sides=40, rough=0.4, bevel=0.02 * R)
    k.cyl(0.16 * R, 0.1 * R, (0, -0.24 * R, 0), GOLD, rot=(90, 0, 0), sides=32, rough=0.4, bevel=0.02 * R)


def _spark_shape(k, R, color=WHITE, emit=1.2, waist=0.2, th=0.1):
    """네 갈래 반짝 별 (양면, 도톰)."""
    n = 128
    p = 0.3 + waist * 0.85                                         # 안으로 휜 네 갈래 별 (|x|^p + |z|^p = 1)
    O = []
    for i in range(n):
        a = TAU * i / n
        b = round(a / (TAU / 4)) * TAU / 4                         # 끝 쪽을 촘촘하게
        a = b + (a - b) * min(1.0, (abs(a - b) / (TAU / 8)) ** 0.8)
        q = R * (abs(math.cos(a)) ** p + abs(math.sin(a)) ** p) ** (-1 / p)
        O.append((q * math.cos(a), q * math.sin(a)))
    V = [(0, th * R, 0), (0, -th * R, 0)] + [(x, 0, z) for x, z in O]
    m = len(O)
    F = []
    for j in range(m):
        F += [(0, 2 + j, 2 + (j + 1) % m), (1, 2 + (j + 1) % m, 2 + j)]
    return _mesh(k, V, F, color, 0.4, emit)


def gp_star(k):
    """별 배지 (손 소품, 폭 약 0.95, 앞 +y)."""
    _pivot(k, "star_hand", (0, 0, 0.42), lambda kk: _badge(kk, 0.5))


def gp_star_big(k):
    """노란 별 배지 클로즈업 (폭 5, 원점 = 가운데): 천천히 좌우로 돌며 반짝임 (48프레임 반복)."""
    p = _pivot(k, "star_turn", (0, 0, 0), lambda kk: _badge(kk, 2.62))
    _cyc(p, "rotation_euler", lambda u: (4 * _sin(u, 1, 0.25), 2 * _sin(u, 1, 0.1), 30 * _sin(u)), 48, deg=True)
    for i, (x, z, r, ph) in enumerate(((1.95, 1.75, 0.62, 0.0), (-2.2, 0.35, 0.5, 0.36), (1.35, -2.35, 0.46, 0.7))):
        s = _pivot(k, "star_spark%d" % i, (x, 1.35, z), lambda kk, r=r: _spark_shape(kk, r))
        _cyc(s, "scale", lambda u, ph=ph: (max(0.0, _sin(u, 1, ph)) ** 1.6,) * 3, 48)
        _cyc(s, "rotation_euler", lambda u, ph=ph: (0, 18 * _sin(u, 1, ph + 0.25), 0), 48, deg=True)


# ================================================================== 졸업장
def _rolled(k, L, R, axis="z", bow=True):
    """리본으로 묶은 두루마리 (가운데 원점, 축 = z)."""
    def b(kk):
        n = 40
        V, F = [], []
        for z in (-L / 2, L / 2):                                         # 겉면
            V += [(R * math.cos(TAU * i / n), R * math.sin(TAU * i / n), z) for i in range(n)]
        F += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        for e, z in ((0, -L / 2), (1, L / 2)):                             # 끝은 안쪽으로 파인 원뿔
            c = len(V)
            V.append((0, 0, z * 0.9))
            F += [(e * n + i, e * n + (i + 1) % n, c) for i in range(n)]
        _mesh(kk, V, F, PAPER_OLD, 0.85)
        for s in (-1, 1):                                                 # 말린 종이 결: 굵은 고리 두 개
            kk.torus(R * 0.93, R * 0.1, (0, 0, s * L / 2), PAPER, seg=40, ring=12, rough=0.85)
            kk.torus(R * 0.46, R * 0.12, (0, 0, s * (L / 2 - 0.03)), PAPER_EDGE, seg=32, ring=12, rough=0.85)
        _lathe(kk, [(R * 0.9, -0.13), (R + 0.045, -0.13), (R + 0.06, 0.0), (R + 0.045, 0.13), (R * 0.9, 0.13)], RIBBON, sides=40, rough=0.5)
        if bow:
            y = R + 0.09
            for s in (-1, 1):
                _tube(kk, [(0, y, 0), (s * 0.13, y + 0.04, 0.1), (s * 0.28, y + 0.03, 0.12), (s * 0.31, y + 0.02, 0.0), (s * 0.2, y + 0.03, -0.05), (0, y, 0)],
                      [0.05, 0.065, 0.07, 0.07, 0.06, 0.05], RIBBON, sides=14, rough=0.5)
                _tube(kk, [(0, y, 0), (s * 0.08, y + 0.02, -0.14), (s * 0.17, y - 0.01, -0.3), (s * 0.2, y - 0.02, -0.36)], [0.05, 0.065, 0.075, 0.03], WINE, sides=12, rough=0.5, flat=0.5, up=(0, 1, 0))
            kk.sphere(0.095, (0, y + 0.035, 0), WINE, rough=0.5)
    return b


def gp_diploma(k):
    """두루마리 졸업장 (손 소품, 세워 쥠, 길이 1.9, 와인색 리본 +y)."""
    _pivot(k, "scroll", (0, 0, 0.95), _rolled(k, 1.9, 0.26))


def _sheet(k, W, H, amp, th, color, cz, seed=2, rough=0.88, y=0.0, inset=0.0):
    """가장자리가 살짝 해지고 네 귀가 둥근 종이 (정면 판)."""
    r = random.Random(seed)
    O = _round_rect(W - 2 * inset, H - 2 * inset, 0.05 * H, 4, 0, cz)
    P = []
    for i in range(len(O)):
        (x0, z0), (x1, z1) = O[i], O[(i + 1) % len(O)]
        m = max(1, int(math.hypot(x1 - x0, z1 - z0) / (0.07 * H)))
        for j in range(m):
            t = j / m
            P.append((x0 + (x1 - x0) * t + r.uniform(-amp, amp), z0 + (z1 - z0) * t + r.uniform(-amp, amp)))
    return _prism(k, P, th, color, "xz", y, rough=rough)


def _frame(k, W, H, w, th, color, cz, y, r, rough=0.6, emit=0.0):
    """네모 테 (안이 뚫린 도톰한 판)."""
    A, B = _round_rect(W, H, r, 5, 0, cz), _round_rect(W - 2 * w, H - 2 * w, max(0.02, r - w), 5, 0, cz)
    n = len(A)
    V = [(x, y - th / 2, z) for x, z in A] + [(x, y + th / 2, z) for x, z in A] + [(x, y + th / 2, z) for x, z in B] + [(x, y - th / 2, z) for x, z in B]
    F = []
    for i in range(n):
        j = (i + 1) % n
        F += [(q * n + i, q * n + j, ((q + 1) % 4) * n + j, ((q + 1) % 4) * n + i) for q in range(4)]
    return _mesh(k, V, F, color, rough, emit, smooth=False)


def _diploma_face(k, s, W, H, cz, y0, big):
    """졸업장 앞면: 와인색·금색 테, "졸업장", 이름, 별 도장. s = 크기 배율 (폭 9 기준). y0 = 종이 앞면."""
    _frame(k, W - 0.9 * s, H - 0.9 * s, 0.2 * s, 0.1 * s, WINE, cz, y0 + 0.03 * s, 0.3 * s)                  # 앞면 y0 + 0.08 s
    if big:
        _frame(k, W - 1.55 * s, H - 1.55 * s, 0.09 * s, 0.1 * s, GOLD_DK, cz, y0 + 0.03 * s, 0.2 * s)
    e = 0.035 * s
    _txt(k, "졸업장", (0, y0 + e * 0.9, cz + 1.22 * s), 1.7 * s, INK, extrude=e, emit=0.0)
    _txt(k, "한가람", (0, y0 + e * 0.9, cz - 0.42 * s), 1.25 * s, WINE, extrude=e, emit=0.0)
    if big:
        for sg in (-1, 1):                                                                             # 이름 양옆 굵은 장식 점과 줄
            k.sphere(1.0, (sg * 2.35 * s, y0, cz - 0.42 * s), GOLD_DK, scale=(0.15 * s, 0.08 * s, 0.15 * s), rough=0.4)
            _tube(k, [(sg * 2.62 * s, y0, cz - 0.42 * s), (sg * 2.75 * s, y0, cz - 0.42 * s), (sg * 3.2 * s, y0, cz - 0.42 * s), (sg * 3.32 * s, y0, cz - 0.42 * s)],
                  [0.02 * s, 0.065 * s, 0.065 * s, 0.02 * s], GOLD_DK, sides=12, rough=0.4)
        _pivot(k, "seal", (0, y0 + 0.02 * s, cz - 1.55 * s), lambda kk: (
            kk.cyl(0.46 * s, 0.12 * s, (0, 0, 0), RIBBON, rot=(90, 0, 0), sides=48, rough=0.5, bevel=0.02), _puff_star(kk, 0.33 * s, 0.07 * s, GOLD, y=0.1 * s, back=0.08 * s, rough=0.35)))


def gp_diploma_big(k):
    """펼친 옛 졸업장 클로즈업 판 (폭 9, 높이 6, 원점 = 아래 가운데, 세워서 +y 를 봄)."""
    _sheet(k, 9.0, 6.0, 0.05, 0.2, PAPER_EDGE, 3.0, 2, y=-0.06)                                            # 빛바랜 가장자리 (앞면 0.04)
    _sheet(k, 9.0, 6.0, 0.05, 0.2, PAPER, 3.0, 5, y=0.0, inset=0.16)                                      # 앞면 0.10
    _diploma_face(k, 1.0, 9.0, 6.0, 3.0, 0.1, True)
    for s in (-1, 1):                                                                                     # 말린 위아래 끝
        _tube(k, [(-4.42, 0.02, 3.0 + s * 2.98), (-4.36, 0.02, 3.0 + s * 2.98), (0, 0.02, 3.0 + s * 2.99), (4.36, 0.02, 3.0 + s * 2.98), (4.42, 0.02, 3.0 + s * 2.98)],
              [0.12, 0.17, 0.17, 0.17, 0.12], PAPER_OLD, sides=20, rough=0.85)


def gp_diploma_flat(k):
    """펼친 졸업장 (손 소품, 2.1 x 1.4, 아래를 쥠). 글씨는 앞(+y)과 뒤(-y) 양쪽에서 바로 읽힘."""
    W, H, cz, s = 2.1, 1.4, 0.75, 2.1 / 9
    _sheet(k, W, H, 0.005, 0.08, PAPER, cz, 4)                                                            # 앞면 0.04

    def face(kk):
        _frame(kk, W - 0.2, H - 0.2, 0.06, 0.06, WINE, cz, 0.055, 0.08)
        _txt(kk, "졸업장", (0, 0.06, cz + 0.24), 0.46, INK, extrude=0.018)
        _txt(kk, "한가람", (0, 0.06, cz - 0.24), 0.36, WINE, extrude=0.018)
    _pivot(k, "dip_front", (0, 0, 0), face)
    _pivot(k, "dip_back", (0, 0, 0), face, rot=(0, 0, 180))


# ================================================================== 상자
def _dust_blob(k, x, y, z, r, seed):
    q = random.Random(seed)
    k.sphere(1.0, (x, y, z), DUST[seed % 3], scale=(r, r * 0.8, 0.075), rough=1.0)
    for i in range(3):
        a = q.uniform(0, TAU)
        k.sphere(1.0, (x + r * 0.7 * math.cos(a), y + r * 0.55 * math.sin(a), z), DUST[(seed + 1) % 3], scale=(r * 0.55, r * 0.45, 0.06 + 0.012 * i), rough=1.0)


_BZ = 1.72                                 # 몸통 높이


def _box_body(k):
    w, d, h = 4.0, 2.7, _BZ
    k.box((w - 0.5, d - 0.5, 0.2), (0, 0, 0.14), WOOD_IN, bevel=0.0, rough=0.9)                               # 바닥 (윗면 0.24)
    for s in (-1, 1):
        k.box((w - 0.4, 0.12, h - 0.18), (0, s * (d / 2 - 0.2), h / 2 + 0.02), WOOD_IN, rough=0.9, bevel=0.0)          # 안벽
        k.box((0.12, d - 0.42, h - 0.36), (s * (w / 2 - 0.2), 0, h / 2 + 0.03), WOOD_IN, rough=0.9, bevel=0.0)
    for i in range(3):                                                                                   # 겉 널빤지
        z = 0.06 + (h - 0.06) * (i + 0.5) / 3
        ph = (h - 0.06) / 3 - 0.035
        for s in (-1, 1):
            k.box((w - 0.16, 0.16, ph), (0, s * (d / 2 - 0.08), z), WOOD[(i + (s > 0)) % 3], rough=0.8, bevel=0.035)
            k.box((0.16, d - 0.36, ph), (s * (w / 2 - 0.08), 0, z), WOOD[(i + 1 + (s > 0)) % 3], rough=0.8, bevel=0.035)
    for sx in (-1, 1):                                                                                   # 쇠 모서리
        for sy in (-1, 1):
            k.box((0.42, 0.42, h + 0.02), (sx * (w / 2 - 0.13), sy * (d / 2 - 0.13), h / 2 + 0.01), IRON, rough=0.45, bevel=0.05)
            for z in (0.34, h - 0.34):
                k.sphere(1.0, (sx * (w / 2 - 0.13), sy * (d / 2 + 0.08), z), IRON_LT, scale=(0.1, 0.06, 0.1), rough=0.35)


def _box_lid(k):
    """원점 = 뒤쪽 아래 경첩. 앞 +y 로 2.7."""
    w, d = 4.0, 2.7
    for i in range(3):
        y = d * (i + 0.5) / 3
        k.box((w - 0.1, d / 3 - 0.035, 0.4), (0, y, 0.3), WOOD[(i * 2 + 1) % 3], rough=0.8, bevel=0.05)
    k.box((w - 0.5, d - 0.5, 0.2), (0, d / 2, 0.15), WOOD_IN, rough=0.9, bevel=0.0)                           # 안쪽 면 (아래 0.07)
    for s in (-1, 1):
        k.box((0.42, d + 0.1, 0.6), (s * 1.3, d / 2, 0.285), IRON, rough=0.45, bevel=0.05)                 # 쇠 띠 (윗면 0.57)
        for y in (0.4, d - 0.4):
            k.sphere(1.0, (s * 1.3, y, 0.59), IRON_LT, scale=(0.1, 0.1, 0.06), rough=0.35)


def _latch(k):
    k.box((0.62, 0.14, 0.72), (0, 1.46, _BZ + 0.02), GOLD_DK, rough=0.35, bevel=0.05)
    k.sphere(1.0, (0, 1.54, _BZ - 0.06), WOOD_IN, scale=(0.1, 0.06, 0.13), rough=0.6)


_LID_DUST = ((0.0, 1.5, 0.52, 1), (0.62, 0.75, 0.36, 2), (-0.6, 0.62, 0.4, 3), (-1.73, 1.7, 0.14, 4), (0.55, 2.2, 0.32, 5))


def _lid_dust(k, z=0.51):
    for x, y, r, sd in _LID_DUST:
        _dust_blob(k, x, y, z, r, sd)


def gp_box(k):
    """먼지 쌓인 나무 상자 (폭 4, 깊이 2.7, 높이 2.3, 닫힘)."""
    _box_body(k)

    def lid(kk):
        _box_lid(kk)
        _lid_dust(kk)
    _pivot(k, "box_lid", (0, -1.35, _BZ - 0.08), lid)
    _latch(k)


def gp_box_open(k):
    """상자 뚜껑이 삐걱 열림 (1->20프레임, 뒤로 105도). 안에 두루마리 졸업장과 별 배지. 뚜껑 위 먼지는 열리며 작아짐."""
    _box_body(k)
    st = {}

    def lid(kk):
        _box_lid(kk)
        st["d"] = _pivot(kk, "box_dust", (0, 0, 0.51), lambda q: _lid_dust(q, 0.0))
        kk.box((0.62, 0.14, 0.72), (0, 2.81, 0.1), GOLD_DK, rough=0.35, bevel=0.05)                       # 닫힌 상자의 걸쇠와 같은 자리
        kk.sphere(1.0, (0, 2.89, 0.02), WOOD_IN, scale=(0.1, 0.06, 0.13), rough=0.6)
    p = _pivot(k, "box_lid", (0, -1.35, _BZ - 0.08), lid)
    R = []
    for f in range(1, 27):
        t = (f - 1) / 19.0
        a = 8 * _ease(t / 0.28) + 97 * _ease((t - 0.22) / 0.78) if t <= 1 else 105 + 3.0 * math.sin((f - 20) / 6.0 * math.pi) * (1 - (f - 20) / 6.0)
        R.append((f, (a, 0, 0)))
    _keys(p, "rotation_euler", R, "LINEAR", deg=True)
    _keys(st["d"], "scale", [(1, (1, 1, 1)), (5, (1, 1, 1)), (12, (0.6, 0.6, 0.6)), (15, (0, 0, 0))], "LINEAR")
    # 안: 와인색 천 위에 졸업장과 별
    k.sphere(1.0, (0, 0, 0.55), WINE, scale=(1.66, 1.02, 0.42), rough=0.9)
    for x, y, r in ((1.1, 0.5, 0.5), (-1.15, 0.45, 0.5), (1.05, -0.5, 0.5), (-1.1, -0.5, 0.5), (0.0, 0.62, 0.42)):
        k.sphere(1.0, (x, y, 0.72), WINE_DK, scale=(r, r * 0.72, 0.4), rough=0.9)
    _pivot(k, "box_scroll", (0.35, -0.12, 1.32), _rolled(k, 2.1, 0.26), rot=(-52, 86, 0))
    _pivot(k, "box_star", (-1.02, 0.42, 1.42), lambda kk: _badge(kk, 0.52), rot=(38, 0, -8))


def gp_dust(k):
    """상자 위 큰 먼지 덩이 12개가 퍼지며 작아짐 (1->30프레임). 원점 = 상자와 같은 자리(상자 바닥 가운데), 먼지는 z 2.3 에서 시작."""
    r = random.Random(12)
    for i in range(12):
        a = TAU * i / 12 + r.uniform(-0.2, 0.2)
        rad = r.uniform(0.34, 0.6)
        x0, y0, z0 = 1.3 * math.cos(a), 0.8 * math.sin(a) + 0.2, 2.4
        dx, dy, dz = 1.9 * math.cos(a) * r.uniform(0.8, 1.3), 1.3 * math.sin(a) + 0.5, r.uniform(1.0, 2.5)

        def puff(kk, i=i, rad=rad):
            q = random.Random(100 + i)
            kk.sphere(rad, (0, 0, 0), DUST[i % 3], rough=1.0, emit=0.06)
            for j in range(6):
                b, c = TAU * j / 6 + q.uniform(-0.3, 0.3), q.uniform(-0.6, 0.8)
                kk.sphere(rad * q.uniform(0.5, 0.68), (0.72 * rad * math.cos(b) * math.cos(c), 0.72 * rad * math.sin(b) * math.cos(c), 0.72 * rad * math.sin(c)), DUST[i % 3], rough=1.0, emit=0.06)
        p = _pivot(k, "dust_%02d" % i, (x0, y0, z0), puff)
        f0, f1 = 1 + i % 3, 25 + i % 6
        L, S, R = [], [], []
        for f in range(1, 31):
            t = min(1.0, max(0.0, (f - f0) / (f1 - f0)))
            e = 1 - (1 - t) ** 2.4
            L.append((f, (x0 + dx * e, y0 + dy * e, z0 + dz * e)))
            s = _ease(t / 0.2) * (1 - _ease((t - 0.3) / 0.7))
            S.append((f, (s, s, s)))
            R.append((f, (0, 40 * e * (1 if i % 2 else -1), 0)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")
        _keys(p, "rotation_euler", R, "LINEAR", deg=True)


# ================================================================== 손 소품
def gp_flash(k):
    """손전등 (손 소품, 앞 +y, 길이 1.7, 원점 = 쥐는 자리). 앞면만 밝음."""
    def b(kk):
        _lathe(kk, [(0, -0.78), (0.17, -0.78), (0.21, -0.73), (0.21, 0.22), (0.24, 0.28), (0.36, 0.5), (0.38, 0.56), (0.38, 0.84), (0.34, 0.88), (0.3, 0.86), (0.3, 0.76), (0, 0.76)],
               "#e2573a", sides=40, rough=0.4)
        for z in (-0.5, -0.02):
            kk.torus(0.205, 0.05, (0, 0, z), "#39404f", seg=40, ring=12, rough=0.6)
        kk.torus(0.37, 0.06, (0, 0, 0.84), "#39404f", seg=40, ring=12, rough=0.5)
        _lathe(kk, [(0, 0.7)] + [(0.292 * math.cos(q), 0.78 + 0.1 * math.sin(q)) for q in (math.pi / 2 * j / 8 for j in range(8))] + [(0, 0.88)], "#fff6c4", sides=48, rough=0.3, emit=2.0)
    _pivot(k, "flash", (0, 0, 0), b, rot=(-90, 0, 0))
    k.box((0.13, 0.26, 0.09), (0, 0.1, 0.225), "#ffd84a", rough=0.5, bevel=0.03)                               # 스위치


def _flower(k, col, col2, r=0.3):
    """둥근 꽃 한 송이 (원점 = 꽃 가운데, 위 +z): 겹꽃잎."""
    k.sphere(1.0, (0, 0, -0.02), col, scale=(r * 0.72, r * 0.72, r * 0.62), rough=0.7)
    for ring, (n, R, z, s) in enumerate(((6, 0.68, -0.05, 0.5), (4, 0.36, 0.42, 0.42))):
        for i in range(n):
            a = TAU * (i + 0.5 * ring) / n
            k.sphere(1.0, (r * R * math.cos(a), r * R * math.sin(a), r * z), (col, col2)[(i + ring) % 2], scale=(r * s, r * s, r * s * 0.92), rough=0.7)
    k.sphere(1.0, (0, 0, r * 0.66), col2, scale=(r * 0.27, r * 0.27, r * 0.24), rough=0.7)


def gp_bouquet(k):
    """꽃다발 (손 소품, 세워 쥠, 높이 약 2.4, 폭 1.7, 원점 = 손잡이 아래 끝)."""
    _tube(k, [(0, 0, 0.0), (0, 0, 0.06), (0, 0, 0.7)], [0.1, 0.15, 0.13], "#5f9e54", sides=20, rough=0.7)
    n = 48                                                                                              # 물결진 포장지 (안팎 있는 고깔)
    V, F = [], []
    prof = ((0.17, 0.42, 0), (0.28, 0.8, 0.0), (0.52, 1.25, 0.3), (0.76, 1.62, 1.0), (0.71, 1.6, 1.0), (0.46, 1.24, 0.3), (0.2, 0.8, 0.0), (0.05, 0.6, 0))
    for r, z, w in prof:
        for i in range(n):
            a = TAU * i / n
            g = 1 + 0.07 * w * math.sin(8 * a)
            V.append((r * g * math.cos(a), r * g * math.sin(a), z + 0.09 * w * math.sin(4 * a + 1)))
    for q in range(len(prof) - 1):
        F += [(q * n + i, q * n + (i + 1) % n, (q + 1) * n + (i + 1) % n, (q + 1) * n + i) for i in range(n)]
    F += [tuple(range(n)), tuple((len(prof) - 1) * n + i for i in range(n))]
    _mesh(k, V, F, "#fff3df", 0.8)
    k.sphere(1.0, (0, 0, 1.52), "#4f9850", scale=(0.56, 0.56, 0.36), rough=0.8)
    cols = (("#ff8fa8", "#ffb3c4"), ("#fff0c8", "#ffe19a"), ("#c23a5c", "#d95678"), ("#ffc04a", "#ffd987"))
    pos = [(0, 0, 2.1, 0)] + [(0.42 * math.cos(TAU * i / 6), 0.42 * math.sin(TAU * i / 6), 1.87, 1 + i % 3) for i in range(6)]
    for i, (x, y, z, c) in enumerate(pos):
        _pivot(k, "flower%d" % i, (x, y, z), lambda kk, c=c: _flower(kk, *cols[c], r=0.275), rot=(-30 * y / 0.42, 30 * x / 0.42, 0))
    for i in range(6):                                                                                  # 잎
        a = TAU * (i + 0.5) / 6
        _tube(k, [(q * math.cos(a), q * math.sin(a), z) for q, z in ((0.4, 1.5), (0.62, 1.72), (0.82, 1.86), (0.94, 1.9))], [0.06, 0.13, 0.1, 0.02], "#5fae57", sides=12, rough=0.7, flat=0.4)
    k.torus(0.2, 0.07, (0, 0, 0.55), RIBBON, seg=36, ring=12, rough=0.5)
    for s in (-1, 1):
        _tube(k, [(0, 0.27, 0.56), (s * 0.16, 0.33, 0.68), (s * 0.34, 0.33, 0.68), (s * 0.34, 0.31, 0.52), (s * 0.16, 0.31, 0.5), (0, 0.27, 0.56)], [0.05, 0.08, 0.085, 0.08, 0.07, 0.05], RIBBON, sides=14, rough=0.5)
        _tube(k, [(0, 0.28, 0.54), (s * 0.1, 0.34, 0.36), (s * 0.2, 0.36, 0.14), (s * 0.22, 0.36, 0.06)], [0.05, 0.08, 0.09, 0.04], RIBBON, sides=12, rough=0.5, flat=0.5, up=(0, 1, 0))
    k.sphere(0.12, (0, 0.33, 0.55), WINE, rough=0.5)


def gp_match(k):
    """성냥갑 (손 소품, 폭 1.1, 불 없음): 반쯤 열린 서랍에 빨간 머리 성냥 다섯 개비. 앞 +y."""
    k.box((1.1, 0.4, 0.76), (0, 0, 0.42), "#2f5d8c", rough=0.6, bevel=0.04)
    _plate(k, 0.66, 0.5, 0.06, CREAM, y=0.215, cz=0.42, r=0.1, rough=0.7)                                      # 앞면 0.245
    _tube(k, [(0, 0.27, 0.25), (0, 0.27, 0.27), (0, 0.27, 0.31), (0, 0.27, 0.37), (0, 0.27, 0.44), (0, 0.27, 0.52), (0, 0.27, 0.59), (0, 0.27, 0.64)], [0.03, 0.07, 0.105, 0.12, 0.105, 0.065, 0.03, 0.01], "#ff8a3c", sides=16, rough=0.6, flat=0.4, up=(0, 1, 0))
    k.box((0.98, 0.3, 0.5), (0, 0, 0.72), "#f3e3c0", rough=0.8, bevel=0.02)                                   # 서랍 (윗면 0.97)
    for i in range(5):
        x = -0.36 + 0.18 * i
        k.box((0.075, 0.075, 0.5), (x, 0.0, 0.9 + 0.03 * (i % 2)), "#ecd2a0", rough=0.8, bevel=0.01)
        k.sphere(1.0, (x, 0.0, 1.17 + 0.03 * (i % 2)), "#d8362f", scale=(0.075, 0.075, 0.1), rough=0.7)


# ================================================================== 문
def _door_leaf(k):
    """문짝: 원점 = 경첩 쪽(-x 끝) 바닥, +x 로 폭 4.4. 앞뒤가 같은 모양."""
    W, H = 4.4, 7.5
    k.box((W - 0.12, 0.2, H - 0.12), (W / 2, 0, H / 2), WOOD_IN, rough=0.9, bevel=0.0)
    for i in range(5):
        w = W / 5
        k.box((w - 0.05, 0.34, H - 0.02), (w * (i + 0.5), 0, H / 2), WOOD[(0, 2, 1, 0, 2)[i]], rough=0.8, bevel=0.05)     # 앞면 0.17
    for z in (1.25, 6.25):                                                                               # 쇠 띠
        k.box((W - 0.25, 0.5, 0.5), (W / 2, 0, z), IRON, rough=0.45, bevel=0.06)                          # 앞면 0.25
        for x in (0.5, 1.55, 2.6, 3.65):
            for s in (-1, 1):
                k.sphere(1.0, (x, s * 0.25, z), IRON_LT, scale=(0.12, 0.08, 0.12), rough=0.35)
    for s in (-1, 1):                                                                                   # 둥근 고리 손잡이
        k.cyl(0.3, 0.14, (3.75, s * 0.22, 3.75), IRON, rot=(90, 0, 0), sides=36, rough=0.45, bevel=0.03)
        k.torus(0.34, 0.075, (3.75, s * 0.36, 3.45), IRON_LT, rot=(90, 0, 0), seg=36, ring=12, rough=0.35)
        k.sphere(1.0, (3.75, s * 0.33, 3.78), IRON_LT, scale=(0.12, 0.1, 0.12), rough=0.35)


def gp_door(k):
    """종탑 나무 문 (폭 4.4, 높이 7.5, 닫힘). 원점 = 바닥 가운데, 앞 +y = 방 안쪽. 문틀은 세트가 가짐."""
    _pivot(k, "door_leaf", (-2.2, 0, 0), _door_leaf)


def gp_door_slam(k):
    """문이 방 안쪽(+y)으로 벌컥 열림 (1->8프레임, 경첩 = -x 쪽, 100도), 그 뒤 살짝 흔들리다 12프레임에 멈춤."""
    p = _pivot(k, "door_leaf", (-2.2, 0, 0), _door_leaf)
    A = (0, 6, 24, 52, 80, 98, 105, 104, 100.5, 98.5, 99.4, 100)
    _keys(p, "rotation_euler", [(1 + i, (0, 0, a)) for i, a in enumerate(A)], "LINEAR", deg=True)


# ================================================================== 사진기·빛·꽃가루
def gp_camera_old(k):
    """삼각대에 올린 낡은 주름상자 사진기 (높이 4.6, 렌즈 +y). 원점 = 바닥 가운데."""
    top = 3.1
    for i in range(3):                                                                                  # 다리
        a = math.radians(90 + 60 + 120 * i)
        c, s = math.cos(a), math.sin(a)
        _tube(k, [(1.18 * c, 1.18 * s, 0.05), (1.14 * c, 1.14 * s, 0.14), (0.7 * c, 0.7 * s, 1.55)], [0.07, 0.11, 0.12], WOOD[1], sides=16, rough=0.7)
        _tube(k, [(0.74 * c, 0.74 * s, 1.42), (0.7 * c, 0.7 * s, 1.55), (0.2 * c, 0.2 * s, top)], [0.15, 0.165, 0.15], WOOD[0], sides=16, rough=0.7)
        k.sphere(0.12, (1.17 * c, 1.17 * s, 0.12), IRON, rough=0.5)
        k.sphere(0.19, (0.7 * c, 0.7 * s, 1.55), GOLD_DK, rough=0.35)
    k.cyl(0.4, 0.24, (0, 0, top + 0.06), GOLD_DK, sides=36, rough=0.35, bevel=0.04)
    k.box((1.0, 1.9, 0.16), (0, 0.1, top + 0.24), WOOD_DK, rough=0.6, bevel=0.04)                            # 받침 레일 (윗면 3.42)
    z = 4.0
    k.box((1.42, 0.46, 1.2), (0, -0.62, z), WOOD[0], rough=0.6, bevel=0.08)                                    # 뒤 몸통
    k.box((1.16, 0.28, 0.94), (0, 0.72, z - 0.05), WOOD[2], rough=0.6, bevel=0.07)                             # 앞판
    n = 5                                                                                               # 주름상자
    V, F = [], []
    N = 2 * n + 1
    for i in range(N):
        y = -0.45 + 1.08 * i / (N - 1)
        g = (0.56 if i % 2 else 0.46) - 0.05 * i / (N - 1)
        V += [(x * g / 0.5, y, z - 0.02 + q * g * 0.84 / 0.5) for x, q in _round_rect(1.0, 1.0, 0.14, 3)]
    m = len(V) // N
    for i in range(N - 1):
        F += [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for j in range(m)]
    F += [tuple(range(m)), tuple((N - 1) * m + j for j in range(m))]
    _mesh(k, V, F, "#5a2433", 0.8, smooth=False)

    def lens(kk):
        _lathe(kk, [(0, 0), (0.36, 0), (0.36, 0.12), (0.29, 0.16), (0.29, 0.42), (0.35, 0.46), (0.35, 0.56), (0.27, 0.58), (0.25, 0.46), (0, 0.46)], GOLD, sides=40, rough=0.3)
        kk.sphere(1.0, (0, 0, 0.46), "#22304a", scale=(0.25, 0.25, 0.1), rough=0.12)
        kk.sphere(1.0, (0.08, 0.1, 0.54), "#cfe6ff", scale=(0.06, 0.05, 0.03), rough=0.2, emit=0.6)
    _pivot(k, "lens", (0, 0.84, z - 0.05), lens, rot=(-90, 0, 0))
    k.box((0.44, 0.3, 0.2), (0, -0.62, z + 0.66), GOLD_DK, rough=0.35, bevel=0.05)                              # 위 파인더 (윗면 4.76)
    # 뒤에 걸친 와인색 천
    V, F = [], []
    prof = [(-0.36, 0.66), (-0.5, 0.71), (-0.75, 0.72), (-0.95, 0.68), (-1.05, 0.5), (-1.08, 0.1), (-1.12, -0.4), (-1.16, -0.86)]
    c = 25
    for (y, q) in prof:
        for j in range(c):
            u = -1 + 2 * j / (c - 1)
            drop = max(0.0, abs(u) - 0.68) / 0.32
            fold = 0.035 * math.sin(u * 11) * min(1.0, max(0.0, (0.6 - q)) * 1.4 + drop * 0.5)
            x = 0.8 * (u / 0.68 if abs(u) < 0.68 else math.copysign(1 + 0.1 * drop, u))
            zq = q if q < 0.3 else q - drop * 1.05
            V.append((x, y - 0.0 + fold - (0.05 * drop if q < 0.3 else 0), z + min(zq, q)))
    for i in range(len(prof) - 1):
        F += [(i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j) for j in range(c - 1)]
    ob = _mesh(k, V, F, WINE, 0.9)
    md = ob.modifiers.new("solid", "SOLIDIFY")
    md.thickness, md.offset = 0.07, 0.0


def gp_flashpop(k):
    """찰칵 흰 별빛 (1->8프레임, 지름 약 2.6, 원점 = 가운데, 양면). 9프레임부터 안 보임."""
    def b(kk):
        _spark_shape(kk, 1.3, WHITE, 2.4, waist=0.24, th=0.12)
        _pivot(kk, "pop_x", (0, 0, 0), lambda q: _spark_shape(q, 0.78, "#fff6cf", 2.0, waist=0.3, th=0.24), rot=(0, 45, 0))
    p = _pivot(k, "flashpop", (0, 0, 0), b)
    S = (0.0, 0.7, 1.08, 1.12, 0.98, 0.72, 0.36, 0.0)
    _keys(p, "scale", [(i + 1, (s,) * 3) for i, s in enumerate(S)], "LINEAR")
    _keys(p, "rotation_euler", [(1, (0, -14, 0)), (8, (0, 16, 0))], "LINEAR", deg=True)


def gp_confetti(k):
    """큰 종이 꽃가루 40개 (48프레임 이음매 없는 반복, 범위 [-9..9, -7..9, 0.3..13])."""
    r = random.Random(40)
    P = 48
    cols = ("#ff7f9c", "#ffd23a", "#6fc7f2", "#8fd98a", "#fff4dc", "#c98bea")
    for i in range(40):
        w, h = r.uniform(0.5, 0.62), r.uniform(0.72, 0.92)

        def paper(kk, i=i, w=w, h=h):
            n = 8
            V, F = [], []
            for j in range(n + 1):                                                                       # 살짝 휜 도톰한 종이
                t = -1 + 2 * j / n
                for x, e in ((-w / 2, 0), (w / 2, 0), (w / 2, 1), (-w / 2, 1)):
                    V.append((x, 0.14 * h * t * t + 0.045 * e, h / 2 * t))
            for j in range(n):
                F += [(4 * j + q, 4 * j + (q + 1) % 4, 4 * j + 4 + (q + 1) % 4, 4 * j + 4 + q) for q in range(4)]
            F += [(0, 1, 2, 3), (4 * n, 4 * n + 1, 4 * n + 2, 4 * n + 3)]
            _mesh(kk, V, F, cols[i % 6], 0.7, 0.12, smooth=False)
        p = _pivot(k, "conf_%02d" % i, (0, 0, 0), paper)
        x0, y0 = -8.2 + 16.4 * ((i * 0.618034) % 1.0), -6.5 + 15 * ((i * 0.7548777) % 1.0)
        fall = r.uniform(5.0, 6.5)
        z1 = 0.5 + (12.6 - fall - 0.5) * ((i * 0.5698403) % 1.0)
        o, a, b = int(P * ((i * 0.41421) % 1.0)), r.uniform(0, 360), r.uniform(0, 360)
        kx, kz = r.choice((-1, 1)), r.choice((-1, 1))
        L, S, R = [], [], []
        for f in range(P + 1):
            t = ((f + o) % P) / (P - 1.0)
            s = _ease(min(1.0, t / 0.1, (1 - t) / 0.12))
            L.append((1 + f, (x0 + 0.5 * math.sin(TAU * 1.5 * t + a), y0 + 0.3 * math.sin(TAU * t + b), z1 + fall * (1 - t))))
            S.append((1 + f, (s, s, s)))
            R.append((1 + f, (a + kx * 360 * f / P, 25 * math.sin(TAU * f / P + b), b + kz * 360 * f / P)))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", S, "LINEAR", cyc=True)
        _keys(p, "rotation_euler", R, "LINEAR", cyc=True, deg=True)


# ================================================================== 숫자판·발자국
def _panel(k):
    """크림색 테 + 와인색 바탕 판 (폭 7, 높이 3.7, 원점 = 가운데). 바탕 앞면 0.40."""
    _plate(k, 7.0, 3.7, 0.6, CREAM, y=0.0, r=0.8, rough=0.45, emit=0.1)
    _plate(k, 6.36, 3.06, 0.5, WINE, y=0.15, r=0.52, rough=0.55)


def _num(k, text):
    def b(kk):
        _panel(kk)
        _txt(kk, text, (0, 0.47, 0.0), 2.2, "#fff6df", emit=0.9, extrude=0.1)
    p = _pivot(k, "num_float", (0, 0, 0), b)
    _cyc(p, "location", lambda u: (0, 0, 0.1 * _sin(u)), 48)


def gp_num30(k):
    """떠 있는 숫자판 "30명" (폭 7, 원점 = 가운데, 48프레임 둥실)."""
    _num(k, "30명")


def gp_num31(k):
    """떠 있는 숫자판 "31명"."""
    _num(k, "31명")


def gp_num32(k):
    """떠 있는 숫자판 "32명"."""
    _num(k, "32명")


def _sole(k, col, emit, y, th, g=1.0, side=1, groove=None):
    """신발 밑창 자국 (정면 판, 앞코가 위). side = 안쪽으로 휘는 방향, groove = 가로 홈 색."""
    A = ((-1.0, 0.0), (-0.985, 0.13), (-0.93, 0.25), (-0.82, 0.335), (-0.65, 0.375), (-0.45, 0.36), (-0.25, 0.315), (-0.05, 0.3), (0.15, 0.345), (0.35, 0.43), (0.55, 0.485), (0.75, 0.47),
         (0.9, 0.4), (1.02, 0.28), (1.08, 0.14), (1.1, 0.0))
    N = 60                                                                      # 매끈하게 잇기 (Catmull-Rom)
    C = []
    m = len(A) - 1
    for i in range(N + 1):
        q = m * i / N
        a = min(m - 1, int(q))
        t = q - a
        P = [A[max(0, min(m, a + d))] for d in (-1, 0, 1, 2)]
        C.append(tuple(0.5 * (2 * P[1][c] + (P[2][c] - P[0][c]) * t + (2 * P[0][c] - 5 * P[1][c] + 4 * P[2][c] - P[3][c]) * t * t + (3 * P[1][c] - P[0][c] - 3 * P[2][c] + P[3][c]) * t ** 3) for c in (0, 1)))
    bend = lambda z: side * 0.1 * math.sin((z + 1) * 1.35)
    out = [(g * (bend(z) + w), g * z) for z, w in C] + [(g * (bend(z) - w), g * z) for z, w in C[1:-1]][::-1]
    _prism(k, out, th, col, "xz", y, rough=0.5, emit=emit)
    if groove:
        for z, w in ((0.72, 0.3), (0.38, 0.27), (-0.12, 0.33), (-0.62, 0.22)):
            q = 0.12 if z == -0.12 else 0.085
            _plate(k, 2 * w * g, q * g, 0.08, groove, cx=g * bend(z), y=y + th / 2 + 0.02, cz=g * z, r=0.04, rough=0.6)


def gp_steps3(k):
    """발자국 아이콘 셋이 화면 왼쪽부터 하나씩 켜지는 판 (폭 7, 원점 = 가운데, 1->30프레임: 3, 12, 21 에서 켜짐). 셋째는 하늘색(정체 모를 발소리)."""
    def b(kk):
        _panel(kk)
        for i, (c, f0) in enumerate((("#ffd45a", 3), ("#ffd45a", 12), ("#8fe3ff", 21))):
            x = 2.02 * (1 - i)
            rot = (0, (-9, 9, -9)[i], 0)
            _pivot(kk, "sole_off%d" % i, (x, 0, 0), lambda q, i=i: _sole(q, WINE_DK, 0.0, 0.42, 0.14, 0.9, (1, -1, 1)[i]), rot=rot)              # 꺼진 자국 (앞면 0.49)
            on = _pivot(kk, "sole_on%d" % i, (x, 0.46, 0), lambda q, c=c, i=i: _sole(q, c, 0.9, 0.06, 0.2, 1.13, (1, -1, 1)[i], WINE), rot=rot)     # 켜진 자국 (앞면 0.62)
            _keys(on, "scale", [(1, (0, 0, 0)), (f0, (0, 0, 0)), (f0 + 2, (0.8,) * 3), (f0 + 4, (1.16,) * 3), (f0 + 6, (0.97,) * 3), (f0 + 8, (1,) * 3)], "LINEAR")
    p = _pivot(k, "steps_float", (0, 0, 0), b)
    _cyc(p, "location", lambda u: (0, 0, 0.08 * _sin(u)), 48)


# ================================================================== 종
def _bell(k):
    """청동 종 (원점 = 매다는 자리, 아래로 5.0, 입 지름 5.2)."""
    _lathe(k, [(0, 0.0), (0.55, -0.02), (1.05, -0.16), (1.42, -0.5), (1.56, -1.0), (1.62, -1.8), (1.72, -2.6), (1.92, -3.35), (2.24, -3.95), (2.54, -4.32), (2.6, -4.5), (2.52, -4.62), (2.36, -4.6),
               (2.2, -4.3), (1.75, -3.5), (1.45, -2.2), (1.3, -0.8), (0.0, -0.5)], BRONZE, sides=72, rough=0.35)
    k.torus(1.61, 0.1, (0, 0, -1.22), BRONZE_HI, seg=72, ring=14, rough=0.35)
    k.torus(1.75, 0.1, (0, 0, -2.65), BRONZE_DK, seg=72, ring=14, rough=0.4)
    k.torus(2.42, 0.13, (0, 0, -4.16), BRONZE_HI, seg=72, ring=14, rough=0.35)


def gp_bell_ring(k):
    """종탑의 큰 청동 종이 좌우로 흔들림 (48프레임 = 한 번 왕복 반복, 종 높이 5). 원점 = 멈춘 종의 아래 끝(입) 가운데: 세트의 종 자리에 그대로 놓는다. 위 들보 고리까지 높이 6."""
    def swing(kk):
        for s in (-1, 1):
            _tube(kk, [(s * 0.42, 0, 0.0), (s * 0.5, 0, 0.3), (s * 0.3, 0, 0.62), (0, 0, 0.72)], [0.17, 0.17, 0.16, 0.15], BRONZE_DK, sides=16, rough=0.45)
        _pivot(kk, "bell_cup", (0, 0, 0), _bell)
    st = _pivot(k, "bell_swing", (0, 0, 5.6), lambda kk: _pivot(kk, "bell_in", (0, 0, -0.6), swing))
    _cyc(st, "rotation_euler", lambda u: (0, 15 * _sin(u), 0), 48, deg=True)

    def clap(kk):
        _tube(kk, [(0, 0, 0), (0, 0, -1.8), (0, 0, -3.8)], [0.12, 0.12, 0.13], IRON, sides=14, rough=0.5)
        kk.sphere(1.0, (0, 0, -4.05), IRON_LT, scale=(0.42, 0.42, 0.46), rough=0.4)
    c = _pivot(k, "bell_clapper", (0, 0, -0.9), clap)
    c.parent = st
    _cyc(c, "rotation_euler", lambda u: (0, -13 * _sin(u, 1, 0.08), 0), 48, deg=True)
    k.cyl(0.24, 1.7, (0, 0, 5.66), IRON, rot=(90, 0, 0), sides=28, rough=0.45, bevel=0.04)                         # 흔들림 축


# ------------------------------------------------------------------ 목록
NAMES = ("gp_box gp_box_open gp_dust gp_diploma_big gp_star_big gp_diploma gp_diploma_flat gp_star gp_flash gp_bouquet gp_match gp_door gp_door_slam gp_camera_old "
         "gp_flashpop gp_confetti gp_steps3 gp_num30 gp_num31 gp_num32 gp_bell_ring").split()
_NOSHADOW = set("gp_flashpop gp_steps3 gp_num30 gp_num31 gp_num32 gp_star_big gp_dust".split())                    # 빛·떠 있는 판·먼지는 그림자를 안 만듦


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
        if name in _NOSHADOW:
            for o in k.root.children_recursive:
                o.visible_shadow = False
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}

_NM = dict(size=(7.0, 0.9, 3.7))
SIZES = {
    "gp_box": dict(size=(4.2, 3.0, 2.4)), "gp_box_open": dict(size=(4.2, 3.6, 4.6)), "gp_dust": dict(size=(6.5, 4.5, 5.2)), "gp_diploma_big": dict(size=(9.1, 0.6, 6.3)),
    "gp_star_big": dict(size=(5.2, 2.6, 5.2)), "gp_diploma": dict(size=(0.7, 0.8, 1.95), hand=True), "gp_diploma_flat": dict(size=(2.1, 0.2, 1.45), hand=True),
    "gp_star": dict(size=(0.95, 0.3, 0.95), hand=True), "gp_flash": dict(size=(0.86, 1.7, 0.86), hand=True), "gp_bouquet": dict(size=(1.8, 1.8, 2.4), hand=True),
    "gp_match": dict(size=(1.1, 0.5, 1.3), hand=True), "gp_door": dict(size=(4.4, 0.9, 7.5)), "gp_door_slam": dict(size=(5.6, 5.0, 7.5)),
    "gp_camera_old": dict(size=(2.4, 2.9, 4.8)), "gp_flashpop": dict(size=(2.8, 0.5, 2.8)), "gp_confetti": dict(size=(18.0, 16.0, 13.0)), "gp_steps3": dict(_NM),
    "gp_num30": dict(_NM), "gp_num31": dict(_NM), "gp_num32": dict(_NM), "gp_bell_ring": dict(size=(7.6, 5.4, 6.0)),
}
