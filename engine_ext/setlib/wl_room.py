# -*- coding: utf-8 -*-
"""wl_room: 34편 자물쇠 문 안의 작은 방 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 방 x -6.6..6.6, 뒤 벽 y=-7.1, 앞 벽 y=15.5 (카메라가 밖이면 숨음), 천장 8.9 + 굵은 들보. 바닥·천장·옆벽은 y=45 까지 뻗음.
- 돌 벽난로: 화면 왼쪽 뒤, 가운데 x 4.7, 앞면 y -4.9, 불 자리 (4.7,-5.6) z 0.75 (불꽃 48프레임 반복).
- 낮은 탁자: 가운데 (0,-4.3), 폭 3.0, 깊이 1.7, 윗면 z 1.5 (비어 있음: 빵 바구니 자리, SURFACES table).
- 짚 침대: 화면 오른쪽 뒤, x -6.2..-3.1, y -6.8..-2.0. 두꺼운 조각 이불이 발치에 접혀 있음. 앞쪽 끝 앉는 자리 SEATS bed.
- 글씨판 자리: 뒤 벽 가운데 (0,-7), x -2.6..2.6, z 2.7..7.3 비어 있음 (소품 wl_writing 을 (0,-7,5) 높이에).
- 안쪽에서 본 둥근 문: 화면 오른쪽 벽 x -6.6, 가운데 y 4.0, 폭 4.4, 높이 7.4. 뒤쪽(y 1.8)이 경첩, 앞쪽 끝이 열림.
- 앉는 자리 SEATS: "hearth" (1.6,1.0) 낮은 의자 앉는 면 1.2 (방에 놓여 있음). 둥근 깔개는 바닥 색이라 걸리지 않음.
- 그 밖의 앞 무대 [-5..5, -2..14] 비어 있음.
룩: wl_room_warm / wl_room_past. 뒤에 +ajar(문이 한 뼘 열려 밤빛이 보임), +open(활짝).
"""
import math
import random

import sets as S
import wl_kitc as K

G, M = K.K, K.M
X, YB, YF, YE, CEIL = 6.6, -7.1, 15.5, 45.0, 8.9
DY, DR, DZ = 4.0, 2.2, 5.2                                          # 문: 가운데 y, 반폭, 곧은 높이


def build(rng, lk):
    rng = random.Random(3401)
    past = lk.get("room") == "past"
    wall = M("wl_r_wall", "#f2dfc0", 0.95, spec=0.05)
    dark, mid, light, pale = (K.wood(k) for k in ("dark", "mid", "light", "pale"))
    st = K.stones()
    # ---------------- 바닥: 넓은 널 + 둥근 깔개
    rings = ((3.9, "#c9705c"), (3.3, "#f2ddb4"), (2.7, "#7f9c90"), (1.9, "#f2ddb4"), (1.2, "#d99a52"))
    if past:
        rings = ((3.4, "#b9a27c"), (2.7, "#ead8b2"), (1.7, "#b9a27c"))
    F = G.Batch("wl_r_floor")
    F.box((0.0, (YE + YB - 0.8) / 2, -0.5), (2 * X + 1.6, YE - YB + 0.8, 1.0),
          G.rug_floor("wl_r_floor" + ("_p" if past else ""), ("#b98a62", "#b0825a", "#c2946c"), 1.65, (0.4, 2.2), rings, rough=0.8))
    F.build()
    # ---------------- 뒤 벽
    with G.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = G.Batch("wl_r_back")
        B.box((0.0, YB - 0.4, CEIL / 2), (2 * X + 1.6, 0.8, CEIL + 0.4), wall)
        B.build()
        B = G.Batch("wl_r_back2")
        for x in (-6.45, 2.86 - 0.02, -2.95):
            B.box((x, YB + 0.05, CEIL / 2), (0.52, 0.72, CEIL), dark)
        B.box((-0.05, YB + 0.02, 7.85), (2 * X, 1.0, 0.56), dark)
        G.bev(B.build(), 0.07)
        wain(st, rng, "x", YB, 1, -6.2, 2.5, skip=())
        hearth(past, st, rng)
        shelf(past)
    # ---------------- 탁자, 의자, 침대, 장작
    table(past)
    stool(1.6, 1.0, 1.2, past)
    bed(past)
    Q = K.SB("wl_r_logs")
    K.log_pile(Q, 5.55, -1.9, 0.0, 1.5, 0.3, (3, 2, 1), "x")
    Q.build()
    # ---------------- 화면 왼쪽 옆벽: 둥근 창 (밤하늘), 말린 풀, 겉옷 걸이
    with G.cut((X - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        B = G.Batch("wl_r_left")
        B.box((X + 0.4, (YB + YE) / 2, CEIL / 2), (0.8, YE - YB + 1.6, CEIL + 0.4), wall)
        B.build()
        posts(1, (1.0, 8.6, 13.4, 23.0, 32.0, 41.0), dark)
        wain(st, rng, "y", X, -1, 1.4, 44.0, skip=(8.6, 13.4, 23.0, 32.0, 41.0))
        W = K.SB("wl_r_win")
        nm = M("wl_r_glass" + ("_p" if past else ""), "#8a90b4" if past else "#40569e", 0.8, emit_n(past))
        K.cyl(W, (X + 0.06, 4.8, 5.5), (-1, 0, 0), 1.42, 0.16, nm, sides=48)
        K.torus(W, (X - 0.08, 4.8, 5.5), 1.5, 0.24, mid, "x", 56, 16)
        K.capsule(W, (X - 0.16, 3.4, 5.5), (X - 0.16, 6.2, 5.5), 0.11, mid, 16)
        K.capsule(W, (X - 0.16, 4.8, 4.1), (X - 0.16, 4.8, 6.9), 0.13, mid, 16)
        K.ball(W, (X - 0.08, 5.45, 6.1), 0.14, 0.3, 0.3, G.glow("#fff0c0", 1.3), 26, 15)
        W.build()
        K.rbox("wl_r_peg", (X - 0.14, 11.0, 5.9), (0.34, 3.2, 0.42), mid, bevel=0.08)
        W = K.SB("wl_r_pegs")
        for y in (10.0, 11.0, 12.0):
            K.capsule(W, (X - 0.24, y, 5.9), (X - 0.64, y, 6.02), 0.1, light, 14)
        K.torus(W, (X - 0.5, 10.0, 5.35), 0.52, 0.13, M("wl_r_wreath", "#8a9a5a", 0.95, spec=0.03), "x", 36, 12)
        W.build()
    # ---------------- 화면 오른쪽 옆벽: 안쪽에서 본 둥근 문
    with G.cut((-X + 0.3, 0.0, 0.0), (1.0, 0.0, 0.0)):
        B = G.Batch("wl_r_right")
        K.ring_wall(B, -X, 1, YB - 0.8, YE, DY, DR, DZ, CEIL + 0.2, wall)
        B.build()
        posts(-1, (-1.6, 9.2, 13.4, 23.0, 32.0, 41.0), dark)
        wain(st, rng, "y", -X, 1, -6.8, 0.9, skip=(-1.6,))
        wain(st, rng, "y", -X, 1, 7.1, 44.0, skip=(9.2, 13.4, 23.0, 32.0, 41.0))
        door(lk, past, st, rng)
    # ---------------- 앞 벽 (반대 샷): 긴 장과 그릇, 작은 창
    with G.cut((0.0, YF - 1.7, 0.0), (0.0, -1.0, 0.0)):
        front(past, wall, dark, mid, light, st, rng)
    # ---------------- 천장과 들보
    with G.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = G.Batch("wl_r_ceil")
        B.box((0.0, (YE + YB - 0.8) / 2, CEIL + 0.45), (2 * X + 1.6, YE - YB + 0.8, 0.9), M("wl_r_ceil", "#c79c68", 0.95, spec=0.04))
        B.build()
        B = G.Batch("wl_r_beam")
        for y in (-3.2, 1.0, 5.2, 9.4, 13.6, 23.0, 32.0, 41.0):
            h = 0.8 if y < 3.0 else 0.44                                                  # 앞쪽 들보는 얇게 (높은 카메라를 가리지 않게)
            B.box((0.0, y, CEIL + 0.14 - h / 2), (2 * X + 0.4, 0.72, h), dark)
        G.bev(B.build(), 0.08)
        H = K.SB("wl_r_herb")
        for x, c in ((-4.6, "#c88a9c"), (-3.5, "#e0b65c"), (2.9, "#a48ac0"), (4.0, "#e0b65c")):
            K.herbs(H, x, -3.2, CEIL - 0.62, 0.9, c)
        H.build()
        L = K.SB("wl_r_lamp")                                                             # 양옆 들보에 매단 둥근 등 (가운데 글씨판을 가리지 않게)
        for lx, ly, lz in ((4.7, 5.2, CEIL - 1.35), (-5.95, 1.0, CEIL - 1.55)):
            lamp(L, lx, ly, lz)
        L.build(shadows=False)
    # ---------------- 빛: 난로 (주황, 숨 쉬듯 48 반복) + 얼굴 채움
    f = S.point((4.3, -3.7, 2.0), "#ffa45c", 210.0, 1.0)
    if f is not None:
        K.drive(f.data, "energy", "210*(1+0.05*sin(frame*2*pi*3/48)+0.03*sin(frame*2*pi*5/48+1.3))")
    k = G.area((1.0, 6.4, CEIL - 1.3), "#ffe6c4", 560.0, size=6.0)
    k.data.specular_factor = 0.25
    for y, e in ((-1.6, 200.0), (20.6, 420.0), (33.0, 420.0)):
        a = G.area((0.0, y, CEIL - 1.2), "#ffe2c0", e, size=6.0)
        a.data.use_shadow, a.data.specular_factor = False, 0.1
    G.front_fill("#fff2e6", 0.6 if past else 0.7)
    S.sun(0.45, 14.0, 180.0, "#ffdcb8", 20.0, False).data.specular_factor = 0.0


def lamp(L, lx, ly, lz):
    K.cyl(L, (lx, ly, lz + 0.35), (0, 0, 1), 0.08, 1.0, K.iron(), sides=16)
    K.loft(L, [K.oval(lx, ly, lz + z, r, r, 32) for r, z in ((0.5, 0.2), (0.46, 0.3), (0.2, 0.46), (0.08, 0.5))], K.iron())
    K.ball(L, (lx, ly, lz), 0.42, 0.42, 0.42, G.glow("#ffdca0", 1.1), 32, 18)


def emit_n(past):
    return 0.05


def posts(s, ys, m):
    B = G.Batch("wl_r_posts")
    for y in ys:
        B.box((s * (X - 0.05), y, CEIL / 2), (0.66, 0.56, CEIL), m)
    G.bev(B.build(), 0.07)


def wain(st, rng, axis, face, n, a0, a1, skip=()):
    """벽 아래 둥근 막돌 세 줄 (반쯤 파묻힘) + 굵은 나무 턱."""
    h0 = 0.0
    B = G.Batch("wl_r_wain")
    for j, h in enumerate((0.78, 0.7, 0.62)):
        a = a0
        k = rng.randint(0, 3)
        while a < a1 - 0.3:
            w = min(rng.uniform(0.9, 1.5), a1 - a)
            if a1 - a - w < 0.5:
                w = a1 - a
            d = 0.44 + 0.05 * ((k + j) % 3)
            c, s = a + w / 2, (w - 0.07, d, h - 0.07)
            ctr = (c, face + n * (d / 2 - 0.2), h0 + h / 2) if axis == "x" else (face + n * (d / 2 - 0.2), c, h0 + h / 2)
            B.box(ctr, s if axis == "x" else (s[1], s[0], s[2]), st[k % 4])
            a += w
            k += rng.choice((1, 2, 3))
        h0 += h
    for o in G.bev(B.build(), 0.14):
        o.modifiers["bevel"].segments = 4
        for p in o.data.polygons:
            p.use_smooth = True
    L = a1 - a0
    c = (a0 + a1) / 2
    if axis == "x":
        K.rbox("wl_r_rail", (c, face + n * 0.12, h0 + 0.12), (L + 0.1, 0.7, 0.26), K.wood("mid"), bevel=0.08)
    else:
        K.rbox("wl_r_rail", (face + n * 0.12, c, h0 + 0.17), (0.7, L + 0.1, 0.26), K.wood("mid"), bevel=0.08)


def hearth(past, st, rng):
    """둥근 돌 벽난로: 아치 돌, 굵은 나무 선반, 위로 좁아지는 굴뚝, 걸린 솥."""
    cx, yf = 4.7, -4.9
    soot = M("wl_soot", "#33262a", 0.95, spec=0.03)
    dep = yf - YB
    ym = (yf + YB) / 2
    # 바닥 돌
    K.rbox("wl_h_base", (cx, ym + 0.35, 0.22), (3.7, dep + 1.1, 0.5), st[1], bevel=0.14, seg=4)
    # 양 기둥 돌
    for s in (-1, 1):
        for j, z in enumerate((0.86, 1.6, 2.34)):
            K.lump_stone("wl_h_st", (cx + s * (1.36 + 0.03 * (j % 2)), ym + 0.02 * j, z), (0.86 + 0.08 * (j % 2), dep + 0.06 * (j % 2), 0.72), st[(j * 2 + (s > 0)) % 4], rng)
    # 아치 돌 7개
    for k in range(7):
        a = math.pi * (k + 0.5) / 7
        o = K.rbox("wl_h_ar", (cx + 1.26 * math.cos(a), ym + 0.05 * (k % 2) + 0.04, 2.62 + 0.86 * math.sin(a)), (0.62, dep + 0.06, 0.66), st[(k * 3 + 1) % 4], bevel=0.15, seg=4,
                   rot=(0.0, -a, 0.0))
    B = G.Batch("wl_h_in")
    B.box((cx, YB + 0.24, 2.0), (2.5, 0.4, 3.4), soot)
    B.box((cx, ym - 0.1, 3.72), (2.9, dep - 0.35, 0.72), st[1])
    B.build()
    K.rbox("wl_h_man", (cx, ym + 0.1, 4.2), (3.75, dep + 0.5, 0.42), K.wood("light"), bevel=0.11, seg=4)
    H = K.SB("wl_h_hood")
    rb = []
    for w, d, z in ((1.5, 0.86, 4.35), (1.46, 0.84, 4.8), (1.1, 0.66, 6.2), (0.96, 0.6, 7.2), (0.96, 0.6, CEIL + 0.3)):
        ring = []
        for q in range(36):
            a = 2 * math.pi * q / 36
            c, s = math.cos(a), math.sin(a)
            e = (abs(c) ** 5 + abs(s) ** 5) ** -0.2
            ring.append((cx + w * e * c, YB + 0.1 + d + d * e * s, z))
        rb.append(ring)
    K.loft(H, rb, M("wl_h_plaster", "#dcc09a", 0.95, spec=0.04))
    # 장작과 불
    bark = M("wl_bark", "#7d5236", 0.95, spec=0.04)
    for dx, q in ((-0.42, 1), (0.42, -1)):
        K.capsule(H, (cx + dx - 0.5, -5.75 - 0.2 * q, 0.62), (cx + dx + 0.5, -5.75 + 0.2 * q, 0.66), 0.19, bark, 18)
    K.capsule(H, (cx - 0.55, -5.72, 0.92), (cx + 0.55, -5.66, 0.9), 0.17, bark, 18)
    emb = G.glow("#ff7a30", 1.5)
    for dx, dy in ((-0.7, 0.42), (-0.25, 0.5), (0.3, 0.46), (0.74, 0.38)):
        K.ball(H, (cx + dx, -5.75 + dy, 0.52), 0.18, 0.16, 0.13, emb, 18, 11)
    if past:                                                                              # 옛날에는 솥 대신 긴 부지깽이와 주전자
        K.jug(H, cx - 1.2, -4.5, 0.47, 0.62, "#8f7a66")
    else:
        pot = M("wl_h_pot", "#55505c", 0.5, spec=0.35)
        K.torus(H, (cx, -5.35, 2.78), 0.36, 0.06, pot, "y", 30, 10)
        K.lathe(H, cx, -5.35, K.curve([(0.06, 2.0), (0.36, 2.06), (0.54, 2.3), (0.5, 2.6), (0.44, 2.68)], 4) + [(0.5, 2.72), (0.5, 2.8), (0.3, 2.87), (0.05, 2.9)], pot, 34)
        K.capsule(H, (cx - 1.1, -5.35, 3.16), (cx + 1.1, -5.35, 3.16), 0.07, pot, 14)
    # 선반 위
    z = 4.41
    if past:
        K.jug(H, cx - 1.1, -5.3, z, 0.62, "#a89a86")
        K.mug(H, cx + 0.2, -5.2, z, 0.7, "#c8b89a")
        candle(H, cx + 1.25, -5.2, z)
    else:
        K.jug(H, cx - 1.25, -5.35, z, 0.7, "#6f9a9c", "#f0e2c0")
        K.mug(H, cx - 0.35, -5.15, z, 0.72, "#d9745c")
        K.mug(H, cx + 0.4, -5.2, z, 0.66, "#e8c06a")
        candle(H, cx + 1.3, -5.2, z)
    H.build()
    K.fire(cx, -5.45, 0.66, 0.92, past)


def candle(B, x, y, z):
    K.lathe(B, x, y, [(0.04, z), (0.34, z), (0.38, z + 0.08), (0.3, z + 0.12), (0.17, z + 0.12)], K.iron(), 26)
    K.cyl(B, (x, y, z + 0.05), (0, 0, 1), 0.15, 0.55, M("wl_wax", "#fbf0d8", 0.8, spec=0.1), sides=24)
    K.lathe(B, x, y, K.curve([(0.03, z + 0.6), (0.09, z + 0.7), (0.07, z + 0.84), (0.02, z + 1.0)], 4), G.glow("#ffc860", 2.2), 18)


def shelf(past):
    """침대 위 벽 선반 (화면 오른쪽 뒤)."""
    K.rbox("wl_r_sh", (-4.75, YB + 0.6, 5.0), (2.9, 1.2, 0.24), K.wood("light"), bevel=0.08)
    B = K.SB("wl_r_shb")
    for x in (-5.8, -3.75):
        K.tube(B, [(x, YB - 0.1, 4.1), (x, YB + 0.55, 4.35), (x, YB + 0.95, 4.92)], 0.1, K.iron(), 14, 5)
    z = 5.12
    if past:
        K.jug(B, -4.1, YB + 0.62, z, 0.66, "#a08c74")
        K.loaf_basket(B, -5.4, YB + 0.64, z, 0.72)
    else:
        for i, c in enumerate(("#7fa8a0", "#e8c06a", "#d9745c")):
            K.lathe(B, -5.55 + 0.0 * i, YB + 0.62, bowl(z + 0.2 * i, 0.5 - 0.02 * i), M("wl_bowl%d" % i, c, 0.6, spec=0.2), 32)
        K.jug(B, -4.5, YB + 0.62, z, 0.62, "#c98a5c", "#f0e2c0")
        K.mug(B, -3.75, YB + 0.66, z, 0.68, "#8f86b8")
    B.build()


def bowl(z, r):
    return [(0.03, z), (r * 0.5, z), (r * 0.85, z + r * 0.36), (r, z + r * 0.8), (r * 0.9, z + r * 0.82), (r * 0.7, z + r * 0.4), (0.03, z + r * 0.3)]


def table(past):
    x, y = 0.0, -4.3
    K.rbox("wl_t_top", (x, y, 1.36), (3.0, 1.7, 0.28), K.wood("light"), bevel=0.1, seg=4)
    B = K.SB("wl_t_leg")
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.capsule(B, (x + sx * 1.08, y + sy * 0.5, 1.2), (x + sx * 1.24, y + sy * 0.6, 0.12), 0.16, K.wood("mid"), 18)
        K.capsule(B, (x + sx * 1.18, y - 0.5, 0.52), (x + sx * 1.18, y + 0.5, 0.52), 0.1, K.wood("mid"), 14)
    B.build()


def stool(x, y, h, past):
    """낮은 의자: 도톰한 둥근 판 + 벌어진 다리 넷 (앉는 면 h)."""
    B = K.SB("wl_stool")
    r = 0.86
    K.lathe(B, x, y, [(0.03, h - 0.26), (r - 0.12, h - 0.26), (r, h - 0.17), (r, h - 0.08), (r - 0.09, h), (0.03, h)], K.wood("light"), 40)
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        K.capsule(B, (x + 0.46 * math.cos(a), y + 0.46 * math.sin(a), h - 0.3), (x + 0.72 * math.cos(a), y + 0.72 * math.sin(a), 0.12), 0.13, K.wood("mid"), 16)
    B.build()


def bed(past):
    """짚 침대: 낮은 나무 틀, 도톰한 짚자리, 접힌 두꺼운 조각 이불."""
    x, y0, y1 = -4.65, -6.75, -2.0
    yc = (y0 + y1) / 2
    K.rbox("wl_b_fr", (x, yc, 0.5), (3.1, y1 - y0, 0.56), K.wood("mid"), bevel=0.1)
    K.rbox("wl_b_hd", (x, y0 + 0.12, 1.35), (3.2, 0.34, 2.3), K.wood("light"), bevel=0.16, seg=4)
    B = K.SB("wl_b_lg")
    for sx in (-1, 1):
        for y in (y0 + 0.2, y1 - 0.28):
            K.capsule(B, (x + sx * 1.36, y, 0.16), (x + sx * 1.36, y, 1.05 if y > -3 else 2.6), 0.17, K.wood("dark"), 18)
    straw = [M("wl_straw%d" % i, c, 0.95, spec=0.03) for i, c in enumerate(("#e4bd62", "#d9ae52", "#edcb7a"))]
    K.rbox("wl_b_st", (x, yc + 0.1, 0.98), (2.82, y1 - y0 - 0.5, 0.62), straw[0], bevel=0.24, seg=5)
    rr = random.Random(8)
    for k in range(22):                                                                   # 가장자리로 삐져나온 굵은 짚 뭉치
        s = 1 if k % 3 else -1
        y = y0 + 0.7 + (k % 11) * 0.36
        a = rr.uniform(-0.5, 0.5)
        c = (x + s * 1.33, y, 0.92 + 0.14 * (k % 3))
        K.capsule(B, (c[0], c[1] - 0.22, c[2]), (c[0] + s * 0.1, c[1] + 0.22, c[2] + 0.2 * a), 0.09, straw[k % 3], 12)
    B.build()
    K.rbox("wl_b_pl", (x, y0 + 1.0, 1.52), (2.1, 1.05, 0.56), M("wl_pillow", "#f6ead0", 0.95, spec=0.04), bevel=0.26, seg=5, rot=(math.radians(12), 0, 0))
    if past:
        K.rbox("wl_b_q1", (x, -3.3, 1.42), (2.96, 1.7, 0.36), M("wl_blanket_p", "#b89a78", 0.95, spec=0.04), bevel=0.17, seg=5)
        K.rbox("wl_b_q2", (x, -3.34, 1.72), (2.8, 1.56, 0.32), M("wl_blanket_p2", "#cdb48e", 0.95, spec=0.04), bevel=0.15, seg=5)
    else:
        cols = ("#c85f52", "#f0d9a4", "#5f8f8a", "#e2a24c", "#8b6fa0")
        for k, (w, d, z) in enumerate(((3.0, 1.9, 1.45), (2.9, 1.78, 1.83), (2.8, 1.66, 2.2))):     # 세 겹으로 접힌 이불
            K.rbox("wl_b_q%d" % k, (x, -3.3, z), (w, d, 0.44), K.quilt_mat("wl_quilt%d" % k, cols[k:] + cols[:k], 0.74, (x - 0.37, -3.3 - 0.37)), bevel=0.2, seg=5)


def door(lk, past, st, rng):
    """안쪽에서 본 둥근 참나무 문. 경첩은 y 1.8 (뒤쪽), 앞쪽 끝이 방 안으로 열림."""
    ang = 78.0 if lk.get("open") else 13.0 if lk.get("ajar") else 0.0
    px = -X - 0.28
    planks = G.planks("wl_door_oak", ("#8a5a34", "#7f5230", "#96643c"), 0.86, rough=0.8, off=0.0, axis="y")
    B = K.SB("wl_dr")
    K.arch_slab(B, 2 * DR - 0.1, DZ, 0.42, M("wl_oak", K.OAK, 0.8, spec=0.1), z0=0.06)
    L = 2 * DR - 0.1
    obs = B.build()
    P2 = G.Batch("wl_dr_pl")                                                               # 굵은 널 다섯 장 (면마다 앞으로 0.06 도드라짐)
    n = 5
    for k in range(n):
        w = (L - 0.5) / n
        a, b = 0.25 + k * w, 0.25 + (k + 1) * w
        r = L / 2 - 0.25
        top = min(DZ + math.sqrt(max(0.0, r * r - (q - L / 2) ** 2)) for q in (a + 0.04, b - 0.04))
        P2.box((0.2, (a + b) / 2, (0.3 + top) / 2), (0.2, w - 0.08, top - 0.3), M("wl_oak%d" % (k % 3), (K.OAK, "#96643c", "#805330")[k % 3], 0.8, spec=0.1))
    obs += G.bev(P2.build(), 0.05)
    I = K.SB("wl_dr_iron")
    for z in (1.7, 5.0):                                                                   # 굵은 무쇠 띠 두 줄
        K.capsule(I, (0.32, 0.2, z), (0.32, L - 0.55, z), 0.17, K.iron(), 18)
        K.ball(I, (0.32, L - 0.5, z), 0.16, 0.3, 0.3, K.iron(), 24, 14)
        for y in (0.7, 1.9, 3.1):
            K.ball(I, (0.46, y, z), 0.12, 0.14, 0.14, M("wl_iron2", "#6a6672", 0.5, spec=0.4), 18, 11)
    K.ball(I, (0.32, L - 0.62, 3.5), 0.14, 0.3, 0.36, K.iron(), 24, 14)
    K.torus(I, (0.52, L - 0.62, 3.2), 0.3, 0.08, K.iron(), "x", 34, 12)                      # 고리 손잡이
    if ang > 0.0:                                                                          # 바깥 면: 무쇠 띠와 열린 자물쇠
        for z in (1.7, 5.0):
            K.capsule(I, (-0.24, 0.2, z), (-0.24, L - 0.35, z), 0.17, K.iron(), 18)
        K.ball(I, (-0.22, L - 0.8, 4.05), 0.16, 0.24, 0.3, K.iron(), 22, 13)
        K.torus(I, (-0.44, L - 0.8, 3.98), 0.2, 0.07, K.iron(), "x", 30, 12)
        K.lock(I, -0.62, L - 0.8, 2.85, 0.6, "#d9a441", "#f3cf7a", yaw=90.0)
    obs += I.build()
    for o in obs:
        o.location = (px, DY - DR + 0.05, 0.0)
        o.rotation_euler = (0, 0, -math.radians(ang))
    # 문 둘레 돌
    for s in (-1, 1):
        for j in range(6):
            z = 0.46 + 0.89 * j
            K.lump_stone("wl_dr_js", (-X + 0.07, DY + s * (DR + 0.43 + 0.03 * (j % 2)), z), (0.52, 0.72 + 0.1 * (j % 2), 0.84), st[(j * 3 + (s > 0)) % 4], rng)
    for k in range(9):
        a = math.pi * (k + 0.5) / 9
        K.rbox("wl_dr_as", (-X + 0.02 + 0.03 * (k % 2), DY + (DR + 0.4) * math.cos(a), DZ + (DR + 0.4) * math.sin(a) + 0.1), (0.52, 0.76, 0.86), st[(k * 3 + 2) % 4], bevel=0.17, seg=4,
               rot=(a, 0.0, 0.0))
    if ang <= 0.0:
        return
    # 문밖: 밤 돌마당과 마을 불빛
    ng = M("wl_o_gr", "#7a7a90" if past else "#5a6aa4", 0.95, spec=0.03)
    B = G.Batch("wl_o_g")
    B.box((-X - 41.0, DY - 20.0, -0.75), (80.4, 150.0, 1.0), ng)
    B.build()
    O = K.SB("wl_o_h")
    hm = [K.sky_glow("wl_o_hs%d%d" % (i, past), c, 1.0) for i, c in enumerate(("#3a4684", "#46528f") if not past else ("#5c5c78", "#686884"))]
    wm = K.sky_glow("wl_o_win", "#ffd27a", 1.5)
    for i, (y, w, h) in enumerate(((-37.0, 7.0, 6.6), (-28.4, 6.2, 5.8), (-20.6, 6.6, 7.2), (-12.6, 6.4, 6.0), (-5.0, 6.0, 6.0), (3.6, 6.6, 7.0), (12.0, 6.4, 6.2), (20.0, 6.0, 7.2), (28.0, 6.4, 6.4))):
        x = -30.0 - (i % 2) * 1.5
        K.loft(O, [[(x, y - w / 2, -0.3), (x, y + w / 2, -0.3), (x, y + w / 2, h), (x, y - w / 2, h)], [(x - 4, y - w / 2, -0.3), (x - 4, y + w / 2, -0.3), (x - 4, y + w / 2, h), (x - 4, y - w / 2, h)]], hm[i % 2])
        K.loft(O, [K.oval(x - 2, y, h + q, r * 0.55, r, 4) for r, q in ((w * 0.8, -0.05), (0.2, 3.6))], hm[1 - i % 2])
        K.rbox("wl_o_w", (x + 0.06, y + 0.7, 2.9), (0.2, 1.5, 1.7), wm, bevel=0.05)
    wl = M("wl_o_wall%d" % past, "#8a8698" if past else "#7480b4", 0.95, spec=0.03)              # 가까운 낮은 돌담 (둥근 돌)
    for k in range(30):
        y = -34.0 + 2.1 * k
        K.ball(O, (-X - 15.0, y, 0.35 + 0.1 * (k % 3)), 0.9, 1.25, 0.85, wl, 24, 14)
    O.build(shadows=False)
    S.point((-X - 3.0, DY + 1.0, 5.0), "#a8bcff" if not past else "#d8d0d0", 160.0, 1.0)


def front(past, wall, dark, mid, light, st, rng):
    B = G.Batch("wl_r_front")
    B.box((0.0, YF + 0.4, CEIL / 2), (2 * X + 0.1, 0.8, CEIL + 0.3), wall)
    B.build()
    B = G.Batch("wl_r_front2")
    for x in (-6.3, 6.3):
        B.box((x, YF - 0.08, CEIL / 2), (0.5, 0.42, CEIL), dark)
    B.box((0.0, YF - 0.05, 7.9), (2 * X, 0.5, 0.56), dark)
    G.bev(B.build(), 0.07)
    K.rbox("wl_f_cb", (0.0, YF - 0.8, 1.3), (7.4, 1.5, 2.6), mid, bevel=0.1)
    K.rbox("wl_f_ct", (0.0, YF - 0.84, 2.7), (7.7, 1.72, 0.26), light, bevel=0.09)
    for k in range(4):
        K.rbox("wl_f_cd", (-2.7 + 1.8 * k, YF - 1.55, 1.34), (1.56, 0.2, 2.0), light, bevel=0.08)
    K.rbox("wl_f_sh", (0.0, YF - 0.55, 5.4), (6.4, 1.1, 0.24), light, bevel=0.08)
    B = K.SB("wl_f_th")
    for k in range(4):
        K.ball(B, (-2.7 + 1.8 * k + (0.5 if k % 2 == 0 else -0.5), YF - 1.7, 1.7), 0.12, 0.12, 0.12, K.iron(), 18, 11)
    for x in (-2.7, 2.7):
        K.tube(B, [(x, YF + 0.1, 4.55), (x, YF - 0.5, 4.8), (x, YF - 0.9, 5.32)], 0.1, K.iron(), 14, 5)
    cs = ("#b8a488", "#cbb898", "#a08c74", "#d8c8a8") if past else ("#d9745c", "#7fa8a0", "#e8c06a", "#8f86b8")
    for i, x in enumerate((-2.5, -0.9, 0.7, 2.3)):
        K.jug(B, x, YF - 0.6, 5.52, 0.62 + 0.05 * (i % 2), cs[i]) if i % 2 else K.mug(B, x, YF - 0.6, 5.52, 0.86, cs[i])
        K.lathe(B, x, YF - 0.85, bowl(2.83, 0.52), M("wl_fb%s" % cs[(i + 1) % 4][1:], cs[(i + 1) % 4], 0.6, spec=0.2), 32)
    B.build()
