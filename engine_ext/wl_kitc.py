# -*- coding: utf-8 -*-
"""34편 "세상에서 제일 약한 자물쇠" 세트C(문 안의 작은 방·자물쇠 가게) 공용 부품 + 룩 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 완전 오리지널, 글씨·로고 없음.
render/ 에 복사해서 setlib/wl_room·wl_shop 이 import 한다. import 되면 LOOKS 에 룩을 등록한다 (26·28편 부품 재사용).

룩: wl_room_warm(난로빛 밤) wl_room_past(빛바랜 금빛 회상) wl_shop_day(맑은 낮). 문 상태는 wl_room_warm+ajar 처럼 붙인다.
반짝임 방지: 바닥·벽 무늬는 재질 안의 색. 붙는 부품은 0.04 이상 띄우거나 파묻음. 반투명 재질·가는 선 없음.
"""
import math

import gp_kitc as K
import mu_kita as D
import pk_kita as P
import sets as S

M, glow, ball, cyl, loft, oval, rbox = K.M, K.glow, K.ball, K.cyl, K.loft, K.oval, K.rbox
SB, Batch, Nodes, capsule, ss, cut = K.SB, K.Batch, K.Nodes, K.capsule, K.ss, K.cut
drive, sky_glow, ramp01 = D.drive, D.sky_glow, D.ramp01
lathe, curve, tube, torus = P.lathe, P.curve, P.tube, P.torus
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_NOSUN = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)

S.LOOKS["wl_room_warm"] = dict(
    exposure=0.14, sat=1.05, contrast=0.05, lift=(0.010, 0.006, 0.006),
    bloom=0.34, bloom_threshold=0.92, bloom_size=0.58, haze=None, dof=_DOF, sun=dict(_NOSUN),
    ambient=dict(color="#c4b6c8", strength=0.66), room="warm", no_stars=True,
    sky=[(-0.2, "#4a5ea8"), (0.0, "#42559e"), (0.15, "#303f88"), (0.4, "#20296a"), (1.0, "#141a4a")],
    clouds=[(0.5, "#303f84"), (0.75, "#4a5ca2")])
S.LOOKS["wl_room_past"] = dict(
    exposure=0.08, sat=0.76, contrast=0.02, lift=(0.03, 0.02, 0.008),
    bloom=0.42, bloom_threshold=0.86, bloom_size=0.7, haze=None, dof=_DOF, sun=dict(_NOSUN),
    ambient=dict(color="#dcc098", strength=0.6), room="past", no_stars=True,
    sky=[(-0.2, "#8c86a0"), (0.0, "#7c7898"), (0.15, "#646488"), (0.4, "#4c4e74"), (1.0, "#363a5c")],
    clouds=[(0.5, "#6c6a8c"), (0.75, "#8c88a4")])
S.LOOKS["wl_shop_day"] = dict(
    exposure=0.08, sat=1.08, contrast=0.05, lift=(0.004, 0.002, 0.0),
    bloom=0.26, bloom_threshold=0.95, bloom_size=0.5, haze=None, dof=_DOF,
    sun=dict(energy=2.6, elev=36.0, az=152.0, color="#ffe8c4", angle=2.5),
    ambient=dict(color="#d6d6e6", strength=0.68), room="shop",
    sky=[(0.0, "#e6f4fa"), (0.08, "#c0e4f8"), (0.3, "#80c2f0"), (0.8, "#4c9ce4")],
    clouds=[(0.5, "#e2edf5"), (0.75, "#ffffff")])

OAK, OAK2, OAK3, IRON = "#8a5a34", "#9c6a3e", "#7a4e2c", "#4a4650"
WOODS = {"dark": "#7e5438", "mid": OAK, "light": "#b98654", "pale": "#d9ae78"}


def wood(kind="mid"):
    return M("wl_wood_" + kind, WOODS[kind], 0.75, spec=0.12)


def iron():
    return M("wl_iron", IRON, 0.55, spec=0.35)


def stones():
    return [M("wl_stone%d" % i, c, 0.92, spec=0.06) for i, c in enumerate(("#b2a594", "#a39687", "#c1b4a0", "#978c82"))]


def ring_wall(B, x, n, y0, y1, yc, r, zs, z1, m, thick=0.8, N=40):
    """옆벽 (안쪽 면 x) 에 위가 둥근 문 구멍 하나: 가운데 yc, 반폭 r, 곧은 부분 높이 zs. n 안쪽 방향. 한 덩어리라 이음새 없음."""
    pts = [(yc - r, -0.2)] + [(yc - r * math.cos(math.pi * k / N), zs + r * math.sin(math.pi * k / N)) for k in range(N + 1)] + [(yc + r, -0.2)]
    out = [(y0, -0.2)] + [(p[0] if 0 < i < len(pts) - 1 else (y0 if i == 0 else y1), z1) for i, p in enumerate(pts)] + [(y1, -0.2)]
    out = out[1:-1]
    vs, fs = B.parts.setdefault(m, ([], []))
    for q in (x, x - n * thick):
        o = len(vs)
        for (a, b), (c, d) in zip(pts, out):
            vs += [(q, a, b), (q, c, d)]
        for i in range(1, len(pts) - 2):
            f = (o + 2 * i, o + 2 * i + 1, o + 2 * i + 3, o + 2 * i + 2)
            fs.append(f)
        for (ya, yb) in ((y0, yc - r), (yc + r, y1)):                                      # 문 양옆 벽
            k = len(vs)
            vs += [(q, ya, -0.2), (q, yb, -0.2), (q, yb, z1), (q, ya, z1)]
            fs.append((k, k + 1, k + 2, k + 3))
    k = len(vs)                                                                            # 구멍 안쪽 면
    for a, b in pts:
        vs += [(x, a, b), (x - n * thick, a, b)]
    for i in range(len(pts) - 1):
        fs.append((k + 2 * i, k + 2 * i + 1, k + 2 * i + 3, k + 2 * i + 2))


def arch_slab(B, w, zs, t, m, inset=0.0, z0=0.0, N=36):
    """위가 둥근 판. 경첩 축이 원점 z, 판은 +y 로 w, 두께는 x 로 -t/2..t/2."""
    r = w / 2
    q = r - inset
    p = [(r - q, z0), (r + q, z0)] + [(r + q * math.cos(math.pi * k / N), zs + q * math.sin(math.pi * k / N)) for k in range(N + 1)]
    b = 0.07
    rings = []
    for x, s in ((-t / 2, b), (-t / 2 + b * 0.35, b * 0.35), (-t / 2 + b, 0.0), (t / 2 - b, 0.0), (t / 2 - b * 0.35, b * 0.35), (t / 2, b)):
        cy, cz = r, (z0 + zs + q) / 2
        rings.append([(x, y + s * (1 if y < cy - 0.01 else -1 if y > cy + 0.01 else 0), z + s * (1 if z < cz else -1)) for y, z in p])
    loft(B, rings, m)


def lump_stone(name, c, s, m, rng, yaw=0.0):
    """모서리가 둥근 돌 하나."""
    return rbox(name, c, s, m, bevel=min(s) * 0.3, seg=4, yaw=yaw)


HEART = [(0.0, -1.0), (0.42, -0.8), (0.82, -0.36), (1.0, 0.12), (0.92, 0.56), (0.6, 0.82), (0.2, 0.8), (0.0, 0.7)]


def heart_outline(n=48):
    """통통한 하트에 가까운 둥근 몸통 외곽 (x, z), 반시계."""
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n - math.pi / 2
        c, s = math.cos(a), math.sin(a)
        r = 1.0 - 0.13 * max(0.0, s) ** 10 + 0.05 * abs(c) * max(0.0, s) + 0.04 * max(0.0, -s) ** 6
        out.append((c * r * 1.02, s * r * 0.96))
    return out


def lock(B, x, y, z, s, body, face=None, ring="#8c6a3a", kind="heart", yaw=0.0, hole=True, up=0.0):
    """통통한 자물쇠 (앞이 +y, z = 몸통 가운데, 몸통 반폭 s). kind heart(이야기의 자물쇠)·round·square·shield. up: 고리가 들린 높이."""
    bm = M("wl_lk" + body[1:], body, 0.42, spec=0.45)
    rm = M("wl_lkr" + ring[1:], ring, 0.45, spec=0.45)
    if kind == "heart":
        prof = heart_outline()
    else:
        e = {"round": 2.0, "square": 5.0, "shield": 3.0}[kind]
        prof = []
        for k in range(48):
            a = 2 * math.pi * k / 48
            c, q = math.cos(a), math.sin(a)
            u, v = math.copysign(abs(c) ** (2 / e), c), math.copysign(abs(q) ** (2 / e), q)
            if kind == "shield" and v < 0:
                u *= 1.0 - 0.42 * v * v
            prof.append((u * 0.94, v * 0.94))
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def W(u, d, w):
        return (x + u * ca - d * sa, y + u * sa + d * ca, z + w)
    rings = []
    for t, q in ((-0.42, 0.2), (-0.42, 0.72), (-0.36, 0.89), (-0.2, 0.98), (0.0, 1.0), (0.2, 0.98), (0.36, 0.89), (0.42, 0.72), (0.46, 0.4), (0.47, 0.08)):
        rings.append([W(-u * q * s, t * s, w * q * s) for u, w in prof])
    loft(B, rings, bm)
    pts = [W(u * s, 0.0, (w + up) * s) for u, w in ((-0.52, 0.5), (-0.54, 1.1), (-0.4, 1.52), (0.0, 1.72), (0.4, 1.52), (0.54, 1.1), (0.52, 0.5))]
    tube(B, pts, 0.17 * s, rm, 18, 6)
    def B3(c, rx, ry, rz, m, a, b):
        ball(B, c, abs(rx * ca) + abs(ry * sa), abs(rx * sa) + abs(ry * ca), rz, m, a, b)                  # yaw 는 0 또는 90 도만
    if face:                                                                                # 손이 닿아 반들반들한 가운데
        fm = M("wl_lkf" + face[1:], face, 0.28, spec=0.6)
        c = W(0.0, 0.43 * s, -0.02 * s)
        B3(c, 0.52 * s, 0.13 * s, 0.52 * s, fm, 30, 17)
    if hole:
        dk = M("wl_lkh", "#3c2a22", 0.8, spec=0.05)
        d0 = (0.57 if face else 0.47) * s
        c = W(0.0, d0, 0.08 * s)
        B3(c, 0.17 * s, 0.07 * s, 0.17 * s, dk, 20, 11)
        c = W(0.0, d0 - 0.02 * s, -0.16 * s)
        B3(c, 0.09 * s, 0.07 * s, 0.22 * s, dk, 18, 11)


def key(B, x, y, z, s, col, kind=0):
    """벽에 거는 커다란 열쇠 (고리가 위, 길이 약 2.6 s, 두께는 y)."""
    m = M("wl_key" + col[1:], col, 0.42, spec=0.45)
    if kind == 1:                                                                          # 세 잎 고리
        for dx, dz in ((-0.3, 0.0), (0.3, 0.0), (0.0, 0.46)):
            torus(B, (x + dx * s, y, z + dz * s), 0.27 * s, 0.12 * s, m, "y", 28, 12)
    else:
        torus(B, (x, y, z + 0.12 * s), 0.42 * s, 0.14 * s, m, "y", 36, 12)
    top = z - 0.2 * s
    capsule(B, (x, y, top), (x, y, z - 2.0 * s), 0.13 * s, m, 18)
    ball(B, (x, y, z - 0.52 * s), 0.21 * s, 0.21 * s, 0.13 * s, m, 20, 11)
    for dz, L in ((-1.5, 0.5), (-1.92, 0.62)):
        capsule(B, (x, y, z + dz * s), (x + L * s, y, z + dz * s), 0.13 * s, m, 16)
    if kind == 2:
        capsule(B, (x, y, z - 1.72 * s), (x - 0.36 * s, y, z - 1.72 * s), 0.13 * s, m, 16)


def loaf_basket(B, x, y, z, s):
    """바구니 자리 표시용이 아닌, 선반 위 작은 바구니 (빵 없음)."""
    m = M("wl_basket", "#c8935a", 0.9, spec=0.06)
    for k in range(4):
        torus(B, (x, y, z + (0.12 + 0.2 * k) * s), (0.56 + 0.05 * k) * s, 0.13 * s, m, "z", 36, 12)
    cyl(B, (x, y, z), (0, 0, 1), 0.54 * s, 0.14 * s, m, sides=30)


def mug(B, x, y, z, s, col):
    m = M("wl_mug" + col[1:], col, 0.6, spec=0.2)
    lathe(B, x, y, [(0.02 * s, z), (0.3 * s, z), (0.36 * s, z + 0.08 * s), (0.36 * s, z + 0.66 * s), (0.3 * s, z + 0.7 * s), (0.27 * s, z + 0.62 * s), (0.02 * s, z + 0.5 * s)], m, 28)
    tube(B, [(x + 0.32 * s, y, z + 0.52 * s), (x + 0.58 * s, y, z + 0.46 * s), (x + 0.56 * s, y, z + 0.22 * s), (x + 0.32 * s, y, z + 0.18 * s)], 0.07 * s, m, 12, 5)


def jug(B, x, y, z, s, col, band=None):
    m = M("wl_jug" + col[1:], col, 0.55, spec=0.25)
    lathe(B, x, y, [(r * s, z + h * s) for r, h in curve([(0.3, 0.0), (0.5, 0.2), (0.56, 0.55), (0.4, 0.95), (0.26, 1.15), (0.32, 1.34)], 4)] + [(0.22 * s, z + 1.32 * s), (0.18 * s, z + 1.1 * s)], m, 30)
    if band:
        torus(B, (x, y, z + 0.56 * s), 0.5 * s, 0.1 * s, M("wl_jugb" + band[1:], band, 0.6), "z", 36, 12)


def herbs(B, x, y, z, s, col, n=7):
    """들보에 거꾸로 매단 마른 풀꽃 다발 (굵은 덩이)."""
    st, m = M("wl_herbs", "#8f9a5c", 0.95, spec=0.03), M("wl_herb" + col[1:], col, 0.95, spec=0.03)
    cyl(B, (x, y, z - 0.55 * s), (0, 0, 1), 0.1 * s, 0.75 * s, st, sides=16, r1=0.08 * s)
    ball(B, (x, y, z - 0.42 * s), 0.19 * s, 0.19 * s, 0.11 * s, M("wl_twine", "#d8c094", 0.95, spec=0.03), 20, 11)
    for k in range(n):
        a = 2 * math.pi * k / n
        q = 0.3 if k % 2 else 0.18
        ball(B, (x + math.cos(a) * q * s, y + math.sin(a) * q * s, z - (0.95 + 0.22 * (k % 3)) * s), 0.22 * s, 0.22 * s, 0.32 * s, st if k % 3 == 0 else m, 20, 12)


def log_pile(B, x, y, z, L, r, rows, axis="x"):
    """장작더미 (끝면이 밝은 나무색)."""
    bark, end = M("wl_bark", "#7d5236", 0.95, spec=0.04), M("wl_logend", "#e0b782", 0.9, spec=0.05)
    for j, n in enumerate(rows):
        for i in range(n):
            u, w = (i - (n - 1) / 2) * r * 2.04, z + r + j * r * 1.78
            q = r * (0.98 - 0.07 * ((i + j) % 3))
            e = 0.06 * ((i * 2 + j) % 3)
            if axis == "x":                                                                # 끝면이 ±x
                cyl(B, (x - L / 2 - e, y + u, w), (1, 0, 0), q, L + 2 * e, bark, sides=24)
                for s in (-1, 1):
                    cyl(B, (x + s * (L / 2 + e) - 0.04, y + u, w), (1, 0, 0), q * 0.78, 0.09, end, sides=24)
            else:
                cyl(B, (x + u, y - L / 2 - e, w), (0, 1, 0), q, L + 2 * e, bark, sides=24)
                cyl(B, (x + u, y + L / 2 + e - 0.03, w), (0, 1, 0), q * 0.78, 0.09, end, sides=24)


def quilt_mat(name, cols, w=0.9, off=(0.0, 0.0), axes="xy"):
    """굵은 조각 이불: 조각마다 색이 다름 (재질 안의 색, 이음선 없음)."""
    def mk(nm):
        n = Nodes(nm, 0.95, 0.06)
        ax = dict(x=n.x, y=n.y, z=n.z)
        u, v = (n.math("FLOOR", n.math("DIVIDE", n.math("SUBTRACT", ax[axes[i]], off[i]), w)) for i in (0, 1))
        k = n.math("FLOORED_MODULO", n.math("ADD", u, n.math("MULTIPLY", v, 2.0)), float(len(cols)))
        col = cols[0]
        for i, c in enumerate(cols[1:]):
            col = n.mix(n.math("GREATER_THAN", k, i + 0.5), col, c)
        return n.done(col)
    return K.cached(name, mk)


def fire(x, y, z, s, past=False):
    """통통한 불꽃: 겉 주황 혀 셋, 속 노란 혀 둘 (불투명, 48프레임 반복)."""
    o, i = ("#ff6a1e", "#ffab34") if not past else ("#f07a34", "#f7b454")
    for k, (dx, dy, q, c, e) in enumerate(((-0.66, 0.0, 0.74, o, 1.25), (0.02, -0.05, 0.92, o, 1.25), (0.68, 0.0, 0.8, o, 1.25), (-0.3, 0.34, 0.56, i, 1.35), (0.32, 0.34, 0.62, i, 1.35))):
        B = SB("wl_fire%d" % k)
        lathe(B, 0, 0, curve([(0.05, 0.0), (0.38, 0.1), (0.47, 0.38), (0.36, 0.74), (0.18, 1.12), (0.04, 1.48)]), sky_glow("wl_fire%s" % c[1:], c, e), 34)
        for ob in B.build(shadows=False):
            ob.location = (x + dx * s, y + dy * s, z)
            ob.scale = (q * s, q * s * 0.72, q * s)
            drive(ob, "scale", "%.3f*(1+0.14*sin(frame*2*pi*%d/48+%.2f)+0.07*sin(frame*2*pi*%d/48+%.2f))" % (q * s, 2 + k % 2, k * 1.9, 4, k * 0.8), 2)
            drive(ob, "rotation_euler", "0.07*sin(frame*2*pi*%d/48+%.2f)" % (1 + k % 2, k * 1.3), 1)
