"""cv_cooler: 17편 음료 진열장 뒤쪽의 좁은 냉장 창고. (engine_ext 2026-12, 전부 직접 모델링)

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 [-6..6, -6..8], 천장 8.2. 왼쪽 벽 x=-6 = 음료 진열장의 뒷면 (선반에 음료병 뒷모습, 병 사이로 가게의 밝은 빛).
- 상자 더미 (3, -3) 높이 3.5 (음료 상자 여러 줄), 세린 숨는 자리 (2.2, -5) (상자 뒤, 카메라에서 가려짐).
- 오른쪽 벽 x=6 철제 선반 (상자, 생수 묶음), 뒤 벽 y=-6 냉각기 (팬 2개), 입구 문 (0, 8) (앞 벽: 카메라가 밖이면 숨음).
룩: cv_cold (기본). cv_store_dim 처럼 어둡게 하려면 키 dim=True.
"""
import math

import cv_kit as K
import sets as S
from sets import Batch, plane, cutaway

X0, X1, Y0, Y1, HT = -6.0, 6.0, -6.0, 8.0, 8.2


def build(rng, lk):
    import random
    rng = random.Random(23)
    on = float(lk.get("lights", 1.0)) * (0.55 if lk.get("dim") else 1.0)
    plane("cvc_floor", X0 - 0.4, Y0 - 0.4, X1 + 0.4, Y1 + 0.4, 0.0,
          K.noise("cv_cold_floor", "#9aa4b0", "#a4aebb", scale=5.0, rough=0.35, bump=0.01))
    wall = K.noise("cv_cold_wall", "#dfe8f0", "#d6e0ea", scale=4.0, rough=0.55, bump=0.01)
    steel = K.M("cv_steel", "#b4bec8", 0.3)
    dark = K.M("cv_dark", "#2a2e38", 0.45)
    B = Batch("cvc")
    # 뒤 벽 + 오른쪽 벽 (보이는 벽), 벽 아래 스테인리스 걸레받이 (벽 면에서 0.05 앞)
    B.box((0, Y0 - 0.3, HT / 2), (X1 - X0 + 1.2, 0.6, HT + 0.4), wall)
    B.box((X1 + 0.3, (Y0 + Y1) / 2, HT / 2), (0.6, Y1 - Y0 + 1.2, HT + 0.4), wall)
    B.box((0, Y0 + 0.05, 0.4), (X1 - X0 - 0.2, 0.2, 0.9), steel)
    B.box((X1 - 0.05, (Y0 + Y1) / 2, 0.42), (0.2, Y1 - Y0 - 0.2, 0.94), steel)
    # ---------------- 왼쪽 벽 = 음료 진열장 뒷면 (x -6..-4.3)
    frame = K.M("cv_cool_frame", "#3a4256", 0.4)
    shelf_m = K.M("cv_cool_shelf", "#c8ced8", 0.3)
    B.box((X0 - 0.5, (Y0 + Y1) / 2, 3.7), (0.3, Y1 - Y0 - 0.2, 7.4), K.glow("#fff4e0", 1.6 * max(0.5, on)))  # 진열장 문 너머 가게 빛 (앞면 -6.35)
    B.box((X0 - 0.5, (Y0 + Y1) / 2, 7.9), (0.6, Y1 - Y0 + 0.4, 1.2), frame)                         # 위 막음
    btl = ("#e8503a", "#3a8ad8", "#5ab65a", "#f2b632", "#f4f0e6", "#8a5ad0", "#2ab0b0", "#f08a3a", "#e86a9a")
    for k, z in enumerate((0.6, 1.95, 3.3, 4.65, 6.0)):
        B.box((X0 + 0.55, (Y0 + Y1) / 2, z - 0.06), (1.7, Y1 - Y0 - 0.4, 0.12), shelf_m)
        y = Y0 + 0.5
        i = 0
        while y < Y1 - 0.4:
            col = btl[(i + k * 2) % len(btl)]
            for xx in (X0 + 0.15, X0 + 0.75):
                if (i + k) % 7 == 3 and xx > X0 + 0.5:
                    continue                        # 빈 자리 (사이로 가게 빛)
                if k % 2 == 0:
                    K.bottle(B, xx, y, z, col, r=0.2, h=1.0)
                else:
                    K.can(B, xx, y, z, col, r=0.19, h=0.62)
            y += 0.5
            i += 1
    for k in range(8):                                                               # 진열장 세로 기둥
        B.box((X0 + 0.55, Y0 + 0.2 + k * (Y1 - Y0 - 0.4) / 7, 3.7), (1.8, 0.16, 7.6), frame)
    B.box((X0 + 0.55, (Y0 + Y1) / 2, 0.22), (1.8, Y1 - Y0, 0.6), frame)
    # ---------------- 상자 더미 (3, -3) 높이 3.5: 음료 상자 2x2 + 앞쪽 낮은 상자, 세린 자리 (2.2, -5) 는 뒤 공간
    tops = []
    for (bx, by, n, yaw) in ((2.0, -2.6, 3, 4.0), (3.4, -2.5, 3, -6.0), (2.2, -3.6, 3, 8.0), (3.6, -3.7, 2, -3.0),
                             (4.8, -2.8, 2, 10.0), (0.8, -2.4, 1, -12.0)):
        tops.append(K.box_stack(B, bx, by, n, 1.35, yaw, col=("#c89a62", "#d0a46c", "#b88c58")[n % 3]))
    for (bx, by, yaw) in ((4.6, 2.6, 15.0), (-2.8, 5.8, -10.0)):                    # 흩어진 상자
        K.box_stack(B, bx, by, 1, 1.2, yaw)
    # 생수 묶음 (흰 비닐 대신 불투명 하늘색 묶음)
    for k in range(3):
        B.box((-3.0 + k * 1.3, Y0 + 1.0, 0.55), (1.2, 1.4, 1.2), K.M("cv_water_pack", "#bfe0f4", 0.35))
    # ---------------- 오른쪽 철제 선반 (x 4.8..6, y 0..7)
    for z in (0.5, 2.0, 3.5, 5.0):
        B.box((X1 - 0.65, 3.5, z - 0.06), (1.3, 7.0, 0.12), steel)
        y = 0.25
        while y < 6.6:
            w = rng.choice((0.9, 1.1))
            if z < 5.0 or rng.random() < 0.6:
                K.snack(B, X1 - 0.7, y + w / 2, z, 1.0, w, rng.choice((0.8, 0.9, 1.0)),
                        rng.choice(("#c89a62", "#d0a46c", "#bfe0f4", "#e8503a", "#3a8ad8")))
            y += w + 0.14
    for y in (0.0, 3.5, 7.0):
        for x in (X1 - 1.25, X1 - 0.05):
            B.box((x, y, 3.0), (0.12, 0.12, 6.2), steel)
    # ---------------- 뒤 벽 냉각기 (팬 2개), 천장 LED 등
    B.box((0.0, Y0 + 0.55, 6.9), (5.2, 1.1, 1.6), K.M("cv_evap", "#e8eef2", 0.4))
    for x in (-1.6, 0.0, 1.6):
        K.cyl(B, (x, Y0 + 1.08, 6.95), (0, 1, 0), 0.5, 0.08, K.M("cv_fan", "#5a6270", 0.4), sides=24)   # 팬 (앞면 0.03 밖)
        K.cyl(B, (x, Y0 + 1.14, 6.95), (0, 1, 0), 0.16, 0.08, steel, sides=12)
    B.box((0.0, Y0 + 1.12, 6.3), (5.0, 0.12, 0.2), steel)                           # 아래 물받이
    # 서리 (불투명한 부드러운 흰 덩어리: 냉각기 아래 가장자리)
    for x in (-2.0, -0.4, 1.0, 2.2):
        K.ball(B, (x, Y0 + 1.05, 6.12), 0.42, 0.22, 0.16, K.M("cv_frost", "#f4fbff", 0.7), seg=12, rings=6)
    B.build()
    # 앞 벽 (입구 문 (0, 8), 폭 2.8) 과 천장: 카메라가 밖이면 숨김
    F = Batch("cvc_front")
    F.box((-3.85, Y1 + 0.3, HT / 2), (5.5, 0.6, HT + 0.4), wall)
    F.box((3.85, Y1 + 0.3, HT / 2), (5.5, 0.6, HT + 0.4), wall)
    F.box((0, Y1 + 0.3, 7.4), (2.4, 0.6, 2.0), wall)
    for x in (-1.3, 1.3):
        F.box((x, Y1 + 0.05, 3.2), (0.26, 0.4, 6.6), steel)
    F.box((0, Y1 + 0.05, 6.4), (2.86, 0.4, 0.26), steel)
    F.box((0, Y1 + 0.6, 3.2), (2.4, 0.2, 6.4), K.M("cv_cold_door", "#c4ccd6", 0.4))   # 닫힌 문 (밖 쪽)
    cutaway(F.build(), (0, Y1, 0), (0, -1, 0))
    C = Batch("cvc_ceil")
    C.box((0, (Y0 + Y1) / 2, HT + 0.2), (X1 - X0 + 1.4, Y1 - Y0 + 1.4, 0.4), wall)
    for y in (-3.0, 1.5, 6.0):
        K.fluo(C, 0.0, y, HT - 0.18, 5.0, 0.6, 0.0, lk, K.glow("#e6f2ff", 3.4 * max(0.2, on)))
    cutaway(C.build(), (0, 0, HT), (0, 0, -1))
    # 조명: 차가운 하얀 푸른 빛 + 진열장 쪽 따뜻한 가게 빛 (병 사이로)
    for y in (-3.0, 4.0):
        K.area((0.0, y, HT - 0.3), (7.0, 5.0), 380.0 * on, "#dceaff", shadow=True)
    K.light((X0 - 0.1, 1.0, 3.6), "#fff0d8", 160.0, 3.0, shadow=False)
    if lk.get("police"):
        K.police_lights([(0.0, Y1 + 3.0, 4.0)], energy=600.0)
