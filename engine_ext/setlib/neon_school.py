"""neon_school: 제타 고등학교 정문 (6편). 유리벽 학교 건물(앞면이 열린 기둥 틀이라 교실 안이 보임), 교실 책상줄,
정문 레이저 게이트 자리(소품 laser_gate), 학교 간판. 룩: neon_day (흐린 미래 낮) / neon. (engine_ext, 2026-12)"""
import cyber_kit as C
import sets as S
from sets import Batch, mat, emit_mat, plane


def build(rng, lk):
    m = C.backdrop(rng, lk, front_y=-60.0)
    plane("sc_ground", -900, -900, 900, 900, 0.0, m["walk"])
    B = Batch("sc_school")
    white = mat("sc_white", "#dfe5ee", 0.35)
    floor = mat("sc_floor", "#9aa6b8", 0.3)
    # 건물: 앞면 y=-16, 안쪽 교실 y -16..-30, 2층
    B.box((0, -30.5, 10.0), (60.0, 1.0, 20.0), white)
    for sx in (-1, 1):
        B.box((sx * 30.0, -23.0, 10.0), (1.0, 15.0, 20.0), white)
    for z in (0.15, 10.0, 20.0):
        B.box((0, -23.0, z), (60.0, 15.0, 0.3), floor if z < 1 else white)
    for x in range(-30, 31, 5):                                             # 유리 기둥 틀
        B.box((x, -16.0, 10.0), (0.35, 0.35, 20.0), m["metal"])
    for z in (5.0, 9.9, 15.0, 19.9):
        B.box((0, -16.0, z), (60.0, 0.3, 0.25), m["metal"])
    B.box((0, -16.2, 10.0), (60.0, 0.05, 0.25), m["neon"][1])
    for r in range(3):                                                      # 1층 교실 책상
        for c in range(-4, 5):
            if c == 0:
                continue
            B.box((c * 3.2, -20.0 - r * 3.0, 1.4), (2.0, 1.2, 0.15), white)
            B.box((c * 3.2, -20.0 - r * 3.0, 0.7), (0.2, 0.2, 1.4), m["metal"])
    B.box((0, -29.9, 5.0), (14.0, 0.1, 4.0), emit_mat("sc_board", "#2ef2ff", 0.8))   # 홀로그램 칠판
    for sx in (-1, 1):                                                       # 담장 + 정문 기둥
        B.box((sx * 22.0, -2.0, 1.6), (32.0, 0.6, 3.2), m["trim"])
        B.box((sx * 22.0, -1.7, 3.0), (32.0, 0.1, 0.2), m["neon"][1])
        B.box((sx * 5.6, -2.0, 4.0), (1.6, 1.6, 8.0), m["metal"])
    B.build()
    C.text("제타 고등학교", (0, -15.6, 22.5), 2.4, "#2ef2ff", emit=7.0)
    night = lk.get("name") == "neon"
    if night:
        C.neon_fills([(-7, 14, 8, 700), (7, 14, 8, 700), (0, -22, 9, 500)])
    else:
        C.neon_fills([(0, -22, 9, 400)], color=(0.9, 0.95, 1.0))
