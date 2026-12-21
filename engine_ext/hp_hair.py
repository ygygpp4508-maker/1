# -*- coding: utf-8 -*-
"""20편 헤어 (성적이 체력으로 보이는 학교). tw_hair(19편) 머릿결 방식 위에 새 스타일만 더함.
예전 스타일(tw_hair / wz_hair)은 건드리지 않음 (앞편 다시 렌더할 때 바뀌지 않게). 머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y.

- space_buns (다온, 주인공): 머리 양쪽 위에 둥글게 말아 올린 쪽머리 두 개(감긴 가닥이 보이는 둥근 덩어리)
  + 이마를 채운 앞머리 + 얼굴 양옆으로 내린 가는 옆머리 다발(어깨 앞까지). 앞·정수리·관자놀이 빈 곳 없게.
- neat_part (은결): 단정한 옆 가르마. side_part 보다 가닥이 촘촘하고 눕혀 빗은 결, 가르마 주변 채움.
- short_salt (담임): 짧게 친 단정한 머리 (회색 섞인 흑발은 색·결 텍스처로).
"""
import math

import numpy as np

import tw_hair as TW
import wz_hair as W
from ng_hair import Hair, on_surface, simulate, _outward

OFF = W.OFF
STYLES = ("space_buns", "neat_part", "short_salt")


def _bun_center(sx):
    """쪽머리 자리: 머리 위 양옆 (조금 뒤). 둥근 덩어리 중심은 머리 면에서 바깥으로 0.2."""
    d = np.array([sx * 0.62, 0.82, 0.12])
    base = on_surface(d, OFF + 0.02)
    n = d / np.linalg.norm(d)
    return base, base + n * 0.2, n


def _gather_to(H, rng, roots_dirs, ties, width=(0.14, 0.2)):
    """뿌리에서 가까운 쪽머리 밑동으로 빗어 올림 (머리 면을 따라 흐름)."""
    for d in roots_dirs:
        root = on_surface(np.array(d), OFF)
        tt = min(ties, key=lambda q: np.linalg.norm(q - root))
        fl = tt - root
        pts = simulate(root, fl, np.linalg.norm(fl) * 1.3, OFF + rng.uniform(0.0, 0.02), steps=30, tie=tt, gravity=0.5)
        if len(pts) >= 3:
            H.add(pts, rng.uniform(*width), 0.06, _outward, taper=0.35)


def _wound_bun(H, rng, c, n, R=0.27, layers=3, nstr=16):
    """둥근 쪽머리: 공 둘레를 비스듬히 감은 가닥 (층마다 반지름 0.03 바깥). 가닥 결이 보이게 폭 0.13."""
    a = np.cross(n, np.array([0.0, 0.0, 1.0]))
    if np.linalg.norm(a) < 1e-3:
        a = np.cross(n, np.array([1.0, 0.0, 0.0]))
    u = a / np.linalg.norm(a)
    v = np.cross(n, u)
    for L in range(layers):
        r = R - 0.06 * (layers - 1 - L)
        for k in range(nstr):
            th0 = 2 * math.pi * k / nstr + L * 0.4
            tilt = math.radians(28 + 10 * L) * (1 if k % 2 else -1) * 0.6 + rng.uniform(-0.1, 0.1)
            pts = []
            for s in np.linspace(0, 1, 26):
                th = th0 + s * 2 * math.pi * 0.62
                lat = tilt * math.sin(th - th0) + 0.55 * (s - 0.5) * (1 if L % 2 else -1) * 0.5
                lat += 0.35                                           # 바깥(위) 쪽으로 치우쳐 덩어리가 둥글게 솟음
                dirv = math.cos(lat) * (math.cos(th) * u + math.sin(th) * v) + math.sin(lat) * n
                pts.append(c + dirv * r)
            H.add(pts, rng.uniform(0.12, 0.15), 0.07, lambda p, c=c: (p - c) / max(1e-6, np.linalg.norm(p - c)), taper=0.5)
    # 꼭대기 소용돌이 (감아 넣은 끝): 바깥 극점 둘레 작은 나선
    for k in range(6):
        pts = []
        for s in np.linspace(0, 1, 18):
            th = 2 * math.pi * k / 6 + s * 4.4
            lat = math.radians(84 - 40 * s)
            dirv = math.cos(lat) * (math.cos(th) * u + math.sin(th) * v) + math.sin(lat) * n
            pts.append(c + dirv * (R + 0.03))
        H.add(pts, 0.12, 0.06, lambda p, c=c: (p - c) / max(1e-6, np.linalg.norm(p - c)), taper=0.6)


def _thin_locks(H, rng, L=1.45, n=4):
    """얼굴 양옆으로 내린 가는 옆머리 다발: 관자놀이(귀 앞)에서 볼 옆을 지나 어깨 앞까지, 끝이 살짝 안으로 휨."""
    for sx in (-1, 1):
        for k in range(n):
            a = math.radians(38 + 8 * k)
            root = on_surface(np.array([sx * math.sin(a) * 0.5, 0.62, -math.cos(a) * 0.5]), OFF + 0.006)
            pts = simulate(root, np.array([sx * 0.25, -1.0, -0.2]), 0.75, OFF + 0.014 + 0.008 * (k % 2), steps=20,
                           gravity=3.2, drag=0.8)
            p0 = pts[-1].copy()
            more = []
            for i in range(1, 15):
                s = i / 14
                more.append(p0 + np.array([sx * 0.04 * s - sx * 0.05 * s * s, -(L - 0.75) * s,
                                           (-0.66 - p0[2]) * min(1.0, s * 1.6)]))
            H.add(list(pts) + more, rng.uniform(0.1, 0.13), 0.05, lambda c, sx=sx: TW._drape_n(c, sx), taper=0.75)


def _neat_cut(az, x=0.0):
    """단정한 끝선: 이마는 비스듬히(가르마 쪽 0.5 -> 반대쪽 0.32), 귀 위 -0.14, 목덜미 -0.42."""
    f = 0.32 + 0.18 * min(1.0, max(0.0, (x + 0.45) / 0.9))
    a = abs((az + math.pi) % (2 * math.pi) - math.pi)

    def ss(x, e0, e1):
        u = min(1, max(0, (x - e0) / (e1 - e0)))
        return u * u * (3 - 2 * u)
    y = f + (-0.14 - f) * ss(a, math.radians(45), math.radians(80))
    return y + (-0.42 + 0.14) * ss(a, math.radians(105), math.radians(160))


def _neat(H, rng, n, part_x=0.3):
    """옆 가르마 단정한 결: 가르마에서 양쪽으로 눕혀 빗고, 앞쪽은 이마를 비스듬히 가로질러 넘김. 끝선에서 가지런히 자름."""
    for k in range(n):
        az = 2 * math.pi * k / n + rng.uniform(-0.03, 0.03)
        rr = (0.15, 0.32, 0.5, 0.66)[k % 4]
        root = on_surface(np.array([math.sin(az) * rr + part_x * 0.4, 1.0, -math.cos(az) * rr + 0.1]), OFF)
        side = 1.0 if root[0] > part_x else -1.0
        if root[2] < -0.15:                                     # 앞쪽: 가르마 반대쪽으로 이마를 비스듬히 쓸어 넘김
            fl = np.array([-0.9 if root[0] < part_x + 0.15 else 0.6, -0.3, -0.7])
        else:
            fl = np.array([side * (0.5 + abs(root[0] - part_x)), -0.45, 0.4 + max(0.0, root[2])])
        pts = simulate(root, fl, 1.1, OFF + 0.006 + 0.018 * ((k * 7) % 5) / 4, steps=36, gravity=4.0, drag=0.65)
        out = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            cb = _neat_cut(math.atan2(b[0], -b[2]), b[0])
            if b[1] >= cb:
                out.append(b)
                continue
            ca = _neat_cut(math.atan2(a[0], -a[2]), a[0])
            if a[1] > ca:
                t = (a[1] - ca) / max(1e-6, (a[1] - ca) - (b[1] - cb))
                out.append(a + (b - a) * t)
            break
        if len(out) >= 3:
            H.add(out, rng.uniform(0.16, 0.21), 0.06, _outward, taper=0.35)


def hair(style, seed=1):
    if style not in STYLES:
        return TW.hair(style, seed)
    H = Hair(seed)
    rng = H.rng
    if style == "space_buns":
        H.cap(OFF * 0.8, front_line=0.28, back_low=-0.42, side_low=-0.02)
        (bl, cl, nl), (br, cr, nr) = _bun_center(-1), _bun_center(1)
        ties = [bl, br]
        dirs = []
        for k in range(110):                                    # 윗머리·옆머리: 정수리 둘레에서 쪽머리로
            az = 2 * math.pi * k / 110 + rng.uniform(-0.04, 0.04)
            rr = (0.3, 0.5, 0.7)[k % 3]
            if -math.cos(az) > 0.55 and rr > 0.4:
                continue                                        # 이마 쪽은 앞머리가 맡음
            dirs.append((math.sin(az) * rr, 0.95, -math.cos(az) * rr + 0.08))
        for k in range(140):                                    # 뒷머리·목덜미 쪽: 아래에서 위로 빗어 올림 (빈 곳 없게 촘촘히)
            az = math.radians(70 + 110 * ((k // 2) % 35) / 34 + rng.uniform(-3, 3)) * (1 if k % 2 else -1)
            yy = (-0.25, 0.0, 0.25, 0.5)[(k // 70) * 2 + (k % 4) // 2] + rng.uniform(-0.06, 0.06)
            dirs.append((math.sin(az) * 0.9, yy, -math.cos(az) * 0.9))
        _gather_to(H, rng, dirs, ties, width=(0.17, 0.23))
        TW._part_cover(H, rng, 20, part_x=0.0)                 # 가운데 가르마 주변 채움
        _wound_bun(H, rng, cl, nl)
        _wound_bun(H, rng, cr, nr)
        for t, nn in ((bl, nl), (br, nr)):                     # 밑동 머리끈 대신 짧게 감은 굵은 가닥 띠
            W._tie_band(H, t + nn * 0.02, 0.12, normal=tuple(nn))
        TW._front_fill(H, rng, n=28, cut=0.3, width=0.13, length=0.66, spread=0.86)
        _thin_locks(H, rng)
    elif style == "neat_part":
        H.cap(OFF * 0.8, front_line=0.34, back_low=-0.42, side_low=-0.16)
        _neat(H, rng, 200, part_x=0.3)
        TW._part_cover(H, rng, 22, part_x=0.3)
    elif style == "short_salt":
        H.cap(OFF * 0.8, front_line=0.42, back_low=-0.24, side_low=0.0)
        W._short(H, rng, 140, 0.46, side_part=-0.22, gravity=3.4, front_len=0.48)
        TW._part_cover(H, rng, 16, part_x=-0.22)
    return H.mesh()
