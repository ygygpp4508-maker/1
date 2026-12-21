# -*- coding: utf-8 -*-
"""19편 "999번 죽은 소년" (죽으면 레벨 1로 돌아가는 탑) 공용 부품 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK).

완전 오리지널 판타지 탑. 실제 게임(로블록스 공식 에셋, 다른 게임·만화)의 디자인·로고·UI 를 따르지 않음.
render/ 에 복사해서 setlib/tw_*.py 가 import 한다. import 되면 LOOKS 에 tw_ 룩을 등록한다.

룩
- tw_plaza    탑 앞 광장 맑은 낮 (파란 하늘, 또렷한 햇빛)
- tw_dungeon  탑 안 횃불 돌 복도 (주황빛, 실내)
- tw_moss     이끼 동굴 층 (초록빛, 실내, 키 moss=True: 복도에 이끼·빛 버섯이 붙음)
- tw_boss     50층 붉은 보스 홀 (붉은 불빛, 실내)
- tw_top      100층 구름 위 꼭대기 (해질녘 금빛)
- tw_heart    문 안 수정 방 (차가운 파랑 + 가운데 금빛)
- tw_victory  결말 새벽빛 (분홍·금빛 해돋이, 광장·꼭대기에 씀)
키: gate_open (광장 탑 문 열림), moss (복도 이끼), no_glow (수정 방 금빛 끔). 룩 이름 + 키로 켤 수 있음 (예: tw_plaza+gate_open).

반짝임(깜빡임) 방지 규칙
- 면이 같은 평면에서 겹치는 곳 없음: 붙이는 부품은 0.04 이상 띄우거나 몸통 안으로 파묻어 교차시킨다.
- 가는 선·촘촘한 격자·작은 점 무늬 없음. 바닥 돌판은 1.8 크기 큰 판 + 넓은 줄눈(0.22), 무늬는 큰 노이즈만.
- 반투명 재질 없음 (불·수정·빛 띠는 밝은 발광 불투명, 안개는 룩의 거리 안개 haze 로만).
"""
import math

import bpy

import sets as S
from sets import Batch

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_DARK = [(0.0, "#0a0806"), (1.0, "#0a0806")]

S.LOOKS["tw_plaza"] = dict(        # 맑은 낮: 파란 하늘, 또렷한 해
    exposure=-0.12, sat=1.1, contrast=0.06, lift=(0.0, 0.0, 0.004),
    bloom=0.28, bloom_threshold=0.9, bloom_size=0.55,
    haze=dict(color="#cfe2f0", start=70.0, scale=220.0, max=0.78), dof=_DOF,
    sun=dict(energy=2.5, elev=52.0, az=-35.0, color="#fff4e0", angle=2.5),
    ambient=dict(color="#b0c4e8", strength=0.62),
    sky=[(0.0, "#dceef6"), (0.06, "#b4daf2"), (0.3, "#6cb2ec"), (0.8, "#3a86dc")],
    clouds=[(0.5, "#d6e4f0"), (0.75, "#ffffff")])
S.LOOKS["tw_dungeon"] = dict(      # 횃불 돌 복도: 주황빛 실내
    exposure=0.55, sat=1.04, contrast=0.08, lift=(0.012, 0.006, 0.0),
    bloom=0.38, bloom_threshold=0.84, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False),
    ambient=dict(color="#6a5040", strength=0.8), lights=1.0, night=True, no_stars=True,
    torch="#ffa040", torch_light=(1.0, 0.62, 0.3), sky=_DARK, clouds=_DARK)
S.LOOKS["tw_moss"] = dict(         # 이끼 동굴 층: 초록빛 실내
    exposure=0.55, sat=1.04, contrast=0.08, lift=(0.0, 0.01, 0.004),
    bloom=0.4, bloom_threshold=0.84, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False),
    ambient=dict(color="#3e6a4a", strength=0.85), lights=1.0, night=True, no_stars=True, moss=True,
    torch="#c8ff7a", torch_light=(0.62, 1.0, 0.45), sky=_DARK, clouds=_DARK)
S.LOOKS["tw_boss"] = dict(         # 50층 보스 홀: 붉은 불빛
    exposure=0.7, sat=1.04, contrast=0.08, lift=(0.012, 0.0, 0.0),
    bloom=0.42, bloom_threshold=0.82, bloom_size=0.6, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False),
    ambient=dict(color="#806058", strength=1.1), lights=1.0, night=True, no_stars=True,
    torch="#ff6a30", torch_light=(1.0, 0.42, 0.22), sky=_DARK, clouds=_DARK)
S.LOOKS["tw_top"] = dict(          # 100층 구름 위: 해질녘 금빛 (해는 -y 문 쪽 뒤에서 낮게 -> 인물 테두리 빛)
    exposure=0.08, sat=1.1, contrast=0.05, lift=(0.008, 0.004, 0.0),
    bloom=0.42, bloom_threshold=0.84, bloom_size=0.62,
    haze=dict(color="#f4c890", start=60.0, scale=200.0, max=0.7), dof=_DOF,
    sun=dict(energy=3.0, elev=14.0, az=-150.0, color="#ffc070", angle=2.5),
    ambient=dict(color="#c0a8c8", strength=0.72),
    sky=[(-0.3, "#ffe6b0"), (0.0, "#ffd28a"), (0.06, "#f6a86a"), (0.22, "#d8807a"), (0.55, "#7a6aa8"), (1.0, "#3a3a7a")],
    clouds=[(0.5, "#f0a888"), (0.75, "#ffe0b8")])
S.LOOKS["tw_heart"] = dict(        # 문 안 수정 방: 차가운 파랑 + 가운데 금빛
    exposure=0.45, sat=1.08, contrast=0.08, lift=(0.0, 0.004, 0.016),
    bloom=0.5, bloom_threshold=0.8, bloom_size=0.65, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False),
    ambient=dict(color="#4a68a8", strength=0.95), lights=1.0, night=True, no_stars=True,
    sky=[(0.0, "#060a18"), (1.0, "#060a18")], clouds=[(0.5, "#060a18"), (0.75, "#060a18")])
S.LOOKS["tw_victory"] = dict(      # 결말 새벽빛: 분홍·금빛 해돋이 (해는 +y 카메라 쪽 낮게 -> 얼굴에 빛)
    exposure=0.08, sat=1.1, contrast=0.05, lift=(0.006, 0.0, 0.006),
    bloom=0.45, bloom_threshold=0.84, bloom_size=0.65,
    haze=dict(color="#f6cdb4", start=60.0, scale=200.0, max=0.7), dof=_DOF,
    sun=dict(energy=2.6, elev=12.0, az=15.0, color="#ffd0a0", angle=2.5),
    ambient=dict(color="#b8a8d8", strength=0.66),
    sky=[(-0.3, "#ffeac0"), (0.0, "#ffe2b0"), (0.05, "#ffbc98"), (0.18, "#f498aa"), (0.45, "#9a8ad0"), (1.0, "#4a5aa0")],
    clouds=[(0.5, "#f8b0a8"), (0.75, "#fff0d8")])

STONE = ("#a49e92", "#988f84")
STONE_D = ("#5e5852", "#544e48")


def M(name, color, rough=0.6, spec=0.35):
    m = bpy.data.materials.get(name)
    return m if m is not None else S.mat(name, color, rough, spec=spec)


def _cached(name, fn):
    m = bpy.data.materials.get(name)
    return m if m is not None else fn()


def glow(color, strength=3.0):
    nm = "tw_glow_%s_%d" % (color.strip("#"), int(strength * 10))
    return _cached(nm, lambda: S.emit_mat(nm, color, strength))


def noise(name, c1, c2, scale=1.5, rough=0.85, bump=0.03, detail=2.0):
    return _cached(name, lambda: S._noise_mat(name, c1, c2, scale=scale, rough=rough, bump=bump, detail=detail))


def ground_mat(*a, **k):
    import gr_kit as G
    return G.ground_mat(*a, **k)


def ball(B, c, rx, ry, rz, material, seg=16, rings=9):
    import gm_kit as G
    G.ball(B, c, rx, ry, rz, material, seg, rings)


def lump(B, c, rx, ry, rz, material, rng, seg=12, rings=8, jit=0.12):
    import gr_kit as G
    G.lump(B, c, rx, ry, rz, material, rng, seg, rings, jit)


def cyl(B, p0, d, r, L, material, sides=12, r1=None):
    import cv_kit as CV
    CV.cyl(B, p0, d, r, L, material, sides, r1)


def lathe(B, x, y, z0, z1, rfn, material, sides=20, rings=16):
    import gr_kit as G
    G.lathe(B, x, y, z0, z1, rfn, material, sides, rings)


def hip_roof(B, cx, cy, z, w, d, h, material, **k):
    import gr_kit as G
    G.hip_roof(B, cx, cy, z, w, d, h, material, **k)


class SB(Batch):
    """매끈 음영 Batch (둥근 덩어리용)."""

    def build(self, shadows=True):
        obs = super().build(shadows)
        for ob in obs:
            for p in ob.data.polygons:
                p.use_smooth = True
        return obs


def text(body, loc, size, color, emit=0.0, yaw=0.0, extrude=0.06, align="CENTER"):
    import cyber_kit as C
    return C.text(body, loc, size, color, emit=emit, yaw=yaw, extrude=extrude, align=align)


def light(loc, color, energy, radius=0.6, shadow=False):
    L = bpy.data.lights.new("tw_light", "POINT")
    L.energy = energy
    L.color = S.hexcol(color)[:3] if isinstance(color, str) else color
    L.shadow_soft_size = radius
    L.use_shadow = shadow
    ob = bpy.data.objects.new("tw_light", L)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    return ob


def smooth01(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ 바닥
def disc(B, cx, cy, z_top, r, material, h=0.4, sides=64):
    """윗면이 z_top 인 둥근 판 (두께 h)."""
    B.cone((cx, cy, z_top - h), r, r, h, material, sides=sides)


def slab_floor(B, x0, x1, y0, y1, mats, rng, pitch=2.0, gap=0.22, skip=None, special=None, z_top=0.0):
    """큰 돌판 바닥: pitch 간격, 판 크기 pitch-gap (1.78 ≈ 1.8), 줄눈은 판 아래 어두운 바닥이 보임 (넓은 줄눈, 가는 선 없음).
    판 중심은 (x0 + pitch/2 + i*pitch, ...). special: {(i, j): material} 특정 판만 다른 재질. skip(cx, cy) -> True 면 비움.
    판 윗면은 모두 z_top (서로 닿지 않으니 겹침 없음), 아래는 z_top-0.5 까지 (줄눈 바닥 판과 교차)."""
    s = pitch - gap
    nx, ny = int(round((x1 - x0) / pitch)), int(round((y1 - y0) / pitch))
    for i in range(nx):
        for j in range(ny):
            cx, cy = x0 + pitch / 2 + i * pitch, y0 + pitch / 2 + j * pitch
            if skip and skip(cx, cy):
                continue
            m = (special or {}).get((round(cx, 2), round(cy, 2))) or mats[(i * 7 + j * 3 + rng.randint(0, 1)) % len(mats)]
            B.box((cx, cy, z_top - 0.25), (s, s, 0.5), m)


# ------------------------------------------------------------------ 횃불·불그릇
def wall_torch(B, x, y, z, nx, ny, lk, lp, wood=None, metal=None):
    """벽 횃불: 벽면 (x, y) 에서 법선 (nx, ny) 쪽으로 쇠 받침이 나오고, 굵은 자루 + 쇠 잔 + 두꺼운 불꽃(발광 불투명 원뿔 2개).
    lp 에 빛 자리 (x, y, z, energy) 추가."""
    wood = wood or M("tw_torch_wood", "#4e3626", 0.8)
    metal = metal or M("tw_iron", "#3a3a40", 0.45)
    fc = lk.get("torch", "#ffa040")
    B.box((x + nx * 0.2, y + ny * 0.2, z - 0.2), (0.5 if nx == 0 else 0.7, 0.5 if ny == 0 else 0.7, 0.9), metal)   # 벽 고정판 (벽 속으로 0.15 파묻힘)
    px, py = x + nx * 0.75, y + ny * 0.75
    cyl(B, (x + nx * 0.25, y + ny * 0.25, z - 0.55), (nx * 0.5, ny * 0.5, 1.0), 0.16, 1.2, wood, sides=8)
    B.cone((px, py, z + 0.42), 0.26, 0.36, 0.3, metal, sides=10)
    B.cone((px, py, z + 0.66), 0.3, 0.02, 0.95, glow(fc, 5.0), sides=10)
    B.cone((px, py, z + 0.72), 0.17, 0.02, 1.29, glow("#fff0b0", 6.0), sides=8, rot=0.3)   # 바깥 불꽃과 밑면 높이 다르게
    lp.append((px + nx * 0.6, py + ny * 0.6, z + 1.3, 140.0))


def brazier(B, x, y, lk, lp, h=2.2, r=0.9, metal=None):
    """세워 둔 불그릇: 굵은 다리 + 넓은 잔 + 큰 불꽃 덩어리 (발광 불투명)."""
    metal = metal or M("tw_iron", "#3a3a40", 0.45)
    fc = lk.get("torch", "#ffa040")
    B.cone((x, y, -0.05), 0.7, 0.35, 0.4, metal, sides=10)
    cyl(B, (x, y, 0.3), (0, 0, 1), 0.2, h - 0.5, metal, sides=8)
    B.cone((x, y, h - 0.25), r * 0.5, r, 0.55, metal, sides=12)
    B.cone((x, y, h + 0.25), r * 0.82, 0.05, 1.5, glow(fc, 5.0), sides=10)
    B.cone((x, y, h + 0.31), r * 0.5, 0.04, 2.04, glow("#fff0b0", 6.0), sides=8, rot=0.4)
    lp.append((x, y, h + 1.8, 260.0))


def lights(pts, color, radius=0.4, shadow=False):
    import ng_kit as N
    return N.lights(pts, color=color, radius=radius, shadow=shadow)


# ------------------------------------------------------------------ 돌벽·아치
def block_wall(B, x0, x1, y, z0, z1, mats, rng, face=1, depth=1.2, bh=1.6, bw=(2.6, 4.2), axis="x", skip=()):
    """큰 돌 블록 벽. axis="x": x0..x1 로 뻗고 안쪽 면 y, face=+1 이면 +y 를 봄.
    axis="y": 같은 인자를 y 방향으로 (x0..x1 이 y 구간, y 가 벽 안쪽 면의 x, face=+1 이면 +x 를 봄).
    블록끼리 0.12 틈 (뒤 어두운 심벽이 보임 = 넓은 줄눈), 블록 앞면은 0.04 씩 들쭉날쭉 (같은 평면 겹침 없음).
    skip: [(가운데, 반폭)] 벽 기둥이 설 자리. 그 구간에는 블록을 두지 않음 (기둥 옆면과 블록 끝면이 겹치지 않게)."""
    core = M("tw_wall_core", "#2e2a26", 0.95)

    def put(c, s, m):
        if axis == "y":
            B.box((c[1], c[0], c[2]), (s[1], s[0], s[2]), m)
        else:
            B.box(c, s, m)
    put(((x0 + x1) / 2, y - face * (depth / 2 + 0.25), (z0 + z1) / 2), (x1 - x0, depth, z1 - z0), core)
    z = z0
    row = 0
    while z < z1 - 0.01:
        h = min(bh, z1 - z)
        x = x0 - (bw[0] / 2 if row % 2 else 0.0)
        col = 0
        while x < x1 - 0.01:
            w = rng.uniform(*bw)
            segs = [(max(x, x0), min(x + w, x1))]
            for (c, hw) in skip:
                nxt = []
                for (xa, xb) in segs:
                    if xb <= c - hw or xa >= c + hw:
                        nxt.append((xa, xb))
                    else:
                        nxt += [s for s in ((xa, c - hw + 0.06), (c + hw - 0.06, xb)) if s[1] - s[0] > 0.3]
                segs = nxt
            mcol = mats[rng.randint(0, len(mats) - 1)]
            for (xa, xb) in segs:
                if xb - xa > 0.4:
                    out = 0.04 * ((row + col) % 3)
                    put(((xa + xb) / 2, y - face * (depth / 2 - out), z + h / 2), (xb - xa - 0.12, depth, h - 0.12), mcol)
            x += w
            col += 1
        z += h
        row += 1


def arch(B, cx, y, w, h, thick, material, depth=1.6, sides=14, z0=0.0):
    """둥근 아치 문틀: 양 기둥 + 반원 아치 돌 (쐐기 블록 sides 개). 통로 폭 w, 기둥 위 높이 h (아치 꼭대기 h + w/2).
    통로는 y 축 방향 (문틀 면이 ±y 를 봄). 쐐기 블록끼리는 맞닿는 면이 서로 반대를 봄 (같은 방향 겹침 없음)."""
    for sd in (-1, 1):
        B.box((cx + sd * (w / 2 + thick / 2), y, z0 + h / 2), (thick, depth - 0.1, h + 0.2), material)   # 윗면 h+0.1 (아치 돌 속), 앞뒤 면은 아치 돌보다 0.05 안
    r0, r1 = w / 2, w / 2 + thick
    for k in range(sides):
        a0 = math.pi * k / sides
        a1 = math.pi * (k + 1) / sides
        vs, fs = B.parts.setdefault(material, ([], []))
        o = len(vs)
        for (a, r) in ((a0, r0), (a1, r0), (a1, r1), (a0, r1)):
            for yy in (y - depth / 2, y + depth / 2):
                vs.append((cx + r * math.cos(a), yy, z0 + h + r * math.sin(a)))
        # 0:(a0,r0,-) 1:(a0,r0,+) 2:(a1,r0,-) 3:(a1,r0,+) 4:(a1,r1,-) 5:(a1,r1,+) 6:(a0,r1,-) 7:(a0,r1,+)
        for f in ((0, 2, 4, 6), (1, 7, 5, 3), (0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6), (6, 7, 1, 0)):
            fs.append(tuple(o + i for i in reversed(f)))                 # 면 방향: 바깥쪽


def ring_wall(B, R0, R1, z0, z1, material, a0=0.0, a1=2 * math.pi, sides=48):
    """둥근 벽 (안 반지름 R0, 바깥 R1) 각도 a0..a1 조각."""
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    n = max(2, int(round(sides * (a1 - a0) / (2 * math.pi))))
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        c, s = math.cos(a), math.sin(a)
        vs += [(R0 * c, R0 * s, z0), (R1 * c, R1 * s, z0), (R1 * c, R1 * s, z1), (R0 * c, R0 * s, z1)]
    for k in range(n):
        p, q = o + 4 * k, o + 4 * (k + 1)
        fs += [(p + 3, q + 3, q + 0, p + 0), (q + 1, q + 2, p + 2, p + 1), (p + 2, q + 2, q + 3, p + 3), (q + 0, q + 1, p + 1, p + 0)]
    fs.append((o + 1, o + 2, o + 3, o + 0))                       # 면 방향: 모두 바깥쪽
    fs.append((o + 4 * n + 3, o + 4 * n + 2, o + 4 * n + 1, o + 4 * n))


def dome(B, cx, cy, z0, R, H, material, sides=32, rings=8, inward=True):
    """반구 천장 (안쪽을 봄)."""
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    for i in range(rings + 1):
        t = (math.pi / 2) * i / rings
        r, z = R * math.cos(t), z0 + H * math.sin(t)
        for k in range(sides):
            a = 2 * math.pi * k / sides
            vs.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    for i in range(rings):
        for k in range(sides):
            k2 = (k + 1) % sides
            a, b = o + i * sides, o + (i + 1) * sides
            f = (a + k, a + k2, b + k2, b + k)
            fs.append(tuple(reversed(f)) if inward else f)


def crystal_cluster(B, x, y, z, s, material, rng, n=4, out=(0.0, 0.0)):
    """굵은 육각 수정 무더기 (밑이 파묻힘). out = 기울기 방향."""
    for k in range(n):
        a = rng.uniform(0, 6.28)
        d = (out[0] + math.cos(a) * 0.35, out[1] + math.sin(a) * 0.35, 1.0)
        L = rng.uniform(1.4, 2.6) * s
        cyl(B, (x + math.cos(a) * 0.4 * s, y + math.sin(a) * 0.4 * s, z - 0.3), d, rng.uniform(0.32, 0.5) * s, L, material, sides=6, r1=0.04 * s)


def cloud_puff(B, x, y, z, s, mats, rng):
    """구름 덩어리 (불투명 둥근 공 여럿, 서로 파묻힘)."""
    for k in range(6):
        a = rng.uniform(0, 6.28)
        r = rng.uniform(0.3, 1.0) * s
        rr = rng.uniform(0.7, 1.1) * s
        ball(B, (x + math.cos(a) * r * 1.6, y + math.sin(a) * r, z + rng.uniform(-0.1, 0.3) * s), rr * 1.3, rr, rr * 0.55,
             mats[k % len(mats)], 14, 7)
