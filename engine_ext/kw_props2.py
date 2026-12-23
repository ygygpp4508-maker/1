# -*- coding: utf-8 -*-
"""31편 "무덤에서 깨어난 왕의 첫 출근" 세트 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 왕조 문양, 편의점 상표, 게임·애니 디자인을 닮지 않은 창작 소품. 글자 없음.

yg_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (kw_props2_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽. 키프레임은 장면 첫 프레임 = 1 기준.

등불은 세트A 창의 기준 모양 kw_lamp_part.lamp 를 그대로 작게 쓴다.
반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 띄움. 가는 선·촘촘한 무늬·반투명 재질 없음. 사라짐은 크기 0.
"""
import math
import random

import game_props as G
import tw_props as T
import yg_props as Y

_tube, _prism, _round_rect, _lathe, _mesh = G._tube, G._prism, G._round_rect, G._lathe, G._mesh
_keys, _pivot = T._keys, T._pivot
_cyc, _sin, _ease = Y._cyc, Y._sin, Y._ease
_stube, _crisp, _bevel, _steam, _twinkle, _noise = Y._stube, Y._crisp, Y._bevel, Y._steam, Y._twinkle, Y._noise
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
STONE, STONE_LT, STONE_DK = "#8f8da8", "#a7a5bd", "#66647f"
OLDGOLD, GOLD, GOLD_HI, GOLD_DK = "#c8a45a", "#f4b93a", "#ffe08a", "#c68a22"
PLUM, PLUM_DK, CREAM, AMBER, AMBER_HI = "#6b3a5b", "#472640", "#fff0d2", "#ffb84a", "#ffd98a"
WOOD, WOOD_LT, WOOD_DK = "#9a6238", "#bd8450", "#6b4226"
IRON, IRON_LT = "#3c404d", "#575d6d"
RICE, RICE_HI = "#fff8ea", "#fffdf6"
BAT, BAT_LT, BAT_WING = "#6a5690", "#8b76b3", "#4c3c6e"


# ------------------------------------------------------------------ 도우미
def _tub(k, loops, color, rough=0.8, deg=35, r=0.12):
    """둥근 네모 단면 (폭 x, 길이 y, 높이 z) 를 차례로 이은 닫힌 덩어리: 속 빈 통도 면 하나로 이어짐."""
    V, F = [], []
    for W, L, z in loops:
        V += [(x, y, z) for x, y in _round_rect(W, L, r, 4)]
    n = len(V) // len(loops)
    for i in range(len(loops) - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            F.append((a, b, b + n, a + n))
    F += [tuple(range(n))[::-1], tuple(range(len(V) - n, len(V)))]
    return _crisp(_mesh(k, V, F, color, rough), deg)


def _crest(k, S, sun=OLDGOLD, mt=OLDGOLD):
    """해와 산 무늬 돋을새김 (지어낸 노을국 문양, 폭 약 2S, 앞 +y, 바탕면 y = 0)."""
    n = 40
    _bevel(_prism(k, [(0.42 * S * math.cos(TAU * i / n), 0.28 * S + 0.42 * S * math.sin(TAU * i / n)) for i in range(n)], 0.12, sun, "xz", 0.0, rough=0.6), 0.02)
    for i in range(5):                                                                      # 굵은 햇살
        a = math.radians(30 + 30 * i)
        d, e = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        O = [(d[0] * u * S + e[0] * w * S, 0.28 * S + d[1] * u * S + e[1] * w * S) for u, w in ((0.54, 0.06), (0.84, 0.095), (0.84, -0.095), (0.54, -0.06))]
        _bevel(_prism(k, O, 0.12, sun, "xz", 0.0, rough=0.6), 0.02)
    O = [(-1.0, -0.42), (1.0, -0.42), (0.62, 0.08), (0.42, -0.1), (0.0, 0.34), (-0.42, -0.1), (-0.62, 0.08)]
    _bevel(_prism(k, [(x * S, z * S) for x, z in O], 0.24, mt, "xz", 0.0, rough=0.6), 0.03)


def lantern(k, name, s=0.7, power=1.4):
    """이야기의 기준 등불(kw_lamp_part.lamp)을 k 아래에 붙임: 원점 = 고리 맨 위, 아래로 2.06s. 불꽃 48 반복."""
    import kw_lamp_part as L
    r = L.lamp(name, 0, 0, 0, s=s, on=True, power=power)
    for o in list(r["body"]) + list(r["flame"]):
        o.parent = k.root
    return r


def _bowl_rice(k, r, h, col, seed=0):
    """밥이 봉긋한 밥그릇 (반지름 r, 높이 h)."""
    _crisp(_lathe(k, [(0, 0), (0.5 * r, 0), (0.5 * r, 0.12 * h), (0.72 * r, 0.3 * h), (0.95 * r, 0.66 * h), (r, h), (0.9 * r, h), (0.84 * r, 0.7 * h), (0, 0.6 * h)], col, sides=40, rough=0.45))
    _mound(k, 0.87 * r, 0.86 * h, 0.62 * r, seed + 20, 14, 0.2 * r)


def _mound(k, R, z0, H, seed, grains, g):
    """봉긋한 밥 더미 + 도톰한 밥알."""
    from mathutils import Vector
    r = random.Random(seed)
    nr, na = 14, 48

    def zz(x, y):
        q = min(1.0, math.hypot(x, y) / R)
        return z0 + H * (1 - q ** 2.4) * (1 + 0.05 * _noise(7 * x / R, 5 * y / R, seed))
    V = [(0, 0, zz(0, 0))]
    for i in range(1, nr + 1):
        for j in range(na):
            a = TAU * j / na
            x, y = R * i / nr * math.cos(a), R * i / nr * math.sin(a)
            V.append((x, y, zz(x, y)))
    F = [(0, 1 + j, 1 + (j + 1) % na) for j in range(na)]
    F += [(1 + (i - 1) * na + j, 1 + i * na + j, 1 + i * na + (j + 1) % na, 1 + (i - 1) * na + (j + 1) % na) for i in range(1, nr) for j in range(na)]
    b = len(V)
    V += [(R * math.cos(TAU * j / na), R * math.sin(TAU * j / na), z0 - 0.12 * R) for j in range(na)]              # 아래로 이어 막음
    F += [(1 + (nr - 1) * na + j, b + j, b + (j + 1) % na, 1 + (nr - 1) * na + (j + 1) % na) for j in range(na)] + [tuple(range(b, b + na))]
    _mesh(k, V, F, RICE, 0.85)
    done = []
    for _ in range(1500):
        if len(done) >= grains:
            break
        a, q = r.uniform(0, TAU), R * 0.9 * math.sqrt(r.random())
        x, y = q * math.cos(a), q * math.sin(a)
        if any((x - p) ** 2 + (y - s) ** 2 < (1.9 * g) ** 2 for p, s in done):
            continue
        done.append((x, y))
        d = 0.01 * R
        nv = Vector((-(zz(x + d, y) - zz(x - d, y)) / (2 * d), -(zz(x, y + d) - zz(x, y - d)) / (2 * d), 1)).to_track_quat("Z", "Y").to_euler()
        _pivot(k, "grain", (x, y, zz(x, y)), lambda kk: _pivot(kk, "g", (0, 0, 0), lambda c: c.sphere(1.0, (0, 0, 0), RICE_HI, scale=(g, 0.56 * g, 0.4 * g), rough=0.8), rot=(0, 0, r.uniform(0, 180))),
               rot=tuple(math.degrees(c) for c in nv))


# ================================================================== 돌관
RIM_Z, LID_Z = 1.5, 1.51


def _coffin_body(k):
    """속이 빈 돌관 (안쪽 폭 2.7, 길이 6.3, 안 바닥 z 0.3, 테두리 z 1.5)."""
    _tub(k, [(3.36, 6.96, 0.0), (3.4, 7.0, 0.05), (3.4, 7.0, 0.26), (3.24, 6.84, 0.36), (3.24, 6.84, 1.45), (3.18, 6.78, RIM_Z), (2.76, 6.36, RIM_Z), (2.7, 6.3, 1.44), (2.7, 6.3, 0.3)], STONE)
    for s in (1, -1):
        for y in (-2.15, 0.0, 2.15):
            _bevel(k.box((0.14, 1.8, 0.72), (s * 1.62, y, 0.92), STONE_LT, rough=0.8, bevel=0), 0.05)
    _pivot(k, "crest", (0, 3.42, 0.86), lambda q: _crest(q, 0.62))


def _coffin_lid(k):
    """돌 뚜껑 (원점 = 아랫면 가운데)."""
    _tub(k, [(3.34, 6.94, 0.0), (3.4, 7.0, 0.05), (3.4, 7.0, 0.24), (3.1, 6.7, 0.39)], STONE_LT)
    _pivot(k, "crest", (0, 0.9, 0.39), lambda q: _crest(q, 1.15), rot=(90, 0, 0))
    _bevel(k.box((2.3, 0.34, 0.2), (0, -1.0, 0.39), OLDGOLD, rough=0.6, bevel=0), 0.05)
    _bevel(k.box((1.5, 0.34, 0.2), (0, -1.75, 0.39), OLDGOLD, rough=0.6, bevel=0), 0.05)


def kw_coffin(k):
    """뚜껑 닫힌 돌관 (폭 3.4, 길이 7(y), 높이 1.9, 원점 = 바닥 가운데)."""
    _coffin_body(k)
    _pivot(k, "lid", (0, 0, LID_Z), _coffin_lid)


def kw_coffin_open(k):
    """1->20 뚜껑이 +x(화면 왼쪽)로 밀려 관 테두리에 걸친 채 바닥에 비스듬히 기댐 (뒤로 멈춤, x 4.7 까지). 관 위는 완전히 비어 인물이 일어설 수 있음."""
    _coffin_body(k)
    p = _pivot(k, "lid", (0, 0, LID_Z), _coffin_lid)
    x1, x2, A = 1.72, 3.015, 27.0
    L, Q = [], []
    for f in range(1, 21):
        if f <= 12:                                                                         # 무겁게 밀림
            u = (f - 1) / 11.0
            x, a = x1 * (0.35 * u + 0.65 * u * u), 0.0
        else:                                                                               # 무게가 넘어가며 기욺, 끝에 살짝 튕김
            u = min(1.0, (f - 12) / 6.0)
            v = u ** 1.5
            x, a = x1 + (x2 - x1) * v, A * v - (0.9 if f == 19 else 0.0)
        L.append((f, (x, 0, LID_Z - max(0.0, x - 1.62) * math.tan(math.radians(a)))))
        Q.append((f, (0, a, 0)))
    _keys(p, "location", L, "LINEAR")
    _keys(p, "rotation_euler", Q, "LINEAR", deg=True)


# ================================================================== 자동문
def _door_leaf(k, s, glow):
    """문짝 하나 (원점 = 문 가운데 바닥, s 쪽 반)."""
    cx, W, H = s * 0.855, 1.68, 5.3
    A, B = _round_rect(W, H, 0.03, 4, cx, 0.03 + H / 2), _round_rect(W - 0.44, H - 0.62, 0.12, 4, cx, 0.03 + H / 2 + 0.07)
    n = len(A)
    V = [(x, y, z) for y in (0.11, -0.11) for O in (A, B) for x, z in O]
    F = []
    for j in range(n):
        q = (j + 1) % n
        F += [(j, q, n + q, n + j), (2 * n + j, 2 * n + q, 3 * n + q, 3 * n + j), (j, q, 2 * n + q, 2 * n + j), (n + j, n + q, 3 * n + q, 3 * n + j)]
    _bevel(_mesh(k, V, F, PLUM, 0.5, smooth=False), 0.025)
    c, e = ("#ffe6b0", 0.45) if glow else ("#5d6f92", 0.0)
    k.box((W - 0.3, 0.08, H - 0.48), (cx, 0, 0.03 + H / 2 + 0.07), c, rough=0.35, emit=e, bevel=0)                       # 불투명 창 (앞면 0.04)
    for y in (0.07, -0.07):
        k.box((W - 0.42, 0.1, 0.26), (cx, y * 0.6, 2.3), AMBER if glow else "#a9804a", rough=0.5, bevel=0.03)                 # 허리 띠
    k.box((0.1, 0.3, 1.1), (s * 0.13, 0, 2.95), GOLD_DK, rough=0.4, bevel=0.04)                                           # 손잡이


def _door(k, opened, glow):
    k.box((3.4, 0.36, 0.24), (0, 0, 5.48), PLUM_DK, rough=0.5, bevel=0.04)                                                # 위 틀
    k.box((0.5, 0.12, 0.14), (0, 0.18, 5.47), AMBER, rough=0.4, emit=0.5 if glow else 0.0, bevel=0.03)                       # 감지기
    for s in (1, -1):
        p = _pivot(k, "leaf_%s" % ("l" if s > 0 else "r"), (0, 0, 0), lambda q, s=s: _door_leaf(q, s, glow))
        if opened:
            _keys(p, "location", [(f, (s * 1.58 * _ease((f - 1) / 13.0), 0, 0)) for f in range(1, 15)], "LINEAR")


def kw_door(k):
    """자동문 두 짝 닫힘 (폭 3.4, 높이 5.6, 두께 0.36, 앞뒤 같은 모양, 원점 = 바닥 가운데). 창은 안쪽 불빛이 비친 불투명 판."""
    _door(k, False, True)


def kw_door_open(k):
    """1->14 두 짝이 양옆으로 1.58 씩 미끄러져 열림 (뒤로 멈춤). 열리면 문짝이 x ±1.6..±3.3 의 벽 자리로 들어감."""
    _door(k, True, True)


def kw_door_off(k):
    """가게 불이 꺼졌을 때의 닫힌 문 (창이 어두운 푸른빛)."""
    _door(k, False, False)


# ================================================================== 가마솥·궤짝·밥상
def kw_pot(k):
    """밥이 가득한 큰 가마솥 (폭 3.9(귀 포함), 높이 2.0 + 밥 0.5, 원점 = 바닥 가운데). 김 48 반복."""
    _crisp(_lathe(k, [(0, 0.22), (0.85, 0.28), (1.4, 0.62), (1.64, 1.15), (1.62, 1.68), (1.6, 1.78), (1.76, 1.84), (1.78, 1.94), (1.72, 2.0), (1.5, 2.0), (1.46, 1.7), (0, 1.6)], IRON, sides=72, rough=0.5), 50)
    _crisp(_lathe(k, [(1.5, 1.26), (1.7, 1.28), (1.72, 1.34), (1.7, 1.4), (1.5, 1.42)], IRON_LT, sides=72, rough=0.45), 50)
    for i in range(3):
        a = TAU * i / 3 + TAU / 4
        k.cyl(0.13, 0.7, (0.95 * math.cos(a), 0.95 * math.sin(a), 0.35), IRON, r2=0.2, sides=24, rough=0.5)
    for s in (1, -1):
        _stube(k, [(s * 1.6, 0.42, 1.55), (s * 1.88, 0.34, 1.62), (s * 1.97, 0, 1.64), (s * 1.88, -0.34, 1.62), (s * 1.6, -0.42, 1.55)], 0.1, IRON_LT, sides=16, rough=0.45)
    _mound(k, 1.49, 1.84, 0.62, 4, 70, 0.13)
    _steam(k, [(-0.65, 0.1, 0.0), (0.1, -0.25, 0.36), (0.7, 0.15, 0.7)], 2.5, 2.4, 0.34)


def _chest(k, lid=108.0):
    """나무 궤짝 (폭 3.3, 깊이 2.1, 높이 1.45), 뚜껑은 뒤로 열림."""
    W, D, H = 3.3, 2.1, 1.45
    _tub(k, [(W - 0.04, D - 0.04, 0.0), (W, D, 0.04), (W, D, H - 0.04), (W - 0.04, D - 0.04, H), (W - 0.36, D - 0.36, H), (W - 0.4, D - 0.4, H - 0.04), (W - 0.4, D - 0.4, 0.2)], WOOD, r=0.08)
    for x in (-1.15, 1.15):
        k.box((0.32, 0.14, H - 0.12), (x, D / 2, H / 2), GOLD_DK, rough=0.4, bevel=0.03)
        for s in (1, -1):
            k.sphere(0.075, (x, D / 2 + 0.07, H / 2 + s * 0.42), GOLD_HI, scale=(1, 0.6, 1), rough=0.35)
    k.box((0.62, 0.2, 0.6), (0, D / 2, H - 0.36), GOLD, rough=0.35, bevel=0.05)
    k.sphere(0.1, (0, D / 2 + 0.1, H - 0.36), WOOD_DK, scale=(1, 0.5, 1.2), rough=0.6)

    def lidf(q):
        n = 20

        def arc(R, h, z0=0.0):
            return [(D / 2 + R * math.cos(math.pi * i / n), z0 + h * math.sin(math.pi * i / n)) for i in range(n + 1)]
        _bevel(_prism(q, arc(D / 2, 0.72), W, WOOD_LT, "yz", 0.0, rough=0.7), 0.04)
        for x in (-1.15, 1.15):
            _bevel(_prism(q, arc(D / 2 + 0.1, 0.83, -0.05), 0.32, GOLD_DK, "yz", x, rough=0.4), 0.03)
        q.box((W - 0.4, D - 0.4, 0.2), (0, D / 2, 0.0), WOOD_DK, rough=0.8, bevel=0.03)                                      # 안쪽 판 (아랫면 -0.10)
    _pivot(k, "lid", (0, -D / 2 - 0.02, H + 0.1), lidf, rot=(lid, 0, 0))


def kw_chest_full(k):
    """금은보화가 넘치는 궤짝 (폭 3.3, 깊이 2.9, 높이 3.5(열린 뚜껑), 원점 = 바닥 가운데)."""
    _chest(k)
    r = random.Random(21)
    A, B, H, Z = 1.42, 0.82, 0.62, 1.18

    def zz(x, y):
        return Z + H * max(0.0, 1 - (x / A) ** 2 - (y / B) ** 2) ** 0.5
    n = 12
    _lathe(k, [(math.cos(math.pi / 2 * i / n), math.sin(math.pi / 2 * i / n)) for i in range(n + 1)], GOLD_DK, center=(0, 0, Z), sides=48, rough=0.4, scale=(A, B, H))
    pts = []
    for _ in range(4000):
        x, y = r.uniform(-1.3, 1.3), r.uniform(-0.72, 0.72)
        if (x / A) ** 2 + (y / B) ** 2 > 0.84 or any((x - p) ** 2 + (y - q) ** 2 < 0.27 ** 2 for p, q in pts):
            continue
        pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        z = zz(x, y)
        t = (-math.degrees(math.atan2(y / B ** 2 * H ** 2, z - Z + 0.2)) * 0.8 + r.uniform(-16, 16), math.degrees(math.atan2(x / A ** 2 * H ** 2, z - Z + 0.2)) * 0.8 + r.uniform(-16, 16), 0)
        if i % 5 == 2:
            T._gem(k, 0.2, 0.16, 0.2, ("#ef4d6a", "#3fa9f0", "#46c48a", "#a873e8")[(i // 5) % 4], (x, y, z + 0.1), rot=t, emit=0.15)
        elif i % 7 == 3:
            k.sphere(0.15, (x, y, z + 0.06), "#fff6ee", rough=0.25)
        else:
            k.cyl(0.21, 0.09, (x, y, z + 0.02 + 0.012 * (i % 4)), (GOLD, GOLD_HI)[i % 2], rot=t, sides=32, rough=0.3)
    for x, y, a in ((-1.2, 1.75, 0), (-0.62, 1.95, 40), (1.0, 1.85, 10)):                                                  # 앞에 흘러나온 동전
        k.cyl(0.24, 0.1, (x, y, 0.05), GOLD, rot=(0, 0, a), sides=32, rough=0.3)


def kw_ricebowls(k):
    """밥그릇 9개가 놓인 긴 나무 상 (폭 7, 깊이 1.8, 윗면 z 1.6, 원점 = 바닥 가운데)."""
    k.box((7.0, 1.8, 0.2), (0, 0, 1.5), WOOD_LT, rough=0.65, bevel=0.06)
    k.box((6.0, 0.16, 0.3), (0, 0.62, 1.31), WOOD, rough=0.7, bevel=0.04)
    k.box((6.0, 0.16, 0.3), (0, -0.62, 1.31), WOOD, rough=0.7, bevel=0.04)
    for x in (-3.0, 3.0):
        for y in (-0.62, 0.62):
            k.box((0.32, 0.32, 1.42), (x, y, 0.71), WOOD, rough=0.7, bevel=0.06)
        k.box((0.2, 1.1, 0.2), (x, 0, 0.42), WOOD_DK, rough=0.7, bevel=0.04)
    for i in range(9):
        _pivot(k, "bowl", (-3.0 + 0.75 * i, 0.3 if i % 2 == 0 else -0.32, 1.603), lambda q, i=i: _bowl_rice(q, 0.43, 0.42, ("#c9713f", "#7d8f9c", "#a9854f")[i % 3], i))


# ================================================================== 박쥐·눈·반짝·등불
def _bat(k, ph):
    """동글동글 귀여운 박쥐 (몸 지름 1.0, 날개 폭 약 3, +y 를 봄)."""
    Y._blob(k, [(0, 0, 0, 0.52, 0.47, 0.5), (0, 0.03, -0.18, 0.42, 0.4, 0.36)], BAT, voxel=0.05, smooth=4)
    k.sphere(1.0, (0, 0.27, -0.24), BAT_LT, scale=(0.3, 0.25, 0.26), rough=0.9)                                             # 배
    for s in (1, -1):
        _pivot(k, "ear", (s * 0.27, 0, 0.4), lambda q: (_lathe(q, [(0, -0.12), (0.19, -0.08), (0.17, 0.1), (0.09, 0.28), (0, 0.36)], BAT, sides=28, rough=0.9, scale=(1, 0.6, 1)),
                                                       q.sphere(1.0, (0, 0.085, 0.06), "#e79ab5", scale=(0.09, 0.05, 0.14), rough=0.9)), rot=(0, s * 20, 0))
        k.sphere(1.0, (s * 0.19, 0.4, 0.09), "#ffffff", scale=(0.14, 0.09, 0.16), rough=0.3, emit=0.15)
        k.sphere(1.0, (s * 0.17, 0.468, 0.085), "#241b33", scale=(0.075, 0.045, 0.095), rough=0.2)
        k.sphere(1.0, (s * 0.34, 0.33, -0.07), "#e79ab5", scale=(0.075, 0.05, 0.05), rough=0.9)

        def wing(q, s=s):
            T0 = [(1.35, 0.42), (1.08, -0.3), (0.62, -0.46), (0.05, -0.3)]
            O = [(-0.12, 0.14), (0.2, 0.34), (0.55, 0.56), (0.95, 0.6)]
            for (x0, z0), (x1, z1) in zip(T0, T0[1:]):                                       # 물결 모양 아래 가장자리
                cx, cz = (x0 + x1) / 2 - 0.08, (z0 + z1) / 2 + 0.27
                O += [((1 - t) ** 2 * x0 + 2 * t * (1 - t) * cx + t * t * x1, (1 - t) ** 2 * z0 + 2 * t * (1 - t) * cz + t * t * z1) for t in (0, 0.2, 0.4, 0.6, 0.8)]
            O += [T0[-1], (-0.12, -0.2)]
            _bevel(_prism(q, [(s * x, z) for x, z in O], 0.1, BAT_WING, "xz", 0.0, rough=0.9), 0.03)
            _stube(q, [(-0.05 * s, 0, 0.12), (0.5 * s, 0, 0.5), (0.95 * s, 0, 0.56), (1.33 * s, 0, 0.42)], [0.08, 0.075, 0.065, 0.045], BAT, sides=12, rough=0.9)
        w = _pivot(k, "wing", (s * 0.42, -0.06, 0.05), wing)
        _cyc(w, "rotation_euler", lambda u, s=s: (0, -s * (4 + 36 * _sin(u, 1, ph)), s * 8 * _sin(u, 1, ph + 0.25)), 8, step=1, deg=True)


def kw_bats(k):
    """동글동글한 박쥐 5마리가 퍼덕이며 맴돎 (48 반복, x -5.6..5.6, z 3.8..8.4, 원점 = 바닥 가운데)."""
    for i, (x, y, z, S) in enumerate(((-4.0, 0.4, 5.4, 0.9), (-2.3, -0.4, 7.9, 0.8), (0.1, -1.3, 5.8, 0.95), (2.2, -1.7, 7.9, 0.85), (4.1, 0.4, 4.9, 0.95))):
        ph = i * 0.382 % 1.0
        d = 1 if i % 2 else -1
        p = _pivot(k, "bat_%d" % i, (x, y, z), lambda q: _pivot(q, "b", (0, 0, 0), lambda c: _bat(c, ph), scale=S))
        _cyc(p, "location", lambda u: (x + 0.75 * d * _sin(u, 1, ph), y + 0.4 * _sin(u, 1, ph + 0.25), z + 0.32 * _sin(u, 2, ph) - 0.08 * _sin(u, 6, ph)), 48, step=1)
        _cyc(p, "rotation_euler", lambda u: (0, 9 * d * _sin(u, 1, ph + 0.25), -14 * d * _sin(u, 1, ph + 0.25)), 48, deg=True)


def kw_snow(k):
    """큰 눈송이 24개가 살랑이며 내려옴 (48 반복, x -6.5..6.5, y -4..6, z 0..11, 원점 = 바닥 가운데)."""
    r = random.Random(31)
    P, N = 48, 24
    for i in range(N):
        rad = r.uniform(0.16, 0.25)
        y0 = -4.0 + 10.0 * ((i * 0.618034) % 1.0)
        dx, dz = -r.uniform(0.8, 1.8), -r.uniform(4.6, 6.2)
        x0, z0 = -5.4 + 11.4 * ((i * 0.7548777 + 0.13) % 1.0), r.uniform(0.3 - dz, 11.0)
        o, ph, sw = (i * 29) % P, r.uniform(0, TAU), r.uniform(0.2, 0.4)

        def flake(q, i=i, rad=rad):
            c, w = ("#ffffff", "#f1f5fb")[i % 2], random.Random(i)
            Y._blob(q, [(0, 0, 0, rad)] + [(rad * 0.42 * math.cos(2.4 * j + i), rad * (-0.4 + 0.114 * j), rad * 0.42 * math.sin(2.4 * j + i), rad * w.uniform(0.68, 0.8)) for j in range(8)],
                    c, voxel=rad * 0.1, smooth=5, emit=0.3)
        p = _pivot(k, "snow_%02d" % i, (0, 0, 0), flake)
        L, S = [], []
        for f in range(P + 1):
            t = ((f + o) % P) / (P - 1.0)                                                    # t 0 과 1 은 이웃 프레임이고 둘 다 크기 0
            s = _ease(min(1.0, t / 0.14, (1 - t) / 0.14))
            L.append((1 + f, (x0 + dx * t + sw * math.sin(TAU * t + ph), y0, z0 + dz * t)))
            S.append((1 + f, (s, s, s)))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", S, "LINEAR", cyc=True)


def kw_spark(k):
    """금빛 반짝 별 10개 (폭 11, 높이 9, 48 반복, 가운데는 비움, 원점 = 아래 가운데)."""
    _twinkle(k, ((-4.4, 1.4, 1.2), (-2.6, 3.1, 0.9), (-4.8, 4.9, 1.05), (-2.0, 6.6, 1.15), (-3.9, 8.1, 0.95), (4.7, 1.3, 1.0), (2.7, 3.4, 1.1), (4.6, 5.2, 0.9), (1.8, 6.1, 0.95), (3.5, 7.8, 1.2)), seed=8, y=(-0.8, 0.8))


def kw_lamps(k):
    """동네 사람들이 든 등불 12개 (폭 12, 깊이 7, 등불 z 1.8..3.6). 걸음에 맞춰 출렁이고 흔들림 48 반복.
    다가오는 움직임은 장면의 path 로 준다 (반복 이음매가 튀지 않게 제자리 걸음). 원점 = 바닥 가운데."""
    r = random.Random(6)
    for i in range(12):
        x, y, z = -5.4 + 10.8 * i / 11, -3.0 * (i % 3) + r.uniform(-0.4, 0.4), 3.3 + r.uniform(-0.25, 0.25)
        ph = (i * 0.382) % 1.0

        def one(q):
            _stube(q, [(0, -0.8, -0.12), (0, -0.4, 0.0), (0, 0.0, 0.0), (0, 0.16, -0.05)], [0.07, 0.065, 0.06, 0.05], WOOD_DK, sides=16, rough=0.7)      # 든 막대
            h = _pivot(q, "hang", (0, 0, 0.0), lambda c: lantern(c, "kwl%02d" % i))
            _cyc(h, "rotation_euler", lambda u: (6 * _sin(u, 2, ph + 0.2), 8 * _sin(u, 2, ph), 0), 48, deg=True)
        p = _pivot(k, "lamp_%02d" % i, (x, y, z), one)
        _cyc(p, "location", lambda u: (x + 0.07 * _sin(u, 2, ph), y, z + 0.09 * _sin(u, 4, ph)), 48)


# ------------------------------------------------------------------ 목록
NAMES = "kw_coffin kw_coffin_open kw_door kw_door_open kw_door_off kw_pot kw_lamps kw_bats kw_chest_full kw_ricebowls kw_snow kw_spark".split()
_NOSHADOW = {"kw_snow", "kw_spark", "kw_lamps"}
_NS_PART = ("steam", "spark_")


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


BUILDERS = {n: _build(n) for n in NAMES}
SIZES = {
    "kw_coffin": dict(size=(3.4, 7.0, 1.9)), "kw_coffin_open": dict(size=(6.4, 7.0, 1.9)),
    "kw_door": dict(size=(3.4, 0.36, 5.6)), "kw_door_open": dict(size=(6.7, 0.36, 5.6)), "kw_door_off": dict(size=(3.4, 0.36, 5.6)),
    "kw_pot": dict(size=(3.9, 3.6, 2.5)), "kw_lamps": dict(size=(12.0, 7.0, 3.6)), "kw_bats": dict(size=(11.5, 3.0, 8.6)),
    "kw_chest_full": dict(size=(3.4, 3.4, 3.5)), "kw_ricebowls": dict(size=(7.0, 1.8, 2.3)), "kw_snow": dict(size=(13.0, 10.0, 11.0)), "kw_spark": dict(size=(11.0, 2.0, 9.5)),
}
