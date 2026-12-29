# -*- coding: utf-8 -*-
"""42편 인물 둘째 묶음 헤어 (답을 다 아는데 0점 맞는 아이). yr_hair_b 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y, +x = 화면 왼쪽(앞에서 볼 때). 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- zt_sweep (탑 주인): 이마에서 뒤로 넘겨 굵게 물결치는 머리, 목덜미에서 끝이 살짝 들림 + 턱 끝의 둥근 짧은 수염.  zt_sweep0: 수염 뺀 것 (검사용)
- zt_tuft (기계 속 아이): 옆은 짧고 위로 폭신하게 솟은 층 머리
"""
import functools
import math

import numpy as np

import fk_hair_b as FB
import vt_hair_b as VB
import wl_hair_b as WB
import yr_hair_b as YB
from cl_hair import _ss
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair
from wl_hair_b import braid_axis, side_braid  # noqa: F401  (wl_cast_b 가 찾는 이름)

OFF = WB.OFF
STYLES = ("zt_sweep", "zt_sweep0", "zt_tuft")


def _at(a, y, r):
    q = math.sqrt(max(0.05, 1 - (max(0.0, abs(y) - 0.28) / 0.62) ** 2)) * r
    return (math.sin(a) * q, y, -math.cos(a) * q)


def _sweep(H, rng):
    H.cap(OFF * 0.8, front_line=0.44, back_low=-0.42, side_low=-0.02)
    n = 11
    for k in range(n):                                           # 이마선에서 정수리를 넘어 목덜미까지
        u = -1 + 2 * k / (n - 1)
        x, e = 0.46 * u, 1 - 0.5 * u * u
        zf = -math.sqrt(0.36 - x * x) * 0.97
        P = [(x, 0.45, zf), (x * 1.03, 0.6 + 0.12 * e, zf - 0.01), (x * 1.05, 0.68 + 0.1 * e, zf * 0.55), (x * 1.08, 0.7 + 0.03 * e, 0.05), (x * 1.08, 0.6, 0.42), (x * 1.02, 0.28, 0.65),
             (x, -0.08, 0.68), (x * 0.95, -0.34, 0.66), (x * 0.95, -0.45, 0.76)]
        FB.lock(H, rng, P, 0.1, 0.055, 2.6, ph=0.3 * k, turns=0.5, n=9, m=60)
    for s in (-1, 1):                                            # 관자놀이에서 귀 위를 지나 뒤로
        for row in range(6):                                     # 앞은 높고 뒤로 갈수록 흘러내림
            y, a0 = 0.5 - 0.085 * row, 0.74 + 0.105 * row
            P = [_at(s * a0, y - 0.05, 0.6), _at(s * (a0 + 0.16), y + 0.04, 0.67), _at(s * (a0 + 0.55), y - 0.02, 0.7), _at(s * (a0 + 1.0), y - 0.2, 0.71), _at(s * (a0 + 1.35), y - 0.4, 0.7), _at(s * (a0 + 1.5), max(-0.46, y - 0.55), 0.76)]
            FB.lock(H, rng, P, 0.088, 0.045, 2.0, ph=0.5 * row, turns=0.6, n=8, m=46)


def _chin(H, rng):
    """턱 끝만 도톰하게 감싸는 둥근 수염."""
    for row in range(4):
        n = 15 - row
        for k in range(n):
            u = -1 + 2 * (k + 0.5) / n
            a = math.radians(36 * u)
            s, c, y, L = math.sin(a), -math.cos(a), -0.325 + 0.04 * u * u - 0.04 * row, 0.24 * (1 - 0.45 * u * u)
            H.add([np.array([s * r, y - d * L, c * r]) for r, d in ((0.605, 0.0), (0.69 + 0.015 * (3 - row), 0.3), (0.7 + 0.015 * (3 - row), 0.7), (0.64, 1.0))], rng.uniform(0.09, 0.11), 0.05,
                  lambda q: np.array([q[0], 0.0, q[2]]) / max(1e-6, math.hypot(q[0], q[2])), taper=0.6)


def _tuft(H, rng):
    H.cap(OFF * 0.8, front_line=0.4, back_low=-0.3, side_low=0.04)
    for s in (-1, 1):
        for row in range(4):
            for j in range(6):
                a = s * (0.98 + 0.37 * j + 0.16 * (row % 2))
                y = 0.42 - 0.13 * row
                if y < 0.03 and j < 1:
                    continue
                P = [_at(a, y + 0.06, 0.6), _at(a + 0.05 * s, y, 0.68), _at(a + 0.12 * s, y - 0.12, 0.69), _at(a + 0.17 * s, y - 0.2, 0.67)]
                FB.lock(H, rng, P, 0.085, 0.012, 1.0, ph=j + row, turns=0.3, n=7, m=24)
    for ring, (nk, r0, up) in enumerate(((13, 0.44, 0.1), (9, 0.28, 0.16), (4, 0.1, 0.2))):   # 바깥으로 폭신하게 퍼지는 윗머리
        for k in range(nk):
            a = 2 * math.pi * (k + 0.5 * (ring % 2)) / nk
            s, c = math.sin(a), -math.cos(a)
            w = 0.14 + rng.uniform(-0.02, 0.02)
            P = [(s * r0 * 0.5, 0.58, c * r0 * 0.5), (s * r0, 0.72 + up * 0.5, c * r0), (s * (r0 + w), 0.74 + up * 0.5, c * (r0 + w)), (s * (r0 + w * 1.7), 0.6 + up * 0.6, c * (r0 + w * 1.7)), (s * (r0 + w * 1.9) + 0.05, 0.5 + up * 0.7, c * (r0 + w * 1.9))]
            if ring == 0:                                        # 바깥 줄은 옆머리와 이마 위로 내려와 이어짐
                y1 = 0.44 if c < -0.55 else 0.3
                P = [(s * 0.3, 0.6, c * 0.3), (s * 0.45, 0.76, c * 0.45), (s * 0.63, 0.72, c * 0.63), (s * 0.73, 0.57, c * 0.73), (s * 0.72 + 0.04, y1, c * 0.72)]
            FB.lock(H, rng, P, 0.115 if ring == 0 else 0.105, 0.02, 1.2, ph=1.3 * k, turns=0.5, n=8, m=30)


@functools.lru_cache(maxsize=32)
def _make(style, seed):
    if style not in STYLES:
        return YB.hair(style, seed)
    with WB.lite():
        H = Hair(seed)
        if style == "zt_tuft":
            _tuft(H, H.rng)
        else:
            _sweep(H, H.rng)
            if style == "zt_sweep":
                _chin(H, H.rng)
        return H.mesh()


def hair(style, seed=1):
    return _make(style, seed)
