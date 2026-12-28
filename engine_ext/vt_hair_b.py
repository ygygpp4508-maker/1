# -*- coding: utf-8 -*-
"""40편 인물 둘째 묶음 헤어 (도둑 100명이 갇힌 금고). kk_hair_b 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y, +x = 화면 왼쪽(앞에서 볼 때). 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- vt_twin_l / vt_twin_r (쌍둥이): 폭신한 곱슬. 가르마가 화면 왼쪽 / 오른쪽 (서로 거울)
- vt_soft (친구): 폭신한 곱슬 머리 + 턱선의 짧은 수염.  vt_soft0: 수염 뺀 것 (검사용)
- vt_crop (덩치): 바싹 자른 곱슬
- 이름 뒤에 +hat 을 붙이면 중절모에 눌린 모양
"""
import functools
import math

import numpy as np

import fk_hair_b as FB
import jj_hair_b as JB
import kk_hair_b as KB
import kw_hair as KWH
import wl_hair_b as WB
from cl_hair import _ss
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, on_surface, _outward

OFF = WB.OFF
HAT_RIM = (0.4, 0.3, 0.2)
STYLES = ("vt_twin_l", "vt_twin_r", "vt_soft", "vt_soft0", "vt_crop")


def _ringlets(H, rng, n, low, keep, R=(0.1, 0.13), puff=0.1):
    """머리 둘레에 고르게 얹은 굵은 고리 다발. low(방위) 아래와 keep(점) 이 거짓인 곳은 비움."""
    for k in range(n):
        y = 1 - 1.5 * (k + 0.5) / n
        az = k * 2.39996
        rr = math.sqrt(max(0.0, 1 - y * y))
        d = np.array([rr * math.sin(az), y, -rr * math.cos(az)])
        c = on_surface(d, 0.0)
        if c[1] < low(abs(math.atan2(c[0], -c[2]))) or not keep(c):
            continue
        c = on_surface(d, puff + 0.03 * math.sin(3 * az))
        u = np.cross(d, [0, 1.0, 0.2])
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        a0, sg, r = rng.uniform(0, 6.28), rng.choice((-1, 1)), rng.uniform(*R)
        pts = [c + (u * math.cos(a0 + sg * s * 7) + v * math.sin(a0 + sg * s * 7)) * r * (1 - 0.6 * s) + d * (0.07 * s - 0.05 * (1 - s)) for s in np.linspace(0, 1, 22)]
        H.add(pts, rng.uniform(0.09, 0.115), 0.08, lambda q, c=c, d=d: (lambda w: w / max(1e-6, np.linalg.norm(w)))(d * 0.12 + (q - c)), taper=0.45)


def _twin(H, rng):
    """+x 쪽 가르마에서 양옆으로 굽이쳐 내려오는 앞머리 + 나머지는 곱슬 고리."""
    H.cap(OFF * 0.8, front_line=0.4, back_low=-0.4, side_low=-0.02)
    px = 0.24
    low = lambda a: 0.42 - 0.5 * _ss(a, 0.95, 1.4) - 0.22 * _ss(a, 1.8, 2.6)
    _ringlets(H, rng, 210, low, lambda c: not (c[2] < -0.12 and c[1] > 0.2))
    at = lambda a, r, y: (math.sin(a) * r, y, -math.cos(a) * r)
    for j in range(8):                                           # 긴 쪽: 가르마에서 이마를 가로질러 반대쪽 관자놀이로
        q = j / 7
        z = 0.2 - 0.76 * q
        a1 = math.radians(-104 + 88 * q)
        P = [(px, 0.62, z), (px - 0.08, 0.77 - 0.17 * q, z - 0.05), (-0.06, 0.8 - 0.24 * q, z - 0.1 * q), at(a1 * 0.82, 0.7, 0.52 - 0.02 * q), at(a1, 0.77, 0.3 + 0.13 * q), at(a1 * 1.03, 0.71, 0.08 + 0.36 * q)]
        FB.lock(H, rng, P, 0.092, 0.07, 2.6, ph=1.3 * j, turns=0.8, n=8, m=48)
    for j in range(6):                                           # 짧은 쪽
        q = j / 5
        z = 0.16 - 0.7 * q
        a1 = math.radians(108 - 72 * q)
        P = [(px + 0.03, 0.62, z), (px + 0.09, 0.74 - 0.14 * q, z - 0.05), at(a1 * 0.88, 0.69, 0.5), at(a1, 0.77, 0.28 + 0.12 * q), at(a1 * 1.02, 0.71, 0.06 + 0.35 * q)]
        FB.lock(H, rng, P, 0.09, 0.065, 2.2, ph=0.6 + 1.3 * j, turns=0.8, n=8, m=44)


def _mirror(g):
    """좌우 거울 (면 방향도 뒤집음)."""
    f = lambda L: [[-p[0], *p[1:]] for p in L]
    return dict(g, verts=f(g["verts"]), normals=f(g["normals"]), faces=[list(q)[::-1] for q in g["faces"]])


def _soft(H, rng):
    H.cap(OFF * 0.8, front_line=0.39, back_low=-0.5, side_low=-0.05)
    low = lambda a: 0.43 - 0.45 * _ss(a, 0.95, 1.4) - 0.3 * _ss(a, 1.8, 2.6)
    _ringlets(H, rng, 200, low, lambda c: True, R=(0.12, 0.15), puff=0.12)


def _chin(H, rng):
    """턱 앞을 얇게 덮는 짧은 수염 (입 아래만)."""
    for row in range(3):
        for k in range(23):
            u = -1 + 2 * (k + 0.5 * (row % 2)) / 22
            a = math.radians(74 * u)
            s, c, y = math.sin(a), -math.cos(a), -0.365 + 0.14 * u * u - 0.055 * row
            H.add([np.array([s * r, y - d, c * r]) for r, d in ((0.605, 0.0), (0.632, 0.05), (0.632, 0.11), (0.6, 0.155))], rng.uniform(0.08, 0.1), 0.04, _outward, taper=0.6)


def _crop(H, rng):
    """바싹 자른 곱슬: 작은 고리를 촘촘히."""
    H.cap(OFF * 0.9, front_line=0.4, back_low=-0.3, side_low=0.04)
    low = lambda a: 0.43 - 0.36 * _ss(a, 0.95, 1.4) - 0.24 * _ss(a, 1.8, 2.6)
    _ringlets(H, rng, 270, low, lambda c: True, R=(0.085, 0.105), puff=0.06)


def _under_hat(g):
    """모자 둘레의 머리카락을 모자 안쪽으로 눌러 뚫고 나오지 않게 함."""
    import pk_cast as PK
    rim = PK.CV.rim_line(*HAT_RIM)
    V = []
    for v in g["verts"]:
        p = np.array(v, float)
        w = _ss(p[1] - rim(math.atan2(p[0], -p[2])), -0.3, -0.06)
        d = PK.pk_hair_sdf(p)
        if w > 0 and d > 0.03:
            p = p - _outward(p) * w * (d - 0.03 - 0.05 * math.tanh((d - 0.03) / 0.12))
        V.append([round(float(c), 4) for c in p])
    return dict(g, verts=V)


@functools.lru_cache(maxsize=32)
def _make(style, seed):
    if style.endswith("+hat"):
        return _under_hat(_make(style[:-4], seed))
    if style in KWH.STYLES:
        return KWH.hair(style, seed)
    if style not in STYLES:
        return KB.hair(style, seed)
    if style == "vt_twin_r":
        return _mirror(_make("vt_twin_l", seed))
    with WB.lite():
        H = Hair(seed)
        if style == "vt_twin_l":
            _twin(H, H.rng)
        elif style == "vt_crop":
            _crop(H, H.rng)
        else:
            _soft(H, H.rng)
            if style == "vt_soft":
                WB.jaw_beard(H, H.rng)
                _chin(H, H.rng)
        return H.mesh()


def hair(style, seed=1):
    return _make(style, seed)
