# -*- coding: utf-8 -*-
"""37편 "측정기가 고장 난 줄 알았다" 헤어 둘째 묶음 (교장, 병사, 학생들). 앞편 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- zr_elder (교장): 정수리는 벗어지고 옆·뒤만 풍성한 구름 머리 + 가슴까지 오는 몽실한 수염.  zr_elder0: 수염 뺀 것 (검사용)
- zr_curl (학생 2): 바짝 자른 동글동글한 짧은 곱슬
- zr_wave (학생 3): 어깨에 닿는 굵은 물결, 옆으로 넘긴 앞머리
"""
import functools
import math

import numpy as np

import fk_hair as FA
import fk_hair_b as FB
import gp_hair
import kw_hair
import mu_hair
import tw_hair as TW
import wz_hair as W
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, _outward, on_surface

OFF = W.OFF
STYLES = ("zr_elder", "zr_elder0", "zr_curl", "zr_wave")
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


def _elder(H, rng, beard=True):
    L = FB.lock
    for s in (-1, 1):                                            # 귀 위에서 뒤통수까지: 바깥으로 부풀었다가 안으로 말리는 굵은 다발
        for layer in range(2):
            for k in range(7):
                a = rad(80 + 15.5 * k + 7 * layer)
                y0, o = 0.24 - 0.1 * layer, 0.05 + 0.03 * layer
                ye = -0.3 - 0.05 * math.sin(1.7 * k) + 0.06 * layer
                L(H, rng, [_at(s * a, y0, 0.58), _at(s * (a + 0.05), y0 + 0.05, 0.68 + o), _at(s * (a + 0.1), 0.02, 0.76 + o), _at(s * (a + 0.08), ye + 0.1, 0.74 + o), _at(s * a, ye, 0.63)], 0.13, 0.035, 1.3, ph=1.9 * k + layer, turns=0.8, n=10, m=34)
    if not beard:
        return
    for s in (-1, 1):                                            # 귀 앞에서 턱으로 이어지는 구레나룻
        for k, (a, y) in enumerate(((78, 0.05), (68, -0.12), (57, -0.26))):
            L(H, rng, [_at(s * rad(a), y, 0.6), _at(s * rad(a - 4), y - 0.12, 0.7), _at(s * rad(a - 12), y - 0.28, 0.75), _at(s * rad(a - 22), y - 0.42, 0.78)], 0.11, 0.03, 1.2, ph=1.3 * k, turns=0.7, n=10, m=30)
    for layer, (n, ln, w) in enumerate(((8, 0.9, 0.5), (7, 0.72, 0.46), (6, 0.5, 0.42))):   # 턱에서 가슴 앞으로 굽이치며 모이는 세 겹
        for k in range(n):
            u = -1 + 2 * (k + 0.5) / n
            a, o = rad(58 * u), 0.05 * layer
            y0 = -0.5 + 0.24 * u * u
            le = ln * (1 - 0.42 * u * u)
            sx, cz = math.sin(a), -math.cos(a)
            L(H, rng, [(sx * 0.58, y0 + 0.02, cz * 0.58), (sx * 0.72, y0 - 0.12, cz * 0.66 - 0.06 - o), (w * 0.98 * u, y0 - 0.45 * le, -0.78 - o), (w * 0.72 * u, y0 - 0.78 * le, -0.83 - o), (w * 0.4 * u, y0 - le, -0.82 - o)], 0.15, 0.045, 1.8, ph=1.7 * k + 2.1 * layer, turns=0.8, n=11, m=44)


def _curl(H, rng):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.3, side_low=-0.08)
    n = 210
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        t = i * math.pi * (3 - math.sqrt(5))
        q = math.sqrt(1 - y * y)
        d = np.array([math.sin(t) * q, y, -math.cos(t) * q])
        f = abs(math.atan2(d[0], -d[2]))
        c = on_surface(d, 0.075 + 0.02 * math.sin(2.7 * i))
        if c[1] < 0.45 - 0.42 * _ss(f, 0.85, 1.25) - 0.24 * _ss(f, 1.7, 2.5):
            continue
        curl_at(H, rng, c, _outward(c), rng.uniform(0.11, 0.13), 0.05, 0.056)


def _wave(H, rng):
    H.cap(OFF * 0.8, front_line=0.34, back_low=-0.4, side_low=-0.24)
    for layer in range(4):                                       # 정수리에서 어깨까지 굽이치는 다발: 일곱 가닥이 같은 물결을 타고 끝에서 모임
        n = 10
        for k in range(n):
            for sx in (-1, 1):
                ac = 52 + 130 * (k + 0.25 * layer + 0.1) / n
                o, ph = 0.034 * layer, 1.7 * k + 2.3 * layer + (1.1 if sx > 0 else 0.0)
                for q in range(7):
                    u = (q - 3) / 3
                    a = rad(min(182, max(48, ac + 9 * u)))
                    bk = _ss(a, 2.2, 3.0)
                    b = a + rad(13) * (1 - _ss(a, rad(58), rad(120)))
                    y1 = -0.5 + 0.05 * layer + 0.03 * math.sin(ph) + 0.06 * abs(u) ** 1.6 + rng.uniform(-0.008, 0.008)
                    up = 0.05 + 0.4 * o
                    pts = [(sx * 0.04 * math.sin(a), 0.62 + up, max(-0.42, min(0.3, -math.cos(a) * 0.42))), _at(sx * a, 0.61 + up, 0.4), _at(sx * (a + 0.1 * (b - a)), 0.42, 0.645 + o)]
                    for t in np.linspace(0.18, 1.0, 11):
                        y = 0.36 + (y1 - 0.36) * t
                        g = _ss(t, 0.05, 0.4)
                        r = 0.69 + o + (0.08 + 0.03 * bk) * _ss(t, 0.1, 0.7) + 0.06 * g * math.sin(9.0 * y + ph) - 0.05 * _ss(t, 0.86, 1.0) - 0.012 * u * u
                        c = a - rad(9 * u) * 0.5 * _ss(t, 0.6, 1.0)
                        pts.append(_at(sx * (c + (b - a) * t) + 0.09 * g * math.sin(9.0 * y + ph + 1.4), y, r))
                    H.add(curve(pts, 40, OFF + 0.006 + 0.01 * layer), rng.uniform(0.1, 0.12), 0.055, _outward, taper=0.82)
    TW._part_cover(H, rng, 26, part_x=0.0)
    for k in range(5):
        x = 0.022 * (k - 2)
        H.add(curve([(x, 0.6, -0.34), (x, 0.668, -0.2), (x, 0.675, 0.05), (x, 0.665, 0.27), (1.5 * x, 0.56, 0.5)], 26, OFF + 0.012), 0.1, 0.05, _outward, taper=0.6)
    for layer in range(3):                                       # 화면 왼쪽으로 비스듬히 넘긴 앞머리 (끝은 눈썹 위)
        for k in range(26):
            c = -1 + 2 * (k + 0.33 * layer) / 25.5
            a0, a1 = rad(44 * c - 10), rad(50 * c + 9)
            y1 = 0.35 - 0.16 * _ss(c, 0.62, 1.0) - 0.05 * _ss(-c, 0.8, 1.0) + 0.015 * layer + 0.014 * math.sin(2.1 * k + layer)
            r = 0.668 + 0.02 * layer
            P = [(-0.06 + 0.05 * c, 0.62, -0.1), _at(a0, 0.675 + 0.012 * layer, 0.42), _at(a0, 0.565, r - 0.04), _at((a0 + a1) / 2, 0.45, r + 0.018), _at(a1, y1, r - 0.004)]
            H.add(curve(P, 26, OFF + 0.01 + 0.01 * layer), rng.uniform(0.1, 0.12), 0.05, _outward, taper=0.72)


_FN = dict(zr_elder=_elder, zr_elder0=lambda H, rng: _elder(H, rng, False), zr_curl=_curl, zr_wave=_wave)


@functools.lru_cache(None)
def _make(style, seed):
    H = Hair(seed)
    _FN[style](H, H.rng)
    return H.mesh()


def hair(style, seed=1):
    if style in STYLES:
        return _make(style, seed)
    for m in (FA, gp_hair, mu_hair, kw_hair):
        if style in m.STYLES:
            return m.hair(style, seed)
    return FB.hair(style, seed)
