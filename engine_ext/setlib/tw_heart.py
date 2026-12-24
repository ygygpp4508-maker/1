"""tw_heart: 19편 100층 문 안 수정 방 (engine_ext 2026-12, 전부 직접 모델링, 오리지널 디자인).

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 둥근 바닥 반지름 12 (판 12.6). 바닥 무늬: 받침대 둘레 금빛 고리 얼룩 + 시우 쪽으로 이어진 넓은 길 얼룩 (가는 선 없음).
- 심장 수정 받침 (0, -4): 세 단 둥근 받침, 반지름 3.2 / 2.5 / 1.8, 윗면 0.7 / 1.4 / 2.0 (윗면 높이 2).
  수정 중심 (0, -4, 5) (소품 heart_crystal, 높이 6).
- 시우가 깨어나는 자리 (0, 7). 앞(+y) 쪽 반지름 5 는 비움.
- 벽: 반지름 13.2..14.4 어두운 푸른 돌 (8 조각), 그 앞에 굵은 육각 수정 기둥들 (불투명, 약하게 빛남, 벽 쪽으로 파묻힘)과
  굵은 금빛 빛 띠 8줄 (세로, 폭 0.9, 발광 불투명). 둥근 천장 (z 15 ~ 23) 가운데 금빛 원.
  카메라가 벽·천장 바깥이면 그 조각을 숨김.
룩: tw_heart. 키 no_glow: 금빛 빛 (받침 위 점광) 끔 (심장이 깨진 뒤 등).
"""
import math
import random

import tw_kit as K
import sets as S
from sets import plane


def build(rng, lk):
    rng = random.Random(1977)
    glow_on = not lk.get("no_glow")
    floor = K.ground_mat("tw_heart_floor", "#2e3a5e", "#283456", scale=0.16, rough=0.6, streak=1.0,
                         zones=(("r_lt", 0.0, -4.0, 5.4, 6.0, ("#8a7448", "#806a40")),
                                ("r_lt", 0.0, -4.0, 4.4, 5.0, ("#34426a", "#2e3c62")),
                                ("r_lt", 0.0, 6.0, 3.0, 4.0, ("#3a4a78", "#34446e")),
                                ("r_lt", 0.0, 0.0, 11.0, 11.6, ("#2e3a5e", "#283456"))))
    plane("twhe_under", -40.0, -40.0, 40.0, 40.0, -0.6, K.M("tw_heart_under", "#0a0e1a", 0.9))
    B = K.Batch("twhe")
    K.disc(B, 0.0, 0.0, 0.0, 13.4, floor, h=0.5, sides=96)
    st = K.noise("tw_heart_st", "#3e4a72", "#36426a", scale=0.8, rough=0.55, bump=0.02)
    st_l = K.noise("tw_heart_st_l", "#56648e", "#4e5c86", scale=0.8, rough=0.55, bump=0.02)
    gold = K.M("tw_gold", "#d8a83a", 0.35)
    gband = K.glow("#ffc860", 2.4)
    # ---------------- 받침 (0, -4)
    B.cone((0.0, -4.0, -0.2), 3.2, 3.2, 0.9, st, sides=48)            # 윗면 0.7
    B.cone((0.0, -4.0, 0.5), 2.5, 2.5, 0.9, st_l, sides=48)           # 윗면 1.4
    B.cone((0.0, -4.0, 1.2), 1.8, 1.8, 0.8, st, sides=48)             # 윗면 2.0
    B.cone((0.0, -4.0, 0.45), 3.26, 3.26, 0.16, gold, sides=48)        # 금 테 (옆면 0.06 밖)
    B.cone((0.0, -4.0, 1.15), 2.56, 2.56, 0.16, gold, sides=48)
    B.cone((0.0, -4.0, 1.75), 1.86, 1.86, 0.16, gold, sides=48)
    for k in range(4):                                                   # 받침 둘레 낮은 수정 (사선, 받침에 파묻힘)
        a = math.radians(45 + 90 * k)
        K.crystal_cluster(B, 3.1 * math.cos(a), -4.0 + 3.1 * math.sin(a), 0.0, 0.7,
                          K.glow("#7aa8ff", 1.2), rng, n=3, out=(math.cos(a) * 0.5, math.sin(a) * 0.5))
    B.build()
    # ---------------- 벽 8 조각: 돌벽 + 수정 기둥 + 금빛 띠
    wall = K.noise("tw_heart_wall", "#222c4c", "#1e2846", scale=0.6, rough=0.6, bump=0.02)
    cry = [K.glow("#5a86ff", 0.9), K.glow("#7aa0ff", 1.1), K.M("tw_cry_dim", "#6a7ec8", 0.25, spec=0.6)]
    for k in range(8):
        a0, a1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
        mid = (a0 + a1) / 2
        W = K.Batch("twhe_wall%d" % k)
        K.ring_wall(W, 13.2, 14.4, -0.3, 15.4, wall, a0, a1, sides=96)
        # 금빛 세로 띠 (조각 경계, 벽면에서 0.25 나옴)
        c, s = math.cos(a0), math.sin(a0)
        W.box((13.1 * c, 13.1 * s, 7.6), (0.5, 0.9, 15.0), gband, yaw=math.degrees(a0))
        W.box((12.9 * c, 12.9 * s, 0.35), (0.8, 1.5, 0.9), gold, yaw=math.degrees(a0))   # 띠 밑동 금 받침
        # 수정 기둥: 조각 안에 3~4 무더기, 벽 쪽으로 기울어 파묻힘
        for j in range(6):
            u = (j + 0.5) / 6
            aa = a0 + (a1 - a0) * (0.12 + 0.76 * u) + rng.uniform(-0.03, 0.03)
            r = rng.uniform(12.4, 12.9)
            x, y = r * math.cos(aa), r * math.sin(aa)
            h = rng.uniform(4.0, 12.0) if j % 2 else rng.uniform(2.5, 6.0)
            lean = (-math.cos(aa) * -0.12, -math.sin(aa) * -0.12, 1.0)        # 벽 쪽으로 조금 기욺
            K.cyl(W, (x, y, -0.3), lean, rng.uniform(0.7, 1.1), h, cry[(j + k) % 3], sides=6, r1=0.1)
            K.cyl(W, (x - math.cos(aa) * 0.9, y - math.sin(aa) * 0.9, -0.3), (math.cos(aa) * 0.3, math.sin(aa) * 0.3, 1.0),
                  rng.uniform(0.45, 0.65), h * 0.45, cry[(j + k + 1) % 3], sides=6, r1=0.06)
        # 벽에 붙은 큰 수정 판 (벽면에 반쯤 파묻힌 굵은 육각 기둥, 위로 비스듬히) - 벽과 이어져 보이게 바닥에서 시작
        for j in range(2):
            aa = a0 + (a1 - a0) * (0.3 + 0.4 * j)
            K.cyl(W, (13.3 * math.cos(aa), 13.3 * math.sin(aa), -0.3), (-math.cos(aa) * 0.12, -math.sin(aa) * 0.12, 1.0),
                  rng.uniform(0.9, 1.2), rng.uniform(11.0, 14.0), cry[(j + 1) % 3], sides=6, r1=0.3)
        obs = W.build()
        S.cutaway(obs, (12.4 * math.cos(mid), 12.4 * math.sin(mid), 0.0), (-math.cos(mid), -math.sin(mid), 0.0))
    # ---------------- 천장
    C = K.Batch("twhe_ceil")
    K.dome(C, 0.0, 0.0, 15.0, 14.6, 8.0, K.M("tw_heart_ceil", "#141a34", 0.6), sides=40, rings=8)
    K.ring_wall(C, 13.0, 14.6, 14.6, 15.3, gold, 0.2, 0.2 + 2 * math.pi, sides=96)                 # 천장 밑 금 띠
    C.cone((0.0, -4.0, 22.2), 2.6, 2.6, 1.2, gband, sides=32)                                 # 천장 가운데 금빛 원 (돔에 파묻힘)
    obs = C.build()
    S.cutaway(obs, (0.0, 0.0, 14.2), (0.0, 0.0, -1.0))
    # ---------------- 빛
    if glow_on:
        K.light((0.0, -4.0, 5.0), "#ffd27a", 900.0, 1.5)
        K.light((0.0, -4.0, 11.0), "#ffe0a0", 400.0, 3.0)
    for k in range(6):
        a = math.radians(30 + 60 * k)
        K.light((9.0 * math.cos(a), 9.0 * math.sin(a), 6.0), "#7a9cff", 160.0, 3.0)
    K.light((0.0, 9.0, 8.0), "#b0c4ff", 220.0, 4.0)
