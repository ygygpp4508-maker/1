"""hb_roof: 한빛중학교 옥상 (8편). 초록 우레탄 바닥 + 배수 홈, 가장자리 낮은 난간벽 + 높은 초록 안전 펜스(격자),
-y 쪽 계단실(철문, 비상구 표시), 물탱크(받침대 위 둥근 탱크 + 사다리), 실외기 줄, 축구공 굴러다니는 자리,
펜스 너머 동네 아파트와 먼 산. 룩: hb_morning / hb_dusk. (engine_ext, 2026-12)"""
import math

import school_kit as H
import sand_kit as K
import sets as S
from sets import Batch, plane, emit_mat


def build(rng, lk):
    m = H.mats()
    ure = H.tile_mat("hb_urethane", "#4f8f62", "#4a875c", "#3e7450", tile=(6.0, 6.0), rough=0.75, bump=0.05, jitter=0.08)
    plane("hb_r_floor", -32, -22, 32, 22, 0.0, ure)
    plane("hb_r_below", -900, -900, 900, 900, -45.0, m["grass"])
    B = Batch("hb_r")
    for (cx, cy, w, d) in ((0, -22.4, 65, 0.8), (0, 22.4, 65, 0.8), (-32.4, 0, 0.8, 45), (32.4, 0, 0.8, 45)):
        B.box((cx, cy, 1.1), (w, d, 2.2), m["conc"])
        B.box((cx, cy, 2.28), (w + 0.2, d + 0.3, 0.16), m["conc2"])
    for (cx, cy) in ((0, -21.6), (-31.6, 0), (31.6, 0)):
        B.box((cx, cy, 0.05), (64 if cx == 0 else 0.6, 0.6 if cx == 0 else 44, 0.08), m["conc2"])
    # 안전 펜스: 기둥 + 격자 (+y 쪽은 카메라가 있어서 낮게 둠)
    def fence(x0, y0, x1, y1, h=7.0):
        L = math.hypot(x1 - x0, y1 - y0)
        n = int(L / 4.0)
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        for k in range(n + 1):
            u = k / n
            B.box((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, 2.2 + h / 2), (0.25, 0.25, h), m["green_m"])
        for z in (2.4, 2.4 + h / 2, 2.2 + h):
            B.box(((x0 + x1) / 2, (y0 + y1) / 2, z), (L, 0.12, 0.12), m["green_m"], yaw)
        for k in range(int(L / 0.7)):
            u = k * 0.7 / L
            B.box((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, 2.2 + h / 2), (0.04, 0.04, h), m["green_m"])
        for j in range(int(h / 0.7)):
            B.box(((x0 + x1) / 2, (y0 + y1) / 2, 2.4 + j * 0.7), (L, 0.04, 0.04), m["green_m"], yaw)
    fence(-32.4, -22.4, 32.4, -22.4)
    fence(-32.4, -22.4, -32.4, 22.4)
    fence(32.4, -22.4, 32.4, 22.4)
    # 계단실 (왼쪽 뒤)
    B.box((-22, -15, 5.5), (12, 10, 11), m["wall"])
    B.box((-22, -15, 11.2), (12.6, 10.6, 0.4), m["conc2"])
    B.box((-20, -9.95, 3.4), (3.4, 0.2, 6.8), m["steel"])
    B.box((-21.3, -9.8, 3.3), (0.2, 0.2, 0.8), m["dark"])
    B.box((-20, -9.9, 7.6), (2.6, 0.2, 0.9), emit_mat("hb_exit", "#3fd17a", 1.6))
    # 물탱크 + 받침 + 사다리
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((20 + sx * 3.5, -15 + sy * 3.5, 1.5), (0.5, 0.5, 3.0), m["steel"])
    B.box((20, -15, 3.1), (9, 9, 0.3), m["steel"])
    K.lathe("hb_tank", [(0, 0), (4.0, 0), (4.0, 6.0), (3.6, 6.8), (0, 7.2)], H.paint_mat("hb_tankm", "#dfe6ea", 0.4), 40,
            loc=(20, -15, 3.25))
    for k in range(12):
        B.box((15.6, -12.0, 0.4 + k * 0.8), (0.9, 0.12, 0.1), m["steel"])
    for sx in (-1, 1):
        B.box((15.6 + sx * 0.45, -12.0, 5.0), (0.1, 0.12, 10.0), m["steel"])
    # 실외기 줄
    for k in range(4):
        x = -6 + k * 4.0
        B.box((x, -19.5, 1.4), (3.4, 1.6, 2.8), H.mat("hb_ac", "#e9ece8", 0.5))
        fn = K.lathe("hb_fan", [(0, 0), (1.0, 0), (1.0, 0.06), (0, 0.06)], m["dark"], 20)
        fn.location = (x, -18.62, 1.4)
        fn.rotation_euler = (math.radians(90), 0, 0)
        B.box((x, -20.6, 0.3), (0.3, 1.0, 0.3), m["metal"])
    B.box((0, -20.6, 0.3), (16, 0.3, 0.3), m["metal"])                              # 배관
    # 벤치 (아이들이 앉는 곳)
    H.bench(B, m, 12, 4, 0)
    H.build(B, 0.03)
    F = Batch("hb_r_far")
    H.sky_city(F, m, rng, y=-120, h=(30, 90))
    H.sky_city(F, m, rng, y=120, h=(30, 80), face=-1)
    for ob in F.build():
        ob.location.z = -45.0
    H.mountains(rng, z0=-45.0)
    S.point((0, 0, 30), "#ffffff", 0.0, 1.0)
