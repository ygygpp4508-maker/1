"""ct_peak: 16편 북쪽 산 봉우리 봉인석 터. 봉인석 자리 (0, -6) (지름 4 높이 12 의 봉인석 소품이 섬): 둥근 돌 단 (윗면 0.05,
반지름 3.4) + 둘레에 붉게 빛나는 봉인 문양 띠 (단 위 0.05), 뒤로 반원으로 선 거대한 선돌 여섯 (반지름 9, 높이 7~11, 둘은 부러짐),
앞 평평한 바위 마당 [-10..10, -2..16], 둘레는 울퉁불퉁한 바위 낭떠러지, 그 아래 구름 바다(불투명 덩어리)와 낮은 산봉우리들.
룩: ct_night_red (마왕), ct_dawn (해 뜰 때). 키 ct_runes_off: 봉인 문양 빛 끄기 (봉인이 풀린 뒤). (engine_ext 2026-12, 직접 모델링)
"""
import math

import ct_kit as K
import sets as S
from sets import Batch, plane


def build(rng, lk):
    m = K.mats()
    red = bool(lk.get("red"))
    dawn = not lk.get("night")
    rockf = K.N("ctp_floor", "#6a6466", "#76706e", 3.5, 0.9, 0.08, 3.0)
    # 봉우리 윗면: 바닥 [-22..22, -24..24] (그 밖은 아래로 떨어짐)
    plane("ctp_floor", -22, -24, 22, 24, 0.0, rockf)
    B = Batch("ctp")
    # ---------------- 봉인석 단 (0, -6)
    cx, cy = 0.0, -6.0
    B.cone((cx, cy, -0.2), 4.4, 4.2, 0.3, m["stone"], sides=40)                          # 아래 단 (윗면 0.1)
    B.cone((cx, cy, -0.2), 3.4, 3.4, 0.45, m["stone_dark"], sides=40)                     # 가운데 단 (윗면 0.25)
    rune = K.glow("#ff3a2a", 2.6) if not lk.get("ct_runes_off") else K.M("ctp_rune_off", "#4a2a2a", 0.8)
    for k in range(16):                                                                    # 봉인 문양 (아래 단 위 0.05, 조각들)
        a = 2 * math.pi * k / 16
        r = 3.9
        B.box((cx + r * math.cos(a), cy + r * math.sin(a), 0.12), (0.5, 0.18 if k % 2 else 0.34, 0.1), rune,
              math.degrees(a) + 90)
    B.box((cx, cy + 4.9, -0.05), (3.2, 1.2, 0.2), m["stone"])                               # 앞 디딤돌 (윗면 0.05)
    # ---------------- 선돌 여섯 (뒤 반원, 반지름 9)
    for k in range(6):
        a = math.radians(200 + k * 28)
        x, y = cx + 9.5 * math.cos(a), cy + 9.5 * math.sin(a) * 0.8
        broken = k in (1, 4)
        h = rng.uniform(3.5, 4.5) if broken else rng.uniform(7.5, 11.0)
        yaw = math.degrees(a) + 90
        tilt = (rng.uniform(-6, 6), rng.uniform(-8, 8), yaw) if broken else (0.0, 0.0, yaw)
        K.obox(B, (x, y, h / 2 - 0.3), (1.8, 1.2, h + 0.6), m["stone"], rot=tilt)
        if broken:
            K.rock(B, x + rng.uniform(1.5, 2.2), y + rng.uniform(0.5, 1.5), 0.9, m, seed=k)
        else:
            K.obox(B, (x, y, h - 0.15), (2.1, 1.4, 0.4), m["stone_dark"], rot=(0, 0, yaw))       # 머릿돌
            # 선돌 앞면(가운데 쪽, 돌 면 0.6)에 새긴 빛나는 금: 0.04 파묻고 0.08 앞으로
            nx, ny = -math.cos(a), -math.sin(a)
            B.box((x + nx * 0.64, y + ny * 0.64, h * 0.55), (0.24, 0.16, h * 0.4), rune, yaw)
    # ---------------- 바위 낭떠러지 테두리 (마당 둘레, 앞쪽 +y 는 낮게 두어 시야를 막지 않음)
    for k in range(40):
        a = 2 * math.pi * k / 40
        rx, ry = 22.0, 24.0
        x, y = rx * math.cos(a), ry * math.sin(a)
        front = y > 14
        r = rng.uniform(1.2, 2.0) if front else rng.uniform(2.5, 4.5)
        K.rock(B, x, y, r, m, z=-0.6, seed=100 + k, flat=0.55 if front else 0.9, dark=k % 3 == 0)
    for k in range(14):                                                                  # 마당 안 작은 바위
        x, y = rng.uniform(-18, 18), rng.uniform(-20, 20)
        if abs(x) < 11 and -12 < y < 17:
            continue
        K.rock(B, x, y, rng.uniform(0.6, 1.4), m, seed=200 + k)
    # 말라 죽은 나무 둘
    for (x, y, s) in ((-15.0, -12.0, 1.0), (14.0, -15.0, 1.2)):
        B.cone((x, y, -0.2), 0.4 * s, 0.22 * s, 5.0 * s, m["wood_dark"], sides=7)
        K.obox(B, (x + 0.9 * s, y, 3.8 * s), (0.16 * s, 0.16 * s, 2.4 * s), m["wood_dark"], rot=(0, 40, 0))
        K.obox(B, (x - 0.8 * s, y, 3.2 * s), (0.14 * s, 0.14 * s, 2.0 * s), m["wood_dark"], rot=(0, -50, 0))
    K.build(B)
    # ---------------- 봉우리 몸통 (마당 아래로 퍼지는 바위 산) + 구름 바다 + 낮은 봉우리들
    F = Batch("ctp_far")
    body = K.mountain_mat("ctp_body", low="#4a464c", mid="#5a565c", snow="#d8dce4", z_rock=-20.0, z_snow=500.0)
    K.ball(F, (0.0, 0.0, -12.3), 30.0, 32.0, 12.0, body, seg=24, rings=10, jitter=0.03, seed=5)   # 마당 아래 바위 몸통 (윗면 -0.3)
    for k in range(18):
        a = 2 * math.pi * k / 18
        r = 30.0
        x, y = r * math.cos(a), r * math.sin(a)
        K.ball(F, (x, y, -16.0), 13.0, 13.0, 15.0, K.M("ctp_cliff", "#4e4a50", 0.92), seg=10, rings=7, jitter=0.1, seed=k)
    cloud = K.M("ctp_cloud", "#c86a6a" if red else ("#f4d8d0" if dawn else "#8a8aa0"), 0.95)
    for k in range(70):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(48, 260)
        K.ball(F, (r * math.cos(a), r * math.sin(a), rng.uniform(-30, -24)), rng.uniform(18, 34), rng.uniform(18, 34),
               rng.uniform(5, 9), cloud, seg=12, rings=6)
    far = K.mountain_mat("ctp_far", low="#3a3640", mid="#4a4654", snow="#c8ccd8", z_rock=-40.0, z_snow=5.0)
    for k in range(9):
        a = math.radians(-160 + k * 30 + rng.uniform(-8, 8))
        r = rng.uniform(180, 320)
        K.mountain(F, r * math.cos(a), r * math.sin(a), rng.uniform(40, 70), rng.uniform(15, 40), far, rng, sharp=1.3)
    K.build(F, shadows=False)
    # ---------------- 조명
    if not lk.get("ct_runes_off"):
        K.lights([(cx, cy + 5.0, 1.0, 300.0), (cx - 5.0, cy, 1.0, 150.0), (cx + 5.0, cy, 1.0, 150.0)],
                 color=(1.0, 0.25, 0.18), radius=1.0)
    if lk.get("night"):
        K.lights([(0, 10, 16, 900.0)], color=(1.0, 0.45, 0.42) if red else (0.6, 0.66, 1.0), radius=6.0)
