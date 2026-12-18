"""ilcm_field: 5편 학교 운동장 (능력 체육대회).

배우는 운동장 가운데 (x ±20, y ±14). 뒤(-y): 응원석(4단 계단 + 색 의자, 철제 기둥; 지붕은 비트 소품 stand_roof /
roof_panel 로 따로 놓아 무너지게 함) 그 너머 4층 학교 건물(능력고등학교). 양옆: 천막, 축구 골대(x ±46),
조명탑. 앞(+y): 초록 철망 울타리, 벚나무 줄, 아파트 단지. 흙바닥 + 흰 선(가운데 원, 하프라인, 트랙 레인).
룩: ilcm_day(기본), ilcm_storm, ilcm_purple, ilcm_sunset. (engine_ext 2026-12)
"""
import math

import bpy

import ilcm_kit as K
import proplib
import sets as S
import sets_school as SS
from sets import Batch, plane


def _prop(name, x, y, yaw=0.0, z=0.0, scale=1.0):
    r = proplib.build(name)
    r.location = (x, y, z)
    r.rotation_euler = (0, 0, math.radians(yaw))
    r.scale = (scale, scale, scale)
    return r


def build(rng, lk):
    night = bool(lk.get("night"))
    grass = S.grass_mat("ilf_grass")
    try:
        dirt = S._noise_mat("ilf_dirt", "#c9a87a", "#d6b88c", scale=14.0, rough=0.95, bump=0.12)
    except Exception:
        dirt = K.M("dirt", "#ccab7e", 0.95)
    plane("ilf_grass", -900, -900, 900, 900, 0.0, grass)
    G = Batch("ilf_ground")
    G.box((0, -4, 0.04), (124, 76, 0.08), dirt)                                     # 운동장 흙 (x ±62, y -42..34)
    white = K.M("line", "#f6f4ee", 0.7)
    G.box((0, -4, 0.085), (0.4, 70, 0.01), white)                                    # 하프라인
    for k in range(48):                                                               # 가운데 원
        a = 2 * math.pi * k / 48
        G.box((9 * math.cos(a), 9 * math.sin(a), 0.085), (1.25, 0.4, 0.01), white, math.degrees(a) + 90)
    for sx in (-1, 1):                                                                # 골 에어리어
        G.box((sx * 40, -4, 0.085), (0.4, 30, 0.01), white)
        G.box((sx * 45, 11, 0.085), (10, 0.4, 0.01), white)
        G.box((sx * 45, -19, 0.085), (10, 0.4, 0.01), white)
    G.box((0, 31, 0.085), (118, 0.4, 0.01), white)                                    # 바깥 선
    G.box((0, -39, 0.085), (118, 0.4, 0.01), white)
    for sx in (-1, 1):
        G.box((sx * 59, -4, 0.085), (0.4, 70, 0.01), white)
    G.build(shadows=False)

    B = Batch("ilf_main")
    # 응원석 기둥 (지붕은 비트 소품), 응원석 옆 계단 벽
    for x in (-14.0, -4.5, 4.5, 14.0):
        for y in (-33.6, -45.0):
            B.box((x, y, 5.25), (0.45, 0.45, 10.5), K.M("col", "#7d8790", 0.35))
    # 학교 건물 (4층, 크림색 + 파란 띠, 가운데 시계탑)
    Y0, W, H = -78.0, 130.0, 22.0
    wall, trim = K.M("sch_wall", "#efe6d2", 0.85), K.M("sch_trim", "#3f6fb8", 0.6)
    glass = K.M("sch_glass", "#a8d2ee", 0.2)
    B.box((0, Y0 - 9, H / 2), (W, 18, H), wall)
    for f in range(4):
        z = 2.8 + f * 5.2
        B.box((0, Y0 + 0.1, z - 1.9), (W, 0.4, 0.5), trim)
        for k in range(-12, 13):
            if abs(k) <= 1:
                continue
            B.box((k * 5.0, Y0 + 0.1, z + 0.4), (3.6, 0.3, 2.8), glass)
    B.box((0, Y0 - 6, H + 5), (12, 12, 10), wall)                                    # 시계탑
    B.box((0, Y0 - 6, H + 10.6), (13, 13, 1.2), trim)
    B.cone((0, Y0 + 0.2, H + 5.5), 3.2, 3.2, 0.4, K.M("clock", "#ffffff", 0.4), 24)
    B.build()
    SS.text("능력고등학교", (0, Y0 + 0.4, H - 1.4), 2.6, "#1e3c96")
    # 운동장 바깥: 철망 울타리, 벚나무, 조명탑, 아파트 단지
    T = Batch("ilf_out")
    K.fence(T, -62, 36, 62, 36)
    K.fence(T, -64, 36, -64, -40)
    K.fence(T, 64, 36, 64, -40)
    pink = K.M("cherry", "#ffb3d1", 0.8)
    for x in range(-56, 60, 12):
        K.round_tree(T, x + rng.uniform(-2, 2), 41 + rng.uniform(-1, 1), rng.uniform(1.0, 1.3), rng, pink if (x // 12) % 2 else None)
    for (x, y) in ((-70, -30), (70, -30), (-70, 20), (70, 20)):
        T.box((x, y, 11), (0.8, 0.8, 22), K.M("tower", "#8a939c", 0.4))
        T.box((x, y + (1 if y < 0 else -1), 22.5), (5, 0.6, 3), K.M("tower_lights", "#fffbe8", emit=3.0))
    for i in range(60):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(150, 300)
        K.round_tree(T, math.cos(a) * r, math.sin(a) * r, rng.uniform(1.8, 2.8), rng)
    T.build()
    A = Batch("ilf_apts")
    for i, x in enumerate((-110, -60, -10, 40, 90)):
        K.apartment(A, x, 95, 180, floors=12 + (i % 3) * 2, num="%d동" % (101 + i), night=night, rng=rng)
    for i, (x, y) in enumerate(((-120, -10), (120, -20))):
        K.apartment(A, x, y, 90 if x < 0 else -90, floors=15, num="%d동" % (106 + i), night=night, rng=rng)
    for i, x in enumerate((-150, 150)):
        K.apartment(A, x, -110, 0, floors=16, num="%d동" % (108 + i), night=night, rng=rng)
    A.build()
    # 응원석, 천막, 골대 (proplib 소품을 세트 고정물로)
    _prop("grandstand", 0, -37.0)
    for x, kind in ((-30, "tent_blue"), (-22, "tent_red"), (22, "tent_yellow"), (30, "tent_blue")):
        _prop(kind, x, -26, 0)
    _prop("soccer_goal", -50, -4, -90)
    _prop("soccer_goal", 50, -4, 90)
