# -*- coding: utf-8 -*-
"""35편 "접속을 끊을 수 없는 게임" 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 상표나 유명 작품의 소품을 닮지 않은 창작 소품. 버튼 글씨는 획을 직접 만든 손글씨, 화면 창 글자는 검은고딕(OFL).

yg_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (lg_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay 또는 shift_keys(root, n).

반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 띄움. 반투명 재질·가는 선 없음. 사라짐은 크기 0.
"""
import math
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


# ================================================================== 크레파스 손글씨 "로그아웃" 버튼
BW, BH, BR = 2.6, 1.5, 0.36                                                                # 버튼 폭, 높이, 모서리


def _arc(cx, cz, rx, rz, a0=100.0, a1=470.0, n=22):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# 글자마다 (가운데 x, 가운데 z, 폭, 높이, 기울기, 획들). 획은 0..1 칸 안의 점 (x 오른쪽, z 위). 모두 직접 그린 것
_GLYPH = (
    (-0.86, 0.00, 0.37, 0.80, 5, ([(0.10, 0.96), (0.84, 0.99), (0.86, 0.79), (0.15, 0.75), (0.13, 0.53), (0.92, 0.55)], [(0.52, 0.42), (0.49, 0.13)], [(-0.04, 0.06), (0.5, 0.09), (1.04, 0.04)])),
    (-0.31, 0.02, 0.37, 0.66, -5, ([(0.06, 0.94), (0.86, 0.98), (0.84, 0.70), (0.66, 0.40)], [(-0.06, 0.13), (0.5, 0.10), (1.06, 0.15)])),
    (0.21, 0.02, 0.37, 0.80, 3, (_arc(0.18, 0.52, 0.27, 0.24), [(0.74, 1.02), (0.78, 0.5), (0.74, 0.0)], [(0.78, 0.53), (1.13, 0.56)])),
    (0.82, -0.05, 0.40, 0.84, -4, (_arc(0.5, 0.87, 0.25, 0.125), [(0.0, 0.60), (0.5, 0.62), (1.02, 0.58)], [(0.50, 0.60), (0.52, 0.42)], [(0.52, 0.36), (0.36, 0.14), (0.04, -0.02)], [(0.46, 0.25), (0.68, 0.10), (0.98, 0.0)])),
)


def _strokes():
    S = []
    for cx, cz, w, h, tilt, st in _GLYPH:
        c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        for p in st:
            S.append([(cx + (x - 0.5) * w * c - (z - 0.5) * h * s, cz + (x - 0.5) * w * s + (z - 0.5) * h * c) for x, z in p])
    return S


def _dist(U, V, pts):
    """점마다 꺾은선까지의 거리."""
    D_ = np.full(U.shape, 9.0)
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        dx, dz = x1 - x0, z1 - z0
        t = np.clip(((U - x0) * dx + (V - z0) * dz) / (dx * dx + dz * dz + 1e-12), 0, 1)
        D_ = np.minimum(D_, np.hypot(U - x0 - t * dx, V - z0 - t * dz))
    return D_


def _vnoise(U, V, s, seed):
    """칸 크기 s 의 부드러운 값 잡음 0..1."""
    g = np.random.RandomState(seed).rand(97, 97)
    x, z = U / s + 311.3, V / s + 173.7
    i, j = np.floor(x).astype(int), np.floor(z).astype(int)
    a, b = x - i, z - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    q = lambda m, n: g[(i + m) % 97, (j + n) % 97]                                          # noqa: E731
    return (q(0, 0) * (1 - a) + q(1, 0) * a) * (1 - b) + (q(0, 1) * (1 - a) + q(1, 1) * a) * b


def _box_sd(U, V, w, h, r):
    """둥근 네모 경계까지의 거리 (안쪽이 -)."""
    qx, qz = np.abs(U) - (w / 2 - r), np.abs(V) - (h / 2 - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0) - r


def _btn_rgb(U, V, grain=1.0, paper=False):
    """버튼 앞면의 색 (U = 화면 오른쪽, V = 위, 가운데 원점). 크레파스 결이 있는 획. grain = 결의 세기."""
    ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))                        # noqa: E731
    lin = lambda h: np.array(_rgb(h))                                                       # noqa: E731
    mix = lambda A, h, t: A + (lin(h) - A) * t[..., None]                                    # noqa: E731
    wu, wv = 0.030 * (_vnoise(U, V, 0.16, 1) - 0.5), 0.030 * (_vnoise(U, V, 0.16, 2) - 0.5)          # 손떨림
    X, Z = U + wu, V + wv
    tooth = 0.6 * _vnoise(U + 0.35 * V, V - 0.35 * U, 0.030, 3) + 0.4 * _vnoise(U, V, 0.016, 4)     # 종이 결
    streak = _vnoise(0.80 * U + 0.60 * V, 5.0 * (0.80 * V - 0.60 * U), 0.22, 5)                    # 비스듬히 칠한 결

    def lay(C, D_, w, col, soft=0.022, hold=0.86):
        c = ss((w - D_) / soft + 0.5)
        inner = np.clip((w - D_) / w, 0, 1)
        hole = ss((tooth - (0.50 + 0.30 * inner)) / 0.16) * grain
        return mix(C, col, c * (1 - hold * hole))
    C = np.empty(U.shape + (3,))
    C[:] = lin(YEL)
    C = mix(C, "#ffdc62", 0.55 * grain * ss((streak - 0.62) / 0.2))
    C = mix(C, YEL_DK, 0.55 * grain * ss((0.36 - streak) / 0.2))
    if paper:                                                                              # 종이 위에 크레파스로 칠한 노랑
        P_ = np.empty_like(C)
        P_[:] = lin("#fbf6ea")
        c = ss((0.0 - _box_sd(X, Z, BW, BH, BR)) / 0.03 + 0.5) * (1 - 0.75 * ss((tooth - 0.64) / 0.14))
        C = P_ + (C - P_) * c[..., None]
    C = lay(C, np.abs(_box_sd(X, Z, BW - 0.24, BH - 0.24, BR - 0.08) + 0.012 * np.sin(5 * U + 3 * V)), 0.036, "#fffdf4" if not paper else "#ffffff")
    st = [(1.075 + q * math.sin(TAU * i / 10), 0.525 + q * math.cos(TAU * i / 10)) for i, q in ((i, 0.185 if i % 2 == 0 else 0.083) for i in range(11))]   # 작은 별
    ins = np.zeros(U.shape, bool)
    for (x0, z0), (x1, z1) in zip(st, st[1:]):
        ins ^= ((z0 > Z) != (z1 > Z)) & (X < (x1 - x0) * (Z - z0) / (z1 - z0 + 1e-12) + x0)
    C = np.where(ins[..., None], lin("#fffdf4"), C)
    C = lay(C, _dist(X, Z, st), 0.026, NAVY)
    for i, p in enumerate(_strokes()):                                                      # 꾹꾹 눌러쓴 글씨
        C = lay(C, _dist(X, Z, _curve(p, 5) if len(p) > 2 and i not in (0, 3) else p), 0.047 + 0.005 * math.sin(2.1 * i), NAVY)
    return C


def _face(k, w, h, r, step, y, col, rough=0.75, emit=0.0, edge=0.07, drop=0.09, bend=None):
    """촘촘한 앞면 한 장: 색은 점마다 (겹치는 면 없음). 가장자리는 뒤로 말려 판에 스며듦."""
    nx, nz = int(w / step) + 1, int(h / step) + 1
    x, z = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(-h / 2, h / 2, nz))
    qx, qz = np.maximum(np.abs(x) - (w / 2 - r), 0), np.maximum(np.abs(z) - (h / 2 - r), 0)                 # 모서리 바깥 점은 둥근 선 위로
    L = np.hypot(qx, qz)
    f = np.where(L > r, r / np.maximum(L, 1e-9), 1.0)
    x = np.where(L > r, np.sign(x) * (w / 2 - r + qx * f), x)
    z = np.where(L > r, np.sign(z) * (h / 2 - r + qz * f), z)
    d = np.clip(-_box_sd(x, z, w, h, r) / edge, 0, 1) if edge else np.ones_like(x)
    yy = y - drop * (1 - np.sqrt(1 - (1 - d) ** 2))
    if bend is not None:
        yy = yy + bend(x, z)
    F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1)]
    import bpy
    me = bpy.data.meshes.new("face")
    me.from_pydata(np.stack([x, yy, z], -1).reshape(-1, 3).tolist(), [], [q[::-1] for q in F])
    ob = bpy.data.objects.new(k.name + "_face", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    me.polygons.foreach_set("use_smooth", [True] * len(F))
    _paint(ob, lambda *a: (1, 1, 1), rough=rough, emit=emit)
    C = np.concatenate([col(-x, z), np.ones(x.shape + (1,))], -1).astype(np.float32)
    me.color_attributes["Col"].data.foreach_set("color", C.reshape(-1))
    return ob


def _button(k, S=1.0, step=0.0125, grain=0.6, emit=0.18):
    """로그아웃 버튼 (가운데 원점, 폭 2.6 S, 높이 1.5 S, 뒷면 y -0.12 S, 앞면 0.20 S)."""
    _bevel(_prism(k, _round_rect(BW * S, BH * S, BR * S, 14), 0.27 * S, YEL_DK, "xz", 0.015 * S, rough=0.7, emit=0.12), 0.07 * S)            # 앞면 0.15 S
    _face(k, (BW - 0.1) * S, (BH - 0.1) * S, (BR - 0.05) * S, step * S, 0.20 * S, lambda u, v: _btn_rgb(u / S, v / S, grain), emit=emit, edge=0.08 * S, drop=0.08 * S)


def lg_btn(k):
    """벽에 붙는 로그아웃 버튼 (폭 2.6, 높이 1.5, 두께 0.32, 원점 = 버튼 가운데, 뒷면 y -0.12). 은은하게 빛남."""
    _button(k)


def lg_btn_big(k):
    """클로즈업용 로그아웃 버튼 (폭 5.2, 높이 3, 원점 = 아래 가운데, 뒷면 y -0.24). 크레파스 결이 잘 보임."""
    _pivot(k, "b", (0, 0, 1.5), lambda kk: _button(kk, 2.0, 0.0065, 1.0))


def lg_btn_press(k):
    """lg_btn_big 이 꾹 눌렸다 돌아옴 (1->14, 가장 깊이 눌린 때 6~7, 뒤로 멈춤). 크기와 자리는 lg_btn_big 과 같음."""
    p = _pivot(k, "press", (0, -0.24, 1.5), lambda kk: _pivot(kk, "b", (0, 0.24, 0), lambda q: _button(q, 2.0, 0.0065, 1.0)))
    S = []
    for f in range(1, 15):
        g = _ease((f - 1) / 5.0) * (1 - _ease((f - 7) / 5.0)) - 0.10 * math.sin(math.pi * min(1.0, max(0.0, (f - 10.5) / 3.5)))
        S.append((f, (1 - 0.045 * g, 1 - 0.62 * g, 1 - 0.045 * g)))
    _keys(p, "scale", S, "LINEAR")


def _arc_band(k, R0, R1, a0, a1, y, th, col, emit=0.0, n=18, head=0.0):
    """둥근 띠 한 도막 (정면, 도 단위). head: 끝을 화살처럼 벌리는 폭."""
    A = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    O = [(R1 * math.cos(a), R1 * math.sin(a)) for a in A]
    if head:
        e, t = A[-1], math.radians(14)
        O += [((R1 + head) * math.cos(e), (R1 + head) * math.sin(e)), ((R0 + R1) / 2 * math.cos(e + t), (R0 + R1) / 2 * math.sin(e + t)), ((R0 - head) * math.cos(e), (R0 - head) * math.sin(e))]
    O += [(R0 * math.cos(a), R0 * math.sin(a)) for a in A[::-1]]
    return _bevel(_prism(k, O, th, col, "xz", y, rough=0.45, emit=emit), 0.03)


def lg_btn_red(k):
    """로그아웃 버튼 둘레에 빨간 삭제 표시 원이 돌아감 (48 반복, 폭 4.5, 버튼은 lg_btn 과 같음, 원점 = 버튼 가운데). 오른쪽 아래에 빨간 X 표."""
    _button(k)
    p = _pivot(k, "ring", (0, 0, 0), lambda kk: [_arc_band(kk, 1.78, 2.02, 120 * i, 120 * i + 84, 0.08, 0.2, WARN_L, 0.4, head=0.16) for i in range(3)])
    _cyc(p, "rotation_euler", lambda u: (0, 0, 0), 48)
    _keys(p, "rotation_euler", [(1, (0, 0, 0)), (49, (0, -120, 0))], "LINEAR", cyc=True, deg=True)

    def x(kk):
        kk.cyl(0.42, 0.2, (0, 0, 0), WARN_L, rot=(90, 0, 0), sides=48, rough=0.45, emit=0.4, bevel=0.05)
        for a in (45, -45):
            _pivot(kk, "x", (0, 0.0, 0), lambda q: q.box((0.5, 0.12, 0.13), (0, 0.13 + (0.012 if a > 0 else 0), 0), "#ffffff", rough=0.5, emit=0.3, bevel=0.03), rot=(0, a, 0))
    q = _pivot(k, "badge", (-1.22, 0.36, -0.72), x)
    _cyc(q, "scale", lambda u: (1 + 0.06 * _sin(u, 2),) * 3, 48)


def lg_btn_paper(k):
    """현실의 버튼: 같은 그림을 크레파스로 그린 종이가 테이프로 벽에 붙음 (종이 폭 3.1, 높이 2.0, 원점 = 가운데, 뒷면 y -0.12, 빛나지 않음)."""
    curl = lambda x, z: 0.10 * np.clip((np.abs(x) - 1.15) / 0.4, 0, 1) ** 2 * np.clip((-z - 0.35) / 0.65, 0, 1) ** 2                    # noqa: E731 아래 두 귀퉁이만 살짝 들림
    k.box((2.96, 0.06, 1.86), (0, -0.09, 0), "#e6dfcf", rough=0.95, bevel=0.0)
    _face(k, 3.1, 2.0, 0.05, 0.011, -0.01, lambda u, v: _btn_rgb(u, v, 0.9, True), rough=0.95, edge=0.0, bend=curl)
    for x, z, a in ((1.38, 0.9, 42), (-1.38, 0.9, -42)):
        _pivot(k, "tape", (x, 0.045, z), lambda kk: kk.box((0.72, 0.05, 0.27), (0, 0, 0), "#cfe6ea", rough=0.5, bevel=0.01), rot=(0, a, 0))


# ================================================================== 관리자 제로
ZR = (1.5, 1.28, 1.42)


def _zy(x, z):
    """제로 몸 앞면의 y (가운데 원점)."""
    q = 1 - abs(x / ZR[0]) ** 2.35 - abs(z / ZR[2]) ** 2.35
    return ZR[1] * max(0.0, q) ** (1 / 2.35)


def _decal(k, O, surf, th, col, emit=0.0, rough=0.4, sink=0.05, n=12, dome=6):
    """휜 면(surf(x, z) = y) 위에 도톰하게 얹은 그림. O = 가운데에서 다 보이는 모양의 바깥선 [(x, z)]."""
    cx, cz = sum(p[0] for p in O) / len(O), sum(p[1] for p in O) / len(O)
    m, V, F = len(O), [(cx, surf(cx, cz) + th, cz)], []
    R = [i / n for i in range(1, n)] + [0.97, 1.0, 1.0]
    for j, s in enumerate(R):
        for x, z in O:
            X, Z = cx + (x - cx) * s, cz + (z - cz) * s
            V.append((X, surf(X, Z) + (-sink if j == len(R) - 1 else th * (1 - 0.6 * s ** (dome * 2))), Z))
    F += [(0, 1 + i, 1 + (i + 1) % m) for i in range(m)]
    for j in range(len(R) - 1):
        a, b = 1 + j * m, 1 + (j + 1) * m
        F += [(a + i, a + (i + 1) % m, b + (i + 1) % m, b + i) for i in range(m)]
    return _crisp(_mesh(k, V, F, col, rough, emit), 50)


def _sq(rx, rz, p=2.6, n=56):
    f = lambda c: math.copysign(abs(c) ** (2 / p), c)                                       # noqa: E731
    return [(rx * f(math.cos(TAU * i / n)), rz * f(math.sin(TAU * i / n))) for i in range(n)]


def _zero(k, mood):
    """둥실 뜬 제로 (폭 3.2, 높이 3.0, 원점 = 몸 가운데 아래). mood: calm, red, sad, smile."""
    def body(kk):
        _polar(kk, lambda x, y, z: (abs(x / ZR[0]) ** 2.35 + abs(y / ZR[1]) ** 2.35 + abs(z / ZR[2]) ** 2.35) ** (-1 / 2.35), WHITE, nu=112, nv=56, rough=0.35)
        scr = lambda x, z: _zy(x, z)                                                        # noqa: E731
        _decal(kk, [(x, z + 0.10) for x, z in _sq(1.17, 0.83)], scr, 0.045, "#c9d1df", rough=0.4)
        _decal(kk, [(x, z + 0.10) for x, z in _sq(1.07, 0.73)], scr, 0.095, SCREEN, rough=0.18)
        e = WARN_L if mood == "red" else LIME_L
        for s in (1, -1):
            kk.sphere(1.0, (s * 1.46, 0.0, 0.08), GREY_LT, scale=(0.14, 0.36, 0.36), rough=0.4)               # 옆 단추
            kk.sphere(1.0, (s * 1.545, 0.0, 0.08), e, scale=(0.075, 0.22, 0.22), rough=0.4, emit=0.5)
        _decal(kk, [(x, z - 1.02) for x, z in _sq(0.24, 0.055, 2.4)], scr, 0.05, e, 0.6)                           # 턱 밑 불빛
        for s in (1, -1):
            ex, ez = s * 0.46, 0.12
            sf = lambda x, z: _zy(x + ex, z + ez) + 0.085                                       # noqa: E731

            def eye(q):
                if mood == "smile":
                    _stube(q, [(x, sf(x, z) + 0.03, z) for x, z in [(0.25 * math.cos(a), -0.12 + 0.27 * math.sin(a)) for a in [math.pi * i / 10 for i in range(11)]]], 0.075, e, n=2, sides=16, rough=0.4, emit=0.65)
                    for a in (0.25, -0.25):
                        q.sphere(0.075, (a, sf(a, -0.12) + 0.03, -0.12), e, rough=0.4, emit=0.65)
                    return
                O = _sq(0.225, 0.31, 2.4)
                if mood == "sad":                                                            # 바깥쪽으로 처진 눈꺼풀
                    O = [(x, min(z * 0.92, 0.10 - 0.62 * s * x)) for x, z in O]
                if mood == "red":
                    O = [(x, min(z * 0.9, 0.12 + 0.62 * s * x)) for x, z in O]
                _decal(q, O, sf, 0.05, e, 0.65, rough=0.4)
            p = _pivot(kk, "eye", (ex, 0, ez), eye)
            B = {41: 0.45, 42: 0.1, 43: 0.1, 44: 0.6}
            _keys(p, "scale", [(f, (1, 1, B.get(f, 1.0) if mood not in ("smile", "red") else 1.0)) for f in range(1, 50)], "LINEAR", cyc=True)
    p = _pivot(k, "body", (0, 0, 1.56), body)
    _cyc(p, "location", lambda u: (0, 0, 1.56 + 0.12 * _sin(u)), 48)
    _cyc(p, "rotation_euler", lambda u: (1.5 * _sin(u, 1, 0.2) + (5 if mood == "sad" else 0), 0, 3 * _sin(u, 1, 0.1)), 48, deg=True)


def lg_zero(k):
    """관리자 제로: 흰 조약돌 같은 둥근 몸, 검은 화면에 라임색 두 눈 (폭 3.2, 높이 3, 둥실 48 반복, 원점 = 몸 가운데 아래)."""
    _zero(k, "calm")


def lg_zero_red(k):
    """제로, 빨간 경고 눈 (크기와 움직임은 lg_zero 와 같음)."""
    _zero(k, "red")


def lg_zero_sad(k):
    """제로, 눈꼬리가 처진 부드러운 눈 (크기와 움직임은 lg_zero 와 같음)."""
    _zero(k, "sad")


def lg_zero_smile(k):
    """제로, 웃는 반달 눈 (크기와 움직임은 lg_zero 와 같음)."""
    _zero(k, "smile")


# ================================================================== 화면 창
UI, UI_ROW, UI_TXT = "#1c2147", "#2f3872", "#f4f7ff"


def _win(k, w, h, edge, fill=UI, r=0.32, emit=0.35):
    """두꺼운 테두리의 화면 창 (원점 = 아래 가운데, 뒷면 y -0.2, 테두리 앞면 0.2, 안쪽 바닥 0.02)."""
    _bevel(_prism(k, _round_rect(w - 0.1, h - 0.1, r - 0.05, 10, 0, h / 2), 0.2, fill, "xz", -0.08, rough=0.6, emit=0.12), 0.02)
    O, I = _round_rect(w, h, r, 10, 0, h / 2), _round_rect(w - 0.36, h - 0.36, r - 0.12, 10, 0, h / 2)
    n = len(O)
    V = [(x, y, z) for y in (-0.2, 0.2) for P_ in (O, I) for x, z in P_]
    F = []
    for i in range(n):
        j = (i + 1) % n
        F += [(i, j, n + j, n + i), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i), (i, j, 2 * n + j, 2 * n + i), (n + i, n + j, 3 * n + j, 3 * n + i)]
    _bevel(_mesh(k, V, F, edge, 0.4, emit, smooth=False), 0.05)


def _t(k, s, x, z, size, col=UI_TXT, y=0.06, emit=0.95):
    T._txt(k, s, (x, y, z), size, col, emit=emit, extrude=0.03)


def _excl(k, x, z, s, col, y=0.12, emit=0.4):
    """굵은 느낌표 (높이 약 s)."""
    _bevel(_prism(k, [(x - 0.14 * s, z + 0.5 * s), (x - 0.09 * s, z - 0.16 * s), (x + 0.09 * s, z - 0.16 * s), (x + 0.14 * s, z + 0.5 * s)], 0.12, col, "xz", y, rough=0.5, emit=emit), 0.03 * s)
    k.cyl(0.115 * s, 0.12, (x, y, z - 0.38 * s), col, rot=(90, 0, 0), sides=28, rough=0.5, emit=emit, bevel=0.02)


def lg_menu(k):
    """게임 메뉴 창 (폭 5, 높이 5.6, 원점 = 아래 가운데): 계속하기 / 상점 / 설정, 맨 아래는 비어 있는 점선 자리."""
    _win(k, 5.0, 5.6, "#35c9dc")
    for i, s in enumerate(("계속하기", "상점", "설정")):
        z = 4.62 - 1.18 * i
        _bevel(_prism(k, _round_rect(4.1, 0.92, 0.3, 8, 0, z), 0.14, UI_ROW if i else "#7a49e0", "xz", 0.06, rough=0.5, emit=0.12 if i else 0.25), 0.03)
        _t(k, s, 0, z, 0.70, y=0.17)
    z, w, h = 1.0, 4.1, 0.98
    for x, zz, ho in [(-1.45 + 0.725 * i, z + s * h / 2, 1) for i in range(5) for s in (1, -1)] + [(s * w / 2, z, 0) for s in (1, -1)]:       # 비어 있는 자리의 굵은 점선
        k.box((0.44, 0.1, 0.11) if ho else (0.11, 0.1, 0.44), (x, 0.08, zz), "#8f9ad0", rough=0.6, emit=0.15, bevel=0.03)


def lg_quest(k):
    """퀘스트 창 (폭 5.4, 높이 1.9, 원점 = 아래 가운데): 남은 퀘스트 1."""
    _win(k, 5.4, 1.9, LIME_L)
    k.cyl(0.5, 0.16, (1.85, 0.08, 0.95), LIME_L, rot=(90, 0, 0), sides=48, rough=0.45, emit=0.35, bevel=0.04)
    _excl(k, 1.85, 0.95, 0.66, UI, y=0.2, emit=0.0)
    _t(k, "남은 퀘스트 1", -0.56, 0.95, 0.60)


def lg_quest_ok(k):
    """퀘스트 완료 창 (폭 5.4, 높이 3.3, 원점 = 아래 가운데): 집에 가고 싶다고 말하기, 큰 초록 체크."""
    _win(k, 5.4, 3.3, "#2fd47a")
    k.cyl(0.78, 0.2, (0, 0.1, 2.12), "#22c06a", rot=(90, 0, 0), sides=64, rough=0.45, emit=0.3, bevel=0.05)
    _bevel(_prism(k, [(0.46, 2.12), (0.30, 2.28), (0.10, 2.05), (-0.36, 2.52), (-0.52, 2.36), (0.10, 1.74)], 0.14, "#ffffff", "xz", 0.26, rough=0.5, emit=0.3), 0.04)
    _t(k, "집에 가고 싶다고 말하기", 0, 0.78, 0.49)


def lg_del(k):
    """빨간 경고 창 (폭 5, 높이 2.8, 원점 = 아래 가운데): 잘못된 버튼 발견. 세모 경고 표가 두근거림 (48 반복)."""
    _win(k, 5.0, 2.8, WARN_L, "#3a1020")

    def tri(kk):
        O = []
        for i in range(3):
            a = math.pi / 2 + TAU * i / 3
            O += [(0.62 * math.cos(a) + 0.17 * math.cos(a + b), 0.62 * math.sin(a) + 0.17 * math.sin(a + b)) for b in [math.radians(-60 + 24 * j) for j in range(6)]]
        _bevel(_prism(kk, O, 0.18, WARN_L, "xz", 0, rough=0.45, emit=0.35), 0.04)
        _excl(kk, 0, 0.03, 0.66, "#ffffff", y=0.12, emit=0.3)
    p = _pivot(k, "tri", (0, 0.14, 1.78), tri)
    _cyc(p, "scale", lambda u: (1 + 0.06 * _sin(u, 2),) * 3, 48)
    _t(k, "잘못된 버튼 발견", 0, 0.72, 0.62)


def lg_day(k):
    """접속 날짜 창 (폭 4.6, 높이 1.6, 원점 = 아래 가운데): 접속 1000일째."""
    _win(k, 4.6, 1.6, "#8a63ff")
    _t(k, "접속 1000일째", 0, 0.8, 0.59)


# ================================================================== 드론
def _drone(k, eye=WARN_L, seed=0):
    """통통한 흰 청소 드론 (가운데 원점, 폭 1.6, 높이 1.1)."""
    _lathe(k, [(0, 0.46), (0.2, 0.445), (0.38, 0.36), (0.5, 0.2), (0.54, 0.02), (0.5, -0.16), (0.4, -0.28), (0, -0.28)], WHITE, sides=48, rough=0.35)
    _lathe(k, [(0.42, -0.24), (0.47, -0.42), (0.4, -0.5), (0, -0.5)], "#2cb7c9", sides=40, rough=0.9)                     # 청소 솔
    k.torus(0.535, 0.045, (0, 0, 0.0), GREY, seg=48, ring=12, rough=0.4)
    for c, a, b, d, col, em in ((0.44, 0.27, 0.15, 0.24, SCREEN, 0.0), (0.555, 0.15, 0.07, 0.15, eye, 0.6)):
        _polar(k, lambda x, y, z: 1 / math.sqrt((x / a) ** 2 + (y / b) ** 2 + (z / d) ** 2), col, c=(0, c, 0.12), nu=44, nv=18, rough=0.25, emit=em)
    k.sphere(1.0, (0.05, 0.61, 0.175), "#ffd9dc", scale=(0.035, 0.02, 0.035), rough=0.3, emit=0.4)
    for s in (1, -1):
        k.cyl(0.055, 0.3, (s * 0.46, 0, 0.3), GREY, rot=(0, s * 50, 0), sides=16, rough=0.4, bevel=0.0)
        k.torus(0.24, 0.05, (s * 0.52, 0, 0.45), WHITE, seg=36, ring=12, rough=0.4)
        f = _pivot(k, "fan", (s * 0.52, 0, 0.45), lambda kk: [_pivot(kk, "bl", (0, 0, 0), lambda q: q.box((0.19, 0.09, 0.035), (0.1, 0, 0), GREY_DK, rough=0.5, bevel=0.01), rot=(0, 0, 120 * i)) for i in range(3)])
        _keys(f, "rotation_euler", [(1, (0, 0, 40 * seed)), (49, (0, 0, 40 * seed + s * 960))], "LINEAR", cyc=True, deg=True)


def lg_drone(k):
    """통통한 흰 청소 드론, 빨간 눈 하나 (폭 1.6, 높이 1.1, 원점 = 몸 가운데, 둥실 48 반복)."""
    p = _pivot(k, "d", (0, 0, 0), _drone)
    _cyc(p, "location", lambda u: (0.05 * _sin(u, 1, 0.25), 0, 0.09 * _sin(u, 2)), 48)
    _cyc(p, "rotation_euler", lambda u: (0, 4 * _sin(u, 1, 0.1), 5 * _sin(u, 1, 0.4)), 48, deg=True)


def lg_drones(k):
    """드론 14대가 하늘을 덮고 천천히 내려옴 (1->48, 뒤로 멈춤. 폭 16, 깊이 7, 원점 = 바닥 가운데, 처음 z 11~17, 끝 z 6~12)."""
    r = random.Random(35)
    for i in range(14):
        row, j = (0, i) if i < 5 else ((1, i - 5) if i < 9 else (2, i - 9))
        n = (5, 4, 5)[row]
        x, y, z = (j - (n - 1) / 2) * 3.4 + r.uniform(-0.3, 0.3), 2.6 - 2.6 * row + r.uniform(-0.4, 0.4), 6.9 + 2.0 * row + r.uniform(-0.45, 0.45)
        x = max(-7.0, min(7.0, x))
        p = _pivot(k, "d%d" % i, (x, y, z), lambda kk: _drone(kk, seed=i), scale=1.4)
        ph, L, Q = r.uniform(0, 1), [], []
        for f in range(1, 49, 1):
            u = (f - 1) / 47.0
            e = 1 - (1 - _ease((u - 0.02 * (i % 5)) / 0.9)) if True else u
            w = 1 - _ease((u - 0.8) / 0.2)
            L.append((f, (x + 0.12 * w * math.sin(TAU * (u * 1.5 + ph)), y, z + 5.0 * (1 - e) + 0.1 * w * math.sin(TAU * (2 * u + ph)))))
            Q.append((f, (0, 5 * w * math.sin(TAU * (u * 1.5 + ph + 0.25)), 8 * math.sin(i * 2.1))))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "rotation_euler", Q, "LINEAR", deg=True)


def _carry(k, zt, load, half, strap=None):
    """드론이 두 끈으로 짐을 매달고 둥실 (원점 = 짐 아래 가운데). zt = 짐 위 높이, half = 끈이 묶인 x."""
    def all_(kk):
        _pivot(kk, "d", (0, 0, 1.2), lambda q: _drone(q), scale=1.15)
        for s in (1, -1):
            _stube(kk, [(s * x, 0, z) for x, z in strap or ((0.34, 0.72), (half * 0.6 + 0.14, 0.36), (half, -0.06))], 0.055, PINK, n=5, sides=12, rough=0.6)
        _pivot(kk, "load", (0, 0, -zt), load)
    p = _pivot(k, "carry", (0, 0, zt), all_)
    _cyc(p, "location", lambda u: (0, 0, zt + 0.1 * _sin(u, 1)), 48)
    _cyc(p, "rotation_euler", lambda u: (0, 4 * _sin(u, 1, 0.2), 0), 48, deg=True)


def _bow(k, s, col, z):
    for q in (1, -1):                                                                     # 고리 둘, 꼬리 둘
        _pivot(k, "bow", (0, 0.02, z + 0.12 * s), lambda kk: (kk.torus(0.2 * s, 0.085 * s, (q * 0.27 * s, 0, 0), col, rot=(90, 0, 0), seg=32, ring=14, rough=0.5), _stube(kk, [(q * 0.06 * s, 0.05, 0), (q * 0.22 * s, 0.24 * s, -0.02 * s), (q * 0.34 * s, 0.42 * s, -0.06 * s)], [0.07 * s, 0.075 * s, 0.085 * s], col, sides=14, rough=0.5)), rot=(0, -q * 22, 0))
    k.sphere(0.14 * s, (0, 0.04, z + 0.1 * s), col, rough=0.5)


def lg_drone_gift(k):
    """리본 달린 선물 상자를 매달고 온 드론 (폭 2, 높이 3.6, 원점 = 상자 아래 가운데, 둥실 48 반복)."""
    def g(q):
        q.box((1.5, 1.5, 1.15), (0, 0, 0.6), "#6f4be0", rough=0.6, bevel=0.06)
        q.box((1.66, 1.66, 0.34), (0, 0, 1.24), "#8761f2", rough=0.6, bevel=0.06)
        q.box((0.34, 1.74, 1.2), (0, 0, 0.62), GOLD, rough=0.5, bevel=0.03)
        q.box((0.34, 1.78, 0.42), (0, 0, 1.24), GOLD, rough=0.5, bevel=0.03)
        _bow(q, 1.15, GOLD, 1.47)
    _carry(k, 1.5, g, 0.6)


def lg_drone_cake(k):
    """3단 케이크를 매달고 온 드론 (폭 2.8, 높이 4.4, 원점 = 접시 아래 가운데, 둥실 48 반복)."""
    def c(q):
        q.cyl(1.4, 0.14, (0, 0, 0.07), GREY_LT, sides=64, rough=0.3, bevel=0.03)
        z = 0.12
        for r_, h, col, cr in ((0.98, 0.62, "#ffe3ea", "#ff8fb3"), (0.72, 0.56, "#fff4dc", "#ffb84d"), (0.46, 0.5, "#e6f7ff", "#5ec8ec")):
            q.cyl(r_, h, (0, 0, z + h / 2), col, sides=64, rough=0.8, bevel=0.06)
            n = max(6, int(round(r_ * 11)))
            for i in range(n):                                                             # 크림 방울
                a = TAU * i / n
                q.sphere(1.0, (r_ * math.cos(a), r_ * math.sin(a), z + h - 0.03), cr, scale=(0.15, 0.15, 0.12), rough=0.7)
            z += h
        q.sphere(0.2, (0, 0, z + 0.14), "#ee3b52", rough=0.35)
    _carry(k, 2.55, c, 1.08, ((0.34, 0.72), (0.95, 0.2), (1.24, -0.9), (1.28, -2.46)))


def _crown(k):
    """금빛 왕관 (폭 1.9, 높이 1.2, 원점 = 아래 가운데)."""
    n, V, F = 80, [], []
    top = lambda a: 0.62 + 0.40 * abs(math.cos(2.5 * a)) ** 1.6                              # noqa: E731
    for R0, R1 in ((0.86, 0.96), (0.76, 0.86)):
        for i in range(n):
            a = TAU * i / n
            t = top(a - math.pi / 2)
            V += [(R0 * math.cos(a), R0 * math.sin(a), 0.0), (R1 * math.cos(a), R1 * math.sin(a), t)]
    for i in range(n):
        j = (i + 1) % n
        F += [(2 * i, 2 * j, 2 * j + 1, 2 * i + 1), (2 * n + 2 * i, 2 * n + 2 * j, 2 * n + 2 * j + 1, 2 * n + 2 * i + 1), (2 * i + 1, 2 * j + 1, 2 * n + 2 * j + 1, 2 * n + 2 * i + 1), (2 * i, 2 * j, 2 * n + 2 * j, 2 * n + 2 * i)]
    _crisp(_mesh(k, V, F, GOLD, 0.28), 40)
    k.torus(0.86, 0.1, (0, 0, 0.1), GOLD_DK, seg=64, ring=16, rough=0.3)
    for i in range(5):
        a = math.pi / 2 + TAU * i / 5
        k.sphere(0.13, (0.92 * math.cos(a), 0.92 * math.sin(a), 1.08), GOLD, rough=0.25)
        k.sphere(1.0, (0.93 * math.cos(a), 0.93 * math.sin(a), 0.44), ("#ff4f7b", "#37c8ea", LIME_L)[i % 3], scale=(0.14, 0.14, 0.17), rough=0.2, emit=0.1)


def lg_drone_crown(k):
    """금빛 왕관을 매달고 온 드론 (폭 2, 높이 3.2, 원점 = 왕관 아래 가운데, 둥실 48 반복)."""
    _carry(k, 1.05, _crown, 0.82)


# ================================================================== 골목 고양이
FUR, FUR_DK, FUR_LT = "#8f89ad", "#565074", "#ece6f4"


def lg_cat(k):
    """얼룩무늬 네온 목걸이 고양이 (1->40: 세 걸음 걷다 발라당 넘어져 버둥거리고 일어남. 넘어지는 때 15~20, 일어나는 때 31~37. 화면 오른쪽(-x)으로 1.5 걸어가 멈춤. 길이 2.6, 높이 1.9, 원점 = 걷기 시작하는 자리의 바닥)."""
    def tabby(x, y, z):
        w = _ease((math.sin(7.0 * y + 0.6 * math.cos(3 * x)) - 0.25) / 0.3) * _ease((z + 0.12) / 0.15)
        b = _ease((-0.16 - z) / 0.14)
        c = tuple(p + (q - p) * w for p, q in zip(_rgb(FUR), _rgb(FUR_DK)))
        return tuple(p + (q - p) * b for p, q in zip(c, _rgb(FUR_LT)))
    K = {}

    def cat(kk):                                                                          # 앞 = +y, 원점 = 몸 가운데
        _paint(_blob(kk, [(0, -0.46, 0, 0.45, 0.50, 0.44), (0, -0.05, -0.01, 0.45, 0.80, 0.43), (0, 0.40, 0.04, 0.40, 0.48, 0.40)], FUR, voxel=0.05, smooth=6, rough=0.95), tabby, rough=0.95)

        def head(q):
            def fur(x, y, z):
                w = _ease((math.sin(11 * x + 1.57) - 0.3) / 0.3) * _ease((z - 0.2) / 0.1)
                m = _ease((0.30 - math.hypot(x, 1.2 * (z + 0.15))) / 0.08) * (y > 0.15)
                c = tuple(p + (r - p) * w for p, r in zip(_rgb(FUR), _rgb(FUR_DK)))
                return tuple(p + (r - p) * m for p, r in zip(c, _rgb(FUR_LT)))
            _paint(_blob(q, [(0, 0, 0, 0.56, 0.46, 0.46), (0.2, 0.16, -0.13, 0.28, 0.28, 0.23), (-0.2, 0.16, -0.13, 0.28, 0.28, 0.23)], FUR, voxel=0.04, smooth=6, rough=0.95), fur, rough=0.95)
            for s in (1, -1):
                _pivot(q, "ear", (s * 0.33, -0.02, 0.32), lambda e: (_bevel(_prism(e, [(-0.2, 0), (0.2, 0), (0.04, 0.36), (-0.04, 0.36)], 0.15, FUR_DK, "xz", 0, rough=0.95), 0.05), _bevel(_prism(e, [(-0.1, 0.04), (0.1, 0.04), (0.0, 0.24)], 0.1, "#f3a9b8", "xz", 0.065, rough=0.95), 0.02)), rot=(0, s * 18, 0))
                K["o%d" % s] = _pivot(q, "eye", (s * 0.215, 0.405, 0.075), lambda e: (e.sphere(1.0, (0, 0, 0), LIME_L, scale=(0.11, 0.06, 0.12), rough=0.2, emit=0.35), e.sphere(1.0, (0, 0.045, 0), "#1b1826", scale=(0.05, 0.03, 0.085), rough=0.2)))
                K["c%d" % s] = _pivot(q, "shut", (s * 0.215, 0.44, 0.07), lambda e: [e.box((0.2, 0.045, 0.045), (0, 0, t * 0.045), "#1b1826", rot=(0, t * s * 26, 0), rough=0.6, bevel=0.01) for t in (1, -1)])
                for j in range(2):
                    _stube(q, [(s * 0.36, 0.33, -0.1 - 0.08 * j), (s * 0.58, 0.36, -0.08 - 0.1 * j), (s * 0.74, 0.32, -0.08 - 0.15 * j)], [0.024, 0.021, 0.014], "#fbf7ff", sides=8, rough=0.8)
            q.sphere(1.0, (0, 0.475, -0.055), "#f08aa0", scale=(0.065, 0.045, 0.045), rough=0.4)
            for s in (1, -1):
                _stube(q, [(0, 0.462, -0.10), (s * 0.05, 0.46, -0.15), (s * 0.12, 0.43, -0.135)], 0.017, "#4a3a55", sides=8, rough=0.7)
            K["m"] = _pivot(q, "mouth", (0, 0.44, -0.205), lambda e: e.sphere(1.0, (0, 0, 0), "#7a2f45", scale=(0.085, 0.05, 0.075), rough=0.6))
        K["h"] = _pivot(kk, "head", (0, 0.86, 0.42), head)
        _pivot(kk, "collar", (0, 0.66, 0.2), lambda q: (q.torus(0.36, 0.075, (0, 0, 0), CYAN, seg=44, ring=14, rough=0.4, emit=0.45), q.sphere(0.11, (0, 0.40, -0.09), GOLD, rough=0.3)), rot=(-48, 0, 0))
        for i, (x, y) in enumerate(((0.24, 0.42), (-0.24, 0.42), (0.26, -0.62), (-0.26, -0.62))):
            K["l%d" % i] = _pivot(kk, "leg", (x, y, -0.14), lambda q: (_stube(q, [(0, 0, 0.04), (0, 0, -0.26), (0, 0.02, -0.5)], [0.19, 0.155, 0.13], FUR, sides=20, rough=0.95), q.sphere(1.0, (0, 0.06, -0.57), FUR_LT, scale=(0.15, 0.2, 0.12), rough=0.95)))

        def tail(q):
            _stube(q, [(0, 0, 0), (0, -0.35, 0.12), (0, -0.55, 0.5), (0, -0.42, 0.9)], [0.13, 0.12, 0.115, 0.10], FUR_DK, n=8, sides=18, rough=0.95)
            q.sphere(0.115, (0, -0.42, 0.92), FUR_LT, rough=0.95)
        K["t"] = _pivot(kk, "tail", (0, -0.86, 0.12), tail)
    Z0 = 0.83
    mv = _pivot(k, "move", (0, 0, Z0), lambda kk: K.__setitem__("roll", _pivot(kk, "roll", (0, 0, 0), cat)), rot=(0, 0, 90))
    MO, L, R_, H, TL, O, C, G_ = [], [], [], [], [], [], [], [[] for _ in range(4)]
    for f in range(1, 41):
        wk = 1 - _ease((f - 13) / 3.0)                                                    # 걷는 동안
        st = min(1.0, (f - 1) / 14.0)
        fl = _ease((f - 15) / 5.0) * (1 - _ease((f - 31) / 6.0))                             # 0 서 있음 .. 1 등을 대고 누움
        wr = _ease((f - 20) / 2.0) * (1 - _ease((f - 30) / 2.0))                             # 버둥
        hop = 0.42 * math.sin(math.pi * min(1.0, max(0.0, (f - 14.5) / 5.5))) + 0.16 * math.sin(math.pi * min(1.0, max(0.0, (f - 31) / 6.0)))
        bump = 0.09 * math.sin(math.pi * min(1.0, max(0.0, (f - 20.5) / 3.0)))
        z = Z0 + (0.42 - Z0) * fl + hop * 0.8 + bump + 0.035 * wk * abs(math.sin(TAU * 1.5 * st))
        L.append((f, (-1.2 * st - 0.3 * _ease((f - 15) / 5.0), 0, z)))
        R_.append((f, (0, 180 * fl + 7 * wr * math.sin(TAU * f / 6.0), 0)))
        H.append((f, (-6 * wr + 3 * wk * math.sin(TAU * 3 * st), 10 * wr * math.sin(TAU * f / 9.0), -38 * (1 - fl) + 52 * fl)))
        TL.append((f, (96 * fl, 0, 16 * math.sin(TAU * f / 13.0) * (0.4 + 0.6 * wr) * (1 - _ease((f - 36) / 4.0)))))
        cl = 17 <= f <= 28
        MO.append((f, (_ease((f - 15) / 3.0) * (1 - _ease((f - 30) / 3.0)),) * 3))
        O.append((f, (0, 0, 0) if cl else (1, 1, 1)))
        C.append((f, (1, 1, 1) if cl else (0, 0, 0)))
        for i in range(4):
            ph = (0.0, 0.5, 0.5, 0.0)[i]
            g = 27 * wk * math.sin(TAU * (1.5 * st + ph)) * _ease((f - 1) / 2.0)
            G_[i].append((f, (g + fl * (1 - wr) * (18 if i < 2 else -18) + wr * (26 * math.sin(TAU * (f / 5.0 + 0.27 * i))), 0, 0)))
    _keys(mv, "location", L, "LINEAR")
    _keys(K["roll"], "rotation_euler", R_, "LINEAR", deg=True)
    _keys(K["h"], "rotation_euler", H, "LINEAR", deg=True)
    _keys(K["m"], "scale", MO, "LINEAR")
    _keys(K["h"], "location", [(f, (0, 0.86 + 0.04 * a, 0.42 - 0.50 * a)) for f, a in [(f, _ease((f - 15) / 5.0) * (1 - _ease((f - 31) / 6.0))) for f in range(1, 41)]], "LINEAR")
    _keys(K["t"], "rotation_euler", TL, "LINEAR", deg=True)
    for i in range(4):
        _keys(K["l%d" % i], "rotation_euler", G_[i], "LINEAR", deg=True)
    for s in (1, -1):
        _keys(K["o%d" % s], "scale", O, "CONSTANT")
        _keys(K["c%d" % s], "scale", C, "CONSTANT")


# ================================================================== 뽑기 기계
def _doll(k, i, R=0.42):
    """둥근 봉제 인형 (가운데 원점)."""
    col, lt = (("#ff8fb8", "#ffe3ee"), ("#6fd3e8", "#e3f8fc"), ("#ffd45c", "#fff4cf"), ("#b79bff", "#efe8ff"), ("#9be56a", "#ecfadf"))[i % 5]
    k.sphere(1.0, (0, 0, 0), col, scale=(R, 0.92 * R, 0.94 * R), rough=0.95)
    k.sphere(1.0, (0, 0.5 * R, -0.16 * R), lt, scale=(0.62 * R, 0.5 * R, 0.56 * R), rough=0.95)
    for s in (1, -1):
        if i % 3 == 0:                                                                    # 둥근 귀, 긴 귀, 뿔 귀
            k.sphere(0.32 * R, (s * 0.66 * R, 0, 0.74 * R), col, rough=0.95)
        elif i % 3 == 1:
            k.sphere(1.0, (s * 0.4 * R, 0, 1.12 * R), col, scale=(0.2 * R, 0.16 * R, 0.5 * R), rough=0.95)
        else:
            k.cyl(0.3 * R, 0.5 * R, (s * 0.55 * R, 0, 0.92 * R), col, rot=(0, s * 22, 0), r2=0.08 * R, sides=20, rough=0.95, bevel=0.0)
        k.sphere(1.0, (s * 0.32 * R, 0.86 * R, 0.2 * R), "#272338", scale=(0.1 * R, 0.07 * R, 0.13 * R), rough=0.3)
        k.sphere(1.0, (s * 0.7 * R, 0.5 * R, -0.42 * R), col, scale=(0.26 * R, 0.26 * R, 0.22 * R), rough=0.95)
    k.sphere(1.0, (0, 0.99 * R, 0.02 * R), "#e0607e", scale=(0.1 * R, 0.07 * R, 0.07 * R), rough=0.5)


def lg_claw(k):
    """뽑기 기계에서 인형이 와르르 쏟아짐 (1->40, 뒤로 바닥에 쌓인 채. 폭 5.8, 깊이 약 5, 높이 5.9, 원점 = 기계 바닥 가운데. 기계만은 폭 3.4)."""
    C1, C2 = "#e2468f", "#3a2f86"
    k.box((3.4, 2.4, 2.1), (0, -0.2, 1.05), C1, rough=0.45, bevel=0.14)
    k.box((3.0, 0.22, 2.7), (0, -1.2, 3.4), C2, rough=0.7, emit=0.12, bevel=0.0)                                            # 뒤판
    for s in (1, -1):
        k.box((0.26, 2.2, 2.9), (s * 1.52, -0.2, 3.4), C1, rough=0.45, bevel=0.07)
    k.box((3.4, 2.4, 0.75), (0, -0.2, 5.1), C1, rough=0.45, bevel=0.14)
    k.box((2.3, 0.14, 0.42), (0, 1.03, 5.1), GOLD, rough=0.4, emit=0.3, bevel=0.05)
    for i in range(5):                                                                    # 위의 둥근 전구
        k.sphere(0.17, (-1.2 + 0.6 * i, -0.2, 5.55), (LIME_L, "#29c4dc", GOLD)[i % 3], rough=0.35, emit=0.4)
    k.box((1.5, 0.3, 1.0), (0, 0.94, 0.95), "#241d55", rough=0.8, bevel=0.06)                                              # 나오는 구멍
    k.box((1.8, 0.5, 0.2), (0, 1.12, 0.36), GOLD, rough=0.4, bevel=0.05)
    k.box((0.9, 0.36, 0.2), (-1.05, 1.1, 1.8), "#241d55", rough=0.5, bevel=0.05)
    k.cyl(0.05, 0.34, (-1.2, 1.12, 2.02), GREY_LT, sides=14, rough=0.4, bevel=0.0)
    k.sphere(0.14, (-1.2, 1.12, 2.22), LIME_L, rough=0.35, emit=0.2)
    k.cyl(0.11, 0.08, (-0.82, 1.12, 1.93), "#ee2338", sides=24, rough=0.4, emit=0.2, bevel=0.02)

    def claw(kk):
        kk.cyl(0.06, 1.0, (0, 0, 0.5), GREY, sides=14, rough=0.4, bevel=0.0)
        kk.cyl(0.24, 0.24, (0, 0, 0), GREY_LT, sides=32, rough=0.3, bevel=0.04)
        for i in range(3):
            a = TAU * i / 3 + 0.5
            _stube(kk, [(0.14 * math.cos(a), 0.14 * math.sin(a), -0.08), (0.44 * math.cos(a), 0.44 * math.sin(a), -0.3), (0.3 * math.cos(a), 0.3 * math.sin(a), -0.62)], 0.055, GREY_LT, sides=12, rough=0.3)
    p = _pivot(k, "claw", (0, -0.2, 3.95), claw)
    _keys(p, "location", [(f, (0.7 * math.sin((f - 1) * 0.45) * (1 - _ease((f - 20) / 20.0)), -0.2, 3.95)) for f in range(1, 41)], "LINEAR")
    for i, (x, y, z) in enumerate(((-0.95, -0.5, 2.45), (-0.1, -0.55, 2.45), (0.8, -0.5, 2.45), (-0.55, 0.25, 2.42), (0.4, 0.3, 2.42))):
        _pivot(k, "in", (x, y, z), lambda kk: _doll(kk, i + 2, 0.40), rot=(0, 0, 25 * math.sin(3.0 * i)))
    E_ = ((0.0, 3.3, 0), (-1.1, 2.9, 0), (1.15, 3.0, 0), (-0.45, 2.15, 0), (0.55, 2.1, 0), (-2.0, 2.2, 0), (2.05, 2.25, 0), (-1.45, 3.95, 0), (1.2, 4.05, 0), (0.05, 2.7, 1), (-1.55, 1.95, 9), (1.35, 2.0, 9))
    for i, (x, y, lv) in enumerate(E_[:10]):
        R = 0.42
        t0, T1 = 2 + 2.3 * i, 11.0
        zr = 0.95 * R + (0.62 if lv == 1 else 0.0)
        p = _pivot(k, "doll_%d" % i, (0, 0, 0), lambda kk: _doll(kk, i, R))
        L, S, Q = [], [], []
        for f in range(1, 41):
            u = (f - t0) / T1
            g = min(1.0, max(0.0, u))
            b = min(1.0, max(0.0, (u - 1) / 0.45))
            L.append((f, (x * g, 1.0 + (y - 1.0) * g, 0.95 + (zr - 0.95) * g * g + 1.5 * g * (1 - g) + 0.28 * math.sin(math.pi * b) * (b < 1))))
            S.append((f, (_ease(u / 0.12),) * 3 if u > 0 else (0, 0, 0)))
            e = 1 - min(1.0, max(0.0, u / 1.45))
            Q.append((f, (-300 * e * e, 40 * math.sin(i * 1.7) * e, 28 * math.sin(i * 2.3))))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")
        _keys(p, "rotation_euler", Q, "LINEAR", deg=True)


# ================================================================== 비, 국수, 별, 눈물, 표, 색종이
def lg_rain(k):
    """굵은 빗방울 30개 (폭 12, 깊이 5, 높이 0.2~11.5, 48 반복, 원점 = 바닥 가운데, 그림자 없음)."""
    r = random.Random(7)
    for i in range(30):
        R = r.uniform(0.13, 0.18)
        x, y, ph = -5.9 + 11.8 * ((i * 11 % 30) + r.uniform(0.1, 0.9)) / 30, r.uniform(-2.4, 2.4), (i + r.uniform(0.1, 0.9)) / 30.0
        p = _pivot(k, "rain_%d" % i, (x, y, 0), lambda kk: _drop3(kk, R, "#8fd2f2"))
        L, S, U = [], [], []
        for f in range(1, 50):
            u = ((f - 1) % 48 / 24.0 + ph) % 1.0
            U.append(u)
            L.append((f, (x, y, 11.4 - 11.1 * u)))
            w = _ease(min(1.0, u / 0.08, (1 - u) / 0.05))
            S.append((f, (w, w, 1.5 * w)))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", _nojump(S, U), "LINEAR", cyc=True)


def _noodles(k, R, z, seed, n=9, w=0.085, col="#f7dc97"):
    """그릇 안에 또르르 감긴 굵은 면."""
    r = random.Random(seed)
    for i in range(n):
        a0, rr, cx, cy = r.uniform(0, TAU), R * (0.12 + 0.62 * ((i * 0.618) % 1)), r.uniform(-0.12, 0.12) * R, r.uniform(-0.12, 0.12) * R
        P_ = [(cx + rr * math.cos(a0 + t), cy + rr * math.sin(a0 + t), z + 0.032 * i * w / 0.085 + 0.5 * w * math.sin(2.1 * t + i)) for t in [j * 0.42 for j in range(11)]]
        P_[0], P_[-1] = P_[0][:2] + (z - 0.2,), P_[-1][:2] + (z - 0.2,)
        _stube(k, P_, w, (col, "#ffe7ab", "#efcf83")[i % 3], n=4, sides=12, rough=0.6)


def _bowl(k, s=1.0, puffs=True):
    """국수 그릇 (폭 4 s, 원점 = 바닥)."""
    _crisp(_lathe(k, [(0, 0), (0.85 * s, 0), (0.88 * s, 0.22 * s), (1.45 * s, 0.7 * s), (1.86 * s, 1.35 * s), (1.98 * s, 1.72 * s), (1.92 * s, 1.80 * s), (1.80 * s, 1.72 * s), (1.68 * s, 1.35 * s), (0, 1.3 * s)], "#2f63c8", sides=88, rough=0.3), 40)
    k.torus(1.93 * s, 0.075 * s, (0, 0, 1.76 * s), "#ffffff", seg=88, ring=14, rough=0.3)
    for i in range(10):                                                                   # 둘레의 물고기 비늘 무늬
        a = TAU * i / 10 + math.pi / 2
        _pivot(k, "dot", (1.70 * s * math.cos(a), 1.70 * s * math.sin(a), 1.05 * s), lambda kk: kk.sphere(1.0, (0, 0, 0), "#ffffff", scale=(0.1 * s, 0.22 * s, 0.22 * s), rough=0.35), rot=(0, 30, math.degrees(a)))
    k.cyl(1.76 * s, 0.1 * s, (0, 0, 1.48 * s), "#e39a3c", sides=72, rough=0.15, bevel=0.0)
    _noodles(k, 1.45 * s, 1.55 * s, 4, 16, 0.095 * s)
    for x, y, a in ((0.82, 0.72, -30), (-0.12, 1.10, 6)):                                     # 반으로 자른 달걀
        _pivot(k, "egg", (x * s, y * s, 1.95 * s), lambda kk: (kk.sphere(1.0, (0, 0, 0), "#fffaf0", scale=(0.42 * s, 0.33 * s, 0.2 * s), rough=0.5), kk.sphere(1.0, (0.03 * s, 0, 0.13 * s), "#ffa726", scale=(0.23 * s, 0.21 * s, 0.12 * s), rough=0.35)), rot=(-30, 0, a))
    for x, y, a in ((-0.95, 0.35, 10), (-0.72, -0.25, 50)):                                   # 분홍 테 두른 어묵
        _pivot(k, "fish", (x * s, y * s, 1.88 * s), lambda kk: (_bevel(_prism(kk, _oval(0, 0, 0.36 * s, 0.36 * s, 48, 0.05, 3), 0.13 * s, "#ff7fa8", "xy", 0, rough=0.6), 0.03 * s), _bevel(_prism(kk, _oval(0, 0, 0.26 * s, 0.26 * s, 40, 0.04, 3), 0.1 * s, "#fff6f8", "xy", 0.07 * s, rough=0.6), 0.02 * s)), rot=(-16, 0, a))
    r = random.Random(9)
    for i in range(9):                                                                    # 굵은 파
        a, q = 2.4 * i, 0.35 + 0.95 * r.random()
        _pivot(k, "leek", (q * s * math.cos(a), q * s * math.sin(a) - 0.1 * s, 2.02 * s), lambda kk: kk.torus(0.10 * s, 0.045 * s, (0, 0, 0), ("#4db84a", "#7fd65a")[i % 2], seg=22, ring=10, rough=0.6), rot=(r.uniform(-25, 25), r.uniform(-25, 25), 0))
    if puffs:
        _puffs(k, "smoke", [i / 6.0 for i in range(6)], 48, lambda i, q: ((-0.9 + 0.36 * i) * s + 0.16 * s * math.sin(TAU * q + i), -0.35 * s + 0.12 * (i % 3), (2.3 + 1.7 * q) * s), SMOKE, 0.27 * s)


def lg_bowl(k):
    """김 나는 국수 그릇 클로즈업 (폭 4, 높이 2.2, 김까지 4.2, 원점 = 바닥, 김 48 반복). 앞 위 15~40도에서 보면 속이 보임."""
    _bowl(k, 1.0)


def lg_sparks(k):
    """라임 반짝 별 10개 (폭 10, 높이 8.5, 48 반복, 가운데는 비움, 원점 = 아래 가운데)."""
    pos = ((4.2, 1.1, 1.0), (2.7, 2.7, 0.85), (4.7, 4.2, 1.1), (2.6, 6.2, 0.9), (4.0, 7.8, 1.0), (-4.5, 1.5, 1.05), (-2.6, 3.3, 0.85), (-4.4, 5.2, 1.15), (-2.5, 6.9, 0.9), (-4.1, 8.0, 0.85))
    _twinkle(k, pos, seed=35, y=(-0.8, 0.8), emit=0.7, cols=("#8ee321", "#c8f56a"))


def lg_tear_drop(k):
    """큰 물방울 하나가 떨어져 퍼짐, 속에 따뜻한 빛 (1->30: 바닥에 닿는 때 14, 뒤로 빛나는 물 자국만 남음. 처음 z 6, 퍼진 폭 3.6, 원점 = 떨어지는 바닥, 그림자 없음)."""
    def drop(kk):
        ob = _drop3(kk, 0.5, "#7cc9f0")
        _paint(ob, lambda x, y, z: _ramp([(0.0, "#fff0b8"), (0.42, "#ffd98a"), (0.8, "#8fd3f2"), (1.0, "#5fb4e6")], math.hypot(x, 0.9 * (z + 0.0)) / 0.52), rough=0.12, emit=0.3)
    p = _pivot(k, "drop_a", (0, 0, 6), drop)
    L, S = [], []
    for f in range(1, 31):
        u = min(1.0, (f - 1) / 13.0)
        L.append((f, (0, 0, 6.0 - 5.6 * (0.25 * u + 0.75 * u * u))))
        g = _ease((f - 13) / 2.0)
        S.append((f, (1 + 0.5 * g, 1 + 0.5 * g, 1 - g) if f < 15 else (0, 0, 0)))
    _keys(p, "location", L, "LINEAR")
    _keys(p, "scale", S, "LINEAR")

    def pool(kk):
        n, V, F, prof = 72, [], [], [(0.0, 0.07), (0.35, 0.07), (0.7, 0.062), (0.9, 0.045), (1.0, 0.0)]
        for q, z in prof:
            V += [(1.8 * q * math.cos(TAU * i / n) * (1 + 0.04 * math.sin(3 * TAU * i / n)), 1.35 * q * math.sin(TAU * i / n) * (1 + 0.04 * math.sin(4 * TAU * i / n)), z) for i in range(n)]
        for j in range(len(prof) - 1):
            F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
        _paint(_mesh(kk, V, F, "#7cc9f0", 0.15), lambda x, y, z: _ramp([(0.0, "#ffe9a6"), (0.35, "#ffd98a"), (0.72, "#8fd3f2"), (1.0, "#66b8e6")], math.hypot(x / 1.8, y / 1.35)), rough=0.15, emit=0.3)
    q = _pivot(k, "drop_pool", (0, 0, 0.03), pool)
    _keys(q, "scale", [(f, (w, w, 1.0) if w > 0.02 else (0, 0, 0)) for f, w in [(f, _ease((f - 13) / 11.0) ** 0.7 if f > 13 else 0.0) for f in range(1, 31)]], "LINEAR")
    for m, (t0, R1) in enumerate(((13, 1.45), (17, 1.0))):                                    # 물결 고리
        w = _pivot(k, "drop_ring%d" % m, (0, 0, 0.1), lambda kk: kk.torus(1.0, 0.06, (0, 0, 0), "#d9f2ff", seg=72, ring=12, rough=0.15, emit=0.2))
        K = []
        for f in range(1, 31):
            u = (f - t0) / 12.0
            K.append((f, (0.2 + R1 * _ease(u) ** 0.7, (0.2 + R1 * _ease(u) ** 0.7) * 0.76, 1.6 * (1 - _ease((u - 0.3) / 0.7))) if 0 < u < 1 else (0, 0, 0)))
        _keys(w, "scale", K, "LINEAR")
    for i in range(8):                                                                    # 튀는 방울
        a = TAU * i / 8 + 0.3
        w = _pivot(k, "drop_s%d" % i, (0, 0, 0), lambda kk: kk.sphere(0.15, (0, 0, 0), "#9fdcf6" if i % 2 else "#ffe09a", rough=0.15, emit=0.25))
        L, S = [], []
        for f in range(1, 31):
            u = min(1.0, max(0.0, (f - 13.5) / (9.0 + i % 3)))
            L.append((f, (1.5 * u * math.cos(a), 1.1 * u * math.sin(a), 0.12 + (4.4 + 1.2 * (i % 2)) * u * (1 - u))))
            S.append((f, (_ease(u / 0.15) * (1 - _ease((u - 0.75) / 0.25)),) * 3))
        _keys(w, "location", L, "LINEAR")
        _keys(w, "scale", S, "LINEAR")


def _rps(kind, cx, cz, s):
    """가위바위보 손 그림의 획 [(점들, 굵기)]."""
    q = lambda P_: [(cx + x * s, cz + z * s) for x, z in P_]                                  # noqa: E731
    if kind == 0:
        return [(q([(-0.32, -0.28), (0.32, -0.28)]), 0.40 * s)] + [(q([(0.27 * j, 0.16), (0.27 * j, 0.36)]), 0.115 * s) for j in (-1.5, -0.5, 0.5, 1.5)] + [(q([(-0.62, -0.1), (-0.1, -0.02)]), 0.10 * s)]
    if kind == 1:
        return [(q([(-0.1, -0.35), (0.12, -0.35)]), 0.42 * s), (q([(-0.16, -0.1), (-0.42, 0.85)]), 0.155 * s), (q([(0.16, -0.1), (0.46, 0.82)]), 0.155 * s)]
    return [(q([(-0.05, -0.4), (0.1, -0.4)]), 0.42 * s)] + [(q([(0.24 * j, -0.1), (0.36 * j, 0.85 - 0.13 * abs(j))]), 0.125 * s) for j in (-1.45, -0.45, 0.5, 1.4)]


def lg_tickets(k):
    """가위바위보 열 판의 표 (폭 3, 높이 5, 두께 0.2, 원점 = 아래 가운데, 앞면 +y): 크레파스로 그린 손 그림 두 개씩 열 줄, 내 쪽에 모두 빨간 X."""
    W_, H_ = 3.0, 5.0
    ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))                        # noqa: E731

    def col(U, V):
        C = np.empty(U.shape + (3,))
        C[:] = np.array(_rgb("#fbf3df"))
        tooth = 0.6 * _vnoise(U + 0.35 * V, V, 0.034, 3) + 0.4 * _vnoise(U, V, 0.018, 4)
        X, Z = U + 0.03 * (_vnoise(U, V, 0.2, 1) - 0.5), V + 0.03 * (_vnoise(U, V, 0.2, 2) - 0.5)

        def lay(C, D_, w, h, hold=0.6):
            c = ss((w - D_) / 0.022 + 0.5) * (1 - hold * ss((tooth - 0.62) / 0.16))
            return C + (np.array(_rgb(h)) - C) * c[..., None]
        for i in range(10):
            z = H_ / 2 - 0.40 - 0.467 * i
            if i:
                C = lay(C, np.abs(Z - z - 0.233), 0.016, "#cdbf9d")
            a = (i * 2 + i // 3) % 3
            for kind, x, h in ((a, -0.98, "#8f6fe0"), ((a + 2) % 3 if False else (a - 1) % 3 if False else {0: 2, 1: 0, 2: 1}[a], 0.02, "#f0a020")):
                for P_, w in _rps(kind, x, z, 0.185):
                    C = lay(C, _dist(X, Z, P_), w, h, 0.45)
            for s in (1, -1):
                C = lay(C, _dist(X, Z, [(1.02 - 0.14, z - 0.14 * s), (1.02 + 0.15, z + 0.13 * s)]), 0.043, "#ee2f44")
        return C
    k.box((W_ - 0.1, 0.12, H_ - 0.1), (0, -0.04, H_ / 2), "#d8c9a6", rough=0.95, bevel=0.0)
    _pivot(k, "face", (0, 0, H_ / 2), lambda kk: _face(kk, W_, H_, 0.12, 0.0135, 0.09, col, rough=0.95, edge=0.05, drop=0.05))
    k.box((1.0, 0.1, 0.3), (0, 0.14, H_ - 0.02), "#bfe6ec", rough=0.5, bevel=0.02)


def lg_confetti(k):
    """이긴 색종이 28장 (폭 10, 깊이 4, 높이 0.4~11, 48 반복, 원점 = 바닥 가운데, 그림자 없음)."""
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


# ================================================================== 손 소품 (주먹 앞면이 팔 좌표 z -1)
def lg_headset(k):
    """헤드셋 (손 소품, 머리띠를 쥠: 원점 = 머리띠 꼭대기, 귀 덮개는 아래로. 폭 1.9, 높이 1.6)."""
    P_ = [(0.78 * math.cos(a), 0, -0.80 + 0.80 * math.sin(a)) for a in [math.radians(-8 + 196 * i / 14) for i in range(15)]]
    _stube(k, P_, 0.085, "#23252f", n=3, sides=18, rough=0.45)
    _stube(k, [(x * 1.075, 0, -0.80 + (z + 0.80) * 1.075) for x, _, z in P_[4:11]], 0.06, LIME, n=3, sides=14, rough=0.45)
    for s in (1, -1):
        k.cyl(0.42, 0.26, (s * 0.80, 0, -1.10), "#23252f", rot=(0, 90, 0), sides=48, rough=0.4, bevel=0.07)
        k.cyl(0.36, 0.2, (s * 0.62, 0, -1.10), "#4a4e60", rot=(0, 90, 0), sides=44, rough=0.95, bevel=0.07)
        k.cyl(0.25, 0.1, (s * 0.935, 0, -1.10), LIME_L, rot=(0, 90, 0), sides=40, rough=0.4, emit=0.3, bevel=0.03)


def lg_crayon(k):
    """노란 크레파스 (손 소품, 길이 1.9, 원점 = 쥐는 자리, 심이 앞 위로 기울어짐)."""
    def c(kk):
        kk.cyl(0.17, 1.25, (0, 0, 0.0), YEL, sides=36, rough=0.7, bevel=0.03)
        kk.cyl(0.21, 0.72, (0, 0, -0.1), "#ff9d2e", sides=36, rough=0.85, bevel=0.02)
        for z in (0.2, -0.4):
            kk.cyl(0.25, 0.09, (0, 0, z), NAVY, sides=36, rough=0.85, bevel=0.015)
        kk.cyl(0.15, 0.36, (0, 0, 0.79), YEL, r2=0.07, sides=32, rough=0.75, bevel=0.0)
        kk.sphere(0.072, (0, 0, 0.965), YEL, rough=0.75)
    _pivot(k, "c", (0, 0, 0), lambda kk: _pivot(kk, "cc", (0, 0, 0.25), c), rot=(-38, 0, 0))


def lg_bowl_h(k):
    """국수 그릇 (손 소품, 두 손으로 듦, 폭 2.1, 높이 1.15, 원점 = 바닥)."""
    _bowl(k, 0.52, puffs=False)


def lg_ladle(k):
    """국자 (손 소품, 길이 2.6, 원점 = 자루 끝, 국자 머리가 위에서 앞(+y)을 봄)."""
    _stube(k, [(0, 0, 0), (0, 0, 0.8), (0, 0.0, 1.5), (0, 0.10, 1.95)], [0.10, 0.085, 0.08, 0.08], GREY_LT, sides=18, rough=0.3)
    k.cyl(0.125, 0.9, (0, 0, 0.42), "#b8542e", sides=28, rough=0.7, bevel=0.04)
    _pivot(k, "cup", (0, 0.30, 2.18), lambda kk: _crisp(_lathe(kk, [(0, -0.30), (0.2, -0.26), (0.36, -0.12), (0.42, 0.08), (0.36, 0.08), (0.3, -0.08), (0, -0.2)], GREY_LT, sides=44, rough=0.25), 40), rot=(-62, 0, 0))


def lg_trophy(k):
    """작은 트로피 (손 소품, 폭 1.4, 높이 2.4, 원점 = 받침 아래)."""
    k.cyl(0.42, 0.3, (0, 0, 0.15), "#3b2f6b", sides=44, rough=0.5, bevel=0.05)
    _crisp(_lathe(k, [(0, 0.26), (0.3, 0.3), (0.13, 0.46), (0.1, 0.8), (0.12, 1.34), (0.34, 1.48), (0.5, 1.78), (0.56, 2.28), (0.6, 2.34), (0.5, 2.34), (0.44, 1.83), (0, 1.63)], GOLD, sides=56, rough=0.25), 40)
    for s in (1, -1):
        _stube(k, [(s * 0.5, 0, 2.18), (s * 0.78, 0, 2.14), (s * 0.76, 0, 1.80), (s * 0.44, 0, 1.66)], 0.06, GOLD_DK, sides=14, rough=0.3)
    st = [((0.21 if i % 2 == 0 else 0.095) * math.sin(TAU * i / 10), 2.00 + (0.21 if i % 2 == 0 else 0.095) * math.cos(TAU * i / 10)) for i in range(10)]
    _bevel(_prism(k, st, 0.14, "#fff6d6", "xz", 0.54, rough=0.4, emit=0.1), 0.02)


# ------------------------------------------------------------------ 목록
NAMES = ("lg_btn lg_btn_big lg_btn_press lg_btn_red lg_btn_paper lg_zero lg_zero_red lg_zero_sad lg_zero_smile "
         "lg_menu lg_quest lg_quest_ok lg_del lg_day lg_drone lg_drones lg_drone_gift lg_drone_cake lg_drone_crown "
         "lg_cat lg_claw lg_rain lg_bowl lg_sparks lg_tear_drop lg_tickets lg_confetti "
         "lg_headset lg_crayon lg_bowl_h lg_ladle lg_trophy").split()
_NOSHADOW = set()
_NS_PART = ("smoke", "spark_", "drop_", "rain", "conf_")                  # 김·별·물방울·비·색종이는 그림자를 안 만듦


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
    "lg_btn": dict(size=(2.6, 0.32, 1.5)), "lg_btn_big": dict(size=(5.2, 0.64, 3.0)), "lg_btn_press": dict(size=(5.2, 0.64, 3.0)), "lg_btn_red": dict(size=(4.5, 0.7, 4.5)), "lg_btn_paper": dict(size=(3.1, 0.3, 2.0)),
    "lg_zero": dict(size=(3.2, 2.8, 3.0)), "lg_zero_red": dict(size=(3.2, 2.8, 3.0)), "lg_zero_sad": dict(size=(3.2, 2.8, 3.0)), "lg_zero_smile": dict(size=(3.2, 2.8, 3.0)),
    "lg_menu": dict(size=(5.0, 0.4, 5.6)), "lg_quest": dict(size=(5.4, 0.5, 1.9)), "lg_quest_ok": dict(size=(5.4, 0.5, 3.3)), "lg_del": dict(size=(5.0, 0.6, 2.8)), "lg_day": dict(size=(4.6, 0.4, 1.6)),
    "lg_drone": dict(size=(1.6, 1.2, 1.1)), "lg_drones": dict(size=(16.0, 7.0, 6.5)), "lg_drone_gift": dict(size=(2.0, 1.8, 3.6)), "lg_drone_cake": dict(size=(2.8, 2.8, 4.4)), "lg_drone_crown": dict(size=(2.1, 2.1, 3.2)),
    "lg_cat": dict(size=(2.8, 1.3, 1.9)), "lg_claw": dict(size=(5.8, 5.6, 5.9)), "lg_rain": dict(size=(12.0, 5.0, 11.5)), "lg_bowl": dict(size=(4.0, 4.0, 2.2)), "lg_sparks": dict(size=(10.0, 2.0, 9.0)),
    "lg_tear_drop": dict(size=(3.6, 2.7, 7.0)), "lg_tickets": dict(size=(3.0, 0.3, 5.2)), "lg_confetti": dict(size=(10.0, 4.0, 11.0)),
    "lg_headset": dict(size=(1.97, 0.84, 1.6), hand=True, grip=(0.0, 0.05, -0.85), hold_rot=_R90), "lg_crayon": dict(size=(0.4, 1.3, 1.6), hand=True, grip=(0.0, 0.0, -0.8), hold_rot=_R90),
    "lg_bowl_h": dict(size=(2.1, 2.1, 1.15), hand=True, grip=(-1.5, -0.5, -1.12), hold_rot=_R90), "lg_ladle": dict(size=(0.84, 0.9, 2.6), hand=True, grip=(0.0, -0.62, -0.78), hold_rot=_R90),
    "lg_trophy": dict(size=(1.6, 1.2, 2.4), hand=True, grip=(0.0, -0.82, -0.78), hold_rot=_R90),
}
VIEW = {"lg_btn": (0, 0, None, (0.2, 0.16, 0.3), -2), "lg_btn_big": (0, 0), "lg_btn_press": (20, 5), "lg_btn_red": (0, 0, None, (0.2, 0.16, 0.3), -3), "lg_btn_paper": (0, 0, None, (0.4, 0.3, 0.25), -2),
        "lg_menu": (0, 0), "lg_quest": (0, 0), "lg_quest_ok": (0, 0), "lg_del": (0, 0), "lg_day": (0, 0), "lg_drones": (0, 0, ((-8, -1, 5), (8, 1, 18))), "lg_drone": (14, 4, None, None, -2),
        "lg_cat": (0, 5, ((-3, -1, 0), (1.2, 1, 2.4))), "lg_claw": (0, 10), "lg_rain": (0, 2, ((-6, -1, 0), (6, 1, 11))), "lg_bowl": (8, 28), "lg_sparks": (0, 0, ((-5, -1, 0), (5, 1, 9))), "lg_tear_drop": (0, 12, ((-2, -1, 0), (2, 1, 6.5))),
        "lg_tickets": (0, 0), "lg_confetti": (0, 2, ((-5, -1, 0), (5, 1, 11))), "lg_headset": (14, 8, None, None, -1.6), "lg_crayon": (50, 8, None, None, -1), "lg_bowl_h": (0, 28), "lg_ladle": (35, 6), "lg_trophy": (8, 6)}
