"""ng_home: 9편 서연네 집 (방 안 + 툇마루 + 마당 + 돌담 + 바깥 부뚜막).

좌표: 방 바닥 z=1.0 (기단 위). 방 안 x ±8, y -5..+3. 앞(+y 3) 벽은 창호지 미닫이 문 4짝 (밖에서 달빛/그림자가 비침),
툇마루 y 3..5.6 (z 1.0), 마당 y 5.6..19 (z 0), 돌담 y 19.5 (가운데 싸리문), 마당 오른쪽에 부뚜막과 가마솥 (12, 9).
뒤(-y -5) 벽 가운데는 안방 미닫이 (문짝은 소품 ng_slide_door 으로 움직임), 그 뒤 안방은 깜깜함.
잠자리: 이불 세 채 (x -4, 0, 4, 머리 -y). 룩: ng_room (방 안, 기본), ng_night (마당), ng_dusk, ng_morning.
"""
import math

import ng_kit as N
import sets as S
import sj_kit as J
from sets import Batch, plane, cutaway

FZ = 1.0          # 방 바닥 높이
HT = 8.6          # 천장 높이 (바닥 기준 위)


def build(rng, lk):
    night = bool(lk.get("night"))
    dirt = S._noise_mat("ng_dirt", "#6e6658", "#7c7262", scale=14.0, rough=0.95, bump=0.2)
    grass = S._noise_mat("ng_grass", "#3e5034", "#4a5e3c", scale=16.0, rough=0.95, bump=0.15)
    plane("ngh_grass", -500, -500, 500, 500, 0.0, grass)
    G = Batch("ngh_ground")
    G.box((0, 12, 0.04), (34, 16, 0.08), dirt)
    G.box((0, 30, 0.035), (8, 22, 0.07), dirt)
    G.build(shadows=False)

    post = J.M("ng_hpost", "#5a3a26", 0.8)
    wall = J.M("ng_hwall", "#e6dcc6", 0.92)
    jang = S._noise_mat("ng_jangpan", "#c89a52", "#b8873e", scale=3.0, rough=0.35, bump=0.05)   # 기름 먹인 장판
    stone = J.M("gidan", "#a8a49a", 0.95)
    B = Batch("ngh_house")
    B.box((0, -1, FZ / 2), (24, 18, FZ), stone)                                       # 기단
    B.box((0, -1, FZ - 0.05), (16.2, 8.2, 0.1), jang)                                 # 방 바닥 (y -5..3)
    B.box((0, -9, FZ - 0.05), (16.2, 8, 0.1), J.M("ng_anbang_f", "#5a4630", 0.6))      # 안방 바닥
    B.box((0, 4.3, FZ - 0.04), (22, 2.6, 0.16), J.M("maru", "#8a5e38", 0.7))           # 툇마루
    for k in range(11):
        B.box((-10 + k * 2.0, 4.3, FZ + 0.045), (0.06, 2.6, 0.02), J.M("ng_maru_l", "#6a4428", 0.8))
    for (x, y) in ((-8, 3), (8, 3), (-8, -5), (8, -5), (-8, -13), (8, -13), (-11, 5.6), (11, 5.6), (0, -5), (0, -13)):
        B.box((x, y, FZ + HT / 2), (0.55, 0.55, HT), post)
    # 옆벽 (흙벽 + 창호 없음)
    side = []
    S_ = Batch("ngh_side_l")
    S_.box((-8.1, -5, FZ + HT / 2), (0.4, 16, HT), wall)
    side_l = S_.build()
    S_ = Batch("ngh_side_r")
    S_.box((8.1, -5, FZ + HT / 2), (0.4, 16, HT), wall)
    side_r = S_.build()
    cutaway(side_l, (-8.1, 0, 4), (1, 0, 0))
    cutaway(side_r, (8.1, 0, 4), (-1, 0, 0))
    # 뒤 안방 벽 (가운데 미닫이 구멍 x -2.4..2.4, 높이 6.4)
    W = Batch("ngh_back")
    W.box((-5.2, -5, FZ + HT / 2), (5.6, 0.3, HT), wall)
    W.box((5.2, -5, FZ + HT / 2), (5.6, 0.3, HT), wall)
    W.box((0, -5, FZ + 6.4 + (HT - 6.4) / 2), (4.8, 0.3, HT - 6.4), wall)
    W.box((0, -5, FZ + 6.45), (5.0, 0.4, 0.2), post)                               # 문 상인방
    W.box((0, -5, FZ + 0.06), (5.0, 0.4, 0.12), post)                              # 문지방
    back = W.build()
    W = Batch("ngh_anbang")                                                       # 안방 (깜깜한 방)
    W.box((0, -13.2, FZ + HT / 2), (16.4, 0.3, HT), J.M("ng_anbang_w", "#3a3028", 0.95))
    W.box((-8.1, -9, FZ + HT / 2), (0.3, 8.4, HT), J.M("ng_anbang_w", "#3a3028", 0.95))
    W.box((8.1, -9, FZ + HT / 2), (0.3, 8.4, HT), J.M("ng_anbang_w", "#3a3028", 0.95))
    W.build()
    # 천장 (서까래) - 카메라가 위로 가면 숨김
    C = Batch("ngh_ceil")
    C.box((0, -5, FZ + HT + 0.15), (16.6, 16.6, 0.3), J.M("ng_ceil", "#6a5038", 0.9))
    for k in range(9):
        C.box((-8 + k * 2.0, -5, FZ + HT - 0.2), (0.3, 16.4, 0.4), post)
    cutaway(C.build(), (0, 0, FZ + HT), (0, 0, -1))
    # 앞 창호지 미닫이 4짝 (y 3): 아래 머름 + 문짝 (창살 격자) + 문 위 벽
    hanji = N.hanji_door("ng_hanji_front", "#efe6d0")
    lat = J.M("ng_lattice", "#5a3a22", 0.8)
    F = Batch("ngh_front")
    F.box((0, 3.0, FZ + 0.5), (16, 0.35, 1.0), post)                              # 머름
    F.box((0, 3.0, FZ + 7.4 + (HT - 7.4) / 2), (16, 0.3, HT - 7.4), wall)
    F.box((0, 3.0, FZ + 7.35), (16, 0.4, 0.22), post)
    for i in range(4):
        cx = -6 + i * 4.0
        F.box((cx, 3.0, FZ + 4.2), (3.9, 0.06, 6.3), hanji)
        for g in range(1, 7):                                                     # 가로 살
            F.box((cx, 3.0, FZ + 1.05 + g * 0.9), (3.9, 0.14, 0.07), lat)
        for g in range(-2, 3):                                                    # 세로 살
            F.box((cx + g * 0.78, 3.0, FZ + 4.2), (0.07, 0.14, 6.3), lat)
        F.box((cx - 1.92, 3.0, FZ + 4.2), (0.14, 0.2, 6.4), post)                 # 문틀
        F.box((cx + 1.92, 3.0, FZ + 4.2), (0.14, 0.2, 6.4), post)
        F.box((cx, 3.0, FZ + 1.04), (3.9, 0.2, 0.14), post)
        F.box((cx, 3.0, FZ + 7.3), (3.9, 0.2, 0.14), post)
    F.box((3.4, 3.12, FZ + 3.6), (0.12, 0.2, 0.8), J.M("ng_iron", "#2a2c30", 0.5))  # 문고리
    F.box((2.0, 2.8, FZ + 3.9), (3.0, 0.16, 0.22), J.M("ng_bolt", "#7a5233", 0.7))  # 빗장 (안쪽)
    front = F.build()
    # 지붕 (초가, 마당 쪽에서 보일 때)
    R = Batch("ngh_roof")
    straw = J.M("straw", "#a8884e", 0.95)
    straw2 = J.M("straw2", "#94763e", 0.95)
    z = FZ + HT + 0.3
    for (sx, sy, sz, m_) in ((25, 21, 0.9, straw2), (24, 20, 1.0, straw), (22, 17, 1.0, straw), (19, 13, 0.9, straw), (15, 8, 0.7, straw2)):
        R.box((0, -5, z + sz / 2), (sx, sy, sz), m_)
        z += sz * 0.92
    cutaway(R.build(), (0, 0, FZ + HT), (0, 0, -1))
    # 방 안 살림: 이불 세 채, 호롱 (꺼짐), 반닫이 장, 옷걸이 횃대
    B2 = Batch("ngh_props")
    for (x, col) in ((-4.2, "#8a3a34"), (0.0, "#3a4a6a"), (4.2, "#6a5a3a")):
        L = J.Local(B2, x, -0.6, 0)
        L.box(0, 0, FZ + 0.1, 3.2, 6.4, 0.2, J.M("ng_yo", "#d8d0bc", 0.95))
        L.box(0, 0.6, FZ + 0.32, 3.0, 4.6, 0.3, J.M("ng_ibul_" + col, col, 0.9))
        L.box(0, -2.5, FZ + 0.4, 1.6, 0.8, 0.5, J.M("ng_pillow", "#d4cab2", 0.95))
    B2.box((-6.6, -4.2, FZ + 1.4), (2.4, 1.2, 2.8), J.M("ng_bandaji", "#5a3a22", 0.6))      # 반닫이
    B2.box((-6.6, -3.58, FZ + 1.9), (0.5, 0.04, 0.4), J.M("ng_brass", "#a88a4a", 0.4))
    B2.box((6.4, -4.7, FZ + 5.6), (3.0, 0.12, 0.12), post)                              # 횃대
    B2.box((6.0, -4.6, FZ + 4.6), (1.4, 0.1, 2.0), J.M("ng_cloth", "#7a8a9a", 0.9))
    B2.cone((-6.8, 1.6, FZ), 0.3, 0.35, 0.5, J.M("ng_lampb", "#c8c0b0", 0.5), sides=10)    # 호롱 (꺼짐)
    B2.build()
    # 마당: 돌담 + 싸리문, 장독대, 부뚜막과 가마솥, 디딤돌, 빨랫줄
    Y = Batch("ngh_yard")
    J.stone_wall(Y, -17, 19.5, -2.4, 19.5, 2.6, rng)
    J.stone_wall(Y, 2.4, 19.5, 17, 19.5, 2.6, rng)
    J.stone_wall(Y, -17, 19.5, -17, 0, 2.6, rng)
    J.stone_wall(Y, 17, 19.5, 17, 0, 2.6, rng)
    moss = J.M("ng_moss", "#3e5a30", 0.95)
    for k in range(12):
        Y.box((-16 + k * 1.3 if k < 6 else 4 + (k - 6) * 2.0, 19.5, 2.95), (1.1, 1.0, 0.18), moss)
    for k in range(8):                                                            # 싸리문 (가는 가지 엮음)
        Y.box((-2.0 + k * 0.57, 19.6, 1.6), (0.12, 0.12, 3.2), J.M("ng_ssari", "#8a7a5a", 0.95))
    Y.box((0, 19.6, 2.6), (4.6, 0.14, 0.14), J.M("ng_ssari", "#8a7a5a", 0.95))
    Y.box((0, 19.6, 0.9), (4.6, 0.14, 0.14), J.M("ng_ssari", "#8a7a5a", 0.95))
    Y.box((0, 6.4, 0.25), (2.6, 1.4, 0.5), stone)                                  # 디딤돌
    J.jangdok(Y, -12, 14, rng, n=6)
    # 부뚜막 + 가마솥 (아침 밥 짓는 곳)
    Y.box((12, 9, 1.2), (5.0, 3.0, 2.4), J.M("ng_stove", "#8a7a6a", 0.95))
    Y.box((12, 7.45, 0.7), (1.4, 0.1, 0.9), J.M("ng_hole", "#140e0a", 1.0))
    Y.cone((11.0, 9, 2.4), 1.0, 1.25, 0.8, J.M("ng_pot", "#1e1e22", 0.35), sides=16)
    Y.cone((11.0, 9, 3.2), 1.25, 0.3, 0.35, J.M("ng_pot", "#1e1e22", 0.35), sides=16)
    Y.box((13.6, 9, 4.4), (0.8, 0.8, 4.0), J.M("ng_flue", "#6a5a4a", 0.95))
    for k in range(5):
        Y.box((15.6, 6 + k * 0.5, 0.3 + (k % 2) * 0.45), (1.6, 0.45, 0.45), J.M("ng_logs", "#7a5a3e", 0.9))
    for (x, y) in ((-15.5, 8), (-6, 8)):
        Y.box((x, y, 3.0), (0.2, 0.2, 6.0), post)
    Y.box((-10.75, 8, 5.6), (9.5, 0.04, 0.04), J.M("ng_line", "#c8c0b0", 0.9))
    Y.build()
    # 골목 너머 이웃집, 소나무, 산
    O = Batch("ngh_out")
    J.hanok(O, -26, 30, 180, 11, 8, "choga", night, True, rng)
    J.hanok(O, 22, 32, 180, 11, 8, "giwa", night, False, rng)
    J.stone_wall(O, -16, 24, 16, 24, 2.4, rng)
    for (x, y, s) in ((-24, -16, 1.3), (22, -18, 1.4), (-30, 10, 1.1), (30, 12, 1.2), (6, -24, 1.5)):
        N.pine(O, x, y, s)
    hill = J.M("ng_hill", "#28362c", 0.95)
    for (x, y, r, h) in ((-120, -80, 70, 34), (110, -90, 80, 38), (0, -150, 90, 50)):
        O.cone((x, y, -1), r, r * 0.35, h, hill, sides=11)
    O.build()
    if night:
        N.moon(loc=(60, 260, 90))
        # 달빛: 마당 쪽 위에서 창호지 문을 비춤 -> 마루에 선 사람 그림자가 문에 또렷이
        import bpy
        sp = bpy.data.lights.new("ng_moonspot", "SPOT")
        sp.energy = 30000.0
        sp.color = (0.62, 0.72, 1.0)
        sp.spot_size = math.radians(42)
        sp.spot_blend = 0.3
        sp.shadow_soft_size = 0.15
        ob = S._link(bpy.data.objects.new("ng_moonspot", sp))
        ob.location = (2, 24, 9)
        from mathutils import Vector
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = (Vector((0, 3, FZ + 3.8)) - Vector(ob.location)).to_track_quat("-Z", "Y")
        # 방 안: 아주 약한 푸른 채움 (얼굴이 보이게), 그림자 없음
        N.lights([(0, -2.5, FZ + 6.5, 160), (-4, -1.0, FZ + 3.0, 40), (4, -1.0, FZ + 3.0, 40)], color=(0.55, 0.65, 1.0),
                 radius=3.0, shadow=False)
        N.lights([(0, 14, 8, 300)], color=(0.6, 0.7, 1.0), radius=5.0, shadow=False)      # 마당 채움
        N.fog_field(rng, -20, 20, 21, 60, n=8, hmin=3.0, hmax=6.0, density=0.45, color="#7c8aa2", layers=False, emit=0.35)
        N.fog_card("ngh_fogfloor", (0, 36, 0.6), 80, 40, 0, "#7c8aa2", 0.3, scale=0.04, seed=3, flat=True, emit=0.35)
    else:
        N.fog_field(rng, -20, 20, 22, 60, n=6, hmin=3.0, hmax=6.0, density=0.35, color="#c4cad0", layers=False, emit=0.6)
