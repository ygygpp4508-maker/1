# -*- coding: utf-8 -*-
"""13편 "운무곡의 유망주 닌자" 소품 (전부 직접 모델링, 2026-12, 상업용 OK).

2026-12-19 다듬기: 판을 겹쳐 쌓던 부분을 한 덩어리 메시·관(_mesh/_tube)으로 바꾸고, 겹치는 면은 반지름·높이를 띄워
화면 반짝임(z-fighting)을 없앰. 흑무 가면이 두건 속에 묻혀 안 보이던 문제 수정.

kingdom_props 끝에 BUILDERS/SIZES 를 합쳐 proplib 에서 쓴다.
- 바람 매듭(wind_knot): 하늘빛 고리 세 개가 엇갈린 매듭 + 꼬리 (던지는 기술, 오리지널)
- 바람개비(손잡이 / 지붕용 큰 것 / 빙글 도는 것), 은방울, 종이 등불(켜짐/꺼짐)
- 흑무(최종 보스): 먹빛 연기 거인, 하얀 가면 (세로로 그은 붉은 한 줄), 연기 손
- 푸른 학 (각성): 바람으로 된 거대한 학
"""
import math
import random

CYAN = "#8fe4ff"
CYAN2 = "#cff6ff"
DEEP = "#2f8fd8"
INK = "#121016"
INK2 = "#1d1a24"
INK3 = "#2a2632"
MASKC = "#efeae0"
RED = "#d0283a"
PW = ["#e8483a", "#f2c23a", "#3a9ad8", "#5ab85a", "#e86aa0", "#f2f2ea"]


EMBER = "#ff4a5e"
VIOLET = "#7a3aa8"


# ------------------------------------------------------------------ 도우미: 매끈한 면 (관·리본·자유 메시)
def _seg(k, p0, p1, r0, r1, color, rough=0.6, emit=0.0, sides=12):
    from mathutils import Vector
    a, b = Vector(p0), Vector(p1)
    d = b - a
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    return k.cyl(r0, d.length, tuple((a + b) / 2), color, rot=tuple(math.degrees(v) for v in q), r2=r1, sides=sides,
                 rough=rough, emit=emit, bevel=0.0)


def _mesh(k, verts, faces, color, rough=0.5, emit=0.0, smooth=True):
    """자유 메시 하나 (겹치는 판을 여러 개 쌓지 않고 한 덩어리로 만들어 z-fighting 을 없앤다)."""
    import bmesh
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    for f in faces:
        try:
            bm.faces.new([vs[i] for i in f])
        except ValueError:
            pass
    bm.normal_update()
    return k._ob(bm, color, (0, 0, 0), (0, 0, 0), rough, emit, 0.0, smooth)


def _tube(k, pts, radii, color, sides=10, rough=0.5, emit=0.0, flat=1.0):
    """곡선을 따라가는 매끈한 관 (끝이 가늘어지는 바람 줄기, 연기 손가락, 학의 목 등). flat<1 이면 납작한 리본."""
    from mathutils import Vector
    P = [Vector(p) for p in pts]
    n = len(P)
    if isinstance(radii, (int, float)):
        radii = [radii] * n
    T = []
    for i in range(n):
        d = P[min(n - 1, i + 1)] - P[max(0, i - 1)]
        T.append(d.normalized() if d.length > 1e-9 else Vector((0, 0, 1)))
    up = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    N = (up - T[0] * up.dot(T[0])).normalized()
    verts, faces, rings = [], [], []
    for i in range(n):
        if i:
            N = (N - T[i] * N.dot(T[i]))
            N = N.normalized() if N.length > 1e-9 else rings_N
        rings_N = N
        Bv = T[i].cross(N)
        ring = []
        for s in range(sides):
            a = 2 * math.pi * s / sides
            v = P[i] + (N * math.cos(a) * flat + Bv * math.sin(a)) * max(radii[i], 0.004)
            ring.append(len(verts))
            verts.append(tuple(v))
        rings.append(ring)
    for i in range(n - 1):
        for s in range(sides):
            a, b = rings[i][s], rings[i][(s + 1) % sides]
            faces.append((a, b, rings[i + 1][(s + 1) % sides], rings[i + 1][s]))
    for end, rev in ((0, True), (n - 1, False)):
        c = len(verts)
        verts.append(tuple(P[end]))
        r = rings[end]
        for s in range(sides):
            f = (r[s], r[(s + 1) % sides], c)
            faces.append(f[::-1] if rev else f)
    return _mesh(k, verts, faces, color, rough, emit)


def _helix(c, R0, R1, z0, z1, turns, phase, n):
    return [(c[0] + math.cos(phase + 2 * math.pi * turns * t) * (R0 + (R1 - R0) * t),
             c[1] + math.sin(phase + 2 * math.pi * turns * t) * (R0 + (R1 - R0) * t), c[2] + z0 + (z1 - z0) * t)
            for t in (i / (n - 1) for i in range(n))]


def _taper(n, r0, r1, power=1.0):
    return [r0 + (r1 - r0) * (i / (n - 1)) ** power for i in range(n)]


# ------------------------------------------------------------------ 바람 기술
def wind_knot(k, s=1.0, emit=5.0):
    """바람 매듭: 크기가 조금씩 다른 고리 셋이 엇갈린 매듭 + 가운데 빛 + 뒤로 흩날리는 꼬리 셋 (+y 로 날아감).
    고리 반지름을 서로 다르게 해 교차점에서 면이 겹치지 않게 했다."""
    for i, (rot, R) in enumerate((((90, 0, 0), 0.58), ((90, 0, 62), 0.52), ((90, 0, -62), 0.46))):
        k.torus(R * s, 0.065 * s, (0, 0, 0), CYAN2 if i == 0 else CYAN, rot=rot, seg=48, ring=10, emit=emit * 0.45)
    k.sphere(0.2 * s, (0, 0, 0), "#ffffff", emit=emit * 1.6)
    for j in range(3):
        a0 = 2 * math.pi * j / 3
        pts = []
        for t in range(14):
            u = t / 13
            r = 0.32 * s * (1 - 0.8 * u)
            a = a0 + u * 3.2
            pts.append((math.cos(a) * r, -0.25 * s - u * 1.5 * s, math.sin(a) * r))
        _tube(k, pts, _taper(14, 0.075 * s, 0.006 * s), CYAN, sides=8, emit=emit * 0.4)


def wind_slash(k, R=2.2, emit=5.0):
    """바람 베기: 초승달 모양 빛 한 덩어리 (가운데 두껍고 양끝 뾰족, +y 쪽이 볼록). 판을 겹쳐 쌓지 않은 단일 메시."""
    n, verts, faces = 40, [], []
    for i in range(n):
        u = i / (n - 1)
        a = math.radians(-75 + 150 * u)
        w = 0.34 * math.sin(math.pi * u) ** 0.8 + 0.01
        th = 0.05 * math.sin(math.pi * u) + 0.005
        ro, ri = R, R - w
        for rr, z in ((ro, 0.0), (ri + w * 0.5, th), (ri, 0.0), (ri + w * 0.5, -th)):
            verts.append((math.sin(a) * rr, math.cos(a) * rr - R * 0.6, z))
    for i in range(n - 1):
        for s in range(4):
            a, b = i * 4 + s, i * 4 + (s + 1) % 4
            faces.append((a, b, b + 4, a + 4))
    _mesh(k, verts, faces, CYAN2, emit=emit)
    # 안쪽 가는 잔상 두 줄 (본체와 떨어진 반지름)
    for j, (dr, dz) in enumerate(((-0.55, 0.12), (-0.85, -0.12))):
        pts = [(math.sin(math.radians(a)) * (R + dr), math.cos(math.radians(a)) * (R + dr) - R * 0.6, dz)
               for a in range(-50, 51, 5)]
        _tube(k, pts, [0.03 * math.sin(math.pi * i / (len(pts) - 1)) + 0.004 for i in range(len(pts))], CYAN,
              sides=6, emit=emit * 0.7)


def wind_swirl(k, R=5.0, H=9.0, turns=3.0, emit=3.5, n=120):
    """바람이 모여드는 소용돌이 기둥: 매끈한 바람 줄기 세 가닥이 아래 넓게 위로 좁게 감아 오른다."""
    for j in range(3):
        pts = _helix((0, 0, 0), R, R * 0.35, 0.0, H, turns, 2 * math.pi * j / 3, n)
        rad = [0.05 + 0.14 * math.sin(math.pi * i / (n - 1)) ** 0.7 for i in range(n)]
        _tube(k, pts, rad, CYAN if j else CYAN2, sides=8, emit=emit * 0.6, flat=0.45)
    rnd = random.Random(12)
    for _ in range(14):                                   # 짧은 바람 조각
        t = rnd.uniform(0.05, 0.95)
        ph = rnd.uniform(0, 2 * math.pi)
        r = R * (1 - 0.65 * t) * rnd.uniform(1.12, 1.3)
        pts = _helix((0, 0, 0), r, r, t * H, t * H + 0.25, 0.09, ph, 8)
        _tube(k, pts, _taper(8, 0.05, 0.01), "#ffffff", sides=6, emit=emit * 1.2)


def wind_stream(k, L=20.0, emit=3.0):
    """바람 줄기: +y 로 뻗는 물결 관 세 가닥 (마을의 바람이 한결에게 모여듦)."""
    for j in range(3):
        pts = []
        for i in range(60):
            t = i / 59
            pts.append((math.sin(t * 9 + j * 2.1) * 0.35 + (j - 1) * 0.25, t * L, math.cos(t * 7 + j * 1.3) * 0.35))
        _tube(k, pts, _taper(60, 0.04, 0.11, 0.6), CYAN if j else CYAN2, sides=8, emit=emit * 0.6)


def aura(k, R=1.8, emit=4.0):
    """각성 기운: 발밑에서 나선으로 감아 올라가는 바람 줄기 둘 + 발밑 고리 + 반짝임."""
    k.torus(R, 0.055, (0, 0, 0.15), CYAN2, rot=(0, 0, 0), seg=56, ring=8, emit=emit * 0.55)
    for j in range(2):
        pts = _helix((0, 0, 0), R * 0.95, R * 0.55, 0.3, 5.0, 1.6, math.pi * j, 70)
        _tube(k, pts, [0.07 * (1 - i / 80) for i in range(70)], CYAN if j else CYAN2, sides=8, emit=emit * 0.55, flat=0.5)
    rnd = random.Random(3)
    for _ in range(22):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.8, R * 1.1)
        k.sphere(rnd.uniform(0.04, 0.08), (math.cos(a) * r, math.sin(a) * r, rnd.uniform(0.3, 5.2)), "#ffffff",
                 emit=emit * 2)


def eye_glow(k, emit=12.0):
    """눈빛 (얼굴 앞, 두 눈 위치에 작은 푸른 빛). 머리 크기 1.2 기준, 앞 -y."""
    for x in (-0.22, 0.22):
        k.sphere(0.07, (x, 0, 0), "#eaffff", emit=emit)
        _tube(k, [(x * 1.02, 0.01, 0.0), (x * 1.35, 0.01, 0.03), (x * 1.75, 0.01, 0.08)], [0.03, 0.02, 0.004],
              CYAN, sides=6, emit=emit * 0.6)


# ------------------------------------------------------------------ 바람개비
def _shade(c, sh):
    return "#%02x%02x%02x" % tuple(min(255, int(int(c[1 + 2 * m:3 + 2 * m], 16) * sh)) for m in range(3))


def _pin_blades(k, r, colors, center, plane="xy", emit=0.0, curl=0.18):
    """접힌 종이 바람개비 날개 넷. 날개마다 밝은 면 + 어두운 면 두 삼각형이 모서리를 공유(겹침 없음),
    날개 사이엔 틈이 있어 서로 겹치지 않는다. plane xy: 축 z / yz: 축 x."""
    cx, cy, cz = center

    def P(u, v, w):
        return (cx + u, cy + v, cz + w) if plane == "xy" else (cx + w, cy + u, cz + v)
    for i in range(4):
        a = math.radians(90 * i + 20)
        b = a + math.radians(68)
        m = a + math.radians(30)
        c = colors[i % len(colors)]
        p0 = P(0, 0, 0)
        p1 = P(math.cos(a) * r, math.sin(a) * r, 0.0)
        pm = P(math.cos(m) * r * 0.62, math.sin(m) * r * 0.62, r * curl)
        p2 = P(math.cos(b) * r * 0.5, math.sin(b) * r * 0.5, r * curl * 0.4)
        _mesh(k, [p0, p1, pm], [(0, 1, 2)], c, rough=0.7, emit=emit, smooth=False)
        _mesh(k, [p0, pm, p2], [(0, 1, 2)], _shade(c, 0.72), rough=0.7, emit=emit * 0.7, smooth=False)


def pinwheel(k, colors=None, r=0.42):
    """아이들이 드는 바람개비 (+y 가 손에서 먼 쪽, 손잡이 끝 y -0.6)."""
    _seg(k, (0, -0.6, 0), (0, 1.0, 0), 0.03, 0.026, "#c8a46a", rough=0.7)
    _seg(k, (0, 1.05, -0.04), (0, 1.05, 0.1), 0.015, 0.015, "#8a6a3a")              # 핀
    _seg(k, (0, 1.0, 0.0), (0, 1.05, -0.04), 0.026, 0.02, "#c8a46a", rough=0.7)
    _pin_blades(k, r, colors or PW[:4], (0, 1.05, 0.03))
    k.sphere(0.04, (0, 1.05, 0.11), "#f2f2ea")


def pinwheel_big(k, r=2.4, colors=None, emit=0.0):
    """지붕·탑의 큰 바람개비 (축이 x: 경사 회전으로 돈다). 가운데 원점."""
    cols = colors or ["#e8483a", "#f2e6c8", "#3a7ac8", "#f2c23a"]
    _pin_blades(k, r, cols, (0.0, 0, 0), plane="yz", emit=emit)
    k.cyl(r * 0.07, 0.3, (-0.1, 0, 0), "#8a5a2a", rot=(0, 90, 0), sides=16)
    k.sphere(r * 0.06, (r * 0.18 + 0.02, 0, 0), "#f2e6c8", emit=emit)


def pinwheel_glow(k):
    """각성 때 빛나는 아이 바람개비 (날개 자체가 빛나고, 가운데 작은 빛)."""
    _seg(k, (0, -0.6, 0), (0, 1.0, 0), 0.03, 0.026, "#c8a46a", rough=0.7)
    _pin_blades(k, 0.42, [_shade(c, 1.15) for c in PW[:4]], (0, 1.05, 0.03), emit=1.8)
    k.sphere(0.055, (0, 1.05, 0.1), CYAN2, emit=5.0)


# ------------------------------------------------------------------ 은방울, 등불
def silver_bell(k, emit=0.0):
    """상급 닌자의 증표: 은방울. 손에 들면 -y 쪽이 끈, +y 쪽에 방울.
    끈 고리 -> 끈 -> 금속 고리 -> 둥근 방울 (가운데 띠, 끝에 갈라진 틈과 두 구멍)."""
    body = "#e2e8f0" if not emit else CYAN2
    k.torus(0.2, 0.025, (0, -0.15, 0), "#3a6ab8", rot=(0, 0, 0), seg=28, ring=8)
    _tube(k, [(0, 0.05, 0), (0, 0.2, 0.01), (0, 0.36, 0)], 0.025, "#3a6ab8", sides=8)
    k.torus(0.05, 0.016, (0, 0.41, 0), "#c8ccd4", rot=(0, 90, 0), seg=16, ring=8, rough=0.25)
    c = (0, 0.68, 0)
    k.sphere(0.24, c, body, rough=0.18, emit=emit)
    k.torus(0.242, 0.016, c, "#b8c0cc" if not emit else "#ffffff", rot=(90, 0, 0), seg=40, ring=8, rough=0.2,
            emit=emit)                                                     # 가운데 띠 (구면보다 바깥)
    # 끝(+y) 쪽 갈라진 틈: 구면에 살짝 박힌 납작한 검은 타원 + 양끝 구멍
    k.sphere(0.15, (0, c[1] + 0.205, 0), "#23262e", scale=(1.0, 0.28, 0.16), rough=0.6)
    for sx in (-1, 1):
        k.sphere(0.045, (sx * 0.14, c[1] + 0.19, 0), "#23262e", scale=(1, 0.55, 1), rough=0.6)


def silver_bell_glow(k):
    silver_bell(k, emit=3.0)
    k.torus(0.36, 0.02, (0, 0.68, 0), "#ffffff", rot=(90, 0, 0), seg=40, ring=6, emit=5.0)
    k.torus(0.44, 0.012, (0, 0.68, 0), CYAN, rot=(90, 0, 0), seg=40, ring=6, emit=4.0)


def paper_lantern(k, lit=True, color="#d8402e"):
    """둥근 종이 등불 (위아래 검은 테, 가로 살, 아래 술). 살은 종이면 바깥으로 확실히 띄웠다."""
    body = color if not lit else "#ffb070"
    sz = 0.82
    k.sphere(0.6, (0, 0, 0), body, scale=(1, 1, sz), rough=0.8, emit=3.0 if lit else 0.0)
    for z in (-0.36, -0.24, -0.12, 0.0, 0.12, 0.24, 0.36):
        rr = math.sqrt(max(0.0, 1 - (z / (0.6 * sz)) ** 2)) * 0.6
        k.torus(rr + 0.008, 0.011, (0, 0, z), "#7a3a1a" if lit else "#3a1e16", seg=40, ring=6)
    k.cyl(0.28, 0.12, (0, 0, 0.5), "#1a1414", sides=24)
    k.cyl(0.28, 0.12, (0, 0, -0.5), "#1a1414", sides=24)
    k.torus(0.28, 0.02, (0, 0, 0.56), "#2a2220", seg=24, ring=6)
    _seg(k, (0, 0, 0.56), (0, 0, 1.0), 0.02, 0.02, "#1a1414")
    k.torus(0.06, 0.014, (0, 0, 1.05), "#1a1414", rot=(90, 0, 0), seg=16, ring=6)
    _seg(k, (0, 0, -0.56), (0, 0, -0.66), 0.03, 0.03, "#1a1414")
    _seg(k, (0, 0, -0.66), (0, 0, -0.9), 0.05, 0.09, color if lit else "#8a2a22", rough=0.9, sides=12)   # 술


# ------------------------------------------------------------------ 흑무 (최종 보스)
def _smoke(k, rnd, cx, cy, cz, R, n, cols=(INK, INK2, INK3), emit=0.0):
    for _ in range(n):
        a, b = rnd.uniform(0, 2 * math.pi), rnd.uniform(-1, 1)
        d = rnd.uniform(0.2, 1.0) * R
        k.sphere(rnd.uniform(0.35, 0.75) * R, (cx + math.cos(a) * d * math.sqrt(1 - b * b),
                                               cy + math.sin(a) * d * math.sqrt(1 - b * b), cz + b * d * 0.6),
                 rnd.choice(cols), rough=1.0, emit=emit)


_RIM = {}


def _rim(k, ob, base, rim=VIOLET, strength=0.3, rough=0.95):
    """어두운 밤에도 실루엣이 읽히게: 가장자리(비스듬히 보이는 면)만 옅은 보라빛으로 빛나는 재질로 바꾼다."""
    import bpy
    key = (base, rim, strength, rough)
    if key not in _RIM:
        m = bpy.data.materials.new("nj_rim_%s" % base.strip("#"))
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        hx = lambda c: tuple(((int(c[1 + 2 * i:3 + 2 * i], 16) / 255) ** 2.2) for i in range(3)) + (1.0,)
        b.inputs["Base Color"].default_value = hx(base)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Emission Color"].default_value = hx(rim)
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.35
        pw = nt.nodes.new("ShaderNodeMath")
        pw.operation = "POWER"
        pw.inputs[1].default_value = 2.0
        mu = nt.nodes.new("ShaderNodeMath")
        mu.operation = "MULTIPLY"
        mu.inputs[1].default_value = strength * 2.0
        nt.links.new(lw.outputs["Facing"], pw.inputs[0])
        nt.links.new(pw.outputs[0], mu.inputs[0])
        nt.links.new(mu.outputs[0], b.inputs["Emission Strength"])
        _RIM[key] = m
    ob.data.materials.clear()
    ob.data.materials.append(_RIM[key])
    return ob


def _claw(k, base, d, side, spread, L=1.2, r0=0.16, col=INK, fingers=4, rim=0.0):
    """연기 손: 손등 + 마디가 굽은 갈고리 손가락 (관) + 엄지. d: 팔 방향, side: 손가락이 벌어지는 방향."""
    from mathutils import Vector
    d, side = Vector(d).normalized(), Vector(side).normalized()
    up = d.cross(side).normalized()
    b = Vector(base)
    obs = [k.sphere(r0 * 2.6, tuple(b + d * 0.15), INK2, scale=(1, 1, 0.8), rough=0.95)]
    for f in range(fingers):
        u = (f - (fingers - 1) / 2) / max(1, (fingers - 1) / 2)
        root = b + d * 0.35 + side * u * spread * 0.45
        dirf = (d + side * u * 0.35).normalized()
        pts = []
        for t in range(9):
            s = t / 8
            curl = math.sin(s * math.pi * 0.5) ** 2 * 0.55
            pts.append(tuple(root + dirf * L * s * (1 - 0.15 * s) - up * curl * L * 0.6))
        obs.append(_tube(k, pts, _taper(9, r0, r0 * 0.18, 1.3), col, sides=10, rough=0.85))
    th = b + d * 0.15 - side * spread * 0.55
    pts = [tuple(th + (-side * 0.6 + d * 0.5).normalized() * L * 0.55 * s - up * 0.2 * L * s * s) for s in
           (i / 6 for i in range(7))]
    obs.append(_tube(k, pts, _taper(7, r0 * 1.05, r0 * 0.2, 1.3), col, sides=10, rough=0.85))
    if rim:
        for ob in obs:
            _rim(k, ob, col, strength=rim)
    return obs


# ---- 흑무 v2 (2026-12-19 새 디자인): 옻칠 갑옷 무장 + 찢어진 망토 + 뿔 투구·은빛 면갑 + 부서진 바람개비 고리
LAQ = "#141018"          # 먹 옻칠 (광택)
LAQ2 = "#1e1824"
LAQ3 = "#2a2232"
GOLD = "#c8a050"         # 금박
GOLD2 = "#e6c878"
FACE = "#b9b6c4"         # 은빛 면갑
FACE2 = "#8e8a9c"
EYE = "#d49bff"          # 보라 눈빛
SCARF = "#2a1830"        # 먹보라 목도리


def _xf(p, rot, c, order="XYZ"):
    """로컬 점 p 를 오일러 회전(도) 후 c 로 옮긴다."""
    from mathutils import Euler, Vector
    v = Vector(p)
    v.rotate(Euler(tuple(math.radians(a) for a in rot), order))
    return tuple(v + Vector(c))


def _shell(k, c, r, u0, u1, v0, v1, thick, color, rot=(0, 0, 0), nu=20, nv=10, rough=0.35, emit=0.0, rim=0.0):
    """두께가 있는 타원체 껍질 조각 (어깨 판·투구·면갑·갑옷 판). u: 방위각(도, 90 = 앞 +y), v: 높이각(도).
    겉면·속면·테두리가 한 메시라 면이 겹치지 않는다."""
    full = abs((u1 - u0) - 360) < 1e-6
    verts, faces = [], []
    cols = nu if full else nu + 1
    for layer, sc in ((0, 1.0), (1, None)):
        for j in range(nv + 1):
            v = math.radians(v0 + (v1 - v0) * j / nv)
            for i in range(cols):
                u = math.radians(u0 + (u1 - u0) * i / nu)
                d = (r[0] * math.cos(v) * math.cos(u), r[1] * math.cos(v) * math.sin(u), r[2] * math.sin(v))
                if layer:
                    n = (d[0] / r[0] ** 2, d[1] / r[1] ** 2, d[2] / r[2] ** 2)
                    ln = math.sqrt(sum(x * x for x in n)) or 1.0
                    d = tuple(d[m] - n[m] / ln * thick for m in range(3))
                verts.append(_xf(d, rot, c))
    L = (nv + 1) * cols

    def idx(layer, j, i):
        return layer * L + j * cols + (i % cols)
    for j in range(nv):
        for i in range(nu if full else nu):
            a, b, cc, d = idx(0, j, i), idx(0, j, i + 1), idx(0, j + 1, i + 1), idx(0, j + 1, i)
            faces.append((a, b, cc, d))
            faces.append((idx(1, j, i), idx(1, j + 1, i), idx(1, j + 1, i + 1), idx(1, j, i + 1)))
    for i in range(nu):                                                  # 위·아래 테두리
        faces.append((idx(0, 0, i + 1), idx(0, 0, i), idx(1, 0, i), idx(1, 0, i + 1)))
        faces.append((idx(0, nv, i), idx(0, nv, i + 1), idx(1, nv, i + 1), idx(1, nv, i)))
    if not full:                                                         # 옆 테두리
        for j in range(nv):
            faces.append((idx(0, j, 0), idx(0, j + 1, 0), idx(1, j + 1, 0), idx(1, j, 0)))
            faces.append((idx(0, j + 1, nu), idx(0, j, nu), idx(1, j, nu), idx(1, j + 1, nu)))
    ob = _mesh(k, verts, faces, color, rough=rough, emit=emit)
    if rim:
        _rim(k, ob, color, strength=rim, rough=rough)
    return ob


def _ell(c, r, u, v, lift=0.0, rot=(0, 0, 0)):
    """타원체 표면 점 (+ 바깥으로 lift)."""
    u, v = math.radians(u), math.radians(v)
    d = (r[0] * math.cos(v) * math.cos(u), r[1] * math.cos(v) * math.sin(u), r[2] * math.sin(v))
    n = (d[0] / r[0] ** 2, d[1] / r[1] ** 2, d[2] / r[2] ** 2)
    ln = math.sqrt(sum(x * x for x in n)) or 1.0
    d = tuple(d[m] + n[m] / ln * lift for m in range(3))
    return _xf(d, rot, c)


def _trim(k, c, r, u0, u1, v, lift, rad=0.035, rot=(0, 0, 0), n=24, color=GOLD, emit=0.4):
    """껍질 가장자리를 따라 도는 금박 테 (표면에서 lift 만큼 띄움)."""
    pts = [_ell(c, r, u0 + (u1 - u0) * i / (n - 1), v, lift, rot) for i in range(n)]
    return _tube(k, pts, rad, color, sides=8, rough=0.3, emit=emit)


def _band(k, z0, z1, r0, r1, u0, u1, thick, color, n=10, rough=0.35, rim=0.0, cy=0.0):
    """원뿔대 띠 조각 (허리 갑옷 판). z0 위, z1 아래, r 은 반지름."""
    verts, faces = [], []
    for layer in (0, 1):
        for z, r in ((z0, r0), (z1, r1)):
            rr = r - thick * layer
            for i in range(n + 1):
                u = math.radians(u0 + (u1 - u0) * i / n)
                verts.append((math.cos(u) * rr, cy + math.sin(u) * rr, z))
    W = n + 1

    def idx(layer, row, i):
        return layer * 2 * W + row * W + i
    for i in range(n):
        faces.append((idx(0, 0, i), idx(0, 1, i), idx(0, 1, i + 1), idx(0, 0, i + 1)))
        faces.append((idx(1, 0, i + 1), idx(1, 1, i + 1), idx(1, 1, i), idx(1, 0, i)))
        faces.append((idx(0, 0, i + 1), idx(1, 0, i + 1), idx(1, 0, i), idx(0, 0, i)))
        faces.append((idx(0, 1, i), idx(1, 1, i), idx(1, 1, i + 1), idx(0, 1, i + 1)))
    for i in (0, n):
        f = (idx(0, 0, i), idx(1, 0, i), idx(1, 1, i), idx(0, 1, i))
        faces.append(f if i else f[::-1])
    ob = _mesh(k, verts, faces, color, rough=rough)
    if rim:
        _rim(k, ob, color, strength=rim, rough=rough)
    return ob


def _sheet(k, P, nu, nv, thick, color, rough=0.9, rim=0.0):
    """두께 있는 천 (망토): P(u, v) -> 점 (u, v 0..1). 겉·속 두 면 + 가장자리가 한 메시."""
    from mathutils import Vector
    G = [[Vector(P(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    verts, faces = [], []
    for layer, s in ((0, 0.5), (1, -0.5)):
        for i in range(nu + 1):
            for j in range(nv + 1):
                du = G[min(nu, i + 1)][j] - G[max(0, i - 1)][j]
                dv = G[i][min(nv, j + 1)] - G[i][max(0, j - 1)]
                n = du.cross(dv)
                n = n.normalized() if n.length > 1e-9 else Vector((0, 0, 1))
                verts.append(tuple(G[i][j] + n * thick * s))
    W = nv + 1
    L = (nu + 1) * W

    def idx(layer, i, j):
        return layer * L + i * W + j
    for i in range(nu):
        for j in range(nv):
            faces.append((idx(0, i, j), idx(0, i + 1, j), idx(0, i + 1, j + 1), idx(0, i, j + 1)))
            faces.append((idx(1, i, j + 1), idx(1, i + 1, j + 1), idx(1, i + 1, j), idx(1, i, j)))
    for i in range(nu):
        for j in (0, nv):
            faces.append((idx(0, i, j), idx(1, i, j), idx(1, i + 1, j), idx(0, i + 1, j)))
    for j in range(nv):
        for i in (0, nu):
            faces.append((idx(0, i, j), idx(0, i, j + 1), idx(1, i, j + 1), idx(1, i, j)))
    ob = _mesh(k, verts, faces, color, rough=rough)
    if rim:
        _rim(k, ob, color, strength=rim, rough=rough)
    return ob


def _plate(k, pts2, c, normal_rot, thick, color, emit=0.0, rough=0.35, order="XYZ"):
    """평평한 다각형 판 (두께 있음): pts2 는 로컬 xz 좌표, y 가 두께 방향. 회전 후 c 로 이동."""
    n = len(pts2)
    verts = [_xf((x, thick / 2, z), normal_rot, c, order) for x, z in pts2] + \
            [_xf((x, -thick / 2, z), normal_rot, c, order) for x, z in pts2]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, n + i, n + j, j))
    return _mesh(k, verts, faces, color, rough=rough, emit=emit, smooth=False)


def _horn(k, base, out, rim):
    """갈라진 뿔: 옆으로 휘어 올라가다 위에서 두 갈래로 갈라짐, 끝은 금박."""
    sx = out
    b = base
    main = [(b[0] + sx * 0.0, b[1], b[2]), (b[0] + sx * 0.32, b[1] - 0.05, b[2] + 0.15),
            (b[0] + sx * 0.55, b[1] - 0.1, b[2] + 0.42), (b[0] + sx * 0.66, b[1] - 0.12, b[2] + 0.72)]
    obs = [_tube(k, main, [0.16, 0.13, 0.1, 0.08], LAQ, sides=12, rough=0.3)]
    tip = main[-1]
    for dx, dz, L in ((0.26, 0.42, 1.0), (-0.1, 0.55, 0.8)):
        pts = [tip, (tip[0] + sx * dx * 0.5, tip[1] - 0.04, tip[2] + dz * 0.5),
               (tip[0] + sx * dx, tip[1] - 0.08, tip[2] + dz)]
        obs.append(_tube(k, pts, [0.08, 0.055, 0.012], LAQ, sides=10, rough=0.3))
        k.sphere(0.035, (tip[0] + sx * dx * 0.92, tip[1] - 0.075, tip[2] + dz * 0.92), GOLD2, emit=0.6)
    for o in obs:
        _rim(k, o, LAQ, strength=rim, rough=0.3)
    # 뿔 뿌리 금박 고리
    k.torus(0.19, 0.035, (b[0] + sx * 0.08, b[1], b[2] + 0.04), GOLD, rot=(0, sx * 60, 0), seg=24, ring=8,
            rough=0.3, emit=0.4)


def _gauntlet(k, elbow, hand, d, side, rim, open_palm=False):
    """먹물 갈고리 장갑: 팔뚝 덮개(금박 테) + 손등 판 + 길고 굽은 검은 발톱 넷(끝 보라) + 엄지."""
    from mathutils import Vector
    d, side = Vector(d).normalized(), Vector(side).normalized()
    up = d.cross(side).normalized()
    e, h = Vector(elbow), Vector(hand)
    _rim(k, _seg(k, tuple(e + d * 0.1), tuple(h - d * 0.1), 0.42, 0.5, LAQ2, rough=0.35, sides=16), LAQ2,
         strength=rim, rough=0.35)
    for t, rr in ((0.18, 0.455), (0.92, 0.525)):
        p = e + (h - e) * t
        k.torus(rr, 0.035, tuple(p), GOLD, rot=tuple(math.degrees(a) for a in
                                                   Vector((0, 0, 1)).rotation_difference(d).to_euler()),
                seg=32, ring=8, rough=0.3, emit=0.4)
    k.sphere(0.42, tuple(h + d * 0.15), LAQ, scale=(1, 1, 0.75), rough=0.3)
    for f in range(4):
        u = (f - 1.5) / 1.5
        root = h + d * 0.45 + side * u * 0.3
        dirf = (d + side * u * 0.25).normalized()
        pts = []
        for t in range(9):
            s = t / 8
            curl = math.sin(s * math.pi * 0.5) ** 2 * (0.25 if open_palm else 0.6)
            pts.append(tuple(root + dirf * 1.25 * s - up * curl * 0.9))
        _rim(k, _tube(k, pts, _taper(9, 0.11, 0.02, 1.2), "#0a080c", sides=10, rough=0.2), "#0a080c",
             strength=rim, rough=0.2)
        k.sphere(0.035, pts[-1], EYE, emit=5.0)
        k.torus(0.115, 0.025, pts[2], GOLD, rot=tuple(math.degrees(a) for a in
                                                     Vector((0, 0, 1)).rotation_difference(dirf).to_euler()),
                seg=16, ring=6, rough=0.3, emit=0.3)
    th = h + d * 0.2 - side * 0.38
    pts = [tuple(th + (-side * 0.6 + d * 0.6).normalized() * 0.7 * s - up * 0.2 * s * s) for s in
           (i / 6 for i in range(7))]
    _tube(k, pts, _taper(7, 0.11, 0.02, 1.2), "#0a080c", sides=10, rough=0.2)


def _broken_pinwheel_ring(k, c, R, rim, broken=False):
    """등 뒤에 떠 있는 부서진 먹빛 바람개비 고리: 이 빠진 고리 + 안쪽으로 뒤틀린 날개 셋 + 부러진 날개 하나."""
    gap0, gap1 = 300, 335                                               # 고리가 끊어진 곳 (도)
    pts = [(c[0] + math.cos(math.radians(a)) * R, c[1], c[2] + math.sin(math.radians(a)) * R)
           for a in range(int(gap1), int(gap0 + 360) + 1, 6)]
    _rim(k, _tube(k, pts, 0.16, LAQ, sides=12, rough=0.3), LAQ, strength=rim, rough=0.3)
    pts2 = [(c[0] + math.cos(math.radians(a)) * (R - 0.32), c[1] + 0.02, c[2] + math.sin(math.radians(a)) * (R - 0.32))
            for a in range(int(gap1) + 4, int(gap0 + 360) - 3, 6)]
    _tube(k, pts2, 0.05, "#9a3ad0", sides=8, emit=2.2)                    # 안쪽 보라 빛 선 (반지름이 달라 안 겹침)
    for a in (gap0, gap1):                                              # 끊어진 끝의 들쭉날쭉한 조각
        ar = math.radians(a)
        k.sphere(0.22, (c[0] + math.cos(ar) * R, c[1], c[2] + math.sin(ar) * R), LAQ2, scale=(1, 0.8, 0.7),
                 rough=0.4)
    for b in range(4):                                                  # 날개 (바깥 고리에서 안으로, 비틀림)
        a = 45 + 90 * b
        if broken and b == 2:
            continue
        ar = math.radians(a)
        L = 1.6 if b != 3 else 0.8                                       # 하나는 부러짐
        root = (c[0] + math.cos(ar) * (R - 0.1), c[1] - 0.05, c[2] + math.sin(ar) * (R - 0.1))
        tri = [(0.0, 0.0), (-0.55, -L), (0.25, -L * 0.75)] if b != 3 else [(0.0, 0.0), (-0.5, -L), (-0.05, -L * 1.1),
                                                                        (0.3, -L * 0.7)]
        _rim(k, _plate(k, tri, root, (0, 90 - a, 28), 0.08, LAQ2 if b % 2 else LAQ3, rough=0.35, order="ZYX"), LAQ2,
             strength=rim, rough=0.35)                                   # 길이 축으로 28도 비튼 날개
        tip = _xf((-0.55 * 0.5, 0.06, -L * 0.85), (0, 90 - a, 28), root, "ZYX")
        k.sphere(0.05, tip, "#9a3ad0", emit=3.0)
    # 고리 둘레 떠다니는 보라 불씨
    rnd = random.Random(7)
    for _ in range(10):
        a = rnd.uniform(0, 2 * math.pi)
        r = R + rnd.uniform(0.3, 0.8)
        k.sphere(rnd.uniform(0.04, 0.08), (c[0] + math.cos(a) * r, c[1] + rnd.uniform(-0.3, 0.3),
                                           c[2] + math.sin(a) * r), EYE, emit=4.0)


def heukmu(k, pose="idle"):
    """흑무 v2 (2026-12-19 새 디자인, 오리지널): 키 약 11.6, 정면 +y, 원점은 발밑 연기 아래.
    먹으로 옻칠한 층층 갑옷 (금박 테·금박 바람무늬, 허리 비늘 띠, 세 겹 어깨 판), 찢어진 긴 먹빛 망토와
    먹보라 목도리가 끝에서 연기로 흩어짐. 얼굴은 갈라진 뿔 달린 투구 + 은빛 면갑, 보라로 빛나는 눈.
    등 뒤에 마을 바람개비가 뒤틀린 '부서진 바람개비 고리', 손은 먹물 갈고리 장갑.
    어두운 밤에도 읽히게 검은 면 가장자리에 옅은 보라 테두리 빛, 면갑은 밝은 은색. 앞(+y) 연기는 허리 아래만.
    pose: idle (팔 벌림) / absorb (두 손바닥 앞으로) / strike (오른팔 위로) / broken (면갑 깨짐, 갑옷이 흩어짐)"""
    rnd = random.Random(131)
    broken = pose == "broken"
    RIM = 0.3
    # ---- 아랫단: 연기 (발 없이 떠 있음)
    _smoke(k, rnd, 0, -0.3, 1.2, 1.9, 18, cols=(INK, INK2, INK3, "#34303c"))
    # ---- 허리 아래 갑옷 자락: 세 겹 판 (겹마다 반지름 0.12 이상 차이, 판 사이 틈)
    for tier, (z0, z1, r0, r1) in enumerate(((5.9, 4.5, 1.32, 1.62), (5.0, 3.5, 1.5, 1.86), (4.0, 2.6, 1.72, 2.08))):
        npan = 9
        for p in range(npan):
            u0 = -90 + 360 * p / npan + 3 + tier * 20
            u1 = u0 + 360 / npan - 6
            if broken and rnd.random() < 0.35:
                continue
            _band(k, z0, z1, r0, r1, u0, u1, 0.08, LAQ2 if (p + tier) % 2 else LAQ, n=6, rim=RIM)
            mid = math.radians((u0 + u1) / 2)
            pts = [(math.cos(math.radians(u0 + (u1 - u0) * t / 8)) * (r1 + 0.05),
                    math.sin(math.radians(u0 + (u1 - u0) * t / 8)) * (r1 + 0.05), z1 + 0.06) for t in range(9)]
            _tube(k, pts, 0.03, GOLD, sides=6, rough=0.3, emit=0.4)       # 판 아래 금박 테
            if tier == 0:                                                  # 첫 겹엔 금박 바람 점
                rr = r0 + (r1 - r0) * 0.5 + 0.06
                k.sphere(0.06, (math.cos(mid) * rr, math.sin(mid) * rr, (z0 + z1) / 2), GOLD2, scale=(1, 1, 1),
                         emit=0.5)
    # ---- 몸통 (단단한 심) + 가슴 갑옷 판
    k.cyl(1.25, 3.6, (0, 0, 4.9), INK, r2=1.2, sides=28, rough=1.0)
    tc, tr = (0, 0.0, 7.2), (1.32, 1.0, 1.35)
    k.sphere(1.0, tc, LAQ, scale=tr, rough=0.35)
    _shell(k, tc, (tr[0] + 0.07, tr[1] + 0.07, tr[2] + 0.07), 25, 155, -20, 48, 0.07, LAQ2, nu=24, nv=10, rim=RIM)
    _trim(k, tc, (tr[0] + 0.07, tr[1] + 0.07, tr[2] + 0.07), 25, 155, 48, 0.02, rad=0.04)
    _trim(k, tc, (tr[0] + 0.07, tr[1] + 0.07, tr[2] + 0.07), 25, 155, -20, 0.02, rad=0.04)
    # 가슴 금박 바람무늬 (소용돌이 세 갈래, 판 위로 띄움)
    gr = (tr[0] + 0.07, tr[1] + 0.07, tr[2] + 0.07)
    for j in range(3):
        pts = []
        for t in range(14):
            s = t / 13
            a = math.radians(120 * j) + s * 2.6
            rr = 22 * s
            pts.append(_ell(tc, gr, 90 + math.cos(a) * rr * 1.3, 14 + math.sin(a) * rr, 0.035))
        _tube(k, pts, _taper(14, 0.02, 0.045), GOLD2, sides=8, rough=0.3, emit=0.6)
    k.sphere(0.13, _ell(tc, gr, 90, 14, 0.06), "#b65cff", emit=5.0)                 # 가슴 보라 보석
    k.torus(0.17, 0.03, _ell(tc, gr, 90, 14, 0.06), GOLD, rot=(90, 0, 0), seg=20, ring=6, emit=0.5)
    # 배 갑옷 띠 셋 (아래로 갈수록 반지름 작게 겹침)
    for b, (z0, z1, r0, r1) in enumerate(((6.15, 5.85, 1.38, 1.36), (5.95, 5.6, 1.4, 1.38))):
        _band(k, z0, z1, r0 + 0.02 * b, r1 + 0.02 * b, 20, 160, 0.06, LAQ2, n=14, rim=RIM)
    # 허리 비늘 띠: 띠 + 두 줄 비늘 (띠 면에서 띄워 엇갈림)
    _band(k, 6.0, 5.55, 1.42, 1.44, 0, 360, 0.1, SCARF, n=48, rim=RIM)
    for row, z in enumerate((5.9, 5.68)):
        for i in range(26):
            a = math.radians(360 * i / 26 + row * 7)
            rr = 1.47
            ob = k.sphere(0.13, (math.cos(a) * rr, math.sin(a) * rr, z), GOLD if (i + row) % 3 == 0 else LAQ3,
                          scale=(1.0, 0.35, 0.8), rough=0.3, emit=0.3 if (i + row) % 3 == 0 else 0.0)
            ob.rotation_euler = (0, 0, a - math.pi / 2)
    # ---- 어깨: 세 겹 판 (위 판이 가장 작고 바깥, 겹마다 띄움) + 금박 테
    for sx in (-1, 1):
        if broken and sx > 0:
            sc_c = (sx * 2.2, -0.4, 8.0)
        else:
            sc_c = (sx * 1.75, -0.1, 8.15)
        for lay, (rx, rz, v0, lift) in enumerate(((0.95, 0.7, -35, 0.0), (1.08, 0.78, -45, 0.14), (1.2, 0.85, -55, 0.28))):
            rr = (rx, 0.9 + 0.1 * lay, rz)
            cc = (sc_c[0] + sx * lift * 0.4, sc_c[1], sc_c[2] - lift * 0.9)
            rot = (0, sx * -18, 0)
            uu = (-70, 70) if sx > 0 else (110, 250)
            _shell(k, cc, rr, uu[0], uu[1], v0, 80 - lay * 25, 0.07, LAQ2 if lay % 2 else LAQ, rot=rot, nu=18, nv=8,
                   rim=RIM)
            _trim(k, cc, rr, uu[0], uu[1], v0, 0.015, rad=0.035, rot=rot, n=20)
        k.sphere(0.62, (sx * 1.6, -0.1, 7.95), LAQ3, rough=0.4)                      # 어깨 관절
    # ---- 목도리 (높은 깃) + 흩날리는 꼬리 둘
    _band(k, 8.95, 8.3, 0.82, 0.98, 118, 422, 0.08, SCARF, n=24, rough=0.85, rim=RIM)
    for sx in (-1, 1):
        pts = [(sx * 0.45, -0.75, 8.85), (sx * 0.95, -1.5, 8.5), (sx * 1.5, -2.3, 7.7), (sx * 2.1, -2.9, 6.7),
               (sx * 2.6, -3.2, 5.8)]
        _rim(k, _tube(k, pts, [0.3, 0.28, 0.24, 0.16, 0.04], SCARF, sides=12, rough=0.85, flat=0.3), SCARF,
             strength=RIM, rough=0.85)
        k.sphere(0.3, (sx * 2.7, -3.3, 5.55), INK3, scale=(1.2, 1.0, 0.8), rough=1.0)      # 끝에서 연기로 흩어짐
    # ---- 망토: 어깨 뒤에서 늘어진 찢어진 천 (끝은 들쭉날쭉 + 연기)
    def cape(u, v):
        a = math.radians(200 + 140 * u)                                       # 뒤쪽 반원
        L = 6.0 + 0.9 * math.sin(u * 23.0) + 0.6 * math.sin(u * 9.0 + 1)      # 찢어진 길이
        r = 1.55 + 0.75 * v + 0.12 * math.sin(u * 14 + v * 4) * v
        z = 8.3 - L * v
        return (math.cos(a) * r * 1.25, math.sin(a) * r - 0.35, z)
    _sheet(k, cape, 28, 10, 0.06, LAQ2, rough=0.8, rim=RIM)
    for i in range(6):                                                        # 끝단 연기 (납작하고 넓게)
        u = (i + 0.5) / 6
        x, y, z = cape(u, 1.0)
        k.sphere(rnd.uniform(0.5, 0.7), (x, y - 0.1, z - 0.1), rnd.choice((INK2, INK3, "#34303c")), scale=(1.5, 1.0, 0.6),
                 rough=1.0)
    # ---- 머리: 그늘진 머리 + 투구 (위 판 + 뒤 목 가리개) + 은빛 면갑 + 뿔
    hc = (0.0, 0.05, 9.9)
    k.sphere(0.88, hc, INK, rough=0.9)
    helm = (1.1, 1.12, 1.0)
    _shell(k, hc, helm, 0, 360, -5, 88, 0.08, LAQ, nu=32, nv=10, rim=RIM)
    _trim(k, hc, helm, 0, 360, -5, 0.02, rad=0.045, n=48)
    for lay in range(3):                                                      # 뒤 목 가리개 (층층)
        rr = (1.24 + 0.14 * lay, 1.26 + 0.14 * lay, 1.1)
        _shell(k, (0, 0.0, 9.75 - 0.3 * lay), rr, 160, 380, -28 - 4 * lay, -8 - 4 * lay, 0.06,
               LAQ2 if lay % 2 else LAQ, nu=20, nv=3, rim=RIM)
        _trim(k, (0, 0.0, 9.75 - 0.3 * lay), rr, 160, 380, -28 - 4 * lay, 0.015, rad=0.03, n=20)
    # 이마 금박 장식: 부러진 바람개비 날개 모양 (투구 앞에서 띄움)
    crest_c = _ell(hc, helm, 90, 30, 0.1)
    _plate(k, [(0.0, 0.0), (-0.32, 0.55), (0.06, 0.32), (0.36, 0.62), (0.18, 0.05)], crest_c, (-20, 0, 0), 0.05, GOLD,
           emit=0.6, rough=0.25)
    for sx in (-1, 1):
        _horn(k, _ell(hc, helm, 90 - sx * 62, 42, -0.02), sx, RIM)
    if not broken:
        fr = (0.92, 0.9, 0.95)                                                # 면갑 (투구 테 앞으로 튀어나옴)
        fc = (0.0, 0.4, 9.8)
        _shell(k, fc, fr, 36, 144, -62, 2, 0.08, FACE, nu=22, nv=12, rough=0.25, emit=0.18)
        _trim(k, fc, fr, 36, 144, -62, 0.012, rad=0.035, n=24, color=GOLD)
        _trim(k, fc, fr, 36, 144, 2, 0.012, rad=0.035, n=24, color=GOLD)
        for sx in (-1, 1):                                                    # 광대 능선·옆 판
            pts = [_ell(fc, fr, 90 + sx * a, v, 0.03) for a, v in ((14, -18), (28, -24), (40, -34), (48, -48))]
            _tube(k, pts, [0.022, 0.03, 0.026, 0.015], GOLD, sides=8, rough=0.3, emit=0.3)
            # 비스듬한 보라 눈 (면갑 위 0.035 띄움) + 눈두덩 그늘
            sock = [_ell(fc, fr, 90 + sx * a, v, 0.012) for a, v in ((6, -11), (15, -8), (24, -5), (31, -2))]
            _tube(k, sock, [0.05, 0.1, 0.095, 0.04], "#0c0a10", sides=10, rough=0.4, flat=0.6)       # 눈 홈 (그늘)
            eye = [_ell(fc, fr, 90 + sx * a, v, 0.06) for a, v in ((7, -10), (15, -7.5), (23, -4.5), (29, -2))]
            _tube(k, eye, [0.025, 0.05, 0.045, 0.012], "#b768ff", sides=10, emit=4.0, flat=0.55)
            brow = [_ell(fc, fr, 90 + sx * a, v, 0.035) for a, v in ((4, -4), (14, -0.5), (25, 3.0), (33, 4.5))]
            _tube(k, brow, [0.03, 0.045, 0.04, 0.02], "#0c0a10", sides=8, rough=0.3)
        for i in range(5):                                                    # 입 숨구멍 (세로 홈)
            a = 90 + (i - 2) * 5.5
            pts = [_ell(fc, fr, a, v, 0.03) for v in (-30, -38, -46)]
            _tube(k, pts, 0.022, "#0c0a10", sides=6, rough=0.3)
        _tube(k, [_ell(fc, fr, 90, v, 0.03) for v in (6, -4, -14, -22)], [0.02, 0.03, 0.03, 0.02], FACE2, sides=8,
              rough=0.25)                                                     # 콧날 능선
    else:
        fr, fc = (0.92, 0.9, 0.95), (0.0, 0.4, 9.8)
        for sx, (dx, dy, dz, rz) in ((-1, (-0.55, 0.9, -0.35, -25)), (1, (0.65, 1.15, 0.1, 30))):
            u0, u1 = (90, 142) if sx < 0 else (38, 90)
            _shell(k, (fc[0] + dx, fc[1] + dy, fc[2] + dz), fr, u0, u1, -62, 2, 0.07, FACE,
                   rot=(0, 0, rz), nu=10, nv=8, rough=0.25, emit=0.15)
        for sx in (-1, 1):
            k.sphere(0.1, (sx * 0.3, 0.9, 9.8), EYE, emit=9.0)                        # 드러난 눈빛
        _smoke(k, rnd, 0, -2.6, 7.4, 2.0, 18, cols=(INK2, INK3, "#4a4458"))
    # ---- 등 뒤 부서진 바람개비 고리
    _broken_pinwheel_ring(k, (0, -1.75, 9.3), 2.75, RIM, broken=broken)
    # ---- 팔 + 장갑
    arms = {"idle": ((-60, -20), (60, -20)), "absorb": ((-25, 10), (25, 10)), "strike": ((-60, -20), (30, 75)),
            "broken": ((-60, -30), (60, -30))}[pose]
    for sx, (yaw_d, up_d) in zip((-1, 1), arms):
        sh = (sx * 1.75, -0.1, 7.95)
        yaw, up = math.radians(yaw_d), math.radians(up_d)
        L = 3.3
        d = (math.sin(yaw) * math.cos(up), math.cos(yaw) * math.cos(up), math.sin(up))
        el = (sh[0] + d[0] * L * 0.5, sh[1] + d[1] * L * 0.5, sh[2] + d[2] * L * 0.5 - 0.3)
        hand = (sh[0] + d[0] * L, sh[1] + d[1] * L, sh[2] + d[2] * L)
        _rim(k, _tube(k, [sh, el], [0.42, 0.38], INK2, sides=14, rough=0.9), INK2, strength=RIM, rough=0.9)
        _rim(k, k.sphere(0.4, el, LAQ, rough=0.35), LAQ, strength=RIM, rough=0.35)                  # 팔꿈치
        upper_mid = tuple(sh[m] + (el[m] - sh[m]) * 0.5 for m in range(3))
        from mathutils import Vector as _V
        k.torus(0.42, 0.03, upper_mid, GOLD, rot=tuple(math.degrees(a) for a in _V((0, 0, 1)).rotation_difference(
            _V(el) - _V(sh)).to_euler()), seg=28, ring=6, rough=0.3, emit=0.4)
        side = (math.cos(yaw), -math.sin(yaw), 0.0)
        if pose == "absorb":
            _gauntlet(k, el, hand, d, (0, 0, 1), RIM, open_palm=True)
            for rr, tt, cc, ee, off in ((0.6, 0.06, VIOLET, 3.0, 1.5), (0.38, 0.04, "#b06ad8", 3.5, 1.8)):
                k.torus(rr, tt, (hand[0] + d[0] * off, hand[1] + d[1] * off, hand[2] + d[2] * off), cc,
                        rot=(90, 0, -yaw_d), seg=36, ring=8, emit=ee)
        else:
            _gauntlet(k, el, hand, d, side, RIM)
    # ---- 주위 재 (앞쪽은 허리 아래만 -> 정면 근접 카메라에서 얼굴을 가리지 않음)
    for _ in range(16):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(3.0, 4.5)
        y = math.sin(a) * r
        z = rnd.uniform(1.5, 5.0) if y > -0.5 else rnd.uniform(2, 11.5)
        k.sphere(rnd.uniform(0.06, 0.1), (math.cos(a) * r, y, z), "#2a2630", scale=(1.0, 1.0, 0.35), rough=1.0)
    if broken:                                                                 # 흩어지는 갑옷 조각
        for _ in range(10):
            p = (rnd.uniform(-3, 3), rnd.uniform(-2.5, 0.5), rnd.uniform(3, 10))
            _plate(k, [(0, 0), (0.35, 0.1), (0.25, 0.4), (-0.05, 0.3)], p,
                   (rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90)), 0.06, rnd.choice((LAQ, LAQ2, GOLD)))


def smoke_hand(k):
    """흑무의 거대한 먹물 갈고리 장갑 (내리치는 손, 아래 -z 쪽이 손바닥). 팔뚝 덮개 + 발톱, 팔 쪽은 연기로 풀어진다."""
    rnd = random.Random(41)
    s = 2.6
    from mathutils import Vector
    d = Vector((0, 1, -0.15)).normalized()
    el = Vector((0, -1.9, 0.65))
    hand = Vector((0, 0.0, 0.35))
    # 크게 키운 장갑 (scale s 만큼)
    e2, h2 = el, hand
    _rim(k, _seg(k, tuple(e2), tuple(h2 - d * 0.2), 1.05, 1.25, LAQ2, rough=0.35, sides=20), LAQ2, strength=0.3,
         rough=0.35)
    for t, rr in ((0.15, 1.1), (0.85, 1.28)):
        p = e2 + (h2 - e2) * t
        k.torus(rr, 0.07, tuple(p), GOLD, rot=tuple(math.degrees(a) for a in Vector((0, 0, 1)).rotation_difference(d)
                                                   .to_euler()), seg=40, ring=8, rough=0.3, emit=0.5)
    k.sphere(1.05, tuple(h2 + d * 0.3), LAQ, scale=(1.1, 1, 0.7), rough=0.3)
    side, up = Vector((1, 0, 0)), d.cross(Vector((1, 0, 0))).normalized()
    for f in range(4):
        u = (f - 1.5) / 1.5
        root = h2 + d * 1.0 + side * u * 0.8
        dirf = (d + side * u * 0.25).normalized()
        pts = [tuple(root + dirf * 3.0 * (t / 8) - up * math.sin(t / 8 * math.pi * 0.5) ** 2 * 1.6) for t in range(9)]
        _rim(k, _tube(k, pts, _taper(9, 0.28, 0.04, 1.2), "#0a080c", sides=12, rough=0.2), "#0a080c", strength=0.3,
             rough=0.2)
        k.sphere(0.08, pts[-1], EYE, emit=5.0)
        k.torus(0.29, 0.05, pts[2], GOLD, rot=tuple(math.degrees(a) for a in Vector((0, 0, 1)).rotation_difference(dirf)
                                                     .to_euler()), seg=20, ring=6, rough=0.3, emit=0.4)
    th = h2 + d * 0.4 - side * 1.0
    _tube(k, [tuple(th + (-side * 0.6 + d * 0.6).normalized() * 1.8 * s_ - up * 0.5 * s_ * s_) for s_ in
              (i / 6 for i in range(7))], _taper(7, 0.28, 0.04, 1.2), "#0a080c", sides=12, rough=0.2)
    # 팔 쪽: 연기로 풀어짐
    _tube(k, [tuple(e2), (0, -3.6, 1.4), (0, -5.0, 2.4), (0, -6.0, 3.2)], [1.0, 1.15, 1.3, 1.45], INK3, sides=18,
          rough=0.95)
    _smoke(k, rnd, 0, -4.6, 2.4, 1.3, 9, cols=(INK2, INK3, "#34303c"))
    for _ in range(6):
        k.sphere(rnd.uniform(0.08, 0.15), (rnd.uniform(-2.5, 2.5), rnd.uniform(-5, 0), rnd.uniform(2.4, 4.0)),
                 "#b65cff", emit=3.0)


def smoke_column(k, H=40.0, R=5.0):
    """계곡 아래에서 거꾸로 솟는 검은 연기 기둥 (감아 오르는 덩어리 + 붉은 불씨)."""
    rnd = random.Random(51)
    for i in range(80):
        t = i / 80
        r = R * (0.45 + 0.6 * t) * rnd.uniform(0.6, 1.0)
        a = t * 9.0 + rnd.uniform(-0.6, 0.6)
        k.sphere(rnd.uniform(1.6, 3.0) * (0.7 + 0.6 * t), (math.cos(a) * r * 0.55, math.sin(a) * r * 0.55, t * H),
                 rnd.choice((INK, INK2, INK3, "#3a3444")), rough=1.0, emit=0.0)
    for i in range(14):
        a = rnd.uniform(0, 2 * math.pi)
        r = R * rnd.uniform(1.2, 1.8)
        k.sphere(rnd.uniform(0.25, 0.5), (math.cos(a) * r, math.sin(a) * r, rnd.uniform(0, H)), "#8a2a4a", emit=1.8)


def ink_puff(k):
    """그림자 닌자가 흩어질 때의 먹빛 연기."""
    rnd = random.Random(61)
    for _ in range(12):
        k.sphere(rnd.uniform(0.25, 0.55), (rnd.uniform(-0.7, 0.7), rnd.uniform(-0.7, 0.7), rnd.uniform(0, 2.6)),
                 rnd.choice((INK2, INK3, "#4a4458")), rough=1.0)


def mask_broken(k):
    """깨진 흑무의 은빛 면갑 (바닥에 얼굴이 위로 떨어진 반쪽 둘 + 작은 조각 + 부러진 뿔 끝). 눈빛은 꺼져 어두운 홈만 남음."""
    fr = (0.76, 0.86, 0.78)
    for sx, (cx, cy, rz) in ((-1, (-0.3, 0.0, -18)), (1, (0.35, 0.1, 24))):
        u0, u1 = (90, 142) if sx < 0 else (38, 90)
        c = (cx, cy - 0.1, -0.2)
        _shell(k, c, fr, u0, u1, -62, 8, 0.07, FACE, rot=(-90, 0, rz), nu=10, nv=8, rough=0.25, emit=0.1)
        eye = [_ell(c, fr, 90 + (-sx) * a, v, 0.04, rot=(-90, 0, rz)) for a, v in ((7, -2), (15, -5), (23, -9))
               if (90 + (-sx) * a) >= u0 and (90 + (-sx) * a) <= u1]
        if len(eye) >= 2:
            _tube(k, eye, 0.04, "#2a2230", sides=8, flat=0.55)
    rnd = random.Random(5)
    for _ in range(5):
        _plate(k, [(0, 0), (0.18, 0.05), (0.12, 0.2), (-0.03, 0.14)], (rnd.uniform(-0.9, 0.9), rnd.uniform(-0.5, 0.5), 0.03),
               (90, 0, rnd.uniform(0, 180)), 0.04, FACE, rough=0.25)
    _tube(k, [(0.75, -0.35, 0.06), (0.95, -0.45, 0.07), (1.12, -0.5, 0.06)], [0.07, 0.05, 0.012], LAQ, sides=10, rough=0.3)


# ------------------------------------------------------------------ 푸른 학
def _wing(k, sx, flap, e):
    """날개 한쪽 = 한 덩어리 메시 (앞전은 둥글고, 뒷전은 깃털 끝이 물결치는 모양). 겹치는 판이 없다."""
    ns, nc = 36, 6
    top, bot = [], []

    def zprof(s):
        return 0.4 + math.sin(s * math.pi * 0.8) * 1.8 * (1 - flap) - flap * s * 5.5

    for i in range(ns):
        s = i / (ns - 1)
        x = sx * (1.0 + s * 12.6)
        y0 = 0.9 - s * 1.6
        chord = (4.6 * (1 - s) ** 0.7 + 1.0) * (1.0 - 0.25 * s ** 3) + 0.55 * abs(math.sin(s * math.pi * 7.5))
        for j in range(nc):
            c = j / (nc - 1)
            th = 0.16 * (1 - s * 0.7) * math.sin(math.pi * min(1.0, c * 1.15 + 0.08)) + 0.012
            z = zprof(s) + 0.25 * math.sin(math.pi * c) * (1 - s)
            top.append((x, y0 - chord * c, z + th))
            bot.append((x, y0 - chord * c, z - th))
    verts = top + bot
    N = ns * nc
    faces = []
    for i in range(ns - 1):
        for j in range(nc - 1):
            a, b, c2, d = i * nc + j, (i + 1) * nc + j, (i + 1) * nc + j + 1, i * nc + j + 1
            faces.append((a, b, c2, d) if sx > 0 else (d, c2, b, a))
            faces.append((N + d, N + c2, N + b, N + a) if sx > 0 else (N + a, N + b, N + c2, N + d))
    for i in range(ns - 1):                                         # 앞전·뒷전 막기
        for j in (0, nc - 1):
            a, b = i * nc + j, (i + 1) * nc + j
            faces.append((a, b, N + b, N + a))
    for j in range(nc - 1):                                         # 날개 뿌리·끝 막기
        for i in (0, ns - 1):
            a, d = i * nc + j, i * nc + j + 1
            faces.append((a, d, N + d, N + a))
    _mesh(k, verts, faces, "#6ac8f4", rough=0.3, emit=1.3 * e)
    # 날개 끝 첫째 깃 다섯 (손가락처럼 벌어짐, 날개 메시와는 다른 높이·방향)
    for f in range(5):
        s0 = 0.86 + 0.03 * f
        x0 = sx * (1.0 + s0 * 12.6)
        y0 = 0.9 - s0 * 1.6 - 0.4 - f * 0.45
        z0 = zprof(s0)
        ang = math.radians(10 + f * 16)
        L = 3.0 - f * 0.25
        pts = [(x0 + sx * math.cos(ang) * L * u, y0 - math.sin(ang) * L * u, z0 - flap * 1.5 * u + 0.05 * u) for u in
               (0, 0.33, 0.66, 1.0)]
        _tube(k, pts, [0.2, 0.18, 0.12, 0.01], CYAN2, sides=8, emit=3.0 * e, flat=0.3)
    # 날개 위쪽 빛 줄 (날개뼈를 따라, 표면에서 0.1 띄움)
    pts = [(sx * (1.0 + s * 12.6), 0.9 - s * 1.6 - 0.25, zprof(s) + 0.16 * (1 - s * 0.7) + 0.16) for s in
           (i / 10 for i in range(11))]
    _tube(k, pts, _taper(11, 0.09, 0.02), "#ffffff", sides=8, emit=5.0 * e)


def crane(k, emit=4.5, flap=0.0):
    """바람으로 된 거대한 푸른 학 (정면 +y, 날개 폭 약 28, 가운데 원점).
    매끈한 몸통·S자 목, 날개는 한 덩어리 메시(겹치는 판 없음) + 끝 첫째 깃 다섯.
    flap: 0 = 날개 활짝 / 1 = 날개 아래로."""
    e = emit / 4.5
    k.sphere(2.2, (0, 0, 0), CYAN, scale=(0.85, 1.6, 0.75), rough=0.3, emit=1.5 * e)
    from mathutils import Vector
    neck = [(0, 2.6, 0.5), (0, 3.8, 1.0), (0, 4.7, 2.2), (0, 5.1, 3.4), (0, 5.7, 4.4), (0, 6.5, 4.9)]
    sm = []
    for i in range(len(neck) - 1):
        for t in range(4):
            sm.append(tuple(Vector(neck[i]).lerp(Vector(neck[i + 1]), t / 4)))
    sm.append(neck[-1])
    _tube(k, sm, _taper(len(sm), 0.95, 0.42, 0.7), CYAN, sides=14, rough=0.3, emit=2.0 * e)
    k.sphere(0.62, (0, 6.9, 5.0), CYAN, scale=(0.85, 1.25, 0.85), emit=2.0 * e)
    k.sphere(0.26, (0, 6.8, 5.5), "#ffffff", scale=(1, 1.2, 0.6), emit=6 * e)                   # 정수리 빛
    _tube(k, [(0, 7.55, 4.95), (0, 8.4, 4.8), (0, 9.3, 4.55)], [0.2, 0.1, 0.01], CYAN2, sides=10, emit=3 * e)
    for x in (-0.36, 0.36):
        k.sphere(0.09, (x, 7.3, 5.15), "#ffffff", emit=10 * e)
    for sx in (-1, 1):
        _wing(k, sx, flap, e)
    for j in range(7):                                                                           # 꼬리 깃 (부채)
        a = math.radians(-30 + j * 10)
        _tube(k, [(0, -3.0, 0.1), (math.sin(a) * 1.4, -4.6, -0.2), (math.sin(a) * 2.6, -6.6, -0.45 - abs(j - 3) * 0.12)],
              [0.32, 0.26, 0.02], CYAN2 if j % 2 else CYAN, sides=8, emit=3 * e, flat=0.35)
    for x in (-0.6, 0.6):                                                                        # 다리
        _tube(k, [(x, -2.0, -1.0), (x, -4.2, -1.35), (x, -6.4, -1.6)], [0.1, 0.08, 0.05], DEEP, sides=8, emit=2.5 * e)
    rnd = random.Random(71)
    for _ in range(40):                                                                          # 흩날리는 바람 조각
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(3, 14)
        p = (math.cos(a) * r, rnd.uniform(-8, 2), math.sin(a) * r * 0.3 + 1.5)
        _tube(k, [p, (p[0] + 0.3, p[1] - 0.6, p[2]), (p[0] + 0.5, p[1] - 1.3, p[2] + 0.05)], [0.05, 0.04, 0.005],
              rnd.choice((CYAN, CYAN2, "#ffffff")), sides=6, emit=emit * 0.8)


# ------------------------------------------------------------------ 물, 기타
def splash(k, R=1.6):
    """물 튀김: 흰 고리 물결 + 물방울."""
    k.torus(R, 0.08, (0, 0, 0.05), "#e8f6ff", seg=32, ring=6, rough=0.1)
    k.torus(R * 0.6, 0.06, (0, 0, 0.05), "#ffffff", seg=28, ring=6, rough=0.1)
    rnd = random.Random(81)
    for _ in range(16):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.3, R)
        k.sphere(rnd.uniform(0.06, 0.14), (math.cos(a) * r, math.sin(a) * r, rnd.uniform(0.2, 1.6)), "#dff2ff",
                 rough=0.05)


def stars_dizzy(k):
    """빙글빙글 (연못에 빠진 시험관 머리 위)."""
    for i in range(5):
        a = 2 * math.pi * i / 5
        k.sphere(0.12, (math.cos(a) * 0.6, math.sin(a) * 0.6, 0), "#ffe27a", emit=3.0)


def crack_ground(k, R=2.6):
    """돌바닥 금 (한결이 처박힌 자리)."""
    rnd = random.Random(91)
    for j in range(9):
        a = 2 * math.pi * j / 9 + rnd.uniform(-0.2, 0.2)
        x, y = 0.0, 0.0
        for s in range(4):
            a += rnd.uniform(-0.4, 0.4)
            L = R / 4 * rnd.uniform(0.7, 1.2)
            nx, ny = x + math.cos(a) * L, y + math.sin(a) * L
            k.box((L, 0.07, 0.03), ((x + nx) / 2, (y + ny) / 2, 0.02), "#1a1614", rot=(0, 0, math.degrees(a)),
                  bevel=0.0)
            x, y = nx, ny
    k.cyl(0.9, 0.04, (0, 0, 0.01), "#3a3430", sides=16)


BUILDERS = {
    "wind_knot": wind_knot, "wind_knot_big": lambda k: wind_knot(k, 2.6, 7.0), "wind_slash": wind_slash,
    "wind_swirl": wind_swirl, "wind_stream": wind_stream, "aura": aura, "eye_glow": eye_glow,
    "pinwheel": pinwheel, "pinwheel_b": lambda k: pinwheel(k, [PW[2], PW[1], PW[2], PW[1]]),
    "pinwheel_c": lambda k: pinwheel(k, [PW[4], PW[5], PW[3], PW[5]]), "pinwheel_glow": pinwheel_glow,
    "pinwheel_big": pinwheel_big, "pinwheel_big_glow": lambda k: pinwheel_big(k, 2.4, [CYAN, "#ffffff", CYAN, "#ffffff"], 2.5),
    "silver_bell": silver_bell, "silver_bell_glow": silver_bell_glow,
    "lantern_lit": paper_lantern, "lantern_off": lambda k: paper_lantern(k, False),
    "heukmu": heukmu, "heukmu_absorb": lambda k: heukmu(k, "absorb"), "heukmu_strike": lambda k: heukmu(k, "strike"),
    "heukmu_broken": lambda k: heukmu(k, "broken"),
    "smoke_hand": smoke_hand, "smoke_column": smoke_column, "ink_puff": ink_puff, "mask_broken": mask_broken,
    "crane": crane, "crane_down": lambda k: crane(k, flap=1.0),
    "splash": splash, "stars_dizzy": stars_dizzy, "crack_ground": crack_ground,
}
_H = dict(size=(0.9, 2.4, 0.9), hand=True, grip=(0.0, 0.0, -1.0), hold_rot=(-90.0, 0.0, 0.0))
SIZES = {
    "wind_knot": dict(size=(1.3, 1.6, 1.3)), "wind_knot_big": dict(size=(3.0, 4.0, 3.0)), "wind_slash": dict(size=(4.4, 1.4, 0.2)),
    "wind_swirl": dict(size=(10.0, 10.0, 9.0)), "wind_stream": dict(size=(1.0, 20.0, 1.0)), "aura": dict(size=(3.6, 3.6, 5.0)),
    "eye_glow": dict(size=(0.8, 0.1, 0.2)),
    "pinwheel": dict(_H), "pinwheel_b": dict(_H), "pinwheel_c": dict(_H), "pinwheel_glow": dict(_H),
    "pinwheel_big": dict(size=(0.7, 4.8, 4.8)), "pinwheel_big_glow": dict(size=(0.7, 4.8, 4.8)),
    "silver_bell": dict(size=(0.6, 1.2, 0.6), hand=True, grip=(0.0, 0.0, -1.0), hold_rot=(-90.0, 0.0, 0.0)),
    "silver_bell_glow": dict(size=(0.8, 1.2, 0.8), hand=True, grip=(0.0, 0.0, -1.0), hold_rot=(-90.0, 0.0, 0.0)),
    "lantern_lit": dict(size=(1.2, 1.2, 1.4)), "lantern_off": dict(size=(1.2, 1.2, 1.4)),
    "heukmu": dict(size=(8.0, 5.0, 11.6)), "heukmu_absorb": dict(size=(8.0, 6.0, 11.6)),
    "heukmu_strike": dict(size=(8.0, 5.0, 13.0)), "heukmu_broken": dict(size=(8.0, 6.0, 11.6)),
    "smoke_hand": dict(size=(6.0, 9.0, 4.0)), "smoke_column": dict(size=(14.0, 14.0, 40.0)), "ink_puff": dict(size=(1.6, 1.6, 2.6)),
    "mask_broken": dict(size=(1.6, 1.2, 0.4)), "crane": dict(size=(28.0, 18.0, 8.0)), "crane_down": dict(size=(28.0, 18.0, 10.0)),
    "splash": dict(size=(3.2, 3.2, 1.6)), "stars_dizzy": dict(size=(1.4, 1.4, 0.3)), "crack_ground": dict(size=(5.0, 5.0, 0.1)),
}
