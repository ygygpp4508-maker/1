# -*- coding: utf-8 -*-
"""33편 헤어 (눈사람의 여름휴가). kw_hair_b 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- sv_wind (온이, 주인공): 바람이 +x 쪽으로 헝클어 놓은 짧은 층 머리. 끝이 들린 가닥 세 개씩 한 다발. wind_tip(band): 물든 끝 (0 중간색, 1 밝은 민트)
- sv_wind_hat: 모자를 쓸 때. 정수리 층을 빼고 머리에 붙인 같은 머리
- sv_crop (아빠): 같은 결의 짧은 머리
- sv_braids (꼬마): 양 갈래로 땋아 어깨 앞으로 내린 머리 + 고른 앞머리
"""
import functools
import math

import numpy as np

import gp_hair as GH
import kw_hair as KH
import kw_hair_b as KB
import pk_hair as PH
import tw_hair as TW
import wz_hair as W
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, on_surface, _outward

OFF = W.OFF
STYLES = ("sv_wind", "sv_wind_hat", "sv_crop", "sv_braids")
BROW = 0.338
CROWN = np.array([-0.1, 0.62, 0.14])


def lift_fringe(g, top=BROW):
    """앞머리 끝을 눈썹 위로 올림: 이마 앞 가닥을 위쪽으로 고르게 줄임."""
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


# ------------------------------------------------------------------ 바람에 헝클어진 층 머리
def _ends(q, front, side, back):
    """방위(0 = 앞, pi = 뒤)마다 가닥이 끝나는 높이."""
    y = front + (side - front) * _ss(q, math.radians(46), math.radians(68))
    return y + (back - side) * _ss(q, math.radians(100), math.radians(150))


# 층마다: (다발 수, 앞/옆/뒤 끝 높이, 머리에서 뜨는 정도, 끝이 들리는 정도, 가닥 너비)
ROWS = dict(
    sv_wind=((30, (0.322, -0.1, -0.36), 0.0, 0.01, 0.15), (27, (0.326, -0.04, -0.3), 0.03, 0.035, 0.16), (21, (0.335, 0.06, -0.14), 0.065, 0.06, 0.175),
             (15, (0.35, 0.22, 0.04), 0.1, 0.075, 0.19), (9, (0.41, 0.36, 0.25), 0.14, 0.07, 0.19)),
    sv_wind_hat=((30, (0.32, -0.1, -0.36), 0.0, 0.01, 0.15), (27, (0.322, -0.04, -0.3), 0.022, 0.035, 0.155), (21, (0.33, 0.03, -0.18), 0.04, 0.06, 0.165)),
    sv_crop=((36, (0.39, 0.02, -0.33), 0.0, 0.0, 0.13), (32, (0.4, 0.05, -0.24), 0.024, 0.01, 0.14), (24, (0.43, 0.18, -0.04), 0.05, 0.02, 0.15), (15, (0.48, 0.38, 0.22), 0.08, 0.03, 0.155)),
)
N = 48


@functools.lru_cache(None)
def _wind(style, seed):
    """[본래 색, -, 중간색, -, 끝색] 다섯 메시 (kw_hair._bands 의 띠 나누기를 그대로 씀)."""
    H = Hair(seed)
    rng, cuts = H.rng, []
    crop = style == "sv_crop"
    for row, (n, (yf, ys, yb), off, flick, width) in enumerate(ROWS[style]):
        for k in range(n):
            a0 = 2 * math.pi * (k + 0.37 * row + rng.uniform(-0.22, 0.22)) / n - math.pi
            blow = math.radians(12 if crop else 30) * math.cos(a0)        # 앞과 뒤 가닥이 모두 +x 쪽으로 쏠림
            a1 = a0 + blow + math.radians(rng.uniform(-7, 7))
            q = abs((a1 + math.pi) % (2 * math.pi) - math.pi)
            ye = _ends(q, yf, ys, yb) + (rng.uniform(0.0, 0.06) if q < 0.9 else rng.uniform(-0.06, 0.06))
            out = flick * (0.7 + 0.8 * max(0.0, math.sin(a1))) * rng.uniform(0.6, 1.25) * _ss(q, 0.55, 1.2)   # 이마 앞은 들리지 않고 그대로 내려옴
            lift, tip = off * rng.uniform(0.75, 1.15), rng.uniform(0.76, 0.84) - 0.05 * (q < 0.9)
            for j in (-1, 0, 1):                                       # 뿌리는 벌어지고 끝은 한 점으로 모이는 다발
                b0, b1 = a0 + j * 2.0 / n, a1 + j * 0.16 / n
                bm = b0 + (b1 - b0) * 0.45
                at = lambda a, r, y: (math.sin(a) * r, y, -math.cos(a) * r)
                top = max(ye + 0.05, 0.5)
                P = [CROWN + np.array([math.sin(b0) * 0.05, 0.0, -math.cos(b0) * 0.05]), at(b0, 0.4, 0.635 + lift), at(bm, 0.6 + 0.8 * lift, max(top, 0.5) + 0.6 * lift),
                     at(b0 + (b1 - b0) * 0.8, 0.672 + lift, ye + (top - ye) * 0.42), at(b1, 0.672 + lift + out, ye + 0.35 * out)]
                pts = curve(P, N, OFF + 0.006 + 0.5 * lift)
                H.add(pts, width * rng.uniform(0.92, 1.1), 0.06, _outward, taper=0.93)
                c = 2 * N if crop else int(N * tip) + abs(j)
                cuts.append((N, [c, c, c + 5, c + 5]))
    return KH._bands(H, cuts)


def wind_tip(band, seed, style="sv_wind"):
    return _wind(style, seed)[(2, 4)[band]]


def _wind_base(H, seed, style):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.34, side_low=0.0)
    m, b = H.mesh(), _wind(style, seed)[0]
    o = len(m["verts"])
    return dict(verts=m["verts"] + b["verts"], normals=m["normals"] + b["normals"], uvs=m["uvs"] + b["uvs"], faces=m["faces"] + [[i + o for i in f] for f in b["faces"]])


# ------------------------------------------------------------------ 꼬마: 양 갈래 땋은 머리
def braid_axis(sx):
    d = np.array([sx * GH.TWIN_TIE[0], GH.TWIN_TIE[1], GH.TWIN_TIE[2]])
    nn = d / np.linalg.norm(d)
    tie = on_surface(d, OFF + 0.05)
    return tie, nn, [tie + nn * 0.04, tie + nn * 0.2 + np.array([0, 0.02, -0.12]), (sx * 0.86, -0.17, -0.38), (sx * 0.8, -0.36, -0.77), (sx * 0.73, -0.68, -0.89), (sx * 0.69, -0.98, -0.9)]


def _braids(H, rng):
    H.cap(OFF * 0.8, front_line=0.28, back_low=-0.42, side_low=-0.1)
    for sx in (-1, 1):
        tie, nn, axis = braid_axis(sx)
        dirs = [(sx * (0.05 + 0.3 * (k % 3) / 2), 0.95, -0.3 + 0.95 * k / 74) for k in range(75)]
        for k in range(95):
            az = math.radians(64 + 115 * (k % 24) / 23 + rng.uniform(-2, 2))
            dirs.append((sx * abs(math.sin(az)) * 0.9 + sx * 0.02, (-0.42, -0.18, 0.06, 0.32)[k // 24 % 4] + rng.uniform(-0.05, 0.05), -math.cos(az) * 0.9))
        GH._pull(H, rng, dirs, tie)
        GH._wrap(H, tie, nn)
        far = [np.array(p, float) + [0, -50.0, 0] for p in axis]       # 머리 면 밀어내기를 피해 멀리서 엮음
        o = len(H.V)
        ax = PH.braid(H, rng, far, R=0.085, r=0.1, turns=2.7, n=60)
        e, t = ax[-1], np.array([0.0, -1.0, 0.0])
        for j in range(16):                                           # 묶은 끝의 짧은 술
            q = 2 * math.pi * j / 16
            u = np.array([math.cos(q), 0, math.sin(q)])
            P = [e + u * 0.03 - t * 0.05, e + u * 0.08 + t * 0.07, e + u * 0.08 + t * 0.17, e + u * 0.015 + t * 0.29]
            H.add(curve(P, 14, 0.0), 0.08, 0.05, lambda c, u=u: u, taper=0.8)
        for i in range(o, len(H.V)):
            H.V[i][1] += 50.0
    TW._part_cover(H, rng, 26, part_x=0.0)
    TW._front_fill(H, rng, n=32, cut=0.33, width=0.13, length=0.67, spread=0.94)
    GH._face_sides(H, rng, -0.28, -0.12)


def hair(style, seed=1):
    if style not in STYLES:
        return lift_fringe(KB.hair(style, seed))
    H = Hair(seed)
    if style == "sv_braids":
        _braids(H, H.rng)
        return lift_fringe(H.mesh())
    return _wind_base(H, seed, style)
