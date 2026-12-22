# -*- coding: utf-8 -*-
"""26편 세트C 소품 gp_snowfall: 함박눈 (engine_ext 2026-12, 직접 모델링). dr_props·mu_isle 과 같은 방식으로 BUILDERS / SIZES 에 합쳐진다.

큰 눈송이 덩어리 56개가 살랑이며 천천히 내려옴. 48프레임 이음매 없는 반복 (첫 프레임 1). 원점 바닥 가운데,
범위 [-15..15, -26..13, 0..19]. 사라지고 나타날 때는 크기 0. 카메라 y 16 이상 권장 (더 가까우면 pos y 를 뒤로).
"""
import math
import random

import dr_props as D
import game_props as G
import tw_props as T

TAU = 2 * math.pi
WHITE, SOFT = "#ffffff", "#f1f5fb"


def gp_snowfall(k):
    r = random.Random(263)
    P, N = 48, 56
    for i in range(N):
        rad = r.uniform(0.13, 0.23)
        near = -26.0 + 39.0 * ((i * 0.618034) % 1.0)
        dx, dy, dz = -r.uniform(1.6, 3.4), r.uniform(-0.6, 0.6), -r.uniform(6.0, 8.5)
        w = 5.5 + 9.5 * (13.0 - near) / 39.0                        # 멀수록 넓게 흩어짐
        x0 = -w + 1.5 + 2 * w * ((i * 0.7548777 + 0.21) % 1.0)
        z0 = r.uniform(0.3 - dz, 19.0)
        o = (i * 29) % P
        ph, sway = r.uniform(0, TAU), r.uniform(0.25, 0.55)

        def shape(kk, rad=rad, i=i):                                 # 서너 덩이가 뭉친 함박눈 (한 색)
            c = (WHITE, SOFT)[i % 2]
            q = random.Random(i)
            kk.sphere(rad, (0, 0, 0), c, rough=0.9, emit=0.35)
            for j in range(3):
                a = TAU * j / 3 + q.uniform(-0.4, 0.4)
                kk.sphere(rad * q.uniform(0.6, 0.78), (rad * 0.75 * math.cos(a), rad * 0.3 * math.sin(a * 2), rad * 0.75 * math.sin(a)), c, rough=0.9, emit=0.35)
        p = T._pivot(k, "gsnow_%02d" % i, (0, 0, 0), shape)
        L, S = [], []
        for f in range(P + 1):
            t = ((f + o) % P) / (P - 1.0)                            # t 0 과 1 은 이웃 프레임이고 둘 다 크기 0
            s = max(0.0, min(1.0, t / 0.14, (1 - t) / 0.14))
            L.append((1 + f, (x0 + dx * t + sway * math.sin(TAU * t + ph), near + dy * t, z0 + dz * t)))
            S.append((1 + f, (s * s * (3 - 2 * s),) * 3))
        T._keys(p, "location", L, "LINEAR", cyc=True)
        T._keys(p, "scale", S, "LINEAR", cyc=True)


SIZES = {"gp_snowfall": dict(size=(30.0, 39.0, 19.0))}


def _build(k):
    G._clean(gp_snowfall)(k)
    for o in k.root.children_recursive:                              # 눈송이는 그림자를 안 만듦
        o.visible_shadow = False


BUILDERS = {"gp_snowfall": _build}
