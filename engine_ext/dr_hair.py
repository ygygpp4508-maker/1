# -*- coding: utf-8 -*-
"""23편 헤어 (문이 뒤섞인 날). cl_hair/hp_hair 머릿결 방식 위에 새 스타일만 더함. 예전 스타일은 건드리지 않음.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 어깨(몸통 윗면)는 y -0.5.

- bed_hair (지오, 주인공): 까치집. 결대로 누운 밑머리 + 여러 방향으로 부드럽게 휘어 뻗친 도톰한 가닥 + 이마를 살짝 덮는 앞머리.
- bob_inward (유나): 턱선에서 안으로 말린 단발 + 채운 앞머리.  bob_side (앵커): 같은 단발에 옆으로 넘긴 앞머리.
- wave_long (문지기): 물결 긴 머리 + 채운 앞머리. 머리에는 목 위까지만 붙고(hair), 등 뒤로 늘어진 부분은
  몸통에 붙임(back_fall). 고개를 돌리거나 젖혀도 긴 머리가 등을 파고들지 않음.
- dad_beard (아빠): 짧은 머리 + 구레나룻에서 턱으로 이어지는 짧은 수염.
- soft_bun (할머니): 부드럽게 빗어 올려 정수리 뒤에 둥글게 만 머리.  bun_fringe (앞치마 여자): 여기에 채운 앞머리.
"""
import math

import numpy as np

import cl_hair as CH
import hp_hair as HP
import tw_hair as TW
import wz_hair as W
from cl_hair import curve, _ss
from ng_hair import Hair, on_surface, simulate, _outward

OFF = W.OFF
STYLES = ("bed_hair", "bob_inward", "bob_side", "wave_long", "dad_beard", "dad_short", "soft_bun", "bun_fringe")


# ------------------------------------------------------------------ 지오: 까치집
def _tuft(H, rng, az, el, lean, lift, L, r=0.1, n=7):
    """도톰한 가닥 하나: 머리 면 (az 0=앞, 90=+x; el 위쪽 각)에서 lean(도) 쪽으로 누웠다가 둥글게 들려 끝이 한 점으로 모임.
    lean 0 = 아래로, 90 = +az 쪽, 180 = 위로. lift: 끝이 면에서 뜨는 높이."""
    a, e = math.radians(az), math.radians(el)
    d = np.array([math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)])
    root = on_surface(d, OFF - 0.01)
    east = np.array([math.cos(a), 0.0, math.sin(a)])
    down = np.cross(d, east)
    if down[1] > 0:
        down = -down
    t = math.cos(math.radians(lean)) * down + math.sin(math.radians(lean)) * east
    side = np.cross(d, t)
    bend = rng.choice((-1, 1)) * rng.uniform(0.2, 0.42) * L      # 한쪽으로 부드럽게 휨
    drop = np.array([0.0, -0.09 * L / 0.4, 0.0])                 # 끝이 제 무게로 살짝 처짐
    ax = [root - t * 0.1 - d * 0.03, root + t * L * 0.28 + d * (0.05 + lift * 0.25), root + t * L * 0.58 + d * (0.05 + lift * 0.75) + side * bend * 0.3,
          root + t * L * 0.84 + d * (0.03 + lift) + side * bend * 0.75 + drop * 0.4, root + t * L * 1.02 + d * lift * 1.02 + side * bend * 1.35 + drop]
    ring = [(math.cos(2 * math.pi * k / n), math.sin(2 * math.pi * k / n)) for k in range(n)] + [(0.45, 0.6), (-0.45, 0.6), (0.0, 0.9)]
    for cx, cy in ring:                                          # 겉 가닥 + 가운데를 메우는 가닥 (잎처럼 벌어지지 않게)
        c = [p + side * r * 0.85 * cx * s + d * r * 0.55 * cy * s for p, s in zip(ax, (1.15, 1.1, 0.85, 0.5, 0.1))]
        c[-1] = c[-1] - t * rng.uniform(0.0, 0.1) * L
        H.add(curve(c, 28, 0.012), rng.uniform(0.12, 0.145), 0.075, lambda q, d=d, side=side, s0=cx: d + side * 0.45 * s0, taper=0.72)


def _bed(H, rng):
    H.cap(OFF * 0.8, front_line=0.34, back_low=-0.36, side_low=-0.04)
    CH._crop_sides(H, rng, 130, side=-0.04, back=-0.36, length=1.0)
    W._short(H, rng, 130, 0.72, gravity=2.6, front_len=0.5, up=0.1)
    TW._part_cover(H, rng, 22, part_x=0.06)
    TW._front_fill(H, rng, n=22, cut=0.32, width=0.13, side=0.25, length=0.62, spread=0.86)
    # (방위, 위각, 눕는 쪽, 뜨는 높이, 길이, 굵기): 자다 눌린 왼뒤는 납작하고, 정수리와 오른쪽이 크게 뻗침
    for q in ((150, 72, 150, 0.36, 0.46, 0.125), (48, 64, 100, 0.27, 0.48, 0.125), (-50, 62, -70, 0.2, 0.5, 0.12), (-140, 66, -80, 0.24, 0.5, 0.12),
              (5, 60, 70, 0.16, 0.44, 0.115), (85, 52, 40, 0.3, 0.42, 0.12), (100, 30, 100, 0.27, 0.42, 0.115), (70, 26, 30, 0.2, 0.38, 0.105),
              (125, 44, 70, 0.3, 0.44, 0.12), (-80, 46, -60, 0.27, 0.42, 0.115), (-100, 22, -110, 0.24, 0.4, 0.11), (-68, 24, -20, 0.17, 0.36, 0.1),
              (165, 40, 30, 0.24, 0.44, 0.12), (-165, 34, -40, 0.22, 0.44, 0.115), (180, 10, 60, 0.2, 0.4, 0.11), (145, 8, 50, 0.22, 0.38, 0.11),
              (-140, 4, -60, 0.2, 0.38, 0.105), (112, 2, 60, 0.19, 0.34, 0.1), (-112, 0, -50, 0.18, 0.32, 0.1),
              (-15, 48, -50, 0.14, 0.42, 0.1), (22, 46, 25, 0.13, 0.4, 0.1), (45, 44, 40, 0.18, 0.4, 0.1), (-42, 44, -30, 0.16, 0.4, 0.1)):
        _tuft(H, rng, *q)


# ------------------------------------------------------------------ 유나·앵커: 안으로 말린 단발
def _bob(H, rng, side_front=False):
    px = 0.2 if side_front else 0.03
    H.cap(OFF * 0.8, front_line=0.28, back_low=-0.38, side_low=-0.2)
    a0 = 46 if side_front else 43
    for layer in range(3):
        n = 34
        for k in range(n):
            for sx in (-1, 1):
                a = math.radians(a0 + (181 - a0) * (k + 0.5 + 0.33 * layer) / n)
                j = rng.uniform(-0.012, 0.012)
                s, c = sx * math.sin(a), -math.cos(a)
                o = 0.035 * layer                                # 바깥 겹일수록 부풂
                y1 = -0.4 + 0.03 * layer + j + 0.075 * _ss(a, 1.2, 1.9)     # 뒤는 살짝 짧게 (고개를 젖혀도 어깨에 안 닿음)
                # 뿌리: 앞·옆은 가르마, 뒤는 가마에서
                z0 = max(-0.42, min(0.32, c * 0.42))
                P = [(px * (1 - 0.4 * _ss(a, 1.6, 3.0)) + s * 0.05, 0.6, z0), (s * 0.4 + px * 0.4, 0.62 + o * 0.6, c * 0.42 + 0.02),
                     (s * (0.64 + o), 0.36, c * (0.64 + o)), (s * (0.72 + o), 0.02 + j, c * (0.71 + o)),
                     (s * (0.755 + o), -0.2 + j, c * (0.745 + o)), (s * (0.725 + o), -0.35 + j, c * (0.715 + o)),
                     (s * (0.63 + o), y1, c * (0.63 + o))]
                H.add(curve(P, 34, OFF + 0.006 + 0.01 * layer), rng.uniform(0.125, 0.155), 0.055, _outward, taper=0.4)
    TW._part_cover(H, rng, 26, part_x=px)
    if side_front:
        TW._front_fill(H, rng, n=26, cut=0.3, width=0.14, side=-0.8, length=0.75, spread=0.9)
    else:
        TW._front_fill(H, rng, n=32, cut=0.29, width=0.13, length=0.7, spread=0.96)
    for sx in (-1, 1):                                           # 앞머리와 옆머리 사이 (관자놀이) 메움
        for k in range(6):
            a = math.radians(38 + 4 * k)
            s, c = sx * math.sin(a), -math.cos(a)
            y1 = 0.12 - 0.1 * k + rng.uniform(-0.02, 0.02)
            P = [(s * 0.45, 0.62, c * 0.45), (s * 0.66, 0.38, c * 0.66), (s * 0.7, (0.38 + y1) / 2, c * 0.69), (s * 0.7, y1, c * 0.69)]
            H.add(curve(P, 20, OFF + 0.012), 0.12, 0.05, _outward, taper=0.65)


# ------------------------------------------------------------------ 문지기: 물결 긴 머리
def _wave_head(H, rng):
    """머리에 붙는 부분: 정수리에서 목 바로 위까지 (어깨 -0.5 에 닿지 않음)."""
    H.cap(OFF * 0.8, front_line=0.28, back_low=-0.36, side_low=-0.18)
    for layer in range(3):
        n = 34
        for k in range(n):
            for sx in (-1, 1):
                a = math.radians(43 + 138 * (k + 0.5 + 0.33 * layer) / n)
                s, c = sx * math.sin(a), -math.cos(a)
                o = 0.03 * layer
                ph = 5.0 * a + layer
                bk = _ss(a, 2.4, 2.9)                            # 뒤로 갈수록 아래가 뒤로 흘러 등 쪽 머리로 이어짐
                w = lambda y, amp: amp * math.sin(9 * y + ph)
                P = [(s * 0.05, 0.6, max(-0.42, min(0.3, c * 0.42))), (s * 0.42, 0.62 + 0.5 * o, c * 0.42 + 0.02), (s * (0.64 + o), 0.36, c * (0.64 + o)),
                     (s * (0.7 + o) + w(0.05, 0.02), 0.05, c * (0.69 + o)), (s * (0.72 + o) + w(-0.2, 0.03), -0.2, c * (0.71 + o + 0.04 * bk)),
                     (s * (0.7 + o - 0.03 * bk) + w(-0.4, 0.03), -0.3 + 0.055 * _ss(a, 1.2, 1.9) - 0.05 * bk + 0.02 * layer + rng.uniform(-0.02, 0.02), c * (0.7 + o + 0.09 * bk))]
                H.add(curve(P, 32, OFF + 0.006 + 0.01 * layer), rng.uniform(0.125, 0.155), 0.055, _outward, taper=0.45 + 0.4 * _ss(a, 1.8, 2.4))
    TW._part_cover(H, rng, 26, part_x=0.0)
    TW._front_fill(H, rng, n=32, cut=0.29, width=0.13, length=0.7, spread=0.96)
    for sx in (-1, 1):
        for k in range(6):
            a = math.radians(38 + 4 * k)
            s, c = sx * math.sin(a), -math.cos(a)
            y1 = 0.05 - 0.065 * k
            P = [(s * 0.45, 0.62, c * 0.45), (s * 0.66, 0.38, c * 0.66), (s * 0.7 + 0.02, (0.38 + y1) / 2, c * 0.69), (s * 0.7 - 0.01, y1, c * 0.69)]
            H.add(curve(P, 20, OFF + 0.012), 0.12, 0.05, _outward, taper=0.65)


def back_fall(seed=1, y_end=-2.88):
    """등 뒤로 늘어진 물결 머리. 몸통 좌표(= 머리 좌표 y + 1.5)로 돌려줌. 뿌리는 뒷머리 속에 묻힘.
    안쪽 겹도 몸통 뒷면(0.5)과 망토(0.69)에서 떨어지고, 아래로 갈수록 뒤로 물러나 다리 흔들림을 피함."""
    H = Hair(seed + 77)
    rng = H.rng
    for layer in range(3):
        n = 30 - 2 * layer
        for k in range(n):
            u = -1 + 2 * (k + 0.5) / n
            ph = 1.1 * math.floor(k / 3) + 0.8 * layer            # 서너 가닥씩 같은 물결 (굵은 웨이브 덩어리)
            z0 = 0.9 + 0.075 * layer
            ye = y_end + 0.12 * layer + 0.4 * abs(u) ** 2.2 + rng.uniform(-0.06, 0.06)
            w0 = 0.6 + 0.02 * layer
            pts = []
            for i in range(46):
                s = i / 45
                y = -0.08 + (ye + 0.08) * s
                t = _ss(-y, 0.08, 0.62 - 0.2 * abs(u))            # 0 뒷머리 속 -> 1 등 뒤 (가장자리는 더 일찍 뒤로 넘어감)
                th = u * math.radians(72)
                r = 0.6 + 0.05 * layer
                z = r * math.cos(th) * (1 - t) + z0 * t - 0.07 * u * u * t + 0.2 * _ss(-y, 1.3, 3.0)
                x = r * math.sin(th) * (1 - t) + u * (w0 + 0.12 * _ss(-y, 0.4, 1.4) - 0.2 * _ss(-y, 2.1, 3.1)) * t
                a = 0.075 * _ss(-y, 0.3, 1.0) * (1 - 0.6 * s ** 4)
                x += a * math.sin(5.2 * y + ph)
                z += 0.4 * a * (1 + math.cos(5.2 * y + ph))
                pts.append(np.array([x, y + 1.5, z]))
            H.add(pts, rng.uniform(0.14, 0.17), 0.065, lambda q, u=u: np.array([0.45 * u, 0.0, 1.0]), taper=0.86)   # 끝이 뭉툭한 점으로 보이지 않게 뾰족하게
    return H.mesh()


# ------------------------------------------------------------------ 아빠: 짧은 머리 + 턱수염
def _beard(H, rng):
    """머리 면을 따라 아래로 눕는 짧고 도톰한 털. 구레나룻 -> 턱선 -> 턱 끝. 입(y -0.4 위)은 비움."""
    def top(a):                                                 # 방향별 수염 윗선
        return -0.405 + 0.425 * _ss(a, math.radians(24), math.radians(84))
    for row in range(5):
        n = 46
        for k in range(n):
            az = math.radians(-100 + 200 * (k + 0.5 * (row % 2) + 0.25) / n)
            y0 = top(abs(az)) - 0.075 * row + rng.uniform(-0.01, 0.01)
            if y0 < -0.55:
                continue
            c = []
            for i in range(9):
                y = max(-0.6, y0 - 0.14 * i / 8)
                r = 0.6 if y > -0.36 else 0.36 + math.sqrt(max(0.0, 0.0576 - (y + 0.36) ** 2))
                c.append((math.sin(az) * (r + 0.03), y, -math.cos(az) * (r + 0.03)))
            H.add(curve(c, 9, lambda s, row=row: 0.016 + 0.02 * s + 0.003 * row), rng.uniform(0.09, 0.11), 0.04, _outward, taper=0.5)


def _dad(H, rng, beard=True):
    H.cap(OFF * 0.8, front_line=0.42, back_low=-0.26, side_low=0.0)
    CH._crop_sides(H, rng, 130, side=0.05, back=-0.26)
    W._short(H, rng, 140, 0.4, side_part=0.22, gravity=3.2, front_len=0.4)
    TW._part_cover(H, rng, 22, part_x=0.22)
    TW._front_fill(H, rng, n=26, cut=0.4, width=0.14, side=-0.6, length=0.5, spread=0.95)   # 이마선을 채운 짧은 앞머리
    if beard:
        _beard(H, rng)


# ------------------------------------------------------------------ 할머니: 올림머리
def _soft_bun(H, rng):
    H.cap(OFF * 0.8, front_line=0.38, back_low=-0.4, side_low=-0.04)
    d = np.array([0.0, 0.86, 0.42])
    d /= np.linalg.norm(d)
    tie = on_surface(d, OFF + 0.03)
    dirs = []
    for k in range(150):                                        # 이마선·관자놀이에서 살짝 부풀려 올림
        az = 2 * math.pi * k / 150
        rr = (0.35, 0.6, 0.85)[k % 3]
        dirs.append((math.sin(az) * rr, 0.72, -math.cos(az) * rr))
    for k in range(200):
        az = math.radians(48 + 132 * ((k // 2) % 50) / 49) * (1 if k % 2 else -1)
        yy = (-0.42, -0.2, 0.05, 0.32)[(k // 2) % 4] + rng.uniform(-0.05, 0.05)
        if abs(az) < math.radians(75):
            yy = max(yy, 0.0 if abs(az) > math.radians(60) else 0.25)
        dirs.append((math.sin(az) * 0.9, yy, -math.cos(az) * 0.9))
    HP._gather_to(H, rng, dirs, [tie], width=(0.15, 0.2))
    TW._part_cover(H, rng, 20, part_x=0.0)
    HP._wound_bun(H, rng, tie + d * 0.17, d, R=0.29)


def hair(style, seed=1):
    if style not in STYLES:
        return CH.hair(style, seed)
    H = Hair(seed)
    rng = H.rng
    if style == "bed_hair":
        _bed(H, rng)
    elif style in ("bob_inward", "bob_side"):
        _bob(H, rng, side_front=style == "bob_side")
    elif style == "wave_long":
        _wave_head(H, rng)
    elif style in ("dad_beard", "dad_short"):                    # dad_short: 수염 뺀 것 (파고듦 검사용)
        _dad(H, rng, beard=style == "dad_beard")
    else:
        _soft_bun(H, rng)
        if style == "bun_fringe":
            TW._front_fill(H, rng, n=30, cut=0.3, width=0.13, length=0.68, spread=0.94)
    return H.mesh()
