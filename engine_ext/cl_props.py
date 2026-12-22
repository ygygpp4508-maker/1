# -*- coding: utf-8 -*-
"""22편 "모두가 비웃은 내 스킬은 '청소', 그런데 보스가 얼룩이었다" 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널. 실제 게임·애니·웹툰의 인물·로고·UI·몬스터 디자인을 닮지 않은 창작 소품. 글씨는 Black Han Sans (OFL).

hp_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (cl_props_install.py).
먹물 모양은 cl_ink.py (이음매 없는 한 덩어리 메시). 바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5.
앞에서 보면 +x 가 화면 왼쪽. "왼쪽부터 닦임" = 화면 왼쪽(+x)부터. 보스의 오른팔 = +x (화면 왼쪽).
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay 또는 shift_keys(root, n).

반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 띄움. 가는 선·촘촘한 무늬·반투명 재질 없음. 사라짐은 크기 0.
"""
import math
import random

import numpy as np

import cl_ink as K
import game_props as G
import tw_props as T

_tube, _prism, _plate, _group, _round_rect, _lathe = G._tube, G._prism, G._plate, G._group, G._round_rect, G._lathe
_keys, _pivot, _gem = T._keys, T._pivot, T._gem
shift_keys = T.shift_keys
ss = K.ss

# ------------------------------------------------------------------ 색
INK = "#1a1030"
VIOLET = "#8a4dff"
VIOLET_DK = "#4a2390"
VIOLET_LT = "#b58cff"
WATER = "#86dcff"
WATER_LT = "#d8f6ff"
WHITE = "#ffffff"
GOLD = "#ffbf2e"
GOLD_HI = "#fff0a8"
GOLD_DK = "#c8861a"
WOOD = "#d9a566"
WOOD_DK = "#9a6a38"
STEEL = "#b9c3cf"
BLUE = "#3f8cf0"
BLUE_DK = "#2a62b8"
MINT = "#7fe0cf"
YEL = "#ffd83a"
GREEN = "#8dea5a"
GREEN_LT = "#d4ffb0"
FIRE_O = "#ff7a1e"
FIRE_R = "#ef3f1c"
FIRE_Y = "#ffe06a"
ICE = "#8fdcff"
ICE_LT = "#e2f8ff"
PANEL = "#1b2136"


def _mats():
    import proplib
    return [K.ink_mat(), proplib._m("#ffffff", 0.4, 3.2), proplib._m("#0c0616", 0.6, 0.0), proplib._m("#ffffff", 0.3, 6.0)]


def _star(k, R, th, color, loc=(0, 0, 0), n=4, inner=0.34, emit=3.0, rot=90.0):
    """굵은 별 (정면 +y, 가운데가 도톰한 입체)."""
    pts = G._star_pts(0, 0, R, R * inner, n=n, rot=rot)
    N = len(pts)
    V = [(x, 0.0, z) for x, z in pts] + [(0, th / 2, 0), (0, -th / 2, 0)]
    F = []
    for i in range(N):
        j = (i + 1) % N
        F += [(i, j, N), (j, i, N + 1)]
    ob = G._mesh(k, V, F, color, 0.4, emit, smooth=False)
    ob.location = loc
    return ob


# ================================================================== 청소 도구
def mop(k):
    """대걸레 (손 소품, 길이 5): 원점 = 오른손 쥐는 자리, 걸레 끝 +y 3.4, 자루 뒤 끝 -y 1.6 (왼손은 -y 1.0 근처)."""
    k.cyl(0.1, 4.2, (0, 0.5, 0), WOOD, rot=(90, 0, 0), sides=18, rough=0.6)
    k.sphere(0.14, (0, -1.6, 0), BLUE, rough=0.4)
    k.torus(0.115, 0.05, (0, -1.25, 0), BLUE, rot=(90, 0, 0), seg=20, ring=8, rough=0.4)
    k.cyl(0.2, 0.5, (0, 2.45, 0), BLUE, rot=(90, 0, 0), r2=0.15, sides=20, rough=0.4)           # 이음쇠
    k.box((1.3, 0.3, 0.42), (0, 2.75, 0), BLUE, rough=0.4, bevel=0.1)                            # 걸레 물림쇠
    cols = ("#f6f9ff", "#dcebfb")
    for i in range(7):                                                                          # 굵은 실 가닥 (앞뒤 두 줄)
        x = (i - 3) * 0.2
        for s in (-1, 1):
            y = 3.42 - 0.05 * abs(i - 3) + (0.05 if s > 0 else 0)
            _tube(k, [(x * 0.92, 2.8, s * 0.07), (x * 1.12, 3.0, s * 0.2), (x * 1.35, 3.22, s * 0.24), (x * 1.42, y, s * 0.19)],
                  [0.12, 0.145, 0.15, 0.09], cols[(i + (s > 0)) % 2], sides=10, rough=0.95)


def bucket(k):
    """파란 양동이 (지름 1.7, 높이 1.5): 물이 담김, 손잡이."""
    _lathe(k, [(0.0, 0.02), (0.6, 0.02), (0.82, 1.4), (0.9, 1.42), (0.9, 1.54), (0.74, 1.54), (0.56, 0.2), (0.0, 0.2)], BLUE,
           sides=36, rough=0.35)
    k.sphere(0.72, (0, 0, 1.22), WATER, scale=(1, 1, 0.1), rough=0.1, emit=0.4)
    k.torus(0.76, 0.06, (0, 0, 0.95), BLUE_DK, seg=36, ring=8, rough=0.4)
    for s in (-1, 1):
        k.sphere(0.13, (s * 0.9, 0, 1.3), STEEL, rough=0.3)
    _tube(k, [(0.95 * math.cos(a), -0.75 * math.sin(a), 1.3 + 0.55 * math.sin(a)) for a in np.linspace(0, math.pi, 13)], 0.05,
          STEEL, sides=8, rough=0.3)


def broom(k):
    """빗자루 (손 소품, 길이 4.6): 원점 = 쥐는 자리, 솔 끝 +y 3.0."""
    k.cyl(0.09, 3.4, (0, 0.1, 0), WOOD_DK, rot=(90, 0, 0), sides=16, rough=0.7)
    k.sphere(0.12, (0, -1.6, 0), "#e2574c", rough=0.5)
    k.cyl(0.2, 0.4, (0, 1.85, 0), "#e2574c", rot=(-90, 0, 0), r2=0.3, sides=20, rough=0.5)
    for i in range(6):
        x = (i - 2.5) * 0.2
        _tube(k, [(x * 0.7, 1.95, 0), (x * 1.3, 2.5, 0), (x * 1.75, 3.0 - abs(i - 2.5) * 0.04, 0)], [0.13, 0.19, 0.17],
              ("#f0c45c", "#e0ae40")[i % 2], sides=10, rough=0.9)
    _tube(k, [(-0.5, 2.24, 0), (0, 2.24, 0), (0.5, 2.24, 0)], [0.2, 0.26, 0.2], "#e2574c", sides=12, rough=0.6)


def spray(k):
    """분무기 (손 소품): 하늘색 통 + 노란 방아쇠 머리 (분사구 +y)."""
    _lathe(k, [(0.0, -0.75), (0.3, -0.75), (0.36, -0.68), (0.36, -0.1), (0.16, 0.18), (0.13, 0.3), (0.0, 0.3)], "#8fd8f7",
           sides=28, rough=0.25)
    k.torus(0.365, 0.07, (0, 0, -0.42), WHITE, seg=32, ring=8, rough=0.5)
    k.cyl(0.17, 0.16, (0, 0, 0.34), YEL, sides=20, rough=0.4)
    k.box((0.24, 0.72, 0.26), (0, 0.14, 0.52), YEL, rough=0.4, bevel=0.07)
    k.cyl(0.08, 0.16, (0, 0.55, 0.54), "#e2574c", rot=(90, 0, 0), sides=14, rough=0.4)
    _tube(k, [(0, 0.3, 0.42), (0, 0.38, 0.2), (0, 0.3, 0.04)], [0.07, 0.07, 0.05], "#e2574c", sides=10, rough=0.4)


def toilet_brush(k):
    """변기 솔 (손 소품, 길이 2.6): 원점 = 쥐는 자리, 솔 +y."""
    k.cyl(0.09, 1.9, (0, 0.35, 0), "#ff8fb8", rot=(90, 0, 0), sides=16, rough=0.4)
    k.sphere(0.15, (0, -0.65, 0), "#ff8fb8", rough=0.4)
    k.sphere(0.36, (0, 1.55, 0), "#f4f8ff", scale=(1, 1.25, 1), rough=0.9)
    for i in range(3):                                                                      # 굵은 솔 마디
        k.torus((0.3, 0.36, 0.28)[i], 0.11, (0, 1.3 + i * 0.25, 0), "#dfeaf8", rot=(90, 0, 0), seg=20, ring=8, rough=0.95)


# ================================================================== 바닥 얼룩
def _wob(seed, n=5, amp=0.12):
    r = random.Random(seed)
    w = [(m, amp * r.uniform(0.5, 1.0) / (m ** 0.45), r.uniform(0, 6.28)) for m in range(2, 2 + n)]
    return lambda a: 1 + sum(q * np.sin(m * a + p) for m, q, p in w)


def _blob(R, wob, c=(0, 0), h=0.11, seg=96, rimw=0.3, water=0.0, edge=None, light=0.0):
    """납작하고 도톰한 얼룩 (V, F, 0, A). R 반지름, wob(각도) 테두리 모양. 가장자리는 둥글게 바닥 밑으로 내려감.
    edge: 화면 왼쪽(+x)부터 닦이는 경계 x (이보다 큰 쪽은 지워짐)."""
    a = np.arange(seg) * 2 * math.pi / seg
    r = R * wob(a)
    rimw = min(rimw, R * 0.3)
    e = min(0.16, R * 0.25)
    ins = [(None, 0.72)] + [(d, z) for d, z in ((rimw + 0.25 * R, 0.8), (rimw + 0.05, 0.86), (rimw * 0.8, 0.94), (e * 1.1, 1.0), (e * 0.5, 0.86),
                                              (e * 0.15, 0.45), (0.0, -0.25))]
    V, A = [np.array([[c[0], c[1], h * 0.76]])], [np.zeros((1, 3))]
    fr = [0.3, 0.55]
    rings = [(f * (r - rimw - 0.25 * R), 0.77) for f in fr] + [(np.maximum(r - d, 0.02), z) for d, z in ins[1:]]
    for rr, z in rings:
        V.append(np.stack([c[0] + rr * np.cos(a), c[1] + rr * np.sin(a), np.full(seg, h * z)], 1))
        q = np.zeros((seg, 3))
        q[:, 0] = 1 - ss(r - rr, rimw * 0.55, rimw * 1.15)
        A.append(q)
    V, A = np.concatenate(V), np.concatenate(A)
    A[:, 1], A[:, 2] = water, light
    A[:, 0] *= (1 - water)
    F = [(0, 1 + i, 1 + (i + 1) % seg, 0) for i in range(seg)]
    F = [(1 + i, 1 + (i + 1) % seg, 0, 0) for i in range(seg)]
    for j in range(len(rings) - 1):
        for i in range(seg):
            i2 = (i + 1) % seg
            F.append((1 + j * seg + i, 1 + (j + 1) * seg + i, 1 + (j + 1) * seg + i2, 1 + j * seg + i2))
    F = np.asarray(F)
    # 가운데 삼각형은 점 셋을 하나 겹쳐 쓰지 않도록 가운데 점을 따로 둠
    V2 = [V]
    A2 = [A]
    base = len(V)
    cen = np.repeat(V[:1], seg, 0)
    V2.append(cen)
    A2.append(np.repeat(A[:1], seg, 0))
    F[:seg, 2] = base + (np.arange(seg) + 1) % seg
    F[:seg, 3] = base + np.arange(seg)
    V, A = np.concatenate(V2), np.concatenate(A2)
    if edge is not None:
        x = V[:, 0]
        ex = edge + 0.22 * np.sin(V[:, 1] * 1.7 + 1.0)
        near = ss(ex - x, 0.0, 0.3)
        V[:, 0] = np.minimum(x, ex)
        V[:, 2] = np.where(near < 1, V[:, 2] * (0.0 + near) - 0.04 * (1 - near), V[:, 2])
        A[:, 0] = np.maximum(A[:, 0], (1 - ss(ex - x, 0.3, 0.7)))
        if (x > ex).all():
            V[:, 2] = -0.5
    return V, F, 0, A


_SAT = ((1.18, 0.6, 0.34), (1.24, 2.5, 0.26), (1.2, 4.4, 0.4), (1.3, 5.4, 0.2))          # 얼룩 둘레에 튄 작은 방울 (거리, 각도, 크기)


def _puddle(R, seed, sat=True, **kw):
    w = _wob(seed)
    p = [_blob(R / 1.12, w, **kw)]
    if sat:
        for i, (d, a, s) in enumerate(_SAT):
            r = R * d
            p.append(_blob(s * R * 0.33, _wob(seed + i + 9, 3, 0.08), (r * math.cos(a), r * math.sin(a)), seg=32, h=0.09,
                           **{q: v for q, v in kw.items() if q not in ("h", "seg")}))
    return K.join(p)


def ink_puddle(k):
    """먹물 얼룩 (지름 6, 윗면 z 0.08~0.11): 윤기 있는 먹색 + 보랏빛 테 + 둘레 방울."""
    K.mesh_ob(k, [_puddle(3.0, 3)], _mats(), "ink_puddle")


def ink_puddle_small(k):
    """작은 먹물 얼룩 (지름 2.5)."""
    K.mesh_ob(k, [_puddle(1.25, 8)], _mats(), "ink_puddle_small")


def ink_spread(k):
    """먹물이 번짐 (1->48프레임, 지름 1->14)."""
    fr = []
    w0, w1 = _wob(21, 6, 0.16), _wob(33, 7, 0.2)
    for i in range(48):
        t = i / 47
        e = 1 - (1 - t) ** 1.8
        R = 0.5 + 5.9 * e
        fr.append(K.join([_blob(R, lambda a, t=t: 1 + (w0(a) - 1) * (1 - t) + (w1(a) - 1) * t, h=0.12, seg=128)]))
    K.flip(k, fr, _mats(), "ink_spread")


def ink_wipe(k):
    """지름 6 얼룩이 1->16프레임에 화면 왼쪽(+x)부터 닦여 사라짐 (모양은 ink_puddle 과 같음)."""
    fr = [_puddle(3.0, 3)] + [_puddle(3.0, 3, edge=4.4 - 8.8 * i / 15) for i in range(1, 16)]
    K.flip(k, fr, _mats(), "ink_wipe")


def ink_footprint(k):
    """보스의 큰 발자국 (지름 7, 발끝 +y): 번진 얼룩 모양 발바닥 + 발가락 자국 넷 + 튄 방울."""
    w = _wob(5, 5, 0.09)
    p = [_blob(2.0, lambda a: w(a) * (1 + 0.22 * np.cos(2 * (a - math.pi / 2)) + 0.1 * np.sin(a)), (0, -0.75), h=0.12)]
    for i, (x, y, r) in enumerate(((-2.0, 1.75, 0.62), (-0.75, 2.5, 0.72), (0.75, 2.5, 0.72), (2.0, 1.75, 0.62))):
        p.append(_blob(r, _wob(40 + i, 3, 0.07), (x, y), seg=48))
    for i, (x, y, r) in enumerate(((2.95, 0.2, 0.26), (-2.9, -0.9, 0.32), (2.5, -2.4, 0.22), (-2.95, 0.6, 0.2))):
        p.append(_blob(r, _wob(60 + i, 3, 0.06), (x, y), seg=32, h=0.09))
    K.mesh_ob(k, [K.join(p)], _mats(), "ink_footprint")


def clean_shine(k):
    """닦인 자리: 밝고 깨끗한 원 (지름 5.4) + 굵은 반짝 별 4개 (24프레임 주기로 번갈아 커졌다 작아짐)."""
    K.mesh_ob(k, [K.join([_blob(2.6, _wob(2, 3, 0.02), water=1.0, light=0.02, h=0.1)])], _mats(), "clean_disc")
    for i, (x, y, z, s) in enumerate(((1.6, 0.7, 1.3, 0.75), (-1.5, 0.3, 1.9, 0.9), (0.3, 1.3, 0.85, 0.6), (-0.3, -0.9, 2.6, 0.65))):
        p = _pivot(k, "shine_%d" % i, (x, y, z), lambda kk, s=s: _star(kk, s, 0.34, (WHITE, "#ffe36a")[i % 2], emit=1.3))
        q = []
        for j in range(13):
            v = 0.72 + 0.28 * math.sin(2 * math.pi * (j / 12 + i / 4))
            q.append((1 + 2 * j, (v, v, v)))
        _keys(p, "scale", q, "LINEAR", cyc=True)


# ================================================================== 먹물왕 (키 16)
CORE_Z = 9.3
HEAD = np.array((0.0, 0.35, 12.5))
SH = {1: np.array((3.3, 0.0, 10.4)), -1: np.array((-3.3, 0.0, 10.4))}                 # 어깨 (+1 = 보스의 오른쪽 = 화면 왼쪽)
IDLE_ARM = {s: [SH[s], np.array((s * 5.2, 0.3, 7.7)), np.array((s * 5.5, 1.2, 4.9))] for s in (1, -1)}


def _rot(p, c, ax, deg):
    a = math.radians(deg)
    q = np.asarray(p, float) - c
    i, j = [(1, 2), (2, 0), (0, 1)][ax]
    r = q.copy()
    r[..., i] = q[..., i] * math.cos(a) - q[..., j] * math.sin(a)
    r[..., j] = q[..., i] * math.sin(a) + q[..., j] * math.cos(a)
    return r + c


def _king(arms=(1.0, 1.0), pts=None, fist=(1.0, 1.0), legs=(1, 1), lean=0.0, tilt=0.0, base=5.4, core=False, eye=1.0, mouth=1.0,
          drip=1.0, fr=1.9, dz=0.0, stump=1.0):
    """먹물왕 부품 목록. arms = (오른팔, 왼팔) 길이 비율 0..1, pts = 팔 관절 바꾸기 {1:[어깨,팔꿈치,주먹]},
    fist = 주먹 크기 비율, lean 앞으로 숙임(도), tilt 옆으로 기움(도), base 발밑 웅덩이 반지름."""
    waist = np.array((0, 0, 5.0))
    foot = np.array((2.2, 0, 0.0))

    def U(p):                                                                      # 상체 점: 숙임 + 기움
        p = _rot(p, waist, 0, -lean) if lean else np.asarray(p, float)
        return Lw(p)

    def Lw(p):
        p = _rot(p, foot, 1, tilt) if tilt else np.asarray(p, float)
        return p + np.array((0, 0, dz))
    P = []
    # 다리 + 발 (오른쪽 +x, 왼쪽 -x)
    for s, on in ((1, legs[0]), (-1, legs[1])):
        if on:
            P += [("cap", Lw((s * 1.7, 0, 4.8)), Lw((s * 2.2, 0.25, 1.3)), 1.75, 1.35, 1.0),
                  ("ell", Lw((s * 2.3, 0.6, 0.6)), (1.75, 2.1, 1.0), 1.0)]
        else:
            P.append(("ell", Lw((s * 1.7, 0, 4.7)), (1.5, 1.6, 1.3), 1.2))
    P += [("ell", Lw((0, 0.1, 6.0)), (3.35, 2.75, 2.7), 1.4),                         # 배
          ("ell", U((0, 0.05, 9.0)), (3.7, 2.7, 2.7), 1.8),                             # 가슴
          ("ell", U(HEAD), (2.55, 2.3, 2.1), 1.3)]                                     # 머리
    n_body = len(P)
    # 팔
    for i, s in enumerate((1, -1)):
        g = arms[i]
        sh, el, ha = (pts or {}).get(s, IDLE_ARM[s])
        far = pts is not None and s in pts
        if g <= 0.001:
            P.append(("ell", U(sh - np.array((s * 0.5, 0, 0.1))), (1.3 * stump, 1.35 * stump, 1.35 * stump), 1.0))
            continue
        ends = [np.asarray(p, float) if far else U(p) for p in (sh, el, ha)]
        if far:
            ends[0] = U(sh)
        l1, l2 = np.linalg.norm(ends[1] - ends[0]), np.linalg.norm(ends[2] - ends[1])
        L = g * (l1 + l2)
        P.append(("ell", ends[0], (1.5, 1.45, 1.45), 1.0))
        a = ends[0] + (ends[1] - ends[0]) * min(1, L / l1)
        P.append(("cap", ends[0], a, 1.35, 1.35 - 0.2 * min(1, L / l1), 0.9))
        tip = a
        if L > l1:
            tip = a + (ends[2] - a) * (L - l1) / l2
            P.append(("cap", a, tip, 1.15, 1.2, 0.9))
        f = fist[i]
        if f > 0.01:
            rr = (1.15 + (fr - 1.15) * ss(np.float64(g), 0.5, 1.0)) if g < 1 else 1.15 + (fr - 1.15) * min(1.0, f)
            P.append(("ell", tip, (rr, rr, rr * 0.95), 0.8))
        if g >= 0.999 and f > 0.5 and not far and drip > 0:                             # 팔에서 흘러내리는 먹물 줄기
            for (dx, dy, L_) in ((0.9 * s, 0.1, 2.6), (-0.6 * s, 0.5, 3.0)):
                q = tip + np.array((dx, dy, 0))
                P.append(("cap", q, q + np.array((0, 0, -L_ * drip)), 0.6, 0.3, 0.6))
            e = ends[1] + np.array((0.4 * s, 0, 0))
            P.append(("cap", e, e + np.array((0, 0, -2.2 * drip)), 0.6, 0.27, 0.6))
    # 몸통에서 흘러내리는 줄기
    if drip > 0:
        for (x, y, z, L_, r) in ((-1.3, 2.35, 7.2, 2.2, 0.5), (1.5, 2.2, 6.6, 2.0, 0.45), (-2.9, 1.0, 6.4, 2.1, 0.5), (2.9, 0.9, 6.5, 2.3, 0.5)):
            q = Lw((x, y, z))
            P.append(("cap", q, q + np.array((0, 0, -L_ * drip)), r, r * 0.62, 0.7))
        for (x, y, L_) in ((1.55, 1.3, 1.5), (-1.7, 1.1, 1.2)):                         # 턱 옆
            q = U((x, y, 11.6))
            P.append(("cap", q, q + np.array((0, 0, -L_ * drip)), 0.55, 0.3, 0.6))
    # 왕관: 굵은 물방울 뿔 일곱
    crown = []
    for i in range(7):
        a = 2 * math.pi * (i + 0.5) / 7 + math.pi / 2 + math.pi / 7
        big = 1.0 if i % 2 == 0 else 0.8
        b0 = U((1.45 * math.cos(a), 0.3 + 1.35 * math.sin(a), 13.9))
        b1 = U((1.95 * math.cos(a), 0.3 + 1.8 * math.sin(a), 14.1 + 1.35 * big))
        crown.append(("cap", b0, b1, 0.52, 0.2, 0.35))
        crown.append(("ell", b1, (0.3, 0.3, 0.3), 0.2))
    # 발밑 웅덩이
    if base > 0:
        P.append(("ell", (0, 0, 0.0), (base, base * 0.82, 0.5), 0.9))
        for i in range(5):
            a = 0.5 + i * 1.3
            P.append(("ell", (base * 0.88 * math.cos(a), base * 0.72 * math.sin(a), 0), (1.3, 1.1, 0.36), 0.9))
    feats = []
    hc = U(HEAD)
    R_ = lambda d: U(HEAD + np.asarray(d, float)) - hc                                 # noqa: E731
    if eye > 0.01:
        for s in (-1, 1):
            feats.append((1, hc, R_((s * 0.42, 1.0, 0.12)), (0.5 * eye, 0.2, 0.66 * eye), s * 16.0))
    if mouth > 0.01:
        feats.append((2, hc, R_((0.0, 1.0, -0.5)), (1.15 * mouth, 0.2, 0.72 * mouth), 0.0))
    if core:
        c = U((0, 0, CORE_Z))
        feats.append((3, c, R_((0, 1, 0)), (0.45, 0.2, 0.45), 0.0))
    return dict(prims=P + crown, n_crown=len(crown), n_body=n_body, feats=feats, core=core, U=U)


def _king_mesh(kg, cell=0.24, warp=None, extra=None, attr=None, hi=17.4):
    """부품 목록 -> 메시. warp(P) -> (P', 두께 배율): 좌표를 거꾸로 돌려 모양을 녹이거나 숨김."""
    prims = kg["prims"]
    crown = prims[len(prims) - kg["n_crown"]:] if False else [p for p in prims if p[-1] in (0.35, 0.2)]

    def fn(P):
        if warp is None:
            d = field_(P)
        else:
            Q, m = warp(P)
            d = field_(Q) * m
        return d if extra is None else extra(P, d)

    def field_(P):
        return K.field(prims, P)
    pts = np.array([c for p in prims for c in ((p[1], p[2]) if p[0] == "cap" else (np.asarray(p[1]) - p[2], np.asarray(p[1]) + p[2]))])
    lo, up = pts.min(0) - 1.6, pts.max(0) + 1.6
    lo[2] = -0.36
    if warp is not None:
        lo[:2] = np.minimum(lo[:2], -9.5)
        up[:2] = np.maximum(up[:2], 9.5)
        up[2] = min(up[2], hi)
    V, F = K.nets(fn, lo, up, cell)
    A = np.zeros((len(V), 3), np.float32)
    Q = V if warp is None else warp(V)[0]
    cd = K.field(crown, Q)
    A[:, 0] = 0.85 * (1 - ss(cd, 0.05, 0.45)) * ss(Q[:, 2], 6, 9)
    if warp is None:
        A[:, 0] = np.maximum(A[:, 0], 0.55 * (1 - ss(V[:, 2], 0.05, 0.42)))              # 바닥 닿는 곳 보랏빛 테
    if kg["core"]:
        c = kg["U"]((0, 2.7, CORE_Z))
        A[:, 0] = np.maximum(A[:, 0], 0.9 * (1 - ss(np.linalg.norm(V - c, axis=1), 0.6, 1.3)))
    if attr is not None:
        attr(V, A)
    parts = [(V, F, 0, A)]
    for (m, c, d, r, roll) in kg["feats"]:                                                    # 눈·입·점: 가운데에서 바깥으로 나가 표면을 찾음
        d = np.asarray(d, float) / np.linalg.norm(d)
        ts = np.arange(0.5, 5.0, 0.04)
        L = K.field(prims, (c + ts[:, None] * d).astype(np.float32))
        hit = np.argmax(L > 0)
        p = c + ts[hit] * d
        h = 0.1
        n = np.array([float(K.field(prims, (p + h * e)[None].astype(np.float32))[0] - K.field(prims, (p - h * e)[None].astype(np.float32))[0])
                      for e in np.eye(3)])
        n = n / np.linalg.norm(n) * 0.6 + d * 0.4
        v, f = K.ellipsoid(p, r, n, roll=roll)
        parts.append((v, f, m, None))
        if m == 2:                                                                      # 입 둘레가 보랏빛으로 빛남
            x_ = np.linalg.norm((V - p) / np.array((r[0], 1.2, r[2])), axis=1)
            A[:, 0] = np.maximum(A[:, 0], 0.95 * (1 - ss(x_, 1.1, 1.5)))
    return K.join(parts)


def _king_disp(V, i):
    """숨쉬기: i 0 = 가슴이 부풀고 팔·머리가 살짝 오르내림, i 1 = 좌우로 천천히 흔들림."""
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    D = np.zeros_like(V)
    up = ss(z, 2.5, 9.0)
    arm = ss(np.abs(x), 3.2, 5.0) * ss(z, 0.6, 2.0) * (1 - ss(z, 10.0, 11.5))
    if i == 0:
        ch = np.exp(-((z - 8.6) / 2.6) ** 2) * (1 - arm)
        D[:, 0] = 0.035 * x * ch + 0.22 * np.sign(x) * arm
        D[:, 1] = 0.05 * y * ch + 0.045 * (10.4 - z) * arm
        D[:, 2] = 0.2 * up
    else:
        D[:, 0] = 0.22 * up
        D[:, 1] = 0.04 * (10.4 - z) * arm * np.sign(x)
        D[:, 2] = 0.03 * x * up * (1 - arm)
    return D


def _DEPS():
    return (_king, _king_mesh, _punch_pose, _refill_end, _rot, ss)


def _king_idle(k, key, **kw):
    m = K.cached("idle_" + key + repr(sorted(kw.items(), key=str)), lambda: [_king_mesh(_king(**kw))], _DEPS())
    ob = K.mesh_ob(k, m, _mats(), "ink_king_body")
    K.sway(ob, _king_disp)
    return ob


def _drops(k, spots, P=48, col=INK):
    """줄기 끝에서 먹물 방울이 맺혀 떨어짐 (48프레임 반복). 바닥 웅덩이 속으로 들어가며 사라짐."""
    for i, (x, y, z, r) in enumerate(spots):
        def dr(kk, r=r):
            V, F = K.ellipsoid((0, 0, 0), (r, r, r * 1.25))
            A = np.zeros((len(V), 3))
            A[:, 0] = 0.3
            K.mesh_ob(kk, [K.join([(V, F, 0, A)])], _mats(), "ink_drop")
        p = _pivot(k, "ink_drop_%d" % i, (x, y, z), dr)
        o = (i * 17) % P
        n = max(4, int(round(math.sqrt(z / 10.0) * 16)))
        L, S = [], []
        for j in range(P + 1):                                                  # 0..14 맺힘, 그 뒤 떨어짐, 나머지는 바닥 밑에서 크기 0
            u = (j - o) % P
            if u <= 14:
                L.append((1 + j, (x, y, z + 0.1)))
                S.append((1 + j, (u / 14.0,) * 3))
            else:
                t = min(1.0, (u - 14) / n)
                L.append((1 + j, (x, y, z + 0.1 - (z + 0.5) * t * t)))
                S.append((1 + j, (1.0 if t < 1 else 0.0,) * 3))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", S, "LINEAR", cyc=True)


_DR_ARM_R = [(6.4, 1.3, 1.9, 0.3), (5.6, 0.3, 5.1, 0.27)]
_DR_ARM_L = [(-6.4, 1.3, 1.9, 0.3), (-5.6, 0.3, 5.1, 0.27)]
_DR_BODY = [(-1.3, 2.4, 4.7, 0.3), (2.9, 0.9, 3.9, 0.3)]


def ink_king(k):
    """먹물왕 (키 16, 발밑 원점, +y 를 봄): 먹물이 흘러내리는 둥근 거인, 먹물 왕관, 흰빛 눈 둘, 벌어진 입. 48프레임 주기로 숨 쉼."""
    _king_idle(k, "base")
    _drops(k, _DR_ARM_R + _DR_ARM_L + _DR_BODY)


def ink_king_nofist(k):
    """오른 주먹(화면 왼쪽)이 매끈하게 지워진 먹물왕 (선 자세)."""
    _king_idle(k, "nofist", arms=(0.72, 1.0), fist=(0.0, 1.0))
    _drops(k, _DR_ARM_L + _DR_BODY)


def ink_king_noarm(k):
    """두 팔이 지워진 먹물왕."""
    _king_idle(k, "noarm", arms=(0.0, 0.0))
    _drops(k, _DR_BODY)


def ink_king_noarm_noleg(k):
    """두 팔과 왼 다리(화면 오른쪽)가 지워져 옆으로 기우뚱한 먹물왕."""
    _king_idle(k, "noleg", arms=(0.0, 0.0), legs=(1, 0), tilt=-9.0)


def ink_king_core(k):
    """가슴 한가운데 (높이 10, 앞면) 동전만 한 하얗게 빛나는 점 (지름 0.9) 이 보이는 먹물왕."""
    _king_idle(k, "core", core=True)
    _drops(k, _DR_ARM_R + _DR_ARM_L + _DR_BODY)


def ink_king_rise(k):
    """1->48프레임: 먹물 웅덩이가 부글거리며 넓어지고 그 속에서 먹물왕이 솟아오름 (48프레임 = ink_king 1프레임과 같은 모습)."""
    def make():
        def one(i):
            t = i / 47
            s = ss(np.float64(t), 0.1, 0.96)
            s = s + 0.035 * math.sin(math.pi * ss(np.float64(t), 0.7, 1.0))
            off = 16.6 * (1 - s)
            b = 5.4 + 1.3 * math.sin(math.pi * min(1, t * 1.15)) - 3.4 * (1 - ss(np.float64(t), 0, 0.2))
            kg = _king(base=b, dz=-off, eye=float(ss(np.float64(t), 0.45, 0.7)), mouth=float(ss(np.float64(t), 0.55, 0.8)))
            kg["feats"] = [q for q in kg["feats"] if (q[1] + 2.2 * np.asarray(q[2]) / np.linalg.norm(q[2]))[2] > 0.9]
            bub = [("ell", (b * 0.6 * math.cos(j * 2.4), b * 0.5 * math.sin(j * 2.4), -0.1),
                    (0.8, 0.8, 0.25 + 0.75 * max(0.0, math.sin(t * 14 + j * 1.9)) * (1 - ss(np.float64(t), 0.6, 0.95))), 0.6) for j in range(6)]
            kg["prims"] = [p for p in kg["prims"] if (max(p[1][2], p[2][2]) if p[0] == "cap" else p[1][2] + p[2][2]) > -1.0] + bub
            return _king_mesh(kg)
        return K.pmap(one, 48)
    K.flip(k, K.cached("rise", make, _DEPS()), _mats(), "ink_king_rise")


def ink_king_grow(k):
    """1->24프레임: 키 1배 -> 2배로 부풂 (움찔 -> 넘치게 커짐 -> 2배에서 멈춤). 뒤이어 ink_king 을 scale 2 로 이어 쓰면 됨."""
    p = _pivot(k, "king_grow", (0, 0, 0), ink_king)
    q = []
    for f in range(1, 25):
        t = (f - 1) / 23
        s = 1 - 0.07 * math.sin(math.pi * min(1, t / 0.22)) if t < 0.22 else 1 + ss(np.float64(t), 0.22, 0.75) * 1.0 + 0.14 * math.sin(
            math.pi * ss(np.float64(t), 0.55, 1.0))
        w = 0.1 * math.sin(math.pi * ss(np.float64(t), 0.2, 0.8))
        q.append((f, (s * (1 + w), s * (1 + w), s * (1 - w * 0.4))))
    _keys(p, "scale", q, "LINEAR")


HIT = np.array((0.0, 9.0, 1.9))


def _punch_pose(t, **kw):
    """t 0 = 선 자세, 0.5 = 오른 주먹을 뒤로 높이 듦, 1 = (0, 9) 바닥에 내려침."""
    up = [SH[1], np.array((6.2, -1.2, 12.2)), np.array((5.2, 0.4, 16.2))]
    dn = [SH[1], np.array((3.2, 5.6, 7.2)), HIT]
    if t < 0.52:
        u = float(ss(np.float64(t), 0.0, 0.5))
        A = [IDLE_ARM[1][j] * (1 - u) + up[j] * u + (np.array((1.6, 0, 0)) * math.sin(math.pi * u) if j else 0) for j in range(3)]
        lean = -7 * u
        r = 1.9 + 0.5 * u
    else:
        u = min(1.0, (t - 0.52) / 0.48) ** 2
        A = [up[j] * (1 - u) + dn[j] * u + (np.array((0, 2.5, 1.5)) * math.sin(math.pi * u) if j else 0) for j in range(3)]
        lean = -7 + 29 * u
        r = 2.4
    kw = dict(dict(pts={1: A}, lean=lean, fr=r, drip=1.0), **kw)
    return _king(**kw)


def ink_king_punch(k):
    """오른 주먹(화면 왼쪽 팔)을 들었다가 앞 (0, +9) 바닥으로 내려침: 1->13 들어 올림, 24프레임에 바닥에 닿음, 그대로 멈춤."""
    def make():
        fr = K.pmap(lambda i: _king_mesh(_punch_pose(i / 23), cell=0.25), 24)
        for sq in (0.8, 0.88, 0.95, 1.0):                                            # 닿은 뒤 주먹이 눌렸다 돌아옴
            kg = _punch_pose(1.0)
            kg["prims"] = [(("ell", p[1] - np.array((0, 0, (1 - sq) * 1.6)), (p[2][0] * (2 - sq), p[2][1] * (2 - sq), p[2][2] * sq), p[3])
                            if p[0] == "ell" and np.allclose(p[1], HIT) else p) for p in kg["prims"]]
            fr.append(_king_mesh(kg, cell=0.25))
        return fr
    K.flip(k, K.cached("punch", make, _DEPS()), _mats(), "ink_king_punch")


def ink_king_punch_nofist(k):
    """내려친 자세 그대로 오른 주먹이 지워진 먹물왕: 팔이 팔꿈치 앞에서 뾰족하게 녹아 끊기고, 주먹이 있던 쪽으로 먹물 방울만 남는다."""
    def make():
        kg = _punch_pose(1.0, arms=(0.0, 1.0), fist=(0.0, 1.0))
        a, el = kg["U"](SH[1]), np.array((3.2, 5.6, 7.2))
        d = (el - a) / np.linalg.norm(el - a)
        tip = a + d * 3.6
        q = a + d * 2.2
        ps = [("cap", a, tip, 1.35, 0.22, 0.7), ("cap", q, q + np.array((0.1, 0, -1.7)), 0.42, 0.2, 0.5)]
        ps += [("ell", tip + np.array(o, float), (r, r, r * 1.15), 0.05) for o, r in
               (((0.1, 0.9, -0.7), 0.3), ((-0.35, 1.7, -1.7), 0.22), ((0.35, 2.2, -2.7), 0.16))]
        n = kg["n_body"]
        kg["prims"] = kg["prims"][:n] + ps + kg["prims"][n:]
        return [_king_mesh(kg, cell=0.2)]
    m = K.cached("punch_nofist3", make, _DEPS())
    K.mesh_ob(k, m, _mats(), "ink_king_punch_nofist")


def ink_king_refill(k):
    """1->36프레임: 지워진 두 팔이 어깨부터 먹물로 다시 차오름 (1 = ink_king_noarm, 36 = ink_king 1프레임 모습)."""
    def make():
        def one(i):
            t = i / 35
            g = float(ss(np.float64(t), 0.04, 0.86))
            kg = _king(arms=(g, g), drip=1.0)
            if 0 < t < 1:                                                        # 꿀렁이는 덩이가 팔을 타고 내려감
                for s in (1, -1):
                    sh, el, ha = IDLE_ARM[s]
                    for j in range(2):
                        u = (t * 2.2 + j * 0.5) % 1.0
                        if u < g:
                            q = sh + (el - sh) * u * 2 if u < 0.5 else el + (ha - el) * (u - 0.5) * 2
                            r = 1.42 * math.sin(math.pi * min(1, u * 1.1 + 0.05)) ** 0.5 * (1 - ss(np.float64(t), 0.82, 1.0) * 0.5)
                            kg["prims"].insert(kg["n_body"], ("ell", q, (r, r, r), 0.8))
            return _king_mesh(kg)
        fr = K.pmap(one, 28)
        # 줄기가 갑자기 생기지 않게: 팔이 다 찬 뒤 8프레임 동안 자람
        return fr + K.pmap(lambda j: _king_mesh(_refill_end((j + 1) / 8)), 8)
    K.flip(k, K.cached("refill", make, _DEPS()), _mats(), "ink_king_refill")


def _refill_end(u):
    kg = _king()
    P = []
    for p in kg["prims"]:
        if p[0] == "cap" and p[-1] == 0.6 and abs(p[1][0]) > 4:                   # 팔 줄기만 짧게 시작
            p = ("cap", p[1], p[1] + (p[2] - p[1]) * u, p[3], p[4], p[5])
        P.append(p)
    kg["prims"] = P
    return kg


def ink_king_wash(k):
    """1->60프레임: 가슴의 점에서 맑은 물빛이 온몸으로 퍼지고(1~24), 위에서 아래로 씻겨 내려가 납작한 물웅덩이(지름 약 15)가 됨."""
    def make():
        core = np.array((0, 2.6, CORE_Z))
        def one(i):
            t = i / 59
            m = float(ss(np.float64(t), 0.2, 0.93)) ** 1.15
            hz = 1 - 0.985 * m
            eye = 1 - float(ss(np.float64(t), 0.12, 0.3))
            kg = _king(core=t < 0.12, eye=eye, mouth=eye, base=5.4)

            def warp(P, m=m, hz=hz):
                z = np.maximum(P[..., 2], 0) if hz < 1 else P[..., 2]
                w = 1 + 0.55 * m * np.exp(-z / 3.0) - 0.22 * m * ss(z, 2, 9)
                Q = np.stack([P[..., 0] / w, P[..., 1] / w, z / hz], -1).astype(np.float32)
                return Q, max(hz, 0.05)

            def extra(P, d, m=m, t=t, hz=hz):
                a = np.arctan2(P[..., 1], P[..., 0])
                e = math.sin(math.pi * min(1.0, t * 1.02)) * ss(np.float64(t), 0.1, 0.35)
                d = d + e * 0.2 * np.sin(7 * a + 0.6 * np.sin(P[..., 2] * 0.9 + 9 * t)) * ss(P[..., 2], 0.4, 2.0) * hz \
                    + e * 0.13 * np.sin(P[..., 2] * 1.6 + 26 * t + 2 * a) * ss(P[..., 2], 0.4, 2.0) * hz
                R = 5.0 + 2.2 * ss(np.float64(t), 0.25, 0.95)
                wv = 1 + 0.05 * np.sin(3 * a + 1) + 0.04 * np.sin(5 * a + 2)
                q = P / np.array((R, R * 0.86, 1.0), np.float32)
                rr = np.sqrt(q[..., 0] ** 2 + q[..., 1] ** 2) / wv
                pd = np.maximum((rr - 1) * R * 0.86, 0)
                h = 0.42 - 0.24 * ss(np.float64(t), 0.6, 1.0) + 0.05 * (1 - t) * np.sin(rr * 14 - 20 * t)
                pud = np.sqrt(pd ** 2 + np.maximum(P[..., 2] - h + 0.18, 0) ** 2) - 0.18
                grow = ss(np.float64(t), 0.1, 0.3)
                return d if grow <= 0 else K.smin(d, pud + 0.6 * (1 - grow), 0.5)

            def attr(V, A, t=t):
                dist = np.linalg.norm(V - core, axis=1) + 0.5 * np.sin(V[:, 0] * 1.3) + 0.5 * np.sin(V[:, 2] * 1.1 + 1)
                R = -1.0 + 18 * float(ss(np.float64(t), 0.0, 0.42)) if t > 0 else -9
                w = 1 - ss(dist, R - 0.7, R + 0.7)
                if t >= 0.42:
                    w[:] = 1
                A[:, 1] = w
                band = np.exp(-((dist - R) / 0.8) ** 2) * (t < 0.42)                    # 퍼져 나가는 밝은 물결 테
                A[:, 2] = 0.75 * band
                if t > 0.3:                                                          # 물 흐르는 밝은 결 (굵게)
                    an = np.arctan2(V[:, 1], V[:, 0])
                    A[:, 2] = np.maximum(A[:, 2], 0.38 * ss(np.sin(5 * an + 0.8 * np.sin(V[:, 2] + 9 * t)), 0.3, 1.0) * ss(V[:, 2], 0.5, 1.5)
                                         * float(ss(np.float64(t), 0.3, 0.42)))
            first = t == 0
            return _king_mesh(kg, cell=(0.25, 0.25, 0.25 - 0.13 * m), warp=None if first else warp, extra=None if first else extra,
                                 attr=attr, hi=max(1.2, 17.4 * hz + 0.8))
        return K.pmap(one, 60)
    K.flip(k, K.cached("wash", make, _DEPS()), _mats(), "ink_king_wash")
    rnd = random.Random(4)
    for i in range(16):                                                           # 굵은 물방울이 옆으로 튐
        a = 2 * math.pi * i / 16 + rnd.uniform(-0.1, 0.1)
        f0 = 16 + (i * 7) % 26
        z0 = 12.5 * (1 - (f0 - 12) / 48) + 1.0
        _arc_drop(k, "wash_drop_%02d" % i, (3.2 * math.cos(a), 2.6 * math.sin(a), z0),
                  (rnd.uniform(6.5, 8.5) * math.cos(a), rnd.uniform(5.5, 7.5) * math.sin(a), -0.6), 2.0, f0, f0 + 16, rnd.uniform(0.3, 0.5), WATER)


def _arc_drop(k, name, p0, p1, up, f0, f1, r, col, emit=0.5):
    """포물선으로 튀는 굵은 방울: f0 에 나타나 f1 에 바닥 밑으로 들어가며 사라짐."""
    p = _pivot(k, name, p0, lambda kk: kk.sphere(r, (0, 0, 0), col, scale=(1, 1, 1.15), rough=0.12, emit=emit))
    L, S = [], []
    n = f1 - f0
    for j in range(n + 1):
        t = j / n
        L.append((f0 + j, tuple(p0[i] + (p1[i] - p0[i]) * t for i in range(2)) + (p0[2] + (p1[2] - p0[2]) * t * t + up * 4 * t * (1 - t),)))
    S = [(max(0, f0 - 1), (0, 0, 0)), (f0 + 2, (1, 1, 1)), (f1 - 1, (0.9, 0.9, 0.9)), (f1, (0, 0, 0))]
    _keys(p, "location", L, "LINEAR")
    _keys(p, "scale", S, "LINEAR")


def ink_core(k):
    """그 한 점 (클로즈업용, 지름 3, 원점 = 가운데, +y 를 봄): 하얗게 빛나는 동전 + 보랏빛·먹색 테, 24프레임 맥박."""
    def b(kk):
        kk.cyl(1.05, 0.3, (0, 0.12, 0), WHITE, rot=(90, 0, 0), sides=48, emit=4.0, bevel=0.1)
        kk.torus(1.12, 0.17, (0, 0.06, 0), VIOLET_LT, rot=(90, 0, 0), seg=48, ring=12, emit=1.6)
        kk.torus(1.38, 0.2, (0, -0.02, 0), VIOLET_DK, rot=(90, 0, 0), seg=48, ring=12, rough=0.2, emit=0.4)
    p = _pivot(k, "core_pulse", (0, 0, 0), b)
    _keys(p, "scale", [(1 + 2 * j, (1 + 0.04 * math.sin(math.pi * j / 6),) * 3) for j in range(13)], "LINEAR", cyc=True)


# ================================================================== 작은 먹물 괴물
def _mob(k):
    def make():
        P = [("ell", (0, 0, 1.0), (1.25, 1.1, 1.05), 0.5), ("ell", (0, 0, 1.75), (0.95, 0.85, 0.8), 0.6),
             ("cap", (0, -0.05, 2.3), (0.25, -0.05, 2.85), 0.3, 0.13, 0.4), ("ell", (0.36, -0.05, 2.86), (0.16, 0.16, 0.16), 0.2)]
        for s in (-1, 1):
            P += [("cap", (s * 1.0, 0.1, 1.35), (s * 1.5, 0.35, 1.0), 0.32, 0.26, 0.35), ("ell", (s * 0.6, 0.25, 0.22), (0.5, 0.62, 0.3), 0.25)]
        V, F = K.nets(lambda q: K.field(P, q), (-2.2, -1.8, -0.2), (2.2, 1.8, 3.4), 0.1)
        A = np.zeros((len(V), 3))
        A[:, 0] = 0.8 * ss(V[:, 2], 2.35, 2.75)
        parts = [(V, F, 0, A)]
        for s in (-1, 1):
            v, f = K.ellipsoid((s * 0.36, 0.86, 1.82), (0.2, 0.12, 0.26), (s * 0.3, 1, 0.1))
            parts.append((v, f, 1, None))
        v, f = K.ellipsoid((0, 1.0, 1.3), (0.3, 0.12, 0.16), (0, 1, 0.05))
        parts.append((v, f, 2, None))
        return [K.join(parts)]
    K.mesh_ob(k, K.cached("mob", make), _mats(), "ink_mob_body")


def ink_mob(k):
    """작은 먹물 괴물 (높이 3): 24프레임 주기로 통통 뜀. 흰 눈 둘, 벌어진 작은 입, 말린 머리 끝."""
    p = _pivot(k, "mob_hop", (0, 0, 0), _mob)
    L, S = [], []
    for j in range(25):
        u = j / 24
        if u < 0.2:
            q = math.sin(math.pi * u / 0.2)
            z, s = 0, (1 + 0.16 * q, 1 + 0.16 * q, 1 - 0.2 * q)
        elif u < 0.8:
            v = (u - 0.2) / 0.6
            z = 1.3 * 4 * v * (1 - v)
            q = abs(1 - 2 * v) * math.sin(math.pi * min(1, v * 4, (1 - v) * 4) / 2)
            s = (1 - 0.1 * q, 1 - 0.1 * q, 1 + 0.14 * q)
        else:
            q = math.sin(math.pi * (u - 0.8) / 0.2)
            z, s = 0, (1 + 0.2 * q, 1 + 0.2 * q, 1 - 0.24 * q)
        L.append((1 + j, (0, 0, z)))
        S.append((1 + j, s))
    _keys(p, "location", L, "LINEAR", cyc=True)
    _keys(p, "scale", S, "LINEAR", cyc=True)


def ink_mob_still(k):
    """작은 먹물 괴물 (가만히)."""
    _mob(k)


# ================================================================== 검은 문·하늘 틈
def _spiral(k, R, col, y, th, phase, w0, emit, turns=0.95, n=40):
    """굵은 소용돌이 팔 (정면 판)."""
    o, i_ = [], []
    for j in range(n + 1):
        t = j / n
        r = R * (0.1 + 0.9 * t)
        a = phase + 2 * math.pi * turns * t
        w = w0 * (0.25 + 0.75 * math.sin(math.pi * (0.12 + 0.8 * t))) * R / 2
        o.append((min(R, r + w / 2) * math.cos(a), min(R, r + w / 2) * math.sin(a)))
        i_.append((max(0.02, r - w / 2) * math.cos(a), max(0.02, r - w / 2) * math.sin(a)))
    V, F = [], []
    m = n + 1
    for yy in (y + th / 2, y - th / 2):
        V += [(x, yy, z) for x, z in o] + [(x, yy, z) for x, z in i_]
    for j in range(n):
        F += [(j, j + 1, m + j + 1, m + j), (2 * m + j, 3 * m + j, 3 * m + j + 1, 2 * m + j + 1),
              (j, 2 * m + j, 2 * m + j + 1, j + 1), (m + j, m + j + 1, 3 * m + j + 1, 3 * m + j)]
    F += [(0, m, 3 * m, 2 * m), (n, 2 * m + n, 3 * m + n, m + n)]
    G._mesh(k, V, F, col, 0.4, emit, smooth=False)


def black_gate(k):
    """검은 문 (폭 12, 높이 16, 원점 = 아래 가운데, +y 를 봄): 천천히 도는 검보라 소용돌이 + 굵은 먹물 테."""
    import bpy
    cz = 8.0
    k.cyl(1.0, 0.5, (0, -0.3, cz), "#120a22", rot=(90, 0, 0), sides=64, rough=0.4, emit=0.3, bevel=0.0).scale = (5.35, 7.35, 1)

    def swirl(kk):
        def rot(kr):
            for i in range(3):
                _spiral(kr, 6.0, ("#5a2bb0", "#3a1a78", "#7a3fe0")[i], 0.12 + 0.12 * i, 0.16, 2 * math.pi * i / 3, 0.62, (0.7, 0.5, 1.0)[i])
            kr.sphere(0.75, (0, 0.42, 0), VIOLET_LT, scale=(1, 0.3, 1), emit=2.0)
        p = _pivot(kk, "gate_spin", (0, 0, 0), rot)
        _keys(p, "rotation_euler", [(1, (0, 0, 0)), (2401, (0, -360 * 12.5, 0))], "LINEAR", deg=True)
    sw = _pivot(k, "gate_swirl", (0, 0, cz), swirl)
    sw.scale = (0.87, 1, 1.2)

    def make():
        P, rr = [], random.Random(6)
        N = 22
        q = [((5.35 + rr.uniform(-0.1, 0.1)) * math.cos(2 * math.pi * i / N), 0.0, cz + (7.3 + rr.uniform(-0.1, 0.1)) * math.sin(2 * math.pi * i / N))
             for i in range(N)]
        w = [rr.uniform(0.62, 0.92) for _ in range(N)]
        for i in range(N):
            P.append(("cap", q[i], q[(i + 1) % N], w[i], w[(i + 1) % N], 0.4))
        for i in (13, 15, 18, 20):                                                     # 테에서 흘러내리는 줄기
            P.append(("cap", q[i], (q[i][0] * 1.0, 0.25, max(0.3, q[i][2] - 1.5)), 0.6, 0.32, 0.5))
        for s in (-1, 1):
            P.append(("ell", (s * 2.6, 0, 0.0), (2.4, 1.5, 0.7), 0.8))
        V, F = K.nets(lambda p: K.field(P, p), (-6.9, -1.9, -0.36), (6.9, 1.9, 16.6), 0.2)
        A = np.zeros((len(V), 3))
        e = np.sqrt((V[:, 0] / 5.35) ** 2 + ((V[:, 2] - cz) / 7.3) ** 2)
        A[:, 0] = 0.9 * (1 - ss(e, 0.88, 1.0)) * ss(V[:, 2], 0.6, 1.4)                   # 안쪽 가장자리가 보랏빛으로 빛남
        return [K.join([(V, F, 0, A)])]
    K.mesh_ob(k, K.cached("gate", make), _mats(), "gate_rim")


def _tear_out(seed, W, H, n):
    """찢어진 틈 윤곽: x 마다 위·아래 높이 (뾰족한 지그재그)."""
    r = random.Random(seed)
    xs = np.linspace(-W / 2, W / 2, n)
    kn = np.linspace(-W / 2, W / 2, 15)
    env = lambda x: H / 2 * (1 - (np.abs(x) / (W / 2)) ** 1.7)                          # noqa: E731
    u = np.interp(xs, kn, [(1.0 if i % 2 else 0.55) + r.uniform(-0.12, 0.12) for i in range(15)])
    d = np.interp(xs, kn, [(0.55 if i % 2 else 1.0) + r.uniform(-0.12, 0.12) for i in range(15)])
    mid = 0.7 * np.sin(xs * 0.35)
    return xs, mid + u * env(xs), mid - d * env(xs), mid


def _tear_mesh(op=1.0, edge=None, W=40.0, H=9.0, n=113):
    """틈 메시: 층 넷 (밝은 보라 테 → 보라 → 짙은 보라 → 검은 속), 앞으로 0.25 씩 나옴. edge: 이보다 큰 x 는 지워짐."""
    parts = []
    xs, up, dn, mid = _tear_out(5, W, H, n)
    wx = 0.25 + 0.75 * op
    for i, (g, m) in enumerate(((1.1, 0), (0.45, 1), (-0.25, 2), (-0.95, 3))):
        hw = np.maximum((up - dn) / 2 * op + g * min(1, op * 2) * ss(W / 2 - np.abs(xs), -0.5, 3.0), 0.0)
        c = (up + dn) / 2 * op + mid * (1 - op)
        x = xs * wx * (1 + 0.012 * g)
        lo, hi = c - hw, c + hw
        if edge is not None:
            f = ss(edge - x, 0.0, 1.6)                                               # 닦인 경계는 둥글게 오므라듦
            sl = np.sqrt(np.clip(f, 0, 1))
            lo, hi = c - hw * sl, c + hw * sl
            x = np.minimum(x, edge)
        y = 0.25 * i
        V = np.concatenate([np.stack([x, np.full(n, y), hi], 1), np.stack([x, np.full(n, y), lo], 1),
                            np.stack([x, np.full(n, y - 0.2), hi], 1), np.stack([x, np.full(n, y - 0.2), lo], 1)])
        F = []
        for j in range(n - 1):
            F += [(j, n + j, n + j + 1, j + 1), (2 * n + j, 2 * n + j + 1, 3 * n + j + 1, 3 * n + j), (j, j + 1, 2 * n + j + 1, 2 * n + j),
                  (n + j, 3 * n + j, 3 * n + j + 1, n + j + 1)]
        parts.append((V.astype(np.float32), np.asarray(F), m, None))
    return K.join(parts)


def _tear_mats():
    import proplib
    return [proplib._m("#b07cff", 0.5, 1.6), proplib._m("#6d35d8", 0.5, 1.0), proplib._m("#371a78", 0.5, 0.7), proplib._m("#0f081e", 0.6, 0.0)]


def sky_tear(k):
    """하늘이 찢어진 틈 (폭 40, 높이 약 10, 원점 = 가운데, +y 를 봄): 1->24프레임에 벌어짐. 뒤에는 벌어진 채."""
    fr = []
    for i in range(24):
        t = i / 23
        o = float(ss(np.float64(t), 0, 0.8)) + 0.07 * math.sin(math.pi * float(ss(np.float64(t), 0.6, 1.0)))
        fr.append(_tear_mesh(max(0.02, o)))
    ob = K.flip(k, fr, _tear_mats(), "sky_tear")
    _flat(ob)


def sky_tear_open(k):
    """이미 벌어진 하늘 틈 (움직임 없음)."""
    _flat(K.mesh_ob(k, [_tear_mesh(1.0)], _tear_mats(), "sky_tear"))


def sky_tear_wipe(k):
    """1->36프레임: 벌어진 틈이 화면 왼쪽(+x)부터 닦여 사라짐."""
    fr = [_tear_mesh(1.0)] + [_tear_mesh(1.0, edge=21.8 - 44.0 * float(ss(np.float64(i / 35), -0.15, 1.1))) for i in range(1, 35)]
    fr.append(_tear_mesh(1.0, edge=-60.0))
    fr[-1][0][:] = 0.0
    _flat(K.flip(k, fr, _tear_mats(), "sky_tear_wipe"))


def _flat(ob):
    ob.data.polygons.foreach_set("use_smooth", np.zeros(len(ob.data.polygons), bool))


# ================================================================== 각성석·스킬 카드
def awaken_stone(k):
    """각성석 (높이 4, 바닥 원점): 연푸른 육각 돌 + 은빛 받침 고리, 24프레임 주기로 은은히 떠서 오르내림 없음."""
    ob = _lathe(k, [(0.0, 0.0), (0.95, 0.0), (1.12, 0.35), (1.0, 2.7), (0.55, 3.6), (0.0, 4.0)], "#a5defa", sides=6, rough=0.12, emit=0.55)
    for p in ob.data.polygons:
        p.use_smooth = False
    _lathe(k, [(0.95, -0.06), (1.75, -0.06), (1.75, 0.22), (1.45, 0.42), (0.95, 0.42)], "#e4edf6", sides=6, rough=0.4)
    for i in range(3):
        a = math.radians(30 + 120 * i)
        _gem(k, 0.3, 0.75, 0.5, "#c9f0ff", (1.42 * math.cos(a), 1.42 * math.sin(a), 0.75), sides=6, emit=0.9, rot=(18 * math.sin(a), -18 * math.cos(a), 0))


def _ic_fire(k, z, y):
    for s, c, dy, e in ((1.0, FIRE_R, 0.0, 1.4), (0.66, FIRE_O, 0.1, 1.8), (0.36, FIRE_Y, 0.2, 2.4)):
        pts = [(0.0, 0.95), (0.3, 0.5), (0.42, 0.62), (0.68, 0.05), (0.55, -0.45), (0.0, -0.72), (-0.55, -0.45), (-0.68, 0.05), (-0.36, 0.28), (-0.22, 0.62)]
        _prism(k, [(-p * s, z - 0.72 * (1 - s) * 0.8 + q * s) for p, q in pts], 0.12, c, "xz", y + dy, emit=e)


def _ic_bolt(k, z, y):
    pts = [(0.28, 0.95), (-0.6, -0.12), (-0.08, -0.12), (-0.3, -0.92), (0.62, 0.22), (0.1, 0.22), (0.5, 0.95)]
    _prism(k, [(-p, z + q) for p, q in pts], 0.2, YEL, "xz", y + 0.04, emit=2.4)


def _ic_ice(k, z, y):
    for i, a in enumerate((0, 60, 120)):
        d = (math.sin(math.radians(a)), math.cos(math.radians(a)))
        _tube(k, [(-0.88 * d[0], y + 0.05 * i, z - 0.88 * d[1]), (0.88 * d[0], y + 0.05 * i, z + 0.88 * d[1])], 0.13, ICE_LT, sides=10, emit=1.8)
    k.sphere(0.27, (0, y + 0.06, z), ICE, scale=(1, 0.7, 1), emit=1.8)
    for i in range(6):
        a = math.radians(60 * i)
        k.sphere(0.2, (0.86 * math.sin(a), y + 0.02, z + 0.86 * math.cos(a)), ICE, scale=(1, 0.8, 1), emit=1.8)


def _ic_mop(k, z, y):
    """대걸레 그림: 자루 + 파란 물림쇠 + 부채꼴로 퍼진 실 다섯 가닥 (사이가 보이게 색을 번갈아)."""
    ax = math.radians(24)                                         # 자루 기울기
    dx, dz = math.sin(ax), -math.cos(ax)
    hx, hz = 0.02, z + 0.02                                       # 물림쇠 자리
    _tube(k, [(hx - 1.0 * dx, y, hz - 1.0 * dz), (hx, y, hz)], 0.085, WOOD, sides=10, emit=0.8)
    for i in range(5):
        a = ax + math.radians((i - 2) * 21)
        ux, uz = math.sin(a), -math.cos(a)
        _tube(k, [(hx + 0.14 * ux, y + 0.03, hz + 0.14 * uz), (hx + 0.78 * ux, y + 0.03 + 0.02 * (i % 2), hz + 0.78 * uz)], [0.07, 0.13],
              ("#ffffff", "#8fc4ee")[i % 2], sides=10, emit=0.7)
    px, pz = math.cos(ax), math.sin(ax)
    _tube(k, [(hx - 0.27 * px + 0.1 * dx, y + 0.1, hz - 0.27 * pz + 0.1 * dz), (hx + 0.27 * px + 0.1 * dx, y + 0.1, hz + 0.27 * pz + 0.1 * dz)], 0.11, BLUE,
          sides=10, emit=0.8)
    _star(k, 0.36, 0.2, YEL, (0.55, y + 0.05, z + 0.55), emit=2.4)
    _star(k, 0.24, 0.16, YEL, (-0.6, y + 0.05, z - 0.42), emit=2.4)


def _card(k, text, icon, edge, fill):
    """머리 위 스킬 카드 (폭 3.6, 높이 4.2, 원점 = 가운데, +y 를 봄): 아이콘 + 글씨."""
    _plate(k, 3.6, 4.2, 0.16, edge, 0, -0.1, 0, r=0.5, emit=1.6)
    _plate(k, 3.2, 3.8, 0.16, fill, 0, 0.0, 0, r=0.4, rough=0.5, emit=0.25)
    icon(k, 0.72, 0.2)
    T._txt(k, text, (0, 0.17, -1.15), 1.25, WHITE, emit=2.4, extrude=0.03)


def skill_fire(k):
    """스킬 카드 '불꽃'."""
    _card(k, "불꽃", _ic_fire, "#ff7a3a", "#4a1712")


def skill_bolt(k):
    """스킬 카드 '번개'."""
    _card(k, "번개", _ic_bolt, "#ffd23a", "#43340c")


def skill_ice(k):
    """스킬 카드 '얼음'."""
    _card(k, "얼음", _ic_ice, "#6cc9ff", "#123a5e")


def skill_clean(k):
    """스킬 카드 '청소'."""
    _card(k, "청소", _ic_mop, MINT, "#14504a")


def rank_s(k):
    """등급 판 'S급' (폭 4)."""
    _plate(k, 4.0, 2.3, 0.16, "#ff5a4a", 0, -0.1, 0, r=0.5, emit=1.6)
    _plate(k, 3.6, 1.9, 0.16, "#3a1016", 0, 0.0, 0, r=0.4, rough=0.5, emit=0.2)
    T._txt(k, "S급", (0, 0.17, 0), 1.5, "#ffdf70", emit=1.2, extrude=0.03)


def rank_x(k):
    """등급 판 '측정 불가' (금빛, 폭 6): 모서리에 굵은 별 둘."""
    _plate(k, 6.0, 2.3, 0.16, GOLD, 0, -0.1, 0, r=0.5, emit=0.9)
    _plate(k, 5.6, 1.9, 0.16, "#46300a", 0, 0.0, 0, r=0.4, rough=0.5, emit=0.3)
    T._txt(k, "측정 불가", (0, 0.17, 0), 1.3, "#ffd85a", emit=1.2, extrude=0.03)
    _star(k, 0.62, 0.3, "#ffe98a", (2.85, 0.25, 1.05), emit=1.1)
    _star(k, 0.5, 0.3, "#ffe98a", (-2.85, 0.25, -1.0), emit=1.1)


# ================================================================== 공격·청소 효과
def _tube_np(P, R, sides=8):
    """점 P (n,3) 를 잇는 굵은 관 (n 이 같으면 언제나 같은 연결) -> (V, F)."""
    P, R = np.asarray(P, float), np.asarray(R, float)
    n = len(P)
    D = np.gradient(P, axis=0)
    D /= np.maximum(np.linalg.norm(D, axis=1), 1e-9)[:, None]
    U = np.cross(D, (0, 1.0, 0))
    U /= np.maximum(np.linalg.norm(U, axis=1), 1e-9)[:, None]
    W = np.cross(D, U)
    a = np.arange(sides) * 2 * math.pi / sides
    V = (P[:, None] + R[:, None, None] * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * W[:, None])).reshape(-1, 3)
    F = [(i * sides + s, i * sides + (s + 1) % sides, (i + 1) * sides + (s + 1) % sides, (i + 1) * sides + s) for i in range(n - 1) for s in range(sides)]
    return V.astype(np.float32), np.asarray(F)


def bolt_strike(k):
    """굵은 노란 번개 (높이 26, 위에서 원점으로): 1->4 내리꽂힘, 5->8 번쩍, 9->12 가늘어져 사라짐."""
    import proplib
    zz = [(0.0, 26), (2.0, 21), (-1.2, 18.5), (1.7, 13), (-1.5, 10.4), (1.1, 5.4), (-0.7, 4.0), (0.0, 0.0)]
    br = [[(1.7, 13), (4.0, 11.6), (3.4, 10.2), (5.2, 8.0)], [(-1.5, 10.4), (-3.6, 8.8), (-3.2, 7.4), (-4.8, 5.6)]]

    def path(z, u):
        L = np.concatenate([[0], np.cumsum([math.dist(z[i], z[i + 1]) for i in range(len(z) - 1)])])
        L = L / L[-1] * 1.0
        kn = np.minimum(L, u)
        return np.stack([np.interp(kn, L, [p[0] for p in z]), np.zeros(len(z)), np.interp(kn, L, [p[1] for p in z])], 1)
    fr = []
    for i in range(12):
        f = i + 1
        u = min(1.0, f / 4)
        w = 1.0 if f <= 8 else max(0.0, 1 - (f - 8) / 4)
        w *= 1.12 if f in (4, 5, 7) else 1.0
        parts = []
        for m, s, dy in ((0, 1.0, 0.0), (1, 0.5, 0.5)):
            P = path(zz, u) + np.array((0, dy, 0))
            V, F = _tube_np(P, np.array([0.95, 0.9, 0.85, 0.8, 0.72, 0.62, 0.55, 0.12]) * w * s, 8)
            parts.append((V, F, m, None))
            for b in br:
                P = path(b, max(0.02, min(1, (f - 2.5) / 2))) + np.array((0, dy * 0.6, 0))
                V, F = _tube_np(P, np.array([0.5, 0.42, 0.34, 0.06]) * w * s * (f > 2), 8)
                parts.append((V, F, m, None))
        fr.append(K.join(parts))
    ob = K.flip(k, fr, [proplib._m("#ffcf2a", 0.4, 1.3), proplib._m("#fff6c0", 0.4, 2.2)], "bolt_strike")
    _flat(ob)
    p = _pivot(k, "bolt_flash", (0, 0.6, 0.9), lambda kk: (_star(kk, 2.6, 0.7, "#ffe66a", n=8, inner=0.5, emit=1.6)))
    _keys(p, "scale", [(1, (0, 0, 0)), (3, (0, 0, 0)), (5, (1.1,) * 3), (8, (0.95,) * 3), (12, (0, 0, 0))], "LINEAR")


def atk_fire(k):
    """날아가는 불덩이 (지름 1.5, 원점 = 가운데, 앞 = +y, 꼬리 -y 2.6). path 로 날림."""
    k.sphere(0.75, (0, 0, 0), FIRE_O, emit=1.3)
    k.sphere(0.52, (0, 0.34, 0.06), FIRE_Y, emit=1.6)
    for i in range(5):
        a = 2 * math.pi * i / 5
        x, z = math.cos(a), math.sin(a)
        _tube(k, [(0.42 * x, 0.05, 0.42 * z), (0.55 * x, -0.8, 0.55 * z), (0.3 * x, -1.7 - 0.2 * (i % 2), 0.3 * z)], [0.38, 0.3, 0.03], FIRE_R, sides=10, emit=1.8)
    _tube(k, [(0, 0, 0), (0, -1.4, 0), (0, -2.6, 0)], [0.55, 0.38, 0.03], FIRE_O, sides=12, emit=2.2)


def atk_ice(k):
    """날아가는 얼음 창 (지름 1.5, 길이 4, 원점 = 가운데, 앞 = +y). path 로 날림."""
    _gem(k, 0.55, 2.3, 1.5, ICE, (0, 0, 0), sides=6, emit=0.9, rot=(-90, 0, 0))
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.5
        _gem(k, 0.28, 1.0, 0.7, ICE_LT, (0.5 * math.cos(a), -0.6, 0.5 * math.sin(a)), sides=6, emit=1.1, rot=(-90, 0, 0))


def hit_burst(k):
    """맞는 순간 굵은 별 모양 번쩍 (지름 약 5, 원점 = 가운데, +y 를 봄): 1->10프레임."""
    for nm, R, col, y, rot, e in (("a", 2.5, FIRE_O, -0.3, 90, 2.0), ("b", 1.8, YEL, 0.1, 112, 2.8), ("c", 1.05, "#fffbe6", 0.5, 90, 4.5)):
        p = _pivot(k, "burst_" + nm, (0, y, 0), lambda kk, R=R, col=col, rot=rot, e=e: _star(kk, R, 0.6, col, n=8, inner=0.55, emit=e, rot=rot))
        _keys(p, "scale", [(1, (0.25,) * 3), (3, (1.12,) * 3), (5, (1.0,) * 3), (10, (0, 0, 0))], "LINEAR")
    for i in range(6):
        a = 2 * math.pi * i / 6 + 0.3
        p = _pivot(k, "burst_d%d" % i, (0, 0, 0), lambda kk: kk.sphere(0.26, (0, 0, 0), YEL, emit=3.0))
        _keys(p, "location", [(1, (0, 0, 0)), (10, (3.6 * math.cos(a), 0.4, 3.6 * math.sin(a)))], "LINEAR")
        _keys(p, "scale", [(1, (0.4,) * 3), (4, (1,) * 3), (10, (0, 0, 0))], "LINEAR")


def wipe_arc(k):
    """대걸레가 지나간 초승달 띠 (반지름 3, 원점 = 가운데, +y 를 봄): 1->6 화면 왼쪽에서 오른쪽으로 그려지고 7->12 뒤에서부터 사라짐."""
    import proplib
    fr = []
    n = 33
    for i in range(12):
        f = i + 1
        h = min(1.0, f / 6)
        t0 = 0.0 if f <= 6 else min(1.0, (f - 6) / 6)
        parts = []
        for m, (w, y, th) in enumerate(((1.0, 0.0, 0.24), (0.5, 0.2, 0.2))):
            u = np.linspace(t0, max(h, t0 + 1e-3), n)
            a = np.radians(20 + 140 * u)
            v = np.linspace(0, 1, n)
            hw = 0.62 * w * np.sin(math.pi * v) ** 0.7 * min(1.0, (h - t0) * 1.6)
            ro, ri = 3.0 + hw, 3.0 - hw
            c, s = np.cos(a), np.sin(a)
            V = np.concatenate([np.stack([r * c, np.full(n, yy), r * s], 1) for yy in (y + th / 2, y - th / 2) for r in (ro, ri)])
            F = []
            for j in range(n - 1):
                F += [(j, j + 1, n + j + 1, n + j), (2 * n + j, 3 * n + j, 3 * n + j + 1, 2 * n + j + 1), (j, 2 * n + j, 2 * n + j + 1, j + 1),
                      (n + j, n + j + 1, 3 * n + j + 1, 3 * n + j)]
            parts.append((V.astype(np.float32), np.asarray(F), m, None))
        fr.append(K.join(parts))
    fr[-1][0][:] = 0.0
    _flat(K.flip(k, fr, [proplib._m("#4ab8ff", 0.4, 0.9), proplib._m("#dcf4ff", 0.4, 1.0)], "wipe_arc"))


def light_step(k):
    """서아의 연두빛 둥근 발판 (지름 3, 두께 0.3, 윗면 z 0.3, 원점 = 아래 가운데)."""
    k.cyl(1.32, 0.26, (0, 0, 0.17), "#b9f58a", sides=48, emit=0.35, bevel=0.06)
    k.torus(1.36, 0.14, (0, 0, 0.15), GREEN, seg=48, ring=12, emit=0.9)


def light_heal(k):
    """연두빛 치유 고리 (지름 3.4, 바닥 원점): 고리 셋이 48프레임 주기로 바닥에서 높이 5 까지 오르며 사라짐 + 잎사귀 빛."""
    for i in range(3):
        p = _pivot(k, "heal_ring_%d" % i, (0, 0, 0), lambda kk: kk.torus(1.6, 0.15, (0, 0, 0), (GREEN, "#b9f58a", GREEN)[i], seg=48, ring=10, emit=0.9))
        _loop_rise(p, i * 16, 0.0, 5.0)
    for i in range(6):
        a = 2 * math.pi * i / 6

        def leaf(kk):
            _prism(kk, [(0, 0.34), (0.2, 0.08), (0.14, -0.2), (0, -0.34), (-0.14, -0.2), (-0.2, 0.08)], 0.12, "#b9f58a", "xz", 0, emit=0.8)
        p = _pivot(k, "heal_leaf_%d" % i, (2.1 * math.cos(a), 2.1 * math.sin(a), 0), leaf)
        _loop_rise(p, i * 8 + 4, 0.4, 5.4)


def _loop_rise(p, o, z0, z1, P=48):
    x, y = p.location.x, p.location.y
    L, S = [], []
    for j in range(P + 1):
        t = ((j + o) % P) / P
        s = min(1.0, math.sin(math.pi * t) * 1.5)
        L.append((1 + j, (x, y, z0 + (z1 - z0) * t)))
        S.append((1 + j, (s, s, s)))
    _keys(p, "location", L, "LINEAR", cyc=True)
    _keys(p, "scale", S, "LINEAR", cyc=True)


def big_star(k):
    """굵은 별 (지름 2, 원점 = 가운데, +y 를 봄, 다섯 모)."""
    _star(k, 1.0, 0.6, "#ffd84a", n=5, inner=0.5, emit=1.0)


def water_splash(k):
    """굵은 물방울이 사방으로 튐 (1->24프레임, 지름 약 6, 바닥 원점)."""
    r = random.Random(12)
    for i in range(14):
        a = 2 * math.pi * i / 14 + r.uniform(-0.15, 0.15)
        d = r.uniform(1.6, 3.2)
        f1 = 14 + (i * 5) % 11
        _arc_drop(k, "splash_%02d" % i, (0.3 * math.cos(a), 0.3 * math.sin(a), 0.2), (d * math.cos(a), d * math.sin(a), -0.5), r.uniform(1.2, 2.8), 1, f1,
                  r.uniform(0.2, 0.36), (WATER, WATER_LT)[i % 2])


# ------------------------------------------------------------------ 목록
NAMES = ("mop bucket broom spray toilet_brush ink_puddle ink_puddle_small ink_spread ink_wipe ink_footprint clean_shine "
         "ink_king ink_king_rise ink_king_grow ink_king_punch ink_king_punch_nofist ink_king_nofist ink_king_noarm ink_king_noarm_noleg "
         "ink_king_refill ink_king_core ink_king_wash ink_core ink_mob ink_mob_still black_gate sky_tear sky_tear_open sky_tear_wipe "
         "awaken_stone skill_fire skill_bolt skill_ice skill_clean rank_s rank_x bolt_strike atk_fire atk_ice hit_burst wipe_arc "
         "light_step light_heal big_star water_splash").split()
_NOSHADOW = set(("skill_fire skill_bolt skill_ice skill_clean rank_s rank_x bolt_strike atk_fire atk_ice hit_burst wipe_arc light_heal "
                 "big_star clean_shine sky_tear sky_tear_open sky_tear_wipe ink_core").split())          # 빛·판은 바닥에 그림자를 안 만듦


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

_KING = dict(size=(14.0, 9.0, 16.0))
SIZES = {
    "mop": dict(size=(2.0, 5.0, 0.6), hand=True, grip=(0.0, 0.0, -1.75), hold_rot=(-112.0, 0.0, 0.0)),
    "broom": dict(size=(1.2, 4.6, 0.5), hand=True, grip=(0.0, 0.0, -1.75), hold_rot=(-112.0, 0.0, 0.0)),
    "toilet_brush": dict(size=(0.9, 2.6, 0.9), hand=True, grip=(0.0, 0.0, -1.8), hold_rot=(-90.0, 0.0, 0.0)),
    "spray": dict(size=(0.75, 1.0, 1.45), hand=True), "bucket": dict(size=(2.0, 1.8, 1.9)),
    "ink_puddle": dict(size=(6.0, 6.0, 0.12)), "ink_puddle_small": dict(size=(2.5, 2.5, 0.12)), "ink_spread": dict(size=(14.0, 14.0, 0.15)),
    "ink_wipe": dict(size=(6.0, 6.0, 0.12)), "ink_footprint": dict(size=(6.4, 7.0, 0.12)), "clean_shine": dict(size=(5.4, 5.4, 3.3)),
    "ink_king_rise": dict(_KING), "ink_king_grow": dict(size=(28.0, 18.0, 32.0)), "ink_king_punch": dict(size=(14.0, 16.0, 18.0)),
    "ink_king_punch_nofist": dict(size=(12.0, 12.0, 16.0)), "ink_king_wash": dict(size=(15.0, 13.0, 16.0)),
    "ink_core": dict(size=(3.0, 0.6, 3.0)), "ink_mob": dict(size=(3.4, 2.4, 4.3)), "ink_mob_still": dict(size=(3.4, 2.4, 3.0)),
    "black_gate": dict(size=(12.0, 3.0, 16.0)), "sky_tear": dict(size=(40.0, 1.0, 10.0)), "sky_tear_open": dict(size=(40.0, 1.0, 10.0)),
    "sky_tear_wipe": dict(size=(40.0, 1.0, 10.0)), "awaken_stone": dict(size=(3.5, 3.5, 4.0)),
    "rank_s": dict(size=(4.0, 0.4, 2.3)), "rank_x": dict(size=(6.0, 0.6, 2.3)), "bolt_strike": dict(size=(10.0, 2.0, 26.0)),
    "atk_fire": dict(size=(1.5, 3.4, 1.5)), "atk_ice": dict(size=(1.5, 4.0, 1.5)), "hit_burst": dict(size=(5.0, 1.0, 5.0)),
    "wipe_arc": dict(size=(7.2, 0.4, 4.0)), "light_step": dict(size=(3.0, 3.0, 0.3)), "light_heal": dict(size=(4.6, 4.6, 5.5)),
    "big_star": dict(size=(2.0, 0.6, 2.0)), "water_splash": dict(size=(6.4, 6.4, 3.0)),
}
for _n in ("ink_king", "ink_king_nofist", "ink_king_noarm", "ink_king_noarm_noleg", "ink_king_refill", "ink_king_core"):
    SIZES[_n] = dict(_KING)
for _n in ("skill_fire", "skill_bolt", "skill_ice", "skill_clean"):
    SIZES[_n] = dict(size=(3.6, 0.5, 4.2))
