# -*- coding: utf-8 -*-
"""31편 인물 둘째 묶음 헤어 (무덤에서 깨어난 왕의 첫 출근). yg_hair 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- gen_tie (우직 장군): 이마에서 뒤로 빗어 넘겨 뒤통수 높은 곳에 묶은 짧은 꽁지 + 짧은 턱수염.  gen_tie0: 수염 뺀 것 (검사용)
- maid_low (둘째 딸): 가운데 가르마 + 목 뒤 낮은 곳에 동그랗게 만 쪽머리.
"""
import numpy as np

import gp_hair as GH
import pk_hair as PH
import wz_hair as W
import yg_hair as YH
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from dr_hair import _beard as jaw_beard
from ng_hair import Hair, on_surface, _outward

OFF = W.OFF
STYLES = ("gen_tie", "gen_tie0", "maid_low")
GEN_DIR = np.array([0.0, 0.42, 0.9]) / np.linalg.norm([0.0, 0.42, 0.9])


def _part_flow(H, rng, tie, layers=3, n=24, slick=False):
    """이마선에서 뒤 묶은 자리까지 이어지는 겉 결. slick: 가르마 없이 곧장 뒤로 넘김."""
    for layer in range(layers):
        for k in range(n):
            for sx in (-1, 1):
                t = (k + 0.33 * layer) / (n - 1)
                j = rng.uniform(-0.012, 0.012)
                if slick:
                    x = 0.54 * t
                    z0 = -np.sqrt(max(0.0, 0.36 - x * x)) * 0.97
                    P = [(sx * x, 0.45 - 0.05 * t, z0), (sx * x * 1.02, 0.64 - 0.05 * t + j, z0 + 0.12), (sx * x, 0.68 - 0.09 * t + j, -0.12),
                         (sx * x * 0.85, 0.6 - 0.1 * t, 0.3), (sx * x * 0.3, tie[1] + 0.05, tie[2] - 0.04)]
                else:
                    z = -0.5 + 0.98 * t
                    f = 1 - _ss(t, 0.0, 0.45)
                    P = [(sx * 0.015, 0.63, z), (sx * 0.24, 0.655 - 0.12 * f + j, z - 0.1 * f), (sx * (0.5 + 0.06 * (1 - f)), 0.47 - 0.11 * f + j, z * 0.82),
                         (sx * 0.68, 0.24 - 0.1 * f + 0.1 * t, z * 0.35 + 0.1), (sx * 0.5, 0.02 + 0.06 * t, 0.52), (sx * 0.12, tie[1] + 0.08, tie[2] - 0.05)]
                H.add(curve(P, 40, OFF + 0.012 + 0.012 * layer), rng.uniform(0.13, 0.16), 0.055, _outward, taper=0.3)


def _gen(H, rng, beard=True):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.4, side_low=-0.02)
    tie = on_surface(GEN_DIR, OFF + 0.05)
    PH._back_gather(H, rng, tie, front=0.7)
    PH._side_sweep(H, rng, tie, a0=56, low=-0.38)
    PH._edge(H, rng, 0.36, -0.12)
    _part_flow(H, rng, tie, slick=True)
    GH._wrap(H, tie, GEN_DIR, r=0.125)
    ax = curve([tie + GEN_DIR * 0.04, tie + GEN_DIR * 0.2, (0.0, 0.3, 1.02), (0.0, 0.05, 1.08), (0.0, -0.18, 1.04)], 34, 0.0)
    GH._bundle(H, rng, ax, rad=0.14, wave=0.015, tip=0.7)
    if beard:
        jaw_beard(H, rng)
        for row in range(3):                                    # 턱을 감싸는 짧고 도톰한 수염 (끝이 가운데로 모임)
            for k in range(21 - row):
                u = -1 + 2 * (k + 0.5) / (21 - row)
                a = np.radians(66 * u)
                y0 = -0.4 + 0.2 * u * u - 0.03 * row
                L = 0.26 * (1 - 0.55 * u * u) + 0.05 * row
                P = [(np.sin(a) * 0.63, y0, -np.cos(a) * 0.63), (np.sin(a) * 0.65, y0 - 0.4 * L, -np.cos(a) * 0.66), (np.sin(a) * 0.55, y0 - 0.8 * L, -np.cos(a) * 0.63), (np.sin(a) * 0.44, y0 - L, -np.cos(a) * 0.58)]
                H.add(curve(P, 16, lambda q, row=row: 0.03 + 0.012 * row), rng.uniform(0.11, 0.14), 0.06, _outward, taper=0.7)


def _low(H, rng):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.4, side_low=-0.02)
    d = np.array([0.0, -0.12, 0.99])
    d /= np.linalg.norm(d)
    tie = on_surface(d, OFF + 0.05)
    PH._back_gather(H, rng, tie, front=0.7)
    _part_flow(H, rng, tie)
    PH._side_sweep(H, rng, tie, a0=58, low=-0.38)
    PH._edge(H, rng, 0.3, -0.24)
    PH._fan(H, rng, tie, 0.1, 0.055, n=41, wide=0.53)
    GH._wrap(H, tie, d, r=0.14)
    YH._bun(H, rng, tie + d * 0.17, d, R=0.24)


def hair(style, seed=1):
    if style not in STYLES:
        return YH.hair(style, seed)
    H = Hair(seed)
    if style == "maid_low":
        _low(H, H.rng)
    else:
        _gen(H, H.rng, not style.endswith("0"))
    return H.mesh()
