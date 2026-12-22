# -*- coding: utf-8 -*-
"""nw_plaza: 25편 축제 광장 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 평평한 돌바닥 z=0 (둘레 길까지 한 장). 빈 무대 [-12..12, -6..18], 해 무늬는 바닥 재질 안의 색.
- 시계탑 자리: (0,-20) 둘레 반지름 7 비움 (탑은 소품 nw_tower).
- 뒤 줄 앞면 y=-26 (|x| 10.5..24), 탑 바로 뒤는 낮은 가게 y=-37 (|x|<10). 모서리 (±29,-30) 로 큰길이 빠져나감 (사람들이 뛰어 나가는 길).
- 양옆 줄 앞면 x=±35, 앞 줄(반대 방향 샷 배경) 앞면 y=42.
- 천막 가게 4개 (±11.2,-14.6) (±21,7.5), 깃발 기둥 (±16,-10) (±14.5,24), 깃발 줄이 y=-10 과 y=24 를 가로지름 (가운데 z 약 10.5), 가로등, 벤치.
룩: nw_plaza_day / nw_plaza_gold / nw_plaza_dusk / nw_plaza_morning. 룩 키 no_cross 로 탑 앞을 가로지르는 깃발 줄만, no_flags 로 모든 깃발 줄을 끔.
"""
import math
import random

import nw_kita as K
import sets as S


def sunburst(n, col):
    """광장 가운데 (0,6) 큰 해 무늬: 굵은 고리와 꽃잎 12개 (바닥 재질 안의 색)."""
    y = n.math("SUBTRACT", n.y, 6.0)
    r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", n.x, n.x), n.math("MULTIPLY", y, y)))
    a = n.math("MULTIPLY", n.math("ARCTAN2", y, n.x), 12 / (2 * math.pi))
    f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", a, 1.0), 0.5))
    lim = n.math("MULTIPLY", n.math("SUBTRACT", 10.4, r), 0.066)
    disc = n.math("LESS_THAN", r, 11.8)
    col = n.mix(disc, col, "#efdcb8")
    col = n.mix(n.math("MULTIPLY", n.between(r, 4.2, 10.4), n.math("LESS_THAN", f, lim)), col, "#eeb070")
    col = n.mix(n.math("LESS_THAN", r, 3.6), col, "#e99a72")
    for a0, a1, c in ((11.0, 11.8, "#7fb4b0"), (3.6, 4.2, "#fff0d2")):
        col = n.mix(n.between(r, a0, a1), col, c)
    out = n.math("MAXIMUM", n.math("GREATER_THAN", n.math("ABSOLUTE", n.x), 33.0), n.math("GREATER_THAN", n.y, 40.0))
    return n.mix(out, col, "#c9b8b0")


def build(rng, lk):
    rng = random.Random(2511)
    K.init_mats()
    mode, on = lk.get("nw", "day"), lk.get("nw") == "dusk"
    S.plane("nw_pl_floor", -260.0, -260.0, 260.0, 260.0, 0.0, K.paving("nw_pl_floor", "#e2d0bc", "#d8c4b2", "#bfa998", 4.0, (0.0, -20.0), extra=sunburst))
    P = K.PAL
    # ---------------- 뒤 줄
    B, G = K.Batch("nw_pl_back"), K.SB("nw_pl_back_s")
    for i, (x, w, h, top, p, win) in enumerate(((16.6, 11.0, 17.0, "loaf", 0, "arch"), (-16.6, 11.0, 15.8, "twin", 1, "round"))):
        K.building(B, G, x, -26.0, (0, 1), w, 10.0, h, top, P[p], rng, lk, win=win, k=i, sides=(1, 1))
    for i, (x, w, h, top, p) in enumerate(((6.2, 7.6, 7.4, "arch", 3), (-6.2, 7.6, 7.4, "shed", 2))):      # 탑 뒤 낮은 가게
        K.building(B, G, x, -37.0, (0, 1), w, 8.0, h, top, P[p], rng, lk, k=i + 2, sides=(0, 0))
    K.finish(B.build())
    G.build()
    # ---------------- 양옆 줄, 앞 줄 (바닥에 긴 그림자를 안 드리움)
    B, G = K.Batch("nw_pl_side"), K.SB("nw_pl_side_s")
    rows = (((-17.4, 11.6, 16.0, "flat", 2, "arch"), (-4.6, 12.0, 20.4, "arch", 4, "rect"), (8.4, 12.0, 15.8, "shed", 5, "arch"), (21.4, 12.0, 18.0, "loaf", 7, "round"), (34.6, 12.0, 15.8, "twin", 0, "arch")),
            ((-17.4, 11.6, 19.6, "arch", 6, "rect"), (-4.6, 12.0, 15.8, "loaf", 5, "arch"), (8.4, 12.0, 20.4, "flat", 3, "round"), (21.4, 12.0, 15.8, "twin", 2, "arch"), (34.6, 12.0, 18.0, "shedr", 4, "rect")))
    for r, sd in zip(rows, (1, -1)):
        for i, (y, w, h, top, p, win) in enumerate(r):
            K.building(B, G, sd * (35.0 + 0.4 * (i % 2)), y, (-sd, 0), w, 10.0, h, top, P[p], rng, lk, win=win, k=i + (3 if sd > 0 else 1), sides=(int(i == (4 if sd > 0 else 0)), int(i == (0 if sd > 0 else 4))))
    for i, (x, w, h, top, p, win) in enumerate(((-26.0, 12.0, 18.0, "flat", 1, "arch"), (-13.0, 12.0, 15.8, "shed", 6, "round"), (0.0, 12.0, 20.4, "loaf", 2, "arch"), (13.0, 12.0, 15.8, "arch", 7, "rect"), (26.0, 12.0, 18.0, "twin", 3, "arch"))):
        K.building(B, G, x, 42.0 + 0.4 * (i % 2), (0, -1), w, 10.0, h, top, P[p], rng, lk, win=win, k=i + 2, sides=(0, 0))
    K.shadowless(K.finish(B.build()) + G.build())
    # ---------------- 먼 도시와 언덕
    B = K.Batch("nw_pl_far")
    spots = []
    for x, y, w, h in ((-52, -62, 14, 17), (-37, -70, 13, 22), (-22, -58, 13, 13), (-8, -66, 12, 12), (7, -62, 13, 11), (21, -60, 12, 14), (36, -72, 13, 20), (51, -62, 14, 16), (-66, -54, 13, 20), (66, -56, 13, 19)):
        spots.append((x, y, w, h, (0, 1)))
    for sd in (-1, 1):
        spots += [(sd * 58, y, 13, h, (-sd, 0)) for y, h in ((-38, 18), (-20, 23), (-2, 17), (16, 25), (34, 19), (52, 22))]
    spots += [(x, 68, 13, h, (0, -1)) for x, h in ((-44, 20), (-28, 25), (-10, 22), (8, 26), (26, 21), (43, 24))]
    K.far_city(B, spots, rng, lk.get("lit", 0.0))
    K.shadowless(K.finish(B.build(), 0.0))
    K.hills("nw_pl_hill", 0, 0, 105, 190, 27, 12, "#7fb87c", 1.3)
    # ---------------- 광장 살림: 천막, 가로등, 나무, 벤치
    for x, y, yaw, k in ((11.2, -14.6, 18.0, 0), (-11.2, -14.6, -18.0, 1), (21.0, 7.5, 82.0, 2), (-21.0, 7.5, -82.0, 3)):
        K.stall(x, y, yaw, k)
    G, B = K.SB("nw_pl_lamp"), K.Batch("nw_pl_bed")
    heads = []
    nofr = lk.get("no_front")                                                  # 카메라 뒤 가로등·나무·기둥을 빼서 화면 앞에 그림자만 걸치는 일을 막음
    for sd in (-1, 1):
        for y in ((-17.5, 0.0) if nofr else (-17.5, 0.0, 17.0, 33.0)):
            heads += K.lamp(G, sd * (15.2 if y != 0.0 else 16.4), y, on, arms=((1, 0), (-1, 0)))
        for y, k in ((-20.6, 0), (15.6, 1), (28.0, 2)):
            x = sd * (28.6 if y > 0 else 25.4)
            if y < 0 or nofr:
                continue
            B.box((x, y, 0.42), (3.6, 3.6, 0.95), K.M("nw_bed", "#f6ead2", 0.8))
            B.box((x, y, 0.88), (3.0, 3.0, 0.18), K.M("nw_soil", "#7a5a44", 0.95))
            K.tree(G, x, y, 0.85, 1.05, k + (sd > 0))
            K.bench(B, x - sd * 3.2, y, "y", ("#f0a24c", "#56a8b0", "#e8705c")[k])
        for x, y, k in ((11.4, -24.4, 0), (22.0, -24.4, 1), (9.6, -35.4, 2)):
            K.pot(G, sd * x, y, 0.0, 1.05, k)
        # 깃발 기둥
        for px, y in ((16.0, -10.0), (14.5, 24.0))[:1 if nofr else 2]:
            K.loft(G, [K.oval(sd * px, y, z, r, r, 20) for r, z in ((0.55, -0.05), (0.55, 0.4), (0.24, 0.8), (0.2, 13.4), (0.05, 13.5))], K.M("nw_t_fff1dc", "#fff1dc", 0.7, spec=0.2))
            K.ball(G, (sd * px, y, 13.8), 0.5, 0.5, 0.5, K.M("nw_brass", "#e8b640", 0.35, spec=0.5), 18, 10)
    G.build()
    K.finish(B.build())
    if not lk.get("no_flags"):
        i = 0
        for sd in (-1, 1):
            for a, b, sag in (((16.0, -10.0, 13.2), (34.6, -19.5, 13.6), 1.7), ((16.0, -10.0, 12.8), (34.6, 1.0, 13.2), 1.8),
                              ((14.5, 24.0, 13.2), (34.6, 14.0, 13.4), 1.7), ((14.5, 24.0, 12.8), (34.6, 34.0, 13.2), 1.7)):
                K.bunting("nw_flag", (sd * a[0], a[1], a[2]), (sd * b[0], b[1], b[2]), sag, i * 0.9)
                i += 1
        if not lk.get("no_cross"):
            K.bunting("nw_flag", (-16.0, -10.0, 13.3), (16.0, -10.0, 13.3), 2.0, 1.1)
        K.bunting("nw_flag", (-14.5, 24.0, 13.3), (14.5, 24.0, 13.3), 2.0, 2.2)
    # ---------------- 빛
    if on:
        for (x, y, z) in heads:
            K.light((x, y, z), "#ffcf88", 170.0, 0.6)
    K.front_fill({"day": "#ffffff", "gold": "#ffe6c0", "dusk": "#ffc8b0"}.get(mode, "#ffffff"), 0.45 if mode != "day" else 0.3)
