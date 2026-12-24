# -*- coding: utf-8 -*-
"""mg_gymdoor: 같은 강당을 문 쪽으로 본 모습 (32편 engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 뒷벽 앞면 y -14, 벽 두께 1.0 (y -15..-14): 네모 문 자리 폭 8, 높이 9 는 비어 있음. 문짝은 소품 mg_doors / mg_doors_open 을 (0, -14) 에.
- 문 위 높은 아치 창 세 개. 문밖은 y -42 까지 평평한 밝은 마당 (z 0), 그 뒤 나무와 크림색 학교 건물.
- 옆벽 x ±12.4, 천장 z 22. 무대 [-10..10, -12..18] 비움. 앞벽 y 28 (카메라가 넘어가면 숨음, 바닥·옆벽은 y 46 까지).
룩: mg_gymdoor_day.
"""
import math

import kw_kitb as T
import mg_kitc as H

W, K, M = H.W, H.K, H.M
YB, DW, DH = -14.0, 8.0, 9.0


def outside(m):
    B = K.Batch("mg_yard")
    B.box((0.0, -29.0, -0.5), (90.0, 28.4, 1.0), M("mg_sand", "#dcc08c", 0.95, spec=0.05))
    B.box((0.0, -82.0, -0.62), (240.0, 80.0, 1.0), M("mg_lawn", "#9ccb78", 0.95, spec=0.05))
    # 학교 건물: 크림 벽, 초록 지붕, 큰 창
    B.box((13.0, -58.0, 7.0), (30.0, 9.0, 14.4), M("mg_sch", "#f3e6cc", 0.9, spec=0.1))
    B.box((13.0, -58.0, 14.8), (32.0, 11.0, 1.4), m["green"])
    for x in (1.6, 6.2, 10.8, 15.4, 20.0, 24.6):
        for z in (3.6, 9.2):
            B.box((x, -53.6, z + 0.6), (3.0, 0.5, 3.2), M("mg_schw", "#8cbcd4", 0.4, spec=0.4))
    B.build(shadows=False)
    T.trees("mg_tr", [(-9.0, -48.0, 1.9), (-19.0, -52.0, 2.2), (-2.6, -56.0, 1.7), (9.6, -46.5, 1.35), (24.0, -48.0, 2.0)], 0.0)
    T.hills("mg_hl", [(-46.0, -150.0, 60.0, 17.0), (40.0, -165.0, 70.0, 19.0), (0.0, -185.0, 90.0, 15.0)])


def build(rng, lk):
    m = H.mats()
    H.hall(m, "door", YB - 0.0, 46.0, 28.0)
    hi = [(-7.6, 3.6, 12.0, 18.8, True), (7.6, 3.6, 12.0, 18.8, True)]
    H.wall("mg_dw", "x", YB, 1, -H.X - 1.0, H.X + 1.0, 60.0, [(0.0, DW + 0.5, -0.4, DH + 0.25, False)] + hi, m["wall"], 1.0, shadows=True)
    B = K.Batch("mg_shade")                                                                         # 높은 창으로는 햇빛이 새지 않게 (화면에는 안 보이는 가림판)
    B.box((0.0, YB - 1.8, 36.0), (2 * H.X + 4.0, 0.3, 51.0), m["wall"])
    for o in B.build():
        o.visible_camera = o.visible_diffuse = o.visible_glossy = False
    B = K.Batch("mg_dwf")
    for c, w, za, zb, _ in hi:
        H.frame(B, "x", YB, 1, c, w, za, zb, m["white"], m["trim"])
    for s in (-1, 1):                                                                              # 문틀 (구멍 바깥쪽으로만)
        B.box((s * (DW / 2 + 0.5), YB + 0.0, DH / 2 + 0.35), (1.0, 0.9, DH + 0.9), m["trim"])
        B.box((s * (H.X + DW / 2 + 0.9) / 2, YB + 0.02, 1.95), (H.X - DW / 2 - 0.9, 0.3, 4.3), m["green"])
        B.box((s * (H.X + DW / 2 + 0.9) / 2, YB + 0.08, 4.2), (H.X - DW / 2 - 0.9, 0.44, 0.4), m["trim"])
    B.box((0.0, YB + 0.04, DH + 0.5), (DW + 2.8, 1.1, 1.0), m["trim"])
    B.box((0.0, YB + 0.08, DH + 1.15), (DW + 3.6, 1.3, 0.36), m["gold"])
    B.build(shadows=False)
    G = K.SB("mg_clock")                                                                            # 둥근 벽시계 (숫자 없음, 굵은 바늘)
    W.torus(G, (0.0, YB + 0.25, 15.2), 2.0, 0.34, m["trim"], "y", 56, 14)
    G.build(shadows=False)
    B = K.Batch("mg_clockf")
    W.cyl(B, (0.0, YB - 0.2, 15.2), (0, 1, 0), 1.95, 0.45, m["white"], sides=64)
    ink = M("mg_ink", "#4c4038", 0.7, spec=0.1)
    for k in range(4):
        a = math.pi / 2 * k
        B.box((1.5 * math.cos(a), YB + 0.3, 15.2 + 1.5 * math.sin(a)), (0.34, 0.16, 0.34), m["green"])
    B.box((0.0, YB + 0.34, 15.85), (0.24, 0.2, 1.4), ink)
    B.box((-0.45, YB + 0.42, 15.2), (1.1, 0.2, 0.26), ink)
    B.build(shadows=False)
    outside(m)
    for y, z, sag, i0 in ((-10.6, 19.6, 1.3, 0), (3.4, 19.8, 1.4, 2), (13.4, 19.8, 1.5, 4), (23.4, 19.8, 1.5, 1), (33.0, 19.8, 1.5, 3)):
        H.swag(H.X - 0.1, -H.X + 0.1, y, z, sag, i0, 11, 1.5, 1.7)
    G = K.SB("mg_bals")
    H.balloons(G, 11.1, -12.2, 1.0, 1)
    H.balloons(G, -11.1, -12.4, 1.0, 3)
    G.build()
    for x, y, yaw, s, k in ((-11.15, -8.6, 10.0, 0.95, 0), (11.15, -3.0, -10.0, 0.95, 3), (11.2, 12.0, 6.0, 0.95, 1)):
        H.carton(x, y, yaw, m, s, k)
    with K.cut((0.0, 28.0, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("mg_front")
        B.box((0.0, 28.5, 11.0), (2 * H.X + 1.2, 1.0, 22.8), m["wall"])
        B.box((0.0, 27.99, 1.95), (2 * H.X - 0.4, 0.3, 4.3), m["green"])
        B.build(shadows=False)
    H.lighting("door")
    H.S.sun(1.6, 27.0, 174.0, "#ffe6ac", 1.4, True).name = "mg_doorsun"                             # 문으로 들어와 바닥에 눕는 햇살
    K.area((0.0, YB - 1.4, 5.0), "#fff2d4", 180.0, size=7.0, rot=(math.radians(80), 0.0, 0.0))
