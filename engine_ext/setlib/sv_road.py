# -*- coding: utf-8 -*-
"""sv_road: 33편 산길 정류장 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 아스팔트 길: x 방향으로 지나감, y -10.6..-2.8. 버스 소품은 (-5, -6) 근처 (길이 14, 옆모습). 길 위는 비어 있음.
- 길 앞 (y > -2.8): 갈라진 흙마당 (noon) / 풀밭 (rest). 무대 [-8..3, -2.5..18] 비움.
- noon: 정류장 표지 (3.3, -1.9), 긴 의자 (6.0, -0.9) 화면 왼쪽. 그늘 없음.
- rest: 나무 탁자 (5.6, -0.2) 화면 왼쪽, 큰 나무 (-7.6, -1.2) 화면 오른쪽, 머리 위로 잎 그늘.
- 길 건너 돌 울타리 (y -12), 그 뒤는 골짜기와 겹친 산. 반대 샷 (+y 쪽) 은 낮은 언덕과 산.
룩: sv_road_noon / sv_road_rest
"""
import math
import random

import kw_kitb as W
import sets as S
import sv_kitb as V

K, M = V.K, V.M
Y0, Y1 = -10.6, -2.8


def ground_z(x, y):
    """길과 마당은 평평(0). 길 건너는 골짜기로 내려가고, 카메라 뒤쪽은 천천히 올라가는 언덕."""
    z = -16.0 * V.ss((-y - 13.5) / 34.0)
    z += 9.0 * V.ss((y - 30.0) / 60.0) + 0.5 * V.ss((y - 22.0) / 10.0) * math.sin(x * 0.13)
    return z


def ground(rest):
    n = K.Nodes("sv_ground_" + ("rest" if rest else "noon"), 0.95, 0.05)
    wob = n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", n.x, 0.45)), 0.16)
    y = n.math("ADD", n.y, wob)
    if rest:
        near = n.blotch("#83bf5c", "#73b052", 0.1)
        far = n.blotch("#7cb85a", "#6caa52", 0.05)
        shoulder = n.blotch("#d6b988", "#c8aa7a", 0.3)
        w = 1.0
    else:
        near = n.blotch("#ecd2a6", "#dfc092", 0.16)
        nt = n.nt                                                                # 갈라진 흙: 큰 조각 사이의 굵은 틈 (재질 안 색)
        vo = nt.nodes.new("ShaderNodeTexVoronoi")
        vo.feature = "DISTANCE_TO_EDGE"
        vo.inputs["Scale"].default_value = 0.42
        nz = nt.nodes.new("ShaderNodeTexNoise")                                  # 조각 모양을 삐뚤빼뚤하게
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 0.55, 1.0
        nt.links.new(n.pos, nz.inputs["Vector"])
        ad = nt.nodes.new("ShaderNodeVectorMath")
        ad.operation = "MULTIPLY_ADD"
        ad.inputs[1].default_value = (3.0, 3.0, 0.0)
        nt.links.new(nz.outputs["Color"], ad.inputs[0])
        nt.links.new(n.pos, ad.inputs[2])
        nt.links.new(ad.outputs[0], vo.inputs["Vector"])
        some = nt.nodes.new("ShaderNodeTexNoise")                                # 틈이 있는 곳과 없는 곳
        some.inputs["Scale"].default_value, some.inputs["Detail"].default_value = 0.13, 0.5
        nt.links.new(n.pos, some.inputs["Vector"])
        crack = n.math("MULTIPLY", V.ramp01(n, vo.outputs["Distance"], 0.05, 0.02), V.ramp01(n, some.outputs["Fac"], 0.4, 0.52))
        patch = V.ramp01(n, n.y, 15.0, 9.0)
        near = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", crack, patch), 0.62), near, "#bf9e72")
        far = n.blotch("#cdbb6e", "#bfae62", 0.05)
        near = n.mix(V.ramp01(n, n.y, 19.0, 27.0), near, far)
        shoulder = n.blotch("#c4a87e", "#b79a70", 0.3)
        w = 1.0
    col = n.mix(V.ramp01(n, y, Y0 - 1.2 * w, Y0 - 1.5 * w), near, far)
    sh = n.math("MULTIPLY", V.ramp01(n, y, Y0 - 1.5 * w, Y0 - 1.2 * w), V.ramp01(n, y, Y1 + 1.2 * w, Y1 + 0.8 * w))
    col = n.mix(sh, col, shoulder)
    asp = n.math("MULTIPLY", n.math("GREATER_THAN", n.y, Y0), n.math("LESS_THAN", n.y, Y1))
    col = n.mix(asp, col, n.blotch("#8b8583" if not rest else "#7f8086", "#7f7977" if not rest else "#74757c", 0.14))
    for a, b in ((Y0 + 0.35, Y0 + 0.72), (Y1 - 0.72, Y1 - 0.35)):                                        # 가장자리 흰 띠
        col = n.mix(n.between(n.y, a, b), col, "#e2d8c4")
    dash = n.math("MULTIPLY", n.between(n.y, -6.9, -6.5), n.stripes(n.x, 1.0, 6.4, 0.55))
    col = n.mix(dash, col, "#e8b040")
    st = __import__("dr_kitb").steps
    xs = st((-420, -80, 34), (-80, -20, 5), (-20, 20, 4), (20, 80, 5), (80, 420, 34))
    ys = st((-420, -80, 34), (-80, -12, 4), (-12, 28, 5), (28, 100, 4), (100, 420, 32))
    K.grid_mesh("sv_ground", xs, ys, ground_z, n.done(col))


def fence(rest):
    """길 건너 낮은 돌 울타리: 둥근 돌기둥 + 굵은 통나무 가로대."""
    G = K.SB("sv_fence")
    st, wd = M("sv_fstone", "#d2c4aa" if not rest else "#c9c4b6", 0.92, spec=0.06), V.wood("mid")
    for k in range(-9, 10):
        x = 4.2 * k + 0.6
        K.loft(G, [K.oval(x, -12.1, z, r, r, 28) for r, z in ((0.5, -0.5), (0.5, 1.2), (0.44, 1.42), (0.24, 1.54), (0.02, 1.56))], st)
        K.capsule(G, (x, -12.1, 0.86), (x + 4.2, -12.1, 0.86), 0.17, wd, 16)
    G.build()


def far(rest, rng):
    cols = ("#79b06e", "#86b98c", "#94c2ae") if rest else ("#b4ba78", "#b9c092", "#c4cbae")
    W.hills("sv_mt", [(-44, -112, 54, 17), (50, -118, 58, 20), (2, -150, 62, 24), (-92, -190, 90, 56), (84, -200, 96, 64), (-6, -260, 124, 78),
                      (-120, 230, 110, 40), (110, 240, 120, 46), (0, 280, 150, 56)], True, cols)
    kind = "sum" if rest else "dry"
    G = K.SB("sv_trees")
    sp = [(-26, -44, 1.5), (-15, -52, 1.6), (17, -48, 1.5), (30, -42, 1.6), (4, -62, 1.7), (-40, -54, 1.8), (43, -58, 1.8)]
    sp += [(-30, 50, 1.4), (-13, 58, 1.5), (14, 55, 1.4), (31, 49, 1.5), (1, 72, 1.6), (-46, 62, 1.7), (47, 60, 1.7)]
    for i, (x, y, s) in enumerate(sp):
        V.tree(G, x, y, ground_z(x, y) - 0.3, s, i, kind)
    G.build(shadows=False)
    G = K.SB("sv_bushes")
    for i, (x, y, s) in enumerate(((-13, -14.6, 1.1), (-6.4, -15.4, 1.3), (1.6, -15.0, 1.0), (8.6, -15.6, 1.3), (15.5, -14.8, 1.2), (-21, -15.5, 1.4), (23, -15.4, 1.4),
                                   (-13.5, 4.0, 1.0), (14.5, 5.5, 1.1), (-15.0, 14.0, 1.2), (15.5, 17.0, 1.2), (-9.0, 28.0, 1.3), (8.0, 30.0, 1.4), (-20.0, 33.0, 1.6), (21.0, 34.0, 1.6))):
        V.bush(G, x, y, ground_z(x, y), s, i, kind)
    G.build()
    G = K.SB("sv_rocks")
    for i, (x, y, s) in enumerate(((-10.6, -0.6, 0.9), (11.0, 0.8, 0.8), (-12.0, 9.0, 1.0), (12.4, 11.0, 0.9), (-5.0, 25.0, 1.1), (4.6, 26.5, 0.9), (13.0, 26.0, 1.4))):
        if rest and i == 0:
            continue
        V.rock(G, x, y, ground_z(x, y), s, i)
    G.build()


def build(rng, lk):
    rest = lk.get("sv") == "rest"
    rng = random.Random(3301)
    ground(rest)
    fence(rest)
    far(rest, rng)
    if rest:
        V.picnic(5.6, -0.2)
        V.big_tree("sv_bt0", -7.6, -1.2, 1.25, [(-8.6, -2.6, 13.2, 4.4), (-4.0, -2.0, 13.6, 4.0), (-6.4, 2.6, 15.0, 4.2), (-11.5, 1.2, 13.4, 3.8), (0.6, -2.8, 14.4, 3.7)], (0.7, 0.4))
        V.big_tree("sv_bt1", 11.0, 2.6, 1.3, [(8.6, -1.0, 13.0, 4.0), (4.8, -2.4, 14.6, 3.6), (6.4, 4.4, 15.6, 4.2), (12.6, 4.6, 14.6, 4.2), (2.2, 6.4, 17.0, 4.0), (8.0, 9.4, 16.6, 4.2)], (-0.8, 0.5))
        V.big_tree("sv_bt2", -12.0, 11.0, 1.35, [(-9.0, 9.6, 16.4, 4.4), (-4.6, 8.4, 17.4, 4.4), (-1.6, 12.2, 18.0, 4.4), (-7.6, 14.0, 17.0, 4.4), (-13.6, 12.6, 15.6, 4.2)], (0.9, 0.0))
        G = K.SB("sv_fl")
        V.flowers(G, [(-9.6, 1.4, 1.1), (-5.4, -1.6, 1.0), (-6.4, 1.2, 0.9), (8.7, 0.6, 1.1), (2.4, -1.7, 1.0), (1.5, -1.6, 0.85), (-9.0, 4.6, 1.1), (9.4, 5.4, 1.1), (9.0, 7.6, 1.0), (-9.6, 8.0, 1.1),
                      (-3.8, -1.75, 0.85), (6.8, 21.0, 1.2), (-6.0, 21.5, 1.2), (2.0, 23.0, 1.1), (-1.6, 22.0, 1.0)])
        G.build()
        K.front_fill("#f4f8f4", 1.15)
    else:
        V.bus_sign(3.3, -1.9)
        V.bench(6.0, -0.9)
        G = K.SB("sv_sun")                                                      # 이글거리는 큰 해 (화면 왼쪽 위)
        K.ball(G, (92.0, -900.0, 318.0), 44.0, 4.0, 44.0, W.sky_glow("sv_sun", "#fff2b4", 1.5), 64, 32)
        G.build(shadows=False)
        K.front_fill("#fff2e2", 1.25, 6.0)
    S.sun(0.7, 14.0, 180.0, "#fff0dc", 20.0, False).data.specular_factor = 0.0                       # 반대 샷에서 얼굴이 어둡지 않게
