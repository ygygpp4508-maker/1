# -*- coding: utf-8 -*-
"""38편 헌터 협회 추모관 안 (jj_hall). 직접 모델링, 외부 에셋·글씨·종교 문양 없음.

방: x ±9.6, y -11(뒤) .. 28(앞문), 반원 천장 꼭대기 z 18.6. 큰 둥근 창 (0, -11, 8) 지름 8. 낮은 단 y -7 뒤, 높이 0.4.
비운 무대 [-7..7, -5..16]. 룩 jj = day night fight dawn star (star 는 천장이 열려 별하늘).
"""
import math

import jj_kita as W

S, K, PK, P = W.S, W.K, W.PK, W.P
PY = (-10.1, -4.0, 2.2, 8.4, 14.6, 20.8, 27.0)                      # 기둥 y


def build(rng, lk):
    k = lk.get("jj", "day")
    star = k == "star"
    amax = 30.0 if star else 90.0
    # ---------------- 껍데기: 벽·천장, 바닥, 단
    W.shell(star)
    B = W.SB("jj_floor")
    B.box((0, (W.YB + W.YF) / 2, -0.3), (2 * W.HW + 1.0, W.YF - W.YB + 1.0, 0.6), W.floor_mat("jj_floor_m"))
    B.build()
    zt = W.WZ + W.HW * math.sin(math.radians(30)) if star else 0
    B = W.SB("jj_back")
    xt = W.HW * math.cos(math.radians(30))
    if star:
        line = [(-W.HW - 0.2, -0.3), (W.HW + 0.2, -0.3), (W.HW + 0.2, W.WZ), (xt + 0.2, zt), (-xt - 0.2, zt), (-W.HW - 0.2, W.WZ)]
    else:
        line = W.arch(2 * W.HW + 0.4, W.TOP + 0.5, 40)
        line = [(u, v - 0.3) for u, v in line]
    W.shape(B, (0, W.YB - 0.4, 0), line, 0.4, W.stone_mat("jj_back_m", "x", W.STONE, "#dccdb0", "#bfae8e"), "y+", 0.02)
    W.plate(B, (0, -9.1, -0.1), 2 * W.HW + 0.4, 4.2, 0.5, P("#d9caa8", 0.7, 0.2), 0.1, 0.07)
    W.plate(B, (0, -7.0, 0.16), 2 * W.HW + 0.4, 0.34, 0.13, P(W.JADE2, 0.7, 0.2), 0.05, 0.04, "y+")                  # 단 앞 띠
    W.done(B, 45)
    # ---------------- 기둥·아치·벽 아래 판
    wn, wn2 = P(W.WALNUT, 0.62, 0.25), P(W.WALNUT2, 0.65, 0.22)
    B, F = W.SB("jj_wood"), []
    for y in PY:
        for s in (-1, 1):
            W.pillar(B, s * W.HW, y, "x-" if s > 0 else "x+", wn, wn2)
        W.rib(B, y, wn, a_max=amax)
    for y0, y1 in zip(PY, PY[1:]):
        for s in (-1, 1):
            fc, c = ("x-", (y0 + y1) / 2) if s > 0 else ("x+", (y0 + y1) / 2)
            W.plate(B, (s * (W.HW + 0.1), c, 1.25), 4.7, 2.5, 0.34, wn, 0.08, 0.05, fc)
            W.plate(B, (s * (W.HW + 0.1), c, 1.3), 3.7, 1.5, 0.46, P("#7d5239", 0.62, 0.22), 0.14, 0.07, fc)
            W.plate(B, (s * (W.HW + 0.1), c, 2.62), 4.9, 0.28, 0.5, wn2, 0.08, 0.05, fc)
    for s in (-1, 1):                                                                              # 벽 위 긴 띠
        W.plate(B, (s * (W.HW + 0.1), (W.YB + W.YF) / 2, W.WZ + 0.3), W.YF - W.YB, 0.5, 0.42, wn2, 0.1, 0.07, "x-" if s > 0 else "x+")
    if star:                                                                                      # 열린 천장 테두리
        for s in (-1, 1):
            B.box((s * (xt + 0.1), (W.YB + W.YF) / 2, zt + 0.1), (1.0, W.YF - W.YB + 1.2, 0.7), wn2)
            B.box((s * (xt - 0.42), (W.YB + W.YF) / 2, zt + 0.1), (0.16, W.YF - W.YB + 1.0, 0.3), P(W.BRASS, 0.45, 0.45))
        B.box((0, W.YB - 0.05, zt + 0.12), (2 * xt - 0.8, 0.94, 0.62), wn2)
        B.box((0, W.YB + 0.46, zt + 0.12), (2 * xt - 1.1, 0.2, 0.26), P(W.BRASS, 0.45, 0.45))
    W.done(B, 45)
    # ---------------- 창
    W.rose(k)
    B, G = W.SB("jj_winfr"), W.SB("jj_wingl")
    for y0, y1 in zip(PY, PY[1:]):
        for s in (-1, 1):
            W.side_window(B, G, s, (y0 + y1) / 2, k)
    W.done(B, 45)
    G.build(shadows=False)
    # ---------------- 뒤쪽 꾸밈: 깃발, 촛대, 꽃
    B = W.SB("jj_deco")
    for s in (-1, 1):
        W.banner(B, s * 7.0, W.JADE2, W.WALNUT2)
        W.candelabra(B, F, s * 5.2, -8.7, 0.4, k)
        W.urn(B, s * 2.7, -8.6, 0.4, 1.5, 0.6 + s, 0.95)
        W.bouquet(B, s * 7.6, -7.9, 0.34, 0.95, 1.7 + s)
        W.bouquet(B, 0.0 + s * 1.0, -9.1, 0.34, 0.75, 2.2 * s)
    W.done(B, 50)
    B = W.SB("jj_deco2")
    for s in (-1, 1):
        for i, y in enumerate((-0.9, 11.5)):
            W.urn(B, s * 8.25, y, 0.0, 1.7, i + 0.4 * s, 0.85)
        for y in PY[1:-1]:                                                                         # 기둥의 벽 촛대
            x = s * 8.35
            W.capsule(B, (s * 8.95, y, 5.0), (x, y, 5.0), 0.13, P(W.BRASS, 0.42, 0.5), 14)
            W.lathe(B, x, y, W.curve([(0.1, 4.82), (0.3, 5.02), (0.42, 5.2), (0.42, 5.28), (0.05, 5.28)], 3), P(W.BRASS, 0.42, 0.5), 30)
            W.candle(B, F, x, y, 5.26, 0.85, 0.22, k)
    W.done(B, 50)
    if star:
        PK.heaven("legend", rng, moon=(-120.0, 330.0, 50.0), stars=230)
    else:
        for y in (1.0, 14.6):
            F += W.chandelier(0.0, y, 13.2, k)
    W.flames(F, k)
    # ---------------- 앞 벽 (반대로 볼 때): 큰 두짝문
    with K.cut((0.0, W.YF - 1.2, 0.0), (0.0, -1.0, 0.0)):
        B = W.SB("jj_front")
        W.shape(B, (0, W.YF + 0.4, 0), line, 0.4, W.stone_mat("jj_back_m", "x", W.STONE, "#dccdb0", "#bfae8e"), "y-", 0.02)
        W.doors(B)
        W.done(B, 45)
    W.lights(k)
