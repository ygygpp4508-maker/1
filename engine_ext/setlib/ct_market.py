"""ct_market: 16편 산골 대장간 마을 장터. 돌길 광장 [-13..13, -10..18], 뒤 가운데-왼쪽 두철의 큰 대장간 (정면 (-7, -9), +y 를 봄,
간판 '두철 대장간', 열린 앞 작업장 안에 화덕 불빛, 두철 서는 자리 (-7, -5)), 오른쪽 단비의 작은 나무 매대 (중심 (5, -2) 윗면 2.4,
단비 자리 (5, -4), 손님 자리 (5, 0)), 둘레 천막 노점, 오른쪽 뒤 물레방아 (14, -13), 둘레 집, 소나무, 뒤로 겹겹이 산과
가운데 뒤 눈 덮인 북쪽 봉우리. 룩: ct_day (또는 ct_dawn / ct_night_red). (engine_ext 2026-12, 직접 모델링)
"""
import math

import ct_kit as K
import sets as S
from sets import Batch, plane


def build(rng, lk):
    night = bool(lk.get("night"))
    m = K.mats()
    lp = []
    plane("ctm_floor", -30, -26, 30, 30, 0.0, K.cobble("ctm_cobble"))
    plane("ctm_ground", -500, -500, 500, 500, -0.04, m["grass"])
    B = Batch("ctm")
    # ---------------- 두철 대장간 (정면 y=-9, 폭 12, 깊이 8, 앞 작업장은 열려 있고 큰 처마)
    dx, fy = -7.0, -9.0
    W, D, H = 12.0, 8.0, 6.0
    cy = fy - D / 2
    B.box((dx, cy, 0.4), (W + 0.3, D + 0.3, 1.0), m["stone"])                  # 돌 밑단 (앞 열린 곳 제외는 아래 마루가 덮음)
    for sx in (-1, 1):                                                         # 옆벽
        B.box((dx + sx * (W / 2 - 0.3), cy, (H + 0.9) / 2), (0.6, D, H - 0.9 + 0.02), m["plaster"])
    B.box((dx, fy - D + 0.3, (H + 0.9) / 2), (W, 0.6, H - 0.9 + 0.02), m["plaster"])  # 뒷벽
    B.box((dx, fy - 0.3, H - 0.9), (W, 0.6, 1.8), m["plaster"])                       # 앞 윗벽 (문 위, 간판 받침)
    B.box((dx, cy + 0.2, 0.95), (W - 1.2, D - 1.0, 0.12), m["wood_old"])              # 작업장 마루 (밑단 윗면 0.9 보다 0.11 위)
    K.prism(B, dx, cy, 0, [(-W / 2, H + 0.01), (W / 2, H + 0.01), (0.0, H + W / 2 * 0.5 + 0.12)], -D / 2, D / 2, m["plaster"])
    ov, t, p = 1.0, 0.4, 0.5
    ax, zl = W / 2 + ov, H - ov * p
    rise = W / 2 * p
    K.prism(B, dx, cy, 0, [(-ax, zl), (0.0, H + rise), (ax, zl), (ax, zl + t), (0.0, H + rise + t * 1.12), (-ax, zl + t)],
            -D / 2 - 0.8, D / 2 + 1.6, m["roof"])
    B.box((dx, cy + 0.4, H + rise + t + 0.08), (0.6, D + 2.6, 0.34), m["wood_dark"])
    for sx in (-1, 1):                                                         # 앞 기둥 (벽 모서리 밖 0.06)
        B.box((dx + sx * (W / 2 - 0.14), fy + 0.06, (H + 0.7) / 2), (0.4, 0.4, H - 0.7), m["wood_dark"])
        B.box((dx + sx * (W / 2 - 0.14), fy - D + 0.18, (H + 0.7) / 2), (0.4, 0.4, H - 0.7), m["wood_dark"])
    B.box((dx, fy + 0.06, H - 1.82), (W - 0.2, 0.56, 0.36), m["wood_dark"])            # 앞 들보 (윗벽 아래)
    # 굴뚝 (지붕 뚫고)
    B.box((dx - 3.4, cy - 1.6, H + 3.3), (1.6, 1.6, 6.0), m["stone_dark"])
    B.box((dx - 3.4, cy - 1.6, H + 6.4), (2.0, 2.0, 0.4), m["stone"])
    # 안: 화덕 (뒤 왼쪽), 모루, 걸린 연장
    fx, fyy = dx - 3.2, fy - D + 2.0
    B.box((fx, fyy, 1.9), (3.4, 2.4, 2.0), m["stone_dark"])
    B.box((fx, fyy + 1.24, 2.1), (1.6, 0.1, 0.9), K.glow("#ff7a2a", 4.5))        # 불 아가리 (돌 앞면 +1.2 에서 0.04 앞)
    B.box((fx, fyy - 0.3, 4.1), (2.6, 1.8, 2.4), m["stone_dark"])                 # 후드
    iron = m["iron"]
    ax0, ay0 = dx + 1.5, fy - 3.4
    B.box((ax0, ay0, 1.45), (1.0, 0.8, 1.0), m["wood_dark"])
    B.box((ax0, ay0, 2.2), (0.5, 0.4, 0.6), iron)
    B.box((ax0, ay0, 2.6), (1.6, 0.6, 0.3), iron)
    for k in range(5):                                                         # 뒷벽에 걸린 두꺼운 검들 (벽 앞면 -16.7+0.3 에서 0.06 앞)
        x = dx + 0.6 + k * 0.9
        B.box((x, fy - D + 0.72, 3.5), (0.3, 0.12, 2.0), M_blade())
        B.box((x, fy - D + 0.76, 2.45), (0.8, 0.2, 0.16), m["brass"])
        B.box((x, fy - D + 0.72, 2.05), (0.16, 0.1, 0.7), m["wood_dark"])
    # 간판 '두철 대장간' (앞 윗벽 앞면 fy 에서: 판 0.06 앞, 글씨는 판 앞면에서 0.06 앞)
    B.box((dx, fy + 0.22, H - 0.5), (6.4, 0.2, 1.3), m["wood"])               # 판 (앞면 fy+0.32)
    B.box((dx, fy + 0.07, H - 0.5), (6.8, 0.2, 1.6), m["wood_dark"])           # 테 (벽에 0.03 파묻힘, 앞면 fy+0.17)
    K.text("두철 대장간", (dx, fy + 0.42, H - 0.52), 0.95, "#f2dca0", emit=0.0)  # 글씨 뒷면 fy+0.37
    # 앞 나무 상자·통·장작
    K.barrel(B, dx + 7.0, fy + 1.2, m, 0.6, 1.3)
    K.crate(B, dx - 6.8, fy + 1.0, 1.2, m, 12.0)
    K.crate(B, dx - 6.6, fy + 2.4, 0.9, m, -10.0)
    for (oy, oz) in ((-0.5, 0.22), (0.0, 0.22), (0.5, 0.22), (-0.25, 0.64), (0.25, 0.64), (0.0, 1.06)):   # 장작 더미
        K.ocyl(B, (dx - 4.4 + oz * 0.3, fy + 1.6 + oy, oz), 0.23, 1.8 + oy * 0.4, m["wood"] if oy else m["wood_old"],
               rot=(0, 90, oy * 8), sides=9)
    # ---------------- 단비 노점 (중심 (5, -2), 윗면 2.4, 폭 3.4, 깊이 1.3): 낡은 작은 매대 + 낮은 천막 하나 (거치대·팻말은 소품)
    sx0, sy0 = 5.0, -2.0
    B.box((sx0, sy0, 1.14), (3.2, 1.1, 2.28), m["wood_old"])
    B.box((sx0, sy0, 2.34), (3.4, 1.3, 0.12), m["wood"])                         # 윗판 (윗면 2.4)
    B.box((sx0, sy0 + 0.64, 1.2), (3.0, 0.08, 0.5), m["wood_dark"])              # 앞 덧댄 판 (몸통 앞면 +0.55 에서 0.05 앞)
    for k, ox in enumerate((-1.75, 1.75)):                                     # 뒤 기둥 둘 + 낡은 천 (기둥 끝은 천 두께 속)
        B.box((sx0 + ox, sy0 - 0.9, 2.45), (0.2, 0.2, 4.9), m["wood_dark"])
    K.obox(B, (sx0, sy0 - 0.2, 4.75), (4.0, 2.0, 0.1), S.mat("ctm_patch", "#a89a7a", 0.9), rot=(-10, 0, 0))
    # ---------------- 둘레 노점 (사람이 다닐 길은 비움)
    K.stall(B, -12.0, 3.0, -90, m, "#c84a3a", "#f0e4c8", "veg", rng=rng)
    K.stall(B, -12.0, 9.5, -90, m, "#3a6aa8", "#f0e4c8", "cloth", rng=rng)
    K.stall(B, 12.0, 4.0, 90, m, "#4a8a4a", "#f0e4c8", "bread", rng=rng)
    K.stall(B, 12.0, 10.5, 90, m, "#d8a030", "#f0e4c8", "pots", rng=rng)
    K.stall(B, 11.0, -5.0, 90, m, "#8a4a8a", "#f0e4c8", "veg", rng=rng)
    for (x, y) in ((-10.0, 6.2), (10.2, 7.3), (9.8, -2.0)):
        K.sack(B, x, y, m, 0.9)
    K.barrel(B, 9.6, 1.0, m, 0.55, 1.3)
    K.crate(B, -9.8, -1.0, 1.1, m, 18.0)
    K.crate(B, -10.2, 0.3, 0.9, m, -6.0)
    # 우물 (왼쪽 앞) (-5, 13)
    B.cone((-6.0, 13.0, -0.1), 1.6, 1.6, 1.3, m["stone"], sides=20)
    B.cone((-6.0, 13.0, -0.1), 1.2, 1.2, 1.36, M_water(), sides=20)           # 물 윗면 1.26? -> 테(1.2) 보다 0.06 위
    for sxx in (-1, 1):
        B.box((-6.0 + sxx * 1.45, 13.0, 1.9), (0.24, 0.24, 2.4), m["wood_dark"])
    K.prism(B, -6.0, 13.0, 0, [(-2.0, 3.0), (2.0, 3.0), (0.0, 3.9), ], -1.0, 1.0, m["roof_brown"])
    # ---------------- 물레방아 + 방앗간 (오른쪽 뒤)
    K.house(B, 18.0, -15.0, 0, w=7.0, d=6.0, h=4.2, lk=lk, lp=lp, m=m, roof="roof_brown")
    pond = M_water()
    B.box((13.2, -15.0, -0.2), (3.2, 6.0, 0.46), m["stone"])                    # 물길 둑 (윗면 0.03)
    B.box((13.2, -15.0, -0.12), (2.6, 5.4, 0.36), pond)                         # 물 (윗면 0.06, 둑 윗면보다 0.03 위)
    K.waterwheel(B, 13.2, -15.0, 0, m, r=3.0, wdt=1.2, rot=8.0)
    K.obox(B, (13.2, -19.2, 6.6), (1.2, 6.0, 0.5), m["wood"], rot=(8, 0, 0))     # 물받이 홈통
    for k in (-1, 1):
        B.box((13.2 + k * 1.1, -20.6, 3.2), (0.3, 0.3, 6.6), m["wood_dark"])
    # ---------------- 둘레 집 (광장 쪽을 봄)
    for (x, y, yaw, w, roof) in ((-22, -12, -90, 8, "roof"), (-22, 0, -90, 7, "roof_brown"), (-22, 11, -90, 8, "roof"),
                                 (22, 0, 90, 8, "roof"), (22, 12, 90, 7, "roof_brown"),
                                 (5, -16, 0, 8, "roof_brown"), (-20.5, -22, 0, 7, "roof_brown"),
                                 (-12, 28, 180, 8, "roof"), (2, 29, 180, 7, "roof_brown"), (16, 27, 180, 8, "roof")):
        K.house(B, x, y, yaw, w=w, d=6.5, h=4.2 + (abs(x + y) % 3) * 0.4, lk=lk, lp=lp, m=m, roof=roof,
                chimney=(x + y) % 2 == 0)
    # ---------------- 나무, 바위, 울타리
    for (x, y, s) in ((-16, -18, 1.3), (-28, -6, 1.5), (-28, 20, 1.4), (28, -8, 1.4), (28, 20, 1.5), (-2, -22, 1.2),
                      (10, -23, 1.4), (-32, -26, 1.6), (32, -24, 1.7), (-16, 22, 1.1), (16, 21, 1.2), (24, -20, 1.3)):
        K.pine(B, x, y, s, m, rot=x * 0.3)
    for k, (x, y, r) in enumerate(((-15.5, -8.0, 0.8), (15.5, -9.5, 0.9), (-15.0, 17.0, 0.7), (14.8, 17.5, 0.8))):
        K.rock(B, x, y, r, m, seed=k)
    K.fence(B, -16.0, -26.0, -16.0, -14.0, m)
    # ---------------- 등 (밤): 가게 앞 기둥 등
    for (x, y) in ((-14.5, -4.0), (14.5, -1.5), (-3.5, 15.5), (8.5, 15.5)):
        B.cone((x, y, -0.1), 0.16, 0.12, 4.0, m["wood_dark"], sides=8)
        B.box((x, y, 4.2), (0.6, 0.6, 0.7), K.lamp(lk, "#ffc070", 4.0))
        B.box((x, y, 4.62), (0.8, 0.8, 0.16), m["wood_dark"])
        if night:
            lp.append((x, y, 3.6, 120.0))
    K.build(B)
    # ---------------- 먼 산 + 북쪽 봉우리 (가운데 뒤, 눈 덮임)
    F = Batch("ctm_far")
    near = K.mountain_mat("ctm_mnear", low="#3e6a3e", mid="#5a6e58", z_rock=50.0, z_snow=300.0)
    K.mountain(F, -70.0, -190.0, 75.0, 50.0, near, rng)
    K.mountain(F, 75.0, -185.0, 80.0, 46.0, near, rng)
    K.mountain(F, -10.0, -440.0, 125.0, 215.0, K.mountain_mat("ctm_peak", low="#4a6a50", mid="#6c7080", z_rock=60.0,
               z_snow=135.0), rng, sides=13, rings=7, rough=0.14, sharp=1.35)
    K.far_mountains(F, rng, K.mountain_mat("ctm_mfar", low="#4e7262", mid="#727888", z_rock=50.0, z_snow=105.0),
                    y0=-320.0, span=900.0, n=12, rmin=80, rmax=120, hmin=60, hmax=110)
    for k in range(10):                                                         # 옆·앞 언덕 숲
        a = rng.uniform(0, 1)
        x = (-1 if k % 2 else 1) * rng.uniform(60, 150)
        K.mountain(F, x, rng.uniform(-60, 120), rng.uniform(35, 55), rng.uniform(18, 32),
                   K.mountain_mat("ctm_hill", low="#4a7a42", mid="#5a7a4a", z_rock=200.0, z_snow=400.0), rng)
    K.build(F, shadows=False)
    # ---------------- 조명
    fire = (1.0, 0.5, 0.18)
    K.lights([(fx, fyy + 2.4, 2.2, 260.0 if night else 120.0)], color=fire, radius=0.5)
    if night:
        K.lights(lp, color=(1.0, 0.7, 0.4), radius=0.3)
        K.lights([(0, 6, 18, 500.0)], color=(1.0, 0.45, 0.4) if lk.get("red") else (0.6, 0.66, 1.0), radius=4.0)



def M_blade():
    return K.M("ctm_blade", "#c4c8d0", 0.28, 0.6)


def M_water():
    return K.M("ctm_water", "#3a6a88", 0.08, 0.7)
