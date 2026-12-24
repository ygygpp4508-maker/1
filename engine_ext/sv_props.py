# -*- coding: utf-8 -*-
"""33편 "눈사람의 여름휴가" 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 영화·애니·게임의 눈사람, 실제 트럭·버스·아이스크림 상표를 닮지 않은 창작 소품. 글자 없음.

yg_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (sv_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay 또는 shift_keys(root, n).

반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 띄움. 반투명 재질·가는 선 없음. 사라짐은 크기 0.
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
_cyc, _sin = D._cyc, D._sin
_ease, _sheet, _frame, _spark_shape = P._ease, P._sheet, P._frame, P._spark_shape
_curve, _stube, _ring, _blob, _crisp, _bevel = Y._curve, Y._stube, Y._ring, Y._blob, Y._crisp, Y._bevel
_rgb, _ramp, _paint, _polar, _leaf3, _twinkle = Y._rgb, Y._ramp, Y._paint, Y._polar, Y._leaf3, Y._twinkle
shift_keys = T.shift_keys
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
WHITE, CREAM, INK = "#ffffff", "#fff0d2", "#4a3328"
SNOW, SNOW_MID, SNOW_SH = "#f4f9ff", "#d9eafa", "#a9cdee"
SHELL, SHELL_DK, SHELL_LT, PEARL = "#8fd3ee", "#5fb2d8", "#bfe8f7", "#fbeef0"
RED, RED_DK, LENS = "#e8362f", "#b3221f", "#3b2430"
SAND, SAND_WET, SAND_DK = "#f0d29a", "#d9b27a", "#bd9360"
SEA, SEA_LT, SEA_DK, FOAM = "#3aa7d6", "#6cc7e8", "#1f7fb2", "#f2fbff"
WOOD, WOOD_LT, WOOD_DK, TWIG = "#b87f49", "#d2a066", "#85552f", "#7a4a2c"
CARROT, CARROT_DK, WAFFLE, WAFFLE_DK, STRAW = "#ff8a2b", "#d9661a", "#e3a457", "#b9763a", "#f0cd7c"
MINT, MINT_DK, BERRY, BERRY_DK = "#7fd8c0", "#4fb29b", "#f2728f", "#cc4b6b"
GREEN, GREEN_DK, METAL = "#4fa35e", "#357a49", "#b9c3cf"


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


def _teardrop(cx, cz, w, h, rot=0.0, n=40):
    """물방울 테두리 (rot=0 이면 뾰족한 끝이 위). w = 폭, h = 전체 길이, 가운데 = 전체의 중간."""
    O = []
    c_, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for i in range(n):
        t = TAU * i / n
        x, z = w * 0.64 * math.sin(t) * abs(math.sin(t / 2)) ** 1.25, h / 2 * math.cos(t)
        O.append((cx + x * c_ - z * s_, cz + x * s_ + z * c_))
    return O


def _snow_col(z0, z1, top=SNOW, mid=SNOW_MID, low=SNOW_SH):
    """눈의 색: 위는 하얗고 아래로 갈수록 하늘빛 그늘."""
    st = [(0.0, low), (0.35, mid), (0.75, top)]
    return lambda x, y, z: _ramp(st, (z - z0) / (z1 - z0) + 0.03 * math.sin(2.3 * x + 1.7 * y))


def _snowball(k, c, R, squash=0.94, bump=0.018, low=SNOW_SH, seed=0.0, dent=None):
    """결이 살짝 울퉁불퉁한 눈덩이. dent = (방향, 너비, 깊이, 색): 오목한 자국."""
    if dent:
        dn = math.sqrt(sum(v * v for v in dent[0]))
        dv = tuple(v / dn for v in dent[0])

    def dig(d):
        g = max(-1.0, min(1.0, sum(a * b for a, b in zip(d, dv))))
        return 1 / (1 + (math.acos(g) / dent[1]) ** 6)

    def rad(dx, dy, dz):
        r = 1 / math.sqrt(dx * dx + dy * dy + (dz / squash) ** 2)
        r *= 1 + bump * Y._noise(2.6 * dx + seed, 2.6 * dy, 2.6 * dz + seed) + 0.4 * bump * Y._noise(6 * dx, 6 * dy + seed, 6 * dz)
        if dent:
            r *= 1 - dent[2] * dig((dx, dy, dz))
        return R * r
    ob = _polar(k, rad, SNOW, c, 128, 64, rough=0.95)
    f = _snow_col(c[2] - R * squash, c[2] + R * squash, low=low)

    def col(x, y, z):
        q = f(x, y, z)
        if dent:
            v = (x - c[0], y - c[1], z - c[2])
            m = math.sqrt(sum(a * a for a in v)) or 1.0
            t = dig(tuple(a / m for a in v))
            q = tuple(a + (b - a) * t for a, b in zip(q, _rgb(dent[3])))
        return q
    return _paint(ob, col, rough=0.95)


# ================================================================== 조개
SHELL_A, SHELL_N = math.radians(56), 9


def _shell(k, H, emit=0.0):
    """하늘빛 부채 조개 한 짝 (높이 H, 폭 1.36 H, 두께 0.3 H). 원점 = 아래 꼭지, 부채가 위로, 볼록한 겉면이 +y, 오목한 안쪽(-y)은 진줏빛.
    모든 조개 소품이 이 함수 하나로 만들어짐."""
    n, m = SHELL_N * 20, 44
    A = SHELL_A

    def rib(a):
        return math.cos(TAU * SHELL_N * (a / A + 1) / 2 + math.pi)                                   # 골 -1, 줄기 +1

    def surf(j, i, back):
        r, a = j / m, -A + 2 * A * i / n
        R = H * math.cos(a) ** 0.35 * (1 + 0.022 * rib(a))
        s = max(0.0, 1 - abs(a / A) ** 5)
        f = (math.sin(math.pi * min(1.0, r ** 0.62)) ** 0.75) * s if 0 < r < 1 else 0.0
        y = 0.25 * H * f + 0.02 * H * rib(a) * r * (1 - r ** 8) * s
        if back:
            y = min(y - 0.05 * H, y * 0.86 - 0.035 * H)
        return (R * r * math.sin(a), y, R * r * math.cos(a))
    V = [surf(j, i, b) for b in (0, 1) for j in range(1, m + 1) for i in range(n + 1)]
    q, o = n + 1, m * (n + 1)
    F = []
    for b in (0, o):
        F += [(b + j * q + i, b + j * q + i + 1, b + (j + 1) * q + i + 1, b + (j + 1) * q + i) for j in range(m - 1) for i in range(n)]
    F += [((m - 1) * q + i, (m - 1) * q + i + 1, o + (m - 1) * q + i + 1, o + (m - 1) * q + i) for i in range(n)]
    F += [(i, i + 1, o + i + 1, o + i) for i in range(n)]
    F += [(j * q + e, (j + 1) * q + e, o + (j + 1) * q + e, o + j * q + e) for j in range(m - 1) for e in (0, n)]
    ob = _crisp(_mesh(k, V, F, SHELL, 0.35), 60)
    me = ob.data
    cen = [0.5 * (surf(int(m * 0.6), n // 2, b)[1]) for b in (0, 1)]

    def col(x, y, z):
        a = math.atan2(x, max(1e-6, z))
        r = math.hypot(x, z) / (H * math.cos(max(-A, min(A, a))) ** 0.35 * (1 + 0.022 * rib(a)))
        jj, ii = max(1, min(m, r * m)), (a / A + 1) / 2 * n
        yf = surf(jj, ii, False)[1]
        if r < 0.985 and y < yf - 0.02 * H:
            return _ramp([(0.0, "#f6d3e0"), (0.5, PEARL), (0.85, "#e6f4fb"), (1.0, SHELL_LT)], r)
        g = 0.5 + 0.5 * rib(a)
        c = _ramp([(0.0, SHELL_DK), (0.55, SHELL), (1.0, "#a4dcf2")], g * 0.8 + 0.2)
        band = sum(math.exp(-((r - q0) / 0.035) ** 2) for q0 in (0.5, 0.72, 0.93))
        w = min(0.5, 0.5 * band)
        c = tuple(u + (v - u) * w for u, v in zip(c, _rgb(SHELL_LT)))
        w = 0.6 * max(0.0, 1 - r / 0.3)
        return tuple(u + (v - u) * w for u, v in zip(c, _rgb(SHELL_DK)))
    _paint(ob, col, rough=0.3, emit=emit)
    _bevel(_prism(k, [(x * H, z * H) for x, z in ((0.27, 0.0), (0.24, 0.17), (0.0, 0.2), (-0.24, 0.17), (-0.27, 0.0), (-0.1, -0.035), (0.1, -0.035))], 0.09 * H, "#6fbfe0", "xz", 0.0, rough=0.35), 0.03 * H)      # 꼭지 양옆 귀
    k.sphere(1.0, (0, 0.02 * H, 0.03 * H), SHELL, scale=(0.085 * H, 0.075 * H, 0.07 * H), rough=0.35)
    return ob


def sv_shell_big(k):
    """하늘빛 부채 조개 클로즈업 (폭 5, 높이 3.9, 원점 = 바닥 가운데). 살짝 갸웃 (48 반복), 뒤(-y)는 진줏빛 안쪽."""
    p = _pivot(k, "shell", (0, 0, 0.1), lambda kk: _shell(kk, 3.75, 0.08))
    _cyc(p, "rotation_euler", lambda u: (0, 2.0 * _sin(u, 1, 0.25), 10 * _sin(u)), 48, deg=True)


def _drop3(k, r, col="#7cc9f0"):
    """굵은 물방울 (가운데 원점, 길이 약 2.9 r)."""
    n = 22
    P_ = [(1.32 * r * math.sin(math.pi * i / n) * math.sin(math.pi * i / n / 2) ** 1.3, r * (0.5 + 1.45 * math.cos(math.pi * i / n))) for i in range(n + 1)]
    return _lathe(k, [(0.0 if i in (0, n) else q, z) for i, (q, z) in enumerate(P_)][::-1], col, sides=32, rough=0.12)


def sv_shell_out(k):
    """하얀 눈 가슴이 살짝 녹아내리며 하늘빛 조개가 앞으로 나옴 (1->36, 뒤로 멈춤. 폭 6, 높이 5.6, 원점 = 아래 가운데)."""
    R, C = 3.1, (0, -1.6, 2.85)
    _snowball(k, C, R, 0.93, 0.016, dent=((0, 1, 0.0), 0.47, 0.30, "#a5d5f1"))
    s = _pivot(k, "shell", (0, 0, 0), lambda kk: _pivot(kk, "in", (0, 0, -0.95), lambda q: _shell(q, 1.95, 0.14)))
    L, Q, S = [], [], []
    for f in range(1, 37):
        t = _ease((f - 9) / 23.0)
        ov = math.sin(math.pi * min(1.0, max(0.0, (f - 28) / 8.0)))
        L.append((f, (0, 0.55 + 1.75 * t + 0.1 * ov, 2.85 + 0.12 * t)))
        Q.append((f, (-6 * math.sin(math.pi * t), 0, 9 * math.sin(math.pi * t))))
        c = 0.93 + 0.17 * t + 0.03 * ov
        S.append((f, (c, c, c)))
    _keys(s, "location", L, "LINEAR")
    _keys(s, "rotation_euler", Q, "LINEAR", deg=True)
    _keys(s, "scale", S, "LINEAR")
    cap = _pivot(k, "cap", (0, 0.98, 2.85), lambda kk: _paint(_blob(kk, [(0, 0, 0, 1.5, 0.52, 1.42), (0.5, 0.06, -0.75, 0.8, 0.45, 0.75), (-0.55, 0.05, -0.6, 0.8, 0.45, 0.8), (0.0, 0.05, 0.7, 0.95, 0.45, 0.75)], SNOW, voxel=0.11, smooth=10, rough=0.95), _snow_col(-2.4, 1.2), rough=0.95))
    L, S = [], []
    for f in range(1, 37):
        t = min(1.0, max(0.0, (f - 3) / 15.0))
        w = 1 - _ease(t)
        w = w if w > 0.1 else 0.0
        S.append((f, (w, w, w * (1 + 0.3 * math.sin(math.pi * t)))))
        L.append((f, (0, 0.98 - 0.2 * t, 2.85 - 1.3 * t * t)))
    _keys(cap, "location", L, "LINEAR")
    _keys(cap, "scale", S, "LINEAR")
    # 조개를 덮은 눈: 녹아 흘러내리며 작아짐
    for i, (x, z, q) in enumerate(((0.0, 0.55, 0.92), (-0.72, 0.35, 0.72), (0.74, 0.3, 0.74), (0.0, -0.45, 0.86), (0.66, -0.55, 0.62), (-0.68, -0.5, 0.64), (0.0, 0.05, 0.8))):
        def b(kk):
            _paint(_blob(kk, [(0, 0, 0, q, 0.55 * q, q), (0.35 * q, 0.05, -0.3 * q, 0.62 * q, 0.45 * q, 0.62 * q), (-0.35 * q, 0.05, 0.25 * q, 0.62 * q, 0.45 * q, 0.62 * q)], SNOW, voxel=0.085, smooth=6, rough=0.95), _snow_col(-1.6 * q, 0.7 * q), rough=0.95)
        p = _pivot(k, "melt_%d" % i, (x * 0.9, 0.98, 2.85 + z), b)
        t0 = 4 + 1.4 * i
        L, S = [], []
        for f in range(1, 37):
            t = min(1.0, max(0.0, (f - t0) / 15.0))
            e = t * t
            L.append((f, (x * (1 + 0.45 * e), 0.98 + 0.25 * math.sin(math.pi * t) - 0.25 * e, 2.85 + z - 2.0 * e)))
            w = 1 - _ease((t - 0.25) / 0.75)
            w = w if w > 0.08 else 0.0
            S.append((f, (w, w, w * (1 + 0.25 * math.sin(math.pi * t)))))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")
    for i, (x, t0) in enumerate(((0.55, 10), (-0.5, 15), (0.1, 20), (-0.95, 24))):                       # 물방울
        p = _pivot(k, "drop_%d" % i, (x, 1.72, 1.8), lambda kk: _drop3(kk, 0.13))
        L, S = [], []
        for f in range(1, 37):
            t = min(1.0, max(0.0, (f - t0) / 11.0))
            L.append((f, (x, 1.78, 1.75 - 1.6 * t * t)))
            w = _ease(t / 0.25) * (1 - _ease((t - 0.85) / 0.15)) if t < 1 else 0.0
            S.append((f, (w if w > 0.08 else 0.0,) * 3))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")


# ================================================================== 물방울 시계, 온도계
def _clock(k, lit):
    """열 칸 물방울 시계판. lit 에 있는 칸만 하늘색 물방울 (위 = 0, 화면 오른쪽으로 돌아가며 0..9). -> 물방울 묶음들."""
    CZ = 2.75
    _crisp(_pivot(k, "rim", (0, 0, CZ), lambda kk: _ring(kk, [(2.32, -0.3), (2.62, -0.3), (2.7, -0.2), (2.7, 0.2), (2.6, 0.32), (2.42, 0.32), (2.32, 0.22)], "#4a8fc4", sides=96, rough=0.45), rot=(-90, 0, 0)).children[0])
    k.cyl(2.4, 0.36, (0, 0, CZ), "#fff8e8", rot=(90, 0, 0), sides=96, rough=0.8, bevel=0.0)                      # 앞면 0.18
    for s in (1, -1):
        k.sphere(1.0, (s * 1.25, -0.02, 0.2), "#3c78a8", scale=(0.34, 0.3, 0.24), rough=0.5)
    k.cyl(0.62, 0.2, (0, 0.18, CZ), "#4a8fc4", rot=(90, 0, 0), sides=64, rough=0.45, bevel=0.05)                   # 가운데 눈송이
    for i in range(3):
        a = math.pi / 3 * i
        _prism(k, [(math.cos(a) * u - math.sin(a) * v, CZ + math.sin(a) * u + math.cos(a) * v) for u, v in ((-0.42, -0.055), (0.42, -0.055), (0.42, 0.055), (-0.42, 0.055))], 0.1, WHITE, "xz", 0.3 + 0.012 * i, rough=0.8)
    out = []
    for i in range(10):
        a = math.pi / 2 - TAU * i / 10
        x, z = -1.5 * math.cos(a), CZ + 1.5 * math.sin(a)
        rot = -math.degrees(math.atan2(-(CZ - z), -x)) + 90
        rot = math.degrees(math.atan2(-(0 - x), (CZ - z)))
        _prism(k, _teardrop(x, z, 0.86, 1.18, rot), 0.12, "#d5dbe0", "xz", 0.18, rough=0.9)                       # 빈 칸 앞면 0.24
        if i in lit:
            def b(kk, rot=rot):
                _bevel(_prism(kk, _teardrop(0, 0, 0.78, 1.08, rot), 0.2, "#46b4e8", "xz", 0.0, rough=0.25), 0.07)
                c_, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
                u, v = 0.1, -0.26
                kk.sphere(1.0, (u * c_ - v * s_, 0.1, u * s_ + v * c_), "#c9eefb", scale=(0.085, 0.035, 0.085), rough=0.3)
            out.append((i, _pivot(k, "cell_%d" % i, (x, 0.34, z), b)))
    return out


def sv_clock10(k):
    """열 칸 물방울 시계판: 열 칸이 모두 하늘색 (폭 5.4, 높이 5.45, 원점 = 바닥 가운데). 차례로 살짝 도드라짐 (48 반복)."""
    for i, p in _clock(k, range(10)):
        _cyc(p, "scale", lambda u, i=i: (1 + 0.07 * max(0.0, _sin(u, 1, -i / 10.0)) ** 3,) * 3, 48)


def sv_clock_drop(k):
    """다섯 칸 남은 시계에서 네 칸이 차례로 꺼져 한 칸만 남음 (1->30, 뒤로 멈춤)."""
    C = _clock(k, range(5))
    order = [4, 3, 2, 1]
    for i, p in C:
        if i in order:
            t0 = 4 + 6 * order.index(i)
            K = []
            for f in range(1, 31):
                t = (f - t0) / 6.0
                w = 1.0 if t <= 0 else (1 + 0.22 * math.sin(math.pi * min(1.0, t / 0.4)) if t < 0.4 else 1 - _ease((t - 0.4) / 0.6))
                K.append((f, (w if w > 0.06 else 0.0,) * 3))
            _keys(p, "scale", K, "LINEAR")
        else:                                                                               # 마지막 한 칸은 끝에 한 번 두근
            _keys(p, "scale", [(f, (1 + 0.16 * math.sin(math.pi * min(1.0, max(0.0, (f - 24) / 6.0))),) * 3) for f in range(1, 31)], "LINEAR")


def _sun(k, R, col="#ffb52e", n=10, y=0.0):
    """납작한 해 (정면). 앞면 y + 0.09."""
    k.cyl(R, 0.16, (0, y + 0.01, 0), col, rot=(90, 0, 0), sides=64, rough=0.7, bevel=0.03)
    for i in range(n):
        a = TAU * i / n
        d, e = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        _prism(k, [(d[0] * q + e[0] * w, d[1] * q + e[1] * w) for q, w in ((R * 1.18, 0.16 * R), (R * 1.62, 0.0), (R * 1.18, -0.16 * R))], 0.12, col, "xz", y, rough=0.7)


def sv_thermo(k):
    """온도계의 빨간 기둥이 끝까지 오름 (1->30, 끝에서 부르르, 뒤로 멈춤. 폭 4.4, 높이 7, 원점 = 바닥 가운데, 글자 없음)."""
    _bevel(_plate(k, 4.4, 6.9, 0.4, "#f6b35c", 0, 0, 3.5, 1.0, rough=0.6), 0.08)                                       # 앞면 0.20
    _plate(k, 3.9, 6.4, 0.16, "#fff6e2", 0, 0.2, 3.5, 0.8, rough=0.85)                                              # 앞면 0.28
    _plate(k, 0.98, 5.0, 0.2, "#8c9aa8", 0.45, 0.28, 3.95, 0.48, rough=0.5)                                          # 관 테두리 앞면 0.38
    k.sphere(1.0, (0.45, 0.28, 1.3), "#8c9aa8", scale=(0.9, 0.26, 0.9), rough=0.5)
    _plate(k, 0.62, 4.6, 0.2, "#f2f5f7", 0.45, 0.34, 3.95, 0.3, rough=0.5)                                           # 빈 관 앞면 0.44
    for i in range(6):                                                                       # 눈금
        k.box((0.7 if i % 2 else 0.46, 0.1, 0.13), (-0.62 + (0.12 if i % 2 == 0 else 0), 0.32, 2.3 + 0.58 * i), "#5b6875", rough=0.8, bevel=0.02)
    _pivot(k, "sun", (-1.22, 0.34, 6.0), lambda kk: _sun(kk, 0.31))
    _pivot(k, "flake", (-1.18, 0.34, 1.35), lambda kk: [_prism(kk, [(math.cos(a) * u - math.sin(a) * v, math.sin(a) * u + math.cos(a) * v) for u, v in ((-0.42, -0.07), (0.42, -0.07), (0.42, 0.07), (-0.42, 0.07))], 0.1, "#5fb8e6", "xz", 0.012 * j, rough=0.7) for j, a in enumerate((0, math.pi / 3, 2 * math.pi / 3))])
    bulb = _pivot(k, "bulb", (0.45, 0.34, 1.3), lambda kk: (kk.sphere(1.0, (0, 0, 0), RED, scale=(0.72, 0.34, 0.72), rough=0.25), kk.sphere(1.0, (0.26, 0.28, 0.28), "#ffb3a6", scale=(0.13, 0.06, 0.13), rough=0.3)))
    col = _pivot(k, "mercury", (0.45, 0.38, 1.5), lambda kk: _bevel(_plate(kk, 0.44, 1.0, 0.26, RED, 0, 0, 0.5, 0.02, rough=0.25), 0.04))      # 높이 1 -> 늘임
    cap = _pivot(k, "cap", (0.45, 0.38, 2.4), lambda kk: kk.sphere(1.0, (0, 0, 0), RED, scale=(0.22, 0.13, 0.22), rough=0.25))
    S, L, B = [], [], []
    for f in range(1, 31):
        t = min(1.0, (f - 1) / 22.0)
        h = 0.9 + 3.5 * _ease(t) ** 0.9
        if f > 23:
            h += 0.05 * math.sin(math.pi * (f - 23)) + (0.07 if f % 2 else -0.03) * (30 - f) / 7.0
        S.append((f, (1, 1, h)))
        L.append((f, (0.45, 0.38, 1.5 + h)))
        q = 1 + 0.10 * math.sin(math.pi * min(1.0, max(0.0, (f - 18) / 10.0)))
        B.append((f, (q, 1, q)))
    _keys(col, "scale", S, "LINEAR")
    _keys(cap, "location", L, "LINEAR")
    _keys(bulb, "scale", B, "LINEAR")


# ================================================================== 그림지도
def _bus_mini(k, s=1.0):
    """옆모습 작은 버스 (폭 1.1 s, 앞뒤가 같은 모양이라 어느 쪽으로 가도 됨, 원점 = 바퀴 바닥)."""
    k.box((1.1 * s, 0.34 * s, 0.4 * s), (0, 0, 0.34 * s), GREEN, rough=0.5, bevel=0.07 * s)
    k.box((1.02 * s, 0.32 * s, 0.34 * s), (0, 0, 0.66 * s), CREAM, rough=0.5, bevel=0.07 * s)
    for i in range(3):
        k.box((0.22 * s, 0.08 * s, 0.2 * s), ((i - 1) * 0.31 * s, 0.17 * s, 0.65 * s), "#4a9ac4", rough=0.3, bevel=0.02 * s)
    for q in (1, -1):
        k.cyl(0.15 * s, 0.16 * s, (q * 0.3 * s, 0.14 * s, 0.15 * s), "#33323a", rot=(90, 0, 0), sides=28, rough=0.8, bevel=0.02 * s)
        k.cyl(0.06 * s, 0.16 * s, (q * 0.3 * s, 0.2 * s, 0.15 * s), "#d7dce2", rot=(90, 0, 0), sides=20, rough=0.5, bevel=0.0)


_ROUTE = [(1.55, 5.05), (0.5, 4.85), (-1.25, 4.6), (-1.55, 4.05), (-0.4, 3.7), (1.1, 3.5), (1.6, 3.0), (0.7, 2.55), (-0.7, 2.4), (-1.2, 2.05)]


def sv_map(k):
    """산에서 바다까지 길이 그려진 그림지도 (폭 5.4, 높이 7.2, 원점 = 아래 가운데, 세워서 +y 를 봄). 1->48 작은 버스가 길을 따라감."""
    _sheet(k, 5.4, 7.2, 0.04, 0.12, "#c99c62", 3.6, 4, y=0.0)                                                       # 앞면 0.06
    _sheet(k, 5.4, 7.2, 0.04, 0.12, "#f8e8c4", 3.6, 9, y=0.1, inset=0.12)                                            # 앞면 0.16
    Fp = 0.16

    def flat(O, col, lv, rough=0.9):                                                          # 앞면 = 종이 + 0.05 * lv
        return _prism(k, O, 0.09, col, "xz", Fp + 0.05 * lv - 0.045, rough=rough)
    n = 40
    flat([(2.3, 0.3), (2.3, 1.75)] + [(2.3 - 4.6 * i / n, 1.75 + 0.16 * math.sin(TAU * i / n * 1.2)) for i in range(1, n)] + [(-2.3, 1.7), (-2.3, 0.3)], SAND, 1)
    flat([(2.3, 0.3), (2.3, 1.2)] + [(2.3 - 4.6 * i / n, 1.2 + 0.12 * math.sin(TAU * i / n * 2 + 1)) for i in range(1, n)] + [(-2.3, 1.2), (-2.3, 0.3)], SEA, 2)
    for x, z, w in ((1.35, 0.82, 0.55), (-0.1, 0.62, 0.6), (-1.5, 0.86, 0.5)):
        _ribbon(k, [(x + w * (1 - i / 9.0), z + 0.09 * math.sin(TAU * i / 12.0)) for i in range(19)], 0.12, "#d8f1fb", Fp + 0.10 - 0.03, 0.08, wob=0.0)
    for x, w, h, c, s, lv in ((-0.35, 1.25, 1.15, "#7fb38a", 0.0, 1), (0.95, 1.15, 1.45, "#5d9c74", 0.0, 2), (-1.55, 0.72, 0.9, "#5d9c74", 0.0, 2)):              # 산
        z0 = 5.25
        O = _curve([(x + w, z0), (x + 0.55 * w, z0 + 0.55 * h), (x + 0.12 * w, z0 + 0.97 * h), (x - 0.12 * w, z0 + 0.97 * h), (x - 0.55 * w, z0 + 0.55 * h), (x - w, z0)], 6)
        flat(O, c, lv)
        if h > 1:                                                                            # 눈 덮인 꼭대기
            flat(_curve([(x + 0.33 * w, z0 + 0.76 * h), (x + 0.1 * w, z0 + 0.98 * h), (x - 0.1 * w, z0 + 0.98 * h), (x - 0.33 * w, z0 + 0.76 * h)], 5) + [(x - 0.12 * w, z0 + 0.68 * h), (x, z0 + 0.78 * h), (x + 0.14 * w, z0 + 0.68 * h)], "#fbfdff", lv + 1)
    k.box((0.62, 0.16, 0.46), (1.72, Fp + 0.17, 5.38), "#9fb4c6", rough=0.8, bevel=0.04)                                 # 얼음 창고
    _prism(k, [(1.3, 5.58), (2.14, 5.58), (1.72, 5.98)], 0.22, "#8a5638", "xz", Fp + 0.19, rough=0.8)
    k.box((0.2, 0.08, 0.28), (1.72, Fp + 0.26, 5.31), "#5b3a28", rough=0.8, bevel=0.02)
    R = _curve(_ROUTE, 10)
    _ribbon(k, R, 0.4, "#c98f56", Fp + 0.05 - 0.08, 0.08, wob=0.03, taper=False)                                       # 길 앞면 0.21
    for i in range(6, len(R) - 4, 8):                                                          # 굵은 점선
        a, b = R[i], R[i + 3]
        _ribbon(k, [(a[0] + (b[0] - a[0]) * j / 4, a[1] + (b[1] - a[1]) * j / 4) for j in range(5)], 0.11, "#fff3d6", Fp + 0.10 - 0.08, 0.08, wob=0.0)
    for x, z, s in ((0.6, 4.25, 1), (2.05, 4.2, 0.9), (-0.3, 3.05, 1), (-2.05, 3.1, 1.05), (2.1, 2.35, 0.9)):                     # 나무
        k.box((0.1, 0.1, 0.24), (x, Fp + 0.03, z), "#8a5638", rough=0.8, bevel=0.02)
        k.sphere(1.0, (x, Fp + 0.05, z + 0.28 * s), "#58a565", scale=(0.25 * s, 0.13, 0.27 * s), rough=0.85)
    _pivot(k, "parasol", (-1.75, Fp + 0.12, 1.42), lambda kk: (kk.box((0.07, 0.07, 0.62), (0, 0, 0.3), "#8a5638", rough=0.8, bevel=0.01), _prism(kk, _curve([(0.42, 0.55), (0.28, 0.8), (0, 0.9), (-0.28, 0.8), (-0.42, 0.55)], 5), 0.12, RED, "xz", 0.09, rough=0.7)), rot=(0, 10, 0))
    p = _pivot(k, "bus", (0, 0, 0), lambda kk: _bus_mini(kk, 0.86))
    cum = [0.0]
    for a, b in zip(R, R[1:]):
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    L, Q = [], []
    for f in range(1, 49):
        d = cum[-1] * (0.04 + 0.95 * _ease((f - 1) / 47.0))
        i = max(j for j in range(len(cum) - 1) if cum[j] <= d)
        t = (d - cum[i]) / (cum[i + 1] - cum[i])
        x, z = R[i][0] + (R[i + 1][0] - R[i][0]) * t, R[i][1] + (R[i + 1][1] - R[i][1]) * t
        L.append((f, (x, Fp + 0.34, z - 0.1 + 0.035 * abs(math.sin(f * 0.8)))))
        Q.append((f, (0, 2.5 * math.sin(f * 0.8), 0)))
    _keys(p, "location", L, "LINEAR")
    _keys(p, "rotation_euler", Q, "LINEAR", deg=True)


# ================================================================== 선글라스, 모래와 물결, 물의 여행
def _shades(k, w=2.4, temples=True):
    """빨간 선글라스 (폭 w, 원점 = 코걸이 가운데, 앞이 +y, 다리는 뒤로)."""
    s = w / 2.4
    for q in (1, -1):
        def one(kk):
            _bevel(_frame(kk, 1.08 * s, 0.86 * s, 0.13 * s, 0.17 * s, RED, 0, 0, 0.36 * s, rough=0.25), 0.03 * s)
            _plate(kk, 0.92 * s, 0.7 * s, 0.08 * s, LENS, 0, 0, 0, 0.28 * s, rough=0.12)
            kk.sphere(1.0, (0.22 * s, 0.05 * s, 0.17 * s), "#a78a9c", scale=(0.12 * s, 0.02 * s, 0.05 * s), rough=0.3)
        _pivot(k, "eye", (q * 0.64 * s, 0, 0), one, rot=(0, 0, q * -5))
        if temples:
            _stube(k, [(q * 1.14 * s, -0.06 * s, 0.14 * s), (q * 1.19 * s, -0.55 * s, 0.14 * s), (q * 1.17 * s, -1.15 * s, 0.1 * s), (q * 1.12 * s, -1.5 * s, -0.16 * s)], [0.075 * s, 0.07 * s, 0.07 * s, 0.075 * s], RED, sides=16, rough=0.25)
    _stube(k, [(0.16 * s, 0.03 * s, 0.1 * s), (0, 0.06 * s, 0.16 * s), (-0.16 * s, 0.03 * s, 0.1 * s)], 0.075 * s, RED, sides=16, rough=0.25)


def _foam_edge(x, seed=0.0):
    return 0.2 * math.sin(1.7 * x + seed) + 0.12 * math.sin(3.1 * x + 1.3 + seed) + 0.05 * math.sin(5.7 * x + 2 * seed)


def _wave_sheet(k, W, L, seed=0.0, col=SEA_LT, foam=FOAM, h=0.1, fr=0.13):
    """얇은 물결 한 장 (앞 가장자리 y = 0 이 거품, 뒤로 -L 까지 물, 폭 W, 원점 = 거품 끝의 바닥). 불투명."""
    n, m = 72, 26
    V = []
    for j in range(m + 1):
        y = -L * (j / m) ** 1.5
        for i in range(n + 1):
            x = W * (0.5 - i / n)
            e = _foam_edge(x, seed)
            z = h * (1 - math.exp(-(-y) / 0.25)) + 0.03 * math.sin(2.2 * y + 0.9 * x + seed) * min(1.0, -y / 1.0)
            V.append((x, y + e, max(-0.02, z) if j else -0.02))
    q = n + 1
    F = [(j * q + i, j * q + i + 1, (j + 1) * q + i + 1, (j + 1) * q + i) for j in range(m) for i in range(n)]
    ob = _mesh(k, V, F, col, 0.2)
    _paint(ob, lambda x, y, z: _ramp([(0.0, foam), (0.35, "#d3eff9"), (0.8, col), (3.5, SEA)], -(y - _foam_edge(x, seed))), rough=0.25)
    P_ = [(W * (0.5 - i / 60.0), _foam_edge(W * (0.5 - i / 60.0), seed) - 0.08, h * 0.45) for i in range(61)]                 # 도톰한 거품 테
    _tube(k, P_, [fr * (0.8 + 0.35 * math.sin(2.3 * p[0] + seed) ** 2) for p in P_], foam, sides=14, rough=0.8)
    r = random.Random(int(seed * 10) + 3)
    for i in range(int(W * 1.6)):                                                            # 거품 알
        x = r.uniform(-W / 2 + 0.2, W / 2 - 0.2)
        a = r.uniform(0.09, 0.17)
        k.sphere(1.0, (x, _foam_edge(x, seed) - r.uniform(0.25, 0.7), h * 0.9), foam, scale=(a * 1.4, a, a * 0.55), rough=0.8)


def _sand_pad(k, W, L, col=SAND_WET, edge=SAND):
    """가장자리가 둥근 젖은 모래판 (윗면 z 0)."""
    O = _round_rect(W, L, min(W, L) * 0.3, 10)
    _bevel(_prism(k, O, 0.5, edge, "xy", -0.27, rough=0.95), 0.08)
    _prism(k, _round_rect(W - 0.7, L - 0.7, min(W, L) * 0.27, 10), 0.2, col, "xy", -0.05, rough=0.7)                    # 윗면 0.05


def sv_end(k):
    """모래 위에 남은 빨간 선글라스와 하늘빛 조개, 그 밑의 녹은 물 자국 (폭 5.6, 깊이 4, 높이 1.4, 원점 = 바닥 가운데. 모래판 없음: 세트의 z 0 모래 위에 바로 놓음).
    물 자국이 잔잔하게 일렁임 (48 반복). 앞 위 25~50도에서 내려다봄."""
    _bevel(_prism(k, _oval(-0.1, 0.2, 2.75, 1.85, 90, 0.05, 6), 0.05, "#cba474", "xy", 0.015, rough=0.8), 0.02)                    # 젖은 모래 윗면 0.04
    for i, (x, y, q) in enumerate(((0.0, 1.35, 0.5), (0.35, -0.75, 0.75), (-1.75, -0.45, 0.42))):                              # 남은 물 조각
        p = _pivot(k, "puddle", (x, y, 0.035), lambda kk: _puddle_mesh(kk, q, 8 + i, 0.05, 0.55))
        _cyc(p, "scale", lambda u, i=i: (1 + 0.02 * _sin(u, 1, i / 3.0), 1 - 0.02 * _sin(u, 1, i / 3.0), 1), 48)
    _pivot(k, "shades", (1.2, 0.95, 0.6), lambda kk: _shades(kk, 2.6), rot=(8, 4, 14))
    _pivot(k, "shell", (-1.5, 1.45, 0.24), lambda kk: _shell(kk, 1.7, 0.05), rot=(68, 0, 14))


def sv_cycle(k):
    """물의 여행 디오라마 (1->80, 뒤로 멈춤. 폭 6.4, 높이 7, 원점 = 바닥 가운데).
    1~25 작은 바다에서 물방울이 오름, 16~34 구름이 됨, 34~48 구름이 산 위로, 46~69 눈송이가 내림, 62~80 작은 눈사람이 됨."""
    k.cyl(3.2, 0.42, (0, 0, 0.21), "#8a5a3c", sides=96, rough=0.7, bevel=0.1)
    k.cyl(3.02, 0.3, (0, 0, 0.36), "#7cc07f", sides=96, rough=0.9, bevel=0.06)                                          # 윗면 0.51

    def disc(cx, r, z, col, rz, sd, lim):                                                           # 받침 안쪽으로만 퍼지는 웅덩이
        O = []
        for x, y in _oval(cx, 0.1, r, r * 0.95, 60, 0.025, sd):
            q = math.hypot(x, y)
            O.append((x * min(1, lim / q), y * min(1, lim / q)))
        return _bevel(_prism(k, O, rz, col, "xy", z, rough=0.4), 0.04)
    disc(1.45, 1.55, 0.5, SAND, 0.14, 2, 2.88)                                                       # 윗면 0.57
    disc(1.5, 1.32, 0.55, SEA, 0.16, 3, 2.72)                                                       # 윗면 0.63
    for x, y, w in ((1.9, 0.55, 0.4), (1.1, 0.0, 0.42), (1.75, -0.6, 0.38)):
        _stube(k, [(x + w, y, 0.63), (x + w * 0.4, y + 0.08, 0.68), (x - w * 0.4, y - 0.08, 0.68), (x - w, y, 0.63)], [0.03, 0.07, 0.07, 0.03], "#d8f1fb", sides=12, rough=0.5)
    ob = _polar(k, lambda dx, dy, dz: 1 / math.sqrt((dx / 1.35) ** 2 + (dy / 1.15) ** 2 + (dz / 0.95) ** 2), "#6fb87a", (-1.35, -0.75, 0.45), 72, 36, rough=0.9)       # 언덕
    _paint(ob, lambda x, y, z: _ramp([(0.9, "#6fb87a"), (1.12, SNOW_MID), (1.35, SNOW)], z + 0.06 * math.sin(4 * x + 3 * y)), rough=0.9)
    for x, y, s in ((-2.5, 0.35, 0.8), (-0.45, -1.7, 0.9)):
        k.cyl(0.08, 0.4, (x, y, 0.68), WOOD_DK, sides=14, rough=0.8, bevel=0.0)
        for i in range(3):
            k.cyl((0.46 - 0.1 * i) * s, 0.5 * s, (x, y, 1.0 + 0.32 * s * i), "#3f8a57", r2=0.04, sides=28, rough=0.85, bevel=0.0)
    for i in range(7):                                                                        # 오르는 물방울
        x, y, t0 = 1.5 + 0.85 * math.cos(2.4 * i), 0.1 + 0.6 * math.sin(2.4 * i), 1 + 1.75 * i
        p = _pivot(k, "drop_%d" % i, (x, y, 0.8), lambda kk: _drop3(kk, 0.17, "#4fbcec"))
        L, S = [], []
        for f in range(1, 81):
            t = min(1.0, max(0.0, (f - t0) / 14.0))
            L.append((f, (x + (1.45 - x) * 0.7 * t + 0.1 * math.sin(6 * t + i), y * (1 - 0.6 * t), 0.7 + 4.45 * _ease(t) * (0.4 + 0.6 * t))))
            w = _ease(t / 0.18) * (1 - _ease((t - 0.82) / 0.18))
            S.append((f, (w if w > 0.08 else 0.0,) * 3))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")

    def cloud(kk):
        ob = _blob(kk, [(0, 0, 0, 0.72, 0.6, 0.55), (0.72, 0, -0.1, 0.55, 0.48, 0.42), (-0.75, 0, -0.08, 0.58, 0.5, 0.45), (0.32, 0.05, 0.36, 0.5, 0.45, 0.42), (-0.34, 0, 0.32, 0.46, 0.42, 0.4), (1.18, 0, -0.2, 0.34, 0.32, 0.28), (-1.22, 0, -0.18, 0.36, 0.32, 0.3)], "#fafdff", voxel=0.07, smooth=6)
        _paint(ob, lambda x, y, z: _ramp([(-0.5, "#b4d4ee"), (-0.1, "#e2f0fb"), (0.35, "#fbfdff")], z), rough=0.95)
    p = _pivot(k, "cloud", (1.45, 0, 5.5), cloud)
    L, S = [], []
    for f in range(1, 81):
        g = _ease((f - 14) / 20.0)
        mv = _ease((f - 34) / 14.0)
        L.append((f, (1.45 - 2.75 * mv, 0.0, 5.55 + 0.35 * mv + 0.06 * math.sin(f * 0.13))))
        w = 1.12 * g * (1 - 0.22 * _ease((f - 58) / 20.0)) * (1 + 0.03 * math.sin(f * 0.5) * (f < 34))
        S.append((f, (w if w > 0.06 else 0.0,) * 3))
    _keys(p, "location", L, "LINEAR")
    _keys(p, "scale", S, "LINEAR")
    for i in range(9):                                                                        # 내리는 눈송이
        x, y, t0 = -1.3 + 1.15 * math.sin(2.1 * i + 0.4), 0.55 * math.cos(1.7 * i) + 0.35, 46 + 1.35 * i
        p = _pivot(k, "flake_%d" % i, (x, y, 5), lambda kk: _flake(kk, 0.24))
        L, S, Q = [], [], []
        for f in range(1, 81):
            t = min(1.0, max(0.0, (f - t0) / 12.5))
            L.append((f, (x + 0.16 * math.sin(5 * t + i), y, 5.4 - 3.9 * t)))
            w = _ease(t / 0.15) * (1 - _ease((t - 0.85) / 0.15))
            S.append((f, (w if w > 0.08 else 0.0,) * 3))
            Q.append((f, (0, 120 * t + 40 * i, 20 * math.sin(4 * t + i))))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")
        _keys(p, "rotation_euler", Q, "LINEAR", deg=True)
    p = _pivot(k, "snowman", (-1.25, 0.75, 0.5), lambda kk: _pivot(kk, "m", (0, 0, 0), _mini_snowman, scale=0.98))
    K = []
    for f in range(1, 81):
        t = min(1.0, max(0.0, (f - 62) / 14.0))
        e = _ease(t)
        ov = 0.09 * math.sin(math.pi * min(1.0, max(0.0, (f - 71) / 9.0)))
        w = e if e > 0.06 else 0.0
        K.append((f, (w * (1 - ov * 0.5), w * (1 - ov * 0.5), w * (1 + ov))))
    _keys(p, "scale", K, "LINEAR")


def _flake(k, R, col="#ffffff", emit=0.12):
    """도톰한 여섯 갈래 눈송이 (정면, 양면)."""
    O = []
    for i in range(72):
        a = TAU * i / 72
        q = R * (0.62 + 0.38 * math.cos(6 * a)) if True else R
        O.append((q * math.cos(a), q * math.sin(a)))
    ob = _bevel(_prism(k, O, 0.34 * R, col, "xz", 0.0, rough=0.7, emit=emit), 0.08 * R)
    return ob


def _mini_snowman(k):
    """두 덩이 작은 눈사람 (높이 약 1.9): 당근 코, 밤색 단추 두 개, 가슴에 하늘빛 조개 자리, 붉은 벽돌색 목도리."""
    _snowball(k, (0, 0, 0.62), 0.66, 0.93)
    _snowball(k, (0, 0.02, 1.48), 0.5, 0.96, seed=1.0)
    k.torus(0.36, 0.11, (0, 0.02, 1.1), "#b9503a", seg=40, ring=14, rough=0.85)
    _stube(k, [(0.2, 0.36, 1.08), (0.27, 0.6, 0.92), (0.26, 0.68, 0.66)], [0.09, 0.1, 0.11], "#b9503a", sides=14, rough=0.85)
    k.cyl(0.1, 0.32, (0, 0.62, 1.46), CARROT, rot=(-90, 0, 0), r2=0.02, sides=20, rough=0.6, bevel=0.0)
    for s in (1, -1):
        k.sphere(1.0, (s * 0.17, 0.475, 1.6), "#2b2230", scale=(0.055, 0.035, 0.075), rough=0.3)
        k.sphere(1.0, (s * 0.29, 0.415, 1.42), "#ffb9c4", scale=(0.07, 0.035, 0.045), rough=0.7)
        _stube(k, [(s * 0.55, 0.05, 0.85), (s * 0.85, 0.12, 1.05), (s * 1.02, 0.14, 1.28)], [0.05, 0.045, 0.035], TWIG, sides=12, rough=0.85)
        _stube(k, [(s * 0.88, 0.125, 1.08), (s * 1.08, 0.14, 1.08)], [0.035, 0.028], TWIG, sides=10, rough=0.85)
    for z in (0.8, 0.5):
        k.sphere(1.0, (0, 0.645 - 0.03 * (z > 0.6), z), TWIG, scale=(0.06, 0.035, 0.06), rough=0.6)
    _pivot(k, "shell", (-0.3, 0.58, 0.66), lambda kk: _shell(kk, 0.24), rot=(8, 0, 24))


# @@REST@@
# ================================================================== 얼음 상자
def _icecube(k, loc, s, rot, col):
    k.box((s, s, s), loc, col, rot=rot, rough=0.2, bevel=0.14 * s)


def _icebox(k, opened):
    """바퀴 달린 파란 얼음 상자 (폭 2.4, 깊이 1.7, 높이 2.2)."""
    B, B2, B3 = "#2f86d0", "#1f68ab", "#f3f8fc"
    if opened:                                                                            # 속이 빈 몸통: 네 벽 + 바닥
        for s in (1, -1):
            k.box((0.2, 1.62, 1.5), (s * 1.08, 0, 1.0), B, rough=0.45, bevel=0.06)
            k.box((2.3, 0.2, 1.5), (0, s * 0.74, 1.0), B, rough=0.45, bevel=0.06)
        k.box((2.0, 1.3, 0.2), (0, 0, 0.42), B3, rough=0.6, bevel=0.0)
        _crisp(k.box((2.02, 1.34, 0.5), (0, 0, 1.12), "#cfeaf7", rough=0.6, bevel=0.1))
        r = random.Random(4)
        cols = ("#dff4fc", "#b9e2f5", "#f4fcff", "#9fd3ee")
        i = 0
        for z, n, m in ((1.45, 5, 3), (1.76, 4, 2)):
            for a in range(n):
                for b in range(m):
                    x, y = (a - (n - 1) / 2) * 0.4 + r.uniform(-0.05, 0.05), (b - (m - 1) / 2) * 0.4 + r.uniform(-0.05, 0.05)
                    _icecube(k, (x, y, z + r.uniform(-0.05, 0.05)), r.uniform(0.38, 0.46), (r.uniform(-25, 25), r.uniform(-25, 25), r.uniform(0, 90)), cols[i % 4])
                    i += 1
        lid = dict(loc=(0, -0.86, 1.86), rot=(104, 0, 0))
        _pivot(k, "lid", lid["loc"], lambda kk: (kk.box((2.5, 1.78, 0.32), (0, 0.86, 0.16), B3, rough=0.5, bevel=0.1), kk.box((2.0, 1.3, 0.1), (0, 0.86, -0.03), "#cfe3f0", rough=0.6, bevel=0.04)), rot=lid["rot"])
    else:
        k.box((2.34, 1.66, 1.5), (0, 0, 1.0), B, rough=0.45, bevel=0.12)
        k.box((2.5, 1.8, 0.32), (0, 0, 1.92), B3, rough=0.5, bevel=0.1)
        k.box((0.5, 0.14, 0.42), (0, 0.9, 1.72), B2, rough=0.4, bevel=0.05)                                      # 걸쇠
    k.box((2.5, 1.84, 0.26), (0, 0, 0.42), B2, rough=0.5, bevel=0.06)
    k.cyl(0.4, 0.12, (0, 0.86, 1.02), B3, rot=(90, 0, 0), sides=48, rough=0.6, bevel=0.02)                          # 눈송이 표시 (앞면 0.92)
    for i in range(3):
        a = math.pi / 3 * i
        _prism(k, [(math.cos(a) * u - math.sin(a) * v, 1.02 + math.sin(a) * u + math.cos(a) * v) for u, v in ((-0.29, -0.05), (0.29, -0.05), (0.29, 0.05), (-0.29, 0.05))], 0.1, B, "xz", 0.93 + 0.012 * i, rough=0.6)
    for s in (1, -1):
        for q in (1, -1):
            k.cyl(0.3, 0.2, (s * 0.8, q * 0.89, 0.3), "#33323a", rot=(90, 0, 0), sides=36, rough=0.8, bevel=0.04)
            k.cyl(0.13, 0.26, (s * 0.8, q * 0.91, 0.3), METAL, rot=(90, 0, 0), sides=24, rough=0.4, bevel=0.02)
        _stube(k, [(s * 1.1, 0.42, 1.45), (s * 1.38, 0.38, 1.45), (s * 1.4, 0.0, 1.45), (s * 1.38, -0.38, 1.45), (s * 1.1, -0.42, 1.45)], 0.075, B2, sides=14, rough=0.4)      # 옆 손잡이


def sv_icebox(k):
    """바퀴 달린 파란 얼음 상자 (폭 2.4, 옆 손잡이까지 2.9, 높이 2.1). 옆 손잡이는 양쪽 x ±1.4, z 1.45."""
    _icebox(k, False)


def sv_icebox_open(k):
    """뚜껑이 뒤로 열리고 얼음이 가득한 얼음 상자."""
    _icebox(k, True)


# ================================================================== 버스와 트럭
def _wheel(k, x, y, r, w=0.55, hub="#d7dce2"):
    """옆을 보는 바퀴 (y = 가운데)."""
    k.cyl(r, w, (x, y, r), "#33323a", rot=(90, 0, 0), sides=56, rough=0.85, bevel=0.1)
    k.cyl(r * 0.55, w + 0.14, (x, y, r), hub, rot=(90, 0, 0), sides=40, rough=0.4, bevel=0.05)
    k.cyl(r * 0.2, w + 0.28, (x, y, r), "#8d98a6", rot=(90, 0, 0), sides=24, rough=0.4, bevel=0.03)


def _bus(k):
    """시골 버스 겉모습. 앞이 -x (화면 오른쪽), 문 쪽이 +y."""
    W = 5.2
    G1, G2, C, C2, GL = "#3f9a63", "#2f7a4d", "#fbeccb", "#e8d3a4", "#3d6f8e"
    low = [(7.0, 1.0), (7.0, 3.1), (-6.85, 3.1), (-7.0, 2.7), (-7.0, 1.0)]
    _bevel(_prism(k, low, W, G1, "xz", 0.0, rough=0.45), 0.16)                                                 # 옆면 y ±2.6
    up = _curve([(6.9, 3.0), (6.9, 5.9), (6.4, 6.55), (5.6, 6.7), (0, 6.75), (-5.2, 6.7), (-6.1, 6.45), (-6.5, 5.6), (-6.85, 3.0)], 6)
    _bevel(_prism(k, up, W - 0.16, C, "xz", 0.0, rough=0.5), 0.2)                                                # 옆면 ±2.52
    k.box((13.9, W + 0.12, 0.22), (0.0, 0, 3.12), C2, rough=0.5, bevel=0.06)                                      # 허리띠 ±2.66
    k.box((9.5, 3.4, 0.3), (0.8, 0, 6.8), C2, rough=0.6, bevel=0.1)                                              # 지붕 짐칸
    for s in (1, -1):
        for i in range(5 if s > 0 else 6):                                                                     # 창
            x = 5.5 - 2.05 * i
            _pivot(k, "win", (x, s * 2.52, 4.65), lambda kk: (_plate(kk, 1.78, 2.0, 0.16, C2, 0, 0, 0, 0.3, rough=0.5), _plate(kk, 1.5, 1.72, 0.12, GL, 0, 0.08, 0, 0.22, rough=0.15)), rot=(0, 0, 0 if s > 0 else 180))
        _wheel(k, 4.2, s * 2.42, 1.0)
        _wheel(k, -3.9 if s < 0 else -2.9, s * 2.42, 1.0)
        for x in (4.2, -3.9 if s < 0 else -2.9):                                                                # 바퀴 덮개 (굵은 활)
            _stube(k, [(x + 1.22 * math.cos(math.pi * j / 8), s * 2.6, 1.0 + 1.22 * math.sin(math.pi * j / 8)) for j in range(9)], 0.12, G2, sides=14, rough=0.5)
        k.box((1.0, 0.14, 0.24), (6.0, s * 2.62, 2.5), "#ffb23a", rough=0.4, bevel=0.05)
    _pivot(k, "door", (-5.55, 2.52, 3.5), lambda kk: (_plate(kk, 1.7, 4.6, 0.36, G2, 0, 0, 0, 0.2, rough=0.5), _plate(kk, 0.62, 3.9, 0.12, GL, 0.38, 0.17, 0.05, 0.14, rough=0.15), _plate(kk, 0.62, 3.9, 0.12, GL, -0.38, 0.17, 0.05, 0.14, rough=0.15)))      # 접이문
    k.box((0.2, 4.4, 2.3), (-6.72, 0, 4.7), GL, rot=(0, 10.5, 0), rough=0.15, bevel=0.08)                              # 앞유리
    k.box((0.34, 0.16, 2.4), (-6.76, 0, 4.7), C2, rot=(0, 10.5, 0), rough=0.5, bevel=0.04)
    k.box((0.3, 2.4, 0.7), (-7.0, 0, 2.05), "#d7dce2", rough=0.4, bevel=0.08)
    for i in range(3):
        k.box((0.3, 2.1, 0.1), (-7.06, 0, 1.85 + 0.2 * i), "#5b6875", rough=0.6, bevel=0.02)
    for s in (1, -1):
        k.cyl(0.42, 0.3, (-7.0, s * 1.85, 2.1), "#d7dce2", rot=(0, 90, 0), sides=40, rough=0.4, bevel=0.05)
        k.sphere(1.0, (-7.12, s * 1.85, 2.1), "#fff3c4", scale=(0.14, 0.31, 0.31), rough=0.2, emit=0.2)
        _stube(k, [(-6.5, s * 2.5, 5.7), (-7.1, s * 2.85, 5.75), (-7.35, s * 2.9, 5.4)], 0.07, "#5b6875", sides=12, rough=0.5)
        k.box((0.16, 0.5, 0.85), (-7.35, s * 2.9, 5.0), "#5b6875", rough=0.4, bevel=0.06)
    for x in (-7.05, 7.05):
        k.box((0.4, 5.3, 0.45), (x, 0, 1.1), "#c8cfd8", rough=0.35, bevel=0.12)


def sv_bus_out(k):
    """시골 버스 겉모습: 크림 + 초록 (길이 14.6, 깊이 6, 높이 7). 옆면이 +y, 앞은 -x (화면 오른쪽). 글자 없음."""
    _bus(k)


def _nojump(S, U):
    """되돌아가는 순간(U 가 줄어드는 칸)의 양 끝 크기를 0 으로: 모션 블러에 세로 줄이 남지 않게. S[0] 과 S[-1] 은 같은 순간."""
    n = len(S) - 1
    for j in range(n):
        if U[j + 1] < U[j]:
            for q in (j, j + 1):
                for z in ((0, n) if q in (0, n) else (q,)):
                    S[z] = (S[z][0], (0.0, 0.0, 0.0))
    return S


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


def sv_bus_smoke(k):
    """고장 난 버스 앞에서 나는 굵은 김 덩이 (폭 약 4, 높이 6, 48 반복). 원점 = 김이 나오는 자리. sv_bus_out 이면 (-7.2, 0, 2.6)."""
    _puffs(k, "smoke", [i / 9.0 for i in range(9)], 48, lambda i, q: (0.75 * math.sin(2.4 * i) * (0.4 + q) + 0.3 * math.sin(TAU * q + i), 0.5 * math.cos(2.4 * i), 0.1 + 5.0 * q), ("#eef3f7", "#d6dfe8", "#c3cfdb"), 0.78)


def _bigcone(k, s=1.0, waffle=WAFFLE, dk=WAFFLE_DK, a=MINT, b=BERRY, scoops=2):
    """굵은 격자 콘 + 아이스크림 (원점 = 콘 끝, 높이 약 3.3 s)."""
    k.cyl(0.1 * s, 1.7 * s, (0, 0, 0.85 * s), waffle, r2=0.72 * s, sides=48, rough=0.8, bevel=0.0)
    for d in (1, -1):                                                                      # 굵은 격자
        for i in range(5):
            P_ = []
            for j in range(9):
                t = 0.18 + 0.8 * j / 8
                e = TAU * i / 5 + d * 1.5 * t
                q = (0.1 + 0.62 * t) * s
                P_.append((q * math.cos(e), q * math.sin(e), 1.7 * s * t))
            _stube(k, P_, 0.045 * s, dk, sides=8, rough=0.8)
    k.torus(0.72 * s, 0.13 * s, (0, 0, 1.72 * s), waffle, seg=48, ring=16, rough=0.8)
    r = random.Random(5)
    for j, (c, z, R) in enumerate(((a, 2.05, 0.78), (b, 2.85, 0.66))[:scoops]):
        L = [(0, 0, z * s, R * s)]
        for i in range(8):
            e = TAU * i / 8 + j
            L.append((0.66 * R * s * math.cos(e), 0.66 * R * s * math.sin(e), (z - 0.36 * R - 0.08 * (i % 2)) * s, 0.36 * R * s))
        _blob(k, L, c, voxel=0.05 * s, smooth=5, rough=0.6)
    if scoops > 1:
        k.sphere(0.2 * s, (0.05 * s, 0, 3.6 * s), RED, rough=0.25)


def _scallop(k, x0, x1, y, z, drop, cols, n, out=1.3):
    """줄무늬 차양 (y 에서 앞으로 out 만큼 나오며 내려감, 끝은 둥근 조각)."""
    w = (x1 - x0) / n
    for i in range(n):
        xc, c = x0 + w * (i + 0.5), cols[i % 2]

        def b(kk):
            L = math.hypot(out, drop)
            _bevel(kk.box((w, L, 0.16), (0, L / 2, 0), c, rough=0.7, bevel=0.0), 0.02)
        _pivot(k, "aw", (xc, y, z), b, rot=(-math.degrees(math.atan2(drop, out)), 0, 0))
        k.cyl(w / 2, 0.16, (xc, y + out - 0.02, z - drop - 0.05), c, rot=(90, 0, 0), sides=36, rough=0.7, bevel=0.02)


def sv_truck_out(k):
    """민트 + 딸기색 아이스크림 트럭 옆모습 (길이 11.4, 깊이 6, 높이 6.4, 지붕 콘까지 10). 옆면이 +y, 앞은 -x (화면 오른쪽). 글자 없음."""
    W = 5.0
    _bevel(_prism(k, [(5.6, 1.1), (5.6, 6.3), (-2.6, 6.3), (-2.6, 1.1)], W, MINT, "xz", 0.0, rough=0.5), 0.3)                       # 짐칸 옆면 2.5
    k.box((8.3, W + 0.16, 1.0), (1.5, 0, 1.75), BERRY, rough=0.5, bevel=0.14)                                                # 아래 띠 2.58
    k.box((8.0, W - 0.6, 0.24), (1.5, 0, 6.36), CREAM, rough=0.6, bevel=0.08)
    cab = _curve([(-2.4, 1.1), (-2.4, 5.2), (-3.2, 5.3), (-4.1, 5.1), (-4.7, 3.5), (-5.6, 3.1), (-5.8, 2.4), (-5.8, 1.1)], 5)
    _bevel(_prism(k, cab, W - 0.3, BERRY, "xz", 0.0, rough=0.45), 0.22)                                                       # 앞칸 옆면 2.35
    for s in (1, -1):
        _bevel(_prism(k, _curve([(-2.85, 3.3), (-2.85, 4.7), (-3.3, 4.8), (-3.85, 4.65), (-4.3, 3.3)], 4), 0.14, "#3d6f8e", "xz", s * 2.36, rough=0.15), 0.04)
        k.box((0.5, 0.16, 0.16), (-3.0, s * 2.4, 2.8), CREAM, rough=0.4, bevel=0.05)
        _wheel(k, 3.6, s * 2.36, 0.95, hub=CREAM)
        _wheel(k, -4.1, s * 2.2, 0.95, hub=CREAM)
        k.sphere(1.0, (-5.72, s * 1.65, 2.3), "#fff3c4", scale=(0.2, 0.36, 0.36), rough=0.2, emit=0.2)
    k.box((0.2, 3.9, 1.35), (-4.42, 0, 4.25), "#3d6f8e", rot=(0, 20.5, 0), rough=0.15, bevel=0.06)
    k.box((0.45, 5.0, 0.42), (-5.8, 0, 1.2), CREAM, rough=0.4, bevel=0.12)
    k.box((0.4, 5.1, 0.42), (5.65, 0, 1.2), CREAM, rough=0.4, bevel=0.12)
    _plate(k, 4.9, 2.3, 0.24, CREAM, 1.5, 2.5, 4.2, 0.25, rough=0.6)                                                       # 판매창 틀 앞면 2.62
    _plate(k, 4.4, 1.85, 0.12, "#5a3f4a", 1.5, 2.62, 4.2, 0.18, rough=0.8)                                                 # 안쪽 2.68
    for i, c in enumerate((BERRY, "#fff0d2", "#9b6a4a", MINT)):                                                          # 통에 담긴 아이스크림
        x = 3.0 - 1.0 * i
        k.cyl(0.36, 0.5, (x, 2.78, 3.62), "#d7dce2", sides=36, rough=0.4, bevel=0.03)
        k.sphere(1.0, (x, 2.78, 3.92), c, scale=(0.34, 0.33, 0.3), rough=0.7)
    k.box((5.3, 0.9, 0.2), (1.5, 2.95, 3.24), CREAM, rough=0.6, bevel=0.06)                                                 # 판매대
    _scallop(k, -1.25, 4.25, 2.55, 5.95, 0.55, (BERRY, "#fff6e6"), 8)
    _pivot(k, "cone", (1.5, 0, 6.3), lambda kk: _bigcone(kk, 1.08))
    k.cyl(0.62, 0.6, (1.5, 0, 6.6), MINT_DK, sides=40, rough=0.5, bevel=0.08)
    for x, z, R in ((4.75, 3.2, 0.3), (-1.75, 4.6, 0.34), (4.8, 4.9, 0.22), (-1.8, 3.2, 0.24)):                                # 물방울무늬
        k.cyl(R, 0.14, (x, 2.49, z), "#c9f2e6", rot=(90, 0, 0), sides=36, rough=0.6, bevel=0.02)


def sv_truck_back(k):
    """트럭 뒷모습 (폭 5.4, 문이 열리면 폭 약 7.5, 높이 6.7, 깊이 -5..2.6). 1->24 뒷문 두 짝이 열리고 안은 서리와 하늘빛. 안쪽 바닥 z 1.5, 안쪽 폭 4.5 높이 4.4."""
    W, z0, z1, D_ = 5.2, 1.1, 6.4, 5.0
    zc, H = (z0 + z1) / 2, z1 - z0
    for s in (1, -1):
        k.box((0.36, D_, H), (s * (W / 2 - 0.18), -D_ / 2, zc), MINT, rough=0.5, bevel=0.1)
    k.box((W, D_, 0.4), (0, -D_ / 2 - 0.02, z1 - 0.2), MINT, rough=0.5, bevel=0.1)
    k.box((W + 0.16, D_, 0.44), (0, -D_ / 2 + 0.08, z0 + 0.2), BERRY, rough=0.5, bevel=0.1)
    k.box((4.6, 0.2, H - 0.5), (0, -D_ + 0.3, zc), "#7cc4e8", rough=0.6, bevel=0.0, emit=0.25)                                   # 안쪽 벽들: 하늘빛
    for s in (1, -1):
        k.box((0.12, D_ - 0.6, H - 0.6), (s * 2.24, -D_ / 2 - 0.1, zc), "#96d2ee", rough=0.6, bevel=0.0, emit=0.2)
        k.box((0.9, 3.4, 0.16), (s * 1.75, -2.9, 3.7), "#d9e6ef", rough=0.4, bevel=0.04)                                      # 선반
        for j, (y, c) in enumerate(((-1.7, BERRY), (-2.7, CREAM), (-3.7, MINT))):
            k.cyl(0.34, 0.6, (s * 1.7, y, 4.1), c, sides=32, rough=0.5, bevel=0.05)
            k.cyl(0.38, 0.14, (s * 1.7, y, 4.45), WHITE, sides=32, rough=0.5, bevel=0.03)
    k.box((4.5, D_ - 0.6, 0.12), (0, -D_ / 2 - 0.1, z1 - 0.44), "#b4def2", rough=0.6, bevel=0.0, emit=0.2)
    k.box((4.5, D_ - 0.3, 0.14), (0, -D_ / 2 - 0.1, 1.5), "#c4e6f5", rough=0.6, bevel=0.0)
    r = random.Random(9)
    B = [(x, -4.2 + 0.3 * math.sin(3 * x), 1.62, 0.62, 0.55, 0.42 + 0.2 * abs(math.sin(2 * x))) for x in [-1.8 + 0.6 * i for i in range(7)]]
    B += [(s * 1.95, -3.4 + 0.7 * i, 1.6, 0.42, 0.5, 0.36) for s in (1, -1) for i in range(5)]
    _paint(_blob(k, B, SNOW, voxel=0.1, smooth=6, rough=0.95), lambda x, y, z: _ramp([(1.5, SNOW_SH), (2.0, SNOW)], z), rough=0.95)      # 서리 둔덕
    for i in range(8):                                                                       # 굵은 고드름과 서리 술
        x = -2.0 + 4.0 * i / 7
        h = 0.35 + 0.35 * ((i * 0.618) % 1)
        k.cyl(0.05, h, (x, -0.55, z1 - 0.5 - h / 2), "#e6f7fe", r2=0.2, sides=20, rough=0.25, bevel=0.0)
        k.sphere(1.0, (x, -0.55, z1 - 0.5), SNOW, scale=(0.36, 0.26, 0.17), rough=0.9)
    for x, y, s, q in ((0.55, -3.0, 0.8, 12), (-0.45, -3.2, 0.95, -18), (0.05, -3.1, 0.7, 30)):
        _icecube(k, (x, y, 1.6 + s / 2 + (0.95 if s == 0.7 else 0)), s, (0, 0, q), "#bfe6f7")
    k.box((W + 0.1, 0.5, 0.42), (0, 0.18, 0.98), CREAM, rough=0.4, bevel=0.12)
    for s in (1, -1):
        k.cyl(0.74, 0.7, (s * 2.1, -1.25, 0.74), "#33323a", rot=(0, 90, 0), sides=56, rough=0.85, bevel=0.1)
        k.box((0.36, 0.14, 0.6), (s * 2.42, 0.06, 1.95), RED, rough=0.35, bevel=0.05)

        def door(kk):
            kk.box((2.4, 0.22, 4.62), (-s * 1.2, 0, 0), MINT, rough=0.5, bevel=0.07)
            kk.box((2.36, 0.3, 0.8), (-s * 1.2, 0, -1.75), BERRY, rough=0.5, bevel=0.07)
            _plate(kk, 1.5, 1.5, 0.3, CREAM, -s * 1.2, 0, 1.0, 0.25, rough=0.6)
            _plate(kk, 1.16, 1.16, 0.4, "#6fb7da", -s * 1.2, 0, 1.0, 0.18, rough=0.2)
            _stube(kk, [(-s * 2.12, 0.08, -0.75), (-s * 2.12, 0.3, -0.65), (-s * 2.12, 0.3, 0.05), (-s * 2.12, 0.08, 0.15)], 0.08, "#c8cfd8", sides=14, rough=0.35)
        p = _pivot(k, "door", (s * 2.42, 0.16, 3.72), door)
        K = []
        for f in range(1, 25):
            t = min(1.0, max(0.0, (f - 2 - (s < 0)) / 17.0))
            a = 118 * _ease(t) + 5 * math.sin(math.pi * min(1.0, max(0.0, (f - 17) / 7.0)))
            K.append((f, (0, 0, -s * a)))
        _keys(p, "rotation_euler", K, "LINEAR", deg=True)
    k.cyl(0.62, 0.5, (0, -2.5, 6.55), MINT_DK, sides=40, rough=0.5, bevel=0.08)
    _pivot(k, "cone", (0, -2.5, 6.3), lambda kk: _bigcone(kk, 1.0))


# ================================================================== 토끼, 갈매기, 배
def sv_rabbit(k):
    """통통한 갈색 토끼가 당근을 아삭아삭 (폭 2.1, 깊이 2.2, 귀까지 높이 3.6, 48 반복, 원점 = 바닥)."""
    F1, F2, F3 = "#b07a4c", "#f3dcbc", "#8d5c36"
    body = _pivot(k, "body", (0, 0, 0), lambda kk: (kk.sphere(1.0, (0, -0.1, 0.9), F1, scale=(1.02, 0.95, 0.92), rough=0.95), kk.sphere(1.0, (0, 0.36, 0.82), F2, scale=(0.72, 0.6, 0.7), rough=0.95), kk.sphere(0.34, (0, -1.0, 0.55), F2, rough=0.95)))
    _cyc(body, "scale", lambda u: (1 + 0.012 * _sin(u, 2), 1 + 0.012 * _sin(u, 2), 1 - 0.015 * _sin(u, 2)), 48)
    for s in (1, -1):
        k.sphere(1.0, (s * 0.55, 0.55, 0.2), F1, scale=(0.34, 0.6, 0.2), rough=0.95)

    def head(kk):
        kk.sphere(1.0, (0, 0, 0), F1, scale=(0.82, 0.74, 0.7), rough=0.95)
        for s in (1, -1):
            _pivot(kk, "ear", (s * 0.34, -0.12, 0.5), lambda q: (q.sphere(1.0, (0, 0, 0.62), F1, scale=(0.24, 0.17, 0.75), rough=0.95), q.sphere(1.0, (0, 0.1, 0.62), "#f0a9a4", scale=(0.13, 0.12, 0.56), rough=0.95)), rot=(4, s * 11, 0))
            kk.sphere(1.0, (s * 0.38, 0.58, 0.14), "#2b2230", scale=(0.12, 0.07, 0.16), rough=0.2)
            kk.sphere(1.0, (s * 0.38 + 0.03, 0.645, 0.2), WHITE, scale=(0.04, 0.02, 0.05), rough=0.3, emit=0.2)
            c = _pivot(kk, "cheek", (s * 0.22, 0.58, -0.2), lambda q: q.sphere(1.0, (0, 0, 0), F2, scale=(0.29, 0.24, 0.23), rough=0.95))
            _cyc(c, "scale", lambda u, s=s: (1 + 0.1 * _sin(u, 6, 0.0 if s > 0 else 0.25), 1 + 0.06 * _sin(u, 6), 1 - 0.09 * _sin(u, 6)), 48)
        kk.sphere(1.0, (0, 0.8, -0.05), "#d9636b", scale=(0.11, 0.08, 0.08), rough=0.5)
    h = _pivot(k, "head", (0, 0.32, 1.9), head)
    _cyc(h, "rotation_euler", lambda u: (-3 + 3.5 * _sin(u, 6, 0.2), 2.5 * _sin(u, 1), 0), 48, deg=True)
    _cyc(h, "location", lambda u: (0, 0.32, 1.9 + 0.02 * _sin(u, 6)), 48)

    def hold(kk):
        _pivot(kk, "carrot", (0, 0.0, 0.0), lambda q: _carrot(q, 0.78, bite=True), rot=(28, 0, 0))
        for s in (1, -1):
            kk.sphere(1.0, (s * 0.25, 0.0, -0.32), F3, scale=(0.2, 0.24, 0.17), rough=0.95)
            _stube(kk, [(s * 0.28, -0.02, -0.34), (s * 0.55, -0.25, -0.45), (s * 0.7, -0.62, -0.42)], [0.17, 0.18, 0.2], F1, sides=16, rough=0.95)
    p = _pivot(k, "hold", (0, 1.2, 1.36), hold)
    _cyc(p, "location", lambda u: (0, 1.2 - 0.03 * _sin(u, 6), 1.36 + 0.025 * _sin(u, 6)), 48)


def _carrot(k, s=1.0, bite=False):
    """당근 (끝이 아래, 잎이 위. 원점 = 가운데, 길이 약 1.9 s). bite = 위아래를 뒤집어 끝을 베어 먹은 모양."""
    d = -1 if bite else 1
    R_ = [(0.0, -0.95), (0.06, -0.9), (0.16, -0.55), (0.25, -0.1), (0.31, 0.3), (0.27, 0.46), (0.0, 0.5)]
    if bite:
        R_ = [(0.0, -0.45), (0.17, -0.5), (0.2, -0.36), (0.25, -0.1), (0.31, 0.3), (0.27, 0.46), (0.0, 0.5)]

    def b(kk):
        _lathe(kk, [(r * s, z * s) for r, z in ([R_[0]] + _curve(R_[1:-1], 5) + [R_[-1]])], CARROT, sides=40, rough=0.6)
        for z, a in ((0.18, 0.4), (-0.12, 2.2), (0.02, 4.0)):                                      # 굵은 주름
            q = (0.285 if z > 0.1 else 0.265 if z > 0 else 0.235) * s
            _stube(kk, [(q * math.cos(a + e), q * math.sin(a + e), z * s) for e in (-0.35, 0, 0.35)], [0.015 * s, 0.035 * s, 0.015 * s], CARROT_DK, sides=8, rough=0.7)
        for i in range(5):
            a = TAU * i / 5
            _stube(kk, [(0, 0, 0.42 * s), (0.12 * s * math.cos(a), 0.12 * s * math.sin(a), 0.72 * s), (0.3 * s * math.cos(a), 0.3 * s * math.sin(a), 0.98 * s)], [0.06 * s, 0.08 * s, 0.05 * s], GREEN if i % 2 else "#69b96a", sides=12, rough=0.8)
    if d > 0:
        b(k)
    else:
        _pivot(k, "flip", (0, 0, 0), b, rot=(180, 0, 0))


def sv_gulls(k):
    """갈매기 다섯 마리가 날갯짓하며 떠 있음 (폭 15, 높이 5.5, 48 반복, 원점 = 아래 가운데. 날개 폭 약 3)."""
    for i, (x, y, z, s, yaw, ph) in enumerate(((0.2, 0.6, 2.2, 1.0, -30, 0.0), (4.1, -0.8, 3.7, 0.82, -24, 0.37), (-4.0, -0.4, 3.2, 0.9, -38, 0.62), (6.6, -1.6, 1.6, 0.68, -28, 0.15), (-6.6, -1.4, 4.6, 0.7, -32, 0.81))):
        def bird(kk):
            kk.sphere(1.0, (0, 0, 0), "#fbfdff", scale=(0.3, 0.66, 0.28), rough=0.8)
            kk.sphere(1.0, (0, 0.58, 0.17), "#fbfdff", scale=(0.22, 0.25, 0.22), rough=0.8)
            kk.cyl(0.075, 0.32, (0, 0.92, 0.13), "#ffb12e", rot=(-90, 0, 0), r2=0.02, sides=18, rough=0.5, bevel=0.0)
            for q in (1, -1):
                kk.sphere(1.0, (q * 0.17, 0.7, 0.23), "#2b2230", scale=(0.035, 0.05, 0.05), rough=0.3)
            _bevel(_prism(kk, [(0.12, -0.5), (0.26, -1.02), (-0.26, -1.02), (-0.12, -0.5)], 0.1, "#e3ebf2", "xy", 0.02, rough=0.8), 0.03)
            for q in (1, -1):
                def outer(o):
                    _bevel(_prism(o, [(0, 0.26), (q * 0.45, 0.2), (q * 0.82, -0.12), (q * 0.5, -0.24), (0, -0.28)][::q], 0.09, "#aebccb", "xy", 0, rough=0.8), 0.03)
                    _bevel(_prism(o, [(q * 0.5, 0.2), (q * 0.93, -0.2), (q * 0.55, -0.27)][::q], 0.22, "#3c4550", "xy", 0, rough=0.8), 0.03)

                def inner(o):
                    _bevel(_prism(o, [(0, 0.34), (q * 0.7, 0.27), (q * 0.7, -0.29), (0, -0.32)][::q], 0.11, "#c4d0dc", "xy", 0, rough=0.8), 0.03)
                    e = _pivot(o, "tip", (q * 0.67, 0, 0), outer)
                    _cyc(e, "rotation_euler", lambda u: (0, -q * (-14 + 24 * _sin(u, 3, ph - 0.13)), 0), 48, deg=True)
                w = _pivot(kk, "wing", (q * 0.18, 0.05, 0.08), inner)
                _cyc(w, "rotation_euler", lambda u, q=q: (0, -q * (12 + 26 * _sin(u, 3, ph)), 0), 48, deg=True)
        p = _pivot(k, "gull_%d" % i, (x, y, z), bird, rot=(6, 0, yaw), scale=s)
        _cyc(p, "location", lambda u: (x + 0.25 * _sin(u, 1, ph), y, z + 0.18 * _sin(u, 1, ph + 0.25) - 0.07 * _sin(u, 3, ph)), 48)


def sv_boat(k):
    """멀리 떠나는 작은 돛배 (길이 4.4, 높이 5.2, 48 흔들림, 원점 = 물에 닿는 높이의 가운데. 앞은 -x 화면 오른쪽). 배 밑은 z -0.5 까지."""
    def b(kk):
        n, m = 28, 8
        V, F = [], []
        for i in range(n + 1):
            u = -1 + 2 * i / n
            w = 0.85 * (1 - abs(u) ** 2.6) ** 0.8 + 0.03
            top = 0.55 + 0.35 * u * u + (0.12 * -u if u < 0 else 0)
            for j in range(m + 1):
                a = math.pi * j / m
                V.append((2.15 * u * (1 - 0.1 * math.sin(a)), w * math.cos(a), top - (top + 0.5) * math.sin(a) ** 0.8))
        q = m + 1
        F = [(i * q + j, i * q + j + 1, (i + 1) * q + j + 1, (i + 1) * q + j) for i in range(n) for j in range(m)]
        F += [(i * q, (i + 1) * q, (i + 1) * q + m, i * q + m) for i in range(n)] + [tuple(range(q)), tuple(n * q + j for j in range(q))]
        ob = _crisp(_mesh(kk, V, F, "#c5523f", 0.5), 40)
        _paint(ob, lambda x, y, z: _ramp([(0.0, "#a63f31"), (0.28, "#d15a45"), (0.4, CREAM), (0.7, CREAM)], z - 0.3 * (x / 2.15) ** 2), rough=0.5)
        for s in (1, -1):
            _stube(kk, [(2.15 * u, s * (0.85 * (1 - abs(u) ** 2.6) ** 0.8 + 0.04), 0.57 + 0.35 * u * u + (0.12 * -u if u < 0 else 0)) for u in [-0.98 + 1.96 * i / 14 for i in range(15)]], 0.08, WOOD_DK, sides=12, rough=0.6)
        kk.cyl(0.09, 4.8, (-0.1, 0, 2.9), WOOD, sides=20, rough=0.7, bevel=0.0)
        _bevel(_prism(kk, _curve([(0.1, 1.0), (0.1, 3.0), (0.08, 4.7), (0.9, 3.2), (1.7, 1.15), (0.9, 0.95)], 5), 0.12, "#fff6e4", "xz", 0.0, rough=0.85), 0.03)
        _bevel(_prism(kk, _curve([(-0.3, 1.1), (-0.3, 2.6), (-0.3, 4.1), (-1.0, 2.6), (-1.6, 1.2), (-0.9, 1.0)], 5), 0.12, "#8fd3ee", "xz", 0.0, rough=0.85), 0.03)
        _prism(kk, [(-0.1, 5.28), (-0.1, 4.83), (0.75, 5.05)], 0.1, RED, "xz", 0.0, rough=0.7)
    p = _pivot(k, "boat", (0, 0, 0), b)
    _cyc(p, "rotation_euler", lambda u: (2.0 * _sin(u, 1, 0.2), 3.2 * _sin(u), 0), 48, deg=True)
    _cyc(p, "location", lambda u: (0, 0, 0.09 * _sin(u, 1, 0.3)), 48)


# ================================================================== 물, 눈, 바람
def _puddle_mesh(k, r, seed=3, h=0.09, flat=0.8):
    ob = _bevel(_prism(k, _oval(0, 0, r, r * flat, 72, 0.045, seed), h, "#6cc0e6", "xy", h / 2 + 0.005, rough=0.12), h * 0.45)
    for x, y, w, a in ((0.42, 0.28, 0.5, 15), (-0.38, -0.2, 0.36, 12), (-0.05, 0.42, 0.22, 8)):                          # 밝은 비침 (굵은 조각)
        _pivot(k, "glint", (x * r, y * r * flat / 0.8, h + 0.012), lambda kk: kk.sphere(1.0, (0, 0, 0), "#d9f3fd", scale=(w * 0.5 * r, 0.07 * r, 0.02), rough=0.3), rot=(0, 0, a))
    return ob


def sv_puddle(k):
    """발밑 물웅덩이 (1->48 커짐, 뒤로 멈춤. 다 커지면 지름 3, 깊이 방향 2.5, 두께 0.1)."""
    p = _pivot(k, "puddle", (0, 0, 0), lambda kk: _puddle_mesh(kk, 1.45))
    _keys(p, "scale", [(f, ((0.12 + 0.88 * _ease((f - 1) / 47.0)) * (1 + 0.02 * math.sin(f * 0.7) * (f < 48)),) * 2 + (0.6 + 0.4 * _ease((f - 1) / 30.0),)) for f in range(1, 49)], "LINEAR")


def sv_drips(k):
    """굵은 물방울 8개가 위에서 아래로 떨어짐 (폭 2.4, 높이 3, 48 반복, 원점 = 아래 가운데). 가운데는 y +0.5 쪽으로 비켜 떨어짐."""
    for i in range(8):
        x = (0.15, -0.8, 0.95, -0.3, 0.6, -1.1, 0.35, -0.55)[i]
        y, ph, s = 0.45 * math.sin(2.4 * i) + 0.2, (0.37 + (0, 3, 6, 1, 4, 7, 2, 5)[i] * 0.0625 + 0.012 * math.sin(5 * i)) % 1.0, 0.13 + 0.035 * ((i * 0.41) % 1)
        p = _pivot(k, "drop_%d" % i, (0, 0, 0), lambda kk: _drop3(kk, s, "#58bdea"))
        L, S, U = [], [], []
        for f in range(1, 50):
            u = ((f - 1) % 48 / 24.0 + ph * 2) % 1.0                                        # 24프레임에 한 번씩 떨어짐
            U.append(u)
            t = min(1.0, max(0.0, (u - 0.35) / 0.65))
            g = _ease(u / 0.35) if u < 0.35 else 1.0
            L.append((f, (x, y, 2.85 - 2.72 * t * t)))
            w = g if t < 0.9 else max(0.0, 1 - (t - 0.9) / 0.1)
            S.append((f, ((w if w > 0.1 else 0.0) * (1 - 0.12 * t), (w if w > 0.1 else 0.0) * (1 - 0.12 * t), (w if w > 0.1 else 0.0) * (1 + 0.25 * t))))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", _nojump(S, U), "LINEAR", cyc=True)


def sv_wave_in(k):
    """거품 물결이 바다 쪽(-y)에서 밀려와 원점의 폭 6 자리를 덮고 물러남 (1->72, 뒤로 멈춤). 폭 18, 앞 끝 y -9 -> +3.6 (38) -> -9. 물결 뒤 길이 16. 불투명."""
    p = _pivot(k, "wave", (0, -9, 0.0), lambda kk: _wave_sheet(kk, 18.0, 16.0, 1.4, h=0.2, fr=0.22))
    L = []
    for f in range(1, 73):
        if f <= 38:
            t = (f - 1) / 37.0
            y = -9 + 12.6 * math.sin(math.pi / 2 * t) ** 1.25
        else:
            y = 3.6 - 12.6 * _ease((f - 38) / 34.0)
        L.append((f, (0.12 * math.sin(f * 0.17), y, 0.03)))
    _keys(p, "location", L, "LINEAR")


def sv_melted(k):
    """뭉치가 거의 다 녹은 모습: 작은 눈 둔덕 + 와플콘 + 빨간 선글라스 + 웅덩이 (폭 4.4, 깊이 3.4, 높이 1.7)."""
    _pivot(k, "puddle", (0, 0.1, 0), lambda kk: _puddle_mesh(kk, 2.1, 5, 0.08, 0.76))
    _paint(_blob(k, [(0, -0.2, 0.3, 1.25, 0.95, 0.5), (0.2, -0.3, 0.7, 0.8, 0.65, 0.5), (0.9, 0.1, 0.18, 0.62, 0.5, 0.26), (-0.95, 0.05, 0.18, 0.6, 0.55, 0.28), (0.1, 0.5, 0.16, 0.75, 0.45, 0.24)], SNOW, voxel=0.07, smooth=8, rough=0.95), _snow_col(0.05, 1.1), rough=0.95)
    _pivot(k, "shades", (0.12, 0.62, 0.72), lambda kk: _shades(kk, 1.7), rot=(-20, -7, 6))
    _pivot(k, "cone", (-1.3, 0.95, 0.27), lambda kk: _waffle_nose(kk, 0.95), rot=(0, 97, 28))


def _waffle_nose(k, L=1.0, R=None):
    """와플콘 (뒤집어 쥔 콘 하나: 넓은 쪽이 원점, 끝이 +z 로 L)."""
    R = R or 0.27 * L
    k.cyl(R, L, (0, 0, L / 2), WAFFLE, r2=0.03, sides=40, rough=0.8, bevel=0.0)
    for d in (1, -1):
        for i in range(4):
            P_ = [(R * (1 - t) * math.cos(TAU * i / 4 + d * 1.5 * t), R * (1 - t) * math.sin(TAU * i / 4 + d * 1.5 * t), L * t) for t in [0.02 + 0.8 * j / 8 for j in range(9)]]
            _stube(k, P_, 0.035 * L, WAFFLE_DK, sides=8, rough=0.8)
    k.torus(R, 0.055 * L, (0, 0, 0.02 * L), WAFFLE, seg=36, ring=12, rough=0.8)


def sv_snowfall(k):
    """큰 눈송이 24개가 천천히 내림 (x -7..7, y -2..2, z 0.3..11, 48 반복)."""
    r = random.Random(33)
    X = [-6.7 + 13.4 * (i + 0.5) / 24 for i in range(24)]
    r.shuffle(X)
    for i in range(24):
        R = r.uniform(0.28, 0.44)
        p = _pivot(k, "flake_%d" % i, (0, 0, 0), lambda kk: _flake(kk, R))
        x, y, ph = X[i], r.uniform(-1.9, 1.9), (i + r.uniform(0.1, 0.9)) / 24.0
        a0, n = r.uniform(0, 60), 24
        L, S, Q, U = [], [], [], []
        for j in range(n + 1):
            f, u = 1 + 2 * j, ((j % n) / n + ph) % 1.0
            U.append(u)
            L.append((f, (x + 0.4 * math.sin(TAU * u + i), y, 11.0 - 10.6 * u)))
            w = _ease(min(1.0, u / 0.08, (1 - u) / 0.08))
            S.append((f, (w, w, w)))
            Q.append((f, (0, a0 + 60 * j / n * (1 if i % 2 else -1), 22 * math.sin(TAU * j / n + i))))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", _nojump(S, U), "LINEAR", cyc=True)
        _keys(p, "rotation_euler", Q, "LINEAR", cyc=True, deg=True)


def sv_snowball(k):
    """만들다 만 눈사람 몸통 (폭 3.4, 높이 3, 가슴에 조개 넣을 구멍). 구멍 가운데 (0, 약 1.2, 1.75), 지름 약 1.1, 조개 높이 0.8 이 맞음."""
    _snowball(k, (0, -0.1, 1.42), 1.62, 0.92, 0.02, dent=((0, 1, 0.26), 0.36, 0.3, "#9dcbea"))
    _paint(_blob(k, [(1.45, 0.45, 0.2, 0.55, 0.5, 0.34), (-1.5, 0.35, 0.16, 0.5, 0.46, 0.28), (0.9, 0.95, 0.12, 0.42, 0.36, 0.22), (-0.8, 1.0, 0.1, 0.46, 0.34, 0.2), (0.1, -1.2, 0.2, 1.2, 0.5, 0.34)], SNOW, voxel=0.07, smooth=6, rough=0.95), _snow_col(-0.05, 0.55), rough=0.95)
    k.sphere(1.0, (2.1, 0.9, 0.26), SNOW, scale=(0.3, 0.29, 0.27), rough=0.95)


def sv_spark(k):
    """하늘빛·금빛 반짝 별 10개 (폭 10, 높이 8.5, 48 반복, 가운데는 비움). 원점 = 아래 가운데."""
    pos = ((4.3, 1.2, 1.0), (2.8, 2.8, 0.8), (4.6, 4.5, 1.15), (2.5, 6.4, 0.9), (4.1, 7.8, 1.05), (-4.4, 1.6, 1.1), (-2.7, 3.2, 0.85), (-4.6, 5.1, 1.1), (-2.4, 7.0, 0.95), (-4.2, 8.0, 0.8))
    _twinkle(k, pos, seed=12, y=(-0.8, 0.8), cols=("#fff1a8", "#bdeeff"))


def sv_aircon(k):
    """에어컨 바람 덩이 (48 반복, 그림자 없음). 원점 = 바람이 나오는 자리, 앞(+y)으로 4.5, 아래로 3.4 까지 퍼지며 사라짐. 폭 약 5.5."""
    _puffs(k, "smoke", [(i + 0.3 * math.sin(3 * i)) / 14.0 % 1.0 for i in range(14)], 48, lambda i, q: ((-1.0 + 2.0 * ((i * 5 % 14) + 0.5) / 14.0) * (1.1 + 1.3 * q) + 0.12 * math.sin(TAU * q + i), 0.2 + 4.2 * q, -0.1 - 3.2 * q ** 1.4), ("#eaf8ff", "#cdeafa", "#b3ddf4"), 0.46, gate=(0.2, 0.45))


# ================================================================== 손 소품
def sv_shell(k):
    """하늘빛 조개 (손 소품, 폭 1.5, 높이 1.1, 원점 = 아래 꼭지)."""
    _shell(k, 1.08, 0.05)


def sv_cone(k):
    """민트 + 딸기 아이스크림콘 (손 소품, 폭 0.95, 높이 2.3, 원점 = 콘 끝)."""
    _bigcone(k, 0.6)


def sv_snowpat(k):
    """두 손으로 뭉친 눈덩이 (손 소품, 폭 1.1)."""
    _snowball(k, (0, 0, 0.5), 0.54, 0.95, 0.035)


def sv_snowpat_m(k):
    """뭉치의 나뭇가지 손에 얹는 눈덩이 (sv_snowpat 과 같은 모양, 잡는 자리만 손끝)."""
    sv_snowpat(k)


def sv_water(k):
    """하늘빛 물통 (손 소품, 폭 0.8, 높이 1.9, 원점 = 바닥)."""
    _lathe(k, [(0, 0)] + _curve([(0.32, 0.0), (0.4, 0.08), (0.4, 0.7), (0.4, 1.2), (0.3, 1.42), (0.2, 1.5)], 5) + [(0, 1.5)], "#6fc3ea", sides=48, rough=0.2)
    k.cyl(0.43, 0.36, (0, 0, 0.72), "#fff6e4", sides=48, rough=0.6, bevel=0.03)
    _prism(k, _teardrop(0, 0.72, 0.18, 0.27), 0.08, "#3f9fd2", "xz", 0.43, rough=0.5)
    k.cyl(0.25, 0.32, (0, 0, 1.63), "#2f86d0", sides=36, rough=0.4, bevel=0.05)
    _stube(k, [(0.2, 0, 1.72), (0.26, 0, 1.95), (0, 0, 2.03), (-0.26, 0, 1.95), (-0.2, 0, 1.72)], 0.055, "#2f86d0", sides=12, rough=0.4)


def sv_carrot(k):
    """당근 (손 소품, 폭 0.7, 길이 2.1, 잎이 위, 원점 = 가운데)."""
    _carrot(k, 1.08)


def sv_parasol(k):
    """양산 (손 소품, 폭 4.4, 높이 4.7, 원점 = 손잡이 끝. 살이 없는 매끈한 갓, 크림과 하늘색 여덟 폭)."""
    k.cyl(0.085, 4.3, (0, 0, 2.25), WOOD, sides=20, rough=0.6, bevel=0.0)
    k.cyl(0.14, 0.8, (0, 0, 0.4), RED, sides=24, rough=0.5, bevel=0.05)
    R, H, z0, nr, na, S8 = 2.2, 1.15, 3.35, 14, 8, 8

    def pt(r, a, d):                                                                         # a: 0..1 한 폭 안
        sag = 0.09 * math.sin(math.pi * a) * r
        q = r * R * (1 - 0.05 * math.sin(math.pi * a) * r)
        return q, z0 + H * math.cos(math.pi / 2 * r) ** 0.9 + sag - 0.1 * r ** 6 - d
    for s in range(S8):
        V = []
        for d in (0.0, 0.09):
            for i in range(nr + 1):
                for j in range(na + 1):
                    q, z = pt(i / nr, j / na, d)
                    e = TAU * (s + j / na) / S8
                    V.append((q * math.cos(e), q * math.sin(e), z))
        w, o = na + 1, (nr + 1) * (na + 1)
        F = [(b + i * w + j, b + i * w + j + 1, b + (i + 1) * w + j + 1, b + (i + 1) * w + j) for b in (0, o) for i in range(nr) for j in range(na)]
        F += [(nr * w + j, nr * w + j + 1, o + nr * w + j + 1, o + nr * w + j) for j in range(na)]
        _mesh(k, V, F, "#fff6e4" if s % 2 else "#8fcfe8", 0.8)
    _stube(k, [((R - 0.02) * (1 - 0.05 * abs(math.sin(4 * a))) * math.cos(a), (R - 0.02) * (1 - 0.05 * abs(math.sin(4 * a))) * math.sin(a), pt(1.0, (a * 8 / TAU) % 1, 0.045)[1]) for a in [TAU * i / 96 for i in range(97)]], 0.075, "#5fb2d8", sides=10, rough=0.7)
    k.sphere(1.0, (0, 0, z0 + H + 0.06), RED, scale=(0.15, 0.15, 0.17), rough=0.4)


def sv_handle(k):
    """얼음 상자를 끄는 손잡이 줄 (손 소품: 막대 폭 1.5, 굵은 줄이 뒤(-y) 아래로 2.6 내려감. 원점 = 막대 가운데)."""
    k.cyl(0.13, 1.5, (0, 0, 0), WOOD, rot=(0, 90, 0), sides=28, rough=0.6, bevel=0.04)
    for s in (1, -1):
        k.sphere(0.19, (s * 0.75, 0, 0), RED, rough=0.4)
        _stube(k, [(s * 0.62, 0, 0), (s * 0.5, -0.45, -0.35), (0.05 * s, -1.0, -0.95)], 0.075, STRAW, sides=14, rough=0.9)
    _stube(k, [(0, -0.98, -0.93), (0, -1.6, -1.6), (0, -2.1, -2.2), (0, -2.5, -2.6)], 0.09, STRAW, sides=16, rough=0.9)
    k.sphere(0.17, (0, -1.0, -0.95), RED, rough=0.5)
    k.torus(0.2, 0.06, (0, -2.6, -2.72), METAL, rot=(45, 0, 0), seg=28, ring=12, rough=0.35)


# ------------------------------------------------------------------ 목록
NAMES = ("sv_shell_big sv_shell_out sv_clock10 sv_clock_drop sv_thermo sv_map sv_end sv_cycle "
         "sv_icebox sv_icebox_open sv_bus_out sv_bus_smoke sv_truck_out sv_truck_back sv_rabbit sv_puddle sv_drips sv_wave_in sv_melted sv_boat sv_gulls sv_snowfall sv_snowball sv_spark sv_aircon "
         "sv_shell sv_cone sv_snowpat sv_snowpat_m sv_water sv_carrot sv_parasol sv_handle").split()
_NOSHADOW = set()
_NS_PART = ("smoke", "spark_", "flake", "drop_")                 # 김·별·눈송이·물방울은 그림자를 안 만듦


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

_R90 = (-90.0, 0.0, 0.0)
SIZES = {
    "sv_shell_big": dict(size=(5.1, 1.6, 3.9)), "sv_shell_out": dict(size=(6.2, 7.4, 5.8)), "sv_clock10": dict(size=(5.4, 0.9, 5.45)), "sv_clock_drop": dict(size=(5.4, 0.9, 5.45)),
    "sv_thermo": dict(size=(4.4, 0.9, 7.0)), "sv_map": dict(size=(5.5, 0.8, 7.3)), "sv_end": dict(size=(5.6, 4.0, 1.4)), "sv_cycle": dict(size=(6.4, 6.4, 7.0)),
    "sv_icebox": dict(size=(2.9, 1.9, 2.1)), "sv_icebox_open": dict(size=(2.9, 2.8, 3.6)), "sv_bus_out": dict(size=(14.8, 6.0, 7.0)), "sv_bus_smoke": dict(size=(4.0, 2.5, 6.0)),
    "sv_truck_out": dict(size=(11.9, 6.6, 10.3)), "sv_truck_back": dict(size=(7.6, 7.6, 10.0)), "sv_rabbit": dict(size=(2.1, 2.7, 3.6)), "sv_puddle": dict(size=(3.0, 2.5, 0.12)),
    "sv_drips": dict(size=(2.4, 1.4, 3.2)), "sv_wave_in": dict(size=(18.0, 29.0, 0.5)), "sv_melted": dict(size=(4.4, 3.4, 1.7)), "sv_boat": dict(size=(4.5, 1.9, 5.5)), "sv_gulls": dict(size=(16.0, 4.0, 5.8)),
    "sv_snowfall": dict(size=(14.0, 4.0, 11.0)), "sv_snowball": dict(size=(4.2, 3.4, 3.0)), "sv_spark": dict(size=(10.0, 2.0, 9.0)), "sv_aircon": dict(size=(5.5, 5.0, 4.0)),
    "sv_shell": dict(size=(1.5, 0.4, 1.1), hand=True, grip=(0.0, 0.42, -1.3), hold_rot=_R90), "sv_cone": dict(size=(0.95, 0.95, 2.3), hand=True, grip=(0.0, -0.62, -1.3), hold_rot=_R90),
    "sv_snowpat_m": dict(size=(1.1, 1.1, 1.05), hand=True, grip=(0.0, 0.05, -1.75), hold_rot=_R90),
    "sv_snowpat": dict(size=(1.1, 1.1, 1.05), hand=True, grip=(0.0, 0.30, -1.12), hold_rot=_R90), "sv_water": dict(size=(0.86, 0.86, 2.1), hand=True, grip=(0.0, -0.75, -1.3), hold_rot=_R90),
    "sv_carrot": dict(size=(0.7, 0.7, 2.1), hand=True, grip=(0.0, 0.15, -1.3), hold_rot=_R90), "sv_parasol": dict(size=(4.4, 4.4, 4.7), hand=True, grip=(0.0, -0.65, -1.3), hold_rot=_R90),
    "sv_handle": dict(size=(1.9, 2.9, 3.1), hand=True, grip=(0.0, 0.0, -1.55), hold_rot=_R90),
}
