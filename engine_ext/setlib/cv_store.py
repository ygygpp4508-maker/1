"""cv_store: 17편 새벽 편의점 "24 밤별마트" 내부. (engine_ext 2026-12, 전부 직접 모델링)

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 [-13..13, -12..14], 천장 9.6. 뒤 벽 y=-12, 왼쪽 벽 x=-13, 앞 벽 y=14 (앞·왼쪽 벽·천장은 카메라가 밖에 있으면 숨음).
- 뒤 벽 음료 냉장 진열장 x -6..8 (앞면 y -9.8), 오른쪽 끝 냉장 창고 문 자리 (10.5, -11.6) 폭 2.6 (문짝은 소품 store_cooler_door).
- 계산대 가운데 (-9, -2), y 방향 길이 7 (y -5.5..1.5), 윗면 2.4. 알바 (-11, -2) +x 를 봄. 손님 (-6.6, -2).
  포스기 (-9, -4.2), CCTV 모니터 (-9.6, 0.6) 화면은 손님·카메라 쪽 비스듬히 (오브젝트 이름 cv_store_cctv_screen: 연출에서 이미지로 덮기).
  비상벨 (-8.2, -1.2, 1.6): 계산대 손님 쪽 앞판 안쪽 면(알바 쪽, -x 를 봄)에 붙은 빨간 버튼 + 노란 테두리.
- 진열대 2줄 x=-2, x=3 (각 폭 2.4), y -8..3, 높이 4.2. 앞(+x) 유리벽 x=12.8 (유리 없이 틀만), 유리문 (12.8, 7) 폭 3.
- 창가 바 테이블 x=11, y -7..3, 윗면 2.6, 의자 3개 (x 9.7, y -5 / -2 / 1). 온수기 받침 (11.6, 5) 윗면 2.6 + 온수기.
- 천장 CCTV 카메라 (-12, 12, 8.4) (+x, -y 를 내려다봄).
- 유리벽 밖 (x>13): 보도, 젖은 차도, 가로등, 길 건너 건물 불빛 (입체).
룩: cv_store / cv_store_dim / cv_store_police / cv_clear_store. 키 bare=True 면 포스기·CCTV 모니터·CCTV 카메라·비상벨·온수기를
빼서 소품으로 대신 놓을 수 있다.
"""
import math

import cv_kit as K
import sets as S
from sets import Batch, plane, cutaway

X0, X1, Y0, Y1, HT = -13.0, 12.8, -12.0, 14.0, 9.6
GOODS = ("#e8503a", "#f2b632", "#3a8ad8", "#5ab65a", "#e86a9a", "#8a5ad0", "#f4f0e6", "#2ab0b0", "#f08a3a", "#c8d84a")


def _goods_row(B, x0, x1, y, z, depth, rng, face=1, kind="snack"):
    """선반 한 칸에 상품 줄 (상품 사이 0.08~0.14 틈, 선반 윗면에서 0.02 파묻음)."""
    x = x0 + 0.08
    while x < x1 - 0.3:
        w = rng.choice((0.42, 0.5, 0.6, 0.7))
        if x + w > x1 - 0.06:
            break
        col = rng.choice(GOODS)
        h = rng.choice((0.6, 0.7, 0.8))
        if kind == "snack":
            K.snack(B, x + w / 2, y, z, w, depth * rng.uniform(0.7, 0.85), h, col)
        else:
            K.can(B, x + w / 2, y, z, col, r=min(0.2, w / 2 - 0.02), h=h * 0.8)
        x += w + rng.uniform(0.08, 0.14)


def gondola(B, cx, y0, y1, rng, H=4.2):
    """양면 진열대 (x 폭 2.4). 가운데 칸막이 + 양쪽 선반 4단 + 앞뒤 끝 진열(엔드캡)."""
    body = K.M("cv_gon", "#e6e8ec", 0.45)
    shelf = K.M("cv_gon_shelf", "#d4d8de", 0.35)
    base = K.M("cv_gon_base", NAVY_D, 0.5)
    L = y1 - y0
    yc = (y0 + y1) / 2
    B.box((cx, yc, H / 2 - 0.1), (0.24, L, H + 0.2), body)                          # 가운데 칸막이
    B.box((cx, yc, 0.2), (2.4, L, 0.6), base)                                      # 아래 받침 (윗면 0.5)
    for sx in (-1, 1):
        for z in (1.45, 2.4, 3.35):
            B.box((cx + sx * 0.66, yc, z), (1.08, L - 0.1, 0.1), shelf)             # 선반 (칸막이에 0.02 파묻힘)
        for (z0, zt) in ((0.5, 0.6), (1.5, 0.6), (2.45, 0.6), (3.4, 0.6)):
            for yy0 in (y0 + 0.1,):
                pass
    # 상품 (선반마다 y 방향으로 줄 세움: _goods_row 는 x 방향이므로 여기서는 직접)
    for sx in (-1, 1):
        for z in (0.5, 1.5, 2.45, 3.4):
            y = y0 + 0.15
            while y < y1 - 0.4:
                w = rng.choice((0.45, 0.55, 0.65))
                col = rng.choice(GOODS)
                h = rng.choice((0.55, 0.65, 0.75)) if z < 3.3 else rng.choice((0.5, 0.6))
                K.snack(B, cx + sx * 0.7, y + w / 2, z, rng.uniform(0.75, 0.9), w, h, col)
                y += w + rng.uniform(0.08, 0.14)
    # 엔드캡 (앞 y1, 뒤 y0): 선반 판 + 컵라면 탑
    for (ye, sy) in ((y1, 1), (y0, -1)):
        B.box((cx, ye + sy * 0.2, H / 2), (2.4, 0.4, H + 0.4), body)
        for z in (1.4, 2.4, 3.4):
            B.box((cx, ye + sy * 0.62, z), (2.3, 0.9, 0.1), shelf)
        for z in (0.5, 1.45, 2.45, 3.45):
            for k in range(4):
                xx = cx - 0.85 + k * 0.57
                col = GOODS[(k + int(z * 3)) % len(GOODS)]
                cup = K.M("cv_cup_%s" % col.strip("#"), col, 0.45)
                B.cone((xx, ye + sy * 0.6, z - 0.02), 0.2, 0.25, 0.5, cup, sides=12)
                B.cone((xx, ye + sy * 0.6, z + 0.46), 0.26, 0.26, 0.08, K.M("cv_cup_lid", "#f4f1e8", 0.5), sides=12)
        B.box((cx, ye + sy * 0.03, H + 0.35), (2.5, 0.5, 0.5), base)                 # 위 이름띠
    return body


NAVY_D = "#1e2850"


def build(rng, lk):
    import random
    rng = random.Random(17)
    bare = bool(lk.get("bare"))
    on = float(lk.get("lights", 1.0))
    wet = lk.get("wet", True)
    # ---------------- 바닥 (큰 2x2 타일, 대비 낮게: 줄눈 없음), 천장, 벽
    plane("cvs_floor", X0 - 0.4, Y0 - 0.4, X1 + 0.1, Y1 + 0.4, 0.0, K.checker("cv_floor", "#e8e6e0", "#dedcd5", 2.0, 0.22))
    wall = K.noise("cv_wall", "#f2f0ea", "#ebe9e2", scale=5.0, rough=0.8, bump=0.01)
    navy = K.M("cv_navy", K.NAVY, 0.5)
    cream = K.M("cv_cream", K.CREAM, 0.55)
    metal = K.M("cv_metal", "#a8b0bc", 0.35)
    dark = K.M("cv_dark", "#2a2e38", 0.45)
    B = Batch("cvs")
    # 뒤 벽 (냉장 창고 문 자리 x 9.2..11.8 비움)
    B.box(((X0 - 0.6 + 9.2) / 2, Y0 - 0.3, HT / 2), (9.2 - X0 + 0.6, 0.6, HT + 0.4), wall)
    B.box(((11.8 + X1 + 0.6) / 2, Y0 - 0.3, HT / 2), (X1 + 0.6 - 11.8, 0.6, HT + 0.4), wall)
    B.box((10.5, Y0 - 0.3, (7.3 + HT + 0.2) / 2), (2.6, 0.6, HT + 0.2 - 7.3), wall)  # 문 위
    # 냉장 창고 문틀 (벽 앞면 -12 에서 0.06 앞으로)
    for x in (9.0, 12.0):
        B.box((x, Y0 + 0.02, 3.6), (0.4, 0.8, 7.4), metal)
    B.box((10.5, Y0 + 0.02, 7.45), (3.4, 0.8, 0.4), metal)
    # 문 너머 좁은 통로 (어둡지 않게 푸른 빛)
    B.box((10.5, Y0 - 3.2, 4.0), (3.4, 0.4, 8.2), K.M("cv_backroom", "#9aa6b8", 0.7))
    for x in (8.6, 12.4):
        B.box((x, Y0 - 1.8, 4.0), (0.4, 3.0, 8.2), K.M("cv_backroom", "#9aa6b8", 0.7))
    B.box((10.5, Y0 - 1.8, -0.15), (4.2, 3.2, 0.3), K.M("cv_backfloor", "#8a94a4", 0.6))
    B.box((10.5, Y0 - 1.8, 8.0), (4.2, 3.2, 0.3), K.M("cv_backroom", "#9aa6b8", 0.7))
    K.box_stack(B, 9.8, Y0 - 2.4, 3, 1.1, 8.0)
    # 벽 아래 남색 띠 (벽 앞면에서 0.05 앞, 위아래 크림 띠)
    B.box(((X0 + 9.0 - 0.2) / 2, Y0 + 0.05, 0.55), (9.0 - 0.2 - X0, 0.2, 1.3), navy)
    # 뒤 벽 위 이름띠 "시원한 음료"
    B.box((1.0, Y0 + 0.1, 8.35), (14.6, 0.3, 1.1), navy)
    # ---------------- 음료 냉장 진열장 (x -6..8, 깊이 y -12..-9.8, 높이 7.4)
    cx0, cx1, cy0, cy1, ch = -6.0, 8.0, -12.0, -9.8, 7.4
    frame = K.M("cv_cool_frame", "#3a4256", 0.4)
    B.box((cx0 - 0.15, (cy0 + cy1) / 2 + 0.04, ch / 2 - 0.1), (0.3, cy1 - cy0 + 0.08, ch + 0.2), frame)
    B.box((cx1 + 0.15, (cy0 + cy1) / 2 + 0.04, ch / 2 - 0.1), (0.3, cy1 - cy0 + 0.08, ch + 0.2), frame)
    B.box(((cx0 + cx1) / 2, (cy0 + cy1) / 2, ch + 0.0), ((cx1 - cx0) + 0.5, cy1 - cy0, 0.6), frame)       # 윗판 (6.7..7.3)
    B.box(((cx0 + cx1) / 2, (cy0 + cy1) / 2, 0.25), ((cx1 - cx0) + 0.5, cy1 - cy0, 0.7), frame)         # 아래 받침 (윗면 0.6)
    B.box(((cx0 + cx1) / 2, cy0 + 0.2, ch / 2), ((cx1 - cx0) + 0.2, 0.3, ch), K.glow("#e8f2ff", 1.1 * max(0.4, on)))   # 안쪽 밝은 뒷판 (앞면 -11.65)
    B.box(((cx0 + cx1) / 2, cy1 - 0.12, ch - 0.55), ((cx1 - cx0) + 0.2, 0.16, 0.22), K.glow("#f4f8ff", 3.0 * max(0.3, on)))  # 위 조명 띠
    shelf_m = K.M("cv_cool_shelf", "#c8ced8", 0.3)
    btl = ("#e8503a", "#3a8ad8", "#5ab65a", "#f2b632", "#f4f0e6", "#8a5ad0", "#2ab0b0", "#f08a3a", "#e86a9a")
    for k, z in enumerate((0.6, 1.95, 3.3, 4.65, 6.0)):
        if k > 0:
            B.box(((cx0 + cx1) / 2, (cy0 + cy1) / 2 + 0.1, z - 0.06), ((cx1 - cx0) + 0.04, 1.7, 0.12), shelf_m)
        x = cx0 + 0.35
        i = 0
        while x < cx1 - 0.3:
            col = btl[(i + k * 2) % len(btl)] if i % 3 else btl[(i // 3 + k) % len(btl)]
            for yy in (-10.45, -11.05):
                if k % 2 == 0:
                    K.bottle(B, x, yy, z, col, r=0.2, h=1.0)
                else:
                    K.can(B, x, yy, z, col, r=0.19, h=0.62)
            x += 0.5
            i += 1
    for k in range(7):                                                              # 문 틀 (세로) + 손잡이
        x = cx0 + k * (cx1 - cx0) / 6
        B.box((x, cy1 + 0.05, ch / 2 + 0.25), (0.22, 0.2, ch - 0.6), frame)
        if 0 < k < 6 or True:
            if k < 6:
                B.box((x + 0.42, cy1 + 0.22, 3.6), (0.12, 0.14, 1.8), metal)
    B.box(((cx0 + cx1) / 2, cy1 + 0.1, 0.75), ((cx1 - cx0), 0.3, 0.26), frame)
    # ---------------- 뒤 벽 왼쪽: 컵라면 벽 선반 (x -12.6..-7, 깊이 y -12..-10.8, 높이 4.6)
    rb = K.M("cv_rack", "#e2e4e8", 0.45)
    B.box((-9.8, Y0 + 0.08, 2.3), (5.6, 0.16, 4.8), rb)
    for z in (0.4, 1.5, 2.6, 3.7):
        B.box((-9.8, Y0 + 0.62, z - 0.06), (5.6, 1.1, 0.12), rb)
        for k in range(9):
            col = GOODS[(k * 3 + int(z * 2)) % len(GOODS)]
            xx = -12.25 + k * 0.6
            B.cone((xx, Y0 + 0.66, z - 0.02), 0.21, 0.26, 0.52, K.M("cv_cup_%s" % col.strip("#"), col, 0.45), sides=12)
            B.cone((xx, Y0 + 0.66, z + 0.48), 0.27, 0.27, 0.08, K.M("cv_cup_lid", "#f4f1e8", 0.5), sides=12)
    for x in (-12.6, -7.0):
        B.box((x, Y0 + 0.6, 2.3), (0.12, 1.2, 4.8), rb)
    # ---------------- 왼쪽 벽 (알바 뒤): 상비약·우산·건전지 선반, 남색 띠
    LW = Batch("cvs_lwall")
    LW.box((X0 - 0.3, (Y0 + Y1) / 2, HT / 2), (0.6, Y1 - Y0 + 1.2, HT + 0.4), wall)
    LW.box((X0 + 0.05, (Y0 + Y1) / 2 + 2.0, 0.55), (0.2, Y1 - Y0 - 4.0, 1.3), navy)
    for z in (3.0, 4.2, 5.4):
        LW.box((X0 + 0.45, -2.0, z - 0.06), (0.9, 7.4, 0.12), rb)
        y = -5.5
        while y < 1.3:
            w = rng.choice((0.4, 0.5, 0.6))
            K.snack(LW, X0 + 0.45, y + w / 2, z, 0.6, w, rng.choice((0.5, 0.6, 0.7)), rng.choice(GOODS))
            y += w + rng.uniform(0.1, 0.16)
    LW.box((X0 + 0.45, -2.0, 1.4), (0.9, 7.4, 2.9), K.M("cv_backcab", "#d8dce2", 0.5))   # 아래 수납장 (윗면 2.85)
    for y in (-4.0, -0.2):
        LW.box((X0 + 0.95, y, 1.4), (0.12, 3.4, 2.4), K.M("cv_cabdoor", "#e8ebef", 0.45))
    for (py, pc, pt) in ((4.5, "#ffd45a", "1+1"), (9.5, "#7ad0ff", "따뜻한 컵라면")):
        LW.box((X0 + 0.06, py, 5.6), (0.12, 3.0, 2.2), K.M("cv_post_%s" % pc.strip("#"), pc, 0.6))
    lw_obs = LW.build()
    K.text("1+1", (X0 + 0.2, 4.5, 5.6), 0.9, "#24305e", emit=0.0, yaw=-90.0)
    K.text("따뜻한\n컵라면", (X0 + 0.2, 9.5, 5.6), 0.55, "#24305e", emit=0.0, yaw=-90.0)
    cutaway(lw_obs, (X0, 0, 0), (1, 0, 0))
    # ---------------- 계산대 (윗면 2.4, x -10.3..-7.7, y -5.5..1.5)
    ctop = K.M("cv_ctop", "#eceef0", 0.3)
    B.box((-9.0, -2.0, 2.33), (2.6, 7.2, 0.14), ctop)                                # 윗판 (2.26..2.4)
    B.box((-7.87, -2.0, 1.1), (0.26, 7.0, 2.4), navy)                                 # 손님 쪽 앞판 (x -8.0..-7.74), 윗판에 파묻힘
    B.box((-7.7, -2.0, 1.55), (0.08, 6.6, 0.5), cream)                                # 크림 띠 (앞판 앞면 -7.74 에서 0.04 밖)
    B.box((-9.0, -5.4, 1.1), (2.4, 0.26, 2.4), navy)                                  # 양 끝판
    B.box((-9.0, 1.4, 1.1), (2.4, 0.26, 2.4), navy)
    B.box((-9.1, -2.0, 0.85), (1.7, 6.6, 0.1), K.M("cv_cshelf", "#c8ccd4", 0.4))       # 알바 쪽 아래 선반
    star_m = K.M("cv_star", K.STAR, 0.4)
    K.star(B, -7.62, -2.0, 0.75, 0.42, star_m, axis="x", depth=0.12)                  # 앞판 별 (앞면에서 0.06 밖)
    B.box((-9.6, -2.0, 2.44), (0.9, 1.4, 0.1), K.M("cv_mat", "#4a5068", 0.6))         # 계산 매트 (윗판 위 0.04)
    if not bare:
        # 포스기 (-9, -4.2): 받침 + 화면 (알바 쪽) + 손님 표시창 (+x 쪽)
        B.box((-9.0, -4.2, 2.52), (1.0, 1.0, 0.3), dark)
        B.box((-9.0, -4.2, 2.9), (0.22, 0.22, 0.6), dark)
        B.box((-9.12, -4.2, 3.5), (0.16, 1.3, 0.95), dark, 0.0)
        B.box((-9.22, -4.2, 3.5), (0.06, 1.14, 0.8), K.glow("#9ad4f4", 1.4))          # 알바 쪽 화면 (-x 를 봄)
        B.box((-8.6, -4.2, 2.85), (0.1, 0.6, 0.4), dark)
        B.box((-8.53, -4.2, 2.85), (0.06, 0.5, 0.3), K.glow("#8ae0a8", 1.2))          # 손님 표시창
        # 비상벨 (-8.2, -1.2, 1.6): 노란 테두리 판(앞판 안쪽 면 -8.0 에 파묻힘) + 빨간 버튼
        B.box((-8.02, -1.2, 1.6), (0.12, 0.56, 0.56), K.M("cv_bell_ring", "#ffcc22", 0.4))
        K.cyl(B, (-8.06, -1.2, 1.6), (-1, 0, 0), 0.18, 0.16, K.M("cv_bell_btn", "#e01a1a", 0.3), sides=16, r1=0.15)
    # ---------------- 진열대 2줄
    for gx in (-2.0, 3.0):
        gondola(B, gx, -8.0, 3.0, rng)
    # ---------------- 앞 유리벽 x=12.8 (유리 없이 틀만), 유리문 (12.8, 7) 폭 3
    fr = K.M("cv_wframe", "#3a4050", 0.35)
    B.box((X1, (Y0 - 0.3 + 5.4) / 2, 0.25), (0.4, 5.4 - Y0 + 0.3, 0.7), fr)          # 아래 문턱 (윗면 0.6), 문 자리 (y 5.4..8.6) 는 비움
    B.box((X1, (8.6 + Y1 + 0.3) / 2, 0.25), (0.4, Y1 + 0.3 - 8.6, 0.7), fr)
    B.box((X1, (Y0 + Y1) / 2, 8.6), (0.4, Y1 - Y0 + 0.6, 2.2), K.M("cv_header_in", "#e8e6e0", 0.7))  # 위 벽 (7.5..9.7)
    B.box((X1 - 0.24, (Y0 + Y1) / 2, 7.45), (0.12, Y1 - Y0, 0.3), fr)                 # 위 가로틀 (안쪽)
    for y in (-12.0, -8.0, -4.0, 0.0, 4.0, 5.4, 8.6, 11.2, 14.0):
        B.box((X1, y, 3.8), (0.5, 0.3, 7.6), fr)
    # 문: 위아래·가운데 가로대 + 밀기 손잡이 (문틀 사이, 유리 없음)
    B.box((X1, 7.0, 0.1), (0.3, 3.0, 0.3), K.M("cv_doorsill", "#6a7080", 0.4))     # 문 아래 (바닥과 0.05 겹쳐 묻힘)
    B.box((X1, 7.0, 6.9), (0.3, 3.1, 0.3), fr)
    B.box((X1 - 0.3, 7.0, 3.3), (0.12, 2.2, 0.16), metal)                              # 밀기 손잡이
    for y in (6.2, 7.8):
        B.box((X1 - 0.22, y, 3.3), (0.2, 0.12, 0.12), metal)
    # ---------------- 창가 바 테이블 (x=11, y -7..3, 윗면 2.6) + 의자 3
    wood = K.noise("cv_wood", "#c49a6a", "#b88e5e", scale=9.0, rough=0.5, bump=0.02)
    B.box((11.0, -2.0, 2.53), (1.5, 10.0, 0.14), wood)
    for y in (-6.4, -2.0, 2.4):
        B.box((11.5, y, 1.25), (0.3, 0.3, 2.6), metal)
    B.box((11.5, -2.0, 0.55), (0.3, 9.4, 0.2), metal)                                  # 발 받침
    for y in (-5.0, -2.0, 1.0):
        B.cone((9.7, y, -0.05), 0.55, 0.55, 0.1, metal, sides=20)                       # 바닥 원판 (윗면 0.05)
        B.cone((9.7, y, 0.0), 0.1, 0.1, 1.7, metal, sides=10)
        B.cone((9.7, y, 1.66), 0.6, 0.6, 0.2, K.M("cv_seat", NAVY_D, 0.5), sides=20)    # 앉는 면 1.86
    # ---------------- 온수기 받침 (11.6, 5) 윗면 2.6 + 온수기
    B.box((11.6, 5.0, 1.25), (1.2, 1.0, 2.7), K.M("cv_hwcab", "#d6dae0", 0.45))
    if not bare:
        B.box((11.7, 5.0, 3.15), (0.9, 0.8, 1.1), K.M("cv_hw", "#f0f0ee", 0.35))
        B.box((11.7, 5.0, 3.76), (0.95, 0.85, 0.14), dark)
        B.box((11.2, 5.0, 3.0), (0.16, 0.24, 0.3), dark)                               # 꼭지 (-x 쪽)
        B.box((11.23, 5.0, 3.45), (0.08, 0.4, 0.16), K.glow("#ff6a40", 1.6))            # 온도 표시 (빨간 불)
    # ---------------- 천장 CCTV (-12, 12, 8.4): 벽 받침대 + 몸통이 (+x, -y) 아래를 봄
    if not bare:
        B.box((-12.8, 12.0, 8.6), (0.5, 0.5, 0.7), K.M("cv_cctv_w", "#eceef0", 0.4))
        K.cyl(B, (-12.7, 12.0, 8.6), (1, 0, -0.2), 0.09, 0.6, metal, sides=8)
        d = (0.62, -0.62, -0.48)
        K.cyl(B, (-12.25, 12.15, 8.5), d, 0.26, 0.9, K.M("cv_cctv_w", "#eceef0", 0.4), sides=16)
        K.cyl(B, (-12.25 + 0.6 * 0.62 / 0.997, 12.15 - 0.6 * 0.62 / 0.997, 8.5 - 0.6 * 0.48 / 0.997), d, 0.2, 0.36, dark, sides=16)
        S.point((-11.9, 11.8, 8.75), "#ff2020", 0.0)       # (자리 표시: 0 에너지)
        B.box((-12.1, 12.0, 8.82), (0.12, 0.12, 0.12), K.glow("#ff3030", 2.0))           # 녹화 빨간 불
    B.build()
    # CCTV 모니터 (계산대 (-9.6, 0.6)): 화면이 +x 와 +y 사이(비스듬히 yaw -40)를 봄. 화면은 따로 이름 붙인 오브젝트.
    if not bare:
        Mo = Batch("cvs_monitor")
        yaw = -40.0
        Mo.box((-9.6, 0.6, 2.5), (0.8, 0.8, 0.2), dark, yaw)
        Mo.box((-9.6, 0.6, 2.85), (0.2, 0.2, 0.6), dark, yaw)
        Mo.box((-9.6, 0.6, 3.75), (0.24, 1.9, 1.4), dark, yaw)
        Mo.build()
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        off = 0.15                                             # 몸통 앞면(+0.12) 에서 0.03 + 두께 0.06 -> 앞면 0.18
        scr = S.box("cv_store_cctv_screen", (-9.6 + off * c, 0.6 + off * s, 3.75), (0.06, 1.72, 1.24),
                    K.glow("#a8b4b0", 1.1), yaw, bevel=0.0)
        scr["cv_screen"] = True
    # ---------------- 앞 벽 (y=14), 천장 (카메라가 밖이면 숨김)
    F = Batch("cvs_front")
    F.box((0, Y1 + 0.3, HT / 2), (X1 - X0 + 1.2, 0.6, HT + 0.4), wall)
    F.box((0, Y1 - 0.05, 0.55), (X1 - X0 - 0.6, 0.2, 1.3), navy)
    cutaway(F.build(), (0, Y1, 0), (0, -1, 0))
    C = Batch("cvs_ceil")
    C.box(((X0 + X1) / 2, (Y0 + Y1) / 2, HT + 0.2), (X1 - X0 + 1.4, Y1 - Y0 + 1.4, 0.4), K.M("cv_ceil", "#f4f4f2", 0.85))
    lit = K.glow("#f4f8ff", 3.2 * max(0.12, on))
    off_m = K.M("cv_fluo_off", "#c8ccd4", 0.4)
    k = 0
    for y in (-9.0, -4.0, 1.0, 6.0, 11.0):
        for x in (-9.0, -2.5, 3.5, 9.0):
            m_on = lit if (not lk.get("dim") or (k % 3 == 0)) else off_m
            K.fluo(C, x, y, HT - 0.18, 3.8, 0.9, 0.0, lk, m_on)
            k += 1
    cutaway(C.build(), (0, 0, HT), (0, 0, -1))
    # 글씨
    K.text("시원한 음료", (1.0, Y0 + 0.34, 8.35), 0.72, K.CREAM, emit=1.4)
    K.text("24 밤별마트", (-6.0, Y0 + 0.34, 8.35), 0.6, K.STAR, emit=1.6)
    # ---------------- 유리벽 밖 (x > 13): 보도, 젖은 차도, 길 건너 건물
    _outside(rng, lk, wet)
    # ---------------- 조명
    import sets_school as SS
    e = 520.0 * on
    for (x, y) in ((-6.0, -5.0), (5.0, -5.0), (-6.0, 7.0), (5.0, 7.0)):
        K.area((x, y, HT - 0.4), (9.0, 8.0), e, "#f4f8ff", shadow=True)
    K.light((1.0, -10.6, 5.2), "#e4f0ff", 260.0 * max(0.5, on), 2.5, shadow=False)          # 냉장 진열장 안 빛
    if lk.get("dim"):
        K.light((-9.0, -2.0, 7.5), "#dfe6ff", 260.0, 1.0)                                    # 계산대 위만 남은 빛
    if lk.get("police"):
        K.police_lights([(22.0, 4.0, 3.0), (22.0, -2.0, 3.0)], energy=3000.0)


def _outside(rng, lk, wet):
    """유리벽 밖: 보도(x 12.9..20, z -0.1), 연석, 차도(x 20.4..40), 길 건너 건물(x 42~) 의 불 켜진 창, 가로등 2."""
    walk = K.wet_ground("cv_sidewalk", "#5a5e68", "#2e323c", rough_dry=0.75, rough_wet=0.08, scale=0.09, wet=wet, cover=0.55)
    road = K.wet_ground("cv_asphalt", "#2c2f38", "#14161d", rough_dry=0.7, rough_wet=0.04, scale=0.06, wet=wet, cover=0.48)
    plane("cvs_walk", X1 + 0.1, -60, 20.2, 70, -0.1, walk)
    plane("cvs_road", 20.2, -200, 200, 200, -0.3, road)
    O = Batch("cvs_out")
    O.box((20.2, 5.0, -0.2), (0.5, 130.0, 0.36), K.M("cv_curb", "#8a8e98", 0.6))      # 연석 (윗면 -0.02)
    # 가게 바깥 벽 (유리벽 밖에서 볼 때 위 간판띠)
    O.box((X1 + 0.3, 1.0, 8.6), (0.2, Y1 - Y0 + 0.6, 2.2), K.M("cv_navy", K.NAVY, 0.5))
    O.box((X1 + 0.15, -30.0, 5.0), (0.3, 36.0, 10.0), K.M("cv_neigh", "#5a5450", 0.8))   # 옆 건물 벽 (가게 앞면 뒤쪽)
    O.box((X1 + 0.15, 34.0, 5.0), (0.3, 40.0, 10.0), K.M("cv_neigh2", "#4a4e5a", 0.8))
    # 길 건너 건물 (x 42..), -x 를 보는 앞면에 불 켜진 창 (큰 창, 가는 격자 없음)
    win_on = (K.glow("#ffd89a", 1.6), K.glow("#cfe4ff", 1.3), K.glow("#ffc070", 1.4))
    bcol = ("#3a3e4c", "#46404a", "#343a48", "#4a4652")
    y = -50.0
    i = 0
    while y < 70.0:
        w = rng.uniform(10.0, 16.0)
        h = rng.uniform(14.0, 26.0)
        x0 = 42.0 + rng.uniform(0, 3)
        O.box((x0 + 6.0, y + w / 2, h / 2 - 0.4), (12.0, w - 0.6, h + 0.4), K.M("cv_bld%d" % (i % 4), bcol[i % 4], 0.85))
        fl = int((h - 3) / 3.6)
        for f in range(fl):
            for c in range(max(1, int((w - 2) / 3.4))):
                if rng.random() < 0.45:
                    O.box((x0 - 0.06, y + 1.6 + c * 3.4 + 0.8, 3.0 + f * 3.6), (0.2, 1.8, 1.8), win_on[(f + c + i) % 3])
        if i % 2 == 0:                                                            # 1층 가게 불빛 (큰 판)
            O.box((x0 - 0.08, y + w / 2, 1.6), (0.2, w - 3.0, 2.6), K.glow("#ffe2b0", 1.0))
        y += w
        i += 1
    O.build()
    K.text("분식", (41.6, -14.0, 7.5), 1.6, "#ff6a9a", emit=4.0, yaw=90.0)          # 길 건너 네온 (-x 를 봄)
    K.text("세탁", (41.6, 20.0, 6.0), 1.4, "#6ae0ff", emit=4.0, yaw=90.0)
    L = Batch("cvs_lamp")
    pm = K.M("cv_pole", "#4a4e58", 0.5)
    for y in (-8.0, 12.0):
        L.cone((19.4, y, -0.2), 0.2, 0.15, 11.0, pm, sides=10)
        K.cyl(L, (19.4, y, 10.6), (-1, 0, 0.12), 0.12, 2.6, pm, sides=8)
        L.box((17.0, y, 10.75), (1.4, 0.7, 0.3), pm)
        L.box((17.0, y, 10.55), (1.2, 0.55, 0.14), K.glow("#ffe0b0", 5.0))
        K.spot((17.0, y, 10.3), (17.0, y, 0.0), "#ffd8a8", 2600.0, angle=110.0, blend=0.8, radius=0.5)
    L.build()
    K.area((34.0, 10.0, 14.0), (10.0, 90.0), 2600.0 * (1.0 if wet else 1.3), "#8a9ad8", shadow=False,
           rot=(0.0, math.radians(-60.0), 0.0))                                   # 길 건너 건물 앞면을 비추는 푸른 밤빛
    K.light((44.0, -14.0, 7.5), "#ff6a9a", 600.0, 2.0, shadow=False)
    K.light((44.0, 20.0, 6.0), "#6ae0ff", 500.0, 2.0, shadow=False)
