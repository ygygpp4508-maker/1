# -*- coding: utf-8 -*-
"""36편 헤어 (밤마다 한 명이 가짜로 바뀌는 대피소) 새봄·보리. 앞편 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y, +x = 화면 왼쪽(앞에서 볼 때). 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- fk_wave (새봄): 어깨에 닿는 물결 단발, 채운 앞머리, 화면 오른쪽 옆머리 한 가닥만 가늘게 땋음.
- fk_puff (보리): 동글동글 말린 다발이 부푼 짧은 머리.
"""
import functools
import math

import numpy as np

import pk_hair as PH
import tw_hair as TW
import wl_hair as LH
import wz_hair as W
from cl_hair import _ss, curve
from ng_hair import Hair, on_surface, _outward

OFF = W.OFF
STYLES = ("fk_wave", "fk_puff")
rad = math.radians


def _at(a, y, r):
    """앞에서 a(라디안, + = 화면 왼쪽) 만큼 돌아간 점."""
    return (math.sin(a) * r, y, -math.cos(a) * r)


# ------------------------------------------------------------------ 새봄
BRAID = [_at(rad(-55), 0.34, 0.7), _at(rad(-59), 0.12, 0.79), _at(rad(-60), -0.1, 0.83), _at(rad(-60), -0.26, 0.86), _at(rad(-60), -0.36, 0.87)]


def braid_end():
    return np.array(BRAID[-1])


def _wave(H, rng):
    H.cap(OFF * 0.8, front_line=0.34, back_low=-0.4, side_low=-0.24)
    for layer in range(4):                                       # 정수리에서 어깨까지 굽이치는 옆·뒷머리: 일곱 가닥씩 한 다발로 같은 물결을 타고, 끝에서 모임
        n = 11
        for k in range(n):
            for sx in (-1, 1):
                ac = 54 + 128 * (k + 0.25 * layer + 0.1) / n
                o = 0.032 * layer
                ph = 2.1 * k + 1.9 * layer + (0.8 if sx > 0 else 0.0)
                for q in range(7):
                    u = (q - 3) / 3
                    a = rad(min(182, max(50, ac + 8.6 * u)))
                    bk = _ss(a, 2.2, 3.0)
                    b = a + rad(15) * (1 - _ss(a, rad(58), rad(120)))   # 볼 앞을 비움
                    y1 = -0.45 + 0.04 * layer + 0.035 * math.sin(ph) + 0.055 * abs(u) ** 1.6 + 0.05 * (1 - _ss(a, 1.0, 1.5)) + rng.uniform(-0.008, 0.008)
                    up = 0.05 + 0.4 * o
                    pts = [(sx * 0.04 * math.sin(a), 0.62 + up, max(-0.42, min(0.3, -math.cos(a) * 0.42))), _at(sx * a, 0.61 + up, 0.4), _at(sx * (a + 0.1 * (b - a)), 0.42, 0.645 + o)]
                    for t in np.linspace(0.18, 1.0, 10):           # 굽이: 옆으로, 그리고 안팎으로
                        y = 0.36 + (y1 - 0.36) * t
                        w = _ss(t, 0.05, 0.4)
                        r = 0.685 + o + (0.06 + 0.03 * bk) * _ss(t, 0.1, 0.7) + 0.05 * w * math.sin(10.5 * y + ph) - 0.05 * _ss(t, 0.86, 1.0) - 0.012 * u * u
                        c = a - rad(8.6 * u) * 0.5 * _ss(t, 0.6, 1.0)      # 끝에서 모임
                        pts.append(_at(sx * (c + (b - a) * t) + 0.07 * w * math.sin(10.5 * y + ph + 1.4), y, r))
                    H.add(curve(pts, 40, OFF + 0.006 + 0.01 * layer), rng.uniform(0.1, 0.12), 0.055, _outward, taper=0.82)
    TW._part_cover(H, rng, 26, part_x=0.0)
    for k in range(5):                                           # 가르마 골을 메움
        x = 0.022 * (k - 2)
        H.add(curve([(x, 0.6, -0.34), (x, 0.668, -0.2), (x, 0.675, 0.05), (x, 0.665, 0.27), (1.5 * x, 0.56, 0.5)], 26, OFF + 0.012), 0.1, 0.05, _outward, taper=0.6)
    for layer in range(3):                                       # 채운 앞머리: 끝이 부드럽게 휘고 몇 가닥씩 모임
        n = 10
        for k in range(n):
            c = -1 + 2 * (k + 0.33 * layer + 0.17) / n
            for q in range(6):
                u = (q - 2.5) / 2.5
                bend = 3.0 * math.sin(1.9 * k + 1.3 * layer)
                a0, a1 = rad(52 * c + 6.6 * u), rad(54 * c + 3.6 * u + bend)
                y1 = 0.325 - 0.12 * _ss(abs(c), 0.74, 1.0) + 0.02 * layer + 0.032 * abs(u) + 0.014 * math.sin(3.1 * k + layer) + rng.uniform(-0.006, 0.006)
                r = 0.668 + 0.02 * layer
                P = [(0.05 * c, 0.62, -0.1), _at(a0, 0.675 + 0.012 * layer, 0.42), _at(a0, 0.565, r - 0.04), _at((a0 + a1) / 2 - rad(0.6 * bend), 0.44, r + 0.018), _at(a1, y1, r - 0.004)]
                H.add(curve(P, 26, OFF + 0.01 + 0.01 * layer), rng.uniform(0.095, 0.115), 0.05, _outward, taper=0.72)
    for k in range(7):                                           # 땋은 가닥으로 모이는 뿌리 결
        u = -1 + 2 * k / 6
        e = np.array(BRAID[0])
        P = [(-0.05 + 0.03 * u, 0.64, -0.12 + 0.05 * u), _at(rad(-40 - 8 * u), 0.655, 0.46), _at(rad(-50 - 5 * u), 0.52, 0.69), tuple(e + np.array([0.02 * u, 0.03, 0.03 * u]))]
        H.add(curve(P, 24, OFF + 0.04), 0.085, 0.05, _outward, taper=0.5)
    o = len(H.V)
    ax = PH.braid(H, rng, [np.array(p) + [0, -50.0, 0] for p in BRAID], R=0.058, r=0.07, turns=3.0, n=60)   # 머리 면 밀어내기를 피해 멀리서 엮음
    e = ax[-1]
    for j in range(12):                                          # 묶은 끝의 짧은 술
        q = 2 * math.pi * j / 12
        u = np.array([math.cos(q), 0, math.sin(q)])
        P = [e + u * 0.02 + [0, 0.05, 0], e + u * 0.05 + [0, -0.03, 0], e + u * 0.045 + [0, -0.06, 0], e + u * 0.012 + [0, -0.1, 0]]
        H.add(curve(P, 14, 0.0), 0.055, 0.04, lambda c, u=u: u, taper=0.8)
    for i in range(o, len(H.V)):
        H.V[i][1] += 50.0


# ------------------------------------------------------------------ 보리
def _puff(H, rng):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.34, side_low=-0.16)
    TW._curly_layer(H, rng, 120, 0.5, curl=0.035, up=0.08, gravity=2.2, ring=(0.2, 0.4, 0.6, 0.8, 0.95), front_cut=0.36)
    n = 165
    for i in range(n):                                           # 고르게 흩은 자리마다 달팽이처럼 말린 둥근 다발
        y = 1 - 2 * (i + 0.5) / n
        t = i * math.pi * (3 - math.sqrt(5))
        q = math.sqrt(1 - y * y)
        d = np.array([math.sin(t) * q, y, -math.cos(t) * q])
        f = abs(math.atan2(d[0], -d[2]))
        low = 0.46 - 0.56 * _ss(f, 0.8, 1.25) - 0.2 * _ss(f, 1.7, 2.5)
        c = on_surface(d, 0.16 + 0.035 * math.sin(2.7 * i))
        if c[1] < low:
            continue
        nn = _outward(c)
        a = np.cross(nn, [0.0, 1.0, 0.0] if abs(nn[1]) < 0.9 else [1.0, 0, 0])
        a /= np.linalg.norm(a)
        b = np.cross(nn, a)
        R, turn, s0 = rng.uniform(0.14, 0.17), rng.choice((-1, 1)), rng.uniform(0, 6.28)
        for j in range(5):                                       # 다발 하나 = 나란히 감긴 결 다섯
            w = (j - 2) / 2
            P = []
            for s in np.linspace(0, 1, 34):
                g = s0 + turn * 8.6 * (1 - s)
                r = max(0.012, R * (0.12 + 0.88 * s) + 0.026 * w)
                P.append(c + (a * math.cos(g) + b * math.sin(g)) * r + nn * (0.06 * (1 - s ** 2) - 0.05 * s - 0.012 * w * w - 0.09 * _ss(s, 0.8, 1.0)))
            H.add(P, 0.068, 0.05, lambda p, nn=nn: nn, taper=0.3)


_FN = dict(fk_wave=_wave, fk_puff=_puff)


@functools.lru_cache(None)
def _make(style, seed):
    H = Hair(seed)
    _FN[style](H, H.rng)
    return H.mesh()


def hair(style, seed=1):
    return _make(style, seed) if style in STYLES else LH.hair(style, seed)
