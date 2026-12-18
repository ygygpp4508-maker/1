"""sj_slope: 4편 뒷산 산길 (산지기 몸 위 / 앞). 소나무 숲, 이끼 바위, 돌계단, 금줄, 줄지은 짚신, 돌탑,
곡괭이로 파낸 구멍(안쪽 호박색 빛), 맨 위 정상 공터(-y). 산지기 얼굴은 비트에서 몬스터로 정상 너머에 배치.

배우는 원점 주변 산길 (x ±5, y ±10). 길은 -y 쪽으로 오르막 (계단). 오른쪽(+x) 비탈에 파낸 구멍들.
룩: sj_dawn (기본), sj_storm, sj_bluenight, sj_sepia, day. (engine_ext 2026-12)
"""
import math

import sets as S
import sj_kit as J
from sets import Batch, plane


def build(rng, lk):
    night = bool(lk.get("night"))
    dirt, grass, _ = J.ground_mats(night)
    plane("sjs_grass", -900, -900, 900, 900, 0.0, grass)
    B = Batch("sjs")
    path = J.M("s_path", "#a8906a", 0.95)
    stone = J.M("s_step", "#a8a49a", 0.95)
    B.box((0, 20, 0.04), (5, 40, 0.08), dirt)
    for k in range(14):                                              # 돌계단 (y 0 -> -40 으로 오름)
        z = k * 0.55
        B.box((0, -2 - k * 2.6, z / 2 + 0.2), (5.2, 2.6, z + 0.4), stone)
        B.box((0, -2 - k * 2.6, z + 0.42), (4.6, 2.2, 0.06), path)
    top_z = 14 * 0.55
    B.box((0, -60, top_z / 2), (60, 30, top_z), J.M("s_summit", "#7a8a5a", 0.95))   # 정상 공터
    B.box((0, -60, top_z + 0.05), (50, 26, 0.1), dirt)
    # 비탈 (양옆 언덕, 계단 높이 따라)
    for k in range(10):
        z = k * 0.8
        for sx in (-1, 1):
            B.box((sx * (12 + k * 0.5), -4 - k * 4, z / 2), (16, 4.2, z + 0.1), J.M("s_hill", "#5a8a46", 0.95))
    # 금줄 (산길 입구 두 기둥 사이) + 줄지은 짚신
    post = J.M("post", "#7a5233", 0.8)
    for sx in (-1, 1):
        B.box((sx * 3.4, 2.5, 2.4), (0.35, 0.35, 4.8), post)
    B.box((0, 2.5, 4.4), (7.2, 0.2, 0.2), J.M("rope", "#c8a86a", 1.0))
    for j in range(7):
        B.box((-2.4 + j * 0.8, 2.6, 3.9), (0.25, 0.04, 0.7), J.M("paper", "#f4f0e2", 1.0), yaw=(15 if j % 2 else -15))
        if j % 2 == 0:
            B.box((-2.4 + j * 0.8, 2.6, 4.0), (0.12, 0.12, 0.5), J.M("s_pepper", "#c8302a", 0.6))     # 고추
    straw = J.M("jipsin", "#d8b66a", 0.95)
    for j in range(9):                                               # 계단에 놓인 낡은 짚신 (돌아오지 않은 사람들)
        k = 1 + j // 3
        x = -1.6 + (j % 3) * 1.6
        z = k * 0.55 + 0.45
        B.box((x - 0.18, -2 - k * 2.6 + 0.4, z + 0.08), (0.28, 0.7, 0.16), straw)
        B.box((x + 0.18, -2 - k * 2.6 + 0.4, z + 0.08), (0.28, 0.7, 0.16), straw)
    # 돌탑 2개
    for (x, y) in ((-4.2, -6), (4.4, -14)):
        zb = max(0, int((-2 - y) / 2.6)) * 0.55
        for j in range(6):
            B.box((x, y, zb + 0.2 + j * 0.36), (0.9 - j * 0.12, 0.8 - j * 0.1, 0.34), J.M("dol%d" % (1 + j % 3), "#a8a49a", 0.95),
                  yaw=j * 27)
    # 곡괭이로 파낸 구멍 (오른쪽 바위 벽), 안쪽에서 호박색 빛 + 버려진 곡괭이
    rock = J.M("s_rock", "#8d8a80", 0.95)
    B.box((10, -22, 4.0), (5, 26, 8.0), rock)
    B.box((10, -22, 8.1), (5.2, 26.2, 0.3), J.M("s_moss", "#4f7a3a", 0.95))
    for j, (y, z) in enumerate(((-12, 2.6), (-16, 4.6), (-20, 2.2), (-24, 5.2), (-28, 3.2), (-32, 5.6))):
        B.box((7.45, y, z), (0.2, 1.6, 1.3), J.M("s_hole", "#1e1a18", 1.0))
        B.box((7.4, y, z), (0.12, 0.7, 0.5), J.M("s_amberglow", "#ffb13b", 0.4, emit=(4.0 if night else 2.5)))
        for q in range(3):
            B.box((6.9 - q * 0.4, y + rng.uniform(-0.8, 0.8), 0.6 + (int((-2 - y) / 2.6) * 0.55 if y < -2 else 0)),
                  (0.4, 0.4, 0.3), rock)
    B.box((6.6, -18, 1.6 + 6 * 0.55), (0.2, 0.2, 2.4), post, yaw=30)                 # 곡괭이 자루
    B.box((6.6, -18.4, 2.8 + 6 * 0.55), (0.2, 1.4, 0.25), J.M("iron", "#3a3f47", 0.5))
    # 숲: 길 양옆 빽빽한 소나무 + 이끼 바위
    for i in range(120):
        x = rng.uniform(-60, 60)
        y = rng.uniform(-90, 40)
        if abs(x) < 7.5 or (abs(x) < 30 and -74 < y < -46):
            continue
        k = max(0, min(13, int((-2 - y) / 2.6)))
        J.pine(B, x, y, rng.uniform(1.0, 2.0), dark=bool(i % 3 == 0))
    for i in range(30):
        x = rng.choice((-1, 1)) * rng.uniform(5.5, 9)
        y = rng.uniform(-36, 10)
        B.box((x, y, 0.6 + max(0, (-2 - y) / 2.6) * 0.55), (rng.uniform(1, 2.4), rng.uniform(1, 2.2), rng.uniform(0.8, 1.6)),
              J.M("dol%d" % (1 + i % 3), "#9a958a", 0.95), yaw=rng.uniform(0, 90))
    # 작은 폭포 (왼쪽)
    B.box((-12, -18, 4.0), (2.0, 0.3, 8.0), J.M("s_water", "#8fd0f2", 0.1, emit=0.4))
    B.box((-12, -16.5, 0.3), (4.0, 3.0, 0.6), J.M("stream", "#7ab8d8", 0.1))
    B.build()
    R = Batch("sjs_far")
    J.far_ranges(R, rng, y=-460, night=night)
    J.far_ranges(R, rng, y=460, n=8, night=night, hmin=40, hmax=90)
    R.build(shadows=False)
