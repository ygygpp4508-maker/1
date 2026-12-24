# -*- coding: utf-8 -*-
"""31편 "무덤에서 깨어난 왕의 첫 출근" 세트A(무덤·천 년 전) 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

지어낸 나라 "노을국": 해와 산 무늬만 씀. 실제 왕조의 문양·건물·무덤, 실제 게임·영화의 디자인을 따르지 않음. 글씨 없음.
render/ 에 복사해서 setlib/kw_tomb·kw_past 가 import 한다. import 되면 LOOKS 에 룩을 등록한다. (28편 pk_kita 와 등불 kw_lamp_part 필요)

룩: kw_tomb_dark kw_tomb_open kw_past_cold kw_past_warm
움직임(횃불·부뚜막 불·김·등불)은 프레임 식 드라이버라 어느 프레임부터 렌더해도 이어진다 (48프레임 반복).
반짝임 방지: 붙는 부품은 0.04 이상 띄우거나 파묻음. 가는 선·작은 점·반투명 재질 없음.
"""
import math

import kw_lamp_part as L
import pk_kita as PK
import sets as S

K, D = PK.K, PK.D
M, glow, SB, Batch, ball, cyl, loft, oval, rbox = K.M, K.glow, K.SB, K.Batch, K.ball, K.cyl, K.loft, K.oval, K.rbox
drive, lathe, curve, tube, torus, fire, steam, sky_glow = K.drive, PK.lathe, PK.curve, PK.tube, PK.torus, PK.fire, PK.steam, D.sky_glow

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
S.LOOKS["kw_tomb_dark"] = dict(
    exposure=0.32, sat=1.12, contrast=0.06, lift=(0.006, 0.0, 0.016),
    bloom=0.44, bloom_threshold=0.86, bloom_size=0.6, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False),
    ambient=dict(color="#a294c8", strength=0.55), kw="dark", night=True, no_stars=True, lights=1.0,
    sky=[(-0.2, "#5a5ab4"), (0.0, "#5a62bc"), (0.2, "#3c4498"), (1.0, "#1c1f58")],
    clouds=[(0.5, "#4a54a4"), (0.75, "#6a74c4")])
S.LOOKS["kw_tomb_open"] = dict(
    exposure=0.2, sat=1.1, contrast=0.05, lift=(0.008, 0.004, 0.004),
    bloom=0.46, bloom_threshold=0.86, bloom_size=0.62, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False),
    ambient=dict(color="#c2b4d6", strength=0.74), kw="open", lights=1.0,
    sky=[(-0.2, "#a8d6ee"), (-0.05, "#a2d4f0"), (0.03, "#84c6f0"), (0.12, "#62b2ec"), (0.8, "#4596e2")],
    clouds=[(0.5, "#e6eef4"), (0.75, "#ffffff")])
S.LOOKS["kw_past_cold"] = dict(
    exposure=0.12, sat=1.0, contrast=0.04, lift=(0.0, 0.003, 0.01),
    bloom=0.22, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#aab4c8", start=30.0, scale=120.0, max=0.8), dof=_DOF,
    sun=dict(energy=1.35, elev=46.0, az=36.0, color="#dfe6f6", angle=9.0),
    ambient=dict(color="#9aa8c8", strength=0.85), kw="cold", no_stars=True,
    sky=[(-0.2, "#b4bccc"), (0.0, "#b0b9cb"), (0.12, "#98a4bc"), (0.4, "#7c8aa8"), (1.0, "#5f6d90")],
    clouds=[(0.35, "#8996b0"), (0.62, "#a9b4c8")])
S.LOOKS["kw_past_warm"] = dict(
    exposure=0.34, sat=1.12, contrast=0.06, lift=(0.008, 0.002, 0.012),
    bloom=0.46, bloom_threshold=0.86, bloom_size=0.62,
    haze=dict(color="#4c4688", start=40.0, scale=170.0, max=0.72), dof=_DOF,
    sun=dict(energy=1.5, elev=44.0, az=30.0, color="#cfd0ff", angle=4.0),
    ambient=dict(color="#7a74c0", strength=0.7), kw="warm", night=True, no_stars=True, lights=1.0,
    sky=[(-0.2, "#5c5298"), (0.0, "#584e96"), (0.12, "#40397e"), (0.4, "#252560"), (1.0, "#12143c")],
    clouds=[(0.55, "#3a3676"), (0.8, "#564f98")])


# ------------------------------------------------------------------ 재질
def slabs(name, cols, seam, w=3.0, h=2.0, g=0.14, uv="xy", rough=0.9, off=(0.0, 0.0)):
    """큰 돌판 쌓기 (한 줄씩 어긋남, 굵은 줄눈, 재질 안에서만). uv: 바닥 xy, 뒷벽 xz, 옆벽 yz."""
    def mk(nm):
        n = K.Nodes(nm, rough, 0.18)
        ax = {"x": n.x, "y": n.y, "z": n.z}
        v = n.math("DIVIDE", n.math("SUBTRACT", ax[uv[1]], off[1]), h)
        row = n.math("FLOOR", v)
        u = n.math("ADD", n.math("DIVIDE", n.math("SUBTRACT", ax[uv[0]], off[0]), w), n.math("MULTIPLY", n.math("FLOORED_MODULO", row, 2.0), 0.5))
        k = n.math("ADD", n.math("MULTIPLY", n.math("FLOOR", u), 2.0), n.math("MULTIPLY", row, 3.0))
        a = n.math("GREATER_THAN", n.math("FLOORED_MODULO", k, 5.0), 2.5)
        b = n.math("LESS_THAN", n.math("FLOORED_MODULO", k, 7.0), 1.5)
        col = n.mix(b, n.mix(a, cols[0], cols[1]), cols[2])
        for q, s in ((u, w), (v, h)):
            f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", q, 1.0), 0.5))
            r = D.ramp01(n, f, 0.5 - g / s / 2 - 0.02 / s, 0.5 - g / s / 2 + 0.02 / s)
            col = n.mix(r, col, seam)
        return n.done(col)
    return K.cached(name, mk)


# ------------------------------------------------------------------ 해와 산 무늬 (노을국)
def sun_mountain(B, x, y, z, s, gold, face=1):
    """벽에 붙는 도톰한 장식: 산 두 봉우리 위로 떠오르는 해. 가운데 (x, z), 폭 약 3.4*s."""
    d = (0.0, float(face), 0.0)
    cyl(B, (x, y - 0.1 * face, z + 0.35 * s), d, 0.62 * s, 0.26, gold, sides=40)
    torus(B, (x, y + 0.06 * face, z + 0.35 * s), 0.95 * s, 0.09 * s, gold, "y", 44, 10)
    for cx, w, h in ((-0.75, 1.15, 0.95), (0.7, 1.25, 1.15)):
        pts = [(cx - w, -0.75), (cx + w, -0.75), (cx + 0.16, -0.75 + h), (cx - 0.16, -0.75 + h)]
        rg = [[(x + a * s, y + q * face, z + b * s) for a, b in pts] for q in (-0.1, 0.24 if cx < 0 else 0.32)]
        loft(B, rg if face < 0 else [r[::-1] for r in rg], gold)


def torch(x, y, z, nx=0.0, ny=0.0, s=1.0, energy=150.0):
    """벽 횃불: 쇠 받침 + 굵은 나무 자루 + 놋쇠 그릇 + 굵은 불꽃. (nx, ny) 벽에서 방 안쪽 방향. z = 그릇 높이."""
    iron, wd, br = M("kw_iron", "#4a4660", 0.5, spec=0.5), M("kw_torchw", "#7a4a34", 0.7), M("kw_brass", "#c8954a", 0.4, spec=0.55)
    cx, cy = x + nx * 0.85 * s, y + ny * 0.85 * s
    B = SB("kw_torch")
    K.capsule(B, (cx - nx * 0.45 * s, cy - ny * 0.45 * s, z - 1.7 * s), (cx, cy, z - 0.1 * s), 0.15 * s, wd, 18)
    K.capsule(B, (x - nx * 0.1, y - ny * 0.1, z - 1.05 * s), (cx - nx * 0.27 * s, cy - ny * 0.27 * s, z - 1.05 * s), 0.1 * s, iron, 14)
    torus(B, (cx - nx * 0.27 * s, cy - ny * 0.27 * s, z - 1.05 * s), 0.2 * s, 0.07 * s, iron, "z", 24, 10)
    B.build()
    B = Batch("kw_torchb")
    lathe(B, cx, cy, [(0.12 * s, z - 0.32 * s), (0.3 * s, z - 0.2 * s), (0.42 * s, z + 0.06 * s), (0.43 * s, z + 0.14 * s), (0.34 * s, z + 0.14 * s), (0.26 * s, z + 0.02 * s)], br, 28)
    cyl(B, (x - nx * 0.06, y - ny * 0.06, z - 1.05 * s), (nx, ny, 0.0), 0.32 * s, 0.2, iron, sides=28)
    K.smooth(B.build())
    fire(cx, cy, z + 0.02 * s, 0.62 * s, "#ff8f34", "#ffd46a")
    K.light((cx + nx * 0.5, cy + ny * 0.5, z + 0.9 * s), "#ffa858", energy, 0.6)


# ------------------------------------------------------------------ 기와지붕
def roof(name, cx, ye, yr, w, ze, zr, col, tube_col, lift=0.9, step=1.0, r=0.2, eave=None, under=None, rafters=True, sweep=0.55):
    """앞으로 내려오는 기와지붕 한 면. 처마 y=ye(앞), 용마루 y=yr, 가운데 처마 높이 ze, 용마루 zr, 폭 w. 양 끝은 들려 올라감.
    굵은 둥근 기왓골(step 간격) + 동그란 막새 + 서까래. 반환: 높이 함수 h(x, t) (t 0=처마, 1=용마루)."""
    a = w / 2
    u = lambda x: min(1.0, abs(x - cx) / a)                                                 # noqa: E731
    h = lambda x, t: ze + (zr - ze) * (sweep * t + (1 - sweep) * t * t) + lift * u(x) ** 3.2 * (1 - 0.55 * t)     # noqa: E731
    yy = lambda x, t: ye + (yr - ye) * t + (0.5 * lift * u(x) ** 3.2 * (1 - t)) * (1 if ye > yr else -1)          # noqa: E731
    nt, nx = 14, max(12, int(w / 0.8))
    B = SB(name)
    vs, fs = B.parts.setdefault(col, ([], []))
    for j in range(nt + 1):
        for i in range(nx + 1):
            x, t = cx - a + w * i / nx, j / nt
            vs.append((x, yy(x, t), h(x, t)))
    flip = ye < yr
    for j in range(nt):
        for i in range(nx):
            p = j * (nx + 1) + i
            q = (p, p + nx + 1, p + nx + 2, p + 1)
            fs.append(q[::-1] if flip else q)
    n = max(2, int(round(w / step)))
    for i in range(n + 1):
        x = cx - a + 0.12 + (w - 0.24) * i / n
        rings = []
        for j in range(nt + 1):
            t = j / nt
            c = (x, yy(x, t), h(x, t) + 0.02)
            rings.append([(c[0] + r * math.cos(2 * math.pi * k / 14), c[1], c[2] + r * math.sin(2 * math.pi * k / 14)) for k in range(14)])
        loft(B, rings if not flip else [g[::-1] for g in rings], tube_col)
        s = 1 if ye > yr else -1
        ball(B, (x, yy(x, 0) + 0.02 * s, h(x, 0) + 0.02), r * 1.22, r * 0.6, r * 1.22, eave or tube_col, 18, 10)
    B.build()
    if under:
        s = 1 if ye > yr else -1
        G = Batch(name + "_e")                                                            # 처마 앞 굵은 나무
        P = [(cx - a + 0.1 + (w - 0.2) * i / nx) for i in range(nx + 1)]
        for zz, th, dp, m in ((-0.42, 0.34, 0.5, under[0]),):
            loft(G, [[(x, yy(x, 0) - s * 0.31 + p * dp / 2, h(x, 0) + zz + q * th / 2) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x in P], m)
        G.build()
        if rafters:
            G = SB(name + "_r")
            k = max(2, int(round(w / 1.7)))
            for i in range(k + 1):
                x = cx - a + 0.7 + (w - 1.4) * i / k
                K.capsule(G, (x, yy(x, 0.06), h(x, 0.06) - 0.55), (x, yy(x, 0.6), h(x, 0.6) - 0.55), 0.17, under[1], 14)
            G.build()
    return h, yy


def ridge_beam(name, x0, x1, y, z, r, m, gold=None):
    """용마루: 가운데가 살짝 처지고 양 끝이 말려 올라간 굵은 마루."""
    B = SB(name)
    n, rings = 28, []
    for i in range(n + 1):
        t = i / n * 2 - 1
        x = (x0 + x1) / 2 + (x1 - x0) / 2 * t
        q = r * (1.0 + 0.25 * abs(t) ** 4) * (0.35 if i in (0, n) else 1.0)
        rings.append([(x, y + q * 0.8 * math.cos(2 * math.pi * k / 18), z + 1.3 * r * abs(t) ** 5 + q * math.sin(2 * math.pi * k / 18)) for k in range(18)])
    loft(B, rings, m)
    if gold:
        for x in (x0, x1):
            ball(B, (x, y, z + 1.3 * r + r * 0.9), r * 0.7, r * 0.7, r * 0.7, gold, 22, 14)
    B.build()


def jar(B, x, y, z, r, h, m, lid):
    """배부른 장독 + 납작한 뚜껑."""
    lathe(B, x, y, curve([(r * 0.62, z), (r * 0.84, z + 0.2 * h), (r, z + 0.55 * h), (r * 0.86, z + 0.86 * h), (r * 0.68, z + 0.96 * h)], 4), m, 32)
    lathe(B, x, y, [(r * 0.7, z + 0.93 * h), (r * 0.86, z + 0.95 * h), (r * 0.86, z + 1.03 * h), (r * 0.4, z + 1.09 * h), (r * 0.2, z + 1.1 * h), (r * 0.18, z + 1.19 * h), (0.03, z + 1.21 * h)], lid, 32)


def bare_tree(B, x, y, z, s, m, rng, snow=None):
    """잎 진 겨울나무: 굵은 줄기와 가지 (끝은 둥글게)."""
    top = (x + 0.3 * s, y, z + 4.2 * s)
    tube(B, [(x, y, z - 0.3), (x - 0.12 * s, y, z + 1.6 * s), (x + 0.1 * s, y, z + 3.0 * s), top], 0.36 * s, m, 16, 5)
    for i in range(6):
        a, q = i * 1.05 + rng.uniform(-0.2, 0.2), rng.uniform(1.5, 2.3) * s
        zz = z + (2.3 + 0.33 * i) * s
        e = (x + math.cos(a) * q, y + math.sin(a) * q * 0.6, zz + 1.5 * s)
        K.capsule(B, (x + 0.05 * s, y, zz), e, 0.17 * s, m, 12)
        e2 = (e[0] + math.cos(a + 0.7) * 0.8 * s, e[1], e[2] + 0.9 * s)
        K.capsule(B, e, e2, 0.12 * s, m, 12)
        if snow:
            ball(B, (e[0], e[1], e[2] + 0.12 * s), 0.34 * s, 0.28 * s, 0.2 * s, snow, 16, 10)
