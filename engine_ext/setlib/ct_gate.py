"""ct_gate: 16편 밤의 마을 입구. 성문 중심 (0, -8) (문 구멍 x -4..4, 높이 7, 문짝 두 장은 바깥(-y)으로 열림; 키 ct_gate_closed 면 닫힘),
양옆 통나무 망루 (±6, -8), 통나무 울타리가 좌우로 이어짐, 문 앞 돌길 [-8..8, -8..18], 양옆 횃불 (-5, -6) (5, -6),
마을 쪽 (+y) 길가 집·수레·통, 문 밖 (-y) 으로 흙길이 산비탈을 타고 올라감 (소나무 숲, 뒤 산). 룩: ct_night_red.
(engine_ext 2026-12, 직접 모델링)
"""
import math

import ct_kit as K
import sets as S
from sets import Batch, plane


SX, SY, SR, SH = 0.0, -175.0, 135.0, 55.0      # 문 밖 산비탈 (밑동이 y -40 에서 시작)


def build(rng, lk):
    m = K.mats()
    lp = []
    plane("ctg_ground", -500, -500, 500, 500, -0.04, K.N("ctg_grass", "#4a6a3a", "#54763e", 9.0, 0.95, 0.05))
    B = Batch("ctg")
    # ---------------- 돌길 (윗면 0.04) + 문 밖 흙길
    road = K.cobble("ctg_cobble", c1="#8a847a", c2="#9e978a", edge="#6e6860", cell=1.1)
    B.box((0, 5.0, -0.1), (16.0, 26.0, 0.28), road)                         # [-8..8, -8..18]
    B.box((0, -24.0, -0.12), (9.0, 32.0, 0.28), m["dirt"])                  # 문 밖 흙길 (윗면 0.02, 비탈 밑까지)
    B.box((0, 26.0, -0.12), (10.0, 16.0, 0.28), m["dirt"])                  # 마을 안쪽으로 이어지는 흙길
    # ---------------- 성문: 망루 둘 (통나무 4개 기둥 + 판벽 + 지붕), 위 들보 + 지붕
    gx, gy = 0.0, -8.0
    for sx in (-1, 1):
        tx = gx + sx * 6.0
        for (ox, oy) in ((-1.4, -1.4), (1.4, -1.4), (-1.4, 1.4), (1.4, 1.4)):
            B.cone((tx + ox, gy + oy, -0.2), 0.42, 0.38, 11.2, m["wood"], sides=10, rot=ox)
        B.box((tx, gy, 3.2), (2.6, 2.6, 6.4), m["wood_old"])                    # 아래 판벽 (기둥 속을 지남)
        B.box((tx, gy, 7.3), (3.8, 3.8, 0.4), m["wood_dark"])                   # 망루 바닥
        for (ox, oy, w, d) in ((0, -1.8, 3.8, 0.24), (0, 1.8, 3.8, 0.24), (-1.8, 0, 0.24, 3.8), (1.8, 0, 0.24, 3.8)):
            B.box((tx + ox, gy + oy, 8.2), (w, d, 1.4), m["wood"])              # 난간
        K.prism(B, tx, gy, 0, [(-2.6, 11.0), (2.6, 11.0), (0.0, 12.8)], -2.6, 2.6, m["roof"])
    # 위 들보 + 작은 지붕 (문 구멍 위)
    B.box((gx, gy, 7.5), (13.0, 1.0, 1.0), m["wood_dark"])
    B.box((gx, gy, 8.4), (8.6, 0.7, 0.8), m["wood_old"])
    K.prism(B, gx, gy, 0, [(-5.0, 8.7), (5.0, 8.7), (0.0, 10.0)], -1.3, 1.3, m["roof"])
    # 문짝 (경첩 x ±4.1, 두께 0.4, 높이 7) : 열림 = 바깥(-y)으로 75도
    closed = bool(lk.get("ct_gate_closed"))
    for sx in (-1, 1):
        hx = gx + sx * 4.1
        ang = 0.0 if closed else 75.0
        # 문짝 가운데 = 경첩에서 안쪽(-sx) 으로 2.05, 바깥(-y) 으로 ang 만큼 돌림
        ux, uy = -sx * math.cos(math.radians(sx * ang)), -math.sin(math.radians(ang))
        cx, cy = hx + ux * 2.05, gy + uy * 2.05
        yw = math.degrees(math.atan2(uy, ux))
        B.box((cx, cy, 3.45), (4.1, 0.4, 6.9), m["wood"], yw)
        for z in (1.2, 3.6, 6.0):
            B.box((cx, cy, z), (4.0, 0.56, 0.4), m["wood_dark"], yw)   # 가로 띠 (양쪽으로 0.08 나옴)
        B.box((hx, gy, 3.5), (0.5, 0.5, 7.2), m["iron_dark"])                                     # 경첩 기둥
    # ---------------- 통나무 울타리 (망루에서 좌우로, 앞쪽으로 꺾임)
    for sx in (-1, 1):
        K.palisade(B, sx * 7.6, gy, sx * 26.0, gy - 2.0, m, h=5.2, rng=rng)
        K.palisade(B, sx * 26.0, gy - 2.0, sx * 34.0, gy + 14.0, m, h=5.0, rng=rng)
    # ---------------- 횃불 (-5, -6) (5, -6) + 망루 횃불
    for sx in (-1, 1):
        K.torch_post(B, sx * 5.0, -6.0, lk, lp, h=3.6, m=m)
    # ---------------- 마을 쪽 길가 (+y): 집, 수레, 통, 상자
    for (x, y, yaw, w) in ((-15.0, 4.0, -90, 8), (-15.5, 15.0, -90, 7), (15.0, 3.0, 90, 8), (15.5, 14.0, 90, 7),
                           (-14.0, 26.0, -90, 8), (14.0, 26.0, 90, 8)):
        K.house(B, x, y, yaw, w=w, d=6.5, h=4.4, lk=lk, lp=lp, m=m, roof="roof" if x < 0 else "roof_brown",
                chimney=y > 10)
    # 수레 (왼쪽 앞 (-9.5, 8))
    cx0, cy0 = -10.0, 8.0
    B.box((cx0, cy0, 1.5), (2.4, 4.0, 0.2), m["wood"])
    for sx in (-1, 1):
        B.box((cx0 + sx * 1.15, cy0, 2.0), (0.14, 4.0, 0.9), m["wood_old"])
        K.ocyl(B, (cx0 + sx * 1.4, cy0 - 0.6, 0.95), 0.95, 0.2, m["wood_dark"], rot=(0, 90, 0), sides=14)
        K.ocyl(B, (cx0 + sx * 1.5, cy0 - 0.6, 0.95), 0.22, 0.12, m["iron_dark"], rot=(0, 90, 0), sides=10)
    K.obox(B, (cx0, cy0 + 3.2, 1.1), (0.16, 3.0, 0.16), m["wood_dark"], rot=(-20, 0, 0))
    K.sack(B, cx0 - 0.4, cy0 - 0.8, m, 0.8)
    for k, (x, y) in enumerate(((9.6, 6.0), (10.4, 7.2), (-9.4, -3.5))):
        K.barrel(B, x, y, m, 0.6, 1.4)
    K.crate(B, 10.2, -3.0, 1.2, m, 10.0)
    K.crate(B, 10.6, -1.6, 0.9, m, -14.0)
    # ---------------- 문 밖: 비탈 숲 + 바위
    for k in range(60):
        x = rng.uniform(-70, 70)
        y = rng.uniform(-100, -14)
        if abs(x) < 7.0 + max(0.0, -y - 30.0) * 0.1:
            continue
        dd = math.hypot(x - SX, y - SY)
        z = max(0.0, SH * (1.0 - dd / SR) - 1.0) if dd < SR else 0.0
        if z > 30:
            continue
        K.pine(B, x, y, rng.uniform(1.0, 1.7), m, rot=k, z0=z)
    for k in range(10):
        x = rng.choice((-1, 1)) * rng.uniform(5.5, 14)
        K.rock(B, x, rng.uniform(-30, -12), rng.uniform(0.6, 1.3), m, seed=k, dark=True)
    K.build(B)
    F = Batch("ctg_far")
    slope = K.mountain_mat("ctg_slope", low="#3a5a36", mid="#4a5444", z_rock=60.0, z_snow=300.0)
    K.mountain(F, SX, SY, SR, SH, slope, rng, sides=16, rings=6, rough=0.06, sharp=1.0)
    K.mountain(F, 70.0, -120.0, 70.0, 40.0, slope, rng)
    K.mountain(F, -80.0, -110.0, 70.0, 36.0, slope, rng)
    K.far_mountains(F, rng, K.mountain_mat("ctg_mfar", low="#3a4a40", mid="#4a4a54", z_rock=50.0, z_snow=110.0),
                    y0=-300.0, span=900.0, n=12, rmin=80, rmax=120, hmin=70, hmax=120)
    K.build(F, shadows=False)
    # ---------------- 조명
    K.lights(lp, color=(1.0, 0.6, 0.3), radius=0.3)
    K.lights([(sx * 5.0, -5.0, 5.2, 260.0) for sx in (-1, 1)], color=(1.0, 0.55, 0.25), radius=0.4, shadow=True)
    red = lk.get("red")
    K.lights([(0, 8, 16, 700.0)], color=(1.0, 0.45, 0.42) if red else (0.6, 0.66, 1.0), radius=5.0)
