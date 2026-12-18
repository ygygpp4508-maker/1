"""sewer: 제타 시티 지하 배수로 (6편). 둥근 터널 벽(블록), 가운데 물 흐르는 수로, 양옆 보행 턱, 굵은 파이프,
초록 작업등, 벽 단자(토토가 접속), 위로 맨홀 빛기둥. 룩: sewer. (engine_ext, 2026-12)"""
import math

import cyber_kit as C
import sets as S
from sets import Batch, mat, emit_mat, plane


def build(rng, lk):
    m = C.mats(lk)
    conc = S._noise_mat("sw_conc", "#3c4440", "#47504a", scale=18.0, rough=0.8, bump=0.02, detail=3.0)
    water = S._noise_mat("sw_water", "#0f2a26", "#133530", scale=8.0, rough=0.06, bump=0.03, detail=2.0)
    plane("sw_void", -900, -900, 900, 900, -2.0, conc)
    B = Batch("sw_tunnel")
    B.box((0, -0.5, -1.0), (200.0, 7.0, 2.0), water)                          # 수로 (x 방향, 배우 뒤 y -4..3)
    B.box((0, 7.0, -0.25), (200.0, 8.0, 0.5), conc)                           # 앞 보행 턱 (배우가 섬, 바닥 z 0)
    B.box((0, -7.0, -0.25), (200.0, 6.0, 0.5), conc)
    for k in range(14):                                                       # 반원 아치 벽 (블록)
        a = math.pi * k / 13
        r = 13.0
        y, z = -r * math.cos(a), r * math.sin(a)
        if y > 6:
            continue
        B.box((0, y - 1.0, z), (200.0, 3.2, 3.2), conc)
    for x in range(-100, 101, 12):                                            # 아치 갈빗대
        for k in range(14):
            a = math.pi * k / 13
            y, z = -13.6 * math.cos(a), 13.6 * math.sin(a)
            if y > 4:
                continue
            B.box((x, y - 0.8, z), (1.2, 3.0, 3.0), mat("sw_rib", "#2f3632", 0.8))
    pipe = mat("sw_pipe", "#6b5a3a", 0.5)
    for (y, z, r) in ((-10.6, 4.0, 1.0), (-10.0, 6.6, 0.6), (-9.0, 9.2, 0.45)):
        for x in range(-100, 100, 4):
            B.cone((x, y, z - r), r, r, 2 * r, pipe, sides=10)
    lamp = emit_mat("sw_lamp", "#6dff9a", 7.0)
    for x in range(-48, 49, 16):
        B.box((x, -11.4, 9.5), (1.4, 0.5, 0.8), lamp)
    B.box((-6.0, -10.8, 3.2), (3.0, 0.6, 4.0), m["black"])                    # 벽 단자
    B.box((-6.0, -10.45, 3.6), (2.2, 0.1, 2.0), emit_mat("sw_term", "#2ef2ff", 3.0))
    for k in range(4):
        B.box((-6.8 + k * 0.5, -10.4, 1.8), (0.25, 0.1, 0.25), m["neon"][k])
    B.box((10.0, 6.0, 12.6), (3.2, 3.2, 0.3), mat("sw_mh", "#555b56", 0.5))   # 맨홀 (천장)
    B.build()
    shaft = bpy_light = C.light((10.0, 6.0, 12.0), "#d8fff0", 1200.0, radius=1.2, shadow=True, kind="SPOT")
    shaft.rotation_euler = (0, 0, 0)
    for x in range(-32, 33, 16):
        C.light((x, -8.0, 8.0), "#6dff9a", 700.0, radius=2.0)
    C.neon_fills([(-6, 14, 6, 900), (6, 14, 6, 900), (0, 2, 9, 400)], color=(0.8, 1.0, 0.9))
