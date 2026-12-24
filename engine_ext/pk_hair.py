# -*- coding: utf-8 -*-
"""28편 헤어 (해적왕의 보물 상자). gp_hair 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 어깨(몸통 윗면)는 y -0.5. 앞머리 끝은 새 표정의 눈썹(y 0.27) 위.

- sea_tail (마루, 주인공): 바닷바람에 뒤로 날리는 옆머리 + 비스듬한 앞머리 + 뒤로 짧게 묶은 꽁지.
- silver_braid (할아버지·해적왕): 뒤로 빗어 낮게 묶은 긴 머리 + 턱선 수염 + 굵게 땋은 턱수염.  silver_braid0: 수염 뺀 것 (검사용)
- wire_beard (쇠수염 선장): 뻣뻣하게 갈라진 철사 수염 + 짧은 머리.  wire_beard0: 수염 뺀 것 (검사용)
- wet_droop (다녀온 해적): 물에 젖어 머리에 달라붙고 끝이 뾰족하게 처진 머리.
"""
import math

import numpy as np

import cl_hair as CH
import gp_hair as GH
import tw_hair as TW
import wz_hair as W
from cl_hair import _ss, curve
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from dr_hair import _beard as jaw_beard
from ng_hair import Hair, on_surface, _outward

OFF = W.OFF
STYLES = ("sea_tail", "silver_braid", "silver_braid0", "wire_beard", "wire_beard0", "wet_droop")


def _away(ax):
    """축에서 바깥을 보는 방향."""
    ax = np.array(ax)
    return lambda c: (lambda q: q / max(1e-6, np.linalg.norm(q)))(c - ax[np.argmin(((ax - c) ** 2).sum(1))])


def _back_gather(H, rng, tie, low=-0.42, front=0.8):
    """이마선·옆·목덜미를 모두 뒤쪽 묶는 자리로 빗어 모음."""
    dirs = []
    for k in range(130):
        az = 2 * math.pi * k / 130
        rr = (0.3, 0.55, front)[k % 3]
        if -math.cos(az) > 0.5 and rr > 0.6:
            continue
        dirs.append((math.sin(az) * rr, 0.95, -math.cos(az) * rr + 0.08))
    for k in range(180):
        az = math.radians(62 + 118 * ((k // 2) % 45) / 44) * (1 if k % 2 else -1)
        dirs.append((math.sin(az) * 0.9, (low, -0.2, 0.05, 0.3)[(k // 2) % 4] + rng.uniform(-0.05, 0.05), -math.cos(az) * 0.9))
    GH._pull(H, rng, dirs, tie)


def _side_sweep(H, rng, tie, n=17, a0=50, low=-0.4, drop=0.0):
    """얼굴 옆선에서 뒤 묶은 자리까지 한 번에 이어지는 긴 결 (옆머리에 짧은 가닥 끝이 층져 보이지 않게)."""
    for sx in (-1, 1):
        for layer in range(2):
            for k in range(n):
                t = (k + 0.5 * layer) / (n - 1)
                y0 = 0.46 + (low - 0.46) * t + rng.uniform(-0.01, 0.01)
                a = math.radians(a0 + 26 * _ss(t, 0.45, 1.0) + 5 * layer)
                y = lambda s: y0 + (tie[1] - y0) * _ss(s, 0.15, 1.0) + drop * math.sin(math.pi * s)
                P = [(sx * math.sin(a + (math.pi - 0.06 - a) * s) * 0.66, y(s), -math.cos(a + (math.pi - 0.06 - a) * s) * 0.66) for s in (0, 0.2, 0.42, 0.65, 0.85, 1.0)]
                H.add(curve(P, 36, OFF + 0.03 + 0.014 * layer + 0.02 * (1 - abs(2 * t - 1))), rng.uniform(0.11, 0.14), 0.05, _outward, taper=0.25)


def _edge(H, rng, y0, y1):
    """얼굴 옆선을 매끈하게 감싸는 세로 결 (옆 결의 시작점을 덮음)."""
    for sx in (-1, 1):
        for k in range(6):
            a = math.radians(47 + 4 * k)
            e = y1 + 0.035 * (5 - k) + rng.uniform(-0.01, 0.01)
            P = [(sx * math.sin(a - 0.05) * 0.6, y0 + 0.12, -math.cos(a - 0.05) * 0.6), (sx * math.sin(a) * 0.66, y0 - 0.08, -math.cos(a) * 0.66),
                 (sx * math.sin(a + 0.02) * 0.68, (y0 + e) / 2, -math.cos(a + 0.02) * 0.68), (sx * math.sin(a + 0.12) * 0.67, e, -math.cos(a + 0.12) * 0.67)]
            H.add(curve(P, 28, OFF + 0.052 + 0.01 * (k % 2)), rng.uniform(0.1, 0.12), 0.05, _outward, taper=0.8)


# ------------------------------------------------------------------ 마루
SEA_TIE = np.array([0.0, 0.05, 0.87])                             # 끈 자리 (pk_cast 의 끈 메시도 이 값을 씀)
SEA_AX = [(0, 0.17, 0.8), (0, 0.05, 0.88), (0.01, -0.12, 0.97), (0.03, -0.38, 1.0), (0.05, -0.62, 0.96)]


def _fan(H, rng, tie, z0, off, n=31, wide=0.4):
    """정수리 뒤쪽에서 부채꼴로 내려와 끈 자리로 모이는 빈틈없는 겉머리."""
    for layer in range(2):
        for k in range(n):
            u = -1 + 2 * (k + 0.5 + 0.5 * layer) / n
            c = 1 - 0.5 * u * u                                 # 가장자리 가닥은 낮고 안쪽으로 (뒤통수 모서리가 뿔처럼 솟지 않게)
            P = [(0.7 * wide * u, 0.61, z0), (wide * u, 0.5 + 0.1 * c, 0.36 + 0.1 * c), (0.9 * wide * u, 0.5 + 0.5 * (tie[1] - 0.5), 0.58 + 0.06 * c),
                 (0.4 * wide * u, tie[1] + 0.12, tie[2] - 0.1), (0.07 * u, tie[1] + 0.01, tie[2])]
            H.add(curve(P, 34, lambda q: OFF + (off + 0.01 * layer) * _ss(q, 0.1, 0.5)), rng.uniform(0.12, 0.14), 0.055, _outward, taper=0.3)


def _back_fall(H, rng):
    """뒤통수: 정수리에서 목덜미까지 곧게 내려오는 매끈한 결 + 끈으로 묶어 아래로 늘어진 짧은 꽁지."""
    for layer in range(3):
        n = 30 - layer
        for k in range(n):
            u = -1 + 2 * (k + 0.5 + 0.5 * (layer % 2)) / n
            a = math.pi - math.radians(74) * u
            s, c = math.sin(a), -math.cos(a)
            o = 0.012 * layer
            y1 = -0.37 + 0.04 * layer + 0.02 * u * u + rng.uniform(-0.008, 0.008)
            P = [(s * 0.1, 0.62, 0.02 + 0.1 * abs(c)), (s * 0.42, 0.62, 0.05 + c * 0.38), (s * 0.63, 0.5, c * 0.63), (s * 0.67, 0.2, c * 0.67), (s * 0.67, -0.12, c * 0.67), (s * 0.655, y1, c * 0.655)]
            H.add(curve(P, 40, lambda q, o=o: OFF + 0.004 + (0.048 + o) * _ss(q, 0.12, 0.4)), rng.uniform(0.14, 0.165), 0.055, _outward, taper=0.45)
    _fan(H, rng, SEA_TIE, 0.3, 0.075)
    ax = curve(SEA_AX, 34, 0.0)
    GH._bundle(H, rng, ax, rad=0.15, wave=0.012, tip=0.78, r0=0.05)


def _sea(H, rng):
    H.cap(OFF * 0.8, front_line=0.34, back_low=-0.4, side_low=-0.06)
    d = np.array([0.0, 0.0, 1.0])
    tie = on_surface(d, OFF + 0.05)                             # 옆 결이 모이는 자리
    _back_gather(H, rng, tie)
    _side_sweep(H, rng, tie)
    _edge(H, rng, 0.45, -0.34)
    n0 = [len(q) for q in (H.V, H.N, H.U, H.F)]                 # 첫 판 꽁지: 앞머리 난수 순서만 지키려고 돌리고 모양은 버림
    GH._wrap(H, tie, d, r=0.12)
    GH._bundle(H, rng, curve([tie + d * 0.04, tie + np.array([0.02, 0.03, 0.2]), (0.07, -0.02, 1.02), (0.14, -0.13, 1.14), (0.21, -0.2, 1.22)], 34, 0.0), rad=0.12, wave=0.02, tip=0.7)
    for q, n in zip((H.V, H.N, H.U, H.F), n0):
        del q[n:]
    for sx in (-1, 1):                                          # 바람에 뒤로 날리는 옆머리: 관자놀이에서 귀 위를 지나 뒤·바깥으로 들림
        for layer in range(3):
            for k in range(9):
                a = math.radians(44 + 5.5 * k + 2 * layer)
                y0 = 0.5 - 0.02 * k
                y1 = 0.24 - 0.34 * k / 8 + 0.06 * layer + rng.uniform(-0.02, 0.02)
                o = 0.03 * layer
                L = math.radians(44 + 8 * layer)
                P = [(sx * math.sin(a - 0.12) * 0.46, 0.63, -math.cos(a - 0.12) * 0.46), (sx * math.sin(a) * (0.66 + o), y0 - 0.08, -math.cos(a) * (0.66 + o)),
                     (sx * math.sin(a + L * 0.4) * (0.7 + o), (y0 + y1) / 2 - 0.02, -math.cos(a + L * 0.4) * (0.7 + o)),
                     (sx * math.sin(a + L * 0.75) * (0.76 + o), y1, -math.cos(a + L * 0.75) * (0.76 + o)),
                     (sx * math.sin(a + L) * (0.88 + 1.6 * o), y1 + 0.05, -math.cos(a + L) * (0.88 + 1.6 * o))]
                H.add(curve(P, 28, OFF + 0.012), rng.uniform(0.13, 0.16), 0.055, _outward, taper=0.85)
    TW._part_cover(H, rng, 26, part_x=-0.14)
    TW._front_fill(H, rng, n=30, cut=0.335, width=0.13, side=0.45, length=0.68, spread=0.95)
    for k in range(20):                                         # 바람에 한쪽으로 쓸린 겉 앞머리: 가르마에서 +x 로, 끝이 층져 뾰족
        t = (k + 0.5) / 20
        x0 = -0.3 + 0.34 * t
        a = math.radians(-34 + 92 * t)
        b = a + math.radians(17)
        y1 = 0.37 + 0.05 * math.sin(2.2 * k) * (1 - 0.5 * t) - 0.06 * _ss(t, 0.75, 1.0)
        P = [(x0 * 0.7, 0.64, -0.12 + 0.1 * t), (x0 + 0.1 * t, 0.675, -0.36), (math.sin(a) * 0.62, 0.55, -math.cos(a) * 0.62), (math.sin(b) * 0.67, y1, -math.cos(b) * 0.67)]
        H.add(curve(P, 28, OFF + 0.03 + 0.012 * (k % 2)), rng.uniform(0.15, 0.18), 0.06, _outward, taper=0.88)
    _back_fall(H, np.random.default_rng(2801))                  # 맨 끝에 더해 앞모습은 첫 판과 똑같게


# ------------------------------------------------------------------ 할아버지 / 해적왕
def braid(H, rng, axis, R=0.085, r=0.095, turns=2.6, n=60):
    """세 다발을 엮은 굵은 땋은 머리 (다발마다 결이 보이게 가닥 여러 개)."""
    ax = curve(axis, n, 0.0)
    for k in range(3):
        core = []
        for i in range(n):
            s = i / (n - 1)
            t = ax[min(n - 1, i + 1)] - ax[max(0, i - 1)]
            t = t / np.linalg.norm(t)
            b = np.cross(t, [1.0, 0, 0])
            b /= np.linalg.norm(b)
            a = np.cross(b, t)
            ph = 2 * math.pi * (turns * s + k / 3)
            env = _ss(s, 0.0, 0.12) * (1 - 0.35 * s)
            core.append(ax[i] + a * math.sin(ph) * R * env + b * math.sin(2 * ph) * R * 0.55 * env)
        for j in range(7):
            q = 2 * math.pi * j / 7
            pts = []
            for i in range(n):
                s = i / (n - 1)
                t = core[min(n - 1, i + 1)] - core[max(0, i - 1)]
                t = t / np.linalg.norm(t)
                b = np.cross(t, [1.0, 0, 0])
                b /= max(1e-6, np.linalg.norm(b))
                a = np.cross(b, t)
                rr = r * (1 - 0.35 * s) * 0.62
                pts.append(core[i] + (a * math.cos(q + 1.2 * s) + b * math.sin(q + 1.2 * s)) * rr)
            H.add(pts, r * 0.95, r * 0.55, _away(core), taper=0.3)
    return ax


BRAID_AX = [(0, -0.5, -0.6), (0, -0.62, -0.72), (0, -0.8, -0.86), (0, -1.05, -0.92), (0, -1.3, -0.9)]


def _silver(H, rng, beard=True):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.4, side_low=-0.02)
    d = np.array([0.0, -0.18, 0.98])
    d /= np.linalg.norm(d)
    tie = on_surface(d, OFF + 0.05)
    _back_gather(H, rng, tie, front=0.7)
    for layer in range(3):                                      # 가운데 가르마에서 양옆으로 흘러 뒤로 묶이는 결 (이마가 부드러운 세모로 보임)
        n = 24
        for k in range(n):
            for sx in (-1, 1):
                t = (k + 0.33 * layer) / (n - 1)
                z = -0.5 + 0.98 * t
                f = 1 - _ss(t, 0.0, 0.45)                       # 앞쪽 가닥
                j = rng.uniform(-0.012, 0.012)
                P = [(sx * 0.015, 0.63, z), (sx * 0.24, 0.655 - 0.12 * f + j, z - 0.1 * f), (sx * (0.5 + 0.06 * (1 - f)), 0.47 - 0.11 * f + j, z * 0.82),
                     (sx * 0.68, 0.24 - 0.1 * f + 0.1 * t, z * 0.35 + 0.1), (sx * 0.5, 0.02 + 0.06 * t, 0.52), (sx * 0.12, -0.1, 0.7)]
                H.add(curve(P, 40, OFF + 0.012 + 0.012 * layer), rng.uniform(0.13, 0.16), 0.055, _outward, taper=0.3)
    _side_sweep(H, rng, tie, a0=58, low=-0.38)
    _edge(H, rng, 0.3, -0.36)
    GH._wrap(H, tie, d, r=0.13)
    axis = curve([tie + d * 0.04, tie + np.array([0, -0.02, 0.2]), (0.0, -0.4, 1.05), (0.02, -0.75, 1.1), (0.0, -1.1, 1.1), (0.02, -1.5, 1.08)], 50, 0.0)
    GH._bundle(H, rng, axis, rad=0.15, wave=0.03, tip=0.66)
    if beard:
        jaw_beard(H, rng)
        for k in range(26):                                     # 턱 아래로 모이는 수염 -> 땋은 자리
            a = math.radians(-46 + 92 * (k + 0.5) / 26)
            P = [(math.sin(a) * 0.64, -0.43 - 0.03 * (k % 2), -math.cos(a) * 0.64), (math.sin(a) * 0.5, -0.56, -0.5 - 0.17 * math.cos(a)),
                 (math.sin(a) * 0.24, -0.66, -0.78), (math.sin(a) * 0.1, -0.76, -0.86)]
            H.add(curve(P, 20, 0.02), rng.uniform(0.11, 0.14), 0.06, lambda q: (lambda w: w / np.linalg.norm(w))(q - np.array([0, -0.5, -0.2])), taper=0.45)
        ax = braid(H, rng, BRAID_AX)
        e = ax[-1]
        for j in range(14):                                     # 땋은 끝의 짧은 술
            q = 2 * math.pi * j / 14
            u = np.array([math.cos(q), 0, math.sin(q)])
            H.add(curve([e + u * 0.02 + [0, 0.05, 0], e + u * 0.075 + [0, -0.05, 0], e + u * 0.07 + [0, -0.13, 0], e + u * 0.02 + [0, -0.22, 0]], 12, 0.0), 0.075, 0.045,
                  lambda c, u=u: u, taper=0.8)
    _fan(H, np.random.default_rng(2802), tie, 0.1, 0.055, n=41, wide=0.53)   # 맨 끝에 더해 앞모습은 그대로


# ------------------------------------------------------------------ 쇠수염 선장
def _wire(H, rng, beard=True):
    H.cap(OFF * 0.8, front_line=0.4, back_low=-0.32, side_low=-0.1)
    CH._crop_sides(H, rng, 150, side=-0.12, back=-0.36, length=1.05)
    W._short(H, rng, 120, 0.45, gravity=3.2, front_len=0.2)
    if not beard:
        return
    jaw_beard(H, rng)
    for row in range(3):                                        # 뻣뻣하게 뻗은 굵은 가닥 다발 (가운데가 갈라져 양쪽으로)
        n = 15 - row
        for k in range(n):
            u = -1 + 2 * (k + 0.5) / n
            a = math.radians(84 * u)
            sg = 1 if u > 0 else -1
            y0 = -0.4 + 0.36 * _ss(abs(a), math.radians(28), math.radians(84)) - 0.07 * row
            root = np.array([math.sin(a) * 0.6, y0, -math.cos(a) * 0.6])
            au = abs(u)
            L = (0.74 - 0.3 * au - 0.09 * row) * (1 + 0.1 * math.sin(5 * k + row))
            dr = np.array([sg * (0.2 + 0.55 * au) + 0.02 * math.sin(7 * k), -0.9 + 0.4 * au, -0.66 * math.cos(a) - 0.34])
            dr /= np.linalg.norm(dr)
            for j in range(4):                                  # 한 다발 = 가닥 넷
                q = 2 * math.pi * j / 4 + 0.6 * k
                w = np.cross(dr, [0, 0, 1.0])
                w /= np.linalg.norm(w)
                v = np.cross(dr, w)
                e = (w * math.cos(q) + v * math.sin(q)) * 0.04
                P = [root + e * 0.7, root + e + dr * L * 0.35, root + e * 0.9 + dr * L * 0.7 + [sg * 0.015, 0, 0], root + e * 0.15 + dr * L]
                H.add(curve(P, 14, lambda s: 0.02 + 0.03 * s), 0.1, 0.075, lambda c, e=e: e / np.linalg.norm(e), taper=0.92)
    for sg in (-1, 1):                                          # 옆으로 뻗친 콧수염 (입은 가리지 않음)
        for k in range(7):
            y0 = -0.12 - 0.012 * k
            a0 = math.radians(10 + 1.5 * k)
            tip = np.array([sg * (0.72 - 0.05 * k), -0.04 - 0.055 * k, -0.6 - 0.015 * k])
            P = [(sg * math.sin(a0) * 0.66, y0, -math.cos(a0) * 0.66), (sg * 0.33, y0 - 0.025, -0.64), (sg * 0.52, (y0 + tip[1]) / 2 - 0.01, -0.62), tip]
            H.add(curve(P, 16, lambda s: 0.045 + 0.03 * s), 0.075, 0.06, _outward, taper=0.9)


# ------------------------------------------------------------------ 다녀온 해적: 젖은 머리
def _wet(H, rng):
    H.cap(OFF * 0.8, front_line=0.34, back_low=-0.4, side_low=-0.2)
    for layer in range(2):
        n = 34 - 2 * layer
        for k in range(n):                                      # 둘레: 정수리에서 곧게 처진 굵은 덩어리, 끝이 뾰족
            a = math.radians(46) + math.radians(268) * (k + 0.5 + 0.5 * layer) / n
            aa = min(a, 2 * math.pi - a)
            clump = math.floor((k + layer) / 3)
            y1 = -0.34 + 0.07 * math.sin(2.4 * clump) + 0.08 * layer - 0.03 * _ss(aa, 2.2, 2.9)
            am = math.radians(46) + math.radians(268) * (3 * clump - layer + 1.5 + 0.5 * layer) / n     # 덩어리 가운데로 모임
            s, c = math.sin(a), -math.cos(a)
            s1, c1 = math.sin(0.35 * a + 0.65 * am), -math.cos(0.35 * a + 0.65 * am)
            o = 0.022 * layer
            P = [(s * 0.08, 0.61, max(-0.3, min(0.3, c * 0.35))), (s * 0.5, 0.6, c * 0.5), (s * (0.64 + o), 0.34, c * (0.64 + o)), (s * (0.65 + o), 0.0, c * (0.65 + o)),
                 (s1 * (0.66 + o), y1, c1 * (0.66 + o))]
            H.add(curve(P, 32, OFF + 0.004 + 0.012 * layer), rng.uniform(0.14, 0.17), 0.05, _outward, taper=0.85)
    TW._part_cover(H, rng, 24, part_x=0.0)
    for k in range(27):                                         # 이마에 붙은 앞머리 덩어리 (눈썹 위에서 뾰족하게 멈춤)
        u = -1 + 2 * (k + 0.5) / 27
        cl = -1 + 2 * (math.floor(k / 3) * 3 + 1.5) / 27
        a, b = math.radians(50 * u), math.radians(50 * (0.3 * u + 0.7 * cl))
        y1 = 0.325 + 0.03 * math.sin(2.1 * math.floor(k / 3))
        P = [(math.sin(a) * 0.25, 0.63, -0.18), (math.sin(a) * 0.52, 0.6, -math.cos(a) * 0.52), (math.sin(a) * 0.63, 0.47, -math.cos(a) * 0.63), (math.sin(b) * 0.65, y1, -math.cos(b) * 0.65)]
        H.add(curve(P, 24, OFF + 0.016 + 0.01 * (k % 2)), rng.uniform(0.13, 0.15), 0.05, _outward, taper=0.85)


def hair(style, seed=1):
    if style not in STYLES:
        return GH.hair(style, seed)
    H = Hair(seed)
    if style == "sea_tail":
        _sea(H, H.rng)
    elif style.startswith("silver_braid"):
        _silver(H, H.rng, not style.endswith("0"))
    elif style.startswith("wire_beard"):
        _wire(H, H.rng, not style.endswith("0"))
    else:
        _wet(H, H.rng)
    return H.mesh()
