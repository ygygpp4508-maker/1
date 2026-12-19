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
    key = (base, rim, strength)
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


def heukmu(k, pose="idle"):
    """흑무: 키 약 11.5 (scale 1). 정면 +y. 먹빛 너덜너덜한 도포 + 연기 아랫단, 앞이 트인 깊은 두건,
    두건 밖으로 크게 나온 상아빛 가면 (이마에서 턱까지 지그재그로 갈라진 붉은 금, 비스듬한 눈 틈 속 불씨,
    위에서 흘러내린 먹 줄기 셋), 등 뒤에 떠 있는 가시 달린 겹 고리 (오리지널 디자인).
    어두운 밤(nj_dark)에도 읽히도록 도포·두건 가장자리에 옅은 보라 테두리 빛. 앞(+y) 연기는 모두 허리 아래.
    pose: idle (팔 벌림) / absorb (두 손바닥 앞으로) / strike (오른팔 위로) / broken (가면 깨짐, 몸이 흩어짐)"""
    rnd = random.Random(31)
    broken = pose == "broken"
    RIM = 0.3
    # 아랫단 연기 (발 없이 떠 있음, z 3.4 아래)
    _smoke(k, rnd, 0, -0.2, 1.3, 2.1, 22, cols=(INK, INK2, INK3, "#34303c"))
    # 도포 몸통: 길이가 제각각인 너덜한 띠 (매끈한 납작 관)
    n = 30
    for i in range(n):
        a = 2 * math.pi * (i + rnd.uniform(-0.2, 0.2)) / n
        L = rnd.uniform(4.8, 6.4)
        r0, r1 = 1.05, 1.85 + rnd.uniform(-0.15, 0.3)
        zt = 8.0
        if broken and rnd.random() < 0.5:
            continue
        pts = []
        for t in range(7):
            u = t / 6
            r = r0 + (r1 - r0) * u ** 0.8
            sway = math.sin(u * 3 + i) * 0.12 * u
            pts.append((math.cos(a + sway) * r, math.sin(a + sway) * r, zt - L * u))
        col = INK2 if i % 3 else INK3
        _rim(k, _tube(k, pts, _taper(7, 0.46, 0.08, 2.2), col, sides=10, rough=0.95, flat=0.55), col, strength=RIM)
    k.cyl(1.0, 4.2, (0, 0, 6.0), INK, r2=1.25, sides=24, rough=1.0)                 # 몸통 심 (띠 사이 틈 메움)
    # 어깨 + 앞이 트인 깊은 두건 (가면이 두건 밖으로 나온다)
    _rim(k, k.sphere(1.5, (0, -0.35, 8.1), INK2, scale=(1.35, 0.95, 0.55), rough=0.95), INK2, strength=RIM)
    _rim(k, k.sphere(1.35, (0, -0.45, 9.75), INK, scale=(1.0, 1.0, 1.12), rough=0.95), INK, strength=RIM)
    _rim(k, k.torus(1.12, 0.26, (0, 0.62, 9.7), INK2, rot=(90, 0, 0), seg=48, ring=12, rough=0.95), INK2,
         strength=RIM)                                                                         # 두건 앞 테
    _rim(k, _tube(k, [(0, -0.6, 10.9), (0, -1.0, 11.45), (0, -1.6, 11.6), (0, -2.1, 11.35)], [0.7, 0.48, 0.25, 0.04],
                  INK2, sides=12, rough=0.95), INK2, strength=RIM)                            # 두건 꼬리
    mc = (0.0, 0.68, 9.68)
    ms = (0.92, 0.6, 1.3)                                                    # 가면 타원체 반지름 (이전의 1.5배)

    def on_mask(nx, nz, lift=0.04):
        """가면 위 좌표 (nx, nz: 가면 폭·높이 기준 -1..1) -> 표면에서 lift 만큼 띄운 점."""
        u = nx * nx + nz * nz
        return (nx * ms[0], mc[1] + ms[1] * math.sqrt(max(0.0, 1 - u)) + lift, mc[2] + nz * ms[2])
    if not broken:
        k.sphere(1.0, mc, "#f7f3ea", scale=ms, rough=0.3, emit=0.25)
        zz = [(0.0, 0.86), (0.09, 0.62), (-0.07, 0.42), (0.08, 0.16), (-0.06, -0.12), (0.05, -0.4), (-0.02, -0.66),
              (0.0, -0.85)]
        _tube(k, [on_mask(x, z, 0.035) for x, z in zz], [0.04, 0.065, 0.075, 0.075, 0.07, 0.06, 0.045, 0.025], RED,
              sides=10, emit=4.0)                                                             # 붉은 금 (지그재그)
        for sx in (-1, 1):                                                                    # 비스듬한 눈 틈 + 불씨
            pts = [on_mask(sx * x, 0.16 + (x - 0.15) * 0.42, 0.025) for x in (0.15, 0.3, 0.45, 0.6)]
            _tube(k, pts, [0.03, 0.085, 0.08, 0.02], "#0a0a0e", sides=10, flat=0.55)
            k.sphere(0.075, on_mask(sx * 0.38, 0.2, 0.1), EMBER, emit=8.0)
        for x, L in ((-0.42, 0.42), (0.36, 0.32), (-0.22, 0.22)):                            # 흘러내린 먹 줄기
            pts = [on_mask(x, 0.9 - L * u, 0.03) for u in (0.0, 0.35, 0.7, 1.0)]
            _tube(k, pts, [0.05, 0.045, 0.042, 0.065], "#0a0a0e", sides=10)
    else:
        for sx in (-1, 1):                                                                    # 갈라져 벌어진 가면
            k.sphere(0.75, (sx * 0.75, 1.05, 9.5 - 0.35 * sx), "#f7f3ea", scale=(0.6, 0.32, 0.95), rough=0.3, emit=0.25)
        _smoke(k, rnd, 0, -1.2, 7.4, 3.0, 26, cols=(INK2, INK3, "#4a4458"))
    # 등 뒤 겹 고리: 검은 고리 + 안쪽에 떨어진 불씨 고리 (반지름이 달라 겹치지 않음) + 가시
    _rim(k, k.torus(2.6, 0.14, (0, -1.6, 9.5), "#0a0a0e", rot=(90, 0, 0), seg=72, ring=10), "#0a0a0e", strength=RIM)
    k.torus(2.3, 0.05, (0, -1.6, 9.5), "#9a2a3e", rot=(90, 0, 0), seg=72, ring=8, emit=1.8)
    for j in range(6):
        a = 2 * math.pi * j / 6 + math.pi / 2
        _seg(k, (math.cos(a) * 2.7, -1.6, 9.5 + math.sin(a) * 2.7), (math.cos(a) * 3.3, -1.6, 9.5 + math.sin(a) * 3.3),
             0.11, 0.01, "#0a0a0e", sides=10)
    # 팔
    arms = {"idle": ((-60, -20), (60, -20)), "absorb": ((-25, 10), (25, 10)), "strike": ((-60, -20), (30, 75)),
            "broken": ((-60, -30), (60, -30))}[pose]
    for sx, (yaw_d, up_d) in zip((-1, 1), arms):
        sh = (sx * 1.7, -0.2, 8.0)
        yaw, up = math.radians(yaw_d), math.radians(up_d)
        L = 3.4
        d = (math.sin(yaw) * math.cos(up), math.cos(yaw) * math.cos(up), math.sin(up))
        el = (sh[0] + d[0] * L * 0.55, sh[1] + d[1] * L * 0.55, sh[2] + d[2] * L * 0.55 - 0.4)
        hand = (sh[0] + d[0] * L, sh[1] + d[1] * L, sh[2] + d[2] * L)
        _rim(k, _tube(k, [sh, el, hand], [0.6, 0.5, 0.42], INK2, sides=14, rough=0.95), INK2, strength=RIM)
        cuff = tuple(el[m] + (hand[m] - el[m]) * 0.55 for m in range(3))
        _rim(k, _seg(k, el, cuff, 0.55, 0.85, INK3, rough=0.95, sides=16), INK3, strength=RIM)   # 넓은 소매
        side = (math.cos(yaw), -math.sin(yaw), 0.0)
        if pose == "absorb":
            _claw(k, hand, d, (0, 0, 1), 0.7, L=1.1, r0=0.17, rim=RIM)
            for rr, tt, cc, ee in ((0.6, 0.06, VIOLET, 3.0), (0.38, 0.04, "#b06ad8", 3.5)):
                off = 1.3 if rr > 0.5 else 1.6
                k.torus(rr, tt, (hand[0] + d[0] * off, hand[1] + d[1] * off, hand[2]), cc, rot=(90, 0, -yaw_d),
                        seg=36, ring=8, emit=ee)
        else:
            _claw(k, hand, d, side, 0.7, L=1.1, r0=0.17, rim=RIM)
    # 주위를 도는 재 (작은 조각): 앞쪽(+y)은 허리 아래에만 -> 정면 근접 카메라에서 가면을 가리지 않음
    for _ in range(18):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(2.8, 4.4)
        y = math.sin(a) * r
        z = rnd.uniform(1.5, 5.0) if y > -0.5 else rnd.uniform(2, 11.5)
        k.sphere(rnd.uniform(0.06, 0.11), (math.cos(a) * r, y, z), "#2a2630", scale=(1.0, 1.0, 0.35), rough=1.0)


def smoke_hand(k):
    """흑무의 거대한 연기 손 (내리치는 손바닥, 아래 -z 쪽이 손바닥). 손등 + 굽은 손가락 넷 + 엄지,
    손목은 가늘고 팔 쪽으로 연기가 퍼진다."""
    rnd = random.Random(41)
    _claw(k, (0, -0.4, 0.3), (0, 1, -0.15), (1, 0, 0), 2.4, L=3.6, r0=0.5, col=INK2, fingers=4, rim=0.3)
    _rim(k, _tube(k, [(0, -1.0, 0.45), (0, -2.6, 1.1), (0, -4.4, 2.2), (0, -6.0, 3.2)], [0.85, 0.75, 1.0, 1.5], INK3,
                  sides=18, rough=0.95), INK3, strength=0.3)
    _smoke(k, rnd, 0, -4.6, 2.4, 1.3, 9, cols=(INK2, INK3, "#34303c"))
    for _ in range(6):                                                                   # 떠다니는 불씨
        k.sphere(rnd.uniform(0.08, 0.15), (rnd.uniform(-2.5, 2.5), rnd.uniform(-5, 0), rnd.uniform(2.2, 4.0)),
                 "#c83a5a", emit=3.0)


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
    """깨진 흑무의 가면 (바닥에 떨어진 반쪽 둘, 붉은 금은 깨진 면 쪽, 표면 위로 띄움)."""
    for sx in (-1, 1):
        cx = sx * 0.38
        k.sphere(0.55, (cx, 0, 0.18), "#f7f3ea", scale=(0.55, 1.0, 0.3), rough=0.3, emit=0.15)
        xs = cx - sx * 0.2
        zt = 0.18 + 0.55 * 0.3 * math.sqrt(max(0.0, 1 - ((xs - cx) / (0.55 * 0.55)) ** 2))
        _tube(k, [(xs, y, zt + 0.02) for y in (-0.4, -0.1, 0.2, 0.4)], [0.02, 0.035, 0.035, 0.02], RED, sides=8,
              emit=2.5)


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
