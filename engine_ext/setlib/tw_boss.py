"""tw_boss: 19편 50층 보스 홀 (engine_ext 2026-12, 전부 직접 모델링, 오리지널 디자인).

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 둥근 바닥 반지름 18 (중심 0,0, 판은 19.6 까지). 바닥 무늬는 큰 고리 얼룩 (가는 줄눈 없음).
- 굵은 돌기둥 6개 (지름 3, 밑돌 지름 4): 중심 반지름 12, 각도 0, 60, 120, 180, 240, 300도 (0도 = +x).
  사람이 뒤에 숨을 수 있음. 입구 앞 (0, 12) 은 비어 있음.
- 붉은 무늬 원 4개 (불기둥 소품 fire_pillar 자리): (±7, -1), (±5, 6). 반지름 2.2, 윗면 0.05~0.17 (발광 붉은 테 + 어두운 안 + 굵은 살 4개).
- 입구 큰 문: 입구 자리 (0, 17), 문짝은 y=20 (폭 8, 높이 11, 닫힘). 벽 틈 90° ±12°.
- 골렘 서는 자리 (0, -6) (키 약 12, +y 를 봄): 반지름 6 안은 비움. 뒤 벽(-y)에 붉은 깃발 2장과 큰 돌 부조 틀.
- 둥근 벽 반지름 19.6..21 높이 16 (12 조각), 둥근 천장 (z 16 ~ 26). 카메라가 벽·천장 바깥이면 그 조각을 숨김.
- 불그릇 7개 (벽 앞 반지름 17.2).
룩: tw_boss.
"""
import math
import random

import tw_kit as K
import sets as S
from sets import plane

PILLAR_ANGLES = (0, 60, 120, 180, 240, 300)
RUNES = ((7.0, -1.0), (-7.0, -1.0), (5.0, 6.0), (-5.0, 6.0))


def build(rng, lk):
    rng = random.Random(1950)
    lp = []
    floor = K.ground_mat("tw_boss_floor", "#5a4a44", "#52423c", scale=0.14, rough=0.82, streak=1.0,
                         zones=(("r_lt", 0.0, 0.0, 17.2, 17.8, ("#3e322e", "#382c28")),
                                ("r_lt", 0.0, 0.0, 16.4, 17.0, ("#5a4a44", "#52423c")),
                                ("r_lt", 0.0, 0.0, 9.0, 9.6, ("#4a3c36", "#44362f")),
                                ("r_lt", 0.0, 0.0, 8.4, 9.0, ("#5a4a44", "#52423c"))))
    plane("twb_under", -60.0, -60.0, 60.0, 60.0, -0.6, K.M("tw_boss_under", "#1a1412", 0.95))
    B = K.Batch("twb")
    K.disc(B, 0.0, 0.0, 0.0, 19.8, floor, h=0.5, sides=96)
    st = K.noise("tw_boss_st", "#6e5e56", "#62524a", scale=0.8, rough=0.88, bump=0.03)
    st_d = K.noise("tw_boss_st_d", "#4e423c", "#463a34", scale=0.8, rough=0.88, bump=0.03)
    # ---------------- 무늬 원 (불기둥 자리)
    red = K.glow("#ff4a22", 1.6)
    red_hot = K.glow("#ffb050", 3.0)
    inner = K.M("tw_rune_in", "#2a1e1a", 0.8)
    for (x, y) in RUNES:
        B.cone((x, y, -0.2), 2.2, 2.2, 0.25, red, sides=40)               # 테 윗면 0.05
        B.cone((x, y, -0.2), 1.75, 1.75, 0.29, inner, sides=40)            # 안 윗면 0.09
        for k in range(8):                                                 # 굵은 살 8개 윗면 0.13 (가운데에서 떨어져 서로 안 겹침)
            a = math.radians(45 * k + 22.5)
            B.box((x + 1.18 * math.cos(a), y + 1.18 * math.sin(a), 0.03), (1.0, 0.36, 0.2), red, yaw=45 * k + 22.5)
        B.cone((x, y, -0.2), 0.6, 0.6, 0.37, red_hot, sides=24)            # 가운데 윗면 0.17
    # ---------------- 기둥
    for ang in PILLAR_ANGLES:
        a = math.radians(ang)
        x, y = 12.0 * math.cos(a), 12.0 * math.sin(a)
        K.cyl(B, (x, y, -0.1), (0, 0, 1), 1.5, 17.0, st, sides=20)
        B.cone((x, y, -0.1), 2.05, 1.85, 0.9, st_d, sides=8, rot=math.pi / 8)          # 밑돌
        B.cone((x, y, 0.8), 1.85, 1.62, 0.35, st_d, sides=8, rot=math.pi / 8)
        for zb in (5.2, 10.4):                                                       # 굵은 띠
            K.cyl(B, (x, y, zb), (0, 0, 1), 1.68, 0.6, st_d, sides=20)
        B.cone((x, y, 14.2), 1.62, 2.2, 0.9, st_d, sides=8, rot=math.pi / 8)          # 머리
        B.box((x, y, 15.55), (4.6, 4.6, 0.9), st_d, yaw=ang)
    # ---------------- 입구 문 (y 20)
    iron = K.M("tw_iron", "#3a3a40", 0.45)
    Dr = K.Batch("twb_door")
    door = K.noise("tw_boss_door", "#4a3426", "#402c20", scale=1.2, rough=0.75)
    Dr.box((0.0, 20.4, -0.2), (9.4, 3.0, 0.52), st_d)                                  # 문턱 (윗면 0.06)
    for sd in (-1, 1):
        Dr.box((sd * 5.4, 20.4, 6.4), (2.4, 3.4, 13.0), st_d)                         # 문기둥 (x 4.2..6.6)
        Dr.box((sd * 2.08, 20.0, 5.6), (4.08, 0.6, 11.2), door)                       # 문짝 (x ±0.04..4.12)
        for zz in (2.0, 5.6, 9.2):
            Dr.box((sd * 2.08, 19.62, zz), (3.8, 0.16, 0.5), iron)                    # 쇠 띠 (문짝 앞면에서 0.08 밖)
        K.ball(Dr, (sd * 0.7, 19.45, 4.6), 0.45, 0.2, 0.45, iron, 12, 6)
    Dr.box((0.0, 20.4, 12.5), (13.4, 3.6, 2.2), st_d)                                 # 문 위 인방
    Dr.box((0.0, 21.2, 14.5), (9.0, 1.0, 3.0), st)
    S.cutaway(Dr.build(), (0.0, 19.3, 0.0), (0.0, -1.0, 0.0))                       # 문 바깥에서 볼 때 숨김
    # ---------------- 불그릇
    for ang in (30, 150, 210, 250, 290, 330, 72, 108):
        a = math.radians(ang)
        K.brazier(B, 17.0 * math.cos(a), 17.0 * math.sin(a), lk, lp, h=2.4, r=0.95)
    # 바닥 가장자리 돌 부스러기
    D = K.SB("twb_dress")
    rub = K.noise("tw_boss_rub", "#4e423c", "#463a34", scale=1.2)
    for k in range(18):
        a = rng.uniform(0, 2 * math.pi)
        if 1.2 < a < 1.95:
            continue
        r = rng.uniform(15.5, 18.6)
        K.lump(D, (r * math.cos(a), r * math.sin(a), 0.15), rng.uniform(0.35, 0.8), rng.uniform(0.35, 0.8), 0.35, rub, rng, 10, 6, 0.15)
    D.build()
    B.build()
    # ---------------- 둥근 벽 12 조각 (입구 틈) + 벽 기둥 + 깃발
    wall = K.noise("tw_boss_wall", "#5e4e46", "#54443c", scale=0.5, rough=0.9, bump=0.03)
    gap = math.radians(12.0)
    flag = K.M("tw_boss_flag", "#8a1c1c", 0.8)
    gold = K.M("tw_gold", "#d8a83a", 0.35)
    for k in range(12):
        a0 = math.pi / 2 + gap + (2 * math.pi - 2 * gap) * k / 12
        a1 = math.pi / 2 + gap + (2 * math.pi - 2 * gap) * (k + 1) / 12
        W = K.Batch("twb_wall%d" % k)
        K.ring_wall(W, 19.6, 21.0, -0.3, 16.2, wall, a0, a1, sides=96)
        for zb in (4.0, 11.0):
            K.ring_wall(W, 19.3, 19.8, zb, zb + 0.8, st_d, a0, a1, sides=96)        # 벽 띠 (벽면에서 0.3 나옴)
        am = a1 if k < 11 and abs(math.degrees(a1) % 360 - 270) > 3 else None   # 270° 는 부조 틀이 대신함
        if am is not None:                                                            # 조각 경계의 벽 기둥 (안으로 1.0)
            c, s = math.cos(am), math.sin(am)
            W.box((19.1 * c, 19.1 * s, 7.8), (1.8, 1.8, 16.4), st_d, yaw=math.degrees(am))
        mid = (a0 + a1) / 2
        deg = math.degrees(mid) % 360
        if 240 < deg < 300 and abs(deg - 270) > 8:                                   # 뒤 벽 깃발 2장 (벽면에서 0.2 안)
            c, s = math.cos(mid), math.sin(mid)
            W.box((19.2 * c, 19.2 * s, 9.5), (2.8, 0.3, 8.0), flag, yaw=deg - 90)
            K.cyl(W, (19.1 * c, 19.1 * s, 10.6), (-c, -s, 0.0), 0.95, 0.2, gold, sides=20)          # 금빛 해 문양 (깃발 앞 0.04 밖)
            K.cyl(W, (19.1 * c, 19.1 * s, 10.6), (-c, -s, 0.0), 0.5, 0.28, flag, sides=16)
            W.box((19.15 * c, 19.15 * s, 13.6), (3.4, 0.5, 0.4), iron, yaw=deg - 90)
        obs = W.build()
        cm = (19.4 * math.cos(mid), 19.4 * math.sin(mid), 0.0)
        S.cutaway(obs, cm, (-math.cos(mid), -math.sin(mid), 0.0))
    # 뒤 벽 부조 틀 (270°): 굵은 돌 아치 + 붉은 빛 원 (골렘 뒤)
    R = K.Batch("twb_relief")
    for sd in (-1, 1):
        R.box((sd * 3.6, -19.4, 6.0), (1.6, 1.2, 12.4), st_d)
    R.box((0.0, -19.4, 12.6), (9.0, 1.2, 1.6), st_d)
    obs = R.build()
    R2 = K.Batch("twb_relief_eye")
    R2.cone((0.0, 0.0, 0.0), 2.4, 2.4, 0.3, K.M("tw_relief_disc", "#3a2a24", 0.8), sides=32)
    R2.cone((0.0, 0.0, 0.0), 1.0, 1.0, 0.42, red, sides=24)
    for ob in R2.build():                                                              # 원판을 세워 +y 를 보게 (벽에 0.3 파묻힘)
        ob.rotation_euler = (math.radians(-90), 0.0, 0.0)
        ob.location = (0.0, -19.7, 7.4)
        obs.append(ob)
    S.cutaway(obs, (0.0, -19.0, 0.0), (0.0, 1.0, 0.0))
    # ---------------- 둥근 천장
    C = K.Batch("twb_ceil")
    K.dome(C, 0.0, 0.0, 16.0, 21.2, 10.0, K.M("tw_boss_ceil", "#2e2420", 0.95), sides=40, rings=8)
    obs = C.build()
    S.cutaway(obs, (0.0, 0.0, 15.6), (0.0, 0.0, -1.0))
    # ---------------- 빛
    tc = lk.get("torch_light", (1.0, 0.42, 0.22))
    K.lights(lp, tc, radius=0.5)
    for (x, y) in RUNES:
        K.light((x, y, 1.2), "#ff5a2a", 60.0, 1.0)
    K.light((0.0, 2.0, 14.0), "#ff9a70", 1400.0, 6.0)                                  # 채움 (그림자 없음)
    for k in range(6):
        a = math.radians(30 + 60 * k)
        K.light((8.0 * math.cos(a), 8.0 * math.sin(a), 10.0), "#ffb08a", 180.0, 3.0)
    K.light((0.0, 12.0, 8.0), "#ffb090", 260.0, 4.0)
