# -*- coding: utf-8 -*-
"""41편 "범인이 탐정을 고용했다" 무대 소품과 손 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 지어낸 눈 마을의 유리새, 토끼 발자국, 탐정 살림. 실제 작품·상표를 닮지 않음. 글자 없음.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (yr_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽. 장면 첫 프레임 = 1.

반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 띄우거나 둥근 면으로. 가는 선·촘촘한 무늬·반투명 재질 없음 (유리는 불투명한 깎은 면).
"""
import math
import random

import fk_props as F
import game_props as G
import tw_props as T

_plate, _prism, _round_rect, _lathe, _mesh = F._plate, F._prism, F._round_rect, F._lathe, F._mesh
_keys, _pivot, _ease = F._keys, F._pivot, F._ease
_curve, _stube, _crisp, _bevel, _ramp, _paint, _polar = F._curve, F._stube, F._crisp, F._bevel, F._ramp, F._paint, F._polar
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
GLASS = ("#8fd3ea", "#b9e4f1", "#6fbedb", "#dcedf4", "#a3daec")   # 하늘색과 흰색 깎은 면
CRACK = "#2f6488"
HEART, HEART_HI = "#f9b52c", "#ffe08a"
BUTTON, BUTTON_DK = "#e8b53a", "#a8761f"
PRINT = "#7c8fb8"
WOOD, WOOD_DK, WOOD_HI = "#8a5a3a", "#5f3b28", "#b57d50"
STONE, STONE_DK = "#e6d6b8", "#b89f7c"
GOLD, GOLD_HI = "#d6a443", "#efcb7c"
BERRY, BERRY_DK = "#a43a58", "#6e2039"
TEAL, TEAL_DK, TEAL_HI = "#3f7a74", "#28544f", "#5b9a92"
MUST, CREAM = "#dba83e", "#f3e4c6"
AMBER = "#ffc25a"
IRON = "#4a4452"


# ================================================================== 도우미
def _rgb(c):
    return _ramp([(0, c)], 0)


def _mix(a, b, q):
    q = min(1.0, max(0.0, q))
    return tuple(u + (v - u) * q for u, v in zip(_rgb(a), _rgb(b)))


def _facet(k, V, Fc, cols=GLASS, seed=0, rough=0.22, emit=0.10):
    """깎은 유리 면: 면마다 색을 다르게, 매끈하게 이어 붙이지 않음 (불투명)."""
    r = random.Random(seed)
    last, M = -1, []
    for _ in Fc:
        c = r.choice([q for q in (0, 0, 1, 1, 2, 3, 4) if q != last])
        M.append(c)
        last = c
    return _mesh(k, V, Fc, cols[0], rough, emit, smooth=False, mats=M, extra=cols[1:])


def _ico(fn, sub=2):
    """정이십면체 공의 점마다 fn(x, y, z) -> 새 자리."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    bm.verts.ensure_lookup_table()
    V = [tuple(fn(*v.co)) for v in bm.verts]
    Fc = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    return V, Fc


def _gem(k, pts, th, seed=0, inset=0.55, cols=GLASS, emit=0.10):
    """2D 외곽선(xz 평면)을 앞뒤로 비스듬히 깎은 통통한 유리 조각. th = 가운데 두께."""
    n = len(pts)
    cx, cz = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
    V = [(x, 0.18 * th, z) for x, z in pts] + [(x, -0.18 * th, z) for x, z in pts]
    V += [(cx + (x - cx) * inset, 0.5 * th, cz + (z - cz) * inset) for x, z in pts] + [(cx + (x - cx) * inset, -0.5 * th, cz + (z - cz) * inset) for x, z in pts]
    Fc = []
    for i in range(n):
        j = (i + 1) % n
        Fc += [(i, j, n + j, n + i), (i, 2 * n + i, 2 * n + j, j), (n + i, n + j, 3 * n + j, 3 * n + i)]
    Fc += [tuple(2 * n + i for i in range(n)), tuple(3 * n + i for i in reversed(range(n)))]
    return _facet(k, V, Fc, cols, seed, emit=emit)


def _chaikin(P, it=3):
    for _ in range(it):
        Q = []
        for a, b in zip(P, P[1:] + P[:1]):
            Q += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        P = Q
    return P


def _star(R):
    return _chaikin([((R if i % 2 == 0 else 0.56 * R) * 1.16 * math.sin(math.pi * i / 5), (R if i % 2 == 0 else 0.56 * R) * 1.16 * math.cos(math.pi * i / 5)) for i in range(10)], 3)


def _button(k, R=0.42, th=0.20):
    """별 단추: 끝이 둥근 다섯 갈래 별, 가운데 둥근 테와 실 구멍 둘 (원점 = 가운데, 앞뒤 모두 보임)."""
    _bevel(_prism(k, _star(R), th, BUTTON, "xz", 0.0, rough=0.35, emit=0.06), 0.06)
    for s in (1, -1):
        k.torus(0.40 * R, 0.075 * R, (0, s * th / 2, 0), GOLD_HI, seg=40, ring=12, rot=(90, 0, 0), rough=0.35)
        for x in (-0.15 * R, 0.15 * R):
            k.sphere(1.0, (x, s * (th / 2 + 0.005), 0), BUTTON_DK, scale=(0.085 * R, 0.05, 0.085 * R), rough=0.7)


def _heart_pts(w):
    P = []
    for i in range(48):
        t = TAU * i / 48
        P.append((w / 32 * 16 * math.sin(t) ** 3, w / 32 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) + 1.5)))
    return P


# ================================================================== 유리새
def _head(k, seed=3):
    """머리 (원점 = 머리 가운데): 깎은 공, 둥근 눈, 짧은 부리, 볏 하나."""
    _facet(k, *_ico(lambda x, y, z: (0.40 * x, 0.40 * y, 0.38 * z)), seed=seed)
    for s in (1, -1):
        k.sphere(1.0, (0.205 * s, 0.315, 0.07), "#26304a", scale=(0.085, 0.065, 0.10), rough=0.25)
        k.sphere(1.0, (0.225 * s, 0.375, 0.11), "#ffffff", scale=(0.030, 0.022, 0.034), rough=0.4, emit=0.4)
    V = [(-0.12, 0.33, -0.03), (0.12, 0.33, -0.03), (0, 0.33, 0.08), (0, 0.33, -0.12), (0, 0.62, -0.05)]
    _facet(k, V, [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (0, 3, 1, 2)], ("#f0a25a", "#f6bd7c", "#e08c48", "#f6bd7c", "#f0a25a"), seed=1, rough=0.35, emit=0.05)
    _pivot(k, "crest", (0, -0.06, 0.32), lambda q: _gem(q, [(-0.09, 0), (0.09, 0), (0.12, 0.17), (0.0, 0.34), (-0.12, 0.17)], 0.15, 5), rot=(22, 0, 90))


_WING = [(0.02, 0.24), (0.26, 0.22), (0.42, 0.04), (0.30, -0.16), (0.02, -0.30), (-0.38, -0.30), (-0.80, -0.16), (-0.52, 0.04), (-0.24, 0.18)]
_TAIL = [(-0.09, 0.0), (0.09, 0.0), (0.19, 0.42), (0.14, 0.76), (0.0, 0.90), (-0.14, 0.76), (-0.19, 0.42)]


def _body_fn(x, y, z):
    t = max(0.0, -y)                                          # 꼬리 쪽은 갸름하게 위로
    q = 1 - 0.34 * t * t
    zz = 0.60 + 0.58 * z * q + 0.20 * t * t + 0.05 * max(0.0, y)
    return (0.62 * x * q, 0.68 * y, max(0.05, zz))


def _bird(k, real=True, crack=False, tone=GLASS):
    """통통한 유리새 (원점 = 바닥 가운데, 앞 = +y, 폭 1.5, 높이 1.9). real 이면 가슴에 금빛 심장."""
    V, Fc = _ico(_body_fn)
    _facet(k, V, Fc, tone, seed=11)
    _pivot(k, "head", (0, 0.26, 1.30), lambda q: _head(q))
    for s in (1, -1):                                         # 접은 날개
        _pivot(k, "wing", (0.60 * s, -0.06, 0.70), lambda q: _gem(q, _WING, 0.24, 21), rot=(4, 6 * s, 90 - 8 * s))
    for i, a in enumerate((-33, 0, 33)):                      # 꼬리 세 갈래 (앞에서도 몸 양옆과 머리 뒤로 보이게 부채처럼)
        _pivot(k, "tail", (-0.12 * (1 - i), -0.56 - 0.07 * (i == 1), 0.72), lambda q: _gem(q, _TAIL, 0.17, 31 + i), rot=(50, a, 0), scale=1.25)
    if real:
        def heart(q):
            _bevel(_prism(q, _heart_pts(0.56), 0.20, HEART, "xz", 0.0, rough=0.3, emit=0.28), 0.075)
            q.sphere(1.0, (0.13, 0.095, 0.12), HEART_HI, scale=(0.055, 0.03, 0.045), rough=0.3, emit=0.8)
        _pivot(k, "heart", (0, 0.665, 0.70), heart, rot=(8, 0, 0))
    if crack:
        _cracks(k, V, Fc, ((0.55, 0.75, 0.1, -0.7, 0.72, 0.35), (-0.1, 0.9, 0.1, 0.0, -0.6, 0.7), (0.1, 0.9, 0.05, 0.6, 0.35, -0.6), (-0.25, 0.9, 0.1, -0.6, 0.45, -0.6)), 0.042)


def _cracks(k, V, Fc, ends, r):
    """깎은 면 모서리를 따라가는 굵은 금: 시작 방향에서 끝 방향까지 가장 짧은 길."""
    import heapq
    c = [sum(v[i] for v in V) / len(V) for i in range(3)]
    E = {}
    for f in Fc:
        for a, b in zip(f, f[1:] + f[:1]):
            E.setdefault(a, set()).add(b)
            E.setdefault(b, set()).add(a)

    def near(d):
        n = math.sqrt(sum(q * q for q in d))
        return max(range(len(V)), key=lambda i: sum((V[i][j] - c[j]) * d[j] for j in range(3)) / n / max(1e-6, math.dist(V[i], c)))
    done = set()
    for e in ends:
        a, b = near(e[:3]), near(e[3:])
        D, Pv, H = {a: 0}, {}, [(0, a)]
        while H:
            d, u = heapq.heappop(H)
            if u == b:
                break
            for w in E[u]:
                nd = d + math.dist(V[u], V[w]) ** 1.2
                if nd < D.get(w, 1e9):
                    D[w], Pv[w] = nd, u
                    heapq.heappush(H, (nd, w))
        P = [b]
        while P[-1] != a:
            P.append(Pv[P[-1]])
        new = [i for i in P if i not in done]
        P = [(i, j) for i, j in zip(P, P[1:]) if frozenset((i, j)) not in done]
        done |= set(frozenset(e) for e in P) | set(new)
        for p, q in [(V[i], V[j]) for i, j in P]:
            _stube(k, [p, tuple((x + y) / 2 for x, y in zip(p, q)), q], r, CRACK, n=2, sides=10, rough=0.6)
        for p in [V[i] for i in new]:
            k.sphere(r * 1.12, p, CRACK, rough=0.6)


# ================================================================== 무대 소품
def _cushion(k, w, d, h, z, col, dk, dent=0.30, tassel=True):
    """네모 방석 (바닥 z, 높이 h), 가운데가 살짝 눌림, 네 모서리 금빛 술."""
    def f(a, b, c):
        e = (abs(a / w) ** 3.4 + abs(b / d) ** 3.4) ** (1 / 3.4)
        return 1 / math.sqrt(e * e + (c / (h / 2)) ** 2) * (1 - dent * max(0.0, c) ** 5)
    ob = _polar(k, f, col, (0, 0, z + h / 2), 96, 48, rough=0.85)
    _paint(ob, lambda x, y, zz: _mix(dk, col, 0.55 + 0.45 * _ease(math.hypot(x / w, y / d) / 0.7) - 0.45 * (zz < z + h * 0.42)), rough=0.85)
    if tassel:
        for a in (1, -1):
            for b in (1, -1):
                k.sphere(1.0, (0.86 * w * a, 0.86 * d * b, z + h * 0.48), GOLD_HI, scale=(0.10, 0.10, 0.10), rough=0.4)


def _stand(k):
    """여덟모 호두나무 받침과 크림색 돌기둥, 금빛 테 (폭 2.2, 방석 윗면 2.55)."""
    def octa(r):
        return [(r * math.cos(math.radians(22.5 + 45 * i)), r * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    _bevel(_prism(k, octa(1.12), 0.26, WOOD_DK, "xy", 0.13, rough=0.55), 0.05)
    _bevel(_prism(k, octa(0.96), 0.20, WOOD, "xy", 0.34, rough=0.55), 0.05)
    ob = _crisp(_lathe(k, [(0, 0.40), (0.74, 0.40), (0.78, 0.46), (0.76, 0.58), (0.62, 0.68), (0.56, 0.90), (0.54, 1.30), (0.58, 1.62), (0.72, 1.76), (0.80, 1.82), (0.80, 1.90), (0, 1.90)], STONE, sides=96, rough=0.75), 50)
    _paint(ob, lambda x, y, z: _mix(STONE_DK, STONE, 0.45 + 0.35 * z + (0.16 * math.cos(8 * math.atan2(y, x)) if 0.72 < z < 1.62 else 0)), rough=0.75)
    k.torus(0.62, 0.06, (0, 0, 0.70), GOLD, seg=80, ring=14, rough=0.35)
    k.torus(0.64, 0.06, (0, 0, 1.68), GOLD, seg=80, ring=14, rough=0.35)
    _bevel(_prism(k, octa(1.04), 0.24, WOOD, "xy", 2.00, rough=0.55), 0.06)
    _bevel(_prism(k, octa(1.10), 0.09, GOLD, "xy", 2.00, rough=0.35), 0.03)
    _cushion(k, 0.80, 0.80, 0.42, 2.10, BERRY, BERRY_DK)


def yr_stand(k):
    """전시 받침대, 위에 빈 방석 (폭 2.2, 높이 2.6)."""
    _stand(k)


def yr_stand_bird(k):
    """진짜 유리새가 앉은 받침대 (높이 4.4)."""
    _stand(k)
    _pivot(k, "bird", (0, 0, 2.42), lambda q: _bird(q))


def yr_shards(k):
    """바닥에 흩어진 유리새 조각 (폭 3.2, 깊이 2.2, 높이 0.75): 머리, 날개 둘, 꼬리 셋, 둥근 몸 조각들. 금빛 심장은 없음."""
    _pivot(k, "head", (0.10, 0.30, 0.42), lambda q: _head(q), rot=(10, 34, 24))
    _pivot(k, "wing", (1.02, 0.42, 0.17), lambda q: _gem(q, _WING, 0.24, 21), rot=(90, 0, 30))
    _pivot(k, "wing", (-1.02, -0.38, 0.17), lambda q: _gem(q, _WING, 0.24, 22), rot=(90, 0, 200))
    for i, (x, y, a) in enumerate(((-0.72, 0.62, 74), (0.55, -0.82, -58), (-1.42, 0.40, 14))):
        _pivot(k, "tail", (x, y, 0.13), lambda q: _gem(q, _TAIL, 0.17, 31 + i), rot=(90, 0, a), scale=1.2)
    r = random.Random(41)
    for i, (x, y, s) in enumerate(((-0.55, -0.08, 0.40), (0.78, -0.18, 0.34), (-0.12, -0.62, 0.36), (1.42, -0.30, 0.25), (-0.98, -1.02, 0.24), (0.52, 1.02, 0.25), (-0.38, 1.12, 0.21), (1.34, 1.02, 0.18), (-1.36, -0.12, 0.17), (0.02, -1.16, 0.20))):
        n = 5 + i % 2
        P = [(s * r.uniform(0.82, 1.08) * math.cos(TAU * j / n), s * r.uniform(0.82, 1.08) * math.sin(TAU * j / n)) for j in range(n)]
        th = 0.62 * s + 0.06
        _pivot(k, "shard", (x, y, th / 2 + 0.05), lambda q: _gem(q, P, th, 50 + i, 0.58), rot=(90 + r.uniform(-9, 9), r.uniform(-9, 9), r.uniform(0, 360)))


def _print(k, half=0.0, z0=0.03, z1=0.08):
    """토끼 발자국 하나 (원점 = 발바닥 가운데, 귀가 +y). half: 1 이면 화면 왼쪽(+x) 절반이 문질러져 없어짐."""
    def ell(cx, cy, rx, ry, a=0.0):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return [(cx + rx * math.cos(t) * c - ry * math.sin(t) * s, cy + rx * math.cos(t) * s + ry * math.sin(t) * c) for t in [TAU * i / 40 for i in range(40)]]

    def cut(P, f):                                            # x <= f(y) 만 남김 (물결진 문지른 자국)
        Q = [(min(x, f(y)), y) for x, y in P]
        return Q if max(p[0] for p in Q) - min(p[0] for p in Q) > 0.10 else None
    S = [ell(0, 0, 0.43, 0.40), ell(0.21, 0.79, 0.15, 0.33, -9), ell(-0.21, 0.79, 0.15, 0.33, 9)]
    if half:
        S = [cut(P, lambda y: 0.04 + 0.07 * math.sin(9 * y + 1)) for P in S]
    for P in S:
        if P:
            _bevel(_prism(k, P, z1 - z0, PRINT, "xy", (z0 + z1) / 2, rough=0.9), 0.018)
    if half:                                                  # 닦다 만 붓자국 셋
        for y, L, w in ((0.20, 0.52, 0.075), (-0.04, 0.72, 0.095), (-0.27, 0.42, 0.065)):
            P = [(0.17 + L * u, y + w * math.sin(math.pi * min(1, u * 1.0 + 0.10)) ** 0.6 * s + 0.05 * u) for s, us in ((1, range(0, 17)), (-1, range(16, -1, -1))) for u in [q / 16 * 0.9 for q in us]]
            _bevel(_prism(k, P, 0.045, "#98a5c4", "xy", 0.045, rough=0.9), 0.012)


def yr_track(k):
    """토끼 발자국 여덟 개가 +y 로 걸어감 (폭 2.0, 길이 9, y -4.2 ~ 4.8). 뒤(-y) 넷은 문질러 반만 남음."""
    for i in range(8):
        s = 1 if i % 2 == 0 else -1
        _pivot(k, "print", (0.48 * s, -3.75 + 1.10 * i, 0), lambda q: _print(q, 1.0 if i < 4 else 0.0), rot=(0, 0, -5 * s))


def yr_chair(k):
    """한설의 푹신한 안락의자 (폭 4.3, 깊이 3.4, 높이 4.7. 앉는 면 z 1.40. 팔걸이 윗면 1.80)."""
    def puff(kk, w, d, h, c, col, dk, p=4.0, q=2.6, rough=0.95):
        def f(a, b, e):
            m = (abs(a / w) ** p + abs(b / d) ** p) ** (1 / p)
            return (m ** q + abs(e / h) ** q) ** (-1 / q)
        ob = _polar(kk, f, col, c, 104, 64, rough=rough)
        _paint(ob, lambda x, y, z: _mix(dk, col, 0.55 + 0.55 * _ease((z - c[2] + h) / (1.6 * h))), rough=rough)
        return ob
    for x in (1, -1):                                         # 짧은 나무 다리
        for y in (1.02, -1.12):
            _crisp(_lathe(k, [(0, 0), (0.15, 0), (0.19, 0.05), (0.24, 0.36), (0, 0.36)], WOOD_DK, center=(1.62 * x, y, 0), sides=32, rough=0.5), 50)
    puff(k, 2.0, 1.45, 0.44, (0, -0.08, 0.70), TEAL, TEAL_DK, 6.0, 5.0)
    # 등받이: 위가 둥글고 넓음
    def back(a, b, c):
        return ((abs(a / 1.92) ** 3.2 + abs(c / (1.95 if c > 0 else 1.90)) ** 3.2) ** (2.8 / 3.2) + abs(b / 0.42) ** 2.8) ** (-1 / 2.8)
    _pivot(k, "back", (0, -1.42, 2.70), lambda q: _paint(_polar(q, back, TEAL, (0, 0, 0), 112, 80, rough=0.95), lambda x, y, z: _mix(TEAL_DK, TEAL, 0.62 + 0.20 * z), rough=0.95), rot=(7, 0, 0))
    for x, z in ((-0.72, 3.62), (0.72, 3.62), (0.0, 3.05), (-0.98, 2.60), (0.98, 2.60)):   # 단추 다섯
        y = -1.42 + 0.40 - 0.122 * (z - 2.70)
        k.sphere(1.0, (x, y + 0.015, z), MUST, scale=(0.115, 0.06, 0.115), rough=0.6)
    for s in (1, -1):                                         # 둥근 팔걸이 (앉은 사람 손 아래)
        def arm(a, b, c):
            return ((abs(a / 0.36) ** 2.8 + abs(c / 0.62) ** 2.8) ** (3.4 / 2.8) + abs(b / 1.42) ** 3.4) ** (-1 / 3.4)
        ob = _polar(k, arm, TEAL_HI, (1.80 * s, -0.04, 1.19), 80, 64, rough=0.95)
        _paint(ob, lambda x, y, z: _mix(TEAL_DK, TEAL_HI, 0.35 + 0.65 * _ease((z - 0.7) / 0.9)), rough=0.95)
        k.sphere(1.0, (1.80 * s, 1.365, 1.27), WOOD_HI, scale=(0.17, 0.07, 0.17), rough=0.5)
    puff(k, 1.42, 1.18, 0.24, (0, 0.10, 1.21), MUST, "#a87424", 5.0, 2.6)


def yr_door_in(k):
    """사무실 문이 1 -> 12 에 벌컥 열리고 살짝 튕겨 멈춤 (문틀 폭 4.6, 높이 8.1, 문은 화면 왼쪽 경첩, 방 안 +y 로 열림). 문 뒤는 눈 오는 바깥 판."""
    W, H = 3.5, 7.2
    _bevel(_plate(k, W + 0.7, H + 0.35, 0.10, "#7f9ccc", 0, -0.36, H / 2 + 0.17, 0.05, 0.95, 0.12), 0.02)
    for x, w, h in ((-1.0, 1.5, 1.05), (0.75, 1.9, 0.75), (1.45, 1.0, 1.25)):               # 문밖에 쌓인 눈
        ob = _polar(k, lambda a, b, c: 1 / math.sqrt((a / w) ** 2 + (b / 0.11) ** 2 + (c / h) ** 2), "#c8d6ec", (x * 0.62, -0.26 + 0.012 * x, 0.02), 64, 40, rough=0.95)
        for v in ob.data.vertices:                            # 바닥 아래로 내려가지 않게
            v.co.z = max(0.03, v.co.z)
    for x, z, r in ((-1.0, 5.9, 0.13), (0.3, 6.5, 0.11), (1.2, 5.2, 0.14), (-0.3, 4.6, 0.12), (0.75, 3.7, 0.11), (-1.25, 3.4, 0.13), (-0.55, 2.3, 0.11), (1.3, 2.4, 0.12)):
        k.sphere(1.0, (x, -0.29, z), "#e4ecf7", scale=(r, 0.05, r), rough=0.9, emit=0.1)
    for s in (1, -1):                                         # 문틀
        _bevel(k.box((0.50, 0.92, H + 0.10), (s * (W / 2 + 0.28), 0.0, (H + 0.10) / 2), WOOD_DK, rough=0.6, bevel=0.0), 0.07)
    _bevel(k.box((W + 1.35, 1.02, 0.56), (0, 0.0, H + 0.36), WOOD, rough=0.6, bevel=0.0), 0.09)
    _bevel(k.box((W + 1.62, 1.14, 0.20), (0, 0.0, H + 0.76), WOOD_HI, rough=0.6, bevel=0.0), 0.06)
    _bevel(k.box((W, 0.80, 0.10), (0, 0.02, 0.05), WOOD, rough=0.7, bevel=0.0), 0.03)

    def leaf(q):                                              # 원점 = 경첩, 닫혔을 때 -x 로 뻗음
        w, h = W - 0.10, H - 0.22
        _bevel(_plate(q, w, h, 0.22, "#a9573f", -w / 2 - 0.02, 0, h / 2 + 0.16, 0.05, 0.6), 0.04)
        for s in (1, -1):                                     # 앞뒤 큰 판 둘과 둥근 창
            for z, hh in ((1.55, 2.1),):
                _bevel(_plate(q, w - 0.9, hh, 0.10, "#c27453", -w / 2 - 0.02, s * 0.13, z, 0.16, 0.6), 0.035)
            _bevel(_plate(q, w - 0.9, 0.42, 0.10, "#c27453", -w / 2 - 0.02, s * 0.13, 3.18, 0.14, 0.6), 0.035)
            q.torus(0.80, 0.11, (-w / 2 - 0.02, s * 0.13, 5.05), WOOD_HI, seg=64, ring=14, rot=(90, 0, 0), rough=0.5)
            q.cyl(0.78, 0.08, (-w / 2 - 0.02, s * 0.125, 5.05), "#f6cf80", sides=64, rot=(90, 0, 0), rough=0.6, emit=0.35, bevel=0.0)
            for a in (0, 90):
                q.cyl(0.055, 1.5, (-w / 2 - 0.02, s * 0.185, 5.05), WOOD_HI, sides=16, rot=(0, a, 0), rough=0.5, bevel=0.0)
            q.sphere(0.17, (-w + 0.27, s * 0.30, 3.62), GOLD_HI, rough=0.3)
            q.cyl(0.075, 0.24, (-w + 0.27, s * 0.18, 3.62), GOLD, sides=20, rot=(90, 0, 0), rough=0.3, bevel=0.0)
    d = _pivot(k, "door", (W / 2, 0.40, 0), leaf)
    # +x 경첩에서 -x 로 뻗은 문이 +y 로: z 축 둘레 음의 방향
    A = [(1, 0), (2, -4), (3, -14), (4, -30), (5, -50), (6, -71), (7, -89), (8, -101), (9, -107), (10, -105), (11, -101), (12, -100), (13, -100)]
    _keys(d, "rotation_euler", [(f, (0, 0, a)) for f, a in A], "LINEAR", deg=True)


# ================================================================== 손 소품
def yr_hglass(k):
    """큰 돋보기 (손 소품, 폭 1.6, 높이 2.6, 알은 뚫린 고리, 원점 = 손잡이 가운데, 앞 +y)."""
    _stube(k, [(0, 0, -0.62), (0, 0, -0.45), (0, 0, 0.1), (0, 0, 0.50)], [0.15, 0.17, 0.13, 0.12], WOOD, n=8, sides=24, rough=0.5)
    k.sphere(1.0, (0, 0, -0.64), GOLD, scale=(0.18, 0.18, 0.12), rough=0.35)
    _stube(k, [(0, 0, 0.44), (0, 0, 0.60), (0, 0, 0.74)], [0.15, 0.13, 0.11], GOLD, n=5, sides=20, rough=0.35)
    k.torus(0.68, 0.115, (0, 0, 1.46), GOLD, seg=80, ring=18, rot=(90, 0, 0), rough=0.3)
    k.torus(0.585, 0.055, (0, 0, 1.46), GOLD_HI, seg=80, ring=14, rot=(90, 0, 0), rough=0.3)


def yr_hlamp(k):
    """손등불 (손 소품, 원점 = 손에 쥔 고리 위쪽, 등불이 아래로 매달림. 폭 1.0, 아래로 2.0)."""
    _stube(k, [(-0.36, 0, -0.88), (-0.37, 0, -0.42), (-0.20, 0, -0.10), (0, 0, 0.0), (0.20, 0, -0.10), (0.37, 0, -0.42), (0.36, 0, -0.88)], 0.055, GOLD, n=8, sides=14, rough=0.35)
    _crisp(_lathe(k, [(0, -0.62), (0.13, -0.64), (0.22, -0.74), (0.46, -0.86), (0.50, -0.92), (0.46, -0.98), (0, -0.98)], GOLD, sides=64, rough=0.35), 50)
    g = _polar(k, lambda a, b, c: 1 / math.sqrt((a / 0.355) ** 2 + (b / 0.355) ** 2 + (c / 0.44) ** 2), AMBER, (0, 0, -1.37), 64, 36, rough=0.6, emit=1.0)
    _paint(g, lambda x, y, z: _mix("#ffa63a", "#ffe39a", 1.0 - 1.5 * abs(z + 1.42)), rough=0.6, emit=1.0)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        _stube(k, [(q * math.cos(a), q * math.sin(a), z) for q, z in ((0.40, -0.92), (0.44, -1.20), (0.44, -1.55), (0.40, -1.82))], 0.05, GOLD, n=8, sides=14, rough=0.4)
    _crisp(_lathe(k, [(0, -1.98), (0.44, -1.98), (0.50, -1.93), (0.50, -1.84), (0.44, -1.78), (0, -1.76)], GOLD, sides=64, rough=0.35), 50)


def yr_hbroom(k):
    """빗자루 (손 소품, 원점 = 자루에서 손 쥐는 곳, 솔이 아래. 위로 1.0, 아래로 3.3, 솔 폭 1.5)."""
    _stube(k, [(0, 0, 0.95), (0, 0, 0.3), (0, 0, -1.0), (0, 0, -2.15)], 0.095, WOOD_HI, n=4, sides=20, rough=0.55)
    k.sphere(1.0, (0, 0, 0.95), GOLD, scale=(0.13, 0.13, 0.12), rough=0.4)
    n, m = 96, 14
    V, Fc = [], []
    for j in range(m + 1):
        u = j / m
        w, d, z = 0.17 + 0.60 * u, 0.17 + 0.15 * u, -1.98 - 1.30 * u
        for i in range(n):
            t = TAU * i / n
            q = 1 + 0.09 * _ease(u * 1.5) * math.cos(14 * t)
            V.append((w * q * math.cos(t), d * q * math.sin(t), z + 0.05 * math.cos(7 * t) * (u > 0.95)))
    V += [(0, 0, -1.96), (0, 0, -3.20)]
    Fc = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]
    Fc += [(len(V) - 2, (i + 1) % n, i) for i in range(n)] + [(len(V) - 1, m * n + i, m * n + (i + 1) % n) for i in range(n)]
    ob = _crisp(_mesh(k, V, Fc, "#d9b063", 0.95), 70)
    _paint(ob, lambda x, y, z: _mix("#a87a35", "#e6c37c", 0.45 + 0.35 * (-1.98 - z) + 0.25 * math.cos(14 * math.atan2(y / 0.30, x / 0.72))), rough=0.95)
    for z, w, d in ((-2.10, 0.27, 0.225), (-2.42, 0.42, 0.265)):
        _stube(k, [(w * math.cos(TAU * i / 24), d * math.sin(TAU * i / 24), z) for i in range(25)], 0.06, "#b5533c", n=2, sides=12, rough=0.8)


def yr_hbutton(k):
    """별 단추 (손 소품, 폭 1.0, 원점 = 가운데, 앞 +y)."""
    _button(k, 0.52, 0.24)


def yr_hbird(k):
    """방석에 앉은 진짜 유리새 (두 손 소품. 원점 = 오른손, 방석 가운데 x -1.5, 폭 2.0, 높이 2.0)."""
    def f(q):
        _cushion(q, 0.98, 0.80, 0.42, 0.0, BERRY, BERRY_DK)
        _pivot(q, "bird", (0, 0, 0.31), lambda p: _bird(p), scale=0.84)
    _pivot(k, "set", (-1.5, 0, 0), f)


def yr_hshbird(k):
    """조각을 맞춘 가짜 유리새 (두 손 소품, 나무 쟁반 위. 가슴은 빈 하늘색, 굵은 금. 원점 = 오른손, 가운데 x -1.5)."""
    def f(q):
        _bevel(_prism(q, _round_rect(1.98, 1.60, 0.35, 8), 0.16, WOOD, "xy", 0.10, rough=0.6), 0.05)
        _stube(q, [(x, y, 0.22) for x, y in _round_rect(1.84, 1.46, 0.33, 8)] + [(x, y, 0.22) for x, y in _round_rect(1.84, 1.46, 0.33, 8)[:1]], 0.09, WOOD_HI, n=1, sides=14, rough=0.6)
        _pivot(q, "bird", (0, 0, 0.15), lambda p: _bird(p, real=False, crack=True), scale=0.84)
    _pivot(k, "set", (-1.5, 0, 0), f)


def yr_hmug(k):
    """코코아 머그잔 (손 소품, 폭 1.0, 높이 0.9, 원점 = 바닥 가운데, 손잡이는 화면 왼쪽)."""
    ob = _crisp(_lathe(k, [(0, 0), (0.36, 0), (0.42, 0.05), (0.432, 0.20), (0.433, 0.215), (0.442, 0.45), (0.442, 0.465), (0.43, 0.84), (0.40, 0.88), (0.355, 0.84), (0.35, 0.70), (0, 0.70)], CREAM, sides=80, rough=0.45), 50)
    _paint(ob, lambda x, y, z: _rgb("#c95a48") if 0.21 < z < 0.455 and math.hypot(x, y) > 0.38 else _rgb(CREAM), rough=0.45)
    k.cyl(0.36, 0.06, (0, 0, 0.74), "#6b3f2a", sides=48, rough=0.4, bevel=0.0)
    for x, y, a in ((0.10, 0.06, 15), (-0.12, -0.05, 50)):
        _bevel(k.box((0.17, 0.17, 0.13), (x, y, 0.80), "#fbf1e2", rot=(6, 4, a), rough=0.9, bevel=0.0), 0.045)
    _stube(k, [(0.42, 0, 0.70), (0.62, 0, 0.72), (0.72, 0, 0.50), (0.64, 0, 0.26), (0.42, 0, 0.20)], 0.07, CREAM, n=8, sides=16, rough=0.45)


# ------------------------------------------------------------------ 목록
NAMES = ("yr_stand yr_stand_bird yr_shards yr_track yr_chair yr_door_in "
         "yr_hglass yr_hlamp yr_hbroom yr_hbutton yr_hbird yr_hshbird yr_hmug").split()
BUILDERS = {n: G._clean(globals()[n]) for n in NAMES}

_R90 = (-90.0, 0.0, 0.0)
SIZES = {
    "yr_stand": dict(size=(2.2, 2.2, 2.6)), "yr_stand_bird": dict(size=(2.2, 2.2, 4.4)), "yr_shards": dict(size=(3.4, 2.6, 0.8)),
    "yr_track": dict(size=(2.2, 9.2, 0.1)), "yr_chair": dict(size=(4.4, 3.5, 4.7)), "yr_door_in": dict(size=(5.2, 1.2, 8.1)),
    "yr_hglass": dict(size=(1.6, 0.3, 2.9), hand=True, grip=(0.0, 0.10, -1.12), hold_rot=_R90),
    "yr_hlamp": dict(size=(1.0, 1.0, 2.0), hand=True, grip=(0.0, -0.36, -1.05), hold_rot=_R90),
    "yr_hbroom": dict(size=(1.6, 0.7, 4.4), hand=True, grip=(0.0, 0.0, -1.10), hold_rot=_R90),
    "yr_hbutton": dict(size=(1.0, 0.3, 1.0), hand=True, grip=(0.0, 0.72, -1.05), hold_rot=_R90),
    "yr_hbird": dict(size=(2.0, 1.8, 2.3), hand=True, grip=(0.0, -0.55, -1.0), hold_rot=_R90),
    "yr_hshbird": dict(size=(2.0, 1.8, 2.1), hand=True, grip=(0.0, -0.48, -1.0), hold_rot=_R90),
    "yr_hmug": dict(size=(1.2, 0.9, 0.9), hand=True, grip=(0.0, 0.48, -1.0), hold_rot=_R90),
}
