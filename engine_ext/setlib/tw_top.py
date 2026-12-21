"""tw_top: 19편 100층 꼭대기, 구름 위 열린 원형 테라스 (engine_ext 2026-12, 전부 직접 모델링, 오리지널 디자인).

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 둥근 테라스 반지름 16 (판 16.6), 낮은 굵은 난간 (반지름 15.4..16.2, 높이 1.8, 기둥 굵게). 난간은 +y (계단) 쪽과 -y (돌문) 쪽이 트임.
- 올라오는 계단: 테라스 가장자리 y 16.4 에서 +y 로 내려감 (폭 5). 계단 끝 = 도착 자리 (0, 14).
- 거대한 돌문 틀: 문 중심 (0, -14), 통로 폭 12, 높이 20 (문짝·글씨는 소품 door_top: 글씨판 높이 9~13).
  틀 기둥 x ±6.1..±9.6 (y -15.8..-12.2), 인방 z 20..23.4, 꼭대기 장식. 문 뒤는 짧은 굴 (y -15.8..-21), 끝에 금빛 발광 벽
  (문이 열리면 빛이 보임).
- 수정 기사 받침대 (0, -8): 두 단 둥근 판, 아래 반지름 3.4 윗면 0.4, 위 반지름 2.8 윗면 0.8 (기사 키 약 14, +y 를 봄).
- 테라스 둘레 돌 오벨리스크 4개 (금빛 보석), 탑 몸통이 아래로 이어짐, 둘레·아래는 구름 바다 (불투명 덩어리 + 구름 바닥).
룩: tw_top (기본) / tw_victory.
"""
import math
import random

import tw_kit as K
from sets import plane


def build(rng, lk):
    rng = random.Random(1999)
    floor = K.ground_mat("tw_top_floor", "#b8a68c", "#ac9a80", scale=0.14, rough=0.82, streak=1.0,
                         zones=(("r_lt", 0.0, 0.0, 14.2, 14.9, ("#96866e", "#8c7c64")),
                                ("r_lt", 0.0, 0.0, 13.4, 14.1, ("#b8a68c", "#ac9a80")),
                                ("r_lt", 0.0, -8.0, 4.4, 5.0, ("#a08e74", "#96846a"))))
    st = K.noise("tw_top_st", "#a89a84", "#9c8e78", scale=0.8, rough=0.85, bump=0.03)
    st_d = K.noise("tw_top_st_d", "#887a64", "#7e705a", scale=0.8, rough=0.85, bump=0.03)
    gold = K.M("tw_gold", "#d8a83a", 0.35)
    B = K.Batch("twt")
    K.disc(B, 0.0, 0.0, 0.0, 16.6, floor, h=0.8, sides=96)
    # 탑 몸통 (아래로)
    K.cyl(B, (0.0, 0.0, -220.0), (0, 0, 1), 16.2, 219.3, st_d, sides=72)
    for zb in (-2.4, -14.0, -40.0):
        K.ring_wall(B, 15.8, 17.0, zb, zb + 1.4, st, 0.0, 2 * math.pi, sides=96)
    # ---------------- 난간 (트임: 90°±11° 계단, 270°±26° 돌문) - 이어진 고리 두 토막 (틈 없음)
    for (d0, d1) in ((101.0, 244.0), (296.0, 439.0)):
        a0, a1 = math.radians(d0), math.radians(d1)
        K.ring_wall(B, 15.3, 16.3, -0.1, 0.3, st_d, a0, a1, sides=120)                     # 밑돌 (윗면 0.3)
        K.ring_wall(B, 15.2, 16.4, 1.45, 1.9, st, a0, a1, sides=120)                       # 손잡이 돌 (z 1.45..1.9)
        nP = int((d1 - d0) / 5.5)
        for k in range(1, nP):
            a = a0 + (a1 - a0) * k / nP
            K.cyl(B, (15.8 * math.cos(a), 15.8 * math.sin(a), 0.2), (0, 0, 1), 0.3, 1.35, st, sides=10, r1=0.21)   # 굵은 동자
    # 트임 끝 큰 기둥 (난간 끝을 막음)
    for deg in (79, 101, 244, 296):
        a = math.radians(deg)
        B.box((15.8 * math.cos(a), 15.8 * math.sin(a), 1.2), (1.3, 1.3, 2.6), st_d, yaw=deg)
        B.cone((15.8 * math.cos(a), 15.8 * math.sin(a), 2.45), 0.85, 0.0, 0.9, st_d, sides=4, rot=math.radians(deg + 45))
    # ---------------- 계단 (+y 로 내려감)
    for k in range(10):
        y0 = 16.2 + k * 1.0
        top = -0.5 * (k + 1)
        B.box((0.0, y0 + 0.5, top - 1.0), (5.0, 1.0, 2.0), st if k % 2 else st_d)
    for sd in (-1, 1):
        B.box((sd * 2.9, 21.2, -3.0), (0.8, 10.2, 6.6), st_d)                               # 계단 옆 벽 (윗면 0.3)
    # ---------------- 돌문 틀 (0, -14)
    Gt = st_d
    B.box((0.0, -19.0, -20.03), (30.0, 9.0, 39.94), st_d)                                      # 문 받침 (윗면 -0.06, 테라스 판보다 아래)
    for sd in (-1, 1):
        B.box((sd * 7.85, -14.0, 11.5), (3.5, 3.6, 23.4), st)                                  # 기둥 (x 6.1..9.6)
        B.box((sd * 7.85, -14.0, 0.5), (4.3, 4.3, 1.2), Gt)                                     # 밑돌
        for zb in (7.0, 14.0):
            B.box((sd * 7.85, -14.0, zb), (3.8, 3.9, 0.7), Gt)                                   # 띠
        B.box((sd * 11.0, -15.0, 6.5), (3.0, 2.4, 13.4), st)                                    # 옆 날개 벽 (층층)
        B.box((sd * 11.0, -15.0, 13.45), (3.4, 2.8, 0.5), Gt)
        B.box((sd * 13.4, -14.6, 3.5), (2.0, 2.0, 7.4), st)
        B.box((sd * 13.4, -14.6, 7.45), (2.4, 2.4, 0.5), Gt)
    B.box((0.0, -14.0, 21.7), (19.4, 3.8, 3.4), st)                                             # 인방 (z 20..23.4)
    B.box((0.0, -14.0, 23.7), (20.6, 4.4, 0.8), Gt)
    B.cone((0.0, -14.0, 24.1), 4.0, 0.0, 4.2, Gt, sides=4, rot=math.pi / 4)                      # 꼭대기 뾰족 장식
    K.cyl(B, (0.0, -12.2, 21.7), (0, 1, 0), 1.2, 0.4, gold, sides=24)                            # 인방 금빛 원 (인방 앞면 -12.1 에서 0.3 나옴)
    K.cyl(B, (0.0, -12.15, 21.7), (0, 1, 0), 0.6, 0.45, K.glow("#ffd070", 2.5), sides=20)
    # 문 뒤 짧은 굴 + 금빛 끝벽
    tun = K.M("tw_top_tun", "#3a3448", 0.9)
    for sd in (-1, 1):
        B.box((sd * 6.75, -18.4, 10.0), (1.0, 5.2, 20.4), tun)                               # 굴 옆벽 (기둥 안쪽 면보다 0.15 바깥)
    B.box((0.0, -18.4, 20.4), (14.2, 5.0, 1.0), tun)
    B.box((0.0, -18.4, 0.05 - 0.3), (12.4, 5.2, 0.6), K.M("tw_top_tunfl", "#5a5266", 0.85))    # 굴 바닥 윗면 0.05
    B.box((0.0, -21.2, 10.0), (12.3, 0.6, 20.4), K.glow("#ffd890", 0.8))
    # ---------------- 받침대 (0, -8)
    B.cone((0.0, -8.0, -0.2), 3.4, 3.4, 0.6, st_d, sides=48)                                    # 윗면 0.4
    B.cone((0.0, -8.0, 0.2), 2.8, 2.8, 0.6, st, sides=48)                                       # 윗면 0.8
    B.cone((0.0, -8.0, 0.3), 2.86, 2.86, 0.18, gold, sides=48)                                   # 금 테 (옆면 0.06 밖)
    # ---------------- 오벨리스크 4개
    for deg in (35, 145, 200, 340):
        a = math.radians(deg)
        x, y = 13.2 * math.cos(a), 13.2 * math.sin(a)
        B.box((x, y, 0.3), (1.8, 1.8, 0.8), st_d, yaw=deg)
        B.cone((x, y, 0.6), 0.6, 0.38, 5.4, st, sides=4, rot=math.radians(deg + 45))
        B.cone((x, y, 5.9), 0.42, 0.0, 0.9, st, sides=4, rot=math.radians(deg + 45))
        K.ball(B, (x, y, 4.1), 0.42, 0.42, 0.55, K.glow("#ffc850", 2.2), 12, 7)
    B.build()
    # ---------------- 구름 바다
    cm = [K.M("tw_tcloud0", "#fff2e0", 0.9, spec=0.05), K.M("tw_tcloud1", "#f6dcc4", 0.9, spec=0.05),
          K.M("tw_tcloud2", "#ffe8d0", 0.9, spec=0.05)]
    plane("twt_cloudfloor", -900.0, -900.0, 900.0, 900.0, -14.0,
          K.ground_mat("tw_cloud_floor", "#f6dcc8", "#e8c8b4", scale=0.02, rough=0.95, streak=1.0))
    C = K.SB("twt_cloud")
    for k in range(70):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(22.0, 120.0)
        z = rng.uniform(-12.0, -5.0) - r * 0.02
        K.cloud_puff(C, r * math.cos(a), r * math.sin(a), z, rng.uniform(5.0, 10.0) * (1 + r / 120.0), cm, rng)
    for k in range(10):                                                           # 높은 구름 몇 덩이 (멀리)
        a = rng.uniform(0, 2 * math.pi)
        K.cloud_puff(C, 200 * math.cos(a), 200 * math.sin(a), rng.uniform(20.0, 50.0), rng.uniform(14.0, 22.0), cm, rng)
    C.build(shadows=False)
    K.light((0.0, -16.5, 10.0), "#ffd890", 500.0, 4.0)                           # 굴 끝 금빛
    K.light((0.0, -6.0, 9.0), "#ffd0a0", 300.0, 4.0)
