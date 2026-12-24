"""hb_cafe: 한빛중학교 급식실 (8편). 뒤벽 y=-12: 스테인리스 배식대(반찬통, 국통, 밥솥, 식판 더미), 메뉴판, 손 씻는 곳.
긴 급식 테이블 4줄 + 의자. 구석 테이블은 오른쪽 (x 12, y 2) -> 민호/지우/강태가 혼자 먹는 자리.
왼쪽 벽 x=-18: 큰 창(햇빛). 앞벽(+y)은 카메라에 안 보이고 그림자만. 룩: hb_in. (engine_ext, 2026-12)"""
import school_kit as H
import sand_kit as K
import sets_school as SS
from sets import Batch, plane, cutaway, emit_mat

X0, X1, Y0, Y1, HT = -18.0, 18.0, -12.0, 9.0, 14.5


def table(B, m, x, y, L, chairs=True, rng=None, trays=0):
    B.box((x, y, 2.6), (L, 2.6, 0.18), H.mat("hb_tabletop", "#eef1f2", 0.35))
    B.box((x, y, 2.48), (L - 0.2, 2.4, 0.12), m["steel"])
    for sx in (-1, 1):
        B.box((x + sx * (L / 2 - 0.6), y, 1.25), (0.25, 2.0, 2.5), m["metal"])
    if chairs:
        n = int(L / 1.8)
        for k in range(n):
            cx = x - L / 2 + 0.9 + k * 1.8
            for sy in (-1, 1):
                B.box((cx, y + sy * 2.0, 1.5), (1.2, 1.1, 0.14), H.mat("hb_chair", "#6d93b8", 0.5))
                B.box((cx, y + sy * 2.0, 0.75), (0.14, 0.14, 1.5), m["metal"])


def build(rng, lk):
    m = H.mats()
    plane("hb_c_floor", X0 - 30, Y0 - 20, X1 + 30, Y1 + 20, 0.0,
          H.tile_mat("hb_cafefloor", "#d6dcd8", "#c8cfca", "#aab1ac", tile=(2.0, 2.0), rough=0.3, bump=0.06, jitter=0.05))
    B = Batch("hb_c")
    # 뒤벽: 타일 벽 + 배식대
    B.box((0, Y0 - 0.3, HT / 2), (X1 - X0, 0.6, HT), H.tile_mat("hb_walltile", "#f4f2ea", "#ecebe2", "#d0cec4", tile=(1.0, 1.0), rough=0.3, bump=0.1, jitter=0.03))
    B.box((0, Y0 + 1.4, 1.6), (26.0, 2.6, 3.2), m["steel"])                          # 배식대 몸통
    B.box((0, Y0 + 1.4, 3.25), (26.4, 2.8, 0.12), H.mat("hb_steelbright", "#dfe4e8", 0.18))
    B.box((0, Y0 + 3.0, 3.6), (26.0, 0.3, 0.12), m["steel"])                          # 식판 미끄럼대
    for k in range(7):                                                              # 반찬통 (색 다른 반찬)
        x = -10.5 + k * 3.5
        B.box((x, Y0 + 1.3, 3.45), (2.8, 1.8, 0.35), m["steel"])
        B.box((x, Y0 + 1.3, 3.6), (2.5, 1.5, 0.1), H.mat("hb_food%d" % k, ("#e8e2cf", "#d9482e", "#6a9a3a", "#f2c84a",
                                                                         "#8a5a3a", "#e07a3a", "#f6f3ea")[k], 0.6))
    for x in (-13.5, 13.5):                                                         # 국통 + 밥솥
        K.lathe("hb_pot", [(0, 0), (1.3, 0), (1.3, 2.2), (1.4, 2.3), (0, 2.3)], m["steel"], 28, loc=(x, Y0 + 1.4, 3.3))
    for k in range(10):                                                             # 식판 더미
        B.box((15.5, Y0 + 3.2, 3.4 + k * 0.12), (2.6, 1.8, 0.1), H.mat("hb_tray", "#c9cfd4", 0.25))
    B.box((0, Y0 + 0.1, 8.2), (12.0, 0.2, 3.6), m["board"])                          # 메뉴판
    B.box((0, Y0 + 0.05, 8.2), (12.6, 0.15, 4.2), m["wood_dk"])
    for sx in (-1, 1):                                                              # 배식대 위 후드 + 조명
        B.box((sx * 7, Y0 + 2.0, 9.6), (11.0, 3.6, 0.6), m["steel"])
    # 테이블 4줄
    for y in (-3.0, 3.0):
        for x in (-9.0, 9.0):
            table(B, m, x, y, 12.0)
    table(B, m, 12.8, 7.2, 5.4)                                                     # 구석 작은 테이블
    # 왼쪽 벽 (큰 창 3개) - 카메라 쪽이 아니므로 보임
    yW = X0 - 0.3
    B.box((yW, (Y0 + Y1) / 2, 1.6), (0.6, Y1 - Y0, 3.2), m["low"])
    B.box((yW, (Y0 + Y1) / 2, (8.6 + HT) / 2), (0.6, Y1 - Y0, HT - 8.6), m["wall"])
    for k, y in enumerate((-8.0, -1.0, 6.0)):
        B.box((yW, y, 6.0), (0.1, 6.0, 5.2), m["glass_in"])
        B.box((yW + 0.2, y, 6.0), (0.2, 0.2, 5.2), m["trim"])
        B.box((yW + 0.2, y, 3.5), (0.5, 6.6, 0.2), m["trim"])
        B.box((yW + 0.2, y, 8.55), (0.3, 6.4, 0.18), m["trim"])
    for y in (-11.0, -4.5, 2.5, 8.8):
        B.box((yW, y, 6.0), (0.6, 0.9, 5.2), m["wall"])
    # 오른쪽 벽 (손 씻는 곳 + 시계 + 포스터)
    xr = X1 + 0.3
    B.box((xr, (Y0 + Y1) / 2, HT / 2), (0.6, Y1 - Y0, HT), m["wall"])
    B.box((xr - 0.3, (Y0 + Y1) / 2, 1.6), (0.2, Y1 - Y0, 3.2), m["low"])
    B.box((xr - 1.2, -6.0, 2.8), (1.8, 6.0, 0.5), m["steel"])
    for k in range(3):
        B.box((xr - 0.6, -8.0 + 2 * k, 3.6), (0.8, 0.12, 0.12), m["steel"])
    B.box((xr - 0.4, 1.0, 6.4), (0.1, 3.0, 4.0), H.mat("hb_nutri", "#bfe3c4", 0.6))
    H.build(B, 0.035)
    H.text("오늘의 메뉴", (0, Y0 + 0.22, 9.4), 0.8, "#f8f6ea", rot=(90, 0, 180))
    H.text("잡곡밥  미역국  제육볶음", (0, Y0 + 0.22, 8.2), 0.55, "#f2e6a0", rot=(90, 0, 180))
    H.text("배추김치  요구르트", (0, Y0 + 0.22, 7.2), 0.55, "#f2e6a0", rot=(90, 0, 180))
    # 앞벽 (안 보임, 그림자만) + 천장
    F = Batch("hb_c_front")
    F.box((0, Y1 + 0.3, HT / 2), (X1 - X0 + 20, 0.6, HT), m["wall"])
    for ob in F.build():
        ob.visible_camera = False
    C = Batch("hb_c_ceil")
    C.box((0, 0, HT + 0.2), (X1 - X0 + 40, Y1 - Y0 + 40, 0.4), H.mat("hb_ceil", "#f3f1ea", 0.85))
    H.ceiling_lights(C, m, X0, X1, -6, 6, HT, 9.0)
    H.ceiling_lights(C, m, X0, X1, 0, 10, HT, 9.0)
    cutaway(C.build(), (0, 0, HT), (0, 0, -1))
    SS.area_light((0, -1.0, HT - 0.6), (30.0, 16.0), 3200.0, "#fff6ea", shadow=True)
    S_ = __import__("sets")
    S_.point((-14, 0, 6), "#fff2da", 300.0, 2.0)
