"""cs_trap: 11편 열쇠 방 (함정). 방 x -10..10, y -14..9, 높이 12.
바닥 가운데 x -7..7, y -12..0 이 뚫린 깊은 구덩이 (소품 floor_tile 로 덮었다가 떨어뜨린다: 2x2 칸, 가운데 (x, y) = (-6+2i, -11+2j), i 0..6, j 0..5).
구덩이 건너 뒤 벽 앞 돌 받침 위에 금 열쇠가 떠 있다. 아이들은 앞쪽 단단한 바닥 (y 2..8).
"""
import castle_kit as CK
from sets import Batch, emit_mat, mat, plane, cutaway

X0, X1, Y0, Y1, H = -10.0, 10.0, -14.0, 9.0, 12.0
PX0, PX1, PY0, PY1 = -7.0, 7.0, -12.0, 0.0


def build(rng, lk):
    fl = CK.floor_tiles()
    plane("cst_f1", X0 - 30, PY1, X1 + 30, Y1 + 30, 0.0, fl)
    plane("cst_f2", X0 - 30, Y0 - 30, X1 + 30, PY0, 0.0, fl)
    plane("cst_f3", X0 - 30, PY0, PX0, PY1, 0.0, fl)
    plane("cst_f4", PX1, PY0, X1 + 30, PY1, 0.0, fl)
    P = Batch("cst_pit")                                            # 구덩이 벽 (아래로 갈수록 어둡게)
    sd = CK.stone_dark()
    deep = mat("cst_deep", "#0a0808", 1.0)
    P.box((0, PY1 + 0.25, -9.01), (PX1 - PX0, 0.5, 18.0), sd)   # 윗면이 바닥과 같은 높이면 반짝임 → 살짝 아래 (11편)
    P.box((0, PY0 - 0.25, -9.01), (PX1 - PX0, 0.5, 18.0), sd)
    P.box((PX0 - 0.25, (PY0 + PY1) / 2, -9.01), (0.5, PY1 - PY0, 18.0), sd)
    P.box((PX1 + 0.25, (PY0 + PY1) / 2, -9.01), (0.5, PY1 - PY0, 18.0), sd)
    P.box((0, (PY0 + PY1) / 2, -14.0), (PX1 - PX0, PY1 - PY0, 0.5), deep)
    for i in range(10):                                             # 구덩이 속 뾰족 돌
        P.cone((rng.uniform(PX0 + 1, PX1 - 1), rng.uniform(PY0 + 1, PY1 - 1), -13.8), 0.5, 0.0, 2.5, sd, sides=5)
    P.box((0, PY1 + 0.05, -0.14), (PX1 - PX0 + 0.4, 0.2, 0.3), mat("cst_edge", "#4a4540", 0.9))   # 턱 윗면은 바닥보다 0.01 위
    P.build()
    wall = CK.wall_brick()
    lp = []
    B = Batch("cst_back")
    B.box((0, Y0 - 0.5, H / 2), (X1 - X0, 1.0, H), wall)
    B.box((0, Y0 + 0.9, 1.5), (3.0, 2.0, 3.0), CK.stone())           # 열쇠 받침
    B.box((0, Y0 + 0.9, 3.1), (3.4, 2.4, 0.3), CK.stone_dark())
    g = mat("cst_key", "#e8c060", 0.3, emit=1.6)
    B.cone((-0.7, Y0 + 0.9, 4.3), 0.45, 0.45, 0.16, g, sides=20)
    B.box((0.35, Y0 + 0.9, 4.38), (1.6, 0.16, 0.2), g)
    B.box((0.95, Y0 + 0.9, 4.1), (0.16, 0.16, 0.5), g)
    for x in (-6.0, 6.0):
        CK.sconce(B, x, Y0 + 0.1, 5.0, 0, lp)
    cutaway(B.build(), (0, Y0, 0), (0, 1, 0))
    for side, xw in ((1, X0), (-1, X1)):
        S = Batch("cst_side%d" % side)
        S.box((xw - side * 0.5, (Y0 + Y1) / 2, H / 2), (1.0, Y1 - Y0, H), wall)
        CK.sconce(S, xw, 4.0, 5.0, -90 * side, lp)
        cutaway(S.build(), (xw, 0, 0), (side, 0, 0))
    F = Batch("cst_front")
    F.box((0, Y1 + 0.5, H / 2), (X1 - X0, 1.0, H), wall)
    cutaway(F.build(), (0, Y1, 0), (0, -1, 0))
    Cg = Batch("cst_ceil")
    Cg.box((0, (Y0 + Y1) / 2 + 14.0, H + 0.5), (X1 - X0 + 40, Y1 - Y0 + 30, 1.0), CK.stone_dark())
    cutaway(Cg.build(), (0, 0, H), (0, 0, -1))
    CK.lights(lp, color=(1.0, 0.68, 0.36), radius=0.3)
    CK.lights([(0, -11, 6, 300)], color=(1.0, 0.85, 0.5), radius=1.0)
    CK.lights([(0, 5, 9, 500)], color=(1.0, 0.74, 0.46), radius=3.0)
