# -*- coding: utf-8 -*-
"""34편 "세상에서 제일 약한 자물쇠" 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 상표나 유명 작품의 소품을 닮지 않은 창작 소품. 글자는 wl_writing 만 (검은고딕, OFL).

yg_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (wl_props_install.py).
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
BRASS, BRASS_HI, BRASS_DK, SHACKLE = "#d9a441", "#f3cf7a", "#a87428", "#8c6a3a"
OAK, OAK_DK, OAK_LT, IRON, IRON_LT, IRON_DK = "#8a5a34", "#5f3b22", "#a06d42", "#3f454f", "#646d7a", "#2b2f37"
WOOD, WOOD_LT, WOOD_DK, HOLE = "#b87f49", "#d2a066", "#85552f", "#1f1612"
CRUST, CRUST_LT, CRUST_DK, CRUMB = "#d08a3e", "#eebf72", "#a5602a", "#f0d199"
STONE, STONE_DK, STONE_LT = "#a49c94", "#7f7872", "#bdb5ab"
MUSTARD, RED, SKIN = "#d9a632", "#d9432f", "#f0c4a0"
CHEESE, CHEESE_DK, CHEESE_LT = "#f2a13c", "#cf7726", "#ffe2b0"
SMOKE, STRAW = ("#eef0f2", "#dcdfe4", "#cbd0d8"), "#e6c274"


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


# ================================================================== 자물쇠 (모든 소품이 이 함수 하나로)
_LK = [(0, 0.86), (22, 0.93), (48, 1.06), (78, 1.05), (105, 0.99), (135, 0.95), (160, 0.99), (180, 1.05)]        # 각도(위에서) -> 테두리 반지름
LOCK_T = 0.5                                                                              # 두께 절반 (S = 1)


def _lock_r(a):
    """통통한 하트에 가까운 테두리 (a = 위에서 잰 각, 라디안)."""
    d = abs(math.degrees(math.atan2(math.sin(a), math.cos(a))))
    P_ = [(-_LK[1][0], _LK[1][1])] + _LK + [(360 - _LK[-2][0], _LK[-2][1])]
    for i in range(1, len(P_) - 2):
        if d <= P_[i + 1][0]:
            (x0, y0), (x1, y1), (x2, y2), (x3, y3) = P_[i - 1:i + 3]
            t, h = (d - x1) / (x2 - x1), x2 - x1
            m1, m2 = (y2 - y0) / (x2 - x0) * h, (y3 - y1) / (x3 - x1) * h
            return (2 * t ** 3 - 3 * t * t + 1) * y1 + (t ** 3 - 2 * t * t + t) * m1 + (3 * t * t - 2 * t ** 3) * y2 + (t ** 3 - t * t) * m2
    return P_[-2][1]


def _lock_y(x, z):
    """몸통 앞면의 y (S = 1)."""
    r = math.hypot(x, z) / _lock_r(math.atan2(x, z))
    return LOCK_T * math.sqrt(max(0.0, 1 - min(1.0, r) ** 2.8))


def _lock_face(k, S):
    """크림빛 둥근 판과 열쇠구멍 (세트의 문에 걸린 자물쇠와 같은 앞면)."""
    zc, R, n, V, F = -0.05, 0.50, 72, [(0, 0.575 * S, -0.05 * S)], []
    for r, y in ((0.2, 0.572), (0.34, 0.562), (0.42, 0.55), (0.465, 0.535), (0.49, 0.51), (R, 0.47), (R, 0.36)):
        V += [(S * r * math.sin(TAU * i / n), S * y, S * (zc + r * math.cos(TAU * i / n))) for i in range(n)]
    F += [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for q in range(6):
        a, b = 1 + q * n, 1 + (q + 1) * n
        F += [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
    _mesh(k, V, F, BRASS_HI, 0.3)
    r, w, zt, zb = 0.15, 0.085, 0.05, -0.25                                               # 동그라미와 아래로 긴 홈
    a0 = math.asin(w / r)
    O = [(r * math.sin(a), zt - r * math.cos(a)) for a in [a0 + (TAU - 2 * a0) * i / 30 for i in range(31)]]
    O += [(-w * math.cos(a), zb - w * math.sin(a)) for a in [math.pi * i / 12 for i in range(13)]]
    _bevel(_prism(k, [(x * S, z * S) for x, z in O], 0.14 * S, "#4a3322", "xz", 0.54 * S, rough=0.8), 0.015 * S)


def _lock_body(k, S):
    """놋쇠 몸통 (원점 = 가운데, 앞 +y): 폭 2.1 S, 높이 약 2 S."""
    n, m = 112, 30
    V, F = [(0, LOCK_T * S, 0)], []
    for j in range(1, 2 * m):
        q = math.pi * j / (2 * m)
        r = math.sin(q)
        y = LOCK_T * max(0.0, 1 - r ** 2.8) ** 0.5 * (1 if j <= m else -1)
        for i in range(n):
            a = TAU * i / n
            R = _lock_r(a) * r
            V.append((S * R * math.sin(a), S * y, S * R * math.cos(a)))
    V.append((0, -LOCK_T * S, 0))
    F += [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for j in range(2 * m - 2):
        a, b = 1 + j * n, 1 + (j + 1) * n
        F += [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
    e = len(V) - 1
    F += [(e, e - n + (i + 1) % n, e - n + i) for i in range(n)]
    ob = _mesh(k, V, F, BRASS, 0.3)

    def col(x, y, z):
        x, z = x / S, z / S
        r = math.hypot(x, z) / _lock_r(math.atan2(x, z))
        w = math.exp(-((x / 0.62) ** 2 + ((z + 0.02) / 0.56) ** 2) ** 1.5) * (0.25 if y > 0 else 0.0)                 # 손길로 반들반들한 가운데
        c = _ramp([(0.0, BRASS), (0.72, BRASS), (1.0, "#c08c35")], r)
        return tuple(a + (b - a) * w for a, b in zip(c, _rgb(BRASS_HI)))
    _paint(ob, col, rough=0.28)
    _stube(k, [(S * 1.0 * _lock_r(a) * math.sin(a), 0, S * _lock_r(a) * math.cos(a)) for a in [TAU * i / 72 for i in range(73)]], 0.085 * S, BRASS_DK, n=1, sides=14, rough=0.35)      # 둘레 테
    _lock_face(k, S)
    for s in (1, -1):                                                                     # 고리가 들어가는 구멍 테
        z = 0.80 * S
        k.torus(0.2 * S, 0.065 * S, (s * 0.55 * S, 0, z), BRASS_DK, seg=32, ring=12, rough=0.35)
        k.cyl(0.19 * S, 0.12 * S, (s * 0.55 * S, 0, z - 0.03 * S), HOLE, sides=28, rough=0.9, bevel=0.0)
    return ob


ZT = 1.78                                                                                 # 고리 꼭대기 가운데의 높이 (S = 1)


def _shackle(k, S, long=0.0):
    """굵은 고리 (자물쇠 몸통 가운데가 원점인 자리). 긴 다리 +x 는 long 만큼 더 내려감."""
    P_ = [(0.55 * S, 0, (0.45 - long) * S), (0.55 * S, 0, 0.9 * S), (0.55 * S, 0, 1.23 * S)]
    P_ += [(0.55 * S * math.cos(a), 0, (1.23 + 0.55 * math.sin(a)) * S) for a in [math.pi * i / 14 for i in range(1, 14)]]
    P_ += [(-0.55 * S, 0, 1.23 * S), (-0.55 * S, 0, 0.95 * S), (-0.55 * S, 0, 0.69 * S)]
    _stube(k, P_, 0.15 * S, SHACKLE, n=3, sides=24, rough=0.35)
    k.sphere(0.15 * S, (-0.55 * S, 0, 0.69 * S), SHACKLE, rough=0.35)


def _lock(k, S):
    """잠긴 자물쇠 한 개 (원점 = 몸통 가운데)."""
    _lock_body(k, S)
    _shackle(k, S)


# ================================================================== 문판과 걸린 자물쇠
def _planks(k, x0, x1, z0, z1, n, seed=1, th=0.5):
    """참나무 널 n 장 (앞면 y 0). 사이는 굵은 홈."""
    r = random.Random(seed)
    w = (x1 - x0) / n
    k.box((x1 - x0 - 0.1, 0.2, z1 - z0 - 0.1), ((x0 + x1) / 2, -th + 0.06, (z0 + z1) / 2), OAK_DK, rough=0.9, bevel=0.0)
    for i in range(n):
        x = x0 + w * (i + 0.5)
        k.box((w - 0.09, th, z1 - z0), (x, -th / 2, (z0 + z1) / 2), (OAK, "#92613a", "#835430", "#8f5e38")[i % 4], rough=0.85, bevel=0.07)
        for j in range(2):                                                                # 굵은 나뭇결
            zc, L, xx = z0 + (z1 - z0) * (0.22 + 0.5 * j + r.uniform(-0.1, 0.1)), r.uniform(1.0, 1.6), x + r.uniform(-0.22, 0.22) * w
            zc = max(zc, z0 + L + 0.4)                                                    # 결이 널 아래로 삐져나오지 않게
            _ribbon(k, [(xx + 0.07 * math.sin(0.9 * t), zc + L * (t / 5.0 - 1)) for t in range(11)], 0.13, "#7a4e2c", -0.04, 0.085, seed=i * 7 + j, wob=0.05)


def _band(k, x0, x1, z, h=0.72, tip=0):
    """굵은 무쇠 띠 (뒷면 y 0, 앞면 0.16) 와 징. tip = -1 이면 -x 끝이 잎 모양."""
    _bevel(_prism(k, [(x0, z - h / 2), (x1, z - h / 2), (x1, z + h / 2), (x0, z + h / 2)], 0.2, IRON, "xz", 0.06, rough=0.42), 0.05)
    n = max(2, int((x1 - x0) / 1.5))
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        k.sphere(1.0, (x, 0.16, z), IRON_LT, scale=(0.17, 0.11, 0.17), rough=0.35)


def _door_panel(k, zl, S):
    """자물쇠 뒤의 문판 (폭 6.6, 높이 10.4) + 걸쇠. zl = 자물쇠 몸통 가운데 높이. -> 고리가 걸리는 자리 (y, z)."""
    _planks(k, -3.3, 3.3, 0.0, 10.4, 4, 3)
    zt = zl + ZT * S
    _band(k, -3.26, 3.26, zt + 0.95, 0.8)
    _band(k, -3.26, 3.26, 1.05, 0.8)
    _bevel(_plate(k, 1.5, 1.5, 0.3, IRON, 0, 0.05, zt - 0.1, 0.3, rough=0.42), 0.06)                      # 걸쇠 판 앞면 0.20
    for s in (1, -1):
        k.sphere(1.0, (s * 0.52, 0.2, zt - 0.62), IRON_LT, scale=(0.13, 0.09, 0.13), rough=0.35)
    y = 0.9
    k.torus(0.52, 0.12, (0, 0.72, zt + 0.17), IRON_LT, rot=(0, 90, 0), seg=44, ring=16, rough=0.38)
    return y, zt


def _hung(k, S, zl):
    """문판에 걸린 자물쇠. -> (흔들 pivot, 몸통 pivot). 몸통 pivot 원점 = 긴 다리(+x) 축."""
    y, zt = _door_panel(k, zl, S)
    keep = {}

    def sw(kk):
        _pivot(kk, "sh", (0, 0, -ZT * S), lambda q: _shackle(q, S, 0.72))
        keep["b"] = _pivot(kk, "body", (0.55 * S, 0, -ZT * S), lambda q: _pivot(q, "in", (-0.55 * S, 0, 0), lambda o: _lock_body(o, S)))
    p = _pivot(k, "swing", (0, y, zt), sw)
    return p, keep["b"]


LS, LZ = 1.5, 4.5                                                                          # 클로즈업 자물쇠의 크기와 높이


def wl_lock_big(k):
    """참나무 문판에 걸린 닫힌 자물쇠 (문판 폭 6.6 높이 10.4, 자물쇠 폭 3.3, 몸통 가운데 z 4.5. 원점 = 아래 가운데). 놋쇠에 반짝임이 한 번씩 (48 반복)."""
    _hung(k, LS, LZ)
    _twinkle(k, ((0.85, LZ + 0.75, 0.42), (-0.95, LZ - 0.45, 0.32)), seed=2, y=(1.75, 1.8), cols=("#fff6d8", "#ffe9a8"))


def _pop_keys(sw, body, f0, N, rattle=None):
    """f0 에 고리가 툭 풀려 몸통이 내려앉고 살짝 돌며 흔들림. rattle(f) = 풀리기 전 흔들 각도."""
    x, z = 0.55 * LS, -ZT * LS
    L, Q, W = [], [], []
    for f in range(1, N + 1):
        t = max(0.0, f - f0)
        if t <= 0:
            d, yaw, a = 0.0, 0.0, rattle(f) if rattle else 0.0
        else:
            e = 1 - math.exp(-t / 1.6) * math.cos(1.15 * t)
            d, yaw = 0.62 * LS * min(1.12, e), -20 * (1 - math.exp(-t / 3.5) * math.cos(0.62 * t))
            a = 5.5 * math.exp(-t / 5.5) * math.sin(0.85 * t)
        if f == N and t > 8:
            a = 0.0
        L.append((f, (x, 0, z - d)))
        Q.append((f, (0, 0, yaw)))
        W.append((f, (0, a, 0)))
    _keys(body, "location", L, "LINEAR")
    _keys(body, "rotation_euler", Q, "LINEAR", deg=True)
    _keys(sw, "rotation_euler", W, "LINEAR", deg=True)


def wl_lock_pop(k):
    """자물쇠 고리가 툭 풀리며 살짝 흔들림 (1->18, 뒤로 멈춤. 5 프레임에 툭). 크기와 자리는 wl_lock_big 과 같음."""
    sw, b = _hung(k, LS, LZ)
    _pop_keys(sw, b, 4, 18, lambda f: -1.2 * math.sin(math.pi * (f - 1) / 3.0))


def wl_lock_breeze(k):
    """콧바람 한 줄기에 자물쇠가 달그락거리다 툭 열림 (1->30, 뒤로 멈춤. 바람 1~24, 툭 19). 크기와 자리는 wl_lock_big 과 같음."""
    sw, b = _hung(k, LS, LZ)
    _pop_keys(sw, b, 18, 30, lambda f: 4.2 * _ease((f - 4) / 6.0) * math.sin(1.9 * f))
    for i, (z, s, t0) in enumerate(((LZ + 1.1, 1.0, 1), (LZ + 0.1, 1.2, 4), (LZ - 0.9, 0.85, 7))):                     # 굵은 바람결 (화면 왼쪽 -> 오른쪽)
        def wisp(kk):
            P_ = [(1.7 - 2.7 * u, 0.1 * math.sin(5 * u), 0.16 * math.sin(TAU * u * 0.9)) for u in [j / 16 for j in range(17)]]
            P_ += [(-1.0 - 0.42 * math.sin(a), 0, -0.1 + 0.36 - 0.36 * math.cos(a) * (1 - a / 9)) for a in [0.45 * j for j in range(1, 11)]]
            m = len(P_)
            _stube(kk, P_, [0.03 + 0.1 * math.sin(math.pi * min(1, (j + 0.5) / m)) ** 0.6 for j in range(m)], "#e4f3fb", n=2, sides=12, rough=0.8, emit=0.12)
        p = _pivot(k, "smoke_%d" % i, (3, 2.3, z), wisp)
        L, S = [], []
        for f in range(1, 31):
            t = min(1.0, max(0.0, (f - t0) / 17.0))
            L.append((f, (4.2 - 8.0 * t, 2.3, z + 0.2 * math.sin(5 * t + i))))
            w = s * _ease(t / 0.25) * (1 - _ease((t - 0.7) / 0.3))
            S.append((f, (w if w > 0.06 else 0.0,) * 3))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")


def wl_hinge(k):
    """먼지 하나 없이 기름칠한 무쇠 경첩 (폭 6.6, 높이 10.4, 경첩 가운데 z 5. 화면 왼쪽은 돌기둥, 오른쪽은 참나무 문). 반짝임 48 반복."""
    _planks(k, -3.3, 1.35, 0.0, 10.4, 3, 5)
    r = random.Random(4)
    for i, (z, h) in enumerate(((1.25, 2.4), (3.75, 2.4), (6.3, 2.5), (8.95, 2.6))):                                        # 돌기둥
        k.box((1.75, 0.75, h), (2.45, -0.2, z), (STONE, STONE_LT, "#9b938b", STONE)[i], rough=0.95, bevel=0.16)
    k.box((1.6, 0.4, 10.2), (2.45, -0.3, 5.15), STONE_DK, rough=0.95, bevel=0.0)
    k.box((0.9, 0.3, 10.3), (1.5, -0.42, 5.17), OAK_DK, rough=0.95, bevel=0.0)                                            # 문과 기둥 사이 틈을 막는 판
    z, xb = 5.0, 1.42
    O = _curve([(xb, z + 0.62), (-0.6, z + 0.52), (-1.7, z + 0.36), (-2.0, z + 0.72), (-2.5, z + 0.62), (-3.0, z), (-2.5, z - 0.62), (-2.0, z - 0.72), (-1.7, z - 0.36), (-0.6, z - 0.52), (xb, z - 0.62)], 6)
    _bevel(_prism(k, O, 0.3, IRON, "xz", 0.09, rough=0.25), 0.07)                                                       # 긴 잎 모양 띠 앞면 0.24
    _bevel(_plate(k, 1.35, 2.3, 0.3, IRON, 2.35, 0.27, z, 0.3, rough=0.25), 0.07)                                        # 기둥 쪽 판 앞면 0.42
    for x, y in ((0.35, 0.24), (-0.95, 0.24), (-2.35, 0.24)):
        k.sphere(1.0, (x, y, z), IRON_LT, scale=(0.24, 0.15, 0.24), rough=0.2)
    for s in (1, -1):
        k.sphere(1.0, (2.5, 0.42, z + s * 0.72), IRON_LT, scale=(0.21, 0.13, 0.21), rough=0.2)
    for i, h in enumerate((0.95, 1.0, 0.95)):                                                                          # 마디 셋
        k.cyl(0.36, h - 0.08, (xb, 0.42, z + (1 - i) * 0.98), IRON if i != 1 else "#4b525d", sides=48, rough=0.2, bevel=0.07)
    k.cyl(0.24, 3.1, (xb, 0.42, z), IRON_LT, sides=32, rough=0.2, bevel=0.0)
    for s in (1, -1):
        k.sphere(1.0, (xb, 0.42, z + s * 1.66), IRON_LT, scale=(0.32, 0.32, 0.27), rough=0.2)
    for s, a, b in ((-1, 0.5, 0.95),):                                                                                  # 기름 흐른 자국과 방울
        _pivot(k, "oil", (xb, 0.42, z - 2.1), lambda kk: _drop3(kk, 0.2, "#f0b02e"))
    k.sphere(1.0, (xb + 0.1, 0.74, z + 0.98), "#cfd8e4", scale=(0.07, 0.05, 0.26), rough=0.3, emit=0.15)
    k.sphere(1.0, (xb + 0.1, 0.74, z - 0.98), "#cfd8e4", scale=(0.07, 0.05, 0.22), rough=0.3, emit=0.15)
    _twinkle(k, ((xb - 0.05, z + 1.75, 0.55), (-2.55, z + 0.55, 0.45), (0.3, z + 0.35, 0.36)), seed=5, y=(1.1, 1.15), cols=("#ffffff", "#fff3c4"))


# ================================================================== 빵, 탁자, 글씨판
def _bread(k, R, seed=1, cuts=3, bite=False):
    """둥근 빵 (원점 = 바닥 가운데, 폭 2 R, 높이 약 1.15 R). 위에 도톰한 칼집."""
    def rad(dx, dy, dz):
        q = 1 / math.sqrt(dx * dx + dy * dy + (dz / (0.72 if dz > 0 else 0.45)) ** 2)
        q *= 1 + 0.02 * Y._noise(2 * dx + seed, 2 * dy, 2 * dz)
        if bite:                                                                         # 앞(+y) 위쪽 한 입
            q *= 1 - 0.34 * max(1 / (1 + ((math.sqrt((dx - bx) ** 2 + (dz - bz) ** 2) if dy > 0 else 9) / 0.27) ** 7) for bx, bz in ((-0.30, 0.36), (0.10, 0.46), (0.46, 0.30)))
        return R * q
    c = (0, 0, 0.45 * R)
    ob = _polar(k, rad, CRUST, c, 144, 72, rough=0.75)

    def col(x, y, z):
        zz = (z - c[2]) / R
        q = _ramp([(-0.45, CRUST_LT), (-0.1, "#dd9c4e"), (0.35, CRUST), (0.72, "#bd7432")], zz + 0.03 * Y._noise(3 * x / R, 3 * y / R, seed))
        if bite:
            e = math.sqrt(x * x + y * y + ((z - c[2]) / (0.72 if z > c[2] else 0.45)) ** 2) / R
            w = _ease((0.955 - e) / 0.05)
            q = tuple(a + (b - a) * w for a, b in zip(q, _rgb(CRUMB)))
        return q
    _paint(ob, col, rough=0.75)
    if not bite:
        for i in range(cuts):
            x0 = (i - (cuts - 1) / 2) * 0.5 * R
            P_ = []
            for j in range(11):
                u = -1 + 2 * j / 10
                x, y = x0 + 0.12 * R * u, 0.5 * R * u * (1 - 0.25 * abs(i - (cuts - 1) / 2))
                P_.append((x, y, c[2] + 0.72 * R * math.sqrt(max(0.0, 1 - (x * x + y * y) / (R * R))) - 0.02 * R))
            _stube(k, P_, [0.02 * R + 0.065 * R * math.sin(math.pi * (j + 0.3) / 10.6) for j in range(11)], CRUST_LT, n=2, sides=12, rough=0.8)
    return ob


def wl_table(k):
    """탁자 위 김 나는 둥근 빵 세 개와 수프 그릇 (폭 6, 깊이 3.6, 높이 5.4, 탁자 윗면 z 2.2, 원점 = 바닥 가운데. 김 48 반복)."""
    for i in range(3):
        k.box((6.0, 1.14, 0.34), (0, (i - 1) * 1.18, 2.03), ("#b27a45", WOOD, "#ad7440")[i], rough=0.75, bevel=0.07)
    k.box((5.5, 3.2, 0.3), (0, 0, 1.72), WOOD_DK, rough=0.8, bevel=0.05)
    for s in (1, -1):
        for q in (1, -1):
            k.box((0.5, 0.5, 1.7), (s * 2.35, q * 1.25, 0.85), WOOD_DK, rough=0.8, bevel=0.08)
    _bevel(_prism(k, _oval(0.95, 0.05, 1.95, 1.28, 60), 0.12, "#e9dcc0", "xy", 2.25, rough=0.9), 0.04)                      # 나무 접시 대신 천 (윗면 2.31)
    for x, y, z, R, s in ((1.75, 0.15, 2.3, 0.86, 1), (0.2, 0.2, 2.3, 0.82, 4), (0.98, -0.25, 3.02, 0.84, 7)):
        _pivot(k, "bread", (x, y, z), lambda kk: _bread(kk, R, s), rot=(0, 0, 25 * s))
    x, y = -1.75, 0.25                                                                    # 수프
    _lathe(k, [(0, 2.2), (0.5, 2.2)] + _curve([(0.55, 2.24), (0.85, 2.45), (1.02, 2.8), (1.06, 3.05), (1.0, 3.12), (0.93, 3.05), (0.9, 2.9)], 5) + [(0, 2.9)], "#4f7f9a", center=(x, y, 0), sides=64, rough=0.35)
    k.cyl(0.92, 0.1, (x, y, 2.93), "#f0a647", sides=56, rough=0.3, bevel=0.0)                                              # 윗면 2.98
    for i, (a, q, c) in enumerate(((0.4, 0.45, "#e0662f"), (2.3, 0.5, "#6fae58"), (3.9, 0.42, "#ffe6a6"), (5.3, 0.55, "#e0662f"), (1.4, 0.1, "#6fae58"))):
        k.sphere(1.0, (x + q * math.cos(a), y + q * math.sin(a), 2.98), c, scale=(0.15, 0.13, 0.08), rough=0.4)
    _stube(k, [(x - 0.35, y + 0.35, 3.0), (x - 0.75, y + 0.6, 3.3), (x - 1.25, y + 0.85, 3.75)], [0.08, 0.075, 0.095], WOOD_LT, sides=14, rough=0.7)
    xs = ((1.75, 0.2), (0.2, 0.25), (1.0, -0.1), (-1.75, 0.2))
    _puffs(k, "smoke", [(i * 3 % 8) / 8.0 for i in range(8)], 48, lambda i, q: (xs[i % 4][0] + 0.2 * math.sin(TAU * q + 2 * i), xs[i % 4][1], (4.0 if i % 4 == 2 else 3.25) + 1.5 * q), ("#fbfcfd", "#eceff3"), 0.27)


def wl_writing(k):
    """나무판에 새긴 옛글 (폭 5, 높이 4.4, 두께 0.5, 원점 = 아래 가운데, 뒷면 y -0.25. 벽에 걸면 뒷면을 벽에 맞춤)."""
    O = []
    r = random.Random(8)
    for x, z in _round_rect(5.0, 4.4, 0.4, 5, 0, 2.2):
        O.append((x + r.uniform(-0.03, 0.03), z + r.uniform(-0.03, 0.03)))
    _bevel(_prism(k, O, 0.4, OAK_DK, "xz", -0.05, rough=0.85), 0.08)                                                    # 앞면 0.15
    _bevel(_prism(k, _round_rect(4.6, 4.0, 0.3, 5, 0, 2.2), 0.2, "#c9975c", "xz", 0.12, rough=0.85), 0.04)               # 앞면 0.22
    for z, s in ((3.62, 1), (2.7, 2), (1.72, 3), (0.8, 4)):                                                             # 옅은 결
        _ribbon(k, [(2.1 - 4.2 * t / 10, z - 0.44 + 0.05 * math.sin(t + s)) for t in range(11)], 0.09, "#bb894f", 0.18, 0.08, seed=s, wob=0.1)
    for body, z, w in (("배고프면 먹고,", 3.63, 3.9), ("추우면 자고 가렴.", 2.71, 4.25), ("아무한테도,", 1.73, 3.1), ("말 안 할게.", 0.81, 3.1)):
        T._txt(k, body, (0, 0.27, z), 0.64, "#4a2a18", extrude=0.03)
    for s in (1, -1):
        for z in (0.3, 4.1):
            k.sphere(1.0, (s * 2.2, 0.2, z), IRON, scale=(0.12, 0.1, 0.12), rough=0.4)


# ================================================================== 손, 고치기
def _hand(k, s, skin, sleeve, cuff=None, side=1):
    """손등이 보이는 통통한 손 (손바닥이 -y, 손가락 +z, 팔은 -z 로 5 s, 원점 = 손바닥 가운데). side = 엄지 방향."""
    k.box((0.98 * s, 0.46 * s, 0.92 * s), (0, 0.23 * s, 0), skin, rough=0.7, bevel=0.17 * s)
    for i in range(4):
        x = (-0.36 + 0.24 * i) * s
        L = (0.52, 0.64, 0.62, 0.48)[i if side > 0 else 3 - i] * s
        _stube(k, [(x, 0.24 * s, 0.25 * s), (x * 1.06, 0.24 * s, 0.4 * s + 0.6 * L), (x * 1.1, 0.16 * s, 0.4 * s + L)], [0.135 * s, 0.13 * s, 0.115 * s], skin, sides=16, rough=0.7)
    _stube(k, [(side * 0.38 * s, 0.24 * s, -0.22 * s), (side * 0.66 * s, 0.22 * s, 0.05 * s), (side * 0.74 * s, 0.17 * s, 0.34 * s)], [0.16 * s, 0.15 * s, 0.125 * s], skin, sides=16, rough=0.7)
    k.cyl(0.33 * s, 0.9 * s, (0, 0.26 * s, -0.72 * s), skin, sides=32, rough=0.7, bevel=0.0)
    k.cyl(0.52 * s, 6.2, (0, 0.28 * s, -1.0 * s - 3.1), sleeve, sides=36, rough=0.9, bevel=0.1 * s)
    k.cyl(0.58 * s, 0.42 * s, (0, 0.28 * s, -1.12 * s), cuff or _mixhex(sleeve, "#ffffff", 0.35), sides=36, rough=0.9, bevel=0.1 * s)


def wl_handprints(k):
    """자물쇠를 만졌던 여러 손: 크고 작은 손 다섯이 차례로 닿아 쓰다듬고 사라짐 (1->72, 뒤로 자물쇠만). 크기와 자리는 wl_lock_big 과 같음. 팔이 z 0 아래까지 내려가니 자물쇠 가까이 잡기."""
    _hung(k, LS, LZ)
    H = ((1.28, "#eebd98", "#f4efe6", "#d9d2c4", 24, 1, 1), (1.02, "#f2cdb0", MUSTARD, None, -26, -1, 14), (1.5, "#d99c74", "#6d4a34", "#8a6248", 20, 1, 27), (0.66, "#f6cfae", "#6fa35b", None, -14, -1, 40), (0.95, "#f0c4a0", "#7a2f4f", "#f4ead2", 6, 1, 53))
    for i, (s, skin, sl, cf, tilt, side, t0) in enumerate(H):                                    # 빵집, 할머니, 대장장이, 꼬마, 제비
        c, d = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        p = _pivot(k, "hand_%d" % i, (0, 0, 0), lambda kk: _hand(kk, s, skin, sl, cf, side), rot=(0, tilt, 0))
        y0 = 0.9 + LOCK_T * LS + 0.22
        L, S, Q = [], [], []
        for f in range(1, 73):
            t = (f - t0) / 19.0
            if t <= 0 or t >= 1:
                L.append((f, (-d * 6, y0 + 1.5, LZ - 6)))
                S.append((f, (0, 0, 0)))
                Q.append((f, (0, tilt, 0)))
                continue
            g = _ease(t / 0.34) * (1 - _ease((t - 0.66) / 0.34))                                  # 0 -> 1 -> 0
            wipe = 0.22 * math.sin(TAU * (t - 0.34) / 0.32) if 0.34 < t < 0.66 else 0.0
            b = 5.2 * (1 - g)
            L.append((f, (-d * b + wipe, y0 + 1.3 * (1 - g), LZ - 0.12 - c * b)))
            S.append((f, (min(1.0, _ease(t / 0.08) * _ease((1 - t) / 0.08)),) * 3))
            Q.append((f, (0, tilt + 10 * wipe, 0)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")
        _keys(p, "rotation_euler", Q, "LINEAR", deg=True)


def _hammer(k, s=1.0):
    """작은 망치 (자루 끝이 원점, 머리는 위 z 2.1 s, 때리는 면이 -x)."""
    _stube(k, [(0, 0, 0), (0, 0, 0.7 * s), (0, 0, 1.5 * s), (0, 0, 2.15 * s)], [0.15 * s, 0.13 * s, 0.11 * s, 0.11 * s], WOOD_LT, sides=20, rough=0.6)
    k.sphere(0.15 * s, (0, 0, 0), WOOD_LT, rough=0.6)
    k.cyl(0.155 * s, 0.55 * s, (0, 0, 0.45 * s), RED, sides=24, rough=0.6, bevel=0.04 * s)
    k.box((0.62 * s, 0.42 * s, 0.42 * s), (0, 0, 2.1 * s), IRON, rough=0.35, bevel=0.07 * s)
    k.cyl(0.27 * s, 0.3 * s, (-0.42 * s, 0, 2.1 * s), IRON_LT, rot=(0, 90, 0), sides=32, rough=0.3, bevel=0.05 * s)
    _bevel(_prism(k, [(0.28 * s, 1.92 * s), (0.72 * s, 2.06 * s), (0.72 * s, 2.14 * s), (0.28 * s, 2.28 * s)], 0.36 * s, IRON, "xz", 0.0, rough=0.35), 0.03 * s)


def wl_fix(k):
    """작업대 위 자물쇠 고리를 작은 망치로 톡톡톡, 점점 더 헐거워짐 (1->40, 때리는 때 8 18 28, 뒤로 멈춤. 폭 6.4, 높이 6.6, 작업대 윗면 z 1.4, 원점 = 바닥 가운데)."""
    for i in range(3):
        k.box((6.4, 1.2, 0.4), (0, (i - 1) * 1.24, 1.2), (WOOD, "#b27a45", WOOD)[i], rough=0.75, bevel=0.07)
    k.box((6.0, 3.4, 1.0), (0, 0, 0.5), WOOD_DK, rough=0.8, bevel=0.06)
    S, zl = 1.32, 1.4 + 0.3 + 1.05 * 1.32
    for s in (1, -1):                                                                     # 받침 나무
        _bevel(_prism(k, [(s * 0.35, 1.38), (s * 1.75, 1.38), (s * 1.75, 2.5), (s * 1.42, 2.5)][::s], 1.5, WOOD_LT, "xz", 0.0, rough=0.75), 0.06)
    k.box((1.0, 1.4, 0.3), (0, 0, 1.52), WOOD_LT, rough=0.75, bevel=0.04)
    _pivot(k, "lock", (0, 0, zl), lambda kk: _lock_body(kk, S))
    sh = _pivot(k, "shackle", (0.55 * S, 0, zl), lambda kk: _pivot(kk, "in", (-0.55 * S, 0, 0), lambda q: _shackle(q, S, 0.3)))
    hits = (8, 18, 28)
    L, Q = [], []
    for f in range(1, 41):
        d = sum(0.13 * (1 - math.exp(-(f - h) / 1.2)) for h in hits if f >= h)
        a = sum((3.0 + 2.2 * j) * math.exp(-(f - h) / (2.2 + j)) * math.sin(1.7 * (f - h)) for j, h in enumerate(hits) if f >= h)
        L.append((f, (0.55 * S, 0, zl + d * S)))
        Q.append((f, (0, a if f < 40 else 0.0, -3.5 * sum(1 - math.exp(-(f - h) / 2.0) for h in hits if f >= h))))
    _keys(sh, "location", L, "LINEAR")
    _keys(sh, "rotation_euler", Q, "LINEAR", deg=True)
    top = zl + ZT * S + 0.15 * S
    hm = _pivot(k, "hammer", (-2.75, 0.0, top + 0.68), lambda kk: _pivot(kk, "in", (0, 0, 0), lambda q: _pivot(q, "flip", (0, 0, 0), lambda o: _hammer(o, 1.15), rot=(0, 0, 180)), rot=(0, 90, 0)))      # 자루가 화면 오른쪽, 머리가 +x, 때리는 면 아래로
    K = []
    for f in range(1, 41):
        a = -34.0
        for j, h in enumerate(hits):
            u = f - h
            lo = -4.0 * j
            if -3 <= u <= 0:
                a = -34 + (34 + lo) * ((u + 3) / 3.0) ** 2
            elif 0 < u < 7:
                a = lo - (34 + lo) * _ease(u / 6.5)
        K.append((f, (0, a, 0)))
    _keys(hm, "rotation_euler", K, "LINEAR", deg=True)
    for j, h in enumerate(hits):                                                             # 톡 별
        p = _pivot(k, "spark_%d" % j, (-0.1, 0.75, top + 0.12 + 0.12 * j), lambda kk: _spark_shape(kk, 0.62, "#ffe27a", 0.9), rot=(0, 20 * j, 0))
        S_ = []
        for f in range(1, 41):
            u = f - h
            w = (_ease(u / 1.5 + 0.3) * (1 - _ease((u - 1) / 4.0))) if 0 <= u <= 5 else 0.0
            S_.append((f, (w if w > 0.06 else 0.0,) * 3))
        _keys(p, "scale", S_, "LINEAR")


# ================================================================== 고양이
def _tail(k, seg, P0=48, amp=9.0, r0=0.2, L=0.36, col=CHEESE, tip=CHEESE_LT, bend=10.0):
    """마디가 이어진 통통한 꼬리 (원점에서 -z 로 뉘어 두지 않고 +x 로 자람). 끝으로 갈수록 크게 살랑 (P0 반복)."""
    def one(i, kk):
        rr = r0 * (1 - 0.35 * i / seg)
        c = tip if i >= seg - 2 else (CHEESE_DK if i in (2, 3, 6) else col)
        kk.sphere(rr, (0, 0, 0), c, rough=0.95)
        kk.cyl(rr, L, (L / 2, 0, 0), c, rot=(0, 90, 0), r2=r0 * (1 - 0.35 * (i + 1) / seg), sides=24, rough=0.95, bevel=0.0)
        if i < seg - 1:
            q = _pivot(kk, "t%d" % i, (L, 0, 0), lambda o: one(i + 1, o))
            _cyc(q, "rotation_euler", lambda u: (0, -bend * (1.0 if i < 4 else 1.6) + amp * (0.4 + i / seg) * _sin(u, 1, -0.07 * i), amp * 0.8 * _sin(u, 1, -0.07 * i)), P0, deg=True)
        else:
            kk.sphere(rr * 0.98, (L, 0, 0), c, rough=0.95)
    one(0, k)


def _cat(k, yawn):
    """뚱뚱한 치즈색 고양이가 앉은 모습 (폭 약 2.6, 높이 3.2, 원점 = 바닥)."""
    def stripe(x, y, z):                                                                 # 굵은 줄무늬
        a = math.atan2(x, -y + 0.001)
        w = _ease((math.sin(5.2 * z + 0.5 * math.cos(2 * a)) - 0.45) / 0.25) * _ease((abs(a) < 2.05) * 1.0) if y < 0.55 else 0.0
        b = _ease((y - 0.25 - 0.5 * abs(x)) / 0.22) * _ease((1.75 - z) / 0.3)                       # 하얀 배
        c = tuple(p + (q - p) * w * 0.85 for p, q in zip(_rgb(CHEESE), _rgb(CHEESE_DK)))
        return tuple(p + (q - p) * b for p, q in zip(c, _rgb(CHEESE_LT)))
    body = _pivot(k, "body", (0, 0, 0), lambda kk: _paint(_blob(kk, [(0, -0.12, 0.85, 1.12, 1.0, 0.92), (0, 0.0, 1.35, 0.86, 0.78, 0.75), (0, 0.45, 0.8, 0.8, 0.55, 0.72)], CHEESE, voxel=0.06, smooth=8, rough=0.95), stripe, rough=0.95))
    _cyc(body, "scale", lambda u: (1 + 0.012 * _sin(u), 1 + 0.012 * _sin(u), 1 + 0.01 * _sin(u, 1, 0.5)), 48)
    for s in (1, -1):
        k.sphere(1.0, (s * 0.36, 0.86, 0.2), CHEESE_LT, scale=(0.27, 0.36, 0.2), rough=0.95)                    # 앞발
        k.sphere(1.0, (s * 0.9, 0.42, 0.32), CHEESE, scale=(0.36, 0.56, 0.34), rough=0.95)
        k.sphere(1.0, (s * 0.98, 0.86, 0.15), CHEESE_LT, scale=(0.24, 0.27, 0.15), rough=0.95)
    keep = {}

    def head(kk):
        def fur(x, y, z):
            w = _ease((math.sin(9.5 * x + 1.57) - 0.35) / 0.3) * _ease((z - 0.34) / 0.12) * _ease((0.42 - abs(x)) / 0.08)
            m = _ease((0.44 - math.hypot(x, 1.25 * (z + 0.2))) / 0.1) * (y > 0.2)
            c = tuple(p + (q - p) * w for p, q in zip(_rgb(CHEESE), _rgb(CHEESE_DK)))
            return tuple(p + (q - p) * m for p, q in zip(c, _rgb(CHEESE_LT)))
        _paint(_blob(kk, [(0, 0, 0, 0.92, 0.74, 0.72), (0.38, 0.22, -0.18, 0.48, 0.48, 0.4), (-0.38, 0.22, -0.18, 0.48, 0.48, 0.4)], CHEESE, voxel=0.05, smooth=8, rough=0.95), fur, rough=0.95)
        for s in (1, -1):
            _pivot(kk, "ear", (s * 0.54, -0.04, 0.5), lambda q: (_bevel(_prism(q, [(-0.3, 0), (0.3, 0), (0.06, 0.52), (-0.06, 0.52)], 0.2, CHEESE_DK, "xz", 0, rough=0.95), 0.08), _bevel(_prism(q, [(-0.16, 0.06), (0.16, 0.06), (0.0, 0.36)], 0.12, "#f3a9a0", "xz", 0.09, rough=0.95), 0.03)), rot=(0, s * 20, 0))
            keep["o%d" % s] = _pivot(kk, "eye", (s * 0.35, 0.665, 0.12), lambda q: (q.sphere(1.0, (0, 0, 0), "#2a2320", scale=(0.125, 0.07, 0.15), rough=0.15), q.sphere(1.0, (0.035, 0.06, 0.06), WHITE, scale=(0.042, 0.02, 0.05), rough=0.3, emit=0.2)))
            keep["c%d" % s] = _pivot(kk, "shut", (s * 0.35, 0.70, 0.1), lambda q: _stube(q, [(-0.17, -0.05, -0.03), (-0.08, 0.0, 0.05), (0.08, 0.0, 0.05), (0.17, -0.05, -0.03)], 0.035, "#2a2320", sides=12, rough=0.6))
            for j in range(2):                                                            # 굵은 수염
                _stube(kk, [(s * 0.62, 0.52, -0.16 - 0.13 * j), (s * 0.95, 0.56, -0.12 - 0.17 * j), (s * 1.2, 0.5, -0.12 - 0.24 * j)], [0.032, 0.028, 0.018], "#fff6e6", sides=10, rough=0.8)
        kk.sphere(1.0, (0, 0.75, -0.06), "#e2756e", scale=(0.1, 0.07, 0.07), rough=0.4)
        if yawn:
            def mouth(q):
                q.sphere(1.0, (0, 0, 0), "#7a2430", scale=(0.27, 0.1, 0.33), rough=0.7)
                q.sphere(1.0, (0, 0.045, -0.13), "#f08a8f", scale=(0.17, 0.08, 0.16), rough=0.6)
                for s in (1, -1):
                    q.cyl(0.042, 0.09, (s * 0.14, 0.07, 0.23), WHITE, r2=0.01, rot=(180, 0, 0), sides=16, rough=0.4, bevel=0.0)
            keep["m"] = _pivot(kk, "mouth", (0, 0.71, -0.36), mouth)
        for s in (1, -1):
            _stube(kk, [(0, 0.735, -0.14), (s * 0.08, 0.73, -0.22), (s * 0.2, 0.69, -0.2)], 0.026, "#7a4a30", sides=10, rough=0.7)
    h = _pivot(k, "head", (0, 0.28, 2.2), head)
    _pivot(k, "tail", (0.55, -0.72, 0.28), lambda kk: _tail(kk, 10, L=0.25, bend=7.0), rot=(0, 0, 18))
    return h, keep


def wl_cat(k):
    """뚱뚱한 치즈색 고양이가 앉아서 크게 하품 (1->36, 뒤로 앉은 모습. 꼬리는 48 반복. 폭 약 3.6(꼬리까지), 높이 3.3, 원점 = 바닥). 입이 가장 큰 때 14~22."""
    h, m = _cat(k, True)
    H, M, E, C = [], [], [], []
    for f in range(1, 37):
        g = _ease((f - 4) / 10.0) * (1 - _ease((f - 22) / 9.0))
        H.append((f, (18 * g + 1.0 * math.sin(f * 1.1) * g, 0, 3 * g)))
        w = g if g > 0.05 else 0.0
        M.append((f, (0.75 * w + 0.25 * w * w, w, w)))
        E.append((f, (1, 1, 1.0) if g < 0.3 else (0, 0, 0)))
        C.append((f, (0, 0, 0) if g < 0.3 else (1, 1, 1)))
    _keys(h, "rotation_euler", H, "LINEAR", deg=True)
    _keys(m["m"], "scale", M, "LINEAR")
    for s in (1, -1):
        _keys(m["o%d" % s], "scale", E, "CONSTANT")
        _keys(m["c%d" % s], "scale", C, "CONSTANT")


def wl_cat_sit(k):
    """앉아서 꼬리를 살랑거리는 고양이 (48 반복, 한 번 눈을 깜빡. 크기는 wl_cat 과 같음)."""
    h, m = _cat(k, False)
    _cyc(h, "rotation_euler", lambda u: (1.5 * _sin(u), 4 * _sin(u, 1, 0.2), 0), 48, deg=True)
    for s in (1, -1):
        B = [(f, 30 <= f <= 33) for f in range(1, 50)]
        _keys(m["o%d" % s], "scale", [(f, (0, 0, 0) if b else (1, 1, 1)) for f, b in B], "CONSTANT", cyc=True)
        _keys(m["c%d" % s], "scale", [(f, (1, 1, 1) if b else (0, 0, 0)) for f, b in B], "CONSTANT", cyc=True)


# ================================================================== 상상 함정
def _arrow(k):
    """통통한 화살 (촉 끝이 원점, 자루가 +x 로 2.6)."""
    _lathe_x(k)
    k.cyl(0.13, 2.0, (1.45, 0, 0), WOOD_LT, rot=(0, 90, 0), sides=20, rough=0.7, bevel=0.0)
    for i in range(3):
        a = TAU * i / 3 + math.pi / 2
        _pivot(k, "fin", (0, 0, 0), lambda kk: _bevel(_prism(kk, [(1.85, 0.05), (2.1, 0.4), (2.62, 0.4), (2.42, 0.05)], 0.09, RED if i else "#fff0d2", "xz", 0.0, rough=0.8), 0.025), rot=(math.degrees(a) - 90, 0, 0))
    k.sphere(0.17, (2.46, 0, 0), RED, rough=0.7)


def _lathe_x(k):
    """화살촉 (끝이 원점, +x 로 넓어짐)."""
    _pivot(k, "tip", (0, 0, 0), lambda kk: _lathe(kk, [(0, 0), (0.05, 0.03), (0.3, 0.5), (0.27, 0.58), (0.0, 0.56)], IRON_LT, sides=32, rough=0.35), rot=(0, 90, 0))


def wl_trap_arrows(k):
    """상상 장면: 통통한 화살 여섯 개가 화면 왼쪽 위에서 날아와 바닥에 차례로 꽂힘 (1->30, 뒤로 꽂힌 채. 꽂히는 때 8 11 14 17 20 23. 폭 9.5, 높이 약 2.4, 원점 = 바닥 가운데). 가운데 x -1..1 은 비움."""
    P_ = ((3.6, 0.7), (-1.9, 1.5), (2.2, 1.7), (-3.7, 0.5), (1.6, -0.9), (-2.8, -0.7))
    for i, (x, y) in enumerate(P_):
        el, t1 = 40 + 5 * (i % 3), 8 + 3 * i
        p = _pivot(k, "arrow_%d" % i, (x, y, 0), _arrow, scale=1.2)
        d = (math.cos(math.radians(el)), math.sin(math.radians(el)))
        L, Q, S = [], [], []
        for f in range(1, 31):
            u = f - t1
            b = 1.75 * max(0, -u)
            L.append((f, (x + d[0] * b, y, -0.28 + d[1] * b)))
            w = 9 * math.exp(-u / 2.6) * math.sin(2.1 * u) if u > 0 else 0.0
            Q.append((f, (0, -el + (w if f < 30 else 0.0), 0)))
            S.append((f, (1.2,) * 3 if u >= -7 else (0, 0, 0)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "rotation_euler", Q, "LINEAR", deg=True)
        _keys(p, "scale", S, "LINEAR")
        q = _pivot(k, "puff_%d" % i, (x, y, 0.05), lambda kk: [kk.sphere(1.0, (0.34 * math.cos(a), 0.3 * math.sin(a), 0.05), "#d9cbb8", scale=(0.24, 0.22, 0.16), rough=1.0) for a in [TAU * j / 6 for j in range(6)]])
        K = []
        for f in range(1, 31):
            u = f - t1
            w = _ease((u + 1) / 2.0) * (1 - _ease((u - 1.5) / 4.0)) * (1 + 0.12 * u) if -1 < u < 6 else 0.0
            K.append((f, (w if w > 0.08 else 0.0,) * 3))
        _keys(q, "scale", K, "LINEAR")


def wl_trap_fire(k):
    """상상 장면: 바닥 구멍 셋에서 통통한 불기둥이 번갈아 솟음 (x 3.2 0 -3.2, 높이 4.6 까지, 48 반복, 그림자 없음). 원점 = 바닥 가운데."""
    for i, x in enumerate((3.2, 0.0, -3.2)):
        k.torus(0.86, 0.17, (x, 0, 0.08), IRON, seg=48, ring=14, rough=0.5)
        k.cyl(0.84, 0.1, (x, 0, 0.03), "#5a1f12", sides=48, rough=0.8, bevel=0.0, emit=0.2)
        p = _pivot(k, "fire_%d" % i, (x, 0, 0.09), lambda kk: Y._flame(kk, 0.82, 4.4, 0.7))
        c = _pivot(k, "fire_in_%d" % i, (x, 0.5, 0.09), lambda kk: Y._flame(kk, 0.42, 2.4, 0.85))
        S, S2 = [], []
        for j in range(25):
            u = ((j % 24) / 24.0 + i / 3.0) % 1.0
            g = _ease(u / 0.22) * (1 - _ease((u - 0.55) / 0.3))
            h = (0.05 + 0.95 * g) * (1 + 0.06 * math.sin(TAU * 4 * u) * g)
            w = (0.35 + 0.65 * _ease(g * 1.4)) * (1 + 0.05 * math.sin(TAU * 3 * u + 1) * g)
            S.append((1 + 2 * j, (w, w, h)))
            S2.append((1 + 2 * j, (w, w, h * (1 - 0.1 * math.sin(TAU * 4 * u) * g))))
        _keys(p, "scale", S, "LINEAR", cyc=True)
        _keys(c, "scale", S2, "LINEAR", cyc=True)


# ================================================================== 바구니, 장작, 양말, 등불
def _basket(k, s=1.0, rise=1.0):
    """천 덮인 빵 바구니 (폭 1.9 s, 높이 1.7 s, 원점 = 바닥)."""
    W1, W2 = "#c08a4c", "#9c6a35"
    _lathe(k, [(0, 0.02 * s), (0.62 * s, 0.02 * s), (0.7 * s, 0.1 * s), (0.86 * s, 0.7 * s), (0.78 * s, 0.7 * s), (0.6 * s, 0.2 * s), (0, 0.2 * s)], W1, sides=56, rough=0.9)
    for i, z in enumerate((0.12, 0.3, 0.48)):                                                # 굵게 엮은 테
        R = (0.7 + 0.16 * (z - 0.1) / 0.6) * s
        for j in range(14):
            a = TAU * (j + 0.5 * (i % 2)) / 14
            _pivot(k, "w", (R * math.cos(a), R * math.sin(a), z * s), lambda kk: kk.sphere(1.0, (0, 0, 0), W2 if (i + j) % 2 else "#d29d5c", scale=(0.075 * s, 0.185 * s, 0.1 * s), rough=0.9), rot=(0, 0, math.degrees(a)))
    k.torus(0.84 * s, 0.09 * s, (0, 0, 0.7 * s), W2, seg=56, ring=14, rough=0.9)
    for x, y, r, q in ((0.36, 0.1, 0.42, 1), (-0.36, 0.08, 0.42, 5), (0.0, -0.3, 0.4, 8)):
        _pivot(k, "bread", (x * s, y * s, 0.56 * s), lambda kk: _bread(kk, r * s, q), rot=(0, 0, 30 * q))
    n, m = 72, 44                                                                       # 덮은 천 (네모난 한 장, 둘레 모두 테 너머로 늘어짐)
    V, F = [], []
    for d in (0.0, 0.05 * s):
        for j in range(m + 1):
            u = j / m
            for i in range(n):
                a = TAU * i / n
                e = _ease((u - 0.84) / 0.16)
                r = (1.04 * u + 0.05 * e) * (1 + 0.03 * math.sin(8 * a + 0.6) * u ** 3)
                z = 1.16 - 0.22 * u * u - (0.36 + 0.10 * math.cos(4 * (a - math.pi / 4))) * e ** 1.4 + 0.03 * math.sin(8 * a + 1.6) * u * u
                x, y = r * math.cos(a), r * math.sin(a)
                z += sum(0.13 * math.exp(-((x - bx) ** 2 + (y - by) ** 2) / 0.05) for bx, by in ((0.36, 0.14), (-0.36, 0.12), (0.0, -0.32)))      # 빵 위로 봉긋
                V.append((x * s, (y + 0.02) * s, z * s - d))
    o = (m + 1) * n
    for b in (0, o):
        F += [(b + j * n + i, b + j * n + (i + 1) % n, b + (j + 1) * n + (i + 1) % n, b + (j + 1) * n + i) for j in range(m) for i in range(n)]
    F += [(m * n + i, m * n + (i + 1) % n, o + m * n + (i + 1) % n, o + m * n + i) for i in range(n)]
    ob = _mesh(k, V, F, "#efe1c6", 0.9)
    _paint(ob, lambda x, y, z: _ramp([(0.0, "#efe1c6"), (0.68, "#efe1c6"), (0.70, "#d9584a"), (0.82, "#d9584a"), (0.84, "#efe1c6")], math.hypot(x, y - 0.02 * s) / s), rough=0.9)
    P_ = [(0.86 * s * math.cos(a), -0.02 * s, (0.7 + rise * math.sin(a)) * s) for a in [math.pi * i / 16 for i in range(17)]]
    _stube(k, P_, 0.075 * s, W2, sides=16, rough=0.9)


def wl_basket(k):
    """천 덮인 빵 바구니 (폭 1.95, 높이 1.8, 원점 = 바닥)."""
    _basket(k, 1.0)


def _log(k, L, r, seed=1):
    """장작 하나 (가운데 원점, 길이 방향 x)."""
    k.cyl(r, L, (0, 0, 0), ("#7b5233", "#87603c", "#6f4a2e")[seed % 3], rot=(0, 90, 0), sides=28, rough=0.95, bevel=0.03)
    for s in (1, -1):
        k.cyl(r * 0.84, 0.06, (s * (L / 2 + 0.01), 0, 0), "#e2b980", rot=(0, 90, 0), sides=28, rough=0.9, bevel=0.0)
        k.cyl(r * 0.45, 0.06, (s * (L / 2 + 0.05), 0, 0), "#c9955c", rot=(0, 90, 0), sides=24, rough=0.9, bevel=0.0)


def _logs(k, s=1.0):
    """밧줄로 묶은 장작 여섯 개 (폭 2.1 s, 높이 1.2 s, 원점 = 바닥)."""
    r = 0.235
    for i, (y, z) in enumerate(((-0.47, 0.235), (0.0, 0.235), (0.47, 0.235), (-0.235, 0.64), (0.235, 0.64), (0.0, 1.045))):
        _pivot(k, "log", ((0.05 if i % 2 else -0.05) * s, y * s, z * s), lambda kk: _log(kk, (2.0 - 0.12 * (i % 3)) * s, r * s, i), rot=(0, 0, 1.5 * (-1) ** i))
    for x in (0.5, -0.5):                                                                # 굵은 밧줄
        O = [(-0.72, 0.1), (-0.72, 0.36), (-0.48, 0.78), (-0.2, 1.24), (0.2, 1.24), (0.48, 0.78), (0.72, 0.36), (0.72, 0.1), (0.5, -0.0 + 0.045), (-0.5, 0.045)]
        _stube(k, [(x * s, y * s, z * s) for y, z in O + [O[0]]], 0.055 * s, STRAW, n=5, sides=12, rough=0.95)
    k.sphere(1.0, (0.5 * s, 0.0, 1.31 * s), STRAW, scale=(0.13 * s, 0.17 * s, 0.1 * s), rough=0.95)
    k.sphere(1.0, (-0.5 * s, 0.0, 1.31 * s), STRAW, scale=(0.13 * s, 0.17 * s, 0.1 * s), rough=0.95)


def wl_logs(k):
    """장작 묶음 (폭 2.1, 깊이 1.5, 높이 1.4, 원점 = 바닥)."""
    _logs(k, 1.0)


def _sock(k, s, col, band):
    """작은 털양말 한 짝 (뒤꿈치가 원점 위, 발끝 +y, 높이 1.05 s)."""
    ob = _blob(k, [(0, 0, 0.62 * s, 0.24 * s, 0.24 * s, 0.4 * s), (0, 0.02 * s, 0.28 * s, 0.26 * s, 0.3 * s, 0.27 * s), (0, 0.36 * s, 0.22 * s, 0.25 * s, 0.36 * s, 0.21 * s)], col, voxel=0.035 * s, smooth=5, rough=1.0)
    _paint(ob, lambda x, y, z: _ramp([(0.0, band), (0.5, band), (0.56, col), (1.0, col)], (0.72 * s - y) / (0.36 * s) if y > 0.3 * s else 1.0), rough=1.0)
    k.cyl(0.29 * s, 0.24 * s, (0, 0, 0.98 * s), band, sides=36, rough=1.0, bevel=0.08 * s)
    k.cyl(0.2 * s, 0.04 * s, (0, 0, 1.12 * s), "#7c4a3a", sides=28, rough=1.0, bevel=0.0)


def wl_socks(k):
    """바구니 옆 작은 털양말 한 켤레 (폭 1.5, 높이 1.1, 원점 = 바닥)."""
    _pivot(k, "sock", (0.36, 0, 0), lambda kk: _sock(kk, 0.95, "#4e8296", "#f6e3bd"), rot=(0, 0, -8))
    _pivot(k, "sock", (-0.36, -0.06, 0), lambda kk: _sock(kk, 0.95, "#4e8296", "#f6e3bd"), rot=(0, 0, 14))


def _lantern(k, s=1.0, lit=0.55):
    """등불 (원점 = 바닥 가운데, 높이 약 1.75 s + 고리). 불투명한 노란 빛 통."""
    k.cyl(0.5 * s, 0.16 * s, (0, 0, 0.08 * s), IRON, sides=40, rough=0.45, bevel=0.05 * s)
    k.cyl(0.36 * s, 0.86 * s, (0, 0, 0.58 * s), "#ffb93e", sides=40, rough=0.5, emit=lit, bevel=0.0)
    f = _pivot(k, "fire", (0, 0.33 * s, 0.22 * s), lambda kk: kk.sphere(1.0, (0, 0, 0.3 * s), "#ffeeb0", scale=(0.15 * s, 0.06 * s, 0.27 * s), rough=0.5, emit=0.8))
    _cyc(f, "scale", lambda u: (1 + 0.06 * _sin(u, 3), 1, 1 + 0.09 * _sin(u, 2, 0.2)), 48)
    for i in range(4):
        a = math.pi / 4 + math.pi / 2 * i
        k.cyl(0.05 * s, 0.9 * s, (0.43 * s * math.cos(a), 0.43 * s * math.sin(a), 0.58 * s), IRON, sides=14, rough=0.45, bevel=0.0)
    k.cyl(0.54 * s, 0.12 * s, (0, 0, 1.05 * s), IRON, sides=40, rough=0.45, bevel=0.04 * s)
    k.cyl(0.5 * s, 0.36 * s, (0, 0, 1.28 * s), IRON, r2=0.16 * s, sides=40, rough=0.45, bevel=0.04 * s)
    k.sphere(0.13 * s, (0, 0, 1.5 * s), IRON_LT, rough=0.4)
    k.torus(0.2 * s, 0.05 * s, (0, 0, 1.72 * s), IRON_LT, rot=(90, 0, 0), seg=32, ring=12, rough=0.4)


def wl_lantern_st(k):
    """세워 두는 등불 (기둥에 걸린 등, 폭 1.9, 높이 5.4, 원점 = 기둥 바닥. 등은 화면 오른쪽(-x)에 걸림, 불꽃 48 반복)."""
    k.cyl(0.55, 0.3, (0, 0, 0.15), STONE, sides=40, rough=0.95, bevel=0.08)
    k.cyl(0.38, 0.24, (0, 0, 0.4), STONE_DK, sides=36, rough=0.95, bevel=0.06)
    _stube(k, [(0, 0, 0.4), (0, 0, 2.5), (0, 0, 4.5), (-0.12, 0, 5.05), (-0.5, 0, 5.3), (-0.9, 0, 5.1), (-0.98, 0, 4.8)], [0.13, 0.12, 0.11, 0.1, 0.095, 0.09, 0.085], IRON, sides=20, rough=0.45)
    k.sphere(0.12, (-0.98, 0, 4.74), IRON_LT, rough=0.4)
    p = _pivot(k, "hang", (-0.98, 0, 4.66), lambda kk: _pivot(kk, "l", (0, 0, -1.83 * 0.95), lambda q: _lantern(q, 0.95)))
    _cyc(p, "rotation_euler", lambda u: (0, 2.2 * _sin(u), 0), 48, deg=True)


# ================================================================== 땀, 눈, 별, 불탄 터, 발자국
def wl_sweat(k):
    """머리 양옆으로 튀는 만화 땀방울 (폭 약 3.4, 높이 1.8, 48 반복, 원점 = 머리 가운데. 머리 반지름 0.9 바깥에서만 보임, 앞쪽 y 0.4)."""
    for i in range(8):
        s = 1 if i % 2 else -1
        el, ph, R = (18, 18, 58, 50, 36, 74, 4, 32)[i], ((i * 3) % 8) / 8.0, 0.13 + 0.03 * (i % 3)
        d = (s * math.cos(math.radians(el)), math.sin(math.radians(el)))
        p = _pivot(k, "drop_%d" % i, (0, 0.4, 0), lambda kk: _drop3(kk, R, "#6cc9f2"))
        L, S, Q, U = [], [], [], []
        for f in range(1, 50):
            u = ((f - 1) % 48 / 24.0 + ph) % 1.0
            U.append(u)
            q = 0.95 + 0.85 * (1 - (1 - u) ** 2)
            z = d[1] * q - 0.5 * u * u
            L.append((f, (d[0] * q, 0.4, z)))
            w = _ease(u / 0.18) * (1 - _ease((u - 0.68) / 0.3))
            S.append((f, (w if w > 0.08 else 0.0,) * 3))
            vx, vz = d[0] * 1.7 * (1 - u), d[1] * 1.7 * (1 - u) - 1.0 * u                              # 뾰족한 끝이 지나온 쪽
            Q.append((f, (0, math.degrees(math.atan2(-vx, -vz)), 0)))
        for j in range(1, len(Q)):
            a, b = Q[j - 1][1][1], Q[j][1][1]
            while b - a > 180:
                b -= 360
            while b - a < -180:
                b += 360
            Q[j] = (Q[j][0], (0, b, 0))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", _nojump(S, U), "LINEAR", cyc=True)
        _keys(p, "rotation_euler", Q, "LINEAR", cyc=True, deg=True)


def wl_snowfall(k):
    """큰 눈송이 24개가 천천히 내림 (x -7..7, y -2..2, z 0.3..11, 48 반복)."""
    r = random.Random(34)
    X = [-6.7 + 13.4 * ((i * 7 % 24) + r.uniform(0.1, 0.9)) / 24 for i in range(24)]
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


def wl_spark(k):
    """따뜻한 금빛 반짝 별 10개 (폭 10, 높이 8.5, 48 반복, 가운데는 비움). 원점 = 아래 가운데."""
    pos = ((4.2, 1.1, 1.0), (2.7, 2.7, 0.85), (4.7, 4.2, 1.1), (2.6, 6.2, 0.9), (4.0, 7.8, 1.0), (-4.5, 1.5, 1.05), (-2.6, 3.3, 0.85), (-4.4, 5.2, 1.15), (-2.5, 6.9, 0.9), (-4.1, 8.0, 0.85))
    _twinkle(k, pos, seed=21, y=(-0.8, 0.8), cols=("#fff0b0", "#ffd98a"))


def wl_burnt(k):
    """불탄 작은 가게 터 (폭 7, 깊이 4.6, 높이 5.2, 원점 = 바닥 가운데, 사람 없음). 돌 화덕만 남고 그을린 기둥과 무너진 들보, 옅은 연기 48 반복."""
    C1, C2, C3 = "#3a322e", "#2b2523", "#4a403a"
    _bevel(_prism(k, _oval(0, 0, 3.6, 2.35, 72, 0.05, 4), 0.1, "#6d6058", "xy", 0.03, rough=1.0), 0.04)                    # 재 바닥 윗면 0.08
    _bevel(_prism(k, _oval(0.3, 0.2, 2.5, 1.5, 60, 0.07, 9), 0.08, "#574c46", "xy", 0.10, rough=1.0), 0.03)                # 윗면 0.14
    r = random.Random(6)
    for i in range(6):                                                                    # 낮은 돌 벽
        x = -2.95 + 1.18 * i
        k.box((1.12, 0.62, (0.95, 1.3, 0.75, 0.7, 1.25, 1.0)[i]), (x, -1.75, (0.95, 1.3, 0.75, 0.7, 1.25, 1.0)[i] / 2), (STONE_DK, "#746c65", "#8a817a")[i % 3], rough=0.98, bevel=0.12)
    k.box((1.9, 1.5, 1.7), (1.75, -0.75, 0.85), "#8c827a", rough=0.98, bevel=0.14)                                         # 빵 굽던 화덕
    k.box((1.2, 1.0, 2.5), (1.75, -0.95, 2.8), "#7a716a", rough=0.98, bevel=0.14)
    k.box((1.45, 1.2, 0.32), (1.75, -0.95, 4.15), "#6a625c", rough=0.98, bevel=0.08)
    _bevel(_prism(k, [(1.25, 0.3), (2.25, 0.3)] + [(1.75 + 0.5 * math.cos(a), 0.8 + 0.42 * math.sin(a)) for a in [math.pi * j / 10 for j in range(11)]], 0.2, C2, "xz", 0.02, rough=1.0), 0.03)
    for x, y, h, t in ((-2.8, -1.35, 3.9, 5), (-0.7, -1.4, 2.7, -7), (2.95, 0.75, 2.2, 9), (-2.9, 1.0, 1.5, -6)):                    # 그을린 기둥 (끝이 뾰족하게 탐)
        _pivot(k, "post", (x, y, 0), lambda kk: (kk.box((0.42, 0.42, h), (0, 0, h / 2), C1, rough=1.0, bevel=0.07), kk.cyl(0.24, 0.5, (0, 0, h + 0.2), C2, r2=0.05, sides=12, rough=1.0, bevel=0.0)), rot=(0, t, 0))
    for a, b in (((-3.0, 0.9, 0.35), (0.6, 0.3, 0.55)), ((-2.6, -1.1, 3.2), (0.2, 0.9, 0.3)), ((0.2, 1.4, 0.3), (2.7, 0.7, 0.42))):         # 무너진 들보
        _stube(k, [a, tuple((p + q) / 2 for p, q in zip(a, b)), b], [0.21, 0.23, 0.17], C3, sides=10, rough=1.0)
    for i in range(7):                                                                    # 숯 덩이
        a = 2.4 * i
        k.sphere(1.0, (1.9 * math.cos(a) - 0.4, 0.95 + 0.75 * math.sin(a), 0.2), C2 if i % 2 else C1, scale=(0.26, 0.22, 0.17), rough=1.0)
    _puffs(k, "smoke", [i / 7.0 for i in range(7)], 48, lambda i, q: ((-1.2 if i % 2 else 0.4) + 0.3 * math.sin(TAU * q + i) + 0.4 * q, 0.4, 0.4 + 3.6 * q), ("#8f8984", "#a39d98", "#7f7974"), 0.42)


def wl_steps(k):
    """눈 위 발자국 한 줄 (폭 1.5, 길이 10: y -5..5, 열두 자국, 앞(+y)으로 걸어온 방향. 원점 = 가운데, z 0 눈밭 위. 두께 0.05)."""
    for i in range(12):
        s, y = (1 if i % 2 else -1), -4.6 + 0.84 * i
        def foot(kk):
            O = _curve([(0.0, 0.42), (0.2, 0.33), (0.23, 0.1), (0.16, -0.1), (0.17, -0.3), (0.0, -0.42), (-0.17, -0.3), (-0.16, -0.1), (-0.23, 0.1), (-0.2, 0.33), (0.0, 0.42)], 4)[:-1]
            _bevel(_prism(kk, [(x * 1.28, z * 1.2) for x, z in O], 0.05, "#dcebf8", "xy", 0.0, rough=0.95), 0.02)                # 눌린 가장자리 윗면 0.025
            _prism(kk, O, 0.05, "#9dbcdc", "xy", 0.045, rough=0.95)                                                    # 자국 윗면 0.07
        _pivot(k, "foot", (s * 0.42 + 0.05 * math.sin(2.3 * i), y, 0.0), foot, rot=(0, 0, -s * 7), scale=1.0)


# ================================================================== 손 소품
def wl_bread(k):
    """둥근 빵 (손 소품, 폭 1.3, 원점 = 바닥)."""
    _bread(k, 0.65, 2)


def wl_bread_bit(k):
    """한 입 먹은 둥근 빵 (손 소품, 폭 1.3, 먹은 자리가 앞(+y) 위)."""
    _bread(k, 0.65, 2, bite=True)


def wl_basket_h(k):
    """천 덮인 빵 바구니 (손 소품, 손잡이를 쥠: 원점 = 손잡이 꼭대기, 바구니는 아래로 1.85. 주먹에 닿지 않게 손잡이가 wl_basket 보다 높음)."""
    _pivot(k, "b", (0, 0, -2.10 * 0.88), lambda kk: _basket(kk, 0.88, 1.4))


def wl_logs_h(k):
    """장작 묶음 (손 소품, 두 팔로 안음, 폭 2.1, 원점 = 바닥)."""
    _logs(k, 1.0)


def wl_key(k):
    """커다란 놋쇠 열쇠 (손 소품, 길이 2.3, 원점 = 고리 바로 위 자루, 이가 위)."""
    for a, b, c, d in ((0.0, -0.62, 0.36, 0.1),):
        k.torus(c, d, (0, 0, b), BRASS, rot=(90, 0, 0), seg=44, ring=16, rough=0.3)
    k.cyl(0.1, 1.75, (0, 0, 0.65), BRASS, sides=24, rough=0.3, bevel=0.0)
    k.sphere(0.1, (0, 0, 1.52), BRASS, rough=0.3)
    k.cyl(0.17, 0.14, (0, 0, -0.2), BRASS_DK, sides=28, rough=0.35, bevel=0.04)
    k.cyl(0.17, 0.12, (0, 0, 0.75), BRASS_DK, sides=28, rough=0.35, bevel=0.04)
    _bevel(_prism(k, [(-0.05, 0.92), (-0.55, 0.92), (-0.55, 1.12), (-0.36, 1.12), (-0.36, 1.22), (-0.55, 1.22), (-0.55, 1.44), (-0.05, 1.44)], 0.17, BRASS, "xz", 0.0, rough=0.3), 0.035)


def wl_hammer(k):
    """작은 망치 (손 소품, 길이 1.9, 원점 = 자루 끝, 때리는 면이 앞(+y))."""
    _pivot(k, "h", (0, 0, 0), lambda kk: _hammer(kk, 0.78), rot=(0, 0, -90))


def wl_lantern(k):
    """손등불 (손 소품, 고리를 쥠: 원점 = 고리, 등은 아래로 1.7, 폭 1, 불꽃 48 반복)."""
    _pivot(k, "l", (0, 0, -1.74 * 0.95), lambda kk: _lantern(kk, 0.95))


def wl_lock_h(k):
    """자물쇠 (손 소품, 폭 1.35, 높이 1.85, 원점 = 몸통 아래)."""
    _pivot(k, "l", (0, 0, 0.67), lambda kk: _lock(kk, 0.62))


# ------------------------------------------------------------------ 목록
NAMES = ("wl_lock_big wl_lock_pop wl_lock_breeze wl_hinge wl_table wl_writing wl_handprints wl_fix "
         "wl_cat wl_cat_sit wl_trap_arrows wl_trap_fire wl_basket wl_logs wl_socks wl_sweat wl_snowfall wl_spark wl_lantern_st wl_burnt wl_steps "
         "wl_bread wl_bread_bit wl_basket_h wl_logs_h wl_key wl_hammer wl_lantern wl_lock_h").split()
_NOSHADOW = set()
_NS_PART = ("smoke", "spark_", "flake", "drop_", "fire")                 # 김·별·눈송이·땀방울·불꽃은 그림자를 안 만듦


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
    "wl_lock_big": dict(size=(6.6, 2.4, 10.4)), "wl_lock_pop": dict(size=(6.6, 2.4, 10.4)), "wl_lock_breeze": dict(size=(6.6, 2.9, 10.4)), "wl_hinge": dict(size=(6.6, 1.9, 10.4)),
    "wl_table": dict(size=(6.0, 3.6, 5.4)), "wl_writing": dict(size=(5.0, 0.6, 4.4)), "wl_handprints": dict(size=(6.6, 4.0, 10.4)), "wl_fix": dict(size=(6.4, 3.8, 6.6)),
    "wl_cat": dict(size=(3.6, 2.6, 3.4)), "wl_cat_sit": dict(size=(3.6, 2.6, 3.4)), "wl_trap_arrows": dict(size=(9.5, 3.0, 2.4)), "wl_trap_fire": dict(size=(8.4, 2.1, 4.6)),
    "wl_basket": dict(size=(1.95, 1.95, 1.8)), "wl_logs": dict(size=(2.1, 1.5, 1.4)), "wl_socks": dict(size=(1.4, 1.1, 1.1)), "wl_sweat": dict(size=(3.4, 0.4, 2.4)),
    "wl_snowfall": dict(size=(14.0, 4.0, 11.0)), "wl_spark": dict(size=(10.0, 2.0, 9.0)), "wl_lantern_st": dict(size=(2.1, 1.1, 5.4)), "wl_burnt": dict(size=(7.2, 4.7, 5.2)), "wl_steps": dict(size=(1.5, 10.2, 0.07)),
    "wl_bread": dict(size=(1.3, 1.3, 0.76), hand=True, grip=(0.0, -0.22, -1.15), hold_rot=_R90), "wl_bread_bit": dict(size=(1.3, 1.3, 0.76), hand=True, grip=(0.0, -0.22, -1.15), hold_rot=_R90),
    "wl_basket_h": dict(size=(1.8, 1.8, 2.0), hand=True, grip=(0.0, 0.0, -0.88), hold_rot=_R90), "wl_logs_h": dict(size=(2.1, 1.5, 1.4), hand=True, grip=(-1.5, -0.35, -1.6), hold_rot=_R90),
    "wl_key": dict(size=(0.92, 0.35, 2.6), hand=True, grip=(0.0, -0.55, -0.76), hold_rot=_R90), "wl_hammer": dict(size=(0.35, 1.1, 1.95), hand=True, grip=(0.0, -0.6, -0.76), hold_rot=_R90),
    "wl_lantern": dict(size=(1.05, 1.05, 1.9), hand=True, grip=(0.0, -0.42, -0.8), hold_rot=_R90), "wl_lock_h": dict(size=(1.35, 0.72, 1.85), hand=True, grip=(0.0, 0.0, -1.18), hold_rot=_R90),
}
