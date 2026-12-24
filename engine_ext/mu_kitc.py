# -*- coding: utf-8 -*-
"""24편 "무인도에 라이벌과 단둘이 떨어졌다" 세트C 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 배·학교·동네·상표의 디자인을 따르지 않음. 글씨·로고 없음.
render/ 에 복사해서 setlib/mu_deck·mu_hall·mu_alley·mu_class 가 import 한다. import 되면 LOOKS 에 룩을 등록한다.

룩: mu_deck_storm(폭풍 밤바다) mu_deck_day(맑은 아침) mu_hall_day mu_alley_dusk(노을 회상) mu_class_day
움직임(파도)은 프레임 번호 드라이버라 어느 프레임부터 렌더해도 이어진다 (48프레임 반복).
반짝임 방지: 바닥·벽돌 무늬는 재질 안에서 색만 바꿈. 붙는 부품은 0.04 이상 띄우거나 파묻음. 반투명 재질 없음.
"""
import math

import cl_kit as C
import dr_kita as A
import dr_kitb as D
import sets as S

M, glow, ball, cyl, light, area, loft, oval, rbox = C.M, C.glow, C.ball, C.cyl, C.light, C.area, C.loft, C.oval, C.rbox
Batch, SB, Nodes, tile_mat, window_frame = C.Batch, C.SB, C._Nodes, C.tile_mat, C.H.window_frame
cached, front_fill, ceil_mat, cut, wall_open, capsule, pot_plant, ss = A.cached, A.front_fill, A.ceil_mat, A.cut, A.wall_open, A.capsule, A.pot_plant, A.ss
grid_mesh, steps, drive, puff = D.grid_mesh, D.steps, D.drive, D.puff

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))

S.LOOKS["mu_deck_storm"] = dict(
    exposure=0.34, sat=1.08, contrast=0.07, lift=(0.0, 0.004, 0.014),
    bloom=0.4, bloom_threshold=0.86, bloom_size=0.6,
    haze=dict(color="#33527c", start=45.0, scale=170.0, max=0.85), dof=_DOF,
    sun=dict(energy=2.0, elev=46.0, az=34.0, color="#cfe0ff", angle=4.0),
    ambient=dict(color="#6482bc", strength=0.72), sea="storm", night=True, no_stars=True, lights=1.0,
    sky=[(-0.2, "#35547e"), (0.0, "#33527c"), (0.1, "#294467"), (0.35, "#1b2f52"), (1.0, "#111d3a")],
    clouds=[(0.3, "#2a4168"), (0.56, "#5f7ba6")])
S.LOOKS["mu_deck_day"] = dict(
    exposure=0.04, sat=1.1, contrast=0.05, lift=(0.004, 0.002, 0.0),
    bloom=0.26, bloom_threshold=0.93, bloom_size=0.5,
    haze=dict(color="#dcecf2", start=80.0, scale=280.0, max=0.72), dof=_DOF,
    sun=dict(energy=2.9, elev=40.0, az=40.0, color="#ffeccb", angle=2.0),
    ambient=dict(color="#b6caee", strength=0.7), sea="day",
    sky=[(0.0, "#fdf0dc"), (0.07, "#d0eaf6"), (0.28, "#7cc2f2"), (0.8, "#3f92e2")],
    clouds=[(0.5, "#e6eef4"), (0.75, "#ffffff")])
S.LOOKS["mu_hall_day"] = dict(
    exposure=0.1, sat=1.07, contrast=0.05, lift=(0.004, 0.002, 0.0),
    bloom=0.3, bloom_threshold=0.93, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=3.4, elev=38.0, az=152.0, color="#ffe8bf", angle=2.0),
    ambient=dict(color="#d4dcec", strength=0.72),
    sky=[(0.0, "#eaf5fa"), (0.1, "#c4e6f8"), (0.35, "#86c6f0"), (0.8, "#569ee4")],
    clouds=[(0.5, "#e6eff6"), (0.75, "#ffffff")])
S.LOOKS["mu_alley_dusk"] = dict(
    exposure=0.14, sat=1.06, contrast=0.05, lift=(0.012, 0.005, 0.0),
    bloom=0.42, bloom_threshold=0.86, bloom_size=0.62,
    haze=dict(color="#f8b48a", start=38.0, scale=130.0, max=0.62), dof=_DOF,
    sun=dict(energy=2.7, elev=27.0, az=50.0, color="#ffc08a", angle=3.0),
    ambient=dict(color="#a894c8", strength=0.76), lights=1.0,
    sky=[(0.0, "#ffdc9a"), (0.08, "#ffb87c"), (0.22, "#f28e80"), (0.45, "#b072a8"), (1.0, "#5a4c94")],
    clouds=[(0.5, "#f0a08c"), (0.75, "#ffdcb4")])
S.LOOKS["mu_class_day"] = dict(
    exposure=0.1, sat=1.07, contrast=0.05, lift=(0.006, 0.003, 0.0),
    bloom=0.3, bloom_threshold=0.93, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=3.5, elev=33.0, az=74.0, color="#ffe6bc", angle=2.0),
    ambient=dict(color="#d6dcea", strength=0.72),
    sky=[(0.0, "#eaf5fa"), (0.1, "#c4e6f8"), (0.35, "#86c6f0"), (0.8, "#569ee4")],
    clouds=[(0.5, "#e6eff6"), (0.75, "#ffffff")])


def bev(obs, w=0.05, seg=2):
    """상자만 담은 Batch 결과의 모서리를 둥글림."""
    for o in obs:
        md = o.modifiers.new("bevel", "BEVEL")
        md.width, md.segments, md.limit_method = w, seg, "ANGLE"
    return obs


def smooth(obs, ang=38):
    """둥근 옆면은 매끈하게, 각진 모서리는 또렷하게."""
    for ob in obs:
        for p in ob.data.polygons:
            p.use_smooth = True
        ob.modifiers.new("es", "EDGE_SPLIT").split_angle = math.radians(ang)
    return obs


def planks(name, cols, w, rough=0.55, off=0.0, axis="x", seam=None):
    """넓은 나무 널: 널마다 색만 조금 다름. seam 색을 주면 굵은(0.09) 이음선."""
    def mk(nm):
        n = Nodes(nm, rough, 0.3)
        q = n.math("DIVIDE", n.math("SUBTRACT", n.x if axis == "x" else n.y, off), w)
        i = n.math("FLOOR", q)
        a = n.math("GREATER_THAN", n.math("FLOORED_MODULO", i, 2.0), 0.5)
        b = n.math("GREATER_THAN", n.math("FLOORED_MODULO", i, 3.0), 1.5)
        col = n.mix(b, n.mix(a, cols[0], cols[1]), cols[2])
        if seam:
            f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", q, 1.0), 0.5))
            col = n.mix(n.math("GREATER_THAN", f, 0.5 - 0.045 / w), col, seam)
        return n.done(col)
    return cached(name, mk)


def brick_mat(name, cols, mortar, w=2.0, h=0.9, g=0.1, axis="x"):
    """큰 벽돌 (한 줄씩 반 칸 어긋남, 굵은 줄눈, 재질 안에서만)."""
    def mk(nm):
        n = Nodes(nm, 0.92, 0.15)
        v = n.math("DIVIDE", n.z, h)
        row = n.math("FLOOR", v)
        u = n.math("ADD", n.math("DIVIDE", n.x if axis == "x" else n.y, w), n.math("MULTIPLY", n.math("FLOORED_MODULO", row, 2.0), 0.5))
        k = n.math("ADD", n.math("FLOOR", u), n.math("MULTIPLY", row, 3.0))
        a = n.math("GREATER_THAN", n.math("FLOORED_MODULO", k, 5.0), 2.5)
        b = n.math("LESS_THAN", n.math("FLOORED_MODULO", k, 7.0), 1.5)
        col = n.mix(b, n.mix(a, cols[0], cols[1]), cols[2])
        for q, s in ((u, w), (v, h)):
            f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", q, 1.0), 0.5))
            col = n.mix(n.math("GREATER_THAN", f, 0.5 - g / s / 2), col, mortar)
        return n.done(col)
    return cached(name, mk)


def ocean(name, level, cols, amp, foam):
    """배를 둘러싼 바다 한 장. z = Σ A cos(위상 - wt) 를 cos/sin 모양 키로 나눠 48프레임에 정확히 이어지게 흐름.
    cols (먼 색, 가까운 색, 물마루 색, 거품 색), foam (거품이 시작하는 높이 / 다 하얘지는 높이, amp 배수)."""
    xs = steps((-1200, -300, 150), (-300, -110, 19), (-110, 110, 2.0), (110, 300, 19), (300, 1200, 150))
    ys = steps((-1800, -500, 200), (-500, -190, 20), (-190, 70, 1.7), (70, 300, 23), (300, 1200, 150))
    n = Nodes(name, 0.36, 0.4)

    def ramp(v, a, b):
        r = n.nt.nodes.new("ShaderNodeMapRange")
        r.interpolation_type = "SMOOTHSTEP"
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = a, b
        n.nt.links.new(v, r.inputs["Value"])
        return r.outputs["Result"]
    col = n.mix(ramp(n.y, -240.0, -30.0), cols[0], cols[1])
    col = n.mix(ramp(n.z, level - 0.2 * amp, level + 1.25 * amp), col, cols[2])
    near = n.math("MULTIPLY", ramp(n.y, -165.0, -110.0), ramp(n.math("ABSOLUTE", n.x), 100.0, 70.0))      # 아주 먼 곳엔 거품 없음
    col = n.mix(n.math("MULTIPLY", ramp(n.z, level + foam[0] * amp, level + foam[1] * amp), near), col, cols[3])
    ob = grid_mesh(name, xs, ys, lambda x, y: level, n.done(col))

    def env(x, y):
        return (1 - ss((-y - 110.0) / 75.0)) * (1 - ss((abs(x) - 70.0) / 38.0)) * (1 - ss((y - 45.0) / 24.0))
    main = lambda x, y: 2 * math.pi * y / 21.0 + 1.5 * math.sin(x * 0.055 + 0.4) + 0.5 * math.sin(x * 0.12 + 2.0)      # noqa: E731
    big = lambda x, y: 0.72 + 0.34 * math.sin(x * 0.13 + y * 0.07) + 0.18 * math.sin(x * 0.23 - y * 0.11 + 1.0)          # noqa: E731
    waves = ((1, big, main), (2, lambda x, y: 0.26 * big(x, y), lambda x, y: 2 * main(x, y)),
             (1, lambda x, y: 0.22, lambda x, y: 0.26 * y + 0.24 * x))
    ob.shape_key_add(name="Basis")
    base = [tuple(v.co) for v in ob.data.vertices]
    for i, (h, a, ph) in enumerate(waves):
        for fn in ("cos", "sin"):
            sk = ob.shape_key_add(name="%s%d" % (fn, i))
            sk.slider_min = -1.0
            g = getattr(math, fn)
            co = []
            for (x, y, z) in base:
                e = env(x, y)
                co += [x, y, z + (amp * e * a(x, y) * g(ph(x, y)) if e > 0 else 0.0)]
            sk.data.foreach_set("co", co)
            drive(sk, "value", "%s(frame*2*pi*%d/48)" % (fn, h))
    return ob


def lifebuoy(B, c, axis="y", R=0.95, r=0.27, side=1):
    """주황 구명환 (흰 띠 4개, 글씨 없음). axis: 구멍이 뚫린 방향. 띠는 같은 도넛의 색만 다른 조각이라 겹침 없음."""
    org, wh = M("mu_buoy_o", "#f4712c", 0.5), M("mu_buoy_w", "#fbf7ee", 0.5)
    seg, rg = 48, 14

    def P(i, k):
        a, b = 2 * math.pi * i / seg, 2 * math.pi * k / rg
        u, v, w = (R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)
        return (c[0] + u, c[1] - w, c[2] + v) if axis == "y" else (c[0] + w, c[1] + u, c[2] + v)
    for m, test in ((org, lambda i: (i + 3) % 12 >= 4), (wh, lambda i: (i + 3) % 12 < 4)):
        vs, fs = B.parts.setdefault(m, ([], []))
        for i in range(seg):
            if test(i):
                for k in range(rg):
                    o = len(vs)
                    vs += [P(i, k), P(i + 1, k), P(i + 1, k + 1), P(i, k + 1)]
                    fs.append((o, o + 1, o + 2, o + 3))


def weld(obs):
    """조각난 매끈한 면을 붙임 (SB 로 만든 도넛)."""
    for ob in obs:
        md = ob.modifiers.new("w", "WELD")
        md.merge_threshold = 0.0008
    return obs


def porthole(B, x, y, z, r, axis, n, on, rim=None):
    """둥근 창: 굵은 테 + 불투명 유리판. 벽 안쪽 면 자리 (x,y), n 바깥 방향."""
    rim = rim or M("mu_port_rim", "#c9a24a", 0.35, spec=0.6)
    g = glow("#ffe0a0", 2.2) if on else M("mu_port_glass", "#5d93b8", 0.2, spec=0.6)
    d = (n, 0.0, 0.0) if axis == "x" else (0.0, n, 0.0)
    cyl(B, (x - d[0] * 0.2, y - d[1] * 0.2, z), d, r + 0.26, 0.4, rim, sides=40)
    cyl(B, (x - d[0] * 0.12, y - d[1] * 0.12, z), d, r, 0.4, g, sides=40)


def out_trees(name, spots):
    """창 밖 둥근 나무 (멀리, 큰 덩어리). spots [(x, y, z, r)]."""
    G = SB(name)
    ms = [M("mu_otree%d" % i, c, 0.9, spec=0.05) for i, c in enumerate(("#7cc07a", "#8cca82", "#6cb470"))]
    for i, (x, y, z, r) in enumerate(spots):
        ball(G, (x, y, z), r, r, r * 0.92, ms[i % 3], 24, 13)
        ball(G, (x + r * 0.7, y + r * 0.2, z - r * 0.35), r * 0.7, r * 0.7, r * 0.62, ms[i % 3], 20, 11)
    G.build(shadows=False)


def desk_set(x, y, chair_y, w=2.7, d=1.9, top=2.6, face=1):
    """학생 책상 + 의자. 학생은 face(+1: +y, 카메라 쪽)를 봄. 앉는 면 1.0, 무릎 자리는 비어 있음."""
    wood, wood2 = M("mu_desk_wood", "#dcae74", 0.5), M("mu_chair_wood", "#cf9c62", 0.55)
    steel, tray = M("mu_desk_steel", "#7d8a98", 0.4, spec=0.5), M("mu_desk_tray", "#98a5b2", 0.5)
    rbox("mu_dtop", (x, y, top - 0.12), (w, d, 0.24), wood, bevel=0.08)
    B = Batch("mu_desk")
    lx, ly = w / 2 - 0.24, d / 2 - 0.26
    for sx in (-1, 1):
        B.box((x + sx * lx, y + face * ly, (top - 0.2) / 2), (0.24, 0.24, top - 0.2), steel)      # ㄷ자 다리: 기둥은 앞쪽에만 (앉은 다리와 안 닿음)
        B.box((x + sx * lx, y - face * 0.12, 0.09), (0.34, 2 * ly + 0.2, 0.24), steel)
        B.box((x + sx * lx, y - face * 0.05, top - 0.28), (0.16, 2 * ly + 0.1, 0.16), steel)
    B.box((x, y + face * ly, top - 1.24), (2 * lx, 0.08, 2.0), tray)               # 앞 가림판 (앉은 다리가 안 보이게 아래까지)
    s = 1.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((x + sx * 0.56, chair_y + sy * 0.46, (s - 0.1) / 2), (0.17, 0.17, s - 0.1), steel)
        B.box((x + sx * 0.56, chair_y - face * 0.74, s + 0.62), (0.17, 0.15, 1.5), steel)
        B.box((x + sx * 0.56, chair_y - face * 0.62, s - 0.16), (0.07, 0.36, 0.14), steel)
    bev(B.build(), 0.035)
    rbox("mu_cseat", (x, chair_y, s - 0.08), (1.6, 1.36, 0.16), wood2, bevel=0.06)
    rbox("mu_cback", (x, chair_y - face * 0.76, s + 1.05), (1.56, 0.26, 0.76), wood2, bevel=0.1)
