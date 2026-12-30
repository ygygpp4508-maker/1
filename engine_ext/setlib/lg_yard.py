# -*- coding: utf-8 -*-
"""lg_yard: 새싹 길드 앞마당 (43편 세트A, 전부 직접 모델링).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 길드 집: 뒤 가운데 앞벽 y -8 (폭 8.2, 깊이 6.5, 지붕 꼭대기 11.3). 문 가운데 (0,-8) 폭 3, 높이 5.4. 간판 "새싹 길드" 는 문 위 z 7.
- 떡잎 깃발: 화면 왼쪽 깃대 (7.1,-5.6), 깃발 가운데 (5.5,-5.6). 벽보 "레벨 1만 모집": 화면 오른쪽 (-5.75,-5.1).
- 건초 더미: 화면 왼쪽 뒤 (9.6,-6.5) 와 화면 오른쪽 (-10.6,-3). 울타리 x ±11.5, 앞쪽 y 20 에 폭 7 의 드나드는 틈.
- 앞 무대 [-8..8, -4..16] 비움. 반대쪽(+y)은 구불구불한 길, 언덕, 먼 마을, 하늘.
룩 lg = day dusk fest (fest 에서만 등불과 등불 기둥이 보임)
"""
import math

import lg_kita as L

A, F, K, W, YG, P, SB = L.A, L.F, L.K, L.W, L.YG, L.P, L.SB
HW, YF, YB, HZ, PK_ = 4.1, -8.0, -14.5, 6.3, 10.9     # 반폭, 앞벽, 뒤벽, 벽 높이, 용마루
TILT = 0.028                                          # 낡아서 살짝 기운 집


def lean(obs):
    for o in obs:
        for v in o.data.vertices:
            v.co.x += TILT * max(0.0, v.co.z)


def build(rng, lk):
    k = lk.get("lg", "day")
    K.grid_mesh("lg_g", K.steps((-330, -48, 9), (-48, 48, 1.5), (48, 330, 9)), K.steps((-330, -56, 9), (-56, 60, 1.5), (60, 330, 9)), L.height, L.ground_mat())
    house(k, rng)
    flag(k)
    poster()
    clutter(rng)
    plants(k, rng)
    far(k, rng)
    if k == "fest":
        fest(rng)
    light(k)


# ------------------------------------------------------------------ 길드 집
def house(k, rng):
    wall = L.plank_mat("lg_wall", "x", ("#d9b482", "#c9a070"), "#a57c52", 1.02)
    side = L.plank_mat("lg_walls", "y", ("#cba574", "#ba9262"), "#97704a", 1.02)
    beam, beam2 = P("#9a6d46", 0.85, 0.1), P("#835a38", 0.85, 0.1)
    B = SB("lg_house")
    g = [(-HW, -0.5), (HW, -0.5), (HW, HZ), (0.0, PK_), (-HW, HZ)]
    A.shape(B, (0, YF - 0.3, 0), [(-a, b) for a, b in g], 0.3, wall, "y+", 0.02)
    W.plate(B, (0, YB + 0.3, HZ / 2 - 0.2), 2 * HW, HZ + 0.6, 0.3, side, 0.05, 0.02, "y-")
    for s in (-1, 1):
        W.plate(B, (s * (HW - 0.3), (YF + YB) / 2, HZ / 2 - 0.2), YF - YB - 0.05, HZ + 0.6, 0.3, side, 0.05, 0.02, "x+" if s > 0 else "x-")
    W.plate(B, (0, (YF + YB) / 2, -0.4), 2 * HW + 0.7, YF - YB + 0.7, 0.85, P("#a9a59c", 0.95, 0.05), 0.2, 0.1)      # 돌 받침
    # 기둥과 들보
    for s in (-1, 1):
        W.plate(B, (s * (HW - 0.18), YF - 0.05, HZ / 2 + 0.1), 0.62, HZ + 0.5, 0.34, beam, 0.1, 0.06, "y+")
    W.plate(B, (0, YF - 0.05, HZ - 0.05), 2 * HW + 0.5, 0.55, 0.42, beam, 0.1, 0.06, "y+")
    obs = W.done(B, 35)
    # 지붕: 겹겹이 두툼한 연두 널 (빛바랜 색 셋, 한 장은 덧댄 널)
    B = SB("lg_roof")
    cols = [P(c, 0.9, 0.08) for c in ("#86b04a", "#779f42", "#93bb55")]
    slope = math.hypot(HW, PK_ - HZ)
    ux, uz = HW / slope, -(PK_ - HZ) / slope                                              # 용마루에서 처마 쪽
    nx, nz = -uz, ux
    ROWS, Lr = 7, slope + 1.35
    y0, y1 = YB - 0.7, YF + 1.35
    for s in (-1, 1):
        for i in range(ROWS):
            a, b = Lr * i / ROWS - 0.1, Lr * (i + 1) / ROWS + 0.22
            j = 0.0
            yy, n = y0 + rng.uniform(-0.15, 0.1), 0
            while yy < y1 - 0.4:
                w = rng.uniform(1.25, 1.9)
                ye = min(y1 + rng.uniform(-0.06, 0.12), yy + w) if yy + w < y1 - 0.5 else y1 + rng.uniform(-0.08, 0.12)
                h0 = 0.12 + 0.02 * (n % 2)
                q = []
                bb = b + rng.uniform(-0.08, 0.08)
                for v, d0, d1 in ((yy + 0.03, 0.0, 0.0), (ye - 0.03, 0.0, 0.0)):
                    pts = [(a, h0 - 0.1), (bb, h0 + 0.24), (bb + 0.03, h0 + 0.4), (bb - 0.05, h0 + 0.5), (a, h0 + 0.16)]
                    q.append([(s * (u * ux + t * nx), v, PK_ + u * uz + t * nz) for u, t in pts])
                m = cols[(i * 2 + n) % 3]
                if s > 0 and i == 3 and n == 5:
                    m = P(L.CREAM2, 0.9, 0.08)
                L.loft(B, q if s > 0 else q[::-1], m)
                yy, n = ye, n + 1
        W.plate(B, (s * (HW * 0.5 + 0.0), YF - 3.4, PK_ - (PK_ - HZ) * 0.5 - 0.06), 0.1, 0.1, 0.05, beam2, 0.03, 0.01)
        # 박공 널 (앞뒤)
        for yy in (YF + 1.12, YB - 0.62):
            q = []
            for u in (-0.02, Lr + 0.12):
                q.append([(s * (u * ux + t * nx), yy + d, PK_ + u * uz + t * nz) for d, t in ((0.0, -0.34), (0.3, -0.34), (0.3, 0.1), (0.0, 0.1))])
            L.loft(B, q if s > 0 else q[::-1], beam)
    # 지붕 밑판 (틈으로 하늘이 보이지 않게)
    for s in (-1, 1):
        q = [[(s * (u * ux + t * nx), yy, PK_ + u * uz + t * nz) for u, t in ((0.0, -0.12), (Lr, -0.12), (Lr, 0.06), (0.0, 0.06))] for yy in (y0 + 0.2, y1 - 0.2)]
        L.loft(B, q if s > 0 else q[::-1], beam2)
    L.capsule(B, (0, y0 - 0.1, PK_ + 0.52), (0, y1 + 0.1, PK_ + 0.52), 0.36, P("#6d9239", 0.9, 0.08), 18)
    obs += W.done(B, 30)
    # 굴뚝
    B = SB("lg_chim")
    st = P("#b3a596", 0.95, 0.05)
    W.plate(B, (-2.7, -12.0, 7.5), 1.3, 1.3, 4.3, st, 0.16, 0.08)
    W.plate(B, (-2.7, -12.0, 11.7), 1.75, 1.75, 0.42, P("#98897a", 0.95, 0.05), 0.2, 0.1)
    # 문: 아치 널문 + 두툼한 문틀 + 돌계단
    door = [(-1.35, 0.42), (1.35, 0.42)] + [(1.35 * math.cos(math.pi * i / 20), 4.3 + 1.2 * math.sin(math.pi * i / 20)) for i in range(21)]
    A.shape(B, (0, YF - 0.05, 0), door, 0.22, L.plank_mat("lg_door", "x", ("#8fbf4c", "#82b142"), "#5f8a30", 0.9), "y+", 0.04)
    L.tube(B, [(x, YF + 0.1, z) for x, z in [(1.55, 0.4), (1.55, 2.4)] + [(1.55 * math.cos(math.pi * i / 16), 4.3 + 1.4 * math.sin(math.pi * i / 16)) for i in range(17)] + [(-1.55, 2.4), (-1.55, 0.4)]], 0.24, beam2, 16, 2)
    for z in (1.5, 4.0):
        W.plate(B, (0.35, YF + 0.16, z), 1.75, 0.3, 0.1, P("#6b727c", 0.55, 0.3), 0.1, 0.04, "y+")
    L.ball(B, (-0.95, YF + 0.32, 2.75), 0.17, 0.17, 0.17, P("#d9a748", 0.5, 0.35), 20, 12)
    W.plate(B, (0, YF + 0.75, -0.25), 4.2, 1.7, 0.5, P("#b9b4aa", 0.95, 0.05), 0.4, 0.12)
    # 창 둘: 굵은 십자 살, 연두 덧문, 꽃 상자
    lit = k != "day"
    gl = L.glow("#ffd68a", 1.15 if k == "fest" else 0.95) if lit else P("#6f9fb8", 0.45, 0.3)
    fr = P(L.CREAM, 0.85, 0.08)
    for s in (-1, 1):
        cx = s * 2.76
        W.plate(B, (cx, YF - 0.05, 3.55), 1.0, 1.8, 0.14, gl, 0.12, 0.03, "y+")
        for u, w, h in ((-0.56, 0.24, 2.2), (0.56, 0.24, 2.2)):
            W.plate(B, (cx + u, YF - 0.05, 3.55), w, h, 0.32, fr, 0.08, 0.05, "y+")
        for v in (-0.98, 0.98):
            W.plate(B, (cx, YF - 0.05, 3.55 + v), 1.34, 0.26, 0.36, fr, 0.08, 0.05, "y+")
        W.plate(B, (cx, YF - 0.05, 3.55), 0.17, 1.9, 0.27, fr, 0.05, 0.03, "y+")
        W.plate(B, (cx, YF - 0.05, 3.55), 1.1, 0.17, 0.24, fr, 0.05, 0.03, "y+")
        W.plate(B, (cx, YF + 0.32, 2.05), 1.4, 0.62, 0.48, P(L.WOOD3, 0.88, 0.08), 0.12, 0.06, "z+")
        for i in range(4):
            u = cx - 0.48 + 0.32 * i
            L.ball(B, (u, YF + 0.36, 2.62), 0.25, 0.25, 0.22, P(L.LIME3), 16, 10)
            if i % 2 == 0:
                L.ball(B, (u, YF + 0.52, 2.82), 0.2, 0.2, 0.18, P(("#ffd23c", "#ff9a86", "#fff2dc")[(i // 2 + (s > 0)) % 3], 0.8), 16, 10)
    # 박공의 둥근 떡잎 문장
    L.cyl(B, (0, YF - 0.05, 9.05), (0, 1, 0), 0.92, 0.3, beam, sides=44)
    L.cyl(B, (0, YF + 0.2, 9.05), (0, 1, 0), 0.76, 0.14, P(L.CREAM), sides=44)
    L.leaf2(B, (0, YF + 0.36, 8.95), 0.66, 0.12)
    # 간판 "새싹 길드"
    B2 = SB("lg_sign")
    W.plate(B2, (0, 0, 0), 5.5, 1.56, 0.26, beam, 0.3, 0.08, "y+")
    W.plate(B2, (0, 0.2, 0), 5.1, 1.2, 0.14, P(L.CREAM), 0.24, 0.05, "y+")
    for s in (-1, 1):
        L.capsule(B2, (s * 2.1, 0.1, 0.7), (s * 2.1, 0.1, 1.5), 0.09, beam2, 10)
    obs += W.done(B, 40)
    lean(obs)
    zc = 7.0
    dx, y, r = TILT * zc, YF + 0.62, -2.2
    for o in W.done(B2, 40):
        o.location, o.rotation_euler = (dx, y, zc), (0.0, math.radians(r), 0.0)
    L.text("새싹 길드", dx, y + 0.39, zc - 0.02, 1.14, "#4d7f26", roll=-r)
    # 처마 받침 (간판을 건 들보)
    B = SB("lg_hang")
    L.capsule(B, (-2.5 + dx, YF + 0.72, 8.42), (2.5 + dx, YF + 0.72, 8.42), 0.17, beam2, 14)
    for s in (-1, 1):
        L.capsule(B, (s * 1.75 + dx, YF - 0.2, 8.42), (s * 1.75 + dx, YF + 0.72, 8.42), 0.15, beam2, 12)
    W.done(B, 40)


# ------------------------------------------------------------------ 떡잎 깃발
def flag(k):
    x, y = 7.1, -5.6
    B = SB("lg_pole")
    L.capsule(B, (x, y, -0.4), (x, y, 9.9), 0.17, P(L.WOOD2), 18)
    L.ball(B, (x, y, 10.1), 0.32, 0.32, 0.32, P("#d9a748", 0.5, 0.35), 24, 14)
    L.lathe(B, x, y, L.curve([(0.75, -0.1), (0.7, 0.25), (0.42, 0.5), (0.2, 0.62)], 3), P("#a9a59c", 0.95, 0.05), 28)
    L.capsule(B, (x + 0.3, y, 9.35), (x - 3.0, y, 9.35), 0.1, P(L.WOOD2), 12)
    W.done(B, 50)
    B = SB("lg_flag")                                      # 가로대에 매단 깃발: 통째로 살짝 흔들림 (겹친 면 없음)
    out = [(-1.55, 0.05), (-1.55, -3.3), (0.0, -4.15), (1.55, -3.3), (1.55, 0.05)]
    A.shape(B, (0, -0.07, 0), out, 0.14, P(L.CREAM, 0.95, 0.03), "y+", 0.03)
    A.shape(B, (0, -0.15, 0), [(-1.72, 0.14), (-1.72, -3.4), (0.0, -4.36), (1.72, -3.4), (1.72, 0.14)], 0.13, P(L.LIME3, 0.95, 0.03), "y+", 0.03)
    A.shape(B, (0, -0.1, 0), [(-u, v) for u, v in out], 0.12, P(L.CREAM, 0.95, 0.03), "y-", 0.03)
    L.leaf2(B, (0, 0.11, -1.95), 1.28, 0.12)
    L.leaf2(B, (0, -0.26, -1.95), 1.28, 0.12, "y-")
    for u in (-1.2, 0.0, 1.2):
        L.torus(B, (u, 0, 0.12), 0.19, 0.06, P(L.WOOD2), "x", 20, 8)
    for o in W.done(B, 40):
        o.location, o.scale = (x - 1.6, y, 9.22), (0.82, 0.82, 0.82)
        L.drive(o, "rotation_euler", "0.075*sin(2*pi*frame/48)+0.03*sin(4*pi*frame/48+0.8)", 0)
        L.drive(o, "rotation_euler", "0.02*sin(2*pi*frame/48+1.1)", 1)


# ------------------------------------------------------------------ 벽보
def poster():
    x, y, yaw, q0 = -5.75, -5.1, -10.0, 0.86
    wd, wd2 = P(L.WOOD2), P(L.WOOD3)
    B = SB("lg_post")
    for s in (-1, 1):
        L.capsule(B, (s * 1.95, -0.12, -0.4), (s * 1.95, -0.12, 6.2), 0.19, wd, 16)
    W.plate(B, (0, -0.02, 3.75), 4.3, 4.2, 0.2, wd2, 0.14, 0.06, "y+")
    for s in (-1, 1):                                      # 작은 지붕
        q = [[(s * u, v, z) for v, z in ((-0.75, 6.75 - 0.32 * u), (0.75, 6.75 - 0.32 * u), (0.75, 6.98 - 0.32 * u), (-0.75, 6.98 - 0.32 * u))] for u in (0.0, 2.75)]
        L.loft(B, q if s > 0 else q[::-1], P("#86b04a", 0.9, 0.08))
    W.plate(B, (0, 0.24, 3.75), 3.75, 3.7, 0.1, P("#fff6de", 0.95, 0.03), 0.1, 0.04, "y+")
    L.leaf2(B, (0, 0.4, 4.92), 0.62, 0.09)
    for u, v in ((-1.68, 5.4), (1.68, 5.4), (-1.68, 2.1), (1.68, 2.1)):
        L.ball(B, (u, 0.38, v), 0.11, 0.09, 0.11, P("#d9534a", 0.6, 0.2), 14, 8)
    for o in W.done(B, 40, (x, y, 0.0), yaw):
        o.scale = (q0, q0, q0)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for t, z, q, col in (("레벨 1만", 3.72, 0.98, L.INK), ("모집", 2.6, 1.12, "#c8452f")):
        L.text(t, x - 0.42 * q0 * s, y + 0.42 * q0 * c, z * q0, q * q0, col, yaw)


# ------------------------------------------------------------------ 건초, 통, 울타리
def clutter(rng):
    B = SB("lg_hay")
    L.hay_bale(B, 9.4, -7.4, 0.0, 2.6, 1.7, 1.4, 6)
    L.hay_bale(B, 12.1, -6.9, 0.0, 2.5, 1.7, 1.4, -8)
    L.hay_bale(B, 10.6, -7.3, 1.42, 2.5, 1.6, 1.35, 3)
    L.hay_round(B, -10.6, -4.6, 0.0, 1.45, 2.1, 24)
    L.hay_bale(B, -11.9, -8.0, 0.0, 2.6, 1.8, 1.4, 14)
    L.hay_round(B, 10.4, 11.0, 0.0, 1.3, 1.9, 72)
    L.hay_bale(B, -10.4, 13.0, 0.0, 1.7, 2.6, 1.4, 5)
    L.straw_wisps(B, ((9.0, -6.9, 1.4), (10.9, -6.9, 2.75), (12.2, -6.5, 1.4), (-10.6, -4.4, 2.88), (-12.0, -7.7, 1.4), (-10.4, 13.6, 1.4)), rng)
    L.barrel(B, 4.7, -7.1, 0.0, 0.6, 1.7)
    L.barrel(B, -4.1, -7.2, 0.0, 0.46, 1.25, "#b98c5c")
    W.done(B, 45)
    B = SB("lg_fence")
    n = lambda a, b, m: [(a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m) for i in range(m + 1)]        # noqa: E731
    for s in (-1, 1):
        L.fence(B, n((s * 5.4, -12.5), (s * 13.6, -11.0), 3) + n((s * 14.2, -8.4), (s * 12.2, 17.2), 10) + n((s * 11.0, 19.4), (s * 4.0, 20.6), 3), rng)
    W.done(B, 50)


# ------------------------------------------------------------------ 나무, 꽃, 떡잎 새싹
def plants(k, rng):
    h = L.height
    wd = P("#86624a", 0.92, 0.05)
    gn = [[F.leaf_mat("lg_gn%d%d" % (i, j), *c) for j, c in enumerate(cc)] for i, cc in enumerate(((("#4f9440", "#a0d25c"), ("#5ba046", "#aedb66"), ("#478a3c", "#94c854")), (("#7a9c38", "#d2d860"), ("#87a840", "#dce06c"))))]
    for i, (x, y, s, c) in enumerate(((-11.6, -14.5, 1.35, 0), (12.4, -15.0, 1.45, 0), (-17.5, -9.0, 1.3, 1), (18.6, -8.0, 1.25, 1), (-21.0, -24.0, 1.5, 0), (20.0, -27.0, 1.5, 0), (6.5, -34.0, 1.4, 1), (-7.5, -38.0, 1.5, 0),
                                      (-17.0, 5.0, 1.25, 0), (17.5, 7.0, 1.3, 0), (-16.5, 22.0, 1.3, 1), (24.0, 27.0, 1.35, 0), (-13.0, 41.0, 1.3, 0), (14.5, 46.0, 1.35, 1), (-27.0, 34.0, 1.5, 0), (29.0, 38.0, 1.5, 0), (-32.0, 8.0, 1.5, 1), (33.0, -2.0, 1.5, 0))):
        F.round_tree("lg_tr%d" % i, x, y, h(x, y), s, wd, gn[c], rng)
    if k == "dusk":                                        # 낮은 해에 앞마당을 덮는 나무 그림자 없애기
        for o in L.bpy.data.objects:
            if o.name.startswith("lg_tr") and max(v[1] for v in o.bound_box) > -2.0:
                o.visible_shadow = False
    B = SB("lg_bush")
    for x, y, s in ((-7.6, -11.0, 1.0), (7.9, -10.4, 1.05), (-14.6, -3.0, 0.9), (15.2, 1.5, 0.95), (-14.0, 11.0, 0.9), (14.0, 15.0, 0.95), (-8.0, 23.5, 0.9), (8.4, 24.0, 1.0)):
        for i, (u, v, q) in enumerate(((0, 0, 1.0), (-0.95, 0.2, 0.74), (0.95, 0.1, 0.78))):
            L.ball(B, (x + u * s, y + v * s, h(x, y) + 0.55 * q * s), q * s, q * s * 0.9, q * s * 0.95, gn[0][i % 3], 26, 14)
    B.build()
    B = SB("lg_fl")
    st, ht = P("#5fa544", 0.8, 0.1), P("#ee9a2c", 0.7, 0.12)
    ps = [P(c, 0.75, 0.1) for c in ("#ffd83c", "#fff6e2", "#ffd83c", "#ffa58e")]
    n = 0
    while n < 74:
        x, y = rng.uniform(-22, 22), rng.uniform(-13, 34)
        if (abs(x) < 9.4 and -16.5 < y < 19) or abs(x - L.path_x(y)) < 4.2 or (abs(x) < 14.5 and y < -2):
            continue
        n += 1
        F.flower(B, x, y, h(x, y), rng.uniform(0.7, 1.0), st, ps[n % 4], ht, rng)
    B.build()
    B = SB("lg_bed")                                       # 문 옆 떡잎 텃밭
    for x0 in (-2.95, 3.0):
        W.plate(B, (x0, -6.75, -0.1), 1.6, 0.95, 0.42, P(L.WOOD3), 0.12, 0.06)
        W.plate(B, (x0, -6.75, 0.2), 1.3, 0.66, 0.18, P("#7d5a40", 0.95, 0.04), 0.1, 0.04)
        for i in range(3):
            L.leaf2(B, (x0 - 0.45 + 0.45 * i, -6.72, 0.66), 0.28, 0.08)
    W.done(B, 45)


# ------------------------------------------------------------------ 먼 배경
def far(k, rng):
    h = L.height
    # 반대쪽 먼 마을
    for i, (x, y, yaw, w, wl, rf, dr) in enumerate(((-17.0, 66.0, 168, 8.4, "#f3e4c8", "#d98a5a", "#6a8f4e"), (3.0, 78.0, 184, 8.8, "#f8ecd4", "#7fa86a", "#b8654a"), (21.0, 70.0, 196, 8.4, "#f0dcc0", "#6f9cc0", "#8a5f3c"), (-34.0, 80.0, 160, 8.6, "#f8ecd4", "#e0b050", "#4f7f8a"))):
        F.cottage("lg_h%d" % i, x, y, h(x, y) - 0.3, yaw, w, 6.5, 5.0, wl, rf, dr)
    mc = {"day": (("#8fca78", "#9ed09a"), ("#93a8dc", "#a6b6e4")), "dusk": (("#c0a878", "#cfa88c"), ("#a884b4", "#bc94bc")), "fest": (("#3c5a78", "#3f5484"), ("#443f86", "#4c4890"))}[k]
    for i, (yb, h0, amp, c) in enumerate(((-120.0, 17.0, 5.0, mc[0][0]), (-180.0, 25.0, 7.0, mc[0][1]), (-290.0, 50.0, 13.0, mc[1][0]), (-400.0, 78.0, 18.0, mc[1][1]))):
        m = L.M("lg_mt%d%s" % (i, k), c, 0.98, spec=0.02)
        YG.ridge("lg_rb%d" % i, yb, h0, amp, 0.9 + 1.9 * i, m, -420.0, 420.0)
        YG.ridge("lg_rf%d" % i, -yb + 20.0, h0 * 0.8, amp, 3.4 + 1.7 * i, m, -420.0, 420.0, back=-1.0)
    top, low = {"day": ("#ffffff", "#c9dff2"), "dusk": ("#ffdcb4", "#e08c88"), "fest": ("#6a68b8", "#403f88")}[k]
    C = SB("lg_cl")
    cm = YG.cloud_mat("lg_cl" + k, top, low)
    cl = ((-170.0, -640.0, 240.0, 42.0), (120.0, -680.0, 300.0, 44.0), (330.0, -560.0, 230.0, 44.0), (-390.0, -520.0, 260.0, 46.0), (-20.0, -700.0, 390.0, 40.0), (130.0, 640.0, 220.0, 42.0), (-150.0, 660.0, 270.0, 44.0), (20.0, 700.0, 380.0, 40.0))
    if k == "fest":                                        # 밤에는 별과 달을 자르지 않게 낮은 구름만
        cl = ((-190.0, -640.0, 104.0, 24.0), (10.0, -690.0, 118.0, 20.0), (-400.0, -520.0, 110.0, 26.0), (380.0, -540.0, 104.0, 26.0), (150.0, 640.0, 108.0, 24.0), (-160.0, 660.0, 100.0, 26.0))
    for x, y, z, s in cl:
        YG.cloud(C, x, y, z, s, cm, rng)
    C.build(shadows=False)
    if k == "fest":
        A.heaven(rng, (150.0, 330.0, 40.0))


# ------------------------------------------------------------------ 밤 잔치
def fest(rng):
    B, G = SB("lg_lant"), SB("lg_lantg")
    rope, wd = P("#d9c39a", 0.9, 0.05), P(L.WOOD2)
    cols = ("#ffcf72", "#c4dc74", "#ff9e6e", "#ffe9b4")
    ps = [(s * 9.6, y) for s in (-1, 1) for y in (-1.6, 7.6, 17.2)] + [(s * 5.4, 27.0) for s in (-1, 1)]
    H = 8.6
    for x, y in ps:
        L.capsule(B, (x, y, L.height(x, y) - 0.4), (x, y, H + 0.2), 0.17, wd, 16)
        L.ball(B, (x, y, H + 0.35), 0.28, 0.28, 0.28, P(L.LIME), 20, 12)
    even = lambda n: [(j + 0.5) / n for j in range(n)]                                       # noqa: E731
    runs = []
    for s in (-1, 1):                                      # 용마루 -> 앞 기둥 (깃발과 벽보 앞은 비움), 옆줄, 바깥 길
        runs += [((s * 9.6, -1.6, H), (TILT * PK_, YF + 1.5, PK_ + 0.5), 0.7, (0.12, 0.62, 0.84)), ((s * 9.6, -1.6, H), (s * 9.6, 7.6, H), 1.0, even(4)),
                 ((s * 9.6, 7.6, H), (s * 9.6, 17.2, H), 1.0, even(4)), ((s * 9.6, 17.2, H), (s * 5.4, 27.0, H), 1.0, even(4))]
    i = 0
    for a, b, sag, ts in runs:
        p = L.string(a, b, sag, 50)
        L.tube(B, p, 0.055, rope, 8, 1)
        for t in ts:
            q = p[round(50 * t)]
            L.lantern(B, G, q[0], q[1], q[2], 0.8, cols[i % 4], 1.2)
            i += 1
    W.done(B, 45)
    for o in G.build(shadows=False):
        o.visible_shadow = False


# ------------------------------------------------------------------ 빛
def light(k):
    S = L.S
    c, e = {"day": ("#fff2e0", 0.45), "dusk": ("#ffe8d8", 0.45), "fest": ("#ffcf9c", 0.42)}[k]
    L.soft(K.front_fill(c, e))
    c, e = {"day": ("#eaf1f8", 0.5), "dusk": ("#f0b8a8", 0.5), "fest": ("#e8b890", 0.4)}[k]
    L.soft(S.sun(e, 14.0, 180.0, c, 20.0, False))
    if k == "fest":                                        # 등불빛 웅덩이
        for x, y, q in ((0.0, -3.0, 260.0), (-7.5, 3.0, 210.0), (7.5, 3.0, 210.0), (-7.5, 12.5, 190.0), (7.5, 12.5, 190.0)):
            L.soft(K.area((x, y, 7.6), "#ffb45c", q, size=4.0)).data.use_shadow = False
    if k != "day":                                         # 인물에게만 닿는 따뜻한 앞빛
        c, e = {"dusk": ("#ffe4cc", 0.55), "fest": ("#ffdcb8", 1.35)}[k]
        L.only_people([K.front_fill(c, e, 12.0), S.sun(e * 0.6, 14.0, 180.0, c, 20.0, False)], "lg_yard_set")
