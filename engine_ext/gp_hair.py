# -*- coding: utf-8 -*-
"""26편 헤어 (졸업 사진 속 모르는 아이). mu_hair 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 어깨(몸통 윗면)는 y -0.5.

- low_twins (채이, 주인공): 귀 뒤 낮은 곳에서 양 갈래로 묶어 어깨 앞으로 내린 웨이브 + 채운 앞머리.
- cloud_curl (로운): 구름처럼 폭신하게 부푼 굵은 곱슬.
- slick_back (담임): 이마에서 뒤로 단정하게 빗어 넘긴 머리.
- soft_fringe (어린 문가람): 이마를 덮는 결 있는 앞머리 + 단정한 옆·뒤.
- tidy_tail (반 친구): 채운 앞머리 + 뒤로 묶은 짧은 꽁지.
"""
import math

import numpy as np

import cl_hair as CH
import mu_hair as MH
import tw_hair as TW
import wz_hair as W
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, on_surface, simulate, _outward

OFF = W.OFF
STYLES = ("low_twins", "cloud_curl", "slick_back", "soft_fringe", "tidy_tail")


def _bundle(H, rng, axis, nrs=((8, 0.5), (18, 1.0)), rad=0.135, wave=0.018, tip=0.62, r0=0.075):
    """축을 따라 내려오는 도톰한 머리 다발 (끝으로 갈수록 모임)."""
    ax = np.array(axis)
    for ring, (nr, k_) in enumerate(nrs):
        for k in range(nr):
            a0 = 2 * math.pi * k / nr + 0.3 * ring
            m = max(6, int(len(axis) * rng.uniform(0.88, 1.0)))
            pts = []
            for i in range(m):
                s = i / (len(axis) - 1)
                t = axis[min(len(axis) - 1, i + 1)] - axis[max(0, i - 1)]
                t = t / np.linalg.norm(t)
                b = np.cross(t, np.array([0.0, 0.0, 1.0]) if abs(t[2]) < 0.9 else np.array([1.0, 0, 0]))
                b /= np.linalg.norm(b)
                n2 = np.cross(b, t)
                r = (r0 + rad * _ss(s, 0.02, 0.35)) * (1 - tip * _ss(s, 0.55, 1.0)) * k_
                a = a0 + 0.7 * s
                w = wave * math.sin(s * 13 + 0.5 * math.floor(k / 3)) * _ss(s, 0.15, 0.4)      # 서너 가닥씩 같은 물결
                pts.append(axis[i] + b * (math.cos(a) * r + w) + n2 * (math.sin(a) * r * 0.62))
            H.add(pts, rng.uniform(0.11, 0.14), 0.06,
                  lambda c: (lambda q: q / max(1e-6, np.linalg.norm(q)))(c - ax[np.argmin(((ax - c) ** 2).sum(1))]), taper=0.78)


def _wrap(H, tie, nn, r=0.115):
    """묶은 자리 (굵은 가닥으로 감음)."""
    u = np.cross(nn, np.array([0, 0, 1.0]) if abs(nn[2]) < 0.9 else np.array([1.0, 0, 0]))
    u /= np.linalg.norm(u)
    v = np.cross(nn, u)
    for ring in range(2):
        c0 = tie + nn * (0.03 + 0.07 * ring)
        for k in range(8):
            a0 = 2 * math.pi * k / 8
            pts = [c0 + r * (math.cos(a0 + s * 1.1) * u + math.sin(a0 + s * 1.1) * v) for s in np.linspace(0, 1, 9)]
            H.add(pts, 0.085, 0.07, lambda c, c0=c0: (c - c0) / max(1e-6, np.linalg.norm(c - c0)), taper=0.0)


def _pull(H, rng, dirs, tie):
    """머리 면을 따라 묶는 자리로 빗어 모음."""
    for q in dirs:
        root = on_surface(np.array(q, float), OFF)
        fl = tie - root
        pts = simulate(root, fl, np.linalg.norm(fl) * 1.45, OFF + rng.uniform(0.0, 0.022), steps=36, tie=tie, gravity=0.4)
        i = min(range(len(pts)), key=lambda m: np.linalg.norm(pts[m] - tie))
        H.add(pts[:max(4, i + 1)], rng.uniform(0.15, 0.2), 0.055, _outward, taper=0.35)


def _face_sides(H, rng, y_front=-0.3, y_back=-0.12):
    """관자놀이 옆머리."""
    for s2 in (-1, 1):
        for k in range(7):
            a = math.radians(42 + 6 * k)
            y1 = (y_front if k < 4 else y_back) + rng.uniform(-0.04, 0.04)
            c = [(s2 * math.sin(a) * 0.5, 0.62, -math.cos(a) * 0.5), (s2 * math.sin(a) * 0.66, 0.35, -math.cos(a) * 0.66),
                 (s2 * math.sin(a) * 0.68, 0.0, -math.cos(a) * 0.67), (s2 * math.sin(a - 0.05) * 0.66, y1, -math.cos(a - 0.05) * 0.68)]
            H.add(curve(c, 26, OFF + 0.012 + 0.012 * (k % 2)), rng.uniform(0.11, 0.14), 0.05, _outward, taper=0.75)


TWIN_TIE = (0.86, -0.36, 0.22)                                   # 묶는 방향 (양쪽 대칭)


def _twins(H, rng):
    H.cap(OFF * 0.8, front_line=0.28, back_low=-0.42, side_low=-0.1)
    for sx in (-1, 1):
        d = np.array([sx * TWIN_TIE[0], TWIN_TIE[1], TWIN_TIE[2]])
        nn = d / np.linalg.norm(d)
        tie = on_surface(d, OFF + 0.05)
        dirs = []
        for k in range(75):                                      # 가운데 가르마에서 옆으로
            t = k / 74
            dirs.append((sx * (0.05 + 0.3 * (k % 3) / 2), 0.95, -0.3 + 0.95 * t))
        for k in range(95):                                      # 옆·뒤통수·목덜미 (뒤 가운데까지)
            az = math.radians(64 + 115 * (k % 24) / 23 + rng.uniform(-2, 2))
            yy = (-0.42, -0.18, 0.06, 0.32)[k // 24 % 4] + rng.uniform(-0.05, 0.05)
            dirs.append((sx * abs(math.sin(az)) * 0.9 + sx * 0.02, yy, -math.cos(az) * 0.9))
        _pull(H, rng, dirs, tie)
        _wrap(H, tie, nn)
        axis = curve([tie + nn * 0.04, tie + nn * 0.2 + np.array([0, 0.02, -0.12]), (sx * 0.84, -0.17, -0.38), (sx * 0.77, -0.36, -0.76),
                      (sx * 0.69, -0.72, -0.9), (sx * 0.62, -1.08, -0.92), (sx * 0.57, -1.45, -0.88)], 50, 0.0)
        _bundle(H, rng, axis, rad=0.115, wave=0.055)
    TW._part_cover(H, rng, 26, part_x=0.0)
    TW._front_fill(H, rng, n=32, cut=0.29, width=0.13, length=0.7, spread=0.94)
    _face_sides(H, rng, -0.28, -0.12)


def _cloud(H, rng):
    H.cap(OFF * 0.8, front_line=0.34, back_low=-0.34, side_low=-0.08)
    TW._curly_layer(H, rng, 170, 0.7, curl=0.045, up=0.1, gravity=2.2, ring=(0.3, 0.45, 0.6, 0.75, 0.9), front_cut=0.31, freq=26)
    for k in range(150):                                         # 겉: 굵은 고리 덩어리를 머리 전체에 고르게 (구름처럼)
        t = (k + 0.5) / 150
        y = 1 - 1.32 * t
        az = k * 2.39996
        rr = math.sqrt(max(0.0, 1 - y * y))
        d = np.array([rr * math.sin(az), y, -rr * math.cos(az)])
        c = on_surface(d, 0.0)
        a = abs(math.atan2(c[0], -c[2]))
        low = 0.4 + (-0.0 - 0.4) * _ss(a, 0.7, 1.35) - 0.26 * _ss(a, 1.7, 2.6)      # 얼굴은 비우고 귀 위·목덜미까지
        if c[1] < low:
            continue
        o = 0.13 + 0.04 * math.sin(3 * az) + 0.05 * _ss(c[1], 0.1, 0.6)
        c = on_surface(d, o)
        n = d / np.linalg.norm(d)
        u = np.cross(n, [0, 1.0, 0.2])
        u /= np.linalg.norm(u)
        v = np.cross(n, u)
        a0, sg, R = rng.uniform(0, 6.28), rng.choice((-1, 1)), rng.uniform(0.1, 0.135)
        pts = [c + (u * math.cos(a0 + sg * s * 7.6) + v * math.sin(a0 + sg * s * 7.6)) * R * (1 - 0.55 * s) + n * (0.07 * s - 0.05 * (1 - s))
               for s in np.linspace(0, 1, 26)]
        H.add(pts, rng.uniform(0.1, 0.125), 0.085, lambda q, c=c, n=n: (lambda w: w / max(1e-6, np.linalg.norm(w)))(n * 0.12 + (q - c)), taper=0.45)
    TW._front_fill(H, rng, n=16, cut=0.32, width=0.14, length=0.52, spread=0.8)


def _slick(H, rng):
    H.cap(OFF * 0.8, front_line=0.43, back_low=-0.3, side_low=0.0)
    CH._crop_sides(H, rng, 150, side=0.03, back=-0.3)
    W._short(H, rng, 110, 0.45, gravity=3.4, front_len=0.1)
    for row in range(6):
        v = row / 5
        n = 23 - row
        for k in range(n):
            u = -1 + 2 * (k + 0.5) / n
            j = rng.uniform(-0.015, 0.015)
            x = 0.53 * u
            edge = 1 - 0.55 * u * u
            z0 = -math.sqrt(max(0.0, 0.36 - x * x)) * 0.98 + 0.45 * v
            top = lambda z: 0.62 + 0.01 * (row % 3) + 0.13 * edge * (1 - _ss(z, -0.45, 0.3)) + j
            P = [(x, 0.44 + 0.16 * min(1.0, v * 3) - 0.03 * abs(u), z0), (x * 1.02, (0.6 + top(z0)) / 2 + 0.01, z0 + 0.0)]
            for t in (0.25, 0.5, 0.8):
                z = z0 + t * (0.4 - z0)
                P.append((x * (1 - 0.1 * t), top(z), z))
            P += [(x * 0.95, 0.38, 0.6), (x * 0.95, 0.06 - 0.1 * v + 2 * j, 0.66)]
            H.add(curve(P, 34, OFF + 0.01), rng.uniform(0.12, 0.15), 0.06, _outward, taper=0.6)


def _soft(H, rng):
    H.cap(OFF * 0.8, front_line=0.3, back_low=-0.36, side_low=-0.08)
    CH._crop_sides(H, rng, 150, side=-0.08, back=-0.35, length=1.05)
    W._short(H, rng, 130, 0.7, gravity=2.8, front_len=0.5, up=0.08)
    TW._part_cover(H, rng, 24, part_x=0.16)
    TW._front_fill(H, rng, n=30, cut=0.27, width=0.13, side=0.35, length=0.7, spread=0.94)
    TW._front_fill(H, rng, n=13, cut=0.3, width=0.15, side=-0.3, length=0.6, spread=0.7)      # 결이 엇갈린 겉 가닥
    _face_sides(H, rng, 0.02, -0.06)


def _tidy_tail(H, rng):
    """뒤 가운데 낮게 묶은 짧은 꽁지 + 채운 앞머리."""
    H.cap(OFF * 0.8, front_line=0.28, back_low=-0.4, side_low=-0.06)
    d = np.array([0.0, 0.3, 0.9])
    nn = d / np.linalg.norm(d)
    tie = on_surface(d, OFF + 0.05)
    dirs = []
    for k in range(120):
        az = 2 * math.pi * k / 120
        rr = (0.3, 0.55, 0.8)[k % 3]
        if -math.cos(az) > 0.5 and rr > 0.4:
            continue
        dirs.append((math.sin(az) * rr, 0.95, -math.cos(az) * rr + 0.08))
    for k in range(170):
        az = math.radians(62 + 118 * ((k // 2) % 43) / 42) * (1 if k % 2 else -1)
        dirs.append((math.sin(az) * 0.9, (-0.4, -0.2, 0.05, 0.3)[(k // 2) % 4] + rng.uniform(-0.05, 0.05), -math.cos(az) * 0.9))
    _pull(H, rng, dirs, tie)
    _wrap(H, tie, nn)
    axis = curve([tie + nn * 0.04, tie + nn * 0.22, (0.02, 0.1, 1.08), (0.04, -0.16, 1.1), (0.05, -0.36, 1.02)], 34, 0.0)
    _bundle(H, rng, axis, rad=0.1, wave=0.015)
    TW._part_cover(H, rng, 22, part_x=0.05)
    TW._front_fill(H, rng, n=30, cut=0.3, width=0.13, length=0.68, spread=0.92)
    _face_sides(H, rng)


_FN = dict(low_twins=_twins, cloud_curl=_cloud, slick_back=_slick, soft_fringe=_soft, tidy_tail=_tidy_tail)


def hair(style, seed=1):
    if style not in STYLES:
        return MH.hair(style, seed)
    H = Hair(seed)
    _FN[style](H, H.rng)
    return H.mesh()
