# -*- coding: utf-8 -*-
"""mu_jungle: 24편 정글 길 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 가운데 길 폭 10 (x -5..5), y -40..24, 완전히 평평 z=0. 길은 앞뒤로 더 이어져 보임 (y -70..60).
- 양옆: 넓은 잎·꽃 (|x| 6.8~9), 바나나 잎과 굵은 나무·덩굴 (|x| 9~20), 그 뒤로 겹겹이 초록 벽.
- 옆에서 찍는 카메라: |x| 가 5 를 넘으면 그쪽 식물(y > -24)이 통째로 숨어서 길이 가려지지 않음.
룩: mu_jungle_day (기본) / mu_jungle_night.
"""
import math
import random

import mu_kitb as U
import sets as S


def ground(x, y):
    d = max(0.0, abs(x) - 7.0)
    return U.smooth01(d / 9.0) * (0.55 + 0.35 * math.sin(x * 0.37 + y * 0.21) + 0.25 * math.sin(y * 0.33 + 1.0)) + 5.0 * U.smooth01((abs(x) - 24.0) / 30.0)


def floor_mat(name):
    n = U.Nodes(name, 0.95, 0.08)
    wob = n.math("MULTIPLY", n.math("SUBTRACT", U.noise01(n, 0.16), 0.5), 3.4)
    ax = n.math("ADD", n.math("ABSOLUTE", n.x), wob)
    path = n.blotch("#c89a62", "#dcb47a", 0.12)
    grass = n.blotch("#4f9c44", "#77b850", 0.11)
    return n.done(n.mix(U.ramp01(n, ax, 4.3, 5.7), path, grass))


def build(rng, lk):
    rng = random.Random(2401)
    night = lk.get("jungle") == "night"
    F = U.flora(rng)
    U.grid_mesh("mu_jg_ground", U.steps((-240, -60, 20), (-60, 60, 1.5), (60, 240, 20)), U.steps((-240, -80, 20), (-80, 70, 2.0), (70, 240, 20)),
                ground, U.cached("mu_jg_floor", floor_mat))
    sides = {1: [], -1: []}
    for sd in (1, -1):
        def keep(obs, y):
            obs = obs if isinstance(obs, list) else [obs]
            if y > -24.0:
                sides[sd].extend(obs)
        # 길가 낮은 잎·꽃
        y = -72.0 + (1.3 if sd > 0 else 0.0)
        k = 0
        while y < 62.0:
            x = sd * rng.uniform(7.9, 8.9)
            if k % 4 == 2:
                keep(U.put(F["flower"][rng.randrange(3)], x, y, 0.0, rng.uniform(0, 6.28), rng.uniform(0.85, 1.0)), y)
            else:
                keep(U.put(F["taro"][rng.randrange(4)], x, y, 0.0, rng.uniform(0, 6.28), rng.uniform(0.8, 1.0)), y)
            if k % 3 == 0:
                keep(U.bush(F, sd * rng.uniform(10.6, 11.6), y + 1.5, rng.uniform(1.3, 1.7), rng), y)
            y += rng.uniform(3.0, 3.8)
            k += 1
        # 바나나 잎
        for i, y in enumerate(range(-66, 60, 9)):
            yy = y + (4.5 if sd < 0 else 0) + rng.uniform(-1, 1)
            x = sd * rng.uniform(11.4, 13.2)
            keep(U.put(F["banana"][rng.randrange(3)], x, yy, ground(x, yy), rng.uniform(0, 6.28), rng.uniform(0.95, 1.15)), yy)
        # 굵은 나무 + 잎 지붕
        for i, y in enumerate(range(-68, 64, 11)):
            yy = y + (5.5 if sd > 0 else 0) + rng.uniform(-1.2, 1.2)
            x = sd * rng.uniform(10.2, 11.6)
            s = rng.uniform(0.9, 1.1)
            keep(U.put(F["tree"][i % 3], x, yy, 0.0, rng.uniform(0, 6.28), s), yy)
            keep(U.canopy(F, x + sd * 1.0, yy, 19.0 + rng.uniform(-1.5, 3.0), 3.7, rng), yy)
            x2 = sd * rng.uniform(17.0, 20.0)
            keep(U.put(F["tree"][(i + 1) % 3], x2, yy + 5.0, 0.0, rng.uniform(0, 6.28), 1.1), yy)
            keep(U.canopy(F, x2, yy + 5.0, 17.0 + rng.uniform(-2, 3), 4.6, rng), yy)
        for y in range(-70, 62, 6):                                     # 둘째 줄 수풀
            x = sd * rng.uniform(14.8, 17.5)
            keep(U.bush(F, x, y + rng.uniform(-1, 1), rng.uniform(2.3, 3.1), rng, ground(x, y)), y)
        # 뒤 초록 벽 (늘 보임): 아래 큰 덩어리 -> 위로 층층이
        for (dx, z, s, st) in ((25, 1.5, 4.6, 7), (29, 7.5, 5.4, 8), (34, 15.0, 6.4, 9), (41, 24.0, 7.6, 11)):
            for y in range(-84, 78, st):
                U.put(F["far"][rng.randrange(3)], sd * (dx + rng.uniform(-1.2, 1.2)), y + rng.uniform(-1.5, 1.5), z + rng.uniform(-1, 1), rng.uniform(0, 6.28), s * rng.uniform(0.9, 1.1), False)
        S.cutaway(sides[sd], (sd * 5.0, 0, 0), (-sd, 0, 0))
    # ---------------- 길 위를 가로지르는 덩굴 (머리 위 높이 9 이상)
    for i, (y, z, sag) in enumerate(((-34, 17.5, 4.0), (-21, 18.5, 5.5), (-9, 19.0, 4.5), (6, 20.0, 5.0), (34, 18.0, 4.5))):
        U.put(U.vine_swag("mu_jg_swag%d" % i, rng, (-11.0, y - 1.5, z), (11.0, y + 1.5, z + 1.0), sag, r=0.2, step=2, L=1.35), 0, 0, 0, shadow=False)
    # ---------------- 길 양 끝: 빛이 드는 겹겹 초록 (하늘은 위쪽만)
    for (y0, dirn) in ((-76.0, -1), (68.0, 1)):
        for (dy, z, s, gap) in ((0, 1.6, 4.4, 0), (8, 6.5, 5.4, 0), (17, 11.5, 6.4, 0), (28, 17.0, 7.6, 9)):
            for x in range(-30, 31, 6):
                if abs(x) >= gap:
                    U.put(F["far"][rng.randrange(3)], x + rng.uniform(-1.5, 1.5), y0 + dirn * dy + rng.uniform(-1, 1), z + abs(x) * 0.18 + rng.uniform(-1, 1),
                          rng.uniform(0, 6.28), s * rng.uniform(0.9, 1.12), False)
    # ---------------- 둥근 이끼 바위
    B = U.SB("mu_jg_rock")
    rk = U.strata_mat("mu_rock_moss", ("#8c9088", "#a0a498", "#7c847c"), 3.2, moss="#6aa84e")
    for (x, y, s) in ((7.2, 13.0, 0.9), (-7.4, -6.5, 1.0), (7.5, -18.5, 1.1), (-7.3, 19.0, 0.8), (-7.6, -30.0, 1.2)):
        U.rock(B, x, y, 0.0, s, rk, rng)
    B.build()
    # ---------------- 빛
    if night:
        G = U.SB("mu_jg_moon")
        U.ball(G, (-14.0, -420.0, 150.0), 21.0, 3.0, 21.0, U.glow("#fff6d8", 1.7), 64, 32)
        G.build(shadows=False)
        fm = U.glow("#ffe98a", 3.0)
        g = U.Geo()
        U.orb(g, (0, 0, 0), 0.15, 0.15, 0.15, fm, 14, 8)
        me = g.mesh("mu_firefly")
        for i in range(14):                                              # 반딧불: 천천히 떠다님 (48프레임 반복)
            x, y, z = rng.choice((-1, 1)) * rng.uniform(5.6, 8.0), -34 + i * 4.0, rng.uniform(3.4, 7.5)
            ob, ph = U.put(me, x, y, z, shadow=False), rng.uniform(0, 6.28)
            U.drive(ob, "location", "%.3f+0.5*sin(frame*2*pi/48+%.3f)" % (x, ph), 0)
            U.drive(ob, "location", "%.3f+0.4*cos(frame*2*pi/48+%.3f)" % (z, ph), 2)
        for y in (-22.0, -4.0, 14.0):
            U.area((0.0, y, 15.0), "#c4d8ff", 900.0, size=12.0)
    else:
        for y in (-22.0, -4.0, 14.0):
            U.area((0.0, y, 16.0), "#fff4d0", 700.0, size=12.0)
