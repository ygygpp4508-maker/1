"""sp_cockpit: 14편 셔틀 "하늘새" 조종석. 앞(-y) 큰 둥근 사각 앞창 (폭 14, 높이 7.2, 기둥 둘) 밖으로 별·성운,
룩 sp_earth 면 창 가득 파란 지구. 조종석 의자 하나 (0, 0) 가 -y(앞창)를 봄: 방석 윗면 z 2.0, 등받이는 어깨 높이(z 4.3)까지만.
앞 계기판(화면 셋·버튼·조종간 둘), 머리 위 스위치 판, 좌우 둥근 작은 창, 뒤(+y) 벽 문.
배우 무대: x ±6, y -3..9 (조종사 (0, 0.2), 뒤에 선 사람 (±3, 4)). 룩: sp_space (기본) / sp_earth / sp_dark.
룩 키 rocks=True 면 창밖에 멈춰 있는 운석 몇 개 (움직이는 운석은 장면 소품으로).
(engine_ext 2026-12, 직접 모델링)
"""
import math

import sets as S
import sp_kit as K
from sets import Batch, plane


def _on_face(A, Bp, x, s, off):
    """기울어진 면 (y,z 단면 A->Bp, x 방향으로 뻗음) 위의 점: 면에서 off 만큼 바깥(조종사 쪽)으로."""
    dy, dz = Bp[0] - A[0], Bp[1] - A[1]
    L = math.hypot(dy, dz)
    ny, nz = -dz / L, dy / L               # A->B 를 90도 돌린 법선
    if ny < 0:
        ny, nz = -ny, -nz
    return (x, A[0] + dy * s + ny * off, A[1] + dz * s + nz * off), (dy / L, dz / L), (ny, nz)


def _face_quad(B, A, Bp, x0, x1, s0, s1, off, m):
    p00, _, _ = _on_face(A, Bp, x0, s0, off)
    p10, _, _ = _on_face(A, Bp, x1, s0, off)
    p11, _, _ = _on_face(A, Bp, x1, s1, off)
    p01, _, _ = _on_face(A, Bp, x0, s1, off)
    K.quad(B, p00, p10, p11, p01, m)


def build(rng, lk):
    alarm = bool(lk.get("alarm"))
    hw = K.hull()
    plane("spc_floor", -8.5, -8.6, 8.5, 10.5, 0.0, K.floor_dark())
    lp = []
    # ---------------- 앞창 벽 (판 하나 + 둥근 사각 구멍) + 창틀 + 기둥 둘
    Bw = Batch("spc_front")
    WH = 11.6
    oo, ii = K.rect_sq_hole(17.0, WH, 7.0, 3.6, cx=0.0, cy=6.0 - (WH / 2 - 0.2), p=6.0)
    K.poly_ring(Bw, oo, ii, (0, -8.6, -0.2 + WH / 2), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.0, 0.6, hw)
    K.poly_ring(Bw, K.rounded_rect(15.0, 8.2, 0, 6.0, p=6.0), K.rounded_rect(13.7, 6.9, 0, 6.0, p=6.0),
                (0, -8.6, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.4, 0.85, K.dark())
    for sx in (-1, 1):
        Bw.box((sx * 3.6, -8.3, 6.0), (0.4, 0.5, 7.6), K.dark())                 # 창 기둥 (위아래 틀 속으로)
    S.cutaway(Bw.build(), (0, -8.0, 0), (0, 1, 0))
    # ---------------- 옆 벽 (둥근 작은 창 하나씩), 뒤 벽 (문), 천장
    for (nm, x, nx) in (("spc_wall_l", -8.5, 1), ("spc_wall_r", 8.5, -1)):
        B = Batch(nm)
        K.window_wall(B, (x - nx * 1.0 + (0 if nx > 0 else 0), -8.6, -0.2), (0, 1, 0), (nx, 0, 0), 19.1, WH, 1.0,
                      [(5.0, 6.6, 1.7)], hw, frame_m=K.trim(), ring_w=0.4, ring_out=0.25)
        B.box((x + nx * 0.1, 1.0, 9.4), (0.4, 19.0, 0.25), K.glow(lk))
        B.box((x + nx * 0.1, 1.0, 0.5), (0.6, 19.0, 1.2), K.orange())
        K.alarm_lamp(B, x, 6.0, 8.6, nx, 0, lk, lp)
        S.cutaway(B.build(), (x, 0, 0), (nx, 0, 0))
    Bk = Batch("spc_back")
    Bk.box((-5.25, 10.0, 5.6), (6.5, 1.0, 11.6), hw)
    Bk.box((5.25, 10.0, 5.6), (6.5, 1.0, 11.6), hw)
    Bk.box((0, 10.0, 9.6), (4.0, 1.0, 3.6), hw)
    Bk.box((0, 10.6, 3.9), (4.0, 0.4, 8.2), K.hull_dark())                       # 닫힌 문 (구멍 뒤)
    for sx in (-1, 1):
        Bk.box((sx * 2.2, 9.4, 3.9), (0.5, 0.5, 8.0), K.orange())
    S.cutaway(Bk.build(), (0, 9.5, 0), (0, -1, 0))
    Bc = Batch("spc_ceil")
    Bc.box((0, 1.0, 11.7), (19.0, 20.0, 0.6), hw)
    Bc.box((0, -5.2, 10.95), (7.0, 3.6, 0.7), K.hull_dark())                     # 머리 위 스위치 판 (천장에 묻힘)
    for i in range(6):
        for j in range(2):
            Bc.box((-2.5 + i * 1.0, -5.2 - 0.8 + j * 1.6, 10.55), (0.55, 0.55, 0.16),
                   K.glow(lk, ("#ffcf4a", "#4ff0de", "#ff6a3a")[(i + j) % 3], 2.5, off="#2a2e36"))
    Bc.box((0, 3.0, 11.25), (4.0, 3.0, 0.2), K.glow(lk, "#f4fbff", 1.6, off="#3a3e46"))
    S.cutaway(Bc.build(shadows=False), (0, 0, 11.4), (0, 0, -1))
    # ---------------- 계기판: x 로 뻗은 기울어진 책상 (단면: 조종사 쪽 y -3.4, 창 쪽 y -8.0)
    D = Batch("spc_dash")
    A, Bp, C = (-3.4, 2.3), (-4.6, 3.5), (-8.1, 3.8)
    prof = [(-3.4, -0.1), (-3.4, 2.3), (-4.6, 3.5), (-8.1, 3.8), (-8.1, -0.1)]
    K.prism(D, prof, (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), -7.6, 7.6, K.hull_dark())
    D.box((0, -3.3, 1.2), (15.4, 0.3, 0.6), K.orange())                          # 앞 주황 띠 (몸통에 묻힘)
    # 화면 셋 (기울어진 면 위 0.05) + 화면 속 무늬
    scr = K.emit_mat("spc_scr", "#0a2a3a", 1.2)
    for (x0, x1) in ((-5.6, -2.0), (-1.6, 1.6), (2.0, 5.6)):
        _face_quad(D, A, Bp, x0, x1, 0.12, 0.92, 0.05, scr)
    teal = K.emit_mat("spc_scr_t", "#4ff0de", 2.4)
    org = K.emit_mat("spc_scr_o", "#ff9a4a", 2.4)
    for k in range(3):                                                           # 왼쪽 화면 막대 셋
        _face_quad(D, A, Bp, -5.2 + k * 1.15, -4.5 + k * 1.15, 0.22, 0.4 + 0.15 * k, 0.1, teal)
    # 가운데 레이더: 동심 고리 대신 네모 점 몇 개 (가는 선은 반짝여서 안 씀)
    for (x, s0) in ((-0.6, 0.55), (0.5, 0.35), (0.9, 0.7), (-0.2, 0.25)):
        _face_quad(D, A, Bp, x - 0.18, x + 0.18, s0, s0 + 0.12, 0.1, org if x > 0.6 else teal)
    _face_quad(D, A, Bp, -1.4, 1.4, 0.48, 0.54, 0.09, K.emit_mat("spc_scr_line", "#2a8a9a", 1.6))
    for k in range(4):                                                           # 오른쪽 화면 글줄
        _face_quad(D, A, Bp, 2.4, 2.4 + 2.6 - 0.5 * k, 0.75 - 0.15 * k, 0.83 - 0.15 * k, 0.1, teal)
    # 윗면 버튼 줄
    for i in range(10):
        col = ("#ffcf4a", "#4ff0de", "#ff6a3a", "#9ad06a")[i % 4]
        _face_quad(D, Bp, C, -6.3 + i * 1.4, -5.75 + i * 1.4, 0.18, 0.3, 0.06, K.glow(lk, col, 2.2, off="#2a2e36"))
    # 조종간 둘
    for sx in (-1, 1):
        D.box((sx * 1.5, -3.0, 1.75), (0.9, 1.2, 0.7), K.dark())                  # 받침 (계기판에 묻힘)
        D.cone((sx * 1.5, -2.8, 2.0), 0.16, 0.14, 1.3, K.trim(), sides=12)
        D.cone((sx * 1.5, -2.8, 3.25), 0.3, 0.26, 0.55, K.dark(), sides=14)
        D.cone((sx * 1.5, -2.8, 3.78), 0.26, 0.0, 0.12, K.orange(), sides=14)
    D.build()
    # ---------------- 조종석 의자 (하나)
    Sb = Batch("spc_seat")
    Sb.cone((0, 0.5, -0.1), 0.9, 0.7, 0.3, K.trim(), sides=20)
    Sb.cone((0, 0.5, 0.1), 0.35, 0.35, 1.4, K.trim(), sides=16)
    cush = K.M("spc_cush", "#e9edf2", 0.55)
    Sb.box((0, 0.3, 1.75), (2.6, 2.4, 0.5), cush)                                # 방석 (윗면 z 2.0)
    Sb.box((0, 1.65, 3.05), (2.6, 0.55, 2.6), cush)                               # 등받이 (z 1.75..4.35)
    Sb.box((0, 1.95, 3.0), (2.4, 0.2, 2.2), K.orange())                           # 등받이 뒤 주황 판 (묻힘)
    for sx in (-1, 1):
        Sb.box((sx * 1.45, 0.4, 2.55), (0.35, 2.0, 0.3), K.orange())              # 팔걸이
        Sb.box((sx * 1.45, 1.1, 2.1), (0.3, 0.3, 0.7), K.trim())
    Sb.build()
    # ---------------- 창밖
    ld = (-0.75, 0.45, 0.4)
    K.star_dome(seed=3.0, nebula=1.3)
    if lk.get("earth"):
        K.earth((40.0, -900.0, -150.0), 420.0, ld)
    else:
        K.moon_body((-420, -900, 260), 40, light_dir=ld)
    if lk.get("rocks"):
        for k, (x, y, z, r) in enumerate(((-30, -90, 18, 6), (34, -120, 8, 9), (-12, -160, 30, 5), (60, -200, 40, 12),
                                          (-70, -240, 4, 10), (8, -70, -2, 3.5))):
            K.asteroid("spc_rock%d" % k, (x, y, z), r, seed=k + 3, rot=(k * 0.7, k * 0.3, k * 1.1))
    # ---------------- 조명
    if alarm:
        K.lights(lp, color=(1.0, 0.16, 0.12), radius=0.6)
        K.fill_lights([(0, -3.0, 4.0, 60), (0, 7, 7, 90)], color=(0.7, 0.4, 0.5), radius=3.0)
    else:
        K.lights([(0, -3.2, 3.6, 160.0)], color=(0.45, 0.95, 1.0), radius=1.5)              # 계기판 빛 (얼굴 아래 앞)
        K.lights([(0, 3.0, 10.6, 320.0)], color=(1.0, 0.95, 0.88), radius=1.5, shadow=True)
        K.fill_lights([(0, 8, 6, 260), (-5, 2, 8, 120), (5, 2, 8, 120), (0, -5, 9, 120), (0, -3.0, 6.5, 140)], color=(0.85, 0.9, 1.0), radius=3.0)
