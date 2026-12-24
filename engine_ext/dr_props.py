# -*- coding: utf-8 -*-
"""23편 "세상의 모든 문이 뒤섞인 날" 펭귄·눈·시계·뉴스 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 게임·애니·상표의 캐릭터·로고·UI 를 닮지 않은 창작 소품. 글씨는 Black Han Sans (OFL).

cl_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (dr_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5, 펭귄 키 2.6. 앞에서 보면 +x 가 화면 왼쪽.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay 또는 shift_keys(root, n).

반짝임(z-fighting) 방지: 배·얼굴·눈은 몸 면에서 0.06 이상 띄운 도톰한 조각이고 가장자리는 몸 안으로 말려 들어간다.
가는 선·촘촘한 무늬·반투명 재질 없음. 사라짐은 크기 0.
"""
import math
import random

import game_props as G
import tw_props as T

_tube, _prism, _plate, _round_rect, _lathe, _mesh = G._tube, G._prism, G._plate, G._round_rect, G._lathe, G._mesh
_keys, _pivot, _txt = T._keys, T._pivot, T._txt
shift_keys = T.shift_keys
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
BACK = "#46546e"          # 펭귄 등 (남회색)
BACK_CHICK = "#9aa6b8"    # 아기 펭귄
BELLY = "#fbfcff"
ORANGE = "#ff9a2e"
ORANGE_DK = "#ee7a1a"
SPOT = "#ffd23f"
EYE = "#1c2130"
BLUSH = "#ffb3b8"
SNOW = "#f4faff"
SNOW_LT = "#dcefff"
FOAM = ("#ffffff", "#eaf6ff")
SAND = ("#f2cf8c", "#e6b968", "#f9e0ab")
WATER = ("#7fd4f7", "#c9f0ff", "#4fb6ea")
GOLD = "#ffbf2e"
GOLD_HI = "#fff0a8"
GOLD_DK = "#c8861a"
NAVY = "#1d2746"
NAVY_LT = "#2f3d68"
RED = "#e2383f"
WHITE = "#ffffff"
WALL = "#2b5fae"
WALL_LT = "#4a86d6"


def _cyc(p, attr, fn, P, step=2, deg=False):
    """fn(위상 0..1) 을 1 ~ P+1 프레임에 찍어 이음매 없이 반복."""
    n = P // step
    _keys(p, attr, [(1 + j * step, fn((j % n) / n)) for j in range(n + 1)], "LINEAR", cyc=True, deg=deg)


def _sin(u, k=1, ph=0.0):
    return math.sin(TAU * (k * u + ph))


# ================================================================== 펭귄
def _body_surf(a, p):
    """몸통 면: a = 앞(+y)에서 +x 쪽으로 도는 각, p = 위도."""
    r = 0.86 * math.cos(p) * (1 - 0.12 * math.sin(p))
    return (r * math.sin(a), 0.96 * r * math.cos(a), 0.98 + 0.88 * math.sin(p))


HEAD_R = (0.68, 0.64, 0.62)


def _head_surf(a, p):
    return (HEAD_R[0] * math.cos(p) * math.sin(a), HEAD_R[1] * math.cos(p) * math.cos(a), HEAD_R[2] * math.sin(p))


def _norm(S, a, p, e=1e-3):
    u = [(q - w) / (2 * e) for q, w in zip(S(a + e, p), S(a - e, p))]
    v = [(q - w) / (2 * e) for q, w in zip(S(a, p + e), S(a, p - e))]
    n = (v[1] * u[2] - v[2] * u[1], v[2] * u[0] - v[0] * u[2], v[0] * u[1] - v[1] * u[0])
    d = math.sqrt(sum(c * c for c in n)) or 1.0
    return [c / d for c in n]


def _surf(k, S, color, rough=0.6, seg=48, rows=24):
    """S(a, p) 를 통째로 두른 매끈한 덩어리."""
    V, F = [S(0, -math.pi / 2)], []
    for i in range(1, rows):
        p = -math.pi / 2 + math.pi * i / rows
        V += [S(TAU * j / seg, p) for j in range(seg)]
    V.append(S(0, math.pi / 2))
    last = len(V) - 1
    for j in range(seg):
        j2 = (j + 1) % seg
        F.append((0, 1 + j, 1 + j2))
        for i in range(rows - 2):
            b = 1 + i * seg
            F.append((b + j, b + seg + j, b + seg + j2, b + j2))
        b = 1 + (rows - 2) * seg
        F.append((b + j, last, b + j2))
    return _mesh(k, V, F, color, rough)


def _patch(k, S, c, rho, h, edge, color, rough=0.6, emit=0.0, seg=48, name=None):
    """면 S 위에 얹은 도톰한 조각. c = 가운데 (a, p), rho(th) = 테두리까지 거리 (라디안), 가운데 높이 h, 가장자리 높이 edge."""
    rings = ((0.25, 1.0), (0.5, 1.0), (0.7, 1.0), (0.84, 0.94), (0.92, 0.78), (0.97, 0.5), (1.0, 0.0))

    def P(t, th, w):
        r = rho(th) * t
        a, p = c[0] + r * math.cos(th), c[1] + r * math.sin(th)
        q, n = S(a, p), _norm(S, a, p)
        d = edge + (h - edge) * w
        return tuple(q[i] + n[i] * d for i in range(3))
    V, F = [P(0, 0, 1.0)], []
    for t, w in rings:
        V += [P(t, TAU * j / seg, w) for j in range(seg)]
    for j in range(seg):
        j2 = (j + 1) % seg
        F.append((0, 1 + j, 1 + j2))
        for i in range(len(rings) - 1):
            b = 1 + i * seg
            F.append((b + j, b + seg + j, b + seg + j2, b + j2))
    ob = _mesh(k, V, F, color, rough, emit)
    if name:
        ob.name = name
    return ob


def _oval(ru, rv):
    return lambda th: ru * rv / math.sqrt((rv * math.cos(th)) ** 2 + (ru * math.sin(th)) ** 2)


def _peng_head(kk, col, g=1.0):
    """g: 조각을 띄우는 높이 배율 (작게 줄여 쓰는 아기 펭귄은 크게)."""
    _surf(kk, _head_surf, col, 0.65)
    # 하얀 얼굴: 이마 가운데가 살짝 파인 둥근 하트 꼴
    _patch(kk, _head_surf, (0, -0.1),
           lambda th: _oval(0.86, 0.62)(th) * (1 - 0.34 * math.exp(-((th - math.pi / 2) / 0.42) ** 2)), 0.065 * g, -0.05, BELLY, seg=72)
    for s in (-1, 1):
        _patch(kk, _head_surf, (s * 0.42, 0.06), _oval(0.19, 0.24), 0.125 * g, 0.03, EYE, rough=0.2)
        _patch(kk, _head_surf, (s * 0.42 + 0.045, 0.125), _oval(0.07, 0.075), 0.185 * g, 0.07 * g, WHITE, rough=0.3, emit=0.8, seg=24)
        _patch(kk, _head_surf, (s * 0.62, -0.24), _oval(0.11, 0.08), 0.115 * g, 0.03, BLUSH, rough=0.8, seg=32)
    kk.sphere(1.0, (0, 0.74, -0.09), ORANGE, scale=(0.19, 0.25, 0.095), rough=0.45)               # 윗부리
    kk.sphere(1.0, (0, 0.7, -0.17), ORANGE_DK, scale=(0.14, 0.18, 0.075), rough=0.45)             # 아랫부리
    for x, h, a in ((-0.1, 0.2, -0.5), (0.0, 0.27, 0.0), (0.1, 0.2, 0.5)):                        # 정수리 솜털 세 가닥
        _tube(kk, [(x * 0.6, -0.04, 0.54), (x * 1.1, -0.06, 0.54 + h * 0.6), (x * 1.1 + 0.12 * a, -0.02, 0.56 + h)],
              [0.09, 0.075, 0.03], col, sides=12, rough=0.7)


def _wing(kk, col):
    """날개 (어깨 = 원점, 아래로 늘어짐, x 방향이 얇음)."""
    _tube(kk, [(0, 0, 0.14), (0, 0, 0.08), (0, 0, -0.1), (0, 0, -0.35), (0, 0.02, -0.6), (0, 0.05, -0.8), (0, 0.08, -0.93), (0, 0.09, -0.98)],
          [0.03, 0.13, 0.21, 0.235, 0.21, 0.15, 0.08, 0.02], col, sides=20, rough=0.65, flat=0.36, up=(1, 0, 0))


def _foot(kk):
    kk.sphere(1.0, (0, 0, 0.1), ORANGE, scale=(0.2, 0.27, 0.1), rough=0.55)
    for x, y in ((-0.15, 0.2), (0.0, 0.27), (0.15, 0.2)):
        kk.sphere(1.0, (x, y, 0.09), ORANGE, scale=(0.095, 0.16, 0.085), rough=0.55)


class _Peng(object):
    """펭귄 한 마리: hip(몸 전체) > body, head, wing[+1/-1] / foot[+1/-1]."""

    def __init__(self, k, tag="peng", col=BACK, feet=True, g=1.0):
        self.wing, self.foot = {}, {}

        def body(kk):
            _surf(kk, _body_surf, col, 0.65)
            _patch(kk, _body_surf, (0, -0.12), lambda th: _oval(0.92, 0.98)(th), 0.07 * g, -0.05, BELLY, seg=72)
            _patch(kk, _body_surf, (0, 0.5), _oval(0.2, 0.13), 0.13 * g, 0.03, SPOT, seg=40)          # 목의 노란 반점
            kk.sphere(1.0, (0, -0.78, 0.36), col, scale=(0.19, 0.22, 0.1), rough=0.65)            # 꼬리

        def hip(kk):
            self.body = _pivot(kk, tag + "_body", (0, 0, 0), body)
            self.head = _pivot(kk, tag + "_head", (0, 0.02, 1.93), lambda q: _peng_head(q, col, g))
            for s in (-1, 1):
                self.wing[s] = _pivot(kk, tag + "_wing", (s * 0.72, 0, 1.36), lambda q: _wing(q, col), rot=(0, -s * 20, 0))
        self.hip = _pivot(k, tag + "_hip", (0, 0, 0), hip)
        if feet:
            for s in (-1, 1):
                self.foot[s] = _pivot(k, tag + "_foot", (s * 0.36, 0.3, 0), _foot, rot=(0, 0, -s * 14))

    def idle(self, ph=0.0, P=24, wings=(1, -1), tilt=8.0):
        """숨쉬기 + 고개 갸웃."""
        _cyc(self.hip, "scale", lambda u: (1 - 0.008 * _sin(u, 1, ph), 1 - 0.008 * _sin(u, 1, ph), 1 + 0.016 * _sin(u, 1, ph)), P)
        _cyc(self.head, "rotation_euler", lambda u: (2 * _sin(u, 1, ph + 0.25), tilt * _sin(u, 1, ph), 5 * _sin(u, 1, ph + 0.1)), P, deg=True)
        for s in wings:
            _cyc(self.wing[s], "rotation_euler", lambda u, s=s: (0, -s * (22 + 3 * _sin(u, 1, ph)), 0), P, deg=True)


def dr_peng(k):
    """펭귄 (키 2.6): 숨쉬며 고개를 갸웃 (24프레임 반복)."""
    _Peng(k).idle()


def dr_peng_walk(k):
    """뒤뚱뒤뚱 제자리 걷기 (16프레임 = 두 걸음 반복). 앞으로는 props 의 path 로 옮긴다 (한 바퀴에 약 0.9)."""
    p = _Peng(k)
    _cyc(p.hip, "rotation_euler", lambda u: (-3, 9 * _sin(u), 5 * _sin(u, 1, 0.25)), 16, 1, deg=True)
    _cyc(p.hip, "location", lambda u: (0.1 * _sin(u), 0, 0.05 + 0.05 * abs(_sin(u))), 16, 1)
    _cyc(p.head, "rotation_euler", lambda u: (3, -7 * _sin(u), 0), 16, 1, deg=True)
    for s in (-1, 1):
        # 몸이 +x 로 기울 때 (sin > 0) -x 발을 든다
        _cyc(p.foot[s], "location", lambda u, s=s: (s * 0.36, 0.3 + 0.22 * s * _sin(u, 1, 0.25), 0.2 * max(0.0, -s * _sin(u))), 16, 1)
        _cyc(p.foot[s], "rotation_euler", lambda u, s=s: (14 * max(0.0, -s * _sin(u)), 0, -s * 14), 16, 1, deg=True)
        _cyc(p.wing[s], "rotation_euler", lambda u, s=s: (0, -s * (38 + 10 * _sin(u, 2)), 0), 16, 1, deg=True)


def dr_peng_slide(k):
    """배를 깔고 미끄러지는 자세 (머리 +y, 날개 뒤로, 24프레임 가벼운 흔들림). 원점 = 몸 가운데 바닥."""
    p = _Peng(k, feet=False)

    def feet(kk):
        for s in (-1, 1):
            _pivot(kk, "peng_foot", (s * 0.34, 0.12, 0.2), _foot, rot=(-155, 0, s * 8))
    ft = _pivot(k, "peng_feet", (0, 0, 0), feet)
    ft.parent = p.hip
    _cyc(p.hip, "rotation_euler", lambda u: (-90 + 1.5 * _sin(u, 2), 3.5 * _sin(u), 2.5 * _sin(u, 1, 0.25)), 24, deg=True)
    _cyc(p.hip, "location", lambda u: (0.05 * _sin(u), -1.15, 0.955 + 0.02 * _sin(u, 2)), 24)
    _cyc(p.head, "rotation_euler", lambda u: (72 + 2 * _sin(u, 2), 0, -4 * _sin(u)), 24, deg=True)
    for s in (-1, 1):
        _cyc(p.wing[s], "rotation_euler", lambda u, s=s: (-16, -s * (34 + 5 * _sin(u, 2)), 0), 24, deg=True)


def dr_peng_flap(k):
    """신나서 날개 파닥파닥 (12프레임 반복, 살짝 통통)."""
    p = _Peng(k)
    _cyc(p.hip, "location", lambda u: (0, 0, 0.05 + 0.05 * _sin(u)), 12, 1)
    _cyc(p.head, "rotation_euler", lambda u: (7 + 2 * _sin(u), 0, 0), 12, 1, deg=True)
    for s in (-1, 1):
        _cyc(p.wing[s], "rotation_euler", lambda u, s=s: (0, -s * (80 + 36 * _sin(u, 1, 0.5)), 0), 12, 1, deg=True)


def dr_peng_point(k):
    """화면 왼쪽(+x) 날개로 앞을 가리킴 (24프레임 반복). 문을 가리키게 하려면 yaw 로 돌린다."""
    p = _Peng(k)
    p.idle(wings=(-1,), tilt=4.0)
    _cyc(p.wing[1], "rotation_euler", lambda u: (92 + 4 * _sin(u, 2), 0, -48), 24, deg=True)


def _foam(k, items, seed=1):
    for i, (x, y, z, r) in enumerate(items):
        k.sphere(r, (x, y, z), FOAM[(i + seed) % 2], rough=0.75, emit=0.12)


def dr_peng_bath(k):
    """욕조에 앉은 펭귄 (24프레임 반복): 원점 z = 물 위 면 (욕조 물 높이 1.7 에 놓기). 물 아래 0.7 은 물에 가려짐. 머리 위 거품 모자."""
    p = _Peng(k, feet=False)
    p.idle(wings=(-1,), tilt=6.0)
    _cyc(p.hip, "location", lambda u: (0, 0, -0.72 + 0.03 * _sin(u)), 24)
    _cyc(p.wing[1], "rotation_euler", lambda u: (0, -(62 + 12 * _sin(u, 2)), 0), 24, deg=True)

    def hat(kk):
        _foam(kk, [(0.0, -0.02, 0.62, 0.34), (0.34, 0.02, 0.52, 0.25), (-0.34, 0.0, 0.53, 0.26), (0.16, 0.26, 0.56, 0.23),
                   (-0.18, 0.25, 0.57, 0.22), (0.0, -0.32, 0.52, 0.28), (0.09, 0.02, 0.92, 0.23), (-0.05, 0.0, 1.14, 0.14)])
    h = _pivot(k, "peng_foamhat", (0, 0, 0), hat)
    h.parent = p.head
    r = random.Random(4)
    ring = []
    for i in range(15):                                                                        # 물 위 거품 (몸 둘레)
        a = TAU * i / 15 + r.uniform(-0.1, 0.1)
        d = r.uniform(1.12, 1.5)
        ring.append((d * math.cos(a), d * math.sin(a), 0.02 + r.uniform(0, 0.05), r.uniform(0.2, 0.34)))
    f = _pivot(k, "peng_foamring", (0, 0, 0), lambda kk: _foam(kk, ring, 0))
    _cyc(f, "location", lambda u: (0, 0, 0.025 * _sin(u, 1, 0.3)), 24)


def dr_peng_pair(k):
    """펭귄 다섯 마리 무리 (폭 약 8, 아기 펭귄 한 마리 포함, 저마다 다르게 숨쉼, 24프레임 반복)."""
    for i, (x, y, yaw, sc, col) in enumerate(((0.0, 0.3, 6, 1.0, BACK), (2.3, -0.7, -18, 0.93, BACK), (-2.2, -0.4, 22, 0.97, BACK),
                                              (1.15, 1.5, -8, 0.56, BACK_CHICK), (-3.9, -1.5, 30, 0.88, BACK))):
        _pivot(k, "flock_%d" % i, (x, y, 0), lambda kk, i=i, col=col, sc=sc: _Peng(kk, "flock%d" % i, col, g=min(1.6, 1 / sc)).idle(ph=i * 0.21), rot=(0, 0, yaw), scale=sc)


# ================================================================== 눈·모래·물
def dr_snow(k):
    """눈보라: 굵은 눈송이 60개가 비스듬히(화면 오른쪽 아래로) 흐름. 48프레임 이음매 없는 반복. 범위 [-20..20, -20..14, 0..18]."""
    r = random.Random(23)
    P = 48
    for i in range(60):
        rad = r.uniform(0.1, 0.2)
        dx, dy, dz = -r.uniform(13, 18), r.uniform(-1.5, 2.5), -r.uniform(7, 10)
        x0 = r.uniform(-20 - dx, 20)                         # 끝까지 가도 범위 안
        y0 = -19 + 31.0 * ((i * 0.618034) % 1.0)
        z0 = r.uniform(0.4 - dz, 17.8)
        off = (i * 0.7548777) % 1.0
        sway = r.uniform(0.2, 0.5)
        p = _pivot(k, "snow_%02d" % i, (0, 0, 0), lambda kk: kk.sphere(rad, (0, 0, 0), (SNOW, WHITE)[i % 2], rough=0.8, emit=0.35))

        def at(u):
            t = (u + off) % 1.0
            return t, (x0 + dx * t, y0 + dy * t + sway * math.sin(TAU * t), z0 + dz * t)
        L, S = [], []
        o = int(round(off * P))
        for f in range(P + 1):
            t = ((f + o) % P) / (P - 1.0)                    # t 0 과 1 은 이웃 프레임이고 둘 다 크기 0 이라 자리 바꿈이 안 보임
            s = min(1.0, t / 0.12, (1 - t) / 0.12)
            L.append((1 + f, (x0 + dx * t, y0 + dy * t + sway * math.sin(TAU * t), z0 + dz * t)))
            S.append((1 + f, (max(0.0, s),) * 3))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", S, "LINEAR", cyc=True)


def _fly(k, name, p0, v, g, r, col, f0, f1, emit=0.2, grow=0.25, floor=None, drag=1.6, squash=1.0, lump=None):
    """f0 에 p0 에서 튀어나와 f1 에 작아지며 사라지는 덩어리. 공기 저항으로 부드럽게 느려지고 g 로 떨어짐."""
    def shape(kk):
        kk.sphere(r, (0, 0, 0), col, scale=(1, 1, squash), rough=0.85, emit=emit)
        if lump is not None:                                  # 뭉게뭉게: 둘레에 작은 덩이를 붙임
            q = random.Random(lump)
            for i in range(6):
                a, b = TAU * i / 6 + q.uniform(-0.3, 0.3), q.uniform(-0.7, 0.9)
                kk.sphere(r * q.uniform(0.45, 0.66), (0.78 * r * math.cos(a) * math.cos(b), 0.78 * r * math.sin(a) * math.cos(b), 0.78 * r * math.sin(b)),
                          col, rough=0.85, emit=emit)
    p = _pivot(k, name, p0, shape)
    L, S = [], []
    n = f1 - f0
    for j in range(n + 1):
        t = j / n
        e = (1 - math.exp(-drag * t)) / (1 - math.exp(-drag))
        z = p0[2] + v[2] * e - g * t * t
        if floor is not None:
            z = max(z, floor)
        L.append((f0 + j, (p0[0] + v[0] * e, p0[1] + v[1] * e, z)))
        s = min(1.0, t / grow) if t < 1 - 0.35 else (1 - t) / 0.35
        s = s * s * (3 - 2 * s)
        S.append((f0 + j, (s, s, s)))
    _keys(p, "location", L, "LINEAR")
    _keys(p, "scale", S, "LINEAR")


def _door_burst(k, tag, seed, puffs, grains, cols, reach, zr=(0.5, 6.4), g=(1.5, 5.0), emit=0.2):
    """문(폭 약 4, 높이 7)에서 앞(+y)으로 확 쏟아짐 1->24."""
    r = random.Random(seed)
    for i in range(puffs):                                    # 큰 뭉치
        x, z = r.uniform(-1.4, 1.4), zr[0] + 0.5 + (zr[1] - zr[0] - 0.8) * ((i * 0.618) % 1.0)
        rad = r.uniform(0.42, 0.75)
        _fly(k, "%s_puff%02d" % (tag, i), (x, -0.4, z), (x * r.uniform(0.8, 1.7), r.uniform(0.35, 0.8) * reach, r.uniform(-0.3, 0.9)),
             r.uniform(0.3, 1.2), rad, cols[i % len(cols)], 1 + i % 5, 18 + i % 7, emit, grow=0.4, floor=rad * 0.35, lump=seed * 100 + i)
    for i in range(grains):                                   # 작은 덩이
        x, z = r.uniform(-1.8, 1.8), r.uniform(*zr)
        rad = r.uniform(0.13, 0.28)
        _fly(k, "%s_bit%02d" % (tag, i), (x, -0.2, z), (x * r.uniform(0.9, 2.6), r.uniform(0.55, 1.15) * reach, r.uniform(-0.2, 2.0)),
             r.uniform(*g), rad, cols[(i + 1) % len(cols)], 1 + i % 7, 17 + i % 8, emit, floor=rad * 0.5)


def dr_snow_burst(k):
    """문에서 눈이 앞(+y)으로 확 쏟아짐 (1->24프레임, 문 바닥 가운데 = 원점, 앞으로 약 11)."""
    _door_burst(k, "snowb", 5, 14, 38, (SNOW, WHITE, SNOW_LT), 10.0, emit=0.3)


def dr_sand_burst(k):
    """문에서 모래가 앞(+y)으로 확 쏟아짐 (1->24프레임, 낮고 묵직하게, 앞으로 약 9)."""
    _door_burst(k, "sandb", 9, 16, 36, SAND, 8.0, zr=(0.3, 4.6), g=(2.5, 6.0), emit=0.08)


def dr_splash(k):
    """물보라 (1->24프레임, 바닥·물 위 원점, 지름 약 7, 높이 약 5): 가운데 물기둥 + 왕관처럼 튀는 굵은 물방울."""
    r = random.Random(14)
    for i in range(9):                                        # 가운데 굵은 덩이
        a = TAU * i / 9
        _fly(k, "spl_core%02d" % i, (0.35 * math.cos(a), 0.35 * math.sin(a), -0.2), (0.7 * math.cos(a), 0.7 * math.sin(a), r.uniform(3.4, 6.0)),
             r.uniform(4.5, 6.2), r.uniform(0.38, 0.6), WATER[i % 2], 1 + i % 3, 17 + i % 5, 0.3, squash=1.7)
    for i in range(34):
        a = TAU * i / 34 + r.uniform(-0.1, 0.1)
        d = r.uniform(1.8, 3.4)
        _fly(k, "spl_drop%02d" % i, (0.7 * math.cos(a), 0.7 * math.sin(a), -0.1), (d * math.cos(a), d * math.sin(a), r.uniform(3.0, 6.5)),
             r.uniform(5.0, 7.4), r.uniform(0.14, 0.3), WATER[i % 3], 1 + i % 4, 18 + i % 7, 0.3, squash=1.35)


# ================================================================== 숫자판·시계
def _timer(k, digits):
    """하늘에 뜬 금빛 테 숫자판 (폭 9, 높이 3.4, 원점 = 가운데, 48프레임 가볍게 떠 있음)."""
    def b(kk):
        _plate(kk, 9.0, 3.4, 0.6, GOLD, y=0.0, r=0.75, rough=0.3, emit=0.25)
        _plate(kk, 8.3, 2.7, 0.5, NAVY, y=0.15, r=0.5, rough=0.5)                              # 앞면 0.40
        for s in (-1, 1):
            kk.sphere(0.34, (s * 4.5, 0, 0), GOLD_HI, rough=0.3, emit=0.3)
        for i, grp in enumerate(digits.split(":")):
            cx = 2.72 * (1 - i)                                                                # +x = 화면 왼쪽
            _plate(kk, 2.3, 2.1, 0.3, NAVY_LT, cx=cx, y=0.33, r=0.32, rough=0.5)               # 앞면 0.48
            for j, ch in enumerate(grp):
                _txt(kk, ch, (cx + 0.54 * (1 - 2 * j), 0.52, 0.0), 1.78, GOLD_HI, emit=1.1, extrude=0.08)
            if i < 2:
                for z in (0.42, -0.42):
                    kk.sphere(0.17, (cx - 1.36, 0.42, z), GOLD_HI, rough=0.4, emit=0.9)
    p = _pivot(k, "timer_float", (0, 0, 0), b)
    _cyc(p, "location", lambda u: (0, 0, 0.1 * _sin(u)), 48)


def dr_timer_10(k):
    """남은 시간 00:10:00."""
    _timer(k, "00:10:00")


def dr_timer_1(k):
    """남은 시간 00:01:00."""
    _timer(k, "00:01:00")


def dr_timer_3(k):
    """남은 시간 00:00:03."""
    _timer(k, "00:00:03")


def dr_clock(k):
    """자정을 가리키는 큰 둥근 시계 (지름 8, 원점 = 가운데, +y 를 봄)."""
    k.cyl(3.75, 0.7, (0, 0, 0), GOLD_DK, rot=(90, 0, 0), sides=72, rough=0.35, bevel=0.08)
    k.torus(3.62, 0.38, (0, 0.3, 0), GOLD, rot=(90, 0, 0), seg=72, ring=16, rough=0.3, emit=0.2)
    k.cyl(3.4, 0.3, (0, 0.32, 0), "#fff6dc", rot=(90, 0, 0), sides=72, rough=0.7, bevel=0.03)     # 앞면 0.47
    for h in range(12):
        a = TAU * h / 12
        if h % 3 == 0:
            _txt(k, ("12", "3", "6", "9")[h // 3], (-2.6 * math.sin(a), 0.54, 2.6 * math.cos(a)), 1.25, NAVY, extrude=0.06)
        else:
            k.sphere(1.0, (-2.75 * math.sin(a), 0.47, 2.75 * math.cos(a)), GOLD_DK, scale=(0.17, 0.12, 0.17), rough=0.4)
    k.box((0.42, 0.12, 1.75), (0, 0.64, 0.6), NAVY, rough=0.4, bevel=0.05)                       # 시침 (앞면 0.70)
    k.box((0.22, 0.12, 2.35), (0, 0.84, 0.75), RED, rough=0.4, bevel=0.04)                       # 분침 (앞면 0.90)
    k.sphere(1.0, (0, 0.84, 0), GOLD, scale=(0.36, 0.24, 0.36), rough=0.3, emit=0.2)


# ================================================================== 뉴스
def _tint(c, t):
    """색 c 를 흰색 쪽으로 t 만큼 밝게."""
    v = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(round(q + (255 - q) * t)) for q in v)


def _door_icon(k, cx, cz, h, y, col, rot=0.0, th=0.12):
    """정면을 보는 굵은 문 그림 (y = 뒷면 자리, 앞으로 0.3 쯤 도톰)."""
    w = h * 0.6

    def b(kk):
        _plate(kk, w, h, th, "#fff4d6", y=th / 2, r=0.08 * h, rough=0.6)
        _plate(kk, w * 0.76, h * 0.86, th, col, y=th / 2 + 0.07, cz=-h * 0.015, r=0.05 * h, rough=0.6)
        for z in (0.2, -0.2):
            _plate(kk, w * 0.46, h * 0.27, th, _tint(col, 0.5), y=th / 2 + 0.13, cz=h * z, r=0.04 * h, rough=0.6)
        kk.sphere(h * 0.05, (-w * 0.3, th + 0.1, 0), GOLD, rough=0.3)
    return _pivot(k, "door_icon", (cx, y, cz), b, rot=(0, rot, 0))


def dr_tv(k):
    """뉴스가 나오는 TV (폭 4.4, 높이 3.5, 바닥 원점: 낮은 장 위에 놓기). 화면: 색색의 문 셋 + 붉은 띠 "속보"."""
    k.cyl(1.0, 0.16, (0, 0, 0.08), "#2a2f3b", sides=40, rough=0.4, bevel=0.04)
    k.box((0.6, 0.34, 0.6), (0, -0.06, 0.38), "#2a2f3b", rough=0.4)
    _plate(k, 4.4, 2.95, 0.4, "#20242e", cz=2.0, r=0.22, rough=0.35)                             # 앞면 0.20
    _plate(k, 4.0, 2.55, 0.2, "#5aa9ee", y=0.17, cz=2.0, r=0.12, rough=0.5, emit=0.45)           # 앞면 0.27
    for x, z, h, c, a in ((1.2, 2.42, 1.3, "#ff7f7a", 9), (0.0, 2.5, 1.45, "#58c98a", 0), (-1.2, 2.42, 1.3, "#ffc94a", -9)):
        _door_icon(k, x, z, h, 0.25, c, rot=a, th=0.08)
    _plate(k, 4.0, 0.84, 0.2, RED, y=0.42, cz=1.15, r=0.1, rough=0.5, emit=0.4)                  # 앞면 0.52
    _txt(k, "속보", (0, 0.55, 1.15), 0.78, WHITE, emit=1.1, extrude=0.05)


def dr_news_desk(k):
    """뉴스 스튜디오: 앵커 책상 + 뒤 배경판 (폭 16, 높이 10). 앵커는 (0, -0.9, 0) 에 세우면 책상 뒤에 섬."""
    _plate(k, 16.0, 10.0, 0.5, WALL, y=-3.4, cz=5.0, r=0.3, rough=0.7)                           # 앞면 -3.15
    _plate(k, 8.8, 9.0, 0.3, WALL_LT, y=-3.2, cz=5.2, r=0.7, rough=0.7)                          # 앞면 -3.05
    _plate(k, 8.0, 4.0, 0.3, RED, y=-3.05, cz=7.45, r=0.5, rough=0.6, emit=0.15)                 # 앞면 -2.90
    _txt(k, "모든 문이", (0, -2.85, 8.33), 1.75, WHITE, emit=1.0, extrude=0.08)
    _txt(k, "뒤섞였다", (0, -2.85, 6.55), 1.75, "#ffe36a", emit=1.0, extrude=0.08)
    for x, z, c, a in ((6.15, 6.9, "#ff8a80", 8), (6.15, 2.9, "#ffd257", -6), (-6.15, 6.9, "#6fd39a", -8), (-6.15, 2.9, "#c39bf0", 6)):
        _door_icon(k, x, z, 3.1, -3.13, c, rot=a, th=0.16)
    _plate(k, 7.6, 2.3, 1.5, "#eef3fb", y=0.9, cz=1.15, r=0.25, rough=0.5)                       # 책상 몸 (앞면 1.65)
    k.box((8.4, 1.9, 0.28), (0, 0.9, 2.42), "#fbfdff", rough=0.35, bevel=0.08)
    _plate(k, 5.4, 1.2, 0.3, RED, y=1.6, cz=1.2, r=0.25, rough=0.5, emit=0.15)                   # 앞면 1.75
    _txt(k, "속보", (0, 1.8, 1.2), 1.05, WHITE, emit=1.0, extrude=0.07)
    k.box((1.2, 0.8, 0.12), (1.9, 0.8, 2.66), "#dfe7f3", rot=(0, 0, 8), rough=0.8, bevel=0.03)   # 원고


# ================================================================== 전구·끈·전화
def dr_bulb(k):
    """번쩍 떠오르는 전구 (1->8프레임에 통 하고 떠오름, 그 뒤 빛줄기 24프레임 맥박). 높이 약 3.4, 원점 = 아래 끝 (머리 위에 놓기)."""
    def bulb(kk):
        _lathe(kk, [(0.0, 0.62), (0.3, 0.62), (0.34, 0.8), (0.46, 1.05), (0.66, 1.32), (0.78, 1.62), (0.78, 1.9), (0.66, 2.2),
                    (0.44, 2.41), (0.2, 2.5), (0.0, 2.52)], "#ffe04a", sides=40, rough=0.25, emit=0.75)
        _lathe(kk, [(0.0, 0.0), (0.16, 0.02), (0.22, 0.12), (0.31, 0.16), (0.31, 0.68), (0.0, 0.68)], "#8d98ab", sides=32, rough=0.35)
        for z in (0.24, 0.4, 0.56):
            kk.torus(0.31, 0.075, (0, 0, z), "#b9c3d2", seg=32, ring=10, rough=0.3)
        kk.sphere(1.0, (0.34, 0.62, 2.0), WHITE, scale=(0.13, 0.1, 0.2), rough=0.3, emit=0.9)

    def rays(kk):
        for i in range(7):
            a = math.radians(-105 + 35 * i)
            s, c = math.sin(a), math.cos(a)
            L = 0.62 if i % 2 else 0.46
            _tube(kk, [((1.12 + L * t) * s, 0, (1.12 + L * t) * c) for t in (0.0, 0.12, 0.5, 0.88, 1.0)], [0.05, 0.11, 0.13, 0.11, 0.05],
                  "#ffd22e", sides=14, rough=0.4, emit=0.9)
    st = {}

    def allb(kk):
        bulb(kk)
        st["r"] = _pivot(kk, "bulb_rays", (0, 0, 1.75), rays)
    p = _pivot(k, "bulb_pop", (0, 0, 0), allb)
    _cyc(st["r"], "scale", lambda u: (1 + 0.07 * _sin(u),) * 3, 24)
    _keys(p, "scale", [(1, (0, 0, 0)), (3, (0.62,) * 3), (5, (1.1,) * 3), (6, (1.12,) * 3), (8, (1.0,) * 3)], "LINEAR")
    _keys(p, "location", [(1, (0, 0, -0.9)), (3, (0, 0, -0.3)), (5, (0, 0, 0.1)), (6, (0, 0, 0.1)), (8, (0, 0, 0))], "LINEAR")


def dr_heart_line(k):
    """지오와 문을 잇는 굵은 금빛 끈: 원점에서 -y 로 길이 12, 부드럽게 출렁 (48프레임 반복). 빛 구슬 셋이 끈을 따라 문 쪽으로 흐름.
    가슴 높이에 놓기 (예 z 2.6). 양 끝은 움직이지 않음. 길이는 scale 이나 yaw 로 맞춘다."""
    Ln, N, W = 12.0, 48, 1.5

    def env(t):
        return min(1.0, t / 0.25, (1 - t) / 0.25) ** 2 * (3 - 2 * min(1.0, t / 0.25, (1 - t) / 0.25))

    def off(t, u):
        e = env(t)
        return 0.26 * e * math.sin(TAU * (W * t - u) + 0.8), 0.42 * e * math.sin(TAU * (W * t - u))

    def pts(u):
        return [(off(i / N, u)[0], -Ln * i / N, off(i / N, u)[1]) for i in range(N + 1)]
    # 출렁임 = 사인 + 코사인 두 모양의 합이라 모양 키 두 개로 정확히 이어짐
    ob = _tube(k, [(0, -Ln * i / N, 0) for i in range(N + 1)], [0.16] + [0.25] * (N - 1) + [0.16], GOLD, sides=16, rough=0.35, emit=0.55)
    ob.name = "heart_cord"
    ob.shape_key_add(name="Basis")
    for nm, u in (("a", 0.0), ("b", -0.25)):
        sk = ob.shape_key_add(name=nm)
        sk.slider_min, sk.slider_max = -1.0, 1.0
        for v in sk.data:
            t = min(1.0, max(0.0, -v.co.y / Ln))
            dx, dz = off(t, u)
            v.co.x += dx
            v.co.z += dz
    kb = ob.data.shape_keys
    for nm, fn in (("a", lambda u: math.cos(TAU * u)), ("b", lambda u: -math.sin(TAU * u))):
        for j in range(25):
            kb.key_blocks[nm].value = fn(j / 24)
            kb.key_blocks[nm].keyframe_insert("value", frame=1 + 2 * j)
    T._interp(kb, "LINEAR", True)
    for i in range(3):
        p = _pivot(k, "heart_bead%d" % i, (0, 0, 0), lambda kk: kk.sphere(0.42, (0, 0, 0), GOLD_HI, rough=0.3, emit=0.9))
        L, S = [], []
        for f in range(49):
            t = ((f + 16 * i) % 48) / 47.0
            dx, dz = off(t, f / 48.0)
            s = min(1.0, t / 0.12, (1 - t) / 0.12)
            L.append((1 + f, (dx, -Ln * t, dz)))
            S.append((1 + f, (max(0.0, s),) * 3))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", S, "LINEAR", cyc=True)


def dr_phone(k):
    """휴대폰 (손 소품, 0.62 x 0.2 x 1.12): 화면은 든 사람 쪽(-y), 뒷면은 +y. 화면에 통화 그림."""
    _plate(k, 0.62, 1.12, 0.14, "#f6a13c", cz=0.56, r=0.12, rough=0.45)
    _plate(k, 0.52, 1.0, 0.1, "#8fe0ff", y=-0.07, cz=0.56, r=0.08, rough=0.4, emit=0.7)          # 화면 앞면 -0.12
    k.sphere(1.0, (0, -0.12, 0.74), WHITE, scale=(0.13, 0.05, 0.13), rough=0.5, emit=0.7)
    k.sphere(1.0, (0, -0.12, 0.3), RED, scale=(0.09, 0.05, 0.09), rough=0.5, emit=0.4)
    k.sphere(1.0, (0.16, 0.07, 0.94), "#2a2f3b", scale=(0.085, 0.06, 0.085), rough=0.3)          # 뒷면 카메라


# ------------------------------------------------------------------ 목록
NAMES = ("dr_peng dr_peng_walk dr_peng_slide dr_peng_flap dr_peng_point dr_peng_bath dr_peng_pair dr_snow dr_snow_burst dr_sand_burst "
         "dr_splash dr_timer_10 dr_timer_1 dr_timer_3 dr_clock dr_tv dr_news_desk dr_bulb dr_heart_line dr_phone").split()
_NOSHADOW = set("dr_snow dr_bulb dr_heart_line dr_timer_10 dr_timer_1 dr_timer_3".split())     # 빛·하늘 소품은 바닥에 그림자를 안 만듦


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

_P = dict(size=(2.2, 2.0, 2.75))
_TM = dict(size=(9.6, 1.0, 3.6))
SIZES = {
    "dr_peng": dict(_P), "dr_peng_walk": dict(size=(2.6, 2.0, 2.8)), "dr_peng_slide": dict(size=(2.6, 3.4, 1.9)),
    "dr_peng_flap": dict(size=(3.4, 2.0, 2.9)), "dr_peng_point": dict(size=(2.3, 2.6, 2.75)), "dr_peng_bath": dict(size=(3.4, 3.2, 2.5)),
    "dr_peng_pair": dict(size=(8.0, 5.0, 2.8)), "dr_snow": dict(size=(40.0, 34.0, 18.0)), "dr_snow_burst": dict(size=(9.0, 12.0, 7.5)),
    "dr_sand_burst": dict(size=(9.0, 10.0, 6.0)), "dr_splash": dict(size=(7.0, 7.0, 5.0)), "dr_timer_10": dict(_TM), "dr_timer_1": dict(_TM),
    "dr_timer_3": dict(_TM), "dr_clock": dict(size=(8.0, 1.6, 8.0)), "dr_tv": dict(size=(4.4, 2.0, 3.5)), "dr_news_desk": dict(size=(16.0, 5.6, 10.0)),
    "dr_bulb": dict(size=(3.6, 1.6, 3.5)), "dr_heart_line": dict(size=(1.1, 12.0, 1.4)), "dr_phone": dict(size=(0.62, 0.2, 1.12), hand=True),
}
