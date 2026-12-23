# -*- coding: utf-8 -*-
"""30편 헤어 (드래곤을 중고로 샀어요). yg_hair 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 모든 앞머리 끝은 새 표정의 눈썹 위로 고르게 올림 (lift_fringe).

- sky_pony (나래, 주인공): 높이 하나로 묶어 찰랑이는 긴 포니테일 + 이마를 채운 앞머리와 옆머리.  sky_tip: 꼬리 끝의 짙은 결 (따로 색을 입히는 메시)
- olive_sweep (세빈): 옆 가르마에서 한쪽으로 매끈하게 넘긴 머리.
"""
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
STYLES = ("sky_pony", "sky_tip", "olive_sweep")
BROW = 0.338

PONY_D = np.array([0.0, 0.74, 0.67])                             # 묶는 방향 (정수리 뒤)
PONY_N = PONY_D / np.linalg.norm(PONY_D)
PONY_TIE = on_surface(PONY_D, OFF + 0.05)
_AX = [PONY_TIE + PONY_N * 0.04, PONY_TIE + PONY_N * 0.2, (0.01, 0.86, 1.02), (0.05, 0.6, 1.27), (0.1, 0.2, 1.36), (0.1, -0.2, 1.33), (0.03, -0.56, 1.3), (-0.05, -0.84, 1.4)]


def lift_fringe(g, top=BROW):
    """앞머리 끝을 눈썹 위로 올림: 이마 앞 가닥을 위쪽으로 고르게 줄임 (잘라 내지 않아 끝 모양이 그대로 남음)."""
    V = np.array(g["verts"])
    a = np.degrees(np.abs(np.arctan2(V[:, 0], -V[:, 2])))
    r = np.hypot(V[:, 0], V[:, 2])
    k = np.clip((a - 32) / 14, 0, 1)
    w = (1 - k ** 2 * (3 - 2 * k)) * (r > 0.3)
    m = (a < 30) & (r > 0.45) & (V[:, 1] > 0.1) & (V[:, 1] < 0.6)
    lo = V[m, 1].min() if m.any() else 1.0
    if lo >= top:
        return g
    y = V[:, 1]
    up = np.where(y >= lo, (top - lo) * np.clip((0.62 - y) / (0.62 - lo), 0, 1), (top - lo) * np.clip((y - lo + 0.3) / 0.3, 0, 1))
    V[:, 1] = y + up * w
    g["verts"] = [[round(float(v), 4) for v in p] for p in V]
    return g


def _pony_axis():
    return curve(_AX, 46, 0.0)


def _pony(H, rng):
    H.cap(OFF * 0.8, front_line=0.32, back_low=-0.38, side_low=-0.08)
    tie = PONY_TIE
    dirs = []
    for k in range(120):                                          # 정수리
        az = 2 * math.pi * k / 120
        rr = (0.3, 0.55, 0.8)[k % 3]
        if -math.cos(az) > 0.5 and rr > 0.4:
            continue
        dirs.append((math.sin(az) * rr, 0.95, -math.cos(az) * rr + 0.08))
    for k in range(250):                                          # 옆·뒤통수·목덜미에서 위로 빗어 올림
        az = math.radians(60 + 120 * ((k // 2) % 50) / 49) * (1 if k % 2 else -1)
        dirs.append((math.sin(az) * 0.9, (-0.37, -0.22, -0.04, 0.16, 0.36)[(k // 2) % 5] + rng.uniform(-0.04, 0.04), -math.cos(az) * 0.9))
    GH._pull(H, rng, dirs, tie)
    for layer in range(2):                                        # 뒤통수 겉 결: 목덜미에서 묶은 자리까지 한 번에
        for k in range(34):
            u = -1 + 2 * (k + 0.5 * layer) / 33
            a = math.pi - math.radians(96) * u
            s, c = math.sin(a), -math.cos(a)
            y0 = -0.38 + 0.2 * abs(u) ** 2
            P = [(s * 0.655, y0, c * 0.655), (s * 0.67, y0 + 0.28, c * 0.67), (s * 0.62, 0.32, c * 0.64), (s * 0.4, 0.53, c * 0.3 + 0.28), (s * 0.1 + tie[0], tie[1] - 0.03, tie[2])]
            H.add(curve(P, 34, OFF + 0.028 + 0.013 * layer), rng.uniform(0.13, 0.155), 0.055, _outward, taper=0.25)
    GH._bundle(H, rng, _pony_axis(), nrs=((9, 0.45), (17, 0.8), (24, 1.08)), rad=0.2, wave=0.034, tip=0.7, r0=0.075)
    TW._part_cover(H, rng, 24, part_x=0.03)
    TW._front_fill(H, rng, n=32, cut=0.33, width=0.13, length=0.67, spread=0.94)
    GH._face_sides(H, rng, -0.3, -0.12)


def _pony_tip(H, rng):
    """꼬리 끝 3분의 1을 감싸는 짙은 결: 겉 다발보다 살짝 바깥, 위쪽 끝은 뾰족하게 섞임."""
    ax = np.array(_pony_axis())
    n = len(ax)
    for ring, (nr, k_) in enumerate(((14, 0.72), (22, 1.14))):
        for k in range(nr):
            a0 = 2 * math.pi * k / nr + 0.2 * ring
            i0 = int(n * (0.63 + 0.07 * math.sin(2.7 * k) + 0.02 * ring))
            pts = []
            for i in range(i0, n):
                s = i / (n - 1)
                t = ax[min(n - 1, i + 1)] - ax[max(0, i - 1)]
                t = t / np.linalg.norm(t)
                b = np.cross(t, [0.0, 0.0, 1.0])
                b /= np.linalg.norm(b)
                n2 = np.cross(b, t)
                r = 0.275 * (1 - 0.7 * _ss(s, 0.55, 1.0)) * k_ + 0.012
                a = a0 + 0.7 * s
                w = 0.034 * math.sin(s * 13 + 0.5 * math.floor(k / 3))
                pts.append(ax[i] + b * (math.cos(a) * r + w) + n2 * (math.sin(a) * r * 0.64))
            pts.append(pts[-1] + (pts[-1] - pts[-2]) * rng.uniform(0.6, 1.8))
            H.add(pts, rng.uniform(0.11, 0.14), 0.06, lambda c: (lambda q: q / max(1e-6, np.linalg.norm(q)))(c - ax[np.argmin(((ax - c) ** 2).sum(1))]), taper=0.85, )


def _sweep(H, rng):
    """옆 가르마(화면 오른쪽 = -x 쪽)에서 +x 로 매끈하게 넘긴 머리: 앞은 살짝 솟았다 옆으로 눕고, 뒤는 짧게 정리."""
    for q in ("cap",):
        H.cap(OFF * 0.8, front_line=0.46, back_low=-0.36, side_low=-0.1)
    px = -0.27
    for layer in range(3):                                        # 가르마에서 +x 로 덮는 긴 결
        n = 30
        for k in range(n):
            t = (k + 0.5 * (layer % 2)) / (n - 1)                  # 앞 -> 뒤
            z0 = -0.5 + 0.98 * t
            a1 = math.radians(56 + 100 * t)                         # 끝나는 방위각
            y1 = 0.12 - 0.3 * _ss(t, 0.0, 0.35) - 0.12 * _ss(t, 0.5, 1.0) + 0.03 * layer + rng.uniform(-0.012, 0.012)
            lift = 0.05 * (1 - _ss(t, 0.05, 0.55))
            am = math.radians(28 + 104 * t)
            P = [(px, 0.63, z0), (px + 0.2, 0.69 + lift, z0 - 0.05 * (1 - t)), (0.24, 0.66 + lift * 0.7, z0 * 0.96 - 0.05 * (1 - t)), (math.sin(am) * 0.6, 0.5, -math.cos(am) * 0.62),
                 (math.sin(a1 - 0.1) * 0.67, (0.5 + y1) / 2, -math.cos(a1 - 0.1) * 0.67), (math.sin(a1) * 0.66, y1, -math.cos(a1) * 0.66)]
            H.add(curve(P, 40, OFF + 0.012 + 0.016 * layer), rng.uniform(0.14, 0.165), 0.06, _outward, taper=0.5)
    for layer in range(2):                                        # 이마선을 따라 비스듬히 넘어가는 앞 결 (머리통과 뜬 틈이 보이지 않게)
        for k in range(15):
            t = (k + 0.5 * layer) / 14
            y0 = 0.445 + 0.2 * t
            P = [(px - 0.02 + 0.02 * t, 0.6 + 0.03 * t, -0.5 + 0.06 * t)]
            for az, dy, r in ((-14, 0.015, 0.68), (4, 0.03, 0.7), (22, 0.0, 0.7), (38, -0.09, 0.69), (54, -0.25, 0.68), (68, -0.42 + 0.12 * t, 0.67)):
                q = math.radians(az + 5 * t)
                P.append((math.sin(q) * r, min(0.64, y0 + dy), -math.cos(q) * r))
            H.add(curve(P, 40, OFF + 0.03 + 0.014 * layer), rng.uniform(0.12, 0.145), 0.06, _outward, taper=0.6)
    for layer in range(2):                                        # 가르마 반대쪽(-x): 짧고 단정하게 빗어 내림
        for k in range(24):
            t = (k + 0.5 * layer) / 23
            z0 = -0.46 + 0.92 * t
            a1 = -math.radians(50 + 106 * t)
            y1 = 0.02 - 0.16 * _ss(t, 0.0, 0.4) - 0.22 * _ss(t, 0.5, 1.0) + 0.03 * layer
            P = [(px + 0.03, 0.62, z0), (px - 0.12, 0.61, z0), (math.sin(a1 * 0.94) * 0.63, 0.45, -math.cos(a1 * 0.94) * 0.63), (math.sin(a1) * 0.67, (0.45 + y1) / 2, -math.cos(a1) * 0.67), (math.sin(a1) * 0.655, y1, -math.cos(a1) * 0.655)]
            H.add(curve(P, 32, OFF + 0.012 + 0.014 * layer), rng.uniform(0.14, 0.16), 0.055, _outward, taper=0.5)
    for layer in range(2):                                        # 뒤통수
        for k in range(26):
            u = -1 + 2 * (k + 0.5 * layer) / 25
            a = math.pi - math.radians(78) * u
            s, c = math.sin(a), -math.cos(a)
            P = [(s * 0.12, 0.63, 0.1), (s * 0.44, 0.6, 0.12 + c * 0.32), (s * 0.64, 0.42, c * 0.64), (s * 0.67, 0.05, c * 0.67), (s * 0.65, -0.36 + 0.07 * layer + 0.05 * u * u, c * 0.65)]
            H.add(curve(P, 36, OFF + 0.02 + 0.014 * layer), rng.uniform(0.14, 0.165), 0.055, _outward, taper=0.5)


_FN = dict(sky_pony=_pony, sky_tip=_pony_tip, olive_sweep=_sweep)


def hair(style, seed=1):
    if style not in STYLES:
        return lift_fringe(YH.hair(style, seed))
    H = Hair(seed)
    _FN[style](H, H.rng)
    return H.mesh() if style == "sky_tip" else lift_fringe(H.mesh())
