# -*- coding: utf-8 -*-
"""kk_cliff: 하늘이 넓게 열린 풀밭 절벽 (38편 engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5). 빈 무대 [-7..7, -5..16]
- 풀밭이 y -9 에서 바위 절벽으로 끊김. 그 너머 뒤 가운데는 비운 하늘과 발아래 구름 바다 (z -9 쯤).
- 갈라지는 큰 산(kk_mount)은 (0,-46,-7) 에 크기 1.5 쯤으로 놓으면 밑동이 구름에 묻힘.
- 화면 왼쪽 절벽 끝에 구부러진 소나무 (6.4,-7.4), 양옆 멀리 낮은 산. 뒤돌아보면(반대 샷) 풀 언덕과 나무.
룩: kk_cliff_eve, kk_cliff_sky
"""
import math

import kk_kitb as J

F, K, W, A, YG, P, M, ss = J.F, J.K, J.W, J.A, J.YG, J.P, J.M, J.K.ss


def edge(x):
    """절벽 끝의 y: 양옆으로 갈수록 뒤로 물러나고(뾰족한 끝이 아니라 둥근 곶) 물결침."""
    return -9.0 + 0.7 * math.sin(x * 0.42 + 0.6) + 0.35 * math.sin(x * 0.95) + 0.012 * x * x


def height(x, y):
    e = edge(x)
    if y < e:
        return -34.0 * ss((e - y) / 7.0)
    r = math.hypot(x * 0.95, y - 5.0)
    return ss((r - 18.0) / 40.0) * (7.0 + 1.6 * math.sin(x * 0.08) + 1.2 * math.sin(y * 0.09 + 1.0)) * ss((y - 4.0) / 24.0) + 0.45 * math.exp(-((y - e - 0.9) / 0.9) ** 2) * ss((abs(x) - 3.0) / 6.0)


def ground(t):
    g = ("#9ccc5c", "#7cb84c") if t == "day" else ("#a4c45c", "#86b04e")
    rk = ("#a89a90", "#8c7e78") if t == "day" else ("#a88478", "#8a6a68")

    def mk(nm):
        n = K.Nodes(nm, 0.94, 0.06)
        ge, s = n.nt.nodes.new("ShaderNodeNewGeometry"), n.nt.nodes.new("ShaderNodeSeparateXYZ")
        n.nt.links.new(ge.outputs["Normal"], s.inputs[0])
        return n.done(n.mix(F.D.ramp01(n, s.outputs["Z"], 0.5, 0.78), n.blotch(rk[0], rk[1], 0.12), n.blotch(g[0], g[1], 0.045)))
    return K.cached("kk_b_cg_" + t, mk)


def build(rng, lk):
    t = lk.get("kk", "day")
    K.grid_mesh("kk_b_cg", K.steps((-90, -30, 4), (-30, 30, 0.8), (30, 90, 4)), K.steps((-22, 4, 0.5), (4, 50, 1.6), (50, 300, 10)), height, ground(t))
    J.pine("kk_b_cpn0", 6.4, -7.4, 0.2, 1.15, rng, -0.5)
    gt = [P(c, 0.85, 0.08) for c in (("#6fb648", "#84c656") if t == "day" else ("#8aa648", "#9cb654"))]
    st, ht = P("#5fa544", 0.8, 0.1), P("#ee9a2c", 0.7, 0.12)
    ps = [P(c, 0.7, 0.12) for c in ("#fff6e6", "#ffd23c", "#ff9a86")]
    B = K.SB("kk_b_cfl")
    n = 0
    while n < 46:
        x, y = rng.uniform(-18, 18), rng.uniform(-8.2, 30)
        if (abs(x) < 7.4 and y > -5.4) or y < edge(x) + 1.0:
            continue
        n += 1
        F.flower(B, x, y, height(x, y), rng.uniform(0.7, 1.0), st, ps[n % 3], ht, rng)
    B.build()
    for i, (x, y, s) in enumerate(((-7.0, -7.0, 0.9), (-8.6, -6.2, 0.6), (3.6, -7.6, 0.55), (10.5, 8.0, 1.1), (-10.6, 12.0, 1.2))):
        T = YG.Stamp("kk_b_tf%d" % i, lambda q, s=s, i=i: YG.tuft(q, 0.0, 0.0, 1.3 * s, rng, gt[i % 2], 7))
        T.place(x, y, height(x, y), 1.0, 0.0, (2.0, 1.1 * i))
        T.close()
    wd = P("#8a6450", 0.9, 0.06)
    gn = [F.leaf_mat("kk_b_gn%d" % i, *c) for i, c in enumerate((("#5a9a46", "#aad868"), ("#68a64e", "#b8e074")))]
    for i, (x, y, s) in enumerate(((-16.0, 6.0, 1.2), (17.0, 9.0, 1.3), (-14.0, 34.0, 1.3), (12.0, 40.0, 1.3), (-2.0, 52.0, 1.4), (30.0, 34.0, 1.5), (-32.0, 30.0, 1.5))):
        F.round_tree("kk_b_ct%d" % i, x, y, height(x, y), s, wd, gn, rng)
    rk = J.rockmat(t)
    for i, (x, y, top, R) in enumerate(((-34.0, -120.0, 12.0, 24.0), (35.0, -130.0, 16.0, 26.0), (-58.0, -160.0, 26.0, 34.0), (62.0, -170.0, 30.0, 36.0), (-95.0, -120.0, 30.0, 34.0), (100.0, -110.0, 28.0, 34.0))):
        J.peak("kk_b_cpk%d" % i, x, y, -50.0, top, R, 1.9 * i + 0.4, rk)
    J.sea_of_clouds("kk_b_csea", [(x + 12 * (j % 2), y, -12.0 + 1.6 * math.sin(x * 0.5 + y), 13.0 + 0.05 * abs(y)) for j, y in enumerate((-44.0, -62.0, -84.0, -112.0, -150.0, -200.0, -260.0, -340.0)) for x in range(-150, 151, 30)], t, rng)
    J.clouds("kk_b_ccl", [(-150.0, -640.0, 150.0, 34.0), (160.0, -660.0, 190.0, 38.0), (-190.0, -680.0, 300.0, 32.0), (370.0, -540.0, 230.0, 46.0), (-390.0, -520.0, 250.0, 48.0), (120.0, 640.0, 230.0, 42.0), (-140.0, 660.0, 290.0, 44.0)], t, rng)
    m = M("kk_b_cmt_" + t, J.MOUNT[t][1], 0.98, spec=0.02)
    YG.ridge("kk_b_crf", 260.0, 34.0, 9.0, 2.0, m, -360.0, 360.0, back=-1.0)
    K.front_fill("#fff2e0" if t == "day" else "#ffe2cc", 0.45 if t == "day" else 0.6)
