"""ct_alley: 16편 비 오는 골목 (3줄 회상). 골목 폭 x -4..4, y -10..18, 젖은 돌바닥 (윗면 0.04), 양옆 돌 밑단 + 회벽 집 벽 (높이 6),
양쪽 처마가 골목 위로 나옴 (오른쪽 처마 아래 x 1.6..4 가 비를 피하는 자리, 고양이 쓰러진 자리 (2.5, 2)), 물웅덩이 (평평한 판, 바닥보다 0.03 위),
처마 밑 등불 (어둑하게), 통·상자·빗물 홈통, 골목 끝 (y -10) 돌담과 닫힌 나무 문. 빗줄기는 소품 rain_streaks. 룩: ct_rain.
(engine_ext 2026-12, 직접 모델링)
"""
import math

import ct_kit as K
import sets as S
from sets import Batch, plane


def puddle(B, x, y, rx, ry, material, rot=0.0, z=0.07, n=20):
    """납작한 타원 판 (윗면 z, 아랫면은 바닥 속)."""
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    c, s = math.cos(rot), math.sin(rot)
    for zz in (-0.05, z):
        for k in range(n):
            a = 2 * math.pi * k / n
            w = 1.0 + 0.12 * math.sin(3 * a + x) + 0.08 * math.sin(5 * a + y)
            px, py = rx * w * math.cos(a), ry * w * math.sin(a)
            vs.append((x + px * c - py * s, y + px * s + py * c, zz))
    fs.append(tuple(o + k for k in reversed(range(n))))
    fs.append(tuple(o + n + k for k in range(n)))
    for k in range(n):
        k2 = (k + 1) % n
        fs.append((o + k, o + k2, o + n + k2, o + n + k))


def build(rng, lk):
    m = K.mats()
    lp = []
    plane("cta_ground", -300, -300, 300, 300, -0.04, K.N("cta_mud", "#3a3a3e", "#444448", 8.0, 0.5, 0.03))
    B = Batch("cta")
    wet = K.cobble("cta_wet", c1="#4e5058", c2="#5c5e66", edge="#3a3c44", cell=0.95, rough=0.32, wet=True)
    B.box((0, 4.0, -0.1), (9.2, 32.0, 0.28), wet)                                  # 골목 바닥 (윗면 0.04) x -4.6..4.6
    water = K.M("cta_water", "#262c38", 0.05, 0.8)
    for (x, y, rx, ry, r) in ((-1.5, 6.0, 1.4, 0.8, 0.3), (1.2, -2.5, 1.1, 0.7, -0.4), (2.6, 3.4, 0.9, 0.55, 0.2),
                              (-2.2, -6.5, 1.2, 0.6, 0.1), (0.4, 12.0, 1.6, 0.9, 0.5), (-2.6, 1.0, 0.7, 0.45, 0.8)):
        puddle(B, x, y, rx, ry, water, r, z=0.075)                                  # 웅덩이 윗면 0.075 (바닥 0.04 보다 0.035 위)
    # ---------------- 양쪽 벽 (안쪽 면 x = ±4.6), 집 몇 채가 이어진 모양: 구간마다 벽 색·높이 조금씩 다름
    segs = ((-11.0, -3.0), (-3.0, 6.0), (6.0, 13.0), (13.0, 20.0))
    plas = (m["plaster"], K.N("cta_plas2", "#c8bca8", "#beb29c", 5.0, 0.9, 0.02), m["plaster"],
            K.N("cta_plas3", "#b8aa98", "#ae9e8c", 5.0, 0.9, 0.02))
    for side in (-1, 1):
        xi = side * 4.6
        for k, (y0, y1) in enumerate(segs):
            h = 6.4 + ((k + (side > 0)) % 3) * 0.5
            yc = (y0 + y1) / 2
            B.box((xi + side * 1.5, yc, 0.55), (3.0, y1 - y0 + 0.02, 1.3), m["stone"])               # 돌 밑단 (안면 xi)
            B.box((xi + side * 1.56, yc, (1.2 + h) / 2), (3.0, y1 - y0 - 0.1, h - 1.2 + 0.02), plas[(k + (side > 0)) % 4])  # 회벽 (안면 xi+0.06)
            # 기둥 (구간 경계, 벽 안면에서 0.1 나옴)
            B.box((xi - side * 0.04, y0, (0.9 + h) / 2), (0.36, 0.4, h - 0.9), m["wood_dark"])            # 집 사이 틈 (0.1) 을 덮음
            # 창 (덧창 닫힘) 또는 문
            if (k + side) % 2 == 0:
                B.box((xi - side * 0.02, yc, 3.4), (0.2, 1.4, 1.2), K.lamp(lk, "#ffb870", 1.6), )       # 창 불빛 (벽 안면 앞 0.04)
                B.box((xi - side * 0.1, yc, 2.7), (0.3, 1.8, 0.16), m["wood_dark"])                     # 창턱
                for d in (-1, 1):
                    B.box((xi - side * 0.08, yc + d * 1.0, 3.4), (0.16, 0.6, 1.4), m["wood"])            # 덧창 (열림)
                lp.append((xi - side * 1.0, yc, 3.4, 18.0))
            else:
                B.box((xi - side * 0.02, yc, 1.5), (0.2, 1.5, 2.6), m["wood_dark"])                      # 문
                B.box((xi - side * 0.08, yc, 2.95), (0.2, 1.9, 0.2), m["wood"])                          # 문 위 인방
            # 처마: 지붕 판이 골목 위로 2.7 나옴 (바깥이 높고 골목 쪽이 낮게, 18도), 판 두께 0.3, 벽 윗면은 판 속
            K.obox(B, (xi + side * 0.6, yc, h + 0.2), (7.0, y1 - y0 + 0.4, 0.3), m["roof"], rot=(0, -side * 18.0, 0))
            for yy in (y0 + 1.0, y1 - 1.0):                                                               # 처마 받침 까치발 (벽 속 -> 처마 판 속)
                K.obox(B, (xi - side * 0.425, yy, h - 1.0), (1.7, 0.22, 0.22), m["wood_dark"], rot=(0, side * 46.0, 0))
    # 오른쪽 처마 아래 등불 (2.5, 2 근처, 어둑) + 왼쪽 앞
    for (x, y) in ((3.4, 0.6), (-3.4, 10.0)):
        B.box(((x + math.copysign(4.75, x)) / 2, y, 5.05), (abs(math.copysign(4.75, x) - x) + 0.05, 0.12, 0.12), m["iron_dark"])  # 벽에서 나온 팔
        B.box((x, y, 4.8), (0.06, 0.06, 0.45), m["iron_dark"])
        B.box((x, y, 4.25), (0.5, 0.5, 0.6), K.lamp(lk, "#ffb060", 3.0))
        B.box((x, y, 4.62), (0.66, 0.66, 0.14), m["iron_dark"])
        lp.append((x, y, 3.8, 70.0))
    # 빗물 홈통 (벽 모서리 세로관) + 통·상자
    for (x, y) in ((4.36, -2.9), (-4.36, 5.9)):
        B.cone((x, y, -0.1), 0.14, 0.14, 6.0, m["iron_dark"], sides=10)
    K.barrel(B, 3.7, -4.5, m, 0.55, 1.3)
    K.barrel(B, -3.7, 3.2, m, 0.5, 1.2)
    K.crate(B, 3.7, 7.6, 1.0, m, 8.0)
    K.crate(B, 3.6, 8.9, 0.8, m, -12.0)
    K.crate(B, -3.6, -7.5, 1.1, m, 5.0)
    # ---------------- 골목 끝 (y -10): 돌담 + 닫힌 나무 문 + 그 너머 지붕
    B.box((0, -10.6, 1.6), (9.4, 1.0, 3.4), m["stone"])
    B.box((0, -10.0, 1.4), (2.4, 0.3, 2.8), m["wood_dark"])                                            # 담 앞면 -10.1 에서 0.05 앞
    B.box((0, -10.05, 2.95), (2.8, 0.4, 0.3), m["wood"])
    K.house(B, 0.0, -17.0, 0, w=10.0, d=6.5, h=4.6, lk=lk, lp=lp, m=m, door=False)
    K.build(B)
    F = Batch("cta_far")
    far = K.mountain_mat("cta_far", low="#2e3440", mid="#3a404c", z_rock=50.0, z_snow=400.0)
    for k in range(6):
        K.mountain(F, rng.uniform(-200, 200), rng.uniform(-260, -200), rng.uniform(70, 110), rng.uniform(40, 70), far, rng)
    K.build(F, shadows=False)
    # ---------------- 조명: 차가운 하늘빛 + 처마 등불 (따뜻하게 조금)
    K.lights(lp, color=(1.0, 0.66, 0.36), radius=0.25)
    K.lights([(0, 8, 14, 500.0)], color=(0.6, 0.68, 0.85), radius=6.0)
    K.lights([(2.5, 2.0, 2.6, 40.0)], color=(1.0, 0.7, 0.45), radius=0.6)      # 고양이 자리 살짝
