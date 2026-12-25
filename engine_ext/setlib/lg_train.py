# -*- coding: utf-8 -*-
"""lg_train: 35편 네온 도시 위를 달리는 열차 지붕 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 지붕 윗면 z=0, 캐릭터 키 약 5)
- 우리 칸: x -5..5, y -14..18 (윗면 평평, 그 바깥은 둥글게 내려감). 앞뒤로 같은 칸이 이어짐 (사이 틈 1.2).
- 앞 무대 [-4.4..4.4, -9..17] 비어 있음. 지붕 장치: 뒤 끝 (±2.9,-12) 낮은 환풍기 두 개 (높이 1.0).
- 도시는 -y 로 물러남 (열차가 카메라 쪽 +y 로 달림). 48프레임에 이음매 없이 반복. 룩 뒤에 +rev 를 붙이면 반대로 흐름.
- 먼 뒤쪽 화면 왼쪽 (30,-250) 에 큰 타워 (흐르지 않음). 48프레임에 한 번 네온 문이 머리 위(z 17)로 지나감.
룩: lg_tr_red / lg_tr_soft / lg_tr_off (불이 뒤에서부터 5→51 프레임에 여덟 묶음으로 꺼지고 별이 떠오름, 60에서 멈춤).
"""
import math
import random

import bpy

import lg_kitc as K
import sets as S

G, M = K.K, K.M
PER, FR = 96.0, 48                                                       # 48프레임에 96 (한 프레임 2)


def build(rng, lk):
    rng = random.Random(3501)
    kind = lk.get("train", "soft")
    sgn = -1 if lk.get("rev") else 1
    roof(kind)
    rail(kind, sgn)
    city(kind, rng, sgn)
    tower(kind)
    if kind == "off":
        stars(rng)
    # ---------------- 빛: 얼굴 채움 + 뒤쪽 테두리 빛
    G.front_fill("#fff4ee", 0.62).data.specular_factor = 0.0
    S.sun(0.5, 18.0, 180.0, "#fff0ec", 20.0, False).data.specular_factor = 0.0                        # 반대 방향에서 볼 때의 얼굴
    rim = {"red": "#ff8a90", "soft": "#ffb8d8", "off": "#9cc4ff"}[kind]
    for az in (142.0, -142.0):
        s = S.sun(0.55, 30.0, az, rim, 8.0, False)
        s.data.specular_factor = 0.2


# ------------------------------------------------------------------ 열차
def roof_mat(kind):
    c = {"red": ("#5a4a78", "#665486", "#ff6a74"), "soft": ("#56609a", "#626ca8", "#f0a0d0"), "off": ("#46548e", "#505f9c", "#7cc0f0")}[kind]

    def mk(nm):
        n = K.Nodes(nm, 0.8, 0.12)
        i = n.math("FLOORED_MODULO", n.math("FLOOR", n.math("DIVIDE", n.math("ADD", n.y, 14.6), 4.0)), 2.0)
        col = n.mix(i, c[0], c[1])
        ax = n.math("ABSOLUTE", n.x)
        col = n.mix(n.math("MULTIPLY", K.ramp01(n, ax, 2.4, 5.2), 0.34 if kind != "off" else 0.16), col, c[2])                 # 가장자리로 갈수록 네온이 비친 젖은 빛
        col = n.mix(n.math("LESS_THAN", n.math("ABSOLUTE", n.math("SUBTRACT", ax, 3.3)), 0.16), col, "#8e98cc" if kind != "red" else "#a08cb4")
        return n.done(col)
    return K.cached("lg_roof_" + kind, mk)


def body(B, y0, y1, m):
    """둥근 어깨를 가진 긴 몸통 (y 방향)."""
    prof = [(-5.0, 0.0), (5.0, 0.0)] + [(5.0 + 1.15 * math.sin(a), -1.15 + 1.15 * math.cos(a)) for a in (math.pi / 2 * k / 10 for k in range(1, 11))] + \
           [(6.15, -5.6), (-6.15, -5.6)] + [(-5.0 - 1.15 * math.cos(a), -1.15 + 1.15 * math.sin(a)) for a in (math.pi / 2 * k / 10 for k in range(0, 10))]
    prof = prof[::-1]
    r = []
    for y, q in ((y0, 0.35), (y0 + 0.12, 0.12), (y0 + 0.35, 0.0), (y1 - 0.35, 0.0), (y1 - 0.12, 0.12), (y1, 0.35)):
        r.append([(x * (1 - q / 6.0), y, z - q * (1 if z > -1.2 else 0)) for x, z in prof])
    K.loft(B, r, m)


def roof(kind):
    m = roof_mat(kind)
    B = K.SB("lg_t_body")
    dk = M("lg_t_joint", "#252b52", 0.8, spec=0.1)
    L = 32.0
    cars = [(-14.0 + (L + 1.2) * k, 18.0 + (L + 1.2) * k) for k in range(-6, 3)]
    for a, b in cars:
        body(B, a, b, m)
        K.rbox("lg_t_gap", (0.0, b + 0.6, -3.2), (9.4, 1.6, 4.6), dk, bevel=0.2)
    for o in B.build():
        md = o.modifiers.new("es", "EDGE_SPLIT")
        md.split_angle = math.radians(40)
    E = K.SB("lg_t_strip")                                               # 어깨의 굵은 네온 띠
    for a, b in cars:
        for s in (-1, 1):
            K.capsule(E, (s * 5.86, a + 0.9, -0.36), (s * 5.86, b - 0.9, -0.36), 0.2, K.neon(0 if kind != "soft" else 1, kind, 7, 1.15), 16)
    E.build(shadows=False)
    U, Fm = M("lg_t_unit", "#7c86b8" if kind != "red" else "#8a7ea6", 0.6, spec=0.3), M("lg_t_fan", "#3a4274", 0.7, spec=0.2)
    F = K.SB("lg_t_fan")
    for a, b in cars:
        for y in ((a + 2.0, b - 2.0) if a != -14.0 else (a + 2.0,)):
            for s in (-1, 1):
                K.rbox("lg_t_ac", (s * 2.9, y, 0.45), (2.7, 2.3, 1.1), U, bevel=0.24, seg=4)
                K.torus(F, (s * 2.9, y, 1.03), 0.72, 0.13, Fm, "z", 40, 12)
                K.ball(F, (s * 2.9, y, 1.02), 0.3, 0.3, 0.14, Fm, 24, 12)
    F.build()


def rail(kind, sgn):
    """고가 철로: 넓은 바닥과 낮은 벽(움직임이 안 보이는 통짜) + 뒤로 물러나는 등불 기둥과 네온 문."""
    dk, md = M("lg_v_deck", "#262d58", 0.9, spec=0.08), M("lg_v_wall", "#3c457c", 0.85, spec=0.1)
    B = G.Batch("lg_v_deck")
    B.box((0.0, -70.0, -7.4), (19.0, 420.0, 1.6), dk)
    for s in (-1, 1):
        B.box((s * 9.3, -70.0, -6.4), (0.9, 420.0, 2.6), md)
    B.build()
    P = K.SB("lg_v_post")
    for k in range(6):
        y = 8.0 + 16.0 * k
        for s in (-1, 1):
            K.capsule(P, (s * 9.3, y, -5.4), (s * 9.3, y, 1.0), 0.26, md, 16)
            K.ball(P, (s * 9.3, y, 1.5), 0.62, 0.62, 0.62, K.neon(k % 2 * 2, kind, 6), 26, 15)
    for s in (-1, 1):                                                   # 네온 문
        K.capsule(P, (s * 11.4, 0.0, -9.0), (s * 11.4, 0.0, 13.4), 0.8, md, 22)
    n = 20
    K.tube(P, [(11.4 * math.cos(math.pi * k / n), 0.0, 13.4 + 4.6 * math.sin(math.pi * k / n)) for k in range(n + 1)], 0.8, md, 20, 2)
    K.tube(P, [(10.3 * math.cos(math.pi * k / n), 0.35, 13.4 + 3.6 * math.sin(math.pi * k / n)) for k in range(n + 1)], 0.36, K.neon(1, kind, 5), 16, 2)
    flow(P.build(shadows=False), sgn, range(-4, 2))


def flow(obs, sgn, copies):
    """한 마디(길이 PER)를 앞뒤로 복사해 48프레임 동안 PER 만큼 흐르게."""
    allo = []
    for ob in obs:
        for k in copies:
            o = ob if k == copies[0] else ob.copy()
            if o is not ob:
                S._link(o)
            allo.append((o, PER * k))
    for o, y in allo:
        o.location[1] = y
        o.visible_shadow = False
    K.V.scroll([o for o, _ in allo], PER * sgn, FR)


# ------------------------------------------------------------------ 도시
def tower_block(B, W, x, y, w, d, h, kind, i, rng, near):
    """둥근 모서리 빌딩 하나: 큼직한 창, 지붕 네온 테."""
    z0, s = -40.0, (1 if x > 0 else -1)
    m = M("lg_c_b%d%s" % (i % 5, kind), {"red": ("#46264e", "#502850", "#3c2248", "#562c54", "#44305c"), "soft": ("#4a4a8c", "#56509a", "#444484", "#5e58a0", "#4c5c98"), "off": K.NAVY}[kind][i % 5], 0.85, spec=0.12)
    B.box((x, y, (z0 + h) / 2), (w, d, h - z0), m)
    B.box((x, y, h + 0.3), (w + 0.9, d + 0.9, 0.9), m)
    g = i % 6
    a, off = K.neon(i, kind, g), M("lg_c_w0" + kind, {"red": "#6a3058", "soft": "#6a66a8", "off": "#3e4a88"}[kind], 0.7, spec=0.2)
    pw, ph = 3.4, 2.6
    def face(n, u0, put):
        c = max(1, int((u0 - 1.6) // 5.2))
        for j in range(20):
            z = h - 3.4 - 5.0 * j
            if z < -24.0:
                break
            for q in range(c):
                u = (q - (c - 1) / 2) * 5.2
                put(u, z, a if rng.random() < 0.58 else off)
    face(0, d, lambda u, z, mm: W.box((x - s * w / 2, y + u, z), (0.3, pw, ph), mm))
    face(1, w, lambda u, z, mm: W.box((x + u, y + d / 2, z), (pw, 0.3, ph), mm))
    if not near:
        face(2, w, lambda u, z, mm: W.box((x + u, y - d / 2, z), (pw, 0.3, ph), mm))
    # 지붕 네온 테 (안쪽 면과 앞면)
    W.box((x - s * (w / 2 + 0.5), y, h + 0.3), (0.34, d + 0.6, 0.5), a)
    W.box((x, y + d / 2 + 0.5, h + 0.3), (w + 0.6, 0.34, 0.5), a)


def city(kind, rng, sgn):
    B, W, N = G.Batch("lg_c_near"), G.Batch("lg_c_win"), K.SB("lg_c_sign")
    i = 0
    for s in (-1, 1):
        y = -46.0
        for k, (d, h) in enumerate(((14.0, 3.0), (12.0, 8.5), (16.0, -1.5), (13.0, 10.5), (15.0, 5.0), (14.0, 0.5))):       # 가까운 줄: 길이 합 96
            h2 = h if s > 0 else (6.0, -2.0, 11.0, 2.0, 7.5, 3.5)[k]
            dd = d - 2.4
            w = 11.0 + 2.0 * (k % 2)
            tower_block(B, W, s * (15.2 + w / 2 + 1.2 * (k % 3)), y + d / 2 + 0.6, w, dd, h2, kind, i, rng, True)
            i += 1
            y += d + 2.0
        y = -47.0
        for k, h in enumerate((24.0, 33.0, 19.0, 29.0)):                                                      # 뒷줄: 24 씩
            h2 = h if s > 0 else (30.0, 21.0, 34.0, 25.0)[k]
            tower_block(B, W, s * (42.0 + 3.0 * (k % 2)), y + 11.0, 18.0, 17.0, h2, kind, i + 2, rng, False)
            i += 1
            y += 24.0
    # 큼직한 네온 그림 (글자 없음): 별, 고리, 물방울, 마름모
    for s, y, z, q, t in ((1, -22.0, 15.0, 3.8, 0), (-1, -4.0, 16.0, 3.6, 1), (1, 26.0, 13.0, 3.6, 2), (-1, 34.0, 10.0, 3.4, 0)):
        x = s * 31.4
        mm = K.neon((0, 1, 2, 3)[t] + (s > 0), kind, (2, 4, 3, 1)[t])
        K.capsule(N, (s * 34.0, y, z), (s * 31.8, y, z), 0.5, M("lg_c_arm", "#3a3f72", 0.8), 14)
        if t == 0:
            K.star_shape(N, (x, y, z), q, 0.9, mm, "x")
        elif t == 1:
            K.torus(N, (x, y, z), q * 0.86, 0.55, mm, "x", 48, 14)
            K.ball(N, (x, y, z), 0.5, q * 0.42, q * 0.42, K.neon(2, kind, 4), 28, 15)
        else:
            K.star_shape(N, (x, y, z), q, 0.9, mm, "x", n=4, q=0.62)
    G.bev(B.build(), 0.3)
    b = [o for o in bpy.data.objects if o.name.startswith("lg_c_near")]
    flow(b + W.build(shadows=False) + N.build(shadows=False), sgn, range(-4, 2))
    g = {"red": "#6e1c44", "soft": "#6c5c9c", "off": "#222c62"}[kind]
    B = G.Batch("lg_c_ground")
    B.box((0.0, -100.0, -41.0), (900.0, 900.0, 1.0), M("lg_c_gr" + kind, g, 0.95, spec=0.03))
    B.build()


def tower(kind):
    """먼 뒤쪽 큰 타워: 둥근 몸통 세 층, 굵은 네온 고리, 꼭대기 등."""
    x, y = 31.0, -250.0
    c = {"red": ("#5c1c4c", "#782450"), "soft": ("#8468b0", "#9a78ba"), "off": ("#26326c", "#2e3b7a")}[kind]
    a, b = (G.cached("lg_w_%s%d" % (kind, i), lambda nm, i=i: K.no_haze(S.mat(nm, c[i], 0.9, emit=0.35, spec=0.05))) for i in (0, 1))
    B = K.SB("lg_w")
    K.lathe(B, x, y, K.curve([(20.0, -40.0), (19.0, 0.0), (13.0, 26.0), (10.0, 52.0)], 5) + [(0.1, 52.0)], a, 48)
    K.lathe(B, x, y, [(0.1, 51.0), (14.0, 51.5), (17.0, 55.0), (17.0, 60.0), (14.0, 63.0), (0.1, 63.4)], b, 48)
    K.lathe(B, x, y, K.curve([(8.0, 62.0), (6.0, 74.0), (3.0, 88.0), (1.4, 96.0)], 4) + [(0.1, 96.2)], a, 40)
    for r, z, q, i in ((17.4, 57.5, 1.5, 0), (13.6, 27.0, 1.2, 1), (16.9, 12.0, 1.2, 1), (6.6, 74.0, 0.9, 1)):
        mm = K.neon(i, kind, 7, 1.3)
        mm = nohaze_copy(mm, kind)
        K.torus(B, (x, y, z), r, q, mm, "z", 64, 14)
    K.ball(B, (x, y, 99.0), 4.0, 4.0, 4.0, nohaze_copy(K.neon(2 if kind != "red" else 0, kind, 7, 1.4), kind), 32, 18)
    B.build(shadows=False)


def nohaze_copy(m, kind):
    nm = m.name + "_far"
    o = bpy.data.materials.get(nm)
    if o:
        return o
    o = m.copy()                                                        # 드라이버도 함께 복사됨
    o.name = nm
    return K.no_haze(o)


def stars(rng):
    """불이 꺼진 뒤 떠오르는 큼직한 별과 달."""
    def mk(nm, c, e, f0):
        m = S.emit_mat(nm, c, e)
        em = next(n for n in m.node_tree.nodes if n.type == "EMISSION")
        k, mx = (m.node_tree.nodes.new("ShaderNode" + q) for q in ("Value", "Mix"))                # 하늘색에서 별빛으로
        mx.data_type = "RGBA"
        mx.inputs[6].default_value, mx.inputs[7].default_value = S.hexcol("#1f2b66"), S.hexcol(c)
        m.node_tree.links.new(k.outputs[0], mx.inputs[0])
        m.node_tree.links.new(mx.outputs[2], em.inputs["Color"])
        K.drive(k.outputs[0], "default_value", "min(1,max(0,(frame-%d)/22))" % f0)
        return K.no_haze(m)
    ms = [mk("lg_star0", "#fff2c8", 1.5, 26), mk("lg_star1", "#cfe0ff", 1.5, 34)]
    B = K.SB("lg_star")
    for k in range(54):
        a, e = math.radians(-34 + 68 * rng.random()), math.radians(8 + 38 * rng.random())
        r = 1.7 + 0.8 * rng.random() + (0.9 if k % 9 == 0 else 0)
        R = 420.0
        p = (R * math.sin(a) * math.cos(e), -R * math.cos(a) * math.cos(e), R * math.sin(e))
        if k % 3 == 0:
            K.star_shape(B, p, r * 2.0, 1.0, ms[0], "y", n=4, q=0.4)
        else:
            K.ball(B, p, r, r, r, ms[1], 18, 11)
    K.ball(B, (-84.0, -400.0, 128.0), 15.0, 3.0, 15.0, K.sky_glow("lg_moon", "#fff0c4", 1.2), 48, 26)
    B.build(shadows=False)
