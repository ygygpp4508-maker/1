# -*- coding: utf-8 -*-
"""31편 헤어 (무덤에서 깨어난 왕의 첫 출근). yg_hair 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 앞머리 끝은 새 표정의 눈썹(y 0.27) 위. 몸통 좌표 y = 머리 좌표 y + 1.5.

- king_long (하람왕): 살짝 옆 가르마의 곧은 앞머리 + 얼굴 옆선을 따라 내려오는 긴 결.
  king_fall(band): 등 뒤 허리까지 + 어깨 앞 두 갈래 (몸통에 붙음). band 0 은백 ... 4 보라.
  다섯 띠는 같은 가닥을 길이로 나눈 것이라 색 경계에서 면이 겹치지 않음.
- amber_bob (나래): 어깨 위 안말음 단발 + 채운 앞머리.  amber_braid (부엌지기): 같은 앞머리 + 뒤로 모은 머리. low_braid(): 어깨 앞으로 넘긴 땋은 머리.
- bowl_sprout (콩이): 바가지 머리 + 삐친 한 가닥.
"""
import functools
import math

import numpy as np

import gp_hair as GH
import pk_hair as PH
import tw_hair as TW
import wz_hair as W
import yg_hair as YH
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, on_surface, _outward

OFF = W.OFF
STYLES = ("king_long", "amber_bob", "amber_braid", "bowl_sprout")
PART = 0.11


# ------------------------------------------------------------------ 하람왕
def _king(H, rng):
    H.cap(OFF * 0.8, front_line=0.4, back_low=-0.36, side_low=-0.18)
    for layer in range(3):                                       # 정수리에서 목 위까지 곧게 내려오는 긴 결
        n = 40
        for k in range(n):
            for sx in (-1, 1):
                a = math.radians(45 + 136 * (k + 0.5 + 0.33 * layer) / n)
                s, c = sx * math.sin(a), -math.cos(a)
                o, bk = 0.024 * layer, _ss(a, 1.75, 2.7)
                y1 = -0.27 - 0.05 * _ss(a, 2.65, 3.0) + 0.02 * layer + rng.uniform(-0.02, 0.02)
                P = [(PART * (1 - bk) + s * 0.04, 0.61, max(-0.42, min(0.3, c * 0.42))), (s * 0.42 + PART * 0.3, 0.625 + 0.5 * o, c * 0.42 + 0.02),
                     (s * (0.64 + o), 0.38, c * (0.64 + o)), (s * (0.69 + o), 0.05, c * (0.685 + o)), (s * (0.695 + o), -0.18, c * (0.695 + o) + 0.09 * bk),
                     (s * (0.675 + o - 0.03 * bk), y1, c * (0.675 + o) + 0.21 * bk)]
                H.add(curve(P, 34, OFF + 0.006 + 0.01 * layer), rng.uniform(0.1, 0.13), 0.05, _outward, taper=0.45 + 0.4 * _ss(a, 1.8, 2.4))
    TW._part_cover(H, rng, 30, part_x=PART)
    for layer in range(3):                                       # 가르마에서 양옆으로 눕는 곧은 앞머리
        for sx in (-1, 1):
            n = 15 if sx > 0 else 19
            a0, a2 = math.radians(11 if sx > 0 else 1), math.radians(50)
            for k in range(n):
                u = (k + 0.33 * layer + 0.15) / n
                a1 = a0 + (a2 - a0) * u
                y1 = 0.375 - 0.05 * u - 0.32 * _ss(u, 0.62, 1.0) + rng.uniform(-0.012, 0.012)
                r = 0.665 + 0.016 * layer
                am = a1 * 0.72
                x0 = PART + sx * 0.02
                at = lambda q, y, r_: (x0 * (1 - q) + sx * math.sin(am + (a1 - am) * q) * r_ * q, y, -math.cos(am + (a1 - am) * q) * r_)
                P = [(x0, 0.62, -0.1 - 0.2 * (1 - u)), at(0.45, 0.64, 0.46), at(0.75, 0.585, 0.6), at(0.92, 0.48, r - 0.01), at(1.0, y1, r)]
                H.add(curve(P, 28, OFF + 0.008 + 0.012 * layer), rng.uniform(0.09, 0.12), 0.05, _outward, taper=0.72)


NB = 5                                                          # 은백 -> 보라 띠 수


def _bands(H, cuts):
    """가닥마다 정한 자리에서 길이를 나눠 [은백 ... 보라] 메시로. cuts: 가닥별 (고리 수, 띠가 바뀌는 자리들).
    경계는 가닥 가운데가 먼저 물드는 뾰족한 꼴이라 계단처럼 보이지 않음."""
    F, out, o = [[] for _ in range(NB)], [], 0
    lead = [int(round(3 * abs(math.cos(2 * math.pi * (k + 0.5) / 8)))) for k in range(8)]
    where = []
    for i, (n, cs) in enumerate(cuts):
        where += [(i, o, n)] * (n * 8 + 2)
        o += n * 8 + 2
    for f in H.F:
        i, o, n = where[f[0]]
        q = [v - o for v in f]
        if max(q) >= n * 8:                                      # 양 끝 뚜껑
            g = 0 if min(q) < 8 else 10 ** 6
        else:
            ks = {v % 8 for v in q}
            k = 7 if ks == {0, 7} else min(ks)
            g = min(v // 8 for v in q) - lead[k]
        F[sum(g >= c for c in cuts[i][1])].append(f)
    for fs in F:
        used = sorted({q for f in fs for q in f})
        at = {q: j for j, q in enumerate(used)}
        out.append(dict(verts=[H.V[q] for q in used], normals=[H.N[q] for q in used], uvs=[H.U[q] for q in used], faces=[[at[q] for q in f] for f in fs]))
    return out


@functools.lru_cache(None)
def _king_fall(seed=3101):
    H = Hair(seed)
    rng, cuts = H.rng, []

    def put(pts, w, th, nn, top):
        """top: 색이 바뀌기 시작하는 높이(몸통 y)."""
        ys = [p[1] for p in pts]
        j = rng.uniform(-0.09, 0.09)
        H.add(pts, w, th, nn, taper=0.82)
        cuts.append((len(pts), [next((i for i, y in enumerate(ys) if y < top + j - 0.075 * q), len(ys)) for q in range(NB - 1)]))

    for layer in range(3):                                       # 등 뒤: 곧고 매끈하게 허리까지 (망토·조끼 뒤 0.7 바깥)
        n = 36 - 2 * layer
        for k in range(n):
            u = -1 + 2 * (k + 0.5 + 0.3 * layer) / n
            u = max(-1, min(1, u))
            ye = -2.5 + 0.09 * layer + 0.3 * abs(u) ** 2.4 + rng.uniform(-0.08, 0.06)
            z0, ph = 0.84 + 0.05 * layer, 1.3 * math.floor(k / 3) + layer
            sway = rng.uniform(-0.03, 0.03)
            pts = []
            for i in range(64):
                s = i / 63
                y = -0.08 + (ye + 0.08) * s
                t = _ss(-y, 0.02, 0.6 - 0.14 * abs(u))
                th, r = u * math.radians(56), 0.6 + 0.04 * layer
                z = r * math.cos(th) * (1 - t) + z0 * t - 0.04 * u * u * t + 0.05 * _ss(-y, 1.2, 2.5) + 0.012 * math.sin(2.2 * y + ph) * t
                x = r * math.sin(th) * (1 - t) + (u * (0.56 + 0.15 * _ss(-y, 0.3, 1.0) - 0.16 * _ss(-y, 1.7, 2.6)) + sway * s + 0.014 * math.sin(2.6 * y + ph)) * t
                pts.append(np.array([x, y + 1.5, z]))
            put(pts, rng.uniform(0.105, 0.135), 0.055, lambda q, u=u: np.array([0.45 * u, 0.0, 1.0]), -0.42)
    for sx in (-1, 1):                                           # 어깨 앞으로 넘어온 두 갈래
        for layer in range(3):
            n = 9 - layer
            for k in range(n):
                u = -1 + 2 * (k + 0.5) / n
                zz = -0.035 * layer - 0.02 * (1 - u * u)
                e = -0.42 + 0.12 * abs(u) + 0.05 * layer + rng.uniform(-0.05, 0.05)
                P = [(sx * (0.55 + 0.02 * u), 1.6, -0.36 + 0.07 * u), (sx * (0.6 + 0.045 * u), 1.36, -0.5 + 0.07 * u + 0.6 * zz), (sx * (0.655 + 0.09 * u), 1.14, -0.7 + 0.03 * u + zz),
                     (sx * (0.685 + 0.125 * u), 0.88, -0.81 + zz), (sx * (0.69 + 0.135 * u), 0.48, -0.825 + zz), (sx * (0.68 + 0.115 * u), 0.05, -0.81 + zz),
                     (sx * (0.665 + 0.04 * u), e, -0.79 + zz)]
                put(_plain(P, 60), rng.uniform(0.095, 0.12), 0.055, lambda q, u=u, sx=sx: np.array([0.5 * u * sx, 0.0, -1.0]), 0.16)
    return _bands(H, cuts)


def _plain(P, n):
    """머리 면 밀어내기 없이 조절점을 지나는 곡선 (몸통 좌표용)."""
    return [p - np.array([0, 50.0, 0]) for p in curve([(x, y + 50.0, z) for x, y, z in P], n, 0.0)]


def king_fall(band):
    return _king_fall()[band]


# ------------------------------------------------------------------ 나래와 부엌지기 소녀 (같은 앞머리)
def _amber_front(H, rng):
    TW._part_cover(H, rng, 26, part_x=0.03)
    TW._front_fill(H, rng, n=34, cut=0.325, width=0.125, length=0.68, spread=0.96)


def _bob(H, rng):
    H.cap(OFF * 0.8, front_line=0.3, back_low=-0.34, side_low=-0.2)
    for layer in range(3):
        n = 38
        for k in range(n):
            for sx in (-1, 1):
                a = math.radians(43 + 138 * (k + 0.5 + 0.33 * layer) / n)
                j = rng.uniform(-0.012, 0.012)
                s, c, o = sx * math.sin(a), -math.cos(a), 0.03 * layer
                y1 = -0.27 + 0.025 * layer + j
                P = [(0.03 * (1 - 0.4 * _ss(a, 1.6, 3.0)) + s * 0.05, 0.6, max(-0.42, min(0.32, c * 0.42))), (s * 0.4, 0.62 + o * 0.6, c * 0.42 + 0.02),
                     (s * (0.64 + o), 0.36, c * (0.64 + o)), (s * (0.71 + o), 0.02 + j, c * (0.7 + o)), (s * (0.735 + o), -0.2 + j, c * (0.725 + o)),
                     (s * (0.715 + o), -0.28 + j, c * (0.705 + o)), (s * (0.65 + o), y1, c * (0.65 + o))]
                H.add(curve(P, 34, OFF + 0.006 + 0.01 * layer), rng.uniform(0.115, 0.145), 0.052, _outward, taper=0.4)
    _amber_front(H, rng)
    for sx in (-1, 1):                                           # 앞머리와 옆머리 사이 메움
        for k in range(7):
            a = math.radians(36 + 4 * k)
            s, c, y1 = sx * math.sin(a), -math.cos(a), 0.17 - 0.07 * k + rng.uniform(-0.02, 0.02)
            P = [(s * 0.45, 0.62, c * 0.45), (s * 0.66, 0.4, c * 0.66), (s * 0.69, (0.4 + y1) / 2, c * 0.68), (s * 0.69, y1, c * 0.68)]
            H.add(curve(P, 20, OFF + 0.012), 0.115, 0.05, _outward, taper=0.65)


BRAID_AX = [(0.5, 1.2, 0.6), (0.8, 1.23, 0.3), (0.89, 1.22, -0.1), (0.82, 1.15, -0.58), (0.71, 0.8, -0.85), (0.64, 0.38, -0.89), (0.61, 0.1, -0.92)]


def _gather(H, rng):
    """옆과 뒤를 낮게 한쪽 뒤로 모은 머리."""
    H.cap(OFF * 0.8, front_line=0.3, back_low=-0.42, side_low=-0.12)
    d = np.array([0.42, -0.26, 0.7])
    tie = on_surface(d, OFF + 0.03)
    PH._back_gather(H, rng, tie, low=-0.29, front=0.7)
    for layer in range(3):                                      # 가마에서 묶은 자리로 흐르는 겉 결
        n = 34
        for k in range(n):
            a = math.radians(-128 + 256 * (k + 0.33 * layer + 0.2) / n)        # 0 = 뒤 가운데, + = +x
            s, c = math.sin(a), math.cos(a)
            j = rng.uniform(-0.015, 0.015)
            low = -0.19 + j
            P = [(s * 0.06, 0.62, 0.04 + 0.1 * c), (s * 0.44, 0.63, c * 0.42), (s * 0.66, 0.34, c * 0.66), (s * 0.67, 0.02 + j, c * 0.67)]
            m = a + (math.atan2(tie[0], tie[2]) - a) * 0.5
            P += [(math.sin(m) * 0.67, low, math.cos(m) * 0.67), tuple(tie * 0.99)]
            H.add(curve(P, 40, OFF + 0.012 + 0.012 * layer), rng.uniform(0.115, 0.145), 0.052, _outward, taper=0.35)
    _amber_front(H, rng)
    GH._face_sides(H, rng, -0.24, -0.1)


def low_braid(seed=3107):
    """어깨 앞으로 넘긴 낮은 땋은 머리 (몸통 좌표)."""
    H = Hair(seed)
    ax = PH.braid(H, H.rng, [(x, y + 50.0, z) for x, y, z in BRAID_AX], R=0.095, r=0.115, turns=3.4, n=72)
    e = ax[-1]
    for j in range(16):                                         # 묶은 끝의 짧은 술
        q = 2 * math.pi * j / 16
        u = np.array([math.cos(q), 0, 0.7 * math.sin(q)])
        P = [e + u * 0.03 + [0, 0.06, 0], e + u * 0.08 + [0, -0.06, 0], e + u * 0.075 + [0, -0.16, 0], e + u * 0.015 + [0, -0.27, 0]]
        H.add(curve(P, 14, 0.0), 0.08, 0.05, lambda c, u=u: u, taper=0.8)
    m = H.mesh()
    m["verts"] = [[x, y - 50.0, z] for x, y, z in m["verts"]]
    return m


# ------------------------------------------------------------------ 콩이
def _bowl(H, rng):
    H.cap(OFF * 0.8, front_line=0.36, back_low=-0.34, side_low=0.0)
    for layer in range(3):
        n = 66
        for k in range(n):
            a = 2 * math.pi * (k + 0.33 * layer) / n - math.pi  # 0 = 앞
            s, c, q = math.sin(a), -math.cos(a), abs(a)
            y1 = 0.325 - 0.27 * _ss(q, 0.62, 1.15) - 0.13 * _ss(q, 1.6, 2.6) + 0.02 * layer + rng.uniform(-0.015, 0.015)
            o = 0.028 * layer
            P = [(s * 0.05, 0.62, 0.06 + c * 0.05), (s * 0.42, 0.635 + 0.4 * o, c * 0.42), (s * (0.585 + o), 0.57 + 0.3 * o, c * (0.585 + o)),
                 (s * (0.655 + o), y1 + (0.58 - y1) * 0.55, c * (0.655 + o)), (s * (0.665 + o), y1, c * (0.665 + o))]
            H.add(curve(P, 32, OFF + 0.006 + 0.01 * layer), rng.uniform(0.115, 0.145), 0.055, _outward, taper=0.42)
    ax = curve([(0.0, 0.6, 0.12), (0.02, 0.74, 0.13), (0.1, 0.86, 0.11), (0.23, 0.9, 0.08), (0.35, 0.84, 0.05)], 26, 0.0)      # 삐친 한 가닥
    for k in range(7):
        q = 2 * math.pi * k / 7
        pts = [c + np.array([-0.25 * math.sin(q), 0.3 * math.sin(q), math.cos(q)]) * 0.062 * (1 - 0.94 * (i / 25) ** 1.5) for i, c in enumerate(ax)]
        H.add(pts, 0.075, 0.05, PH._away(ax), taper=0.85)


_FN = dict(king_long=_king, amber_bob=_bob, amber_braid=_gather, bowl_sprout=_bowl)


def hair(style, seed=1):
    if style not in STYLES:
        return YH.hair(style, seed)
    H = Hair(seed)
    _FN[style](H, H.rng)
    return H.mesh()
