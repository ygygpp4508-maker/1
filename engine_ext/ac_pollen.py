# -*- coding: utf-8 -*-
"""27편 세트A 소품 ac_pollen: 봄 꽃가루 덩이 (engine_ext 2026-12, 직접 모델링). gp_snowfall 과 같은 방식으로 BUILDERS / SIZES 에 합쳐진다.

노란 큰 꽃가루 덩이 36개가 옆으로 둥실둥실 흐름. 48프레임 이음매 없는 반복 (첫 프레임 1). 원점 바닥 가운데,
범위 x -10..10, y -13..-1, z 0.8..12.5. 모두 원점보다 뒤(-y)라 원점을 배우 자리에 두면 얼굴 앞을 지나지 않음.
사라지고 나타날 때는 크기 0. 그림자 없음.
"""
import math
import random

import game_props as G
import tw_props as T

TAU = 2 * math.pi


def ac_pollen(k):
    r = random.Random(27)
    P, N = 48, 36
    for i in range(N):
        rad = r.uniform(0.15, 0.25)
        y0 = -12.4 + 10.6 * ((i * 0.618034) % 1.0)
        dx, dz = r.uniform(2.2, 3.8), r.uniform(-0.5, 1.1)
        x0 = -10.0 + (16.0) * ((i * 0.7548777 + 0.13) % 1.0)
        z0 = 1.4 + 9.6 * ((i * 0.5698403 + 0.4) % 1.0)
        o = (i * 29) % P
        ph, sway = r.uniform(0, TAU), r.uniform(0.25, 0.5)

        def shape(kk, rad=rad, i=i):                                 # 도톰한 덩이 + 볼록한 돌기 다섯 (한 색)
            c = ("#ffd23a", "#ffe06a", "#ffc62a")[i % 3]
            kk.sphere(rad, (0, 0, 0), c, rough=0.9, emit=0.25)
            for j in range(5):
                a = TAU * j / 5 + i
                kk.sphere(rad * 0.42, (rad * 0.86 * math.cos(a), rad * 0.45 * (1 if j % 2 else -1), rad * 0.86 * math.sin(a)), c, rough=0.9, emit=0.25)
        p = T._pivot(k, "acpol_%02d" % i, (0, 0, 0), shape)
        L, SC = [], []
        for f in range(P + 1):
            t = ((f + o) % P) / (P - 1.0)
            s = max(0.0, min(1.0, t / 0.16, (1 - t) / 0.16))
            L.append((1 + f, (x0 + dx * t, y0, z0 + dz * t + sway * math.sin(TAU * t + ph))))
            SC.append((1 + f, (s * s * (3 - 2 * s),) * 3))
        T._keys(p, "location", L, "LINEAR", cyc=True)
        T._keys(p, "scale", SC, "LINEAR", cyc=True)


SIZES = {"ac_pollen": dict(size=(20.0, 12.0, 12.5))}


def _build(k):
    G._clean(ac_pollen)(k)
    for o in k.root.children_recursive:
        o.visible_shadow = False


BUILDERS = {"ac_pollen": _build}
