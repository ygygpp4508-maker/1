# -*- coding: utf-8 -*-
"""39편 "방패만 100개 든 기사" 헤어 둘째 묶음 (병사들, 대장, 마을 사람). 앞편 스타일은 그대로 두고 새 스타일만 더함. 전부 직접 모델링.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- sd_barley (보리): 폭신하게 부푼 보리색 곱슬. 굵은 고리 다발이 층층이 얹힘
- sd_bun (마리 할머니): 앞에서 위로 부풀려 빗어 올린 머리 + 정수리 뒤의 둥근 똬리
"""
import functools
import math

import numpy as np

import fk_hair as FA
import fk_hair_b as FB
import gp_hair
import kw_hair
import mu_hair
import wl_hair
import wz_hair as W
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, _outward, on_surface

OFF = W.OFF
STYLES = ("sd_barley", "sd_bun")
rad = math.radians
_at = FA._at


def curl_at(H, rng, c, nn, R, lift=0.06, w=0.068):
    """달팽이처럼 말린 둥근 다발 하나 = 나란히 감긴 결 다섯. c 자리에서 nn 쪽으로 볼록."""
    a = np.cross(nn, [0.0, 1.0, 0.0] if abs(nn[1]) < 0.9 else [1.0, 0, 0])
    a /= np.linalg.norm(a)
    b = np.cross(nn, a)
    turn, s0 = rng.choice((-1, 1)), rng.uniform(0, 6.28)
    for j in range(5):
        q = (j - 2) / 2
        P = []
        for s in np.linspace(0, 1, 32):
            g = s0 + turn * 8.0 * (1 - s)
            r = max(0.012, R * (0.12 + 0.88 * s) + 0.17 * R * q)
            P.append(c + (a * math.cos(g) + b * math.sin(g)) * r + nn * (lift * (1 - s ** 2) - 0.05 * s - 0.012 * q * q - 0.09 * _ss(s, 0.8, 1.0)))
        H.add(P, w, 0.05, lambda p, nn=nn: nn, taper=0.3)


def _barley(H, rng):
    """폭신한 곱슬: 두피에서 부풀어 올랐다가 끝이 동그랗게 말려 들어가는 짧고 굵은 다발들."""
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.36, side_low=-0.1)
    n = 150
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        t = i * math.pi * (3 - math.sqrt(5))
        q = math.sqrt(1 - y * y)
        d = np.array([math.sin(t) * q, y, -math.cos(t) * q])
        f = abs(math.atan2(d[0], -d[2]))
        c = on_surface(d, 0.02)
        if c[1] < 0.56 - 0.44 * _ss(f, 0.75, 1.15) - 0.3 * _ss(f, 1.7, 2.5):
            continue
        nn = _outward(c)
        a = 2.4 * i                                               # 다발이 눕는 방향은 제각각, 옆은 아래로
        u = np.cross(nn, [0.3, 0.1, 1.0])
        u /= np.linalg.norm(u)
        v = np.cross(nn, u)
        g = u * math.cos(a) + v * math.sin(a) + np.array([0, -0.7 * _ss(-y, -0.5, 0.2), 0])
        g = g - nn * float(g @ nn)
        g /= np.linalg.norm(g) + 1e-6
        k = 0.95 + 0.2 * math.sin(2.7 * i)
        P = [c - nn * 0.05 - g * 0.1, c + nn * 0.1 * k - g * 0.09, c + nn * 0.17 * k + g * 0.02, c + nn * 0.13 * k + g * 0.13, c + nn * 0.04 * k + g * 0.15, c + nn * 0.01 + g * 0.07]
        FB.lock(H, rng, [tuple(p) for p in P], 0.092, 0.012, 1.0, ph=1.3 * i, turns=0.5, n=8, m=24)
    for k in range(7):                                           # 이마 위에서 동그랗게 말리는 앞머리
        u = -1 + 2 * k / 6
        b, s = rad(40 * u), (1 if k % 2 else -1)
        P = [_at(b, 0.58, 0.56), _at(b + 0.03 * s, 0.56, 0.72), _at(b + 0.1 * s, 0.45, 0.735), _at(b + 0.02 * s, 0.395, 0.71), _at(b - 0.06 * s, 0.44, 0.67)]
        FB.lock(H, rng, P, 0.085, 0.012, 1.0, ph=k, turns=0.5, n=8, m=24)


def _bun(H, rng):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.36, side_low=-0.1)
    top = np.array([0.0, 0.72, 0.2])
    for layer in range(3):                                       # 얼굴 둘레와 목덜미에서 똬리 쪽으로 빗어 올린 결
        n = 46
        for k in range(n):
            a = 2 * math.pi * (k + 0.33 * layer) / n
            f = abs((a + math.pi) % (2 * math.pi) - math.pi)
            y0 = 0.42 - 0.4 * _ss(f, 0.85, 1.35) - 0.3 * _ss(f, 1.7, 2.6)
            o = 0.03 + 0.022 * layer + 0.07 * _ss(math.cos(a), -0.2, 0.9)
            P = [_at(a, y0, 0.6 if y0 < 0.2 else 0.53)]
            for t in (0.25, 0.5, 0.75):
                p = np.array(P[0]) * (1 - t) + top * t
                P.append(tuple(p / np.linalg.norm(p) * (0.66 + o * math.sin(math.pi * min(1, t + 0.15)) + 0.04 * t)))
            P.append(tuple(top + 0.06 * np.array([math.sin(a), 0, -math.cos(a)])))
            H.add(curve(P, 28, OFF + 0.008 + 0.01 * layer), rng.uniform(0.1, 0.12), 0.05, _outward, taper=0.75)
    c = top + np.array([0, 0.17, 0.03])                          # 두 바퀴 감아 올린 똬리
    ax = np.array([0.0, 0.94, 0.34])
    ax /= np.linalg.norm(ax)
    ex = np.array([1.0, 0, 0])
    ez = np.cross(ex, ax)
    for j in range(9):
        q = 2 * math.pi * j / 9
        P = []
        for s in np.linspace(0, 1, 90):
            g = 4.6 * math.pi * s
            R = 0.235 * (1 - 0.72 * s ** 1.4)
            h = -0.08 + 0.22 * s
            rr = 0.085
            o = ex * math.cos(g) + ez * math.sin(g)
            tw = q + 5.0 * s
            P.append(c + o * (R + rr * math.cos(tw)) + ax * (h + rr * math.sin(tw)))
        H.add(P, 0.085, 0.05, lambda p: (np.array(p) - c) / (np.linalg.norm(np.array(p) - c) + 1e-6), taper=0.6)


_FN = dict(sd_barley=_barley, sd_bun=_bun)


@functools.lru_cache(None)
def _make(style, seed):
    H = Hair(seed)
    _FN[style](H, H.rng)
    return H.mesh()


def hair(style, seed=1):
    if style in STYLES:
        return _make(style, seed)
    for m in (FA, gp_hair, mu_hair, wl_hair, kw_hair):
        if style in m.STYLES:
            return m.hair(style, seed)
    return FB.hair(style, seed)
