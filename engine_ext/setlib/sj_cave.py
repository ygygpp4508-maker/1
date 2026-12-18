"""sj_cave: 4편 산지기 몸속 숨은 마을 + 목구멍 터널.

몸속 거대한 동굴 (반지름 약 55, 높이 40): 천장 바위 틈으로 햇빛 기둥, 푸른 발광 버섯 가로등, 계단식 밭, 초가 10여 채,
우물, 빨래줄, 장독대, 따뜻한 등불. 터널(목구멍)은 +y 쪽 (y 30..90) 으로 길게, 벽에 푸른 버섯과 돌계단.
배우는 원점 (동굴 마당 x ±16, y ±12) 또는 터널 안 (x 0, y 40..80).
룩: sj_cave (기본). (engine_ext 2026-12)
"""
import math

import sets as S
import sj_kit as J
from sets import Batch, plane, emit_mat


def mushroom(B, x, y, s=1.0, z=0.0):
    B.cone((x, y, z), 0.22 * s, 0.18 * s, 1.6 * s, J.M("mush_stem", "#e8e0d0", 0.7), sides=8)
    B.cone((x, y, z + 1.5 * s), 0.9 * s, 0.15 * s, 0.7 * s, J.M("mush_cap", "#5ae0ff", 0.4, emit=5.0), sides=10)
    B.cone((x, y, z + 1.4 * s), 0.6 * s, 0.9 * s, 0.12 * s, J.M("mush_under", "#2aa8d8", 0.4, emit=3.0), sides=10)


def build(rng, lk):
    dirt, grass, field = J.ground_mats(False)
    plane("sjc_floor", -400, -400, 400, 400, 0.0, J.M("c_floor", "#6a5040", 0.95))
    B = Batch("sjc")
    B.box((0, 0, 0.04), (40, 30, 0.08), dirt)
    rockc = [J.M("c_rock1", "#6e5a4c", 0.95), J.M("c_rock2", "#7e6a5a", 0.95), J.M("c_rock3", "#5e4c40", 0.95)]
    # 동굴 벽: 둥글게 둘러싼 바위 (안쪽으로 기울며 천장이 됨), 터널 입구(+y) 비움
    for ring in range(9):
        z = ring * 5.0
        r = 58 - ring * ring * 0.55
        n = 34
        for j in range(n):
            a = 2 * math.pi * j / n
            if ring < 3 and abs(a - math.pi / 2) < 0.16:
                continue                                                   # 터널 입구
            x, y = r * math.cos(a), r * math.sin(a)
            B.box((x, y, z + 2.5), (12, 6 + ring * 0.4, 5.4), rockc[(j + ring) % 3], yaw=math.degrees(a) + 90)
    # 천장 (틈 몇 개 남김: 햇빛)
    for j in range(60):
        x, y = rng.uniform(-30, 30), rng.uniform(-30, 30)
        if any(math.hypot(x - cx, y - cy) < 6 for (cx, cy) in ((-8, -4), (12, 6), (2, -18))):
            continue
        B.box((x, y, 46 + rng.uniform(-1, 2)), (rng.uniform(8, 12), rng.uniform(8, 12), 4), rockc[j % 3], yaw=rng.uniform(0, 90))
    # 햇빛 기둥 (반투명 발광)
    beam = emit_mat("sjc_beam", "#fff2c8", 0.9, alpha=0.08)
    beam["no_haze"] = True
    for (cx, cy, r) in ((-8, -4, 3.2), (12, 6, 2.6), (2, -18, 2.4)):
        B.cone((cx, cy, 0.1), r * 1.3, r, 46, beam, sides=12)
        B.cone((cx, cy, 0.06), r * 1.4, r * 1.4, 0.05, J.M("c_sunspot", "#f8e8b0", 0.7, emit=1.5), sides=16)
    # 집과 밭
    homes = [(-26, -4, 90, 10, 7), (-24, 16, 90, 9, 7), (26, -2, -90, 10, 7), (24, 18, -90, 9, 7), (-12, -22, 0, 10, 7),
             (12, -24, 0, 10, 7), (-34, -24, 45, 9, 6), (34, -22, -45, 9, 6), (0, -36, 0, 11, 7)]
    for (x, y, yaw, w, d) in homes:
        J.hanok(B, x, y, yaw, w, d, "choga", True, True, rng)
    J.terraces(B, -36, 26, 135, steps=4, w=18, d=5)
    J.terraces(B, 36, 26, -135, steps=4, w=18, d=5)
    J.jangdok(B, 16, 8, rng, n=6)
    J.laundry(B, -18, 6, -8, 3.2)
    # 우물
    B.cone((6, -8, 0), 1.6, 1.6, 1.2, J.M("dol1", "#9a958a", 0.95), sides=12)
    B.cone((6, -8, 1.15), 1.2, 1.2, 0.1, J.M("c_water", "#3a6a8a", 0.1), sides=12)
    for sx in (-1, 1):
        B.box((6 + sx * 1.4, -8, 2.2), (0.25, 0.25, 2.4), J.M("post", "#7a5233", 0.8))
    B.box((6, -8, 3.4), (3.2, 0.3, 0.3), J.M("post", "#7a5233", 0.8))
    # 버섯 가로등 + 등불 줄
    for (x, y) in ((-16, -10), (16, -12), (-18, 10), (18, 10), (-6, 14), (8, 16), (0, 22), (-30, 8), (30, 8)):
        mushroom(B, x, y, rng.uniform(1.0, 1.6))
    for j in range(16):
        a = 2 * math.pi * j / 16
        mushroom(B, 44 * math.cos(a), 44 * math.sin(a), rng.uniform(1.4, 2.6))
    pass  # 오색 천 줄 제거: J.flag_line(B, -20, 12, 20, 12, z=7.0)
    # 목구멍 터널: y 28 -> 90, 둥근 단면을 상자로, 바닥 돌계단, 벽에 버섯
    for k in range(32):
        y = 28 + k * 2.0
        for j in range(12):
            a = math.pi * j / 11
            x, z = 7.5 * math.cos(a), 7.5 * math.sin(a)
            B.box((x, y, z + 0.5), (2.6, 2.2, 2.6), rockc[(j + k) % 3], yaw=0)
        B.box((0, y, 0.25 + k * 0.08), (5.0, 2.0, 0.5), J.M("s_step", "#8a7a6a", 0.95))
        if k % 3 == 0:
            for sx in (-1, 1):
                mushroom(B, sx * 5.2, y, 0.7, z=0.3)
                B.box((sx * 6.4, y + 1.0, 3.2 + (k % 2)), (0.4, 0.4, 0.4), J.M("mush_cap", "#5ae0ff", 0.4, emit=5.0))
    B.build()
    try:
        import bpy
        for (loc, col, e) in (((0, 0, 14), (1.0, 0.75, 0.5), 2600.0), ((-20, 6, 8), (1.0, 0.6, 0.3), 900.0),
                              ((20, 6, 8), (1.0, 0.6, 0.3), 900.0), ((0, 50, 5), (0.4, 0.85, 1.0), 900.0),
                              ((0, 72, 5), (0.4, 0.85, 1.0), 700.0), ((0, -24, 8), (1.0, 0.65, 0.35), 900.0)):
            L = bpy.data.lights.new("sjc_light", "POINT")
            L.energy, L.color, L.shadow_soft_size = e, col, 3.0
            ob = bpy.data.objects.new("sjc_light", L)
            bpy.context.scene.collection.objects.link(ob)
            ob.location = loc
    except Exception:
        pass
