"""sj_summit: 4편 뒷산 정상 공터 (평평한 바위 마당, 이끼, 돌탑, 소나무 숲 가장자리, 발아래 구름 바다).

배우는 원점 (x ±8, y ±6). 앞(-y) 40 너머는 비워 둠: 산지기가 땅속에서 일어서는 자리 (비트에서 몬스터 배치).
룩: sj_dawn (기본), day. (engine_ext 2026-12)
"""
import math

import sj_kit as J
from sets import Batch, plane


def build(rng, lk):
    night = bool(lk.get("night"))
    dirt, grass, _ = J.ground_mats(night)
    plane("sjt_grass", -900, -900, 900, 900, 0.0, grass)
    B = Batch("sjt")
    B.box((0, 0, 0.04), (26, 22, 0.08), dirt)
    for i in range(40):                                              # 바위 마당 판석
        x, y = rng.uniform(-12, 12), rng.uniform(-10, 10)
        B.box((x, y, 0.1), (rng.uniform(1.5, 3), rng.uniform(1.5, 3), 0.2), J.M("dol%d" % (1 + i % 3), "#a8a49a", 0.95),
              yaw=rng.uniform(0, 90))
    for (x, y) in ((-9, -5), (9, -3), (-7, 7)):                      # 돌탑
        for j in range(7):
            B.box((x, y, 0.2 + j * 0.36), (1.0 - j * 0.12, 0.9 - j * 0.1, 0.34), J.M("dol%d" % (1 + j % 3), "#a8a49a", 0.95), yaw=j * 27)
    post = J.M("post", "#7a5233", 0.8)
    for sx in (-1, 1):                                                # 정상 금줄 기둥
        B.box((sx * 5, -8, 2.4), (0.35, 0.35, 4.8), post)
    B.box((0, -8, 4.4), (10.2, 0.2, 0.2), J.M("rope", "#c8a86a", 1.0))
    for j in range(10):
        B.box((-4.5 + j, -7.9, 3.9), (0.25, 0.04, 0.7), J.M("paper", "#f4f0e2", 1.0), yaw=(15 if j % 2 else -15))
    for i in range(90):                                              # 숲 (앞쪽 -y 는 비움)
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(16, 70)
        x, y = r * math.cos(a), r * math.sin(a)
        if y < -10 and abs(x) < 45:
            continue
        J.pine(B, x, y, rng.uniform(1.0, 2.2), dark=bool(i % 3 == 0))
    for i in range(24):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(12, 20)
        x, y = r * math.cos(a), r * math.sin(a)
        if y < -10 and abs(x) < 45:
            continue
        B.box((x, y, 0.8), (rng.uniform(1.5, 3), rng.uniform(1.5, 3), rng.uniform(1, 2)), J.M("dol%d" % (1 + i % 3), "#9a958a", 0.95),
              yaw=rng.uniform(0, 90))
    B.build()
    R = Batch("sjt_far")
    J.far_ranges(R, rng, y=-520, night=night, hmin=40, hmax=110)
    J.far_ranges(R, rng, y=520, n=8, night=night, hmin=30, hmax=80)
    R.build(shadows=False)
