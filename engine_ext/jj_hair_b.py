# -*- coding: utf-8 -*-
"""38편 인물 둘째 묶음 헤어 (죽은 척만 하는 최강 헌터). fk_hair_b 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y, +x = 화면 왼쪽(앞에서 볼 때). 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- jj_high (마루): 뒤로 빗어 정수리 뒤 높은 곳에서 묶은 긴 꽁지 + 한쪽으로 흐르는 앞머리
- jj_beard (곰솥): 짧게 넘긴 머리 + 둥근 턱수염.  jj_beard0: 수염 뺀 것 (검사용)
- jj_wave (손님 여자): 채운 앞머리의 긴 머리.  wave_fall(): 어깨 앞과 등 뒤로 굽이치는 다발 (몸통에 붙음)
- jj_curl (토리): 턱선까지 폭신하게 부푼 짧은 곱슬 단발 + 말린 앞머리
"""
import math

import numpy as np

import fk_hair_b as FB
import gp_hair as GH
import pk_hair as PH
import sv_hair as SH
import tw_hair as TW
import wl_hair_b as WB
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, on_surface, _outward

OFF = WB.OFF
STYLES = ("jj_high", "jj_beard", "jj_beard0", "jj_curl", "jj_wave")
HIGH_DIR = np.array([0.0, 0.74, 0.67]) / np.linalg.norm([0.0, 0.74, 0.67])
SH.ROWS["jj_beard"] = ((36, (0.39, 0.06, -0.33), 0.0, 0.0, 0.13), (32, (0.41, 0.1, -0.22), 0.026, 0.014, 0.14), (24, (0.45, 0.24, -0.02), 0.055, 0.032, 0.155), (15, (0.51, 0.4, 0.23), 0.09, 0.045, 0.16))


def high_tie():
    """묶은 자리(머리 좌표)와 바깥 방향. 끈 메시도 이 값을 씀."""
    return on_surface(HIGH_DIR, OFF + 0.05), HIGH_DIR


def _high(H, rng):
    H.cap(OFF * 0.8, front_line=0.4, back_low=-0.36, side_low=0.04)
    tie, d = high_tie()
    PH._back_gather(H, rng, tie, low=-0.24, front=0.7)
    PH._side_sweep(H, rng, tie, a0=60, low=-0.16)
    PH._edge(H, rng, 0.42, 0.06)
    for layer in range(3):                                       # 이마에서 묶은 자리까지 곧게 넘긴 결
        for k in range(24):
            for sx in (-1, 1):
                t = (k + 0.33 * layer) / 23
                j = rng.uniform(-0.012, 0.012)
                x = 0.55 * t
                z0 = -math.sqrt(max(0.0, 0.36 - x * x)) * 0.97
                P = [(sx * x, 0.45 - 0.05 * t, z0), (sx * x * 1.02, 0.64 - 0.05 * t + j, z0 + 0.12), (sx * x * 0.98, 0.69 - 0.08 * t + j, -0.14), (sx * x * 0.62, 0.71 - 0.03 * t, 0.2), (sx * x * 0.16, tie[1] + 0.03, tie[2] - 0.05)]
                H.add(curve(P, 34, OFF + 0.012 + 0.012 * layer), rng.uniform(0.13, 0.155), 0.055, _outward, taper=0.35)
    for layer in range(2):                                       # 목덜미에서 위로 빗어 올린 결
        for k in range(25):
            a = math.radians(-78 + 156 * (k + 0.5 * layer) / 24)
            s, c = math.sin(a), math.cos(a)
            P = [(s * 0.62, -0.35 + 0.05 * layer + 0.06 * abs(s), c * 0.62), (s * 0.66, -0.08, c * 0.66), (s * 0.6, 0.28, c * 0.66), (s * 0.3, 0.52, 0.18 + c * 0.44), (s * 0.05, tie[1] - 0.02, tie[2] - 0.01)]
            H.add(curve(P, 30, OFF + 0.03 + 0.012 * layer), rng.uniform(0.13, 0.155), 0.055, _outward, taper=0.35)
    GH._wrap(H, tie, d, r=0.13)
    ax = curve([tie + d * 0.03, tie + d * 0.2, (0.03, 0.86, 1.0), (0.08, 0.48, 1.26), (0.13, 0.0, 1.32), (0.12, -0.5, 1.28), (0.04, -0.98, 1.2)], 56, 0.0)
    GH._bundle(H, rng, ax, nrs=((9, 0.45), (20, 1.0)), rad=0.16, wave=0.03, tip=0.8, r0=0.06)
    for layer in range(3):                                       # -x 쪽 가르마에서 +x 로 흐르는 앞머리 (끝이 몇 갈래로 모임)
        n = 9
        for k in range(n):
            c = -0.85 + 1.75 * (k + 0.33 * layer) / n
            for q in range(5):
                u = (q - 2) / 2
                a0, a1 = math.radians(34 * c - 10 + 5 * u), math.radians(52 * c + 9 + 1.6 * u)
                y1 = 0.345 - 0.17 * _ss(abs(c + 0.05), 0.62, 1.0) + 0.022 * layer + 0.03 * abs(u) + 0.02 * math.sin(2.7 * k + layer)
                r = 0.672 + 0.018 * layer
                at = lambda a, y, g: (math.sin(a) * g, y, -math.cos(a) * g)
                P = [(-0.1 + 0.06 * c, 0.66, -0.14), at(a0, 0.7 + 0.012 * layer, 0.42), at(a0 + 0.3 * (a1 - a0), 0.585, r - 0.03), at(a0 + 0.7 * (a1 - a0), 0.47, r + 0.024), at(a1, y1, r)]
                H.add(curve(P, 24, OFF + 0.03 + 0.012 * layer), rng.uniform(0.095, 0.115), 0.05, _outward, taper=0.85)


def wave_fall(seed):
    """몸통에 붙는 물결 머리: 등 뒤 다발(fk_hair_b.wave_back) + 어깨를 넘어 가슴 앞으로 내려온 다발 (몸통 좌표. 고개를 돌려도 팔에 닿지 않음)."""
    H = Hair(seed + 7)
    for s in (-1, 1):
        for j, (x, y1, z, ph) in enumerate(((0.71, 0.0, -0.7, 0.0), (0.8, 0.22, -0.68, 1.6), (0.64, 0.3, -0.74, 3.0))):
            P = [(s * (x - 0.1), 1.5, -0.1), (s * (x - 0.02), 1.3, -0.3), (s * x, 1.12, -0.56), (s * x, 0.82, z), (s * (x + 0.01), 0.45, z - 0.02), (s * (x - 0.05), y1, z)]
            FB.lock(H, H.rng, P, 0.115, 0.045, 1.8, ph=ph + 0.7 * s, n=10, m=54)
    b = FB.wave_back(seed)                                       # 뿌리가 뒤통수 밖으로 비치지 않게 안쪽으로
    b["verts"] = [[x, y, z - 0.14 * float(_ss(y, 1.12, 1.45))] for x, y, z in b["verts"]]
    return _join(H.mesh(), b)


def _join(a, b):
    n = len(a["verts"])
    return dict({k: list(a[k]) + list(b[k]) for k in a if k != "faces"}, faces=list(a["faces"]) + [[q + n for q in f] for f in b["faces"]])


def _round_beard(H, rng):
    """턱을 폭 감싸는 둥글고 도톰한 수염 (끝이 안으로 말려 공처럼 보임)."""
    WB.jaw_beard(H, rng)
    for row in range(4):
        n = 21 - row
        for k in range(n):
            u = -1 + 2 * (k + 0.5) / n
            a = math.radians(68 * u)
            s, c = math.sin(a), -math.cos(a)
            y0 = -0.36 + 0.24 * u * u - 0.035 * row
            L = (0.36 - 0.05 * row) * (1 - 0.6 * u * u) * rng.uniform(0.95, 1.05)
            o = 0.026 * (3 - row) * (1 - 0.85 * u * u) - 0.05 * u * u
            P = [(s * 0.63, y0, c * 0.63), (s * (0.69 + o), y0 - 0.3 * L, c * (0.7 + o)), (s * (0.66 + o), y0 - 0.7 * L, c * (0.69 + o)), (s * 0.5, y0 - L, c * 0.58)]
            H.add(curve(P, 18, lambda q, row=row: 0.03 + 0.01 * row), rng.uniform(0.12, 0.145), 0.065, _outward, taper=0.6)


def _curl(H, rng):
    """폭신한 곱슬 단발: 굵은 고리 다발을 턱선까지 고르게. 안경 앞은 비움."""
    H.cap(OFF * 0.8, front_line=0.36, back_low=-0.42, side_low=-0.18)
    TW._curly_layer(H, rng, 150, 0.7, curl=0.045, up=0.1, gravity=2.2, ring=(0.3, 0.45, 0.6, 0.75, 0.9), front_cut=0.34, freq=24)
    n = 210
    for k in range(n):
        y = 1 - 1.62 * (k + 0.5) / n
        az = k * 2.39996
        rr = math.sqrt(max(0.0, 1 - y * y))
        d = np.array([rr * math.sin(az), y, -rr * math.cos(az)])
        c = on_surface(d, 0.0)
        a = abs(math.atan2(c[0], -c[2]))
        low = 0.44 - 0.66 * _ss(a, 0.98, 1.35) - 0.08 * _ss(a, 1.8, 2.6)          # 이마는 눈썹 위, 옆은 턱선, 뒤는 목덜미
        if c[1] < low:
            continue
        o = 0.12 + 0.03 * math.sin(3 * az) + 0.05 * _ss(a, 1.1, 1.7) * (1 - _ss(c[1], 0.1, 0.5))
        c = on_surface(d, o)
        u = np.cross(d, [0, 1.0, 0.2])
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        a0, sg, R = rng.uniform(0, 6.28), rng.choice((-1, 1)), rng.uniform(0.115, 0.145)
        pts = [c + (u * math.cos(a0 + sg * s * 7.2) + v * math.sin(a0 + sg * s * 7.2)) * R * (1 - 0.6 * s) + d * (0.07 * s - 0.05 * (1 - s)) for s in np.linspace(0, 1, 22)]
        H.add(pts, rng.uniform(0.1, 0.125), 0.085, lambda q, c=c, d=d: (lambda w: w / max(1e-6, np.linalg.norm(w)))(d * 0.12 + (q - c)), taper=0.45)


def hair(style, seed=1):
    if style not in STYLES:
        return FB.hair(style, seed)
    if style == "jj_wave":
        return FB.hair("wave_long", seed)
    with WB.lite():
        H = Hair(seed)
        if style == "jj_high":
            _high(H, H.rng)
        elif style == "jj_curl":
            _curl(H, H.rng)
        else:
            SH._wind(H, H.rng, "jj_beard")
            if style == "jj_beard":
                _round_beard(H, H.rng)
        return H.mesh()
