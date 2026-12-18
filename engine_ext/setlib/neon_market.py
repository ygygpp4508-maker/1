"""neon_market: 제타 시티 야시장 골목 (6편). 좁은 골목 양옆 노점(네온 차양, 홀로그램 메뉴), 머리 위 전선과 간판,
골목 끝(-y)은 막다른 콘크리트 벽, 바닥 맨홀. 룩: neon. (engine_ext, 2026-12)"""
import cyber_kit as C
import sets as S
from sets import Batch, mat, emit_mat, plane


def build(rng, lk):
    m = C.mats(lk)
    plane("nm_floor", -900, -900, 900, 900, 0.0, m["wet"])
    B = Batch("nm_alley")
    wall = mat("nm_wall", "#2a2d3a", 0.8)
    for sx in (-1, 1):                                                    # 골목 양쪽 건물
        B.box((sx * 14.0, -10.0, 22.0), (8.0, 90.0, 44.0), wall)
        for y in range(-50, 40, 6):
            for z in range(14, 42, 5):
                if rng.random() < 0.55:
                    B.box((sx * 9.9, y + rng.uniform(-1, 1), z), (0.12, 2.0, 1.4), m["win"][rng.randrange(4)])
    B.box((0, -32.0, 14.0), (22.0, 1.0, 28.0), mat("nm_end", "#3a3d48", 0.9))   # 막다른 벽
    for k in range(5):                                                    # 벽 그라피티 줄무늬
        B.box((-6 + k * 3.0, -31.4, 4 + (k % 2) * 2), (2.2, 0.1, 1.2), m["neon"][k])
    for i, y in enumerate((-24, -17, -10, -3)):                   # 노점: 카운터 + 차양 + 메뉴판
        for sx in (-1, 1):
            x = sx * 7.4
            B.box((x, y, 1.4), (3.0, 5.0, 2.8), m["bld"][(i + sx) % 5])
            B.box((x - sx * 0.2, y, 5.6), (4.2, 5.6, 0.25), m["bld"][(i + 1) % 5])
            B.box((x - sx * 2.2, y, 5.45), (0.15, 5.6, 0.15), m["neon"][(i * 2 + (sx > 0)) % 6])
            B.box((x + sx * 1.4, y, 3.8), (0.2, 3.6, 2.0), m["black"])
            B.box((x + sx * 1.3, y, 3.8), (0.1, 3.2, 1.6), m["win"][(i + 1) % 4])
            for k in range(3):
                B.box((x - sx * 0.6, y - 1.5 + k * 1.5, 3.0), (0.8, 0.8, 0.5),
                      mat("nm_food%d" % ((i + k) % 4), ("#ff8a3d", "#ffd23f", "#e04646", "#7ed957")[(i + k) % 4], 0.6))
    for y in range(-30, 2, 7):                                           # 머리 위 전선 + 걸린 간판
        B.box((0, y, 18.0 + (y % 3)), (20.0, 0.1, 0.1), m["black"])
        if y % 2 == 0:
            C.neon_sign(B, m, rng.uniform(-6, 6), y, 15.0, 2.4, 1.0, y // 7 + 3)
    B.box((2.5, -4.0, 0.03), (2.4, 2.4, 0.06), mat("nm_manhole", "#4a4d58", 0.4))   # 맨홀
    B.build()
    for (x, y, w) in ((-7.4, -14, "만두"), (7.4, -6, "꼬치"), (-7.4, -3, "칩 수리"), (7.4, -24, "중고 로봇")):
        C.text(w, (x, y + 3.0, 7.0), 1.0, "#ffffff", emit=6.0, yaw=90 if x < 0 else -90)
    for (x, y, c) in ((-6, -18, "#ff3fa4"), (6, -6, "#2ef2ff"), (-6, -8, "#ffd23f"), (6, -2, "#a45bff"), (0, -28, "#ff6a3d")):
        C.light((x, y, 5.0), c, 300.0, radius=2.0)
    C.neon_fills([(-5, 14, 8, 500), (5, 14, 8, 500)])
