# -*- coding: utf-8 -*-
"""34편 인물 둘째 묶음(마을 사람들) 헤어 (세상에서 제일 약한 자물쇠). sv_hair 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- wl_gather (할머니): 가운데 가르마로 이마를 드러내고 -x 쪽 뒤로 모은 머리.  wl_gather_f (꼬마): 같은 머리 + 고른 앞머리
  side_braid(): 그 자리에서 어깨 앞으로 넘긴 굵은 한 갈래 땋은 머리 (몸통 좌표, 몸통에 붙음)
- wl_smith (대장장이): 짧게 넘긴 머리 + 가슴까지 오는 풍성한 턱수염.  wl_smith0: 수염 뺀 것(검사용, 젊은 날에도 씀)
- wl_shag (새로 온 아이): 오래 못 자른 덥수룩한 층 머리
"""
import math

import numpy as np

import gp_hair as GH
import kw_hair as KH
import kw_hair_b as KB
import pk_hair as PH
import sv_hair as SH
import tw_hair as TW
import wz_hair as W
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from dr_hair import _beard as jaw_beard
from ng_hair import Hair, on_surface, _outward

OFF = W.OFF
STYLES = ("wl_gather", "wl_gather_f", "wl_smith", "wl_smith0", "wl_shag")
SH.ROWS["wl_shag"] = ((32, (0.325, -0.28, -0.42), 0.0, 0.012, 0.155), (28, (0.328, -0.22, -0.36), 0.035, 0.03, 0.165), (22, (0.335, -0.07, -0.2), 0.07, 0.05, 0.175),
                      (16, (0.35, 0.14, 0.0), 0.105, 0.06, 0.19), (9, (0.42, 0.36, 0.25), 0.14, 0.05, 0.19))
SH.ROWS["wl_smith"] = ((36, (0.4, 0.0, -0.36), 0.0, 0.0, 0.13), (32, (0.42, 0.04, -0.26), 0.026, 0.012, 0.14), (24, (0.45, 0.18, -0.06), 0.055, 0.03, 0.155), (15, (0.5, 0.38, 0.2), 0.09, 0.04, 0.16))


def mirror(m):
    """x 를 뒤집은 메시."""
    out = dict(m, verts=[[-x, y, z] for x, y, z in m["verts"]], faces=[f[::-1] for f in m["faces"]])
    if m.get("normals"):
        out["normals"] = [[-x, y, z] for x, y, z in m["normals"]]
    return out


def braid_axis(low=0.1, out=0.0):
    """땋은 머리가 지나는 자리. low: 끝 높이, out: 두꺼운 옷 위로 띄우는 정도."""
    A = [(0.5, 1.22, 0.62), (0.82, 1.27 + out, 0.3), (0.91, 1.28 + out, -0.1), (0.84, 1.18 + out, -0.6 - out), (0.72, 0.82, -0.89 - out), (0.64, 0.4, -0.92 - out)]
    return A + [(0.61, 0.4 + (low - 0.4) * k, -0.93 - out) for k in ((1.0,) if low > 0 else (0.5, 1.0))]


def side_braid(seed, low=0.1, out=0.0, fat=1.0):
    H = Hair(seed)
    ax = PH.braid(H, H.rng, [(x, y + 50.0, z) for x, y, z in braid_axis(low, out)], R=0.1 * fat, r=0.122 * fat, turns=3.2 + 1.6 * max(0.0, 0.1 - low), n=78)
    e = ax[-1]
    for j in range(16):                                         # 묶은 끝의 짧은 술
        q = 2 * math.pi * j / 16
        u = np.array([math.cos(q), 0, 0.7 * math.sin(q)])
        P = [e + u * 0.03 + [0, 0.06, 0], e + u * 0.09 + [0, -0.06, 0], e + u * 0.085 + [0, -0.17, 0], e + u * 0.015 + [0, -0.3, 0]]
        H.add(curve(P, 14, 0.0), 0.085, 0.05, lambda c, u=u: u, taper=0.8)
    m = H.mesh()
    m["verts"] = [[x, y - 50.0, z] for x, y, z in m["verts"]]
    return mirror(m)


def _ridge(H, rng, tie):
    """가마에서 묶은 자리로 곧게 내려오는 겉 다발: 좌우 결이 만나는 틈을 덮음."""
    for layer in range(2):
        for k in range(15):
            u = -1 + 2 * (k + 0.5 * layer) / 14
            a = math.radians(24 + 62 * u)                        # 0 = 뒤 가운데, + = +x
            s, c, j = math.sin(a), math.cos(a), rng.uniform(-0.012, 0.012)
            m = a + (math.atan2(tie[0], tie[2]) - a) * 0.6
            P = [(s * 0.1 + 0.02, 0.64, 0.06 + 0.1 * c), (s * 0.45, 0.62, c * 0.44), (s * 0.66, 0.3 + j, c * 0.66), (math.sin(m) * 0.67, 0.02, math.cos(m) * 0.67), tuple(tie * 0.99)]
            H.add(curve(P, 24, OFF + 0.045 + 0.012 * layer), rng.uniform(0.15, 0.175), 0.055, _outward, taper=0.35)


def _old_gather(H, rng):
    """가운데 가르마로 이마를 드러내고 한쪽 뒤로 모음."""
    keep = KH._amber_front, H.cap
    KH._amber_front = lambda H, rng: None
    H.cap = lambda off, **k: keep[1](off, **dict(k, front_line=0.42))
    try:
        KH._gather(H, rng)
    finally:
        KH._amber_front = keep[0]
        H.cap = keep[1]
    for layer in range(3):                                       # 가르마에서 귀 뒤로 넘긴 앞머리
        for k in range(17):
            for sx in (-1, 1):
                t = (k + 0.33 * layer) / 16
                z, f, j = -0.5 + 0.6 * t, 1 - _ss(t, 0.0, 0.6), rng.uniform(-0.012, 0.012)
                P = [(sx * 0.012, 0.635, z), (sx * 0.24, 0.655 - 0.12 * f + j, z - 0.1 * f), (sx * (0.5 + 0.06 * (1 - f)), 0.47 - 0.11 * f + j, z * 0.86),
                     (sx * 0.67, 0.2 - 0.08 * f + j, z * 0.45 + 0.02), (sx * 0.66, -0.02 - 0.1 * f, 0.12 + 0.2 * t), (sx * 0.58, -0.16, 0.36 + 0.1 * t)]
                H.add(curve(P, 24, OFF + 0.02 + 0.012 * layer), rng.uniform(0.13, 0.16), 0.055, _outward, taper=0.35)
    _ridge(H, rng, on_surface(np.array([0.42, -0.26, 0.7]), OFF + 0.03))


def _full_beard(H, rng):
    """턱을 감싸 가슴 위로 내려오는 굵은 다발 수염 (끝이 다발마다 모임)."""
    jaw_beard(H, rng)
    for row in range(4):
        n = 15 - row
        for k in range(n):
            u = -1 + 2 * (k + 0.5) / n
            a = math.radians(74 * u)
            y0 = -0.39 + 0.25 * u * u - 0.035 * row
            L = (0.5 - 0.07 * row) * (1 - 0.5 * u * u) * rng.uniform(0.92, 1.08)
            o = 0.03 * (3 - row)
            s, c = math.sin(a), -math.cos(a)
            for j in (-1, 0, 1):
                b = a + math.radians(5.5 * j)
                bs, bc = math.sin(b), -math.cos(b)
                P = [(bs * 0.63, y0, bc * 0.63), (bs * (0.67 + o), y0 - 0.32 * L, bc * (0.69 + o)), (bs * (0.6 + o), y0 - 0.7 * L, bc * (0.72 + o)), (s * (0.46 + o), y0 - L, c * (0.72 + o))]
                H.add(curve(P, 20, lambda q, row=row: 0.02 + 0.01 * row), rng.uniform(0.12, 0.145), 0.065, _outward, taper=0.82)


class lite:
    """가닥 마디 수를 줄여 가볍게 (모양은 그대로, 렌더가 빨라짐)."""
    MODS = (KH, PH, GH, SH, TW)

    def __init__(self, k=0.58):
        self.k = k

    def __enter__(self):
        self.old = [m.curve for m in self.MODS if hasattr(m, "curve")]
        for m in self.MODS:
            if hasattr(m, "curve"):
                m.curve = lambda P, n, *a, _c=curve, **kw: _c(P, max(12, int(n * self.k)), *a, **kw)

    def __exit__(self, *a):
        for m, c in zip([m for m in self.MODS if hasattr(m, "curve")], self.old):
            m.curve = c


def hair(style, seed=1):
    if style not in STYLES:
        return SH.hair(style, seed)
    with lite():
        return _hair(style, seed)


def _hair(style, seed):
    H = Hair(seed)
    if style == "wl_gather":
        _old_gather(H, H.rng)
        return mirror(H.mesh())
    if style == "wl_gather_f":
        KH._gather(H, H.rng)
        _ridge(H, H.rng, on_surface(np.array([0.42, -0.26, 0.7]), OFF + 0.03))
        return mirror(SH.lift_fringe(H.mesh()))
    if style == "wl_shag":
        SH._wind(H, H.rng, style)
        return H.mesh()
    SH._wind(H, H.rng, "wl_smith")
    if style == "wl_smith":
        _full_beard(H, H.rng)
    return H.mesh()
