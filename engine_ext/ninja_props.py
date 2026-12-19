# -*- coding: utf-8 -*-
"""13편 "운무곡의 유망주 닌자" 소품 (전부 직접 모델링, 2026-12, 상업용 OK).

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


def _seg(k, p0, p1, r0, r1, color, rough=0.6, emit=0.0, sides=8):
    from mathutils import Vector
    a, b = Vector(p0), Vector(p1)
    d = b - a
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    return k.cyl(r0, d.length, tuple((a + b) / 2), color, rot=tuple(math.degrees(v) for v in q), r2=r1, sides=sides,
                 rough=rough, emit=emit, bevel=0.0)


# ------------------------------------------------------------------ 바람 기술
def wind_knot(k, s=1.0, emit=5.0):
    """바람 매듭: 엇갈린 고리 셋 + 가운데 매듭 + 뒤로 흩날리는 바람 꼬리 (+y 로 날아감)."""
    for i, rot in enumerate(((90, 0, 0), (90, 60, 0), (90, -60, 0))):
        k.torus(0.55 * s, 0.07 * s, (0, 0, 0), CYAN if i else CYAN2, rot=rot, seg=32, ring=8, emit=emit)
    k.sphere(0.2 * s, (0, 0, 0), "#ffffff", emit=emit * 1.6)
    for j in range(3):
        a = 2 * math.pi * j / 3
        for t in range(6):
            r = 0.3 * s * (1 - t / 7)
            k.sphere(0.07 * s * (1 - t / 8), (math.cos(a + t * 0.5) * r, -0.35 * s - t * 0.22 * s, math.sin(a + t * 0.5) * r),
                     CYAN, emit=emit * (1 - t / 7))


def wind_slash(k, R=2.2, emit=5.0):
    """바람 베기: 초승달 모양 빛 (가로로 휘어진 호, +y 쪽이 볼록)."""
    n = 22
    for i in range(n):
        a = math.radians(-70 + 140 * i / (n - 1))
        th = 0.28 * math.sin(math.pi * i / (n - 1)) + 0.03
        k.box((0.36, th, 0.07), (math.sin(a) * R, math.cos(a) * R - R * 0.6, 0), CYAN2 if i % 3 else "#ffffff",
              rot=(0, 0, -math.degrees(a)), emit=emit, bevel=0.0)


def wind_swirl(k, R=5.0, H=9.0, turns=3.0, emit=3.5, n=120):
    """바람이 모여드는 소용돌이 기둥 (아래가 넓고 위로 갈수록 좁아짐)."""
    for j in range(3):
        for i in range(n):
            t = i / n
            a = 2 * math.pi * (turns * t + j / 3)
            r = R * (1 - 0.65 * t)
            k.box((0.5, 0.1, 0.08), (math.cos(a) * r, math.sin(a) * r, t * H), CYAN if (i + j) % 4 else CYAN2,
                  rot=(0, 12, math.degrees(a) + 90), emit=emit * (0.6 + 0.4 * t), bevel=0.0)


def wind_stream(k, L=20.0, emit=3.0):
    """바람 줄기: +y 로 뻗는 물결 띠 세 가닥 (마을의 바람이 한결에게 모여듦)."""
    for j in range(3):
        for i in range(40):
            t = i / 40
            y = t * L
            x = math.sin(t * 9 + j * 2.1) * 0.35
            z = math.cos(t * 7 + j * 1.3) * 0.35
            k.box((0.09, L / 40 * 1.1, 0.05), (x, y, z), CYAN if j else CYAN2, emit=emit * (0.4 + 0.6 * t), bevel=0.0)


def aura(k, R=1.8, emit=4.0):
    """각성 기운: 발밑에서 감아 올라가는 바람 고리 셋 + 반짝임."""
    for j, (z, r) in enumerate(((0.3, R), (2.0, R * 0.85), (3.8, R * 0.7))):
        k.torus(r, 0.06, (0, 0, z), CYAN if j % 2 else CYAN2, rot=(8 - j * 6, j * 7, 0), seg=40, ring=6, emit=emit)
    rnd = random.Random(3)
    for _ in range(26):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0.8, R)
        k.box((0.09, 0.09, 0.09), (math.cos(a) * r, math.sin(a) * r, rnd.uniform(0.2, 5.0)), "#ffffff",
              rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), 0), emit=emit * 2, bevel=0.0)


def eye_glow(k, emit=12.0):
    """눈빛 (얼굴 앞, 두 눈 위치에 작은 푸른 빛). 머리 크기 1.2 기준, 앞 -y."""
    for x in (-0.22, 0.22):
        k.sphere(0.07, (x, 0, 0), "#eaffff", emit=emit)
        k.box((0.32, 0.02, 0.04), (x * 1.25, 0.01, 0.02), CYAN, rot=(0, 0, 8 if x > 0 else -8), emit=emit * 0.6, bevel=0.0)


# ------------------------------------------------------------------ 바람개비
def _blades(k, r, colors, plane="xy", emit=0.0):
    """바람개비 날개 넷 (접힌 종이 모양: 진한 반쪽 + 옅은 반쪽)."""
    for i in range(4):
        a = 90 * i + 20
        c = colors[i % len(colors)]
        for half, sh in ((0, 1.0), (1, 0.78)):
            col = c if not half else "#%02x%02x%02x" % tuple(int(int(c[1 + 2 * m:3 + 2 * m], 16) * sh) for m in range(3))
            off = (r * 0.5, r * (0.14 if half else -0.0))
            ang = math.radians(a)
            x = off[0] * math.cos(ang) - off[1] * math.sin(ang)
            y = off[0] * math.sin(ang) + off[1] * math.cos(ang)
            w = (r, r * 0.3 if half else r * 0.42)
            if plane == "xy":
                k.box((w[0], w[1], 0.02), (x, y, 0.01 * half), col, rot=(0, 0, a + (14 if half else 0)), rough=0.7,
                      emit=emit, bevel=0.0)
            else:                                    # yz 평면 (축이 x): 경사 회전(pitch)으로 빙글 돈다
                k.box((0.02, w[0], w[1]), (0.01 * half, x, y), col, rot=(a + (14 if half else 0), 0, 0), rough=0.7,
                      emit=emit, bevel=0.0)


def pinwheel(k, colors=None, r=0.42):
    """아이들이 드는 바람개비 (+y 가 손에서 먼 쪽, 손잡이 끝 y -0.6)."""
    _seg(k, (0, -0.6, 0), (0, 1.0, 0), 0.03, 0.028, "#c8a46a", rough=0.7)
    k.sphere(0.06, (0, 1.05, 0.04), "#f2f2ea")
    for dz in (0.03,):
        pass
    import bpy  # noqa: F401
    _blades_on_stick(k, colors or PW[:4], r)


def _blades_on_stick(k, colors, r):
    for i in range(4):
        a = 90 * i + 20
        c = colors[i % len(colors)]
        ang = math.radians(a)
        x, y = 0.5 * r * math.cos(ang), 0.5 * r * math.sin(ang)
        k.box((r, r * 0.42, 0.02), (x, 1.05 + y, 0.06), c, rot=(0, 0, a), rough=0.7, bevel=0.0)
        k.box((r * 0.9, r * 0.28, 0.02), (x * 0.9 - 0.05 * math.sin(ang), 1.05 + y * 0.9 + 0.05 * math.cos(ang), 0.075),
              "#ffffff", rot=(0, 0, a + 16), rough=0.7, bevel=0.0)


def pinwheel_big(k, r=2.4, colors=None, emit=0.0):
    """지붕·탑의 큰 바람개비 (축이 x: 경사 회전으로 돈다). 가운데 원점."""
    cols = colors or ["#e8483a", "#f2e6c8", "#3a7ac8", "#f2e6c8"]
    for i in range(4):
        a = 90 * i + 20
        c = cols[i % 4]
        ang = math.radians(a)
        y, z = 0.5 * r * math.cos(ang), 0.5 * r * math.sin(ang)
        k.box((0.05, r, r * 0.42), (0, y, z), c, rot=(a, 0, 0), rough=0.7, emit=emit, bevel=0.0)
        k.box((0.05, r * 0.9, r * 0.26), (0.03, y * 0.92 - 0.12 * math.sin(ang), z * 0.92 + 0.12 * math.cos(ang)),
              "#fff8e8", rot=(a + 16, 0, 0), rough=0.7, emit=emit * 0.5, bevel=0.0)
    k.cyl(r * 0.09, 0.3, (0.1, 0, 0), "#8a5a2a", rot=(0, 90, 0), sides=12)


def pinwheel_glow(k):
    """각성 때 빛나는 아이 바람개비."""
    _seg(k, (0, -0.6, 0), (0, 1.0, 0), 0.03, 0.028, "#c8a46a", rough=0.7)
    for i in range(4):
        a = 90 * i + 20
        ang = math.radians(a)
        k.box((0.42, 0.18, 0.02), (0.21 * math.cos(ang), 1.05 + 0.21 * math.sin(ang), 0.06), PW[i], rot=(0, 0, a),
              emit=1.5, bevel=0.0)
    k.sphere(0.32, (0, 1.05, 0.06), CYAN2, emit=4.0)


# ------------------------------------------------------------------ 은방울, 등불
def silver_bell(k):
    """상급 닌자의 증표: 은방울 (끈 고리 + 둥근 방울 + 갈라진 틈). 손에 들면 +y 쪽에 방울."""
    k.torus(0.22, 0.025, (0, -0.1, 0), "#3a6ab8", rot=(0, 0, 0), seg=24, ring=6)
    _seg(k, (0, 0.1, 0), (0, 0.45, 0), 0.025, 0.025, "#3a6ab8")
    k.sphere(0.24, (0, 0.68, 0), "#e8eef4", rough=0.15)
    k.box((0.36, 0.04, 0.05), (0, 0.72, -0.2), "#3a3e48", bevel=0.0)
    k.sphere(0.05, (0, 0.6, -0.22), "#3a3e48")
    k.torus(0.05, 0.018, (0, 0.93, 0), "#c8ccd4", rot=(90, 0, 0), seg=16, ring=6)


def silver_bell_glow(k):
    silver_bell(k)
    k.sphere(0.4, (0, 0.68, 0), CYAN2, emit=3.0)


def paper_lantern(k, lit=True, color="#d8402e"):
    """둥근 종이 등불 (위아래 검은 테, 살 무늬)."""
    body = color if not lit else "#ffb070"
    k.sphere(0.6, (0, 0, 0), body, scale=(1, 1, 0.82), rough=0.8, emit=3.0 if lit else 0.0)
    for z in (-0.3, 0.0, 0.3):
        rr = math.sqrt(max(0.0, 1 - (z / 0.49) ** 2)) * 0.605
        k.torus(rr, 0.015, (0, 0, z), "#2a1a14" if not lit else "#7a3a1a", seg=24, ring=4)
    k.cyl(0.3, 0.12, (0, 0, 0.5), "#1a1414", sides=16)
    k.cyl(0.3, 0.12, (0, 0, -0.5), "#1a1414", sides=16)
    k.box((0.04, 0.04, 0.5), (0, 0, 0.8), "#1a1414", bevel=0.0)


# ------------------------------------------------------------------ 흑무 (최종 보스)
def _smoke(k, rnd, cx, cy, cz, R, n, cols=(INK, INK2, INK3), emit=0.0):
    for _ in range(n):
        a, b = rnd.uniform(0, 2 * math.pi), rnd.uniform(-1, 1)
        d = rnd.uniform(0.2, 1.0) * R
        k.sphere(rnd.uniform(0.35, 0.75) * R, (cx + math.cos(a) * d * math.sqrt(1 - b * b),
                                               cy + math.sin(a) * d * math.sqrt(1 - b * b), cz + b * d * 0.6),
                 rnd.choice(cols), rough=1.0, emit=emit)


def heukmu(k, pose="idle"):
    """흑무: 키 약 11 (scale 1). 정면 +y. 먹빛 너덜너덜한 도포 + 연기 아랫단, 깊은 두건, 하얀 가면에 세로 붉은 줄,
    가면 위 검은 먹 자국 세 줄, 등 뒤에 떠 있는 검은 고리 (오리지널 디자인).
    pose: idle (팔 벌림) / absorb (두 손바닥 앞으로) / strike (오른팔 위로) / broken (가면 깨짐, 몸이 흩어짐)"""
    rnd = random.Random(31)
    broken = pose == "broken"
    # 아랫단 연기 (발 없이 떠 있음)
    _smoke(k, rnd, 0, 0, 1.2, 2.2, 26, emit=0.0)
    # 도포 몸통: 겹친 띠
    n = 26
    for i in range(n):
        a = 2 * math.pi * i / n
        front = math.cos(a - math.pi / 2)
        L = rnd.uniform(5.0, 6.2)
        r0, r1 = 1.0, 1.9 + rnd.uniform(-0.15, 0.25)
        zt = 8.0
        zb = zt - L
        x0, y0 = math.cos(a) * r0, math.sin(a) * r0
        x1, y1 = math.cos(a) * r1, math.sin(a) * r1
        col = INK2 if i % 3 else INK3
        if broken and rnd.random() < 0.5:
            continue
        _seg(k, (x0, y0, zt), (x1, y1, zb), 0.42, 0.55, col, rough=0.95, sides=5)
        if front > 0.85:
            _seg(k, (x0 * 0.9, y0 * 0.9, zt - 0.5), (x1 * 0.85, y1 * 0.85, zb + 1.0), 0.06, 0.06, "#6a2a3a",
                 rough=0.8, emit=0.6, sides=5)
    # 어깨 + 깊은 두건
    k.sphere(1.5, (0, 0, 8.1), INK2, scale=(1.35, 0.95, 0.55), rough=0.95)
    k.sphere(1.05, (0, -0.05, 9.4), INK, scale=(1.0, 1.05, 1.15), rough=0.95)
    k.cyl(0.95, 1.4, (0, 0.05, 10.2), INK2, r2=0.25, sides=10, rough=0.95)
    # 가면 (앞 +y)
    if not broken:
        k.sphere(0.72, (0, 0.62, 9.3), MASKC, scale=(0.85, 0.35, 1.05), rough=0.35)
        k.box((0.07, 0.06, 1.1), (0, 0.9, 9.25), RED, emit=2.5, bevel=0.0)                    # 세로 붉은 줄
        for x in (-0.3, 0.3):
            k.box((0.26, 0.06, 0.07), (x, 0.88, 9.5), "#0a0a0e", rot=(0, 0, 10 if x > 0 else -10), bevel=0.0)   # 가는 눈
            k.sphere(0.05, (x, 0.9, 9.5), "#ff5a6a", emit=6.0)
        for x, L in ((-0.42, 0.5), (0.42, 0.42), (-0.18, 0.3)):
            k.box((0.05, 0.05, L), (x, 0.86, 9.95 - L / 2), "#0a0a0e", bevel=0.0)              # 먹 자국
    else:
        for sx in (-1, 1):
            k.sphere(0.5, (sx * 0.55, 0.7, 9.0 - 0.3 * sx), MASKC, scale=(0.6, 0.3, 0.9), rough=0.35)
        _smoke(k, rnd, 0, 0, 7.0, 3.2, 30, cols=(INK2, INK3, "#4a4458"))
    # 등 뒤 검은 고리
    k.torus(2.4, 0.12, (0, -0.9, 9.0), "#0a0a0e", rot=(90, 0, 0), seg=40, ring=8)
    k.torus(2.4, 0.04, (0, -0.85, 9.0), "#7a2a3a", rot=(90, 0, 0), seg=40, ring=6, emit=1.2)
    # 팔
    arms = {"idle": ((-60, -20), (60, -20)), "absorb": ((-25, 10), (25, 10)), "strike": ((-60, -20), (30, 75)),
            "broken": ((-60, -30), (60, -30))}[pose]
    for sx, (yaw_d, up_d) in zip((-1, 1), arms):
        sh = (sx * 1.7, 0.0, 8.0)
        yaw = math.radians(yaw_d)
        up = math.radians(up_d)
        L = 3.4
        d = (math.sin(yaw) * math.cos(up), math.cos(yaw) * math.cos(up), math.sin(up))
        el = (sh[0] + d[0] * L * 0.55, sh[1] + d[1] * L * 0.55, sh[2] + d[2] * L * 0.55 - 0.5)
        hand = (sh[0] + d[0] * L, sh[1] + d[1] * L, sh[2] + d[2] * L)
        _seg(k, sh, el, 0.55, 0.5, INK2, rough=0.95, sides=7)                                  # 넓은 소매
        _seg(k, el, hand, 0.5, 0.75, INK3, rough=0.95, sides=7)
        _smoke(k, rnd, hand[0], hand[1], hand[2], 0.6, 6)
        for f in range(5):                                                                     # 연기 손가락
            fa = math.radians(-50 + f * 25)
            tip = (hand[0] + d[0] * 1.0 + math.sin(fa) * 0.5 * sx, hand[1] + d[1] * 1.0 + 0.2, hand[2] + d[2] * 1.0 + math.cos(fa) * 0.3)
            _seg(k, hand, tip, 0.14, 0.04, INK, rough=0.9, sides=5)
        if pose == "absorb":
            k.torus(0.5, 0.06, (hand[0], hand[1] + 0.4, hand[2]), "#6a2a7a", rot=(90, 0, 0), seg=24, ring=6, emit=3.0)
    # 주위를 도는 재
    for _ in range(18):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(2.5, 4.2)
        k.box((0.12, 0.12, 0.02), (math.cos(a) * r, math.sin(a) * r, rnd.uniform(2, 11)), "#2a2630",
              rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), 0), bevel=0.0)


def smoke_hand(k):
    """흑무의 거대한 연기 손 (내리치는 손바닥, 아래 -z 쪽이 손바닥)."""
    rnd = random.Random(41)
    _smoke(k, rnd, 0, 0, 0, 1.6, 18)
    for f in range(5):
        fa = math.radians(-60 + f * 30)
        base = (math.sin(fa) * 1.0, math.cos(fa) * 1.0, 0)
        tip = (math.sin(fa) * 3.0, math.cos(fa) * 3.0, -0.6)
        _seg(k, base, tip, 0.42, 0.18, INK2, rough=0.95, sides=6)
    _seg(k, (0, -1.0, 0.2), (0, -6.0, 3.0), 1.0, 1.5, INK3, rough=0.95, sides=7)
    _smoke(k, rnd, 0, -4.0, 2.0, 1.4, 10)


def smoke_column(k, H=40.0, R=5.0):
    """계곡 아래에서 거꾸로 솟는 검은 연기 기둥."""
    rnd = random.Random(51)
    for i in range(70):
        t = i / 70
        r = R * (0.6 + 0.6 * t) * rnd.uniform(0.7, 1.1)
        a = rnd.uniform(0, 2 * math.pi)
        k.sphere(rnd.uniform(1.6, 3.2) * (0.7 + 0.6 * t), (math.cos(a) * r * 0.5, math.sin(a) * r * 0.5, t * H),
                 rnd.choice((INK, INK2, INK3, "#3a3444")), rough=1.0, emit=0.0)
    for i in range(10):
        k.sphere(rnd.uniform(0.3, 0.6), (rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(0, H)), "#8a2a4a",
                 emit=1.5)


def ink_puff(k):
    """그림자 닌자가 흩어질 때의 먹빛 연기."""
    rnd = random.Random(61)
    for _ in range(12):
        k.sphere(rnd.uniform(0.25, 0.55), (rnd.uniform(-0.7, 0.7), rnd.uniform(-0.7, 0.7), rnd.uniform(0, 2.6)),
                 rnd.choice((INK2, INK3, "#4a4458")), rough=1.0)


def mask_broken(k):
    """깨진 흑무의 가면 (바닥에 떨어진 반쪽 둘)."""
    for sx in (-1, 1):
        k.sphere(0.55, (sx * 0.38, 0, 0.18), MASKC, scale=(0.55, 1.0, 0.3), rough=0.35)
        k.box((0.05, 0.9, 0.04), (sx * 0.06, 0, 0.36), RED, emit=1.5, bevel=0.0)


# ------------------------------------------------------------------ 푸른 학
def crane(k, emit=4.5, flap=0.0):
    """바람으로 된 거대한 푸른 학 (정면 +y, 날개 폭 약 26, 가운데 원점).
    flap: 0 = 날개 활짝 / 1 = 날개 아래로."""
    body = CYAN
    k.sphere(2.2, (0, 0, 0), body, scale=(0.9, 1.6, 0.8), rough=0.3, emit=emit)
    k.sphere(1.4, (0, 0.2, 0.2), "#ffffff", scale=(0.8, 1.4, 0.7), emit=emit * 1.4)        # 빛나는 심
    # 목 (S 자) + 머리 + 붉은 정수리 대신 하얀 빛 + 부리
    pts = [(0, 3.0, 0.6), (0, 4.6, 2.0), (0, 5.4, 3.8), (0, 6.6, 4.8)]
    for p0, p1 in zip(pts, pts[1:]):
        _seg(k, p0, p1, 0.55, 0.42, body, rough=0.3, emit=emit, sides=10)
    k.sphere(0.65, (0, 7.0, 5.0), body, scale=(0.9, 1.2, 0.85), emit=emit)
    k.sphere(0.3, (0, 7.0, 5.55), "#ffffff", emit=emit * 2.5)
    _seg(k, (0, 7.6, 4.95), (0, 9.4, 4.6), 0.2, 0.02, CYAN2, emit=emit * 1.5, sides=8)
    for x in (-0.38, 0.38):
        k.sphere(0.1, (x, 7.4, 5.15), "#ffffff", emit=emit * 3)
    # 날개: 깃털 띠 (안쪽 -> 바깥쪽)
    for sx in (-1, 1):
        for i in range(14):
            t = i / 13
            span = 2.0 + t * 11.0
            z = 0.4 + math.sin(t * math.pi * 0.8) * 1.8 * (1 - flap) - flap * t * 5.5
            L = 4.4 - t * 2.2
            col = CYAN2 if i % 3 == 0 else (CYAN if i % 3 == 1 else "#5ac0f0")
            k.box((0.9, L, 0.12), (sx * span, -0.4 - t * 1.2, z), col, rot=(0, sx * (8 + 10 * flap), sx * (6 + t * 10)),
                  rough=0.3, emit=emit * (0.7 + 0.3 * (1 - t)), bevel=0.0)
            if i > 6:
                k.box((0.6, 1.6, 0.08), (sx * span, -0.4 - t * 1.2 - L / 2 - 0.6, z - 0.1), "#ffffff",
                      rot=(0, 0, sx * (6 + t * 10)), emit=emit * 1.2, bevel=0.0)
    # 꼬리 깃
    for j in range(5):
        a = math.radians(-24 + j * 12)
        _seg(k, (0, -3.0, 0), (math.sin(a) * 2.4, -6.6, -0.4 - abs(j - 2) * 0.2), 0.3, 0.05, CYAN2, emit=emit,
             sides=6)
    # 다리 (뒤로 뻗음)
    for x in (-0.6, 0.6):
        _seg(k, (x, -2.0, -1.0), (x, -6.4, -1.6), 0.09, 0.06, CYAN, emit=emit, sides=6)
    # 흩날리는 바람 조각
    rnd = random.Random(71)
    for _ in range(50):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(2, 13)
        k.box((0.6, 0.08, 0.05), (math.cos(a) * r, rnd.uniform(-8, 2), math.sin(a) * r * 0.25),
              rnd.choice((CYAN, CYAN2, "#ffffff")), rot=(0, 0, rnd.uniform(0, 180)), emit=emit * 1.2, bevel=0.0)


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
    "pinwheel_big": dict(size=(0.4, 4.8, 4.8)), "pinwheel_big_glow": dict(size=(0.4, 4.8, 4.8)),
    "silver_bell": dict(size=(0.6, 1.2, 0.6), hand=True, grip=(0.0, 0.0, -1.0), hold_rot=(-90.0, 0.0, 0.0)),
    "silver_bell_glow": dict(size=(0.8, 1.2, 0.8), hand=True, grip=(0.0, 0.0, -1.0), hold_rot=(-90.0, 0.0, 0.0)),
    "lantern_lit": dict(size=(1.2, 1.2, 1.4)), "lantern_off": dict(size=(1.2, 1.2, 1.4)),
    "heukmu": dict(size=(8.0, 5.0, 11.0)), "heukmu_absorb": dict(size=(8.0, 6.0, 11.0)),
    "heukmu_strike": dict(size=(8.0, 5.0, 13.0)), "heukmu_broken": dict(size=(8.0, 6.0, 11.0)),
    "smoke_hand": dict(size=(6.0, 9.0, 4.0)), "smoke_column": dict(size=(14.0, 14.0, 40.0)), "ink_puff": dict(size=(1.6, 1.6, 2.6)),
    "mask_broken": dict(size=(1.6, 1.2, 0.4)), "crane": dict(size=(28.0, 18.0, 8.0)), "crane_down": dict(size=(28.0, 18.0, 10.0)),
    "splash": dict(size=(3.2, 3.2, 1.6)), "stars_dizzy": dict(size=(1.4, 1.4, 0.3)), "crack_ground": dict(size=(5.0, 5.0, 0.1)),
}
