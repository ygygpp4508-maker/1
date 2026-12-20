"""ct_smithy: 16편 단비의 낡은 대장간 실내 [-10..10, -9..12]. 뒤 왼쪽 화덕 (-6, -7, 불 아가리는 +y 를 봄, 위로 굴뚝 후드),
가운데 모루 (0, -3) 윗면 2.0 (나무 그루터기 위), 뒷벽 (5, -8.6) 은 검 거치대 소품 자리로 비워 둠, 왼쪽 벽 작업대 (-8.6, 1) + 연장 걸이,
오른쪽 앞 계산대 (7, 4) 윗면 2.4, 단비 앉는 의자 (-3, 2) 앉는 높이 2.0, 앞 벽 나무 문 (0, 11.1) (벽 안쪽 면 y 10.8),
오른쪽 벽 창 둘 (밤: 푸른 달빛, 낮: 햇빛), 담금질 물통, 석탄 통, 선반. 벽 넷과 천장은 카메라가 바깥에 있으면 숨김 (cutaway).
룩: ct_forge_night (또는 ct_forge_day). 키: ct_no_anvil / ct_no_counter / ct_no_door (소품으로 대신 놓을 때).
(engine_ext 2026-12, 직접 모델링)
"""
import ct_kit as K
import sets as S
from sets import Batch, plane

X0, X1, Y0, Y1, HT = -10.0, 10.0, -9.0, 10.8, 8.0     # 안쪽 면


def build(rng, lk):
    night = bool(lk.get("night"))
    m = K.mats()
    lp = []
    floor = K.N("cts_floor", "#5e4a3a", "#6a5442", 6.0, 0.95, 0.05)
    plane("cts_floor", -40, -40, 40, 40, 0.0, floor)
    B = Batch("cts")
    # 화덕 둘레 돌바닥 (바닥 위 0.05)
    B.box((-6.0, -6.6, -0.05), (6.0, 4.6, 0.2), m["stone_dark"])
    # 마루 깔판 (가운데, 바닥 위 0.04)
    B.box((1.0, 3.0, -0.06), (9.0, 7.0, 0.2), K.N("cts_mat", "#7a5a3e", "#846446", 9.0, 0.85, 0.03))
    # ---------------- 화덕 (-6, -7): 돌 몸통, 불 아가리(+y), 석탄 바닥, 후드 + 굴뚝
    fx, fy = -6.0, -7.0
    B.box((fx, fy, 1.3), (4.2, 3.0, 2.6), m["stone_dark"])
    B.box((fx, fy, 2.62), (3.5, 2.3, 0.1), K.glow("#ff6a1a", 3.0))                   # 석탄 불 (윗면 2.67, 몸통 윗면 2.6 보다 0.07 위, 가장자리는 테 속)
    for sx in (-1, 1):                                                               # 윗면 테 (석탄 둘레)
        B.box((fx + sx * 1.9, fy, 2.75), (0.4, 3.0, 0.3), m["stone"])
    B.box((fx, fy - 1.3, 2.75), (4.2, 0.4, 0.3), m["stone"])
    B.box((fx, fy + 1.3, 2.75), (4.2, 0.4, 0.3), m["stone"])
    B.box((fx, fy + 1.54, 1.3), (1.8, 0.1, 1.1), K.glow("#ff8a2a", 4.5))               # 불 아가리 (앞면 fy+1.5 에서 0.04 앞)
    B.box((fx, fy + 1.62, 1.95), (2.4, 0.24, 0.24), m["stone"])                         # 아가리 위 이맛돌
    K.prism(B, fx, fy - 0.2, 0, [(-2.4, 4.4), (2.4, 4.4), (0.9, 6.4), (-0.9, 6.4)], -1.4, 1.4, m["stone"])   # 후드 (몸통 위 1.8 띄움)
    B.box((fx, fy - 0.2, 7.4), (1.6, 2.0, 2.4), m["stone"])                                                 # 굴뚝 (천장 뚫고)
    for sx in (-1, 1):                                                                                      # 후드 받침 기둥
        B.box((fx + sx * 2.2, fy - 1.3, 3.5), (0.3, 0.3, 1.9), m["iron_dark"])
    # 풀무 (화덕 오른쪽)
    K.ball(B, (fx + 3.0, fy + 0.4, 1.0), 0.7, 0.45, 0.4, m["wood_dark"], seg=12, rings=6)
    K.obox(B, (fx + 3.0, fy + 1.3, 1.0), (0.18, 1.4, 0.18), m["wood"], rot=(0, 0, 0))
    # ---------------- 모루 (0, -3) 윗면 2.0
    if not lk.get("ct_no_anvil"):
        ax, ay = 0.0, -3.0
        B.cone((ax, ay, -0.05), 0.75, 0.68, 1.1, m["wood"], sides=14)
        B.cone((ax, ay, 1.0), 0.7, 0.7, 0.1, K.N("cts_ring", "#4a3424", "#54402e", 10.0, 0.9, 0.02), sides=14)   # 그루터기 윗면 (0.05 위)
        iron = m["iron"]
        B.box((ax, ay, 1.25), (0.9, 0.7, 0.3), iron)
        B.box((ax, ay, 1.55), (0.5, 0.42, 0.5), iron)
        B.box((ax, ay, 1.88), (1.6, 0.62, 0.24), iron)                                 # 윗면 2.0
        B.cone((ax + 0.8, ay, 1.76), 0.31, 0.0, 0.6, iron, sides=8)                     # 뿔
    # 담금질 물통 + 석탄 통
    K.barrel(B, 2.8, -5.8, m, 0.7, 1.4)
    B.cone((2.8, -5.8, 1.3), 0.6, 0.6, 0.09, K.M("cts_water", "#2a4a5a", 0.08, 0.7), sides=14)   # 물 (통 뚜껑 1.35 보다 0.04 위)
    B.box((-1.8, -7.8, 0.55), (1.6, 1.2, 1.2), m["wood_old"])
    K.ball(B, (-1.8, -7.8, 1.12), 0.7, 0.5, 0.18, K.M("cts_coal", "#1e1e22", 0.9), seg=10, rings=5)
    # ---------------- 작업대 (왼쪽 벽 앞 (-8.6, 1)), 윗면 2.3
    wx, wy = -8.4, 1.0
    B.box((wx, wy, 2.24), (2.0, 4.6, 0.16), m["wood"])
    for (sx, sy) in ((-0.8, -2.0), (0.8, -2.0), (-0.8, 2.0), (0.8, 2.0)):
        B.box((wx + sx, wy + sy, 1.08), (0.22, 0.22, 2.2), m["wood_dark"])
    B.box((wx, wy, 0.6), (1.7, 4.2, 0.12), m["wood_dark"])                                    # 아래 선반
    K.crate(B, wx, wy - 1.2, 0.6, m, 0.0, z=0.66)
    K.obox(B, (wx + 0.2, wy + 0.4, 2.37), (0.14, 1.0, 0.12), m["iron_dark"], rot=(0, 0, 30))   # 집게
    K.obox(B, (wx - 0.2, wy + 1.4, 2.39), (0.5, 0.3, 0.16), m["iron"], rot=(0, 0, -15))         # 줄
    # ---------------- 의자 (-3, 2): 앉는 면 2.0 (단비 무릎 높이), 낮은 등받이
    cx, cy = -3.0, 2.0
    B.box((cx, cy, 1.92), (1.6, 1.4, 0.16), m["wood"])
    for (sx, sy) in ((-0.6, -0.5), (0.6, -0.5), (-0.6, 0.5), (0.6, 0.5)):
        B.box((cx + sx, cy + sy, 0.92), (0.2, 0.2, 1.9), m["wood_dark"])
    B.box((cx, cy - 0.6, 2.85), (1.6, 0.16, 1.9), m["wood_old"])                               # 등받이 (-y 쪽)
    # ---------------- 계산대 (7, 4) 윗면 2.4, 손님은 +y 쪽
    if not lk.get("ct_no_counter"):
        kx, ky = 7.0, 4.0
        B.box((kx, ky, 1.15), (4.0, 1.3, 2.3), m["wood_old"])
        B.box((kx, ky, 2.34), (4.4, 1.6, 0.12), m["wood"])
        B.box((kx, ky + 0.69, 1.2), (3.6, 0.12, 1.4), m["wood_dark"])                        # 앞 덧판 (몸통 앞 +0.65 에서 0.1 앞)
    # ---------------- 오른쪽 벽 선반 + 단지
    B.box((9.52, 8.6, 4.6), (1.12, 2.4, 0.16), m["wood"])
    for k in range(3):
        K.pot(B, 9.45, 7.9 + k * 0.7, m, 0.5, ("#8a5a3a", "#6a6a7a", "#a8744a")[k], z=4.68)
    # 문 옆 장작
    for (oy, oz) in ((-0.45, 0.24), (0.0, 0.24), (0.45, 0.24), (-0.22, 0.66), (0.22, 0.66)):
        K.ocyl(B, (-6.0, 9.6 + oy, oz), 0.22, 1.6, m["wood"] if oy else m["wood_old"], rot=(0, 90, 0), sides=9)
    K.sack(B, 3.6, 9.8, m, 0.9)
    K.build(B)

    # ---------------- 벽 (따로 묶어 cutaway): 아래 돌 1.4 + 위 나무 판벽, 기둥
    def wall_group(name):
        return Batch(name)
    plank = K.N("cts_plank", "#6a4a32", "#74543a", 7.0, 0.85, 0.04)
    T = 0.6
    # 뒷벽 (y = Y0 - T/2)
    WB = wall_group("cts_wb")
    WB.box((0, Y0 - T / 2, 0.65), (X1 - X0 + 2 * T, T, 1.5), m["stone"])
    WB.box((0, Y0 - T / 2, (1.4 + HT) / 2), (X1 - X0 + 2 * T, T - 0.12, HT - 1.4 + 0.02), plank)
    for x in (-6.0, -1.5, 3.0, 7.5):
        WB.box((x, Y0 + 0.08, (1.4 + HT) / 2), (0.36, 0.3, HT - 1.4), m["wood_dark"])         # 기둥 (판벽 앞 0.14)
    WB.box((0, Y0 + 0.1, 1.48), (X1 - X0, 0.34, 0.2), m["wood_dark"])                          # 돌-나무 경계 띠
    K.wall_torch(WB, -3.8, Y0 - 0.1, 4.6, 0, 1, lk, lp, m)
    # 왼쪽 벽 (x = X0 - T/2) + 연장 걸이판
    WL = wall_group("cts_wl")
    WL.box((X0 - T / 2, (Y0 + Y1) / 2, 0.65), (T, Y1 - Y0 + 2 * T, 1.5), m["stone"])
    WL.box((X0 - T / 2, (Y0 + Y1) / 2, (1.4 + HT) / 2), (T - 0.12, Y1 - Y0 + 2 * T, HT - 1.4 + 0.02), plank)
    for y in (-5.0, -0.5, 4.0, 8.5):
        WL.box((X0 + 0.08, y, (1.4 + HT) / 2), (0.3, 0.36, HT - 1.4), m["wood_dark"])
    WL.box((X0 + 0.1, (Y0 + Y1) / 2, 1.48), (0.34, Y1 - Y0, 0.2), m["wood_dark"])
    WL.box((X0 + 0.1, 1.75, 3.9), (0.16, 3.6, 1.6), m["wood"])                                  # 걸이판 (판벽 안면 X0+0.06 에 0.04 파묻힘)
    for k in range(4):                                                                         # 걸린 망치·집게 (판에 파묻혀 앞으로)
        y = 0.35 + k * 0.8
        WL.box((X0 + 0.22, y, 3.7), (0.12, 0.12, 1.0), m["wood_dark"])
        WL.box((X0 + 0.28, y, 4.3), (0.16, 0.42 if k % 2 == 0 else 0.2, 0.24), m["iron"])
    # 오른쪽 벽 (x = X1 + T/2) + 창 둘
    WR = wall_group("cts_wr")
    win_col = "#4a6aa8" if night else "#fff0d0"
    winm = K.glow(win_col, 1.4 if night else 2.2)
    # 판벽을 창 구멍 둘레 조각으로: 창 구멍 y [-4.8,-2.0] 와 [2.4,5.2], z [3.4,5.8]
    holes = ((-4.8, -2.0), (2.4, 5.2))
    zs0, zs1 = 3.4, 5.8
    WR.box((X1 + T / 2, (Y0 + Y1) / 2, 0.65), (T, Y1 - Y0 + 2 * T, 1.5), m["stone"])
    WR.box((X1 + T / 2, (Y0 + Y1) / 2, (1.4 + zs0) / 2), (T - 0.12, Y1 - Y0 + 2 * T, zs0 - 1.4 + 0.02), plank)
    WR.box((X1 + T / 2, (Y0 + Y1) / 2, (zs1 + HT) / 2), (T - 0.12, Y1 - Y0 + 2 * T, HT - zs1 + 0.02), plank)
    ys = [Y0 - T, holes[0][0], holes[0][1], holes[1][0], holes[1][1], Y1 + T]
    for (a, b) in ((ys[0], ys[1]), (ys[2], ys[3]), (ys[4], ys[5])):
        WR.box((X1 + T / 2, (a + b) / 2, (zs0 + zs1) / 2), (T - 0.12, b - a, zs1 - zs0), plank)
    for (a, b) in holes:
        WR.box((X1 + T - 0.04, (a + b) / 2, (zs0 + zs1) / 2), (0.08, b - a + 0.02, zs1 - zs0 + 0.02), winm)   # 바깥 빛 (구멍 뒤)
        WR.box((X1 + 0.02, (a + b) / 2, (zs0 + zs1) / 2), (0.16, 0.18, zs1 - zs0), m["wood_dark"])           # 창살 세로
        WR.box((X1 + 0.02, (a + b) / 2, (zs0 + zs1) / 2), (0.16, b - a, 0.18), m["wood_dark"])               # 창살 가로
        WR.box((X1 - 0.02, (a + b) / 2, zs0 - 0.12), (0.4, b - a + 0.6, 0.24), m["wood"])                   # 창턱
        WR.box((X1 - 0.04, (a + b) / 2, zs1 + 0.14), (0.3, b - a + 0.6, 0.28), m["wood_dark"])              # 창 위 인방
    for y in (-6.5, 0.2, 7.0):
        WR.box((X1 - 0.08, y, (1.4 + HT) / 2), (0.3, 0.36, HT - 1.4), m["wood_dark"])
    WR.box((X1 - 0.1, (Y0 + Y1) / 2, 1.48), (0.34, Y1 - Y0, 0.2), m["wood_dark"])
    # 앞벽 (y = Y1 + T/2) + 문 (0, 11.1): 문 구멍 x [-1.3, 1.3], z [0, 4.4]
    WF = wall_group("cts_wf")
    dw, dh = 1.3, 4.4
    for (a, b) in ((X0 - T, -dw), (dw, X1 + T)):
        WF.box(((a + b) / 2, Y1 + T / 2, 0.65), (b - a, T, 1.5), m["stone"])
        WF.box(((a + b) / 2, Y1 + T / 2, (1.4 + HT) / 2), (b - a, T - 0.12, HT - 1.4 + 0.02), plank)
        WF.box(((a + b) / 2, Y1 - 0.1, 1.48), (b - a, 0.34, 0.2), m["wood_dark"])
    WF.box((0, Y1 + T / 2, (dh + HT) / 2), (2 * dw + 0.02, T - 0.12, HT - dh), plank)
    for sx in (-1, 1):                                                                           # 문틀
        WF.box((sx * (dw + 0.1), Y1 + T / 2, dh / 2), (0.3, T + 0.16, dh + 0.1), m["wood_dark"])
    WF.box((0, Y1 + T / 2, dh + 0.15), (2 * dw + 0.6, T + 0.16, 0.34), m["wood_dark"])
    for x in (-6.0, 6.0):
        WF.box((x, Y1 - 0.08, (1.4 + HT) / 2), (0.36, 0.3, HT - 1.4), m["wood_dark"])
    WF.box((0, Y1 + T + 0.5, dh / 2), (2 * dw + 0.4, 0.1, dh), K.glow("#2a3450" if night else "#c8d8e8", 0.8))   # 문 밖 (바깥 빛 판)
    K.wall_torch(WF, -4.0, Y1 + 0.1, 4.6, 0, -1, lk, lp, m)
    if not lk.get("ct_no_door"):
        D = Batch("cts_door")
        D.box((0, Y1 + T / 2, dh / 2), (2 * dw + 0.12, 0.26, dh + 0.04), m["wood_old"])           # 문짝 (구멍보다 0.06 넓게, 벽보다 얇게)
        for z in (1.0, 3.3):
            D.box((0, Y1 + T / 2 - 0.16, z), (2 * dw - 0.2, 0.12, 0.3), m["wood_dark"])          # 안쪽 띠 (문짝에 0.03 파묻힘)
        D.box((0.8, Y1 + T / 2 - 0.2, 2.2), (0.16, 0.2, 0.5), m["iron_dark"])                     # 손잡이
        door = K.build(D)
    else:
        door = []
    # 천장 (들보 + 판)
    C = Batch("cts_ceil")
    C.box((0, (Y0 + Y1) / 2, HT + 0.3), (X1 - X0 + 2 * T, Y1 - Y0 + 2 * T, 0.6), plank)
    for x in (-6.0, -1.5, 3.0, 7.5):
        C.box((x, (Y0 + Y1) / 2, HT - 0.22), (0.5, Y1 - Y0, 0.5), m["wood_dark"])
    # 매달린 등 (가운데)
    C.box((2.0, 2.0, HT - 1.0), (0.08, 0.08, 1.6), m["iron_dark"])
    C.box((2.0, 2.0, HT - 2.0), (0.6, 0.6, 0.6), K.lamp(lk, "#ffc070", 3.0))
    C.box((2.0, 2.0, HT - 1.64), (0.8, 0.8, 0.14), m["iron_dark"])
    S.cutaway(K.build(WB), (0, Y0, 4), (0, 1, 0))
    S.cutaway(K.build(WL), (X0, 0, 4), (1, 0, 0))
    S.cutaway(K.build(WR), (X1, 0, 4), (-1, 0, 0))
    S.cutaway(K.build(WF) + door, (0, Y1, 4), (0, -1, 0))
    S.cutaway(K.build(C), (0, 0, HT), (0, 0, -1))
    # ---------------- 조명
    fire = (1.0, 0.46, 0.16)
    K.lights([(fx, fy + 2.6, 1.6, 900.0)], color=fire, radius=0.6, shadow=True)
    K.lights([(fx, fy + 0.2, 3.4, 300.0)], color=fire, radius=0.8)
    K.lights([(2.0, 2.0, HT - 2.6, 260.0 if night else 120.0)], color=(1.0, 0.72, 0.42), radius=0.4, shadow=True)
    K.lights([p for p in lp], color=(1.0, 0.62, 0.3), radius=0.3)
    for (a, b) in holes:
        y = (a + b) / 2
        if night:
            K.spot((X1 + 6, y + 2.0, 11.0), (2.0, y - 1.0, 0.0), (0.55, 0.65, 1.0), 2200.0, size=34, radius=0.2)
        else:
            K.spot((X1 + 6, y + 2.0, 11.0), (2.0, y - 1.0, 0.0), (1.0, 0.9, 0.72), 5000.0, size=34, radius=0.2)
    K.lights([(0.0, 6.0, 6.5, 300.0 if night else 500.0)], color=(0.9, 0.8, 0.75), radius=3.0)   # 고르게 채우는 빛
