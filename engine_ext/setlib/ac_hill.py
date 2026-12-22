# -*- coding: utf-8 -*-
"""ac_hill: 27편 봄 언덕, 거대 민들레가 있는 곳 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 언덕 꼭대기 평평한 땅 [-16..16, -9..27] 정확히 z=0. 거대 민들레 자리 (0,-2) 는 비움 (반지름 3).
- 풀·꽃이 없는 자리: [-8..8, -4..26]. 그 바깥 가장자리에만 큰 풀포기와 노랑·흰 들꽃 (높이 1.3 이하).
- 화면 오른쪽 뒤 (-13.5,-12) 에 둥근 나무 한 그루. 뒤로 골짜기 마을 지붕, 겹겹의 산. 반대 샷(+y 를 봄)도 들판·나무·산.
룩: ac_hill_morning(기본) / ac_hill_sunset.
"""
import math
import random

import ac_kita as K
import sets as S

ss = K.ss


def ground(x, y):
    """꼭대기는 0, 둘레로 완만하게 내려가 골짜기(-13), 다시 먼 언덕으로 오름."""
    dx, dy = max(0.0, abs(x) - 16.0), max(0.0, -9.0 - y, y - 27.0)
    d = math.hypot(dx, dy)
    z = -13.0 * ss(d / 62.0)
    far = ss((d - 70.0) / 110.0)
    z += far * (13.0 + 5.0 * math.sin(x * 0.021 + 1.0) + 4.0 * math.sin(y * 0.03 + x * 0.013))
    return z + ss(d / 40.0) * (0.8 * math.sin(x * 0.09 + 0.6) + 0.7 * math.sin(y * 0.08 + 1.7))


def build(rng, lk):
    rng = random.Random(2701)
    dusk = lk.get("hill") == "sunset"
    P = K.P
    # ---------------- 땅: 큰 얼룩 풀밭 한 장 + 마을로 가는 길(색만)
    n = K.Nodes("ac_ground", 0.95, 0.06)
    col = n.mix(0.45, n.blotch("#74b45c", "#9cca6c", 0.16), n.blotch("#7cba60", "#a8d078", 0.045))
    if dusk:                                                                # 노을빛을 받아도 흙색이 되지 않게 조금 밝은 초록
        col = n.mix(0.55, col, "#b4e286")
    path = n.math("ABSOLUTE", n.math("SUBTRACT", n.x, n.math("ADD", 6.0, n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", n.y, 0.055)), 15.0))))
    pm = n.math("MULTIPLY", K.ramp01(n, path, 2.3, 1.7), K.ramp01(n, n.y, -13.0, -20.0))
    col = n.mix(pm, col, "#ead9a8")
    K.grid_mesh("ac_ground", K.steps((-520, -120, 20), (-120, -16, 3.25), (-16, 16, 4), (16, 120, 3.25), (120, 520, 20)),
                K.steps((-420, -140, 20), (-140, -9, 3.275), (-9, 27, 4), (27, 140, 3.23), (140, 420, 20)), ground, n.done(col))
    # ---------------- 들꽃과 풀포기 (가까운 것은 살랑임)
    kinds = [("gold", 1), ("daisy", 2), (None, 3), ("gold", 4), ("daisy", 5), (None, 6), ("pink", 7)]
    st = [K.Stamp("ac_patch%d" % s, K.flower_patch(k, s)) for k, s in kinds]
    put = []

    def free(x, y, r):
        return not (abs(x) < 8.0 + 0.9 and -4.0 - 0.9 < y < 26.9) and math.hypot(x + 13.5, y + 12.0) > 1.6 and all(math.hypot(x - a, y - b) > r for a, b in put)
    tries = 0
    while len(put) < 210 and tries < 9000:
        tries += 1
        x, y = rng.uniform(-38, 38), rng.uniform(-34, 44)
        if not free(x, y, 1.75 if abs(x) < 17 and y > -14 else 2.6):
            continue
        near = abs(x) < 18 and -14 < y < 24
        i = rng.choice((0, 1, 2, 3, 4, 5, 0, 1, 4, 6))
        s = rng.uniform(0.82, 1.12)
        st[i].place(x, y, ground(x, y), s, rng.uniform(-0.5, 0.5), sway=(2.2, x * 0.35 + rng.uniform(-0.4, 0.4)) if near else None)
        put.append((x, y))
    for s in st:
        s.close()
    # ---------------- 나무
    T = K.SB("ac_trees")
    leaf = [P("ac_leaf%d" % i, c, 0.92) for i, c in enumerate(("#62b456", "#76c25e", "#54a452"))]
    K.round_tree(T, -13.5, -12.0, 0.0, 1.35, leaf, random.Random(3))
    for x, y, s in ((-30, -24, 1.2), (27, -20, 1.1), (33, -34, 1.4), (-40, -44, 1.5), (-24, 40, 1.3), (22, 44, 1.4), (-7, 52, 1.4), (36, 26, 1.3), (-37, 18, 1.2), (8, 60, 1.5), (-22, 62, 1.6), (34, 60, 1.6)):
        K.round_tree(T, x, y, ground(x, y), s, leaf, rng)
    V = []                                                                  # 마을 집 자리
    for i, (x, y) in enumerate(((-30, -72), (-17, -80), (-4, -74), (9, -84), (24, -76), (38, -86), (-42, -88), (-24, -96), (-8, -98), (16, -102), (32, -104), (2, -114), (-34, -112), (50, -100), (-54, -76), (52, -74))):
        V.append((x + rng.uniform(-2, 2), y + rng.uniform(-2, 2)))
    k = 0
    while k < 46:
        x, y = rng.uniform(-95, 95), rng.uniform(-150, -60)
        if any(math.hypot(x - a, y - b) < 8.0 for a, b in V):
            continue
        K.round_tree(T, x, y, ground(x, y), rng.uniform(0.9, 1.4), leaf, rng)
        k += 1
    for i in range(34):
        x, y = rng.uniform(-110, 110), rng.uniform(78, 150)
        K.round_tree(T, x, y, ground(x, y), rng.uniform(1.2, 1.9), leaf, rng)
    T.build()
    # ---------------- 마을: 알록달록 지붕
    walls = ("#fbf0dc", "#f4e4cc", "#fdf6ea", "#eee6da")
    roofs = ("#ee7f62", "#e89a4c", "#5fa8b4", "#d8687a", "#7f96cc")
    fr, gl = P("ac_vframe", "#ffffff"), (K.glow("#ffd890", 1.6) if dusk else K.M("ac_vglass", "#7fb4d4", 0.4))
    for i, (x, y) in enumerate(V):
        w, d, h = rng.uniform(7.5, 9.5), rng.uniform(7, 9), rng.uniform(4.6, 6.4)
        sh, z = K.Shape(), ground(x, y) - 0.3
        sh.prism([(-w / 2, -2.5), (w / 2, -2.5), (w / 2, h), (0, h + 3.4), (-w / 2, h)], -d / 2, d / 2, P("ac_vw%d" % (i % 4), walls[i % 4]), bevel=0.0)
        e, q = w / 2 + 0.9, 3.4 / (w / 2)
        sh.prism([(-e, h - 0.9 * q), (0, h + 3.4), (e, h - 0.9 * q), (e, h - 0.9 * q + 0.7), (0, h + 4.25), (-e, h - 0.9 * q + 0.7)], -d / 2 - 0.8, d / 2 + 0.8, P("ac_vr%d" % (i % 5), roofs[i % 5]), bevel=0.0)
        for u in (-w * 0.24, w * 0.24):
            sh.prism([(u - 0.95, 1.7), (u + 0.95, 1.7), (u + 0.95, 3.7), (u - 0.95, 3.7)], d / 2 - 0.2, d / 2 + 0.2, gl, bevel=0.0)
        ob = S._link(S.bpy.data.objects.new("ac_vh%d" % i, sh.done("ac_vh%d" % i)))
        ob.location, ob.rotation_euler = (x, y, z), (0, 0, rng.uniform(-0.45, 0.45))
    # ---------------- 겹겹의 산
    c = ("#6fb878", "#6aaa94", "#7ba4bc") if not dusk else ("#86a470", "#a4869c", "#b484b4")
    for i, (y, h, a, s) in enumerate(((-230, 20, 15, 1.3), (-330, 46, 22, 2.9), (-450, 84, 32, 4.4))):
        K.ridge("ac_ridge%d" % i, y, h, a, s, P("ac_rm%d" % i, c[i], 0.95, 0.03), depth=100.0)
    for i, (y, h, a, s) in enumerate(((240, 22, 15, 0.6), (350, 52, 24, 2.2))):
        K.ridge("ac_ridgeb%d" % i, y, h, a, s, P("ac_rm%d" % i, c[i], 0.95, 0.03), depth=100.0, back=-1.0)
    # ---------------- 하늘
    G = K.SB("ac_sky")
    cm = K.cloud_mat("ac_cl_" + ("d" if dusk else "m"), *(("#ffe0bc", "#f09cac") if dusk else ("#ffffff", "#c2dbf2")))
    for x, y, z, s in ((-250, -1000, 330, 62), (210, -1040, 420, 74), (30, -1100, 640, 66), (-470, -960, 520, 80), (520, -980, 260, 58), (-60, -1080, 238, 36),
                       (-300, 1000, 330, 70), (240, 1000, 420, 80), (900, 100, 400, 80), (-900, 60, 380, 80)):
        K.cloud(G, x, y, z, s, cm, rng)
    if dusk:
        K.ball(G, (90.0, -1200.0, 150.0), 74.0, 4.0, 74.0, K.sky_glow("ac_sun", "#fff0b0", 1.5), 64, 32)
    G.build(shadows=False)
    K.front_fill(*(("#ffdcc4", 0.5) if dusk else ("#fff6e4", 0.28)))
    b = S.sun(0.8, 24.0, 180.0, "#ffd0b0" if dusk else "#f4f6e4", 20.0, False)                 # 반대 샷 채움
    b.name, b.data.specular_factor = "ac_back", 0.0
