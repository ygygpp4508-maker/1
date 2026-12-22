# -*- coding: utf-8 -*-
"""27편 헤어 (재채기하면 1년이 지나가요). gp_hair 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 어깨(몸통 윗면)는 y -0.5.

- sprout_flow / sprout_flow_long (도하 13~14, 16 / 15살): 바람결처럼 한쪽으로 크게 흐르는 중간 길이 + 이마를 덮는 앞머리 + 정수리 새싹 두 가닥.
- sprout_neat (38살 도하): 같은 결을 짧게 정리 + 작은 새싹 두 가닥.
- wave_bob (하늬): 어깨에 닿는 물결 단발 + 채운 앞머리.
- mini_twins (봄이): 양쪽 위로 작게 묶은 머리 + 채운 앞머리.
- mom_updo (엄마): 부드럽게 올려 묶은 머리 + 옆으로 넘긴 앞머리 + 귀 앞 잔머리.
"""
import math

import numpy as np

import cl_hair as CH
import dr_hair as DH
import gp_hair as GH
import hp_hair as HP
import tw_hair as TW
import wz_hair as W
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, on_surface, _outward

OFF = W.OFF
STYLES = ("sprout_flow", "sprout_flow_long", "sprout_neat", "wave_bob", "mini_twins", "mom_updo")


def _leaf(H, rng, sx, size=1.0, n=9):
    """새싹 잎 한 장: 정수리에서 솟아 옆으로 휘며, 가운데가 도톰하고 끝이 뾰족한 굵은 가닥."""
    k = size
    ax = [np.array(p) for p in ((sx * 0.02, 0.56, 0.1), (sx * 0.05, 0.6 + 0.17 * k, 0.09), (sx * (0.05 + 0.11 * k), 0.6 + 0.37 * k, 0.07),
                                (sx * (0.05 + 0.29 * k), 0.6 + 0.5 * k, 0.04), (sx * (0.05 + 0.48 * k), 0.6 + 0.47 * k, 0.01))]
    wid = (0.05, 0.075, 0.125, 0.1, 0.012)
    for i in range(n + 3):
        a = 2 * math.pi * i / n
        c1, s1 = (math.cos(a), math.sin(a)) if i < n else (0.5 * (i - n - 1), 0.0)
        pts = []
        for j, p in enumerate(ax):
            t = ax[min(4, j + 1)] - ax[max(0, j - 1)]
            t = t / np.linalg.norm(t)
            u = np.cross(t, [0, 0, 1.0])
            pts.append(p + (u * c1 + np.array([0, 0, 1.0]) * s1 * 0.75) * wid[j] * k)
        mid = np.array(ax)
        H.add(curve(pts, 26, 0.0), 0.115 * k, 0.08 * k, lambda q, m=mid: (lambda w: w / max(1e-6, np.linalg.norm(w)))(q - m[np.argmin(((m - q) ** 2).sum(1))] + np.array([0, 0.04, -0.03])), taper=0.75)


def _flow(H, rng, side=-0.16, back=-0.38, flick=0.05):
    """정수리에서 한쪽(+x)으로 큰 물결을 그리며 흐르는 옆·뒤 (세 겹)."""
    H.cap(OFF * 0.8, front_line=0.3, back_low=back + 0.04, side_low=side + 0.1)
    CH._crop_sides(H, rng, 130, side=side + 0.2, back=back + 0.14, length=1.0)
    for layer in range(3):
        n = 60 - 6 * layer
        for k in range(n):
            a = math.radians(44) + math.radians(272) * (k + 0.5 + 0.33 * layer) / n          # 얼굴을 뺀 둘레
            aa = min(a, 2 * math.pi - a)                                                     # 앞에서 벌어진 각
            j = rng.uniform(-0.045, 0.045)
            y1 = side + (back - side) * _ss(aa, math.radians(95), math.radians(150)) + 0.055 * layer + j
            y1 += 0.05 * math.sin(5 * a + 1.3 * layer)                                        # 끝이 덩어리로 층짐
            o = 0.03 * layer
            sw = 0.5 * (0.7 + 0.3 * math.sin(2 * a + layer)) * _ss(aa, math.radians(40), math.radians(75))                                # 결이 돌아가는 양
            q = lambda t, r, y: (math.sin(a - sw * (1 - t)) * r, y, -math.cos(a - sw * (1 - t)) * r)
            w = 0.075 * math.sin(4 * a + 2 * layer)
            P = [q(-0.4, 0.12, 0.62), q(0.0, 0.42, 0.64 + 0.6 * o), q(0.4, 0.655 + o, 0.36), q(0.7 + w * 3, 0.68 + o, 0.12 + 0.3 * y1),
                 q(0.9 - w * 3, 0.68 + o, 0.08 + 0.7 * y1), q(1.15, 0.675 + o + flick, y1)]
            H.add(curve(P, 32, OFF + 0.006 + 0.01 * layer), rng.uniform(0.13, 0.165), 0.055, _outward, taper=0.9)


def _sweep_fringe(H, rng, cut=0.27, n=15, big=0.03):
    """이마를 덮는 앞머리: 밑은 촘촘히 채우고, 겉은 굵은 결이 옆으로 둥글게 흘러내림."""
    TW._front_fill(H, rng, n=30, cut=cut, width=0.13, side=0.3, length=0.7, spread=0.95)
    for layer in range(2):
        for k in range(n):
            u = -1 + 2 * (k + 0.5 * layer + 0.25) / n
            j = rng.uniform(-0.015, 0.015)
            x0, x1 = 0.34 * u - 0.1, 0.5 * u + 0.05
            end = cut + 0.0 + 0.03 * math.sin(4.2 * u + layer) + 0.025 * layer - 0.1 * max(0, abs(u) - 0.7) + j
            f = lambda x, r: -math.sqrt(max(0.02, r * r - x * x))
            P = [(x0, 0.63, -0.18), (x0 - 0.03, 0.66 + big, f(x0, 0.5)), (0.55 * x0 + 0.45 * x1 - 0.05, 0.53 + 0.4 * big, f(x1 * 0.8, 0.67)),
                 (x1 - 0.03, 0.4, f(x1, 0.69)), (x1 + 0.035, end, f(x1 + 0.03, 0.69))]
            H.add(curve(P, 28, OFF + 0.014 + 0.012 * layer), rng.uniform(0.125, 0.155), 0.055, _outward, taper=0.78)


def _sprout(H, rng, long=False):
    _flow(H, rng, side=-0.2 if long else -0.13, back=-0.355 if long else -0.34, flick=0.05)
    TW._part_cover(H, rng, 24, part_x=-0.05)
    _sweep_fringe(H, rng, cut=0.245 if long else 0.27)
    GH._face_sides(H, rng, -0.2 if long else -0.06, -0.24 if long else -0.12)
    for sx in (-1, 1):
        _leaf(H, rng, sx, 1.0 if sx > 0 else 0.86)


def _sprout_neat(H, rng):
    H.cap(OFF * 0.8, front_line=0.4, back_low=-0.36, side_low=-0.16)
    CH._crop_sides(H, rng, 170, side=-0.14, back=-0.34, length=1.05)
    W._short(H, rng, 130, 0.45, side_part=-0.2, gravity=3.2, front_len=0.4)
    TW._part_cover(H, rng, 24, part_x=-0.2)
    for layer in range(3):                                       # 옆으로 넘긴 단정한 앞·윗머리
        for k in range(22):
            t = (k + 0.5) / 22
            z = -0.47 + 0.75 * t
            j = rng.uniform(-0.02, 0.02)
            lift = 0.1 * (1 - 0.8 * t) - 0.02 * layer
            w = math.sqrt(max(0.05, 0.42 - z * z))
            P = [(-0.24, 0.6, z), (-0.05, 0.66 + lift, z - 0.02 + j), (0.24, 0.62 + lift * 0.8, z + 0.02 + j), (w * 0.92, 0.42, z + 0.06),
                 (w + 0.05, 0.22 + 0.05 * layer + j, z + 0.12)]
            H.add(curve(P, 28, OFF + 0.012 + 0.012 * layer), rng.uniform(0.13, 0.17), 0.055, _outward, taper=0.65)
    TW._front_fill(H, rng, n=28, cut=0.37, width=0.14, side=0.7, length=0.55, spread=0.97)
    for sx in (-1, 1):
        for k in range(14):                                      # 관자놀이 ~ 귀 뒤 (수염과 이어짐)
            a = math.radians(48 + 5 * k)
            P = [(sx * math.sin(a) * 0.36, 0.6, -math.cos(a) * 0.36), (sx * math.sin(a) * 0.6, 0.52, -math.cos(a) * 0.6), (sx * math.sin(a) * 0.66, 0.28, -math.cos(a) * 0.65), (sx * math.sin(a) * 0.65, -0.04 - 0.012 * k + rng.uniform(-0.03, 0.03), -math.cos(a) * 0.65)]
            H.add(curve(P, 16, OFF + 0.01), 0.12, 0.05, _outward, taper=0.65)
        _leaf(H, rng, sx, 0.62 if sx > 0 else 0.54)


def _wave_bob(H, rng):
    H.cap(OFF * 0.8, front_line=0.28, back_low=-0.38, side_low=-0.2)
    for layer in range(3):
        n = 36
        for k in range(n):
            for sx in (-1, 1):
                a = math.radians(43 + 138 * (k + 0.5 + 0.33 * layer) / n)
                s, c = sx * math.sin(a), -math.cos(a)
                o = 0.04 * layer
                ph = 1.5 * math.floor((k + layer) / 4) + layer     # 네 가닥씩 같은 물결 덩어리
                w = lambda y, amp: amp * math.sin(10 * y + ph)
                y1 = -0.395 + 0.05 * layer + 0.08 * _ss(a, 1.2, 1.9) + rng.uniform(-0.015, 0.015)
                r = lambda y, b, amp: b + o + w(y, amp)
                P = [(s * 0.05, 0.6, max(-0.42, min(0.32, c * 0.42))), (s * 0.41, 0.63 + 0.6 * o, c * 0.42 + 0.02), (s * r(0.36, 0.645, 0.01), 0.36, c * r(0.36, 0.645, 0.01)),
                     (s * r(0.12, 0.7, 0.035), 0.12, c * r(0.12, 0.69, 0.035)), (s * r(-0.08, 0.74, 0.045), -0.08, c * r(-0.08, 0.73, 0.045)),
                     (s * r(-0.26, 0.75, 0.045), -0.26, c * r(-0.26, 0.74, 0.045)), (s * (0.79 + o), y1, c * (0.78 + o))]
                H.add(curve(P, 36, OFF + 0.006 + 0.01 * layer), rng.uniform(0.125, 0.155), 0.055, _outward, taper=0.62)
    TW._part_cover(H, rng, 26, part_x=0.0)
    TW._front_fill(H, rng, n=32, cut=0.285, width=0.13, length=0.7, spread=0.96)
    GH._face_sides(H, rng, -0.2, -0.24)


TIE = (0.8, 0.5, 0.12)                                           # 봄이: 묶는 방향


def _mini(H, rng):
    H.cap(OFF * 0.8, front_line=0.28, back_low=-0.4, side_low=-0.08)
    for sx in (-1, 1):
        d = np.array([sx * TIE[0], TIE[1], TIE[2]])
        nn = d / np.linalg.norm(d)
        tie = on_surface(d, OFF + 0.05)
        dirs = [(sx * (0.04 + 0.2 * (k % 3) / 2), 0.95, -0.32 + 0.95 * k / 59) for k in range(60)]
        for k in range(110):
            az = math.radians(62 + 117 * (k % 28) / 27 + rng.uniform(-2, 2))
            yy = (-0.42, -0.2, 0.05, 0.28)[k // 28 % 4] + rng.uniform(-0.04, 0.04)
            dirs.append((sx * abs(math.sin(az)) * 0.9 + sx * 0.02, yy, -math.cos(az) * 0.9))
        GH._pull(H, rng, dirs, tie)
        GH._wrap(H, tie, nn, 0.1)
        axis = curve([tie + nn * 0.05, tie + nn * 0.2 + np.array([0, 0.05, 0]), tie + np.array([sx * 0.34, 0.07, 0.0]), tie + np.array([sx * 0.44, -0.12, -0.01]),
                      tie + np.array([sx * 0.42, -0.34, -0.03]), tie + np.array([sx * 0.47, -0.5, -0.05])], 34, 0.0)
        GH._bundle(H, rng, axis, rad=0.1, wave=0.02, tip=0.7, r0=0.06)
    TW._part_cover(H, rng, 26, part_x=0.0)
    TW._front_fill(H, rng, n=32, cut=0.285, width=0.13, length=0.7, spread=0.94)
    GH._face_sides(H, rng, -0.14, -0.1)


def _mom(H, rng):
    H.cap(OFF * 0.8, front_line=0.34, back_low=-0.4, side_low=-0.04)
    d = np.array([0.0, 0.75, 0.62])
    d /= np.linalg.norm(d)
    tie = on_surface(d, OFF + 0.04)
    dirs = [(math.sin(2 * math.pi * k / 150) * (0.35, 0.6, 0.85)[k % 3], 0.72, -math.cos(2 * math.pi * k / 150) * (0.35, 0.6, 0.85)[k % 3]) for k in range(150)]
    for k in range(200):
        az = math.radians(50 + 130 * ((k // 2) % 50) / 49) * (1 if k % 2 else -1)
        yy = (-0.42, -0.2, 0.05, 0.32)[(k // 2) % 4] + rng.uniform(-0.05, 0.05)
        if abs(az) < math.radians(75):
            yy = max(yy, 0.0 if abs(az) > math.radians(60) else 0.25)
        dirs.append((math.sin(az) * 0.9, yy, -math.cos(az) * 0.9))
    HP._gather_to(H, rng, dirs, [tie], width=(0.15, 0.2))
    HP._wound_bun(H, rng, tie + d * 0.16, d, R=0.31)
    TW._part_cover(H, rng, 24, part_x=-0.18)
    TW._front_fill(H, rng, n=30, cut=0.32, width=0.14, side=0.75, length=0.72, spread=0.95)
    TW._front_fill(H, rng, n=12, cut=0.36, width=0.15, side=0.9, length=0.66, spread=0.7)
    GH._face_sides(H, rng, -0.26, -0.06)


_FN = dict(sprout_flow=_sprout, sprout_flow_long=lambda H, r: _sprout(H, r, True), sprout_neat=_sprout_neat, wave_bob=_wave_bob, mini_twins=_mini, mom_updo=_mom)


BROW = 0.335                                                     # 눈썹 위 (표정 세트에서 가장 높이 올라간 눈썹 0.305)


def lift_fringe(g, top=BROW):
    """앞머리 끝을 눈썹 위로 올림: 이마 앞 가닥을 위쪽으로 고르게 줄임 (잘라 내지 않아 끝 모양이 그대로 남음)."""
    V = np.array(g["verts"])
    a = np.degrees(np.abs(np.arctan2(V[:, 0], -V[:, 2])))
    r = np.hypot(V[:, 0], V[:, 2])
    w = 1 - np.clip((a - 32) / 14, 0, 1) ** 2 * (3 - 2 * np.clip((a - 32) / 14, 0, 1))
    w = w * (r > 0.3)
    m = (a < 30) & (r > 0.45) & (V[:, 1] > 0.1) & (V[:, 1] < 0.6)
    lo = V[m, 1].min() if m.any() else 1.0
    if lo >= top:
        return g
    y = V[:, 1]
    up = np.where(y >= lo, (top - lo) * np.clip((0.62 - y) / (0.62 - lo), 0, 1), (top - lo) * np.clip((y - lo + 0.3) / 0.3, 0, 1))
    V[:, 1] = y + up * w
    g["verts"] = [[round(float(v), 4) for v in p] for p in V]
    return g


def hair(style, seed=1):
    if style not in STYLES:
        return lift_fringe(GH.hair(style, seed))
    H = Hair(seed)
    _FN[style](H, H.rng)
    return lift_fringe(H.mesh())


def beard(seed=1):
    """38살 도하의 짧고 단정한 턱수염 (머리와 색이 달라서 따로)."""
    H = Hair(seed)
    DH._beard(H, H.rng)
    return H.mesh()
