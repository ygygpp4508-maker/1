# -*- coding: utf-8 -*-
"""32편 헤어 둘째 묶음 (레벨이 거꾸로 내려가는 용사: 마왕). kw_hair_b 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 앞머리 끝은 새 표정의 눈썹(y 0.27) 위. 몸통 좌표 y = 머리 좌표 y + 1.5.

- <스타일>_hat: 챙 넓은 모자를 쓸 때. 이마로 삐져나오는 앞머리 끝을 뺌.
- ash_mane (마왕): 옆 가르마에서 양옆으로 크게 흘러내린 앞머리 + 결이 물결치는 옆·뒷머리.
  mane_fall(front, back): 어깨까지 닿는 뒷머리 + 어깨 앞 두 갈래 (몸통에 붙음). front, back: 옷 앞·뒤 면의 z (갑옷 / 앞치마).
"""
import functools
import math

import numpy as np

import kw_hair_b as KH
import tw_hair as TW
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from kw_hair import _plain
from ng_hair import Hair, _outward

OFF = KH.OFF
STYLES = ("ash_mane",)
PART = -0.15


def _mane(H, rng):
    H.cap(OFF * 0.8, front_line=0.46, back_low=-0.36, side_low=-0.18)
    for layer in range(3):                                       # 정수리에서 턱 아래까지: 세 가닥씩 뭉쳐 물결치는 결
        n = 36
        for k in range(n):
            for sx in (-1, 1):
                a = math.radians(46 + 135 * (k + 0.5 + 0.33 * layer) / n)
                s, c = sx * math.sin(a), -math.cos(a)
                o, bk = 0.026 * layer, _ss(a, 1.75, 2.7)
                w = 0.03 * math.sin(2.1 * math.floor(k / 3) + layer)
                y1 = -0.3 + 0.04 * layer + 0.04 * math.sin(1.7 * math.floor(k / 3) + 2 * layer) + rng.uniform(-0.015, 0.015)
                P = [(PART * (1 - bk) + s * 0.04, 0.61, max(-0.42, min(0.3, c * 0.42))), (s * 0.42 + PART * 0.3, 0.63 + 0.5 * o, c * 0.42 + 0.02),
                     (s * (0.65 + o), 0.38, c * (0.65 + o)), (s * (0.71 + o + w), 0.08, c * (0.7 + o + w)), (s * (0.7 + o - w), -0.14, c * (0.7 + o - w) + 0.09 * bk),
                     (s * (0.71 + o - 0.03 * bk), y1, c * (0.7 + o) + 0.2 * bk)]
                H.add(curve(P, 34, OFF + 0.006 + 0.01 * layer), rng.uniform(0.11, 0.14), 0.052, _outward, taper=0.6 + 0.25 * _ss(a, 1.8, 2.4))
    TW._part_cover(H, rng, 30, part_x=PART)
    for layer in range(3):                                       # 가르마에서 양옆으로: 이마 위에서 솟았다가 관자놀이로 휘어 내려옴
        for sx in (-1, 1):
            n = 20 if sx > 0 else 14
            a0, a2 = math.radians(3 if sx > 0 else 19), math.radians(58)
            for k in range(n):
                u = (k + 0.33 * layer + 0.15) / n
                a1 = a0 + (a2 - a0) * u
                y1 = 0.425 - 0.05 * u - 0.46 * _ss(u, 0.55, 1.0) + 0.02 * math.sin(2.4 * math.floor(k / 3) + layer) + rng.uniform(-0.01, 0.01)
                r = 0.675 + 0.018 * layer
                am = a1 * 0.5
                x0 = PART + sx * 0.02
                at = lambda q, y, r_: (x0 * (1 - q) + sx * math.sin(am + (a1 - am) * q) * r_ * q, y, -math.cos(am + (a1 - am) * q) * r_)
                P = [(x0, 0.63, -0.08 - 0.2 * (1 - u)), at(0.42, 0.67, 0.46), at(0.74, 0.62, 0.62), at(0.92, 0.5, r + 0.015), at(1.0, y1, r)]
                H.add(curve(P, 28, OFF + 0.01 + 0.012 * layer), rng.uniform(0.1, 0.13), 0.052, _outward, taper=0.8)


@functools.lru_cache(None)
def mane_fall(front=-0.95, back=0.95, x0=0.6, seed=3221, end=0.42):
    """어깨에 닿는 머리. 뒤는 등 위로 층지게, 앞은 어깨 앞으로 넘어온 두 갈래 (끝이 바깥으로 살짝 휨)."""
    H = Hair(seed)
    rng = H.rng
    for layer in range(3):
        n = 30 - 2 * layer
        for k in range(n):
            u = max(-1, min(1, -1 + 2 * (k + 0.5 + 0.3 * layer) / n))
            cl = math.floor(k / 3)
            ye = end + 0.12 * layer + 0.16 * abs(u) ** 2 + 0.1 * math.sin(2.3 * cl + layer) + rng.uniform(-0.03, 0.03)
            th, r = u * math.radians(60), 0.6 + 0.04 * layer
            zb = back + 0.045 * layer
            f = lambda t: r * math.cos(th) * (1 - t) + zb * t
            P = [(r * math.sin(th), 1.42, r * math.cos(th)), (0.68 * u + 0.02 * math.sin(cl), 1.2, f(0.55)), (0.72 * u, 0.98, f(0.95)),
                 (0.73 * u + 0.03 * math.sin(1.9 * cl), (0.98 + ye) / 2, zb + 0.03), (0.7 * u + 0.06 * math.sin(1.3 * cl), ye, zb + 0.05 + 0.03 * math.sin(cl))]
            H.add(_plain(P, 34), rng.uniform(0.12, 0.15), 0.058, lambda q, u=u: np.array([0.45 * u, 0.0, 1.0]), taper=0.85)
    for sx in (-1, 1):
        for layer in range(3):
            n = 8 - layer
            for k in range(n):
                u = -1 + 2 * (k + 0.5) / n
                zz = -0.035 * layer - 0.02 * (1 - u * u)
                e = end + 0.1 + 0.1 * abs(u) + 0.06 * layer + 0.05 * math.sin(2.2 * k) + rng.uniform(-0.02, 0.02)
                P = [(sx * (x0 - 0.03 + 0.02 * u), 1.58, -0.36 + 0.07 * u), (sx * (x0 + 0.03 + 0.045 * u), 1.34, -0.5 + 0.07 * u + 0.6 * zz),
                     (sx * (x0 + 0.05 + 0.08 * u), 1.1, 0.35 * -0.5 + 0.65 * front + 0.03 * u + zz), (sx * (x0 + 0.06 + 0.1 * u), 0.86, front + zz),
                     (sx * (x0 + 0.1 + 0.06 * u), e, front + zz)]
                H.add(_plain(P, 34), rng.uniform(0.1, 0.125), 0.055, lambda q, u=u, sx=sx: np.array([0.5 * u * sx, 0.0, -1.0]), taper=0.85)
    return H.mesh()


def _under_brim(m):
    """모자 챙 밑으로 이마에 점처럼 삐져나오는 앞머리 가닥을 뺌 (가닥 = 이어진 면 덩어리)."""
    V, F = np.array(m["verts"]), np.array(m["faces"])
    lab = np.arange(len(V))
    while True:
        lo = lab[F].min(1)
        new = lab.copy()
        for k in range(3):
            np.minimum.at(new, F[:, k], lo)
        new = new[new]
        if (new == lab).all():
            break
        lab = new
    tip = (np.abs(np.degrees(np.arctan2(V[:, 0], -V[:, 2]))) < 44) & (V[:, 1] > 0.15) & (V[:, 1] < 0.415)
    big = np.bincount(lab, minlength=len(V)) > 700                # 두피 껍질은 둠
    drop = np.zeros(len(V), bool)
    drop[np.unique(lab[tip])] = True
    F = F[~(drop & ~big)[lab[F[:, 0]]]]
    used = np.unique(F)
    at = np.zeros(len(V), int)
    at[used] = np.arange(len(used))
    return dict(verts=[m["verts"][i] for i in used], normals=[m["normals"][i] for i in used], uvs=[m["uvs"][i] for i in used], faces=at[F].tolist())


def hair(style, seed=1):
    if style.endswith("_hat"):
        return _under_brim(hair(style[:-4], seed))
    if style not in STYLES:
        return KH.hair(style, seed)
    H = Hair(seed)
    _mane(H, H.rng)
    return H.mesh()
