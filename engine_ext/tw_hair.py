# -*- coding: utf-8 -*-
"""19편 헤어 (코르소 요청).

- "15편 남자 주인공(gm_haru, curly_short) 헤어가 가장 잘 만들었다. 그대로 쓰진 말고, 그 머리도 포함해서 다양하게."
  -> curly_short 의 촘촘한 덩어리 머릿결을 기준으로 새 남자 스타일: curly_tousle(시우), curly_crop, wavy_sweep.
- "여자 헤어는 최근 것 다 별로. 몸 앞으로 머리 빼는 건 좋은데 앞쪽 머리가 너무 비어 있다."
  -> *_v2 여자 스타일: 어깨 앞으로 내린 다발은 유지하고, 앞머리(뱅)·관자놀이 옆머리·가르마 주변을 촘촘히 채움,
     cap 을 이마 앞까지 덮고 가닥 수를 늘림. long_front_v2(생머리), wavy_front_v2(웨이브), side_front_v2(옆으로 쓸어 넘긴 앞머리),
     braid_front_v2(앞으로 내린 땋은 머리 하나 + 채운 앞머리).
예전 스타일(wz_hair.STYLES)은 건드리지 않음 (앞편 다시 렌더할 때 바뀌지 않게). 머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y.
"""
import math

import numpy as np

import wz_hair as W
from ng_hair import Hair, on_surface, simulate, _outward

OFF = W.OFF
STYLES = ("straight_fringe", "curly_tousle", "curly_crop", "wavy_sweep", "undercut_v2", "long_front_v2", "wavy_front_v2", "side_front_v2",
          "braid_front_v2")

FRONT_Z = -0.7          # 몸 앞으로 내린 머리가 지나가는 깊이 (몸통 앞면 -0.5 에서 0.2 앞, 고개를 돌려도 가슴에 덜 묻힘)


def _curly_layer(H, rng, n, L, curl, up, gravity, ring=(0.22, 0.38, 0.55), off_add=0.0, width=(0.13, 0.2),
                 front_cut=None, freq=30):
    """curly_short(15편) 방식 가닥: 가마에서 퍼지며 나선으로 말림. front_cut: 앞쪽 가닥은 그 높이 아래로 안 내려옴(눈 가림 방지)."""
    whorl = on_surface(np.array((0.05, 0.62, 0.3)), OFF)
    for k in range(n):
        az = 2 * math.pi * k / n + rng.uniform(-0.06, 0.06)
        rr = rng.choice(ring)
        d = np.array([math.sin(az) * rr, 1.0, -math.cos(az) * rr + 0.18])
        root = on_surface(d, OFF)
        fl = root - whorl
        fl[1] = -0.2 + up
        Ls = L * rng.uniform(0.85, 1.1) * (1.12 if root[2] > 0 else 1.0)
        front = -root[2] > 0.2
        if front:
            Ls *= 0.85
            fl = np.array([fl[0] * 0.5, -0.25, -1.0])
        pts = simulate(root, fl, Ls, OFF + off_add + rng.uniform(0.0, 0.025), steps=28, gravity=gravity, drag=0.7)
        ph = rng.uniform(0, 6.28)
        for i, p in enumerate(pts):
            s = i / len(pts)
            p += np.array([math.sin(s * freq + ph), 0.3 * math.cos(s * freq + ph), math.cos(s * freq + ph)]) * curl * min(1, s * 4)
        if front and front_cut is not None:
            c = front_cut + rng.uniform(-0.02, 0.02)
            pts = [p for p in pts if p[1] > c or -p[2] < 0.4] or pts[:2]
        if len(pts) >= 3:
            H.add(pts, rng.uniform(*width), 0.06, _outward, taper=0.6)


def _front_fill(H, rng, n=26, cut=0.3, width=0.13, side=0.0, length=0.66, spread=0.82):
    """촘촘한 앞머리: 이마 위 넓은 띠(정수리 앞 ~ 관자놀이)에서 두 줄로 내려와 눈썹 위에서 멈춤."""
    for row, (yy, zz) in enumerate(((1.0, -0.36), (0.9, -0.5))):
        m = n if row == 0 else n - 6
        for k in range(m):
            u = (k + 0.5) / m - 0.5
            root = on_surface(np.array([u * spread, yy, zz]), OFF + 0.004 * row)
            fl = np.array([u * 0.45 + side * 0.55, -0.25, -1.0])
            pts = simulate(root, fl, length * rng.uniform(0.92, 1.06), OFF + 0.012 + 0.012 * row, steps=26,
                           gravity=3.2, drag=0.7)
            c = cut + rng.uniform(-0.02, 0.02) + 0.03 * math.sin(k * 2.3) - side * u * 0.14 + 0.03 * abs(u) * 2
            pts = [p for p in pts if p[1] > c or -p[2] < 0.4] or pts[:2]
            if len(pts) >= 3:
                H.add(pts, width * rng.uniform(0.9, 1.12), 0.06, _outward, taper=0.75)


def _part_cover(H, rng, n=24, part_x=0.04):
    """가르마 주변 채움: 가르마 선 바로 옆에서 시작해 양옆·뒤로 눕는 짧은 가닥 (두피가 비어 보이지 않게)."""
    for k in range(n):
        side = 1 if k % 2 else -1
        t = (k // 2) / (n // 2)                                    # 앞 -> 뒤
        z = -0.45 + 0.95 * t
        root = on_surface(np.array([part_x + side * 0.05, 1.0, z]), OFF + 0.006)
        fl = np.array([side * 1.0, -0.35, 0.15 + 0.3 * t])
        pts = simulate(root, fl, 0.55 + 0.2 * t, OFF + 0.01, steps=22, gravity=2.6, drag=0.75)
        H.add(pts, rng.uniform(0.15, 0.2), 0.055, _outward, taper=0.5)


def _temple(H, rng, n=7, L=1.0, wave=0.0):
    """관자놀이 옆머리: 얼굴 옆을 감싸며 턱 아래까지 (휑한 옆얼굴 방지). 앞으로 내린 다발과 이어짐."""
    for sx in (-1, 1):
        for k in range(n):
            a = math.radians(36 + 34 * k / max(1, n - 1))
            root = on_surface(np.array([sx * math.sin(a) * 0.5, 0.8, -math.cos(a) * 0.5]), OFF + 0.008)
            fl = np.array([sx * 0.35, -1.0, -0.25])
            pts = simulate(root, fl, L * rng.uniform(0.9, 1.05), OFF + 0.015 + 0.01 * (k % 2), steps=30, gravity=3.0,
                           drag=0.75)
            ph = rng.uniform(0, 6.28)
            for i, p in enumerate(pts):
                s = i / len(pts)
                if wave:
                    p += np.array([math.sin(s * 12 + ph) * wave * s, 0, 0])
            H.add(pts, rng.uniform(0.12, 0.16), 0.055, _outward, taper=0.7)


def _front_drape(H, rng, n=12, L=2.4, wave=0.0, spread=(0.3, 0.62), sides=(-1, 1)):
    """몸 앞으로 내린 다발 (양쪽): 귀 앞·옆머리에서 내려와 어깨 앞을 지나 가슴까지. 아래로 갈수록 FRONT_Z 깊이로 모임."""
    for sx in sides:
        for k in range(n):
            a = math.radians(rng.uniform(60, 100))
            root = on_surface(np.array([sx * math.sin(a) * 0.45, 0.75, -math.cos(a) * 0.45]), OFF + rng.uniform(0.0, 0.02))
            pts = simulate(root, np.array([sx * 0.4, -1.0, -0.15]), 0.9, OFF + 0.02 + rng.uniform(0, 0.02), steps=20,
                           gravity=3.0, drag=0.8)
            p0 = pts[-1].copy()
            tx = sx * rng.uniform(*spread)
            tz = FRONT_Z - rng.uniform(0.0, 0.08)
            ph = rng.uniform(0, 6.28)
            more = []
            m = 30
            for i in range(1, m + 1):
                s = i / m
                y = p0[1] - (L - 0.9) * s
                e = min(1.0, s * 2.2)
                e = e * e * (3 - 2 * e)
                x = p0[0] * (1 - e) + tx * e
                z = p0[2] * (1 - e) + tz * e
                if wave:
                    x += math.sin(s * 9 + ph) * wave * min(1, s * 3)
                    z -= abs(math.cos(s * 9 + ph)) * wave * 0.5 * min(1, s * 3)
                more.append(np.array([x, y, z]))
            pts = list(pts) + more
            H.add(pts, rng.uniform(0.15, 0.2), 0.06, lambda c, sx=sx: _drape_n(c, sx), taper=0.6)


def _drape_n(c, sx):
    if c[1] < -0.45:
        v = np.array([sx * 0.25, 0.0, -1.0])
        return v / np.linalg.norm(v)
    return _outward(c)


def _cut_y(az):
    """가지런한 끝선: 앞(이마) 0.27, 옆(귀 덮고 볼 위) -0.24, 뒤(목덜미) -0.46. 사이는 부드럽게."""
    a = abs((az + math.pi) % (2 * math.pi) - math.pi)
    def ss(x, e0, e1):
        u = min(1, max(0, (x - e0) / (e1 - e0)))
        return u * u * (3 - 2 * u)
    y = 0.27 + (-0.24 - 0.27) * ss(a, math.radians(40), math.radians(75))
    return y + (-0.46 + 0.24) * ss(a, math.radians(100), math.radians(160))


def _straight(H, rng, n):
    """곧은 결: 정수리 가마에서 사방으로 내려오는 가닥을 중력으로 곧게 떨어뜨리고, 방향별 끝선에서 똑같이 자름."""
    whorl = on_surface(np.array((0.04, 0.62, 0.25)), OFF)
    for k in range(n):
        az = 2 * math.pi * k / n + rng.uniform(-0.04, 0.04)
        rr = (0.12, 0.28, 0.45, 0.62)[k % 4]
        root = on_surface(np.array([math.sin(az) * rr, 1.0, -math.cos(az) * rr + 0.15]), OFF)
        fl = root - whorl
        fl[1] = -0.3
        pts = simulate(root, fl, 1.4, OFF + 0.006 + 0.022 * ((k * 7) % 5) / 4, steps=40, gravity=4.0, drag=0.65)
        jit = rng.uniform(-0.012, 0.012)
        out = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):                  # 끝선은 그 점이 있는 방향 기준 (얼굴 앞으로 넘어온 가닥도 눈 위에서 멈춤)
            cb = _cut_y(math.atan2(b[0], -b[2])) + jit
            if b[1] >= cb:
                out.append(b)
                continue
            ca = _cut_y(math.atan2(a[0], -a[2])) + jit
            if a[1] > ca:
                t = (a[1] - ca) / max(1e-6, (a[1] - ca) - (b[1] - cb))
                out.append(a + (b - a) * t)
            break
        if len(out) >= 3:
            H.add(out, rng.uniform(0.15, 0.2), 0.06, _outward, taper=0.2)


def _back_fall(H, rng, n, L, part_x=0.04, wave=0.0):
    """뒤·옆으로 흘러내리는 긴 머리 (wz _loose 와 같지만 앞쪽 뿌리는 앞머리·옆머리가 맡음)."""
    W._loose(H, rng, n, L, part_x=part_x, wave=wave, skip_front=True)


def hair(style, seed=1):
    if style not in STYLES:
        return W.hair(style, seed)
    H = Hair(seed)
    rng = H.rng
    if style == "straight_fringe":                      # 시우(코르소: 일자로): 곧게 떨어지는 머리, 끝을 가지런히 자름
        H.cap(OFF * 0.8, front_line=0.3, back_low=-0.44, side_low=-0.22)
        _straight(H, rng, 190)
        _front_fill(H, rng, n=26, cut=0.27, width=0.14, length=0.7)
    elif style == "curly_tousle":                         # 시우: curly_short 보다 길고 풍성한 곱슬, 이마를 덮는 곱슬 앞머리
        H.cap(OFF * 0.8, front_line=0.34, back_low=-0.36, side_low=-0.12)
        _curly_layer(H, rng, 170, 0.72, curl=0.04, up=0.1, gravity=2.2, ring=(0.3, 0.45, 0.6, 0.75, 0.9), front_cut=0.3)
        _curly_layer(H, rng, 60, 0.5, curl=0.045, up=0.0, gravity=2.4, ring=(0.18, 0.34), off_add=0.035, front_cut=0.36,
                     freq=26)
        _front_fill(H, rng, n=14, cut=0.3, width=0.15, length=0.55, spread=0.7)
    elif style == "curly_crop":                         # 짧게 친 곱슬 (curly_short 보다 짧고 옆이 깔끔)
        H.cap(OFF * 0.8, front_line=0.4, back_low=-0.22, side_low=-0.02)
        _curly_layer(H, rng, 140, 0.45, curl=0.032, up=0.05, gravity=2.4, ring=(0.3, 0.45, 0.6, 0.75), front_cut=0.4)
    elif style == "wavy_sweep":                         # 한쪽으로 쓸어 넘긴 웨이브 (곱슬 덩어리감 + 옆가르마)
        H.cap(OFF * 0.8, front_line=0.38, back_low=-0.26, side_low=-0.05)
        W._short(H, rng, 120, 0.7, gravity=2.2, side_part=-0.25, front_len=0.62, curl=0.03)
        _curly_layer(H, rng, 50, 0.45, curl=0.035, up=0.0, gravity=2.4, ring=(0.15, 0.3, 0.6), off_add=0.03, front_cut=0.36)
    elif style == "undercut_v2":                        # 옆을 짧게 민 언더컷: 윗머리를 뒤로 넘긴 굵은 결 (잔가닥이 뻗치지 않게)
        H.cap(OFF * 0.8, front_line=0.42, back_low=0.0, side_low=0.25)
        W._short(H, rng, 110, 0.55, back_comb=True, up=0.15, gravity=2.4)
        _curly_layer(H, rng, 30, 0.35, curl=0.02, up=0.0, gravity=2.4, ring=(0.15, 0.3), off_add=0.03, front_cut=0.42)
    else:                                               # 여자 v2: 앞쪽을 채운 긴 머리
        H.cap(OFF * 0.8, front_line=0.26, back_low=-0.45, side_low=-0.05)
        wave = 0.045 if style == "wavy_front_v2" else 0.012
        part = 0.2 if style == "side_front_v2" else 0.04
        _back_fall(H, rng, 150, 2.1, part_x=part, wave=wave)
        _part_cover(H, rng, 26, part_x=part)
        if style == "side_front_v2":
            _front_fill(H, rng, n=22, cut=0.28, width=0.14, side=-0.8, length=0.75)
        else:
            _front_fill(H, rng, n=26, cut=0.3, width=0.13)
        _temple(H, rng, n=7, L=1.1, wave=wave)
        if style == "braid_front_v2":                   # 한쪽 다발은 땋아서 앞으로, 반대쪽은 풀어 내림
            _front_drape(H, rng, n=12, L=2.2, spread=(0.3, 0.55), sides=(-1,))
            _braid_front(H, sx=1)
        else:
            _front_drape(H, rng, n=12, L=2.5 if style != "wavy_front_v2" else 2.3, wave=wave * 1.2)
    return H.mesh()


def _braid_front(H, sx=1):
    t = np.array([sx * 0.5, -0.45, -0.52])
    for k in range(3):
        c = []
        for s in np.linspace(0, 1, 44):
            ph = s * 20 + k * 2.09
            c.append(t + np.array([sx * 0.04 * s + 0.055 * math.sin(ph), -1.5 * s,
                                   (FRONT_Z - 0.04 - t[2]) * min(1, s * 3) + 0.05 * math.cos(ph)]))
        H.add(c, 0.15, 0.11, lambda c_: np.array([0.0, 0, -1.0]), taper=0.35)
    W._tie_band(H, t + np.array([sx * 0.04, -1.5, FRONT_Z - 0.04 - t[2]]), 0.07, normal=(0, 0, -1.0))
