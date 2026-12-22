"""jb_tower_in: 21편 시계탑 안 (engine_ext 2026-12, 전부 직접 모델링, 오리지널 디자인).

배치 (y 카메라 쪽 +, 바닥 z=0, 화면 왼쪽이 +x)
- 바닥 [-10..10, -10..10] 나무 널, 벽 안쪽 면 x=±10, y=±10, 천장 32 (위는 어둠).
- 문자판 뒷면: 원판 중심 (0,-9.9,22) 지름 9 (발광 불투명), 바늘 그림자 clock_hour/clock_min (안에서 보므로 거꾸로 돎).
- 톱니 (축 y 방향, 가운데 y=-8.5): gear_A (0,·,13) 피치 반지름 6 이빨 20 / gear_B (-5.67,·,6.02) 반지름 3 이빨 10 / gear_C (5.76,·,20.68) 반지름 3.6 이빨 12.
  세 톱니가 정확히 맞물리도록 B, C 자리를 약속 좌표에서 조금 옮김. A-C 맞물리는 자리 (3.6,·,17.8), A-B 맞물리는 자리 (-3.78,·,8.35).
- 발판 윗면 z=10: x -10..10, y -7.4..-5 (톱니 앞), |x|>7.1 인 곳은 뒤 벽까지. 굵은 난간 y=-5.2. 사다리 (8.5,-6) z 0..12 (그 앞 난간은 트임).
- 추 (-8,-4): 굵은 쇠 막대 (빈 물체 pendulum). high_step 키: C 톱니 앞 디딤대 윗면 z=13.2 (x 1.4..6.4, y -7.4..-5.7).
"""
import math
import random

import jb_kit as J
import sets as S
import tw_kit as K

GY = -8.5
A_C, A_R, A_N = (0.0, 13.0), 6.0, 20
B_A, B_R, B_N = math.atan2(-8.0, -6.5), 3.0, 10
C_A, C_R, C_N = math.atan2(8.0, 6.0), 3.6, 12


def build(rng, lk):
    rng = random.Random(2102)
    CEIL = 32.0
    lamp = J.jb(lk, "lamp")
    wallm = J.noise("jb_ti_wall", "#8f8274", "#83776a", scale=0.35, rough=0.93, bump=0.006)
    acc = [J.M("jb_ti_acc%d" % i, c, 0.93) for i, c in enumerate(("#9c8f80", "#7c7064", "#887c6e"))]
    trim = J.noise("jb_ti_trim", "#6a5f54", "#60564c", scale=0.6, rough=0.88)
    wood = J.noise("jb_ti_wood", "#8a5e38", "#7c5432", scale=1.2, rough=0.7, bump=0.01)
    wood2 = J.noise("jb_ti_wood2", "#9a6c42", "#8c603a", scale=1.2, rough=0.7, bump=0.01)
    dwood = J.noise("jb_ti_dwood", "#5e4028", "#523824", scale=1.2, rough=0.75)
    iron = J.M("jb_iron", "#3c4048", 0.45, spec=0.5)
    brass = J.M("jb_brass", "#d8a83c", 0.35, spec=0.6)
    # ---------------- 바닥 (폭 2 널)
    F = K.Batch("jb_ti_floor")
    J.H.plank_floor(F, -11.0, 11.0, -11.0, 11.0, [J.noise("jb_ti_pl%d" % i, a, b, scale=1.2, rough=0.6, bump=0.006) for i, (a, b) in
                    enumerate((("#7e5838", "#745034"), ("#865e3c", "#7a5636"), ("#765234", "#6c4a30")))], rng, w=2.0)
    F.build()
    # ---------------- 벽 (안쪽 면 ±10)
    for (nm, wx, ang, px, py) in (("back", True, 0, 0, -10), ("front", True, 180, 0, 10), ("left", False, -90, -10, 0), ("right", False, 90, 10, 0)):
        W = K.Batch("jb_ti_wall_" + nm)
        W.box((0, -0.5, CEIL / 2), (22.0 if wx else 19.96, 1.0, CEIL + 0.6), wallm)

        def sk(x, z, hw, hh, back=(nm == "back")):
            if back and math.hypot(max(0, abs(x) - hw), max(0, abs(z - 22) - hh)) < 5.2:
                return True
            return abs(z - 10) < hh + 0.7
        J.accent_stones(W, -8.8, 8.8, 1.6, 31.0, 0.0, acc, rng, 20, skip=sk)
        W.box((0, 0.1, 0.5), (19.9 if wx else 19.2, 0.5, 1.0 if wx else 0.9), trim)
        J.place(W, px, py, ang)
        n = {"back": (0, 1, 0), "front": (0, -1, 0), "left": (1, 0, 0), "right": (-1, 0, 0)}[nm]
        S.cutaway(W.build(), (px + n[0] * 0.1, py + n[1] * 0.1, 0.0), n)
    # ---------------- 문자판 뒷면
    D = K.Batch("jb_ti_dial")
    J.cyl(D, (0, -10.4, 22), (0, 1, 0), 4.2, 0.5, J.glow(J.jb(lk, "dial", "#ff9a50"), J.jb(lk, "dial_e", 1.5)), sides=64)   # 앞면 y=-9.9
    J.ring_y(D, 0, 22, 4.05, 4.62, -10.3, -9.6, trim, 64)
    dk = J.M("jb_ti_shadow", "#3a2a28", 0.9)
    for k in range(12):
        big = k % 3 == 0
        J.bar_y(D, 0, 22, 2.9 if big else 3.2, 3.78, 0.5 if big else 0.32, 30.0 * k, -10.0, -9.84, dk)
    D.build()
    m0 = J.clock_minutes(lk)
    eh, em = J.empty("clock_hour", (0, -9.9, 22)), J.empty("clock_min", (0, -9.9, 22))
    Hh = K.Batch("clock_hour_mesh")
    J.prism_y(Hh, [(-0.2, -0.7), (0.2, -0.7), (0.34, 1.7), (0.0, 2.5), (-0.34, 1.7)], 0.1, 0.18, dk)
    J.parent(Hh.build(), eh)
    Hm = K.Batch("clock_min_mesh")
    J.prism_y(Hm, [(-0.15, -0.9), (0.15, -0.9), (0.24, 2.9), (0.0, 3.7), (-0.24, 2.9)], 0.24, 0.32, dk)
    J.cyl(Hm, (0, 0.0, 0), (0, 1, 0), 0.42, 0.42, iron, sides=20)
    J.parent(Hm.build(), em)
    # ---------------- 톱니바퀴 3개
    start, stop = J.key_frame(lk, "gears_start"), J.key_frame(lk, "gears_stop")
    turning = bool(lk.get("gears_turn")) or start is not None or stop is not None
    psi0 = C_A                                                                      # A 의 이빨이 C 쪽을 향한 자세
    broken, fixed = bool(lk.get("gear_broken")), bool(lk.get("gear_fixed"))
    bronze = (J.M("jb_gear_a", "#b4833c", 0.42, spec=0.6), J.M("jb_gear_a2", "#8c6228", 0.45, spec=0.6), iron)
    steel = (J.M("jb_gear_b", "#7c8694", 0.4, spec=0.6), J.M("jb_gear_b2", "#5a6370", 0.45, spec=0.6), brass)
    copper = (J.M("jb_gear_c", "#b8653e", 0.42, spec=0.6), J.M("jb_gear_c2", "#8e4a2c", 0.45, spec=0.6), brass)
    bx, bz = A_C[0] + (A_R + B_R) * math.cos(B_A), A_C[1] + (A_R + B_R) * math.sin(B_A)
    cx, cz = A_C[0] + (A_R + C_R) * math.cos(C_A), A_C[1] + (A_R + C_R) * math.sin(C_A)
    pc = J.mesh_phase(psi0, A_N, C_N, C_A)
    # 맞물리는 자리(각 C_A + pi) 바로 옆 C 이빨 = 빠지는 이빨
    miss = int(round((C_A + math.pi - pc) / (2 * math.pi / C_N) + 0.5)) % C_N
    e_a = J.gear("gear_A", A_N, A_R, (A_C[0], GY, A_C[1]), psi0, 1.0, bronze, spokes=6)
    e_b = J.gear("gear_B", B_N, B_R, (bx, GY, bz), J.mesh_phase(psi0, A_N, B_N, B_A), 0.88, steel, spokes=4)
    e_c = J.gear("gear_C", C_N, C_R, (cx, GY, cz), pc, 0.88, copper, spokes=5,
                 skip=miss if (broken or fixed) else None, new_tooth=miss if fixed else None)
    om = math.radians(20.0)                                                         # A 는 1초에 20도

    def psi(f):
        """A 가 돈 각 (라디안). 시작은 0.6초에 걸쳐 빨라지고, 멈춤은 덜컥 + 떨림."""
        t = f / 24.0
        if stop is not None:
            ts = stop / 24.0
            return om * t if t <= ts else om * ts + math.radians(1.2) * math.exp(-(t - ts) * 5.0) * math.sin((t - ts) * 34.0)
        if start is not None:
            u = t - start / 24.0
            return 0.0 if u <= 0 else om * (u * u / 1.2 if u < 0.6 else u - 0.3)
        return om * t
    if turning:                                                                     # rotation_euler.y = -(각)
        def ticks(f):                                                               # 바늘 (안에서 보면 거꾸로)
            return m0 + psi(f) / om / 3.0
        J.key_rot_y(e_a, lambda f: -psi(f))
        J.key_rot_y(e_b, lambda f: psi(f) * A_N / B_N)
        J.key_rot_y(e_c, lambda f: psi(f) * A_N / C_N)
        J.key_rot_y(eh, lambda f: math.radians(ticks(f) * 0.5))
        J.key_rot_y(em, lambda f: math.radians(ticks(f) * 6.0))
    else:
        eh.rotation_euler[1], em.rotation_euler[1] = math.radians(m0 * 0.5), math.radians(m0 * 6.0)
    Ax = K.Batch("jb_ti_axles")                                                       # 톱니 받침대 (벽에서 나온 굵은 나무)
    for (x, z, r) in ((A_C[0], A_C[1], 0.9), (bx, bz, 0.55), (cx, cz, 0.6)):
        Ax.box((x, -9.7, z), (r * 2.6, 0.9, r * 2.6), dwood)
    Ax.build()
    f_off = J.key_frame(lk, "gear_dust_off")                                          # 먼지: 맞물리는 자리마다 빈 물체 하나에 붙임
    dm = [J.M("jb_dust%d" % i, c, 0.98, spec=0.05) for i, c in enumerate(("#a2978a", "#8e8478", "#b0a598"))]
    for (key, al) in (("gear_dust", C_A), ("gear_dust_ab", B_A)):
        if not lk.get(key):
            continue
        Du = K.SB("jb_ti_dust")
        for k in range(9):
            u = (k - 4) * 0.46
            J.ball(Du, (-math.sin(al) * u + rng.uniform(-0.18, 0.18), 0.42 + rng.uniform(0, 0.18), math.cos(al) * u + rng.uniform(-0.15, 0.15)),
                   rng.uniform(0.34, 0.52), 0.36, rng.uniform(0.28, 0.42), dm[k % 3], 16, 10)
        ed = J.empty(key, (A_C[0] + A_R * math.cos(al), GY, A_C[1] + A_R * math.sin(al)))
        obs = J.parent(Du.build(), ed)
        if f_off is not None:                                                         # F 부터 7프레임(0.3초) 동안 작아지며 사라짐
            for k in range(8):
                sc = max(0.001, 1.0 - J.smooth(k / 7.0))
                ed.scale = (sc, sc, sc)
                ed.keyframe_insert("scale", frame=f_off + k)
            for ob in obs:
                for (f, h) in ((max(0, f_off - 1), False), (f_off + 7, True)):
                    ob.hide_render = h
                    ob.keyframe_insert("hide_render", frame=f)
    # ---------------- 발판 z=10 (폭 1.425 널 14장, 앞뒤로 놓임)
    P = K.Batch("jb_ti_deck")
    pw = 19.96 / 14
    for k in range(14):
        c = -9.98 + pw * (k + 0.5)
        yb = -9.95 if abs(c) > 7.0 else -7.4
        yf = -6.35 if c > 7.0 else -4.96
        P.box((c, (yb + yf) / 2, 9.82), (pw, yf - yb, 0.36), (wood, wood2)[k % 2])
    P.box((-1.5, -5.5, 9.4), (16.9, 0.5, 0.6), dwood)                                    # 받침 들보
    P.box((8.5, -6.8, 9.4), (2.8, 0.5, 0.6), dwood)
    for xx in (-9.4, 6.4):
        P.box((xx, -5.5, 4.6), (0.6, 0.6, 9.2), dwood)                                   # 굵은 다리
    for xx in (-9.6, -5.6, -1.6, 2.4, 6.4):
        P.box((xx, -5.2, 11.2), (0.42, 0.36, 2.6), dwood)                                 # 난간 기둥
    P.box((-1.6, -5.2, 12.5), (16.6, 0.5, 0.34), wood)
    P.box((-1.6, -5.2, 11.35), (16.3, 0.24, 0.3), wood)
    if lk.get("high_step"):
        for i in range(3):
            P.box((1.4 + 5.0 * (i + 0.5) / 3, -6.55, 13.04), (5.0 / 3, 1.7, 0.32), (wood2, wood)[i % 2])
        for xx in (1.75, 6.05):
            for yy in (-7.15, -5.95):
                P.box((xx, yy, 11.45), (0.36, 0.36, 2.94), dwood)
        P.box((3.9, -5.95, 11.4), (4.3, 0.24, 0.34), dwood)
    P.build()
    # ---------------- 사다리 (8.5,-6)
    Ld = K.Batch("jb_ti_ladder")
    for sd in (-1, 1):
        Ld.box((8.5 + sd * 0.95, -6.06, 6.1), (0.34, 0.4, 12.2), dwood)
    for k in range(10):
        J.cyl(Ld, (7.6, -6.06, 0.95 + k * 1.0), (1, 0, 0), 0.17, 1.8, wood2, sides=14)
    Ld.build()
    # ---------------- 큰 추 (-8,-4)
    Pd = K.Batch("jb_ti_pend")
    J.cyl(Pd, (0, 0, 0.3), (0, 0, -1), 0.17, 13.0, iron, sides=14)
    J.cyl(Pd, (0, -0.35, -13.0), (0, 1, 0), 1.1, 0.7, brass, sides=40)
    J.cyl(Pd, (0, -0.45, -13.0), (0, 1, 0), 0.6, 0.9, bronze[1], sides=32)
    e = J.empty("pendulum", (-8.0, -4.0, 27.0))
    J.parent(Pd.build(), e)
    if turning:
        def sw(f):
            t = f / 24.0
            am = 1.0
            if start is not None:
                am = J.smooth((t - start / 24.0) / 1.5)
            elif stop is not None:
                am = 1.0 - J.smooth((t - stop / 24.0) / 1.2)
            return math.radians(3.0) * am * math.sin(2 * math.pi * t / 2.0)
        J.key_rot_y(e, sw)
    Bm = K.Batch("jb_ti_beams")                                                       # 위쪽 굵은 들보
    Bm.box((-8.0, 0, 27.6), (0.9, 19.9, 1.0), dwood)
    for yy in (-3.0, 5.0):
        Bm.box((0, yy, 29.2), (19.9, 1.1, 1.3), dwood)
    S.cutaway(Bm.build(), (0, 0, 27.0), (0, 0, -1))
    Cl = K.Batch("jb_ti_ceil")
    Cl.box((0, 0, CEIL + 0.5), (22, 22, 1.0), J.M("jb_ti_ceil", "#2a2220", 0.95))
    S.cutaway(Cl.build(), (0, 0, CEIL - 0.2), (0, 0, -1))
    # ---------------- 벽 등불 6개 (불투명)
    lp = []
    L = K.Batch("jb_ti_lamps")
    on = J.glow("#ffc970", 3.2) if lamp > 0 else J.M("jb_ti_lampoff", "#a08c6a", 0.5)
    for (x, y, z, nx, ny) in ((-9.98, 3.0, 6.5, 1, 0), (9.98, 3.0, 6.5, -1, 0), (-9.98, -6.6, 16.0, 1, 0), (9.98, -6.6, 14.6, -1, 0),
                              (-5.2, 9.98, 7.0, 0, -1), (5.2, 9.98, 7.0, 0, -1)):
        L.box((x + nx * 0.4, y + ny * 0.4, z + 1.05), (1.0 if nx else 0.3, 1.0 if ny else 0.3, 0.3), iron)
        qx, qy = x + nx * 0.85, y + ny * 0.85
        L.cone((qx, qy, z + 0.68), 0.56, 0.14, 0.44, iron, sides=20)
        L.cone((qx, qy, z - 0.3), 0.38, 0.46, 1.02, on, sides=20)
        L.cone((qx, qy, z - 0.52), 0.32, 0.5, 0.26, iron, sides=20)
        if lamp > 0:
            lp.append((qx + nx * 1.1, qy + ny * 1.1, z, 330.0 * lamp))
    L.build()
    # 구석 나무 상자
    Cr = K.Batch("jb_ti_crates")
    for (x, y, s, yaw) in ((-7.9, 7.6, 2.2, 8), (-5.1, 8.4, 1.6, -12), (8.0, 7.8, 2.0, -6)):
        Cr.box((x, y, s / 2), (s, s, s), wood, yaw)
        for zz in (0.17, s - 0.09):
            Cr.box((x, y, zz), (s + 0.18, s + 0.18, 0.3), dwood, yaw)
    Cr.build()
    # ---------------- 빛
    for q in lp:
        J.light(q[:3], "#ffb765", q[3], 0.6)
    be, bc = J.jb(lk, "beam_e", 1.0), J.jb(lk, "beam", "#ff8a48")
    J.light((0, -5.5, 20.0), bc, 700.0 * be, 2.0)
    J.light((0, -1.0, 24.0), bc, 500.0 * be, 2.0)
    fc, fe = J.jb(lk, "fillc", "#c08a90"), J.jb(lk, "fill", 0.6)
    J.area((0, 8.8, 9.0), fc, 950.0 * fe, size=12.0, rot=(math.radians(90), 0.0, math.radians(180)))
    J.area((0, 8.8, 20.0), fc, 700.0 * fe, size=12.0, rot=(math.radians(90), 0.0, math.radians(180)))
