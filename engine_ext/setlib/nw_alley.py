# -*- coding: utf-8 -*-
"""nw_alley: 25편 신문 배달 골목 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 곧은 길 x -6..6, y -40..24 (평평, 비어 있음; 우편함만 |x|>5.4). 길 양옆 낮은 담 x=±6.5 (높이 1.7), 그 뒤 좁은 마당, 2층집 앞면 x=±9.
- 문 앞: 담이 3.6 열려 있고 계단(윗면 z 0.8)이 문까지 이어짐. 문 자리 y 는 DOORS. 신문이 떨어질 자리 = (±7.6, 문 y, 0.4).
- 뒤 끝 y=-50 과 앞 끝 y=40 에 가로로 놓인 집.
룩: nw_alley_dawn(가로등 켜짐, 창 몇 개만 노란 불) / nw_alley_rain(젖은 바닥, 비는 소품) / nw_alley_day.
"""
import random

import nw_kita as K
import sets as S

HOUSES = ((15.6, 11.4, "loaf", 0, "arch"), (3.2, 11.8, "gable", 2, "rect"), (-9.2, 11.4, "arch", 1, "round"), (-21.4, 11.4, "shed", 5, "arch"), (-33.6, 11.4, "twin", 4, "rect"))
HOUSES2 = ((18.4, 11.8, "shedr", 3, "rect"), (5.8, 11.8, "twin", 6, "arch"), (-6.6, 11.4, "flat", 5, "arch"), (-18.8, 11.4, "loaf", 7, "round"), (-31.2, 11.6, "gable", 0, "arch"))
DOORS = {1: [15.6 + 1.2, 3.2 - 1.2, -9.2 + 1.2, -21.4 - 1.2, -33.6 + 1.2], -1: [18.4 + 1.2, 5.8 - 1.2, -6.6 + 1.2, -18.8 - 1.2, -31.2 + 1.2]}


def ground(n, col):
    """마당은 풀색, 길 가운데는 밝은 돌길 (바닥 재질 안의 색)."""
    ax = n.math("ABSOLUTE", n.x)
    lane = n.between(n.y, -44.0, 30.0)
    col = n.mix(n.math("MULTIPLY", lane, n.math("GREATER_THAN", ax, 6.5)), col, "#86bd70")
    for sd in (1, -1):
        for y in DOORS[sd]:
            m = n.rect(*((6.5, 9.0) if sd > 0 else (-9.0, -6.5)), y - 1.8, y + 1.8)
            col = n.mix(m, col, "#d9cdbd")
    return col


def mailbox(F, u, k):
    """둥근 지붕 우편함 (굵은 기둥, 글씨 없음). F 앞면 = 담 앞면."""
    c = ("#e8604e", "#f3b53c", "#3f9aa6")[k % 3]
    m, d = K.M("nw_mail" + c[1:], c, 0.5, spec=0.3), K.M("nw_mail_slot", "#4a3a44", 0.7)
    F.box(u, 0.4, 0.3, 0.7, -0.2, 2.1, K.M("nw_wood2", "#a8733f", 0.8))
    F.prism(K.shape("arch", u, 2.0, 1.15, 1.15), -0.1, 1.05, m)
    F.box(u, 0.8, 0.9, 1.11, 2.42, 2.62, d)
    F.box(u + 0.66, 0.16, 0.35, 0.55, 2.5, 3.25, K.M("nw_brass", "#e8b640", 0.35, spec=0.5))


def build(rng, lk):
    rng = random.Random(2512)
    K.init_mats()
    mode = lk.get("nw", "day")
    wet, on = mode == "rain", mode == "dawn"
    cols = ("#a8a4aa", "#9c989f", "#85818a") if wet else ("#d6c6b6", "#cbb9aa", "#b09e92")
    S.plane("nw_al_floor", -260.0, -260.0, 260.0, 260.0, 0.0,
            K.paving("nw_al_floor_w" if wet else "nw_al_floor", *cols, 3.0, (0.0, 0.0), rough=0.34 if wet else 0.86, extra=ground, gw=0.14))
    stone, cap = K.M("nw_al_wall", "#efe0c8", 0.88, spec=0.12), K.M("nw_al_cap", "#d98a68", 0.8, spec=0.15)
    B, G = K.Batch("nw_al_house"), K.SB("nw_al_s")
    W = K.Batch("nw_al_low")
    for sd, hs in ((1, HOUSES), (-1, HOUSES2)):
        d = (-sd, 0)
        for i, (y, w, top, p, win) in enumerate(hs):
            dy = DOORS[sd][i]
            F = K.building(B, G, sd * 9.0, y, d, w, 9.0, 11.6 if top != "arch" else 11.8, top, K.PAL[p], rng, lk, ground="house", win=win, k=i + (0 if sd > 0 else 2), door_z=0.8,
                           door_u=(dy - y) * (1 if d[0] < 0 else -1), sides=(0, 0))
        # 낮은 담: 문 앞만 열림
        Fw = K.Face(W, sd * 6.5 - sd * 0.3, 0.0, d)
        sg = 1 if d[0] < 0 else -1                          # u = sg * y
        cuts = sorted(DOORS[sd])
        y0 = -40.0
        for j, dy in enumerate(cuts + [None]):
            y1 = dy - 1.8 if dy is not None else 24.6
            if y1 - y0 > 0.8:
                c, L = (y0 + y1) / 2, y1 - y0
                Fw.box(sg * c, L - 0.2, -0.6, 0.0, -0.3, 1.5, stone)
                Fw.box(sg * c, L - 0.06, -0.75, 0.15, 1.45, 1.78, cap)
            if dy is None:
                break
            for s in (-1, 1):
                q = dy + s * 2.2
                Fw.box(sg * q, 0.95, -0.78, 0.2, -0.32, 2.5, stone)
                Fw.box(sg * q, 1.25, -0.93, 0.35, 2.45, 2.8, cap)
                K.ball(G, Fw.P(sg * q, -0.29, 3.05), 0.36, 0.36, 0.36, stone, 18, 10)
            mailbox(Fw, sg * (dy + 3.5), j)
            y0 = dy + 1.8
        for j in range(12):                                  # 마당 풀숲과 나무 (문 앞 길은 비움)
            y = -38.0 + j * 5.1 + (0.8 if sd > 0 else 0.0)
            if min(abs(y - q) for q in cuts) > 3.0:
                K.bush(G, sd * 7.7, y, 0.0, 0.72, j)
    # 뒤 끝 / 앞 끝 가로 집
    for i, (x, w, h, top, p) in enumerate(((-13.4, 12.0, 11.6, "twin", 3), (0.0, 13.0, 12.4, "arch", 7), (13.4, 12.0, 11.6, "loaf", 6))):
        K.building(B, G, x, -52.0, (0, 1), w, 9.0, h, top, K.PAL[p], rng, lk, ground="house", win=("arch", "round", "rect")[i], k=i + 1, door_z=0.8, sides=(0, 0))
    K.finish(B.build())
    K.finish(W.build(), 0.06)
    B2, G2 = K.Batch("nw_al_front"), K.SB("nw_al_front_s")
    for i, (x, w, h, top, p) in enumerate(((-13.4, 12.0, 11.6, "gable", 1), (0.0, 13.0, 12.4, "loaf", 3), (13.4, 12.0, 11.6, "shed", 4))):
        K.building(B2, G2, x, 40.0, (0, -1), w, 9.0, h, top, K.PAL[p], rng, lk, ground="house", win=("rect", "arch", "round")[i], k=i, door_z=0.8, sides=(0, 0))
    K.shadowless(K.finish(B2.build()) + G2.build())
    # 가로등 (담 바로 앞), 화분, 가로수
    heads = []
    for x, y in ((5.75, -3.6), (-5.75, -12.6), (5.75, -27.4), (-5.75, 12.4)):
        heads += K.lamp(G, x, y, on, arms=((-1 if x > 0 else 1, 0),))
    for x, y, k in ((-10.5, -45.6, 0), (10.5, -45.6, 1), (4.4, -50.4, 2), (-4.4, -50.4, 0)):
        if abs(x) > 6:
            K.tree(G, x, y, 0.0, 1.15, k)
        else:
            K.pot(G, x, y, 0.0, 0.95, k)
    for x, y, k in ((-21.0, 0.0, 0), (22.0, -8.0, 1), (-22.0, -26.0, 2), (21.5, 12.0, 0), (22.5, -30.0, 2)):
        K.tree(G, x, y, 0.0, 2.1, k)
    G.build()
    # 먼 집들과 언덕
    F = K.Batch("nw_al_far")
    K.far_city(F, [(x, -74.0 - 3 * (i % 2), 13, h, (0, 1)) for i, (x, h) in enumerate(((-34, 17), (-19, 14), (-4, 17), (11, 15), (26, 19), (41, 15)))]
               + [(x, 62.0, 13, h, (0, -1)) for x, h in ((-24, 16), (-8, 19), (8, 17), (24, 20))]
               + [(sd * 32.0, y, 13, 14 + 3 * (i % 2), (-sd, 0)) for sd in (-1, 1) for i, y in enumerate((-36, -21, -6, 9, 24))], rng, lk.get("lit", 0.0) * 0.7)
    K.shadowless(K.finish(F.build(), 0.0))
    K.hills("nw_al_hill", 0, -10, 100, 180, 27, 12, "#7ab27e", 0.4)
    # ---------------- 빛
    if on:
        for (x, y, z) in heads:
            K.light((x, y, z), "#ffcc84", 420.0, 0.6)
    K.front_fill({"dawn": "#bccfff", "rain": "#dfe8f2"}.get(mode, "#ffffff"), {"dawn": 0.55, "rain": 0.5}.get(mode, 0.4))
