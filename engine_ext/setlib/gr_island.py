"""gr_island: 18편 풀섬 초원 (engine_ext 2026-12, 전부 직접 모델링). 같은 세트를 룩만 바꿔 낮/밤/시듦 장면에 씀.

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 평지 x -22..22, y -32..13 (z=0). 그 밖은 완만한 언덕(최대 약 7). y 9..12.5 는 풀밭이 모래로 바뀌고 y 13 부터 바다로 내려감
  (바다 z -1.0). 시작 해안 쪽 y=12.
- 진이 주저앉는 자리 (-2, 2): 반지름 2.5 안은 비워 둠 (발목 풀 없음).
- 평평한 바위 rock_top (6, -6): 윗면 높이 2.2, 윗면 지름 약 6.8 (올라설 수 있음). 바위 둘레 낮은 돌 덩어리 (윗면보다 0.6 이상 낮음).
- 큰 덤불 줄 x=±12 (y -28..6, 가슴 높이 약 3.4), 발목 높이 풀 군데군데, 회색 큰 바위 몇 개.
- 멀리 안개 너머 거대한 나무 실루엣 (0, -165).
- 풀은 가는 풀잎 없이 굵고 둥근 덩어리. 바닥은 한 장 지형 (풀·모래 색은 재질 안에서 섞음).
룩: gr_meadow (기본) / gr_night / gr_wither (풀이 누렇게) / gr_eerie / gr_fog.
"""
import math
import random

import gr_kit as K
from sets import plane


def _h(x, y):
    dx = max(-22.0 - x, 0.0, x - 22.0)
    dy = max(-32.0 - y, 0.0)
    d = math.hypot(dx, dy)
    hill = 7.0 * (0.6 + 0.25 * math.sin(x * 0.045) + 0.2 * math.sin(y * 0.06 + x * 0.02) + 0.12 * math.sin(x * 0.11 - y * 0.08))
    hill *= K.smooth01(d / 28.0)
    beach = -2.6 * K.smooth01((y - 13.0) / 9.0)
    return hill * K.smooth01((14.0 - y) / 8.0) + beach


H = _h


def build(rng, lk):
    rng = random.Random(1800)
    wither = bool(lk.get("wither"))
    g = K.GROUND_W if wither else K.GROUND
    gm = K.ground_mat("gr_island_ground_%s" % ("w" if wither else "g"), g[0], g[1], scale=0.07, streak=3.0,
                      zones=(("y_gt", 9.0, 12.5, ("#d8c89a", "#cbb98a")),))
    K.terrain("gri_ground", -170.0, 170.0, -230.0, 70.0, 2.0, _h, gm)
    plane("gri_sea", -900.0, -900.0, 900.0, 900.0, -1.0, K.water_mat())
    mats = K.grass_mats(lk)
    SB = K.SB("gri_grass")
    B = K.Batch("gri")
    rk = K.rock_mat()
    # ---------------- 큰 덤불 줄 x=±12 (가슴 높이)
    for sd in (-1, 1):
        y = -29.0
        while y < 6.5:
            x = sd * (12.0 + rng.uniform(-0.8, 0.8))
            K.bush(SB, rng, x, y, 0.0, rng.uniform(1.0, 1.25), mats, tall=1.05)
            y += rng.uniform(2.6, 3.6)
        # 줄 바깥쪽 두 번째 겹 (조금 더 큼)
        y = -30.0
        while y < 4.0:
            x = sd * (16.0 + rng.uniform(-1.0, 1.5))
            K.bush(SB, rng, x, y, _h(x, y), rng.uniform(1.2, 1.6), mats, tall=1.1)
            y += rng.uniform(3.0, 4.2)
    # ---------------- 발목 높이 풀 (평지 안, 자리 피함)
    keep = ((-2.0, 2.0, 3.0), (6.0, -6.0, 4.8))
    n = 0
    while n < 46:
        x, y = rng.uniform(-10.0, 10.0), rng.uniform(-30.0, 9.0)
        if any(math.hypot(x - a, y - b) < r for (a, b, r) in keep):
            continue
        K.tuft(SB, rng, x, y, 0.0, rng.uniform(0.8, 1.2), mats)
        n += 1
    # ---------------- 언덕 위 덤불 (멀리)
    for _ in range(110):
        x, y = rng.uniform(-120.0, 120.0), rng.uniform(-170.0, 8.0)
        if abs(x) < 20 and y > -34:
            continue
        K.bush(SB, rng, x, y, _h(x, y), rng.uniform(1.4, 2.6), mats, tall=rng.uniform(0.9, 1.2))
    # ---------------- 평평한 바위 rock_top (6, -6), 윗면 2.2
    K.flat_rock(SB, rng, 6.0, -6.0, 2.2, 4.3, 4.1, rk)                  # 윗면 지름 약 6.9
    for k in range(5):
        a = k * 2 * math.pi / 5 + 0.4
        K.rock(SB, rng, 6.0 + math.cos(a) * 4.2, -6.0 + math.sin(a) * 4.0, 0.0, rng.uniform(0.8, 1.0), rk, flat=0.8)
    # 회색 큰 바위 몇 개
    for (x, y, s) in ((-8.5, -14.0, 1.6), (9.5, 4.0, 1.2), (-17.0, -24.0, 2.4), (20.0, -12.0, 2.0), (-6.0, 9.5, 0.9),
                      (14.0, 9.0, 1.4), (-24.0, 3.0, 2.2)):
        K.rock(SB, rng, x, y, _h(x, y), s, rk)
    # 해안 자갈 덩어리 (모래 위, 큼직하게)
    for _ in range(10):
        x, y = rng.uniform(-30.0, 30.0), rng.uniform(12.5, 16.0)
        K.rock(SB, rng, x, y, _h(x, y), rng.uniform(0.4, 0.8), rk)
    # ---------------- 거대한 나무 실루엣 (0, -165)
    bark = K.M("gr_bark_far", "#4a4438", 0.9)
    leaf = [K.M("gr_leaf_far%d" % i, c, 0.9) for i, c in enumerate(
        ("#8a7a40", "#7a6a38") if wither else ("#3e6a3a", "#4a7a42"))]
    K.tree_big(SB, 0.0, -165.0, _h(0.0, -165.0) - 2.0, 2.1, bark, leaf, rng, roots=True)
    B.build()
    SB.build()
    if lk.get("night"):
        K.light((0.0, 6.0, 14.0), "#8aa8ff", 900.0, 8.0, shadow=False)
