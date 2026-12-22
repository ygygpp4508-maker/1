# -*- coding: utf-8 -*-
"""24편 "무인도에 라이벌과 단둘이 떨어졌다" 섬 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 게임·애니·상표의 캐릭터·로고·UI 를 닮지 않은 창작 소품. 글씨는 Black Han Sans (OFL).

dr_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (mu_isle_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay 또는 shift_keys(root, n).

반짝임(z-fighting) 방지: 겹치는 부품은 0.04 이상 띄우거나 둥근 면으로 만든다. 가는 선·촘촘한 무늬·반투명 재질 없음. 사라짐은 크기 0.
"""
import math
import random

import dr_props as D
import game_props as G
import tw_props as T

_tube, _plate, _lathe, _mesh = G._tube, G._plate, G._lathe, G._mesh
_keys, _pivot, _txt = T._keys, T._pivot, T._txt
_cyc, _sin, _surf, _patch, _oval, _fly = D._cyc, D._sin, D._surf, D._patch, D._oval, D._fly
shift_keys = T.shift_keys
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
FUR, FUR_DK, FUR_LT = "#9a6440", "#6b4028", "#c08a5c"
SNOUT, NOSTRIL, TUSK, HOOF = "#e8a88c", "#7a4336", "#fff6e0", "#4a3128"
EYE, WHITE = "#1c2130", "#ffffff"
WATER = ("#7fd4f7", "#d4f3ff", "#4fb6ea")
SEA_DK, SEA_MD, SEA_LT, FOAM, FOAM2 = "#1f6fa8", "#2f93c8", "#5fc0e4", "#ffffff", "#e2f4fd"
RAIN = "#cfe6f7"
LEAF, LEAF_LT, LEAF_DK, VEIN = "#4fae4a", "#7cc95a", "#3a8f43", "#b5e07f"
ORANGE, ORANGE_DK, HULL_W, NAVY = "#ff7a26", "#e05c12", "#f8fafc", "#1d2746"
GOLD, GOLD_HI = "#ffbf2e", "#fff0a8"
SKIN, SKIN_LN = "#ffd2a6", "#a8623a"
SAND_DK, SAND_RIM = "#a9763f", "#fbe6b8"


def _mix(a, b, t):
    return a + (b - a) * t


def _ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ================================================================== 멧돼지
def _boar_body(a, p):
    c, s = math.cos(p), math.sin(p)
    y = math.cos(a) * c
    r = 1.0 + 0.08 * y                                            # 어깨 쪽이 조금 더 두툼
    return (0.98 * r * c * math.sin(a), 1.4 * y, 1.52 + 0.88 * r * s)


def _boar_headS(a, p):
    c = math.cos(p)
    return (0.8 * c * math.sin(a), 0.74 * c * math.cos(a), 0.74 * math.sin(p))


def _tuft(k, base, tip, r, col):
    """도톰한 털 가닥 (끝은 둥글게)."""
    P = [tuple(_mix(base[i], tip[i], t) + (0.0 if i != 2 else 0.1 * math.sin(math.pi * t)) for i in range(3)) for t in (0, 0.3, 0.6, 0.85, 1.0)]
    _tube(k, P, [r * 0.9, r, r * 0.78, r * 0.45, r * 0.16], col, sides=14, rough=0.8)


def _boar_head(k):
    _surf(k, _boar_headS, FUR, 0.75)
    for s in (-1, 1):
        _patch(k, _boar_headS, (s * 0.56, 0.2), _oval(0.17, 0.22), 0.09, -0.02, EYE, rough=0.2)
        _patch(k, _boar_headS, (s * 0.5, 0.28), _oval(0.06, 0.07), 0.15, 0.03, WHITE, rough=0.3, emit=0.8, seg=24)
        _patch(k, _boar_headS, (s * 0.92, -0.12), _oval(0.15, 0.1), 0.08, -0.02, "#f0a08c", rough=0.8, seg=32)
        _tube(k, [(s * 0.34, 0.46, 0.5), (s * 0.5, 0.52, 0.6), (s * 0.68, 0.46, 0.6)], [0.05, 0.085, 0.045], FUR_DK, sides=12, rough=0.8)   # 눈썹
        _tube(k, [(s * 0.5, -0.12, 0.42), (s * 0.64, -0.14, 0.66), (s * 0.76, -0.14, 0.88), (s * 0.84, -0.12, 1.02)],
              [0.2, 0.25, 0.17, 0.04], FUR, sides=18, rough=0.8, flat=0.5, up=(0, 1, 0))                                                # 귀
        _tube(k, [(s * 0.58, 0.0, 0.52), (s * 0.67, 0.0, 0.7), (s * 0.755, -0.01, 0.86)], [0.08, 0.14, 0.05], SNOUT, sides=14, rough=0.8, flat=0.45, up=(0, 1, 0))
        _tube(k, [(s * 0.33, 0.92, -0.3), (s * 0.47, 1.0, -0.26), (s * 0.55, 1.04, -0.1), (s * 0.55, 1.04, 0.08)],
              [0.1, 0.105, 0.075, 0.025], TUSK, sides=14, rough=0.35)                                                                   # 작은 엄니
    _tube(k, [(0, 0.5, -0.12), (0, 0.75, -0.13), (0, 1.0, -0.14), (0, 1.13, -0.14), (0, 1.2, -0.14)], [0.5, 0.46, 0.42, 0.42, 0.34], FUR_LT, sides=28, rough=0.7)
    k.sphere(1.0, (0, 1.2, -0.12), SNOUT, scale=(0.4, 0.14, 0.33), rough=0.5)
    for s in (-1, 1):
        k.sphere(1.0, (s * 0.15, 1.315, -0.11), NOSTRIL, scale=(0.075, 0.05, 0.11), rough=0.6)
    for x, y, z, w in ((0.0, 0.18, 1.0, 0.17), (0.17, 0.08, 0.95, 0.15), (-0.17, 0.08, 0.95, 0.15)):                                      # 앞머리 털
        _tuft(k, (x * 0.8, y - 0.12, 0.62), (x * 1.25, y + 0.12, z), w, FUR_DK)


def _boar_leg(k):
    k.sphere(1.0, (0, 0, -0.02), FUR, scale=(0.33, 0.36, 0.42), rough=0.8)
    _tube(k, [(0, 0, 0.1), (0, 0, -0.2), (0, 0, -0.55), (0, 0, -0.68)], [0.27, 0.27, 0.225, 0.215], FUR, sides=20, rough=0.8)
    _lathe(k, [(0, -0.9), (0.2, -0.9), (0.255, -0.86), (0.25, -0.68), (0.2, -0.62), (0, -0.62)], HOOF, sides=24, rough=0.5)


class _Boar(object):
    """hip(몸) > head, tail / leg[(좌우, 앞뒤)]"""

    def __init__(self, k):
        self.leg = {}

        def body(kk):
            _surf(kk, _boar_body, FUR, 0.8)
            _patch(kk, _boar_body, (math.pi, -0.95), lambda th: 0.5, 0.05, -0.05, FUR_LT, seg=40)
            for i in range(8):                                                       # 등의 갈기
                y = 0.98 - 0.28 * i
                z = 1.52 + 0.9 * math.sqrt(max(0.05, 1 - (y / 1.42) ** 2))
                h = 0.4 - 0.022 * i
                _tuft(kk, (0, y, z - 0.18), (0, y - 0.36, z + h), 0.21, FUR_DK)
            self.head = _pivot(kk, "boar_head", (0, 1.28, 1.78), _boar_head)

            def tail(q):
                _tube(q, [(0, 0.1, 0), (0, -0.16, 0.06), (0.02, -0.34, -0.06), (0.02, -0.42, -0.24)], [0.09, 0.085, 0.075, 0.06], FUR, sides=12, rough=0.8)
                q.sphere(1.0, (0.02, -0.43, -0.33), FUR_DK, scale=(0.12, 0.12, 0.17), rough=0.8)
            self.tail = _pivot(kk, "boar_tail", (0, -1.34, 1.72), tail)
        self.hip = _pivot(k, "boar_hip", (0, 0, 0), body)
        for s in (-1, 1):
            for f in (-1, 1):
                self.leg[s, f] = _pivot(k, "boar_leg", (s * 0.52, 0.72 * f, 0.9), _boar_leg)


def mu_boar(k):
    """통통한 멧돼지 (높이 3, 머리 +y): 숨쉬며 고개를 갸웃, 꼬리 살랑 (24프레임 반복)."""
    b = _Boar(k)
    _cyc(b.hip, "scale", lambda u: (1 + 0.01 * _sin(u), 1, 1 + 0.014 * _sin(u)), 24)
    _cyc(b.head, "rotation_euler", lambda u: (2.5 * _sin(u, 1, 0.2), 5 * _sin(u), 4 * _sin(u, 1, 0.1)), 24, deg=True)
    _cyc(b.tail, "rotation_euler", lambda u: (0, 0, 26 * _sin(u, 2)), 24, deg=True)


def mu_boar_run(k):
    """제자리 달리기 (12프레임 = 한 번 껑충 반복). 앞으로는 props 의 path 로 옮긴다 (한 바퀴에 약 3.5)."""
    b = _Boar(k)
    _cyc(b.hip, "location", lambda u: (0, 0, 0.2 + 0.16 * _sin(u, 1, 0.1)), 12, 1)
    _cyc(b.hip, "rotation_euler", lambda u: (6 * _sin(u, 1, 0.3), 0, 0), 12, 1, deg=True)
    _cyc(b.head, "rotation_euler", lambda u: (-6 - 5 * _sin(u, 1, 0.3), 0, 0), 12, 1, deg=True)
    _cyc(b.tail, "rotation_euler", lambda u: (-40 + 14 * _sin(u), 0, 0), 12, 1, deg=True)
    for (s, f), lg in b.leg.items():
        ph = (0.0 if f > 0 else 0.45) + (0.07 if s > 0 else 0.0)
        _cyc(lg, "rotation_euler", lambda u, ph=ph: (44 * _sin(u, 1, ph), 0, 0), 12, 1, deg=True)
        _cyc(lg, "location", lambda u, ph=ph, s=s, f=f: (s * 0.52, 0.72 * f, 1.06 + 0.16 * _sin(u, 1, 0.1) + 0.12 * max(0.0, _sin(u, 1, ph + 0.25))), 12, 1)


# ================================================================== 물고기·물보라
FISH = (("#5b8fc4", "#eef6fb"), ("#e58a4a", "#fff3dc"), ("#5fae9c", "#f0faf4"))


def _fish(k, col, belly, sc=1.0):
    """물고기 (머리 +y, 길이 약 1.7 * sc, 가운데 원점). 꼬리 pivot 을 돌려준다."""
    st = {}

    def S(a, p):
        c = math.cos(p)
        y = math.cos(a) * c
        w = 1 - 0.28 * max(0.0, -y)
        return (0.24 * w * c * math.sin(a), 0.72 * y, 0.34 * w * math.sin(p))

    def b(kk):
        _surf(kk, S, col, 0.35, seg=40, rows=20)
        _patch(kk, S, (0, -0.62), _oval(1.1, 0.42), 0.035, -0.05, belly, rough=0.4)
        for s in (-1, 1):
            _patch(kk, S, (s * 0.42, 0.18), _oval(0.17, 0.26), 0.05, -0.01, WHITE, rough=0.3, seg=28)
            _patch(kk, S, (s * 0.42, 0.18), _oval(0.09, 0.14), 0.1, -0.02, EYE, rough=0.2, seg=24)
            _tube(kk, [(s * 0.2, 0.12, -0.06), (s * 0.34, 0.0, -0.12), (s * 0.44, -0.16, -0.18)], [0.06, 0.13, 0.05], col, sides=12, rough=0.4, flat=0.4)
        _tube(kk, [(0, 0.24, 0.26), (0, 0.04, 0.42), (0, -0.2, 0.44), (0, -0.4, 0.3)], [0.05, 0.13, 0.13, 0.05], col, sides=12, rough=0.4, flat=0.4, up=(1, 0, 0))

        def tail(q):
            _tube(q, [(0, 0.16, 0), (0, -0.05, 0), (0, -0.2, 0)], [0.12, 0.12, 0.1], col, sides=14, rough=0.4, flat=0.7, up=(1, 0, 0))
            for s in (-1, 1):
                _tube(q, [(0, -0.12, s * 0.02), (0, -0.28, s * 0.16), (0, -0.45, s * 0.31), (0, -0.55, s * 0.38)], [0.09, 0.14, 0.12, 0.04], col, sides=12, rough=0.4,
                      flat=0.4, up=(1, 0, 0))
        st["t"] = _pivot(kk, "fish_tail", (0, -0.66, 0), tail)
    p = _pivot(k, "fish_body", (0, 0, 0), b, scale=sc)
    return p, st["t"]


def mu_fish_swim(k):
    """물속 물고기 3마리가 맴돎 (헤엄 48프레임, 한 바퀴 96프레임, 이음매 없이 반복). 원점 = 물 바닥(z 0), 물 면 z 0.55 위로 등과 등지느러미가 보임. 반지름 약 2.6."""
    for i, (R, a0, sc) in enumerate(((1.15, 20, 0.95), (1.85, 150, 1.05), (2.5, 265, 1.0))):
        def one(kk, i=i, R=R, sc=sc):
            p, t = _fish(kk, *FISH[i], sc=sc)
            p.location = (R, 0, 0)
            _cyc(p, "location", lambda u: (R, 0, 0.5 + 0.06 * _sin(u, 2, i * 0.3)), 48)
            _cyc(p, "rotation_euler", lambda u: (0, 0, 9 + 7 * _sin(u, 4, i * 0.2)), 48, deg=True)
            _cyc(t, "rotation_euler", lambda u: (0, 0, 26 * _sin(u, 4, i * 0.2 - 0.2)), 48, deg=True)
        o = _pivot(k, "fish_orbit%d" % i, (0, 0, 0), one)
        _keys(o, "rotation_euler", [(1, (0, 0, a0)), (97, (0, 0, a0 + 360))], "LINEAR", cyc=True, deg=True)


def _splash(k, tag, seed, core, drops, H, Rr, r0, f1, sheet=0):
    """물보라: 가운데 굵은 물기둥 + 왕관처럼 튀는 물방울 + 물 면을 따라 퍼지는 거품."""
    r = random.Random(seed)
    for i in range(core):
        a = TAU * i / core + r.uniform(-0.15, 0.15)
        d = 0.3 * r0 * 2
        _fly(k, "%s_core%02d" % (tag, i), (d * math.cos(a), d * math.sin(a), -0.2), (1.6 * d * math.cos(a), 1.6 * d * math.sin(a), H * r.uniform(0.85, 1.35)),
             H * r.uniform(1.0, 1.4), r0 * r.uniform(0.75, 1.15), WATER[i % 2], 1 + i % 3, f1 - 5 + i % 4, 0.3, squash=1.6)
    for i in range(drops):
        a = TAU * i / drops + r.uniform(-0.1, 0.1)
        d = Rr * r.uniform(0.5, 1.0)
        _fly(k, "%s_drop%02d" % (tag, i), (1.4 * r0 * math.cos(a), 1.4 * r0 * math.sin(a), -0.1), (d * math.cos(a), d * math.sin(a), H * r.uniform(0.75, 1.5)),
             H * r.uniform(1.2, 1.7), r0 * r.uniform(0.28, 0.55), WATER[i % 3], 1 + i % 4, f1 - 6 + i % 7, 0.3, squash=1.3)
    for i in range(sheet):
        a = TAU * (i + 0.5) / sheet
        d = Rr * 0.9 * r.uniform(0.85, 1.1)
        rad = r0 * r.uniform(0.7, 0.95)
        _fly(k, "%s_foam%02d" % (tag, i), (r0 * math.cos(a), r0 * math.sin(a), 0.0), (d * math.cos(a), d * math.sin(a), 0.0), 0.0, rad, (FOAM, FOAM2)[i % 2],
             2 + i % 2, f1 - i % 3, 0.2, squash=0.42)


def mu_splash(k):
    """물보라 (1->20프레임, 물 면 원점, 지름 약 4.5, 높이 약 3)."""
    _splash(k, "spl", 24, 7, 22, 2.9, 2.2, 0.36, 20, 10)


def mu_splash_big(k):
    """큰 물보라 (1->30프레임, 물 면 원점, 지름 약 12, 높이 약 8): 배에서 바다로 떨어질 때."""
    _splash(k, "splb", 7, 12, 44, 7.6, 5.8, 0.95, 30, 18)


def mu_fish_jump(k):
    """물고기가 튀어 올랐다 떨어짐 (1->20프레임, 떨어진 뒤 물방울은 28까지, 화면 왼쪽(+x)에서 오른쪽으로, 높이 약 3.4). 원점 = 물 바닥(z 0), 물 면 z 0.55."""
    def one(kk):
        p, t = _fish(kk, *FISH[0], sc=1.25)
        L, R = [], []
        for f in range(1, 21):
            u = (f - 1) / 19.0
            x, z = 1.7 - 3.4 * u, -1.25 + 4 * 4.35 * u * (1 - u)
            an = math.degrees(math.atan2(4 * 4.35 * (1 - 2 * u), 3.4))                  # 나는 방향으로 머리를 둠
            L.append((f, (x, 0, z)))
            R.append((f, (an, 0, 90)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "rotation_euler", R, "LINEAR", deg=True)
        _cyc(t, "rotation_euler", lambda u: (0, 0, 30 * _sin(u)), 6, 1, deg=True)
    _pivot(k, "fishjump", (0, 0, 0), one)
    for tag, x, s, f0 in (("in", 1.45, 11, 1), ("out", -1.4, 12, 15)):
        r = random.Random(s)
        for i in range(12):
            a = TAU * i / 12
            d = r.uniform(0.6, 1.25)
            _fly(k, "fj_%s%02d" % (tag, i), (x + 0.25 * math.cos(a), 0.25 * math.sin(a), 0.4), (d * math.cos(a), d * math.sin(a), r.uniform(1.1, 2.1)), r.uniform(1.6, 2.4),
                 r.uniform(0.1, 0.2), WATER[i % 3], f0 + i % 3, f0 + 11 + i % 3, 0.3, squash=1.3)


# ================================================================== 큰 파도
_WN, _WX = 30, 48                       # 옆모습 반쪽 칸 수, 가로 칸 수


def _wave_amt(f, x):
    """프레임 f, 자리 x -> (길이, 밑동 기울기, 끝이 말리는 각, 두께 배율). 가운데가 조금 먼저 솟는다."""
    e = abs(x) / 13.0
    t = (f - 1 - 4.0 * e ** 2) / 35.0
    up = _ease(t / 0.5)
    fall = _ease((t - 0.42) / 0.55)
    side = 1 - 0.16 * e ** 2 - 0.55 * e ** 9 + 0.035 * math.sin(x * 0.75 + 1.0) + 0.025 * math.sin(x * 1.4)
    L = (0.6 + 14.4 * up) * side
    return L, math.radians(_mix(-6, 60, fall ** 1.4)), math.radians(_mix(26, 95, _ease((t - 0.2) / 0.6))), 1 - 0.28 * fall


def _wave_curve(f, x):
    """가운데 줄 [(y, z, 각)] (밑동 -> 끝)."""
    L, a0, a1, th = _wave_amt(f, x)
    y, z, out = 0.0, 0.0, []
    for i in range(_WN + 1):
        u = i / _WN
        an = a0 + a1 * u ** 1.7
        out.append((y, z, an))
        y += math.sin(an) * L / _WN
        z += math.cos(an) * L / _WN
    return out, L, th


def _wave_ring(f, x):
    """옆모습 한 바퀴 (앞면 밑동 -> 끝 -> 뒷면 밑동 -> 물 아래)."""
    C, L, th = _wave_curve(f, x)
    g = min(1.0, L / 6.0)
    front, back = [], []
    for i, (y, z, an) in enumerate(C):
        u = i / _WN
        w = th * g * (0.42 + 1.9 * (1 - u) ** 1.35) * math.sqrt(max(0.0, 1 - max(0.0, (u - 0.8) / 0.2) ** 2)) + 0.02
        n = (math.cos(an), -math.sin(an))                                              # 앞쪽 법선 (y, z)
        front.append((y + n[0] * w * 0.8, z + n[1] * w * 0.8))
        back.append((y - n[0] * w * 1.25, z - n[1] * w * 1.25))
    y0, y1 = front[0][0], back[0][0]
    return [(y0 + 0.8, -6.0), (y0 + 0.35, -1.2)] + front + back[::-1] + [(y1 - 0.5, -1.2), (y1 - 1.2, -6.0)]


def mu_wave_big(k):
    """갑판 뒤에서 솟아 앞(+y)으로 덮치는 큰 파도 (폭 26, 높이 13, 1->36). 원점 = 파도 밑동 가운데의 바다 면. 밑은 z -6 까지 이어짐.
    1~18 솟아오름, 18~36 앞으로 기울어 넘어짐 (끝이 앞으로 약 12). 갑판 난간 1~3 뒤에 놓는다."""
    fr = list(range(1, 38, 3))
    xs = [-13 + 26.0 * j / _WX for j in range(_WX + 1)]
    n = len(_wave_ring(1, 0))

    def verts(f):
        V = []
        for x in xs:
            V += [(x, y, z) for y, z in _wave_ring(f, x)]
        return V
    # 띠 색: 경계가 부드러운 곡선이 되도록 칸 전체의 줄로 나눔 (앞면 아래 -> 위로 점점 밝게, 뒷면은 짙게)
    F, M = [], []
    fr0 = 2
    for j in range(_WX):
        for i in range(n):
            i2 = (i + 1) % n
            F.append((j * n + i, (j + 1) * n + i, (j + 1) * n + i2, j * n + i2))
            u = (i - fr0) / _WN if fr0 <= i <= fr0 + _WN else (2 - (i - fr0 - 1) / _WN if i > fr0 + _WN else -0.1)
            isf = i < fr0 + _WN
            M.append(2 if u > 0.8 and isf else 1 if u > 0.4 and isf else 3 if u > 0.9 else 0)
    F += [tuple(range(n)), tuple(_WX * n + i for i in range(n))]
    M += [0, 0]
    ob = _mesh(k, verts(16), F, SEA_DK, 0.35, 0.12, mats=M, extra=((SEA_MD, 0.35, 0.14), (SEA_LT, 0.35, 0.18), (FOAM, 0.7, 0.2)))
    ob.name = "wave_wall"
    ob.shape_key_add(name="Basis")
    base = verts(16)
    for fi, f in enumerate(fr):
        sk = ob.shape_key_add(name="f%02d" % f)
        tgt = verts(f)
        # _mesh 는 꼭짓점 순서를 지킴
        for i, v in enumerate(sk.data):
            v.co = tgt[i]
        sq = [(f, 1.0)]
        if fi:
            sq.insert(0, (fr[fi - 1], 0.0))
        if fi < len(fr) - 1:
            sq.append((fr[fi + 1], 0.0))
        for q, val in sq:
            sk.value = val
            sk.keyframe_insert("value", frame=q)
    T._interp(ob.data.shape_keys, "LINEAR", False)
    assert len(base) == len(ob.data.vertices)
    # 끝을 따라가는 굵은 거품 덩어리
    r = random.Random(3)
    for i in range(30):
        x = -12.6 + 25.2 * i / 29
        lane = i % 3
        rad = r.uniform(0.85, 1.25) * (1 - 0.25 * abs(x) / 13)

        def lump(kk, rad=rad, i=i):
            q = random.Random(50 + i)
            kk.sphere(rad, (0, 0, 0), FOAM, rough=0.85, emit=0.15)
            for j in range(5):
                a = TAU * j / 5 + q.uniform(-0.3, 0.3)
                kk.sphere(rad * q.uniform(0.5, 0.7), (0.75 * rad * math.cos(a), 0.5 * rad * math.sin(a * 2), 0.7 * rad * math.sin(a)), (FOAM2, FOAM)[j % 2], rough=0.85, emit=0.15)
        p = _pivot(k, "wave_foam%02d" % i, (x, 0, 0), lump)
        LL, S = [], []
        back = (0.0, 0.05, 0.11)[lane]
        for f in range(1, 37):
            C, Lw, th = _wave_curve(f, x)
            y, z, an = C[int(round((1 - back) * _WN))]
            sc = _ease((f - 3) / 12.0) * (1 + 0.35 * _ease((f - 22) / 12.0))
            off = (0.1, 0.45, 0.6)[lane] * min(1.0, Lw / 6)
            LL.append((f, (x, y - math.cos(an) * off * (0 if lane == 0 else 1), z + math.sin(an) * off)))
            S.append((f, (sc,) * 3))
        _keys(p, "location", LL, "LINEAR")
        _keys(p, "scale", S, "LINEAR")
    for i in range(26):                                                                # 끝에서 앞으로 튀는 물방울
        x = -11.5 + 23.0 * ((i * 0.618034) % 1.0)
        f0 = 13 + i % 12
        C = _wave_curve(f0, x)[0]
        y, z, an = C[-1]
        _fly(k, "wave_drop%02d" % i, (x, y + 0.4, z), (r.uniform(-1, 1), r.uniform(4.5, 8.0), r.uniform(0.5, 2.5)), r.uniform(5, 10), r.uniform(0.25, 0.5), WATER[i % 2],
             f0, min(37, f0 + 15 + i % 4), 0.3, floor=0.3)


# ================================================================== 비·나뭇잎
def mu_rain(k):
    """비스듬한 굵은 빗줄기 70개 (48프레임 이음매 없는 반복, 범위 [-20..20, -24..12, 0..20], 화면 오른쪽 아래로)."""
    r = random.Random(70)
    dx, dz = -5.0, -17.6
    ang = math.degrees(math.atan2(dx, dz)) - 180
    for i in range(70):
        ln = r.uniform(1.3, 2.0)
        P = (16, 12)[i % 3 == 0]
        x0 = -14.6 + 34.0 * ((i * 0.618034) % 1.0)
        y0 = -23.5 + 35.0 * ((i * 0.7548777 + 0.13) % 1.0)
        o = (i * 7) % P
        p = _pivot(k, "rain_%02d" % i, (0, 0, 0),
                   lambda kk: _tube(kk, [(0, 0, -ln / 2), (0, 0, -ln * 0.42), (0, 0, 0), (0, 0, ln * 0.42), (0, 0, ln / 2)], [0.03, 0.075, 0.08, 0.06, 0.02], RAIN, sides=10,
                                    rough=0.4, emit=0.35), rot=(0, ang, 0))
        L, S = [], []
        for f in range(P + 1):
            t = ((f + o) % P) / (P - 1.0)                    # t 0 과 1 은 이웃 프레임이고 둘 다 크기 0
            s = min(1.0, t / 0.12, (1 - t) / 0.12)
            L.append((1 + f, (x0 + dx * t, y0, 18.8 + dz * t)))
            S.append((1 + f, (max(0.0, s),) * 3))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", S, "LINEAR", cyc=True)


def _leaf(k, L, W, col, bend=0.3, th=0.05, vein=VEIN, fold=0.14, n=16, m=6):
    """큰 잎 하나: 밑동 원점, +y 로 길이 L, 폭 W, 끝이 bend 만큼 처짐. 가운데가 살짝 접힌 도톰한 판 + 굵은 잎맥."""
    def mid(t):
        return (0.0, L * t, -bend * L * t * t)

    def half(t):
        return W / 2 * (math.sin(math.pi * min(1.0, t ** 0.72)) ** 0.8) if 0 < t < 1 else 0.0
    V, F = [], []
    for i in range(n + 1):
        t = i / n
        c, h = mid(t), max(half(t), 0.012)
        for sg in (1, -1):                                   # 윗면, 아랫면
            for j in range(-m, m + 1):
                q = j / m
                e = th * (1 - 0.75 * q * q) * (0.35 + 0.65 * min(1.0, 4 * t, 4 * (1 - t)))
                V.append((h * q, c[1], c[2] + fold * W * abs(q) ** 1.4 + sg * e / 2))
    w = 2 * m + 1
    for i in range(n):
        a, b = i * 2 * w, (i + 1) * 2 * w
        for j in range(w - 1):
            F.append((a + j, a + j + 1, b + j + 1, b + j))
            F.append((a + w + j, b + w + j, b + w + j + 1, a + w + j + 1))
        F.append((a, b, b + w, a + w))
        F.append((a + w - 1, a + 2 * w - 1, b + 2 * w - 1, b + w - 1))
    F.append(tuple(range(w)) + tuple(range(2 * w - 1, w - 1, -1)))
    e = n * 2 * w
    F.append(tuple(e + q for q in range(w)) + tuple(e + q for q in range(2 * w - 1, w - 1, -1)))
    _mesh(k, V, F, col, 0.6)
    ts = [-0.12, 0.0, 0.2, 0.45, 0.7, 0.88]
    _tube(k, [(mid(t)[0], L * t, mid(t)[2] + th * 0.5 + (0.01 if t > 0 else -0.02)) for t in ts], [0.05 * W, 0.055 * W, 0.05 * W, 0.042 * W, 0.03 * W, 0.012 * W], vein, sides=10, rough=0.6)


def mu_leaves(k):
    """강한 바람에 날리는 큰 나뭇잎 14장 (48프레임 이음매 없는 반복, 화면 오른쪽(-x)으로, 범위 약 [-20..20, -12..12, 1..13])."""
    r = random.Random(14)
    P = 48
    cols = (LEAF, LEAF_LT, LEAF_DK, "#d9b04a")
    for i in range(14):
        L = r.uniform(1.9, 2.7)

        def lf(kk):
            def c(q):
                _leaf(q, L, L * 0.52, cols[i % 4], bend=0.22, th=0.07, vein=VEIN if i % 4 < 3 else "#f2d98a", n=12, m=4)
            _pivot(kk, "leafc", (0, -L / 2, 0.06), c)
        p = _pivot(k, "leaf_%02d" % i, (0, 0, 0), lf)
        y0, z0 = -11 + 22 * ((i * 0.618034) % 1.0), 2.2 + 9.5 * ((i * 0.7548777) % 1.0)
        o = int(P * ((i * 0.41421) % 1.0))
        a, b, c = r.uniform(0, 360), r.uniform(0, 360), r.uniform(0, 360)
        kx, kz = r.choice((-1, 1)), r.choice((-1, 1))
        LL, S, R = [], [], []
        for f in range(P + 1):
            g = (f + o) % P
            t = g / (P - 1.0)
            s = _ease(min(1.0, t / 0.1, (1 - t) / 0.1))
            LL.append((1 + f, (20 - 40 * t, y0 + 1.2 * math.sin(TAU * t + a), z0 + 1.3 * math.sin(TAU * 1.5 * t + b) - 1.2 * t)))
            S.append((1 + f, (s,) * 3))
            R.append((1 + f, (a + kx * 360 * (f / P) * 2, b + 40 * math.sin(TAU * f / P), c + kz * 360 * (f / P))))
        _keys(p, "location", LL, "LINEAR", cyc=True)
        _keys(p, "scale", S, "LINEAR", cyc=True)
        _keys(p, "rotation_euler", R, "LINEAR", cyc=True, deg=True)


# ================================================================== 배
def _loft(k, st, color, rough, mats, extra, emit=0.0):
    """st = 자리마다 [(x, y, z) ...] (같은 개수, 닫힌 단면). mats = 단면 칸마다 재질 번호."""
    n = len(st[0])
    V = [p for s in st for p in s]
    F, M = [], []
    for a in range(len(st) - 1):
        for i in range(n):
            j = (i + 1) % n
            F.append((a * n + i, a * n + j, (a + 1) * n + j, (a + 1) * n + i))
            M.append(mats[i])
    F += [tuple(range(n)), tuple((len(st) - 1) * n + i for i in range(n))]
    M += [mats[0], mats[0]]
    return _mesh(k, V, F, color, rough, emit, smooth=False, mats=M, extra=extra)


def _hull_half(t):
    """배 폭 반 (t = -1 뒤 .. 1 앞)."""
    return 3.6 * (1 - 0.1 * max(0.0, -t) ** 2) * (1 - max(0.0, (t - 0.1) / 0.9) ** 2.3) + 0.12


def mu_ship(k):
    """흰색·주황색 구조선 (길이 26, 폭 7.2, 높이 약 13, 뱃머리 +y, 글씨 없음, 물결에 48프레임 흔들림). 원점 = 배 가운데의 물 면(z 0).
    옆모습을 보이려면 yaw 60~90."""
    def ship(kk):
        st = []
        for i in range(27):
            t = -1 + 2 * i / 26
            b, y = _hull_half(t), 13 * t
            sh = 1.7 * max(0.0, t) ** 2.2                                               # 앞쪽이 들림
            rk = 1.5 * max(0.0, t) ** 6                                                 # 뱃머리 기울기
            half = [(0.0, -1.6), (0.62 * b, -1.5), (0.86 * b, 0.0), (0.95 * b, 1.7 + sh * 0.5), (b, 3.1 + sh), (1.02 * b, 3.9 + sh), (max(0.04, 1.02 * b - 0.3), 3.9 + sh),
                    (max(0.03, b - 0.34), 3.0 + sh), (0.0, 3.0 + sh)]
            up = lambda z: rk * max(0.0, (z + 1.6) / 5.5)
            R = [(x, y + up(z), z) for x, z in half]
            Lh = [(-x, y + up(z), z) for x, z in half[1:-1]][::-1]
            st.append(R + Lh)
        # 칸: 0 바닥, 1 흘수, 2 아래 주황, 3 흰 띠, 4 주황 난간벽 ...
        hm = [0, 0, 0, 1, 0, 2, 2, 3]
        _loft(kk, st, ORANGE, 0.45, hm + hm[::-1], ((HULL_W, 0.45, 0.0), (ORANGE_DK, 0.5, 0.0), ("#6f8f9c", 0.8, 0.0)))

        def house(w, y0, y1, z0, z1, col, r=0.5):
            _pivot(kk, "house", (0, (y0 + y1) / 2, (z0 + z1) / 2), lambda q: q.box((w, y1 - y0, z1 - z0), (0, 0, 0), col, rough=0.5, bevel=0.22))
        house(5.4, -8.6, 3.4, 2.8, 5.9, HULL_W)                                          # 1층
        house(4.8, -5.6, 2.6, 5.7, 8.3, HULL_W)                                          # 2층
        house(5.3, -5.9, 3.0, 8.15, 8.6, ORANGE)                                         # 지붕
        house(3.4, -4.6, 0.6, 8.4, 9.5, HULL_W)
        for s in (-1, 1):
            for y in (-7.4, -5.3, -3.2, -1.1, 1.0):                                      # 둥근 창
                kk.cyl(0.62, 0.3, (s * 2.72, y, 4.45), ORANGE, rot=(0, 90, 0), sides=32, rough=0.4)
                kk.cyl(0.42, 0.3, (s * 2.8, y, 4.45), NAVY, rot=(0, 90, 0), sides=32, rough=0.25)
            for y in (-4.35, -2.0, 0.35):                                                # 조타실 옆 창
                kk.box((0.3, 1.8, 1.15), (s * 2.36, y, 7.15), NAVY, rough=0.25, bevel=0.1)
        for x in (-1.55, 0.0, 1.55):                                                     # 조타실 앞 창
            kk.box((1.3, 0.3, 1.15), (x, 2.56, 7.15), NAVY, rough=0.25, bevel=0.1)
        _lathe(kk, [(0, 9.2), (0.95, 9.2), (0.85, 11.3), (0, 11.3)], ORANGE, center=(0, -3.2, 0), sides=32, rough=0.45, scale=(1, 1, 1))     # 굴뚝
        _lathe(kk, [(0, 11.25), (1.0, 11.25), (1.0, 11.75), (0, 11.75)], HULL_W, center=(0, -3.2, 0), sides=32, rough=0.45)
        kk.cyl(0.17, 3.6, (0, -0.4, 11.2), HULL_W, sides=16)                             # 돛대와 등
        kk.box((2.6, 0.26, 0.26), (0, -0.4, 11.7), HULL_W, bevel=0.06)
        kk.sphere(0.36, (0, -0.4, 13.05), "#ff4a3a", rough=0.3, emit=1.0)
        kk.cyl(0.42, 1.7, (0, 6.4, 4.2), HULL_W, sides=24)                               # 앞 갑판 크레인
        _tube(kk, [(0, 6.4, 4.8), (0, 5.6, 6.0), (0, 4.6, 7.0)], [0.26, 0.24, 0.2], ORANGE, sides=14)
        kk.box((1.9, 1.5, 0.95), (0, 8.9, 4.0), "#ffd25a", rough=0.6, bevel=0.12)
    p = _pivot(k, "ship_float", (0, 0, 0), ship)
    _cyc(p, "location", lambda u: (0, 0, 0.16 * _sin(u)), 48)
    _cyc(p, "rotation_euler", lambda u: (0.9 * _sin(u, 1, 0.25), 1.6 * _sin(u, 1, 0.1), 0), 48, deg=True)

    def wake(kk):                                                                        # 물 면을 가르는 흰 거품 (양옆)
        r = random.Random(8)
        for s in (-1, 1):
            for i in range(17):
                t = -0.98 + 1.93 * i / 16
                kk.sphere(1.0, (s * (0.86 * _hull_half(t) + 0.15), 13 * t + 0.25 * max(0.0, t) ** 6, 0.0), (FOAM, FOAM2)[i % 2],
                          scale=(r.uniform(0.45, 0.65), r.uniform(1.0, 1.3), r.uniform(0.25, 0.4)), rough=0.85, emit=0.15)
    w = _pivot(k, "ship_foam", (0, 0, 0), wake)
    _cyc(w, "scale", lambda u: (1 + 0.012 * _sin(u, 1, 0.5), 1, 1 + 0.12 * _sin(u, 1, 0.5)), 48)


def mu_boat(k):
    """작은 주황 고무보트 (길이 7, 폭 4.2, 뱃머리 +y). 바닥판 윗면 z 0.45: 인물 둘을 (0, 1.1) (0, -1.2) 쯤에 세움. 물 위에 놓을 때 z = 물 면 - 0.25."""
    hw, r = 1.5, 0.55
    pts = [(hw, -3.0, 0.62), (hw, -2.0, 0.62), (hw, -0.6, 0.62), (hw, 0.8, 0.64)]
    for i in range(1, 12):
        a = math.pi * i / 12
        pts.append((hw * math.cos(a), 0.8 + 2.1 * math.sin(a), 0.64 + 0.26 * math.sin(a) ** 2))
    pts += [(-x, y, z) for x, y, z in ((hw, 0.8, 0.64), (hw, -0.6, 0.62), (hw, -2.0, 0.62), (hw, -3.0, 0.62))]
    P = [(hw, -3.5, 0.62), (hw, -3.42, 0.62), (hw, -3.25, 0.62)] + pts + [(-hw, -3.25, 0.62), (-hw, -3.42, 0.62), (-hw, -3.5, 0.62)]
    _tube(k, P, [0.1, 0.34, 0.5] + [r] * len(pts) + [0.5, 0.34, 0.1], ORANGE, sides=28, rough=0.4)
    fl = [(1.35, -2.75)] + [(1.35, 0.8)] + [(1.35 * math.cos(math.pi * i / 12), 0.8 + 1.95 * math.sin(math.pi * i / 12)) for i in range(1, 12)] + [(-1.35, 0.8), (-1.35, -2.75)]
    G._prism(k, fl, 0.24, "#5d6b7c", "xy", 0.33, rough=0.7)                                # 바닥판 (윗면 0.45)
    k.box((2.5, 0.3, 1.15), (0, -2.7, 0.67), "#eef2f6", rough=0.5, bevel=0.06)             # 뒤판
    k.box((0.75, 0.75, 0.85), (0, -3.2, 1.45), "#2e3746", rough=0.4, bevel=0.14)           # 모터
    k.box((0.34, 0.4, 1.3), (0, -3.2, 0.5), "#46536a", rough=0.5, bevel=0.06)
    for s in (-1, 1):                                                                     # 흰 띠와 손잡이
        for y in (-1.9, 0.1):
            k.torus(r + 0.0, 0.1, (s * hw, y, 0.62), HULL_W, rot=(90, 0, 0), seg=36, ring=12, rough=0.5)
        _tube(k, [(s * (hw + 0.42), -1.45, 0.92), (s * (hw + 0.6), -1.25, 1.0), (s * (hw + 0.62), -0.9, 1.02), (s * (hw + 0.6), -0.55, 1.0), (s * (hw + 0.42), -0.35, 0.92)], 0.08,
              "#2e3746", sides=12, rough=0.6)


# ================================================================== 숫자판·표시
def _pct(k, text, size, rim):
    def b(kk):
        _plate(kk, 7.0, 3.9, 0.6, rim, y=0.0, r=0.85, rough=0.3, emit=0.25)
        _plate(kk, 6.3, 3.2, 0.5, NAVY, y=0.15, r=0.58, rough=0.5)                        # 앞면 0.40
        _txt(kk, text, (0, 0.46, 0.0), size, GOLD_HI, emit=1.1, extrude=0.1)
        for s in (-1, 1):
            kk.sphere(0.36, (s * 3.5, 0, 0), GOLD_HI, rough=0.3, emit=0.3)
    p = _pivot(k, "pct_float", (0, 0, 0), b)
    _cyc(p, "location", lambda u: (0, 0, 0.1 * _sin(u)), 48)


def mu_pct_3(k):
    """떠 있는 숫자판 "3%" (폭 7, 원점 = 가운데, 48프레임 둥실)."""
    _pct(k, "3%", 3.0, GOLD)


def mu_pct_100(k):
    """떠 있는 숫자판 "100%" (폭 7, 원점 = 가운데, 48프레임 둥실)."""
    _pct(k, "100%", 2.2, GOLD)


def mu_tally(k):
    """모래에 바를 정(正) 자로 센 표시: 일곱 묶음 + 두 획 = 37 (바닥용, 폭 9, 깊이 4.6, 카메라 +y 에서 바로 읽힘)."""
    st = (((-0.75, 0.9), (0.75, 0.9)), ((0.0, 0.9), (0.0, -0.8)), ((0.0, 0.12), (0.62, 0.12)), ((-0.5, 0.3), (-0.5, -0.8)), ((-0.85, -0.8), (0.85, -0.8)))
    r = random.Random(37)
    for c in range(8):
        cx, cy = -3.45 + 2.3 * (c % 4), 1.2 - 2.4 * (c // 4)                                # 글자 좌표 (오른쪽 +, 위 +)
        for i, (a, b) in enumerate(st[:5 if c < 7 else 2]):
            P = []
            j = [r.uniform(-0.05, 0.05) for _ in range(4)]
            for t in (0, 0.06, 0.2, 0.5, 0.8, 0.94, 1):
                x = _mix(a[0] + j[0], b[0] + j[1], t) + cx
                y = _mix(a[1] + j[2], b[1] + j[3], t) + cy
                P.append((-x, -y, 0.0))                                                    # +y 에서 보면 +x 가 왼쪽, -y 가 위쪽
            _tube(k, P, [0.08, 0.19, 0.225, 0.23, 0.225, 0.19, 0.08], SAND_RIM, sides=14, rough=0.95, flat=0.12 + 0.012 * i)
            Q = list(P)                                                                    # 짙은 골은 밝은 둔덕보다 양 끝이 0.07 씩 짧게
            d = math.hypot(P[-1][0] - P[0][0], P[-1][1] - P[0][1])
            e = tuple((P[-1][q] - P[0][q]) / d * 0.07 for q in range(2))
            Q[0] = (P[0][0] + e[0], P[0][1] + e[1], 0.0)
            Q[-1] = (P[-1][0] - e[0], P[-1][1] - e[1], 0.0)
            _tube(k, Q, [0.05, 0.12, 0.145, 0.15, 0.145, 0.12, 0.05], SAND_DK, sides=14, rough=0.95, flat=0.36 + 0.03 * i)


# ------------------------------------------------------------------ 가위·바위·보
def _finger(k, pts, r, y, col=SKIN):
    """둥근 손가락 한 개 (정면 판 위, (x, z) 점들, 갈색 테두리 위에 살색). y = 살색 앞쪽 가운데."""
    def cap(rr, yy, c, fl):
        P = [(x, z) for x, z in pts]
        d0 = (P[0][0] - P[1][0], P[0][1] - P[1][1])
        d1 = (P[-1][0] - P[-2][0], P[-1][1] - P[-2][1])
        q, rad = [], []
        L = math.hypot(*d0)
        for a in (90, 65, 40, 20):
            s = rr * math.sin(math.radians(a)) / L
            q.append((P[0][0] + d0[0] * s, yy, P[0][1] + d0[1] * s))
            rad.append(max(0.01, rr * math.cos(math.radians(a))))
        for x, z in P:
            q.append((x, yy, z))
            rad.append(rr)
        L = math.hypot(*d1)
        for a in (20, 40, 65, 90):
            s = rr * math.sin(math.radians(a)) / L
            q.append((P[-1][0] + d1[0] * s, yy, P[-1][1] + d1[1] * s))
            rad.append(max(0.01, rr * math.cos(math.radians(a))))
        _tube(k, q, rad, c, sides=20, rough=0.6, flat=fl, up=(0, 1, 0))
    cap(r + 0.075, y - 0.1, SKIN_LN, 0.4)
    cap(r, y, col, 0.5)


def _palm(k, w, h, cx, cz, y, r=0.3):
    _plate(k, w + 0.15, h + 0.15, 0.2, SKIN_LN, cx=cx, y=y - 0.1, cz=cz, r=r + 0.07, rough=0.6)
    _plate(k, w, h, 0.24, SKIN, cx=cx, y=y - 0.05, cz=cz, r=r, rough=0.6)


def _rps(k, hand, rim):
    def b(kk):
        kk.cyl(1.7, 0.36, (0, 0, 0), rim, rot=(90, 0, 0), sides=72, rough=0.45, bevel=0.06)
        _plate_tail = [(-0.42, -1.5), (0.42, -1.5), (0.0, -2.25)]
        G._prism(kk, _plate_tail, 0.2, rim, "xz", 0.0, rough=0.45)                          # 말풍선 꼬리
        kk.cyl(1.52, 0.3, (0, 0.1, 0), "#fffdf6", rot=(90, 0, 0), sides=72, rough=0.7, bevel=0.03)   # 앞면 0.25
        hand(kk)
    p = _pivot(k, "rps_float", (0, 0, 0), b)
    _cyc(p, "location", lambda u: (0, 0, 0.07 * _sin(u)), 48)


def _fist(k, folded, y=0.42):
    _palm(k, 1.2, 0.95, 0.0, -0.32, y, 0.34)
    for x in folded:                                                                       # 접은 손가락 마디
        _finger(k, [(x, 0.2), (x, -0.16)], 0.155, y + 0.2)


def mu_rps_rock(k):
    """바위 말풍선 판 (지름 3.4, 원점 = 가운데, +y 를 봄, 48프레임 둥실)."""
    def h(kk):
        def f(q):
            _fist(q, (-0.48, -0.16, 0.16, 0.48))
            _finger(q, [(0.52, -0.52), (0.1, -0.46), (-0.2, -0.4)], 0.17, 0.82)
        _pivot(kk, "fist", (0, -0.08, 0.32), f, scale=1.38)
    _rps(k, h, "#ff8a5c")


def mu_rps_paper(k):
    """보 말풍선 판."""
    def h(kk):
        for x, dx, L in ((-0.5, -0.2, 0.72), (-0.17, -0.05, 0.9), (0.17, 0.05, 0.86), (0.5, 0.2, 0.68)):
            _finger(kk, [(x * 0.92, -0.1), (x * 0.96 + dx * 0.5, 0.2), (x + dx, 0.12 + L * 0.72)], 0.15, 0.5)
        _finger(kk, [(0.42, -0.62), (0.75, -0.4), (0.98, -0.12)], 0.155, 0.43)
        _palm(kk, 1.22, 1.0, 0.0, -0.45, 0.6, 0.36)
    _rps(k, h, "#59b6f0")


def mu_rps_scissors(k):
    """가위 말풍선 판."""
    def h(kk):
        for x0, x1 in ((-0.24, -0.56), (0.14, 0.46)):
            _finger(kk, [(x0, -0.05), ((x0 + x1) / 2, 0.42), (x1, 0.92)], 0.165, 0.38)
        _fist(kk, (-0.42, -0.08), 0.52)
        _finger(kk, [(0.52, -0.6), (0.2, -0.42), (-0.12, -0.32)], 0.17, 0.92)
    _rps(k, h, "#6fcf6a")


# ================================================================== 열매·잎·머그컵
def mu_coconut(k):
    """야자 열매 (지름 1.1, 바닥 원점, 살짝 기울어 놓임)."""
    def b(kk):
        _lathe(kk, [(0.53 * math.cos(q) * (1 - 0.1 * max(0.0, math.sin(q)) ** 2), 0.54 * math.sin(q) + 0.05 * max(0.0, math.sin(q)) ** 3) if abs(math.cos(q)) > 1e-6 else (0, 0.54 * math.sin(q) + (0.05 if q > 0 else 0))
                    for q in (math.pi * (i / 20 - 0.5) for i in range(21))], "#7a4b2a", sides=40, rough=0.9)
        for i in range(3):
            a = TAU * i / 3 + math.radians(90)
            kk.sphere(1.0, (0.2 * math.cos(a), 0.2 * math.sin(a), 0.54), "#3f2415", scale=(0.085, 0.085, 0.05), rough=0.8)
    _pivot(k, "coconut", (0, 0, 0.55), b, rot=(-38, 12, 0))


def mu_bigleaf(k):
    """바닥 잠자리용 큰 잎 더미 (폭 6, 깊이 약 5.4, 눕는 면 z 약 0.4)."""
    k.sphere(1.0, (0, 0, 0.0), LEAF_DK, scale=(2.35, 2.0, 0.3), rough=0.8)
    r = random.Random(7)
    n = 0
    for ring, (cnt, R, z, L, tilt) in enumerate(((11, 0.95, 0.2, 2.15, 5), (8, 0.35, 0.33, 2.0, 5), (5, 0.05, 0.45, 1.5, 3))):
        for i in range(cnt):
            a = TAU * (i + 0.5 * (ring % 2)) / cnt + r.uniform(-0.08, 0.08)
            col = (LEAF, LEAF_LT, LEAF_DK)[(i + ring) % 3]
            Lq = L * r.uniform(0.94, 1.05)
            _pivot(k, "bedleaf_%02d" % n, (R * math.cos(a), R * math.sin(a), z + 0.032 * (i % 3)),
                   lambda kk, col=col, Lq=Lq: _leaf(kk, Lq, Lq * 0.5, col, bend=0.07, th=0.07, fold=0.05, n=12, m=5), rot=(-tilt, 0, math.degrees(a) - 90))
            n += 1


def mu_mug(k):
    """손에 드는 하늘색 머그컵 (바닥 원점, 높이 0.85): 안쪽에 코코아, 손잡이는 +x."""
    _lathe(k, [(0, 0), (0.3, 0), (0.36, 0.05), (0.38, 0.4), (0.38, 0.8), (0.355, 0.85), (0.31, 0.83), (0.3, 0.68), (0, 0.68)], "#58b7e8", sides=40, rough=0.35)
    k.cyl(0.32, 0.08, (0, 0, 0.7), "#6d4128", sides=40, rough=0.4, bevel=0.0)
    k.torus(0.21, 0.065, (0.4, 0, 0.42), "#58b7e8", rot=(90, 0, 0), seg=32, ring=12, rough=0.35)
    k.torus(0.375, 0.05, (0, 0, 0.24), "#ffffff", seg=40, ring=10, rough=0.4)


# ------------------------------------------------------------------ 목록
NAMES = ("mu_boar mu_boar_run mu_fish_swim mu_fish_jump mu_splash mu_splash_big mu_wave_big mu_rain mu_leaves mu_ship mu_boat mu_pct_3 mu_pct_100 mu_tally "
         "mu_rps_rock mu_rps_paper mu_rps_scissors mu_coconut mu_bigleaf mu_mug").split()
_NOSHADOW = set("mu_rain mu_pct_3 mu_pct_100 mu_rps_rock mu_rps_paper mu_rps_scissors mu_tally".split())   # 빗줄기·떠 있는 판·모래 자국은 그림자를 안 만듦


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

_RP = dict(size=(3.4, 0.9, 4.0))
SIZES = {
    "mu_boar": dict(size=(2.1, 4.3, 3.0)), "mu_boar_run": dict(size=(2.1, 4.4, 3.3)), "mu_fish_swim": dict(size=(5.6, 5.6, 1.0)),
    "mu_fish_jump": dict(size=(5.0, 2.2, 3.7)), "mu_splash": dict(size=(4.5, 4.5, 3.0)), "mu_splash_big": dict(size=(12.0, 12.0, 8.0)),
    "mu_wave_big": dict(size=(26.0, 14.0, 13.0)), "mu_rain": dict(size=(40.0, 36.0, 20.0)), "mu_leaves": dict(size=(40.0, 24.0, 13.0)),
    "mu_ship": dict(size=(7.4, 27.0, 13.4)), "mu_boat": dict(size=(4.3, 7.0, 1.9)), "mu_pct_3": dict(size=(7.7, 1.0, 3.9)), "mu_pct_100": dict(size=(7.7, 1.0, 3.9)),
    "mu_tally": dict(size=(9.0, 4.6, 0.1)), "mu_rps_rock": dict(_RP), "mu_rps_paper": dict(_RP), "mu_rps_scissors": dict(_RP),
    "mu_coconut": dict(size=(1.1, 1.2, 1.1)), "mu_bigleaf": dict(size=(6.0, 5.8, 0.6)), "mu_mug": dict(size=(1.0, 0.76, 0.85), hand=True),
}
