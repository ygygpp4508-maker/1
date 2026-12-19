"""cs_corridor: 11편 촛불 복도. x 방향으로 긴 복도 (x -44..44, y -6..6, 높이 13).
뒤 벽(y -6)에 나무 문(x -18, 18), 아치 장식, 벽 촛대, 걸개. 초상화는 소품 portrait_* 로 뒤 벽 (x, -5.6, 6.5) 에.
가운데(x 0) 뒤 벽엔 열쇠가 새겨진 문 (함정 방 입구). 움직이는 벽은 소품 cs_slab.
룩: cs_hall / cs_midnight / cs_morning. 앞 벽·천장은 cutaway.
"""
import castle_kit as CK
from sets import Batch, emit_mat, mat, plane, cutaway

X0, X1, Y0, Y1, H = -44.0, 44.0, -6.0, 6.0, 13.0


def door(B, x, y, carved_key=False):
    wood, iron = CK.wood(), mat("cs_iron", CK.IRON, 0.5)
    B.box((x, y + 0.2, 3.6), (4.6, 0.6, 7.2), CK.stone_dark())
    B.cone((x, y + 0.2, 7.2), 2.3, 0.0, 1.6, CK.stone_dark(), sides=4, rot=0.785)
    B.box((x, y + 0.55, 3.2), (3.4, 0.3, 6.4), wood)
    for z in (1.2, 5.2):
        B.box((x, y + 0.75, z), (3.3, 0.15, 0.3), iron)
    B.box((x + 1.1, y + 0.8, 3.2), (0.3, 0.2, 0.3), mat("cs_gold", CK.GOLD, 0.4))
    if carved_key:                                                  # 문 위 돌에 새긴 열쇠 (금빛)
        g = mat("cs_gold_e", "#d9b25a", 0.35, emit=0.6)
        B.cone((x - 0.6, y + 0.62, 7.4), 0.35, 0.35, 0.1, g, sides=16, rot=0.0)
        B.box((x + 0.3, y + 0.62, 7.4), (1.4, 0.1, 0.18), g)
        B.box((x + 0.85, y + 0.62, 7.15), (0.15, 0.1, 0.4), g)


def build(rng, lk):
    plane("csc_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, CK.floor_tiles())
    C = Batch("csc_carpet")
    C.box((0, 0, 0.008), (X1 - X0, 4.0, 0.016), CK.carpet())   # 얇게 (11편 겹침 수정)
    for sy in (-1, 1):
        C.box((0, sy * 2.15, 0.011), (X1 - X0, 0.3, 0.022), mat("cs_gold_t", "#b8964a", 0.4))
    C.build(shadows=False)
    wall = CK.wall_brick()
    lp = []
    B = Batch("csc_back")
    B.box((0, Y0 - 0.5, H / 2), (X1 - X0, 1.0, H), wall)
    B.box((0, Y0 - 0.3, 0.6), (X1 - X0, 0.8, 1.2), CK.stone_dark())
    for x in range(-40, 44, 8):                                     # 벽 기둥 + 아치 리브
        B.box((x, Y0 + 0.1, H / 2), (1.0, 0.6, H), CK.stone())
    for x in (-18.0, 18.0):
        door(B, x, Y0)
    door(B, 0.0, Y0, carved_key=True)
    for x in (-36, -28, -12, -4, 4, 12, 28, 36):
        CK.sconce(B, x + 2.0, Y0 + 0.4, 4.6, 0, lp if abs(x) < 30 else None, 70.0)
    for x in (-24.0, 24.0):
        CK.banner(B, x, Y0 + 0.5, 8.5, 0, "#24345a", 2.0, 5.0)
    cutaway(B.build(), (0, Y0, 0), (0, 1, 0))
    F = Batch("csc_front")
    F.box((0, Y1 + 0.5, H / 2), (X1 - X0, 1.0, H), wall)
    for x in range(-40, 44, 8):
        F.box((x, Y1 - 0.1, H / 2), (1.0, 0.6, H), CK.stone())
        CK.sconce(F, x + 4.0, Y1 - 0.1, 4.6, 180, None)
    cutaway(F.build(), (0, Y1, 0), (0, -1, 0))
    Cg = Batch("csc_ceiling")
    Cg.box((0, 14.0, H + 0.5), (X1 - X0 + 60, Y1 - Y0 + 30, 1.0), CK.stone_dark())   # 카메라 쪽까지 천장 (하늘 안 보이게)
    for x in range(-40, 44, 8):
        Cg.box((x, 0, H - 0.3), (0.8, Y1 - Y0, 0.6), CK.stone())
    cutaway(Cg.build(), (0, 0, H), (0, 0, -1))
    for xe in (X0, X1):                                             # 복도 끝 벽 (멀리 어둡게)
        E = Batch("csc_end%d" % int(xe))
        E.box((xe, 0, H / 2), (1.0, Y1 - Y0 + 2, H), wall)
        E.build()
    CK.lights(lp, color=(1.0, 0.68, 0.36), radius=0.3)
    CK.lights([(0, 2, 9, 600), (-16, 2, 9, 400), (16, 2, 9, 400)], color=(1.0, 0.74, 0.46), radius=3.0)
