# -*- coding: utf-8 -*-
"""pk_bridge: 28편 푸른빛 바다 동굴의 낡은 출렁다리 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 다리: y -34..14, 널빤지 폭 약 7.5 (걷는 자리 x -3..3), 윗면 z=0 평평. 널빤지 24장, 간격 0.22.
- 뒤 바위 턱 y -34 뒤 (굴 끝 y -48 에 빛나는 아치), 앞 바위 턱 y 14..52 (x -12..12), 모두 z=0.
- 아래 물 z=-11, 물결 48프레임 반복. 밧줄 난간 x ±3.75.
룩: pk_bridge_blue. 룩 뒤에 +broken 을 붙이면 y -5 보다 뒤 널빤지가 없음 -> 소품 pk_bridge_fall 을 (0,0,0) 에 (1->60 프레임에 뒤에서부터 떨어짐).
"""
import math
import random

from mathutils import Vector, noise

import pk_kitb as P
import sets as S

WATER = -11.0
YA, YZ = -49.0, 54.0


def shell_pt(u, y):
    """u 0..1: +x 물밑 -> 천장 -> -x 물밑."""
    e = P.ss((y - 36.0) / 17.0)
    a = math.radians(-38.0 + 256.0 * u)
    w, h = 17.5 * (1 - 0.6 * e), (18.5 if math.sin(a) > 0 else 20.0) * (1 - 0.5 * e)
    c, s = math.cos(a), math.sin(a)
    p = Vector((w * math.copysign(abs(c) ** 0.8, c), y, 2.5 + h * math.copysign(abs(s) ** 0.85, s)))
    n = noise.noise(p * 0.12) * 2.6 + noise.noise(p * 0.3 + Vector((5, 1, 9))) * 1.1
    return (p.x + c * n, y, p.z + s * n)


def shell(m):
    ys = P.steps((YA - 1.5, YZ, 1.3))
    N = 72
    R = [[shell_pt(k / N, y) for k in range(N + 1)] for y in ys]
    out = {}
    for key, k0, k1 in (("left", 0, 26), ("top", 26, 46), ("right", 46, N)):
        g = P.Geo()
        w = k1 - k0 + 1
        g.add([p for row in R for p in row[k0:k1 + 1]], [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(ys) - 1) for i in range(w - 1)], m)
        out[key] = [P.put(g.mesh("pk_br_" + key), 0, 0)]
    g = P.Geo()
    g.add(R[-1] + [(0.0, YZ + 1.5, 2.0)], [(i, i + 1, N + 1) for i in range(N)], m)
    P.put(g.mesh("pk_br_cap"), 0, 0)
    return out


def ledge(name, edge, far, sgn, m):
    """평평한 바위 턱 한 장 + 물로 떨어지는 벼랑. sgn: 턱이 뻗는 방향."""
    xs = P.steps((-24, -6, 1.0), (-6, 6, 1.0), (6, 24, 1.0))
    ey = lambda x: edge + sgn * (0.0 if abs(x) < 5.0 else 1.5 * P.ss((abs(x) - 5.0) / 3.0) + 0.7 * math.sin(x * 0.7))      # noqa: E731
    T = [1.0, 0.7, 0.45, 0.25, 0.12, 0.05, 0.02, 0.0]
    v = []
    for t in T:
        v += [(x, ey(x) + (far - ey(x)) * t, 0.0) for x in xs]
    drop = [(0.14, -0.05), (0.26, -0.25), (0.3, -0.8), (-0.1, -2.6), (0.3, -5.0), (1.0, -8.5), (1.8, -15.0)]
    for dy, z in drop:
        v += [(x, ey(x) - sgn * (dy + (1.1 * noise.noise(Vector((x * 0.25, z * 0.25, edge))) if z < -1 else 0.0)), z) for x in xs]
    n, R = len(xs), len(T) + len(drop)
    g = P.Geo()
    q = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(R - 1) for i in range(n - 1)]
    g.add(v, q if sgn < 0 else [f[::-1] for f in q], m)
    P.put(g.mesh(name), 0, 0)


def water():
    """깊고 푸른 물 한 장: 큰 물결 48프레임 반복, 밝은 물마루는 재질에서."""
    n = P.Nodes("pk_br_water", 0.3, 0.45)
    ax = n.math("ABSOLUTE", n.x)
    col = n.mix(P.U.ramp01(n, ax, 2.0, 16.0), "#0f86c0", "#0b4f92")
    col = n.mix(P.U.ramp01(n, n.z, WATER + 0.16, WATER + 0.62), col, "#7fe6f4")
    m = n.done(col)
    n.nt.links.new(col, n.b.inputs["Emission Color"])
    n.b.inputs["Emission Strength"].default_value = 0.42
    ob = P.D.grid_mesh("pk_br_water", P.steps((-26, 26, 1.0)), P.steps((-56, 40, 1.0)), lambda x, y: WATER, m)
    ob.visible_shadow = False
    waves = ((1, 0.36, lambda x, y: 0.42 * y + 1.1 * math.sin(x * 0.2)), (1, 0.26, lambda x, y: 0.36 * x - 0.22 * y + 1.0), (2, 0.14, lambda x, y: 0.6 * y + 0.5 * x))
    ob.shape_key_add(name="Basis")
    base = [tuple(v.co) for v in ob.data.vertices]
    for i, (h, a, ph) in enumerate(waves):
        for fn in ("cos", "sin"):
            sk = ob.shape_key_add(name="%s%d" % (fn, i))
            sk.slider_min = -1.0
            g = getattr(math, fn)
            sk.data.foreach_set("co", [c for (x, y, z) in base for c in (x, y, z + a * g(ph(x, y)))])
            P.drive(sk, "value", "%s(frame*2*pi*%d/48)" % (fn, h))


def ropes():
    rp, rp2 = P.M("pk_rope", "#c9a468", 0.9, spec=0.1), P.M("pk_rope2", "#a98650", 0.9, spec=0.1)
    wood = P.M("pk_post", "#7a5030", 0.8, spec=0.15)
    y0, y1 = P.Y0 - 1.3, P.Y1 + 1.3
    rail = lambda y: 4.05 - 1.15 * (1 - ((y - (y0 + y1) / 2) / ((y1 - y0) / 2)) ** 2)                       # noqa: E731
    g = P.Geo()
    for s in (-1, 1):
        x = s * 4.05
        P.tube(g, [(x, y0 + (y1 - y0) * k / 40, rail(y0 + (y1 - y0) * k / 40)) for k in range(41)], 0.17, rp, 12)          # 손잡이 밧줄
        P.tube(g, [(s * 3.3, y0 + (y1 - y0) * k / 20, -0.62) for k in range(21)], 0.2, rp2, 12)                           # 널을 받치는 밧줄
        for k in range(12):
            y = P.Y0 + 2.0 + 4.0 * k
            z = rail(y)
            P.tube(g, [(x, y, z), (x + s * 0.03, y, z * 0.5), (s * 3.95, y, -0.3), (s * 3.3, y, -0.62)], 0.12, rp2, 10)
            P.orb(g, (x, y, z), 0.27, 0.3, 0.27, rp, 14, 9)
        for y in (y0, y1):
            P.tube(g, [(x, y, -0.4), (x, y, 2.4), (x, y, 5.0)], lambda t: 0.5 - 0.08 * t, wood, 18)
            for z in (3.75, 4.05, 4.35):
                P.tube(g, [(x + 0.56 * math.cos(a), y + 0.56 * math.sin(a), z) for a in (2 * math.pi * k / 20 for k in range(21))], 0.15, rp, 10)
    P.put(g.mesh("pk_ropes"), 0, 0)


def crystals(B, x, y, z, s, rng, lean):
    cr = [P.K.C.crystal_mat("pk_cry%d" % i, c, e) for i, (c, e) in enumerate((("#45d0f0", 0.7), ("#7ce8f6", 0.8), ("#3a9cf0", 0.65)))]
    for k in range(5):
        a = k * 1.571 + x
        dx, dy = (0.0, 0.0) if k == 4 else (math.cos(a), math.sin(a))
        L = (3.6 if k == 4 else rng.uniform(1.8, 2.5)) * s
        r = (0.66 if k == 4 else 0.45) * s
        d = Vector((dx * 0.45 + lean, dy * 0.45, 1.0)).normalized()
        p = Vector((x + dx * 0.5 * s, y + dy * 0.5 * s, z - 0.4))
        P.cyl(B, p, d, r * 0.85, L * 0.72, cr[k % 3], sides=6, r1=r)
        P.cyl(B, p + d * L * 0.7, d, r * 0.995, L * 0.34, cr[k % 3], sides=6, r1=0.03)


def build(rng, lk):
    import bpy
    rng = random.Random(2802)
    rk = P.U.strata_mat("pk_br_rock", ("#4c6c92", "#5f83a8", "#48608a"), 5.0)
    grp = shell(rk)
    fl = P.cached("pk_br_floor", lambda nm: (lambda n: n.done(n.blotch("#7f9dbc", "#6c8aac", 0.13)))(P.Nodes(nm, 0.9, 0.15)))
    ledge("pk_br_front", P.Y1 + 0.12, YZ + 1.0, 1, fl)
    ledge("pk_br_back", P.Y0 - 0.12, -66.0, -1, fl)
    # ---------------- 굴 끝 벽과 빛나는 아치
    B = P.Batch("pk_br_end")
    P.G.arch_wall(B, "x", YA, 1, -26.0, 26.0, 30.0, [(0.0, 9.0, -0.15, 6.0)], rk, thick=5.0, trim=P.M("pk_br_arch", "#86a6c6", 0.9, spec=0.12), z0=-14.0)
    B.build()
    g = P.SB("pk_br_out")
    P.ball(g, (0.0, YA - 12.0, 5.0), 14.0, 0.6, 13.0, P.glow("#8accea", 0.75), 48, 24)
    g.build(shadows=False)
    B = P.SB("pk_br_rim")
    for (x, y, s) in ((-9.0, -45.0, 2.0), (9.6, -44.0, 2.3), (-12.5, -40.0, 1.8), (13.0, -39.0, 1.7), (-12.0, 21.0, 2.0), (12.4, 24.0, 2.2), (-13.0, 33.0, 2.0), (12.6, 36.0, 1.8)):
        P.U.rock(B, x, y, 0.2, s, rk, rng)
    B.build()
    # ---------------- 천장 고드름 바위 (굵게)
    g = P.Geo()
    for (x, y, r, L) in ((-7.5, -30.0, 1.5, 5.5), (6.0, -36.0, 1.3, 4.5), (8.5, -20.0, 1.7, 6.0), (-9.5, -14.0, 1.6, 5.0), (3.0, -25.0, 1.2, 3.6), (-4.0, -40.0, 1.2, 4.0), (9.5, -4.0, 1.5, 5.0), (-7.0, 2.0, 1.5, 4.4), (5.0, 8.0, 1.4, 3.8), (-9.0, 14.0, 1.4, 4.4)):
        zt = 21.0 * (1 - min(0.95, abs(x) / 17.5) ** 2.5) ** 0.4 + 2.0
        P.tube(g, [(x + 0.12 * k, y, zt - (L + 2.0) * k / 7) for k in range(8)], lambda t, r=r: r * (1.25 * (1 - t) ** 0.8 + 0.14), rk, 18)
    grp["top"].append(P.put(g.mesh("pk_br_stal"), 0, 0))
    # ---------------- 물에서 솟은 바위와 푸른 수정
    for key, sd in (("left", 1), ("right", -1)):
        B, C = P.SB("pk_br_rk_" + key), P.Batch("pk_br_cr_" + key)
        for i, (x, y, s, q) in enumerate(((13.0, -27.0, 2.8, 1.5), (13.6, -11.0, 3.0, 1.7), (13.2, 5.0, 2.8, 1.5))):
            y += 6.0 if sd < 0 else 0.0
            for dz in (0.0, 3.4, 6.4):
                P.U.rock(B, sd * (x + dz * 0.12), y, WATER + dz, s * (1.25 - dz * 0.05), rk, rng)
            crystals(C, sd * (x - 0.4), y, WATER + 9.2, q, rng, -sd * 0.25)
            P.light((sd * (x - 4.0), y, WATER + 12.5), "#8ce8ff", 420.0, 1.4)
        grp[key] += B.build() + C.build()
    # ---------------- 다리
    ropes()
    for (i, y, yaw, c, L) in P.plank_list():
        if lk.get("broken") and y < P.CUT:
            continue
        ob = S._link(bpy.data.objects.new("pk_plank", P.plank_mesh("pk_plank%02d" % i, c, L)))
        ob.location, ob.rotation_euler = (0.0, y, 0.0), (0.0, 0.0, math.radians(yaw))
    water()
    # ---------------- 숨김
    S.cutaway(grp["left"], (13.0, 0, 0), (-1, 0, 0))
    S.cutaway(grp["right"], (-13.0, 0, 0), (1, 0, 0))
    S.cutaway(grp["top"], (0, 0, 17.5), (0, 0, -1))
    # ---------------- 빛: 아치에서 드는 빛, 물에서 올라오는 푸른빛, 인물용 빛
    k = P.area((0.0, -45.0, 9.0), "#d4f6ff", 2600.0, size=8.0, rot=(math.radians(66), 0.0, 0.0))
    k.data.use_shadow = True
    for y in (-30.0, -12.0, 6.0):
        P.area((0.0, y, WATER + 1.4), "#3cc4f0", 900.0, size=12.0, rot=(math.pi, 0.0, 0.0))
        P.area((0.0, y, 16.0), "#cfe6ff", 900.0, size=11.0)
    P.area((-5.0, 22.0, 9.5), "#fff0de", 900.0, size=9.0, rot=(math.radians(66), 0.0, math.radians(198)))
    P.front_fill("#e6f0ff", 0.75)
