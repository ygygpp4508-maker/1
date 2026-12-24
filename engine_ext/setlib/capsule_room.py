"""capsule_room: 유나의 캡슐형 원룸 (6편). 둥근 캡슐 침대, 책상 + 홀로그램 액자 자리, 스마트 거울(소품 mirror_*),
창밖 네온 야경, 천장 청록 라인 조명. 룩: neon_in. (engine_ext, 2026-12)"""
import cyber_kit as C
import sets as S
from sets import Batch, mat, emit_mat


def build(rng, lk):
    floor = S._noise_mat("cr_floor", "#c9cfd9", "#d3d8e2", scale=12.0, rough=0.35, bump=0.0, detail=2.0)
    wall = mat("cr_wall", "#e4e8ef", 0.6)
    C.room_shell("cr", 30.0, 26.0, 13.0, floor, wall)
    B = Batch("cr_dress")
    white = mat("cr_white", "#f4f6fa", 0.3)
    dark = mat("cr_dark", "#2a2e3a", 0.4)
    glow = emit_mat("cr_glow", "#2ef2ff", 5.0)
    for (x, y) in ((-14.6, 0), (14.6, 0)):                                  # 벽 라인 조명
        B.box((x + (0.3 if x < 0 else -0.3), y, 12.0), (0.1, 26.0, 0.2), glow)
    B.box((0, -12.6, 12.0), (30.0, 0.1, 0.2), glow)
    # 캡슐 침대 (왼쪽 뒤)
    B.box((-9.0, -8.0, 1.2), (9.0, 6.0, 2.4), white)
    B.box((-9.0, -8.0, 2.5), (8.4, 5.4, 0.4), mat("cr_sheet", "#8fd8ff", 0.7))
    B.box((-12.0, -8.0, 2.9), (2.0, 4.0, 0.6), white)
    B.box((-9.0, -10.6, 5.0), (9.0, 0.6, 5.0), white)
    B.box((-9.0, -10.2, 5.0), (8.0, 0.1, 0.2), glow)
    # 책상 + 의자 (오른쪽 뒤)
    B.box((9.0, -10.0, 3.0), (7.0, 3.0, 0.3), white)
    for sx in (-1, 1):
        B.box((9.0 + sx * 3.2, -10.0, 1.5), (0.3, 2.8, 3.0), dark)
    B.box((9.0, -7.0, 1.8), (2.2, 2.2, 0.3), dark)
    B.box((9.0, -7.0, 0.9), (0.3, 0.3, 1.8), dark)
    B.build()
    C.window_city(0.0, -12.65, 7.5, 9.0, 6.0, rng)
    B2 = Batch("cr_frame")
    B2.box((0.0, -12.5, 4.4), (9.6, 0.3, 0.3), dark)
    B2.box((0.0, -12.5, 10.6), (9.6, 0.3, 0.3), dark)
    B2.build()
    C.light((0, 6, 11.0), "#dff6ff", 450.0, radius=5.0, shadow=True)
    C.light((-9, -6, 8.0), "#8fd8ff", 300.0, radius=3.0)
    C.neon_fills([(-5, 14, 7, 250), (5, 14, 7, 250)], color=(0.9, 0.95, 1.0))
