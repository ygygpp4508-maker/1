# -*- coding: utf-8 -*-
"""35편 인물 둘째 묶음 헤어 (접속을 끊을 수 없는 게임). wl_hair_b 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- lg_rain (여덟 살 루아): 우비 모자 아래로 보이는 앞머리·옆머리 + 모자 앞자락에서 어깨 앞으로 나온 짧은 양 갈래
- lg_pony (열한 살 루아): 같은 앞머리·옆머리 + 뒤통수 높은 곳에 하나로 묶은 머리
- lg_bun (국숫집 아주머니 = 엄마): 가운데 가르마 + 뒤로 말아 올린 쪽머리 + 귀 앞으로 흘러내린 옆 가닥.  lg_bun_w (엄마): 여기에 잔머리 조금
"""
import math

import numpy as np

import cv_cast as CV
import gp_hair as GH
import hp_hair as HP
import kw_hair_b as KB
import pk_hair as PH
import sv_hair as SH
import tw_hair as TW
import wl_hair_b as WB
import yg_hair as YH
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, on_surface, _outward

OFF = WB.OFF
STYLES = ("lg_rain", "lg_pony", "lg_bun", "lg_bun_w")
LOW = np.array([0.0, -0.12, 0.99]) / np.linalg.norm([0.0, -0.12, 0.99])
PONY = np.array([0.0, 0.74, 0.67]) / np.linalg.norm([0.0, 0.74, 0.67])
PONY_AT = on_surface(PONY, OFF + 0.05) + PONY * 0.07               # 머리끈 자리 (lg_cast_b 의 끈 메시도 이 값을 씀)
TAIL = [(0.58, -0.16, -0.34), (0.64, -0.24, -0.52), (0.69, -0.36, -0.74), (0.66, -0.6, -0.95), (0.59, -0.88, -0.98)]


def _front(H, rng):
    """루아의 앞머리와 옆머리 (여덟 살과 열한 살이 같음)."""
    TW._part_cover(H, rng, 26, part_x=0.0)
    TW._front_fill(H, rng, n=32, cut=0.33, width=0.13, length=0.67, spread=0.94)
    GH._face_sides(H, rng, -0.3, -0.16)


def _rain(H, rng):
    H.cap(OFF * 0.8, front_line=0.28, back_low=-0.42, side_low=-0.1)
    _front(H, rng)
    for sx in (-1, 1):
        ax = curve([(sx * x, y - 50.0, z) for x, y, z in TAIL], 34, 0.0)     # 머리 면 밀어내기를 피해 멀리서 엮음
        o = len(H.V)
        GH._bundle(H, rng, ax, rad=0.1, wave=0.03, tip=0.7, r0=0.07)
        for i in range(o, len(H.V)):
            H.V[i][1] += 50.0


def _pony(H, rng):
    H.cap(OFF * 0.8, front_line=0.28, back_low=-0.42, side_low=-0.1)
    tie = on_surface(PONY, OFF + 0.05)
    dirs = []
    for k in range(120):
        az = 2 * math.pi * k / 120
        rr = (0.35, 0.6, 0.85)[k % 3]
        dirs.append((math.sin(az) * rr, 0.72, -math.cos(az) * rr))
    for k in range(200):
        az = math.radians(56 + 124 * ((k // 2) % 50) / 49) * (1 if k % 2 else -1)
        dirs.append((math.sin(az) * 0.9, (-0.44, -0.2, 0.05, 0.32)[(k // 2) % 4] + rng.uniform(-0.05, 0.05), -math.cos(az) * 0.9))
    HP._gather_to(H, rng, dirs, [tie], width=(0.15, 0.2))
    _comb(H, rng, tie)
    GH._wrap(H, tie, PONY, r=0.12)
    ax = curve([tie + PONY * 0.02, tie + PONY * 0.2, (0.0, 0.84, 0.98), (0.0, 0.62, 1.2), (0.02, 0.2, 1.28), (0.03, -0.1, 1.24), (0.04, -0.4, 1.14)], 60, 0.0)
    GH._bundle(H, rng, ax, rad=0.15, wave=0.03, tip=0.75, r0=0.07)
    _front(H, rng)


def _comb(H, rng, tie, lo=-0.42, span=112, low=False):
    """뒤통수를 묶은 자리로 곧게 빗은 겉결 (틈과 뭉툭한 뿌리를 덮음). low: 정수리에서 아래로, 아니면 목덜미에서 위로."""
    at = lambda a, r, y: (math.sin(a) * r, y, math.cos(a) * r)     # a = 0 이 뒤 가운데
    for row in range(2):
        n = 30 if not low else 34
        for k in range(n):
            u = -1 + 2 * (k + 0.5 * row) / (n - 0.5)
            a, j = math.radians(span * u), rng.uniform(-0.012, 0.012)
            if low:
                P = [(0.42 * u, 0.64, -0.1 + 0.12 * abs(u)), at(a * 0.9, 0.5, 0.63), at(a * 0.95, 0.67, 0.38 + j), at(a * 0.6, 0.69, 0.12), tuple(tie)]
            else:
                P = [at(a, 0.66, lo + 0.06 * abs(u) + j), at(a * 0.92, 0.68, -0.12), at(a * 0.74, 0.69, 0.22), at(a * 0.5, 0.66, 0.5), tuple(tie)]
            H.add(curve(P, 40, OFF + 0.05 + 0.014 * row), rng.uniform(0.14, 0.165), 0.055, _outward, taper=0.3)


def _wisps(H, P, n=3, w=0.085):
    """한 자리에서 흘러내린 가는 다발. P: 지나는 점."""
    for k in range(n):
        d = (k - (n - 1) / 2) * 0.03
        H.add(curve([(x + d * (0.4 + 0.3 * i), y + 0.02 * k * i / len(P), z) for i, (x, y, z) in enumerate(P)], 24, OFF + 0.035 + 0.01 * k), w, 0.055, _outward, taper=0.85)


def _bun(H, rng, more):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.4, side_low=-0.02)
    tie = on_surface(LOW, OFF + 0.05)
    PH._back_gather(H, rng, tie, front=0.7)
    KB._part_flow(H, rng, tie)
    PH._side_sweep(H, rng, tie, a0=58, low=-0.38)
    PH._edge(H, rng, 0.3, -0.24)
    _comb(H, rng, tie, span=106, low=True)
    GH._wrap(H, tie, LOW, r=0.14)
    YH._bun(H, rng, tie + LOW * 0.17, LOW, R=0.24)
    for s in (-1, 1):                                              # 귀 앞으로 흘러내린 옆 가닥
        _wisps(H, [(s * 0.5, 0.42, -0.44), (s * 0.6, 0.2, -0.4), (s * 0.64, -0.06, -0.36), (s * 0.6, -0.3, -0.38), (s * 0.54, -0.42, -0.42)], 4, 0.1)
    if more:                                                       # 엄마: 이마 옆과 귀 뒤의 잔머리
        _wisps(H, [(0.04, 0.63, -0.34), (0.16, 0.6, -0.56), (0.3, 0.46, -0.58), (0.42, 0.34, -0.5)], 3, 0.08)
        _wisps(H, [(-0.03, 0.63, -0.34), (-0.12, 0.6, -0.58), (-0.22, 0.48, -0.62), (-0.3, 0.37, -0.58)], 2, 0.075)
        for s in (-1, 1):
            _wisps(H, [(s * 0.58, 0.0, 0.3), (s * 0.6, -0.2, 0.34), (s * 0.58, -0.38, 0.38), (s * 0.62, -0.48, 0.4)], 3, 0.08)


def hair(style, seed=1):
    if style not in STYLES:
        return WB.hair(style, seed)
    H = Hair(seed)
    with WB.lite():
        if style == "lg_rain":
            _rain(H, H.rng)
        elif style == "lg_pony":
            _pony(H, H.rng)
        else:
            _bun(H, H.rng, style == "lg_bun_w")
    return SH.lift_fringe(H.mesh())
