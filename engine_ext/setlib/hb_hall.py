"""hb_hall: 한빛중학교 2층 복도 (8편). 복도는 x 방향 (-44..44), y -6..6, 천장 11.
뒤벽 y=-6: 교실 미닫이 문(2-1 ~ 2-4 반 표지판), 문 사이 철제 사물함 줄(번호표, 손잡이), 게시판(포스터, 체육대회 포스터),
소화기, 정수기, 왼쪽 끝 x=-36 은 매점 창구(과자 선반, 계산대, '매점' 간판).
앞벽 y=+6: 창문 줄. 카메라에는 안 보이고 그림자만 드리워서 바닥에 창 모양 햇빛이 떨어짐. 룩: hb_in. (engine_ext, 2026-12)"""
import math

import school_kit as H
import sand_kit as K
import sets as S
import sets_school as SS
from sets import Batch, plane, cutaway, emit_mat


X0, X1, Y0, Y1, HT = -46.0, 46.0, -6.0, 6.0, 15.0


def build(rng, lk):
    m = H.mats()
    plane("hb_h_floor", X0 - 60, Y0 - 20, X1 + 60, Y1 + 110, 0.0, m["floor"])
    B = Batch("hb_h_back")
    yb = Y0
    B.box((0, yb - 0.3, 1.7), (X1 - X0, 0.6, 3.4), m["low2"])                       # 아래 칠 (징두리)
    B.box((0, yb - 0.3, 3.4 + (HT - 3.4) / 2), (X1 - X0, 0.6, HT - 3.4), m["wall"])
    B.box((0, yb + 0.05, 3.45), (X1 - X0, 0.2, 0.14), m["trim"])
    B.box((0, yb + 0.06, 0.2), (X1 - X0, 0.18, 0.4), m["dark"])                     # 걸레받이
    doors = [-22.0, -6.0, 10.0, 26.0]
    for k, x in enumerate(doors):
        B.box((x, yb + 0.1, 3.6), (4.2, 0.25, 7.2), m["wood_dk"])                     # 문틀
        for j, dx in enumerate((-1.0, 1.0)):
            B.box((x + dx, yb + 0.22 + 0.06 * j, 3.5), (2.0, 0.12, 6.9), m["wood"])
            B.box((x + dx, yb + 0.3 + 0.06 * j, 5.2), (1.4, 0.04, 2.0), m["glass_in"])
            B.box((x + dx + (0.75 if dx < 0 else -0.75), yb + 0.33 + 0.06 * j, 3.4), (0.12, 0.08, 0.6), m["steel"])
        B.box((x, yb + 0.15, 7.6), (4.6, 0.4, 0.4), m["wood_dk"])
        B.box((x - 2.6, yb + 0.9, 8.6), (0.12, 1.6, 1.1), m["trim"])                 # 반 표지판 (벽에서 튀어나옴)
        B.box((x - 2.6, yb + 1.2, 8.6), (0.2, 1.4, 0.9), H.mat("hb_classsign", "#2a64c8", 0.4))
        for j in range(2):                                                         # 복도 쪽 교실 창
            B.box((x + 4.4 + j * 2.4, yb + 0.12, 8.4), (2.1, 0.1, 2.4), m["glass_in"])
            B.box((x + 4.4 + j * 2.4, yb + 0.2, 7.15), (2.3, 0.3, 0.14), m["trim"])
    # 사물함: 문 사이마다 2줄 (번호표, 손잡이, 통풍구)
    lockc = [H.mat("hb_lock%d" % i, c, 0.35) for i, c in enumerate(("#d9dde2", "#cfd5dc"))]
    num = H.mat("hb_locknum", "#fbfbf6", 0.6)
    for (xa, xb) in ((-19.4, -8.6), (3.4, 7.6), (12.6, 18.0)):
        x = xa + 0.8
        n = 0
        while x < xb - 0.6:
            for r, (zc, hh) in enumerate(((1.6, 3.0), (4.8, 3.0))):
                B.box((x, yb + 0.7, zc), (1.5, 1.2, hh), lockc[(n + r) % 2])
                B.box((x + 0.45, yb + 1.32, zc), (0.12, 0.08, 0.5), m["dark"])
                B.box((x - 0.2, yb + 1.32, zc + 0.95), (0.5, 0.04, 0.3), num)
                for v in range(3):
                    B.box((x, yb + 1.32, zc - 0.9 + v * 0.22), (0.9, 0.03, 0.08), m["metal"])
            x += 1.6
            n += 1
        B.box(((xa + xb) / 2, yb + 0.75, 6.4), (xb - xa, 1.3, 0.12), m["steel"])
    # 게시판 (코르크 + 액자 + 포스터) 두 개
    for (bx, bw) in ((-34.0 + 0 * 1, 0.0), (39.5, 9.0)):
        if not bw:
            continue
        B.box((bx, yb + 0.12, 5.4), (bw + 0.4, 0.2, 4.4), m["wood_dk"])
        B.box((bx, yb + 0.2, 5.4), (bw, 0.1, 4.0), m["cork"])
        for j in range(5):
            px = bx - bw / 2 + 1.1 + j * 1.75
            B.box((px, yb + 0.27, 5.4 + rng.uniform(-0.8, 0.8)), (1.3, 0.04, 1.7), m["post"][j % 6], rng.uniform(-6, 6))
    # 체육대회 포스터 (크게, 문 옆) -> 장면 27
    B.box((30.0, yb + 0.25, 5.3), (3.2, 0.06, 4.2), H.mat("hb_sportsposter", "#ffd84a", 0.6))
    # 소화기 + 받침, 정수기
    for x in (-8.9, 23.6):
        K.lathe("hb_ext", [(0, 0), (0.42, 0), (0.42, 1.7), (0.3, 1.95), (0.12, 2.1), (0, 2.1)], m["red"], 20,
                loc=(x, yb + 0.9, 0.0))
        B.box((x, yb + 0.9, 2.4), (0.6, 0.3, 0.5), m["black"])
    B.box((-12.0, yb + 1.4, 2.6), (2.0, 1.8, 5.2), m["steel"])                        # 정수기
    B.box((-12.0, yb + 2.32, 3.4), (1.4, 0.05, 1.2), m["dark"])
    B.box((-12.0, yb + 2.0, 2.2), (1.2, 0.8, 0.12), m["metal"])
    B.box((-12.0, yb + 2.33, 4.6), (0.6, 0.04, 0.3), emit_mat("hb_led", "#5ad1ff", 2.0))
    # 매점 창구 (x -36): 뒤벽에 넓은 창구 구멍 + 안쪽 선반 + 계산대
    sx = -36.0
    B.box((sx, yb + 0.6, 3.0), (10.0, 1.6, 0.25), m["wood"])                          # 판매대
    B.box((sx, yb + 0.4, 1.5), (10.0, 1.2, 3.0), m["wood_dk"])
    B.box((sx, yb - 0.2, 5.8), (10.4, 0.7, 5.2), m["dark"])                           # 창구 안 어둠
    for r in range(3):
        B.box((sx, yb - 0.4, 4.0 + r * 1.6), (9.4, 0.9, 0.12), m["wood"])
        for j in range(14):
            B.box((sx - 4.2 + j * 0.65, yb - 0.35, 4.45 + r * 1.6), (0.5, 0.4, 0.8 + 0.2 * ((j + r) % 2)),
                  m["book"][(j * 3 + r) % 10])
    B.box((sx, yb + 0.25, 9.0), (8.0, 0.3, 1.5), H.mat("hb_shopsign", "#e8564a", 0.5))
    B.box((sx + 3.2, yb + 1.1, 3.6), (1.2, 0.8, 0.9), m["black"])                     # 계산기/포스기
    H.build(B, 0.035)
    H.text("매점", (sx, yb + 0.42, 9.0), 1.0, "#ffffff", rot=(90, 0, 180))
    for k, x in enumerate(doors):
        t = H.text("2-%d" % (k + 1), (x - 2.6, yb + 1.0, 8.6), 0.6, "#ffffff", rot=(90, 0, -90))
        t2 = H.text("2-%d" % (k + 1), (x - 2.72, yb + 1.0, 8.6), 0.6, "#ffffff", rot=(90, 0, 90))
    H.text("체육대회", (30.0, yb + 0.3, 6.4), 0.85, "#c0392b", rot=(90, 0, 180))
    H.text("10월 21일 운동장", (30.0, yb + 0.3, 5.0), 0.42, "#2a2a2a", rot=(90, 0, 180))
    H.text("청팀 vs 백팀", (30.0, yb + 0.3, 4.1), 0.48, "#2a64c8", rot=(90, 0, 180))
    # 앞벽 (y=+6): 카메라에는 안 보임, 창 모양 햇빛만
    F = Batch("hb_h_front")
    yf = Y1 + 0.3
    F.box((0, yf, 1.6), (X1 - X0 + 40, 0.6, 3.2), m["wall"])
    F.box((0, yf, (8.1 + HT) / 2), (X1 - X0 + 40, 0.6, HT - 8.1), m["wall"])
    x = X0 - 20
    while x < X1 + 20:
        F.box((x, yf, 5.6), (1.0, 0.6, 5.0), m["wall"])
        F.box((x + 3.0, yf, 5.6), (0.18, 0.4, 5.0), m["wall"])
        x += 6.0
    for ob in F.build():
        ob.visible_camera = False
        try:
            ob.visible_diffuse = ob.visible_glossy = False
        except Exception:
            pass
    # 천장 + 형광등 (카메라가 천장 위로 올라가면 숨김)
    C = Batch("hb_h_ceil")
    C.box((0, 50.0, HT + 0.2), (X1 - X0 + 120, Y1 - Y0 + 130, 0.4), H.mat("hb_ceil", "#f3f1ea", 0.85))
    H.ceiling_lights(C, m, X0, X1, Y0, Y1, HT)
    cutaway(C.build(shadows=True), (0, 0, HT), (0, 0, -1))
    for x in (-30, -10, 10, 30):
        SS.area_light((x, 0, HT - 0.6), (14.0, 8.0), 1100.0, "#fff8ec", shadow=True)
    # 양 끝 막는 벽 (복도 끝 창)
    E = Batch("hb_h_end")
    for sx_ in (-1, 1):
        E.box((sx_ * (X1 + 0.3), 0, HT / 2), (0.6, Y1 - Y0 + 1.2, HT), m["wall"])
    cutaway(E.build(), (X1, 0, 0), (-1, 0, 0))
