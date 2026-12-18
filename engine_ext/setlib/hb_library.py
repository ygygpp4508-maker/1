"""hb_library: 한빛중학교 도서실 (8편). 뒤벽 y=-10 과 왼쪽 벽이 전부 책장(칸마다 키·색이 다른 책, 기울어진 책, 북엔드),
가운데 원목 열람 테이블 2개 + 스탠드, 대출 데스크, 지구본, 화분, '조용히' 표지, 창(오후 햇빛). 룩: hb_in. (engine_ext, 2026-12)"""
import math

import school_kit as H
import sand_kit as K
import sets_school as SS
from sets import Batch, plane, cutaway, emit_mat

X0, X1, Y0, Y1, HT = -16.0, 16.0, -10.0, 8.0, 14.0


def shelf(B, m, rng, x0, x1, y, face=1, h=8.4, rows=5, yaw_axis="x"):
    for x in (x0, x1):
        B.box((x, y, h / 2), (0.3, 1.6, h), m["wood_dk"])
    for r in range(rows + 1):
        B.box(((x0 + x1) / 2, y, 0.3 + r * (h - 0.6) / rows), (x1 - x0, 1.6, 0.2), m["wood"])
    B.box(((x0 + x1) / 2, y - face * 0.75, h / 2), (x1 - x0, 0.1, h), m["wood_dk"])
    for r in range(rows):
        z0 = 0.4 + r * (h - 0.6) / rows
        x = x0 + 0.3
        while x < x1 - 0.5:
            w = rng.uniform(0.22, 0.42)
            bh = rng.uniform(1.0, 1.45)
            tilt = rng.random() < 0.06
            if rng.random() < 0.04:
                x += 0.6
                continue
            B.box((x + w / 2, y + face * 0.05, z0 + bh / 2), (w, 1.25, bh), m["book"][rng.randrange(10)],
                  yaw=0)
            if tilt:
                pass
            x += w + 0.02


def build(rng, lk):
    m = H.mats()
    plane("hb_l_floor", X0 - 30, Y0 - 20, X1 + 30, Y1 + 20, 0.0, H.tile_mat("hb_libfloor", "#b88a5a", "#a97c4f", "#7a5a3c", tile=(5.0, 0.7), rough=0.45, bump=0.1, jitter=0.1))
    B = Batch("hb_l")
    B.box((0, Y0 - 0.3, HT / 2), (X1 - X0, 0.6, HT), m["wall2"])
    for k, (a, b) in enumerate(((-15, -9.5), (-9, -3.5), (3.5, 9), (9.5, 15))):
        shelf(B, m, rng, a, b, Y0 + 0.9)
    B.box((0, Y0 + 0.05, 6.5), (6.0, 0.1, 4.0), H.mat("hb_libposter", "#a7d3f4", 0.6))     # 독서 포스터
    # 왼쪽 벽: 창 두 개 + 아래 낮은 책장
    xw = X0 - 0.3
    B.box((xw, 0, 1.4), (0.6, Y1 - Y0, 2.8), m["wall2"])
    B.box((xw, 0, (8.3 + HT) / 2), (0.6, Y1 - Y0, HT - 8.3), m["wall2"])
    for y in (-4.5, 3.5):
        B.box((xw, y, 5.8), (0.1, 6.0, 5.0), m["glass_in"])
        B.box((xw + 0.2, y, 5.8), (0.2, 0.2, 5.0), m["trim"])
    for y in (-9.2, -0.5, 7.5):
        B.box((xw, y, 5.8), (0.6, 2.0 if abs(y) < 1 else 1.4, 5.0), m["wall2"])
    # 열람 테이블 + 의자 + 스탠드 + 펼친 책
    for (tx, ty) in ((-5.0, -1.0), (6.0, 2.0)):
        B.box((tx, ty, 2.7), (7.0, 3.2, 0.25), K.wood_mat("hb_libtable", "#c08a52", "#d6a066", 0.8))
        for sx in (-1, 1):
            for sy in (-1, 1):
                B.box((tx + sx * 3.1, ty + sy * 1.3, 1.3), (0.3, 0.3, 2.6), m["wood_dk"])
        for k in range(3):
            for sy in (-1, 1):
                cx = tx - 2.2 + k * 2.2
                B.box((cx, ty + sy * 2.3, 1.6), (1.3, 1.2, 0.15), m["wood"])
                B.box((cx, ty + sy * 2.9, 2.5), (1.3, 0.15, 1.8), m["wood"])
                for dx in (-0.5, 0.5):
                    B.box((cx + dx, ty + sy * 2.3, 0.8), (0.12, 0.12, 1.6), m["wood_dk"])
        B.box((tx + 2.6, ty - 0.8, 2.95), (0.6, 0.6, 0.15), m["green_m"])          # 스탠드
        B.box((tx + 2.6, ty - 0.8, 3.7), (0.1, 0.1, 1.5), m["green_m"])
        B.box((tx + 2.3, ty - 0.8, 4.45), (1.2, 0.8, 0.4), m["green_m"])
        B.box((tx - 1.0, ty + 0.3, 2.88), (1.6, 1.1, 0.1), m["paper"], 8)
    # 대출 데스크 (오른쪽) + 모니터 + 지구본 + 화분
    B.box((12.5, 4.0, 1.6), (5.0, 2.2, 3.2), m["wood"])
    B.box((12.5, 4.0, 3.3), (5.4, 2.6, 0.2), m["wood_dk"])
    B.box((13.2, 3.8, 4.4), (1.8, 0.2, 1.2), m["black"])
    B.box((13.2, 3.7, 4.4), (1.6, 0.05, 1.0), emit_mat("hb_screen", "#cfe8ff", 0.8))
    K.lathe("hb_globe_st", [(0, 0), (0.6, 0), (0.1, 0.3), (0.1, 1.2), (0, 1.2)], m["wood_dk"], 16, loc=(11.0, 4.5, 3.4))
    gl = K.lathe("hb_globe", [(0, -0.8), (0.45, -0.69), (0.7, -0.4), (0.8, 0), (0.7, 0.4), (0.45, 0.69), (0, 0.8)],
                 H.mat("hb_globem", "#3f86c8", 0.4), 24, loc=(11.0, 4.5, 5.3))
    for (px, py) in ((-14.0, 6.5), (15.0, -8.5)):
        K.lathe("hb_pot", [(0, 0), (0.8, 0), (1.0, 1.6), (0, 1.6)], K.clay_mat("hb_potc", "#c8744a"), 20, loc=(px, py, 0))
    M = K.Merge("hb_l_plants")
    for (px, py) in ((-14.0, 6.5), (15.0, -8.5)):
        for k in range(6):
            a = k * 1.05
            M.pebble((px + 0.6 * math.cos(a), py + 0.6 * math.sin(a), 2.4 + 0.3 * (k % 2)), 0.9, m["leaf"], squash=0.7, seed=k)
    for ob in M.build():
        K.subsurf(ob, 1)
    H.build(B, 0.03)
    H.text("도서실", (0, Y0 + 0.12, 9.2), 0.9, "#2a4a8a", rot=(90, 0, 180))
    H.text("조용히 해 주세요", (0, Y0 + 0.12, 7.0), 0.5, "#1f2a44", rot=(90, 0, 180))
    F = Batch("hb_l_front")
    F.box((0, Y1 + 0.3, HT / 2), (X1 - X0 + 20, 0.6, HT), m["wall"])
    for ob in F.build():
        ob.visible_camera = False
    R = Batch("hb_l_right")
    R.box((X1 + 0.3, 0, HT / 2), (0.6, Y1 - Y0, HT), m["wall2"])
    cutaway(R.build(), (X1, 0, 0), (-1, 0, 0))
    C = Batch("hb_l_ceil")
    C.box((0, 0, HT + 0.2), (X1 - X0 + 40, Y1 - Y0 + 40, 0.4), H.mat("hb_ceil", "#f3f1ea", 0.85))
    H.ceiling_lights(C, m, X0, X1, -6, 6, HT, 8.0)
    cutaway(C.build(), (0, 0, HT), (0, 0, -1))
    SS.area_light((0, -1.0, HT - 0.6), (26.0, 14.0), 2200.0, "#fff3e2", shadow=True)
