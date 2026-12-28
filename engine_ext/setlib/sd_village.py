# -*- coding: utf-8 -*-
"""sd_village: 39편 해바라기 마을 광장 (engine_ext 2026-12, 전부 직접 모델링. 간판 글자만 OFL 글꼴).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽)
- 앞 무대 [-7..7, -5..15] 비움, 평평 z 0.
- 빵집 "마리네 빵집" (4.7,-12) 화면 왼쪽, 오른쪽 집 (-5.4,-13), 가운데 뒤 높은 집 (-0.4,-25), 우물 (-0.6,-8.6).
- 큰 해바라기는 양옆 x ±7.8 바깥.
룩: sd_village_day / sd_village_fire (지붕 위 통통한 만화 불꽃) / sd_village_ash (불 꺼진 새벽, 해바라기 한 송이만 (2.6,-7.2)).
"""
import math
import random

import bpy

import sd_kitb as Z
import sets as S

K, P, V = Z.K, Z.P, Z.V

HOUSES = (  # 이름, x, y, yaw, 반폭, 깊이, 벽 높이, 지붕 높이, 벽색, 덧문색
    ("bak", 4.7, -12.0, 5.0, 3.4, 5.4, 4.5, 3.3, "#fbe8c4", "#3f8c8a"),
    ("rt", -5.4, -13.0, -7.0, 3.1, 5.2, 4.3, 3.5, "#f7dcb0", "#d98a5b"),
    ("bk", -0.4, -25.0, 0.0, 3.6, 5.6, 7.0, 4.0, "#fdeccc", "#5a8cb8"),
    ("l2", 14.0, -7.5, 42.0, 3.2, 5.2, 4.4, 3.4, "#f7dcb0", "#d0a13c"),
    ("r2", -14.2, -8.0, -42.0, 3.2, 5.2, 4.6, 3.4, "#fbe8c4", "#3f8c8a"),
    ("l3", 10.6, -24.0, 10.0, 3.2, 5.2, 5.4, 3.6, "#fdeccc", "#d98a5b"),
    ("r3", -11.2, -25.0, -10.0, 3.3, 5.2, 5.6, 3.6, "#fbe8c4", "#d0a13c"),
    ("f1", 14.5, 20.0, 140.0, 3.2, 5.2, 4.4, 3.4, "#fbe8c4", "#5a8cb8"),
    ("f2", -14.5, 21.0, 220.0, 3.2, 5.2, 4.6, 3.4, "#f7dcb0", "#3f8c8a"),
    ("f3", 5.0, 32.0, 176.0, 3.4, 5.2, 4.8, 3.6, "#fdeccc", "#d98a5b"),
    ("f4", -5.6, 33.0, 184.0, 3.3, 5.2, 4.6, 3.4, "#fbe8c4", "#d0a13c"),
)
ROOF = {"day": ("#e8623c", "#d9532f"), "fire": ("#c84c34", "#b8402c"), "ash": ("#4e464c", "#443c44")}


def ground(x, y):
    r = math.hypot(x, y)
    return 8.0 * Z.ss((r - 48.0) / 60.0) * (0.6 + 0.4 * math.sin(x * 0.05 + 1.2) * math.cos(y * 0.043))


def dirt(x, y):
    r = math.hypot(x * 1.05, (y - 3.0) * 0.72)
    a = math.atan2(y - 3.0, x)
    e = 11.5 + 0.7 * math.sin(5 * a + 0.6) + 0.4 * math.sin(9 * a)
    lane = 2.6 + 0.4 * math.sin(y * 0.4)                                                 # 가운데 뒤로 가는 골목
    d = max(e - r, lane - abs(x + 0.4) if -22 < y < 60 else -9.0)
    return min(1.0, max(0.0, 0.5 + d * 0.5))


def tone(t, c):
    """룩에 따라 벽·나무색: 잿빛 새벽이면 그을린 색."""
    if t != "ash":
        return c
    return {"#fbe8c4": "#8c8484", "#f7dcb0": "#7e7678", "#fdeccc": "#948c8c", "#8a5a3c": "#3c3438", "#a8a4a4": "#76727a", "#b8b4b0": "#827e86"}.get(c, "#4c444a")


def house(t, nm, x, y, yaw, w, d, h, rh, wall, shut):
    """통통한 나무 뼈대 집. 앞면은 로컬 y 0 (+y 를 봄)."""
    sh = Z.Shape()
    wl, wd, st, sc = P(tone(t, wall), 0.92, 0.05), P(tone(t, "#8a5a3c"), 0.82, 0.1), P(tone(t, "#a8a4a4"), 0.95, 0.05), P(tone(t, shut), 0.85, 0.1)
    Z.box(sh, -w, w, -d, 0.0, -0.3, h + 0.1, wl, 0.08)
    sh.prism([(-w, h), (w, h), (0.0, h + rh - 0.05)], -d + 0.05, -0.05, wl, 0.0)                    # 박공 벽
    Z.box(sh, -w - 0.16, w + 0.16, -d - 0.16, 0.16, -0.4, 0.55, st, 0.12)                          # 돌 밑단
    for s in (-1, 1):                                                                          # 모서리 기둥과 가로대
        Z.box(sh, s * w - 0.24, s * w + 0.24, -0.3, 0.2, 0.4, h + 0.05, wd, 0.07)
    Z.box(sh, -w - 0.3, w + 0.3, -0.3, 0.28, h - 0.12, h + 0.26, wd, 0.07)
    if h > 6:
        Z.box(sh, -w + 0.2, w - 0.2, -0.3, 0.13, h * 0.52, h * 0.52 + 0.34, wd, 0.06)
    Z.box(sh, -0.19, 0.19, -0.3, 0.16, h + 0.2, h + rh - 0.4, wd, 0.06)
    if nm != "bak":
        sh.prism([(math.cos(a) * 0.62, h + rh * 0.36 + 0.62 * math.sin(a)) for a in (Z.TAU * k / 28 for k in range(28))], -0.2, 0.3, wd, 0.06)      # 다락 둥근 창
    lit = {"day": ("#a8dcf0", 0.8), "fire": ("#ffb050", 1.15), "ash": ("#2c282e", 0.0)}[t]
    gl = V.sky_glow("sd_win_" + t, *lit) if lit[1] else P(lit[0], 0.9, 0.04)
    if nm != "bak":
        sh.prism([(math.cos(a) * 0.42, h + rh * 0.36 + 0.42 * math.sin(a)) for a in (Z.TAU * k / 28 for k in range(28))], 0.1, 0.38, gl, 0.0)

    def window(cx, cz, ww=1.2, hh=1.35, leaves=True):
        Z.box(sh, cx - ww / 2 - 0.17, cx + ww / 2 + 0.17, -0.2, 0.16, cz - hh / 2 - 0.17, cz + hh / 2 + 0.17, wd, 0.05)
        Z.box(sh, cx - ww / 2, cx + ww / 2, 0.0, 0.23, cz - hh / 2, cz + hh / 2, gl, 0.0)
        Z.box(sh, cx - 0.06, cx + 0.06, 0.1, 0.32, cz - hh / 2 - 0.02, cz + hh / 2 + 0.02, wd, 0.02)
        Z.box(sh, cx - ww / 2 - 0.02, cx + ww / 2 + 0.02, 0.1, 0.3, cz - 0.06, cz + 0.06, wd, 0.02)
        Z.box(sh, cx - ww / 2 - 0.3, cx + ww / 2 + 0.3, -0.1, 0.42, cz - hh / 2 - 0.36, cz - hh / 2 - 0.12, wd, 0.05)
        if leaves:
            for q in (-1, 1):
                a = cx + q * (ww / 2 + 0.5)
                Z.box(sh, a - 0.29, a + 0.29, -0.1, 0.24, cz - hh / 2 - 0.04, cz + hh / 2 + 0.08, sc, 0.06)

    def door(cx):
        ar = lambda q, z: [(cx - q, 0.0), (cx + q, 0.0), (cx + q, z)] + [(cx + q * math.cos(math.pi * k / 14), z + q * math.sin(math.pi * k / 14)) for k in range(1, 14)] + [(cx - q, z)]      # noqa: E731
        sh.prism(ar(0.98, 1.95), -0.2, 0.26, wd, 0.06)
        sh.prism(ar(0.76, 1.95), 0.0, 0.34, sc, 0.05)
        sh.sphere((cx - 0.5, 0.42, 1.45), 0.12, P("#e0ae4c", 0.5, 0.35))
        Z.box(sh, cx - 1.15, cx + 1.15, -0.1, 0.85, -0.3, 0.2, st, 0.08)

    if nm == "bak":
        door(-2.05)
        window(1.0, 2.1, 2.7, 1.5, False)
        Z.box(sh, -0.6, 2.75, -0.1, 0.95, 1.0, 1.22, wd, 0.06)                                    # 빵 진열대
        n = 8                                                                                   # 줄무늬 차양
        for k in range(n):
            a = -0.75 + 3.5 * k / n
            b = a + 3.5 / n
            c = P(tone(t, "#e8623c" if k % 2 else "#f4e2b8"), 0.9, 0.05)
            ob = [(a, 0.0, 3.52), (b, 0.0, 3.52), (b, 1.35, 2.98), (a, 1.35, 2.98)]
            aw = Z.SB("sd_aw%d" % k)
            K.loft(aw, [[(p, q, r - 0.09) for p, q, r in ob], [(p, q, r + 0.09) for p, q, r in ob]], c)
            K.capsule(aw, ((a + b) / 2, 1.36, 2.92), ((a + b) / 2, 1.36, 2.76), 0.2, c, 16)
            Z.A.done(aw, 45, (x, y, 0), yaw)
        if t != "ash":
            br = Z.SB("sd_bread")
            for k, (u, q) in enumerate(((-0.1, 0.27), (0.55, 0.3), (1.2, 0.27), (1.85, 0.31), (2.45, 0.26))):
                Z.ball(br, (u, 0.62, 1.22 + q * 0.6), q, q * 0.85, q * 0.72, P(("#d89850", "#c8843c", "#e0a860")[k % 3], 0.8, 0.12), 24, 14)
            Z.A.done(br, 60, (x, y, 0), yaw)
    elif h > 6:
        door(0.0)
        for s in (-1, 1):
            window(2.15 * s, 1.95, 0.95)
            window(1.55 * s, 5.35, 1.05)
    else:
        q = 1 if nm in ("rt", "l2", "f1", "f4") else -1
        door(-1.5 * q)
        window(1.25 * q, 2.35, 1.2, 1.35)
    # 지붕
    cols = ROOF[t]
    if t == "ash" and nm in ("rt", "bk", "l3", "r2"):                                       # 내려앉은 지붕: 굵은 서까래만
        for s in (-1, 1):
            for k in range(4):
                yy = -0.35 - (d - 0.9) * k / 3
                u = (1.0, 0.72, 0.9, 0.5)[(k + (s > 0)) % 4]
                n = Z.SB("sd_raf")
                K.capsule(n, (s * (w + 0.35), yy, h - 0.1), (s * (w + 0.35) * (1 - u), yy + 0.06 * s, h - 0.1 + (rh + 0.3) * u), 0.2, wd, 14)
                Z.A.done(n, 50, (x, y, 0), yaw)
    else:
        V.gable_roof(sh, w + 0.55, h - 0.28, rh + 0.35, -d - 0.45, 0.62, cols, 5, 0.3)
    if nm not in ("rt", "l3"):                                                               # 굴뚝
        Z.box(sh, 1.35, 2.25, -3.6, -2.7, h + 0.3, h + rh + 0.9, st, 0.08)
        Z.box(sh, 1.2, 2.4, -3.75, -2.55, h + rh + 0.75, h + rh + 1.1, wd, 0.08)
    Z.link(sh, "sd_h_" + nm, (x, y, 0.0), yaw)


def sign(x, y, z, yaw, t):
    """나무 간판 "마리네 빵집" (앞 +y, 폭 5)."""
    import kk_kita as KA
    e = S._link(bpy.data.objects.new("sd_sign", None))
    e.location, e.rotation_euler = (x, y, z), (0, math.radians(-1.5), math.radians(yaw))
    B = Z.SB("sd_signb")
    rr = lambda w, h, r: [(sx * (w - r) + r * math.cos(a0 + k * math.pi / 12), sz * (h - r) + r * math.sin(a0 + k * math.pi / 12)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi)) for k in range(7)]      # noqa: E731
    KA.shape(B, (0, -0.14, 0), rr(2.62, 0.66, 0.3), 0.22, P(tone(t, "#8a5a3c"), 0.82, 0.1), e=0.06)
    KA.shape(B, (0, 0.0, 0), rr(2.44, 0.5, 0.22), 0.18, P("#e8c088" if t != "ash" else "#6c6264", 0.85, 0.1), e=0.05)
    obs = Z.A.done(B, 40)
    cu = bpy.data.curves.new("sd_ch", "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y, cu.font = "마리네 빵집", 0.88, 0.04, "CENTER", "CENTER", bpy.data.fonts.load(KA.FONT, check_existing=True)
    cu.materials.append(P("#3a2418" if t != "ash" else "#2c2628", 0.85, 0.08))
    ob = S._link(bpy.data.objects.new("sd_ch", cu))
    ob.location, ob.rotation_euler, ob.visible_shadow = (0, 0.25, 0.0), (math.radians(90), 0, math.radians(180)), False
    for o in obs + [ob]:
        o.parent = e


def well(x, y, t):
    B = Z.SB("sd_well")
    st = [P(tone(t, c), 0.95, 0.05) for c in ("#a8a4a4", "#b8b4b0")]
    wd = P(tone(t, "#8a5a3c"), 0.82, 0.1)
    Z.W.lathe(B, x, y, [(1.3, -0.1), (1.3, 1.35), (1.02, 1.38), (1.0, 0.8), (0.02, 0.8)], st[0], 44)
    for k, zz in enumerate((0.25, 0.75, 1.25)):
        for i in range(9):
            a = Z.TAU * (i + 0.5 * (k % 2)) / 9
            Z.ball(B, (x + 1.3 * math.cos(a), y + 1.3 * math.sin(a), zz), 0.5, 0.5, 0.31, st[(i + k) % 2], 18, 11)
    Z.W.lathe(B, x, y, [(0.98, 0.9), (0.02, 0.92)], P("#4c8cb0" if t != "ash" else "#4c5464", 0.35, 0.4), 36)
    for s in (-1, 1):
        K.capsule(B, (x + 1.62 * s, y, -0.2), (x + 1.62 * s, y, 3.7), 0.18, wd, 16)
    K.capsule(B, (x - 1.85, y, 2.95), (x + 1.85, y, 2.95), 0.15, wd, 14)
    rp = P("#d8b888" if t != "ash" else "#5c5456", 0.95, 0.04)
    Z.hoop(B, (x, y, 2.95), (1, 0, 0), 0.24, 0.1, rp, 24, 10)
    K.capsule(B, (x, y, 2.75), (x, y, 2.3), 0.07, rp, 10)
    Z.W.lathe(B, x, y, [(0.34, 1.6), (0.46, 2.2), (0.46, 2.3), (0.38, 2.3), (0.36, 2.15), (0.02, 2.15)], P(tone(t, "#b88050"), 0.82, 0.1), 28)
    Z.A.done(B, 45)
    sh = Z.Shape()
    V.gable_roof(sh, 1.35, 3.5, 1.15, -2.2, 2.2, ROOF[t], 3, 0.24)
    Z.link(sh, "sd_wellr", (x, y, 0.0), 90.0)


def flame(name, x, y, z, s, i):
    """통통한 만화 불꽃: 겉 주황, 앞으로 도톰하게 나온 노란 속. 48프레임에 느릿하게 너울."""
    out = []
    for k, (q, dy, c, e) in enumerate(((1.0, 0.0, ("#ff7a34", "#ff6a30")[i % 2], 1.0), (0.62, 0.52, "#ffc84c", 1.1), (0.3, 0.86, "#fff0b0", 1.15))):
        G = Z.SB(name + "abc"[k])
        prof = ((-0.12, 0.3), (0.0, 0.62), (0.22, 0.88), (0.5, 0.98), (0.82, 0.88), (1.2, 0.66), (1.6, 0.42), (2.0, 0.2), (2.3, 0.04))
        ln = 0.3 * (1 if i % 2 else -1)
        K.loft(G, [K.oval(ln * q * (max(0.0, v) / 2.3) ** 1.6 + 0.1 * q * math.sin(2.4 * v + i), dy, v * q, r * q, r * q * 0.8, 32) for v, r in prof], V.sky_glow("sd_fl%d%d" % (k, i % 2 if k == 0 else 0), c, e))
        out += G.build(shadows=False)
    for o in out:
        o.location, o.scale = (x, y, z), (s, s, s)
        Z.drive(o, "scale", "%.3f*(1+0.10*sin(frame*2*pi*%d/48+%.2f))" % (s, 1 + i % 2, 1.7 * i), 2)
        Z.drive(o, "rotation_euler", "0.07*sin(frame*2*pi/48+%.2f)" % (1.1 * i), 1)


def roof_fires(rng):
    """지붕마다 불꽃 무더기."""
    i = 0
    for nm, x, y, yaw, w, d, h, rh, _, _ in HOUSES:
        ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        big = 1.35 if nm == "bk" else 1.0
        for u, v, s in ((0.0, -1.0, 1.5), (-1.75, -1.4, 1.1), (1.75, -1.6, 1.15), (0.6, -3.6, 1.6), (-2.7, -3.4, 0.95), (2.75, -3.6, 0.9)):
            z = h - 0.28 + (rh + 0.35) * (1 - abs(u) / (w + 0.55)) + 0.25
            flame("sd_rf%d" % i, x + u * ca - v * sa, y + u * sa + v * ca, z, s * big * rng.uniform(0.92, 1.1), i)
            i += 1


def build(rng, lk):
    t = lk.get("sd", "day")
    rng = random.Random(3902)
    g = {"day": ("#94ca62", "#84bc58", "#ecd2a0", "#e0c492"), "fire": ("#8c7a48", "#7e6c42", "#d09c74", "#c49068"), "ash": ("#808078", "#74746e", "#aca6a4", "#9e9898")}[t]
    Z.ground("sd_vg_" + t, ground, *g, dirt)
    Z.scenery(t, rng, 7.0)
    for hs in HOUSES:
        house(t, *hs)
    sx, sy, syaw, sh = 4.7, -12.0, 5.0, 5.35
    r = math.radians(syaw)
    sign(sx - 0.42 * math.sin(r), sy + 0.42 * math.cos(r), sh, syaw, t)
    well(-0.6, -8.6, t)
    # ---------------- 해바라기
    if t != "ash":
        sf = [V.Stamp("sd_sun%d" % i, V.sunflower(60 + i, q)) for i, q in enumerate((4.4, 3.5, 5.2))]
        pts = [(7.9, -5.6), (9.3, -6.6), (8.6, -3.4), (10.2, -4.2), (8.3, -0.8), (9.9, -1.6), (9.0, 2.0), (10.6, 1.0), (8.4, 5.0), (10.0, 4.2), (9.2, 8.2), (10.8, 7.2), (8.8, 11.4), (10.6, 10.6)]
        for k, (x, y) in enumerate(pts):
            for s in (-1, 1):
                sf[(k + (s > 0)) % 3].place(s * x + 0.3 * s * math.sin(3 * k + s), y + 0.35 * math.sin(5 * k * s), 0.0, rng.uniform(0.92, 1.08), -0.42 * s * (0.5 + 0.03 * (y + 6)), sway=(1.3, k * 0.9 + s))
        for k, (x, y) in enumerate(((1.0, -15.6), (-1.6, -16.4), (1.4, -18.4), (-2.2, -19.2), (12.6, -14.6), (-12.8, -15.4), (13.8, -16.8), (-14.2, -17.6))):
            sf[k % 3].place(x, y, 0.0, 0.8, 0.0, sway=(1.3, k * 1.1))
        for k, (x, y, i, q) in enumerate(((6.1, -7.3, 1, 0.98), (7.3, -8.2, 0, 0.95), (-5.6, -7.0, 0, 0.98), (-4.1, -8.0, 1, 0.98), (-6.9, -8.2, 2, 0.92), (-3.0, -9.4, 1, 0.8),
                                          (8.6, 26.0, 0, 1.0), (9.8, 27.4, 2, 0.9), (1.9, 28.4, 1, 1.0), (-2.1, 29.0, 0, 0.9), (-8.9, 26.6, 0, 1.0), (-10.2, 28.0, 2, 0.9))):
            sf[i].place(x, y, 0.0, q, 0.12 * math.sin(3 * k) + (math.pi if y > 0 else 0.0), sway=(1.3, k * 1.3 + 0.5))     # 화면 안에 보이는 꽃밭
        for q in sf:
            q.close()
    else:
        sf = V.Stamp("sd_sun1", V.sunflower(61, 3.3))                                             # 한 송이만 남음
        sf.place(2.6, -7.2, 0.0, 1.0, 0.0, sway=(1.6, 0.0))
        sf.close()
        B = Z.SB("sd_burnt")                                                                # 타 버린 줄기와 부러진 들보
        ch, ch2 = P("#40383c", 0.95, 0.04), P("#58505a", 0.95, 0.04)
        for k, (x, y, h) in enumerate(((8.2, -4.4, 1.5), (9.6, -2.0, 1.1), (8.8, 1.4, 1.4), (10.0, 4.8, 1.2), (8.6, 8.4, 1.5), (-8.2, -4.0, 1.2), (-9.4, -1.2, 1.5), (-8.7, 2.4, 1.1), (-9.9, 5.6, 1.4), (-8.6, 9.6, 1.2))):
            K.capsule(B, (x, y, -0.1), (x + 0.3 * math.sin(k * 2.1), y, h), 0.13, ch, 12)
        for x0, y0, x1, y1, z in ((7.4, -7.6, 10.6, -6.4, 0.2), (8.0, -6.2, 10.0, -8.4, 0.62), (-3.0, -10.6, -6.4, -9.4, 0.2), (-7.6, -7.4, -10.4, -6.6, 0.2)):
            K.capsule(B, (x0, y0, z), (x1, y1, z + 0.12), 0.24, ch, 16)
        for k, (x, y, r) in enumerate(((7.6, -5.8, 0.8), (-7.4, -6.0, 0.7), (-2.9, -9.4, 0.5), (9.0, 13.0, 0.9), (-9.2, 13.4, 0.8))):
            Z.stone(B, (x, y, 0.1), r * 1.3, r, r * 0.45, ch2, 1.0, k, 26, 14)
        Z.A.done(B, 50)
    B = Z.SB("sd_vst")
    gm = [P(c, 0.95, 0.04) for c in {"day": ("#6cb052", "#7cc05c", "#5ea24c"), "fire": ("#74683c", "#807244", "#685c38"), "ash": ("#686a64", "#74766e", "#5e605c")}[t]]
    for i, (x, y, s) in enumerate(((7.4, -7.4, 0.8), (-7.6, -8.0, 0.8), (7.7, 3.4, 0.7), (-7.7, 0.8, 0.7), (7.8, 9.8, 0.8), (-7.8, 7.0, 0.8), (1.6, -13.0, 0.6), (-1.9, -13.4, 0.6))):
        Z.YG.tuft(B, x, y, s, rng, gm[i % 3], 7)
    B.build()
    if t != "ash":
        T = V.Stamp("sd_vtree", V.puff_tree(9, {"day": ("#62b05c", "#72be64", "#56a454"), "fire": ("#8c5c3c", "#9c6840", "#7c5038")}[t], "sdv" + t))
        for i, (x, y, s) in enumerate(((20, -18, 0.9), (-20, -19, 0.9), (4.8, -36, 1.0), (-6, -38, 1.05), (22, -36, 1.1), (-22, -38, 1.1), (21, 4, 0.85), (-21, 4, 0.85), (22, 32, 1.0), (-23, 34, 1.0), (0, 48, 1.0))):
            T.place(x, y, ground(x, y) - 0.1, s, i * 1.3)
        T.close()
    if t == "fire":
        roof_fires(rng)
