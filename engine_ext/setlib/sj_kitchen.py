"""sj_kitchen: 4편 우리 집 부엌 (밤, 호롱불). 흙벽, 아궁이와 가마솥(불빛), 찬장, 소반, 장지문, 창호지 창(달빛).

배우는 원점 주변 (x ±6, y ±4). 벽은 뒤(-y), 왼쪽(-x), 오른쪽(+x). 카메라는 앞(+y) 열린 쪽에서.
룩: sj_lamp (기본). (engine_ext 2026-12)
"""
import sets as S
import sj_kit as J
from sets import Batch, plane


def build(rng, lk):
    floor = J.M("k_floor", "#8a6a4a", 0.9)
    plane("sjk_floor", -60, -60, 60, 60, 0.0, J.M("k_out", "#2a2420", 1.0))
    B = Batch("sjk_room")
    B.box((0, 0, 0.05), (18, 14, 0.1), floor)
    wall = J.M("k_wall", "#c8a87a", 0.95)                     # 흙벽
    post = J.M("post", "#6a4428", 0.8)
    B.box((0, -7, 5), (18, 0.6, 10), wall)
    B.box((-9, 0, 5), (0.6, 14, 10), wall)
    B.box((9, 0, 5), (0.6, 14, 10), wall)
    B.box((0, 0, 10.2), (18.6, 14.6, 0.4), J.M("k_ceil", "#4a3424", 0.9))
    for x in (-9, -3, 3, 9):
        B.box((x, -6.6, 5), (0.5, 0.5, 10), post)
    B.box((0, -6.6, 8.2), (18, 0.5, 0.5), post)
    # 아궁이 + 가마솥 (왼쪽 뒤)
    B.box((-5.5, -5.4, 1.2), (5.0, 2.6, 2.4), J.M("k_stove", "#8a7a6a", 0.95))
    B.box((-5.5, -4.08, 0.8), (1.6, 0.1, 1.0), J.M("k_fire", "#ff7a2a", 0.5, emit=8.0))
    B.box((-5.5, -4.1, 0.55), (1.2, 0.12, 0.3), J.M("k_fire2", "#ffd27a", 0.5, emit=12.0))
    B.cone((-6.3, -5.4, 2.4), 1.0, 1.25, 0.8, J.M("k_pot", "#1e1e22", 0.35), sides=14)
    B.cone((-6.3, -5.4, 3.2), 1.25, 0.3, 0.35, J.M("k_pot", "#1e1e22", 0.35), sides=14)
    B.cone((-4.2, -5.4, 2.4), 0.7, 0.85, 0.6, J.M("k_pot", "#1e1e22", 0.35), sides=12)
    B.box((-5.5, -6.5, 6.5), (0.8, 0.6, 8.0), J.M("k_flue", "#6a5a4a", 0.95))
    # 찬장 (오른쪽 뒤) + 그릇
    B.box((5.5, -6.2, 3.0), (5.0, 1.2, 6.0), J.M("k_cab", "#7a5233", 0.8))
    for k in range(3):
        B.box((5.5, -5.55, 1.4 + k * 1.8), (4.6, 0.1, 0.12), post)
        for j in range(4):
            B.cone((4.0 + j * 1.0, -5.5, 1.5 + k * 1.8), 0.3, 0.38, 0.35, J.M("k_bowl", "#e8e2d4" if j % 2 else "#a8c4c8", 0.4),
                   sides=10)
    # 물동이, 장작, 시래기
    B.cone((-7.6, -2.0, 0.1), 0.6, 0.75, 1.2, J.M("onggi", "#6a4028", 0.4), sides=12)
    for k in range(5):
        B.box((-7.8, 1.5 + k * 0.45, 0.3 + (k % 2) * 0.4), (1.4, 0.4, 0.4), J.M("k_log", "#8a6040", 0.9))
    for k in range(5):
        B.box((-8.5, -3.5 + k * 0.6, 6.5), (0.1, 0.25, 1.6), J.M("k_dry", "#7a8a4a", 0.9))
    # 창호지 창 (달빛) + 장지문
    B.box((8.7, -1.0, 5.2), (0.1, 3.6, 3.0), J.M("k_win", "#cfd8f0", 0.5, emit=1.6))
    for k in range(1, 4):
        B.box((8.62, -2.8 + k * 0.9, 5.2), (0.06, 0.08, 3.0), post)
        B.box((8.62, -1.0, 3.7 + k * 0.75), (0.06, 3.6, 0.08), post)
    B.box((8.7, 3.6, 3.5), (0.12, 3.4, 7.0), J.M("hanji_d", "#f2ead6", 0.7))
    # 소반 (가운데)
    B.cone((0, 0.5, 0.0), 0.12, 0.12, 1.0, post, sides=6)
    B.cone((0, 0.5, 1.0), 1.5, 1.5, 0.15, J.M("soban", "#8a5a30", 0.5), sides=12)
    # 호롱불 (벽 선반)
    B.box((2.6, -6.4, 4.0), (1.2, 0.8, 0.15), post)
    B.cone((2.6, -6.3, 4.1), 0.2, 0.25, 0.35, J.M("k_lampb", "#e8e2d4", 0.4), sides=10)
    B.box((2.6, -6.3, 4.65), (0.12, 0.12, 0.3), J.M("k_flame", "#ffcf6a", 0.5, emit=14.0))
    B.build()
    try:
        import bpy
        for (loc, col, e, r) in (((2.6, -5.6, 4.9), (1.0, 0.7, 0.35), 260.0, 0.3), ((-5.5, -3.4, 1.2), (1.0, 0.45, 0.15), 380.0, 0.6),
                                 ((7.0, -1.0, 5.5), (0.6, 0.7, 1.0), 120.0, 2.0), ((0, 5, 7), (0.9, 0.75, 0.6), 90.0, 4.0)):
            L = bpy.data.lights.new("sjk_light", "POINT")
            L.energy, L.color, L.shadow_soft_size = e, col, r
            ob = bpy.data.objects.new("sjk_light", L)
            bpy.context.scene.collection.objects.link(ob)
            ob.location = loc
    except Exception:
        pass
