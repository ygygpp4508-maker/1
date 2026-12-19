"""cs_stairs: 11편 거꾸로 뒤집힌 계단 방. 방 x -14..14, y -16..10, 높이 22.
바닥엔 뒤 벽 쪽(-y)으로 올라가는 돌계단, 천장엔 똑같은 계단이 거꾸로 매달려 있고, 샹들리에는 바닥에서 거꾸로 솟고,
초상화·창문도 위아래가 뒤집혀 있다. (카메라 roll 180 으로 돌리면 아이들이 천장에 선 것처럼 보인다)
배우 무대: 원점 주변 바닥 (x -6..6, y -2..8).
"""
import castle_kit as CK
from sets import Batch, emit_mat, mat, plane, cutaway

X0, X1, Y0, Y1, H = -14.0, 14.0, -16.0, 10.0, 22.0


def flight(B, z0, flip, x=0.0, steps=10, w=7.0, rise=0.9, run=1.3, y0=-1.5):
    st, iron = CK.stone(), mat("cs_iron", CK.IRON, 0.5)
    for i in range(steps):
        h = rise * (i + 1)
        zc = z0 + (h / 2 if flip > 0 else -h / 2)
        B.box((x, y0 - run * i - run / 2, zc), (w, run, h), st)
        for sx in (-1, 1):
            if i % 2 == 0:
                zz = z0 + flip * (h + 1.2)
                B.box((x + sx * (w / 2 - 0.2), y0 - run * i - run / 2, zz), (0.16, 0.16, 2.4), iron)
    for sx in (-1, 1):
        for i in range(steps):
            zz = z0 + flip * (rise * (i + 1) + 2.4)
            ri = w / 2 - 0.2 - (0.05 if flip < 0 else 0.0)   # 위·아래 난간이 가운데서 만날 때 같은 평면에 겹치지 않게 (11편)
            B.box((x + sx * ri, y0 - run * i - run / 2, zz), (0.22, run + 0.05, 0.2), iron)


def build(rng, lk):
    plane("css_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, CK.floor_tiles())
    lp = []
    S = Batch("css_stairs")
    flight(S, 0.0, 1, x=0.0)
    flight(S, H, -1, x=0.0)
    S.box((0, -1.5 - 13.0 - 3.0, 9.0 / 2), (7.0, 6.0, 9.0), CK.stone())          # 위 계단참 (바닥)
    S.box((0, -1.5 - 13.0 - 3.0, H - 4.5), (7.0, 6.0, 9.0), CK.stone())          # 거꾸로 계단참 (천장)
    S.build()
    wall = CK.wall_brick()
    B = Batch("css_back")
    B.box((0, Y0 - 0.5, H / 2), (X1 - X0, 1.0, H), wall)
    CK.arch_window(B, -9.0, Y0 + 0.1, 8.0, 2.4, 6.0, 0, "#c8b8ff", 1.2)
    CK.arch_window(B, 9.0, Y0 + 0.1, H - 8.0, 2.4, 6.0, 0, "#c8b8ff", 1.2)        # 이 창은 위쪽 (뒤집힌 방 느낌)
    cutaway(B.build(), (0, Y0, 0), (0, 1, 0))
    for side, xw in ((1, X0), (-1, X1)):
        W = Batch("css_side%d" % side)
        W.box((xw - side * 0.5, (Y0 + Y1) / 2, H / 2), (1.0, Y1 - Y0, H), wall)
        for y in (-8.0, 2.0):
            CK.sconce(W, xw, y, 5.0, -90 * side, lp)
            CK.sconce(W, xw, y + 3.0, H - 5.0, -90 * side, None)
        # 뒤집힌 액자 (위쪽)
        W.box((xw - side * 0.3, -3.0, H - 6.0), (0.3, 3.2, 4.0), mat("cs_gold", CK.GOLD, 0.4))
        W.box((xw - side * 0.45, -3.0, H - 6.0), (0.3, 2.7, 3.5), mat("css_paint", "#3a4a3a", 0.8))
        cutaway(W.build(), (xw, 0, 0), (side, 0, 0))
    F = Batch("css_front")
    F.box((0, Y1 + 0.5, H / 2), (X1 - X0, 1.0, H), wall)
    cutaway(F.build(), (0, Y1, 0), (0, -1, 0))
    Cg = Batch("css_ceil")
    Cg.box((0, (Y0 + Y1) / 2 + 14.0, H + 0.5), (X1 - X0 + 40, Y1 - Y0 + 30, 1.0), CK.floor_tiles())
    Cg.box((0, 4.0, H - 0.03), (5.2, 12.0, 0.06), CK.carpet())                  # 천장에 붙은 카펫
    cutaway(Cg.build(), (0, 0, H), (0, 0, -1))
    C = Batch("css_chand")                                                     # 바닥에서 거꾸로 솟은 샹들리에 (천장 걸이 대신)
    CK.chandelier(C, -7.5, 5.0, H - 9.0, 1.6, 8, None)
    C.build()
    C2 = Batch("css_chand2")
    CK.chandelier(C2, 7.5, 5.0, H - 9.0, 1.6, 8, lp)
    C2.build()
    CK.lights(lp, color=(1.0, 0.68, 0.36), radius=0.3)
    CK.lights([(0, 3, 10, 900), (0, -10, 12, 700)], color=(0.9, 0.78, 1.0), radius=4.0)
