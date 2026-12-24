"""sp_dock: 14편 셔틀 탑승구. 뒤(-y) 벽 가운데 팔각 탑승문 (두 쪽 미닫이: 오브젝트 이름 sp_dock_door_l / sp_dock_door_r,
x 로 밀면 벽 속으로 들어감), 문 위 안내판 "지구행 셔틀 - 좌석 1", 문 오른쪽(화면 기준, x -7.2) 손바닥 인식기,
문 양옆 큰 창 밖으로 정거장에 붙은 셔틀 "하늘새"의 옆모습과 별. 바닥 주황 경고 띠, 줄 서기 기둥, 좌우 벽 둥근 창, 벤치.
배우 무대: x ±12, y -11..12 (문 앞 (0, -10)). 룩: sp_day / sp_dark. 룩 키 scanner_red=True 면 인식기가 빨강.
(engine_ext 2026-12, 직접 모델링)
"""
import math

import bpy

import sets as S
import sp_kit as K
from sets import Batch, plane


def _oct(w, h, c, cz):
    return [(w / 2, cz - h / 2 + c), (w / 2, cz + h / 2 - c), (w / 2 - c, cz + h / 2), (-w / 2 + c, cz + h / 2),
            (-w / 2, cz + h / 2 - c), (-w / 2, cz - h / 2 + c), (-w / 2 + c, cz - h / 2), (w / 2 - c, cz - h / 2)]


def build(rng, lk):
    alarm = bool(lk.get("alarm"))
    plane("spd_floor", -19, -15, 19, 17, 0.0, K.floor_mat())
    lp = []
    # ---------------- 뒤 벽: 가운데 칸 (팔각 문 구멍) + 양옆 칸 (둥근 사각 큰 창)
    Bb = Batch("spd_wall_back")
    hw = K.hull()
    WH = 16.2
    o_ctr = (0.0, -15.0, -0.2 + WH / 2)
    u, v, n = (1, 0, 0), (0, 0, 1), (0, 1, 0)
    # 문 구멍: 폭 9, 높이 11, 바닥 z 0 (판 좌표: 가운데 z = WH/2 - 0.2 기준)
    door_cz = 5.4 - (WH / 2 - 0.2)          # 구멍 바닥 z -0.1 (바닥면 아래로: 바닥과 면이 안 겹침)
    inner = _oct(9.0, 11.0, 1.6, door_cz)
    outer = []
    for (a, b) in inner:                       # 같은 방향의 바깥 사각 (폭 16) 점
        ang = math.atan2(b - door_cz, a)
        c, s = math.cos(ang), math.sin(ang)
        ts = [t for t in ((8.0 / c) if c > 1e-9 else None, (-8.0 / c) if c < -1e-9 else None,
                          ((WH / 2 - door_cz) / s) if s > 1e-9 else None,
                          ((-WH / 2 - door_cz) / s) if s < -1e-9 else None) if t is not None]
        tt = min(ts)
        outer.append((c * tt, door_cz + s * tt))
    # 바깥 사각 모서리 넣기 (구멍 아래쪽은 바닥 높이라 아래 모서리 사이도 판이 이어짐)
    oo, ii = [], []
    corners = {1: (8.0, WH / 2), 3: (-8.0, WH / 2), 5: (-8.0, -WH / 2), 7: (8.0, -WH / 2)}
    for k in range(8):
        oo.append(outer[k])
        ii.append(inner[k])
        if k in corners:
            oo.append(corners[k])
            a0, b0 = inner[k]
            a1, b1 = inner[(k + 1) % 8]
            ii.append(((a0 + a1) / 2, (b0 + b1) / 2))
    K.poly_ring(Bb, oo, ii, o_ctr, u, v, n, 0.0, 1.0, hw)
    for sx in (-1, 1):                          # 양옆 칸: 폭 11 (x 8..19), 둥근 사각 창 7.6 x 8
        cx = sx * 13.5
        oo2, ii2 = K.rect_sq_hole(11.0, WH, 3.8, 4.0, cx=0.0, cy=7.6 - (WH / 2 - 0.2))
        K.poly_ring(Bb, oo2, ii2, (cx, -15.0, -0.2 + WH / 2), u, v, n, 0.0, 1.0, hw)
        # 창틀 (안쪽 0.15 작은 구멍, 벽에 파묻혀 튀어나옴)
        fr_o = K.rounded_rect(8.8, 9.2, 0.0, 7.6)
        fr_i = K.rounded_rect(7.3, 7.7, 0.0, 7.6)
        K.poly_ring(Bb, fr_o, fr_i, (cx, -15.0, 0.0), u, v, n, 0.8, 1.3, K.trim())
    # 문틀: 팔각 고리 (안쪽이 구멍보다 0.15 작음) 주황 + 바깥 흰 테
    K.poly_ring(Bb, _oct(11.4, 13.0, 2.2, 5.4), _oct(8.7, 10.7, 1.5, 5.4), (0, -15.0, 0.0), u, v, n, 0.7, 1.45, K.orange())
    K.poly_ring(Bb, _oct(12.4, 14.0, 2.5, 5.4), _oct(11.2, 12.8, 2.15, 5.4), (0, -15.0, 0.0), u, v, n, 0.8, 1.25, K.trim())
    for sx in (-1, 1):
        Bb.box((sx * 12.15, -14.75, 0.45), (11.7, 0.5, 1.1), K.orange())                # 걸레받이 (문 양옆)
    # 안내판 (문 위)
    Bb.box((0, -14.3, 13.7), (11.0, 0.9, 2.2), K.dark())
    Bb.box((0, -13.84, 13.7), (10.4, 0.1, 1.7), K.emit_mat("spd_sign", "#0a1a30", 1.0))
    wb = Bb.build()
    S.cutaway(wb, (0, -14.0, 0), (0, 1, 0))
    K.text("지구행 셔틀 - 좌석 1", (0, -13.78, 13.7), 0.95, "#4ff0de", emit=3.0)
    # ---------------- 미닫이 문 두 쪽 (구멍보다 0.15 커서 가장자리가 벽 속에 묻힘)
    for side, sx in (("l", 1), ("r", -1)):
        D = Batch("sp_dock_door_" + side)
        pts = [(sx * 0.04, -0.25), (sx * 2.95, -0.25), (sx * 4.65, 1.45), (sx * 4.65, 9.35), (sx * 2.95, 11.05),
               (sx * 0.04, 11.05)]
        K.prism(D, pts, (0, -14.5, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), -0.15, 0.15, hw)
        K.prism(D, [(sx * 1.2, 1.0), (sx * 2.2, 1.0), (sx * 2.2, 10.0), (sx * 1.2, 10.0)], (0, -14.5, 0), (1, 0, 0),
                (0, 0, 1), (0, 1, 0), 0.1, 0.22, K.orange())
        K.prism(D, [(sx * 0.6, 6.4), (sx * 3.4, 6.4), (sx * 3.4, 7.4), (sx * 0.6, 7.4)], (0, -14.5, 0), (1, 0, 0),
                (0, 0, 1), (0, 1, 0), 0.1, 0.3, K.glow(lk, "#4ff0de", 2.0))
        D.build()
    # ---------------- 좌우 벽 (둥근 창 셋)
    wins = [(7.0, 8.4, 2.6), (16.0, 8.4, 2.6), (25.0, 8.4, 2.6)]
    Bl = Batch("spd_wall_l")
    K.window_wall(Bl, (-19, -15, -0.2), (0, 1, 0), (1, 0, 0), 32.0, WH, 1.0, wins, hw, frame_m=K.trim())
    Br = Batch("spd_wall_r")
    K.window_wall(Br, (19, -15, -0.2), (0, 1, 0), (-1, 0, 0), 32.0, WH, 1.0, wins, hw, frame_m=K.trim())
    for (B, x, nx) in ((Bl, -18.0, 1), (Br, 18.0, -1)):
        B.box((x + nx * 0.05, 1.0, 0.45), (0.5, 32.0, 1.1), K.orange())
        B.box((x + nx * 0.02, 1.0, 13.0), (0.36, 32.0, 0.3), K.glow(lk))
        K.alarm_lamp(B, x, 1.0, 12.0, nx, 0, lk, lp)
    S.cutaway(Bl.build(), (-18, 0, 0), (1, 0, 0))
    S.cutaway(Br.build(), (18, 0, 0), (-1, 0, 0))
    # 앞 벽 (+y) + 천장
    Bf = Batch("spd_wall_f")
    Bf.box((-11.0, 16.5, 7.9), (16.0, 1.0, 16.2), hw)
    Bf.box((11.0, 16.5, 7.9), (16.0, 1.0, 16.2), hw)
    Bf.box((0, 16.5, 12.0), (6.0, 1.0, 8.0), hw)
    Bf.box((0, 17.5, 4.0), (6.0, 1.0, 8.4), K.hull_dark())
    S.cutaway(Bf.build(), (0, 16.0, 0), (0, -1, 0))
    Bc = Batch("spd_ceil")
    Bc.box((0, 1.0, 16.4), (40.0, 34.0, 0.8), hw)
    for x in (-9, 0, 9):
        for y in (-7, 4):
            Bc.box((x, y, 15.8), (5.5, 3.5, 0.2), K.glow(lk, "#f4fbff", 1.2, off="#3a3e46"))
    S.cutaway(Bc.build(shadows=False), (0, 0, 16.0), (0, 0, -1))
    # ---------------- 바닥 장식, 인식기, 줄 기둥, 벤치
    B = Batch("spd_dress")
    B.box((0, -12.4, -0.06), (14.0, 3.6, 0.2), K.dark())                          # 경고 띠 바탕 (위 0.04)
    for k in range(-6, 7):
        if k % 2 == 0:
            B.box((k * 1.0, -12.4, -0.04), (0.9, 3.0, 0.2), K.orange())          # 위 0.06
    sc_col = "#ff3a2a" if lk.get("scanner_red") else "#4ff0de"
    B.box((-7.2, -13.2, 1.6), (1.8, 1.2, 3.4), K.hull())                         # 인식기 받침
    B.box((-7.2, -13.2, 3.42), (2.0, 1.4, 0.3), K.orange())
    K.prism(B, [(-0.75, -0.55), (0.75, -0.55), (0.75, 0.55), (-0.75, 0.55)], (-7.2, -12.55, 2.4), (1, 0, 0), (0, 0, 1),
            (0, 1, 0), -0.1, 0.06, K.emit_mat("spd_scan_%s" % sc_col.strip("#"), sc_col, 3.0))
    for (x0, x1, y) in ((3.0, 11.0, -6.5), (-11.0, -3.0, -6.5), (3.0, 11.0, -1.5), (-11.0, -3.0, -1.5)):
        for x in (x0, (x0 + x1) / 2, x1):
            B.cone((x, y, -0.1), 0.5, 0.5, 0.2, K.trim(), sides=16)
            B.cone((x, y, 0.0), 0.16, 0.16, 2.7, K.trim(), sides=12)
            B.cone((x, y, 2.6), 0.24, 0.24, 0.3, K.orange(), sides=12)
        B.box(((x0 + x1) / 2, y, 2.3), (x1 - x0 - 0.3, 0.1, 0.36), K.M("spd_belt", "#2fb8b0", 0.5))
    K.bench(B, -15.5, 6.0, 90.0, w=6.0)
    K.bench(B, 15.5, 6.0, -90.0, w=6.0)
    K.planter(B, -15.5, -9.5)
    K.planter(B, 15.5, -9.5)
    B.build()
    # ---------------- 바깥: 탑승 통로 + 정거장 바깥 벽 + 셔틀 + 별
    X = Batch("spd_out")
    X.box((0, -18.4, 5.5), (11.6, 6.0, 12.6), K.hull_dark())                     # 탑승 통로 (벽 뒤)
    X.box((0, -18.4, 5.5), (12.0, 1.0, 13.0), K.orange())
    X.box((0, -16.0, -3.5), (60.0, 1.6, 6.0), K.hull())                          # 정거장 바깥 아랫벽 (창 아래쪽 너머)
    X.build()
    K.shuttle("spd_shuttle", (13.0, -27.5, 5.0), yaw=90.0, s=1.15)
    K.star_dome(seed=2.0)
    K.planet((-700, -900, 300), 110, light_dir=(0.6, 0.5, 0.5), cols=("#5a6ac8", "#8aa0e8", "#4a4a9a", "#c8d4ff"),
             name="sp_planet_b")
    K.lights([(0, -27.5, 18.0, 5000.0)], color=(1.0, 0.97, 0.92), radius=3.0, shadow=True)   # 셔틀 비추는 바깥 조명
    # ---------------- 조명
    if alarm:
        K.lights(lp, color=(1.0, 0.16, 0.12), radius=0.8)
        K.lights([(0, -12.0, 13.0, 300.0)], color=(0.4, 0.9, 1.0), radius=3.0)
        K.lights([(-7.2, -11.8, 3.2, 60.0)], color=(1.0, 0.25, 0.2) if lk.get("scanner_red") else (0.3, 1.0, 0.9),
                 radius=0.6)
        K.fill_lights([(0, 15, 8, 150), (-8, 4, 12, 110), (8, 4, 12, 110)], color=(0.62, 0.5, 0.9))
        K.lights([(0, -2, 14.5, 450.0)], color=(1.0, 0.25, 0.2), radius=2.0, shadow=True)
    else:
        K.lights([(x, y, 12.0, 600.0) for x in (-9, 0, 9) for y in (-7, 4)], color=(1.0, 0.98, 0.95), radius=2.5)
        K.lights([(3, 2, 13.0, 1300.0)], color=(1.0, 0.97, 0.92), radius=2.0, shadow=True)
        K.lights([(-7.2, -11.8, 3.2, 40.0)], color=(1.0, 0.25, 0.2) if lk.get("scanner_red") else (0.3, 1.0, 0.9),
                 radius=0.6)
        K.fill_lights([(0, 15, 7, 420), (-10, 10, 8, 200), (10, 10, 8, 200)])
