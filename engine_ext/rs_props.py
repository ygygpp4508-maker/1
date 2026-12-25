# -*- coding: utf-8 -*-
"""35편 "인간은 나 하나뿐인 로봇 학교" 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 상표나 유명 작품의 로봇·소품을 닮지 않은 창작 소품. 글자는 검은고딕(OFL).

lg_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (rs_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay 또는 shift_keys(root, n).

반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 띄움. 반투명 재질·가는 선 없음. 사라짐은 크기 0.
"""
import math
import os
import random

import numpy as np

import dr_props as D
import game_props as G
import gp_props as P
import tw_props as T
import yg_props as Y

_tube, _plate, _prism, _round_rect, _lathe, _mesh = G._tube, G._plate, G._prism, G._round_rect, G._lathe, G._mesh
_keys, _pivot = T._keys, T._pivot
_cyc, _sin = D._cyc, D._sin
_ease, _sheet, _frame, _spark_shape = P._ease, P._sheet, P._frame, P._spark_shape
_curve, _stube, _ring, _blob, _crisp, _bevel = Y._curve, Y._stube, Y._ring, Y._blob, Y._crisp, Y._bevel
_rgb, _ramp, _paint, _polar, _leaf3, _twinkle = Y._rgb, Y._ramp, Y._paint, Y._polar, Y._leaf3, Y._twinkle
shift_keys = T.shift_keys
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
WHITE, CREAM = "#f6f7fb", "#fff3dc"
YEL, YEL_DK, NAVY, LIME, LIME_DK, WARN, WARN_DK = "#ffd23f", "#f2b32a", "#26306b", "#b6ff3c", "#7fcf1f", "#ff3b4e", "#b81f35"
LIME_L, WARN_L = "#92ea22", "#ee2338"                                                     # 스스로 빛나는 부품용 (빛을 더하면 라임·빨강으로 보임)
BLACK, SCREEN, GREY, GREY_DK, GREY_LT = "#15171f", "#10131c", "#aab2c2", "#6c7488", "#d6dce8"
CYAN, PINK, PURPLE, GOLD, GOLD_DK = "#35d6e6", "#ff5fb0", "#7a5cff", "#ffc93c", "#d9962a"
SMOKE = ("#eef0f2", "#dcdfe4", "#cbd0d8")


# ------------------------------------------------------------------ 도우미
def _ribbon(k, pts, w, color, y, th=0.08, closed=False, seed=1, wob=0.12, rough=0.9, taper=True):
    """정면을 보는 납작한 굵은 선 (크레파스 획). pts = [(x, z)], y = 뒷면 자리, 앞면 = y + th."""
    r = random.Random(seed)
    n = len(pts)
    V = []
    for i, (x, z) in enumerate(pts):
        a = pts[(i - 1) % n] if closed or i else pts[0]
        b = pts[(i + 1) % n] if closed or i < n - 1 else pts[-1]
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dz) or 1.0
        q = w / 2 * (1 + r.uniform(-wob, wob))
        if not closed and taper:
            q *= 0.35 + 0.65 * _ease(min(1.0, min(i, n - 1 - i) / 2.0))
        nx, nz = -dz / L * q, dx / L * q
        V += [(x + nx, y, z + nz), (x - nx, y, z - nz), (x - nx, y + th, z - nz), (x + nx, y + th, z + nz)]
    F = []
    for i in range(n if closed else n - 1):
        a, b = 4 * i, 4 * ((i + 1) % n)
        F += [(a + j, a + (j + 1) % 4, b + (j + 1) % 4, b + j) for j in range(4)]
    if not closed:
        F += [(0, 1, 2, 3), (4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1)]
    return _mesh(k, V, F, color, rough, 0.0, smooth=False)


def _oval(cx, cz, rx, rz, n=40, wob=0.0, seed=1, rot=0.0):
    r = random.Random(seed)
    p = [r.uniform(0, TAU) for _ in range(3)]
    O = []
    c_, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for i in range(n):
        a = TAU * i / n
        q = 1 + wob * (math.sin(3 * a + p[0]) + 0.7 * math.sin(5 * a + p[1]) + 0.5 * math.sin(7 * a + p[2]))
        x, z = rx * q * math.cos(a), rz * q * math.sin(a)
        O.append((cx + x * c_ - z * s_, cz + x * s_ + z * c_))
    return O


def _mixhex(a, b, t):
    A, B = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(A, B))


def _puff(k, R, col, seed=1, n=6, vox=0.13, emit=0.05):
    r = random.Random(seed)
    b = [(0, 0, 0, R)]
    for j in range(n):
        e = TAU * j / n + r.uniform(-0.3, 0.3)
        b.append((0.62 * R * math.cos(e), 0.5 * R * r.uniform(-1, 1), 0.62 * R * math.sin(e), R * r.uniform(0.5, 0.66)))
    return _blob(k, b, col, voxel=max(0.025, vox * R), smooth=4, rough=1.0, emit=emit)


def _drop3(k, r, col="#7cc9f0"):
    """굵은 물방울 (가운데 원점, 길이 약 2.9 r)."""
    n = 22
    P_ = [(1.32 * r * math.sin(math.pi * i / n) * math.sin(math.pi * i / n / 2) ** 1.3, r * (0.5 + 1.45 * math.cos(math.pi * i / n))) for i in range(n + 1)]
    return _lathe(k, [(0.0 if i in (0, n) else q, z) for i, (q, z) in enumerate(P_)][::-1], col, sides=32, rough=0.12)


def _nojump(S, U):
    """되돌아가는 순간(U 가 줄어드는 칸)의 양 끝 크기를 0 으로: 모션 블러에 세로 줄이 남지 않게. S[0] 과 S[-1] 은 같은 순간."""
    n = len(S) - 1
    for j in range(n):
        if U[j + 1] < U[j]:
            for q in (j, j + 1):
                for z in ((0, n) if q in (0, n) else (q,)):
                    S[z] = (S[z][0], (0.0, 0.0, 0.0))
    return S


def _wisps(k, spots):
    """물결치며 오르는 가는 흰 김 줄기 (x, y, 아래 z, 시작 각). 나선을 돌려 위로 흐르게 보임, 48 반복, 높이 1.15."""
    B = [(0.13 * math.cos(6.0 * u), 0.13 * math.sin(6.0 * u), 1.15 * u, 0.012 + 0.085 * math.sin(math.pi * min(1.0, 0.06 + 0.94 * u)) ** 0.8) for u in (n / 30 for n in range(31))]
    for x, y, z0, a0 in spots:
        w = _pivot(k, "smoke_w", (x, y, z0), lambda q: _blob(q, B, "#ffffff", voxel=0.02, smooth=3, rough=1.0, emit=0.45))
        _keys(w, "rotation_euler", [(1, (0, 0, a0)), (49, (0, 0, a0 - 360))], "LINEAR", cyc=True, deg=True)


def _puffs(k, name, spots, P0, path, cols, R, gate=(0.25, 0.4), vary=0.3):
    """불투명한 덩이가 path(i, q) 를 따라가며 커졌다 작아져 사라짐 (P0 반복). q = 0..1"""
    for i, ph in enumerate(spots):
        p = _pivot(k, "%s_%d" % (name, i), (0, 0, 0), lambda kk: _puff(kk, R * (1 - vary / 2 + vary * ((i * 0.618) % 1)), cols[i % len(cols)], i + 1))
        n, L, S, U = 24, [], [], []
        for j in range(n + 1):
            q = ((j % n) / n + ph) % 1.0
            U.append(q)
            L.append((1 + j * P0 / n, path(i, q)))
            s = _ease(min(1.0, q / gate[0], (1 - q) / gate[1])) * (0.65 + 0.6 * q)
            S.append((1 + j * P0 / n, (s if s >= 0.12 else 0.0,) * 3))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", _nojump(S, U), "LINEAR", cyc=True)


def _flake(k, R, col="#ffffff", emit=0.12):
    """도톰한 여섯 갈래 눈송이 (정면, 양면)."""
    O = []
    for i in range(72):
        a = TAU * i / 72
        q = R * (0.62 + 0.38 * math.cos(6 * a)) if True else R
        O.append((q * math.cos(a), q * math.sin(a)))
    ob = _bevel(_prism(k, O, 0.34 * R, col, "xz", 0.0, rough=0.7, emit=emit), 0.08 * R)
    return ob


INK, UI, MINT, MINT_DK, ORG, ORG_DK, RED, RED_DK = "#1b2140", "#1f2550", "#6fe3c4", "#2fa98c", "#ff9a3c", "#d9762b", "#f0304a", "#a81c33"
CARD, CARD_DK, CARD_IN, TAPE, STEEL, STEEL_DK = "#D3A56F", "#AD7E4B", "#94683a", "#C6CDD8", "#56627a", "#39435a"


# ================================================================== 도형
def _sq(k, a, b, c, p, q, col, ctr=(0, 0, 0), rough=0.4, emit=0.0, nu=112, nv=48):
    """둥근 네모·구·원통을 한 식으로: 반폭 a, b, c. p = 위에서 본 모서리 각짐, q = 위아래 각짐 (2 = 둥긂)."""
    return _polar(k, lambda x, y, z: ((abs(x / a) ** p + abs(y / b) ** p) ** (q / p) + abs(z / c) ** q) ** (-1.0 / q), col, c=ctr, nu=nu, nv=nv, rough=rough, emit=emit)


def _heart(s, n=48):
    """하트 외곽선 (폭 s, 가운데 원점)."""
    P_ = []
    for i in range(n):
        t = TAU * i / n
        P_.append((16 * math.sin(t) ** 3 / 32 * s, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) + 2.5) / 32 * s))
    return P_[::-1]


def _star(R, r, n=5):
    return [((R if i % 2 == 0 else r) * math.sin(math.pi * i / n), (R if i % 2 == 0 else r) * math.cos(math.pi * i / n)) for i in range(2 * n)][::-1]


def _hollow(k, O, I, y0, y1, col, rough=0.45, emit=0.0, bev=0.05):
    """가운데가 뚫린 판 (O 바깥선, I 안쪽선. 점 개수가 같아야 함)."""
    n = len(O)
    V = [(x, y, z) for y in (y0, y1) for P_ in (O, I) for x, z in P_]
    F = []
    for i in range(n):
        j = (i + 1) % n
        F += [(i, j, n + j, n + i), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i), (i, j, 2 * n + j, 2 * n + i), (n + i, n + j, 3 * n + j, 3 * n + i)]
    return _bevel(_mesh(k, V, F, col, rough, emit, smooth=False), bev)


def _win(k, w, h, edge, fill=UI, r=0.32, emit=0.3, bw=0.18):
    """두꺼운 테두리 판 (원점 = 아래 가운데, 뒷면 y -0.2, 테두리 앞면 0.2, 안쪽 바닥 0.02)."""
    _bevel(_prism(k, _round_rect(w - 0.1, h - 0.1, r - 0.05, 10, 0, h / 2), 0.14, fill, "xz", -0.05, rough=0.6, emit=0.12), 0.02)
    _hollow(k, _round_rect(w, h, r, 10, 0, h / 2), _round_rect(w - 2 * bw, h - 2 * bw, max(0.05, r - 0.12), 10, 0, h / 2), -0.2, 0.2, edge, 0.4, emit)


def _t(k, s, x, z, size, col="#f4f7ff", y=0.06, emit=0.95, ex=0.03):
    T._txt(k, s, (x, y, z), size, col, emit=emit, extrude=ex)


def _excl(k, x, z, s, col, y=0.12, emit=0.4):
    """굵은 느낌표 (높이 약 s)."""
    _bevel(_prism(k, [(x - 0.14 * s, z + 0.5 * s), (x - 0.09 * s, z - 0.16 * s), (x + 0.09 * s, z - 0.16 * s), (x + 0.14 * s, z + 0.5 * s)], 0.12, col, "xz", y, rough=0.5, emit=emit), 0.03 * s)
    k.cyl(0.115 * s, 0.12, (x, y, z - 0.38 * s), col, rot=(90, 0, 0), sides=28, rough=0.5, emit=emit, bevel=0.02)


def _person(k, x, z, s, col, y, skirt=False, emit=0.0, th=0.14):
    """사람 그림 (높이 s, 가운데 x, 발 z)."""
    k.cyl(0.13 * s, th, (x, y, z + 0.86 * s), col, rot=(90, 0, 0), sides=40, rough=0.6, emit=emit, bevel=0.02)
    if skirt:
        O = [(-0.12, 0.68), (0.12, 0.68), (0.27, 0.24), (0.13, 0.24), (0.13, 0.0), (0.03, 0.0), (0.03, 0.24), (-0.03, 0.24), (-0.03, 0.0), (-0.13, 0.0), (-0.13, 0.24), (-0.27, 0.24)]
    else:
        O = [(-0.18, 0.69), (0.18, 0.69), (0.25, 0.62), (0.25, 0.32), (0.16, 0.32), (0.16, 0.0), (0.03, 0.0), (0.03, 0.30), (-0.03, 0.30), (-0.03, 0.0), (-0.16, 0.0), (-0.16, 0.32), (-0.25, 0.32), (-0.25, 0.62)]
    _bevel(_prism(k, [(x + a * s, z + b * s) for a, b in O][::-1], th, col, "xz", y, rough=0.6, emit=emit), 0.02 * s)


# ================================================================== 청소 로봇 삐삐
BY, BY_DK = "#ffcf3a", "#e39a22"


def _curls(k, col="#e07f30"):
    """주황 곱슬 가발 (몸 꼭대기에 얹힘. 원점 = 몸 원점)."""
    r, B = random.Random(4), [(0, -0.04, 1.66, 0.62, 0.62, 0.42)]
    for i in range(64):
        w = 1 - 0.80 * (i + 0.5) / 64                                                      # 꼭대기부터 고르게 (금색각)
        t = 2.39996 * i
        q = math.sqrt(1 - w * w)
        x, y, z = 0.72 * q * math.cos(t), 0.72 * q * math.sin(t) - 0.05, 1.56 + 0.50 * w
        if y > 0.30 and z < 1.70:                                                          # 화면 앞은 비움
            continue
        B.append((x, y, z, r.uniform(0.125, 0.175)))
    for s in (1, -1):
        B += [(s * 0.68, -0.15, 1.50, 0.15), (s * 0.60, -0.38, 1.42, 0.17), (s * 0.30, -0.62, 1.44, 0.17)]
    ob = _blob(k, B, col, voxel=0.026, smooth=2, rough=0.9)
    lo, hi = _rgb("#b95f1e"), _rgb("#f39a45")

    def f(x, y, z):                                                                       # 곱슬 결: 부드럽게 도는 밝은 띠
        t = 0.5 + 0.5 * math.sin(13 * x + 3 * math.sin(9 * z)) * math.sin(13 * y + 9 * z)
        return tuple(p + (q - p) * (0.25 + 0.6 * t) for p, q in zip(lo, hi))
    _paint(ob, f, rough=0.9)


def _bb(k, mode="idle"):
    """청소 로봇. mode: idle, up, go, hum, achoo."""
    K, hum = {}, mode in ("hum", "achoo")
    BY, BY_DK = "#f6f1e6", "#ff8f73"                                                        # 크림색 몸 + 산호색 띠 (노란 몸 + 안경은 다른 회사 캐릭터가 떠올라 쓰지 않음)

    def brush(q):
        _lathe(q, [(0, 0.36), (0.50, 0.36), (0.62, 0.2), (0.62, 0.14), (0, 0.14)], "#5f6880", sides=48, rough=0.6)
        for i in range(10):
            a = TAU * i / 10
            q.sphere(1.0, (0.56 * math.cos(a), 0.56 * math.sin(a), 0.13), "#aeb6c8" if i % 2 else "#949db2", scale=(0.17, 0.17, 0.13), rough=0.95)
    K["br"] = _pivot(k, "brush", (0, 0, 0), brush)

    def arm(q, s):
        q.sphere(0.15, (0, 0, 0), BY_DK, rough=0.45)
        _stube(q, [(0, 0, 0), (0, 0, -0.2), (0, 0, -0.36)], 0.1, GREY, sides=20, rough=0.4)
        K["x%d" % s] = _pivot(q, "ext", (0, 0, 0), lambda e: (_stube(e, [(0, 0, 0.06), (0, 0, -0.2), (0, 0, -0.48)], 0.07, GREY_LT, sides=18, rough=0.35), e.sphere(1.0, (0, 0, -0.56), BY, scale=(0.155, 0.155, 0.17), rough=0.45)))

    def body(q):
        z0 = 0.3
        P_ = _curve([(0.52, 0.32), (0.64, 0.40), (0.70, 0.56), (0.72, 0.9), (0.71, 1.22), (0.665, 1.50), (0.56, 1.71), (0.38, 1.845), (0.18, 1.895), (0.02, 1.90)], 5)
        _lathe(q, [(0, 0.32 - z0)] + [(r_, z - z0) for r_, z in P_] + [(0, 1.90 - z0)], BY, sides=96, rough=0.42)
        q.torus(0.70, 0.05, (0, 0, 0.62 - z0), BY_DK, seg=64, ring=14, rough=0.45)
        _sq(q, 0.50, 0.30, 0.31, 3.5, 3.5, SCREEN, (0, 0.50, 1.24 - z0), rough=0.25)                    # 화면 (앞 0.80)
        for s in (1, -1):
            K["e%d" % s] = _pivot(q, "eye", (s * 0.19, 0.80, 1.28 - z0), lambda e: e.sphere(1.0, (0, 0, 0), "#7feaff", scale=(0.10, 0.05, 0.115), rough=0.3, emit=0.55))
        _stube(q, [(-0.09, 0.80, 1.09 - z0), (0, 0.805, 1.055 - z0), (0.09, 0.80, 1.09 - z0)], 0.024, "#7feaff", sides=10, rough=0.3, emit=0.55)
        if not hum:
            q.cyl(0.035, 0.2, (0, 0, 1.96 - z0), GREY, sides=14, rough=0.4, bevel=0.0)
            q.sphere(0.095, (0, 0, 2.09 - z0), RED, rough=0.3, emit=0.25)
            q.cyl(0.13, 0.1, (0.0, 0.715, 0.78 - z0), "#58c6d8", rot=(90, 0, 0), sides=32, rough=0.4, emit=0.15, bevel=0.02)
        else:
            K["wig"] = _pivot(q, "wig", (0, 0, -z0), _curls)
            for s in (1, -1):                                                              # 동그란 안경
                _hollow(q, _round_rect(0.42, 0.34, 0.11, 8, s * 0.225, 1.27 - z0), _round_rect(0.30, 0.22, 0.06, 8, s * 0.225, 1.27 - z0), 0.845, 0.915, "#c2334d", 0.35, 0.0, 0.018)
                _stube(q, [(s * 0.42, 0.875, 1.29 - z0), (s * 0.60, 0.72, 1.31 - z0), (s * 0.76, 0.2, 1.33 - z0)], 0.032, "#c2334d", sides=12, rough=0.35)
            _stube(q, [(-0.04, 0.875, 1.29 - z0), (0, 0.89, 1.31 - z0), (0.04, 0.875, 1.29 - z0)], 0.03, "#c2334d", sides=12, rough=0.35)
            for s in (1, -1):                                                              # 흰 깃과 넥타이
                _bevel(_prism(q, [(s * 0.02, 0.87 - z0), (s * 0.36, 0.90 - z0), (s * 0.27, 0.70 - z0)][::s], 0.12, "#ffffff", "xz", 0.74, rough=0.8), 0.02)
            _bevel(_prism(q, [(-0.08, 0.86 - z0), (0.08, 0.86 - z0), (0.055, 0.73 - z0), (-0.055, 0.73 - z0)][::-1], 0.14, "#d9642a", "xz", 0.81, rough=0.7), 0.02)
            _bevel(_prism(q, [(-0.055, 0.70 - z0), (0.055, 0.70 - z0), (0.12, 0.44 - z0), (0, 0.33 - z0), (-0.12, 0.44 - z0)][::-1], 0.12, "#f08a3c", "xz", 0.81, rough=0.7), 0.02)
        for s in (1, -1):
            K["a%d" % s] = _pivot(q, "arm", (s * 0.74, 0.05, 0.98 - z0), lambda e: arm(e, s), rot=(0, -s * 16, 0))
    K["b"] = _pivot(k, "body", (0, 0, 0.3), body)
    F = range(1, 50, 2)
    turn = -216 if mode == "go" else -72
    _keys(K["br"], "rotation_euler", [(1, (0, 0, 0)), (49, (0, 0, turn))], "LINEAR", cyc=True, deg=True)
    if mode == "achoo":
        R_, W, E_, A_ = [], [], [], []
        for f in range(1, 25):
            back, fw = _ease((f - 1) / 7.0) * (1 - _ease((f - 9) / 3.0)), _ease((f - 9) / 3.0) * (1 - _ease((f - 13) / 10.0))
            up = _ease((f - 10) / 3.0) * (1 - _ease((f - 14) / 7.0))
            R_.append((f, (13 * back - 24 * fw, 0, 0)))
            W.append((f, (0, 0.10 * up, -0.3 + 0.42 * up)))
            cl = _ease((f - 4) / 4.0) * (1 - _ease((f - 15) / 4.0))
            E_.append((f, (1 + 0.15 * cl, 1, 1 - 0.78 * cl)))
            A_.append((f, 16 + 20 * back + 34 * fw))
        _keys(K["b"], "rotation_euler", R_, "LINEAR", deg=True)
        _keys(K["wig"], "location", W, "LINEAR")
        for s in (1, -1):
            _keys(K["e%d" % s], "scale", E_, "LINEAR")
            _keys(K["a%d" % s], "rotation_euler", [(f, (0, -s * a, 0)) for f, a in A_], "LINEAR", deg=True)
        return
    if mode == "go":
        _cyc(K["b"], "rotation_euler", lambda u: (-4, 4 * _sin(u, 2), 9 * _sin(u, 1)), 48, deg=True)
        _cyc(K["b"], "location", lambda u: (0, 0, 0.3 + 0.025 * abs(_sin(u, 2))), 48)
    elif mode == "up":
        _keys(K["b"], "rotation_euler", [(f, (0, 5 * _ease((f - 3) / 9.0), 0)) for f in range(1, 15)], "LINEAR", deg=True)
    else:
        _cyc(K["b"], "rotation_euler", lambda u: (0, 7 * _sin(u, 1), 5 * _sin(u, 1, 0.15)), 48, deg=True)
    blink = lambda f: 0.12 if f in (31, 32) else 1.0                                        # noqa: E731
    for s in (1, -1):
        _keys(K["e%d" % s], "scale", [(f, (1, 1, blink(f))) for f in range(1, 50)], "LINEAR", cyc=mode != "up")
        if mode == "up" and s == 1:
            g = lambda f: _ease((f - 1) / 9.0) * 1.08 - 0.08 * _ease((f - 9) / 5.0)              # noqa: E731
            _keys(K["a1"], "rotation_euler", [(f, (0, -16 - 150 * g(f), 0)) for f in range(1, 15)], "LINEAR", deg=True)
            _keys(K["x1"], "location", [(f, (0, 0, -0.34 * _ease((f - 4) / 8.0))) for f in range(1, 15)], "LINEAR")
        elif mode != "up":
            _cyc(K["a%d" % s], "rotation_euler", lambda u: ((22 if mode == "go" else 6) * _sin(u, 2 if mode == "go" else 1, 0.5 * (s > 0)), -s * (18 + 5 * _sin(u, 1)), 0), 48, deg=True)


def rs_clean(k):
    """진짜 로봇인 청소 로봇 삐삐 (폭 1.5 몸, 팔까지 2.1, 높이 1.9, 안테나까지 2.2, 원점 = 바닥, 갸웃 48 반복)."""
    _bb(k)


def rs_clean_up(k):
    """삐삐가 오른팔(화면 왼쪽)을 번쩍 듦 (1->14 뒤 그대로, 든 손 끝 높이 약 2.3)."""
    _bb(k, "up")


def rs_clean_go(k):
    """삐삐가 솔을 돌리며 청소 (제자리에서 좌우로 움직임, 48 반복). 이동은 장면의 path 로."""
    _bb(k, "go")


def rs_clean_hum(k):
    """사람인 척하는 삐삐: 주황 곱슬 가발, 동그란 안경, 교복 깃과 넥타이 (폭 2.1, 높이 2.3, 48 반복)."""
    _bb(k, "hum")


def rs_clean_achoo(k):
    """rs_clean_hum 이 재채기 (1->24: 뒤로 젖혔다 12 에 앞으로 까딱, 가발이 들렸다 돌아옴. 뒤로 멈춤, 처음과 끝 모습이 같음)."""
    _bb(k, "achoo")


# ================================================================== 심장 소리 검사 기계
def _scan(k, red=False):
    C, CL = ("#ff2f4a", "#ff5a6e") if red else ("#35cfe0", MINT)
    k.cyl(1.75, 0.22, (0, 0.2, 0.11), STEEL_DK, sides=72, rough=0.5, bevel=0.05)
    k.cyl(1.5, 0.2, (0, 0.2, 0.28), "#dfe6f2", sides=72, rough=0.45, bevel=0.05)
    k.torus(1.6, 0.07, (0, 0.2, 0.25), C, seg=80, ring=14, rough=0.4, emit=0.5)
    k.cyl(0.95, 0.06, (0, 0.2, 0.40), "#b9c6dd", sides=64, rough=0.6, bevel=0.02)

    def arch(R):
        O = [(R, 0.0), (R, 1.5)] + [(R * math.cos(math.pi * i / 32), 3.05 + R * math.sin(math.pi * i / 32)) for i in range(33)] + [(-R, 1.5), (-R, 0.0)]
        return O
    _bevel(_prism(k, arch(1.60), 0.16, "#2a3166", "xz", -1.22, rough=0.7, emit=0.1), 0.02)                    # 문틀 안쪽 뒤판
    O, I = arch(1.8), arch(1.42)
    _hollow(k, O, I, -1.42, -0.92, "#e6ebf5", 0.4, 0.0, 0.07)
    P_ = [(1.61 if z < 3.05 else 1.61 * math.cos(a), -0.90, z if z < 3.05 else 3.05 + 1.61 * math.sin(a)) for z, a in [(0.75, 0), (1.5, 0), (2.3, 0)] + [(3.06 + 0.01 * i, math.pi * i / 14) for i in range(15)]]
    P_ += [(-x, y, z) for x, y, z in P_[:3]][::-1]
    _stube(k, P_, 0.075, C, sides=16, rough=0.4, emit=0.5)
    for s in (1, -1):
        k.box((0.62, 0.8, 0.5), (s * 1.62, -1.17, 0.25), STEEL, rough=0.45, bevel=0.07)
    _pivot(k, "scr", (0, -0.86, 4.62), lambda q: _win(q, 2.3, 1.62, C, "#1a1433" if not red else "#3d0f1f", r=0.4, emit=0.35))
    h = _pivot(k, "heart", (0, -0.74, 5.42), lambda q: _bevel(_prism(q, _heart(0.95), 0.2, CL, "xz", 0, rough=0.4, emit=0.4), 0.05))
    if red:
        _cyc(h, "scale", lambda u: (1.08 + 0.24 * _thump(2 * u),) * 3, 48)
    else:
        _cyc(h, "scale", lambda u: (0.9 + 0.09 * _sin(u, 1),) * 3, 48)


def _thump(u):
    """쿵-쿵 두 번 뛰는 심장 (u 한 바퀴에 한 번), 0..1."""
    u = u % 1.0
    b = lambda t, c, w: math.exp(-((t - c) / w) ** 2)                                       # noqa: E731
    return min(1.0, b(u, 0.18, 0.085) + 0.7 * b(u, 0.45, 0.09))


def rs_scan(k):
    """심장 소리 검사 기계 (폭 3.6, 높이 6.2, 깊이 3.4, 원점 = 발판 바닥 가운데). 서는 자리는 (0, 0.2, 0.43), 문틀은 뒤 y -1.4~-0.9. 화면의 민트 하트 48 반복."""
    _scan(k)


def rs_scan_red(k):
    """rs_scan 과 같은 기계, 하트가 빨갛게 크게 뜀 (24 마다 쿵쿵, 48 반복)."""
    _scan(k, True)


# ================================================================== 간판과 안내판
def rs_sign(k):
    """교문 간판 "로봇만 들어오세요" (폭 7, 높이 1.7, 원점 = 아래 가운데, 앞면 y 0.2, 뒷면 -0.2)."""
    _win(k, 7.0, 1.7, "#35cfe0", "#232a63", r=0.42, emit=0.35)
    _t(k, "로봇만 들어오세요", 0, 0.85, 0.80, col="#fff3c4")
    for s in (1, -1):
        k.sphere(1.0, (s * 3.02, 0.08, 0.85), GOLD, scale=(0.15, 0.1, 0.15), rough=0.4, emit=0.35)


def _flower(k, x, z, R, col, y=0.28):
    def f(q):
        for i in range(5):
            a = TAU * i / 5 + 0.3
            q.sphere(1.0, (0.62 * R * math.cos(a), 0, 0.62 * R * math.sin(a)), col, scale=(0.45 * R, 0.2 * R, 0.45 * R), rough=0.7, emit=0.05)
        q.sphere(1.0, (0, 0.12 * R, 0), GOLD, scale=(0.34 * R, 0.22 * R, 0.34 * R), rough=0.6, emit=0.1)
    _pivot(k, "fl", (x, y, z), f)


def rs_sign_new(k):
    """바뀐 간판 "누구나 들어오세요" (rs_sign 과 같은 크기와 원점. 크림색 판, 삐뚤빼뚤 알록달록한 글자, 꽃). 꽃은 테두리 밖으로 0.25 나옴."""
    _win(k, 7.0, 1.7, ORG, "#fff4d8", r=0.42, emit=0.12)
    s, cols, x = "누구나 들어오세요", ("#e8482f", "#e07a14", "#2f9e4f", "#1f7fc4", "#7a49d0"), 2.78
    j = 0
    for c in s:
        if c == " ":
            x -= 0.34
            continue
        _pivot(k, "ch", (x, 0.05, 0.85 + 0.06 * math.sin(2.3 * j)), lambda q: T._txt(q, c, (0, 0, 0), 0.82, cols[j % 5], emit=0.95, extrude=0.05), rot=(0, 7 * math.sin(4.1 * j + 1), 0))
        x -= 0.745
        j += 1
    for x, z, R, c in ((3.32, 1.62, 0.34, "#ff7fb0"), (2.86, 1.74, 0.24, "#ffffff"), (-3.3, 0.14, 0.36, "#8fd0ff"), (-2.82, 0.04, 0.24, "#ff9fc4"), (-3.34, 1.60, 0.27, "#ffb347"), (3.32, 0.12, 0.27, "#b79bff")):
        _flower(k, x, z, R, c)


def _ban(k, x, z, R, y=0.1):
    """사람 그림에 빨간 원과 빗금 (바깥 반지름 R)."""
    k.cyl(R - 0.05, 0.1, (x, y, z), "#ffffff", rot=(90, 0, 0), sides=72, rough=0.6, emit=0.12, bevel=0.02)
    _person(k, x, z - 0.68 * R, 1.36 * R, INK, y + 0.08)
    _hollow(k, _oval(x, z, R, R, 72), _oval(x, z, 0.80 * R, 0.80 * R, 72), y - 0.05, y + 0.24, RED, 0.45, 0.15, 0.03)
    _pivot(k, "bar", (x, y + 0.20, z), lambda q: q.box((1.7 * R, 0.10, 0.2 * R), (0, 0, 0), RED, rough=0.45, emit=0.15, bevel=0.02), rot=(0, 45, 0))


def rs_noti(k):
    """안내판 "인간 출입 금지" (폭 5, 높이 4.6, 원점 = 아래 가운데): 사람 그림에 빨간 빗금."""
    _win(k, 5.0, 4.6, RED, "#fff6ea", r=0.42, emit=0.15)
    _ban(k, 0, 2.86, 1.32)
    _t(k, "인간 출입 금지", 0, 0.88, 0.80, col="#b3142f")


def rs_alarm(k):
    """빨간 판 "인간 발견" (폭 5, 높이 2.9, 원점 = 아래 가운데), 느낌표가 두근거림 (48 반복)."""
    _win(k, 5.0, 2.9, "#ff4a5e", "#7d1026", r=0.42, emit=0.35)

    def tri(kk):
        O = []
        for i in range(3):
            a = math.pi / 2 + TAU * i / 3
            O += [(0.66 * math.cos(a) + 0.17 * math.cos(a + b), 0.66 * math.sin(a) + 0.17 * math.sin(a + b)) for b in [math.radians(-60 + 24 * j) for j in range(6)]]
        _bevel(_prism(kk, O, 0.18, GOLD, "xz", 0, rough=0.45, emit=0.3), 0.04)
        _excl(kk, 0, 0.03, 0.72, "#7d1026", y=0.12, emit=0.0)
    p = _pivot(k, "tri", (0, 0.14, 1.84), tri)
    _cyc(p, "scale", lambda u: (1 + 0.06 * _sin(u, 2),) * 3, 48)
    _t(k, "인간 발견", 0, 0.74, 0.86)


def rs_ok(k):
    """초록 판 "통과" (폭 4, 높이 1.8, 원점 = 아래 가운데), 큰 체크."""
    _win(k, 4.0, 1.8, "#2fd47a", "#0f4a3a", r=0.42, emit=0.35)
    k.cyl(0.58, 0.18, (1.02, 0.1, 0.9), "#22c06a", rot=(90, 0, 0), sides=64, rough=0.45, emit=0.3, bevel=0.04)
    q = 0.72
    _bevel(_prism(k, [(1.02 + x * q, 0.9 + (z - 2.12) * q) for x, z in ((0.46, 2.12), (0.30, 2.28), (0.10, 2.05), (-0.36, 2.52), (-0.52, 2.36), (0.10, 1.74))], 0.14, "#ffffff", "xz", 0.25, rough=0.5, emit=0.3), 0.03)
    _t(k, "통과", -0.66, 0.9, 1.02)


# ================================================================== 기름, 꼬르륵, 심장
def _cup(k, s, straw=True):
    """기름 컵 (폭 2 s, 높이 2.3 s, 원점 = 바닥). 까만 기름이 찰랑, 앞에 큰 방울 그림."""
    _crisp(_lathe(k, [(0, 0), (0.74 * s, 0), (0.80 * s, 0.06 * s), (1.0 * s, 2.24 * s), (0.99 * s, 2.3 * s), (0.90 * s, 2.3 * s), (0.88 * s, 2.24 * s), (0.86 * s, 1.9 * s), (0, 1.9 * s)], "#e9eef7", sides=72, rough=0.35), 40)
    _lathe(k, [(0, 2.09 * s), (0.875 * s, 2.09 * s), (0.875 * s, 1.95 * s), (0, 1.95 * s)], "#191521", sides=64, rough=0.08)
    k.torus(0.955 * s, 0.075 * s, (0, 0, 2.28 * s), "#35b6cc", seg=72, ring=16, rough=0.35)
    k.torus(0.80 * s, 0.075 * s, (0, 0, 0.1 * s), "#35b6cc", seg=72, ring=16, rough=0.35)
    _pivot(k, "mark", (0, 0.93 * s, 0.98 * s), lambda q: _bevel(_prism(q, [(x, z) for x, z in _dropline(0.40 * s)], 0.16 * s, "#2a2438", "xz", 0, rough=0.35), 0.03 * s), rot=(-5.5, 0, 0))
    if straw:
        _stube(k, [(0.25 * s, 0.1 * s, 1.95 * s), (0.42 * s, 0.05 * s, 2.7 * s), (0.60 * s, 0, 3.35 * s), (0.95 * s, 0, 3.62 * s), (1.3 * s, 0, 3.66 * s)], 0.095 * s, ORG, sides=20, rough=0.45)


def _dropline(R, n=40):
    """물방울 그림 외곽선 (위가 뾰족, 가운데 원점, 폭 2 R)."""
    P_ = []
    for i in range(n):
        t = TAU * i / n
        P_.append((R * math.sin(t) * math.sin(t / 2) ** 1.4, R * (0.25 + 1.25 * math.cos(t))))
    return P_[::-1]


def rs_oil(k):
    """기름 컵 클로즈업 (컵 폭 2.6, 빨대까지 폭 3.6, 높이 4.8, 원점 = 바닥, 김 48 반복). 앞 위 15~35도에서 까만 기름이 보임."""
    _cup(k, 1.3)
    _wisps(k, ((0.42, 0.15, 3.05, 0), (-0.42, 0.15, 3.05, 150)))


def rs_growl(k):
    """배에서 나는 소리: 굵은 "꼬르륵" 글자가 물결침 (폭 4.4, 높이 약 2.2, 원점 = 가운데, 48 반복, 그림자 없음)."""
    for i, c in enumerate("꼬르륵"):
        def ch(q):
            T._txt(q, c, (0, 0.08, 0), 1.62, "#ffb52e", emit=0.95, extrude=0.10)
            for dx, dz in ((0.07, 0), (-0.07, 0), (0, 0.07), (0, -0.07), (0.05, -0.12), (-0.05, -0.12)):                  # 남색 두꺼운 테두리
                T._txt(q, c, (dx, -0.16 - 0.01 * (dz < -0.1), dz), 1.62, "#2a1c4a", emit=0.95, extrude=0.08)
        p = _pivot(k, "spark_c%d" % i, (1.48 - 1.48 * i, 0, 0), ch)
        _cyc(p, "location", lambda u: (1.48 - 1.48 * i, 0, 0.2 * _sin(u, 2, -0.17 * i)), 48)
        _cyc(p, "rotation_euler", lambda u: (0, 9 * _sin(u, 2, 0.2 - 0.17 * i), 0), 48, deg=True)
        _cyc(p, "scale", lambda u: (1 + 0.07 * _sin(u, 2, 0.5 - 0.17 * i), 1, 1 - 0.07 * _sin(u, 2, 0.5 - 0.17 * i)), 48)


def rs_beat(k):
    """쿵쿵 뛰는 큰 하트 (폭 3.0, 가장 클 때 3.4, 원점 = 가운데, 24 반복)."""
    def h(q):
        n = 72
        O = _heart(3.0, n)
        V, F, prof = [], [], ((1.0, 0.0), (0.97, 0.16), (0.88, 0.31), (0.72, 0.43), (0.5, 0.51), (0.25, 0.55))
        for s in (1, -1):
            for a, y in prof[0 if s > 0 else 1:]:
                V += [(x * a, s * y, z * a + 0.10 * (1 - a)) for x, z in O]
        m = len(prof)
        R_ = [list(range(j * n, (j + 1) * n)) for j in range(2 * m - 1)]
        chain = [R_[j] for j in range(m - 1, -1, -1)] + R_[m:]
        for A_, B_ in zip(chain, chain[1:]):
            F += [(A_[i], A_[(i + 1) % n], B_[(i + 1) % n], B_[i]) for i in range(n)]
        F += [tuple(chain[0]), tuple(chain[-1][::-1])]
        _mesh(q, V, F, "#f0304a", 0.3, 0.18)
        _pivot(q, "hi", (0.78, 0.42, 0.62), lambda e: e.sphere(1.0, (0, 0, 0), "#ffc2cb", scale=(0.30, 0.10, 0.15), rough=0.3, emit=0.3), rot=(0, 38, 0))
    p = _pivot(k, "h", (0, 0, 0), h)
    _keys(p, "scale", [(f, (0.97 + 0.16 * _thump((f - 1) / 24.0),) * 3) for f in range(1, 26)], "LINEAR", cyc=True)


# ================================================================== 서랍, 스피커, 땀
def _toast(k, s, bite=True):
    """식빵 조각 (폭 2 s, 정면 판, 가운데 원점)."""
    O = [(0.80, -0.85), (0.86, 0.15), (0.98, 0.35), (0.98, 0.62), (0.78, 0.86), (0.4, 0.95), (0, 0.97), (-0.4, 0.95), (-0.78, 0.86), (-0.98, 0.62), (-0.98, 0.35), (-0.86, 0.15), (-0.80, -0.85)]
    P_ = [(x * s, z * s) for x, z in _curve(O, 4)]
    if bite:                                                                               # 오른쪽 위를 베어 문 자국: 가운데에서 본 거리로 깎음
        Q, n = [], 120
        for i in range(n):
            t = TAU * i / n
            c, d, best = math.cos(t), math.sin(t), 9.0
            for (x0, z0), (x1, z1) in zip(P_, P_[1:] + P_[:1]):
                den = c * (z1 - z0) - d * (x1 - x0)
                if abs(den) > 1e-9:
                    u, v = (x0 * (z1 - z0) - z0 * (x1 - x0)) / den, (x0 * d - z0 * c) / den
                    if u > 0 and -1e-6 <= v <= 1 + 1e-6:
                        best = min(best, u)
            for cx, cz, r_ in ((0.98, 0.30, 0.30), (0.72, 0.68, 0.34), (0.28, 0.98, 0.30)):
                m = (c * cx + d * cz) * s
                h = m * m - (cx * cx + cz * cz - r_ * r_) * s * s
                if h > 0 and m > 0:
                    best = min(best, m - math.sqrt(h))
            Q.append((best * c, best * d))
        P_ = Q
    _bevel(_prism(k, P_, 0.34 * s, "#c98240", "xz", 0, rough=0.9), 0.06 * s)
    _bevel(_prism(k, [(x * 0.86, z * 0.86) for x, z in P_], 0.46 * s, "#fbe3b2", "xz", 0, rough=0.95), 0.05 * s)


def rs_crumb(k):
    """열린 책상 서랍 속 식빵 조각과 부스러기 클로즈업 (폭 4.4, 깊이 3.4, 높이 2.2, 원점 = 서랍 바닥 가운데). 앞 위 30~50도에서 봄."""
    D1, D2 = "#5b6fb8", "#8ea3e6"
    k.box((4.4, 0.3, 2.2), (0, -1.75, 1.1), "#d8def0", rough=0.6, bevel=0.08)                                          # 책상 앞면
    k.box((4.0, 2.9, 0.14), (0, 0, 0.07), "#e9edf8", rough=0.8, bevel=0.0)
    for s in (1, -1):
        k.box((0.18, 3.0, 1.0), (s * 2.0, 0, 0.5), D1, rough=0.55, bevel=0.04)
    k.box((4.4, 0.24, 1.15), (0, 1.55, 0.56), D2, rough=0.5, bevel=0.07)
    _stube(k, [(-0.55, 1.62, 0.6), (-0.5, 1.92, 0.6), (0.5, 1.92, 0.6), (0.55, 1.62, 0.6)], 0.09, GOLD, sides=18, rough=0.35)
    _pivot(k, "toast", (0.55, -0.15, 0.45), lambda q: _toast(q, 0.95), rot=(-72, 0, 14))
    r = random.Random(5)
    for i in range(15):                                                                    # 부스러기
        x, y = (-0.75 + r.uniform(-0.75, 0.6), r.uniform(-0.9, 1.0)) if i < 10 else (0.6 + r.uniform(-0.6, 0.9), r.choice((-1.15, 1.12)) + r.uniform(-0.1, 0.06))
        R = r.uniform(0.09, 0.17)
        ob = _polar(k, lambda a, b, c, i=i, R=R: R * (1 + 0.22 * math.sin(3 * a + i) * math.cos(2.5 * c + i) + 0.12 * math.sin(5 * b + 2 * i)), ("#f3d08e", "#d99a52", "#fbe3b2")[i % 3], c=(x, y, 0.14 + 0.72 * R), nu=20, nv=12, rough=0.95)
        ob.name = "crumb"
    _pivot(k, "pen", (-1.62, 0.1, 0.26), lambda q: (q.cyl(0.11, 1.7, (0, 0, 0), ORG, rot=(90, 0, 0), sides=24, rough=0.5, bevel=0.02), q.cyl(0.115, 0.3, (0, -0.98, 0), "#ff8fb0", rot=(90, 0, 0), sides=24, rough=0.8, bevel=0.03), q.cyl(0.10, 0.32, (0, 1.0, 0), "#fbe3b2", rot=(-90, 0, 0), r2=0.02, sides=24, rough=0.8, bevel=0.0)), rot=(0, 0, -8))


def rs_speaker(k):
    """빨간 불이 켜진 벽 스피커 클로즈업 (폭 4, 높이 3.8, 깊이 1.3, 원점 = 가운데, 뒷면 y -0.6. 떨림과 소리 물결 48 반복)."""
    def sp(q):
        q.box((3.0, 0.9, 3.7), (0, 0, 0), "#e6eaf4", rough=0.45, bevel=0.28)
        q.box((2.62, 0.16, 3.3), (0, 0.44, 0), "#3a3560", rough=0.7, bevel=0.06)
        for z, R in ((-0.55, 1.02), (1.12, 0.0)):
            if R:
                q.torus(R, 0.12, (0, 0.55, z), "#8f97b5", rot=(90, 0, 0), seg=72, ring=16, rough=0.4)
                _pivot(q, "cone", (0, 0.52, z), lambda e: _crisp(_lathe(e, [(0, 0.10), (0.30, 0.06), (0.36, -0.02), (0.94, 0.12), (0.94, 0.0), (0, 0.0)], "#59547f", sides=64, rough=0.7), 35), rot=(-90, 0, 0))
                K.append(_pivot(q, "cap", (0, 0.62, z), lambda e: e.sphere(1.0, (0, 0, 0), "#a9b0cb", scale=(0.36, 0.2, 0.36), rough=0.35)))
        q.torus(0.34, 0.09, (0, 0.55, 1.05), "#8f97b5", rot=(90, 0, 0), seg=48, ring=14, rough=0.4)
        L.append(_pivot(q, "lamp", (0, 0.55, 1.05), lambda e: e.sphere(1.0, (0, 0, 0), "#ff2a3f", scale=(0.29, 0.2, 0.29), rough=0.25, emit=0.7)))
    K, L = [], []
    p = _pivot(k, "sp", (0, 0, 0), sp)
    _cyc(p, "rotation_euler", lambda u: (0, 1.8 * _sin(u, 6), 0), 48, deg=True)
    _cyc(K[0], "scale", lambda u: (1 + 0.10 * _sin(u, 6),) * 3, 48)
    _cyc(L[0], "scale", lambda u: (1 + 0.10 * _sin(u, 2),) * 3, 48)
    for s in (1, -1):                                                                      # 양옆 소리 물결
        for j in range(2):
            R = 0.62 + 0.46 * j
            w = _pivot(k, "spark_w", (s * 1.35, 0.2, 0), lambda q: _stube(q, [(s * R * math.cos(a), 0, 1.25 * R * math.sin(a)) for a in [math.radians(-42 + 12 * i) for i in range(8)]], [0.05] + [0.085] * 6 + [0.05], "#ff5468", sides=14, rough=0.5, emit=0.4))
            _cyc(w, "scale", lambda u: (0.93 + 0.07 * _sin(u, 3, -0.2 * j),) * 3, 48)


def rs_sweat(k):
    """굵은 땀방울 여섯 개가 머리 둘레에서 톡톡 튐 (폭 3, 높이 2.6, 원점 = 머리 가운데, 48 반복, 그림자 없음). 얼굴 앞은 비움."""
    for i, (a, ph) in enumerate(((20, 0.0), (62, 0.5), (100, 0.25), (80, 0.75), (118, 0.1), (160, 0.6))):
        A = math.radians(a)
        d = _pivot(k, "drop_%d" % i, (0, 0, 0), lambda q: _drop3(q, 0.165, "#6cc4f2"), rot=(0, 270 - a, 0))
        L, S, U = [], [], []
        for j in range(25):
            u = ((j % 24) / 24 * 2 + ph) % 1.0
            R = 0.98 + 0.42 * (1 - (1 - u) ** 2)
            U.append(u)
            L.append((1 + 2 * j, (R * math.cos(A), 0.25, R * 0.92 * math.sin(A) + 0.1 - 0.30 * u * u)))
            S.append((1 + 2 * j, (_ease(min(1.0, u / 0.25, (1 - u) / 0.25)),) * 3))
        _keys(d, "location", L, "LINEAR", cyc=True)
        _keys(d, "scale", _nojump(S, U), "LINEAR", cyc=True)


# ================================================================== 로봇 머리 (원점 = 목 구멍 가운데, 앞 +y)
def _spoon(k, L=0.62, s=1.0, col="#dfe5ee"):
    """숟가락 (자루 아래 끝 원점, 위에 머리)."""
    _stube(k, [(0, 0, 0), (0, 0, 0.5 * L), (0, 0, L)], [0.055 * s, 0.045 * s, 0.05 * s], col, sides=16, rough=0.25)
    k.sphere(1.0, (0, 0, L + 0.19 * s), col, scale=(0.165 * s, 0.07 * s, 0.235 * s), rough=0.22)
    k.sphere(1.0, (0, 0.045 * s, L + 0.20 * s), "#a9b4c6", scale=(0.11 * s, 0.045 * s, 0.17 * s), rough=0.3)


def _boxhead(k, done=True):
    """은찬의 골판지 상자 머리 (폭 1.9, 깊이 1.7, 높이 1.75, 안테나까지 2.6). 앞이 네모나게 뚫림."""
    w, d, h, t = 1.9, 1.7, 1.75, 0.09
    k.box((w, t, h), (0, -d / 2 + t / 2, h / 2), CARD, rough=0.95, bevel=0.02)
    for s in (1, -1):
        k.box((t, d - 0.1, h - 0.02), (s * (w / 2 - t / 2), 0, h / 2), CARD_DK, rough=0.95, bevel=0.02)
    if done:
        k.box((w - 0.03, d - 0.03, t), (0, 0, h - t / 2), CARD, rough=0.95, bevel=0.02)
    else:
        for s in (1, -1):                                                                  # 아직 열린 날개
            _pivot(k, "flap", (s * (w / 2 - 0.05), 0, h - 0.02), lambda q: q.box((0.78, d - 0.2, t), (s * 0.39, 0, 0), CARD, rough=0.95, bevel=0.02), rot=(0, -s * 38, 0))
    O, I = _round_rect(w, h, 0.05, 5, 0, h / 2), _round_rect(1.48, 1.22, 0.08, 5, 0, h / 2 + 0.02)
    _hollow(k, O, I, d / 2 - t, d / 2, CARD, 0.95, 0.0, 0.015)
    for s in (1, -1):                                                                      # 은색 테이프, 병뚜껑
        k.box((0.3, 0.05, 0.62), (s * 0.80, d / 2 + 0.035, h - 0.42 if s > 0 else 0.42), TAPE, rot=(0, s * 6, 0), rough=0.3, bevel=0.015)
        k.cyl(0.24, 0.14, (s * (w / 2 + 0.06), 0.0, 0.92), ORG, rot=(0, 90, 0), sides=14, rough=0.4, bevel=0.03)
        k.cyl(0.14, 0.06, (s * (w / 2 + 0.15), 0.0, 0.92), "#f3f5fa", rot=(0, 90, 0), sides=28, rough=0.4, bevel=0.015)
    if done:
        k.box((0.34, d - 0.34, 0.05), (0, 0, h + 0.035), TAPE, rough=0.3, bevel=0.015)
        _pivot(k, "spoon", (0.30, 0, h + 0.05), lambda q: (_spoon(q, 0.42), q.cyl(0.13, 0.12, (0, 0, 0.05), TAPE, sides=28, rough=0.3, bevel=0.02)), rot=(0, 8, 0))


# 이름: 반폭 a, b, c / 각짐 p, q / 몸 색, 눈 색
_HEADS = {
    "nn": (0.92, 0.84, 0.80, 2.3, 2.4, MINT, "#7ff5d6"),
    "pr": (1.08, 0.92, 0.98, 7.0, 7.0, STEEL, "#ffd23f"),
    "0": (0.90, 0.80, 0.78, 7.0, 7.0, "#ee4b4b", "#ffd9a8"),
    "1": (0.90, 0.84, 0.82, 2.1, 2.2, "#4a8df0", "#a9ecff"),
    "2": (0.92, 0.80, 0.76, 3.2, 3.2, "#ffc935", "#fff0a8"),
    "3": (0.80, 0.80, 0.88, 2.0, 7.0, "#9566e0", "#ffb3f0"),
    "4": (0.90, 0.80, 0.78, 4.0, 2.8, "#4fbf5a", "#d9ff9e"),
    "5": (0.88, 0.82, 0.80, 2.8, 2.8, "#f3f5fb", "#7fd8ff"),
}


_BAKED = {}


def _baked(k, n):
    """인물 창이 만든 로봇 머리 도형 (rs_props_heads.npz) 을 그대로 씀. 없으면 False."""
    if not _BAKED:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rs_props_heads.npz")
        Z = np.load(p) if os.path.exists(p) else {}
        for q in Z:
            h, i, c, w = q.split("|")
            _BAKED.setdefault(h, {}).setdefault((int(i), c), {})[w] = Z[q]
        _BAKED.setdefault("", {})
    for (i, c), d in sorted(_BAKED.get(n, {}).items()):
        lit = c.upper() in _LIT
        _crisp(_mesh(k, d["v"].tolist(), [tuple(f) for f in d["f"].tolist()], c, 0.25 if c.upper() in _DARK else (0.95 if n == "ec" else 0.45), 0.35 if lit else 0.0), 40)
    if n == "ec":                                                                          # 빈 상자 속: 어두운 안판 (책상처럼 뒤가 비쳐 보이지 않게)
        k.box((1.52, 0.06, 1.02), (0, 0.42, 0.62), "#3a2a22", rough=0.95, bevel=0.01)
        k.box((1.56, 1.36, 0.08), (0, 0.0, 0.07), CARD_DK, rough=0.95, bevel=0.02)                  # 아래를 막음 (다리만 남아 책상처럼 보이지 않게)
        k.box((1.40, 0.13, 0.29), (0, 0.765, 0.150), CARD, rough=0.95, bevel=0.025)                  # 창 아래 앞판
        k.box((1.30, 0.16, 0.06), (0, 0.775, 0.315), CARD_DK, rough=0.95, bevel=0.025)               # 창 아래 테
    return n in _BAKED


_LIT, _DARK = {"#8CFFE0", "#FFF3C4", "#7FF0FF", "#FFFFFF", "#FF9CC0", "#D8FF8A", "#FFB3CC", "#FFD23A"}, {"#20263A", "#1B2032"}


def _rhead(k, n):
    if _baked(k, n):
        return None
    if n == "ec":
        return _boxhead(k)
    a, b, c, p, q, col, eye = _HEADS[n]
    z = c + 0.08
    k.cyl(0.62 * a, 0.12, (0, 0, 0.09), "#262b45", sides=48, rough=0.7, bevel=0.03)                                      # 목 구멍 테
    _sq(k, a, b, c, p, q, col, (0, 0, z), rough=0.4)
    _sq(k, 0.74 * a, 0.30, 0.56 * c, 4.0, 4.0, SCREEN, (0, b - (0.22 if n != "3" else 0.13), z + 0.02), rough=0.25, nu=72, nv=32)
    y = b + (0.075 if n != "3" else 0.165)
    for s in (1, -1):
        x = s * 0.33 * a
        if n == "pr":                                                                      # 치켜뜬 노란 눈
            _bevel(_prism(k, [(x - s * 0.22, z + 0.02), (x + s * 0.24, z + 0.22), (x + s * 0.22, z - 0.02), (x - s * 0.14, z - 0.10)][::s], 0.12, eye, "xz", y, rough=0.3, emit=0.5), 0.03)
        elif n in "03":
            k.box((0.20, 0.10, 0.28), (x, y, z + 0.03), eye, rough=0.3, emit=0.5, bevel=0.045)
        else:
            k.sphere(1.0, (x, y, z + 0.03), eye, scale=(0.125, 0.055, 0.155), rough=0.3, emit=0.5)
    top = z + c
    rod = lambda h, x=0.0: k.cyl(0.05, h, (x, 0, top + h / 2 - 0.05), GREY, sides=16, rough=0.4, bevel=0.0)       # noqa: E731
    ears = lambda c1, c2, r_=0.27: [(k.cyl(r_, 0.24, (s * (a + 0.02), 0, z), c1, rot=(0, 90, 0), sides=44, rough=0.4, bevel=0.05), k.cyl(0.55 * r_, 0.10, (s * (a + 0.14), 0, z), c2, rot=(0, 90, 0), sides=36, rough=0.4, bevel=0.02)) for s in (1, -1)]   # noqa: E731
    if n == "nn":
        ears("#ffffff", MINT_DK, 0.30)
        rod(0.30)
        _bevel(_prism(k, [(x, top + 0.42 + zz) for x, zz in _heart(0.48)], 0.18, "#ff7fa8", "xz", 0, rough=0.4, emit=0.1), 0.045)
    elif n == "pr":
        ears(STEEL_DK, GOLD_DK, 0.30)
        k.box((1.5, 1.2, 0.16), (0, 0, top + 0.04), STEEL_DK, rough=0.4, bevel=0.05)
        rod(0.46)
        k.sphere(0.13, (0, 0, top + 0.46), GOLD, rough=0.3, emit=0.2)
        for s in (1, -1):                                                                  # 철 콧수염
            _stube(k, [(s * 0.03, b + 0.16, z - 0.36), (s * 0.30, b + 0.17, z - 0.40), (s * 0.58, b + 0.12, z - 0.46), (s * 0.78, b + 0.10, z - 0.30)], [0.10, 0.135, 0.105, 0.05], "#c3cbd9", sides=18, rough=0.3)
    elif n == "0":
        ears("#b52f36", "#ffd9a8", 0.24)
        rod(0.26)
        k.sphere(0.15, (0, 0, top + 0.28), GOLD, rough=0.35, emit=0.1)
    elif n == "1":
        k.torus(a * 0.985, 0.07, (0, 0, z - 0.42 * c), "#2c5fb8", seg=72, ring=14, rough=0.4) if False else None
        for s in (1, -1):
            _stube(k, [(s * 0.25, 0, top - 0.10), (s * 0.34, 0, top + 0.14), (s * 0.46, 0, top + 0.32)], 0.05, GREY, sides=14, rough=0.4)
            k.sphere(0.13, (s * 0.48, 0, top + 0.36), "#ffb347", rough=0.35, emit=0.1)
        ears("#2c5fb8", "#a9ecff", 0.22)
    elif n == "2":
        for s in (1, -1):                                                                  # 둥근 세모 귀
            _pivot(k, "ear", (s * 0.56, -0.02, top - 0.26), lambda e: (_bevel(_prism(e, _curve([(-0.30, 0.0), (-0.12, 0.42), (0.0, 0.54), (0.12, 0.42), (0.30, 0.0)], 4)[::-1], 0.30, "#ffc935", "xz", 0, rough=0.4), 0.06), _bevel(_prism(e, _curve([(-0.16, 0.1), (-0.06, 0.32), (0.0, 0.38), (0.06, 0.32), (0.16, 0.1)], 4)[::-1], 0.1, "#ff9a5a", "xz", 0.15, rough=0.5), 0.02)), rot=(0, s * 20, 0))
        k.sphere(0.12, (0, 0, top + 0.03), "#ff9a5a", rough=0.4)
    elif n == "3":
        k.cyl(0.84, 0.16, (0, 0, top - 0.10), "#6a3fb8", sides=64, rough=0.4, bevel=0.05)
        rod(0.30)
        k.torus(0.15, 0.055, (0, 0, top + 0.38), "#ffb3f0", rot=(90, 0, 0), seg=36, ring=14, rough=0.4, emit=0.1)
        ears("#6a3fb8", "#ffb3f0", 0.20)
    elif n == "4":
        rod(0.30)
        _bevel(_prism(k, [(x, top + 0.44 + zz) for x, zz in _star(0.30, 0.145)], 0.18, "#ffe14a", "xz", 0, rough=0.4, emit=0.15), 0.035)
        ears("#2f8a40", "#d9ff9e", 0.24)
    else:                                                                                  # 헤드폰
        _stube(k, [((a + 0.10) * math.cos(t), 0, z + (c + 0.11) * math.sin(t)) for t in [math.radians(4 + 172 * i / 16) for i in range(17)]], 0.085, "#ff6f91", sides=18, rough=0.45)
        for s in (1, -1):
            k.cyl(0.36, 0.26, (s * (a + 0.07), 0, z), "#ff6f91", rot=(0, 90, 0), sides=52, rough=0.45, bevel=0.07)
            k.cyl(0.20, 0.08, (s * (a + 0.21), 0, z), "#ffffff", rot=(0, 90, 0), sides=40, rough=0.45, bevel=0.02)


# ================================================================== 상자 공작, 식판, 머리 더미, 표지판
def rs_boxkit(k):
    """반쯤 만든 상자 로봇 머리와 은색 테이프, 크레파스 (폭 3.4, 높이 2.6, 깊이 2, 원점 = 바닥 가운데)."""
    _pivot(k, "box", (0.42, -0.25, 0), lambda q: _boxhead(q, False), rot=(0, 0, -14))

    def tape(q):
        _ring(q, [(0.30, -0.17), (0.56, -0.17), (0.56, 0.17), (0.30, 0.17)], TAPE, sides=64, rough=0.35)
        _ring(q, [(0.24, -0.20), (0.32, -0.20), (0.32, 0.20), (0.24, 0.20)], CARD_IN, sides=48, rough=0.9)
        q.box((0.62, 0.05, 0.32), (-0.28, -0.585, 0), TAPE, rough=0.35, bevel=0.015)
    _pivot(k, "tape", (-1.30, 0.55, 0.21), tape, rot=(0, 0, 24))
    for x, y, a, c in ((-0.42, 1.02, 70, ORG), (-1.45, -0.42, 40, "#3d7fe0")):                             # 크레파스
        _pivot(k, "cr", (x, y, 0.18), lambda q: (q.cyl(0.12, 0.72, (0, 0, 0), c, rot=(90, 0, 0), sides=24, rough=0.7, bevel=0.02), q.cyl(0.11, 0.2, (0, 0.44, 0), c, rot=(-90, 0, 0), r2=0.04, sides=24, rough=0.7, bevel=0.01), q.cyl(0.175, 0.42, (0, -0.06, 0), "#fff1cf", rot=(90, 0, 0), sides=24, rough=0.8, bevel=0.01)), rot=(0, 0, a))
    _pivot(k, "sp", (0.55, 1.05, 0.09), lambda q: _spoon(q, 0.72, 1.25), rot=(90, 0, 68))


def rs_lunch(k):
    """김 나는 밥, 국, 달걀말이 식판 클로즈업 (폭 4.6, 깊이 3.2, 김까지 높이 3.2, 원점 = 바닥, 김 48 반복). 앞 위 30~45도에서 봄."""
    k.box((4.6, 3.2, 0.2), (0, 0, 0.1), "#ffb765", rough=0.5, bevel=0.09)
    k.box((4.24, 2.84, 0.08), (0, 0, 0.21), "#ffe2b8", rough=0.6, bevel=0.03)

    def bowl(q, R, c1, inner):
        _crisp(_lathe(q, [(0, 0), (0.5 * R, 0), (0.55 * R, 0.08 * R), (0.88 * R, 0.42 * R), (1.0 * R, 0.86 * R), (0.99 * R, 0.90 * R), (0.90 * R, 0.90 * R), (0.88 * R, 0.84 * R), (0.80 * R, 0.6 * R), (0, 0.5 * R)], c1, sides=64, rough=0.35), 45)
        if inner:
            q.cyl(0.86 * R, 0.10, (0, 0, 0.74 * R), inner, sides=56, rough=0.25, bevel=0.01)

    def rice(q):
        bowl(q, 0.98, "#4a8df0", None)
        r = random.Random(8)
        B = [(0, 0, 0.72, 0.78, 0.78, 0.44)]
        for i in range(34):                                                                # 밥알 결
            a, v = 2.4 * i, math.sqrt((i + 0.5) / 34)
            B.append((0.70 * v * math.cos(a), 0.70 * v * math.sin(a), 0.72 + 0.42 * math.sqrt(max(0.0, 1 - (0.9 * v) ** 2)), r.uniform(0.09, 0.125)))
        _blob(q, B, "#fffaf0", voxel=0.03, smooth=2, rough=0.8, emit=0.04)
    _pivot(k, "rice", (1.12, -0.46, 0.26), rice)

    def soup(q):
        bowl(q, 0.92, "#ee6a52", "#e8a24a")
        for i, (x, y) in enumerate(((0.3, 0.2), (-0.32, 0.28), (0.02, -0.32), (-0.42, -0.2))):
            q.box((0.27, 0.27, 0.16), (x, y, 0.77), "#fff8e8", rot=(0, 0, 25 * i), rough=0.8, bevel=0.03)
        for x, y in ((0.02, 0.05), (0.48, -0.12), (-0.1, 0.52), (0.36, -0.42)):
            q.torus(0.085, 0.035, (x, y, 0.77), "#58b548", seg=24, ring=10, rough=0.6)
    _pivot(k, "soup", (-1.12, -0.46, 0.26), soup)
    k.box((3.3, 0.72, 0.08), (0, 1.0, 0.31), "#ffffff", rough=0.4, bevel=0.03)

    def egg(q):                                                                            # 달걀말이 한 조각 (앞면에 말린 결)
        q.box((0.58, 0.5, 0.46), (0, 0, 0.23), "#ffd34d", rough=0.7, bevel=0.10)
        P_ = [((0.19 - 0.022 * i) * math.cos(0.75 * i), 0.27, 0.23 + (0.155 - 0.018 * i) * math.sin(0.75 * i)) for i in range(8)]
        _stube(q, P_, 0.032, "#e89a2c", sides=10, rough=0.7)
    for i in range(4):
        _pivot(k, "egg", (1.17 - 0.78 * i, 1.0, 0.36), egg, rot=(0, 0, 6 * math.sin(2 * i)))
    _wisps(k, ((1.42, -0.46, 1.42, 0), (0.84, -0.46, 1.46, 140), (-0.84, -0.46, 1.18, 70), (-1.42, -0.46, 1.14, 220)))


def rs_heads(k):
    """바닥에 쌓인 로봇 머리 일곱 개 (아래 넷 위 셋, 폭 6.1, 깊이 1.5, 높이 2.3, 원점 = 바닥 가운데)."""
    g = 0.63
    for n, x, z, rz in (("5", 3.75, 0, 8), ("0", 1.25, 0, -5), ("3", -1.25, 0, 6), ("4", -3.75, 0, -9), ("ec", 2.58, 1.24, 6), ("nn", 0.0, 1.20, -5), ("2", -2.66, 1.20, 4)):
        _pivot(k, "hd", (g * x, 0.12 * math.sin(3 * x), g * z), lambda q: _rhead(q, n), rot=(0, 0, rz), scale=g)


def rs_wc(k):
    """화장실 그림 표지판 (폭 1.6, 높이 1.4, 원점 = 가운데, 뒷면 y -0.1, 글자 없음)."""
    _bevel(_prism(k, _round_rect(1.6, 1.4, 0.24, 10), 0.2, "#2f63d6", "xz", 0, rough=0.5, emit=0.08), 0.04)
    k.box((0.09, 0.1, 0.92), (0, 0.10, 0), "#ffffff", rough=0.6, emit=0.1, bevel=0.02)
    _person(k, 0.40, -0.48, 0.96, "#ffffff", 0.12, emit=0.15)
    _person(k, -0.40, -0.48, 0.96, "#ffd0de", 0.12, skirt=True, emit=0.15)


# ================================================================== 손 소품
def rs_hbox(k):
    """은찬의 상자 로봇 머리 (손 소품, 폭 2.0, 높이 2.2, 원점 = 목 구멍)."""
    _rhead(k, "ec")


def rs_hnn(k):
    """나나의 로봇 머리 (손 소품, 폭 2.0, 높이 2.2, 원점 = 목 구멍)."""
    _rhead(k, "nn")


def rs_hpr(k):
    """교장의 로봇 머리 (손 소품, 폭 2.2, 높이 1.9, 원점 = 목 구멍)."""
    _rhead(k, "pr")


def _mk(i, d):
    def f(k):
        _rhead(k, str(i))
    f.__doc__ = "반 친구 %d 의 로봇 머리: %s (손 소품, 폭 1.8~2.4, 높이 1.5~1.8, 원점 = 목 구멍)." % (i, d)
    f.__name__ = "rs_h%d" % i
    return f


rs_h0, rs_h1, rs_h2, rs_h3, rs_h4, rs_h5 = [_mk(i, d) for i, d in enumerate(("빨강 네모", "파랑 둥근", "노랑 귀 달린", "보라 원통", "초록 별 안테나", "흰 헤드폰"))]


def rs_cup(k):
    """기름 컵 (손 소품, 폭 0.95, 빨대까지 높이 1.65, 원점 = 바닥)."""
    _cup(k, 0.45)


def rs_towel(k):
    """수건 (손 소품, 쥔 자리 원점, 아래로 폭 1.1, 길이 1.7 늘어짐. 민트 줄무늬)."""
    n, m, th = 36, 30, 0.10
    V, F = [], []
    for s in (1, -1):
        for j in range(m + 1):
            v = j / m
            w = 0.22 + 0.36 * _ease(v / 0.45)
            for i in range(n + 1):
                u = 2 * i / n - 1
                V.append((w * u, 0.10 * math.sin(7.5 * u + 0.6) * (0.55 + 0.45 * v) * _ease(v / 0.2 + 0.25) + s * th / 2 * min(1.0, 5 * (1 - abs(u)) + 0.35), 0.16 - 1.75 * v - 0.05 * math.cos(3 * u) * v))
    N = (n + 1) * (m + 1)
    ix = lambda s, j, i: s * N + j * (n + 1) + i                                             # noqa: E731
    for j in range(m):
        for i in range(n):
            F += [(ix(0, j, i), ix(0, j, i + 1), ix(0, j + 1, i + 1), ix(0, j + 1, i)), (ix(1, j, i), ix(1, j + 1, i), ix(1, j + 1, i + 1), ix(1, j, i + 1))]
        F += [(ix(0, j, 0), ix(0, j + 1, 0), ix(1, j + 1, 0), ix(1, j, 0)), (ix(0, j, n), ix(1, j, n), ix(1, j + 1, n), ix(0, j + 1, n))]
    for i in range(n):
        F += [(ix(0, 0, i), ix(1, 0, i), ix(1, 0, i + 1), ix(0, 0, i + 1)), (ix(0, m, i), ix(0, m, i + 1), ix(1, m, i + 1), ix(1, m, i))]
    ob = _mesh(k, V, F, "#ffffff", 0.95)
    a, b = _rgb("#fbfdff"), _rgb("#5fd6b6")

    def f(x, y, z):
        t = max(_ease((0.13 - abs(z + 1.12)) / 0.04 + 0.5), _ease((0.06 - abs(z + 1.38)) / 0.04 + 0.5))
        return tuple(p + (q - p) * t for p, q in zip(a, b))
    _paint(ob, f, rough=0.95)


def rs_spoon(k):
    """숟가락 (손 소품, 길이 1.75, 원점 = 자루 끝, 머리가 위)."""
    _spoon(k, 1.25, 1.35)
def rs_confetti(k):
    """색종이 28장 (폭 10, 깊이 4, 높이 0.4~11, 48 반복, 원점 = 바닥 가운데, 그림자 없음)."""
    r = random.Random(12)
    cols = ("#ff5fa8", "#2fcbe0", "#ffcc33", "#9be52e", "#8a63ff")
    for i in range(28):
        w, h = r.uniform(0.36, 0.46), r.uniform(0.46, 0.62)
        p = _pivot(k, "conf_%d" % i, (0, 0, 0), lambda kk: kk.box((w, 0.05, h), (0, 0, 0), cols[i % 5], rough=0.7, emit=0.15, bevel=0.012))
        x, y, ph = -4.8 + 9.6 * ((i * 11 % 28) + r.uniform(0.1, 0.9)) / 28, r.uniform(-1.9, 1.9), (i + r.uniform(0.1, 0.9)) / 28.0
        a0, sg = r.uniform(0, 360), 1 if i % 2 else -1
        L, S, Q, U = [], [], [], []
        for j in range(25):
            f, u = 1 + 2 * j, ((j % 24) / 24 + ph) % 1.0
            U.append(u)
            L.append((f, (x + 0.35 * math.sin(TAU * u * 2 + i), y, 11.0 - 10.6 * u)))
            q = _ease(min(1.0, u / 0.08, (1 - u) / 0.08))
            S.append((f, (q, q, q)))
            Q.append((f, (a0 + sg * 360 * j / 24, 25 * math.sin(TAU * j / 24 + i), sg * 40 * math.sin(TAU * j / 24))))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", _nojump(S, U), "LINEAR", cyc=True)
        _keys(p, "rotation_euler", Q, "LINEAR", cyc=True, deg=True)





# ------------------------------------------------------------------ 목록
NAMES = ("rs_clean rs_clean_up rs_clean_go rs_clean_hum rs_clean_achoo rs_scan rs_scan_red "
         "rs_sign rs_sign_new rs_noti rs_alarm rs_ok rs_oil rs_growl rs_beat rs_crumb rs_speaker rs_sweat rs_boxkit rs_lunch rs_confetti rs_heads rs_wc "
         "rs_hbox rs_hnn rs_hpr rs_h0 rs_h1 rs_h2 rs_h3 rs_h4 rs_h5 rs_cup rs_towel rs_spoon").split()
_NS_PART = ("smoke", "spark_", "drop_", "conf_")                          # 김·소리·땀·색종이는 그림자를 안 만듦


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


def _hh(w, h, back):
    """로봇 머리를 한 손으로: 주먹 앞에 머리 뒷면이 닿음."""
    return dict(size=(w, 1.9, h), hand=True, grip=(0.0, -0.60, -0.97 - back), hold_rot=_R90)


SIZES = {
    "rs_clean": dict(size=(2.1, 1.6, 2.2)), "rs_clean_up": dict(size=(2.1, 1.6, 2.4)), "rs_clean_go": dict(size=(2.1, 1.6, 2.2)), "rs_clean_hum": dict(size=(2.1, 1.7, 2.3)), "rs_clean_achoo": dict(size=(2.1, 1.7, 2.5)),
    "rs_scan": dict(size=(3.6, 3.4, 6.24)), "rs_scan_red": dict(size=(3.6, 3.4, 6.24)),
    "rs_sign": dict(size=(7.0, 0.4, 1.7)), "rs_sign_new": dict(size=(7.4, 0.6, 2.0)), "rs_noti": dict(size=(5.0, 0.6, 4.6)), "rs_alarm": dict(size=(5.0, 0.5, 2.9)), "rs_ok": dict(size=(4.0, 0.5, 1.8)),
    "rs_oil": dict(size=(3.6, 2.7, 4.9)), "rs_growl": dict(size=(4.4, 0.4, 2.2)), "rs_beat": dict(size=(3.4, 1.2, 3.1)), "rs_crumb": dict(size=(4.4, 3.9, 2.2)), "rs_speaker": dict(size=(4.6, 1.4, 3.8)), "rs_sweat": dict(size=(3.0, 0.6, 2.2)),
    "rs_boxkit": dict(size=(3.4, 2.6, 2.3)), "rs_lunch": dict(size=(4.6, 3.2, 3.2)), "rs_confetti": dict(size=(10.0, 4.0, 11.0)), "rs_heads": dict(size=(6.1, 1.5, 2.3)), "rs_wc": dict(size=(1.6, 0.4, 1.4)),
    "rs_hbox": _hh(2.0, 2.2, 0.78), "rs_hnn": _hh(2.0, 2.2, 0.82), "rs_hpr": _hh(2.2, 1.9, 0.90), "rs_h0": _hh(1.8, 1.6, 0.77), "rs_h1": _hh(1.9, 1.7, 0.84), "rs_h2": _hh(2.4, 1.5, 0.77), "rs_h3": _hh(1.8, 1.6, 0.77), "rs_h4": _hh(1.8, 1.8, 0.84), "rs_h5": _hh(2.1, 1.6, 0.76),
    "rs_cup": dict(size=(0.95, 0.95, 1.65), hand=True, grip=(0.0, -0.5, -1.36), hold_rot=_R90), "rs_towel": dict(size=(1.15, 0.35, 1.75), hand=True, grip=(0.0, 0.0, -1.16), hold_rot=_R90),
    "rs_spoon": dict(size=(0.45, 0.2, 1.8), hand=True, grip=(0.0, -0.45, -1.06), hold_rot=_R90),
}
VIEW = {"rs_scan": (12, 6), "rs_scan_red": (0, 4), "rs_sign": (0, 0), "rs_sign_new": (0, 0), "rs_noti": (0, 0), "rs_alarm": (0, 0), "rs_ok": (0, 0), "rs_oil": (6, 24), "rs_growl": (0, 0, None, None, -2), "rs_beat": (10, 4, None, None, -2),
        "rs_crumb": (6, 38), "rs_speaker": (12, 6, None, None, -2.5), "rs_sweat": (0, 0, ((-1.6, -1, -1.2), (1.6, 1, 1.6)), None, -2), "rs_boxkit": (6, 22), "rs_lunch": (0, 36), "rs_confetti": (0, 2, ((-5, -1, 0), (5, 1, 11))), "rs_heads": (4, 8), "rs_wc": (0, 0, None, None, -1)}
