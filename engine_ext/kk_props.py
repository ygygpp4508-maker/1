# -*- coding: utf-8 -*-
"""38편 "사기꾼 사부의 진짜 제자" 무대 소품과 손 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 지어낸 동양풍 산골 살림. 실제 작품의 디자인·문양을 닮지 않음. 글자 없음.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (kk_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽. 장면 첫 프레임 = 1, 반복은 48프레임.

반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 띄우거나 둥근 면으로. 가는 선·촘촘한 무늬·반투명 재질 없음. 사라짐은 크기 0.
"""
import math
import random

import fk_props as F
import game_props as G
import tw_props as T

_plate, _prism, _round_rect, _lathe, _mesh = F._plate, F._prism, F._round_rect, F._lathe, F._mesh
_keys, _pivot, _cyc, _ease = F._keys, F._pivot, F._cyc, F._ease
_curve, _stube, _blob, _crisp, _bevel, _ramp, _paint, _polar, _noise, _steam = F._curve, F._stube, F._blob, F._crisp, F._bevel, F._ramp, F._paint, F._polar, F._noise, F._steam
_box_b = F._box_b
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
WOOD, WOOD_DK, WOOD_HI = "#b67c48", "#85542e", "#d8a368"
BARK, BARK_DK = "#7d573a", "#5b3d28"
FACE, FACE_DK = "#eec78c", "#c98f52"                         # 나무 자른 면
ROPE = "#d9b877"
WHITE, CREAM = "#fdfaf0", "#f6e7c4"
SKY, SAGE, MUST, CORAL, NAVY = "#86c5e6", "#8fae86", "#e6b544", "#e98a6a", "#3c5488"
WATER, WATER_HI = "#5fb9df", "#c5ecf7"
POT, POT_DK, POT_HI = "#6b3f2a", "#472618", "#8f5a3c"
IRON, IRON_DK = "#aeb8c4", "#5d6673"
SOUP, RICE = "#e9b25c", "#fff8ea"
LEAF = "#6fae4e"
RED = "#d9482f"


# ================================================================== 도우미
def _wood_band(ob, a=WOOD_DK, b=WOOD, c=WOOD_HI, n=14, seed=0.0, rough=0.75):
    """세로 널빤지 느낌의 굵은 결 (널마다 색이 조금씩 다름, 이음은 부드럽게)."""
    def col(x, y, z):
        t = (math.atan2(y, x) / TAU + 1.0) * n
        i, u = int(t), t - int(t)
        v = 0.5 + 0.30 * math.sin(i * 2.4 + seed)
        e = min(1.0, min(u, 1 - u) / 0.10)
        return _ramp([(0, a), (0.5, b), (1, c)], v * (0.35 + 0.65 * _ease(e)))
    return _paint(ob, col, rough=rough)


def _shape_wave(ob, fn, amp_name="w"):
    """fn(x, y, z) -> (cos 몫 xyz, sin 몫 xyz): 48프레임에 한 바퀴 도는 물결을 모양 키 두 개로 (이음매 없음)."""
    ob.shape_key_add(name="base")
    co = [v.co.copy() for v in ob.data.vertices]
    for q in (0, 1):
        kb = ob.shape_key_add(name=amp_name + str(q), from_mix=False)
        kb.slider_min, kb.slider_max = -1.0, 1.0
        for i, c in enumerate(co):
            d = fn(*c)[q]
            kb.data[i].co = (c.x + d[0], c.y + d[1], c.z + d[2])
        for j in range(25):
            a = TAU * (j % 24) / 24
            kb.value = math.cos(a) if q == 0 else math.sin(a)
            kb.keyframe_insert("value", frame=1 + 2 * j)
    T._interp(ob.data.shape_keys, "LINEAR", True)


def _sheet(k, P, th, col, rough=0.95, emit=0.0):
    """P[j][i] = (x, y, z) 격자 -> 두께 th 의 천 (테두리는 둥글게 닫음)."""
    from mathutils import Vector
    m, n = len(P), len(P[0])
    Q = [[Vector(p) for p in r] for r in P]
    V, Fc = [], []
    N = []
    for j in range(m):
        r = []
        for i in range(n):
            a = Q[j][min(n - 1, i + 1)] - Q[j][max(0, i - 1)]
            b = Q[min(m - 1, j + 1)][i] - Q[max(0, j - 1)][i]
            r.append(a.cross(b).normalized())
        N.append(r)
    for sg in (1, -1):
        for j in range(m):
            for i in range(n):
                e = min(i, n - 1 - i, j, m - 1 - j)
                h = th / 2 * (0.35 if e == 0 else (0.85 if e == 1 else 1.0))
                V.append(tuple(Q[j][i] + N[j][i] * h * sg))
    o = m * n
    for j in range(m - 1):
        for i in range(n - 1):
            a = j * n + i
            Fc += [(a, a + 1, a + n + 1, a + n), (o + a, o + a + n, o + a + n + 1, o + a + 1)]
    B = list(range(n)) + [j * n + n - 1 for j in range(1, m)] + [(m - 1) * n + i for i in range(n - 2, -1, -1)] + [j * n for j in range(m - 2, 0, -1)]
    Fc += [(B[i], o + B[i], o + B[(i + 1) % len(B)], B[(i + 1) % len(B)]) for i in range(len(B))]
    return _crisp(_mesh(k, V, Fc, col, rough, emit), 75)


def _lump(k, c, r, col, seed=0, rough=0.95):
    """구겨진 빨래 한 덩이 (둥글고 굵은 주름). r = (rx, ry, rz)."""
    s = 1.7 * seed

    def rad(dx, dy, dz):
        e = 1 / math.sqrt((dx / r[0]) ** 2 + (dy / r[1]) ** 2 + (dz / r[2]) ** 2)
        w = math.sin(5.0 * dx + 3.0 * dz + s) + 0.8 * math.sin(6.5 * dz - 3.5 * dx + 1.3 * s + 1) + 0.6 * math.sin(7 * dy + 4 * dx + s)
        return e * (1 + 0.045 * w)
    ob = _polar(k, rad, col, c, 88, 48, rough=rough)
    hi = _ramp([(0, col)], 0)

    def shade(x, y, z):
        dx, dy, dz = x - c[0], y - c[1], z - c[2]
        L = math.sqrt(dx * dx + dy * dy + dz * dz) or 1.0
        e = rad(dx / L, dy / L, dz / L) * math.sqrt((dx / L / r[0]) ** 2 + (dy / L / r[1]) ** 2 + (dz / L / r[2]) ** 2)
        q = 0.78 + 0.22 * _ease((e - 0.92) / 0.14)
        return tuple(v * q for v in hi)
    return _paint(ob, shade, rough=rough)


def _ring_face(ob, r, axis="z", c=(0, 0, 0), n=3.0):
    """자른 나무 면의 굵은 나이테 색."""
    def col(x, y, z):
        a, b = {"z": (x - c[0], y - c[1]), "y": (x - c[0], z - c[2])}[axis]
        q = math.hypot(a, b) / r
        return _ramp([(0, FACE_DK), (0.5, FACE), (1, FACE)], 0.5 + 0.5 * math.cos(TAU * n * q + 0.5 * math.sin(3 * math.atan2(b, a))))
    return _paint(ob, col, rough=0.85)


# ================================================================== 빨래통
def _tub(k, R=1.2, H=1.05, water=True):
    """둥근 나무 빨래통 (원점 = 바닥 가운데)."""
    ob = _crisp(_lathe(k, [(0, 0), (0.80 * R, 0), (0.84 * R, 0.04), (0.98 * R, H - 0.05), (0.96 * R, H), (0.87 * R, H), (0.85 * R, H - 0.05), (0.76 * R, 0.16), (0, 0.16)], WOOD, sides=112, rough=0.75), 50)
    _wood_band(ob)
    for z in (0.24 * H, 0.74 * H):
        k.torus((0.84 + 0.14 * z / H) * R + 0.015, 0.062, (0, 0, z), ROPE, seg=96, ring=14, rough=0.8)
    if water:
        w = _crisp(_lathe(k, [(0, H - 0.40), (0.80 * R, H - 0.40), (0.82 * R, H - 0.21), (0.70 * R, H - 0.20), (0, H - 0.20)], WATER, sides=72, rough=0.15), 60)
        _paint(w, lambda x, y, z: _ramp([(0, WATER), (0.6, WATER), (1, WATER_HI)], math.hypot(x, y) / (0.82 * R) + 0.10 * math.sin(4 * math.atan2(y, x))), rough=0.15, emit=0.05)


def _suds(k, items):
    for x, y, z, r in items:
        k.sphere(r, (x, y, z), "#f2fbff", rough=0.5, emit=0.12)


def kk_tub(k):
    """나무 빨래통, 물과 빨래 (폭 2.5, 높이 1.5)."""
    _tub(k)
    _lump(k, (0.36, 0.10, 0.98), (0.52, 0.46, 0.34), WHITE, 1)
    _lump(k, (-0.38, -0.18, 0.94), (0.46, 0.44, 0.32), SKY, 2)
    _lump(k, (-0.12, 0.42, 0.90), (0.42, 0.32, 0.24), MUST, 3)
    # 통 앞으로 늘어진 흰 천
    P = []
    for j in range(22):
        u = j / 21
        yz = _curve([(0.55, 0.98), (0.98, 1.10), (1.24, 1.02), (1.27, 0.70), (1.24, 0.34)], 8)
        a = yz[int(round(u * (len(yz) - 1)))]
        P.append([(0.62 + (0.34 + 0.05 * u) * (-1 + 2 * i / 16) , a[0] - 0.10 * abs(-1 + 2 * i / 16) ** 2 + 0.030 * math.sin(9 * i / 16 + 1), a[1] + 0.02 * math.sin(7 * i / 16)) for i in range(17)])
    _sheet(k, P, 0.09, WHITE)
    _suds(k, ((0.02, -0.40, 0.92, 0.13), (0.16, -0.52, 0.91, 0.09), (-0.72, 0.30, 0.90, 0.11), (0.80, -0.30, 0.90, 0.10), (-0.60, 0.44, 0.89, 0.07)))


def kk_tub_big(k):
    """빨래가 산더미로 쌓인 통 (폭 3.4, 높이 4)."""
    _tub(k, 1.45, 1.20, water=False)
    _lump(k, (0, 0, 1.02), (1.20, 1.16, 0.42), CREAM, 9)
    L = [(0.72, 0.42, 1.45, 0.80, WHITE), (-0.66, 0.46, 1.42, 0.78, SKY), (0.05, -0.50, 1.50, 0.85, SAGE), (0.10, 0.72, 1.40, 0.62, CORAL),
         (0.62, 0.05, 2.02, 0.72, MUST), (-0.60, 0.10, 2.05, 0.74, WHITE), (0.02, 0.50, 2.02, 0.66, NAVY),
         (0.38, 0.12, 2.62, 0.64, SKY), (-0.34, 0.22, 2.68, 0.60, CORAL), (0.04, 0.10, 3.18, 0.56, WHITE), (-0.02, 0.12, 3.62, 0.36, MUST)]
    for i, (x, y, z, r, c) in enumerate(L):
        _lump(k, (x, y, z), (r, 0.88 * r, 0.62 * r), c, i + 1)
    for s, c, x, z in ((1, WHITE, 1.02, 1.62), (-1, MUST, -1.04, 1.58)):          # 옆으로 흘러내린 소매
        _stube(k, [(x - 0.35 * s, 0.35, z + 0.05), (x, 0.62, z), (x + 0.36 * s, 0.72, z - 0.35), (x + 0.42 * s, 0.74, z - 0.92)], [0.16, 0.20, 0.21, 0.24], c, n=8, sides=22, rough=0.95)


# ================================================================== 빨랫줄
def _hang(k, x, z, w, h, col, ph, trim=None, sway=0.42, nx=26, nz=22):
    """줄에 걸린 천 한 장: 줄 위로 접혀 넘어가고, 아래로 갈수록 크게 펄럭임 (원점 = 줄 가운데)."""
    def f(kk):
        P = []
        for j in range(nz + 1):
            u = j / nz
            row = []
            for i in range(nx + 1):
                a = -1 + 2 * i / nx
                y = 0.09 + 0.05 * math.sin(3 * a + ph) * u + 0.06 * math.sin(7.0 * a + 2 * ph) * u ** 0.7
                if u < 0.06:
                    q = u / 0.06
                    row.append((a * w / 2, 0.09 * math.sin(math.pi / 2 * q), 0.09 * math.cos(math.pi / 2 * q)))
                else:
                    row.append((a * w / 2 * (1 - 0.03 * math.sin(math.pi * u)), y, -h * (u - 0.06) / 0.94))
            P.append(row)
        ob = _sheet(kk, P, 0.075, col)
        if trim:
            c0, c1 = _ramp([(0, col)], 0), _ramp([(0, trim)], 0)
            _paint(ob, lambda x_, y_, z_: c1 if -0.86 * h < z_ < -0.70 * h else c0, rough=0.95)

        def wave(x_, y_, z_):
            u = min(1.0, max(0.0, -z_ / h))
            A, p = sway * u ** 1.4, 2.6 * u - 0.9 * x_ / w * 2 + ph
            q = 2.4 * x_ / w * 2 + ph                         # 아랫단이 옆으로 물결치며 들썩임 (앞에서도 보이게)
            sx, sz = 0.10 * u ** 1.6, 0.15 * u ** 2
            return ((sx * math.cos(p), A * math.cos(p), sz * math.cos(q)), (sx * math.sin(p), A * math.sin(p), sz * math.sin(q)))
        _shape_wave(ob, wave)
    return _pivot(k, "cloth", (x, 0, z), f)


def kk_line(k):
    """두 장대 사이 빨랫줄, 흰 천과 색 천이 바람에 펄럭 (48 반복, 폭 9.4, 높이 5.4. 천은 z 1.2 ~ 5.0, 앞뒤로 0.4 까지 나부낌)."""
    def zr(x):
        return 4.72 + 0.022 * x * x
    for s in (1, -1):
        ob = _stube(k, [(s * 4.45, 0, 0), (s * 4.40, 0, 1.8), (s * 4.44, 0, 3.6), (s * 4.42, 0, 5.3)], [0.17, 0.155, 0.145, 0.12], WOOD_DK, n=8, sides=22, rough=0.8)
        for t in (-1, 1):                                    # 끝이 갈라진 장대
            _stube(k, [(s * 4.42, 0, 4.95), (s * 4.42 + 0.16 * t, 0, 5.18), (s * 4.42 + 0.22 * t, 0, 5.42)], [0.10, 0.085, 0.07], WOOD_DK, n=6, sides=16, rough=0.8)
        _blob(k, [(s * 4.45 + 0.30 * math.cos(a), 0.30 * math.sin(a), 0.08, 0.24, 0.24, 0.20) for a in (0.3, 1.4, 2.5, 3.6, 4.7, 5.8)], "#a99a86", voxel=0.06, smooth=4, rough=0.95)
        k.torus(0.15, 0.06, (s * 4.42, 0, zr(4.42)), ROPE, seg=36, ring=12, rough=0.8)
    _stube(k, [(x, 0, zr(x)) for x in (4.42, 2.9, 1.45, 0, -1.45, -2.9, -4.42)], 0.052, ROPE, n=8, sides=14, rough=0.85)
    for x, w, h, c, ph, tr in ((3.05, 1.90, 3.0, WHITE, 0.0, None), (1.10, 1.55, 2.2, SKY, 1.4, None), (-0.85, 1.85, 3.3, WHITE, 2.7, CREAM), (-2.98, 1.75, 2.5, MUST, 4.2, None)):
        _hang(k, x, zr(x), w, h, c, ph, tr)
        for s in (1, -1):                                     # 통통한 나무 집게
            xx = x + s * w * 0.36
            _pivot(k, "peg", (xx, 0.02, zr(xx) + 0.02), lambda kk: _bevel(kk.box((0.15, 0.36, 0.34), (0, 0, 0), WOOD_HI, rough=0.7, bevel=0.0), 0.06))


# ================================================================== 장작
def _bark(ob, rough=0.95):
    return _paint(ob, lambda x, y, z: _ramp([(0, BARK_DK), (0.55, BARK), (1, "#9a7350")], 0.55 + 0.30 * math.sin(11 * math.atan2(y, x) + 1.2 * math.sin(2.2 * z)) + 0.10 * math.sin(3 * z + 5 * x)), rough=rough)


def _stump(k, R, H, root=0.35, seed=0.0):
    """그루터기: 물결진 옆면, 밝은 윗면, 뿌리 (원점 = 바닥)."""
    n, V, Fc = 96, [], []
    rows = [(0.0, 1.0), (0.06, 0.92), (0.16, 0.62), (0.34, 0.26), (0.6, 0.06), (0.92, 0.0), (1.0, -0.03)]
    for u, e in rows:
        for i in range(n):
            t = TAU * i / n
            r = R * (1 + 0.035 * math.sin(3 * t + seed) + 0.020 * math.sin(7 * t)) + root * e * (0.35 + 0.65 * max(0.0, math.cos(2.5 * t + seed)) ** 2)
            V.append((r * math.cos(t), r * math.sin(t), H * u))
    for j in range(len(rows) - 1):
        Fc += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    Fc += [tuple(range(n))[::-1], tuple((len(rows) - 1) * n + i for i in range(n))]
    _bark(_crisp(_mesh(k, V, Fc, BARK, 0.95), 50))
    pr = [(0, H - 0.05), (0.90 * R, H - 0.05), (0.93 * R, H + 0.02), (0.90 * R, H + 0.05)] + [(0.90 * R * (1 - j / 16), H + 0.05) for j in range(1, 16)] + [(0, H + 0.05)]
    _ring_face(_crisp(_lathe(k, pr, FACE, sides=72, rough=0.85), 60), 0.9 * R)


def _log(k, R, L, seed=0.0):
    """세워 놓은 통나무 (원점 = 바닥, z 방향)."""
    _bark(_crisp(_lathe(k, [(0, 0.02), (0.93 * R, 0.02), (R, 0.08), (R, L - 0.08), (0.94 * R, L - 0.02), (0, L - 0.02)], BARK, sides=64, rough=0.95), 50))
    for z, s in ((L, 1),):
        pr = [(0, z - 0.06), (0.84 * R, z - 0.06), (0.87 * R, z + 0.01), (0.84 * R, z + 0.035)] + [(0.84 * R * (1 - j / 14), z + 0.035) for j in range(1, 14)] + [(0, z + 0.035)]
        _ring_face(_crisp(_lathe(k, pr, FACE, sides=64, rough=0.85), 60), 0.84 * R, n=2.5)


def kk_stump(k):
    """나무 그루터기 위에 세운 통나무 (폭 2.2, 높이 1.75. 통나무만 z 0.85 ~ 1.75)."""
    _stump(k, 0.86, 0.80)
    _pivot(k, "log", (0, 0, 0.86), lambda kk: _log(kk, 0.36, 0.86))


def kk_wood(k):
    """쪼갠 장작더미 (폭 4.2, 깊이 1.5, 높이 1.75, 자른 면이 앞을 봄)."""
    r = random.Random(7)
    R = 0.40
    z = 0.0
    for j, n in enumerate((5, 4, 3)):
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.83 + r.uniform(-0.03, 0.03)
            L = 1.35 + 0.10 * r.random()
            y = r.uniform(-0.06, 0.06)

            def one(kk):
                s = 1 if (i + j) % 2 else -1
                # 통나무를 반으로 쪼갠 조각: 껍질 통(반원) + 밝은 속
                n_ = 24
                O = [(R * math.cos(math.pi * q / n_), R * math.sin(math.pi * q / n_)) for q in range(n_ + 1)]
                b = _bevel(_prism(kk, O[::-1], L, BARK, "xz", 0.0, rough=0.95), 0.03)
                O2 = [(0.86 * a, 0.055 + 0.74 * c) for a, c in O]
                f = _prism(kk, O2[::-1], L + 0.12, FACE, "xz", 0.0, rough=0.85)
                _bevel(f, 0.02)
                _pivot(kk, "grain", (0, 0, 0), lambda q: [_stube(q, [(0.52 * R * c_ * math.cos(a_), L / 2 + 0.085, 0.055 + 0.52 * R * c_ * math.sin(a_)) for a_ in [math.radians(18 + 16 * h) for h in range(10)]], 0.034, FACE_DK, n=3, sides=10, rough=0.85) for c_ in (0.62, 1.2)])
            _pivot(k, "w", (x, y, z + 0.02), one, rot=(0, r.uniform(-4, 4), r.uniform(-3, 3)))
        z += 0.50
    _pivot(k, "lean", (-2.42, 0.30, 0.02), lambda kk: _bevel(_prism(kk, [(-0.30, -0.16), (0.30, -0.16), (0.0, 0.30)], 1.25, FACE, "xy", 0.65, rough=0.85), 0.04), rot=(0, 13, 20))


# ================================================================== 장독
JR = 2.92                                                     # 가장 넓은 반지름


def kk_jar(k):
    """사람이 숨는 아주 큰 장독 (폭 5.9, 높이 3.3, 입구 지름 4.9. 안이 비어 키 1.05 인물을 (0, 0, -1.2)에 세우면 머리만 나오고, 위로 일어나도 소매가 안 닿음)."""
    out = _curve([(1.80, 0.0), (2.02, 0.16), (2.46, 0.80), (2.80, 1.50), (JR, 2.10), (2.86, 2.60), (2.70, 2.96), (2.60, 3.06)], 7)
    inn = _curve([(2.47, 3.00), (2.60, 2.90), (2.75, 2.58), (2.81, 2.10), (2.69, 1.52), (2.35, 0.84), (1.90, 0.26)], 7)
    P = [(0, 0)] + out + [(2.62, 3.09), (2.70, 3.12), (2.75, 3.17), (2.75, 3.24), (2.68, 3.29), (2.53, 3.29), (2.46, 3.24), (2.46, 3.08)] + inn + [(0, 0.20)]
    ob = _crisp(_lathe(k, P, POT, sides=112, rough=0.28), 45)

    def col(x, y, z):
        r = math.hypot(x, y)
        inside = z > 0.15 and r < 2.84 and (r < 1.7 or (r < 2.475 and z > 3.07) or any(abs(r - a) < 0.008 and abs(z - b) < 0.008 for a, b in inn))
        if inside:
            return _ramp([(0, "#1d110b"), (1, "#3a2115")], (z - 2.2) / 1.2)
        return _ramp([(0, POT_DK), (0.55, POT), (1, POT_HI)], 0.25 + 0.20 * z + 0.05 * math.sin(3 * math.atan2(y, x)))
    _paint(ob, col, rough=0.28)
    for z, r in ((1.95, 2.90), (2.20, 2.915)):                # 손가락으로 그은 듯한 굵은 띠
        k.torus(r, 0.045, (0, 0, z), POT_DK, seg=112, ring=12, rough=0.35)
    # 앞면의 굵은 물결 무늬
    pts = []
    for i in range(49):
        a = math.radians(90 + 62 * (-1 + 2 * i / 48))
        z = 1.42 + 0.13 * math.sin(TAU * 3 * i / 48)
        r = next(p[0] + (q[0] - p[0]) * (z - p[1]) / (q[1] - p[1]) for p, q in zip(out, out[1:]) if p[1] <= z <= q[1]) + 0.012
        pts.append((r * math.cos(a), r * math.sin(a), z))
    G._tube(k, pts, 0.055, POT_HI, sides=14, rough=0.35)


def kk_jarlid(k):
    """장독 뚜껑 (지름 3.3, 높이 0.75, 원점 = 아래 가운데. 머리 위에 얹는 크기. 빈 kk_jar 를 덮을 때는 scale 1.7, z 3.2)."""
    ob = _crisp(_lathe(k, [(0, 0.10), (1.20, 0.10), (1.36, 0.0), (1.58, 0.0), (1.66, 0.06), (1.64, 0.15), (1.42, 0.24), (0.95, 0.36), (0.45, 0.44), (0.26, 0.46), (0.22, 0.54), (0.34, 0.62), (0.34, 0.70), (0.24, 0.76), (0, 0.77)], POT, sides=96, rough=0.28), 50)
    _paint(ob, lambda x, y, z: _ramp([(0, POT_DK), (0.5, POT), (1, POT_HI)], 0.30 + 0.75 * z), rough=0.28)
    k.torus(1.02, 0.045, (0, 0, 0.345), POT_DK, seg=88, ring=12, rough=0.35)


# ================================================================== 밥상
def _bowl(k, R=0.5, full=True):
    """누런 놋빛 국밥 그릇 (원점 = 바닥, 지름 2R, 높이 약 0.95R)."""
    _crisp(_lathe(k, [(0, 0), (0.46 * R, 0), (0.50 * R, 0.05 * R), (0.50 * R, 0.12 * R), (0.80 * R, 0.30 * R), (0.97 * R, 0.62 * R), (1.02 * R, 0.90 * R), (1.0 * R, 0.96 * R), (0.93 * R, 0.96 * R), (0.90 * R, 0.90 * R), (0.84 * R, 0.62 * R), (0, 0.60 * R)], "#e3dcc8", sides=72, rough=0.35), 45)
    k.torus(0.985 * R, 0.055 * R, (0, 0, 0.94 * R), NAVY, seg=72, ring=12, rough=0.4)
    if full:
        _crisp(_lathe(k, [(0, 0.5 * R), (0.80 * R, 0.55 * R), (0.875 * R, 0.76 * R), (0.80 * R, 0.80 * R), (0, 0.80 * R)], SOUP, sides=56, rough=0.25), 50)
        _polar(k, lambda a, b, c: (1 + 0.05 * math.sin(9 * a + 2) * math.sin(8 * c + b * 7)) / math.sqrt((a / (0.44 * R)) ** 2 + (b / (0.42 * R)) ** 2 + (c / (0.26 * R)) ** 2), RICE, (0, 0, 0.84 * R), 48, 28, rough=0.8)
        for a, c, q in ((25, "#a4623f", 0.20), (75, LEAF, 0.13), (150, "#a4623f", 0.19), (205, LEAF, 0.13), (255, "#e8593a", 0.12), (315, "#a4623f", 0.18)):
            t = math.radians(a)
            k.sphere(1.0, (0.62 * R * math.cos(t), 0.62 * R * math.sin(t), 0.83 * R), c, scale=(q * R, 0.85 * q * R, 0.08 * R), rough=0.5)


def _spoon(k, L=1.0, col="#d9a94e"):
    F._spoon(k, L, col)


def kk_table(k):
    """낮은 밥상: 김 나는 국밥 두 그릇과 반찬 셋 (폭 4.2, 깊이 2.3, 상 높이 1.0, 그릇까지 1.5, 김은 48 반복으로 z 2.7 까지)."""
    _bevel(_prism(k, _round_rect(4.2, 2.3, 0.5, 10), 0.16, WOOD, "xy", 0.90, rough=0.45), 0.05)
    O = _round_rect(4.08, 2.18, 0.46, 10)
    O = [(a[0] + (b[0] - a[0]) * i / 14, a[1] + (b[1] - a[1]) * i / 14) for a, b in zip(O, O[1:] + O[:1]) for i in range(14 if math.dist(a, b) > 1 else 1)]
    F._loop(k, [(x, y, 1.0) for x, y in O], 0.07, WOOD_DK)
    _bevel(_prism(k, _round_rect(3.5, 1.7, 0.3, 8), 0.16, WOOD_DK, "xy", 0.76, rough=0.6), 0.04)
    for sx in (1, -1):
        for sy in (1, -1):
            _stube(k, [(sx * 1.52, sy * 0.66, 0.78), (sx * 1.68, sy * 0.76, 0.45), (sx * 1.60, sy * 0.72, 0.18), (sx * 1.74, sy * 0.80, 0.07)], [0.13, 0.115, 0.095, 0.11], WOOD_DK, n=8, sides=18, rough=0.6)
    z = 0.985
    for x in (1.12, -1.12):
        _pivot(k, "bowl", (x, 0.12, z), lambda kk: _bowl(kk, 0.56), rot=(0, 0, 40 * x))
        _pivot(k, "sp", (x - 0.72, 0.62, z + 0.065), lambda kk: _spoon(kk, 0.95), rot=(90, 0, 0)).rotation_euler = (math.radians(-90), 0, math.radians(6))
        _steam(k, ((x - 0.16, 0.10, 0.0), (x + 0.16, 0.0, 0.36), (x, 0.16, 0.70)), z + 0.62, 1.0, 0.15)
    for x, y, c, kind in ((0.0, -0.30, RED, 0), (0.0, 0.62, LEAF, 1), (1.72, -0.72, "#ffd257", 2), (-1.72, -0.72, "#e0925a", 0)):
        def dish(kk):
            _crisp(_lathe(kk, [(0, 0), (0.17, 0), (0.20, 0.03), (0.31, 0.12), (0.33, 0.16), (0.29, 0.17), (0.20, 0.10), (0, 0.10)], "#f4efe0", sides=48, rough=0.35), 50)
            if kind == 2:
                kk.sphere(1.0, (0, 0, 0.13), WHITE, scale=(0.24, 0.22, 0.06), rough=0.5)
                kk.sphere(1.0, (0, 0.01, 0.18), "#ffb92e", scale=(0.11, 0.11, 0.07), rough=0.3)
            else:
                for q in range(6):
                    a = 2.4 * q
                    rr = 0.13 if q else 0
                    kk.sphere(1.0, (rr * math.cos(a), rr * math.sin(a), 0.16 + (0.07 if q == 0 else 0)), c, scale=(0.12, 0.10, 0.075), rough=0.55)
        _pivot(k, "dish", (x * 0.92, y, z), dish)


# ================================================================== 북
def kk_drum(k):
    """받침 위의 큰 북 (폭 4.2, 깊이 2.0, 높이 4.4. 앞면 가운데 z 2.55, 지름 3.1)."""
    zc = 2.55

    def body(kk):
        ob = _crisp(_lathe(kk, [(0, -0.80), (1.52, -0.80), (1.60, -0.72), (1.78, -0.30), (1.82, 0.0), (1.78, 0.30), (1.60, 0.72), (1.52, 0.80), (0, 0.80)], "#3f7f7a", sides=112, rough=0.5), 45)
        _wood_band(ob, "#2f625e", "#3f7f7a", "#4d938c", n=18, rough=0.5)
        for s in (1, -1):
            _crisp(_lathe(kk, [(0, s * 0.70), (1.56, s * 0.70), (1.60, s * 0.86), (1.50, s * 0.92), (0, s * 0.92)][:: s], "#f3dfb6", sides=112, rough=0.7), 50)
            kk.torus(1.60, 0.085, (0, 0, s * 0.78), RED, seg=112, ring=14, rough=0.5)
            for i in range(16):
                a = TAU * i / 16
                kk.sphere(1.0, (1.665 * math.cos(a), 1.665 * math.sin(a), s * 0.60), "#e0ab45", scale=(0.075, 0.075, 0.075), rough=0.3)
        _crisp(_lathe(kk, [(0, -0.99), (0.52, -0.99), (0.56, -0.95), (0.56, -0.86), (0, -0.86)], RED, sides=64, rough=0.6), 45)       # 가운데 주홍 동그라미
        _crisp(_lathe(kk, [(0, -1.05), (0.24, -1.05), (0.27, -1.02), (0.27, -0.95), (0, -0.95)], "#f3dfb6", sides=48, rough=0.6), 45)
    _pivot(k, "body", (0, 0, zc), body, rot=(90, 0, 0))
    for s in (1, -1):                                         # 받침
        _stube(k, [(s * 1.95, 0, 0.18), (s * 1.96, 0, 1.4), (s * 1.94, 0, 2.6), (s * 1.96, 0, 3.05)], [0.15, 0.14, 0.14, 0.17], WOOD_DK, n=6, sides=20, rough=0.6)
        k.sphere(0.20, (s * 1.96, 0, 3.18), "#e0ab45", rough=0.35)
        _box_b(k, (0.42, 2.0, 0.26), (s * 1.95, 0, 0.13), WOOD_DK, 0.08)
    _box_b(k, (3.7, 0.30, 0.26), (0, 0, 0.46), WOOD, 0.07)
    for s in (1, -1):                                         # 북을 받치는 턱
        _stube(k, [(s * 0.9, -0.0, 0.52), (s * 1.20, 0, 0.92), (s * 1.46, 0, 1.36)], [0.15, 0.14, 0.13], WOOD, n=6, sides=18, rough=0.6)


# ================================================================== 보따리
def _bundle(k, r, col, dk, seed=0):
    """둥근 보따리: 천이 모여 위에서 묶임 (원점 = 바닥, 지름 2r, 높이 약 2.1r)."""
    def rad(dx, dy, dz):
        e = 1 / math.sqrt(dx ** 2 + dy ** 2 + (dz / 0.82) ** 2) * r
        up = max(0.0, dz)
        a = math.atan2(dy, dx)
        return e * (1 + 0.05 * up * math.cos(9 * a + seed) + 0.20 * up ** 6 + 0.02 * math.sin(4 * dx + 5 * dy + seed))
    ob = _polar(k, rad, col, (0, 0, 0.80 * r), 112, 72, rough=0.95)
    c0, c1 = _ramp([(0, dk)], 0), _ramp([(0, col)], 0)
    _paint(ob, lambda x, y, z: tuple(a + (b - a) * min(1.0, max(0.0, 0.72 + 0.28 * math.cos(9 * math.atan2(y, x) + seed) * _ease((z / r - 0.9) / 0.6))) for a, b in zip(c0, c1)), rough=0.95)
    z = 1.80 * r
    _polar(k, lambda a, b, c: 1 / math.sqrt((a / (0.27 * r)) ** 2 + (b / (0.24 * r)) ** 2 + (c / (0.21 * r)) ** 2), dk, (0, 0, z), 48, 24, rough=0.95)
    for s in (1, -1):                                         # 토끼 귀 같은 매듭 끝
        _stube(k, [(s * 0.10 * r, 0, z), (s * 0.40 * r, 0.02, z + 0.22 * r), (s * 0.72 * r, 0.05, z + 0.20 * r), (s * 0.98 * r, 0.10, z - 0.06 * r)], [0.13 * r, 0.20 * r, 0.21 * r, 0.06 * r], col, n=8, sides=22, rough=0.95, flat=0.7)


def kk_bags(k):
    """반쯤 싼 보따리와 옷가지 (폭 4.0, 깊이 2.0, 높이 1.7)."""
    _pivot(k, "b", (1.15, -0.25, 0), lambda kk: _bundle(kk, 0.82, SAGE, "#6f8f68"))
    # 펼친 보자기 위에 개어 둔 옷
    n, m, P = 40, 40, []
    for j in range(m + 1):
        v = -1 + 2 * j / m
        P.append([])
        for i in range(n + 1):
            u = -1 + 2 * i / n
            x, y = (u - v) * 0.62, (u + v) * 0.50               # 마름모로 놓인 보자기
            c = max(abs(u), abs(v))
            P[-1].append((-0.95 + 1.12 * x, 0.12 + 1.0 * y, 0.07 + 0.10 * abs(u * v) ** 3 + 0.030 * math.sin(6 * u + 2) * math.sin(5 * v) * c))
    _sheet(k, P, 0.08, CORAL)
    for i, (c, w, d) in enumerate(((CREAM, 1.10, 0.80), (SKY, 1.02, 0.76), (WHITE, 0.98, 0.72), (MUST, 0.86, 0.64))):
        def fold(kk):
            _bevel(_prism(kk, _round_rect(w, d, 0.16, 6), 0.20, c, "xy", 0.0, rough=0.95), 0.085)
        _pivot(k, "f", (-0.95 + 0.03 * (-1) ** i, 0.10, 0.215 + 0.215 * i), fold, rot=(0, 0, (4, -5, 7, -3)[i]))
    # 옷 위에 삐져나온 소매와 짚신 한 짝, 호리병
    _stube(k, [(-1.35, 0.30, 0.70), (-1.62, 0.55, 0.62), (-1.78, 0.78, 0.34), (-1.80, 0.95, 0.17)], [0.13, 0.17, 0.18, 0.19], WHITE, n=8, sides=20, rough=0.95)
    ob = _crisp(_lathe(k, [(0, 0), (0.22, 0), (0.33, 0.12), (0.36, 0.30), (0.28, 0.48), (0.15, 0.60), (0.17, 0.70), (0.21, 0.82), (0.16, 0.96), (0.09, 1.02), (0, 1.02)], "#d99a4a", center=(0.12, 0.62, 0), sides=56, rough=0.45), 80)
    k.sphere(1.0, (0.12, 0.62, 1.05), WOOD_DK, scale=(0.085, 0.085, 0.09), rough=0.7)
    k.torus(0.155, 0.04, (0.12, 0.62, 0.61), RED, seg=40, ring=12, rough=0.6)


def kk_bagback(k):
    """등에 멘 보따리 (인물과 같은 자리·yaw·scale 에 놓는 무대 소품. 원점 = 발밑, 보따리는 등 뒤 y -1.15, z 3.2, 어깨끈이 가슴을 비스듬히 두름)."""
    def b(kk):
        _bundle(kk, 0.80, SAGE, "#6f8f68")
    _pivot(k, "bag", (0, -1.36, 2.42), b, rot=(8, 0, 0))
    # 끈: 오른 어깨 위(+x) -> 왼 옆구리(-x), 몸통(폭 2.1, 깊이 1.05, z 2.1 ~ 4.2)에서 0.12 띄움
    a = [(0.50, -0.95, 3.45), (0.68, -0.72, 4.05), (0.74, -0.30, 4.34), (0.74, 0.20, 4.34), (0.62, 0.66, 4.02), (0.0, 0.73, 3.28), (-0.60, 0.74, 2.70), (-0.95, 0.66, 2.46),
         (-1.14, 0.40, 2.37), (-1.18, 0.0, 2.36), (-1.10, -0.52, 2.42), (-0.72, -0.86, 2.62), (-0.30, -1.10, 2.85)]
    _stube(k, a, 0.105, "#6f8f68", n=8, sides=16, rough=0.95)


# ================================================================== 손 소품
SHY = 3.0                                                     # 두 손 사이 (키 1.0)


def kk_hcloth(k):
    """젖은 흰 빨래를 두 손으로 듦 (손 소품: 원점 = 오른손, -x 로 3.0 떨어진 왼손까지 걸치고 아래로 2.3 늘어짐. 두 팔을 앞으로. 물방울 48 반복)."""
    nx, nz, P = 44, 30, []
    for j in range(nz + 1):
        u = j / nz
        row = []
        for i in range(nx + 1):
            t = i / nx                                        # 0 = 오른손, 1 = 왼손
            a = -1 + 2 * t
            x = 0.30 - (SHY + 0.60) * t
            top = sum(0.10 - 0.42 * (1 - min(1.0, abs(a + 0.05 * q) / 0.84) ** 2) - 0.30 * max(0.0, abs(a + 0.05 * q) - 0.84) / 0.16 for q in (-2, -1, 0, 1, 2)) / 5
            L = top + 2.12 + 0.12 * math.cos(3 * a) - 0.30 * (max(0.0, abs(a) - 0.78) / 0.22) ** 2
            y = 0.10 * math.sin(9.5 * a + 0.4) * (0.35 + 0.65 * u) + 0.05 * math.sin(17 * a) * u
            row.append((x, y + 0.08 + 0.22 * min(1.0, t * 1.4), top - L * u + 0.05 * math.sin(8 * a + 1) * u))
        P.append(row)
    ob = _sheet(k, P, 0.10, WHITE, rough=0.55)
    _paint(ob, lambda x, y, z: _ramp([(0, "#b9d8ea"), (0.55, "#e6f1f6"), (1, WHITE)], (z + 2.2) / 1.7 + 0.12 * math.sin(4 * x)), rough=0.55)
    _shape_wave(ob, lambda x, y, z: ((0, 0.10 * (min(0.0, z) / 2.2) ** 2 * math.cos(1.6 * x), 0), (0, 0.10 * (min(0.0, z) / 2.2) ** 2 * math.sin(1.6 * x), 0)))
    _drips(k, ((-0.35, 0.0), (-1.5, 0.36), (-2.55, 0.68)), -1.85, 1.5)


def _drips(k, spots, z0, h):
    for i, (x, ph) in enumerate(spots):
        def drop(kk):
            _crisp(_lathe(kk, [(0, -0.085)] + [(0.085 * math.sin(a), -0.085 * math.cos(a)) for a in (0.5, 1.0, 1.5, 2.0)] + [(0.035, 0.11), (0, 0.19)], WATER, sides=28, rough=0.15, emit=0.15), 80)
        p = _pivot(k, "drop%d" % i, (x, 0.26, z0), drop)
        L, S = [], []
        for j in range(49):
            u = (j % 48 / 48 + ph) % 1.0
            q = min(1.0, u / 0.55)
            L.append((1 + j, (x, 0.26, z0 - 0.02 - h * max(0.0, (q - 0.45) / 0.55) ** 2)))
            s = _ease(q / 0.4) if u < 0.53 else 0.0
            S.append((1 + j, (0.0 if s < 0.1 else s,) * 3))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", S, "LINEAR", cyc=True)


def kk_hclothspin(k):
    """머리 위에서 빙빙 도는 긴 젖은 빨래 (손 소품: 오른팔을 곧게 위로. 반지름 3.6, 48프레임에 두 바퀴. 원점 = 손끝, 위 +z)."""
    P, n, m = [], 90, 10
    C = []
    for i in range(n + 1):
        u = i / n
        r = 3.6 * (1 - (1 - min(1.0, u / 0.62)) ** 2.0)
        a = math.radians(-300 * u ** 1.15)                   # 뒤로 끌리는 소용돌이
        C.append((r * math.cos(a), r * math.sin(a), 0.32 + 0.42 * u + 0.28 * _ease(u / 0.18) + 0.16 * math.sin(TAU * 2.2 * u) * min(1.0, 3 * u)))
    for i, (x, y, z) in enumerate(C):
        u = i / n
        w = 0.16 + 1.02 * _ease(u / 0.35) * (1 - 0.30 * _ease((u - 0.8) / 0.2))
        tl = 0.32 * math.sin(TAU * 1.4 * u)                   # 살짝 비틀림
        q = math.hypot(x, y) or 1.0
        P.append([(x + x / q * tl * w * (-0.5 + j / m), y + y / q * tl * w * (-0.5 + j / m), z + w * (-0.5 + j / m) + 0.04 * math.sin(9 * u + 5 * j / m)) for j in range(m + 1)])

    def f(kk):
        ob = _sheet(kk, P, 0.10, WHITE, rough=0.55)
        _paint(ob, lambda x, y, z: _ramp([(0, "#a9d3ea"), (0.5, "#e6f1f6"), (1, WHITE)], 0.55 + 0.5 * math.sin(2.2 * math.atan2(y, x)) + 0.4 * (z - 0.6)), rough=0.55)
        kk.sphere(1.0, (0, 0, 0.16), WHITE, scale=(0.22, 0.22, 0.24), rough=0.6)
        for i in (52, 68, 82, 90):                            # 끝에서 튀는 물방울 (같이 돎)
            x, y, z = C[i]
            kk.sphere(0.12 + 0.02 * (i % 3), (1.13 * x, 1.13 * y, z - 0.25 + 0.2 * (i % 4)), WATER, rough=0.15, emit=0.15)
    p = _pivot(k, "spin", (0, 0, 0), f)
    _keys(p, "rotation_euler", [(1 + j, (0, 0, 15.0 * j)) for j in range(49)], "LINEAR", deg=True)
    for fc in T._fcurves(p):
        if fc.data_path == "rotation_euler":
            fc.modifiers.new("CYCLES")


def kk_haxe(k):
    """도끼 (손 소품, 길이 2.9, 원점 = 자루 끝, 날은 위쪽에서 앞 +y 를 봄)."""
    _stube(k, [(0, 0, 0), (0, 0.03, 0.5), (0, -0.02, 1.5), (0, 0, 2.4), (0, 0, 2.85)], [0.135, 0.105, 0.098, 0.105, 0.11], WOOD_HI, n=8, sides=20, rough=0.65)
    O = [(-0.34, 2.36), (0.10, 2.34), (0.46, 2.18), (0.78, 1.98), (0.84, 2.24), (0.86, 2.48), (0.84, 2.72), (0.78, 2.96), (0.46, 2.79), (0.10, 2.70), (-0.34, 2.68)]
    _bevel(_prism(k, _smooth(O, (0, 3, 7, 10)), 0.30, IRON_DK, "yz", 0.0, rough=0.4), 0.06)
    a = _curve([(0.72, 1.93), (0.95, 1.86), (1.06, 2.16), (1.10, 2.47), (1.06, 2.78), (0.95, 3.08), (0.72, 3.01)], 5)
    b = _curve([(0.72, 3.01), (0.80, 2.74), (0.83, 2.47), (0.80, 2.20), (0.72, 1.93)], 5)
    _bevel(_prism(k, a[:-1] + b[:-1], 0.40, "#dbe3ec", "yz", 0.0, rough=0.25), 0.07)
    for z in (0.20, 0.42, 0.64):                              # 손잡이에 감은 끈
        k.torus(0.125, 0.045, (0, 0.01, z), ROPE, seg=36, ring=12, rough=0.85)


def _smooth(O, keep=()):
    """꺾인 자리(keep) 사이만 부드럽게 이은 외곽선."""
    n, out = len(O), []
    ks = sorted(keep)
    for a, b in zip(ks, ks[1:] + [ks[0] + n]):
        seg = [O[i % n] for i in range(a, b + 1)]
        out += (_curve(seg, 4) if len(seg) > 2 else seg)[:-1]
    return out


def kk_hbucket(k):
    """나무 물통 (손 소품, 폭 1.5, 높이 2.0, 원점 = 손잡이 끈의 꼭대기, 아래로 매달림. 팔을 앞으로 든 자세용)."""
    def b(kk):
        ob = _crisp(_lathe(kk, [(0, 0), (0.52, 0), (0.55, 0.04), (0.70, 1.02), (0.68, 1.06), (0.61, 1.06), (0.59, 1.02), (0.50, 0.14), (0, 0.14)], WOOD, sides=96, rough=0.75), 50)
        _wood_band(ob, n=11, seed=1.0)
        for z in (0.24, 0.76):
            kk.torus(0.555 + 0.15 * z, 0.05, (0, 0, z), ROPE, seg=72, ring=12, rough=0.8)
        w = _crisp(_lathe(kk, [(0, 0.70), (0.57, 0.70), (0.585, 0.86), (0.50, 0.89), (0, 0.89)], WATER, sides=56, rough=0.15), 60)
        _paint(w, lambda x, y, z: _ramp([(0, WATER), (0.6, WATER), (1, WATER_HI)], math.hypot(x, y) / 0.585), rough=0.15, emit=0.05)
        for s in (1, -1):
            kk.sphere(1.0, (s * 0.72, 0, 0.90), WOOD_DK, scale=(0.10, 0.13, 0.13), rough=0.7)
        _stube(kk, [(0.74, 0, 0.90), (0.66, 0, 1.40), (0.34, 0, 1.80), (0, 0, 1.92), (-0.34, 0, 1.80), (-0.66, 0, 1.40), (-0.74, 0, 0.90)], 0.06, ROPE, n=10, sides=14, rough=0.85)
    _pivot(k, "bk", (0, 0, -1.94), b)


def kk_hbowl(k):
    """국밥 그릇 (손 소품, 지름 1.3, 높이 0.8, 원점 = 바닥, 손 위에 얹힘)."""
    _bowl(k, 0.62)


def kk_hletter(k):
    """접은 편지 (손 소품, 폭 0.95, 높이 1.6, 주홍 끈과 둥근 봉인, 원점 = 아래 가운데, 앞 +y)."""
    _bevel(_plate(k, 0.95, 1.55, 0.10, "#efdcae", 0, 0, 0.79, 0.05, 0.9), 0.025)
    _bevel(_plate(k, 0.84, 1.40, 0.08, "#fbf1d6", 0, 0.055, 0.79, 0.05, 0.9), 0.02)
    _bevel(_prism(k, [(-0.42, 1.49), (0.42, 1.49), (0.0, 0.92)], 0.07, "#f3e2b6", "xz", 0.115, rough=0.9), 0.02)          # 접힌 덮개
    _bevel(_plate(k, 1.07, 0.17, 0.30, RED, 0, 0.055, 0.60, 0.06, 0.7), 0.035)
    _pivot(k, "seal", (0, 0.13, 0.94), lambda kk: _polar(kk, lambda a, b, c: 1 / math.sqrt((a / 0.17) ** 2 + (b / 0.075) ** 2 + (c / 0.17) ** 2), "#b9331f", (0, 0, 0), 40, 20, rough=0.35))


def kk_hclub(k):
    """산적 방망이 (손 소품, 길이 2.8, 위가 굵고 옹이가 있음, 원점 = 손잡이 끝)."""
    ob = _stube(k, [(0, 0, 0), (0, 0, 0.12), (0, 0, 0.8), (0, 0, 1.4), (0, 0, 2.0), (0, 0, 2.5), (0, 0, 2.72), (0, 0, 2.80)], [0.13, 0.175, 0.135, 0.22, 0.34, 0.39, 0.30, 0.10], WOOD_DK, n=8, sides=36, rough=0.7)
    _paint(ob, lambda x, y, z: _ramp([(0, "#6e4425"), (0.5, WOOD_DK), (1, WOOD)], 0.5 + 0.28 * math.sin(5 * math.atan2(y, x) + 1.5 * math.sin(2 * z)) + 0.05 * z), rough=0.7)
    for a, z, r in ((20, 1.75, 0.13), (140, 2.10, 0.14), (260, 1.90, 0.13), (80, 2.42, 0.13), (200, 2.45, 0.12), (320, 2.28, 0.13)):
        t = math.radians(a)
        R = 0.27 + 0.20 * _ease((z - 1.55) / 0.9)
        k.sphere(1.0, (R * math.cos(t), R * math.sin(t), z), "#6e4425", scale=(r, r, r), rough=0.6)
    for z in (0.28, 0.46, 0.64):
        k.torus(0.16, 0.05, (0, 0, z), "#a33a4a", seg=36, ring=12, rough=0.85)


def _coin(k, r, seed=0):
    """네모 구멍이 난 낡은 동전 (원점 = 가운데, 납작하게 누움)."""
    n = 64
    O = [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n)) for i in range(n)]
    h = 0.24 * r
    H = []
    for i in range(n):                                        # 둥근 바깥과 같은 각도의 네모 구멍 점
        a = TAU * i / n
        c, s = math.cos(a), math.sin(a)
        q = h / max(abs(c), abs(s))
        H.append((q * c, q * s))
    t = 0.16 * r
    prof = [(0.0, -t), (0.12, -t), (0.90, -t), (1.0, -0.6 * t), (1.0, 0.6 * t), (0.90, t), (0.80, t), (0.74, 0.62 * t), (0.20, 0.62 * t), (0.13, t), (0.0, t)]
    V, Fc, m = [], [], len(prof)
    for q, z in prof:
        V += [(b[0] + (a[0] - b[0]) * q, b[1] + (a[1] - b[1]) * q, z) for a, b in zip(O, H)]
    for j in range(m):
        Fc += [(j * n + i, j * n + (i + 1) % n, ((j + 1) % m) * n + (i + 1) % n, ((j + 1) % m) * n + i) for i in range(n)]
    ob = _crisp(_mesh(k, V, Fc, "#c98f3e", 0.4), 40)
    _paint(ob, lambda x, y, z: _ramp([(0, "#8a5f2c"), (0.55, "#c98f3e"), (1, "#e7b765")], 0.35 + 0.42 * (z > 0.8 * t) + 0.14 * math.sin(5 * x / r + seed) * math.sin(4 * y / r + 2 * seed)), rough=0.4)


def kk_hcoins(k):
    """낡은 동전 세 닢 (손 소품, 폭 0.95, 높이 0.25, 원점 = 바닥, 손 위에 얹힘)."""
    for i, (x, y, z, a, b) in enumerate(((0.28, 0.09, 0.045, 0, 0), (-0.28, 0.12, 0.045, 0, 0), (0.0, -0.10, 0.155, 9, 3))):
        _pivot(k, "coin", (x, y, z), lambda kk: _coin(kk, 0.265, i), rot=(a, b, 25 * i + 8))


# ------------------------------------------------------------------ 목록
NAMES = ("kk_tub kk_tub_big kk_line kk_stump kk_wood kk_jar kk_jarlid kk_table kk_drum kk_bags "
         "kk_hcloth kk_hclothspin kk_haxe kk_hbucket kk_hbowl kk_hletter kk_hclub kk_hcoins kk_bagback").split()
_NS_PART = ("steam", "drop")                                  # 김·물방울은 그림자를 안 만듦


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
    "kk_tub": dict(size=(2.5, 2.5, 1.5)), "kk_tub_big": dict(size=(3.4, 3.0, 4.0)), "kk_line": dict(size=(9.4, 1.0, 5.5)), "kk_stump": dict(size=(2.3, 2.3, 1.8)),
    "kk_wood": dict(size=(4.4, 1.7, 1.6)), "kk_jar": dict(size=(5.9, 5.9, 3.3)), "kk_jarlid": dict(size=(3.4, 3.4, 0.8)), "kk_table": dict(size=(4.3, 2.4, 1.6)),
    "kk_drum": dict(size=(4.4, 2.2, 4.5)), "kk_bags": dict(size=(4.2, 2.2, 1.8)), "kk_bagback": dict(size=(2.2, 3.0, 4.5)),
    "kk_hcloth": dict(size=(3.7, 0.5, 2.4), hand=True, grip=(0.0, 0.42, -1.06), hold_rot=_R90),
    "kk_hclothspin": dict(size=(7.4, 7.4, 1.5), hand=True, grip=(0.0, 0.0, -1.0), hold_rot=(180.0, 0.0, 0.0)),
    "kk_haxe": dict(size=(0.4, 1.4, 3.1), hand=True, grip=(0.0, -0.45, -1.13), hold_rot=_R90),
    "kk_hbucket": dict(size=(1.6, 1.5, 2.0), hand=True, grip=(0.0, 0.30, -1.10), hold_rot=_R90),
    "kk_hbowl": dict(size=(1.3, 1.3, 0.8), hand=True, grip=(0.0, 0.50, -0.95), hold_rot=_R90),
    "kk_hletter": dict(size=(1.0, 0.25, 1.6), hand=True, grip=(0.0, -0.10, -1.12), hold_rot=_R90),
    "kk_hclub": dict(size=(0.9, 0.9, 2.8), hand=True, grip=(0.0, -0.45, -1.18), hold_rot=_R90),
    "kk_hcoins": dict(size=(1.0, 0.8, 0.25), hand=True, grip=(0.0, 0.50, -0.62), hold_rot=_R90),
}
