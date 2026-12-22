# -*- coding: utf-8 -*-
"""22편 헤어 (청소 스킬 헌터). tw_hair/hp_hair 머릿결 방식 위에 새 스타일만 더함. 예전 스타일은 건드리지 않음.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y.

- comma_hair (우진, 주인공): 옆 가르마에서 이마를 가로질러 내려와 끝이 안으로 둥글게 말린 쉼표 앞머리
  + 볼륨 있는 윗머리 + 짧게 정리한 옆·뒤.
- swept_long (도진): 이마선에서 세워 뒤로 넘긴 긴 앞머리, 목덜미에서 살짝 뻗침, 이마에 흘러내린 한 가닥.
  swept_long_tuck: 같은 머리에서 흘러내린 가닥만 뺀 것 (머릿수건 아래).
- side_pony_front (서아): 옆으로 높이 묶어 어깨 앞으로 내린 포니테일 + 채운 앞머리 + 관자놀이 옆머리.
- perm_round (봉순 할머니): 둥글고 짧은 뽀글 파마. 동그랗게 말린 컬이 하나하나 보임.
"""
import math

import numpy as np

import hp_hair as HP
import tw_hair as TW
import wz_hair as W
from ng_hair import Hair, on_surface, simulate, _outward, sdf_head, grad

OFF = W.OFF
STYLES = ("comma_hair", "swept_long", "swept_long_tuck", "side_pony_front", "perm_round")


# ------------------------------------------------------------------ 도우미
def _ss(x, e0, e1):
    u = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return u * u * (3 - 2 * u)


def curve(ctrl, n=30, off=OFF):
    """조절점을 지나는 매끈한 곡선 (Catmull-Rom). 머리 면에서 off 보다 가까우면 밖으로 밀어냄. off 는 수 또는 f(s)."""
    P = [np.array(c, float) for c in ctrl]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    m = len(P) - 3
    out = []
    for i in range(n):
        s = i / (n - 1)
        t = min(s * m, m - 1e-6)
        k = int(t)
        f = t - k
        a, b, c, d = P[k:k + 4]
        p = 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
        o = off(s) if callable(off) else off
        for _ in range(3):
            q = sdf_head(p)
            if q >= o:
                break
            p = p + grad(p) * (o - q)
        out.append(p)
    return out


def _trim(pts, cut):
    """방향별 끝선 cut(az) 에서 가지런히 자름."""
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        cb = cut(math.atan2(b[0], -b[2]))
        if b[1] >= cb:
            out.append(b)
            continue
        ca = cut(math.atan2(a[0], -a[2]))
        if a[1] > ca:
            t = (a[1] - ca) / max(1e-6, (a[1] - ca) - (b[1] - cb))
            out.append(a + (b - a) * t)
        break
    return out


def _crop_sides(H, rng, n, side=0.02, back=-0.34, length=0.95):
    """짧게 정리한 옆·뒤: 정수리에서 곧게 내려와 귀 위·목덜미에서 층지게 잘림 (앞쪽은 앞머리가 맡음)."""
    def cut(az, j=0.0):
        a = abs(az)
        return 0.3 + (side - 0.3) * _ss(a, math.radians(42), math.radians(70)) + \
            (back - side) * _ss(a, math.radians(100), math.radians(150)) + j
    for k in range(n):
        a = math.radians(48 + 132 * ((k // 2) + 0.5) / (n // 2)) * (1 if k % 2 else -1)
        layer = (k // 2) % 3
        r = (0.62, 0.42, 0.3)[layer]
        root = on_surface(np.array([math.sin(a) * r, (0.62, 0.9, 1.0)[layer], -math.cos(a) * r + 0.03]), OFF)
        fl = np.array([math.sin(a), -0.6, -math.cos(a) + 0.35])
        pts = simulate(root, fl, length * rng.uniform(0.95, 1.1), OFF + 0.004 + 0.014 * layer, steps=30, gravity=3.6, drag=0.7)
        j = rng.uniform(-0.03, 0.03) + 0.05 * layer
        pts = _trim(pts, lambda az: cut(az, j))
        if len(pts) >= 3:
            H.add(pts, rng.uniform(0.13, 0.17), 0.05, _outward, taper=0.6)


# ------------------------------------------------------------------ 우진: 쉼표머리
def _comma(H, rng):
    px = 0.24                                                    # 가르마 (한쪽)
    H.cap(OFF * 0.8, front_line=0.4, back_low=-0.34, side_low=0.04)
    _crop_sides(H, rng, 120)
    # 윗머리: 가르마에서 양쪽으로 부풀어 넘어가는 굵은 결 (앞 -> 뒤로 3겹)
    for layer in range(3):
        n = 34 - 4 * layer
        for k in range(n):
            t = (k + 0.5) / n
            sgn = -1 if k % 3 else 1                             # 가르마 반대쪽(-x)이 더 넓으니 가닥도 많이
            z = -0.42 + 0.74 * t
            lift = (0.15 - 0.045 * layer) * (1 - 0.9 * t)
            w = math.sqrt(max(0.05, 0.42 - z * z))
            j = rng.uniform(-0.03, 0.03)
            if sgn < 0:
                c = [(px + 0.03, 0.6, z), (px - 0.2, 0.65 + lift, z + 0.03 + j), (-0.3, 0.6 + lift * 0.75, z + 0.08 + j),
                     (-w - 0.04, 0.36, z + 0.14 + j), (-w - 0.06, 0.16 + 0.07 * layer, z + 0.2 + j)]
            else:
                c = [(px - 0.03, 0.6, z), (px + 0.14, 0.63 + lift * 0.3, z + 0.03 + j), (w - 0.02, 0.45, z + 0.08 + j),
                     (w + 0.06, 0.17 + 0.07 * layer, z + 0.14 + j)]
            H.add(curve(c, 28, OFF + 0.012 + 0.012 * layer), rng.uniform(0.15, 0.2), 0.06, _outward, taper=0.55)
    # 정수리 뒤: 가마에서 뒤로 흐르는 결
    for k in range(20):                                          # 뒤통수 가운데 (갈라져 보이지 않게)
        x = -0.24 + 0.48 * (k + 0.5) / 20
        j = rng.uniform(-0.03, 0.03)
        c = [(x * 0.8, 0.5, 0.5), (x, 0.15, 0.66), (x * 1.05 + j * 0.5, -0.15, 0.66), (x * 1.05 + j, -0.33 + j, 0.64)]
        H.add(curve(c, 20, OFF + 0.012 + 0.012 * (k % 2)), rng.uniform(0.13, 0.16), 0.055, _outward, taper=0.65)
    for k in range(26):
        x = -0.5 + 1.0 * (k + 0.5) / 26
        j = rng.uniform(-0.03, 0.03)
        c = [(x * 0.6 + 0.08, 0.68, 0.1), (x * 0.85, 0.68, 0.4), (x * 1.05, 0.36, 0.62), (x * 1.08 + j, 0.02 + j, 0.66)]
        H.add(curve(c, 24, OFF + 0.02 + 0.012 * (k % 2)), rng.uniform(0.15, 0.19), 0.06, _outward, taper=0.6)
    TW._part_cover(H, rng, 24, part_x=px)
    for k in range(22):                                          # 이마선 채움: 가르마 앞에서 양옆으로 눕는 밑머리
        dx = -0.62 + 0.92 * (k + 0.5) / 22
        j = rng.uniform(-0.015, 0.015)
        c = [(px + dx * 0.12, 0.62, -0.3), (px + dx * 0.45, 0.6, -0.52), (px + dx * 0.85, 0.5, -0.62), (px + dx * 1.05, 0.42 + j, -0.62)]
        H.add(curve(c, 20, OFF + 0.004 + 0.008 * (k % 2)), 0.13, 0.05, _outward, taper=0.6)
    # 쉼표 앞머리: 가르마 -> 이마 위로 솟음 -> 반대쪽 관자놀이로 휘어 내려옴 -> 끝이 안으로 말림
    for layer in range(3):
        n = 13
        for k in range(n):
            u = k / (n - 1)                                      # 0 = 가르마 쪽(안), 1 = 바깥
            j = rng.uniform(-0.012, 0.012)
            r0 = (px - 0.03 - 0.03 * layer, 0.63, -0.32 - 0.1 * (1 - u) + 0.03 * layer)
            ex = 0.02 - 0.5 * u                                  # 휘는 바깥 점
            lift = 0.05 + 0.05 * u - 0.02 * layer
            c = [r0,
                 (px - 0.14 - 0.2 * u, 0.67 + lift, -0.52 - 0.06 * (1 - u)),
                 (ex + 0.05, 0.54 + 0.02 * u + j, -0.72 + 0.1 * u),
                 (ex - 0.05, 0.4 + j, -0.71 + 0.16 * u),
                 (ex - 0.01, 0.29 - 0.03 * u + j, -0.72 + 0.14 * u),
                 (ex + 0.09, 0.235 + j, -0.73 + 0.09 * u), (ex + 0.18, 0.265 + 0.01 * u + j, -0.74 + 0.05 * u)]
            H.add(curve(c, 34, lambda s, L=layer: OFF + 0.012 + 0.014 * (2 - L)), rng.uniform(0.115, 0.145), 0.055, _outward,
                  taper=0.72)
    # 가르마 반대쪽 짧은 앞머리: 관자놀이로 넘김
    for k in range(12):
        u = k / 11
        j = rng.uniform(-0.012, 0.012)
        c = [(px + 0.02, 0.63, -0.3 - 0.1 * (k % 3) / 2), (px + 0.1 + 0.08 * u, 0.68, -0.52 + 0.1 * u),
             (0.42 + 0.1 * u, 0.5 + j, -0.52 + 0.14 * u), (0.52 + 0.08 * u, 0.32 + j, -0.42 + 0.16 * u),
             (0.55 + 0.07 * u, 0.14 + j, -0.36 + 0.2 * u)]
        H.add(curve(c, 28, OFF + 0.012 + 0.012 * (k % 2)), rng.uniform(0.12, 0.15), 0.055, _outward, taper=0.7)
    # 관자놀이 짧은 옆머리 (양쪽)
    for sx in (-1, 1):
        for k in range(8):
            a = math.radians(50 + 5 * k)
            y1 = 0.02 - 0.08 * (k / 7) + rng.uniform(-0.02, 0.02)
            c = [(sx * math.sin(a) * 0.62, 0.45, -math.cos(a) * 0.62), (sx * math.sin(a) * 0.66, 0.25, -math.cos(a) * 0.64),
                 (sx * math.sin(a + 0.06) * 0.65, y1, -math.cos(a + 0.06) * 0.65)]
            H.add(curve(c, 16, OFF + 0.008 + 0.01 * (k % 2)), 0.12, 0.05, _outward, taper=0.65)


# ------------------------------------------------------------------ 도진: 뒤로 넘긴 긴 앞머리
def _swept(H, rng, stray=True):
    H.cap(OFF * 0.8, front_line=0.46, back_low=-0.45, side_low=-0.05)
    vol = 1.0 if stray else 0.2                                  # 머릿수건 아래에서는 눌린 머리
    rise = lambda top: (lambda s: 0.012 + (top - 0.012) * min(1.0, s * 7))   # 뿌리는 두피에 묻히고 바로 솟음
    for sx in (-1, 1):                                           # 옆머리: 관자놀이에서 귀 위를 지나 뒤로 빗어 넘김 (윗줄이 아랫줄을 덮음)
        for row in np.arange(6, -0.1, -0.5):
            for k in range(2):
                y0 = 0.44 - 0.078 * row
                a = math.radians(50 + 5.5 * row + 9 * k)
                j = rng.uniform(-0.012, 0.012)
                zb = -math.cos(a) * 0.6
                c = [(sx * math.sin(a) * 0.6, y0, zb), (sx * 0.66, y0 - 0.02 + j, max(zb + 0.18, 0.02)),
                     (sx * 0.6, y0 - 0.09 + j, 0.34), (sx * 0.46, max(-0.36, y0 - 0.24) + j, 0.55),
                     (sx * 0.36, max(-0.5, y0 - 0.46) + j, 0.68)]
                H.add(curve(c, 32, rise(OFF + 0.006 + 0.009 * (6 - row))), rng.uniform(0.13, 0.16), 0.05, _outward, taper=0.6)
    for layer in range(3, -1, -1):                               # 이마선 -> 위로 솟음 -> 뒤로 -> 목덜미 (앞줄이 가장 길고 바깥)
        n = 30 - 3 * layer
        for k in range(n):
            x = -1 + 2 * (k + 0.5) / n
            j = rng.uniform(-0.02, 0.02)
            a = x * math.radians(64)
            wav = 0.03 * math.sin(k * 1.9 + layer)               # 결이 굽이치게
            lift = vol * ((0.27 - 0.06 * layer) * (1 - 0.6 * x * x) + wav)
            z0 = 0.13 * layer
            tipy = -0.5 + 0.09 * layer + 0.035 * math.sin(k * 2.7)
            hy = 0.42 + 0.05 * x * x + 0.025 * math.sin(k * 2.2) + 0.1 * min(1, layer)
            c = [(math.sin(a) * 0.6, hy, -math.cos(a) * 0.6 + z0),
                 (math.sin(a) * 0.63, 0.57 + lift * 0.72, -math.cos(a) * (0.6 + 0.1 * vol) + 0.02 + z0),
                 (x * 0.55 + wav, 0.64 + lift, -0.2 + 0.6 * z0), (x * 0.6 + j, 0.6 + lift * 0.5, 0.3),
                 (x * 0.62 + j, 0.24, 0.66), (x * 0.56 + j, -0.16, 0.7), (x * 0.5 + 1.2 * j, tipy, 0.74 + 0.03 * math.sin(k))]
            H.add(curve(c, 40, rise(OFF + 0.012 + 0.016 * (3 - layer))), rng.uniform(0.12, 0.16), 0.06, _outward, taper=0.82)
    if stray:                                                    # 이마로 흘러내린 가닥 (눈썹 바깥)
        for k in range(4):
            c = [(-0.16 - 0.03 * k, 0.58, -0.52), (-0.24 - 0.035 * k, 0.6, -0.62), (-0.36 - 0.03 * k, 0.44, -0.6),
                 (-0.45 - 0.02 * k, 0.28 - 0.03 * k, -0.52), (-0.43 - 0.025 * k, 0.17 - 0.05 * k, -0.5)]
            H.add(curve(c, 26, rise(OFF + 0.03 + 0.01 * k)), 0.085, 0.045, _outward, taper=0.85)


# ------------------------------------------------------------------ 서아: 옆 포니테일
PONY_SIDE = 1


def _side_pony(H, rng):
    sx = PONY_SIDE
    H.cap(OFF * 0.8, front_line=0.28, back_low=-0.44, side_low=-0.06)
    d = np.array([sx * 0.62, 0.66, 0.08])
    tie = on_surface(d, OFF + 0.05)
    nn = d / np.linalg.norm(d)
    dirs = []
    for k in range(120):
        az = 2 * math.pi * k / 120 + rng.uniform(-0.04, 0.04)
        rr = (0.3, 0.55, 0.8)[k % 3]
        if -math.cos(az) > 0.5 and rr > 0.4:
            continue
        dirs.append((math.sin(az) * rr, 0.95, -math.cos(az) * rr + 0.08))
    for k in range(170):                                         # 옆·뒤·목덜미: 묶은 자리로 빗어 올림
        az = math.radians(62 + 118 * ((k // 2) % 43) / 42 + rng.uniform(-3, 3)) * (1 if k % 2 else -1)
        yy = (-0.42, -0.2, 0.05, 0.3)[(k // 2) % 4] + rng.uniform(-0.05, 0.05)
        dirs.append((math.sin(az) * 0.9, yy, -math.cos(az) * 0.9))
    for q in dirs:
        root = on_surface(np.array(q), OFF)
        fl = tie - root
        L = np.linalg.norm(fl)
        pts = simulate(root, fl, L * 1.45, OFF + rng.uniform(0.0, 0.022), steps=36, tie=tie, gravity=0.4)
        i = min(range(len(pts)), key=lambda m: np.linalg.norm(pts[m] - tie))
        pts = pts[:max(4, i + 1)]
        H.add(pts, rng.uniform(0.15, 0.2), 0.055, _outward, taper=0.35)
    # 묶은 자리 (굵은 가닥으로 감음)
    u = np.cross(nn, np.array([0, 0, 1.0]))
    u /= np.linalg.norm(u)
    v = np.cross(nn, u)
    for ring in range(2):
        c0 = tie + nn * (0.03 + 0.07 * ring)
        for k in range(8):
            a0 = 2 * math.pi * k / 8
            pts = [c0 + 0.115 * (math.cos(a0 + s * 1.1) * u + math.sin(a0 + s * 1.1) * v) for s in np.linspace(0, 1, 9)]
            H.add(pts, 0.085, 0.07, lambda c, c0=c0: (c - c0) / max(1e-6, np.linalg.norm(c - c0)), taper=0.0)
    # 꼬리: 바깥 위로 솟았다가 어깨 앞을 지나 가슴까지 (몸 앞면 -0.5 에서 0.12 이상 앞)
    axis = curve([tie + nn * 0.04, tie + nn * 0.2 + np.array([0, -0.02, -0.08]), (sx * 0.86, 0.36, -0.34), (sx * 0.84, 0.0, -0.6),
                  (sx * 0.76, -0.45, -0.82), (sx * 0.67, -0.95, -0.84), (sx * 0.6, -1.4, -0.78)], 46, 0.0)
    for ring, (nr, rad) in enumerate(((8, 0.5), (18, 1.0))):
        for k in range(nr):
            a0 = 2 * math.pi * k / nr + 0.3 * ring
            ln = rng.uniform(0.88, 1.0)
            m = max(6, int(len(axis) * ln))
            ph = rng.uniform(0, 6.28)
            pts = []
            for i in range(m):
                s = i / (len(axis) - 1)
                t = axis[min(len(axis) - 1, i + 1)] - axis[max(0, i - 1)]
                t = t / np.linalg.norm(t)
                b = np.cross(t, np.array([0.0, 0.0, 1.0]) if abs(t[2]) < 0.9 else np.array([1.0, 0, 0]))
                b /= np.linalg.norm(b)
                n2 = np.cross(b, t)
                r = (0.075 + 0.135 * _ss(s, 0.02, 0.35)) * (1 - 0.62 * _ss(s, 0.5, 1.0)) * rad
                a = a0 + 0.7 * s
                w = 0.018 * math.sin(s * 9 + ph) * _ss(s, 0.2, 0.5)
                pts.append(axis[i] + b * (math.cos(a) * r + w) + n2 * math.sin(a) * r * 0.62)
            ax = np.array(axis)
            H.add(pts, rng.uniform(0.11, 0.14), 0.06,
                  lambda c, ax=ax: (lambda q: q / max(1e-6, np.linalg.norm(q)))(c - ax[np.argmin(((ax - c) ** 2).sum(1))]),
                  taper=0.75)
    TW._front_fill(H, rng, n=30, cut=0.3, width=0.13, length=0.68, spread=0.9)
    for s2 in (-1, 1):                                           # 관자놀이 옆머리 (턱 옆까지)
        for k in range(7):
            a = math.radians(42 + 6 * k)
            y1 = (-0.36 if k < 4 else -0.14) + rng.uniform(-0.04, 0.04)
            c = [(s2 * math.sin(a) * 0.5, 0.62, -math.cos(a) * 0.5), (s2 * math.sin(a) * 0.66, 0.35, -math.cos(a) * 0.66),
                 (s2 * math.sin(a) * 0.68, 0.0, -math.cos(a) * 0.67), (s2 * math.sin(a - 0.05) * 0.66, y1, -math.cos(a - 0.05) * 0.68)]
            H.add(curve(c, 26, OFF + 0.012 + 0.012 * (k % 2)), rng.uniform(0.11, 0.14), 0.05, _outward, taper=0.75)


# ------------------------------------------------------------------ 봉순 할머니: 뽀글 파마
def _perm(H, rng):
    H.cap(OFF * 1.6, front_line=0.42, back_low=-0.3, side_low=-0.12)
    cen = np.array([0.0, 0.16, 0.05])

    def low(az):                                                 # 머리선 (컬 중심 기준)
        a = abs(az)
        y = 0.335 + (-0.02 - 0.335) * _ss(a, math.radians(36), math.radians(66))
        return y + (-0.24 + 0.02) * _ss(a, math.radians(95), math.radians(150))
    for layer, (n, extra, rc) in enumerate(((330, 0.0, 0.066), (270, 0.07, 0.074))):
        for i in range(n):
            y = 1 - 2 * (i + 0.5) / n
            th = i * math.pi * (3 - math.sqrt(5)) + layer
            d = np.array([math.cos(th) * math.sqrt(1 - y * y), y, math.sin(th) * math.sqrt(1 - y * y)])
            d = d + np.array([rng.uniform(-0.03, 0.03) for _ in range(3)])
            d /= np.linalg.norm(d)
            q = on_surface(d, OFF + 0.05)
            r = max(np.linalg.norm(q - 0), 0.73) + extra          # 네모난 정수리가 아니라 둥근 공 꼴
            c0 = d * r + cen * 0.35
            sd = sdf_head(c0)
            if sd < OFF + 0.05 + extra:
                c0 = c0 + grad(c0) * (OFF + 0.05 + extra - sd)
            az = math.atan2(c0[0], -c0[2])
            if c0[1] < low(az) + 0.03 * layer:
                continue
            nn = (c0 - cen * 0.6) / np.linalg.norm(c0 - cen * 0.6)
            nn = nn + 0.55 * np.array([rng.uniform(-1, 1) for _ in range(3)])      # 컬마다 다른 쪽으로 기울어짐
            nn /= np.linalg.norm(nn)
            u = np.cross(nn, np.array([0.3, 0.2, 1.0]))
            u /= np.linalg.norm(u)
            v = np.cross(nn, u)
            a0, sg = rng.uniform(0, 6.28), rng.choice((-1, 1))
            R = rc * rng.uniform(0.9, 1.15)
            pts = []
            for s in np.linspace(0, 1, 20):                      # 용수철처럼 1.7바퀴 감긴 짧은 컬
                a = a0 + sg * s * 2 * math.pi * 1.7
                rr = R * (1 - 0.35 * s)
                pts.append(c0 + (math.cos(a) * u + math.sin(a) * v) * rr + nn * (0.13 * s - 0.05))
            H.add(pts, 0.062, 0.06, lambda c, c0=c0, d=d: (lambda q: q / np.linalg.norm(q))((c - c0) * 6 + d), taper=0.45)


def hair(style, seed=1):
    if style not in STYLES:
        return HP.hair(style, seed)
    H = Hair(seed)
    rng = H.rng
    if style == "comma_hair":
        _comma(H, rng)
    elif style in ("swept_long", "swept_long_tuck"):
        _swept(H, rng, stray=style == "swept_long")
    elif style == "side_pony_front":
        _side_pony(H, rng)
    else:
        _perm(H, rng)
    return H.mesh()
