# -*- coding: utf-8 -*-
"""41편 인물 둘째 묶음 헤어 (범인이 탐정을 고용했다). vt_hair_b 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y, +x = 화면 왼쪽(앞에서 볼 때). 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- yr_curl (두루): 둥글게 부푼 굵은 곱슬.  yr_curl_g: 그 사이에 섞인 희끗한 다발만 (같은 자리에서 나눈 것이라 겹치지 않음).  yr_curl_all: 둘을 합친 것
- yr_side (시장): 정수리는 비고 귀 위에서 뒤통수까지 옆으로 빗은 머리
"""
import functools
import math

import numpy as np

import vt_hair_b as VB
import fk_hair_b as FB
import wl_hair_b as WB
from wl_hair_b import braid_axis, side_braid  # noqa: F401  (wl_cast_b 가 찾는 이름)
from cl_hair import _ss
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, on_surface

OFF = WB.OFF
STYLES = ("yr_curl", "yr_curl_g", "yr_curl_all", "yr_side")


def _curl(H, rng, pick):
    """머리 둘레에 고르게 얹은 굵은 고리. 옆머리(귀 위)일수록 희끗한 다발이 많음. pick(희끗한가) 인 것만 넣음."""
    low = lambda a: 0.44 - 0.44 * _ss(a, 0.95, 1.4) - 0.3 * _ss(a, 1.8, 2.6)
    n = 200
    for k in range(n):
        y = 1 - 1.5 * (k + 0.5) / n
        az = k * 2.39996
        rr = math.sqrt(max(0.0, 1 - y * y))
        d = np.array([rr * math.sin(az), y, -rr * math.cos(az)])
        a0, sg, r, w = rng.uniform(0, 6.28), rng.choice((-1, 1)), rng.uniform(0.12, 0.15), rng.uniform(0.09, 0.115)
        c = on_surface(d, 0.0)
        a = abs(math.atan2(c[0], -c[2]))
        if c[1] < low(a):
            continue
        side = _ss(a, 0.9, 1.3) * (1 - _ss(a, 1.9, 2.4)) * (1 - _ss(c[1], 0.25, 0.45))
        if not pick(k % 13 == 0 or (side > 0.5 and k % 2 == 0)):
            continue
        c = on_surface(d, 0.12 + 0.03 * math.sin(3 * az))
        u = np.cross(d, [0, 1.0, 0.2])
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        pts = [c + (u * math.cos(a0 + sg * s * 7) + v * math.sin(a0 + sg * s * 7)) * r * (1 - 0.6 * s) + d * (0.07 * s - 0.05 * (1 - s)) for s in np.linspace(0, 1, 22)]
        H.add(pts, w, 0.08, lambda q, c=c, d=d: (lambda t: t / max(1e-6, np.linalg.norm(t)))(d * 0.12 + (q - c)), taper=0.45)


def _side(H, rng):
    """귀 앞에서 뒤통수로 빗어 넘긴 짧은 다발을 엇갈려 겹침 (끝은 바깥으로 살짝 들림)."""
    def at(s, a, y, r):
        q = math.sqrt(max(0.05, 1 - (max(0.0, abs(y) - 0.28) / 0.62) ** 2)) * r
        return (s * math.sin(math.radians(a)) * q, y, -math.cos(math.radians(a)) * q)
    for s in (-1, 1):
        for row in range(6):
            y0 = 0.25 - 0.085 * row
            for j in range(6):
                a = 66 + 19 * j + 9 * (row % 2) + rng.uniform(-3, 3)
                lift = 0.03 * math.sin(2.1 * row + 1.7 * j)
                P = [at(s, a, y0, 0.6), at(s, a + 9, y0 + 0.03, 0.68), at(s, a + 24, y0 + 0.01, 0.7 + 0.01 * (row % 2)), at(s, a + 38, y0 - 0.05, 0.71), at(s, a + 47, y0 - 0.055 + lift, 0.75)]
                FB.lock(H, rng, P, 0.075, 0.014, 1.2, ph=1.1 * row + 0.7 * j, turns=0.4, n=7, m=30)


@functools.lru_cache(maxsize=32)
def _make(style, seed):
    if style not in STYLES:
        return VB.hair(style, seed)
    with WB.lite():
        H = Hair(seed)
        if style == "yr_side":
            _side(H, H.rng)
        else:
            if style != "yr_curl_g":
                H.cap(OFF * 0.8, front_line=0.39, back_low=-0.5, side_low=-0.05)
            _curl(H, H.rng, {"yr_curl": lambda g: not g, "yr_curl_g": lambda g: g, "yr_curl_all": lambda g: True}[style])
        return H.mesh()


def hair(style, seed=1):
    return _make(style, seed)
