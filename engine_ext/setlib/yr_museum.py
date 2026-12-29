# -*- coding: utf-8 -*-
"""yr_museum: 눈 마을의 작은 원형 전시실 (41편 세트A, 전부 직접 모델링, 글씨 없음).

방: 모서리가 크게 둥근 방 x -10..10, y -8(뒤벽)..28(앞벽), 벽 높이 12.6 위로 돔. 뒤 가운데 아치 창(폭 6, 창턱 z 1.4, 꼭대기 z 10.4).
받침대 소품 자리 (0,-3) 과 앞 무대 [-7..7, -5..16] 비움. 앞벽 가운데 두 짝 문. 룩 yr = night dark pre dawn warm
"""
import yr_kita as Y

K, P, W, SB = Y.K, Y.P, Y.W, Y.SB


def build(rng, lk):
    k = lk.get("yr", "night")
    on = {"night": 2, "warm": 2, "dark": 1}.get(k, 0)
    Y.shell()
    B = SB("yr_floor")
    W.plate(B, (0, Y.CY, -0.5), 2 * Y.HW + 1.0, Y.YF - Y.YB + 1.0, 0.5, Y.floor_mat(), 0.05, 0.02)
    W.done(B)
    Y.trims()
    Y.window()
    # ---------------- 기둥, 돔 갈빗대, 등
    L = Y.LEN
    cols = [4.75, 13.2, 21.4, 29.6, 38.0]
    cols = [s for s in cols if s < L / 2 - 3.6]
    B, G = SB("yr_col"), SB("yr_lamp")
    lamps = []
    for s in cols:
        for t in (s, L - s):
            Y.column(B, t)
            Y.rib(B, t, Y.cr())
    for i, s in enumerate(cols):
        if i in (0, 2, 4):
            for t in (s, L - s):
                p = Y.sconce(B, G, t, 6.7, on)
                if i == 0:
                    lamps.append(p)
    for y in (2.4, 15.0):
        Y.chandelier(B, G, y, 11.6, on)
    W.done(B, 50)
    for o in G.build(shadows=False):
        o.visible_shadow = False
    # ---------------- 그림과 진열장 (기둥 사이마다)
    mids = [(a + b) / 2 for a, b in zip(cols, cols[1:])]
    kinds = (("moon", "vase", "sun", "house"), ("hill", "sun", "moon", "vase"))
    cs = (("vase", "bell", "crown", "clock"), ("crown", "clock", "vase", "bell"))
    for i, s in enumerate(mids):
        for j, t in enumerate((s, L - s)):
            Y.painting(t, 5.6, 3.3, 4.0, kinds[j][i % 4])
            Y.case(t, cs[j][i % 4])
    Y.door()
    Y.outside(k, rng)
    Y.lights(k, lamps)
