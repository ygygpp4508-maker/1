# -*- coding: utf-8 -*-
"""36편 인물 둘째 묶음(대피소 사람들) 헤어. wl_hair_b 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- fk_cap (강 대장): 짧게 넘긴 머리 + 턱선까지 내려온 굵은 구레나룻
- fk_wave (가수 누나): 옆가르마에서 굵게 물결치며 어깨 앞으로 넘어오는 긴 머리.  wave_back(): 등에 붙는 같은 물결 뒷머리 (몸통 좌표)
"""
import math

import numpy as np

import kw_hair as KH
import sv_hair as SH
import wl_hair_b as WB
from cl_hair import curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from cl_hair import _ss
from gp_cast import smooth
from ng_hair import Hair, _outward

STYLES = ("fk_cap", "fk_wave")
SH.ROWS["fk_cap"] = ((36, (0.39, 0.12, -0.3), 0.0, 0.0, 0.13), (32, (0.41, 0.18, -0.2), 0.026, 0.012, 0.14), (24, (0.44, 0.3, 0.0), 0.05, 0.028, 0.155), (15, (0.5, 0.4, 0.24), 0.08, 0.035, 0.16))


def sideburns(H, rng):
    """귀 앞에서 턱선까지 내려오는 굵은 구레나룻 (끝으로 갈수록 좁아짐)."""
    for s in (-1, 1):
        for layer in range(2):
            for k in range(7):
                a = math.radians(56 + 5.6 * k + 2.8 * layer)
                y1 = -0.33 + 0.012 * abs(k - 2) ** 2 + 0.05 * layer + rng.uniform(-0.012, 0.012)
                P = [(s * math.sin(a + 0.12) * 0.62, 0.22, -math.cos(a + 0.12) * 0.62), (s * math.sin(a + 0.06) * 0.62, 0.0, -math.cos(a + 0.06) * 0.62),
                     (s * math.sin(a) * 0.62, y1 * 0.6, -math.cos(a) * 0.62), (s * math.sin(a - 0.07) * 0.62, y1, -math.cos(a - 0.07) * 0.62)]
                H.add(curve(P, 14, 0.022 + 0.016 * layer), rng.uniform(0.1, 0.12), 0.05, _outward, taper=0.6)


def lock(H, rng, pts, R=0.13, amp=0.06, waves=2.0, ph=0.0, turns=0.7, n=11, m=46):
    """굵게 물결치는 머리 한 다발: 축이 좌우로 굽이치고 가닥이 천천히 꼬이며 끝이 한 점으로 모임."""
    A = [np.array(p, float) for p in smooth(pts, m)]
    m = len(A)
    for i in range(m):
        t = i / (m - 1)
        A[i] = A[i] + np.array([amp * _ss(t, 0.1, 0.4) * math.sin(2 * math.pi * waves * t + ph), 0.0, 0.35 * amp * math.cos(2 * math.pi * waves * t + ph) * _ss(t, 0.1, 0.4)])
    U, W, u = [], [], None                                       # 축을 따라 부드럽게 옮겨 가는 단면 방향 (급히 꺾여도 뒤집히지 않음)
    for i in range(m):
        T = A[min(m - 1, i + 1)] - A[max(0, i - 1)]
        T = T / np.linalg.norm(T)
        u = np.cross(T, [0.0, 0.0, 1.0] if abs(T[2]) < 0.9 else [0.0, 1.0, 0.0]) if u is None else u - T * np.dot(u, T)
        u = u / np.linalg.norm(u)
        U.append(u)
        W.append(np.cross(T, u))
    for ring, k0 in ((1.0, n), (0.5, n // 2)):
        for k in range(k0):
            q0, P, out = 2 * math.pi * (k + rng.uniform(-0.15, 0.15)) / k0, [], []
            for i in range(m):
                t = i / (m - 1)
                u, v = U[i], W[i]
                q = q0 + 2 * math.pi * turns * t
                r = R * ring * (0.75 + 0.25 * _ss(t, 0.0, 0.3)) * (1 - 0.93 * _ss(t, 0.74, 1.0) ** 1.3)
                o = u * math.cos(q) + v * math.sin(q)
                P.append(A[i] + o * r)
                out.append(o)
            H.add(P, 0.135, 0.055, lambda x, P=P, out=out: out[int(np.argmin([np.dot(p - x, p - x) for p in P]))], taper=0.7)


def _wave(H, rng):
    KH._king(H, rng)
    top = lambda s, a, x0=0.05: [(x0 + s * 0.1, 0.63, -0.42 * math.cos(a)), (s * 0.44 * math.sin(a) + s * 0.08, 0.66, -0.46 * math.cos(a)), (s * 0.68 * math.sin(a), 0.42, -0.68 * math.cos(a)), (s * 0.73 * math.sin(a), 0.12, -0.72 * math.cos(a))]
    for s in (-1, 1):
        fall = (([(0.74, -0.12, -0.42), (0.75, -0.3, -0.8), (0.67, -0.68, -1.06), (0.6, -1.08, -1.1), (0.56, -1.6, -1.08)], 50, 0.15, 0.05),
                ([(0.8, -0.08, -0.18), (0.88, -0.22, -0.56), (0.9, -0.58, -1.02), (0.84, -1.0, -1.08), (0.8, -1.42, -1.05)], 72, 0.15, 0.05),
                ([(0.82, -0.06, 0.06), (0.92, -0.16, -0.16), (1.0, -0.27, -0.5), (1.03, -0.5, -0.88)], 95, 0.15, 0.03))
        for j, (pts, az, R, amp) in enumerate(fall):             # 가마에서 어깨 앞까지 한 다발로 이어짐
            lock(H, rng, top(s, math.radians(az)) + [(s * x, y, z) for x, y, z in pts], R, amp, 2.3, ph=0.9 * j + (0.0 if s > 0 else 1.1), n=12, m=64)
        for j, az in enumerate((118, 140, 162, 180) if s > 0 else (118, 140, 162)):   # 뒤쪽: 목덜미에서 안으로 말려 등 다발과 만남
            q = math.radians(az)
            lock(H, rng, top(s, q) + [(s * 0.78 * math.sin(q), -0.12, -0.76 * math.cos(q)), (s * 0.7 * math.sin(q), -0.34, -0.7 * math.cos(q))], 0.16, 0.035, 1.4, ph=1.3 * j + s, n=12, m=44)


def wave_back(seed):
    """등 뒤로 흐르는 물결 머리 (몸통 좌표, 목 위 머리 속에서 시작)."""
    H = Hair(seed)
    for layer in range(2):
        n = 6 - layer
        for k in range(n):
            u = -1 + 2 * (k + 0.5) / n
            z, ye = 0.92 + 0.07 * layer, -0.62 + 0.34 * u * u + 0.14 * layer
            lock(H, H.rng, [(0.46 * u, 1.62, 0.52), (0.6 * u, 1.3, 0.72), (0.68 * u, 0.95, z), (0.72 * u, 0.4, z + 0.03), (0.66 * u, ye, z)], 0.15, 0.05, 2.0, ph=0.7 * k + 2 * layer)
    return H.mesh()


def hair(style, seed=1):
    if style not in STYLES:
        return WB.hair(style, seed)
    with WB.lite():
        H = Hair(seed)
        if style == "fk_wave":
            _wave(H, H.rng)
        else:
            SH._wind(H, H.rng, "fk_cap")
            sideburns(H, H.rng)
        return H.mesh()
