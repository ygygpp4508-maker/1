# -*- coding: utf-8 -*-
"""kk_room: 초가 방 안 (38편 세트A, 전부 직접 모델링, 글씨 없음).

방 x ±6.6, y -6(뒤벽)..19(앞벽), 옆 천장 z 8, 가운데 11.4. 바닥 z=0. 앞 무대 [-5..5, -3..14] 비움.
뒤 가운데 창호문 (0,-6), 화면 왼쪽 뒤 이불 더미 (5.0,-4.6), 화면 오른쪽 뒤 등잔 (-4.7,-4.4). 룩 kk = warm night
"""
import math

import kk_kita as A

K, P, W, SB = A.K, A.P, A.W, A.SB
HW, YB, YF, Z0, Z1 = 6.6, -6.0, 19.0, 8.0, 11.4


def floor_mat():
    """기름 먹인 노란 장판: 넓은 네모 장."""
    def mk(nm):
        n = K.Nodes(nm, 0.5, 0.28)
        mm = n.math
        col = n.blotch("#e3b45e", "#d6a24c", 0.12)
        for v, o in ((n.x, 1.6), (n.y, 0.6)):
            f = mm("ABSOLUTE", mm("SUBTRACT", mm("FLOORED_MODULO", mm("DIVIDE", mm("ADD", v, o), 3.2), 1.0), 0.5))
            col = n.mix(A.PK.D.ramp01(n, f, 0.474, 0.486), col, "#bb8638")
        return n.done(col)
    return K.cached("kk_flr", mk)


def quilt(B, x, y, z, w, d, h, c, c2, yaw=0.0):
    """개어 둔 두툼한 이불 한 장: 앞쪽 접힌 자리에 색 띠."""
    W.plate(B, (x, y, z), w, d, h, P(c, 0.95, 0.05), 0.35, h * 0.42, "z+", yaw)
    W.plate(B, (x, y + 0.06, z + h * 0.24), w * 0.34, d + 0.02, h * 0.52, P(c2, 0.95, 0.05), 0.35, h * 0.2, "z+", yaw)


def build(rng, lk):
    k = lk.get("kk", "warm")
    night = k == "night"
    mud, wd, wd2 = A.blot("kk_mudi", "#dcae72", "#cc9a60", 0.22), P(A.WOOD, 0.8, 0.14), P(A.WOOD2, 0.8, 0.14)
    B = SB("kk_rfloor")
    W.plate(B, (0, (YB + YF) / 2, -0.4), 2 * HW + 1.0, YF - YB + 1.0, 0.4, floor_mat(), 0.05, 0.02)
    W.done(B)
    # ---------------- 벽과 천장
    sec = [(-HW - 0.2, -0.3), (HW + 0.2, -0.3), (HW + 0.2, Z0), (0.0, Z1 + 0.2), (-HW - 0.2, Z0)]
    B = SB("kk_rwall")
    A.shape(B, (0, YB - 0.4, 0), sec, 0.4, mud, "y+", 0.02)
    cl = A.blot("kk_ceil", "#c99a5a", "#b98a4e", 0.25)
    for s in (-1, 1):
        W.plate(B, (s * (HW + 0.4), (YB + YF) / 2, Z0 / 2), YF - YB + 1.0, Z0 + 1.0, 0.4, mud, 0.05, 0.02, "x-" if s > 0 else "x+")
        a, b = (s * (HW + 0.3), Z0 - 0.15), (0.0, Z1)
        q = [(a[0], a[1]), (b[0], b[1]), (b[0], b[1] + 0.4), (a[0], a[1] + 0.4)]
        q = q if s > 0 else q[::-1]
        A.loft(B, [[(x, y, z) for x, z in q] for y in (YB - 0.4, YF + 0.4)], cl)
    W.done(B, 40)
    # ---------------- 서까래, 기둥, 보
    B = SB("kk_rwood")
    sl = math.atan2(Z1 - Z0, HW)
    for i in range(12):
        y = YB + 1.1 + 2.08 * i
        for s in (-1, 1):
            A.capsule(B, (s * (HW + 0.15), y, Z0 - 0.17), (0.0, y, Z1 - 0.12), 0.23, wd, 18)
    A.cyl(B, (0, YB - 0.1, Z1 - 0.32), (0, 1, 0), 0.36, YF - YB + 0.2, wd2, sides=26)
    for y in (YB + 0.12, 1.4, 15.0, YF - 0.12):
        for s in (-1, 1):
            A.cyl(B, (s * (HW - 0.02), y, -0.1), (0, 0, 1), 0.32, Z0 + 0.1, wd2, sides=22)
        if y > 0:
            A.cyl(B, (-HW, y, Z0 - 0.42), (1, 0, 0), 0.27, 2 * HW, wd2, sides=24)
            A.cyl(B, (0, y, Z0 - 0.4), (0, 0, 1), 0.22, Z1 - Z0, wd2, sides=20)
    W.plate(B, (0, YB - 0.06, Z0 - 0.3), 2 * HW, 0.5, 0.34, wd2, 0.1, 0.06, "y+")
    for s in (-1, 1):
        W.plate(B, (s * (HW + 0.06), (YB + YF) / 2, 0.24), YF - YB, 0.5, 0.2, wd2, 0.06, 0.04, "x-" if s > 0 else "x+")
        W.plate(B, (s * 4.45, YB - 0.06, 0.24), 4.1, 0.5, 0.2, wd2, 0.06, 0.04, "y+")
    W.done(B, 45)
    # ---------------- 창호문과 창
    B, G = SB("kk_rdoor"), SB("kk_rpaper")
    pm = A.glow("#8a86d8", 0.62) if night else A.glow("#ffd79a", 0.98)
    A.changho(B, G, 0.0, YB, 0.35, 4.0, 5.6, "y+", pm, 2, 4, 2)
    for s in (-1, 1):
        for y in (5.5, 14.4):
            A.changho(B, G, s * HW, y, 3.0, 2.8, 2.8, "x-" if s > 0 else "x+", pm, 2, 2, 1)
    W.done(B, 45)
    G.build(shadows=False)
    # ---------------- 화면 왼쪽 뒤: 나지막한 궤와 이불 더미
    B = SB("kk_rbed")
    W.plate(B, (4.75, -4.75, 0.0), 3.1, 1.9, 1.25, P("#7a4a34", 0.6, 0.25), 0.1, 0.07)
    br = P("#c9983f", 0.45, 0.45)
    for x in (3.75, 4.75, 5.75):
        W.plate(B, (x, -3.86, 0.62), 0.3, 0.7, 0.1, br, 0.06, 0.03, "y+")
    for i, (c, c2, w) in enumerate((("#5f8fb8", "#f2e6cc", 2.9), ("#e8a08c", "#f6ddb0", 2.75), ("#8fb47a", "#f2e6cc", 2.85), ("#f0dcb0", "#d8785c", 2.6))):
        quilt(B, 4.75 + 0.06 * (i % 2), -4.75, 1.23 + 0.6 * i, w, 1.75, 0.68, c, c2, (-1.5, 2, -1, 2.5)[i])
    for x, c in ((4.1, "#d8785c"), (5.45, "#5f8fb8")):                                              # 베개
        A.cyl(B, (x - 0.55, -4.7, 4.0), (1, 0, 0), 0.36, 1.1, P("#f6ead0", 0.95, 0.05), sides=24)
        for s in (-1, 1):
            A.cyl(B, (x + s * 0.55 - 0.05, -4.7, 4.0), (1, 0, 0), 0.39, 0.1, P(c, 0.9), sides=24)
    W.done(B, 50)
    # ---------------- 화면 오른쪽 뒤: 등잔대와 작은 서랍장
    B = SB("kk_rlamp")
    x, y = -4.75, -4.5
    W.plate(B, (x, y - 0.2, 0.0), 2.5, 1.8, 1.9, P("#8a5638", 0.6, 0.25), 0.1, 0.07)
    for i in range(2):
        W.plate(B, (x, y + 0.64, 0.52 + 0.82 * i), 2.1, 0.66, 0.12, P("#a06a46", 0.6, 0.25), 0.08, 0.04, "y+")
        A.ball(B, (x, y + 0.84, 0.52 + 0.82 * i), 0.12, 0.1, 0.12, br, 16, 10)
    A.lathe(B, x, y, A.curve([(0.62, 1.86), (0.66, 1.95), (0.5, 2.08), (0.16, 2.2), (0.12, 2.6), (0.2, 2.8), (0.12, 3.0), (0.12, 3.5), (0.5, 3.62), (0.62, 3.78), (0.54, 3.8), (0.3, 3.7), (0.02, 3.7)], 3), P("#c9983f", 0.45, 0.45), 34)
    A.capsule(B, (x, y, 3.68), (x, y, 3.88), 0.07, P(A.PAPER, 0.9), 10)
    A.jar(B, x + 0.85, y - 0.35, 1.88, 0.42, P("#5f9c8c", 0.45, 0.35), P("#4a8678", 0.45, 0.35))
    W.done(B, 50)
    A.flame("kk_rfl", x, y, 3.86, 0.95)
    # ---------------- 벽에 건 것: 삿갓, 마늘, 옥수수, 짚신
    B = SB("kk_rhang")
    hx, hz = -4.6, 6.0
    A.loft(B, [[(hx + r * math.cos(t), YB + d, hz + r * math.sin(t)) for t in (2 * math.pi * i / 40 for i in range(40))] for r, d in ((1.05, 0.06), (1.12, 0.12), (1.05, 0.2), (0.62, 0.42), (0.2, 0.66), (0.03, 0.7))][::1], A.straw_mat())
    A.torus(B, (hx, YB + 0.42, hz), 0.62, 0.07, P(A.ROPE, 0.95), "y", 36, 10)
    for x, corn in ((3.0, 0), (5.75, 1), (4.4, 1)):
        A.capsule(B, (x, YB + 0.32, 7.3), (x, YB + 0.32, 5.2), 0.08, P(A.ROPE, 0.95), 10)
        for i in range(6):
            q = 0.25 * (1 if i % 2 else -1)
            if corn:
                A.ball(B, (x + q, YB + 0.36, 6.85 - 0.32 * i), 0.16, 0.16, 0.38, P("#f2bd42", 0.8), 16, 11)
            else:
                A.ball(B, (x + q, YB + 0.36, 6.85 - 0.32 * i), 0.26, 0.24, 0.24, P("#f4e8d4", 0.8), 18, 11)
    # 옆벽 가까이: 항아리 셋
    j, j2 = P("#8a4c34", 0.45, 0.35), P("#74402e", 0.45, 0.35)
    for x, y, s in ((5.65, 3.0, 0.72), (5.75, 8.6, 0.6), (-5.7, 9.9 - 1.5, 0.7)):
        A.jar(B, x, y, 0.0, s, j, j2)
    W.done(B, 60)
    # ---------------- 앞 벽 (반대로 볼 때)
    with K.cut((0.0, YF - 1.1, 0.0), (0.0, -1.0, 0.0)):
        B, G = SB("kk_rfront"), SB("kk_rfpaper")
        A.shape(B, (0, YF + 0.4, 0), sec, 0.4, mud, "y-", 0.02)
        A.changho(B, G, 0.0, YF, 0.35, 4.0, 5.6, "y-", pm, 2, 4, 2)
        W.plate(B, (0, YF + 0.06, Z0 - 0.3), 2 * HW, 0.5, 0.34, wd2, 0.1, 0.06, "y-")
        W.done(B, 45)
        G.build(shadows=False)
    # ---------------- 빛
    if night:
        t = K.area((0.0, 4.0, 7.0), "#8a80dc", 230.0, size=6.0)
        t.data.use_shadow = True
        K.area((0.0, 13.5, 7.0), "#8a80dc", 170.0, size=6.0)
        K.light((-4.4, -3.6, 4.6), "#ffb45c", 330.0, 0.9).data.use_shadow = False
        K.front_fill("#ffe0c0", 1.35, 10.0)
        A.S.sun(1.1, 12.0, 180.0, "#f0cfc0", 20.0, False).data.specular_factor = 0.0
    else:
        t = K.area((0.0, 4.0, 7.0), "#ffe2ba", 330.0, size=6.0)
        t.data.use_shadow = True
        K.area((0.0, 13.5, 7.0), "#ffd9a4", 230.0, size=6.0)
        K.light((-4.4, -3.6, 4.6), "#ffc07a", 170.0, 0.9).data.use_shadow = False
        K.front_fill("#fff0dc", 1.25, 12.0)
        A.S.sun(0.9, 12.0, 180.0, "#ffdcbc", 20.0, False).data.specular_factor = 0.0
