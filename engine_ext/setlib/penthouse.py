"""penthouse: 벨로라 타워 꼭대기 회장 펜트하우스 (6편). 통유리 너머 도시 야경, 금색 책상, 흰 소파. 룩: server."""
import cyber_kit as C
import sets as S
from sets import Batch, mat, emit_mat, plane


def build(rng, lk):
    floor = S._noise_mat("ph_floor", "#e9e4d8", "#f2ede2", scale=8.0, rough=0.12, bump=0.0, detail=2.0)
    plane("ph_floor", -200, -200, 200, 200, 0.0, floor)
    C.window_city(0.0, -16.0, 9.0, 70.0, 18.0, rng)
    B = Batch("ph_room")
    gold = mat("ph_gold", "#d9a93a", 0.25)
    for x in range(-35, 36, 7):
        B.box((x, -15.8, 9.0), (0.4, 0.4, 18.0), gold)
    B.box((0, -15.8, 18.2), (72.0, 0.6, 0.5), gold)
    B.box((6.0, -8.0, 2.4), (8.0, 3.6, 0.4), gold)                            # 책상
    B.box((6.0, -8.0, 1.2), (7.0, 3.0, 2.2), mat("ph_desk", "#1e1e22", 0.3))
    B.box((-9.0, -9.0, 1.2), (8.0, 3.0, 2.4), mat("ph_sofa", "#f6f2e8", 0.6))
    B.box((-9.0, -10.4, 3.0), (8.0, 0.6, 3.0), mat("ph_sofa", "#f6f2e8", 0.6))
    B.build()
    C.light((0, 4, 14.0), "#ffe6b0", 1500.0, radius=6.0, shadow=True)
    C.neon_fills([(-6, 16, 8, 500), (6, 16, 8, 500)], color=(1.0, 0.92, 0.8))
