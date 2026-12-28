# -*- coding: utf-8 -*-
"""38편 "사기꾼 사부의 진짜 제자" 세트B(결투장·장터 길·절벽) 공용 부품 + 룩 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 지어낸 동양풍 산골, 글씨·한자·실제 문양 없음.

render/ 에 복사해서 setlib/kk_arena·kk_road·kk_cliff 이 import 한다. import 되면 LOOKS 에 룩을 등록한다. (fk_kita, fk_kitc, yg_kita 필요)
룩: kk_arena_day kk_arena_dark kk_arena_gold / kk_road_day / kk_cliff_eve kk_cliff_sky
소품: kk_crowd (kingdom_props 끝에서 BUILDERS / SIZES 에 합침)
움직임은 프레임 식 드라이버라 어느 프레임부터 렌더해도 이어진다 (48프레임 반복).
반짝임 방지: 붙는 부품은 0.06 이상 띄우거나 파묻음. 가는 선·작은 점 무늬·반투명 재질 없음.
"""
import math

import bpy

import fk_kita as A
import fk_kitc as F
import sets as S
import yg_kita as YG

K, W, D = F.K, F.W, F.D
P, M, SB, Batch, drive = A.P, K.M, K.SB, K.Batch, K.drive
TAU = 2 * math.pi

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))


def _look(name, tone, **k):
    d = dict(sat=1.08, contrast=0.05, lift=(0.004, 0.002, 0.0), bloom=0.22, bloom_threshold=0.95, bloom_size=0.5, dof=_DOF, kk=tone)
    d.update(k)
    S.LOOKS[name] = d


_DAY = [(-0.2, "#e2f4fa"), (0.0, "#d8f0fa"), (0.1, "#a8dbf7"), (0.35, "#64b4f0"), (1.0, "#3c8ae0")]
_DAYC = [(0.6, "#dcedf8"), (0.85, "#f4fafd")]
_EVE = [(-0.2, "#ffcf94"), (0.0, "#ffc684"), (0.08, "#ff9f6c"), (0.22, "#ec7268"), (0.45, "#a85c8c"), (1.0, "#5a4488")]
_GOLD = [(-0.2, "#fff0c8"), (0.0, "#ffe9b4"), (0.1, "#ffd896"), (0.35, "#f6c08c"), (1.0, "#9fb0d8")]
_look("kk_arena_day", "day", exposure=0.0, haze=dict(color="#d6eaf2", start=60.0, scale=330.0, max=0.6),
      sun=dict(energy=2.7, elev=48.0, az=36.0, color="#fff0cc", angle=2.5), ambient=dict(color="#c0cce6", strength=0.7), sky=_DAY, clouds=_DAYC)
_look("kk_arena_dark", "dark", exposure=0.12, sat=1.0, lift=(0.0, 0.002, 0.01), haze=dict(color="#7d86a4", start=40.0, scale=240.0, max=0.72), no_stars=True,
      sun=dict(energy=1.35, elev=52.0, az=34.0, color="#e4e6fa", angle=8.0), ambient=dict(color="#98a2c6", strength=0.74),
      sky=[(-0.2, "#8a92ae"), (0.0, "#7f88a6"), (0.12, "#666f92"), (0.4, "#4a5278"), (1.0, "#363c60")], clouds=[(0.45, "#565e82"), (0.75, "#7f88a8")])
_look("kk_arena_gold", "gold", exposure=0.06, sat=1.06, lift=(0.012, 0.006, 0.0), bloom=0.32, bloom_threshold=0.9, bloom_size=0.6, no_stars=True,
      haze=dict(color="#ffdca4", start=50.0, scale=300.0, max=0.62), sun=dict(energy=2.5, elev=32.0, az=46.0, color="#ffd08a", angle=3.0),
      ambient=dict(color="#cdb4c4", strength=0.76), sky=_GOLD, clouds=[(0.55, "#ffd9a8"), (0.8, "#fff2d4")])
_look("kk_road_day", "day", exposure=0.02, haze=dict(color="#d4ecf4", start=60.0, scale=280.0, max=0.62),
      sun=dict(energy=2.6, elev=45.0, az=38.0, color="#fff0d0", angle=2.5), ambient=dict(color="#bccdec", strength=0.7), sky=_DAY, clouds=_DAYC)
_look("kk_cliff_sky", "day", exposure=0.02, haze=dict(color="#d4ecf6", start=60.0, scale=300.0, max=0.6),
      sun=dict(energy=2.6, elev=46.0, az=38.0, color="#fff0d0", angle=2.5), ambient=dict(color="#bccdec", strength=0.7), sky=_DAY, clouds=_DAYC)
_look("kk_cliff_eve", "eve", exposure=0.1, sat=1.06, lift=(0.012, 0.004, 0.002), bloom=0.32, bloom_threshold=0.9, bloom_size=0.6, no_stars=True,
      haze=dict(color="#f8a880", start=50.0, scale=280.0, max=0.62), sun=dict(energy=2.5, elev=28.0, az=48.0, color="#ffb884", angle=3.0),
      ambient=dict(color="#b498c8", strength=0.78), sky=_EVE, clouds=[(0.55, "#f0907c"), (0.8, "#ffc8a0")])

CLOUD = {"day": ("#ffffff", "#cbe0f2"), "dark": ("#8e96b4", "#5c6488"), "gold": ("#fff4d8", "#f0c296"), "eve": ("#ffd8bc", "#dc8c90")}
MOUNT = {"day": ("#8fc6a4", "#a6d2ba", "#badcd0"), "dark": ("#66769a", "#7682a4", "#858fae"), "gold": ("#c8b884", "#d8c496", "#e6d0a8"), "eve": ("#b07c8a", "#c48c90", "#d89c94")}


# ------------------------------------------------------------------ 하늘과 산
def cloudm(t):
    return YG.cloud_mat("kk_b_cl_" + t, *CLOUD[t])


def seam(t):
    """구름 바다용: 덩어리마다 위는 밝고 옆은 진해서 겹쳐도 모양이 보임."""
    nm = "kk_b_sea_" + t
    if bpy.data.materials.get(nm):
        return bpy.data.materials[nm]
    m = YG.cloud_mat(nm, CLOUD[t][0], {"day": "#a4c9ea", "dark": "#545c80", "gold": "#e2ac84", "eve": "#cf7a88"}[t])
    r = next(n for n in m.node_tree.nodes if n.type == "MAP_RANGE")
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.3, 1.0
    return m


def clouds(name, spots, t, rng):
    B = SB(name)
    for x, y, z, s in spots:
        YG.cloud(B, x, y, z, s, cloudm(t), rng)
    return B.build(shadows=False)


def sea_of_clouds(name, spots, t, rng):
    """발아래 깔린 구름 바다: 납작한 큰 덩어리들. spots [(x, y, z, 반지름)]."""
    B = SB(name)
    for x, y, z, r in spots:
        for k in range(3):
            q = r * rng.uniform(0.62, 0.9)
            K.ball(B, (x + (k - 1) * r * 0.95, y + rng.uniform(-0.2, 0.2) * r, z + rng.uniform(-0.16, 0.16) * r), q * 1.15, q, q * 0.62, seam(t), 32, 18)
    return B.build(shadows=False)


def peak(name, x, y, z0, top, R, seed, m):
    """뾰족한 산봉우리: 골이 굵게 진 길쭉한 바위산, 누운 면은 연둣빛."""
    n, rows, H = 72, [], top - z0
    for j in range(27):
        t = j / 26
        q = R * ((1 - t) ** 0.82 * 0.93 + 0.07 * math.sqrt(max(0.0, 1 - t ** 6))) * (1 + 0.07 * math.sin(9.0 * t + seed))
        sx, sy = 0.16 * R * math.sin(2.6 * t + seed), 0.1 * R * math.cos(2.1 * t + seed)
        row = []
        for k in range(n):
            a = TAU * k / n
            g = 1 + 0.13 * math.cos(5 * a + seed + 1.6 * t) + 0.08 * math.cos(9 * a - 2.0 * seed + 2.5 * t) + 0.04 * math.cos(14 * a + seed)
            row.append((x + sx + q * g * math.cos(a), y + sy + q * g * 0.8 * math.sin(a), z0 + H * t))
        rows.append(row)
    B = SB(name)
    K.loft(B, rows, m)
    return B.build()


def rockmat(t):
    c = {"day": ("#a79c94", "#86bf6a"), "dark": ("#7b7f98", "#5f8a78"), "gold": ("#c0a082", "#b4bc64"), "eve": ("#a87c80", "#a08a62")}[t]
    return F.slope_mat("kk_b_rock_" + t, c[0], c[1], 0.18, 0.42)


# ------------------------------------------------------------------ 나무와 집
def pine(name, x, y, z, s, rng, lean=0.5, wood="#8a5f48", cols=(("#3f7f4a", "#86bf5c"), ("#4a8c50", "#94c964"))):
    """구부러진 소나무: 휜 줄기 + 납작한 잎 구름."""
    wd, lf = P(wood, 0.9, 0.06), [F.leaf_mat("kk_b_pn%d" % i, *c) for i, c in enumerate(cols)]
    B = SB(name)
    p = [(0, 0, -0.5), (0.25 * lean, 0, 1.6), (1.0 * lean, 0.1, 3.4), (0.7 * lean, 0, 5.2), (1.5 * lean, 0, 7.0)]
    W.tube(B, [(x + a * s, y + b * s, z + c * s) for a, b, c in p], 0.36 * s, wd, 18, 6)
    W.lathe(B, x, y, W.curve([(0.85 * s, z - 0.35), (0.56 * s, z + 0.25 * s), (0.38 * s, z + 0.9 * s), (0.28 * s, z + 1.3 * s)], 4), wd, 22)
    tips = [(1.5 * lean, 0, 7.4, 1.0), (-1.5, 0.3, 5.6, 0.85), (2.3 * lean + 1.0, 0.2, 5.0, 0.85), (-0.9, -0.3, 3.9, 0.6)]
    for a, b, c, q in tips[1:]:
        W.tube(B, [(x + 0.8 * lean * s, y, z + (c - 1.2) * s), (x + (0.5 * a + 0.4 * lean) * s, y + 0.5 * b * s, z + (c - 0.6) * s), (x + a * s, y + b * s, z + (c - 0.1) * s)], 0.17 * s, wd, 12, 5)
    B.build()
    G = SB(name + "_l")
    for i, (a, b, c, q) in enumerate(tips):
        for k, (dx, dy, dz, r) in enumerate(((0, 0, 0.2, 1.25), (1.15, 0.25, 0.0, 0.92), (-1.15, 0.1, 0.0, 0.95), (0.45, 0.75, -0.05, 0.85), (-0.5, -0.7, 0.05, 0.85))):
            K.ball(G, (x + (a + dx * q) * s, y + (b + dy * q) * s, z + (c + dz) * s), r * q * s, r * q * 0.92 * s, r * q * 0.52 * s, lf[(i + k) % 2], 28, 15)
    G.build()


def choga(name, x, y, z, yaw, w, d, h, rng=None, wall="#e2b878", thatch=("#c89a4c", "#f0cf80")):
    """초가: 황토벽, 굵은 나무 기둥, 창호문, 둥글고 두툼한 볏짚 지붕. 앞은 +y."""
    wl, wd, pp, st = P(wall, 0.93, 0.05), P("#8f6240", 0.8, 0.12), P("#fff2d6", 0.85, 0.08), P("#b4aca0", 0.94, 0.05)
    B = SB(name)
    A.plate(B, (0, 0, -0.9), w + 1.4, d + 1.8, 1.5, st, 0.4, 0.12)
    A.plate(B, (0, 0, 0.3), w, d, h, wl, 0.15, 0.06)
    for sx in (-1, -0.34, 0.34, 1):
        K.cyl(B, (sx * (w / 2 - 0.05), d / 2 + 0.02, 0.4), (0, 0, 1), 0.23, h, wd, sides=18)
    A.plate(B, (0, d / 2 - 0.1, h - 0.25), w + 0.3, 0.4, 0.34, wd, 0.1, 0.06, "y+")
    A.plate(B, (0, d / 2 + 0.45, 0.75), w + 0.2, 1.3, 0.24, wd, 0.1, 0.06)
    q = w * 0.34 - 0.62
    A.plate(B, (0, d / 2 - 0.1, 2.35), q + 0.4, 3.0, 0.28, wd, 0.1, 0.06, "y+")
    for s in (-1, 1):
        A.plate(B, (s * q / 4 * 1.02, d / 2 + 0.05, 2.35), q / 2 - 0.12, 2.56, 0.22, pp, 0.06, 0.04, "y+")
        A.plate(B, (s * w * 0.335, d / 2 - 0.1, 2.7), 1.5, 1.4, 0.26, wd, 0.1, 0.05, "y+")
        A.plate(B, (s * w * 0.335, d / 2 + 0.05, 2.7), 1.1, 1.0, 0.2, pp, 0.06, 0.04, "y+")
    obs = A.done(B, 45)
    B, e = SB(name + "r"), 1.35
    rm = F.leaf_mat("kk_b_th" + thatch[0][1:], *thatch)
    ov = lambda zz, a, b, q: K.oval(0, 0, zz, a, b, 56, q)                                        # noqa: E731
    X, Y = w / 2 + e, d / 2 + e
    K.loft(B, [ov(h + 0.1, X * 0.7, Y * 0.7, 3.4), ov(h - 0.3, X * 0.96, Y * 0.96, 3.4), ov(h - 0.16, X * 1.02, Y * 1.02, 3.4), ov(h + 0.3, X * 1.03, Y * 1.03, 3.4), ov(h + 0.75, X * 0.97, Y * 0.93, 3.2),
               ov(h + 1.6, X * 0.84, Y * 0.7, 3.0), ov(h + 2.35, X * 0.7, Y * 0.44, 2.8), ov(h + 2.75, X * 0.6, Y * 0.22, 2.6), ov(h + 2.86, X * 0.5, Y * 0.06, 2.4)], rm)
    K.capsule(B, (-X * 0.6, 0, h + 2.8), (X * 0.6, 0, h + 2.8), 0.4, P("#b98a42", 0.95, 0.04), 20)
    obs += B.build()
    F.place(obs, x, y, z, yaw)


# ------------------------------------------------------------------ 관중
CLOTH = ("#e2573f", "#f0b13e", "#4f8fc4", "#6fb06a", "#f3e6c8", "#a56fae", "#ee8d68", "#3f6f8f", "#8fc7c0", "#d9799a")
HAIR = ("#3a2c2c", "#5c3d2e", "#2e3146", "#7a4d33", "#8f8a90")
SKIN = ("#f3c8a4", "#ecba92", "#f8d3b4")


def person(B, x, y, z, yaw, s, i, up):
    """단순한 구경꾼: 통통한 몸, 둥근 머리, 점 눈. yaw 도: 0 이면 +y 를 봄. up 이면 두 팔을 번쩍."""
    a = math.radians(yaw)
    f, r = (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a))
    at = lambda u, v, w: (x + (u * r[0] + v * f[0]) * s, y + (u * r[1] + v * f[1]) * s, z + w * s)      # noqa: E731
    c, hr, sk = P(CLOTH[i * 7 % 10], 0.9, 0.06), P(HAIR[i * 3 % 5], 0.8, 0.1), P(SKIN[i % 3], 0.8, 0.1)
    W.lathe(B, x, y, [(0.55 * s, z - 0.8 * s), (0.72 * s, z - 0.1 * s), (0.74 * s, z + 0.35 * s), (0.64 * s, z + 0.95 * s), (0.44 * s, z + 1.4 * s), (0.2 * s, z + 1.55 * s)], c, 22)
    K.ball(B, at(0, 0, 2.0), 0.6 * s, 0.6 * s, 0.58 * s, sk, 24, 14)
    kind = i % 5
    K.ball(B, at(0, -0.13, 2.16), 0.63 * s, 0.63 * s, 0.56 * s, hr, 24, 14)
    if kind == 0:
        K.ball(B, at(0, -0.1, 2.82), 0.24 * s, 0.24 * s, 0.24 * s, hr, 16, 10)
    elif kind == 2:                                                       # 넓은 밀짚모자
        W.lathe(B, *at(0, -0.04, 0)[:2], [(0.3 * s, z + 2.42 * s), (1.0 * s, z + 2.3 * s), (1.04 * s, z + 2.38 * s), (0.5 * s, z + 2.78 * s), (0.08 * s, z + 3.02 * s)], P("#e4c070", 0.92, 0.05), 26)
    elif kind == 3:                                                       # 머리띠
        for k in (-1, 1):
            K.ball(B, at(0.5 * k, -0.1, 2.68), 0.23 * s, 0.23 * s, 0.23 * s, hr, 16, 10)
    for k in (-1, 1):
        K.ball(B, at(0.22 * k, 0.55, 2.0), 0.085 * s, 0.07 * s, 0.11 * s, P("#2c2630", 0.5, 0.2), 14, 9)
        if up:
            q = 0.12 * ((i * 5) % 3 - 1)
            p, e = at(0.52 * k, 0.05, 1.15), at((0.95 + q) * k, 0.12, 2.35 + q)
        else:
            p, e = at(0.56 * k, 0.1, 1.12), at(0.5 * k, 0.55, 0.55)
        K.capsule(B, p, e, 0.2 * s, c, 14)
        K.ball(B, e if not up else at((1.0 + q) * k, 0.12, 2.52 + q), 0.23 * s, 0.23 * s, 0.23 * s, sk, 16, 10)


def crowd(name, spots, up, hop, groups=6, parent=None):
    """구경꾼들. spots [(x, y, z, yaw, 크기, 번호)]. 여섯 무리가 서로 다른 박자로 폴짝 (48프레임 반복)."""
    out = []
    for g in range(groups):
        B = SB("%s%d" % (name, g))
        for x, y, z, yaw, s, i in spots:
            if (i * 5 + i // 7) % groups == g:
                person(B, x, y, z, yaw, s, i, up)
        for o in B.build(shadows=not up or parent is not None):
            t = 2 if up else 1
            drive(o, "location", "%.3f*(0.5-0.5*cos(%d*frame*2*pi/48+%.2f))" % (hop, t, TAU * g / groups), 2)
            if parent:
                o.parent = parent
            out.append(o)
    return out


# ------------------------------------------------------------------ 깃발과 북
def banner(name, x, y, z, yaw, h, c, c2, ph):
    """높은 장대에 매단 긴 깃발: 가로대에서 늘어진 천 (위아래 넓은 띠, 가운데 세 봉우리 무늬). 48프레임에 천천히 흔들림."""
    wd, gd = P("#7a4c34", 0.75, 0.15), P("#e0ae4c", 0.5, 0.35)
    B = SB(name + "p")
    K.cyl(B, (0, 0, -1.5), (0, 0, 1), 0.2, h + 1.7, wd, sides=18)
    K.ball(B, (0, 0, h + 0.45), 0.36, 0.36, 0.42, gd, 22, 14)
    K.capsule(B, (-1.45, 0.85, h - 0.35), (1.45, 0.85, h - 0.35), 0.14, wd, 14)
    K.capsule(B, (0, 0, h - 0.3), (0, 0.85, h - 0.35), 0.12, wd, 14)
    A.done(B, 45, (x, y, z), yaw)
    B = SB(name + "c")
    L, w = h * 0.46, 1.2
    wave = lambda v: 0.22 * math.sin(v * 5.0 + ph) * v                                        # noqa: E731
    cuts = ((0.0, 0.12, c2), (0.12, 0.88, c), (0.88, 1.0, c2))
    for a, b, col in cuts:
        rows = []
        for j in range(13):
            v = a + (b - a) * j / 12
            yy = wave(v)
            rows.append([(-w, yy - 0.07, -L * v), (w, yy - 0.07, -L * v), (w, yy + 0.07, -L * v), (-w, yy + 0.07, -L * v)])
        K.loft(B, rows, P(col, 0.9, 0.05))
    for u, r in ((0.0, 0.78), (-0.48, 0.5), (0.48, 0.5)):                      # 세 봉우리
        v0 = 0.5 + 0.1
        y0 = max(wave(v0 + q) for q in (-0.2, -0.1, 0.0))
        z0 = -L * v0
        ps = [(u - r * 0.72, z0), (u + r * 0.72, z0), (u + 0.12, z0 + r * 1.9), (u - 0.12, z0 + r * 1.9)]
        d = 0.24 if u else 0.3
        K.loft(B, [[(p, yy, q) for p, q in ps][::-1] for yy in (y0 - 0.35, y0 + d)], P(c2, 0.9, 0.05))
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for o in A.done(B, 50):
        o.location, o.rotation_euler = (x - 0.85 * sa, y + 0.85 * ca, z + h - 0.4), (0, 0, math.radians(yaw))
        drive(o, "rotation_euler", "0.03*sin(frame*2*pi/48+%.2f)" % ph, 0)


def drum(name, x, y, z, yaw, s):
    """나무 받침 위의 큰 북 (가죽 면이 +y)."""
    B = SB(name)
    red, wd, sk, gd = P("#c8452e", 0.6, 0.25), P("#7a4c34", 0.75, 0.15), P("#f6e4c0", 0.8, 0.1), P("#e0ae4c", 0.5, 0.35)
    zc = 2.5
    ring = lambda q, yy: [(q * math.cos(TAU * i / 56), yy, zc + q * math.sin(TAU * i / 56)) for i in range(56)][::-1]      # noqa: E731
    K.loft(B, [ring(q, yy) for q, yy in ((1.6, -0.95), (1.82, -0.5), (1.9, 0.0), (1.82, 0.5), (1.6, 0.95))], red)
    for sg in (-1, 1):
        W.torus(B, (0, sg * 0.9, zc), 1.6, 0.16, gd, "y", 56, 12)
        K.cyl(B, (0, sg * 0.8, zc), (0, sg, 0), 1.52, 0.24, sk, sides=56)
        K.capsule(B, (sg * 1.75, 0, -0.1), (sg * 1.45, 0, 1.75), 0.24, wd, 16)
        K.capsule(B, (sg * 1.75, -0.95, 0.16), (sg * 1.75, 0.95, 0.16), 0.24, wd, 16)
    K.capsule(B, (-1.7, 0, 0.62), (1.7, 0, 0.62), 0.2, wd, 16)
    W.torus(B, (0, 1.04, zc), 0.78, 0.1, P("#33508c", 0.8, 0.1), "y", 48, 10)
    for o in A.done(B, 45, (x, y, z), yaw):
        o.scale = (s, s, s)


# ------------------------------------------------------------------ 소품: 관중 한 줄
def kk_crowd(k):
    """관중 한 줄 (폭 16, 여덟 명, 발은 바닥). 두 팔을 들고 폴짝폴짝, 48프레임 반복."""
    out = crowd("kk_p_crowd", [(-7.0 + 2.0 * j, 0.25 * (j % 2), 0.72, 0.0, 0.9, 3 * j + 1) for j in range(8)], True, 0.55, 6, k.root)
    return out


BUILDERS = {"kk_crowd": kk_crowd}
SIZES = {"kk_crowd": dict(size=(16.0, 1.8, 3.9))}
