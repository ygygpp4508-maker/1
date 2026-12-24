# -*- coding: utf-8 -*-
"""lv_gorge: 32편 붉은 협곡의 넓은 돌다리 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 다리: 윗면 z 0, x -6..6, y -30..30. 낮은 난간 x ±6.3 (윗면 1.15), 10 마다 둥근 돌 기둥. 가운데는 비어 있음.
- 다리 뒤 끝(y -30)은 맞은편 절벽 위 길로 이어짐 (y -46 까지 비어 있어 괴물이 달려 나올 수 있음). 앞 끝(y 30)도 같은 모양.
- 폭포: 맞은편 절벽 x 11.6 (화면 왼쪽), 48 반복. 아래 z -20 에 옅은 안개.
룩: lv_gorge_day
"""
import math
import random

import lv_kitb as W
import sets as S

K, M = W.K, W.M


def paving():
    """넓은 돌판 바닥: 한 줄씩 어긋난 큰 판, 굵은 줄눈 (재질 안에서만)."""
    def mk(nm):
        n = K.Nodes(nm, 0.9, 0.12)
        v = n.math("DIVIDE", n.y, 3.0)
        row = n.math("FLOOR", v)
        u = n.math("ADD", n.math("DIVIDE", n.x, 4.0), n.math("MULTIPLY", n.math("FLOORED_MODULO", row, 2.0), 0.5))
        k = n.math("ADD", n.math("FLOOR", u), n.math("MULTIPLY", row, 3.0))
        a = n.math("GREATER_THAN", n.math("FLOORED_MODULO", k, 5.0), 2.5)
        b = n.math("LESS_THAN", n.math("FLOORED_MODULO", k, 7.0), 1.5)
        col = n.mix(b, n.mix(a, "#e2bfa0", "#d8b092"), "#e8caae")
        for q, s in ((u, 4.0), (v, 3.0)):
            f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", q, 1.0), 0.5))
            col = n.mix(W.ramp01(n, f, 0.5 - 0.13 / s, 0.5 - 0.07 / s), col, "#b98a72")
        return n.done(col)
    return W.cached("lv_paving", mk)


def bridge():
    import bpy
    st = [M("lv_br%d" % i, c, 0.92, spec=0.08) for i, c in enumerate(("#d6a68a", "#cb987d", "#deb498"))]
    B = K.Batch("lv_deck")
    B.box((0.0, 0.0, -0.3), (12.0, 61.0, 0.6), paving())
    B.build()
    # 옆면: 다섯 아치로 뚫린 두꺼운 몸통 (y-z 옆모습을 x 로 밀어냄)
    pts, R, piers = [(-30.4, -0.62), (30.4, -0.62)], 4.9, (-24.0, -12.0, 0.0, 12.0, 24.0)
    pts += [(30.4, -26.0)]
    for c in reversed(piers):
        pts += [(c + R, -26.0), (c + R, -8.0)] + [(c + R * math.cos(math.pi * k / 16), -8.0 + 1.1 * R * math.sin(math.pi * k / 16)) for k in range(1, 16)] + [(c - R, -8.0), (c - R, -26.0)]
    pts += [(-30.4, -26.0)]
    d = W.Shape()
    d.prism(pts, -5.7, 5.7, st[1], bevel=0.0)
    for c in piers:                                                                                          # 아치 테두리 돌
        o = [(c + (R + 0.75) * math.cos(math.pi * k / 24), -8.0 + 1.1 * (R + 0.6) * math.sin(math.pi * k / 24)) for k in range(25)]
        i = [(c + (R - 0.1) * math.cos(math.pi * k / 24), -8.0 + 1.1 * (R - 0.1) * math.sin(math.pi * k / 24)) for k in range(25)]
        d.prism(o + i[::-1], -5.95, 5.95, st[2], bevel=0.0)
    ob = S._link(bpy.data.objects.new("lv_arch", d.done("lv_arch")))
    ob.rotation_euler = (0.0, 0.0, math.pi / 2)
    B, G = K.Batch("lv_rail"), K.SB("lv_post")
    for s in (-1, 1):
        for k in range(6):
            yc = -25.0 + 10.0 * k
            for j, (y, L) in enumerate(((yc - 2.2, 4.2), (yc + 2.2, 4.2))):
                B.box((s * 6.3, y, 0.28), (0.96, L - 0.1, 1.5), st[(j + k) % 3])
            B.box((s * 6.3, yc, 1.06), (1.2, 8.7, 0.3), st[2])
        for k in range(7):
            y = -30.0 + 10.0 * k
            B.box((s * 6.3, y, 0.45), (1.4, 1.4, 2.1), st[1])
            B.box((s * 6.3, y, 1.58), (1.64, 1.64, 0.3), st[2])
            K.ball(G, (s * 6.3, y, 2.12), 0.62, 0.62, 0.56, st[0], 32, 18)
    K.bev(B.build(), 0.09, 3)
    G.build()


def rims(rng):
    """양 끝 절벽: 길이 지나가는 가운데를 비우고 옆으로 층층 바위."""
    r0, r1, r2 = W.red_rock(0), W.red_rock(1), W.red_rock(2)
    tip = M("lv_scrub", "#8fae5c", 0.95, spec=0.05)
    road = W.cached("lv_rim_road", lambda nm: (lambda n: n.done(n.blotch("#dfa986", "#d49a78", 0.12)))(K.Nodes(nm, 0.95, 0.06)))
    for e in (-1, 1):
        B = K.Batch("lv_road")
        B.box((0.0, e * 58.5, -0.45), (13.4, 56.0, 0.9), road)
        B.build()
        G = K.SB("lv_rim%d" % (e + 1))
        W.mesa(G, 0.0, e * 45.0, 11.5, 14.0, -30.0, -1.3, r0, rng)                                            # 길 밑 받침
        for x, dy, rx, ry, h, g in ((12.2, 44.5, 5.6, 7.0, 6.5, 1), (-12.4, 43.0, 5.8, 7.4, 9.0, 0), (22.5, 45.0, 6.5, 8.0, 11.5, 0), (-23.5, 46.0, 7.0, 8.0, 14.0, 1),
                                    (10.8, 58.0, 4.4, 5.4, 12.5, 0), (-11.4, 59.0, 4.8, 6.0, 17.5, 1), (34.0, 48.0, 7.0, 8.0, 17.0, 0), (-35.0, 50.0, 7.0, 8.0, 19.0, 0)):
            if e < 0 and x == 12.2:
                x, dy, rx, h = 12.6, 48.0, 6.4, 17.0                                                                    # 폭포 자리
            W.mesa(G, x, e * dy, rx, ry, -30.0, h, (r0, r1)[g], rng, tip if g else None)
        G.build()
        G = K.SB("lv_far%d" % (e + 1))                                                                       # 먼 바위산 (길 끝도 가림)
        for x, y, rx, h in ((3.0, 112.0, 13.0, 15.0), (-19.0, 104.0, 11.0, 26.0), (25.0, 108.0, 12.0, 23.0), (-46.0, 118.0, 16.0, 34.0), (52.0, 122.0, 17.0, 31.0), (-4.0, 165.0, 24.0, 36.0)):
            W.mesa(G, x, e * y, rx, rx * 0.7, -30.0, h, r2, rng, step=4.5)
        G.build(shadows=False)
        W.bushes("lv_rimb%d" % (e + 1), [(8.0, e * 34.6, 0.9), (-8.2, e * 33.8, 0.8), (7.2, e * 50.0, 1.1), (-7.0, e * 48.0, 1.0)], ("#8fae5c", "#a4b866"), 0.0)


def pillars(rng):
    """다리 옆, 안개 위로 솟은 바위 기둥들."""
    r0, r1 = W.red_rock(0), W.red_rock(1)
    tip = M("lv_scrub", "#8fae5c", 0.95, spec=0.05)
    G = K.SB("lv_pillar")
    for x, y, r, h, g in ((19.5, -13.0, 4.0, 3.5, 1), (-18.5, -17.0, 3.8, 8.0, 1), (-21.0, 5.0, 4.6, 1.5, 0), (21.5, 9.0, 4.4, 6.0, 1), (31.0, -8.0, 5.5, 14.0, 0),
                          (-32.0, -10.0, 5.8, 17.0, 1), (-30.0, 20.0, 5.0, 10.0, 0), (33.0, 22.0, 5.4, 12.0, 1), (48.0, 2.0, 7.0, 22.0, 0), (-50.0, 6.0, 7.5, 25.0, 0)):
        W.mesa(G, x, y, r, r * 1.05, -30.0, h, (r0, r1)[g], rng, tip if g else None)
    G.build()


def build(rng, lk):
    rng = random.Random(3201)
    bridge()
    rims(rng)
    pillars(rng)
    W.waterfall("lv_fall", 11.6, -40.0, 7.6, -20.0, 17.2)
    W.fog("lv_mist", -150.0, 150.0, -110.0, 110.0, -20.5, "#f7dccf", 1.3, 4.0, 0.12)
    S.plane("lv_base", -900.0, -900.0, 900.0, 900.0, -26.0, M("lv_base", "#f0cdbd", 1.0, spec=0.0))
    G = K.SB("lv_puff")                                                                                      # 안개 덩어리
    m = W.cached("lv_puffm", lambda nm: S.mat(nm, "#fbe8de", 1.0, emit=0.12, spec=0.0))
    for x, y, r in ((13.0, -22.0, 4.2), (-14.0, -6.0, 4.6), (17.0, 2.0, 5.0), (-16.0, -26.0, 5.0), (-17.0, 18.0, 5.0), (15.0, 22.0, 4.6), (28.0, -22.0, 6.0), (-29.0, 4.0, 6.0)):
        K.ball(G, (x, y, -20.0), r * 1.5, r, r * 0.55, m, 36, 18)
    G.build(shadows=False)
    W.back_fill("#ffe6d8", 0.8)
