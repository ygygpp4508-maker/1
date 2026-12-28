# -*- coding: utf-8 -*-
"""39편 "방패만 100개 든 기사" 세트B(적군 들판 sd_field, 해바라기 마을 sd_village) 공용 부품 + 룩 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 지어낸 중세풍 판타지, 실제 문장·종교 문양 없음. 간판 글자만 엔진의 OFL 글꼴.

render/ 에 복사해서 setlib/sd_field, setlib/sd_village 가 import 한다. import 되면 LOOKS 에 룩을 등록한다. (kk_kitb, sv_kita 필요)
룩: sd_field_day _eve _storm _dawn _morn / sd_village_day _fire _ash
소품: sd_troops, sd_troops_tired, sd_troops_sh (kingdom_props 끝에서 BUILDERS / SIZES 에 합침)
움직임은 프레임 식 드라이버 (48프레임 반복). 붙는 부품은 0.06 이상 띄우거나 파묻음. 가는 선·반투명 재질 없음.
"""
import math

import bpy

import kk_kitb as J
import sets as S
import sv_kita as V
import yg_kita as YG

K, W, A = J.K, J.W, J.A
P, M, SB, drive = J.P, J.M, J.SB, J.drive
Shape, stone, hoop, grid_mesh, steps, ss, Nodes = V.Shape, V.stone, V.hoop, V.grid_mesh, V.steps, V.ss, V.Nodes
loft, ball, capsule, glow = K.loft, K.ball, K.capsule, V.glow
TAU = 2 * math.pi
NAVY, NAVY2, MUST, CREAM = "#34508e", "#2a4078", "#d8a43c", "#f4e2b8"


# ------------------------------------------------------------------ 룩
def _look(name, tone, **k):
    d = dict(sat=1.08, contrast=0.05, lift=(0.004, 0.002, 0.0), bloom=0.22, bloom_threshold=0.95, bloom_size=0.5, dof=J._DOF, sd=tone, no_stars=True)
    d.update(k)
    S.LOOKS[name] = d


def _sun(e, el, az, c, a=2.5):
    return dict(energy=e, elev=el, az=az, color=c, angle=a)


_look("sd_field_day", "day", haze=dict(color="#d6eaf2", start=60.0, scale=330.0, max=0.6), sun=_sun(2.6, 48.0, 36.0, "#fff0cc"),
      ambient=dict(color="#c0cce6", strength=0.7), sky=J._DAY, clouds=J._DAYC)
_look("sd_field_eve", "eve", exposure=0.1, sat=1.06, lift=(0.012, 0.004, 0.002), bloom=0.3, bloom_threshold=0.9, haze=dict(color="#f8a880", start=50.0, scale=280.0, max=0.62),
      sun=_sun(2.4, 28.0, 48.0, "#ffbc8c", 3.0), ambient=dict(color="#b89cc8", strength=0.8), sky=J._EVE, clouds=[(0.55, "#f0907c"), (0.8, "#ffc8a0")])
_look("sd_field_storm", "storm", exposure=0.16, sat=1.02, lift=(0.004, 0.002, 0.01), haze=dict(color="#94748c", start=40.0, scale=240.0, max=0.66),
      sun=_sun(1.5, 46.0, 40.0, "#ffd8b8", 7.0), ambient=dict(color="#a8a0c4", strength=0.78),
      sky=[(-0.2, "#f09a60"), (0.0, "#e88c5e"), (0.07, "#b8707a"), (0.2, "#6c5880"), (0.5, "#484a74"), (1.0, "#363a60")], clouds=[(0.45, "#584e78"), (0.75, "#84688c")])
_look("sd_field_dawn", "dawn", exposure=0.08, sat=1.06, lift=(0.012, 0.006, 0.004), bloom=0.32, bloom_threshold=0.9, bloom_size=0.6, haze=dict(color="#ffd0b8", start=50.0, scale=300.0, max=0.62),
      sun=_sun(2.3, 30.0, 44.0, "#ffd6a4", 3.0), ambient=dict(color="#ccb4d0", strength=0.8),
      sky=[(-0.2, "#fff0c4"), (0.0, "#ffe6b0"), (0.08, "#ffcaa0"), (0.22, "#f8a8ac"), (0.5, "#c896c4"), (1.0, "#8890cc")], clouds=[(0.55, "#ffc0b0"), (0.8, "#fff0d8")])
_look("sd_field_morn", "morn", exposure=0.03, haze=dict(color="#fbf0e0", start=60.0, scale=330.0, max=0.6), sun=_sun(2.5, 38.0, 40.0, "#ffeac4"),
      ambient=dict(color="#c4d4ea", strength=0.74), sky=[(-0.2, "#fff2dc"), (0.0, "#fdf0da"), (0.1, "#cfeaf2"), (0.35, "#86c8f2"), (1.0, "#5aa2e4")], clouds=[(0.6, "#f2ece4"), (0.85, "#fffaf0")])
_look("sd_village_day", "day", exposure=0.03, sat=1.1, haze=dict(color="#dceef2", start=60.0, scale=330.0, max=0.58), sun=_sun(2.6, 46.0, 38.0, "#fff0cc"),
      ambient=dict(color="#c4cee6", strength=0.72), sky=J._DAY, clouds=J._DAYC)
_look("sd_village_fire", "fire", exposure=0.1, sat=1.08, lift=(0.010, 0.002, 0.004), bloom=0.3, bloom_threshold=0.92, haze=dict(color="#e87850", start=40.0, scale=220.0, max=0.6),
      sun=_sun(1.7, 34.0, 44.0, "#ffb888", 5.0), ambient=dict(color="#b8889c", strength=0.78),
      sky=[(-0.2, "#ffb060"), (0.0, "#ff9c54"), (0.1, "#f07448"), (0.25, "#c04e50"), (0.5, "#7c3c5c"), (1.0, "#4c3054")], clouds=[(0.5, "#a04c54"), (0.78, "#d8685a")])
_look("sd_village_ash", "ash", exposure=0.1, sat=0.92, haze=dict(color="#c4c4cc", start=36.0, scale=200.0, max=0.72), sun=_sun(1.4, 40.0, 38.0, "#fff0e4", 8.0),
      ambient=dict(color="#b8bccc", strength=0.82), sky=[(-0.2, "#e4d8d0"), (0.0, "#d8d0ce"), (0.12, "#bcbcc6"), (0.4, "#969cb0"), (1.0, "#787e98")], clouds=[(0.5, "#a4a8b8"), (0.8, "#c8c8d0")])

CLOUD = {"day": ("#ffffff", "#cbe0f2"), "morn": ("#ffffff", "#d8e0ec"), "eve": ("#ffd8bc", "#dc8c90"), "dawn": ("#fff0dc", "#f0b0b4"), "storm": ("#8e7ea4", "#565078"),
         "fire": ("#8c4a5c", "#582e48"), "ash": ("#d4d4dc", "#a4a8b8")}
HILL = {"day": ("#8fc6a4", "#a6d2ba", "#badcd0"), "morn": ("#96caa8", "#acd6be", "#c2e2d4"), "eve": ("#b07c8a", "#c48c90", "#d89c94"), "dawn": ("#c09aa8", "#d4acac", "#e8c0b4"),
        "storm": ("#5c5c84", "#6c668c", "#846e8c"), "fire": ("#80384c", "#984650", "#b05850"), "ash": ("#8c94a0", "#9ea4ae", "#b0b4bc")}
FILL = {"day": ("#fff2e0", 0.45), "morn": ("#fff0dc", 0.5), "eve": ("#ffe0cc", 0.8), "dawn": ("#ffe8d4", 0.7), "storm": ("#ffe4d4", 0.95), "fire": ("#ffd8b8", 0.95), "ash": ("#fff2ea", 0.7)}


# ------------------------------------------------------------------ 공용 부품
def box(sh, x0, x1, y0, y1, z0, z1, m, bv=0.06):
    sh.prism([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, m, bv)


def link(sh, name, loc=(0, 0, 0), yaw=0.0):
    ob = S._link(bpy.data.objects.new(name, sh.done(name)))
    ob.location, ob.rotation_euler = loc, (0, 0, math.radians(yaw))
    return ob


def ground(name, zf, c1, c2, d1, d2, dirt):
    """땅 한 장. dirt(x, y): 1 이면 흙, 0 이면 풀 (꼭짓점 값, 경계는 도톰하게 뚜렷함)."""
    n = Nodes(name, 0.95, 0.05)
    at = n.nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "sd_dirt"
    col = n.mix(V.ramp01(n, at.outputs["Fac"], 0.42, 0.58), n.blotch(c1, c2, 0.07), n.blotch(d1, d2, 0.12))
    ob = grid_mesh(name, steps((-420, -60, 24), (-60, -20, 3.0), (-20, 20, 0.5), (20, 60, 3.0), (60, 420, 24)), steps((-420, -60, 20), (-60, -34, 2.0), (-34, 20, 0.5), (20, 60, 2.5), (60, 420, 24)), zf, n.done(col))
    a = ob.data.attributes.new("sd_dirt", "FLOAT", "POINT")
    a.data.foreach_set("value", [dirt(v.co.x, v.co.y) for v in ob.data.vertices])
    return ob


def scenery(t, rng, base=6.0):
    """먼 산 세 겹, 구름, 빛."""
    import kk_kita as KA
    h = HILL[t]
    for i, (y, tops, b) in enumerate(((-150.0, ((-52, 20, 26), (40, 24, 30), (120, 26, 40), (-140, 28, 40)), base), (-240.0, ((-20, 44, 26), (64, 54, 30), (-104, 56, 36), (170, 50, 44)), base + 8),
                                      (-340.0, ((26, 84, 32), (-62, 74, 36), (150, 90, 50), (-190, 84, 50)), base + 14))):
        KA.peaks("sd_pk%d" % i, y, tops, b, P(h[i], 0.95, 0.03), 1.0)
    for i, (y, tops, b) in enumerate(((130.0, ((-40, 18, 30), (50, 22, 34), (150, 20, 40), (-150, 24, 40)), base), (230.0, ((10, 46, 34), (-90, 52, 36), (110, 50, 40)), base + 8))):
        KA.peaks("sd_pkb%d" % i, y, tops, b, P(h[i], 0.95, 0.03), -1.0)
    B = SB("sd_cl")
    cm = YG.cloud_mat("sd_cl_" + t, *CLOUD[t])
    sp = [(-120, -640, 215, 36), (105, -680, 270, 42), (0, -700, 365, 40), (-330, -520, 230, 46), (340, -540, 240, 46), (120, 640, 200, 42), (-130, 660, 260, 44), (640, 60, 230, 44), (-640, 40, 230, 44)]
    if t in ("storm", "fire"):                                          # 무거운 구름을 더
        sp += [(-60, -600, 300, 40), (60, -610, 200, 26), (190, -600, 200, 36), (-210, -610, 320, 44), (150, -620, 380, 44)]
    for x, y, z, s in sp:
        YG.cloud(B, x, y, z, s, cm, rng)
    B.build(shadows=False)
    f = K.front_fill(*FILL[t])
    f.data.specular_factor = 0.0
    b = S.sun(0.7, 24.0, 180.0, FILL[t][0], 20.0, False)                      # 반대 샷에서 얼굴이 어둡지 않게
    b.name, b.data.specular_factor = "sd_back", 0.0


def panels(B, x, y, prof, cols, n, k=6, bulge=0.05, a0=0.0):
    """세로 조각을 번갈아 칠한 둥근 천막 천. prof [(반지름, z)]. 조각마다 가운데가 통통함."""
    for i in range(n):
        vs, fs = B.parts.setdefault(cols[i % len(cols)], ([], []))
        o = len(vs)
        for r, z in prof:
            for j in range(k + 1):
                a = a0 + TAU * (i + j / k) / n
                q = r * (1 + bulge * math.sin(math.pi * j / k))
                vs.append((x + q * math.cos(a), y + q * math.sin(a), z))
        w = k + 1
        fs.extend((o + s * w + j, o + s * w + j + 1, o + (s + 1) * w + j + 1, o + (s + 1) * w + j) for s in range(len(prof) - 1) for j in range(k))


def tent(name, x, y, z, s, cols, yaw=0.0, ph=0.0):
    """둥근 군용 천막 (반지름 3.2 s, 높이 약 7.6 s): 줄무늬 벽과 뾰족 지붕, 처마 술, 입구, 꼭대기 작은 깃발. 앞 +y."""
    a, b = P(cols[0], 0.92, 0.05), P(cols[1], 0.92, 0.05)
    B = SB(name)
    n = 16
    panels(B, 0, 0, [(3.05, -0.4), (2.95, 1.4), (2.85, 3.05)], (a, b), n, bulge=0.025)
    roof = [(3.42, 2.72), (3.5, 2.95), (3.2, 3.4), (2.5, 4.05), (1.7, 4.85), (0.95, 5.85), (0.36, 6.85), (0.1, 7.25)]
    panels(B, 0, 0, roof, (b, a), n, bulge=0.045)
    panels(B, 0, 0, [(2.7, 2.98), (3.42, 2.72)], (b,), n, bulge=0.045)
    hoop(B, (0, 0, 2.86), (0, 0, 1), 3.55, 0.17, P(CREAM, 0.9, 0.06), 64, 12)
    ball(B, (0, 0, 7.3), 0.3, 0.3, 0.3, P("#e0ae4c", 0.5, 0.35), 22, 14)
    capsule(B, (0, 0, 7.3), (0, 0, 8.9), 0.09, P("#7a4c34", 0.75, 0.15), 12)
    obs = A.done(B, 40, (x, y, z), yaw)
    sh = Shape()                                                                  # 입구: 어두운 안쪽과 양옆으로 묶은 천
    sh.prism([(-0.95, -0.2), (0.95, -0.2), (0.78, 1.5), (0.0, 2.55), (-0.78, 1.5)], 2.5, 3.16, P("#3c3050", 0.95, 0.02), 0.04)
    for q in (-1, 1):
        p = [(q * 1.5, -0.2), (q * 0.86, -0.2), (q * 1.02, 0.9), (q * 0.7, 1.7), (0.0, 2.72), (q * 0.35, 2.86), (q * 1.35, 1.8)]
        sh.prism(p if q < 0 else p[::-1], 2.55, 3.36, P(CREAM, 0.9, 0.06), 0.08)
    obs.append(link(sh, name + "d", (x, y, z), yaw))
    F = SB(name + "f")                                                                 # 꼭대기 세모 깃발
    loft(F, [[(u, -0.05, -h), (u, 0.05, -h), (u, 0.05, h), (u, -0.05, h)] for u, h in ((0.05, 0.5), (0.7, 0.32), (1.4, 0.06))], P(cols[2], 0.9, 0.05))
    r = math.radians(yaw)
    for o in F.build():
        o.location, o.scale = (x, y, z + 8.35 * s), (s, s, s)
        drive(o, "rotation_euler", "%.3f+0.16*sin(frame*2*pi/48+%.2f)" % (r + 0.25, ph), 2)
    for o in obs:
        o.scale = (s, s, s)


def flag(name, x, y, z, yaw, h, c, c2, ph):
    """장대에 매단 긴 두 색 깃발 (끝이 제비꼬리, 가운데 도톰한 마름모). 48프레임에 천천히 흔들림."""
    wd, gd = P("#7a4c34", 0.75, 0.15), P("#e0ae4c", 0.5, 0.35)
    B = SB(name + "p")
    K.cyl(B, (0, 0, -1.5), (0, 0, 1), 0.18, h + 1.7, wd, sides=18)
    ball(B, (0, 0, h + 0.4), 0.34, 0.34, 0.4, gd, 22, 14)
    capsule(B, (-1.35, 0.7, h - 0.35), (1.35, 0.7, h - 0.35), 0.13, wd, 14)
    capsule(B, (0, 0, h - 0.3), (0, 0.7, h - 0.35), 0.12, wd, 14)
    A.done(B, 45, (x, y, z), yaw)
    B, L, w = SB(name + "c"), h * 0.5, 1.15
    wave = lambda v: 0.2 * math.sin(v * 4.6 + ph) * v                                            # noqa: E731
    for q in (-1, 1):                                                                          # 왼쪽 반, 오른쪽 반
        rows = []
        for j in range(17):
            v = j / 16
            e = [(0.0, v), (q * w, v)] if v < 0.8 else [(q * w * (v - 0.8) / 0.2 * 0.98, v), (q * w, v)]
            (a, _), (b, _) = e if q > 0 else e[::-1]
            y0 = wave(v)
            rows.append([(a, y0 - 0.07, -L * v), (b, y0 - 0.07, -L * v), (b, y0 + 0.07, -L * v), (a, y0 + 0.07, -L * v)])
        loft(B, rows, P(c if q > 0 else c2, 0.9, 0.05))
    y0 = max(wave(v) for v in (0.28, 0.36, 0.44, 0.5))
    ring = lambda q, yy: [(0.0, yy, -0.38 * L - q), (0.72 * q, yy, -0.38 * L), (0.0, yy, -0.38 * L + q), (-0.72 * q, yy, -0.38 * L)]      # noqa: E731
    loft(B, [ring(0.92, y0 - 0.12), ring(0.92, y0 + 0.14), ring(0.8, y0 + 0.2)], P(CREAM, 0.9, 0.06))
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for o in A.done(B, 50):
        o.location, o.rotation_euler = (x - 0.7 * sa, y + 0.7 * ca, z + h - 0.4), (0, 0, math.radians(yaw))
        drive(o, "rotation_euler", "0.03*sin(frame*2*pi/48+%.2f)" % ph, 0)


# ------------------------------------------------------------------ 병사 줄
SKIN = ("#f2c49c", "#e0a87c", "#f7d2b0")
HAIR = ("#4a342c", "#8a5a38", "#2e2a34", "#c08a4c", "#6a4a3c")
SHIELD = ("#3f8c8a", "#e8d3a6", "#d98a5b", "#d0a13c")


def shield(B, c, f, r, R, m):
    """둥근 나무 방패 (반지름 R, 가운데 c, f 쪽을 봄): 바탕판, 쇠테, 쇠꼭지."""
    at = lambda q, d: [(c[0] + f[0] * d + r[0] * q * math.cos(a), c[1] + f[1] * d + r[1] * q * math.cos(a), c[2] + q * math.sin(a)) for a in (TAU * i / 64 for i in range(64))]      # noqa: E731
    iron = P("#8c8884", 0.55, 0.3)
    loft(B, [at(q, d) for q, d in ((R * 0.93, -0.1), (R * 0.93, 0.08), (R * 0.6, 0.15), (R * 0.2, 0.18))], m)
    hoop(B, c, (f[0], f[1], 0), R * 0.93, 0.15, iron, 64, 14)
    ball(B, (c[0] + f[0] * 0.15, c[1] + f[1] * 0.15, c[2]), R * 0.21, R * 0.21, R * 0.21, iron, 32, 20)


def soldier(B, x, y, s, i, pose="stand", yaw=0.0):
    """점 눈 병사 인형 (남색 옷, 겨자색 띠). pose: stand(창을 세움) / tired(다리 뻗고 주저앉음) / shield(방패를 앞으로). 키 3.7 s, 앞 +y."""
    a = math.radians(yaw)
    f, r = (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a))
    d = 0.62 if pose != "tired" else 0.0                                                 # 엉덩이 높이
    at = lambda u, v, w: (x + (u * r[0] + v * f[0]) * s, y + (u * r[1] + v * f[1]) * s, (w + d) * s)      # noqa: E731
    c, c2, boot = P((NAVY, "#3b5a9c", NAVY2)[i % 3], 0.92, 0.05), P(MUST, 0.85, 0.1), P("#6e4632", 0.8, 0.12)
    sk, hr, iron = P(SKIN[i % 3], 0.8, 0.1), P(HAIR[i * 3 % 5], 0.8, 0.1), P("#9a9ca8", 0.5, 0.32)
    W.lathe(B, x, y, [(0.3 * s, (d + 0.02) * s), (0.62 * s, (d + 0.02) * s), (0.72 * s, (d + 0.3) * s), (0.68 * s, (d + 0.85) * s), (0.6 * s, (d + 1.3) * s), (0.4 * s, (d + 1.66) * s), (0.15 * s, (d + 1.76) * s)], c, 44)
    hoop(B, (x, y, (d + 0.66) * s), (0, 0, 1), 0.70 * s, 0.10 * s, c2, 44, 12)
    if pose == "tired":
        tilt = 0.16 * ((i * 5) % 3 - 1)
        hv, hz = 0.16, 2.08
        for k in (-1, 1):
            q = 0.1 * ((i + k) % 3 - 1)
            capsule(B, at(0.34 * k, 0.4, 0.26), at((0.44 + q) * k, 1.3, 0.26), 0.25 * s, c, 24)
            ball(B, at((0.46 + q) * k, 1.62, 0.32), 0.27 * s, 0.32 * s, 0.32 * s, boot, 32, 20)
            capsule(B, at(0.6 * k, 0.02, 1.32), at(0.82 * k, 0.3, 0.34), 0.19 * s, c, 24)          # 힘없이 바닥을 짚은 팔
            ball(B, at(0.85 * k, 0.36, 0.2), 0.21 * s, 0.21 * s, 0.19 * s, sk, 28, 18)
    else:
        tilt, hv, hz = 0.0, 0.0, 2.24
        for k in (-1, 1):
            capsule(B, at(0.31 * k, 0.0, -0.4), at(0.31 * k, 0.0, 0.15), 0.26 * s, P(NAVY2, 0.92, 0.05), 24)
            ball(B, at(0.32 * k, 0.09, -0.42), 0.29 * s, 0.38 * s, 0.22 * s, boot, 32, 20)
    head = at(tilt, hv, hz)
    ball(B, head, 0.6 * s, 0.6 * s, 0.58 * s, sk, 56, 34)
    if i % 5 in (1, 3):                                                                   # 냄비 투구
        W.lathe(B, *at(tilt, hv - 0.05, 0)[:2], [((q) * s, (d + hz + z) * s) for q, z in ((0.3, 0.2), (0.78, 0.2), (0.8, 0.28), (0.66, 0.34), (0.62, 0.5), (0.42, 0.72), (0.1, 0.8))], iron, 48)
    else:
        ball(B, at(tilt, hv - 0.14, hz + 0.17), 0.63 * s, 0.63 * s, 0.55 * s, hr, 56, 34)
        if i % 5 == 4:
            ball(B, at(tilt, hv - 0.5, hz + 0.45), 0.26 * s, 0.26 * s, 0.26 * s, hr, 28, 18)
    ink = P("#2c2630", 0.5, 0.2)
    for k in (-1, 1):
        if pose == "tired":                                                                  # 지쳐 감은 눈
            capsule(B, at(tilt + 0.13 * k, hv + 0.575, hz - 0.03), at(tilt + 0.31 * k, hv + 0.53, hz - 0.06), 0.045 * s, ink, 10)
        else:
            ball(B, at(0.22 * k, 0.56, hz), 0.085 * s, 0.07 * s, 0.11 * s, ink, 24, 16)
    if pose == "tired":
        ball(B, at(tilt, hv + 0.58, hz - 0.26), 0.1 * s, 0.05 * s, 0.075 * s, P("#a04a44", 0.8), 14, 9)           # 헉헉 벌린 입
    elif pose == "shield":
        for k in (-1, 1):
            capsule(B, at(0.58 * k, 0.05, 1.28), at(0.42 * k, 0.82, 0.92), 0.2 * s, c, 24)
            ball(B, at(0.4 * k, 0.88, 0.92), 0.21 * s, 0.21 * s, 0.21 * s, sk, 28, 18)
        shield(B, at(0, 1.18, 0.78), f, r, 0.73 * s, P(SHIELD[(i * 3 + i // 8) % 4], 0.8, 0.1))
    else:
        capsule(B, at(-0.58, 0.05, 1.28), at(-0.74, 0.12, 0.5), 0.19 * s, c, 24)
        ball(B, at(-0.75, 0.14, 0.32), 0.2 * s, 0.2 * s, 0.2 * s, sk, 28, 18)
        capsule(B, at(0.58, 0.05, 1.28), at(0.8, 0.5, 0.95), 0.19 * s, c, 24)
        ball(B, at(0.82, 0.6, 0.95), 0.22 * s, 0.22 * s, 0.22 * s, sk, 28, 18)
        capsule(B, at(0.82, 0.6, -0.58), at(0.82, 0.6, 3.35), 0.075 * s, P("#9a6a44", 0.8, 0.1), 20)                 # 창
        W.lathe(B, *at(0.82, 0.6, 0)[:2], [(q * s, (d + z) * s) for q, z in ((0.05, 3.25), (0.17, 3.38), (0.19, 3.5), (0.1, 3.85), (0.02, 4.05))], iron, 28)


def troops(name, pose, parent=None, rows=4, cols=8, dx=2.1, dy=2.5, s=1.2):
    """cols 명씩 rows 줄 (맨 앞줄 y 0, 뒤로 -y). 여섯 무리가 다른 박자로 숨쉼 (발은 바닥에 붙음)."""
    out, amp, sp = [], (0.034 if pose == "tired" else 0.014), (2 if pose == "tired" else 1)
    for g in range(6):
        B = SB("%s%d" % (name, g))
        for j in range(rows):
            for k in range(cols):
                i = j * cols + k
                if (i * 5 + i // 7) % 6 == g:
                    x = (k - (cols - 1) / 2 + (0.25 if j % 2 else -0.25)) * dx
                    soldier(B, x, -j * dy + 0.14 * ((i * 7) % 3 - 1), s * (1 + 0.03 * ((i * 11) % 3 - 1)), i, pose, 7.0 * ((i * 4) % 3 - 1) if pose == "tired" else 0.0)
        for o in B.build(shadows=True):
            drive(o, "scale", "1+%.3f*sin(%d*frame*2*pi/48+%.2f)" % (amp, sp, TAU * g / 6), 2)
            if parent:
                o.parent = parent
            out.append(o)
    return out


BUILDERS = {"sd_troops": lambda k: troops("sd_p_tr", "stand", k.root), "sd_troops_tired": lambda k: troops("sd_p_tt", "tired", k.root, 4, 7, 2.7, 2.7), "sd_troops_sh": lambda k: troops("sd_p_ts", "shield", k.root)}
SIZES = {"sd_troops": dict(size=(16.8, 9.6, 5.7)), "sd_troops_tired": dict(size=(19.5, 11.0, 3.7)), "sd_troops_sh": dict(size=(16.8, 10.4, 4.5))}
