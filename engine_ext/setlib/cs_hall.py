"""cs_hall: 11편 성의 큰 홀. 뒤 벽(y -13) 가운데에 큰 지도(소품 castle_map_*, 가운데 (0, -12.3, 9.5))를 건다.
왼쪽 벽(x -18)에 거대한 성문, 오른쪽 벽(x 18)에 높은 아치 창 셋, 붉은 카펫, 기둥, 철 샹들리에 둘, 벽 촛대.
배우 무대: 원점 주변 (x -10..10, y -8..10). 집으로 가는 문은 소품 home_door 를 뒤 벽 (±10.5, -12.6) 에.
룩: cs_hall(밤) / cs_morning / cs_midnight. 벽과 천장은 카메라가 뒤에 오면 지워진다 (cutaway).
"""
import castle_kit as CK
from sets import Batch, emit_mat, mat, plane, cutaway

X0, X1, Y0, Y1, H = -18.0, 18.0, -13.0, 14.0, 24.0


def build(rng, lk):
    plane("csh_floor", X0 - 40, Y0 - 40, X1 + 40, Y1 + 40, 0.0, CK.floor_tiles())
    C = Batch("csh_carpet")
    C.box((0, 0.5, 0.03), (5.2, Y1 - Y0 - 1, 0.06), CK.carpet())
    for sx in (-1, 1):
        C.box((sx * 2.75, 0.5, 0.04), (0.3, Y1 - Y0 - 1, 0.07), mat("cs_gold_t", "#b8964a", 0.4))
    C.build(shadows=False)
    wall = CK.wall_brick()
    lp = []

    def wall_group(name, center, size, p, n, deco=None):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, H / 2), (size[0], size[1], H), wall)
        B.box((cx, cy, 0.6), (size[0] + 0.3, size[1] + 0.3, 1.2), CK.stone_dark())
        B.box((cx, cy, H - 0.5), (size[0] + 0.4, size[1] + 0.4, 1.0), CK.stone_dark())
        if deco:
            deco(B)
        cutaway(B.build(), p, n)

    def back(B):
        for x in (-14.5, 14.5):
            CK.banner(B, x, Y0 + 0.4, 11.0, 0, "#5a1a24", 2.6, 7.0)
        for x in (-6.0, 6.0):
            CK.sconce(B, x * 1.6, Y0 + 0.1, 5.2, 0, lp)
        B.cone((0, Y0 + 0.3, 19.5), 2.4, 2.4, 0.3, emit_mat("csh_rose", "#a8b8ff", 1.0), sides=24,
               rot=0.0)
    wall_group("csh_back", (0, Y0 - 0.5), (X1 - X0, 1.0), (0, Y0, 0), (0, 1, 0), back)

    def left(B):                                                       # 거대한 성문 (x -18, +x 를 봄)
        wood = CK.wood()
        iron = mat("cs_iron", CK.IRON, 0.5)
        B.box((X0 + 0.3, -1.0, 7.5), (0.6, 10.5, 15.0), CK.stone_dark())
        for sy in (-1, 1):
            B.box((X0 + 0.7, -1.0 + sy * 2.4, 6.8), (0.5, 4.6, 13.2), wood)
            for z in (2.5, 6.5, 10.5):
                B.box((X0 + 1.0, -1.0 + sy * 2.4, z), (0.2, 4.6, 0.45), iron)
            for z in (1.5, 4.5, 8.5, 12.0):
                for yy in (-1.6, 0.0, 1.6):
                    B.box((X0 + 1.05, -1.0 + sy * 2.4 + yy, z), (0.2, 0.25, 0.25), iron)
            B.box((X0 + 1.2, -1.0 + sy * 0.7, 6.0), (0.4, 0.3, 1.2), iron)
        B.box((X0 + 1.3, -1.0, 6.0), (0.4, 7.0, 0.6), wood)                  # 빗장
        for z in (3.0, 9.0):
            CK.sconce(B, X0 + 0.1, -8.0, z * 0 + 5.2, -90, lp) if z == 3.0 else None
        CK.sconce(B, X0 + 0.1, 6.5, 5.2, -90, lp)
    wall_group("csh_left", (X0 - 0.5, (Y0 + Y1) / 2), (1.0, Y1 - Y0), (X0, 0, 0), (1, 0, 0), left)

    def right(B):
        for y in (-8.0, -1.0, 6.0):
            CK.arch_window(B, X1 - 0.2, y, 13.0, 2.6, 8.0, 90, "#9fb4ff" if lk.get("night") else "#f4f8ff",
                           1.3 if lk.get("night") else 2.6)
        for y in (-4.5, 2.5):
            CK.sconce(B, X1 - 0.1, y, 5.2, 90, lp)
    wall_group("csh_right", (X1 + 0.5, (Y0 + Y1) / 2), (1.0, Y1 - Y0), (X1, 0, 0), (-1, 0, 0), right)

    def front(B):
        for x in (-8.0, 8.0):
            CK.sconce(B, x, Y1 - 0.1, 5.2, 180, lp)
    wall_group("csh_front", (0, Y1 + 0.5), (X1 - X0, 1.0), (0, Y1, 0), (0, -1, 0), front)

    Cg = Batch("csh_ceiling")
    Cg.box((0, (Y0 + Y1) / 2, H + 0.5), (X1 - X0 + 2, Y1 - Y0 + 2, 1.0), CK.stone_dark())
    for x in (-12, -6, 0, 6, 12):
        Cg.box((x, (Y0 + Y1) / 2, H - 0.4), (0.8, Y1 - Y0, 0.8), CK.wood())
    cutaway(Cg.build(), (0, 0, H), (0, 0, -1))

    P = Batch("csh_pillars")
    for x in (-13.0, 13.0):
        for y in (-9.0, -1.0, 7.0):
            if x < 0 and y == -1.0:
                continue                      # 성문 앞은 비움
            CK.pillar(P, x, y, H, 0.9)
    P.build()
    L = Batch("csh_chand")
    CK.chandelier(L, 0, -5.0, 15.0, 3.2, 12, lp, 110.0)
    CK.chandelier(L, 0, 6.0, 15.0, 3.2, 12, lp, 110.0)
    L.build()
    night = bool(lk.get("night"))
    CK.lights(lp, color=(1.0, 0.68, 0.36), radius=0.3)
    CK.lights([(14, -1, 14, 900 if night else 2400), (12, -8, 12, 500 if night else 1600)],
              color=(0.66, 0.74, 1.0) if night else (1.0, 0.96, 0.9), radius=3.0)
    CK.lights([(0, 2, 10, 700), (0, -9, 12, 500)], color=(1.0, 0.74, 0.46), radius=4.0)
