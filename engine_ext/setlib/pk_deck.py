# -*- coding: utf-8 -*-
"""pk_deck: 28편 해적선 갑판 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 나무 바닥 x -9.4..9.4, y -10..44, 완전히 평평. 빈 무대 [-8.4..8.4, -4.4..40].
- 뒤: 난간 y=-9.7 (높이 2.7), 가운데 키 받침 (x -2.6..2.6, y -9.2..-5.4, 높이 0.7) 위에 큰 키, 가운데 높이 3.7.
- 화면 오른쪽 뒤 큰 돛대 (x -5.6, y -7.4) + 말아 묶은 돛 (z 12.6, 19.4), 밧줄 사다리. 화면 왼쪽 뒤 깃대와 파도·별 깃발 (x 6.1).
- 옆: 나무 뱃전 x=±9.7, 높이 2.6. 통·상자는 왼쪽 뒤 구석.
- 반대 샷: y 44 에 앞쪽 선실 벽 (카메라가 뒤로 가면 숨음).
- 바다 면 z=-5.5, 48프레임 반복. 폭풍 때는 뒤쪽 파도 마루가 수평선 위로 올라옴 (배 둘레는 낮음).
룩: pk_deck_sunset / _morning / _storm / _legend.
"""
import math
import random

import pk_kita as P
import sets as S

K, M = P.K, P.M
X, YB, YE = 9.7, -9.7, 44.0
SEA = {   # 먼 색, 가까운 색, 물마루, 거품
    "sunset": ("#a4588c", "#7c5a9c", "#f08e80", "#ffe6c0"),
    "morning": ("#3f8fd4", "#2fa3cc", "#7fd8da", "#ffffff"),
    "storm": ("#24446a", "#1f5570", "#4d8f9c", "#dcecf0"),
    "legend": ("#4a3f9c", "#3c3f98", "#7a78d0", "#e0d8ff")}


def rail(B, p, q, m, cap, step=1.55, h=2.7):
    """배 난간: 가운데가 불룩한 굵은 기둥 + 넓은 손잡이."""
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
    n = max(1, int(round(L / step)))
    for i in range(1, n):
        x, y = p[0] + d[0] * L * i / n, p[1] + d[1] * L * i / n
        P.lathe(B, x, y, [(0.2, 0.3), (0.2, 0.62), (0.13, 0.74), (0.23, 1.25), (0.13, 1.92), (0.19, 2.04), (0.19, h - 0.2)], m, 18)
    for z, w in ((0.42, 0.44), (h - 0.1, 0.62)):
        K.rbox("pk_dk_rail", ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, z), (L + 0.2 if d[0] else w, w if d[0] else L + 0.2, 0.26 if z > 1 else 0.3), cap, bevel=0.09)


def build(rng, lk):
    rng = random.Random(2801)
    mode = lk.get("pk", "sunset")
    dark = mode in ("storm", "legend")
    storm = mode == "storm"
    mid, drk, lit, red = (P.wood("pk_dk", k) for k in ("mid", "dark", "light", "red"))
    brass, iron = M("pk_brass", "#d8aa48", 0.35, spec=0.6), M("pk_iron", "#4c5260", 0.45, spec=0.5)
    rope, cloth = M("pk_rope", "#dcbc82", 0.9, spec=0.1), M("pk_canvas", "#f3e6c8", 0.92, spec=0.08)
    deck = K.planks("pk_dk_floor", ("#c08a54", "#b67f4a", "#ca9661"), 1.55, 0.5 if storm else 0.62, seam="#875a34")
    amp = {"storm": 6.2, "sunset": 0.8, "morning": 0.85, "legend": 0.7}[mode]
    P.sea("pk_dk_sea_" + mode, -5.5, SEA[mode], amp, (1.12, 1.5) if storm else (1.12, 1.32), ship=(11.0, -13.0, 48.0),
          near_amp=0.17 if storm else 0.8, glint={"sunset": (25.0, "#ffe09a", 0.75), "legend": (-21.0, "#d8ccff", 0.6)}.get(mode))
    # ---------------- 갑판과 선체
    B = K.Batch("pk_dk_floor")
    B.box((0.0, (YB + YE) / 2, -0.4), (2 * X - 0.1, YE - YB, 0.8), deck)
    B.build()
    B = K.Batch("pk_dk_hull")
    B.box((0.0, (YB + YE) / 2, -5.0), (2 * X + 0.9, YE - YB + 0.9, 8.5), drk)
    B.box((0.0, (YB + YE) / 2, -1.6), (2 * X + 1.4, YE - YB + 1.4, 0.8), brass if mode == "legend" else red)
    K.bev(B.build(), 0.08)
    # ---------------- 뒤 난간 + 옆 뱃전
    G = P.SB("pk_dk_bal")
    rail(G, (-9.2, YB), (9.2, YB), lit, mid)
    K.smooth(G.build(), 50)
    B = K.Batch("pk_dk_side")
    side = K.planks("pk_dk_sidem", ("#9a6638", "#915e33", "#a36e3f"), 0.0001 + 3.1, 0.65, axis="y", seam="#6d4526")
    for sx in (-1, 1):
        B.box((sx * X, (YB + YE) / 2, 1.0), (0.5, YE - YB, 3.0), side)
    B.build()
    for sx in (-1, 1):
        K.rbox("pk_dk_cap", (sx * X, (YB + YE) / 2, 2.62), (0.86, YE - YB + 0.4, 0.28), mid, bevel=0.1)
        K.rbox("pk_dk_kick", (sx * (X - 0.3), (YB + YE) / 2 + 0.3, 0.22), (0.3, YE - YB - 0.7, 0.5), drk, bevel=0.06)
        for y in (-6.4, 0.6, 7.6, 14.6, 21.6, 28.6, 35.6):                              # 뱃전 안쪽 굵은 버팀대
            K.rbox("pk_dk_rib", (sx * (X - 0.34), y, 1.28), (0.44, 0.6, 2.44), drk, bevel=0.07)
        K.rbox("pk_dk_post", (sx * X, YB, 1.7), (1.0, 1.0, 3.7), drk, bevel=0.12)
        G = P.SB("pk_dk_knob")
        P.lathe(G, sx * X, YB, P.curve([(0.32, 3.5), (0.42, 3.62), (0.3, 3.78), (0.46, 4.08), (0.38, 4.38), (0.06, 4.58)]), brass, 32)
        G.build()
    # ---------------- 키 받침과 키
    K.rbox("pk_dk_pod", (0.0, -7.3, 0.35), (5.2, 3.8, 0.7), mid, bevel=0.1)
    K.rbox("pk_dk_step", (0.0, -5.15, 0.17), (3.4, 0.8, 0.36), lit, bevel=0.08)
    G = P.SB("pk_dk_stand")
    P.lathe(G, 0.0, -7.75, [(0.95, 0.6), (0.95, 0.86), (0.5, 1.05), (0.36, 1.7), (0.42, 2.6), (0.52, 3.3), (0.5, 4.0), (0.2, 4.25)], drk, 28)
    G.build()
    P.wheel("pk_dk_wheel", 0.0, -7.0, 3.55, 1.45)
    # ---------------- 큰 돛대
    mx, my = -5.6, -7.4
    G = P.SB("pk_dk_mast")
    P.lathe(G, mx, my, [(1.05, -0.1), (1.05, 0.3), (0.86, 0.5), (0.7, 0.8), (0.64, 8.0), (0.56, 16.0), (0.44, 27.0), (0.1, 27.4)], mid, 32)
    for z, r in ((3.4, 0.68), (9.6, 0.64), (15.6, 0.58)):
        P.lathe(G, mx, my, [(r - 0.1, z), (r + 0.09, z + 0.05), (r + 0.09, z + 0.5), (r - 0.1, z + 0.55)], iron, 32)
    G.build()
    for z, hw, r in ((13.4, 7.6, 0.3), (20.4, 5.6, 0.25)):                                 # 가로대 + 말아 묶은 돛
        G = P.SB("pk_dk_yard")
        K.capsule(G, (mx - hw, my + 0.72, z), (mx + hw, my + 0.72, z), r, drk, 18)
        P.torus(G, (mx, my + 0.12, z), 0.72, 0.13, rope, "z", 32, 10)
        G.build()
        P.furled("pk_dk_sail", mx - hw + 0.7, mx + hw - 0.7, my + 0.86, z - 0.72, 0.86 if z < 15 else 0.7, cloth, rope, 7 if z < 15 else 5)
    G = P.SB("pk_dk_nest")                                                                   # 망루
    P.lathe(G, mx, my, [(0.6, 15.9), (1.5, 16.6), (1.62, 16.7), (1.62, 16.95), (0.5, 17.0)], drk, 32)
    P.torus(G, (mx, my, 18.35), 1.56, 0.13, mid, "z", 40, 12)
    for k in range(8):
        a = math.pi * k / 4
        K.cyl(G, (mx + 1.5 * math.cos(a), my + 1.5 * math.sin(a), 16.8), (0, 0, 1), 0.1, 1.5, mid, sides=12)
    G.build()
    G = P.SB("pk_dk_shroud")                                                                 # 밧줄 사다리 (굵은 밧줄만)
    foot = [(-9.55, y, 2.7) for y in (-5.6, -3.7, -1.8)]
    top = (mx - 0.35, my + 0.3, 15.9)
    at = lambda f, t: tuple(f[i] + (top[i] - f[i]) * t for i in range(3))                     # noqa: E731
    for f in foot:
        K.capsule(G, f, at(f, 0.985), 0.1, rope, 14)
        P.ball(G, f, 0.24, 0.24, 0.2, iron, 16, 10)
    for k in range(1, 9):
        t = k * 0.092
        K.capsule(G, at(foot[0], t), at(foot[2], t), 0.085, rope, 12)
    G.build()
    # ---------------- 깃대 + 깃발 (화면 왼쪽 뒤)
    G = P.SB("pk_dk_pole")
    P.lathe(G, 6.1, -9.0, [(0.42, -0.05), (0.42, 0.4), (0.24, 0.6), (0.2, 6.0), (0.16, 12.3)], mid, 24)
    P.ball(G, (6.1, -9.0, 12.5), 0.34, 0.34, 0.34, brass, 24, 14)
    G.build()
    P.flag("pk_dk_flag", 5.96, -9.0, 8.6, 4.9, 3.25, 1.7 if storm else 1.0, 3 if storm else 2)
    # ---------------- 통·상자·감은 밧줄 (왼쪽 뒤 구석)
    G = P.SB("pk_dk_brl")
    P.barrel(G, 8.0, -4.7, 0.0, 0.95, 2.35)
    P.barrel(G, 5.9, -5.9, 0.0, 0.9, 2.2)
    P.barrel(G, -8.2, -5.0 + 9.6, 0.0, 0.9, 2.2)
    K.smooth(G.build(), 50)
    P.crate("pk_dk_cr", 8.0, -7.3, 0.0, 1.9, 0.0)
    P.crate("pk_dk_cr2", 8.1, 7.9, 0.0, 1.7, 8.0)
    G = P.SB("pk_dk_coil")
    for k in range(3):
        P.torus(G, (-3.55, -7.6, 0.2 + 0.31 * k), 0.62 - 0.03 * k, 0.18, rope, "z", 36, 12)
    G.build()
    # ---------------- 등불
    G = P.SB("pk_dk_lamp")
    K.capsule(G, (mx + 0.4, my + 0.4, 7.3), (mx + 1.5, my + 1.0, 7.5), 0.11, iron, 14)
    P.lantern(G, mx + 1.5, my + 1.0, 7.46, 1.15, dark or mode == "sunset")
    for x in (X, -X):                                                                          # 옆 뱃전 앞쪽 기둥 등
        for y in (11.0, 25.0):
            P.lathe(G, x, y, [(0.2, 2.6), (0.13, 2.8), (0.13, 3.3), (0.3, 3.4), (0.3, 3.5)], iron, 18)
            P.lathe(G, x, y, [(0.2, 3.42), (0.32, 3.56), (0.36, 3.84), (0.3, 4.12), (0.18, 4.24)], P.glow("#ffd68a", 3.6) if dark or mode == "sunset" else M("pk_lampoff", "#fff0cc", 0.4), 20)
            P.lathe(G, x, y, [(0.42, 4.18), (0.4, 4.32), (0.1, 4.56)], iron, 20)
    G.build(shadows=False)
    # ---------------- 앞쪽 선실 벽 (반대 샷 배경)
    with K.cut((0.0, YE - 0.6, 0.0), (0.0, -1.0, 0.0)):
        wall = K.planks("pk_dk_wall", ("#a8713f", "#9d6838", "#b27a47"), 1.9, 0.65, seam="#6d4526")
        K.rbox("pk_dk_fc", (0.0, YE + 1.2, 4.2), (2 * X + 1.6, 3.6, 8.6), wall, bevel=0.15)
        K.rbox("pk_dk_fct", (0.0, YE + 1.0, 8.7), (2 * X + 2.6, 4.8, 0.6), drk, bevel=0.15)
        K.rbox("pk_dk_fcd", (0.0, YE - 0.62, 2.9), (3.7, 0.3, 5.9), drk, bevel=0.12)
        K.rbox("pk_dk_fcd2", (0.0, YE - 0.78, 2.8), (2.9, 0.24, 5.2), red, bevel=0.1)
        G = K.Batch("pk_dk_port")
        for x in (-6.0, 6.0):
            K.porthole(G, x, YE - 0.6, 4.6, 1.0, "y", -1, dark or mode == "sunset", brass)
        K.smooth(G.build())
    # ---------------- 하늘과 빛
    P.heaven(mode, rng)
    if storm:
        K.front_fill("#dfe6ff", 0.95)
        K.light((mx + 1.5, my + 2.2, 6.4), "#ffd08a", 130.0, 0.6)
        K.area((0.0, 14.0, 13.0), "#d4e0ff", 1050.0, size=16.0)
    elif mode == "legend":
        K.front_fill("#d8d0ff", 0.8)
        K.light((mx + 1.5, my + 2.2, 6.4), "#ffd08a", 150.0, 0.6)
    else:
        K.front_fill("#ffdcc0" if mode == "sunset" else "#fff4e4", 0.5)
