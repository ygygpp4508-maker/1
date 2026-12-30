# -*- coding: utf-8 -*-
"""43편 "레벨 1만 뽑는 길드" 무대 소품과 손 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 지어낸 새싹 길드의 레벨 표지, 도장, 도시락, 장난감 같은 뭉툭한 도구. 실제 작품·상표를 닮지 않음.
글자는 한글과 숫자만 (엔진의 Black Han Sans, OFL).

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (lg_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽. 장면 첫 프레임 = 1.

반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 띄우거나 둥근 면으로. 가는 선·촘촘한 무늬·반투명 재질 없음.
"""
import math
import random

import fk_props as F
import game_props as G
import vt_props as VT

_plate, _prism, _round_rect, _lathe, _mesh = F._plate, F._prism, F._round_rect, F._lathe, F._mesh
_keys, _pivot, _ease = F._keys, F._pivot, F._ease
_curve, _stube, _crisp, _bevel, _ramp, _paint = F._curve, F._stube, F._crisp, F._bevel, F._ramp, F._paint
_wave, _sheet = VT._shape_wave, VT._sheet
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
LEAF, LEAF_HI, STEM, GRASS_DK = "#8cc63f", "#b4de6c", "#5e9a34", "#4c8a3a"
CREAM, CREAM_DK = "#fff1d4", "#dcc79c"
INK, RED, OKG = "#26345e", "#dc2b2b", "#2f9a45"
GOLD, GOLD_DK, GOLD_HI = "#e8b53a", "#b27f1f", "#fbdc86"
CRIM, CRIM_DK = "#b3243c", "#7d1629"
WOOD, WOOD_DK, WOOD_HI = "#a9774a", "#74492b", "#cf9f6c"
BOJA, BOJA_DK, BOJA_HI = "#e8607a", "#b83f58", "#f48a9c"
HAY, HAY_DK, HAY_HI = "#e3b94e", "#b98a30", "#f6da82"
RICE, BEAN = "#fbf4e6", "#2b2430"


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
    P = [((R if i % 2 == 0 else 0.52 * R) * 1.14 * math.sin(math.pi * i / 5), (R if i % 2 == 0 else 0.52 * R) * 1.14 * math.cos(math.pi * i / 5)) for i in range(10)]
    return [(cx + x, cz + z) for x, z in _chaikin(P, 2)]


def _loop48(ob, attr, seq, deg=False):
    """48 프레임 반복을 10바퀴 찍음 (프레임 1 = 49)."""
    for n in range(10):
        _keys(ob, attr, [(f + 48 * n, v) for f, v in seq if n == 0 or f > 1], "LINEAR", deg=deg)


def _ball(k, r, loc, col, sc=(1, 1, 1), rough=0.6, emit=0.0, sides=56, lump=0.0, freq=1.0, seed=0.0, paint=None):
    """매끈한 공 (kit.sphere 보다 촘촘함). lump: 울퉁불퉁한 정도."""
    from mathutils import Vector, noise
    n = sides // 2
    prof = [(math.sin(math.pi * i / n), -math.cos(math.pi * i / n)) for i in range(n + 1)]
    prof[0], prof[-1] = (0, -1), (0, 1)
    ob = _crisp(_lathe(k, prof, col, center=(0, 0, 0), sides=sides, rough=rough, emit=emit), 80)
    for v in ob.data.vertices:
        d = Vector(v.co).normalized()
        q = 1.0
        if lump:
            q += lump * noise.noise(d * freq + Vector((seed, seed * 1.7, -seed)))
        v.co = (loc[0] + d.x * r * sc[0] * q, loc[1] + d.y * r * sc[1] * q, loc[2] + d.z * r * sc[2] * q)
    ob.data.update()
    if paint:
        _paint(ob, paint, rough=rough, **({"emit": emit} if emit else {}))
    return ob


def _sticks(k, S, col, sides=8, rough=0.85, n=5):
    """여러 가닥을 한 물체로: S = [(p0, p1, p2, r0, r1)] (휜 굵은 가닥, 끝은 둥글게 닫음)."""
    from mathutils import Vector
    V, Fc = [], []
    for p0, p1, p2, r0, r1 in S:
        a, b, c = Vector(p0), Vector(p1), Vector(p2)
        rows = []
        for i in range(n + 1):
            t = i / n
            p = a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t * t
            d = ((b - a) * (1 - t) + (c - b) * t).normalized()
            rows.append((p, d, r0 + (r1 - r0) * t))
        rows = [(rows[0][0] - rows[0][1] * r0 * 0.5, rows[0][1], r0 * 0.5)] + rows + [(rows[-1][0] + rows[-1][1] * r1 * 0.5, rows[-1][1], r1 * 0.5)]
        u0 = rows[0][1].orthogonal().normalized()
        base = len(V)
        for p, d, r in rows:
            u = (u0 - d * u0.dot(d)).normalized()
            w = d.cross(u)
            V += [tuple(p + (u * math.cos(TAU * j / sides) + w * math.sin(TAU * j / sides)) * r) for j in range(sides)]
        m = len(rows)
        for i in range(m - 1):
            for j in range(sides):
                x, y = base + i * sides + j, base + i * sides + (j + 1) % sides
                Fc.append((x, y, y + sides, x + sides))
        Fc.append(tuple(base + j for j in range(sides))[::-1])
        Fc.append(tuple(base + (m - 1) * sides + j for j in range(sides)))
    return _crisp(_mesh(k, V, Fc, col, rough), 70)


def _leaf(k, L, W, loc, ang, th, col=LEAF, rough=0.55, bend=0.0, flat=0.0):
    """끝이 둥근 도톰한 떡잎 한 장 (xz 평면, loc = 밑동, ang = 위(+z)에서 -x 쪽으로 기운 각도)."""
    n, m = 30, 9
    a = math.radians(ang)

    def hw(t):
        return W * (math.sqrt(max(0.0, 1 - ((t - 0.60) / 0.40) ** 2)) if t > 0.60 else 0.14 + 0.86 * math.sin(math.pi / 2 * t / 0.60) ** 1.25)
    V, Fc = [], []
    T = [0.0] + [0.60 * i / 12 for i in range(1, 13)] + [0.60 + 0.40 * math.sin(math.pi / 2 * i / (n - 12)) for i in range(1, n - 11)]
    m2 = 2 * m
    for t in T:
        w = max(hw(t), 0.004 * W)
        e = max(th * min(1.0, 0.45 + 1.2 * t) * (w / W) ** 0.5, flat if t < 0.97 else 0.0)
        for j in range(m2):
            q = TAU * j / m2
            c, s = math.cos(q), math.sin(q)
            sx = math.copysign(abs(c) ** 0.8, c)
            sy = math.copysign(abs(s) ** 0.7, s) * (1 - 0.22 * math.exp(-(c / 0.22) ** 2))    # 가운데 잎맥 골
            x, z = sx * w, t * L
            y = sy * e + bend * t * t
            V.append((loc[0] + x * math.cos(a) - z * math.sin(a), loc[1] + y, loc[2] + x * math.sin(a) + z * math.cos(a)))
    r = len(T)
    for i in range(r - 1):
        for j in range(m2):
            Fc.append((i * m2 + j, i * m2 + (j + 1) % m2, (i + 1) * m2 + (j + 1) % m2, (i + 1) * m2 + j))
    Fc += [tuple(range(m2))[::-1], tuple((r - 1) * m2 + j for j in range(m2))]
    ob = _crisp(_mesh(k, V, Fc, col, rough), 60)
    if col != LEAF:                                           # 보자기 자락 등은 부른 쪽에서 칠함
        return ob
    dx, dz = -math.sin(a), math.cos(a)
    _paint(ob, lambda x, y, z: _mix(STEM, LEAF, 0.35 + 2.2 * ((x - loc[0]) * dx + (z - loc[2]) * dz) / L) if (x - loc[0]) * dx + (z - loc[2]) * dz < 0.3 * L else _mix(LEAF, LEAF_HI, 0.55 * (((x - loc[0]) * dx + (z - loc[2]) * dz) / L - 0.3)), rough=rough)
    return ob


def _sprout(k, s, x=0.0, y=0.0, z=0.0, th=0.10, stem=0.34, flat=0.0):
    """떡잎: 끝이 둥근 연두 잎 두 장이 V 로 벌어짐 (x, z = 줄기 밑동, 높이 약 1.15 s)."""
    obs = [_stube(k, [(x, y, z), (x, y, z + 0.5 * stem * s), (x, y, z + stem * s)], [0.075 * s, 0.07 * s, 0.075 * s], STEM, n=4, sides=16, rough=0.6)]
    for q in (1, -1):
        obs.append(_leaf(k, 0.98 * s, 0.31 * s, (x, y, z + (stem - 0.05) * s), 43 * q, th * s, flat=flat))
    if flat:                                                  # 천 양쪽으로 도톰하게 보이게
        for v in obs[0].data.vertices:
            v.co.y = y + (v.co.y - y) * flat / (0.07 * s)
    return obs


def _plank(ob, seed=0.0, n=1.0, a=WOOD_DK, b=WOOD, c=WOOD_HI, rough=0.75, ax=0):
    """낡은 나무의 굵고 부드러운 결 (ax 방향으로 길게)."""
    from mathutils import Vector, noise

    def col(x, y, z):
        p = [x * 1.7 * n, y * 1.7 * n, z * 1.7 * n]
        p[ax] *= 0.16
        return _ramp([(0, a), (0.5, b), (1, c)], 0.55 + 0.62 * noise.noise(Vector(p) + Vector((seed, seed * 2.1, seed * 0.7))))
    return _paint(ob, col, rough=rough)


def _board(k, size, loc, seed=0.0, ax=0, bev=0.05, a=WOOD_DK, b=WOOD, c=WOOD_HI, rot=(0, 0, 0)):
    """잘게 나눈 널 하나 (결을 칠함)."""
    import bmesh
    ob = k.box(size, loc, b, rot=rot, rough=0.75, bevel=0.0)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    big = [i for i in range(3) if size[i] > 0.5]
    for i in big:
        for q in range(1, min(14, int(size[i] / 0.28) + 1)):
            u = min(v.co[i] for v in bm.verts) if q == 1 else u
            U = max(v.co[i] for v in bm.verts)
            cuts = min(14, int(size[i] / 0.28) + 1)
            no = [0, 0, 0]
            no[i] = 1
            co = [0, 0, 0]
            co[i] = u + (U - u) * q / cuts
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)
    bm.to_mesh(ob.data)
    bm.free()
    _bevel(ob, bev)
    _plank(ob, seed, ax=ax, a=a, b=b, c=c)
    return ob


# ================================================================== 레벨 표지
_PW, _PH = 2.2, 0.98


def _panel(k, n, back=None, y=0.0):
    """레벨 판 (원점 = 가운데). back: 뒷면 숫자 (없으면 같은 숫자)."""
    gold = n == 99
    rim, face, ink = (CRIM, "#f5c84c", "#a3142c") if gold else ("#c8a86a", CREAM, INK)
    _bevel(_plate(k, _PW, _PH, 0.24, rim, 0, y, 0, 0.30, 0.6), 0.07)
    for s in (1, -1):
        _bevel(_plate(k, _PW - 0.17, _PH - 0.17, 0.12, face, 0, y + 0.115 * s, 0, 0.23, 0.6, 0.05), 0.04)
        m = n if s > 0 or back is None else back
        z, (a, b) = (0.64, (0.385, -0.575)) if m > 9 else (0.76, (0.255, -0.70))
        G._text(k, "레벨", (a * s, y + 0.215 * s, -0.005), z, ink, emit=0.0, extrude=0.045, yaw=0 if s > 0 else 180)
        G._text(k, str(m), (b * s, y + 0.215 * s, -0.005), z, ink, emit=0.0, extrude=0.045, yaw=0 if s > 0 else 180)


def _float(k, fn):
    p = _pivot(k, "float", (0, 0, 0), fn)
    _loop48(p, "location", [(f, (0, 0, 0.07 * math.sin(TAU * (f - 1) / 48))) for f in range(1, 50, 3)])
    return p


def lg_lv1(k):
    """레벨 1 표지 (폭 2.2, 높이 0.98, 원점 = 가운데, 48 반복으로 살짝 떠 있음. 뒷면에도 글자)."""
    _float(k, lambda q: _panel(q, 1))


def lg_lv2(k):
    """레벨 2 표지."""
    _float(k, lambda q: _panel(q, 2))


def lg_lv99(k):
    """레벨 99 표지: 금색 판에 진홍 글자."""
    _float(k, lambda q: _panel(q, 99))


def lg_lvup(k):
    """레벨 1 판이 1 -> 12 에 빙글 뒤집혀 레벨 2 가 되고 별 여섯이 튐 (24 뒤로는 레벨 2 가 떠 있음)."""
    d = _pivot(k, "flip", (0, 0, 0), lambda q: _panel(q, 1, back=2))
    A = [0, 8, 40, 100, 175, 260, 340, 410, 462, 500, 525, 537, 540]                      # 한 바퀴 반
    _keys(d, "rotation_euler", [(i + 1, (0, 0, a)) for i, a in enumerate(A)], "LINEAR", deg=True)
    S = [(1, 1.0), (3, 0.90), (7, 1.06), (12, 1.20), (15, 1.24), (18, 1.10), (21, 0.97), (24, 1.0)]
    _keys(d, "scale", [(f, (v, v, v)) for f, v in S], "LINEAR")
    L = [(1, (0, 0, 0)), (6, (0, 0, 0.10)), (12, (0, 0, 0.32)), (15, (0, 0, 0.34)), (20, (0, 0, 0.04)), (24, (0, 0, 0))]
    L += [(24 + f, (0, 0, 0.07 * math.sin(TAU * f / 48))) for f in range(3, 385, 3)]
    _keys(d, "location", L, "LINEAR")
    for i in range(6):
        a = math.radians(30 + 60 * i)
        c = (GOLD, LEAF, GOLD_HI)[i % 3]
        p = _pivot(k, "star", (0, 0.05, 0), lambda q: _bevel(_prism(q, _star(0.24), 0.14, c, "xz", 0.0, rough=0.4, emit=0.12), 0.045))
        K, R, Z = [(1, (0, 0.05, 0))], [(1, (0, 0, 0))], [(1, (0, 0, 0))]
        for f in range(8, 25):
            u = _ease((f - 8) / 15.0) ** 0.75
            K.append((f, ((0.7 + 1.35 * u) * math.cos(a) * 1.15, 0.05, (0.25 + 1.15 * u) * math.sin(a) + 0.2 - 0.5 * u * u)))
            R.append((f, (0, 40 * u * (1 if i % 2 else -1), 0)))
            v = 0.0 if f in (8, 24) else min(1.0, (f - 8) / 3.0) * (1.0 if f < 17 else (24 - f) / 7.0)
            Z.append((f, (v, v, v)))
        _keys(p, "location", K, "LINEAR")
        _keys(p, "rotation_euler", R, "LINEAR", deg=True)
        _keys(p, "scale", Z, "LINEAR")


# ================================================================== 큰 도장
def _stamp(k, word, col, dk, tilt):
    """큰 도장 (폭 5, 높이 2.5, 원점 = 가운데). 1 -> 6 에 앞에서 날아와 쿵 찍히고 10 부터 멈춤."""
    def f(q):
        _bevel(_plate(q, 5.0, 2.5, 0.26, col, 0, 0, 0, 0.42, 0.65), 0.08)
        _bevel(_plate(q, 4.46, 1.96, 0.20, CREAM, 0, 0.10, 0, 0.24, 0.75, 0.05), 0.05)
        if word == "탈락":                                     # 획을 가늘게 해서 ㅌ, ㄹ 틈이 작은 화면에서도 보이게
            import lg_close
            lg_close._word(q, word, 0.0, 0.235, 0.0, 2.3, col, th=0.035, tr=0.08, maxw=4.1, emit=0.0, thin=0.029)
        else:
            G._text(q, word, (0, 0.27, -0.02), 1.86, col, emit=0.0, extrude=0.07)
    p = _pivot(k, "stamp", (0, 0, 0), f)
    S = [(1, 1.9), (2, 1.78), (3, 1.55), (4, 1.26), (5, 0.93), (6, 0.96), (7, 1.05), (8, 1.02), (9, 0.99), (10, 1.0)]
    _keys(p, "scale", [(f, (v, v, v)) for f, v in S], "LINEAR")
    _keys(p, "location", [(1, (0, 1.6, 0.9)), (2, (0, 1.4, 0.75)), (3, (0, 1.0, 0.5)), (4, (0, 0.5, 0.22)), (5, (0, 0, 0)), (6, (0, 0, -0.03)), (7, (0, 0, 0.02)), (8, (0, 0, 0))], "LINEAR")
    _keys(p, "rotation_euler", [(1, (0, tilt * 0.1, 0)), (4, (0, tilt * 0.8, 0)), (5, (0, tilt * 1.15, 0)), (7, (0, tilt * 0.92, 0)), (10, (0, tilt, 0))], "LINEAR", deg=True)


def lg_out(k):
    """빨간 큰 도장 "탈락" (폭 5, 1 -> 6 에 쿵, 충격은 5)."""
    _stamp(k, "탈락", RED, "#9c1717", 7)


def lg_in(k):
    """초록 큰 도장 "합격"."""
    _stamp(k, "합격", OKG, "#1f6d30", -7)


# ================================================================== 깃발, 접수 책상
def _flagcloth(k, W, H, x0, z0, amp=0.16, wl=2.3, th=0.07):
    """떡잎 깃발 천: 깃대 (x0) 에서 화면 오른쪽(-x)으로 펄럭 (48 반복). z0 = 윗변."""
    nx, nz = 48, 26
    kk = TAU / wl

    def fn(x, y, z):
        u = max(0.0, x0 - x)
        a = amp * _ease(u / (0.75 * W)) * (0.55 + 0.45 * u / W)
        p = kk * u + 0.35 * (z0 - z)
        return (0, a * math.cos(p), 0.25 * a * math.cos(p + 0.9)), (0, a * math.sin(p), 0.25 * a * math.sin(p + 0.9))

    def sheet(w, h, ox, oz, t, col):
        P = [[(x0 - ox - w * i / nx, 0, z0 - oz - h * j / nz) for i in range(nx + 1)] for j in range(nz + 1)]
        return _sheet(k, P, t, col, rough=0.9)
    obs = [sheet(W, H, 0, 0, th, LEAF), sheet(W - 0.30 * H / 2, H - 0.26 * H / 2, 0.15 * H / 2, 0.13 * H / 2, th + 0.08, CREAM)]
    s = 0.62 * H
    obs += _sprout(k, s, x0 - W / 2, 0, z0 - H / 2 - 0.56 * s, th=(th / 2 + 0.105) / s, stem=0.36, flat=th / 2 + 0.085)
    for ob in obs:
        _wave(ob, fn)


def _pole(k, h, r, x=0.0, y=0.0, z=0.0, seed=1.0):
    ob = _stube(k, [(x, y, z), (x, y, z + h * 0.5), (x, y, z + h)], [r * 1.12, r, r * 0.92], WOOD, n=12, sides=22, rough=0.7)
    _plank(ob, seed, ax=2)
    _ball(k, r * 1.7, (x, y, z + h + r * 0.9), GOLD, rough=0.35, sides=36)


def lg_flag(k):
    """떡잎 깃발 (높이 7.4, 천 3.4 x 2.2 가 화면 오른쪽으로 펄럭, 48 반복. 원점 = 깃대 밑)."""
    _pole(k, 7.0, 0.13)
    _ball(k, 1.0, (0, 0, 0.06), "#9a938a", (0.62, 0.58, 0.30), rough=0.9, lump=0.16, freq=1.6)
    for z in (4.85, 6.65):
        k.torus(0.17, 0.05, (0, 0, z), GOLD_DK, seg=32, ring=12, rough=0.4)
    _flagcloth(k, 3.4, 2.2, -0.08, 6.85)


def _hand_stamp(k, x, y, z, s=1.0):
    """나무 손잡이 도장 (바닥 z)."""
    _crisp(_lathe(k, [(0, 0), (0.30, 0), (0.32, 0.03), (0.32, 0.14), (0.30, 0.18), (0, 0.18)], RED, center=(x, y, z), sides=48, rough=0.5, scale=(s, s, s)), 45)
    _crisp(_lathe(k, _curve([(0.27, 0.16), (0.24, 0.24), (0.12, 0.34), (0.11, 0.46), (0.19, 0.60), (0.18, 0.74), (0.08, 0.83), (0.0, 0.84)], 5), WOOD_HI, center=(x, y, z), sides=48, rough=0.45, scale=(s, s, s)), 60)


def lg_table(k):
    """접수 책상 (폭 4.4, 깊이 1.7, 윗면 z 1.95, 원점 = 바닥 가운데): 낡은 널, 연두 천, "접수" 판, 작은 떡잎 깃발, 도장."""
    for i in range(3):
        _board(k, (4.4, 0.54, 0.20), (0, -0.57 + 0.57 * i, 1.85), 3.1 * i + 0.4, 0, 0.06)
    for s in (1, -1):
        for y in (-0.58, 0.58):
            _board(k, (0.24, 0.24, 1.76), (1.86 * s, y, 0.88), 1.7 * s + y, 2, 0.05)
        _board(k, (0.16, 0.94, 0.20), (1.86 * s, 0, 0.50), 5 + s, 1, 0.04)
    _board(k, (3.46, 0.16, 0.62), (0, 0.60, 1.38), 8.8, 0, 0.05)
    # 앞으로 늘어진 연두 천
    P = []
    Z = [(-0.86, 2.005), (-0.4, 2.005), (0.1, 2.005), (0.6, 2.005), (0.84, 1.99), (0.925, 1.93), (0.945, 1.82), (0.95, 1.55), (0.95, 1.25), (0.95, 0.95), (0.95, 0.72)]
    n = 40
    for j, (y, z) in enumerate(Z):
        q = max(0.0, (1.85 - z) / 1.1)
        P.append([(1.30 - 2.60 * i / n, y + 0.045 * q * math.cos(5 * math.pi * i / n), z - (0.16 * q * math.cos(TAU * i / n) if j == len(Z) - 1 else 0)) for i in range(n + 1)])
    _sheet(k, P, 0.05, LEAF, rough=0.95)
    _bevel(_plate(k, 1.70, 0.74, 0.12, WOOD_DK, 0, 1.09, 1.36, 0.16, 0.7), 0.04)
    _bevel(_plate(k, 1.54, 0.58, 0.10, CREAM, 0, 1.14, 1.36, 0.10, 0.8), 0.03)
    G._text(k, "접수", (0, 1.225, 1.355), 0.52, INK, emit=0.0, extrude=0.03)
    # 책상 위
    _crisp(_lathe(k, [(0, 0), (0.34, 0), (0.36, 0.05), (0.30, 0.20), (0.14, 0.26), (0, 0.27)], "#9a938a", center=(1.72, -0.15, 1.95), sides=48, rough=0.85), 50)
    _stube(k, [(1.72, -0.15, 2.15), (1.72, -0.15, 2.9), (1.72, -0.15, 3.70)], 0.055, WOOD, n=3, sides=16, rough=0.6)
    _ball(k, 0.095, (1.72, -0.15, 3.74), GOLD, rough=0.35, sides=28)
    _pivot(k, "fl", (1.72, -0.15, 0), lambda q: _flagcloth(q, 1.25, 0.82, -0.03, 3.62, amp=0.07, wl=1.0, th=0.04))
    _crisp(_lathe(k, [(0, 0), (0.44, 0), (0.47, 0.03), (0.47, 0.13), (0.43, 0.17), (0.38, 0.17), (0.36, 0.11), (0, 0.11)], GOLD_DK, center=(-1.72, 0.18, 1.95), sides=56, rough=0.5), 45)
    _ball(k, 1.0, (-1.72, 0.18, 2.06), RED, (0.355, 0.355, 0.06), rough=0.9, sides=44)
    _hand_stamp(k, -1.68, -0.58, 1.95, 0.80)
    for i, (x, w) in enumerate(((0.55, 0.0), (0.52, 4.0))):
        _pivot(k, "paper", (x, 0.12, 2.075 + 0.055 * i), lambda q: _bevel(q.box((0.92, 1.05, 0.05), (0, 0, 0), CREAM if i else CREAM_DK, rough=0.9, bevel=0.0), 0.015), rot=(0, 0, w))
    for j, w in enumerate((0.60, 0.60, 0.40)):
        _bevel(k.box((w, 0.10, 0.03), (0.52 + (0.60 - w) / 2, -0.12 + 0.24 * j, 2.172), "#8f8a94", rough=0.9, bevel=0.0), 0.01)


# ================================================================== 건초, 언덕, 나무, 잔칫상
def lg_hay(k):
    """건초 더미 (폭 4.6, 깊이 3.8, 높이 2.7, 원점 = 바닥 가운데)."""
    from mathutils import Vector, noise
    R = random.Random(431)
    prof = _curve([(2.20, 0.0), (2.26, 0.35), (2.05, 1.0), (1.55, 1.75), (0.85, 2.30), (0.0, 2.48)], 7)

    def rad(z):
        for a, b in zip(prof, prof[1:]):
            if a[1] <= z <= b[1]:
                return a[0] + (b[0] - a[0]) * (z - a[1]) / max(1e-6, b[1] - a[1])
        return 0.0

    def bump(a, z):
        return 1 + 0.075 * noise.noise(Vector((math.cos(a) * 1.8, math.sin(a) * 1.8, z * 1.1 + 4)))
    ob = _crisp(_lathe(k, [(0, 0.0)] + prof, HAY, sides=120, rough=0.95), 80)
    for v in ob.data.vertices:
        a, r = math.atan2(v.co.y, v.co.x), math.hypot(v.co.x, v.co.y)
        q = bump(a, v.co.z)
        v.co.x, v.co.y = r * q * math.cos(a), 0.83 * r * q * math.sin(a)
    _paint(ob, lambda x, y, z: _mix(HAY_DK, HAY, 0.30 + 0.30 * z + 0.5 * noise.noise(Vector((x * 1.3, y * 1.3, z * 0.7)))), rough=0.95)
    S = {HAY_DK: [], HAY: [], HAY_HI: []}
    for i in range(330):
        z0 = 2.44 * (1 - math.sqrt(R.random())) ** 0.8 + 0.10 if i % 9 else R.uniform(1.9, 2.4)
        a = R.uniform(0, TAU)
        da, dz = R.uniform(-0.30, 0.30), R.uniform(-0.95, -0.25)

        def pt(t, lift):
            z = min(2.46, max(0.06, z0 + dz * t))
            b = a + da * t
            r = rad(z) * bump(b, z) + lift
            return (r * math.cos(b), 0.83 * r * math.sin(b), z + 0.03)
        e = R.choice((0.05, 0.08, 0.10, 0.26)) if z0 > 0.5 else 0.06
        c = R.choice((HAY_DK, HAY, HAY, HAY_HI, HAY_HI))
        S[c].append((pt(0, 0.02), pt(0.5, 0.075), pt(1.0, e), 0.055, 0.042))
    for c, L in S.items():
        _sticks(k, L, c, sides=7, rough=0.95)
    L = []
    for i in range(34):                                       # 바닥에 흩어진 짚
        a, r = R.uniform(0, TAU), R.uniform(2.05, 2.45)
        x, y, b, q = r * math.cos(a), 0.86 * r * math.sin(a), R.uniform(0, TAU), R.uniform(0.25, 0.42)
        L.append(((x - q * math.cos(b), y - q * math.sin(b), 0.06), (x, y, 0.13), (x + q * math.cos(b), y + q * math.sin(b), 0.06), 0.05, 0.04))
    _sticks(k, L, HAY, sides=7, rough=0.95)


def _tuft(k, x, y, z, s, seed):
    """둥근 풀 한 포기."""
    R = random.Random(seed)
    L = []
    for i in range(7):
        a = TAU * i / 7 + R.uniform(-0.3, 0.3)
        d, h = R.uniform(0.18, 0.34) * s, R.uniform(0.34, 0.56) * s
        L.append(((x + 0.05 * s * math.cos(a), y + 0.05 * s * math.sin(a), z - 0.06), (x + 0.4 * d * math.cos(a), y + 0.4 * d * math.sin(a), z + 0.7 * h), (x + d * math.cos(a), y + d * math.sin(a), z + h), 0.065 * s, 0.03 * s))
    _sticks(k, L, "#7db83e", sides=8, rough=0.85)


def _scope(k, L, r, body=LEAF, ring=GOLD):
    """세 칸 망원경 (원점 = 가운데, +y 가 앞(큰 렌즈), 길이 L, 굵은 쪽 반지름 r)."""
    def f(q):
        a = -L / 2
        P = [(0, a + 0.03), (0.50 * r, a + 0.03), (0.55 * r, a), (0.66 * r, a), (0.70 * r, a + 0.04), (0.66 * r, a + 0.13 * L), (0.56 * r, a + 0.15 * L), (0.56 * r, a + 0.40 * L)]
        _crisp(_lathe(q, P + [(0, a + 0.40 * L)], WOOD_DK, sides=56, rough=0.45), 40)
        _crisp(_lathe(q, [(0, a + 0.36 * L), (0.74 * r, a + 0.36 * L), (0.74 * r, a + 0.66 * L), (0, a + 0.66 * L)], CREAM, sides=56, rough=0.5), 40)
        _crisp(_lathe(q, [(0, a + 0.62 * L), (0.90 * r, a + 0.62 * L), (0.94 * r, L / 2 - 0.05), (0.80 * r, L / 2 - 0.05), (0.80 * r, L / 2 - 0.14), (0, L / 2 - 0.14)], body, sides=64, rough=0.45), 40)
        for u, w in ((0.375, 0.74), (0.645, 0.92)):
            q.torus(w * r, 0.12 * r, (0, 0, a + u * L), ring, seg=56, ring=14, rough=0.3)
        q.torus(0.90 * r, 0.15 * r, (0, 0, L / 2 - 0.05), ring, seg=60, ring=16, rough=0.3)
        _ball(q, 1.0, (0, 0, L / 2 - 0.14), "#7cc4e8", (0.80 * r, 0.80 * r, 0.22 * r), rough=0.12, sides=44)
    _pivot(k, "scope", (0, 0, 0), f, rot=(-90, 0, 0))


def lg_hill(k):
    """망원경 놓인 작은 언덕 (폭 6, 깊이 5, 꼭대기 z 1.0 이 평평. 원점 = 바닥 가운데). 인물은 (0.6, -0.2, 1.0), 망원경은 화면 오른쪽."""
    from mathutils import Vector, noise
    prof = [(3.0, 0.0), (2.95, 0.10), (2.70, 0.42), (2.30, 0.76), (1.90, 0.95), (1.50, 1.0), (0.8, 1.0), (0, 1.0)]
    ob = _crisp(_lathe(k, [(0, 0.0)] + _curve(prof[:6], 6) + prof[6:], LEAF, sides=128, rough=0.95, scale=(1, 0.84, 1)), 80)
    _paint(ob, lambda x, y, z: _mix("#5d9a3c", "#a5d158", 0.10 + 0.62 * z + 0.45 * noise.noise(Vector((x * 0.8, y * 0.8, z)))), rough=0.95)
    for i, (x, y, z, s) in enumerate(((2.35, 0.95, 0.50, 1.0), (-2.45, 0.55, 0.50, 0.9), (1.2, 1.75, 0.55, 1.1), (-1.3, 1.70, 0.58, 0.85), (2.0, -1.1, 0.62, 0.9))):
        _tuft(k, x, y, z, s, 70 + i)
    for i, (x, y, z) in enumerate(((1.85, 1.45, 0.52), (-0.35, 2.0, 0.55), (-2.1, 1.15, 0.52), (2.75, 0.1, 0.36))):       # 유채 느낌의 노란 꽃
        _stube(k, [(x, y, z - 0.1), (x, y, z + 0.2), (x + 0.03, y + 0.02, z + 0.42)], 0.04, STEM, n=3, sides=10, rough=0.8)
        for j in range(4):
            a = TAU * j / 4 + 0.6 * i
            _ball(k, 0.105, (x + 0.03 + 0.11 * math.cos(a), y + 0.02 + 0.05 * math.sin(a), z + 0.46 + 0.11 * math.sin(a)), "#f8d437", (1, 0.75, 1), rough=0.8, sides=20)
        _ball(k, 0.08, (x + 0.03, y + 0.09, z + 0.46), "#e39a22", rough=0.8, sides=20)
    X, Y = -0.95, 0.15
    for a in (90, 210, 330):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        ob = _stube(k, [(X + 0.62 * c, Y + 0.62 * s, 0.98), (X + 0.34 * c, Y + 0.34 * s, 2.0), (X + 0.06 * c, Y + 0.06 * s, 3.0)], [0.10, 0.095, 0.09], WOOD, n=6, sides=18, rough=0.7)
        _plank(ob, a * 0.1, ax=2)
    _crisp(_lathe(k, [(0, 2.88), (0.20, 2.88), (0.23, 2.94), (0.23, 3.10), (0.17, 3.18), (0, 3.18)], GOLD, center=(X, Y, 0), sides=40, rough=0.35), 45)
    _pivot(k, "sc", (X, Y, 3.40), lambda q: _scope(q, 2.3, 0.33), rot=(12, 0, 0))


def lg_tree(k):
    """칠십 년 된 큰 나무 (높이 13.5, 잎 폭 12, 줄기 지름 2.6, 뿌리까지 5. 원점 = 줄기 밑 가운데)."""
    from mathutils import Vector, noise
    prof = _curve([(2.05, 0.0), (1.62, 0.45), (1.30, 1.5), (1.14, 3.2), (1.12, 5.0), (1.28, 6.6), (1.10, 7.6), (0, 8.0)], 9)
    ob = _crisp(_lathe(k, [(0, 0)] + prof, WOOD, sides=144, rough=0.9), 80)
    for v in ob.data.vertices:
        a, r, z = math.atan2(v.co.y, v.co.x), math.hypot(v.co.x, v.co.y), v.co.z
        q = 1 + 0.30 * math.exp(-z / 0.7) * max(0.0, math.cos(5 * a + 0.4)) + 0.045 * math.cos(9 * a + 0.5 * z) + 0.05 * noise.noise(Vector((2 * math.cos(a), 2 * math.sin(a), z * 0.5)))
        v.co.x, v.co.y = r * q * math.cos(a) + 0.16 * math.sin(0.55 * z), r * q * math.sin(a)
    _paint(ob, lambda x, y, z: _ramp([(0, "#5b3a25"), (0.5, "#8a5e3d"), (1, "#b08457")], 0.45 + 0.28 * math.cos(9 * math.atan2(y, x - 0.16 * math.sin(0.55 * z)) + 0.5 * z) + 0.4 * noise.noise(Vector((x, y, z * 0.35)))), rough=0.9)
    for p in ([(0.5, 0.2, 6.0), (2.0, 0.6, 7.3), (3.5, 0.7, 8.6)], [(-0.5, 0.1, 5.6), (-2.1, 0.5, 6.9), (-3.7, 0.5, 8.3)], [(0, -0.3, 6.5), (0.6, -1.6, 8.0), (0.9, -2.8, 9.2)]):
        _plank(_stube(k, p, [0.62, 0.46, 0.30], WOOD, n=8, sides=26, rough=0.9), p[2][0], 0.7, "#5b3a25", "#8a5e3d", "#b08457", 0.9, 0)
    # 옹이 구멍 (약속의 나무)
    _pivot(k, "knot", (0.30, 1.13, 3.55), lambda q: (_ball(q, 1.0, (0, 0, 0), "#4a2d1c", (0.42, 0.16, 0.54), rough=0.95), q.torus(1.0, 0.16, (0, 0, 0), "#a87a4e", seg=64, ring=16, rot=(90, 0, 0), rough=0.9).__setattr__("scale", (0.46, 0.8, 0.58))), rot=(-3, 0, -13))
    C = [(0, 0, 11.3, 2.9), (2.7, 0.4, 10.2, 2.45), (-2.8, 0.3, 10.0, 2.5), (4.3, 0.2, 8.7, 1.8), (-4.4, 0.1, 8.5, 1.8), (1.4, 1.5, 9.6, 2.1), (-1.5, 1.6, 9.5, 2.1), (1.6, -2.0, 9.9, 2.3), (-1.5, -2.1, 9.9, 2.3), (3.2, 1.6, 8.5, 1.45), (-3.2, 1.7, 8.4, 1.45), (0.1, 2.3, 8.8, 1.4)]
    for i, (x, y, z, r) in enumerate(C):
        def col(px, py, pz, x=x, y=y, z=z, r=r):
            d = Vector(((px - x) / r, (py - y) / r, (pz - z) / r))
            return _ramp([(0, "#3f7a33"), (0.45, "#6cab3c"), (1, "#a9d657")], 0.40 + 0.34 * d.z + 0.10 * (pz - 9.5) / 3 + 1.9 * (d.length - 0.93))
        ob = _ball(k, r, (x, y, z), LEAF, (1.0, 0.92, 0.86), rough=0.95, sides=96, paint=None)
        for v in ob.data.vertices:
            d = Vector(((v.co.x - x) / r, (v.co.y - y) / r, (v.co.z - z) / r))
            c = noise.voronoi(d * 2.5 + Vector((i * 3.1, i, 0)))[0][0]
            q = 1.06 - 0.32 * min(1.0, c) ** 1.6
            v.co = (x + d.x * r * q, y + d.y * r * q, z + d.z * r * q)
        ob.data.update()
        _paint(ob, col, rough=0.95)


def _lantern(k, x, y, z, r, col):
    """불 켜진 둥근 종이 등 (z = 가운데)."""
    ob = _ball(k, r, (x, y, z), col, (1, 1, 0.92), rough=0.8, emit=0.9, sides=64)
    for v in ob.data.vertices:
        a = math.atan2(v.co.y - y, v.co.x - x)
        q = 1 - 0.035 * (0.5 + 0.5 * math.cos(10 * a))
        v.co.x, v.co.y = x + (v.co.x - x) * q, y + (v.co.y - y) * q
    for s in (1, -1):
        _crisp(_lathe(k, [(0, -0.07), (0.42 * r, -0.07), (0.46 * r, -0.03), (0.46 * r, 0.03), (0.42 * r, 0.07), (0, 0.07)], WOOD_DK, center=(x, y, z + 0.90 * r * s), sides=36, rough=0.6), 45)
    _stube(k, [(x, y, z - 0.95 * r), (x, y, z - 1.25 * r), (x, y, z - 1.55 * r)], [0.06, 0.05, 0.09], CRIM, n=3, sides=12, rough=0.8)


def _dduk(k, x, y, z, r, beans=True, turn=0.0):
    """콩떡 하나: 하얗고 둥근 떡에 까만 콩 셋 (z = 밑)."""
    _ball(k, r, (x, y, z + 0.80 * r), RICE, (1, 1, 0.80), rough=0.55, sides=56)
    if beans:
        for i in range(3):
            a = math.radians(90 + 120 * i + turn)
            u, w = 0.40 * r * math.cos(a), 0.34 * r * math.sin(a)
            th = math.radians(52)                              # 앞 위쪽을 보는 면에 붙임
            n = (u / r, math.cos(th) * 0.95 - w / r * math.sin(th), 0.80 * (math.sin(th) + w / r * math.cos(th)))
            m = math.sqrt(n[0] ** 2 + n[1] ** 2 + (n[2] / 0.80) ** 2)
            p = tuple(c / m * r * 0.985 for c in n)
            _ball(k, 0.165 * r, (x + p[0], y + p[1], z + 0.80 * r + p[2]), BEAN, (1.12, 0.9, 0.9), rough=0.3, sides=28)


def _bowl(k, x, y, z, r, h, col, rim=None):
    P = [(0, 0), (0.50 * r, 0), (0.54 * r, 0.10 * h), (0.86 * r, 0.50 * h), (r, h), (0.92 * r, h), (0.78 * r, 0.52 * h), (0, 0.30 * h)]
    _crisp(_lathe(k, P, col, center=(x, y, z), sides=64, rough=0.5), 50)
    k.torus(0.96 * r, 0.05 * r + 0.012, (x, y, z + h), rim or col, seg=64, ring=12, rough=0.45)


def lg_feast(k):
    """잔칫상과 등불 (폭 7, 깊이 2.2, 윗면 z 1.75, 등불 줄 z 5.6 ~ 6.4, 원점 = 바닥 가운데)."""
    T = 1.75
    for i in range(3):
        _board(k, (6.6, 0.66, 0.20), (0, -0.70 + 0.70 * i, T - 0.10), 2.3 * i, 0, 0.06)
    for s in (1, -1):
        for y in (-0.70, 0.70):
            _board(k, (0.28, 0.28, T - 0.18), (2.85 * s, y, (T - 0.18) / 2), 1.7 * s + y, 2, 0.05)
        _board(k, (0.18, 1.14, 0.22), (2.85 * s, 0, 0.55), 5 + s, 1, 0.04)
    n = 90
    Z = [(-1.0, T + 0.06), (0, T + 0.06), (0.9, T + 0.06), (1.09, T + 0.04), (1.15, T - 0.03), (1.165, T - 0.15), (1.17, T - 0.4), (1.17, T - 0.66)]
    P = []
    for j, (y, z) in enumerate(Z):
        q = max(0.0, (T - z) / 0.66)
        P.append([(3.05 - 6.10 * i / n, y + 0.05 * q * math.cos(14 * math.pi * i / n), z - (0.10 * (1 - math.cos(14 * math.pi * i / n)) if j == len(Z) - 1 else 0.05 * q * (1 - math.cos(14 * math.pi * i / n)))) for i in range(n + 1)])
    _paint(_sheet(k, P, 0.05, CREAM, rough=0.95), lambda x, y, z: _rgb(LEAF) if z < T - 0.50 and y > 1.0 else _rgb(CREAM), rough=0.95)
    t = T + 0.085
    # 음식: 콩떡 탑, 과일 그릇, 큰 국솥, 동그란 전, 떡꼬치, 수박
    _bowl(k, 0.0, 0.05, t, 0.95, 0.30, WOOD_HI, WOOD)
    for i in range(6):
        a = TAU * i / 6 + 0.5
        _dduk(k, 0.52 * math.cos(a), 0.05 + 0.52 * math.sin(a), t + 0.22, 0.30, a % TAU < math.pi, 20 * i)
    for i in range(3):
        a = TAU * i / 3 + math.pi / 2
        _dduk(k, 0.27 * math.cos(a), 0.05 + 0.27 * math.sin(a), t + 0.60, 0.30, i == 0, 0)
    _dduk(k, 0, 0.05, t + 0.98, 0.31, True, 0)
    _bowl(k, 1.62, 0.18, t, 0.66, 0.44, "#4f8fc0", "#cfe4f4")
    for i, (x, y, z, c, r) in enumerate(((0.28, 0.10, 0.50, "#e5533d", 0.27), (-0.28, 0.12, 0.50, "#f0a02e", 0.26), (0.02, -0.28, 0.52, "#8cc63f", 0.27), (0.02, 0.10, 0.84, "#e5533d", 0.26))):
        _ball(k, r, (1.62 + x, 0.18 + y, t + z), c, (1, 1, 0.94), rough=0.35, sides=40)
        _stube(k, [(1.62 + x, 0.18 + y, t + z + 0.9 * r), (1.64 + x, 0.18 + y, t + z + 1.15 * r), (1.68 + x, 0.18 + y, t + z + 1.35 * r)], 0.028, WOOD_DK, n=2, sides=8)
    _crisp(_lathe(k, _curve([(0.40, 0.0), (0.60, 0.10), (0.68, 0.34), (0.62, 0.56), (0.60, 0.64)], 5) + [(0.54, 0.64), (0.54, 0.52), (0, 0.52)], "#5a4a48", center=(-1.62, 0.05, t), sides=64, rough=0.45), 50)
    for s in (1, -1):
        k.torus(0.15, 0.05, (-1.62 + 0.72 * s, 0.05, t + 0.44), "#5a4a48", seg=28, ring=10, rot=(90, 0, 0), rough=0.45)
    _ball(k, 1.0, (-1.62, 0.05, t + 0.52), "#e88a3a", (0.54, 0.54, 0.07), rough=0.4, sides=48)
    for x, y, c in ((-0.2, 0.12, LEAF), (0.18, -0.1, RICE), (0.02, 0.24, "#e5533d"), (0.2, 0.2, RICE)):
        _ball(k, 0.12, (-1.62 + x, 0.05 + y, t + 0.60), c, (1, 1, 0.6), rough=0.5, sides=24)
    _crisp(_lathe(k, [(0, 0), (0.42, 0), (0.60, 0.07), (0.62, 0.11), (0.56, 0.11), (0.42, 0.06), (0, 0.06)], RICE, center=(2.62, 0.35, t), sides=56, rough=0.45), 50)
    for i in range(3):                                         # 떡꼬치
        x = 2.62 + 0.26 * (i - 1)
        _stube(k, [(x, 0.80, t + 0.20), (x, 0.35, t + 0.20), (x, -0.02, t + 0.20)], 0.032, WOOD_HI, n=2, sides=10)
        for j in range(3):
            _ball(k, 0.125, (x, 0.12 + 0.22 * j, t + 0.20), ("#ef9aa6", RICE, LEAF)[j], rough=0.5, sides=26)
    W = [(0.62 * math.cos(math.pi * i / 20), 0.62 * math.sin(math.pi * i / 20)) for i in range(21)]                    # 반달 수박 두 쪽
    for x, y in ((-2.62, 0.42), (-2.50, -0.05)):
        def melon(q):
            _bevel(_prism(q, W, 0.22, "#3f8f3c", "xz", 0, rough=0.5), 0.03)
            _bevel(_prism(q, [(0.87 * a, 0.87 * b + 0.045) for a, b in W], 0.31, "#f0efc8", "xz", 0, rough=0.6), 0.02)
            _bevel(_prism(q, [(0.74 * a, 0.74 * b + 0.09) for a, b in W], 0.40, "#ea4b4b", "xz", 0, rough=0.5), 0.02)
            for u, w in ((-0.24, 0.24), (0, 0.38), (0.24, 0.24)):
                _ball(q, 0.05, (u, 0.205, w), BEAN, (0.8, 0.6, 1.2), rough=0.4, sides=18)
        _pivot(k, "melon", (x, y, t + 0.02), melon, rot=(0, 0, 0))
    for x, y, c in ((0.98, 0.72, GOLD), (-0.92, 0.76, LEAF), (0.72, -0.72, LEAF), (-0.80, -0.70, GOLD)):                # 나무 잔
        _crisp(_lathe(k, [(0, 0), (0.15, 0), (0.17, 0.03), (0.19, 0.34), (0.145, 0.34), (0.14, 0.24), (0, 0.24)], WOOD_HI, center=(x, y, t), sides=40, rough=0.6), 50)
        k.torus(0.182, 0.03, (x, y, t + 0.17), c, seg=40, ring=10, rough=0.4)
    # 등불 줄
    for s in (1, -1):
        _pole(k, 6.6, 0.12, 3.35 * s, -1.05, 0, s + 3)
        _ball(k, 1.0, (3.35 * s, -1.05, 0.05), "#9a938a", (0.46, 0.44, 0.24), rough=0.9, lump=0.15, freq=1.6, seed=s)
    q = [(3.35 - 6.70 * i / 24, -1.05, 6.45 - 0.62 * (1 - ((i - 12) / 12) ** 2)) for i in range(25)]
    _stube(k, q, 0.045, WOOD_DK, n=1, sides=12, rough=0.8)
    for i, c in zip((3, 7, 12, 17, 21), ("#ffb14a", "#ffd76a", "#ff9a5c", "#ffd76a", "#ffb14a")):
        x, y, z = q[i]
        _stube(k, [(x, y, z), (x, y, z - 0.10), (x, y, z - 0.20)], 0.035, WOOD_DK, n=1, sides=8)
        _lantern(k, x, y, z - 0.62, 0.44, c)


# ================================================================== 손 소품
def _bojagi(k, W, D, H):
    """분홍 물방울 보자기로 싼 납작한 네모 도시락 (원점 = 바닥 가운데, 폭 W, 깊이 D, 높이 H + 매듭)."""
    ob = _ball(k, 1.0, (0, 0, 0), BOJA, rough=0.9, sides=144)
    e = 9.0
    for v in ob.data.vertices:
        x, y, z = v.co
        m = (abs(x) ** e + abs(y) ** e + abs(z) ** e) ** (1 / e)
        x, y, z = x / m, y / m, z / m
        Z = (z + 1) / 2 * H
        r = max(abs(x), abs(y))
        if z > 0.5:                                            # 윗면은 네 귀에서 매듭으로 완만하게 모임
            c = min(abs(x), abs(y)) / max(1e-6, r)
            Z += (0.13 * (1 - r) ** 1.4 + 0.035 * c ** 3 * math.sin(math.pi * min(1.0, r))) * _ease((z - 0.5) / 0.5)
        v.co = (x * W / 2, y * D / 2, Z)
    ob.data.update()
    _paint(ob, lambda x, y, z: _mix(BOJA_DK, BOJA, 0.55 + 0.6 * z / H), rough=0.9)
    # 큼직한 하얀 물방울 (앞뒤 면과 윗면)
    for x, z in ((-0.72, 0.24), (-0.36, 0.45), (0.0, 0.22), (0.36, 0.45), (0.72, 0.24)):
        for s in (1, -1):
            _bevel(_prism(k, [(x + 0.105 * math.cos(TAU * i / 32), z + 0.105 * math.sin(TAU * i / 32)) for i in range(32)], 0.08, "#fffaf0", "xz", s * (D / 2 + 0.005), rough=0.85), 0.018)
    for x, y in ((-0.70, 0.0), (0.70, 0.0), (-0.40, 0.24), (0.40, 0.24), (-0.40, -0.24), (0.40, -0.24)):
        _ball(k, 1.0, (x, y, H + 0.13 * (1 - max(abs(x) / (W / 2), abs(y) / (D / 2))) ** 1.4 + 0.005), "#fffaf0", (0.10, 0.10, 0.035), rough=0.85, sides=32)
    z = H + 0.20
    _ball(k, 1.0, (0, 0, z), BOJA, (0.15, 0.14, 0.12), rough=0.9, sides=44)
    for s in (1, -1):                                         # 매듭의 두 귀 (끝이 뾰족한 천 자락)
        for L, w, a, b, y in ((0.52, 0.17, -66, 0.0, 0.0), (0.36, 0.13, -112, 0.10, 0.07)):
            o = _leaf(k, L, w, (0.06 * s, y, z + 0.01), a * s, 0.075, BOJA, 0.9, bend=b)
            _paint(o, lambda px, py, pz: _mix(BOJA_DK, BOJA_HI, 0.30 + 1.0 * abs(px) / 0.6), rough=0.9)


def lg_hbag(k):
    """분홍 물방울 보자기 도시락 (두 손 소품, 폭 2.02, 깊이 0.95, 높이 0.66 + 매듭. 원점 = 오른손, 가운데 x -1.5)."""
    _pivot(k, "bag", (-1.5, 0, 0.10), lambda q: _bojagi(q, 2.02, 0.95, 0.66))


def lg_hdduk(k):
    """콩떡 하나 (손 소품, 지름 1.0, 원점 = 밑, 손 위에 얹힘)."""
    _dduk(k, 0, 0, 0, 0.50, True, 16)


def lg_hsword(k):
    """뭉툭한 금빛 큰 칼 (손 소품, 길이 4.3, 원점 = 손잡이, 끝이 위(+z)). 날이 없는 장난감 모양."""
    L, w = 3.35, 0.36
    P = [(w * 0.92, 0.0), (w, 0.8), (w * 1.12, L - 0.62)] + [(w * 1.12 * math.cos(a), L - 0.62 + 0.62 * math.sin(a)) for a in [math.pi * i / 20 for i in range(1, 20)]] + [(-w * 1.12, L - 0.62), (-w, 0.8), (-w * 0.92, 0.0)]
    _pivot(k, "blade", (0, 0, 0.62), lambda q: (_bevel(_prism(q, P, 0.26, GOLD, "xz", 0, rough=0.28), 0.10),
                                               _bevel(_prism(q, [(0.40 * x, 0.32 + 0.80 * z) for x, z in P], 0.40, GOLD_HI, "xz", 0, rough=0.3), 0.06)))
    _bevel(_prism(k, [(x, z + 0.52) for x, z in _round_rect(1.55, 0.34, 0.16, 8)], 0.44, CRIM, "xz", 0, rough=0.45), 0.10)
    for s in (1, -1):
        _ball(k, 0.24, (0.80 * s, 0, 0.52), GOLD, rough=0.3, sides=36)
    _stube(k, [(0, 0, -0.52), (0, 0, 0), (0, 0, 0.44)], 0.15, CRIM_DK, n=3, sides=24, rough=0.7)
    for z in (-0.32, -0.02, 0.28):
        k.torus(0.155, 0.045, (0, 0, z), CRIM, seg=36, ring=12, rough=0.6)
    _ball(k, 0.25, (0, 0, -0.66), GOLD, rough=0.3, sides=36)


def lg_hscope(k):
    """망원경 (손 소품, 길이 2.0, 원점 = 밑 가운데, +y 가 앞). 손 위에 얹혀 앞을 봄."""
    _pivot(k, "s", (0, 0.10, 0.25), lambda q: _scope(q, 2.0, 0.29))


def lg_hbroom(k):
    """빗자루 (손 소품, 길이 4.7, 원점 = 손 쥐는 곳, 솔이 아래)."""
    R = random.Random(7)
    ob = _stube(k, [(0, 0, -1.75), (0, 0, -0.2), (0.02, 0, 1.55)], [0.11, 0.105, 0.10], WOOD, n=10, sides=20, rough=0.7)
    _plank(ob, 2.0, ax=2)
    _ball(k, 0.125, (0.02, 0, 1.57), WOOD_HI, rough=0.6, sides=24)
    _crisp(_lathe(k, _curve([(0.13, -1.50), (0.26, -1.66), (0.34, -1.95), (0.46, -2.45), (0.56, -2.86), (0.0, -2.88)], 5), HAY_DK, sides=56, rough=0.95, scale=(1, 0.62, 1)), 70)
    S = {HAY: [], HAY_HI: [], HAY_DK: []}
    for i in range(64):
        a = TAU * (i % 32) / 32 + R.uniform(-0.05, 0.05)
        f = 1.0 if i < 32 else 0.62
        c, s = math.cos(a), 0.62 * math.sin(a)
        e = R.uniform(-0.10, 0.05)
        S[R.choice((HAY, HAY, HAY_HI, HAY_DK))].append(((0.20 * f * c, 0.20 * f * s, -1.62), (0.36 * f * c, 0.36 * f * s, -2.15), (0.62 * f * c, 0.62 * f * s, -3.05 + e), 0.055, 0.045))
    for c, L in S.items():
        _sticks(k, L, c, sides=8, rough=0.95)
    for z, r in ((-1.72, 0.285), (-1.92, 0.335)):
        t = k.torus(r, 0.05, (0, 0, z), CRIM, seg=48, ring=12, rough=0.7)
        t.scale = (1, 0.66, 1)


def _flame(k, s, col_a, col_b, col_c, emit):
    """통통한 불꽃 (원점 = 밑, 높이 약 1.5 s)."""
    prof = _curve([(0.16, 0.0), (0.40, 0.16), (0.50, 0.42), (0.40, 0.78), (0.20, 1.14), (0.06, 1.42)], 7)
    ob = _crisp(_lathe(k, [(0, -0.02)] + prof + [(0, 1.47)], col_a, sides=72, rough=0.9, emit=emit), 85)
    for v in ob.data.vertices:
        x, y, z = v.co
        a, r, h = math.atan2(y, x), math.hypot(x, y), z / 1.47
        r *= 1 + 0.20 * math.cos(3 * a + 2.6 * h) * math.sin(math.pi * min(1, h * 1.05)) ** 1.0
        v.co = ((r * math.cos(a) + 0.13 * math.sin(3.4 * h) * h) * s, r * math.sin(a) * s, z * s)
    ob.data.update()
    _paint(ob, lambda x, y, z: _ramp([(0, col_c), (0.42, col_b), (1, col_a)], 0.10 + 0.80 * z / (1.47 * s) + 0.35 * (abs(x) / (0.5 * s)) ** 2), rough=0.9, emit=emit)
    return ob


def lg_htorch(k):
    """횃불 (손 소품, 길이 3.4, 원점 = 손 쥐는 곳, 불꽃이 위에서 일렁임 48 반복)."""
    ob = _stube(k, [(0, 0, -0.95), (0, 0, 0.0), (0, 0, 0.95)], [0.12, 0.14, 0.18], WOOD, n=8, sides=22, rough=0.8)
    _plank(ob, 4.0, ax=2)
    _crisp(_lathe(k, _curve([(0.17, 0.72), (0.30, 0.82), (0.36, 1.02), (0.34, 1.24), (0.24, 1.34), (0.0, 1.36)], 5), "#8a5a3a", sides=48, rough=0.95), 70)
    for z, r in ((0.90, 0.345), (1.10, 0.370)):
        k.torus(r - 0.02, 0.06, (0, 0, z), "#c99a68", seg=44, ring=12, rough=0.9)
    p = _pivot(k, "fl", (0, 0, 1.22), lambda q: _flame(q, 0.98, "#f0582a", "#ff9c33", "#ffe27a", 1.0))
    S, R = [], []
    for f in range(1, 50, 2):
        a = TAU * (f - 1) / 48
        S.append((f, (1 + 0.05 * math.sin(4 * a), 1 + 0.05 * math.sin(4 * a + 1), 1 + 0.09 * math.sin(4 * a + 2.4) + 0.05 * math.sin(6 * a))))
        R.append((f, (4 * math.sin(2 * a), 6 * math.sin(4 * a + 0.6), 12 * math.sin(2 * a + 1))))
    _loop48(p, "scale", S)
    _loop48(p, "rotation_euler", R, deg=True)


def lg_hfork(k):
    """뭉툭한 쇠스랑 (손 소품, 길이 5.0, 원점 = 손 쥐는 곳, 둥근 갈래 셋이 위)."""
    ob = _stube(k, [(0, 0, -2.3), (0, 0, -0.4), (0, 0, 1.45)], [0.105, 0.11, 0.115], WOOD, n=12, sides=20, rough=0.7)
    _plank(ob, 6.0, ax=2)
    _ball(k, 0.13, (0, 0, -2.32), WOOD_HI, rough=0.6, sides=24)
    C, r = "#8f97a3", 0.105
    _crisp(_lathe(k, [(0, 1.20), (0.17, 1.20), (0.19, 1.25), (0.19, 1.50), (0.13, 1.60), (0, 1.60)], C, sides=36, rough=0.4), 45)
    _stube(k, [(0, 0, 1.45), (0, 0, 2.0), (0, 0, 2.62)], r, C, n=4, sides=20, rough=0.4)
    _ball(k, r * 1.35, (0, 0, 2.66), C, rough=0.4, sides=28)
    for s in (1, -1):
        _stube(k, [(0, 0, 1.62), (0.30 * s, 0, 1.66), (0.50 * s, 0, 1.88), (0.54 * s, 0, 2.2), (0.54 * s, 0, 2.52)], r, C, n=6, sides=20, rough=0.4)
        _ball(k, r * 1.35, (0.54 * s, 0, 2.56), C, rough=0.4, sides=28)


# ------------------------------------------------------------------ 목록
NAMES = ("lg_lv1 lg_lv2 lg_lv99 lg_lvup lg_out lg_in lg_table lg_flag lg_hay lg_feast lg_hill lg_tree "
         "lg_hbag lg_hdduk lg_hsword lg_hscope lg_hbroom lg_htorch lg_hfork").split()
BUILDERS = {n: G._clean(globals()[n]) for n in NAMES}

_R90 = (-90.0, 0.0, 0.0)
SIZES = {
    "lg_lv1": dict(size=(2.2, 0.5, 1.0)), "lg_lv2": dict(size=(2.2, 0.5, 1.0)), "lg_lv99": dict(size=(2.2, 0.5, 1.0)), "lg_lvup": dict(size=(4.8, 2.8, 3.0)),
    "lg_out": dict(size=(5.2, 0.6, 3.1)), "lg_in": dict(size=(5.2, 0.6, 3.1)),
    "lg_table": dict(size=(4.4, 2.1, 3.9)), "lg_flag": dict(size=(4.2, 1.2, 7.4)), "lg_hay": dict(size=(4.8, 4.0, 2.7)), "lg_feast": dict(size=(7.3, 2.6, 7.0)),
    "lg_hill": dict(size=(6.0, 5.0, 4.0)), "lg_tree": dict(size=(12.4, 8.4, 13.8)),
    "lg_hbag": dict(size=(2.1, 1.1, 1.1), hand=True, grip=(0.0, -0.42, -0.95), hold_rot=_R90),
    "lg_hdduk": dict(size=(1.0, 1.0, 0.8), hand=True, grip=(0.0, 0.46, -0.75), hold_rot=_R90),
    "lg_hsword": dict(size=(2.1, 0.5, 4.9), hand=True, grip=(0.0, 0.0, -1.10), hold_rot=_R90),
    "lg_hscope": dict(size=(0.7, 2.1, 0.7), hand=True, grip=(0.0, 0.48, -0.75), hold_rot=_R90),
    "lg_hbroom": dict(size=(1.3, 0.8, 4.8), hand=True, grip=(0.0, 0.0, -1.10), hold_rot=_R90),
    "lg_htorch": dict(size=(1.0, 1.0, 3.7), hand=True, grip=(0.0, 0.0, -1.12), hold_rot=_R90),
    "lg_hfork": dict(size=(1.4, 0.4, 5.1), hand=True, grip=(0.0, 0.0, -1.10), hold_rot=_R90),
}
