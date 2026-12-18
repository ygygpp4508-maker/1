"""neon_plaza: 벨로라 타워 앞 중앙 광장 (6편). 둥근 광장, 가운데 홀로그램 분수, 바로 뒤(-y)에 금빛 벨로라 타워와
대형 전광판, 양옆 빌딩 벽 전광판 틀(소품 billboard_* 를 붙임). 룩: neon / neon_dawn. (engine_ext, 2026-12)"""
import math

import cyber_kit as C
import sets as S
from sets import Batch, mat, emit_mat, plane


def build(rng, lk):
    m = C.backdrop(rng, lk, front_y=-70.0, tower=(0.0, -110.0))
    plane("pz_ground", -900, -900, 900, 900, 0.0, m["wet"])
    G = Batch("pz_ground")
    tile = S._noise_mat("pz_tile", "#3a3f52", "#454a60", scale=14.0, rough=0.3, bump=0.01, detail=2.0)
    G.cone((0, -6, 0.0), 34.0, 34.0, 0.12, tile, sides=40)
    ring = emit_mat("pz_ring", "#2ef2ff", 2.0)
    for r in (12.0, 24.0):
        for k in range(48):
            a = 2 * math.pi * k / 48
            G.box((r * math.cos(a), -6 + r * math.sin(a), 0.14), (1.4, 0.2, 0.05), ring, yaw=math.degrees(a) + 90)
    G.build(shadows=False)
    B = Batch("pz_dress")
    B.cone((0, -16, 0), 5.0, 5.0, 1.2, m["trim"], sides=24)                # 홀로그램 분수
    for k in range(10):
        a = 2 * math.pi * k / 10
        B.box((3.0 * math.cos(a), -16 + 3.0 * math.sin(a), 4.0 + (k % 3)), (0.3, 0.3, 6.0 + (k % 3) * 2),
              m["neon"][1 if k % 2 else 2])
    for sx in (-1, 1):                                                      # 양옆 빌딩 + 벽 전광판 틀
        for j, y in enumerate((-40, -10, 20)):
            h = 50 + 20 * ((j + (sx > 0)) % 2)
            B.box((sx * 48, y, h / 2), (16, 26, h), m["bld"][(j + 2) % 5])
            B.box((sx * 39.6, y, 18), (0.6, 18, 12), m["black"])
            C.holo_billboard(B, m, sx * 39.4, y, 34, 0.1, 6, j + 3)
        for z in range(6, 60, 5):
            B.box((sx * 39.95, -25 + (z % 10), z), (0.1, 3.0, 1.2), m["win"][z % 4])
    for x in range(-30, 31, 15):
        C.street_lamp(B, m, x, -30.0, 1)
    B.build()
    dawn = lk.get("name") == "neon_dawn"
    if not dawn:
        for x, c in ((-20, "#ff3fa4"), (0, "#2ef2ff"), (20, "#a45bff")):
            C.light((x, -14.0, 7.0), c, 1200.0, radius=3.0)
        C.neon_fills([(-8, 16, 9, 800), (8, 16, 9, 800), (0, 4, 12, 400)])
    else:
        C.neon_fills([(-8, 16, 9, 350), (8, 16, 9, 350)], color=(1.0, 0.86, 0.75))
