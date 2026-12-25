# -*- coding: utf-8 -*-
"""36편 "밤마다 한 명이 가짜로 바뀌는 대피소" 세트D(따뜻한 지하 마을) 공용 부품 + 룩 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 완전 오리지널, 글씨·로고 없음.
render/ 에 복사해서 setlib/fk_deep 이 import 한다. import 되면 LOOKS 에 룩을 등록한다 (34편 wl_kita, wl_kitc 부품 재사용).

룩: fk_deep_warm (꿀빛). 뒤에 +open 을 붙이면 승강기 문이 열림.
반짝임 방지: 바닥·벽 무늬는 재질 안의 색. 붙는 부품은 0.04 이상 띄우거나 파묻음. 반투명 재질·가는 선 없음.
"""
import math

import bpy
from mathutils import Vector

import sets as S
import wl_kita as A
import wl_kitc as K

G = K.K
M, glow, ball, cyl, loft, oval, rbox = K.M, K.glow, K.ball, K.cyl, K.loft, K.oval, K.rbox
SB, Batch, Nodes, capsule = K.SB, K.Batch, K.Nodes, K.capsule
lathe, curve, tube, torus, drive, cached = K.lathe, K.curve, K.tube, K.torus, K.drive, G.cached
stone, disc = A.stone, A.disc
TAU = 2 * math.pi

S.LOOKS["fk_deep_warm"] = dict(
    exposure=0.10, sat=1.07, contrast=0.05, lift=(0.012, 0.006, 0.0),
    bloom=0.36, bloom_threshold=0.92, bloom_size=0.6, haze=None,
    dof=((18.0, 0.0), (10.0, 2.5), (5.5, 5.0)),
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False),
    ambient=dict(color="#e6d2ba", strength=0.66), room="deep", no_stars=True,
    sky=[(-0.2, "#b8763c"), (0.0, "#b8763c"), (1.0, "#8a5230")],
    clouds=[(0.5, "#b8763c"), (0.75, "#c48246")])

CLAY = ("#efd29a", "#e2bd7e", "#f4deb0")
BRASS, PERSIM, CREAM, LID = "#d6a24a", "#E8893A", "#fbeccb", "#b9bfc6"


def P(name, color, rough=0.9, spec=0.08):
    return M("fk_" + name, color, rough, spec=spec)


def brass():
    return M("fk_brass", BRASS, 0.42, spec=0.4)


def clay():
    return [P("clay%d" % i, c, 0.95, 0.05) for i, c in enumerate(CLAY)]


# ------------------------------------------------------------------ 동굴 껍질
HW, HC, YB, YF, YE = 10.8, 13.8, -12.8, 21.5, 46.0                 # 반폭, 천장, 뒤 끝, 앞벽, 껍질 끝


def cave(t, y, inset=0.0, k=1.0):
    """동굴 안쪽 면의 점. t 0(화면 왼쪽 바닥) .. pi(화면 오른쪽 바닥). inset 만큼 안쪽, k 는 전체 배율."""
    c, s = math.cos(t), math.sin(t)
    w = 1.0 + 0.030 * math.sin(3.1 * t + 0.42 * y) + 0.022 * math.sin(5.3 * t - 0.31 * y + 1.0)
    x = math.copysign(abs(c) ** 0.72, c) * (HW * w - inset) * k
    z = math.copysign(abs(s) ** 0.82, s) * (HC * w - inset) * k
    return (x, y, z)


def cap(u):
    """끝을 둥글게 막는 배율 (u 0 = 원래 크기, 1 = 닫힘)."""
    return max(0.0, 1.0 - max(0.0, u) ** 2.6) ** (1 / 2.6)


def shell_mat():
    """꿀빛 흙벽: 아주 큰 얼룩 + 아래로 갈수록 짙은 흙빛 (모두 재질 안의 색)."""
    def mk(nm):
        n = Nodes(nm, 0.96, 0.04)
        col = n.blotch("#e3b868", "#d0a052", 0.11)
        r = n.nt.nodes.new("ShaderNodeMapRange")
        r.interpolation_type = "SMOOTHSTEP"
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.0, 7.0
        n.nt.links.new(n.z, r.inputs["Value"])
        return n.done(n.mix(r.outputs["Result"], n.blotch("#bd8c56", "#ab7a48", 0.13), col))
    return cached("fk_shell", mk)


def floor_mat():
    """다져진 흙바닥 + 가운데 둥근 마당 (재질 안의 색)."""
    def mk(nm):
        n = Nodes(nm, 0.92, 0.08)
        col = n.blotch("#dab888", "#cca674", 0.10)
        dx, dy = n.x, n.math("SUBTRACT", n.y, 2.0)
        r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", dx, dx), n.math("MULTIPLY", dy, dy)))
        for rad, c in ((5.0, "#ecd3a4"), (4.35, "#d3ae7e"), (3.1, "#efd9b0")):
            q = n.nt.nodes.new("ShaderNodeMapRange")
            q.inputs["From Min"].default_value, q.inputs["From Max"].default_value = rad + 0.06, rad - 0.06
            n.nt.links.new(r, q.inputs["Value"])
            col = n.mix(q.outputs["Result"], col, c)
        return n.done(col)
    return cached("fk_floor", mk)


def shell(name, ys, kf, flip=False, nt=72):
    """동굴 껍질 한 장. ys 에서 배율 kf(y). 법선은 안쪽."""
    me, vs, fs = bpy.data.meshes.new(name), [], []
    a0, a1 = -0.05, math.pi + 0.05
    for y in ys:
        k = max(0.004, kf(y))
        vs += [cave(a0 + (a1 - a0) * i / nt, y, 0.0, k) for i in range(nt + 1)]
    w = nt + 1
    for j in range(len(ys) - 1):
        for i in range(nt):
            f = (j * w + i, (j + 1) * w + i, (j + 1) * w + i + 1, j * w + i + 1)
            fs.append(f[::-1] if flip else f)
    me.from_pydata(vs, [], fs)
    me.materials.append(shell_mat())
    for p in me.polygons:
        p.use_smooth = True
    return S._link(bpy.data.objects.new(name, me))


def root(B, pts, r0, r1, m, seg=14, sub=7, both=False):
    """굵은 뿌리: 매끈한 곡선, 굵기가 r0 에서 r1 로 가늘어지고 살짝 울퉁불퉁. both 면 양 끝이 r1, 가운데가 r0."""
    Q = [Vector(p) for p in pts]
    Q = [Q[0] * 2 - Q[1]] + Q + [Q[-1] * 2 - Q[-2]]
    path = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        path += [0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (k / sub for k in range(sub))]
    path.append(Q[-2])
    rings, u, n = [], None, len(path) - 1
    for i, p in enumerate(path):
        d = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized()
        u = (d.cross(Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))) if u is None else u - d * u.dot(d)).normalized()
        v = d.cross(u)
        r = (r1 + (r0 - r1) * math.sin(math.pi * i / n) ** 0.7 if both else r0 + (r1 - r0) * i / n) * (1 + 0.07 * math.sin(i * 0.9 + r0 * 9))
        rings.append([tuple(p + (u * math.cos(TAU * q / seg) + v * math.sin(TAU * q / seg)) * r) for q in range(seg)])
    loft(B, rings, m)
    for p in (path[0], path[-1]) if both else (path[-1],):
        ball(B, tuple(p), r1, r1, r1, m, 14, 8)


# ------------------------------------------------------------------ 소품
def can(B, x, y, z, s=1.0, yaw=0.0):
    """이 영상의 통조림: 통통한 원통, 감빛 주황 띠, 크림색 동그라미 하나, 은회색 뚜껑. 반지름 0.42 s, 높이 0.95 s."""
    lid, band = M("fk_canlid", LID, 0.4, spec=0.45), M("fk_canband", PERSIM, 0.6, spec=0.2)
    r, h = 0.42 * s, 0.95 * s
    lathe(B, x, y, [(0.02, z), (r * 0.9, z), (r, z + 0.05 * s), (r, z + 0.13 * s), (r * 0.94, z + 0.15 * s), (r * 0.94, z + h - 0.15 * s), (r, z + h - 0.13 * s), (r, z + h - 0.05 * s), (r * 0.92, z + h), (r * 0.8, z + h), (r * 0.76, z + h - 0.05 * s), (0.02, z + h - 0.05 * s)], lid, 32)
    lathe(B, x, y, [(r * 0.9, z + 0.17 * s), (r * 1.05, z + 0.19 * s), (r * 1.05, z + h - 0.19 * s), (r * 0.9, z + h - 0.17 * s)], band, 32)
    a = math.radians(yaw)
    d = (-math.sin(a), math.cos(a))
    ball(B, (x + d[0] * r * 0.98, y + d[1] * r * 0.98, z + h / 2), 0.2 * s * abs(d[1]) + 0.07 * s * abs(d[0]) + 0.01, 0.2 * s * abs(d[0]) + 0.07 * s * abs(d[1]) + 0.01, 0.2 * s, M("fk_candot", CREAM, 0.7, spec=0.1), 24, 14)


def crate(x, y, z, w=2.0, d=1.7, h=1.4, yaw=0.0, cans=0):
    """통조림 나무 상자. 앞판에 감빛 동그라미. cans>0 이면 열려 있고 통조림이 보임."""
    m, e = K.wood("light"), K.wood("mid")
    a = math.radians(yaw)

    def W(u, v, q):
        return (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), z + q)
    top = h - (0.18 if cans else 0.08)
    rbox("fk_cr", W(0, 0, top / 2), (w - 0.16, d - 0.16, top), m, bevel=0.05, yaw=yaw)
    for q in (0.16, h - 0.16):                                        # 굵은 띠 판
        for u, v, sx, sy in ((0, d / 2 - 0.03, w, 0.16), (0, -d / 2 + 0.03, w, 0.16), (w / 2 - 0.03, 0, 0.16, d - 0.24), (-w / 2 + 0.03, 0, 0.16, d - 0.24)):
            rbox("fk_cr", W(u, v, q), (sx, sy, 0.3), e, bevel=0.05, yaw=yaw)
    B = SB("fk_crd")
    disc(B, W(0, d / 2 - 0.16, h / 2), (-math.sin(a), math.cos(a), 0), 0.3, 0.2, M("fk_canband", PERSIM, 0.6, spec=0.2), 30)
    if cans:
        for k in range(cans):
            u, v = (-0.5 + (k % 2) * 1.0) * (w - 1.12), (-0.5 + (k // 2)) * (d - 0.98)
            p = W(u, v, top - 0.42)
            can(B, p[0], p[1], p[2], 0.88, yaw)
    B.build()


def lantern(x, y, z, r=0.6, top=None, energy=0.0, k=0):
    """뿌리에 매단 둥근 등불: 빛나는 공, 놋쇠 모자와 받침, 굵은 끈."""
    B, L = SB("fk_lan"), SB("fk_lang")
    b = brass()
    if top:
        cyl(B, (x, y, z + 0.95 * r), (0, 0, 1), 0.085, top - z - 0.9 * r, P("cord", "#7a5236", 0.95, 0.03), sides=12)
    ball(L, (x, y, z), r * 0.92, r * 0.92, r * 0.88, glow(("#ffdf9a", "#ffd286", "#ffe6ae")[k % 3], 1.25), 34, 20)
    lathe(B, x, y, [(0.04, z + 1.2 * r), (0.2 * r, z + 1.18 * r), (0.34 * r, z + 1.02 * r), (0.66 * r, z + 0.8 * r), (0.7 * r, z + 0.68 * r), (0.5 * r, z + 0.66 * r)], b, 30)
    lathe(B, x, y, [(0.5 * r, z - 0.68 * r), (0.62 * r, z - 0.72 * r), (0.56 * r, z - 0.88 * r), (0.2 * r, z - 1.0 * r), (0.04, z - 1.02 * r)], b, 30)
    B.build(shadows=False)
    L.build(shadows=False)
    if energy:
        S.point((x, y, z - 1.0), "#ffc67c", energy, 0.9).data.use_shadow = False


def cabbage(B, x, y, z, s, rng):
    """둥근 양배추: 속 공 + 겹겹이 감싼 도톰한 잎."""
    ms = [P("cab%d" % i, c, 0.85, 0.12) for i, c in enumerate(("#bcd97a", "#9cc862", "#7fb250"))]
    ball(B, (x, y, z + 0.42 * s), 0.42 * s, 0.42 * s, 0.4 * s, ms[0], 26, 15)
    a0 = rng.uniform(0, 6)
    for n, rr, zz, q, m in ((5, 0.34, 0.36, 0.34, ms[1]), (6, 0.52, 0.24, 0.38, ms[2])):
        for k in range(n):
            a = a0 + TAU * k / n + (0.3 if n == 6 else 0)
            c, sn = math.cos(a), math.sin(a)
            rings = []
            for t in (-1.0, -0.8, -0.4, 0.0, 0.4, 0.8, 1.0):               # 바깥으로 젖혀진 숟가락 모양 잎
                w = math.sqrt(max(0.02, 1 - t * t)) * q * s
                o = rr * s + 0.13 * s * t * t * (1 if t > 0 else -0.6)
                rings.append([(x + c * (o + 0.05 * s * math.sin(b)) - sn * w * math.cos(b), y + sn * (o + 0.05 * s * math.sin(b)) + c * w * math.cos(b), z + zz * s + t * 0.3 * s) for b in (TAU * j / 14 for j in range(14))])
            loft(B, rings, m)


def carrot(B, x, y, z, s, rng):
    """흙 위로 어깨가 나온 당근 + 통통한 잎."""
    ball(B, (x, y, z + 0.02 * s), 0.2 * s, 0.2 * s, 0.24 * s, P("carrot", "#ef8a3c", 0.7, 0.15), 20, 12)
    lf = [P("leaf%d" % i, c, 0.9, 0.06) for i, c in enumerate(("#6fae4c", "#86c25a"))]
    for k in range(5):
        a, l = TAU * k / 5 + rng.uniform(-0.2, 0.2), 0.34 if k else 0.05
        p0 = (x, y, z + 0.2 * s)
        p1 = (x + math.cos(a) * l * s, y + math.sin(a) * l * s, z + (0.85 + 0.1 * (k % 2)) * s)
        capsule(B, p0, p1, 0.06 * s, lf[0], 10)
        ball(B, p1, 0.17 * s, 0.17 * s, 0.24 * s, lf[1], 16, 10)


def garden(x0, x1, y0, y1, rng, rows):
    """나무 틀 텃밭. rows: 뒤에서 앞으로 'c'(양배추) / 'r'(당근) 줄."""
    m, w, d = K.wood("mid"), x1 - x0, y1 - y0
    xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
    rbox("fk_gd_s", (xc, yc, 0.26), (w - 0.3, d - 0.3, 0.56), P("soil", "#7a4a30", 0.98, 0.03), bevel=0.08)
    for s in (-1, 1):
        rbox("fk_gd_f", (xc, yc + s * (d / 2 - 0.1), 0.36), (w + 0.12, 0.24, 0.72), m, bevel=0.07)
        rbox("fk_gd_g", (xc + s * (w / 2 - 0.1), yc, 0.32), (0.24, d - 0.36, 0.64), m, bevel=0.07)
    B = SB("fk_gd")
    for j, t in enumerate(rows):
        y = y0 + d * (j + 0.5) / len(rows)
        n = max(2, int((w - 0.5) / (1.12 if t == "c" else 0.72)))
        for i in range(n):
            x = x0 + 0.25 + (w - 0.5) * (i + 0.5) / n
            if t == "c":
                cabbage(B, x, y, 0.44, 0.86 + 0.08 * ((i + j) % 2), rng)
            else:
                carrot(B, x, y, 0.55, 0.95 + 0.1 * (i % 2), rng)
    B.build()


def bed(x, y, z, yaw=0.0, cols=("#d9694c", "#f3d9a0", "#5f978c", "#eab04e"), k=0):
    """폭신한 침대 (발치가 +y, 가운데 바닥 x,y,z, 폭 2.5, 길이 4.0). yaw 는 90 의 배수."""
    q = int(round(yaw / 90.0)) % 4
    c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[q]

    def W(u, v, w):
        return (x + u * c - v * s, y + u * s + v * c, z + w)

    def box(nm, u, v, w, a, b, h, m, e, seg=5):
        return rbox(nm, W(u, v, w), (a, b, h) if q % 2 == 0 else (b, a, h), m, bevel=e, seg=seg)
    box("fk_bd_f", 0, 0, 0.38, 2.5, 3.9, 0.52, K.wood("mid"), 0.1)
    box("fk_bd_h", 0, -1.98, 0.98, 2.62, 0.32, 1.9, K.wood("light"), 0.15)
    box("fk_bd_e", 0, 1.98, 0.56, 2.62, 0.3, 1.06, K.wood("light"), 0.13)
    box("fk_bd_m", 0, 0, 0.86, 2.28, 3.62, 0.62, P("sheet", "#fff2dc", 0.95, 0.04), 0.24)
    box("fk_bd_p", 0, -1.28, 1.3, 1.66, 0.84, 0.5, P("pillow", "#fffaf0", 0.95, 0.04), 0.23)
    o = W(0, 0, 0)
    box("fk_bd_q", 0, 0.52, 1.1, 2.46, 2.72, 0.62, K.quilt_mat("fk_quilt%d" % k, cols[k:] + cols[:k], 0.78, (o[0] - 0.39, o[1] - 0.39)), 0.27)
    box("fk_bd_r", 0, -0.66, 1.34, 2.58, 0.52, 0.34, P("qfold%d" % k, cols[(k + 1) % 4], 0.95, 0.04), 0.16)


def hut(x, y, z, r, h, yaw=0.0, tone=0, door=True, wins=((-0.62, 0.5),), chimney=False):
    """동그란 흙집: 둥근 지붕까지 한 덩어리, 아치 문, 불 켜진 둥근 창. yaw 0 = +y 를 봄. wins (각도 rad, 높이 비율)."""
    cl, wd, B = clay()[tone % 3], K.wood("mid"), SB("fk_hut")
    prof = [(1.0, -0.05), (1.03, 0.12), (1.0, 0.38), (0.9, 0.62), (0.7, 0.82), (0.42, 0.95), (0.03, 1.0)]
    cv = curve([(r * a, h * b) for a, b in prof])
    lathe(B, x, y, [(a, z + b) for a, b in cv], cl, 52)

    def rad(zz):                                                      # 높이 zz 에서의 반지름
        for (a, b), (c, d) in zip(cv, cv[1:]):
            if b <= zz <= d:
                return a + (c - a) * (zz - b) / max(1e-6, d - b)
        return cv[-1][0]
    ya = math.radians(yaw)

    def at(a, zz, o=0.0):
        q = ya + a
        R = rad(zz) + o
        return (x - math.sin(q) * R, y + math.cos(q) * R, z + zz), (-math.sin(q), math.cos(q), 0.0)
    # 지붕 띠: 짙은 둥근 갓
    if chimney:
        cyl(B, (x + 0.45 * r, y - 0.1 * r, z + 0.7 * h), (0, 0, 1), 0.2 * r, 0.42 * h, clay()[(tone + 1) % 3], sides=22)
        torus(B, (x + 0.45 * r, y - 0.1 * r, z + 1.12 * h), 0.2 * r, 0.08 * r, wd, "z", 28, 10)
    for a, q in wins:
        p, n = at(a, q * h, -0.16)
        R = 0.135 * h
        disc(B, p, n, R, 0.24, glow("#ffd27c", 1.15), 34)
        A.hoop(B, at(a, q * h, 0.05)[0], n, R + 0.03, 0.12, wd, 36, 12)
        u = Vector((0, 0, 1)).cross(Vector(n)).normalized()
        c = Vector(at(a, q * h, 0.11)[0])
        capsule(B, tuple(c - u * R * 0.95), tuple(c + u * R * 0.95), 0.07, wd, 12)
        capsule(B, tuple(c - Vector((0, 0, R * 0.95))), tuple(c + Vector((0, 0, R * 0.95))), 0.085, wd, 12)
    if door:                                                          # 아치 문 (도톰한 판) + 굵은 문틀
        w, hd = 0.36 * r, 0.52 * h
        zs = hd - w
        n = Vector(at(0.0, 0.2 * h)[1])
        u = Vector((0, 0, 1)).cross(n).normalized()
        out = [(-w, -0.12), (-w, zs * 0.5)] + [(-w * math.cos(math.pi * i / 16), zs + w * math.sin(math.pi * i / 16)) for i in range(17)] + [(w, zs * 0.5), (w, -0.12)]
        b0 = Vector((x, y, z)) + n * (r * 0.6)
        front = max(rad(0.12 * h), rad(0.3 * h)) + 0.06
        rings = []
        for q, o in ((1.0, 0.0), (1.0, front - 0.6 * r - 0.05), (0.93, front - 0.6 * r)):
            rings.append([tuple(b0 + u * (px * q) + n * o + Vector((0, 0, pz * (q if pz > 0.1 else 1)))) for px, pz in out])
        loft(B, rings, P("hdoor%d" % tone, ("#4f8a80", "#c9604a", "#6f8f4e")[tone % 3], 0.8, 0.12))
        fr = [b0 + n * (front - 0.6 * r + 0.02) + u * (px * 1.12) + Vector((0, 0, pz * 1.06)) for px, pz in out]
        tube(B, [tuple(p) for p in fr], 0.13, wd, 14, 2)
        ball(B, tuple(b0 + n * (front - 0.6 * r + 0.07) + u * (w * 0.6) + Vector((0, 0, hd * 0.45))), 0.1, 0.1, 0.1, brass(), 16, 10)
    B.build()


def stove(x, y, z=0.0):
    """둥근 흙 화덕 + 커다란 솥과 김. 앞(+y)에 불 자리."""
    cl, dk, iron = clay(), P("soot", "#4a2a1e", 0.95, 0.03), K.iron()
    B = SB("fk_stove")
    lathe(B, x, y, curve([(1.42, z - 0.05), (1.5, z + 0.3), (1.46, z + 1.1), (1.3, z + 1.62), (1.04, z + 1.78), (0.9, z + 1.72)]), P("stove", "#b5623c", 0.92, 0.06), 48)
    torus(B, (x, y, z + 0.16), 1.46, 0.2, cl[2], "z", 48, 14)
    n = 9                                                             # 불구멍 둘레 돌
    ball(B, (x, y + 1.16, z + 0.72), 0.66, 0.42, 0.62, dk, 32, 18)
    for k in range(n):
        a = math.pi * k / (n - 1)
        c = (x + 0.76 * math.cos(a), y + 1.44 - 0.1 * abs(math.cos(a)), z + 0.66 + 0.7 * math.sin(a))
        ball(B, c, 0.2, 0.2, 0.2, cl[(k * 2) % 3], 18, 11)
    rbox("fk_st_h", (x, y + 1.55, z + 0.28), (2.0, 0.6, 0.34), cl[0], bevel=0.13)
    for dx in (-0.3, 0.3):
        capsule(B, (x + dx - 0.18, y + 1.5, z + 0.56), (x + dx + 0.2, y + 1.66, z + 0.58), 0.11, M("wl_bark", "#7d5236", 0.95, spec=0.04), 14)
    lathe(B, x, y, curve([(0.1, z + 1.5), (0.8, z + 1.56), (1.16, z + 1.95), (1.2, z + 2.4), (1.04, z + 2.78)]) + [(1.16, z + 2.86), (1.16, z + 2.98), (1.0, z + 3.0), (0.92, z + 2.86), (0.86, z + 2.72), (0.04, z + 2.72)], iron, 48)
    lathe(B, x, y, [(0.9, z + 2.6), (0.88, z + 2.79), (0.03, z + 2.82)], P("soup", "#f0a94c", 0.55, 0.25), 40)
    for a, c in ((0.4, "#ef8a3c"), (1.9, "#9cc862"), (3.3, "#fbeccb"), (4.9, "#ef8a3c")):
        ball(B, (x + 0.5 * math.cos(a), y + 0.5 * math.sin(a), z + 2.84), 0.18, 0.18, 0.12, P("bit" + c[1:], c, 0.7, 0.1), 16, 10)
    for s in (-1, 1):
        torus(B, (x + s * 1.24, y, z + 2.5), 0.24, 0.08, iron, "y", 28, 10)
    B.build()
    K.fire(x, y + 1.52, z + 0.55, 0.52)
    K.P.steam(x, y, z + 3.05, 0.5, 5, 3.4)
