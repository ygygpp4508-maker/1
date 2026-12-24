# -*- coding: utf-8 -*-
"""lv_halldoor: 마왕성 큰 방을 문 쪽으로 본 모습 (32편 engine_ext 2026-12, 전부 직접 모델링, 지어낸 양식, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 뒷벽 앞면 y -12: 아치 문 자리 폭 9, 높이 13 (위는 반지름 4.5 반원), 비어 있음. 문짝은 소품 lv_doors / lv_doors_open 을 (0, -12) 에.
  벽 두께 y -13.4..-12. 문밖은 y -40 까지 평평한 돌 마당(사람들이 달려올 자리), 그 너머 밝은 금빛 하늘과 구름, 낮은 언덕.
- 양옆 돌기둥 줄 x ±12.6, 화로 x ±12.3, 뾰족 천장 꼭대기 z 28. 문 위 불꽃 무늬 둥근 돌판.
- 무대 [-10..10, -10..18] 비움. 앞벽 y 34 (카메라가 넘어가면 숨음, 바닥·기둥은 y 56 까지 이어짐).
룩: lv_halldoor_dark (문 닫힘용), lv_halldoor_open (문밖 빛이 바닥에 길게).
"""
import math

import lv_kitc as H

W, K, M = H.W, H.K, H.M
YB, DW, DH, T = -12.0, 9.0, 13.0, 1.4


def wall(m):
    """아치 구멍이 뚫린 두꺼운 벽 + 돌 문틀."""
    B = K.Batch("lv_dwall")
    x1, z1 = H.WX + 0.5, 46.0                                                             # 뒤에서 오는 햇빛이 문으로만 들어오게 높이 막음
    o = H.door_arch(DW, DH, 32)
    y0, y1 = YB - T, YB
    B.box(((x1 + DW / 2) / 2, (y0 + y1) / 2, (DH - DW / 2) / 2), (x1 - DW / 2, T, DH - DW / 2), m["wx"])
    B.box((-(x1 + DW / 2) / 2, (y0 + y1) / 2, (DH - DW / 2) / 2), (x1 - DW / 2, T, DH - DW / 2), m["wx"])
    a = o[1:-1]
    for i in range(len(a) - 1):                                                           # 반원 위쪽: 세로 띠로 채움
        (xa, za), (xb, zb) = a[i], a[i + 1]
        W.loft(B, [[(xb, y, zb), (xa, y, za), (xa, y, z1), (xb, y, z1)][::-1] for y in (y0, y1)], m["wx"])
    zc = (DH - DW / 2 + z1) / 2
    for s in (-1, 1):
        B.box((s * (x1 + DW / 2) / 2, (y0 + y1) / 2, zc), (x1 - DW / 2, T, z1 - (DH - DW / 2)), m["wx"])
    B.build()
    # 문틀: 두 겹 돌 띠 (문 구멍 바깥쪽으로만)
    B = K.Batch("lv_dframe")
    for g0, g1, d, mt in ((0.0, 1.0, 0.45, m["cap"]), (0.9, 1.7, 0.25, m["trim"])):
        a, b = H.door_arch(DW + 2 * g0, DH + g0, 32), H.door_arch(DW + 2 * g1, DH + g1, 32)
        W.loft(B, [[(p[0], YB - 0.2, p[1]), (p[0], YB + d, p[1]), (q[0], YB + d, q[1]), (q[0], YB - 0.2, q[1])] for p, q in zip(a, b)], mt)
    K.bev(B.build(shadows=False), 0.08)
    # 문 위 둥근 돌판
    B = K.SB("lv_dseal")
    W.torus(B, (0.0, YB + 0.2, 20.0), 2.6, 0.42, m["cap"], "y", 64, 14)
    B.build(shadows=False)
    B = K.Batch("lv_dseal2")
    W.cyl(B, (0.0, YB - 0.2, 20.0), (0, 1, 0), 2.5, 0.5, m["trim"], sides=64)
    H.flame_mark(B, 0.0, YB + 0.36, 18.3, 1.7, m["gold"], 1, 0.2)
    B.build(shadows=False)


def outside():
    """문밖: 돌 마당, 낮은 난간 기둥, 금빛 언덕과 뭉게구름."""
    B = K.Batch("lv_yard")
    B.box((0.0, YB - T - 14.0, -0.5), (44.0, 29.6, 1.0), W.slabs("lv_yardm", ("#e6b878", "#dfae6c", "#ecc286"), "#c08e58", 4.0, 3.4, 0.16, "xy"))
    B.build(shadows=False)
    G = K.SB("lv_ohill")
    for x, y, r, h, c in ((-30.0, -120.0, 44.0, 13.0, "#b9c078"), (32.0, -130.0, 50.0, 15.0, "#c6c884"), (0.0, -165.0, 80.0, 14.0, "#dcd098")):
        W.ball(G, (x, y, -8.0), r, 16.0, h, M("lv_oh" + c[1:], c, 0.95, spec=0.03), 56, 28)
    G.build(shadows=False)
    G = K.SB("lv_ocloud")
    cm = H.sky_glow("lv_ocloudm", "#ffeed2", 1.0)
    for x, z, s in ((11.0, 26.0, 1.0), (-20.0, 38.0, 1.1), (-44.0, 20.0, 1.2), (46.0, 44.0, 1.2)):
        for dx, dz, r in ((0.0, 0.0, 4.6), (-5.4, -1.3, 3.3), (5.6, -1.2, 3.5), (2.6, 2.6, 3.4), (-9.0, -2.4, 2.0), (9.4, -2.4, 2.1)):
            W.ball(G, (x + dx * s, -300.0 + dx * 0.3, z + dz * s), r * s, r * s * 0.6, r * s * 0.86, cm, 32, 20)
    G.build(shadows=False)


def build(rng, lk):
    mood = "open" if lk.get("lv") == "open" else "dark"
    m, md = H.mats(), H.MOOD[mood]
    cols = [-8.4, -0.4, 7.6, 15.6, 23.6, 31.6, 39.6, 47.6]
    H.nave(m, mood, YB, 56.0, cols, 34.0)
    wall(m)
    outside()
    for sx in (-1, 1):
        H.banner(sx * 8.4, YB + 0.12, 14.6, 2.6, 9.6, m)
        for y in (-4.4, 3.6, 11.6, 19.6, 27.6):
            H.brazier(sx * 12.3, y, 3.9, 1.05, m, md["fire"] if y in (-4.4, 3.6, 19.6) else 0.0)
    H.lighting(mood)
    K.area((0.0, YB - 14.0, 22.0), "#ffe0a8", 5200.0, size=16.0)                           # 문밖 마당
    if mood == "open":
        sun = H.S.sun(5.2, 27.0, 180.0, "#ffd27a", 1.6, True)                             # 문으로만 들어와 바닥에 길게 눕는 빛
        sun.name = "lv_doorsun"
        K.area((0.0, YB - 2.4, 6.5), "#ffd890", 900.0, size=8.0, rot=(math.radians(80), 0.0, 0.0))
    else:
        K.light((0.0, YB + 3.0, 15.5), "#d84a5a", 260.0, 1.5)
