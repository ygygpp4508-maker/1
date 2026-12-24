# -*- coding: utf-8 -*-
"""32편 헤어 둘째 묶음 (1분 뒤가 보이는 안경: 단짝과 반 친구들). kw_hair_b 까지의 스타일은 그대로 두고 새 스타일만 더함.
머리 좌표: 중심 0, 반지름 0.6, 앞 -z, 위 +y. 앞머리 끝은 새 표정의 눈썹(y 0.27) 위. 볼 앞으로 늘어지는 가닥 없음.

- sand_curl (단짝): 짧고 폭신한 곱슬. 굵은 물결 가닥이 이마 띠 위로 봉긋하게 솟음.
- wave_crop: 짧은 물결 머리.  leaf_crop: 결이 층져 눕는 짧은 머리.
"""
import math

import numpy as np

import kw_hair as KA
import kw_hair_b as KH
from cl_hair import _ss
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from ng_hair import Hair, on_surface, _outward

OFF = KH.OFF
STYLES = ("sand_curl", "wave_crop", "leaf_crop")


def _edge_pol(front, side, back):
    """방위각(도, 0 = 앞) -> 머리선까지의 극각(라디안)."""
    def f(az):
        a = abs((az + 180) % 360 - 180)
        y = front + (side - front) * _ss(a, 42, 78) + (back - side) * _ss(a, 100, 150)
        lo, hi = 0.05, math.pi * 0.95
        r = math.radians(az)
        for _ in range(24):
            m = (lo + hi) / 2
            if on_surface(np.array([math.sin(m) * math.sin(r), math.cos(m), -math.sin(m) * math.cos(r)]), 0.03)[1] > y:
                lo = m
            else:
                hi = m
        return lo
    tab = [f(a) for a in range(0, 361, 6)]
    return lambda az: float(np.interp(az % 360, range(0, 361, 6), tab))


def _tousle(H, rng, front, side, back, L=0.62, amp=0.09, waves=1.0, puff=0.07, flick=0.05, swirl=0.35, rows=7, width=0.125, base=0.02, count=(34, 22), taper=0.72):
    """머리 전체를 덮는 층진 가닥 다발. 정수리 소용돌이에서 바깥으로 흐르고, 가닥마다 옆으로 물결치며 끝이 살짝 들림."""
    H.cap(OFF * 0.8, front_line=front + 0.03, back_low=back + 0.03, side_low=side + 0.03)
    edge = _edge_pol(front, side, back)
    for row in range(rows):
        t = row / (rows - 1)                                      # 0 = 머리선 쪽(아래층) -> 1 = 정수리(위층)
        n = int(round(count[0] - count[1] * t ** 1.5))
        for k in range(n):
            az = 360 * (k + 0.5 * (row % 2)) / n + rng.uniform(-4, 4)
            e = edge(az)
            end = e * (1 - 0.8 * t) + 0.18 * t + L * 0.75 * t + rng.uniform(-0.05, 0.03)
            end = min(end, e - rng.uniform(0.0, 0.07))
            start = max(0.03, end - L * rng.uniform(0.9, 1.1))
            ph, tw = rng.uniform(0, 2 * math.pi), rng.choice((-1, 1))
            for j in (-1, 0, 1):                                  # 한 다발 = 가닥 셋, 끝에서 모임
                P = []
                for i in range(20):
                    s = i / 19
                    pol = start + (end - start) * s
                    a = math.radians(az) + swirl * (1 - s) * 0.5 + (tw * amp * math.sin(ph + 2 * math.pi * waves * s) + 0.055 * j * (1 - 0.75 * s)) / max(0.35, math.sin(pol))
                    o = OFF + base + 0.028 * t * rows / 3 + puff * math.sin(math.pi * min(1.0, s * 1.15)) * (0.6 + 0.4 * t) + flick * s ** 3 + 0.012 * (j == 0)
                    P.append(on_surface(np.array([math.sin(pol) * math.sin(a), math.cos(pol), -math.sin(pol) * math.cos(a)]), o))
                H.add(P, width * rng.uniform(0.9, 1.1), 0.06, _outward, taper=taper)


def hair(style, seed=1):
    if style not in STYLES:
        return (KA if style in KA.STYLES else KH).hair(style, seed)
    H = Hair(seed)
    if style == "sand_curl":
        _tousle(H, H.rng, 0.43, 0.02, -0.3, L=0.66, amp=0.12, waves=1.0, puff=0.11, flick=0.035, swirl=0.5, rows=6, width=0.165, count=(26, 16), taper=0.5)
    elif style == "wave_crop":
        _tousle(H, H.rng, 0.36, -0.02, -0.32, L=0.8, amp=0.075, waves=0.8, puff=0.09, flick=0.025, swirl=0.7, rows=6, width=0.16, count=(28, 17), taper=0.6)
    else:
        _tousle(H, H.rng, 0.35, 0.0, -0.33, L=0.85, amp=0.025, waves=0.6, puff=0.06, flick=0.035, swirl=0.9, width=0.115)
    return H.mesh()
