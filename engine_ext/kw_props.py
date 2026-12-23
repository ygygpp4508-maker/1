# -*- coding: utf-8 -*-
"""31편 "무덤에서 깨어난 왕의 첫 출근" 소품: 클로즈업과 손 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 게임·애니·만화·상표·편의점·왕조의 인물, 상품, 문양, 로고를 닮지 않은 창작 소품. 글자 없음.

yg_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (kw_props_install.py).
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
_cyc, _sin, _ease = D._cyc, D._sin, P._ease
_curve, _stube, _ring, _blob, _crisp, _ramp, _paint, _polar, _steam, _flame, _flicker = Y._curve, Y._stube, Y._ring, Y._blob, Y._crisp, Y._ramp, Y._paint, Y._polar, Y._steam, Y._flame, Y._flicker
shift_keys = T.shift_keys
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
WHITE, CREAM, CREAM_DK = "#ffffff", "#fff0d2", "#ead3a8"
PLUM, PLUM_LT, PLUM_DK = "#6b3a5b", "#8c547a", "#4a2740"
AMBER, AMBER_HI, AMBER_DK = "#f2a93b", "#ffd27a", "#c47a1e"
WOOD, WOOD_LT, WOOD_DK = "#8a5230", "#b87a48", "#5e3520"
GOLD, GOLD_HI, GOLD_DK = "#f4b93a", "#ffe08a", "#c68a22"
IRON, IRON_LT = "#4a4350", "#6d6474"
RED = "#c8434a"
STONE = "#cfc6bb"


# ================================================================== 찐빵
def _bun(k, R, H, N=13, nu=208, nv=64):
    """김 오른 하얀 찐빵 (원점 = 바닥 가운데). 위쪽 주름이 비틀려 모인 한 덩어리."""
    C = _curve([(0.0, 0.0), (0.45, 0.0), (0.8, 0.015), (0.96, 0.12), (1.0, 0.3), (0.95, 0.5), (0.8, 0.7), (0.58, 0.85), (0.36, 0.94), (0.19, 0.985), (0.09, 0.985), (0.0, 0.95)], 8)
    d = [0.0]
    for a, b in zip(C, C[1:]):
        d.append(d[-1] + math.hypot(a[0] - b[0], a[1] - b[1]))
    P_ = []
    for j in range(nv + 1):
        s = d[-1] * j / nv
        i = max(0, min(len(d) - 2, next((m for m in range(len(d) - 1) if d[m + 1] >= s), len(d) - 2)))
        t = (s - d[i]) / max(1e-9, d[i + 1] - d[i])
        P_.append(tuple(C[i][c] + (C[i + 1][c] - C[i][c]) * t for c in (0, 1)))
    V, F, pl = [], [], []
    for j, (r, z) in enumerate(P_):
        up = _ease((j / nv - 0.52) / 0.3) * _ease((r - 0.02) / 0.16)                               # 주름이 생기는 정도
        tw = 1.15 * _ease((j / nv - 0.55) / 0.45)
        if j in (0, nv):
            V.append((0.0, 0.0, max(0.0, z) * H))
            pl.append(0.0)
            continue
        for i in range(nu):
            a = TAU * i / nu
            w = abs(math.sin(N * (a + tw) / 2)) ** 0.7                                            # 봉긋한 결 사이 좁은 골
            rr = r * (1 - 0.13 * up * (1 - w)) + 0.004 * math.sin(3 * a + 1) * r
            V.append((max(0.002, rr) * R * math.cos(a), max(0.002, rr) * R * math.sin(a), max(0.0, z) * H - 0.05 * H * up * (1 - w)))
            pl.append(up * (1 - w))

    def ix(j, i):
        return 0 if j == 0 else (len(V) - 1 if j == nv else 1 + (j - 1) * nu + i % nu)
    for j in range(nv):
        for i in range(nu):
            q = []
            for v in (ix(j, i), ix(j, i + 1), ix(j + 1, i + 1), ix(j + 1, i)):
                if v not in q:
                    q.append(v)
            F.append(tuple(q))
    ob = _mesh(k, V, F, WHITE, 0.55)
    col = {tuple(round(c, 5) for c in v): p for v, p in zip(V, pl)}

    def fn(x, y, z):
        p = col.get((round(x, 5), round(y, 5), round(z, 5)), 0.0)
        return _ramp([(0.0, "#fbf1e0"), (0.4, "#f3dcb8"), (1.0, "#d9ae78")], max(1.0 * p, 0.55 * (1 - _ease(z / (0.35 * H)))))
    return _paint(ob, fn, rough=0.55)


def kw_bun(k):
    """찐빵 (손 소품, 폭 1.3, 높이 0.95, 원점 = 바닥, 김 48 반복)."""
    _bun(k, 0.65, 0.95, N=9, nu=108, nv=44)
    _steam(k, ((0.16, 0, 0.0), (-0.18, 0.04, 0.38), (0.02, -0.04, 0.72)), 1.0, 0.9, 0.11)


def kw_bun_big(k):
    """하얗고 김 나는 찐빵 클로즈업 (폭 5, 높이 3.9, 원점 = 바닥 가운데, 나무 받침 위, 김 48 반복)."""
    _crisp(_lathe(k, [(0, 0), (2.5, 0), (2.62, 0.1), (2.62, 0.26), (2.5, 0.36), (0, 0.36)], WOOD_LT, sides=96, rough=0.7), 50)
    _ring(k, [(2.55, 0.05), (2.72, 0.05), (2.78, 0.12), (2.78, 0.42), (2.72, 0.5), (2.6, 0.5), (2.55, 0.42)], WOOD, sides=96, rough=0.7, deg=60)
    _pivot(k, "bun", (0, 0, 0.4), lambda kk: _bun(kk, 2.35, 3.5))
    _steam(k, ((0.9, -0.2, 0.0), (-0.95, -0.1, 0.27), (0.25, -0.5, 0.52), (-0.35, 0.1, 0.78)), 4.0, 3.0, 0.42)


# ================================================================== 봉투와 동전
def _lampmark(k, s, y, col=AMBER, cx=0.0, cz=0.0, th=0.05, fl=PLUM_DK):
    """작은 등불 그림 (가게 상징, 도톰한 판, 폭 s, 앞면 = y + th / 2, 불꽃은 0.045 더 앞)."""
    O = [(-0.09, 0.50), (-0.09, 0.62), (0.09, 0.62), (0.09, 0.50), (0.24, 0.42), (0.5, 0.33), (0.5, 0.24), (0.34, 0.24), (0.34, -0.38), (0.44, -0.38), (0.44, -0.56),
         (-0.44, -0.56), (-0.44, -0.38), (-0.34, -0.38), (-0.34, 0.24), (-0.5, 0.24), (-0.5, 0.33), (-0.24, 0.42)]
    _prism(k, [(cx + s * x, cz + s * z) for x, z in O[::-1]], th, col, "xz", y, rough=0.6)
    pr = _curve([(0.0, 0.14), (0.07, 0.0), (0.15, -0.14), (0.12, -0.28), (0.0, -0.33)], 5)
    Q = [(x, z) for x, z in pr] + [(-x, z) for x, z in pr[-2:0:-1]]
    _prism(k, [(cx + s * x, cz + s * z) for x, z in Q], th, fl, "xz", y + 0.045, rough=0.6)


def _envelope(k, W, H, t, seal=True):
    """크림색 봉투 (원점 = 아래 가운데, 앞면 = t / 2, 뚜껑은 도톰한 세모, 호박색 둥근 봉인)."""
    Y._bevel(_plate(k, W, H, t, CREAM, 0, 0, H / 2, 0.07 * H, 0.85), 0.2 * t)
    g = max(0.045, 0.02 * W)                                                                       # 겹마다 앞으로 띄우는 거리
    n = 10
    a, b = (-0.485 * W, 0.93 * H), (0.485 * W, 0.93 * H)
    tip = [(0.09 * W * math.sin(math.radians(q)), 0.40 * H + 0.07 * H - 0.07 * H * math.cos(math.radians(q))) for q in [-50 + 100 * i / n for i in range(n + 1)]]
    _prism(k, [a] + tip + [b], 2 * g, CREAM_DK, "xz", t / 2, rough=0.85)                           # 앞면 t/2 + g
    if seal:
        r = 0.115 * W
        k.cyl(r, 2 * g, (0, t / 2 + g, 0.47 * H), PLUM, rot=(90, 0, 0), sides=48, rough=0.5, bevel=0.3 * g)  # 앞면 t/2 + 2g
        _lampmark(k, 0.95 * r, t / 2 + 2 * g, AMBER_HI, 0, 0.455 * H, 2 * g)                          # 앞면 t/2 + 3g


def kw_envelope(k):
    """일당 봉투 (손 소품, 폭 1.5, 높이 1.0, 원점 = 아래, 앞면 +y)."""
    _envelope(k, 1.5, 1.0, 0.14)


def _coin(k, R, t=0.3):
    """동전 한 닢 (원점 = 가운데, 앞면 +y): 도톰한 테와 해 그림."""
    k.cyl(R, t, (0, 0, 0), GOLD, rot=(90, 0, 0), sides=64, rough=0.35, bevel=0.04)
    n = 64
    for s in (1,):
        _pivot(k, "rim", (0, s * t / 2, 0), lambda kk: _ring(kk, [(0.80 * R, -0.06), (0.95 * R, -0.06), (0.95 * R, 0.05), (0.92 * R, 0.09), (0.83 * R, 0.09), (0.80 * R, 0.05)], GOLD_HI, sides=n, rough=0.35, deg=60), rot=(-90 * s, 0, 0))
    k.cyl(0.27 * R, 0.16, (0, t / 2 + 0.02, 0), GOLD_DK, rot=(90, 0, 0), sides=40, rough=0.4, bevel=0.03)
    for i in range(8):
        a = TAU * i / 8
        _pivot(k, "ray", (0.52 * R * math.cos(a), t / 2 + 0.01, 0.52 * R * math.sin(a)), lambda kk: kk.sphere(1.0, (0, 0, 0), GOLD_DK, scale=(0.13 * R, 0.08, 0.055 * R), rough=0.4), rot=(0, -math.degrees(a), 0))


def kw_pay_big(k):
    """첫 일당 클로즈업 (봉투 폭 5, 앞에 동전 넉 닢, 원점 = 바닥 가운데, 봉투는 살짝 뒤로 기댐)."""
    _pivot(k, "env", (0, -0.5, 0.0), lambda kk: _envelope(kk, 5.0, 3.5, 0.42), rot=(7, 0, 0))
    for x, y, z, rx, ry, R in ((1.75, 0.62, 0.80, 14, 10, 0.80), (0.3, 0.95, 0.74, 16, -20, 0.74), (-1.35, 0.75, 0.80, 14, 35, 0.80)):
        _pivot(k, "coin", (x, y, z), lambda kk, R=R: _coin(kk, R), rot=(rx, ry, 0))
    _pivot(k, "coin_flat", (-0.55, 2.15, 0.16), lambda kk: _coin(kk, 0.76), rot=(90, 0, 25))


# ================================================================== 스위치
SW_ON, SW_OFF = -14.0, 14.0


def _switch(k, keys):
    """벽 스위치 (폭 4, 높이 5.4, 원점 = 아래 가운데). keys: [(프레임, 0 꺼짐..1 켜짐)]."""
    Y._bevel(_plate(k, 4.0, 5.4, 0.34, PLUM, 0, 0, 2.7, 0.5, 0.55), 0.06)                          # 앞면 0.17
    Y._bevel(_plate(k, 3.4, 4.8, 0.30, CREAM, 0, 0.16, 2.7, 0.4, 0.5), 0.05)                       # 앞면 0.31
    _plate(k, 2.0, 2.75, 0.30, PLUM_DK, 0, 0.26, 2.42, 0.26, 0.7)                                 # 앞면 0.41 (누름판 자리)
    for z in (0.66, 4.74):
        k.sphere(1.0, (1.18 if z > 3 else 1.18, 0.31, z), IRON_LT, scale=(0.15, 0.08, 0.15), rough=0.4)
        k.sphere(1.0, (-1.18, 0.31, z), IRON_LT, scale=(0.15, 0.08, 0.15), rough=0.4)

    def rocker(kk):
        O = [(-1.16, -0.28), (-1.16, 0.18), (-1.08, 0.3), (0.0, 0.42), (1.08, 0.3), (1.16, 0.18), (1.16, -0.28)]            # (z, y) 옆모습
        V = [(sx * 0.82, y, z) for sx in (-1, 1) for z, y in O]
        m = len(O)
        F = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(i, i + m, (i + 1) % m + m, (i + 1) % m) for i in range(m)]
        Y._bevel(_crisp(_mesh(kk, V, F, "#fff8e6", 0.4), 30), 0.07)
        _pivot(kk, "mk", (0, 0.40, 0.56), lambda q: q.box((0.5, 0.12, 0.13), (0, 0, 0), AMBER, rough=0.5, bevel=0.05), rot=(6, 0, 0))
        _pivot(kk, "mk2", (0, 0.40, -0.56), lambda q: q.box((0.34, 0.12, 0.13), (0, 0, 0), STONE, rough=0.5, bevel=0.05), rot=(-6, 0, 0))
    p = _pivot(k, "rocker", (0, 0.52, 2.42), rocker)
    _keys(p, "rotation_euler", [(f, (SW_OFF + (SW_ON - SW_OFF) * v, 0, 0)) for f, v in keys], "LINEAR", deg=True)
    _ring_ = _pivot(k, "led_rim", (0, 0.31, 4.34), lambda kk: _ring(kk, [(0.2, -0.08), (0.34, -0.08), (0.34, 0.05), (0.3, 0.09), (0.24, 0.09), (0.2, 0.05)], IRON, sides=40, rough=0.5, deg=60), rot=(-90, 0, 0))
    on = _pivot(k, "led_on", (0, 0.32, 4.34), lambda kk: kk.sphere(1.0, (0, 0, 0), "#ffb13d", scale=(0.23, 0.17, 0.23), rough=0.4, emit=1.1))
    off = _pivot(k, "led_off", (0, 0.32, 4.34), lambda kk: kk.sphere(1.0, (0, 0, 0), "#7a5a48", scale=(0.23, 0.17, 0.23), rough=0.4))
    for ob, s in ((on, 1), (off, 0)):
        _keys(ob, "scale", [(f, ((1.0 if (v > 0.5) == bool(s) else 0.0),) * 3) for f, v in keys], "CONSTANT")


_CLICK = ((1, 0.0), (2, 0.04), (3, 0.30), (4, 1.12), (5, 0.96), (6, 1.0))


def kw_switch_big(k):
    """벽 스위치, 켜짐 (폭 4, 높이 5.4, 원점 = 아래 가운데, 불 들어온 호박색 알)."""
    _switch(k, [(1, 1.0)])


def kw_switch_off(k):
    """스위치 딸깍 꺼짐 (1 -> 6, 4 프레임에 딸깍)."""
    _switch(k, [(f, 1 - v) for f, v in _CLICK])


def kw_switch_on(k):
    """스위치 딸깍 켜짐 (1 -> 6, 4 프레임에 딸깍)."""
    _switch(k, list(_CLICK))


# ================================================================== 등불
# 모양은 세트A 창의 kw_lamp_part.py (가게·궁궐의 등불) 와 같은 비율: 네모 지붕, 기둥 넷, 놋쇠 종지, 물방울 불꽃
L_WOOD, L_WOOD2, L_BRASS = "#6a3a3e", "#4e2a34", "#dca548"
LAMP_H = 2.06
LAMP_BIG = 2.6


def _sqloft(k, prof, col, s, n=40, rough=0.55, sq=9.0, deg=40):
    """모서리가 둥근 네모 단면을 쌓은 회전체. prof = [(반지름, z[, 모서리 들림])], z 는 바닥 기준."""
    V, F = [], []
    for q in prof:
        r, z, up = q[0], q[1], q[2] if len(q) > 2 else 0.0
        for i in range(n):
            a = TAU * (i + 0.5) / n
            c, d = math.cos(a), math.sin(a)
            g = (abs(c) ** sq + abs(d) ** sq) ** (-1 / sq)
            x, y = r * g * c, r * g * d
            V.append((x * s, y * s, (z + up * (min(abs(x), abs(y)) / r) ** 2.5) * s))
    m = len(prof)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]
    F += [tuple(range(n - 1, -1, -1)), tuple((m - 1) * n + i for i in range(n))]
    ob = _mesh(k, V, F, col, rough)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return _crisp(ob, deg)


def _lamp_body(k, s=1.0, fine=False):
    """등불 몸 (지붕 폭 1.56 s, 높이 2.06 s, 원점 = 바닥 가운데)."""
    n, m = (96, 96) if fine else (40, 40)
    t = LAMP_H
    k.torus(0.12 * s, 0.05 * s, (0, 0, (t - 0.17) * s), L_BRASS, rot=(90, 0, 0), seg=48 if fine else 28, ring=16 if fine else 10, rough=0.35)
    _crisp(_lathe(k, [(0, (t - 0.51) * s)] + [(r * s, (t + z) * s) for r, z in _curve([(0.1, -0.51), (0.12, -0.46), (0.16, -0.38), (0.13, -0.31), (0.05, -0.27)], 4 if fine else 1)] + [(0, (t - 0.26) * s)], L_BRASS, sides=m, rough=0.35), 40)
    roof = [(0.12, -0.46, 0.0), (0.2, -0.5, 0.0), (0.36, -0.6, 0.01), (0.56, -0.7, 0.05), (0.77, -0.75, 0.13)]
    if fine:
        roof = _curve(roof, 5)
    _sqloft(k, [(r, t + z, u) for r, z, u in list(roof) + [(0.785, -0.785, 0.13), (0.78, -0.82, 0.13), (0.6, -0.84, 0.04)]], L_WOOD, s, n)
    _sqloft(k, [(r, t + z) for r, z in ((0.5, -0.70), (0.52, -0.93), (0.4, -0.93))], L_WOOD2, s, n, 0.6)
    _sqloft(k, [(r, t + z) for r, z in ((0.52, -1.74), (0.52, -1.84), (0.64, -1.84), (0.66, -1.88), (0.66, -1.99), (0.6, -2.06))], L_WOOD, s, n)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box((0.12 * s, 0.12 * s, 0.98 * s), (sx * 0.43 * s, sy * 0.43 * s, (t - 1.33) * s), L_WOOD2, rough=0.6, bevel=0.025 * s)
    cup = [(0, -1.76), (0.14, -1.76), (0.17, -1.7), (0.27, -1.62), (0.29, -1.55), (0.255, -1.535), (0.22, -1.55), (0.18, -1.59), (0, -1.6)]
    _crisp(_lathe(k, [(r * s, (t + z) * s) for r, z in cup], L_BRASS, sides=m, rough=0.35), 50)
    _crisp(_lathe(k, [(r * s, (t + z) * s) for r, z in ((0, -1.62), (0.045, -1.62), (0.045, -1.5), (0.03, -1.48), (0, -1.48))], "#3a2a2c", sides=24, rough=0.9), 50)


def _lamp_drop(k, s, fine):
    """물방울 불꽃 (바깥 호박색 + 앞뒤 속불꽃, 원점 = 심지)."""
    pr = [(max(0.0, r), z) for r, z in _curve([(0.0, -0.01), (0.10, 0.0), (0.19, 0.07), (0.23, 0.2), (0.165, 0.38), (0.07, 0.5), (0.0, 0.6)], 6)]
    pr[0], pr[-1] = (0.0, pr[0][1]), (0.0, pr[-1][1])
    for dy, q, c, e in ((0.0, 1.0, "#ff9a32", 1.35), (0.13, 0.6, "#ffe08a", 1.7), (-0.13, 0.6, "#ffe08a", 1.7)):
        _lathe(k, [(r * q * s, z * q * s) for r, z in pr], c, center=(0, dy * s, 0.03 * s if dy else 0.0), sides=64 if fine else 28, rough=0.6, emit=e)


def _lamp_flame(k, s, keys=None, fine=False):
    """등불 불꽃. keys: [(프레임, 높이, 굵기 배율)] 이면 그대로 자라거나 줄고, 없으면 48 반복으로 흔들림."""
    p = _pivot(k, "flame", (0, 0, (LAMP_H - 1.56) * s), lambda kk: _lamp_drop(kk, s, fine))
    if keys is None:
        _cyc(p, "scale", lambda u: (1 - 0.03 * _sin(u, 2, 0.1), 1 - 0.03 * _sin(u, 2, 0.1), 1 + 0.06 * _sin(u, 2) + 0.03 * _sin(u, 4, 0.2)), 48)
        _cyc(p, "rotation_euler", lambda u: (0, 3.5 * _sin(u, 1, 0.1), 0), 48, deg=True)
        return
    _keys(p, "scale", [(f, (max(0.0, v * w), max(0.0, v * w), max(0.0, v))) for f, v, w in keys], "LINEAR")
    _keys(p, "rotation_euler", [(f, (0, 7 * math.sin(1.1 * f) * (1 - abs(2 * min(1.0, v) - 1)), 0)) for f, v, w in keys], "LINEAR", deg=True)


def _out_keys():
    """1 -> 20: 휘청이며 줄다가 한 번 살아나는 듯하고 꺼짐 (프레임, 높이, 굵기 배율)."""
    v = [1.0, 1.02, 0.97, 0.86, 0.72, 0.62, 0.60, 0.66, 0.72, 0.70, 0.60, 0.48, 0.38, 0.31, 0.27, 0.24, 0.19, 0.12, 0.05, 0.0]
    return [(i + 1, q, 1.0 + 0.35 * (1 - q)) for i, q in enumerate(v)]


def kw_lamp_big(k):
    """등불 켜짐 클로즈업 (폭 4.1, 높이 5.4, 원점 = 바닥 가운데, 불꽃 48 반복)."""
    _lamp_body(k, LAMP_BIG, True)
    _lamp_flame(k, LAMP_BIG, None, True)


def kw_lamp_out(k):
    """불꽃이 줄어 꺼짐 (1 -> 20, 그 뒤 꺼진 채)."""
    _lamp_body(k, LAMP_BIG, True)
    _lamp_flame(k, LAMP_BIG, _out_keys(), True)


def kw_lamp_light(k):
    """불꽃이 되살아남 (1 -> 20, 그 뒤 켜진 채)."""
    v = [0.0, 0.06, 0.12, 0.16, 0.18, 0.22, 0.30, 0.42, 0.56, 0.72, 0.88, 1.02, 1.12, 1.16, 1.13, 1.06, 0.99, 0.97, 0.99, 1.0]
    _lamp_body(k, LAMP_BIG, True)
    _lamp_flame(k, LAMP_BIG, [(i + 1, q, 1.0 + 0.3 * max(0.0, 1 - q)) for i, q in enumerate(v)], True)


def kw_lamp(k):
    """작은 등불 (손 소품, 폭 1.12, 높이 1.48, 원점 = 바닥, 고리를 쥠, 불꽃 48 반복)."""
    _lamp_body(k, 0.72)
    _lamp_flame(k, 0.72)


# ================================================================== 왕관
def _grain(st, gold):
    """나무결(부드럽고 굵게) 또는 금빛 번짐."""
    def fn(x, y, z):
        if gold:
            t = 0.5 + 0.28 * math.sin(1.1 * z + 0.6 * x) + 0.12 * math.sin(2.1 * x - 0.8 * y)
        else:
            t = 0.5 + 0.30 * math.sin(3.4 * z + 0.7 * math.sin(1.5 * x + 0.9 * y)) + 0.16 * math.sin(1.7 * x + 2.0)
        return _ramp(st, t)
    return fn


def _crown_leaf(k, R, a0, W, H, z0, th, fn, rough, emit, lean=0.10):
    """머리띠를 따라 휜 나뭇잎 한 장 (밑이 띠 안에 묻힘, 가운데 잎맥이 도톰)."""
    nu, nv = 40, 64

    def half(v):
        q = [(0.0, 0.50), (0.12, 0.62), (0.28, 0.92), (0.42, 1.0), (0.58, 0.88), (0.74, 0.60), (0.88, 0.28), (0.96, 0.10), (1.0, 0.03)]
        for (a, b), (c, d) in zip(q, q[1:]):
            if v <= c:
                t = (v - a) / (c - a)
                return b + (d - b) * t
        return 0.03
    hw = [half(j / nv) for j in range(nv + 1)]
    for _ in range(4):
        hw = [hw[0]] + [(hw[j - 1] + 2 * hw[j] + hw[j + 1]) / 4 for j in range(1, nv)] + [hw[-1]]
    V = []
    for sg in (1, -1):
        for j in range(nv + 1):
            v = j / nv
            for i in range(nu + 1):
                c = -math.cos(math.pi * i / nu)                                                   # 가장자리를 촘촘하게
                x = c * hw[j] * W / 2
                e = math.sqrt(max(0.0, 1 - c * c)) ** 0.6 * min(1.0, (1 - v) / 0.06 + 0.15)
                d = th / 2 * e
                if sg > 0:
                    d += th * 0.42 * math.exp(-(x / (0.07 * W)) ** 2) * e * _ease((1 - v) / 0.25)            # 가운데 잎맥
                    s = abs(x) / (W / 2)
                    ph = (v - 0.42 * s) / 0.2
                    d -= th * 0.20 * math.exp(-((ph - round(ph)) / 0.13) ** 2) * e * _ease((s - 0.10) / 0.15) * _ease((1.0 - abs(c)) / 0.35) * _ease((0.86 - v) / 0.12) * _ease((v - 0.18) / 0.1)   # 옆 잎맥 골
                q = R + (d if sg > 0 else -d) + lean * H * v * v
                a = a0 + x / R
                V.append((q * math.sin(a), q * math.cos(a), z0 + H * v))
    m = nu + 1
    n = m * (nv + 1)
    F = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(nv) for i in range(nu)]
    F += [(n + j * m + i, n + (j + 1) * m + i, n + (j + 1) * m + i + 1, n + j * m + i + 1) for j in range(nv) for i in range(nu)]
    for j in range(nv):
        F += [(j * m, (j + 1) * m, n + (j + 1) * m, n + j * m), (j * m + nu, n + j * m + nu, n + (j + 1) * m + nu, (j + 1) * m + nu)]
    F += [tuple([i for i in range(nu + 1)] + [n + i for i in range(nu, -1, -1)]), tuple([nv * m + i for i in range(nu, -1, -1)] + [n + nv * m + i for i in range(nu + 1)])]
    ob = _mesh(k, V, F, WOOD, rough)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return _paint(_crisp(ob, 75), fn, rough, emit)


def _crown(k, gold=False):
    """나뭇잎 세 장이 솟은 왕관 (폭 5, 높이 4.2)."""
    st = [(0.0, "#dd9a22"), (0.5, "#f7bf3e"), (1.0, "#ffe190")] if gold else [(0.0, "#6f3f24"), (0.5, "#95592f"), (1.0, "#b67743")]
    st2 = [(0.0, "#c98a1e"), (1.0, "#f3b534")] if gold else [(0.0, "#5a321d"), (1.0, "#7c4727")]
    ro, em = (0.28, 0.10) if gold else (0.62, 0.0)
    fn, fn2 = _grain(st, gold), _grain(st2, gold)
    R = 2.28
    pr = [(R - 0.20, 0.12), (R - 0.12, 0.06), (R + 0.10, 0.06), (R + 0.17, 0.12), (R + 0.17, 0.98), (R + 0.10, 1.04), (R - 0.12, 1.04), (R - 0.20, 0.98)]
    _paint(_ring(k, pr, WOOD, sides=128, rough=ro, deg=70), fn, ro, em)
    for z in (0.17, 0.95):                                                                         # 위아래 도톰한 테
        pr = [(R + 0.02 + 0.245 * math.cos(TAU * i / 16), z + 0.17 * math.sin(TAU * i / 16)) for i in range(16)]
        _paint(_ring(k, pr, WOOD, sides=128, rough=ro, deg=80), fn2, ro, em)
    for i in range(16):                                                                            # 띠 가운데 둥근 못
        a = TAU * (i + 0.5) / 16
        k.sphere(1.0, ((R + 0.16) * math.sin(a), (R + 0.16) * math.cos(a), 0.56), GOLD_HI if gold else WOOD_LT, scale=(0.13, 0.13, 0.13), rough=ro, emit=em)
    for a, W, H in ((0.0, 1.95, 3.25), (0.86, 1.6, 2.45), (-0.86, 1.6, 2.45)):
        _crown_leaf(k, R - 0.02, a, W, H, 0.92, 0.27, fn, ro, em)


def kw_crown_big(k):
    """나무 왕관 클로즈업 (밤색, 나뭇잎 세 장, 폭 5, 높이 4.2, 원점 = 바닥 가운데)."""
    _crown(k)


def kw_crown_gold_big(k):
    """같은 모양 금관 (폭 5, 높이 4.2)."""
    _crown(k, True)


# ================================================================== 달력판
def _xmark(r, w, n=5):
    """둥근 끝의 가위표 테두리 하나 (겹친 막대 없음)."""
    O = []
    h = w / 2
    for q in range(4):
        a = TAU * q / 4 + TAU / 8
        d, e = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        for i in range(n + 1):
            b = -math.pi / 2 + math.pi * i / n
            u, v = r - h + h * math.cos(b), h * math.sin(b)
            O.append((d[0] * u + e[0] * v, d[1] * u + e[1] * v))
        a2 = a + TAU / 8
        O.append((h * math.sqrt(2) * math.cos(a2), h * math.sqrt(2) * math.sin(a2)))
    return O


def kw_calendar(k):
    """일주일 달력판 (폭 5.6, 높이 6.9, 칸 7개: 3 + 3 + 마지막 날 하나, 글자 없음, 1 -> 36 하나씩 가위표). 원점 = 아래 가운데."""
    Y._bevel(_plate(k, 5.6, 6.6, 0.4, WOOD, 0, 0, 3.3, 0.35, 0.7), 0.08)                            # 앞면 0.20
    _plate(k, 5.0, 6.0, 0.3, PLUM, 0, 0.12, 3.3, 0.25, 0.8)                                        # 앞면 0.27
    k.cyl(0.17, 0.3, (0, 0.05, 6.72), IRON, rot=(90, 0, 0), sides=32, rough=0.4, bevel=0.05)
    C = [(x, z) for z in (5.1, 3.3) for x in (1.6, 0.0, -1.6)] + [(0.0, 1.5)]                       # 화면 왼쪽부터
    for i, (x, z) in enumerate(C):
        last = i == 6
        w = 4.62 if last else 1.42
        Y._bevel(_plate(k, w, 1.55, 0.2, AMBER_HI if last else CREAM, x, 0.25, z, 0.18, 0.85), 0.03)      # 앞면 0.35
        _plate(k, w - 0.2, 0.26, 0.2, AMBER_DK if last else AMBER, x, 0.30, z + 0.58, 0.12, 0.8)          # 앞면 0.40
        if last:                                                                                 # 마지막 날: 양옆에 작은 등불
            for s in (1, -1):
                _lampmark(k, 0.62, 0.32, PLUM, s * 1.5, z - 0.28, 0.2)
        f = 2 + 5 * i
        p = _pivot(k, "x%d" % i, (x, 0.36, z - 0.14), lambda kk: _prism(kk, _xmark(0.62, 0.26), 0.22, RED, "xz", 0.0, rough=0.6))   # 앞면 0.47
        ks = [(f - 1, 0.0), (f, 0.45), (f + 1, 1.0), (f + 2, 1.16), (f + 3, 0.98), (f + 4, 1.0)]
        _keys(p, "scale", [(1, (0, 0, 0))] * (f > 2) + [(a, (v, v, v)) for a, v in ks], "LINEAR")


# ================================================================== 의자
def kw_chair_big(k):
    """계산대 뒤 작은 나무 의자 클로즈업 (폭 4, 높이 6.4, 자두색 방석, 원점 = 바닥 가운데, 앞 = +y)."""
    Y._bevel(_prism(k, _round_rect(3.9, 3.5, 0.5, 6), 0.36, WOOD_LT, "xy", 2.55, rough=0.65), 0.08)                 # 앉는 판 2.37..2.73
    for sx in (1, -1):
        _tube(k, [(sx * 1.62, 1.38, 0), (sx * 1.5, 1.26, 2.45)], [0.21, 0.25], WOOD, sides=28, rough=0.7)
        _tube(k, [(sx * 1.62, -1.55, 0), (sx * 1.52, -1.38, 2.5), (sx * 1.58, -1.62, 4.3), (sx * 1.62, -1.78, 5.5)], [0.21, 0.25, 0.23, 0.2], WOOD, sides=28, rough=0.7)
        k.sphere(0.27, (sx * 1.62, -1.79, 5.56), WOOD_LT, rough=0.6)
        _tube(k, [(sx * 1.57, 1.32, 1.2), (sx * 1.57, -1.46, 1.2)], 0.13, WOOD_DK, sides=20, rough=0.7)
    _tube(k, [(1.57, 1.33, 1.0), (-1.57, 1.33, 1.0)], 0.13, WOOD_DK, sides=20, rough=0.7)

    def back(kk):
        n = 60                                                                                   # 세 봉우리 등받이 (왕관의 잎 세 장을 떠올리게)
        top = [(1.5 - 3.0 * i / n, 0.5 + 0.62 * math.exp(-((1.5 - 3.0 * i / n) / 0.42) ** 2) + 0.34 * (math.exp(-((0.5 - 3.0 * i / n) / 0.36) ** 2) + math.exp(-((2.5 - 3.0 * i / n) / 0.36) ** 2))) for i in range(n + 1)]
        Y._bevel(_prism(kk, [(-1.5, -0.42), (1.5, -0.42)] + top, 0.26, WOOD_LT, "xz", 0.0, rough=0.65), 0.05)
        _pivot(kk, "mk", (0, 0, 0), lambda q: _lampmark(q, 0.62, 0.13, AMBER, 0, 0.28, 0.1))                                  # 앞면 0.18
    _pivot(k, "back", (0, -1.70, 5.0), back, rot=(7, 0, 0))
    _pivot(k, "slat", (0, -1.52, 3.75), lambda kk: kk.box((3.05, 0.22, 0.5), (0, 0, 0), WOOD_LT, rough=0.65, bevel=0.09), rot=(7, 0, 0))

    def cushion(x, y, z):
        return 1.0
    ob = _polar(k, lambda dx, dy, dz: 1 / ((abs(dx) / 1.72) ** 4 + (abs(dy) / 1.52) ** 4 + (abs(dz) / 0.36) ** 2.6) ** 0.27, PLUM, (0, 0.02, 2.98), 128, 64, rough=0.85)
    _paint(ob, lambda x, y, z: _ramp([(0.0, PLUM_DK), (0.5, PLUM), (1.0, PLUM_LT)], (z - 2.66) / 0.68), rough=0.85)
    k.sphere(1.0, (0, 0.02, 3.33), AMBER, scale=(0.2, 0.2, 0.09), rough=0.6)


# ================================================================== 손 소품
def kw_scanner(k):
    """바코드 스캐너 (손 소품, 자두색 둥근 조개 모양 머리 + 크림 손잡이, 원점 = 손잡이 아래, 머리는 +y 를 봄)."""
    _stube(k, [(0, 0.02, 0), (0, 0.02, 0.1), (0, 0.0, 0.6), (0, 0.0, 1.25), (0, 0.08, 1.6)], [0.17, 0.24, 0.21, 0.22, 0.24], CREAM, sides=28, rough=0.5)
    def head(kk):
        ob = _polar(kk, lambda dx, dy, dz: 1 / ((abs(dx) / 0.38) ** 3 + (abs(dy) / 0.92) ** 4 + (abs(dz) / 0.31) ** 3) ** (1 / 3.2), PLUM, (0, 0, 0), 80, 48, rough=0.4)
        _paint(ob, lambda x, y, z: _ramp([(0.0, PLUM), (1.0, PLUM_LT)], (z + 0.1) / 0.5), rough=0.4)
        kk.box((0.62, 0.2, 0.44), (0, 0.88, 0), IRON, rough=0.5, bevel=0.09)                                    # 앞 테 (앞면 0.98)
        kk.box((0.46, 0.2, 0.17), (0, 0.94, 0), "#ffb545", rough=0.35, emit=0.9, bevel=0.07)                      # 불빛 창 (앞면 1.04)
        kk.sphere(1.0, (0, -0.15, 0.30), AMBER, scale=(0.13, 0.22, 0.08), rough=0.5)
    _pivot(k, "head", (0, 0.34, 1.82), head, rot=(-8, 0, 0))
    k.sphere(1.0, (0, 0.23, 1.30), AMBER_DK, scale=(0.1, 0.09, 0.15), rough=0.5)


def kw_snack(k):
    """과자 봉지 (손 소품, 폭 1.2, 높이 1.6, 원점 = 아래, 색 무늬만)."""
    W, H, n, m = 1.2, 1.6, 48, 48
    V = []
    for sg in (1, -1):
        for j in range(m + 1):
            v = j / m
            e = min(1.0, min(v, 1 - v) / 0.09)
            puff = 0.0 if e < 1 else math.sin(math.pi * (min(v, 1 - v) - 0.09) / 0.82) ** 0.6
            for i in range(n + 1):
                u = -1 + 2 * i / n
                w = W / 2 * (1 - 0.07 * puff)
                V.append((u * w, sg * (0.045 + 0.29 * puff * max(0.0, 1 - u * u) ** 0.62), H * v))
    q, o = n + 1, (n + 1) * (m + 1)
    F = [(j * q + i, j * q + i + 1, (j + 1) * q + i + 1, (j + 1) * q + i) for j in range(m) for i in range(n)]
    F += [(o + j * q + i, o + (j + 1) * q + i, o + (j + 1) * q + i + 1, o + j * q + i + 1) for j in range(m) for i in range(n)]
    F += [(j * q, (j + 1) * q, o + (j + 1) * q, o + j * q) for j in range(m)] + [(j * q + n, o + j * q + n, o + (j + 1) * q + n, (j + 1) * q + n) for j in range(m)]
    F += [(i, o + i, o + i + 1, i + 1) for i in range(n)] + [(m * q + i, m * q + i + 1, o + m * q + i + 1, o + m * q + i) for i in range(n)]
    ob = _mesh(k, V, F, AMBER, 0.45)

    def fn(x, y, z):
        v = z / H
        d = math.hypot(x / 0.36, (z - 0.80) / 0.40)
        if v < 0.09 or v > 0.91:
            return _ramp([(0, PLUM_DK), (1, PLUM_DK)], 0)
        return _ramp([(0.92, "#fff0d2"), (1.06, "#e98a3a")], d)
    _paint(ob, fn, rough=0.45)
    k.sphere(1.0, (0, 0.33, 0.80), PLUM, scale=(0.2, 0.06, 0.2), rough=0.5)


def kw_basket(k):
    """장바구니 (손 소품, 폭 1.9, 손잡이까지 높이 2, 원점 = 바닥, 손잡이를 쥠)."""
    def loop(w, d, r, z, n=6):
        return [(x, y, z) for x, y in _round_rect(w, d, r, n)]
    prof = [(1.5, 1.0, 0.0), (1.56, 1.06, 0.05), (1.84, 1.26, 0.92), (1.84, 1.26, 0.96), (1.72, 1.14, 0.96), (1.46, 0.94, 0.12)]          # 바깥 -> 위 -> 안
    V, F = [], []
    m = len(_round_rect(1, 1, 0.2, 6))
    for w, d, z in prof:
        V += loop(w, d, 0.24, z)
    for j in range(len(prof) - 1):
        F += [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for i in range(m)]
    F += [tuple(range(m - 1, -1, -1)), tuple((len(prof) - 1) * m + i for i in range(m))]
    _crisp(_mesh(k, V, F, PLUM, 0.55), 40)
    V, F = [], []
    pr = [(1.80, 1.22, 0.86), (1.94, 1.36, 0.86), (1.98, 1.40, 0.92), (1.98, 1.40, 1.0), (1.92, 1.34, 1.05), (1.74, 1.16, 1.05), (1.68, 1.10, 1.0), (1.68, 1.10, 0.92)]
    for w, d, z in pr:
        V += loop(w, d, 0.26, z)
    n = len(pr)
    F = [(j * m + i, j * m + (i + 1) % m, ((j + 1) % n) * m + (i + 1) % m, ((j + 1) % n) * m + i) for j in range(n) for i in range(m)]
    _crisp(_mesh(k, V, F, AMBER, 0.5), 60)
    for s in (1, -1):                                                                            # 옆면 도톰한 세로 띠
        for x in (0.5, 0.0, -0.5):
            _tube(k, [(x * 0.92, s * 0.52, 0.14), (x, s * 0.6, 0.84)], 0.07, PLUM_LT, sides=16, rough=0.55)
    H = [(0.88 * math.cos(math.pi * i / 24), 0, 1.0 + 0.98 * math.sin(math.pi * i / 24) ** 0.8) for i in range(25)]
    _tube(k, H, 0.075, CREAM, sides=18, rough=0.5, up=(0, 1, 0))
    for s in (1, -1):
        k.sphere(0.13, (s * 0.9, 0, 0.99), AMBER_DK, rough=0.5)


def kw_bowl(k):
    """김 나는 흰밥 그릇 (손 소품, 지름 1.45, 원점 = 바닥, 김 48 반복)."""
    Y._bowl(k, 0.7, 0.72, PLUM, AMBER)
    ob = _polar(k, lambda dx, dy, dz: (1 + 0.035 * Y._noise(6 * dx, 6 * dy, 6 * dz)) / math.sqrt((dx / 0.6) ** 2 + (dy / 0.6) ** 2 + (dz / 0.42) ** 2), "#fffaf0", (0, 0, 0.62), 80, 40, rough=0.8)
    r = random.Random(4)
    for i in range(16):
        a, b = 2.4 * i, 0.25 + 0.95 * (i / 16.0)
        x, y, z = 0.6 * math.sin(b) * math.cos(a), 0.6 * math.sin(b) * math.sin(a), 0.62 + 0.42 * math.cos(b)
        _pivot(k, "grain", (x, y, z), lambda kk: kk.sphere(1.0, (0, 0, 0), WHITE, scale=(0.075, 0.045, 0.04), rough=0.7), rot=(0, math.degrees(b) * 0.0, r.uniform(0, 180)))
    _steam(k, ((0.2, 0, 0.0), (-0.22, 0.05, 0.36), (0.02, -0.05, 0.7)), 1.08, 0.95, 0.13)


def kw_ladle_wood(k):
    """나무 주걱 (손 소품, 길이 2.4, 원점 = 자루 끝, 넓적한 쪽이 위, 앞 +y)."""
    n, m = 32, 72
    prof = _curve([(0.0, 0.05), (0.02, 0.13), (0.3, 0.12), (0.8, 0.105), (1.25, 0.12), (1.5, 0.24), (1.75, 0.37), (2.0, 0.39), (2.2, 0.34), (2.34, 0.2), (2.4, 0.03)], 8)
    V, F = [], []
    for z, w in prof:
        t = 0.105 if z < 1.2 else 0.105 - 0.045 * _ease((z - 1.2) / 0.5)
        t = min(t, w)
        for i in range(n):
            a = TAU * i / n
            V.append((w * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), t * math.sin(a) + 0.10 * _ease((z - 1.3) / 1.1), max(0.0, z)))
    M = len(prof)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(M - 1) for i in range(n)]
    F += [tuple(range(n - 1, -1, -1)), tuple((M - 1) * n + i for i in range(n))]
    ob = _mesh(k, V, F, WOOD_LT, 0.65)
    _paint(ob, lambda x, y, z: _ramp([(0.0, "#a8683a"), (1.0, "#cf9560")], 0.5 + 0.35 * math.sin(6 * x + 1.2 * z)), rough=0.65)


# ------------------------------------------------------------------ 목록
NAMES = ("kw_bun kw_envelope kw_bun_big kw_switch_big kw_switch_off kw_switch_on kw_lamp_big kw_lamp_out kw_lamp_light kw_crown_big kw_crown_gold_big "
         "kw_pay_big kw_calendar kw_chair_big kw_lamp kw_scanner kw_snack kw_basket kw_bowl kw_ladle_wood").split()
_NS_PART = ("steam", "flame")                                 # 김·불꽃은 그림자를 안 만듦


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
    "kw_bun": dict(size=(1.3, 1.3, 0.95), hand=True, grip=(0.0, 0.49, -0.98), hold_rot=_R90),
    "kw_envelope": dict(size=(1.5, 0.3, 1.0), hand=True, grip=(0.0, 0.42, -0.76), hold_rot=_R90),
    "kw_lamp": dict(size=(1.1, 1.1, 1.46), hand=True, grip=(0.0, -1.84, -0.70), hold_rot=_R90),
    "kw_scanner": dict(size=(0.92, 1.4, 2.25), hand=True, grip=(0.0, -0.85, -0.68), hold_rot=_R90),
    "kw_snack": dict(size=(1.2, 0.7, 1.6), hand=True, grip=(0.0, 0.46, -0.76), hold_rot=_R90),
    "kw_basket": dict(size=(2.0, 1.4, 2.05), hand=True, grip=(0.0, -1.95, -0.70), hold_rot=_R90),
    "kw_bowl": dict(size=(1.45, 1.45, 1.04), hand=True, grip=(0.0, 0.50, -0.95), hold_rot=_R90),
    "kw_ladle_wood": dict(size=(0.8, 0.4, 2.4), hand=True, grip=(0.0, -0.75, -0.70), hold_rot=_R90),
    "kw_bun_big": dict(size=(5.6, 5.6, 4.0)), "kw_pay_big": dict(size=(5.0, 3.6, 3.6)),
    "kw_switch_big": dict(size=(4.0, 1.1, 5.4)), "kw_switch_off": dict(size=(4.0, 1.1, 5.4)), "kw_switch_on": dict(size=(4.0, 1.1, 5.4)),
    "kw_lamp_big": dict(size=(4.1, 4.1, 5.4)), "kw_lamp_out": dict(size=(4.1, 4.1, 5.4)), "kw_lamp_light": dict(size=(4.1, 4.1, 5.4)),
    "kw_crown_big": dict(size=(5.1, 5.3, 4.2)), "kw_crown_gold_big": dict(size=(5.1, 5.3, 4.2)),
    "kw_calendar": dict(size=(5.6, 0.8, 6.9)), "kw_chair_big": dict(size=(4.0, 3.9, 6.4)),
}
