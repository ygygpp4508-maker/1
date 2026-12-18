"""server_room: 벨로라 타워 꼭대기 서버실 (6편). 푸른 서버 기둥 줄(깜빡이는 불빛), 가운데 뒤 메인 단자,
천장 케이블, 바닥 발광 라인, 뒤 통유리 너머 야경. variant=lobby: 타워 로비 (높은 천장, 금색 로고, 경비 로봇 자리).
룩: server. (engine_ext, 2026-12)"""
import cyber_kit as C
import sets as S
from sets import Batch, mat, emit_mat, plane


def build(rng, lk, lobby=False):
    floor = S._noise_mat("sv_floor", "#151a26", "#1b2130", scale=10.0, rough=0.15, bump=0.0, detail=2.0)
    plane("sv_floor", -200, -200, 200, 200, 0.0, floor)
    B = Batch("sv_room")
    dark = mat("sv_dark", "#10131c", 0.35)
    rack = mat("sv_rack", "#1f2533", 0.3)
    blue = emit_mat("sv_blue", "#3a8bff", 6.0)
    cyan = emit_mat("sv_cyan", "#2ef2ff", 6.0)
    gold = emit_mat("sv_gold", "#ffcf5a", 4.0)
    H = 26.0 if lobby else 16.0
    B.box((0, -34.0, H / 2), (90.0, 1.0, H), dark)
    C.window_city(0.0, -33.4, H * 0.55, 60.0, H * 0.7, rng)
    for x in range(-30, 31, 10):
        B.box((x, -33.2, H * 0.55), (0.5, 0.5, H * 0.75), mat("sv_mul", "#2a3040", 0.3))
    for y in range(-30, 30, 2):
        B.box((0, y, 0.02), (0.25, 1.2, 0.03), cyan)
    if not lobby:
        for sx in (-1, 1):                                                    # 서버 기둥 줄
            for y in range(-26, 14, 6):
                x = sx * 10.0
                B.box((x, y, 6.0), (3.0, 3.0, 12.0), rack)
                for z in range(1, 12):
                    if rng.random() < 0.7:
                        B.box((x - sx * 1.55, y + rng.uniform(-0.9, 0.9), z + 0.3), (0.08, 0.35, 0.12),
                              blue if rng.random() < 0.7 else cyan)
                B.box((x - sx * 1.55, y, 11.6), (0.06, 2.6, 0.12), cyan)
        for x in range(-12, 13, 3):                                         # 천장 케이블
            B.box((x, -10, 15.4), (0.4, 50.0, 0.4), dark)
        B.box((0, -26.0, 4.0), (8.0, 3.0, 8.0), dark)                         # 메인 단자
        B.box((0, -24.45, 5.0), (6.0, 0.1, 4.0), emit_mat("sv_main", "#2ef2ff", 2.5))
        B.box((0, -24.4, 2.2), (1.2, 0.2, 0.8), gold)                         # 칩 꽂는 자리
        B.box((0, -26.0, 8.5), (8.4, 3.4, 1.0), gold)
    else:
        for sx in (-1, 1):
            for y in range(-28, 12, 10):
                B.box((sx * 16.0, y, H / 2), (2.0, 2.0, H), mat("sv_col", "#2a2f3e", 0.25))
                B.box((sx * 14.9, y, H / 2), (0.1, 0.6, H * 0.9), gold)
        B.box((0, -30.0, 1.6), (14.0, 3.0, 3.2), mat("sv_desk", "#e9edf3", 0.3))
        B.box((0, -28.45, 2.8), (12.0, 0.1, 0.3), gold)
    B.build()
    C.text("BELORA", (0, -33.0 if lobby else -24.3, H - 4.0 if lobby else 10.2), 3.0 if lobby else 1.0, "#ffcf5a",
           emit=6.0)
    for x, y in ((-6, -10), (6, -10), (0, -22), (-6, 6), (6, 6)):
        C.light((x, y, H - 2.0), "#5aa0ff", 450.0, radius=3.0)
    C.neon_fills([(-6, 16, 8, 600), (6, 16, 8, 600)], color=(0.75, 0.85, 1.0))
