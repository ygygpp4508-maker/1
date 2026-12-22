# -*- coding: utf-8 -*-
"""21편 헤어 (매일 아침 직업이 바뀌는 마을). hp_hair(20편)·tw_hair(19편) 머릿결 방식 위에 새 스타일만 더함.
예전 스타일은 건드리지 않음 (앞편 다시 렌더할 때 바뀌지 않게). 머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y.

- wolf_tail (태오, 주인공): 층지게 뻗친 덥수룩한 울프컷(가닥 끝이 바깥으로 말림) + 눈썹 위까지 오는 갈라진 앞머리 + 목덜미 작은 꽁지.
- high_braid (미루): 정수리 위에서 시작해 등까지 내려오는 굵은 하나 땋기 + 채운 앞머리·관자놀이.
- flick_crop (렌): 짧고 끝이 삐친 크롭.
- short_brush (빵집 아저씨·마을 할아버지): 짧고 단정하게 빗은 머리, 뒤·옆까지 결로 덮음.
- slick_back (재상): 이마에서 뒤로 넘겨 목덜미까지 결이 이어지는 머리.
- neat_silver (왕): 20편 neat_part 결 + 관자놀이까지 채운 짧은 옆머리.
- bun_fringe (마을 할머니): 뒤로 모은 쪽머리 + 채운 앞머리.
beard(seed): 단정한 흰 턱수염 (굵은 덩어리 가닥).
"""
import math

import numpy as np

import hp_hair as HP
import tw_hair as TW
import wz_hair as W
import ng_hair
from ng_hair import Hair, on_surface, simulate, _outward

OFF = W.OFF
STYLES = ("wolf_tail", "high_braid", "flick_crop", "bun_fringe", "short_brush", "neat_silver", "slick_back")


def _flick(pts, amt, lift, start=0.55):
    """가닥 끝을 바깥·위로 살짝 말아 올림."""
    n = len(pts)
    out = []
    for i, p in enumerate(pts):
        s = i / max(1, n - 1)
        e = max(0.0, (s - start) / (1 - start)) ** 2
        g = ng_hair.grad(p)
        g = np.array([g[0], 0.0, g[2]])
        out.append(p + g * amt * e + np.array([0, lift * e, 0]))
    return out


def _shag(H, rng, n, L, ring, off, flick, lift, width=(0.15, 0.21), front_ok=False, gravity=3.0, taper=0.8):
    """층 하나: 가마 둘레 ring 높이에서 출발해 길이 L 로 내려오다 끝이 뻗침. 이마 쪽은 앞머리가 맡음."""
    for k in range(n):
        az = 2 * math.pi * k / n + rng.uniform(-0.07, 0.07)
        if not front_ok and math.cos(az) > 0.62:
            continue
        rr = ring * rng.uniform(0.85, 1.12)
        root = on_surface(np.array([math.sin(az) * rr, 1.0, -math.cos(az) * rr + 0.1]), off)
        fl = np.array([math.sin(az), -0.35, -math.cos(az) + 0.15])
        pts = simulate(root, fl, L * rng.uniform(0.85, 1.12), off + rng.uniform(0.0, 0.02), steps=26, gravity=gravity, drag=0.72)
        H.add(_flick(pts, flick * rng.uniform(0.6, 1.25), lift * rng.uniform(0.5, 1.3)), rng.uniform(*width), 0.06, _outward,
              taper=taper)


def _parted_bangs(H, rng, n=26, part_x=0.06, cut=0.25):
    """갈라진 앞머리: 가르마에서 양쪽으로 흘러 눈썹 위에서 멈춤. 가르마 쪽은 조금 짧고(이마가 살짝 보임) 끝은 뾰족한 다발."""
    for row, (yy, zz, off) in enumerate(((1.0, -0.3, 0.012), (0.95, -0.44, 0.03))):
        for k in range(n):
            u = (k + 0.5) / n * 2 - 1                              # -1..1
            side = 1.0 if u > 0 else -1.0
            root = on_surface(np.array([part_x + u * 0.44, yy, zz]), OFF + 0.004 * row)
            fl = np.array([side * (0.1 + 0.3 * (1 - abs(u))), -0.25, -1.0])
            pts = simulate(root, fl, 0.74, OFF + off, steps=30, gravity=3.0, drag=0.72)
            c = cut + 0.12 * math.exp(-(abs(u) / 0.16) ** 2) - 0.1 * max(0, abs(u) - 0.65) + 0.045 * math.sin(k * 1.9 + row)
            pts = [p for p in pts if p[1] > c or -p[2] < 0.36] or pts[:2]
            if len(pts) >= 3:
                H.add(_flick(pts, 0.03, 0.0, 0.7), rng.uniform(0.15, 0.2), 0.075, _outward, taper=0.85)


def _side_locks(H, rng, n=6, L=0.72, flick=0.1):
    """관자놀이·귀 앞 옆머리 (휑하지 않게)."""
    for sx in (-1, 1):
        for k in range(n):
            a = math.radians(42 + 44 * k / max(1, n - 1))
            root = on_surface(np.array([sx * math.sin(a) * 0.5, 0.85, -math.cos(a) * 0.5]), OFF + 0.01)
            pts = simulate(root, np.array([sx * 0.35, -1.0, -0.1]), L * rng.uniform(0.9, 1.1), OFF + 0.02 + 0.012 * (k % 2),
                           steps=26, gravity=3.0, drag=0.75)
            H.add(_flick(pts, flick, 0.02), rng.uniform(0.13, 0.17), 0.06, _outward, taper=0.8)


def _nape_tail(H, rng, t, L=0.42, n=16):
    """목덜미 작은 꽁지: 묶은 점에서 뒤로 살짝 솟았다가 짧게 내려오고 끝이 퍼짐."""
    t = np.array(t)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.1, 0.1)
        r = 0.045 if k % 2 else 0.075
        c = []
        for s in np.linspace(0, 1, 18):
            sp = r * (0.8 + 1.1 * math.sin(math.pi * min(1, s * 1.25) * 0.8))
            c.append(t + np.array([math.cos(a) * sp, math.sin(a) * sp * 0.8 + 0.05 * math.sin(math.pi * s) - L * s ** 1.5,
                                   0.02 + 0.3 * math.sin(s * 1.35) + 0.05 * s * s]))
        o = np.array([math.cos(a), math.sin(a) * 0.6, 0.7])
        H.add(c, rng.uniform(0.09, 0.12), 0.055, lambda c_, o=o: o / np.linalg.norm(o), taper=0.85)


def _bez(P, s):
    """점들을 지나는 매끈한 곡선 (Catmull-Rom)."""
    m = len(P) - 1
    x = min(s * m, m - 1e-6)
    i = int(x)
    f = x - i
    p = [np.array(P[min(max(j, 0), m)], float) for j in (i - 1, i, i + 1, i + 2)]
    return 0.5 * (2 * p[1] + (p[2] - p[0]) * f + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * f ** 2
                  + (-p[0] + 3 * p[1] - 3 * p[2] + p[3]) * f ** 3)


BRAID = [(0, 0.62, 0.22), (0, 0.86, 0.38), (0, 0.84, 0.68), (0, 0.45, 0.93), (0, -0.2, 0.98), (0, -0.85, 0.95), (0, -1.5, 0.9)]


def _big_braid(H, path=BRAID, turns=4.6, a=0.105, b=0.062, width=0.21):
    """굵은 세 갈래 땋기: 8자로 엇갈리는 세 다발 (좌우 a, 앞뒤 b), 다발마다 결 가닥 셋."""
    ss = np.linspace(0, 1, 110)
    C = [_bez(path, s) for s in ss]
    for k in range(3):
        for q in (-1, 0, 1):
            c, nn = [], []
            for i, s in enumerate(ss):
                t = C[min(i + 1, 109)] - C[max(i - 1, 0)]
                t /= np.linalg.norm(t)
                nrm = np.cross(np.array([1.0, 0, 0]), t)          # 등 바깥쪽
                nrm = -nrm if nrm[1] * 0.3 + nrm[2] < 0 else nrm
                ph = s * turns * 2 * math.pi + k * 2 * math.pi / 3
                g = (0.55 + 0.45 * min(1, s * 7)) * (1 - 0.3 * s)
                dx = a * math.sin(ph) * g
                dn = b * math.sin(2 * ph) * g
                c.append(C[i] + np.array([dx + q * 0.052 * g, 0, 0]) + nrm * (dn + (0.022 if q == 0 else 0.0)))
                nn.append(nrm)
            Cc = np.array(c)
            H.add(c, width * (0.72 if q else 0.8), 0.13,
                  lambda p, Cc=Cc, nn=nn: nn[int(np.argmin(np.sum((Cc - p) ** 2, axis=1)))], taper=0.25)
    e = C[-1]
    for k in range(12):                                          # 끈 아래 짧은 끝 다발
        an = 2 * math.pi * k / 12
        c = [e + np.array([math.cos(an) * (0.05 + 0.07 * math.sin(s * 2.6)), 0.04 - 0.3 * s,
                           math.sin(an) * (0.04 + 0.05 * math.sin(s * 2.6))]) for s in np.linspace(0, 1, 12)]
        o = np.array([math.cos(an), 0, math.sin(an) + 0.3])
        H.add(c, 0.09, 0.05, lambda p, o=o: o / np.linalg.norm(o), taper=0.8)


def braid_ties():
    """땋은 머리 끈 자리 (중심, 축, 반지름): 뿌리와 끝."""
    out = []
    for s, r in ((0.15, 0.245), (0.985, 0.13)):
        c = _bez(BRAID, s)
        t = _bez(BRAID, min(1, s + 0.01)) - _bez(BRAID, s - 0.01)
        out.append((c, t / np.linalg.norm(t), r))
    return out


def beard(seed=9):
    """단정한 흰 턱수염: 귀 앞에서 턱까지 이어지는 도톰한 한 덩어리 (굵은 다발 결 13개, 아래 끝은 다발마다 둥글게). 가는 털 없음.
    입(|x|<0.15, y>-0.395) 앞은 비우고 얼굴 면에서 0.05 이상 띄움."""
    nu, nv, A = 105, 14, math.radians(86)

    def ss(x, e0, e1):
        u = min(1, max(0, (x - e0) / (e1 - e0)))
        return u * u * (3 - 2 * u)

    def ring(gap_in):
        P = []
        for i in range(nu):
            t = i / (nu - 1) * 2 - 1
            az, e = t * A, abs(t)
            top = -0.43 + 0.2 * ss(e, 0.2, 0.42) + 0.32 * ss(e, 0.42, 1.0)
            cl = abs(math.cos(t * 6.5 * math.pi))                 # 다발 결
            bot = -0.75 + 0.33 * ss(e, 0.12, 0.8) + 0.12 * ss(e, 0.7, 1.0) - 0.035 * cl
            row = []
            for j in range(nv):
                v = j / (nv - 1)
                y = top + (bot - top) * v
                q = on_surface(np.array([math.sin(az) * 0.6, max(y, -0.36), -math.cos(az) * 0.6]), 0.05)
                d = np.array([q[0], 0, q[2]])
                rr = np.linalg.norm(d)
                d /= rr
                puff = 0.0
                if not gap_in:
                    puff = (0.035 + (0.075 + 0.035 * cl) * math.sin(math.pi * min(1.0, 0.12 + 0.88 * v)) ** 0.6) * (1 - 0.45 * ss(e, 0.6, 1.0))
                k = rr + puff - 0.05 * max(0.0, -0.5 - y) / 0.25
                row.append(np.array([d[0] * k, y, d[2] * k]))
            P.append(row)
        return P
    O, I = ring(False), ring(True)
    V, N, U, F = [], [], [], []
    m = 2 * nv
    for i in range(nu):
        for j, p in enumerate(O[i] + I[i][::-1]):
            V.append([round(float(x), 4) for x in p])
            U.append([round(i / (nu - 1), 4), round(0.32 + 0.5 * min(j, m - 1 - j) / nv, 4)])
    for i in range(nu - 1):
        for j in range(m):
            a, b, c, d = i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m
            F += [[a, c, b], [a, d, c]]
    for i, fl in ((0, 1), (nu - 1, -1)):                       # 양 끝 막기
        for j in range(nv - 1):
            a, b, c, d = i * m + j, i * m + j + 1, i * m + m - 2 - j, i * m + m - 1 - j
            F += [[a, b, c], [a, c, d]] if fl < 0 else [[a, c, b], [a, d, c]]
    VV, NN = np.array(V), np.zeros((len(V), 3))
    vol = sum(float(np.dot(VV[a], np.cross(VV[b], VV[c]))) for a, b, c in F)
    if vol < 0:
        F = [[a, c, b] for a, b, c in F]
    for a, b, c in F:
        n = np.cross(VV[b] - VV[a], VV[c] - VV[a])
        NN[[a, b, c]] += n
    NN /= np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-9)
    return dict(verts=V, normals=[[float(x) for x in n] for n in NN], uvs=U, faces=F)


def tame(g, y0=0.16, lim=0.11):
    """왕관 띠 안쪽 머릿결을 눌러 넣음: y0 위에서는 머리 면에서 뜬 거리를 lim 안으로 부드럽게 줄임 (가닥 앞뒤 순서는 그대로라 겹치지 않음)."""
    V = []
    for v in g["verts"]:
        p = np.array(v)
        d = ng_hair.sdf_head(p)
        w = min(1.0, max(0.0, (p[1] - y0) / 0.1))
        if d > 0.03 and w > 0:
            e = 0.03 + (lim - 0.03) * (1 - math.exp(-(d - 0.03) / (lim - 0.03)))
            for _ in range(3):
                p = p - ng_hair.grad(p) * (ng_hair.sdf_head(p) - (d + (e - d) * w))
        V.append([round(float(x), 4) for x in p])
    return dict(g, verts=V)


def hair(style, seed=1):
    if style not in STYLES:
        return HP.hair(style, seed)
    H = Hair(seed)
    rng = H.rng
    if style == "wolf_tail":
        H.cap(OFF * 0.8, front_line=0.32, back_low=-0.42, side_low=-0.12)
        tie = np.array([0.0, -0.24, 0.68])
        dirs = []
        for k in range(44):                                      # 목덜미 결: 꽁지로 모음
            az = math.radians(100 + 80 * (k // 2) / 21) * (1 if k % 2 else -1)
            dirs.append((math.sin(az) * 0.9, (-0.32, -0.1, 0.12)[k % 3] + rng.uniform(-0.05, 0.05), -math.cos(az) * 0.9))
        HP._gather_to(H, rng, dirs, [tie], width=(0.15, 0.2))
        W_ = (0.2, 0.27)
        _shag(H, rng, 60, 1.0, 0.72, OFF + 0.012, 0.13, 0.03, width=W_, taper=0.7)       # 아래 층 (귀 덮고 목덜미 위)
        _shag(H, rng, 52, 0.78, 0.55, OFF + 0.035, 0.12, 0.03, width=W_, taper=0.7)     # 가운데 층
        _shag(H, rng, 42, 0.58, 0.36, OFF + 0.055, 0.09, 0.02, width=W_, taper=0.7)     # 정수리 층
        _shag(H, rng, 22, 0.42, 0.14, OFF + 0.06, 0.03, 0.0, width=W_, taper=0.6, front_ok=True)
        TW._part_cover(H, rng, 14, part_x=0.06)
        _side_locks(H, rng, n=6, L=0.74, flick=0.13)
        TW._front_fill(H, rng, n=26, cut=0.33, width=0.14, length=0.66, spread=0.9)     # 갈라진 틈 밑을 채우는 속 앞머리
        _parted_bangs(H, rng)
        _nape_tail(H, rng, tie + np.array([0, 0, 0.02]))
    elif style == "high_braid":
        H.cap(OFF * 0.8, front_line=0.28, back_low=-0.42, side_low=-0.04)
        tie = np.array([0.0, 0.66, 0.24])
        dirs = []
        for k in range(120):
            az = 2 * math.pi * k / 120 + rng.uniform(-0.04, 0.04)
            rr = (0.42, 0.66, 0.9)[k % 3]
            if math.cos(az) > 0.72 and rr > 0.6:
                continue
            dirs.append((math.sin(az) * rr, 0.9, -math.cos(az) * rr + 0.05))
        for k in range(170):
            az = math.radians(62 + 118 * ((k // 2) % 42) / 41 + rng.uniform(-3, 3)) * (1 if k % 2 else -1)
            yy = (-0.3, -0.05, 0.2, 0.45)[(k // 2) % 4] + rng.uniform(-0.06, 0.06)
            dirs.append((math.sin(az) * 0.9, yy, -math.cos(az) * 0.9))
        HP._gather_to(H, rng, dirs, [tie], width=(0.16, 0.22))
        _big_braid(H)
        TW._front_fill(H, rng, n=28, cut=0.29, width=0.135, length=0.68, spread=0.9)
        _side_locks(H, rng, n=6, L=0.8, flick=0.03)
    elif style == "flick_crop":
        H.cap(OFF * 0.8, front_line=0.38, back_low=-0.24, side_low=-0.04)
        W_ = (0.18, 0.24)
        _shag(H, rng, 60, 0.7, 0.8, OFF + 0.004, 0.03, 0.0, width=W_, taper=0.55)
        _shag(H, rng, 52, 0.6, 0.62, OFF + 0.022, 0.09, 0.03, width=W_, taper=0.75, front_ok=True)
        _shag(H, rng, 42, 0.5, 0.42, OFF + 0.045, 0.09, 0.05, width=W_, taper=0.75, front_ok=True)
        _shag(H, rng, 26, 0.4, 0.18, OFF + 0.06, 0.05, 0.07, width=W_, taper=0.75, front_ok=True, gravity=2.0)
        TW._front_fill(H, rng, n=16, cut=0.38, width=0.14, side=0.5, length=0.5, spread=0.8)
    elif style == "neat_silver":
        H.cap(OFF * 0.8, front_line=0.36, back_low=-0.42, side_low=-0.16)
        HP._neat(H, rng, 200, part_x=0.3)
        TW._part_cover(H, rng, 22, part_x=0.3)
        _side_locks(H, rng, n=7, L=0.5, flick=0.0)
    elif style == "slick_back":
        H.cap(OFF * 0.8, front_line=0.44, back_low=-0.36, side_low=-0.1)
        _shag(H, rng, 70, 0.72, 0.84, OFF + 0.004, 0.0, 0.0, width=(0.17, 0.22), taper=0.4)
        for k in range(120):                                     # 앞머리선·정수리에서 뒤로 빗어 넘긴 결
            u = (k % 24 + 0.5) / 24 * 2 - 1
            row = k // 24
            root = on_surface(np.array([u * 0.62, (0.72, 0.95, 1.0, 1.0, 1.0)[row], (-0.6, -0.5, -0.25, 0.0, 0.25)[row]]), OFF + 0.012 + 0.006 * row)
            pts = simulate(root, np.array([u * 0.25, 0.5 if row == 0 else 0.0, 1.0]), (1.0, 1.05, 0.95, 0.8, 0.65)[row], OFF + 0.012 + 0.007 * row, steps=40, gravity=4.2, drag=0.62)
            H.add(pts, rng.uniform(0.15, 0.2), 0.06, _outward, taper=0.45)
    elif style == "short_brush":
        H.cap(OFF * 0.8, front_line=0.4, back_low=-0.34, side_low=-0.08)
        W_ = (0.17, 0.22)
        _shag(H, rng, 72, 0.66, 0.82, OFF + 0.004, 0.0, 0.0, width=W_, taper=0.4)
        _shag(H, rng, 60, 0.5, 0.6, OFF + 0.018, 0.02, 0.0, width=W_, taper=0.5)
        _shag(H, rng, 44, 0.42, 0.36, OFF + 0.032, 0.02, 0.0, width=W_, taper=0.5)
        TW._part_cover(H, rng, 18, part_x=-0.2)
        TW._front_fill(H, rng, n=22, cut=0.41, width=0.15, side=0.7, length=0.5, spread=0.95)
    elif style == "bun_fringe":
        H.cap(OFF * 0.8, front_line=0.28, back_low=-0.42, side_low=-0.04)
        n = np.array([0, 0.45, 0.9])
        n /= np.linalg.norm(n)
        base = on_surface(n, OFF + 0.02)
        dirs = [(math.sin(a) * rr, yy, -math.cos(a) * rr) for yy, rr in ((0.95, 0.45), (0.9, 0.75), (0.35, 0.9), (0.0, 0.9), (-0.32, 0.9))
                for a in np.linspace(-math.pi, math.pi, 44) if not (math.cos(a) > 0.4 and yy < 0.95)]
        HP._gather_to(H, rng, dirs, [base], width=(0.16, 0.22))
        HP._wound_bun(H, rng, base + n * 0.16, n)
        TW._front_fill(H, rng, n=26, cut=0.31, width=0.135, length=0.64, spread=0.9, side=0.35)
        _side_locks(H, rng, n=6, L=0.62, flick=0.02)
    return H.mesh()
