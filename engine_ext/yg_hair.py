# -*- coding: utf-8 -*-
"""29편 헤어 (으르렁산의 전설의 열매). pk_hair 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- ink_curl (무진, 주인공): 폭신하게 부푼 굵은 곱슬.  ink_lock: 앞머리에 섞인 귤색 한 가닥 (따로 색을 입히는 메시)
- peach_buns (소담): 양쪽으로 동그랗게 말아 올린 머리 + 채운 앞머리.
"""
import math

import numpy as np

import gp_hair as GH
import pk_hair as PH
import tw_hair as TW
import wz_hair as W
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, on_surface, _outward

OFF = W.OFF
STYLES = ("ink_curl", "ink_lock", "peach_buns")
BUN = (0.66, 0.66, 0.06)                                        # 묶는 방향 (양쪽 대칭)


def _lock(H, rng):
    """이마 한쪽으로 흘러내린 도톰한 한 가닥."""
    for k in range(9):
        u = (k - 4) / 4
        a = math.radians(-13 + 9 * u)
        b = a - math.radians(9 - 5 * u)
        P = [(math.sin(a) * 0.3, 0.7, -0.1), (math.sin(a) * 0.52, 0.72, -0.4), (math.sin(a) * 0.72, 0.56, -math.cos(a) * 0.7), (math.sin(b) * 0.72, 0.4, -math.cos(b) * 0.72),
             (math.sin(b - 0.04) * 0.69, 0.325 + 0.02 * abs(u), -math.cos(b - 0.04) * 0.69)]
        H.add(curve(P, 30, lambda q: OFF + 0.05 + (0.17 + 0.03 * (1 - u * u)) * math.sin(math.pi * min(1.0, 0.15 + q * 0.8))), rng.uniform(0.11, 0.13), 0.08, _outward, taper=0.85)


def _bun(H, rng, c, nn, R=0.25):
    """동그랗게 돌돌 만 머리: 축을 감아 도는 굵은 가닥을 겹겹이."""
    u = np.cross(nn, [0, 0, 1.0])
    u /= np.linalg.norm(u)
    v = np.cross(nn, u)
    out = lambda q: (lambda w: w / max(1e-6, np.linalg.norm(w)))(q - c)
    for layer in range(2):
        r0 = R - 0.035 * (1 - layer)
        for row in range(9):
            la = math.radians(-58 + 17.5 * row + 6 * layer)
            n = max(3, int(round(9 * math.cos(la))))
            for k in range(n):
                a0 = 2 * math.pi * (k + 0.5 * layer) / n + 0.5 * row
                pts = []
                for s in np.linspace(0, 1, 14):
                    a, l2 = a0 + s * 2 * math.pi / n * 1.75, la + 0.32 * s
                    r = r0 + 0.012 * math.sin(math.pi * s)
                    pts.append(c + (u * math.cos(a) + v * math.sin(a)) * math.cos(l2) * r + nn * math.sin(l2) * r)
                H.add(pts, rng.uniform(0.09, 0.11), 0.06, out, taper=0.55)


def _buns(H, rng):
    H.cap(OFF * 0.8, front_line=0.3, back_low=-0.42, side_low=-0.1)
    for sx in (-1, 1):
        d = np.array([sx * BUN[0], BUN[1], BUN[2]])
        nn = d / np.linalg.norm(d)
        tie = on_surface(d, OFF + 0.05)
        dirs = [(sx * (0.03 + 0.12 * (k % 3) / 2), 0.95, -0.4 + 1.1 * k / 59) for k in range(60)]
        for k in range(130):                                    # 옆·뒤통수·목덜미에서 위로 빗어 올림
            az = math.radians(58 + 121 * (k % 26) / 25 + rng.uniform(-2, 2))
            yy = (-0.42, -0.25, -0.05, 0.15, 0.35)[k // 26] + rng.uniform(-0.04, 0.04)
            dirs.append((sx * abs(math.sin(az)) * 0.9 + sx * 0.02, yy, -math.cos(az) * 0.9))
        GH._pull(H, rng, dirs, tie)
        GH._wrap(H, tie, nn, r=0.15)
        _bun(H, rng, tie + nn * 0.2, nn)
        for layer in range(2):                                  # 가르마에서 양쪽 묶은 자리로: 정수리 뒤 빈틈을 덮는 겉 결
            for k in range(26):
                z = -0.3 + 0.93 * (k + 0.5 * layer) / 25
                y = 0.6 if z < 0.4 else 0.6 - 1.5 * (z - 0.4) ** 1.3
                P = [(sx * -0.03, y + 0.02, z), (sx * 0.16, y + 0.03, z * 0.96), (sx * 0.34, 0.6 + 0.2 * (y - 0.6), z * 0.7 + 0.02), tuple(tie * 0.97)]
                H.add(curve(P, 26, lambda q, layer=layer: OFF + 0.03 + 0.012 * layer), rng.uniform(0.12, 0.15), 0.055, _outward, taper=0.3)
    TW._part_cover(H, rng, 24, part_x=0.0)
    TW._front_fill(H, rng, n=32, cut=0.315, width=0.13, length=0.66, spread=0.94)
    GH._face_sides(H, rng, -0.2, -0.08)


def hair(style, seed=1):
    if style not in STYLES:
        return PH.hair(style, seed)
    if style == "ink_curl":
        return GH.hair("cloud_curl", seed)
    H = Hair(seed)
    (_lock if style == "ink_lock" else _buns)(H, H.rng)
    return H.mesh()
