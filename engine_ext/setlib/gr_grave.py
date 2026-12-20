"""gr_grave: 18편 섬 한가운데로 가는 길, 풀무덤 들판 (engine_ext 2026-12, 전부 직접 모델링).

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 평지 x -14..14, y -44..14 (z=0), 그 밖은 낮은 언덕. 흙길 x -3..3 이 -y 쪽으로 뻗음 (재질 안에서 풀과 섞임, 겹친 판 없음).
- 길 양옆 (|x| 4.5..11) 에 사람이 웅크린 모양의 풀무덤 수십 개 (굵은 풀 덩어리, 높이 약 2.4, 길 쪽을 봄).
- 팻말 자리 (-4.5, -4) (4.5, -10) (-4.5, -16): 반지름 1.5 안은 비워 둠 (녹슨 팻말은 소품 sign_rusty).
- 길 밖 멀리 죽은 나무 몇 그루, 언덕 덤불, 길 끝 멀리 거대한 고목 실루엣 (0, -170).
룩: gr_eerie (기본) / gr_night / gr_wither.
"""
import math
import random

import gr_kit as K
from sets import plane

SIGNS = ((-4.5, -4.0), (4.5, -10.0), (-4.5, -16.0))


def _h(x, y):
    dx = max(-14.0 - x, 0.0, x - 14.0)
    dy = max(-44.0 - y, 0.0, y - 14.0)
    d = math.hypot(dx, dy)
    hill = 5.0 * (0.6 + 0.25 * math.sin(x * 0.05 + 1.0) + 0.2 * math.sin(y * 0.07 + x * 0.03) + 0.1 * math.sin(x * 0.13 - y * 0.09))
    return hill * K.smooth01(d / 22.0)


H = _h


def mound(B, rng, x, y, face, s, mats, z0=0.0):
    """사람이 웅크린 모양의 풀무덤: 굽은 등(큰 타원체), 숙인 머리, 무릎·팔 덩어리. face = 바라보는 방향(도, 0 = +y)."""
    a = math.radians(face)
    fx, fy = -math.sin(a), math.cos(a)          # 앞쪽 단위 벡터 (0 -> +y)
    rx_, ry_ = math.cos(a), math.sin(a)         # 오른쪽

    def P(f, r, z):
        return (x + fx * f + rx_ * r, y + fy * f + ry_ * r, z + z0)

    m = lambda k: mats[(k + int(abs(x * 5 + y * 3))) % len(mats)]  # noqa: E731
    # 등 (둥글게 굽은 한 덩어리) + 앞으로 숙인 둥근 머리 + 감싼 무릎
    K.ball(B, P(-0.1 * s, 0.0, 0.95 * s), 1.1 * s, 1.0 * s, 1.35 * s, m(0), 16, 9)
    K.ball(B, P(0.75 * s, 0.0, 2.05 * s), 0.62 * s, 0.62 * s, 0.6 * s, m(1), 14, 8)
    K.ball(B, P(0.85 * s, 0.0, 0.75 * s), 0.75 * s, 0.95 * s, 0.75 * s, m(2), 14, 8)
    K.ball(B, P(0.1 * s, 0.0, 0.05), 1.5 * s, 1.4 * s, 0.42 * s, m(1), 14, 6)
    # 위로 솟은 굵은 잎 다발 몇 개 (무덤 위에 자란 풀)
    for k in range(2):
        t = rng.uniform(0, 6.28)
        K.tuft(B, rng, x + math.cos(t) * 0.5 * s - fx * 0.3, y + math.sin(t) * 0.5 * s - fy * 0.3, z0 + 1.9 * s, 0.6 * s, mats)


def dead_tree(B, rng, x, y, z, s, bark):
    K.cyl(B, (x, y, z - 0.5), (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 1), 0.55 * s, 7.0 * s, bark, sides=9, r1=0.25 * s)
    for k in range(2):
        t = rng.uniform(0, 6.28)
        zz = z + rng.uniform(3.5, 6.0) * s
        K.cyl(B, (x, y, zz), (math.cos(t), math.sin(t), rng.uniform(0.4, 0.9)), 0.28 * s, rng.uniform(2.0, 3.2) * s, bark,
              sides=7, r1=0.08 * s)


def build(rng, lk):
    rng = random.Random(1801)
    wither = bool(lk.get("wither"))
    g = ("#a8904a", "#9a8442") if wither else ("#4a7a3c", "#3e6c34")
    gm = K.ground_mat("gr_grave_ground_%s" % ("w" if wither else "g"), g[0], g[1], scale=0.08, streak=3.0,
                      zones=(("absx_lt", 2.6, 3.6, ("#7a6a50", "#6e5e46")),))
    K.terrain("grg_ground", -150.0, 150.0, -240.0, 60.0, 2.0, _h, gm)
    plane("grg_under", -900.0, -900.0, 900.0, 900.0, -2.0, K.M("gr_under", "#2a3a2a", 0.9))
    mats = K.grass_mats(lk)
    SB = K.SB("grg_grass")
    B = K.Batch("grg")
    # ---------------- 풀무덤 (길 양옆)
    placed = []
    tries = 0
    while len(placed) < 36 and tries < 2000:
        tries += 1
        sd = rng.choice((-1, 1))
        x = sd * rng.uniform(4.6, 11.5)
        y = rng.uniform(-40.0, 9.0)
        if any(math.hypot(x - a, y - b) < 2.2 for (a, b) in SIGNS):
            continue
        if any(math.hypot(x - a, y - b) < 3.1 for (a, b) in placed):
            continue
        placed.append((x, y))
        face = (90.0 if x > 0 else -90.0) + rng.uniform(-50, 50)     # 대충 길 쪽을 봄
        mound(SB, rng, x, y, face, rng.uniform(0.85, 1.1), mats)
    # 길 밖 먼 줄 풀무덤 (더 많이, 언덕 위)
    for _ in range(40):
        sd = rng.choice((-1, 1))
        x = sd * rng.uniform(13.0, 40.0)
        y = rng.uniform(-90.0, 10.0)
        mound(SB, rng, x, y, rng.uniform(0, 360), rng.uniform(0.9, 1.3), mats, z0=_h(x, y))
    # ---------------- 길가 발목 풀 (자리 피해서)
    n = 0
    while n < 30:
        x = rng.choice((-1, 1)) * rng.uniform(3.2, 12.0)
        y = rng.uniform(-40.0, 10.0)
        if any(math.hypot(x - a, y - b) < 1.6 for (a, b) in SIGNS):
            continue
        K.tuft(SB, rng, x, y, 0.0, rng.uniform(0.8, 1.1), mats)
        n += 1
    # ---------------- 죽은 나무, 언덕 덤불
    bark = K.M("gr_dead_bark", "#3e362e", 0.9)
    for (x, y, s) in ((-16.0, -12.0, 1.2), (17.0, -26.0, 1.4), (-20.0, -38.0, 1.1), (15.0, -2.0, 0.9), (-26.0, 2.0, 1.3)):
        dead_tree(B, rng, x, y, _h(x, y), s, bark)
    for _ in range(80):
        x, y = rng.uniform(-110.0, 110.0), rng.uniform(-200.0, 20.0)
        if abs(x) < 16 and y > -48:
            continue
        K.bush(SB, rng, x, y, _h(x, y), rng.uniform(1.4, 2.4), mats, tall=1.0)
    # ---------------- 길 끝 멀리 고목 실루엣
    leaf = [K.M("gr_leaf_far%d" % i, c, 0.9) for i, c in enumerate(
        ("#8a7a40", "#7a6a38") if wither else ("#3e6a3a", "#4a7a42"))]
    K.tree_big(SB, 0.0, -175.0, _h(0.0, -175.0) - 2.0, 2.0, K.M("gr_bark_far", "#4a4438", 0.9), leaf, rng, roots=True)
    B.build()
    SB.build()
