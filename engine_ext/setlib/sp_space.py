"""sp_space: 14편 우주 (바깥). 가운데 (0,0,0) 정거장 "하늘섬 7호": 떠 있는 섬 모양 (위는 흰 원판 갑판 + 유리 돔 정원,
아래는 거꾸로 선 바위 섬), 세 갈래 팔에 태양광 판, 갑판 가장자리 창문 불빛 줄. 뒤(+y)에 셔틀 "하늘새"가 코를 박고 붙어
엔진(+y 쪽, 카메라 쪽)으로 정거장을 -y(지구 쪽)로 민다. 멀리 -y 에 작은 지구, 별·성운.
지름 약 60. 카메라는 보통 +y 쪽 (0, 110, 25) 에서 원점. 룩: sp_space / sp_earth (지구가 크게).
룩 키 engines_off=True 면 엔진 불 끔, rocks=True 면 둘레에 운석 떼 (멈춘 것; 움직이는 운석은 장면 소품으로).
(engine_ext 2026-12, 직접 모델링)
"""
import math

import sets as S
import sp_kit as K
from sets import Batch


def build(rng, lk):
    hw, og, tr = K.hull(), K.orange(), K.trim()
    B = Batch("sps_station")
    # 갑판 원판 + 주황 테 + 창문 불빛 줄
    B.cone((0, 0, -1.6), 28.0, 28.0, 3.2, hw, sides=72)
    B.cone((0, 0, -1.9), 27.4, 27.4, 0.5, tr, sides=72)
    B.cone((0, 0, 1.0), 28.1, 28.1, 0.45, og, sides=72)
    win = K.emit_mat("sps_win", "#ffe2a8", 3.0)
    for k in range(60):
        a = 2 * math.pi * (k + 0.5) / 60
        B.box((math.cos(a) * 27.95, math.sin(a) * 27.95, -0.4), (1.5, 0.4, 0.8), win, math.degrees(a) + 90)
    # 아래: 거꾸로 선 바위 섬 (층마다 조금씩 돌림, 면이 겹치지 않게 반지름을 한 층씩 줄임)
    rk = K._cached("sps_rock", lambda: S._noise_mat("sps_rock", "#8a7a6a", "#9a8a78", scale=1.2, rough=0.95, bump=0.25))
    rk2 = K._cached("sps_rock2", lambda: S._noise_mat("sps_rock2", "#6e6258", "#7a6e62", scale=1.2, rough=0.95, bump=0.25))
    z, r = -1.7, 27.0
    for i in range(6):
        h = 3.4
        r2 = r * 0.78
        B.cone((0, 0, z - h), r2, r, h + 0.02, rk if i % 2 else rk2, sides=11, rot=i * 0.37)
        z -= h
        r = r2 * 1.0 - 0.3
    B.cone((0, 0, z - 4.0), 0.0 + 0.6, r, 4.02, rk, sides=11, rot=2.0)
    # 위: 유리 돔 정원 (반구를 층 띠로) + 둘레 흰 낮은 집들
    dome = K.M("sps_dome", "#3a7a8a", 0.12)
    rib = K.glow(lk, "#bff8ff", 2.0)
    R = 15.0
    n = 9
    for i in range(n):
        a0, a1 = math.pi / 2 * i / n, math.pi / 2 * (i + 1) / n
        B.cone((0, 0, 1.5 + R * math.sin(a0)), R * math.cos(a0), R * math.cos(a1) + (0.01 if i == n - 1 else 0),
               R * (math.sin(a1) - math.sin(a0)), dome, sides=48)
        if 0 < i < n - 1:
            B.cone((0, 0, 1.5 + R * math.sin(a1) - 0.12), R * math.cos(a1) + 0.08, R * math.cos(a1) + 0.04, 0.24, rib,
                   sides=48)
    B.cone((0, 0, 1.4), R + 0.6, R + 0.4, 0.8, tr, sides=48)
    B.cone((0, 0, 1.5 + R - 0.3), 0.25, 0.25, 6.0, tr, sides=10)                    # 안테나
    B.box((0, 0, 1.5 + R + 5.9), (0.9, 0.9, 0.9), K.emit_mat("sps_beacon", "#ff4a3a", 5.0))
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.2
        x, y = math.cos(a) * 21.5, math.sin(a) * 21.5
        B.box((x, y, 2.6), (3.4, 3.0, 2.4), hw, math.degrees(a))
        B.box((x + math.cos(a) * 1.75, y + math.sin(a) * 1.75, 2.6), (0.2, 1.8, 0.9), win, math.degrees(a))
    # 세 갈래 팔 + 태양광 판
    pv = K.M("sps_pv", "#1c2e6a", 0.25)
    pvf = K.M("sps_pvf", "#b8c0cc", 0.4)
    for k in range(3):
        a = math.radians(60 + 120 * k)
        c, s = math.cos(a), math.sin(a)
        yaw = math.degrees(a)
        B.box((c * 36.5, s * 36.5, 0.0), (18.0, 1.4, 1.4), tr, yaw)               # 팔 (갑판에 묻힘)
        B.box((c * 45.6, s * 45.6, 0.0), (1.6, 1.6, 1.6), og, yaw)
        B.box((c * 46.6, s * 46.6, 0.0), (0.8, 0.8, 0.8), K.emit_mat("sps_nav%d" % (k % 2), ("#ff4a3a", "#5aff8a")[k % 2], 5.0))
        for j in range(3):
            d = 32.0 + j * 5.0
            for side in (-1, 1):
                px, py = c * d - s * side * 4.6, s * d + c * side * 4.6
                B.box((px, py, 0.0), (4.2, 7.0, 0.3), pvf, yaw)                    # 판 틀
                B.box((px, py, 0.0), (3.9, 6.7, 0.42), pv, yaw)                    # 판 (틀보다 두꺼워 면이 안 겹침)
                B.box((c * d - s * side * 0.9, s * d + c * side * 0.9, 0.0), (0.4, 1.9, 0.4), tr, yaw)
    B.build()
    # 셔틀: 정거장 뒤(+y)에 코를 박고, 엔진은 +y
    K.shuttle("sps_shuttle", (0.0, 52.0, 0.5), yaw=180.0, s=1.0, engines_on=not lk.get("engines_off"))
    Bd = Batch("sps_dockarm")
    Bd.box((0, 29.5, 0.5), (5.0, 4.0, 4.0), tr)                                     # 도킹 고리
    Bd.box((0, 30.2, 0.5), (6.0, 1.0, 6.0), og)
    Bd.build()
    # 하늘
    ld = (-0.85, 0.35, 0.4)
    K.star_dome(seed=4.0, nebula=1.4)
    if lk.get("earth"):
        K.earth((30.0, -900.0, -160.0), 420.0, ld)
    else:
        K.earth((140.0, -1400.0, -120.0), 120.0, ld)
    K.moon_body((-600, -700, 380), 35, light_dir=ld)
    if lk.get("rocks"):
        for k in range(16):
            a = rng.uniform(0, 2 * math.pi)
            d = rng.uniform(70, 180)
            K.asteroid("sps_rock%d" % k, (math.cos(a) * d, -abs(math.sin(a)) * d - 30, rng.uniform(-30, 40)),
                       rng.uniform(3, 11), seed=k + 11, rot=(rng.uniform(0, 3), rng.uniform(0, 3), rng.uniform(0, 3)))
    # 그림자 쪽이 너무 까맣지 않게 옅은 푸른 보조광, 엔진 빛
    K.fill_lights([(-60, 80, -20, 60000), (0, -80, 60, 30000)], color=(0.55, 0.65, 1.0), radius=20.0)
    if not lk.get("engines_off"):
        K.lights([(0, 62, 0, 4000.0)], color=(0.6, 0.9, 1.0), radius=3.0)
