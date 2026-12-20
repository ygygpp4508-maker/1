"""gr_heart: 18편 섬의 심장. 거대한 고목과 드러난 뿌리, 씨앗 자리, 풀 짐승이 설 넓은 터 (engine_ext 2026-12, 전부 직접 모델링).

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 평지 x -24..24, y -30..16 (z=0), 그 밖은 언덕 (뒤 -y 쪽이 더 높음).
- 고목 줄기 중심 (0, -14), 밑동 지름 8, 높이 약 26 에서 굵은 가지 6개, 잎 덩어리 z 26..36.
- 뿌리 9개가 사방으로 드러남. 앞(+y) 쪽은 두 뿌리(60°, 120°)가 씨앗 자리를 감싸고 가운데는 비워 둠.
- 씨앗 자리 (0, -9.5, 0.8): 흙 둔덕 꼭대기 (씨앗은 소품 seed_glow_big). 룩 gr_heart 면 금빛 빛이 씨앗 자리에서 퍼짐.
- 짐승 서는 자리 (0, -3) (키 약 14, +y 를 봄): 반지름 7 안은 비워 둠. 사형수 들어오는 자리 (0, 10).
- 둘레 덤불 (|x| > 15), 언덕 위 덤불. 바람 방향은 연출에서 x+ 쪽에서 불어옴 (세트는 고정).
룩: gr_heart (기본) / gr_wither (짐승·풀이 시든 장면) / gr_night / gr_dawn.
"""
import math
import random

import gr_kit as K
from sets import plane


def _h(x, y):
    dx = max(-24.0 - x, 0.0, x - 24.0)
    dy = max(-30.0 - y, 0.0, y - 16.0)
    d = math.hypot(dx, dy)
    back = 1.0 + 0.8 * K.smooth01((-y - 30.0) / 40.0)
    hill = 6.0 * back * (0.6 + 0.25 * math.sin(x * 0.05 + 2.0) + 0.2 * math.sin(y * 0.06 + x * 0.03) + 0.1 * math.sin(x * 0.12 - y * 0.07))
    return hill * K.smooth01(d / 24.0)


H = _h


def build(rng, lk):
    rng = random.Random(1802)
    wither = bool(lk.get("wither"))
    g = ("#a8904a", "#9a8442") if wither else ("#558c3e", "#4a7e36")
    gm = K.ground_mat("gr_heart_ground_%s" % ("w" if wither else "g"), g[0], g[1], scale=0.07, streak=2.5,
                      zones=(("r_lt", 0.0, -14.0, 7.0, 11.0, ("#6e5a40", "#62503a")),))
    K.terrain("grh_ground", -160.0, 160.0, -220.0, 70.0, 2.0, _h, gm)
    plane("grh_under", -900.0, -900.0, 900.0, 900.0, -2.0, K.M("gr_under", "#2a3a2a", 0.9))
    mats = K.grass_mats(lk)
    SB = K.SB("grh_grass")
    T = K.SB("grh_tree")
    bark = K.noise("gr_bark_old", "#5e4a36", "#4e3e2e", scale=0.6, rough=0.9, bump=0.05)
    leaf = [K.M("gr_leaf_h%d" % i, c, 0.85) for i, c in enumerate(
        ("#9a8040", "#8a7038", "#a88a48") if wither else ("#3e7a3a", "#4a8a40", "#367034"))]
    # ---------------- 고목 (0, -14)
    K.tree_big(T, 0.0, -14.0, 0.0, 1.0, bark, leaf, rng, roots=False, flare=1.8)     # 밑동이 매끈하게 퍼짐
    for k in range(5):                                                               # 줄기 혹 (큰 덩어리, 줄기에 파묻힘)
        a = rng.uniform(0, 6.28)
        if 1.2 < a < 1.95:
            a += 1.0
        zz = rng.uniform(7.0, 17.0)
        K.ball(T, (math.cos(a) * 2.9, -14.0 + math.sin(a) * 2.9, zz), 1.0, 1.0, 1.7, bark, 12, 7)
    # 뿌리: 앞쪽 가운데(75..105°) 비움, 60°/120° 두 뿌리가 씨앗 자리를 감쌈
    for ang, L, r in ((60, 7.5, 1.5), (120, 7.5, 1.5), (20, 10.0, 1.6), (160, 10.0, 1.6), (-20, 10.5, 1.7), (200, 10.5, 1.7),
                      (-60, 9.0, 1.5), (240, 9.0, 1.5), (-90, 8.0, 1.6)):
        a = math.radians(ang)
        p0 = (math.cos(a) * 2.8, -14.0 + math.sin(a) * 2.8, 3.4)
        K.cyl(T, p0, (math.cos(a), math.sin(a), -0.45), r, L, bark, sides=10, r1=0.45)
        # 뿌리 무릎 (굽은 마디, 둥근 덩어리)
        kx, ky = math.cos(a) * (2.8 + L * 0.45), -14.0 + math.sin(a) * (2.8 + L * 0.45)
        K.ball(T, (kx, ky, 3.4 - L * 0.45 * 0.41), r * 0.95, r * 0.95, r * 0.8, bark, 12, 7)
    # 씨앗 자리 흙 둔덕 (꼭대기 0.8)
    K.ball(SB, (0.0, -9.5, 0.0), 1.4, 1.2, 0.8, K.M("gr_seed_mound", "#5a4836", 0.9), 14, 8)
    # 줄기 둘레 이끼 덩어리 (밑동에 파묻힘)
    for k in range(8):
        a = k * math.pi / 4 + 0.2
        if 1.2 < a < 1.95:
            continue
        K.ball(SB, (math.cos(a) * 3.9, -14.0 + math.sin(a) * 3.9, 0.3), 1.0, 1.0, 0.7, mats[k % 3], 12, 7)
    # ---------------- 둘레 덤불 (짐승 터·입구는 비움)
    for _ in range(40):
        x, y = rng.uniform(-30.0, 30.0), rng.uniform(-34.0, 14.0)
        if abs(x) < 15 and y > -24:
            continue
        if math.hypot(x, y + 14.0) < 9.0:
            continue
        K.bush(SB, rng, x, y, _h(x, y), rng.uniform(1.1, 1.6), mats, tall=1.05)
    for _ in range(90):
        x, y = rng.uniform(-120.0, 120.0), rng.uniform(-180.0, 30.0)
        if abs(x) < 28 and y > -36:
            continue
        K.bush(SB, rng, x, y, _h(x, y), rng.uniform(1.6, 2.8), mats, tall=1.0)
    n = 0
    while n < 24:
        x, y = rng.uniform(-16.0, 16.0), rng.uniform(-8.0, 14.0)
        if math.hypot(x, y + 3.0) < 7.5 or abs(x) < 2.5:
            continue
        K.tuft(SB, rng, x, y, 0.0, rng.uniform(0.8, 1.1), mats)
        n += 1
    # 바위 몇 개
    rk = K.rock_mat()
    for (x, y, s) in ((-12.0, -18.0, 1.6), (13.0, -20.0, 1.9), (-17.0, 6.0, 1.3), (18.0, 3.0, 1.5)):
        K.rock(SB, rng, x, y, _h(x, y), s, rk)
    T.build()
    SB.build()
    if lk.get("seed_glow"):
        K.light((0.0, -8.8, 1.6), "#ffcc60", 260.0, 0.8, shadow=False)
        K.light((0.0, -4.0, 18.0), "#ffe0a0", 1200.0, 6.0, shadow=False)     # 나무 아래 금빛 채움
    if lk.get("night"):
        K.light((0.0, 4.0, 16.0), "#8aa8ff", 1000.0, 8.0, shadow=False)
