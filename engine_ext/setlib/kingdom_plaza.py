"""kingdom_plaza: 청람 왕국 성 앞 광장 (성인식, 군중, 회상). 메타데이터 kingdom_plaza.json.

배우는 원점 주변 돌 광장. 뒤(-y)로 성벽(y -30..-26, 높이 16, 총안), 가운데 성문 아치, 양쪽 원통 탑(원뿔 지붕),
그 뒤로 높은 본성(keep)과 첨탑, 파란 깃발. 광장 위로 색 깃발 줄, 양옆과 뒤(+y)로 집, 나무, 시장 노점.
아주 멀리 눈 덮인 산맥. 룩: day (기본), dusk, night. (engine_ext, 2026-12)
"""
import math

import maze_kit as M
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane

WY0, WY1 = -30.0, -26.0
WH = 16.0


def crenel(B, x0, x1, y, h, m, step=2.4, depth=4.0):
    n = int((x1 - x0) / step)
    for i in range(n):
        if i % 2 == 0:
            B.box((x0 + (i + 0.5) * step, y, h + 1.0), (step, depth, 2.0), m)


def tower(B, x, y, r, h, stone, roof, cap, banner=None):
    B.cone((x, y, 0), r, r, h, stone, sides=10)
    B.cone((x, y, h), r + 0.8, r + 0.8, 1.2, cap, sides=10)
    for k in range(10):
        if k % 2 == 0:
            a = 2 * math.pi * k / 10
            B.box((x + (r + 0.3) * math.cos(a), y + (r + 0.3) * math.sin(a), h + 2.0), (1.6, 1.6, 1.6), cap,
                  yaw=math.degrees(a))
    B.cone((x, y, h + 1.2), r + 1.2, 0.0, r * 2.4, roof, sides=10)
    if banner is not None:
        B.box((x, y, h + 1.2 + r * 2.4 + 1.5), (0.25, 0.25, 3.0), cap)
        B.box((x + 1.0, y, h + 1.2 + r * 2.4 + 2.4), (2.0, 0.1, 1.2), banner)


def mountains(B, rng, snow, rock, y=-420, n=9, spread=900):
    for i in range(n):
        x = -spread / 2 + i * spread / (n - 1) + rng.uniform(-30, 30)
        h = rng.uniform(110, 190)
        r = rng.uniform(90, 140)
        yy = y + rng.uniform(-60, 40)
        B.cone((x, yy, -2), r, 0.0, h, rock, sides=5, rot=rng.uniform(0, 1))
        B.cone((x, yy, h * 0.66), r * 0.34, 0.0, h * 0.34 + 0.5, snow, sides=5, rot=rng.uniform(0, 1))


def build(rng, lk):
    m = M.materials(lk)
    night = m["night"]
    plane("kp_grass", -900, -900, 900, 900, 0.0, m["grass"])
    G = Batch("kp_ground")
    plaza = S.concrete_mat("kp_plaza", "#5f5850" if night else "#cdbfa8")
    G.box((0, 2.0, 0.04), (80, 60, 0.08), plaza)
    G.box((0, 70.0, 0.035), (12, 90, 0.07), S.concrete_mat("kp_road", "#bfb3a0"))
    ring = mat("kp_ring", "#a89a84", 0.9)
    for r in (9.0, 9.6):                                         # 광장 가운데 원형 무늬
        for k in range(36):
            a = 2 * math.pi * k / 36
            G.box((r * math.cos(a), r * math.sin(a), 0.09), (1.7, 0.3, 0.06), ring, yaw=math.degrees(a) + 90)
    G.build(shadows=False)

    stone, cap = m["stone"], m["cap"]
    roof = mat("kp_roof", "#2e5fb8", 0.7)
    blue = mat("kp_blue", "#2e6fd0", 0.7)
    gold = mat("kp_gold", "#e8b83a", 0.4)
    white = mat("kp_white", "#f4f4f4", 0.6)
    B = Batch("kp_castle")
    # 성벽 + 총안 (성문 x -6..6)
    for (x0, x1) in ((-120.0, -6.0), (6.0, 120.0)):
        B.box(((x0 + x1) / 2, (WY0 + WY1) / 2, WH / 2), (x1 - x0, WY1 - WY0, WH), stone)
        B.box(((x0 + x1) / 2, (WY0 + WY1) / 2, WH + 0.3), (x1 - x0, WY1 - WY0 + 0.6, 0.6), cap)
        crenel(B, x0, x1, WY1 - 0.4, WH, cap, depth=1.2)
        B.box(((x0 + x1) / 2, (WY0 + WY1) / 2, 0.6), (x1 - x0 + 0.5, WY1 - WY0 + 0.5, 1.2), m["moss"])
    B.box((0, (WY0 + WY1) / 2, WH + 3.0), (14.0, WY1 - WY0 + 1.0, 6.0), stone)          # 성문 위 들보
    crenel(B, -7.0, 7.0, WY1 + 0.1, WH + 6.0, cap, depth=1.2)
    B.box((0, WY0 - 4.0, 5.0), (12.0, 8.0, 10.0), mat("kp_gatein", "#3a3530", 0.9))      # 성문 안 그늘
    gate = mat("kp_gate", "#6b4428", 0.8)
    for sx in (-1, 1):                                                                   # 열린 나무 문짝
        B.box((sx * 7.4, WY1 + 1.6, 6.0), (3.2, 0.6, 12.0), gate, yaw=sx * 70)
    for z in (2.0, 4.0, 6.0, 8.0, 10.0):                                                 # 내린 쇠창살 끝
        pass
    B.box((0, WY1 + 0.15, 12.6), (12.4, 0.3, 0.8), gold)
    # 벽에 거는 파란 깃발 (흰 검 문장)
    for x in (-34, -20, 20, 34, -60, 60, -86, 86):
        B.box((x, WY1 + 0.15, WH - 4.2), (4.0, 0.2, 7.0), blue)
        B.box((x, WY1 + 0.26, WH - 3.6), (0.5, 0.1, 4.2), white)
        B.box((x, WY1 + 0.26, WH - 2.6), (2.0, 0.1, 0.45), white)
        B.box((x, WY1 + 0.25, WH - 0.7), (4.4, 0.3, 0.4), gold)
    # 탑
    for x in (-12.0, 12.0, -48.0, 48.0, -100.0, 100.0):
        tower(B, x, (WY0 + WY1) / 2, 4.6 if abs(x) < 20 else 5.2, WH + 8.0, stone, roof, cap, blue)
    # 본성 (keep) + 첨탑
    B.box((0, -58.0, 17.0), (46.0, 24.0, 34.0), stone)
    B.box((0, -58.0, 34.3), (47.0, 25.0, 0.6), cap)
    crenel(B, -23.0, 23.0, -46.2, 34.0, cap, depth=1.2)
    win = emit_mat("kp_window", "#ffd98a", 3.0 if night else 0.5)
    for x in (-15, -5, 5, 15):
        for z in (14, 24):
            B.box((x, -45.9, z), (2.2, 0.3, 3.4), win)
    for (x, y, r, h) in ((-23, -46, 5.0, 44.0), (23, -46, 5.0, 44.0), (0, -62, 7.0, 54.0), (-23, -70, 4.5, 40.0),
                         (23, -70, 4.5, 40.0)):
        tower(B, x, y, r, h, stone, roof, cap, blue)
    B.build()

    # 산맥
    R = Batch("kp_far")
    mountains(R, rng, mat("kp_snow", "#f4f7fb", 0.6), mat("kp_rock", "#7d8aa0" if not night else "#3a4256", 0.95))
    mountains(R, rng, mat("kp_snow", "#f4f7fb", 0.6), mat("kp_rock2", "#8f9bb0" if not night else "#465068", 0.95),
              y=480, n=8)
    R.build(shadows=False)

    # 마을: 광장 양옆과 뒤
    Hs = Batch("kp_town")
    spots = [(-48, 0, 270, 1.0), (48, 0, 90, 1.0), (-48, 22, 270, 1.1), (50, 24, 90, 0.9),
             (-22, 50, 0, 1.0), (22, 50, 0, 1.0), (-24, 80, 0, 1.1), (24, 82, 0, 1.0),
             (-66, 52, 270, 1.0), (68, 54, 90, 1.0), (-48, -14, 270, 0.9), (48, -14, 90, 0.9),
             (-80, 20, 270, 1.2), (82, 18, 90, 1.0), (-36, 104, 0, 1.0), (36, 108, 0, 1.0)]
    M.houses(Hs, m, rng, spots, night)
    leaf, trunk = mat("kp_leaf", "#3f9a3a", 0.85), mat("kp_trunk", "#7a4f2c", 0.8)
    for (x, y, s) in ((-34, 14, 1.1), (35, 16, 1.0), (-32, 38, 1.2), (34, 40, 1.1), (-8, 66, 1.0), (9, 72, 1.1),
                      (-54, 86, 1.2), (56, 90, 1.0), (-34, -18, 1.0), (35, -19, 1.1), (-90, 50, 1.3), (92, 52, 1.2)):
        K._round_tree(Hs, x, y, s, leaf, trunk, rng)
    # 시장 노점 (줄무늬 천막)
    cloth = [mat("kp_c1", "#c8303a", 0.8), mat("kp_c2", "#f2d16b", 0.8), mat("kp_c3", "#2e6fd0", 0.8)]
    for i, (x, y) in enumerate(((-30, 4), (-30, 16), (30, 6), (30, 18))):
        Hs.box((x, y, 1.2), (5.0, 3.0, 2.4), m["wood"])
        for k in range(5):
            Hs.box((x - 2.0 + k, y, 5.2 + (0.3 if k % 2 else 0)), (1.0, 4.0, 0.3), cloth[(i + k) % 3])
        for (px, py) in ((-2.4, -1.8), (2.4, -1.8), (-2.4, 1.8), (2.4, 1.8)):
            Hs.box((x + px, y + py, 2.6), (0.3, 0.3, 5.2), m["wood"])
        fruit = mat("kp_fruit%d" % i, ("#e04646", "#f2a33a", "#7ac943", "#f2d16b")[i], 0.6)
        for k in range(4):
            Hs.box((x - 1.6 + k * 1.05, y + 0.6, 2.7), (0.8, 0.8, 0.6), fruit)
    Hs.build()
    # 깃발 줄 (광장 위)
    F = Batch("kp_flags")
    fc = [mat("kp_f%d" % i, c, 0.8) for i, c in enumerate(("#2e6fd0", "#f2d16b", "#f4f4f4", "#c8303a", "#3e7a3a"))]
    rope = mat("kp_rope", "#3a2a20", 0.8)
    for (y, z) in ((-8.0, 11.0), (8.0, 11.5), (-20.0, 12.0)):
        F.box((0, y, z), (70.0, 0.08, 0.08), rope)
        for i in range(46):
            x = -33.75 + i * 1.5
            sag = 1.4 * (1 - (x / 35.0) ** 2)
            F.box((x, y, z - sag - 0.55), (0.9, 0.06, 1.1), fc[i % len(fc)])
    for x in (-35, 35):
        for y in (-8.0, 8.0, -20.0):
            F.box((x, y, 6.0), (0.4, 0.4, 12.0), m["wood"])
    F.build(shadows=False)
    pts = [(x, WY1 + 0.6, 9.0, 0, 1) for x in (-26, -14, 14, 26)]
    M.lanterns(pts, night or lk.get("name") == "dusk", energy=320.0)
    if night:
        M.fill_lights([(-8, 14, 9, 380), (8, 14, 9, 380), (0, 4, 10, 180), (0, -9, 8, 220)])
