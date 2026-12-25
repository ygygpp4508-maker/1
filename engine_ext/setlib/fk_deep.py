# -*- coding: utf-8 -*-
"""fk_deep: 36편 따뜻한 지하 마을 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 둥근 동굴: 반폭 약 10.8, 천장 약 13.8, 뒤 끝 y=-12.8, 앞 벽 y=21.5 (카메라 y 가 15.5 를 넘으면 앞 벽과 그 앞 흙집이 숨음). 바닥과 껍질은 y=46 까지.
- 승강기: 뒤 가운데 (0,-8). 문 구멍 x -2..2, 높이 7.4. 기본 닫힘, 룩 뒤 +open 이면 열리고 놋쇠색 안(x -1.9..1.9, y -12..-8.7, 바닥 z 0).
- 화면 왼쪽 뒤: 화덕과 솥 (5.0,-6.3), 통조림 상자 (7.6,-5.6), 뒤 단(윗면 z 2.6) 위 흙집.
- 화면 오른쪽 뒤: 텃밭 x -6.9..-3.2, y -6.9..-4.7, 뒤 단(윗면 z 1.7) 위 침대 둘과 흙집.
- 옆벽: 화면 왼쪽에 텃밭과 상자, 흙집 / 화면 오른쪽에 침대 둘, 흙집 (모두 |x| > 6.1).
- 앞 벽 (반대 카메라): 단 위 흙집 셋과 상자, 등불.
- 앞 무대 [-6..6, -4..16] 비어 있음. 가운데 둥근 마당 (0,2) 은 바닥 색이라 걸리지 않음.
룩: fk_deep_warm / fk_deep_warm+open
"""
import math
import random

import fk_kitd as K
import sets as S

G, M, P = K.G, K.M, K.P
YB, YF, YE = K.YB, K.YF, K.YE


def build(rng, lk):
    rng = random.Random(3604)
    # ---------------- 바닥과 껍질
    B = G.Batch("fk_floor")
    B.box((0.0, (YE + YB) / 2, -0.5), (26.0, YE - YB + 2.0, 1.0), K.floor_mat())
    B.build()
    ys = [YB + 4.2 * (1 - math.cos(math.pi / 2 * i / 18)) for i in range(18)] + [YB + 4.2 + 0.9 * i for i in range(int((YE - YB - 4.2) / 0.9) + 1)]
    K.shell("fk_shell", ys, lambda y: K.cap((YB + 4.2 - y) / 4.2))
    with G.cut((0.0, 15.8, 0.0), (0.0, -1.0, 0.0)):
        front(rng)
    lift(bool(lk.get("open")))
    left_back(rng)
    right_back(rng)
    sides(rng)
    roots(rng)
    # ---------------- 등불
    for i, (x, y, z, r, t, e) in enumerate((
            (4.9, -4.6, 9.3, 0.62, 13.0, 150.0), (-4.7, -4.2, 8.7, 0.68, 13.0, 150.0), (7.6, -1.0, 8.0, 0.55, 11.6, 0.0), (-7.7, 0.4, 8.6, 0.55, 11.6, 0.0),
            (3.0, 1.6, 11.2, 0.6, 13.6, 0.0), (-3.3, 3.6, 11.0, 0.55, 13.6, 0.0), (6.3, 6.6, 9.8, 0.62, 12.6, 160.0), (-6.4, 8.0, 9.6, 0.62, 12.6, 160.0),
            (2.6, 11.4, 11.2, 0.55, 13.6, 0.0), (-2.8, 14.6, 11.0, 0.6, 13.6, 0.0), (6.8, 15.4, 9.0, 0.6, 12.2, 150.0), (-6.9, 16.8, 8.8, 0.55, 12.2, 150.0))):
        K.lantern(x, y, z, r, t, e, i)
    # ---------------- 빛
    f = S.point((5.0, -3.6, 2.2), "#ff9c50", 120.0, 1.0)
    f.data.use_shadow = False
    K.drive(f.data, "energy", "120*(1+0.05*sin(frame*2*pi*3/48)+0.03*sin(frame*2*pi*5/48+1.3))")
    k = G.area((1.0, 6.5, 12.0), "#fff0d6", 760.0, size=7.0)
    k.data.specular_factor = 0.2
    for y, e in ((-3.5, 330.0), (15.0, 420.0), (31.0, 420.0)):
        a = G.area((0.0, y, 12.2), "#ffeac8", e, size=7.0)
        a.data.use_shadow, a.data.specular_factor = False, 0.1
    G.front_fill("#fff6ea", 0.62)
    S.sun(0.42, 14.0, 180.0, "#ffe8c8", 20.0, False).data.specular_factor = 0.0


def stones(tag=""):
    return [P("st%d" % i, c, 0.95, 0.05) for i, c in enumerate(("#cdb189", "#bb9d76", "#dcc39c"))]


def lift(opened):
    """승강기: 돌기둥 문틀이 천장까지, 놋쇠 테와 층 바늘, 청록 문 두 짝."""
    st, br = stones(), K.brass()
    yf = -8.0
    B = G.Batch("fk_lf_core")                                         # 돌 뒤 속 덩어리
    for s in (-1, 1):
        B.box((s * 2.74, (yf + YB) / 2 - 0.2, 7.2), (1.1, yf - YB - 0.5, 14.8), st[1])
    B.box((0.0, (yf + YB) / 2 - 0.2, 11.2), (4.5, yf - YB - 0.5, 7.3), st[1])
    B.build()
    for s in (-1, 1):
        z, j = 0.0, 0
        while z < 13.6:
            h = (1.24, 1.06, 1.16)[j % 3]
            w = 1.34 + 0.12 * (j % 2)
            G.rbox("fk_lf_st", (s * (2.12 + w / 2), yf - 0.62, z + h / 2), (w, 1.36 + 0.08 * (j % 2), h - 0.06), st[(j * 2 + (s > 0)) % 3], bevel=0.17, seg=4)
            z += h
            j += 1
    for i, x in enumerate((-1.42, 0.0, 1.42)):                         # 문 위 돌
        for j in range(4):
            q = (0.36 if j % 2 else -0.36)
            G.rbox("fk_lf_tp", (x + (q if abs(x) < 1 else 0.0) * 0.0, yf - 0.66 - 0.05 * ((i + j) % 2), 8.5 + 1.42 * j), (1.38, 1.3, 1.36), st[(i + j * 2) % 3], bevel=0.17, seg=4)
    # 놋쇠 테 (안쪽으로 도톰)
    for s in (-1, 1):
        G.rbox("fk_lf_fr", (s * 2.02, yf + 0.1, 3.72), (0.34, 0.5, 7.44), br, bevel=0.1, seg=4)
    G.rbox("fk_lf_fr", (0.0, yf + 0.13, 7.56), (4.5, 0.56, 0.44), br, bevel=0.12, seg=4)
    # 층 바늘: 반달 판, 굵은 눈금 셋, 아래를 가리키는 굵은 화살
    Q = K.SB("fk_lf_dial")
    cz, R = 8.3, 1.3
    out = [(-R * math.cos(math.pi * i / 30), cz + R * math.sin(math.pi * i / 30)) for i in range(31)]
    pl = P("dial", "#fbeccb", 0.7, 0.1)
    K.loft(Q, [[(x * q, y, cz + (z - cz) * q + (0.0 if q == 1 else 0.02)) for x, z in out] for q, y in ((1.0, yf - 0.2), (1.0, yf + 0.16), (0.94, yf + 0.22))], pl)
    K.tube(Q, [(x * 1.05, yf + 0.16, cz + (z - cz) * 1.05) for x, z in out[::3]], 0.15, br, 14, 4)
    K.capsule(Q, (-R * 1.05, yf + 0.16, cz), (R * 1.05, yf + 0.16, cz), 0.15, br, 16)
    for a in (28, 90, 152):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        K.capsule(Q, (c * 0.86, yf + 0.24, cz + s * 0.86), (c * 1.04, yf + 0.24, cz + s * 1.04), 0.075, K.K.wood("dark"), 12)
    hand = P("hand", "#c9503c", 0.6, 0.2)
    c, s = math.cos(math.radians(152)), math.sin(math.radians(152))
    K.capsule(Q, (0.0, yf + 0.36, cz + 0.12), (c * 0.62, yf + 0.36, cz + 0.12 + s * 0.62), 0.1, hand, 14)
    K.ball(Q, (0.0, yf + 0.36, cz + 0.14), 0.22, 0.14, 0.22, br, 24, 14)
    Q.build()
    teal, teal2 = P("ldoor", "#3f807a", 0.6, 0.2), P("ldoor2", "#5a9f95", 0.6, 0.2)
    if not opened:
        for s in (-1, 1):
            G.rbox("fk_lf_d", (s * 0.97, yf - 0.32, 3.7), (1.88, 0.3, 7.3), teal, bevel=0.06, seg=4)
            for z, h in ((1.75, 2.7), (5.25, 3.3)):
                G.rbox("fk_lf_dp", (s * 0.95, yf - 0.16, z), (1.24, 0.16, h), teal2, bevel=0.06, seg=4)
        H = K.SB("fk_lf_h")
        for s in (-1, 1):
            K.capsule(H, (s * 0.2, yf - 0.02, 3.0), (s * 0.2, yf - 0.02, 4.0), 0.085, br, 14)
        H.build()
        return
    for s in (-1, 1):                                                 # 열림: 문짝은 기둥 속으로, 끝만 보임
        G.rbox("fk_lf_d", (s * 1.96, yf - 0.32, 3.7), (0.44, 0.3, 7.3), teal, bevel=0.06, seg=4)
    wl, wl2, y0, y1 = M("fk_l_in", "#dcae5c", 0.55, spec=0.25), M("fk_l_in2", "#c8924a", 0.55, spec=0.25), YB + 0.6, yf - 0.62
    B = G.Batch("fk_l_box")
    yc, d = (y0 + y1) / 2, y1 - y0
    B.box((0.0, y0, 3.8), (4.1, 0.3, 7.8), wl)
    for s in (-1, 1):
        B.box((s * 2.04, yc, 3.8), (0.26, d, 7.8), wl)
    B.box((0.0, yc, 7.62), (4.1, d, 0.3), M("fk_l_cl", "#e9c680", 0.7, spec=0.1))
    B.box((0.0, yc + 0.1, 0.0), (3.9, d, 0.12), M("fk_l_fl", "#a8683a", 0.8, spec=0.1))
    B.build()
    for x in (-1.2, 0.0, 1.2):
        G.rbox("fk_l_pn", (x, y0 + 0.2, 4.6), (0.94, 0.16, 4.4), wl2, bevel=0.06, seg=4)
    Q = K.SB("fk_l_q")
    K.capsule(Q, (-1.75, y0 + 0.42, 2.1), (1.75, y0 + 0.42, 2.1), 0.12, br, 16)
    Q.build()
    L = K.SB("fk_l_lamp")
    K.ball(L, (0.0, yc, 7.4), 0.8, 0.8, 0.3, K.glow("#ffe2a4", 1.4), 36, 18)
    L.build(shadows=False)
    p = S.point((0.0, yc + 0.2, 6.2), "#ffcf86", 90.0, 0.8)
    p.data.use_shadow = False


def terrace(name, x0, x1, y0, y1, top, rng, cols=None):
    """둥근 돌로 앞을 쌓은 흙 단."""
    st = stones()
    s = 1 if x1 > x0 else -1
    a, b = min(x0, x1), max(x0, x1)
    G.rbox(name, ((a + b) / 2, (y0 + y1) / 2, top / 2 - 0.1), (b - a, y1 - y0, top + 0.2), P("terr", "#cda571", 0.95, 0.05), bevel=0.12, seg=3)
    n = max(2, round(top / 0.86))
    h = (top - 0.05) / n
    for j in range(n):
        x, k = a, rng.randint(0, 2)
        while x < b - 0.3:
            w = min(rng.uniform(1.1, 1.7), b - x)
            if b - x - w < 0.6:
                w = b - x
            q = 0.5 + 0.07 * ((k + j) % 3)
            G.rbox(name + "_s", (x + w / 2, y1 + 0.02, h * (j + 0.5)), (w - 0.07, q, h - 0.06), st[k % 3], bevel=0.17, seg=4)
            x += w
            k += rng.choice((1, 2))


def left_back(rng):
    terrace("fk_tl", 3.5, 11.0, -13.0, -8.3, 2.6, rng)
    K.hut(6.9, -10.9, 2.55, 2.45, 4.9, -10.0, 2, True, ((-0.78, 0.5), (0.78, 0.5)), True)
    K.stove(5.0, -6.3)
    K.crate(7.7, -5.7, 0.0)
    K.crate(7.55, -5.8, 1.42, 1.9, 1.6, 1.3, 7.0, 4)
    K.crate(9.0, -3.6, 0.0, yaw=0.0)
    B = K.SB("fk_lb")
    for x, y in ((3.95, -8.75), (9.4, -8.7), (8.7, -8.62)):
        K.can(B, x, y, 2.6, 0.9)
    K.K.jug(B, 6.55, -4.3, 0.0, 0.85, "#5f978c", "#fbeccb")
    B.build()


def right_back(rng):
    terrace("fk_tr", -3.5, -11.0, -13.0, -7.5, 1.7, rng)
    terrace("fk_tr2", -3.5, -11.0, -13.0, -10.2, 3.4, rng)
    K.bed(-5.82, -8.85, 1.7, 90.0, k=0)
    K.bed(-5.95, -11.6, 3.4, 90.0, k=2)
    K.hut(-9.1, -11.0, 3.35, 1.7, 3.6, 14.0, 1, True, ((0.75, 0.52),))
    K.garden(-6.9, -3.2, -6.75, -4.6, rng, "rc")
    B = K.SB("fk_rb")
    for x in (-8.5, -9.4):
        K.can(B, x, -8.2, 1.7, 0.9)
    B.build()


def sides(rng):
    # 화면 왼쪽: 텃밭, 상자, 흙집
    K.garden(6.9, 9.7, 0.0, 5.2, rng, "ccrr")
    K.crate(8.1, 7.6, 0.0, yaw=-90.0)
    K.crate(8.2, 7.5, 1.42, 1.9, 1.6, 1.3, -90.0, 4)
    K.hut(9.6, 12.4, -0.05, 2.6, 5.4, 78.0, 0, True, ((-0.8, 0.5), (0.8, 0.5)))
    # 화면 오른쪽: 침대 둘, 흙집
    K.bed(-8.25, 1.4, 0.0, -90.0, k=1)
    K.bed(-8.25, 5.4, 0.0, -90.0, k=3)
    K.crate(-8.9, -2.6, 0.0, yaw=90.0, cans=4)
    K.hut(-9.6, 11.4, -0.05, 2.6, 5.4, -78.0, 1, True, ((-0.8, 0.5), (0.8, 0.5)))
    # 벽 밑 둥근 바위
    B = K.SB("fk_rk")
    st = stones()
    for i in range(34):
        s = 1 if i % 2 else -1
        y = -6.0 + 1.6 * i
        r = 0.7 + 0.35 * ((i * 7) % 5) / 4
        K.stone(B, (s * (10.7 + 0.2 * (i % 3)), y, r * 0.3), r * 1.1, r * 1.3, r, st[i % 3], 0.75, 0.3 * i)
    B.build()


def front(rng):
    """앞 벽 (승강기 쪽에서 +y 를 보는 반대 카메라용)."""
    K.shell("fk_front", [YF - 4.2 + 4.2 * math.sin(math.pi / 2 * i / 18) for i in range(19)], lambda y: K.cap((y - YF + 4.2) / 4.2) * 1.012)
    st = stones()
    terr = P("terr", "#cda571", 0.95, 0.05)
    G.rbox("fk_ft", (0.0, YF - 1.2, 1.2), (19.0, 3.4, 2.6), terr, bevel=0.12, seg=3)
    for j in range(3):
        x, k = -9.4, j
        while x < 9.2:
            w = min(1.2 + 0.4 * ((k * 5) % 3) / 2, 9.4 - x)
            G.rbox("fk_ft_s", (x + w / 2, YF - 2.92, 0.42 + 0.83 * j), (w - 0.07, 0.5 + 0.07 * (k % 3), 0.77), st[(k + j) % 3], bevel=0.17, seg=4)
            x += w
            k += 1
    K.hut(0.0, YF - 1.1, 2.45, 2.5, 5.2, 180.0, 0, True, ((-0.8, 0.5), (0.8, 0.5)), True)
    K.hut(5.6, YF - 1.3, 2.45, 2.0, 4.2, 168.0, 1, True, ((0.8, 0.5),))
    K.hut(-5.7, YF - 1.3, 2.45, 2.0, 4.4, 192.0, 2, True, ((-0.8, 0.5),))
    K.crate(5.0, YF - 4.3, 0.0, yaw=180.0)
    K.crate(7.2, YF - 4.4, 0.0, yaw=180.0, cans=4)
    K.garden(-8.0, -3.6, YF - 5.3, YF - 3.5, rng, "rc")


def roots(rng):
    """천장에서 벽을 타고 내려오는 굵은 뿌리 (반쯤 파묻힘)."""
    B = K.SB("fk_root")
    ms = [P("root%d" % i, c, 0.95, 0.04) for i, c in enumerate(("#9a6238", "#86522e", "#ac7244"))]
    for i, (y, a, b, r, dy) in enumerate(((-7.0, 0.36, 0.30, 0.56, 1.5), (-2.2, 0.28, 0.42, 0.62, -1.4), (3.4, 0.44, 0.30, 0.54, 1.6), (9.0, 0.30, 0.38, 0.62, -1.5), (15.0, 0.36, 0.32, 0.56, 1.2))):
        pts = []                                                      # 한쪽 벽에서 천장을 넘어 반대쪽 벽까지 한 줄기
        for k in range(13):
            u = k / 12
            pts.append(K.cave(a + (math.pi - a - b) * u, y + dy * (u - 0.5) + 0.6 * math.sin(5.0 * u + i), 0.16 - 0.85 * max(0.0, abs(2 * u - 1) - 0.72) / 0.28))
        K.root(B, pts, r, r * 0.42, ms[i % 3], both=True)
        for s, t0, t1, q in ((1, 0.95, 0.20, 0.9), (-1, 1.05, 0.24, -0.9)):   # 갈라진 잔뿌리
            pts = []
            for k in range(6):
                v = k / 5
                t = t0 + (t1 - t0) * v
                u = ((t if s > 0 else math.pi - t) - a) / (math.pi - a - b)
                pts.append(K.cave(t if s > 0 else math.pi - t, y + dy * (u - 0.5) + 0.6 * math.sin(5.0 * u + i) + q * 2.0 * v, 0.12 - 0.72 * max(0.0, v - 0.55) / 0.45))
            K.root(B, pts, r * 0.6, r * 0.28, ms[i % 3])
    B.build()
