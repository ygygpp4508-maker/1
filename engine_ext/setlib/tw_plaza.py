"""tw_plaza: 19편 탑 앞 광장 (engine_ext 2026-12, 전부 직접 모델링, 오리지널 디자인).

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 둥근 돌바닥 광장 (중심 0,0 반지름 22, 윗면 0). 쓰는 바닥 [-18..18, -16..16]. 바닥 무늬는 큰 고리 얼룩 (가는 줄눈 없음).
- 하늘로 끝없이 솟은 원통 탑: 중심 (0, -36) 반지름 20 (앞면 y=-16), 높이 380 (위는 구름 덩어리와 안개에 잠김).
- 탑 아래 아치 문: 문 중심 (0, -14), 통로 폭 8, 높이 10 (기둥 6 + 반원). 문짝 두 장 (경첩 x=±4, y=-14).
  룩 키 gate_open 이면 문짝이 안쪽(-y)으로 80도 열림 (안은 어두운 탑 속 + 횃불 두 개). 오브젝트 tw_gate_L / tw_gate_R (z 축 회전으로 직접 움직여도 됨).
- 문 양옆 길드 깃발 2장, 문 위 처마돌.
- 노점 천막 3개: (-15, 9) (15, 9) (15, -3) (지붕 줄무늬는 넓은 띠). 게시판 (-14, -7) "탑 도전자 모집".
- 레온 서는 자리 (-5, 2), 시우 (3, 6). 구경꾼 줄 x=±10 (노점·게시판은 그 바깥).
- 광장 둘레 가로등 6개 (반지름 19), 그 밖 풀밭·나무·집 (x ±26 바깥), 멀리 언덕.
룩: tw_plaza (기본) / tw_victory (결말 새벽). 키: gate_open.
"""
import math
import random

import bpy

import tw_kit as K
from sets import plane


def _gate_leaf(name, hinge_x, side, mats, open_deg):
    """아치 모양 문짝 한 장 (두께 0.5). side=+1 이면 오른쪽 문짝 (경첩 x=+4, 문짝은 -x 로 뻗음)."""
    wood, iron = mats
    B = K.Batch(name)
    W = 3.96
    # 문짝 몸 (경첩 기준 지역 좌표: x 는 경첩에서 가운데 쪽으로 -side, z 위)
    prof = [(0.0, 0.0), (W, 0.0), (W, 9.96)]
    for k in range(1, 12):                      # 가운데 꼭대기 (W, 9.96) 에서 경첩 쪽 (0, 6) 으로 원호
        a = math.pi / 2 * (1 - k / 12)          # 원 중심 (W, 6) 반지름 ~3.96
        prof.append((W - 3.96 * math.cos(a), 6.0 + 3.96 * math.sin(a)))
    prof.append((0.0, 6.0))
    vs, fs = B.parts.setdefault(wood, ([], []))
    n = len(prof)
    for (u, z) in prof:
        vs.append((-side * u, -0.25, z))
    for (u, z) in prof:
        vs.append((-side * u, 0.25, z))
    fa = tuple(range(n))
    fb = tuple(n + i for i in range(n))
    fs.append(fa if side < 0 else tuple(reversed(fa)))
    fs.append(tuple(reversed(fb)) if side < 0 else fb)
    for i in range(n):
        j = (i + 1) % n
        f = (i, j, n + j, n + i)
        fs.append(f if side > 0 else tuple(reversed(f)))
    # 쇠 띠 2줄 (문짝 앞뒤 면에서 0.06 밖, 굵게) + 큰 둥근 징
    for zz in (2.0, 5.0):
        for sy in (-1, 1):
            B.box((-side * 1.98, sy * 0.31, zz), (3.6, 0.12, 0.42), iron)
            for u in (0.6, 1.98, 3.36):
                K.ball(B, (-side * u, sy * 0.4, zz), 0.16, 0.12, 0.16, iron, 10, 6)
    for sy in (-1, 1):                          # 고리 손잡이 (가운데 가까이)
        K.cyl(B, (-side * 3.3, sy * 0.33, 3.6), (0, sy, 0), 0.12, 0.2, iron, sides=8)
        K.ball(B, (-side * 3.3, sy * 0.52, 3.2), 0.35, 0.1, 0.35, iron, 12, 6)
    obs = B.build()
    piv = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(piv)
    for o in obs:
        o.parent = piv
    piv.location = (hinge_x, -14.0, 0.0)
    piv.rotation_euler = (0.0, 0.0, math.radians(side * open_deg))
    return piv


def _tent(B, rng, x, y, yaw_face, cols, wood, cloth_c):
    """노점 천막: 기둥 4개, 판매대, 넓은 줄무늬 박공 지붕 (두꺼운 판), 물건 (큰 상자·통·과일 덩어리).
    yaw_face: 판매대가 바라보는 쪽 (+1 = +x, -1 = -x)."""
    f = yaw_face
    for dx in (-1.6, 1.6):
        for dy in (-1.8, 1.8):
            B.box((x + dx, y + dy, 1.75), (0.28, 0.28, 3.6), wood)
    B.box((x + f * 1.1, y, 0.55), (1.0, 3.7, 1.1), wood)                       # 판매대 (기둥과 교차)
    B.box((x + f * 1.1, y, 1.16), (1.16, 4.1, 0.14), K.M("tw_counter_top", "#8a6a48", 0.7))
    # 지붕: 가운데 용마루 y 방향, 양쪽으로 기운 두꺼운 판 (띠 4개씩, 띠끼리 맞닿기만)
    for sx in (-1, 1):
        for k in range(4):
            yy = y - 2.1 + 0.525 + k * 1.05
            m = cloth_c[k % 2]
            vs, fs = B.parts.setdefault(m, ([], []))
            o = len(vs)
            # 기운 판: 안쪽 끝 (x, 4.7) 바깥 끝 (x + sx*2.3, 3.4), 두께 0.12
            for (u, z) in ((0.0, 4.72), (2.3, 3.38)):
                for t in (0.0, -0.12):
                    for dy in (-0.525, 0.525):
                        vs.append((x + sx * u, yy + dy, z + t))
            # 꼭짓점: 0 (u0,t0,-) 1 (u0,t0,+) 2 (u0,t1,-) 3 (u0,t1,+) 4 (u1,t0,-) 5 (u1,t0,+) 6 (u1,t1,-) 7 (u1,t1,+)
            quads = ((0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5), (0, 2, 3, 1), (4, 5, 7, 6))
            for q in quads:
                fs.append(tuple(o + i for i in (q if sx > 0 else tuple(reversed(q)))))
    K.cyl(B, (x, y - 2.2, 4.78), (0, 1, 0), 0.14, 4.4, wood, sides=8)            # 용마루 대
    # 물건
    for k in range(3):
        yy = y - 1.2 + k * 1.2
        B.box((x + f * 1.1, yy, 1.55), (0.8, 0.8, 0.64), K.M("tw_crate", "#a07448", 0.75), yaw=rng.uniform(-12, 12))
        K.ball(B, (x + f * 1.1 + 0.05 * k, yy + 0.05, 2.07), 0.3, 0.3, 0.26, K.M("tw_fruit%d" % k, cols[k], 0.5), 12, 7)
    K.cyl(B, (x - f * 1.0, y + 1.0, -0.05), (0, 0, 1), 0.5, 1.2, K.M("tw_barrel", "#7a5434", 0.7), sides=14)
    K.cyl(B, (x - f * 1.0, y + 1.0, 0.25), (0, 0, 1), 0.56, 0.16, K.M("tw_iron", "#3a3a40", 0.45), sides=14)
    K.cyl(B, (x - f * 1.0, y + 1.0, 0.85), (0, 0, 1), 0.56, 0.16, K.M("tw_iron", "#3a3a40", 0.45), sides=14)


def _house(B, x, y, w, d, h, wall, beam, roof, face):
    """작은 집 (오리지널): 흰 벽 + 굵은 나무 기둥·띠 (벽에서 0.08 밖) + 우진각 지붕 + 문·창 (판, 벽에서 0.08 밖)."""
    B.box((x, y, h / 2 - 0.1), (w, d, h + 0.2), wall)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((x + sx * (w / 2 - 0.1), y + sy * (d / 2 - 0.1), h / 2 - 0.15), (0.5, 0.5, h + 0.1), beam)   # 윗면 h-0.1 (벽 윗면과 다름)
    B.box((x, y, h * 0.55), (w + 0.16, d + 0.16, 0.36), beam)
    K.hip_roof(B, x, y, h - 0.05, w + 1.6, d + 1.6, 2.8, roof, top_w=w * 0.5, top_d=0.6, lift=0.4)
    fy = y + face * (d / 2 + 0.08)
    B.box((x - w * 0.18, fy, 1.2), (1.3, 0.2, 2.4), beam)                     # 문
    B.box((x + w * 0.22, fy, h * 0.78), (1.2, 0.2, 1.0), K.M("tw_win", "#3a4a5a", 0.3))


def build(rng, lk):
    rng = random.Random(1901)
    open_gate = bool(lk.get("gate_open"))
    # ---------------- 바닥
    stone = K.ground_mat("tw_plaza_stone", "#b4a894", "#a89c88", scale=0.16, rough=0.86, streak=1.0,
                         zones=(("r_lt", 0.0, 0.0, 16.0, 16.8, ("#a89c8a", "#9c907e")),
                                ("r_lt", 0.0, 0.0, 13.2, 14.0, ("#b4a894", "#a89c88")),
                                ("r_lt", 0.0, 0.0, 4.2, 4.8, ("#b0a08a", "#a49480")),
                                ("r_lt", 0.0, 0.0, 3.0, 3.5, ("#bcb09c", "#b0a490"))))
    B = K.Batch("twp")
    K.disc(B, 0.0, 0.0, 0.0, 22.0, stone, h=0.6, sides=96)
    plane("twp_grass", -700.0, -700.0, 700.0, 700.0, -0.18,
          K.ground_mat("tw_plaza_grass", "#6aa64a", "#5e9842", scale=0.05, rough=0.95, streak=1.6))
    # 광장 테두리 돌 (윗면 0.25, 바닥 원판 밖으로)
    curb = K.noise("tw_curb", "#9a9284", "#8e8678", scale=1.2)
    for k in range(48):
        a0 = 2 * math.pi * k / 48 + 0.004
        a1 = 2 * math.pi * (k + 1) / 48 - 0.004
        if -math.pi / 2 - 0.5 < math.atan2(math.sin(a0), math.cos(a0)) < -math.pi / 2 + 0.5:
            continue                                     # 탑 쪽은 테두리 없음
        K.ring_wall(B, 22.0, 22.9, -0.3, 0.25, curb, a0, a1, sides=96)
    # ---------------- 탑 (중심 0,-36 반지름 20): 둥근 벽 (문 쪽 틈) + 띠 + 창
    tw_st = K.noise("tw_tower_st", "#a89a86", "#9c8e7a", scale=0.35, rough=0.88, bump=0.03)
    tw_band = K.noise("tw_tower_band", "#8e8678", "#847c6e", scale=0.8, rough=0.85)
    T = K.Batch("twp_tower")
    gap = math.radians(14.0)
    for (z0, z1) in ((-1.0, 380.0),):
        vs, fs = T.parts.setdefault(tw_st, ([], []))
        o = len(vs)
        K.ring_wall(T, 19.0, 20.0, z0, z1, tw_st, math.pi / 2 + gap, math.pi / 2 - gap + 2 * math.pi, sides=96)
        for i in range(o, len(vs)):
            vx, vy, vz = vs[i]
            vs[i] = (vx, vy - 36.0, vz)
    # 문 위 탑 벽 (틈 위를 막음, z 14 부터)
    vs, fs = T.parts.setdefault(tw_st, ([], []))
    o = len(vs)
    K.ring_wall(T, 19.0, 20.0, 14.0, 379.6, tw_st, math.pi / 2 - gap, math.pi / 2 + gap, sides=96)   # 틈과 딱 맞물림 (겹침 없음)
    for i in range(o, len(vs)):
        vx, vy, vz = vs[i]
        vs[i] = (vx, vy - 36.0, vz)
    for zb in (16.5, 44.0, 78.0, 120.0, 170.0, 230.0):
        vs, fs = T.parts.setdefault(tw_band, ([], []))
        o = len(vs)
        K.ring_wall(T, 19.5, 20.7, zb, zb + 1.8, tw_band, 0.0, 2 * math.pi, sides=96)
        for i in range(o, len(vs)):
            vx, vy, vz = vs[i]
            vs[i] = (vx, vy - 36.0, vz)
    T.cone((0.0, -36.0, 378.8), 19.5, 19.5, 1.0, tw_band, sides=64)       # 꼭대기 뚜껑 (구름 속, 벽 윗면 380 보다 아래)
    win_f = K.noise("tw_win_frame", "#8a8274", "#7e7668", scale=1.0)
    win_d = K.M("tw_win_dark", "#1a1c24", 0.4)
    for (ang, zz) in ((60, 26), (120, 26), (75, 58), (105, 58), (40, 60), (140, 60), (90, 96), (60, 100), (120, 100),
                      (80, 140), (100, 140), (50, 150), (130, 150)):
        a = math.radians(ang)
        c, s = math.cos(a), math.sin(a)
        yaw = ang - 90.0
        def at(r, t=0.0):
            return (r * c - t * s, -36.0 + r * s + t * c)
        for t in (-1.1, 1.1):                                   # 옆틀
            px, py = at(20.3, t)
            T.box((px, py, zz), (0.5, 1.4, 4.6), win_f, yaw=yaw + 90)
        for dz in (-2.1, 2.3):                                  # 위·아래틀
            px, py = at(20.3)
            T.box((px, py, zz + dz), (2.7, 1.4, 0.5 if dz < 0 else 0.6), win_f, yaw=yaw)
        px, py = at(20.15)
        T.box((px, py, zz + 0.1), (1.8, 1.0, 3.8), win_d, yaw=yaw)  # 안쪽 어둠 (틀보다 0.15 안)
        K.cyl(T, (at(20.3)[0], at(20.3)[1], zz + 2.55), (0, 0, 1), 1.35, 0.9, win_f, sides=10, r1=0.2)
    # ---------------- 문간 (아치 + 기둥 + 처마)
    port = K.noise("tw_portal", "#9a8e7c", "#8e8270", scale=0.9, rough=0.85)
    port_d = K.noise("tw_portal_d", "#8a8274", "#807868", scale=0.9, rough=0.85)
    for sd in (-1, 1):
        T.box((sd * 5.975, -14.3, 7.0), (3.65, 7.7, 14.4), port)          # 기둥 (x 4.15..7.8, y -18.15..-10.45, 아치 기둥보다 0.15 바깥)
        T.box((sd * 6.0, -10.3, 0.6), (4.4, 0.9, 1.6), port_d)          # 주춧돌 (기둥 앞면에서 0.15 밖)
    K.arch(T, 0.0, -14.4, 8.0, 6.0, 1.6, port_d, depth=7.4, sides=14)   # 앞 -10.7 뒤 -18.1
    T.box((0.0, -14.45, 13.1), (8.2, 7.2, 6.0), port)                   # 아치 위 채움 (아치 돌과 교차, 앞면 y -10.85: 아치 돌이 0.2 앞)
    T.box((0.0, -14.1, 16.6), (17.0, 8.6, 1.1), port_d)                # 처마돌
    T.box((0.0, -14.1, 17.5), (13.0, 7.0, 0.9), port)
    # 아치 이맛돌 (가운데 꼭대기, 앞으로 0.3 나옴)
    T.box((0.0, -10.5, 11.0), (1.4, 0.6, 2.0), port_d)                  # 뒤는 아치 돌 속
    # 탑 속 (문틈 안): 바닥 원판이 이어짐, 안쪽 어두운 벽 + 계단 실루엣 + 횃불 두 개
    inner = K.M("tw_tower_inner", "#3a342e", 0.9)
    T.box((0.0, -26.0, 8.0), (16.0, 1.0, 16.0), inner)
    T.box((0.0, -25.0, -0.3), (16.0, 10.0, 0.52), K.M("tw_tower_infl", "#5a5048", 0.9))      # 탑 속 바닥 (윗면 -0.04)
    T.box((0.0, -21.05, 14.6), (15.8, 8.9, 1.0), inner)                 # 안 천장 (문 위 높이, 탑 벽 안쪽)
    for k in range(6):
        T.box((3.0 + k * 1.0, -24.0, 0.4 + k * 0.8), (1.0, 3.0, 0.8 + k * 1.6), K.M("tw_inner_step", "#4a433c", 0.9))
    lp = []
    for sd in (-1, 1):
        K.wall_torch(T, sd * 6.0, -25.5, 4.5, 0, 1, dict(torch="#ffa040"), lp)
    # 길드 깃발 (기둥 앞, 오리지널 문양: 푸른 바탕에 금빛 탑과 별)
    gold = K.M("tw_gold", "#d8a83a", 0.35)
    blue = K.M("tw_flag_blue", "#24448a", 0.8)
    for sd in (-1, 1):
        x = sd * 5.9
        T.box((x, -10.0, 12.2), (3.0, 0.3, 0.3), K.M("tw_iron", "#3a3a40", 0.45))   # 깃대 (기둥 앞면에서 0.3 밖)
        T.box((x, -10.1, 8.4), (2.4, 0.16, 7.2), blue)
        K.cyl(T, (x, -10.1, 9.6), (0, 1, 0), 0.95, 0.24, gold, sides=24)     # 금빛 해 문양 (깃발 앞면에서 0.06 밖)
        K.cyl(T, (x, -10.05, 9.6), (0, 1, 0), 0.5, 0.25, blue, sides=20)
        T.box((x, -10.0, 6.9), (0.9, 0.12, 1.6), gold)                   # 아래 금빛 탑 기둥 무늬 (깃발 앞면에서 0.04 밖)
    T.build()
    # 문짝
    wood = K.noise("tw_gate_wood", "#6a4a30", "#5e422a", scale=1.4, rough=0.75, bump=0.02)
    iron = K.M("tw_iron", "#3a3a40", 0.45)
    _gate_leaf("tw_gate_R", 4.0, 1, (wood, iron), 80.0 if open_gate else 0.0)
    _gate_leaf("tw_gate_L", -4.0, -1, (wood, iron), 80.0 if open_gate else 0.0)
    # ---------------- 노점·게시판·가로등
    wood2 = K.noise("tw_wood", "#8a6644", "#7c5a3a", scale=2.0, rough=0.75, bump=0.02)
    fruit = ("#d8402e", "#f0a030", "#7ab83a")
    for (x, y, f, cc) in ((-15.0, 9.0, 1, ("#c83a3a", "#f2e6cc")), (15.0, 9.0, -1, ("#2e7ab8", "#f2e6cc")),
                          (15.0, -3.0, -1, ("#d8a030", "#f2e6cc"))):
        _tent(B, rng, x, y, f, fruit, wood2, [K.M("tw_cloth_%s" % c.strip("#"), c, 0.85) for c in cc])
    # 게시판 (-14, -7), 판은 +x 쪽(광장 가운데)을 보도록 기울지 않게 yaw 60
    bx, by, yaw = -14.0, -7.0, 60.0
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    def loc(u, v, z):          # u: 판 가로 방향, v: 판 앞쪽(+면) 방향
        return (bx + u * ca - v * sa, by + u * sa + v * ca, z)
    for u in (-1.6, 1.6):
        B.box(loc(u, 0, 1.9), (0.32, 0.32, 3.9), wood2, yaw=yaw)
    B.box(loc(0, 0, 2.5), (3.0, 0.2, 2.0), K.M("tw_board", "#a07850", 0.8), yaw=yaw)
    B.box(loc(0, 0, 4.0), (3.9, 1.2, 0.2), K.M("tw_board_roof", "#5a3a28", 0.8), yaw=yaw)
    B.box(loc(0, 0.25, 3.72), (3.2, 0.12, 0.5), K.M("tw_board_head", "#3a2a20", 0.7), yaw=yaw)
    paper = [K.M("tw_paper%d" % i, c, 0.9, spec=0.1) for i, c in enumerate(("#f2ead6", "#e8dcc0", "#f6f0e2"))]
    for k, (u, z, w, h) in enumerate(((-0.8, 2.75, 1.0, 1.2), (0.55, 2.9, 1.1, 0.9), (0.4, 1.95, 0.9, 0.7), (-0.75, 1.85, 0.8, 0.6))):
        B.box(loc(u, 0.15 + 0.04 * (k % 2), z), (w, 0.06, h), paper[k % 3], yaw=yaw)
    lamp_m = K.M("tw_lamp_post", "#2e3036", 0.45)
    for k in range(6):
        a = math.radians(-60 + k * 48) if k < 4 else math.radians(130 + (k - 4) * 50)
        x, y = math.cos(a) * 19.2, math.sin(a) * 19.2
        if y < -12:
            continue
        K.cyl(B, (x, y, -0.1), (0, 0, 1), 0.36, 0.7, lamp_m, sides=10)
        K.cyl(B, (x, y, 0.5), (0, 0, 1), 0.15, 5.0, lamp_m, sides=8)
        B.box((x, y, 5.9), (0.9, 0.9, 1.0), K.glow("#ffe6a8", 1.2 if not lk.get("night") else 4.0))
        B.cone((x, y, 6.35), 0.75, 0.1, 0.6, lamp_m, sides=4, rot=math.pi / 4)
        B.box((x, y, 5.34), (1.0, 1.0, 0.16), lamp_m)
    B.build()
    K.text("탑 도전자 모집", loc(0, 0.34, 3.72), 0.34, "#f2e2b8", emit=0.0, yaw=yaw)
    # ---------------- 바깥: 나무·집·언덕
    SB = K.SB("twp_out")
    bark = K.M("tw_bark", "#5a4230", 0.9)
    leaf = [K.M("tw_leaf%d" % i, c, 0.85) for i, c in enumerate(("#4e8e3e", "#5a9a44", "#447e36"))]
    for (x, y, s) in ((-25.0, 4.0, 1.0), (-27.0, -6.0, 1.2), (25.0, 2.0, 1.1), (27.0, -8.0, 1.0), (-22.0, 16.0, 0.9),
                      (23.0, 15.0, 1.0)):
        K.cyl(SB, (x, y, -0.3), (0, 0, 1), 0.5 * s, 5.0 * s, bark, sides=10, r1=0.35 * s)
        for k in range(5):
            a = rng.uniform(0, 6.28)
            q = rng.uniform(0.8, 1.15)
            K.ball(SB, (x + math.cos(a) * (0.6 + 0.4 * k) * s, y + math.sin(a) * (0.6 + 0.4 * k) * s, (5.0 + 0.4 * k) * s),
                   2.1 * s * q, 2.0 * s * q, 1.8 * s * q, leaf[k % 3], 14, 8)
    H = K.Batch("twp_houses")
    wall = K.noise("tw_house_wall", "#efe4cc", "#e6dac0", scale=1.0, rough=0.85, bump=0.01)
    beam = K.M("tw_house_beam", "#5a3e2a", 0.75)
    roofs = [K.M("tw_roof%d" % i, c, 0.7) for i, c in enumerate(("#b04a32", "#3a6a9a", "#5a7a3a", "#8a4a7a"))]
    for k, (x, y, w, d, h, f) in enumerate(((-34.0, 8.0, 7.0, 6.0, 6.0, 1), (-35.0, -6.0, 8.0, 7.0, 7.0, 1),
                                            (34.0, 9.0, 8.0, 6.0, 6.5, 1), (35.0, -5.0, 7.0, 7.0, 7.5, 1),
                                            (-30.0, 24.0, 7.0, 6.0, 6.0, 1), (31.0, 25.0, 8.0, 6.0, 6.5, 1),
                                            (-44.0, 0.0, 9.0, 7.0, 8.0, 1), (45.0, 2.0, 9.0, 7.0, 8.0, 1))):
        _house(H, x, y, w, d, h, wall, beam, roofs[k % 4], f)
    H.build()
    hill = K.M("tw_hill", "#5e9a50", 0.95)
    for k in range(9):
        x = -240.0 + k * 60.0
        K.lump(SB, (x, -200.0 - (k % 2) * 40, -10.0), 55.0, 35.0, 30.0 + (k % 3) * 10, hill, rng, 14, 8, 0.1)
    for k in range(8):
        a = rng.uniform(0, 6.28)
        K.lump(SB, (math.cos(a) * 140, 160 + math.sin(a) * 40, -8.0), 40.0, 30.0, 18.0, hill, rng, 14, 8, 0.1)
    SB.build()
    # 탑 위쪽 구름 띠 (불투명 큰 덩어리, 탑을 감쌈)
    C = K.SB("twp_cloud")
    cm = [K.M("tw_cloud0", "#f4f6fa", 0.9, spec=0.05), K.M("tw_cloud1", "#e4eaf2", 0.9, spec=0.05)]
    for k in range(22):
        a = 2 * math.pi * k / 22 + rng.uniform(-0.1, 0.1)
        r = rng.uniform(24.0, 34.0)
        K.cloud_puff(C, math.cos(a) * r, -36.0 + math.sin(a) * r, rng.uniform(150.0, 175.0), rng.uniform(7.0, 10.0), cm, rng)
    for k in range(14):
        a = 2 * math.pi * k / 14 + 0.2
        r = rng.uniform(26.0, 36.0)
        K.cloud_puff(C, math.cos(a) * r, -36.0 + math.sin(a) * r, rng.uniform(250.0, 280.0), rng.uniform(9.0, 12.0), cm, rng)
    C.build(shadows=False)
    if lp:
        K.lights([p[:3] + (60.0,) for p in lp], (1.0, 0.62, 0.3), radius=0.3)
        K.light((0.0, -18.0, 6.0), "#ffb070", 120.0, 1.0)
