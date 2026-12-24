"""hb_field: 한빛중학교 운동장 체육대회 (8편). 흙 운동장(얼룩·발자국 요철), 흰 석회 트랙 라인(타원) + 출발선,
가운데 줄다리기 자리(x 방향, 중앙선 흰 줄), -y 쪽 구령대(계단 + 단상), 뒤로 4층 본관, 좌우 스탠드 계단,
청팀(파랑)/백팀(하양) 천막과 깃발, 축구 골대, 철봉, 플라타너스 줄, 모래밭(엔딩/넘어지는 곳 x 20).
무지개 줄 장식은 쓰지 않음. 룩: hb_noon / hb_dusk. (engine_ext, 2026-12)"""
import math

import school_kit as H
import sand_kit as K
import sets as S
from sets import Batch, plane


def build(rng, lk):
    m = H.mats()
    plane("hb_f_dirt", -110, -60, 110, 70, 0.0, m["dirt"])
    plane("hb_f_out", -900, -900, 900, 900, -0.03, m["grass"])
    B = Batch("hb_f")
    # 트랙 라인 (타원: 직선 + 반원), 레인 2줄
    for lane, (a, r) in enumerate(((36.0, 26.0), (36.0, 30.0))):
        for sx in (-1, 1):
            B.box((0, sx * r, 0.02), (2 * a, 0.35, 0.03), m["line"])
        for cx in (-a, a):
            for k in range(36):
                ang = (k / 36) * math.pi - math.pi / 2
                if cx < 0:
                    ang += math.pi
                B.box((cx + r * math.cos(ang), r * math.sin(ang), 0.02), (0.35, r * math.pi / 36 + 0.1, 0.03), m["line"],
                      math.degrees(ang))
    for k in range(6):
        B.box((-10 + k * 0.0, 26.0 + 0.6 * k * 0, 0.021), (0.0, 0.0, 0.0), m["line"])
    B.box((0, 0, 0.022), (0.4, 14.0, 0.03), m["line"])                                # 줄다리기 중앙선
    for sx in (-1, 1):
        B.box((sx * 6.0, 0, 0.022), (0.25, 10.0, 0.03), m["line"])
    # 구령대 (-y)
    B.box((0, -44, 1.5), (16, 7, 3.0), m["conc"])
    B.box((0, -44, 3.1), (16.6, 7.6, 0.2), m["granite"])
    for k in range(3):
        B.box((0, -40.0 + 0.9 * (2 - k) * 0 + 0.0, 0.5 + k * 1.0), (8, 1.2, 1.0), m["granite"])
    B.box((0, -46.5, 6.0), (16, 0.4, 6.0), m["wall2"])
    B.box((0, -44, 3.8), (2.2, 1.4, 1.4), m["wood"])                                   # 단상(교탁)
    # 천막 (좌 청팀 파랑, 우 백팀 하양) + 그늘 아래 의자줄
    blue = K.cloth_mat("hb_tent_b", "#2f6fc0", "#2a62aa")
    white = K.cloth_mat("hb_tent_w", "#f4f4ef", "#e6e6df")
    for sx, cm in ((-1, blue), (1, white)):
        for k in range(3):
            x = sx * (48 + k * 0.0)
            y = -18 + k * 12
            for dx in (-4.6, 4.6):
                for dy in (-4.6, 4.6):
                    H.cyl(B, (x + dx, y + dy, 0), 0.14, 7.0, m["steel"])
            K.blob_box("hb_tent", (x, y, 7.4), (10.4, 10.4, 0.25), cm, round_=0.08, wobble=0.0, levels=0)
            roof = K.lathe("hb_tentroof", [(7.3, 0), (0.2, 2.4), (0, 2.5)], cm, 4, cap_bottom=False)
            roof.location = (x, y, 7.5)
            roof.rotation_euler = (0, 0, math.radians(45))
            for r in range(2):
                for j in range(4):
                    B.box((x - 3.6 + j * 2.4, y - 2 + r * 3.5, 1.4), (1.6, 1.4, 0.14), H.mat("hb_pchair", "#3a3f4a" if sx < 0 else "#7d848f", 0.5))
                    B.box((x - 3.6 + j * 2.4, y - 2 + r * 3.5, 0.7), (0.12, 0.12, 1.4), m["metal"])
        # 팀 깃발 (깃대 + 한 색 천)
        for k in range(4):
            fx, fy = sx * 40, -30 + k * 14
            H.cyl(B, (fx, fy, 0), 0.12, 10.0, m["steel"])
            K.blob_box("hb_flag", (fx + sx * -1.3 * 0, fy + 1.4, 8.6), (0.08, 2.6, 1.8), cm, round_=0.03, wobble=0.15,
                       seed=k, levels=0)
    # 스탠드 계단 (뒤 양옆)
    for sx in (-1, 1):
        for k in range(4):
            B.box((sx * 62, -40 + 0 * k, 0.6 + k * 1.2), (20, 8 - 1.8 * k, 1.2), m["conc"])
    # 축구 골대 (양 끝)
    for sx in (-1, 1):
        x = sx * 70
        for dy in (-6, 6):
            H.cyl(B, (x, dy, 0), 0.2, 7.0, m["trim"])
        B.box((x, 0, 7.0), (0.4, 12.4, 0.4), m["trim"])
        for k in range(13):
            B.box((x + sx * 2.0, -6 + k, 3.5), (0.04, 0.04, 7.0), H.mat("hb_net", "#e8e8e8", 0.9))
        for k in range(8):
            B.box((x + sx * 2.0, 0, 0.5 + k), (0.04, 12, 0.04), H.mat("hb_net", "#e8e8e8", 0.9))
        B.box((x + sx * 1.0, 0, 7.0), (2.0, 12.4, 0.1), H.mat("hb_net", "#e8e8e8", 0.9))
    # 철봉 + 모래밭
    for k in range(3):
        x = 84 + k * 4
        for dx in (-1.6, 1.6):
            H.cyl(B, (x + dx, 30, 0), 0.15, 3.5 + k, m["steel"])
        B.box((x, 30, 3.5 + k), (3.2, 0.15, 0.15), m["steel"], 0)
    sand = K.sand_mat("hb_sand", "#e0c58f", "#ecd6a6", ripple=False)
    plane("hb_f_sandpit", 14, -6, 28, 6, 0.06, sand)
    B.box((21, -6.2, 0.15), (14.6, 0.4, 0.3), m["granite"])
    B.box((21, 6.2, 0.15), (14.6, 0.4, 0.3), m["granite"])
    B.box((13.8, 0, 0.15), (0.4, 12.8, 0.3), m["granite"])
    B.box((28.2, 0, 0.15), (0.4, 12.8, 0.3), m["granite"])
    # 물 마시는 곳 (스탠드 옆)
    B.box((-40, -50, 1.4), (8, 1.4, 2.8), m["granite"])
    for k in range(4):
        H.cyl(B, (-43 + 2 * k, -50, 2.8), 0.12, 0.6, m["steel"])
    H.build(B, 0.04)
    # 나무줄 (+y 쪽 담 따라, -y 양옆)
    M = K.Merge("hb_f_trees")
    for x in range(-100, 101, 14):
        H.tree(M, x + rng.uniform(-2, 2), 62 + rng.uniform(-2, 2), rng.uniform(16, 22), rng, m)
    for y in range(-40, 50, 16):
        H.tree(M, -102, y, rng.uniform(16, 22), rng, m)
        H.tree(M, 102, y, rng.uniform(16, 22), rng, m)
    for ob in M.build():
        K.subsurf(ob, 1)
    F = Batch("hb_f_fence")
    H.fence(F, m, -110, 110, 68)
    H.build(F, 0.03)
    H.building(m, rng, -80, 80, -66.0, floors=4, face=1, banner=("한빛 체육대회", "다 함께 힘차게"), scale=1.6)
    G = Batch("hb_f_far")
    H.sky_city(G, m, rng, y=-170)
    H.sky_city(G, m, rng, y=170, face=-1)
    G.build()
    H.mountains(rng)
