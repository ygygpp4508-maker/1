"""dr_sea: 23편 파도치는 바닷가 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 모래사장 y > -6 (평지 z=0, y 22 까지), 그 뒤 -y 로 완만히 내려가 물가는 y -7.5 근처, 바다는 수평선까지.
- 파도: 굵은 물마루가 모래 쪽(+y)으로 천천히 밀려옴. 48프레임 이음매 없는 반복 (프레임 드라이버).
- 빈 무대 [-10..10, -5..16]. 하얀 등대 (-17,-25) 바위섬 위 (화면 오른쪽), 파라솔 (12.6,-1.5) 과 비치볼·깔개 (화면 왼쪽).
- +y 쪽(반대 샷 배경)은 y 26 부터 솟는 모래 언덕과 둥근 덤불.
룩: dr_sea_day (기본) / dr_sea_sunset.
"""
import math
import random

import bpy

import dr_kitb as D
import sets as S

SEA = -0.62
SLOPE = 0.16                                     # y < -4.5 모래 기울기


def ground(x, y):
    z = -SLOPE * max(0.0, -4.5 - y) if y < -4.5 else 0.0
    d = max(0.0, abs(x) - 30.0)
    z += 1.6 * D.smooth01(d / 26.0) * D.smooth01((y + 2.0) / 10.0) * (1 + 0.4 * math.sin(x * 0.11))
    z += (4.6 + 1.5 * math.sin(x * 0.09 + 0.6) + 0.9 * math.sin(x * 0.21)) * D.smooth01((y - 24.0) / 20.0)
    return max(z, -9.0)


def sea(mode):
    """바다 한 장. z = Σ A cos(위상 - wt) 를 cos/sin 모양 키 두 벌로 나눠 정확히 흐르는 물결을 만든다."""
    xs = D.steps((-900, -300, 150), (-300, -90, 15), (-90, 90, 1.8), (90, 300, 15), (300, 900, 150))
    ys = D.steps((-1500, -500, 200), (-500, -160, 20), (-160, -60, 1.6), (-60, -4, 0.7))
    c = {"day": ("#3f98d8", "#36b4d8", "#8fe6de", "#ffffff"), "sunset": ("#6a5aa8", "#b884b0", "#f8bc9c", "#fff0dc")}[mode]
    n = D.Nodes("dr_sea_water_" + mode, 0.38, 0.4)

    def ramp01(v, a, b):
        r = n.nt.nodes.new("ShaderNodeMapRange")
        r.interpolation_type = "SMOOTHSTEP"
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = a, b
        n.nt.links.new(v, r.inputs["Value"])
        return r.outputs["Result"]
    col = n.mix(ramp01(n.y, -75.0, -22.0), c[0], c[1])
    col = n.mix(ramp01(n.y, -20.0, -8.0), col, c[2])
    crest = n.math("MULTIPLY", ramp01(n.z, SEA + 0.5, SEA + 0.62), ramp01(n.y, -58.0, -40.0))   # 물마루 거품: 높은 마루만, 먼 바다엔 없음
    col = n.mix(crest, col, c[3])
    depth = n.math("SUBTRACT", n.z, n.math("MULTIPLY", n.math("ADD", n.y, 4.5), SLOPE))   # 물 깊이
    col = n.mix(ramp01(depth, 0.3, 0.16), col, c[3])                                       # 물가 거품 띠
    ob = D.grid_mesh("dr_sea_water", xs, ys, lambda x, y: SEA, n.done(col))

    def env(x, y):
        return (1 - D.smooth01((-y - 60.0) / 85.0)) * (1 - D.smooth01((abs(x) - 60.0) / 30.0))

    def shore(y):
        return 0.34 + 0.66 * D.smooth01((-y - 4.0) / 14.0)
    # (세기, 48프레임에 도는 횟수, 위상): 큰 물결은 마루 높이가 x 로 느리게 달라져 거품이 토막토막 끊김. 2차는 마루를 뾰족하게.
    main = lambda x, y: 2 * math.pi * y / 13.0 + 1.5 * math.sin(x * 0.07 + 0.4) + 0.5 * math.sin(x * 0.16 + 2.0)          # noqa: E731
    big = lambda x, y: 0.42 + 0.20 * math.sin(x * 0.19 + y * 0.10) + 0.10 * math.sin(x * 0.33 - y * 0.16 + 1.0)            # noqa: E731
    waves = ((1, lambda x, y: big(x, y), main),
             (2, lambda x, y: 0.28 * big(x, y), lambda x, y: 2 * main(x, y)),
             (1, lambda x, y: 0.12, lambda x, y: 0.42 * y + 0.38 * x))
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
                co += [x, y, z + (e * shore(y) * a(x, y) * g(ph(x, y)) if e > 0 else 0.0)]
            sk.data.foreach_set("co", co)
            D.drive(sk, "value", "%s(frame*2*pi*%d/48)" % (fn, h))
    return ob


def lighthouse(x, y, mode, rng):
    B, F = D.SB("dr_sea_lh"), D.Batch("dr_sea_lh_f")
    rk = D.C.noise("dr_sea_rock", "#9a93a0", "#877f90", scale=0.35, rough=0.9)
    for (dx, dy, s) in ((0, 0, 4.4), (4.6, 1.0, 2.8), (-4.8, 1.4, 3.0), (1.6, 4.2, 2.3), (-2.4, 4.0, 2.0), (0.5, -4.2, 3.2)):
        D.rock(B, x + dx, y + dy, -1.6, s, rk, rng)
    wh, red = D.M("dr_lh_white", "#f7f5f0", 0.6), D.M("dr_lh_red", "#e2675a", 0.6)
    F.cone((x, y, 0.4), 3.7, 3.5, 1.7, D.M("dr_lh_base", "#d8d4d8", 0.8), sides=48)
    R = lambda z: 2.7 - 0.9 * (z - 2.0) / 16.0                                             # noqa: E731
    for z0, z1, m in ((1.9, 7.0, wh), (7.0, 10.2, red), (10.2, 18.0, wh)):                  # 몸통: 서로 이어진 한 줄기 (겹침 없음)
        F.cone((x, y, z0), R(z0), R(z1), z1 - z0, m, sides=48)
    F.cone((x, y, 17.7), 2.1, 2.9, 0.7, wh, sides=48)
    F.cone((x, y, 18.4), 2.9, 2.9, 0.5, D.M("dr_lh_grey", "#6a7690", 0.5), sides=48)
    F.cone((x, y, 18.7), 1.5, 1.5, 2.6, D.glow("#ffe9a4", 1.6 if mode == "day" else 3.0), sides=32)
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        D.cyl(F, (x + 1.62 * math.cos(a), y + 1.62 * math.sin(a), 18.62), (0, 0, 1), 0.17, 2.75, wh, sides=10)
    F.cone((x, y, 21.2), 2.2, 2.2, 0.35, red, sides=48)
    F.cone((x, y, 21.45), 2.0, 0.25, 1.9, red, sides=48)
    D.ball(F, (x, y, 23.5), 0.42, 0.42, 0.42, D.M("dr_lh_gold", "#e8b84c", 0.4), 16, 10)
    win = D.M("dr_lh_win", "#4f7ea8", 0.3, spec=0.5)
    for z, a in ((4.6, 62), (12.4, 62), (15.4, 100)):                                      # 둥근 창 (벽에서 0.12 나옴)
        d = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        r = R(z) - 0.5
        D.cyl(F, (x + d[0] * r, y + d[1] * r, z), (d[0], d[1], 0.0), 0.72, 0.68, wh, sides=24)
        D.cyl(F, (x + d[0] * (r - 0.1), y + d[1] * (r - 0.1), z), (d[0], d[1], 0.0), 0.5, 0.88, win, sides=24)
    for ob in F.build():
        for p in ob.data.polygons:
            p.use_smooth = len(p.vertices) == 4
        md = ob.modifiers.new("es", "EDGE_SPLIT")
        md.split_angle = math.radians(35)
    B.build()


def parasol(x, y):
    B = D.Batch("dr_sea_para")
    cols = [D.M("dr_para_a", "#ef6f5e", 0.7), D.M("dr_para_b", "#fff6e6", 0.7)]
    H, R, n = 7.2, 4.0, 8
    tilt = 0.2

    def pt(r, a, lift=0.0):
        px, py, pz = r * math.cos(a), r * math.sin(a), H - 1.75 * (r / R) ** 1.8 + lift
        return (x + px * math.cos(tilt) - (pz - H) * math.sin(tilt), y + py, H + px * math.sin(tilt) + (pz - H) * math.cos(tilt))
    for k in range(n):                                                                    # 넓은 조각 8개, 두께 0.16
        vs, fs = B.parts.setdefault(cols[k % 2], ([], []))
        o, q, m = len(vs), 6, 6
        for lift in (0.0, -0.16):
            for i in range(m + 1):
                for j in range(q + 1):
                    vs.append(pt(max(0.02, R * i / m), 2 * math.pi * (k + j / q) / n, lift))
        w, L = q + 1, (m + 1) * (q + 1)
        for i in range(m):
            for j in range(q):
                p = o + i * w + j
                fs += [(p, p + w, p + w + 1, p + 1), (p + L + 1, p + L + w + 1, p + L + w, p + L)]
        for j in range(q):
            p = o + m * w + j
            fs.append((p, p + L, p + L + 1, p + 1))
    pole = D.M("dr_para_pole", "#f4ead6", 0.5)
    D.cyl(B, (x + 1.6, y, -0.5), (-1.6, 0.0, H + 0.4), 0.17, math.hypot(1.6, H + 0.4), pole, sides=16)
    D.ball(B, (x, y, H + 0.12), 0.3, 0.3, 0.3, cols[0], 16, 10)
    for ob in B.build():
        for p in ob.data.polygons:
            p.use_smooth = True
        ob.modifiers.new("es", "EDGE_SPLIT").split_angle = math.radians(40)
    D.C.rbox("dr_sea_mat", (x + 0.4, y + 2.4, 0.07), (3.0, 5.6, 0.22), D.M("dr_mat", "#5fb8c0", 0.85), bevel=0.08, yaw=12)
    D.C.rbox("dr_sea_pillow", (x + 0.85, y + 0.6, 0.42), (2.0, 1.1, 0.6), D.M("dr_mat2", "#fff0c8", 0.85), bevel=0.24, yaw=12)
    # 비치볼: 넓은 여섯 조각 (한 공을 색으로만 나눔)
    G = D.SB("dr_sea_ball")
    c, r, seg, rg = (x - 1.7, y + 6.6, 1.0), 1.0, 24, 14
    cs = [D.M("dr_bb%d" % i, h, 0.45) for i, h in enumerate(("#f26a5c", "#fff8ea", "#4aa6e0", "#fff8ea", "#f6c944", "#fff8ea"))]
    P = lambda i, k: (c[0] + r * math.sin(math.pi * i / rg) * math.cos(2 * math.pi * k / seg),                               # noqa: E731
                      c[1] - r * math.cos(math.pi * i / rg) * 0.6 + r * math.sin(math.pi * i / rg) * math.sin(2 * math.pi * k / seg) * 0.8,
                      c[2] + r * math.cos(math.pi * i / rg) * 0.8 + r * math.sin(math.pi * i / rg) * math.sin(2 * math.pi * k / seg) * 0.6)
    for k in range(seg):
        vs, fs = G.parts.setdefault(cs[k * 6 // seg], ([], []))
        for i in range(rg):
            o = len(vs)
            vs += [P(i, k), P(i + 1, k), P(i + 1, k + 1), P(i, k + 1)]
            fs.append((o, o + 1, o + 2, o + 3))
    for ob in G.build():
        md = ob.modifiers.new("w", "WELD")
        md.merge_threshold = 0.001


def build(rng, lk):
    rng = random.Random(2312)
    mode = lk.get("sea", "day")
    n = D.Nodes("dr_sea_sand", 0.92, 0.12)
    dry = n.blotch("#f2dcae", "#ecd3a0", 0.09)
    r = n.nt.nodes.new("ShaderNodeMapRange")
    r.interpolation_type = "SMOOTHSTEP"
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = -5.6, -7.2
    n.nt.links.new(n.y, r.inputs["Value"])
    sand = n.done(n.mix(r.outputs["Result"], dry, "#d2b482"))                             # 젖은 모래
    D.grid_mesh("dr_sea_sand", D.steps((-400, -60, 20), (-60, 60, 2), (60, 400, 20)), D.steps((-62, -4.5, 2.5), (-4.5, 22, 2.65), (22, 60, 2), (60, 260, 40)), ground, sand)
    sea(mode)
    lighthouse(-17.0, -25.0, mode, rng)
    parasol(12.6, -1.5)
    # ---------------- 바위·덤불
    B = D.SB("dr_sea_bits")
    rk = D.C.noise("dr_sea_rock", "#9a93a0", "#877f90", scale=0.35, rough=0.9)
    for (x, y, s) in ((21.0, -9.0, 2.4), (25.5, -12.0, 3.1), (-20.0, 3.0, 1.5), (30.0, -30.0, 3.6), (17.5, 9.0, 1.0)):
        D.rock(B, x, y, ground(x, y) - 0.1, s, rk, rng)
    leaf = [D.M("dr_bush%d" % i, c, 0.9, spec=0.1) for i, c in enumerate(("#6cb060", "#5ba254", "#80bf6c"))]
    for i in range(30):
        x, y = -62 + i * 4.3 + rng.uniform(-1.4, 1.4), rng.uniform(32.0, 46.0)
        s = rng.uniform(1.5, 2.5)
        for k in range(3):
            D.ball(B, (x + (k - 1) * s * 0.85, y + rng.uniform(-0.5, 0.5), ground(x, y) + s * 0.3), s * (0.95 if k == 1 else 0.7), s * 0.75, s * (0.95 if k == 1 else 0.68), leaf[i % 3], 20, 11)
    B.build()
    if mode == "sunset":
        G = D.SB("dr_sea_sun")
        D.ball(G, (70.0, -900.0, 62.0), 52.0, 4.0, 52.0, D.glow("#fff0b8", 1.6), 64, 32)
        G.build(shadows=False)
        D.area((0.0, 26.0, 13.0), "#fff0e6", 1700.0, size=24.0, rot=(math.radians(62), 0.0, math.radians(180)))
        D.area((6.0, -26.0, 18.0), "#ffb488", 1500.0, size=18.0, rot=(math.radians(55), 0.0, 0.0))
