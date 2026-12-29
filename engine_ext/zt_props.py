# -*- coding: utf-8 -*-
"""42편 "답을 다 아는데 0점 맞는 아이" 무대 소품과 손 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 지어낸 구름 위 시험 탑의 구리 주전자 기계, 황금 승강기, 시험지. 실제 작품·상표를 닮지 않음.
글자는 한글과 숫자만 (엔진의 Black Han Sans, OFL). 점수와 채점 줄은 직접 만든 붓선.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (zt_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽. 장면 첫 프레임 = 1.

반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 띄우거나 둥근 면으로. 가는 선·촘촘한 무늬·반투명 재질 없음.
"""
import math

import fk_props as F
import game_props as G
import tw_props as T

_plate, _prism, _round_rect, _lathe, _mesh = F._plate, F._prism, F._round_rect, F._lathe, F._mesh
_keys, _pivot, _ease = F._keys, F._pivot, F._ease
_curve, _stube, _crisp, _bevel, _ramp, _paint, _polar = F._curve, F._stube, F._crisp, F._bevel, F._ramp, F._paint, F._polar
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
COPPER, COPPER_DK, COPPER_HI = "#c77b4a", "#8f4f2c", "#e3a273"
GLASS, GLASS_DK, GLASS_HI = "#2fa79b", "#1c6f69", "#7fd6cb"
GOLD, GOLD_DK, GOLD_HI = "#e9b949", "#b98426", "#f7dc8f"
MILK, MILK_DK = "#f1e8d6", "#cdbfa5"
SKY, SKY_DK = "#a9d5ee", "#6fa9d0"
PEACH, PEACH_HI = "#f7a77c", "#ffd9b8"
PAPER, EDGE = "#fff1d4", "#9fcdea"
GRAY, INK, RED = "#a9a49c", "#2c3a63", "#e0322f"
LETTER = "#cfe4f8"
WOOD, WOOD_DK, WOOD_HI = "#d9a873", "#a8764a", "#edc798"


# ================================================================== 도우미
def _rgb(c):
    return _ramp([(0, c)], 0)


def _mix(a, b, q):
    q = min(1.0, max(0.0, q))
    return tuple(u + (v - u) * q for u, v in zip(_rgb(a), _rgb(b)))


def _chaikin(P, it=3):
    for _ in range(it):
        Q = []
        for a, b in zip(P, P[1:] + P[:1]):
            Q += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        P = Q
    return P


def _star(R, cx=0.0, cz=0.0):
    """끝이 둥근 다섯 갈래 별."""
    P = [((R if i % 2 == 0 else 0.52 * R) * 1.14 * math.sin(math.pi * i / 5), (R if i % 2 == 0 else 0.52 * R) * 1.14 * math.cos(math.pi * i / 5)) for i in range(10)]
    return [(cx + x, cz + z) for x, z in _chaikin(P, 2)]


def _loop48(ob, attr, seq, deg=False):
    """48 프레임 반복을 10바퀴 찍음 (프레임 1 = 49)."""
    for n in range(10):
        _keys(ob, attr, [(f + 48 * n, v) for f, v in seq if n == 0 or f > 1], "LINEAR", deg=deg)


def _ring(k, prof, col, sides=128, rough=0.35):
    """닫힌 (r, z) 단면을 z 축으로 돌린 고리 (가운데가 뚫림)."""
    m = len(prof)
    V = [(q * math.cos(TAU * i / sides), q * math.sin(TAU * i / sides), z) for q, z in prof for i in range(sides)]
    Fc = [(j * sides + i, j * sides + (i + 1) % sides, ((j + 1) % m) * sides + (i + 1) % sides, ((j + 1) % m) * sides + i) for j in range(m) for i in range(sides)]
    return _crisp(_mesh(k, V, Fc, col, rough), 50)


# ================================================================== 기계
_BODY = [(2.70, 0.30), (3.02, 0.46), (3.36, 1.50), (3.60, 3.10), (3.56, 4.70), (3.34, 6.10), (3.00, 7.20), (2.42, 8.15), (1.62, 8.80), (0.70, 9.08), (0.02, 9.14)]
_DZ, _DR, _SY = 2.98, 2.40, 0.82                              # 배 문 가운데 높이, 안쪽 반지름, 몸의 앞뒤 납작함


def _spot(k, u0, v0, au, av, R, col, **m):
    """눈알에 딱 붙는 타원 점 (각도 자리 u0, v0, 반지름 au, av). 가장자리만 눈알 속으로 파묻어 테두리가 또렷함."""
    prof = [(t / 12, R) for t in range(12)] + [(0.96, R - 0.004), (0.985, R - 0.014), (1.0, 0.80)]
    ob = _lathe(k, prof, col, sides=72, **m)
    for v in ob.data.vertices:
        u, w, r = u0 - au * v.co.x, v0 + av * v.co.y, v.co.z
        v.co = (r * math.sin(u) * math.cos(w), r * math.cos(u) * math.cos(w), r * math.sin(w))
    ob.data.update()
    return ob


def _eye(k, s, lids):
    """동그란 청록 눈 (원점 = 눈알 가운데). lids = [(프레임, 눈꺼풀 각도)] : 65 뜸, 5 반쯤, -72 감음."""
    e = k.sphere(0.82, (0, 0, 0), GLASS, rough=0.18)
    k.torus(0.97, 0.15, (0, 0.10, 0), GOLD, seg=72, ring=16, rot=(90, 0, 0), rough=0.3)
    _spot(k, -0.13 * s, -0.02, 0.44, 0.54, 0.842, "#173a3e", rough=0.25)
    _spot(k, -0.13 * s + 0.15, 0.20, 0.135, 0.16, 0.851, "#ffffff", rough=0.4, emit=0.4)
    n = 14
    prof = [(0.895 * math.sin(math.pi / 2 * i / n), 0.895 * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]
    prof += [(0.855 * math.cos(math.pi / 2 * i / n), 0.855 * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]
    prof[0], prof[-1] = (0, 0.895), (0, 0.855)
    lid = _pivot(k, "lid", (0, 0, 0), lambda q: _crisp(_lathe(q, prof, COPPER_HI, sides=64, rough=0.35), 50))
    _loop48(lid, "rotation_euler", [(f, (a, 0, 0)) for f, a in lids], deg=True)
    return e


def _horn(k):
    """나팔꽃 모양 입 (원점 = 목, 앞 = 국부 +z). 바깥은 금빛, 속은 산호색에서 어둠으로."""
    A = _curve([(0.42, 0.0), (0.40, 0.45), (0.47, 0.85), (0.66, 1.14), (0.98, 1.34)], 6)
    B = _curve([(0.92, 1.40), (0.60, 1.20), (0.40, 0.92), (0.28, 0.60)], 6)
    prof = A + [(1.00, 1.39), (0.97, 1.42)] + B + [(0.0, 0.56)]
    ob = _crisp(_lathe(k, prof, GOLD, sides=100, rough=0.35), 60)
    for v in ob.data.vertices:
        t, q = math.atan2(v.co.y, v.co.x), _ease((v.co.z - 0.85) / 0.5)
        f = 1 + 0.075 * q * math.cos(5 * t + math.pi / 2)
        v.co.x, v.co.y = v.co.x * f, v.co.y * f

    def col(x, y, z):
        r = math.hypot(x, y)
        t = math.atan2(y, x)
        r /= 1 + 0.075 * _ease((z - 0.85) / 0.5) * math.cos(5 * t + math.pi / 2)
        out = next((p[0] + (q[0] - p[0]) * (z - p[1]) / max(1e-6, q[1] - p[1]) for p, q in zip(A, A[1:]) if p[1] <= z <= q[1]), 0.955)
        inner = z > 0.55 and r < out - 0.025
        if not inner:
            return _mix(GOLD_DK, GOLD, 0.35 + 0.6 * z)
        return _mix("#4a1f2a", "#ec8a6c", (r - 0.30) / 0.55)
    _paint(ob, col, rough=0.4)


def _mach(k, mood="day", talk=False, open_=False):
    """둥근 구리 주전자 기계 (원점 = 바닥 가운데)."""
    ob = _crisp(_lathe(k, [(0, 0.30)] + _curve(_BODY, 9), COPPER, sides=192, rough=0.32, scale=(1, _SY, 1)), 60)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    cut = [f for f in bm.faces if (lambda c: c.y > 0 and math.hypot(c.x, c.z - _DZ) < _DR + 0.20)(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=cut, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    _paint(ob, lambda x, y, z: _mix(COPPER_DK, COPPER_HI, 0.28 + 0.052 * z + 0.12 * _ease((y + 1) / 4)), rough=0.32)
    # 받침, 띠, 뚜껑 꼭지
    _crisp(_lathe(k, [(0, 0), (3.30, 0), (3.38, 0.06), (3.38, 0.24), (3.28, 0.34), (0, 0.34)], GLASS_DK, sides=128, rough=0.5, scale=(1, 0.86, 1)), 50)

    def band(z, r, w, col):
        P = [(r * math.cos(TAU * i / 72), _SY * r * math.sin(TAU * i / 72), z) for i in range(73)]
        _stube(k, P, w, col, n=1, sides=14, rough=0.3)
    band(8.52, 2.05, 0.15, GOLD)
    k.sphere(1.0, (0, 0, 9.20), GOLD, scale=(0.72, 0.62, 0.22), rough=0.3)
    k.sphere(0.40, (0, 0, 9.66), GOLD, rough=0.3)
    # 주둥이 (화면 오른쪽)
    _stube(k, [(-3.05, 0, 4.5), (-3.75, 0, 4.85), (-4.02, 0, 5.7), (-4.18, 0, 6.45), (-4.52, 0, 6.95)], [0.62, 0.52, 0.40, 0.34, 0.36], COPPER, n=10, sides=32, rough=0.32)
    k.torus(0.38, 0.11, (-4.52, 0, 6.95), GOLD, seg=48, ring=14, rot=(0, -36, 0), rough=0.3)
    _pivot(k, "hole", (-4.55, 0, 6.99), lambda q: q.sphere(1.0, (0, 0, 0), "#4a2a22", scale=(0.32, 0.32, 0.10), rough=0.8), rot=(0, -36, 0))
    # 태엽 (화면 왼쪽): x 축 둘레로 48 에 반 바퀴 (모양이 같아 이어짐)

    def key(q):
        _stube(q, [(-0.75, 0, 0), (0.0, 0, 0), (0.62, 0, 0)], 0.17, GOLD_DK, n=3, sides=20, rough=0.35)
        q.sphere(0.30, (0.62, 0, 0), GOLD, rough=0.3)
        for s in (1, -1):
            q.torus(0.62, 0.17, (0.62, 0, 0.82 * s), GOLD, seg=56, ring=16, rot=(90, 0, 0), rough=0.3)
    k.torus(0.34, 0.12, (3.60, 0, 4.7), GOLD_DK, seg=48, ring=14, rot=(0, 90, 0), rough=0.35)
    kp = _pivot(k, "key", (4.05, 0, 4.7), key)
    if mood == "quiet":                                       # 멈칫: 태엽이 살짝 떨기만 함
        _loop48(kp, "rotation_euler", [(f, (20 + 2.5 * math.sin(TAU * (f - 1) / 12), 0, 0)) for f in range(1, 50, 3)], deg=True)
    else:
        _keys(kp, "rotation_euler", [(1, (0, 0, 0)), (481, (1800, 0, 0))], "LINEAR", deg=True)
    # 얼굴
    for s in (1, -1):
        if mood == "quiet":
            L = [(1, 5), (24, 0), (49, 5)]
        else:
            L = [(1, 65), (17, 65), (19, -72), (20, -72), (22, 65), (27, 65), (29, -72), (31, 65), (49, 65)]
        _pivot(k, "eye", (1.38 * s, 1.92, 7.55), lambda q: _eye(q, s, L), rot=(4, 0, -5 * s))
        _pivot(k, "cheek", (2.34 * s, 1.93, 6.22), lambda q: q.sphere(1.0, (0, 0, 0), "#e8886a", scale=(0.44, 0.12, 0.27), rough=0.6), rot=(0, 0, -38 * s))
    h = _pivot(k, "horn", (0, 2.52, 6.30), _horn, rot=(-90, 0, 0))
    if talk:
        S = []
        for f in range(1, 50):
            u = 0.5 - 0.5 * math.cos(TAU * 4 * (f - 1) / 48)
            S.append((f, (1.02 - 0.12 * u, 0.62 + 0.52 * u, 0.94 + 0.12 * u)))
        _loop48(h, "scale", S)
    elif mood == "quiet":
        h.scale = (0.80, 0.72, 0.90)
    # 배의 둥근 문틀과 디딤돌
    _pivot(k, "frame", (0, 0, _DZ), lambda q: _ring(q, [(_DR + 0.02, 1.30), (_DR + 0.44, 1.30), (_DR + 0.44, 3.12), (_DR + 0.36, 3.22), (_DR + 0.08, 3.22), (_DR + 0.02, 3.16)], GOLD), rot=(-90, 0, 0))
    k.torus(_DR + 0.24, 0.17, (0, 3.20, _DZ), GOLD_HI, seg=128, ring=16, rot=(90, 0, 0), rough=0.3)
    _bevel(_prism(k, [(1.75 * math.cos(math.pi * i / 24), 2.75 + 1.75 * math.sin(math.pi * i / 24)) for i in range(25)] + [(-1.75, 2.45), (1.75, 2.45)], 0.25, GLASS_DK, "xy", 0.125, rough=0.5), 0.05)

    def leaf(q):                                              # 원점 = 경첩(+x 쪽), 문은 -x 로 뻗음
        def dome(e):
            _crisp(_lathe(e, [(0, -0.14), (_DR - 0.10, -0.14), (_DR - 0.05, -0.08), (_DR - 0.05, 0.06), (_DR - 0.14, 0.14), (1.90, 0.18), (1.78, 0.12), (0, 0.24)], COPPER, sides=112, rough=0.35), 40)
            e.torus(1.84, 0.10, (0, 0, 0.17), GOLD, seg=96, ring=14, rough=0.3)
        _pivot(q, "disc", (-_DR, 0, 0), dome, rot=(-90, 0, 0))
        _bevel(_prism(q, _star(1.12, -_DR, -0.05), 0.24, GOLD, "xz", 0.34, rough=0.3), 0.08)
        q.sphere(0.21, (-2 * _DR + 0.42, 0.34, 0), GOLD_HI, rough=0.3)
        for z in (0.95, -0.95):
            _stube(q, [(0.02, 0.10, z - 0.26), (0.02, 0.10, z), (0.02, 0.10, z + 0.26)], 0.13, GOLD_DK, n=2, sides=16, rough=0.4)
    d = _pivot(k, "door", (_DR, 3.10, _DZ), leaf)
    if open_:
        A = [(1, 0), (2, -3), (3, -9), (4, -18), (5, -29), (6, -41), (7, -54), (8, -67), (9, -79), (10, -90), (11, -99), (12, -106), (13, -111), (14, -114), (15, -115.5), (16, -116), (17, -116)]
        _keys(d, "rotation_euler", [(f, (0, 0, a)) for f, a in A], "LINEAR", deg=True)
        # 속: 복숭아빛 둥근 통로
        n, Y = 96, [3.10, 2.2, 1.2, 0.2, -0.8, -1.25, -1.45, -1.5]
        R = [2.55, 2.55, 2.55, 2.52, 2.45, 2.2, 1.5, 0.02]
        V = [(r * math.cos(TAU * i / n), y, _DZ + r * math.sin(TAU * i / n)) for r, y in zip(R, Y) for i in range(n)]
        Fc = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(len(Y) - 1) for i in range(n)]
        t = _crisp(_mesh(k, V, Fc, PEACH, 0.8, 0.30), 60)
        _paint(t, lambda x, y, z: _mix("#d8703f", "#ffb98c", 0.80 - 0.26 * y), rough=0.8, emit=0.30)
        _bevel(_prism(k, [(1.12, 3.05), (1.12, -1.0), (-1.12, -1.0), (-1.12, 3.05)], 0.16, "#c9714a", "xy", 0.66, rough=0.7), 0.03)


def zt_mach(k):
    """기계: 태엽이 돌고 두 번 깜빡임 (48 반복)."""
    _mach(k)


def zt_mach_q(k):
    """조용해진 기계: 눈이 반쯤 감기고 태엽이 살짝 떨기만 함 (48 반복)."""
    _mach(k, "quiet")


def zt_mach_talk(k):
    """말하는 기계: 나팔 입이 뻐끔뻐끔 (48 반복에 네 번)."""
    _mach(k, talk=True)


def zt_mach_open(k):
    """배의 둥근 문이 1 -> 16 에 열리고 속은 복숭아빛 (속바닥 z 0.74, 폭 2.2)."""
    _mach(k, open_=True)


# ================================================================== 황금 승강기
_LW, _LS = 1.82, 5.40                                         # 문 구멍 반폭, 아치가 시작하는 높이 (꼭대기 7.22)


def _arch(w, zs, n=24, z0=0.0):
    """아치 외곽선: 오른쪽 아래 -> 위 -> 왼쪽 아래."""
    return [(w, z0), (w, 0.35 * zs), (w, 0.7 * zs)] + [(w * math.cos(math.pi * i / n), zs + w * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(-w, 0.7 * zs), (-w, 0.35 * zs), (-w, z0)]


def _arch_ring(k, wi, wo, zs, y0, y1, col, bev=0.0, rough=0.35, emit=0.0):
    A, B = _arch(wi, zs), _arch(wo, zs)
    m = len(A)
    V = [(x, y, z) for P, y in ((A, y1), (B, y1), (A, y0), (B, y0)) for x, z in P]
    Fc = []
    for i in range(m - 1):
        a, b = i, i + 1
        Fc += [(a, b, m + b, m + a), (2 * m + a, 3 * m + a, 3 * m + b, 2 * m + b), (a, 2 * m + a, 2 * m + b, b), (m + a, m + b, 3 * m + b, 3 * m + a)]
    Fc += [(0, m, 3 * m, 2 * m), (m - 1, 3 * m - 1, 4 * m - 1, 2 * m - 1)]
    ob = _mesh(k, V, Fc, col, rough, emit, smooth=False)
    return _bevel(ob, bev) if bev else _crisp(ob, 35)


def _lift_door(k, s):
    """문 한 짝 (원점 = 바깥 경첩, 안쪽으로 뻗음). s = 1 화면 왼쪽 문."""
    w = _LW - 0.05

    def half(g, z0, r=0.0):                                   # 가장자리에서 g 만큼 안으로 들인 반쪽 아치
        P = [(-s * (g + (w - 2 * g) * u), z0) for u in (0.0, 0.5, 1.0)]
        R = w - g
        top = [(R * math.cos(math.pi / 2 * (1 - i / 18)), _LS + R * math.sin(math.pi / 2 * (1 - i / 18))) for i in range(19)]
        top = [(x, z) for x, z in top if x >= g]
        P += [(-s * (w - g), _LS + math.sqrt(max(0.0, R * R - g * g)))] + [(-s * (w - x), z) for x, z in top if x > g + 0.02]
        return P if s > 0 else P[::-1]
    _bevel(_prism(k, half(0.02, 0.18), 0.24, GOLD, "xz", 0.0, rough=0.32), 0.05)
    _bevel(_prism(k, half(0.24, 0.45), 0.12, GOLD_HI, "xz", 0.12, rough=0.35), 0.035)
    _bevel(_prism(k, _star(0.72, -s * w / 2, 4.15), 0.18, "#fff0c4", "xz", 0.22, rough=0.35, emit=0.05), 0.06)
    _bevel(_plate(k, w - 0.85, 1.75, 0.10, GOLD, -s * w / 2, 0.19, 1.65, 0.22, 0.35), 0.03)
    _stube(k, [(-s * (w - 0.16), 0.16, 2.95), (-s * (w - 0.16), 0.32, 3.05), (-s * (w - 0.16), 0.32, 3.55), (-s * (w - 0.16), 0.16, 3.65)], 0.065, MILK, n=5, sides=14, rough=0.4)


def _lift(k, open_=False):
    _arch_ring(k, _LW, 2.40, _LS, -0.45, 0.45, GOLD_DK, 0.08)
    _arch_ring(k, _LW + 0.16, 2.24, _LS, 0.30, 0.56, GOLD, 0.05)
    _bevel(k.box((4.98, 1.24, 0.16), (0, 0.06, 0.08), MILK, rough=0.7, bevel=0.0), 0.04)
    _bevel(_prism(k, _star(0.62, 0, 7.66), 0.30, "#fff0c4", "xz", 0.62, rough=0.35, emit=0.08), 0.09)
    for s in (1, -1):
        k.sphere(1.0, (2.10 * s, 0.56, 0.62), GOLD_HI, scale=(0.20, 0.12, 0.20), rough=0.3)
        d = _pivot(k, "door", ((_LW - 0.03) * s, 0.10, 0), lambda q: _lift_door(q, s))
        if open_:
            A = [(1, 0), (2, 3), (3, 9), (4, 18), (5, 30), (6, 44), (7, 59), (8, 73), (9, 85), (10, 95), (11, 102), (12, 106), (13, 108), (14, 109), (15, 109)]
            _keys(d, "rotation_euler", [(f, (0, 0, -s * a)) for f, a in A], "LINEAR", deg=True)
    if not open_:                                             # 문틈으로 뒤가 비치지 않게
        _prism(k, _arch(_LW + 0.10, _LS), 0.10, GOLD_DK, "xz", -0.22, rough=0.5)
    if open_:                                                 # 안: 우유색 둥근 방, 하늘색 아랫벽
        t = _arch_ring(k, 2.16, 2.36, _LS, -3.10, -0.40, MILK, 0, 0.8, 0.10)
        _paint(t, lambda x, y, z: _mix(MILK_DK, MILK, 0.75 + 0.2 * y + 0.03 * z), rough=0.8, emit=0.10)
        _bevel(_prism(k, _arch(2.30, _LS), 0.14, MILK, "xz", -3.10, rough=0.8, emit=0.12), 0.03)
        _bevel(_plate(k, 4.0, 2.2, 0.14, SKY, 0, -2.98, 1.32, 0.10, 0.8, 0.05), 0.03)
        _stube(k, [(-1.95, -2.80, 2.62), (0, -2.80, 2.62), (1.95, -2.80, 2.62)], 0.10, GOLD, n=2, sides=18, rough=0.3)
        _bevel(_prism(k, _star(0.80, 0, 4.75), 0.16, GOLD, "xz", -2.96, rough=0.35), 0.05)
        _bevel(k.box((4.1, 2.70, 0.14), (0, -1.74, 0.09), SKY_DK, rough=0.8, bevel=0.0), 0.03)
        k.sphere(1.0, (0, -1.7, 7.42), "#fff0c4", scale=(0.60, 0.60, 0.20), rough=0.5, emit=0.9)


def zt_lift(k):
    """닫힌 황금 승강기: 둥근 아치 문 두 짝에 큰 별 하나씩 (폭 4.8, 높이 8.4)."""
    _lift(k)


def zt_lift_open(k):
    """1 -> 14 에 두 문이 앞으로 활짝 열림. 안은 우유색 둥근 방 (깊이 2.7)."""
    _lift(k, True)


def zt_lift_in(k):
    """승강기 안 (폭 10, 깊이 y -3 ~ 13, 높이 12.5): 뒤벽, 옆벽, 천장, 바닥. 인물은 (0, 0, 0) 둘레."""
    W, H, Y0, Y1 = 5.0, 12.0, -3.0, 13.0
    _bevel(_plate(k, 2 * W + 0.6, H + 0.6, 0.30, MILK, 0, Y0 - 0.15, H / 2, 0.05, 0.85, 0.05), 0.03)
    _bevel(k.box((2 * W + 0.6, Y1 - Y0, 0.30), (0, (Y0 + Y1) / 2, -0.15), SKY_DK, rough=0.8, bevel=0.0), 0.03)
    k.box((2 * W + 0.6, Y1 - Y0, 0.30), (0, (Y0 + Y1) / 2, H + 0.45), MILK, rough=0.9, bevel=0.0)
    for s in (1, -1):
        k.box((0.30, Y1 - Y0, H + 0.3), (s * (W + 0.15), (Y0 + Y1) / 2, H / 2 + 0.15), MILK, rough=0.85, bevel=0.0)
        _bevel(k.box((0.16, Y1 - Y0 - 0.2, 2.6), (s * (W - 0.02), (Y0 + Y1) / 2, 1.35), SKY, rough=0.8, bevel=0.0), 0.04)
        _stube(k, [(s * (W - 0.34), Y0 + 0.1, 2.95), (s * (W - 0.34), 5, 2.95), (s * (W - 0.34), Y1, 2.95)], 0.12, GOLD, n=2, sides=18, rough=0.3)
        for y in (0.6, 5.2):
            _bevel(k.box((0.14, 0.62, H - 3.4), (s * (W - 0.03), y, 3.2 + (H - 3.4) / 2), GOLD, rough=0.4, bevel=0.0), 0.05)
        _crisp(_lathe(k, [(0, 0.0), (0.46, 0.0), (0.50, 0.08), (0.44, 0.40), (0.38, 0.55), (0.38, H - 0.9), (0.46, H - 0.6), (0.50, H - 0.3), (0, H - 0.25)], GOLD, center=(s * (W - 0.55), Y0 + 0.62, 0), sides=56, rough=0.35), 50)
    _bevel(_plate(k, 2 * W - 0.1, 2.6, 0.16, SKY, 0, Y0 + 0.02, 1.35, 0.05, 0.8), 0.04)
    _stube(k, [(-W + 0.6, Y0 + 0.42, 2.95), (0, Y0 + 0.42, 2.95), (W - 0.6, Y0 + 0.42, 2.95)], 0.13, GOLD, n=2, sides=18, rough=0.3)
    for x in (-2.6, 0, 2.6):
        k.sphere(1.0, (x, Y0 + 0.24, 2.95), GOLD_DK, scale=(0.13, 0.26, 0.13), rough=0.35)
    _pivot(k, "arch", (0, Y0 + 0.12, 3.35), lambda q: (_bevel(_prism(q, _arch(3.15, 3.6), 0.14, "#fbf3e2", "xz", 0.0, rough=0.8, emit=0.05), 0.03), _arch_ring(q, 3.05, 3.40, 3.6, -0.05, 0.22, GOLD, 0.06)))
    _bevel(_prism(k, _star(1.75, 0, 6.75), 0.26, GOLD, "xz", Y0 + 0.36, rough=0.35), 0.09)
    k.sphere(1.0, (0, 1.6, H + 0.26), "#fff0c4", scale=(1.9, 1.9, 0.34), rough=0.5, emit=1.0)
    k.torus(1.95, 0.18, (0, 1.6, H + 0.22), GOLD, seg=80, ring=16, rough=0.3)
    k.cyl(3.1, 0.10, (0, 0.9, 0.05), SKY, sides=96, rough=0.95, bevel=0.03)
    k.torus(2.75, 0.07, (0, 0.9, 0.10), GOLD_HI, seg=96, ring=12, rough=0.6)


# ================================================================== 책상, 벽보
def zt_desk(k):
    """1인용 책상과 걸상 (원점 = 앉는 사람 자리. 걸상 윗면 z 1.22, 책상 y 0.85 ~ 2.55, 윗면 z 2.42)."""
    _crisp(_lathe(k, [(0, 0.98), (0.70, 0.98), (0.80, 1.04), (0.80, 1.14), (0.70, 1.21), (0, 1.22)], SKY, sides=72, rough=0.8), 50)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        _stube(k, [(0.72 * math.cos(a), 0.72 * math.sin(a), 0.05), (0.60 * math.cos(a), 0.60 * math.sin(a), 0.5), (0.48 * math.cos(a), 0.48 * math.sin(a), 1.0)], [0.10, 0.10, 0.12], WOOD_DK, n=3, sides=16, rough=0.6)
    _bevel(_prism(k, [(x, y + 1.70) for x, y in _round_rect(3.30, 1.70, 0.28, 8)], 0.18, WOOD, "xy", 2.33, rough=0.55), 0.06)
    for s in (1, -1):
        for y in (1.10, 2.30):
            _stube(k, [(1.38 * s, y, 0.06), (1.34 * s, y, 1.2), (1.28 * s, y, 2.26)], [0.11, 0.115, 0.13], MILK, n=3, sides=18, rough=0.6)
            k.sphere(1.0, (1.38 * s, y, 0.08), GOLD, scale=(0.15, 0.15, 0.09), rough=0.4)
        _stube(k, [(1.36 * s, 1.10, 0.62), (1.36 * s, 1.70, 0.62), (1.36 * s, 2.30, 0.62)], 0.08, MILK, n=2, sides=14, rough=0.6)
    _stube(k, [(-1.33, 2.30, 1.60), (0, 2.30, 1.60), (1.33, 2.30, 1.60)], 0.09, MILK, n=2, sides=14, rough=0.6)
    _bevel(_prism(k, _star(0.36, 0, 1.60), 0.20, GOLD, "xz", 2.42, rough=0.35), 0.05)
    # 책상 위의 시험지와 연필
    _pivot(k, "paper", (0.10, 2.02, 2.44), lambda q: _exam(q, 0.92, 1.12, rows=3), rot=(90, 0, 174), scale=1.0)
    _pivot(k, "pencil", (-1.02, 1.66, 2.51), lambda q: _pencil(q, 0.9), rot=(90, 0, 16), scale=0.55)


def _crown(k, x, z, s, y=0.0):
    P = [(-0.62, 0), (0.62, 0), (0.72, 0.62), (0.34, 0.34), (0.0, 0.80), (-0.34, 0.34), (-0.72, 0.62)]
    _bevel(_prism(k, [(x + a * s, z + b * s) for a, b in P], 0.12, GOLD, "xz", y, rough=0.4), 0.035)
    for a, b in ((0.72, 0.68), (0, 0.86), (-0.72, 0.68)):
        k.sphere(1.0, (x + a * s, y, z + b * s), RED, scale=(0.12 * s, 0.09, 0.12 * s), rough=0.4)


def zt_poster(k):
    """벽보 "임금님 오시는 날" (폭 4.4, 높이 5.6, 원점 = 아래 가운데, 뒷면 y 0)."""
    _bevel(_plate(k, 4.4, 5.6, 0.20, GOLD, 0, 0.10, 2.8, 0.30, 0.4), 0.06)
    _bevel(_plate(k, 3.96, 5.16, 0.14, SKY, 0, 0.19, 2.8, 0.20, 0.85), 0.03)
    _bevel(_plate(k, 3.60, 4.80, 0.14, PAPER, 0, 0.25, 2.8, 0.14, 0.9), 0.03)
    _crown(k, 0, 3.92, 1.05, 0.36)
    G._text(k, "임금님", (0, 0.35, 2.74), 1.12, RED, emit=0.0, extrude=0.045)
    G._text(k, "오시는 날", (0, 0.35, 1.68), 0.84, INK, emit=0.0, extrude=0.045)
    for x in (-1.05, 0, 1.05):
        _bevel(_prism(k, _star(0.24, x, 0.86), 0.10, GOLD, "xz", 0.35, rough=0.4), 0.03)


# ================================================================== 시험지, 연필, 편지
def _slash(k, x, z, w, y, star=True, R=0.13, r=0.042):
    """빨간 빗금: 화면 왼쪽 아래에서 오른쪽 위로, 끝에 별 (x, z = 가운데)."""
    _stube(k, [(x + 0.50 * w, y, z - 0.13), (x + 0.10 * w, y, z - 0.03), (x - 0.24 * w, y, z + 0.06), (x - 0.50 * w, y, z + 0.17)], [r * 0.9, r * 1.1, r, r * 0.8], RED, n=5, sides=12, rough=0.7)
    if star:
        _bevel(_prism(k, _star(R, x - 0.50 * w - 0.10, z + 0.23), 0.07, RED, "xz", y + 0.02, rough=0.6), 0.02)


def _digit(k, ch, x, z, s, y):
    """손글씨 붓선 숫자 0, 9 (x, z = 가운데, 높이 s)."""
    r = 0.075 * s
    if ch == "0":
        P = [(0.29 * math.cos(a) + 0.05 * math.sin(a), 0.44 * math.sin(a)) for a in [math.radians(100 + 360 * i / 24) for i in range(25)]]
        P = P[:-1] + [(P[-1][0] + 0.03, P[-1][1] + 0.05)]
    else:
        P = [(0.24 * math.cos(a), 0.20 + 0.225 * math.sin(a)) for a in [math.radians(8 + 352 * i / 16) for i in range(17)]]
        P += [(0.235, 0.05), (0.20, -0.20), (0.10, -0.45)]
    _stube(k, [(x - u * s, y, z + v * s) for u, v in P], r, RED, n=2, sides=14, rough=0.6)


def _exam(k, W, H, rows=4, score=None, marks=(), star=False, wrong=None):
    """시험지 한 장 (원점 = 아래 가운데, 앞 = +y). 굵은 문제 줄과 동그라미 다섯."""
    q = W / 2.2
    _bevel(_plate(k, W, H, 0.07, EDGE, 0, 0, H / 2, 0.10 * q, 0.9), 0.02)
    _bevel(_plate(k, W - 0.20 * q, H - 0.20 * q, 0.07, PAPER, 0, 0.045, H / 2, 0.06 * q, 0.9), 0.015)
    y = 0.120
    top = H - (0.98 if score else 0.36) * q
    step = (top - 0.30 * q) / rows
    pick = (1, 3, 0, 4, 2)
    if score:                                                 # 이름 칸
        _bevel(_plate(k, 0.72 * q, 0.12 * q, 0.05, GRAY, 0.58 * q, y - 0.01, H - 0.40 * q, 0.05 * q, 0.9), 0.012)
        _bevel(_plate(k, 0.50 * q, 0.12 * q, 0.05, GRAY, 0.69 * q, y - 0.01, H - 0.64 * q, 0.05 * q, 0.9), 0.012)
    for i in range(rows):
        z = top - step * (i + 0.24)
        w = (1.62, 1.40, 1.55, 1.30)[i % 4] * q
        _bevel(_plate(k, w, 0.105 * q, 0.05, GRAY, (0.86 * q - w / 2), y - 0.01, z, 0.05 * q, 0.9), 0.012)
        for j in range(5):
            x, zz = (0.72 - 0.36 * j) * q, z - 0.225 * q
            k.torus(0.088 * q, 0.026 * q, (x, y - 0.01, zz), "#8b8780", seg=28, ring=10, rot=(90, 0, 0), rough=0.9)
            if score and j == pick[i % 5]:
                k.sphere(1.0, (x, y - 0.01, zz), INK, scale=(0.075 * q, 0.035, 0.075 * q), rough=0.8)
        if i in marks:
            _slash(k, 0.02 * q, z - 0.13 * q, 1.30 * q, y + 0.075, star, 0.135 * q, 0.044 * q)
    if score:
        s = 0.62 * q
        cx = -0.62 * q if len(score) == 1 else -0.52 * q
        for i, ch in enumerate(score):
            _digit(k, ch, cx + ((len(score) - 1) / 2 - i) * 0.68 * s, H - 0.55 * q, s, y + 0.03)
        if star:
            _bevel(_prism(k, _star(0.135 * q, cx + 0.42 * q, H - 0.36 * q), 0.07, RED, "xz", y + 0.02, rough=0.6), 0.02)


def zt_hsheet0(k):
    """0점 시험지 (두 손 소품, 폭 2.2, 높이 2.75, 빗금마다 누나의 별. 원점 = 오른손, 종이 가운데 x -1.5)."""
    _pivot(k, "sheet", (-1.5, 0, 0), lambda q: _exam(q, 2.2, 2.75, 3, "0", (0, 1, 2), True))


def zt_hsheet99(k):
    """99점 시험지 (두 손 소품, 빗금 하나. 누나가 채점한 것이 아니라 별은 없음)."""
    _pivot(k, "sheet", (-1.5, 0, 0), lambda q: _exam(q, 2.2, 2.75, 3, "99", (1,), False))


def zt_hsheet(k):
    """점수가 안 보이는 시험지 (한 손 소품, 폭 1.5, 높이 1.9, 원점 = 아래 가운데, 앞 +y)."""
    _exam(k, 1.5, 1.88, 4)


def _pencil(k, L=1.0):
    """굵은 연필 (원점 = 가운데, 심이 위(+z)). 하늘색 여섯모 몸, 금빛 띠, 분홍 지우개."""
    P = [(0.17 * math.cos(math.radians(60 * i + 30)), 0.17 * math.sin(math.radians(60 * i + 30))) for i in range(6)]
    a, b = -0.95 * L, 0.75 * L
    _bevel(_prism(k, P, b - a, "#4f8fd6", "xy", (a + b) / 2, rough=0.45), 0.025)
    _crisp(_lathe(k, [(0, b - 0.02), (0.165, b - 0.02), (0.07, b + 0.32), (0, b + 0.32)], "#f1d2a4", sides=40, rough=0.8), 40)
    _crisp(_lathe(k, [(0, b + 0.30), (0.075, b + 0.30), (0.02, b + 0.46), (0, b + 0.47)], INK, sides=28, rough=0.6), 40)
    k.cyl(0.185, 0.22, (0, 0, a - 0.04), GOLD, sides=40, rough=0.35, bevel=0.03)
    k.sphere(1.0, (0, 0, a - 0.16), "#ef9aa6", scale=(0.165, 0.165, 0.17), rough=0.8)


def zt_hpencil(k):
    """큰 연필 (손 소품, 길이 2.6, 원점 = 손 쥐는 곳, 심이 위)."""
    _pivot(k, "p", (0, 0, 0.35), lambda q: _pencil(q, 1.05))


LINES = ("나는 만이 행복해", "여기는 점말 좋아", "밥도 맞있고", "경지도 멋져", "마일 웃어")


def zt_hletter(k):
    """누나의 편지 (두 손 소품, 폭 2.2, 높이 2.5, 남색 다섯 줄. 원점 = 오른손, 가운데 x -1.5)."""
    def f(q):
        W, H = 2.2, 2.5
        _bevel(_plate(q, W, H, 0.07, "#8fbbe4", 0, 0, H / 2, 0.12, 0.9), 0.02)
        _bevel(_plate(q, W - 0.16, H - 0.16, 0.07, LETTER, 0, 0.045, H / 2, 0.08, 0.9), 0.015)
        for i, t in enumerate(LINES):
            ob = G._text(q, t, (0.88, 0.10, 2.02 - 0.42 * i), 0.27, INK, emit=0.0, extrude=0.018, align="LEFT")
    _pivot(k, "letter", (-1.5, 0, 0), f)


def zt_hbox(k):
    """리본 묶은 작은 상자 (손 소품, 폭 1.0, 높이 1.0, 원점 = 바닥 가운데, 손 위에 얹힘)."""
    _bevel(k.box((0.92, 0.92, 0.62), (0, 0, 0.31), MILK, rough=0.8, bevel=0.0), 0.06)
    _bevel(k.box((1.02, 1.02, 0.20), (0, 0, 0.68), SKY, rough=0.8, bevel=0.0), 0.05)
    _bevel(k.box((0.22, 1.12, 0.74), (0, 0, 0.45), RED, rough=0.7, bevel=0.0), 0.04)
    for s in (1, -1):
        _pivot(k, "bow", (0.20 * s, 0, 0.94), lambda q: q.torus(0.17, 0.065, (0, 0, 0), RED, seg=36, ring=12, rot=(90, 0, 0), rough=0.7), rot=(0, 24 * s, 0))
    k.sphere(1.0, (0, 0, 0.90), RED, scale=(0.13, 0.11, 0.11), rough=0.7)


# ------------------------------------------------------------------ 목록
NAMES = ("zt_mach zt_mach_q zt_mach_talk zt_mach_open zt_lift zt_lift_open zt_lift_in zt_desk zt_poster "
         "zt_hsheet0 zt_hsheet99 zt_hsheet zt_hpencil zt_hletter zt_hbox").split()
BUILDERS = {n: G._clean(globals()[n]) for n in NAMES}

_R90 = (-90.0, 0.0, 0.0)
SIZES = {
    "zt_mach": dict(size=(9.9, 7.6, 10.1)), "zt_mach_q": dict(size=(9.9, 7.6, 10.1)), "zt_mach_talk": dict(size=(9.9, 7.6, 10.1)), "zt_mach_open": dict(size=(9.9, 10.6, 10.1)),
    "zt_lift": dict(size=(4.8, 1.3, 8.4)), "zt_lift_open": dict(size=(6.2, 5.2, 8.4)), "zt_lift_in": dict(size=(10.6, 16.0, 12.8)),
    "zt_desk": dict(size=(3.3, 3.4, 2.6)), "zt_poster": dict(size=(4.4, 0.4, 5.6)),
    "zt_hsheet0": dict(size=(2.2, 0.2, 2.75), hand=True, grip=(0.0, -1.55, -1.0), hold_rot=_R90),
    "zt_hsheet99": dict(size=(2.2, 0.2, 2.75), hand=True, grip=(0.0, -1.55, -1.0), hold_rot=_R90),
    "zt_hsheet": dict(size=(1.5, 0.2, 1.9), hand=True, grip=(0.0, -0.10, -1.12), hold_rot=_R90),
    "zt_hpencil": dict(size=(0.4, 0.4, 2.7), hand=True, grip=(0.0, 0.0, -1.10), hold_rot=_R90),
    "zt_hletter": dict(size=(2.2, 0.2, 2.5), hand=True, grip=(0.0, -1.40, -1.0), hold_rot=_R90),
    "zt_hbox": dict(size=(1.1, 1.1, 1.1), hand=True, grip=(0.0, 0.48, -1.0), hold_rot=_R90),
}
