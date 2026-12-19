# -*- coding: utf-8 -*-
"""13편 "운무곡의 유망주 닌자" 공용 부품 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK).

구름 위 절벽 마을 운무곡: 붉은 갈색 나무 기둥, 창호지 벽, 쪽빛 기와 지붕(두 겹 처마), 지붕마다 바람개비,
돌 광장, 등불 줄, 절벽 난간 너머 구름 바다와 바위 봉우리, 먼 폭포. 실존 작품의 마을 모양을 따르지 않은 오리지널 구성.
render/ 에 복사해서 setlib/nj_*.py 가 import 한다. import 되면 LOOKS 에 nj_ 룩을 등록한다.
그림자 가장자리 또렷하게 (해/달 각도 0.8도), 배경 흐림 최소, 블룸 낮게 (코르소 규칙).
"""
import math

import sets as S
from sets import Batch, emit_mat, mat

M = S.mat
_DOF = ((18.0, 0.0), (10.0, 0.6), (5.5, 1.2))

S.LOOKS["nj_day"] = dict(          # 맑은 낮: 구름 바다 위 파란 하늘, 따뜻한 해
    exposure=0.1, sat=1.02, contrast=0.06, lift=(0.006, 0.006, 0.01),
    bloom=0.22, bloom_threshold=0.92, bloom_size=0.5,
    haze=dict(color="#c8daf0", start=40.0, scale=200.0, max=0.75), dof=_DOF,
    sun=dict(energy=3.4, elev=40.0, az=-35.0, color="#fff2dc", angle=0.8),
    ambient=dict(color="#b8c8e0", strength=0.75),
    sky=[(0.0, "#e8f2fa"), (0.15, "#b8d8f4"), (0.5, "#6aaee8"), (1.0, "#3a7ad0")], clouds=[(0.4, "#e8f0f8"), (0.8, "#ffffff")])
S.LOOKS["nj_dusk"] = dict(         # 노을: 주황 해가 구름 바다에 낮게
    exposure=0.2, sat=1.0, contrast=0.07, lift=(0.008, 0.002, 0.01),
    bloom=0.26, bloom_threshold=0.9, bloom_size=0.5,
    haze=dict(color="#e0a888", start=40.0, scale=160.0, max=0.75), dof=_DOF,
    sun=dict(energy=2.6, elev=9.0, az=-55.0, color="#ffb07a", angle=0.8),
    ambient=dict(color="#9a8aa8", strength=0.65),
    sky=[(0.0, "#ffb880"), (0.1, "#f0907a"), (0.32, "#a06a98"), (0.7, "#3e3a6e"), (1.0, "#1e2048")],
    clouds=[(0.4, "#c87a7a"), (0.8, "#ffc8a0")])
S.LOOKS["nj_fest"] = dict(         # 등불 축제 밤: 짙은 쪽빛 하늘 + 따뜻한 등불이 얼굴을 밝힘
    exposure=0.5, sat=1.0, contrast=0.07, lift=(0.004, 0.004, 0.016),
    bloom=0.3, bloom_threshold=0.86, bloom_size=0.5,
    haze=dict(color="#2a3058", start=50.0, scale=200.0, max=0.6), dof=_DOF,
    sun=dict(energy=1.3, elev=40.0, az=30.0, color="#a8b4ff", angle=0.8),
    ambient=dict(color="#6a6088", strength=0.8), lights=1.0, night=True,
    sky=[(0.0, "#2a2a5a"), (0.3, "#1a1c44"), (1.0, "#0a0c22")], clouds=[(0.4, "#22244a"), (0.8, "#3a3a66")])
S.LOOKS["nj_dark"] = dict(         # 등불이 꺼진 밤: 차가운 보랏빛 어둠 (흑무)
    exposure=0.75, sat=0.9, contrast=0.09, lift=(0.004, 0.0, 0.02),
    bloom=0.3, bloom_threshold=0.86, bloom_size=0.55,
    haze=dict(color="#2a2236", start=35.0, scale=150.0, max=0.7), dof=_DOF,
    sun=dict(energy=1.5, elev=42.0, az=25.0, color="#b0a8ff", angle=0.8),
    ambient=dict(color="#4a4070", strength=0.8), lights=0.25, night=True, lanterns_off=True,
    sky=[(0.0, "#2a1a32"), (0.3, "#181226"), (1.0, "#08060e")], clouds=[(0.4, "#2a2034"), (0.8, "#3a2e48")])
S.LOOKS["nj_awake"] = dict(        # 각성: 같은 밤, 푸른 바람빛이 마을을 채움
    exposure=0.55, sat=1.0, contrast=0.07, lift=(0.0, 0.006, 0.02),
    bloom=0.36, bloom_threshold=0.82, bloom_size=0.6,
    haze=dict(color="#2a5a88", start=40.0, scale=160.0, max=0.65), dof=_DOF,
    sun=dict(energy=1.8, elev=45.0, az=20.0, color="#bfeaff", angle=0.8),
    ambient=dict(color="#4a7aa8", strength=0.85), lights=0.6, night=True, lanterns_off=True,
    sky=[(0.0, "#3a7ab8"), (0.25, "#1e4a80"), (1.0, "#0a1a3a")], clouds=[(0.4, "#2a5a90"), (0.8, "#8fd4ff")])
S.LOOKS["nj_dawn"] = dict(         # 다음 날 아침: 분홍빛 해돋이, 구름 바다
    exposure=0.15, sat=1.0, contrast=0.06, lift=(0.008, 0.006, 0.008),
    bloom=0.26, bloom_threshold=0.9, bloom_size=0.5,
    haze=dict(color="#f0d4d0", start=40.0, scale=180.0, max=0.7), dof=_DOF,
    sun=dict(energy=3.0, elev=12.0, az=-40.0, color="#ffd4b0", angle=0.8),
    ambient=dict(color="#c8c0d8", strength=0.8),
    sky=[(0.0, "#ffd0a8"), (0.12, "#f4b8c0"), (0.45, "#a8c4ec"), (1.0, "#6a94d8")], clouds=[(0.4, "#f8e0e4"), (0.8, "#ffffff")])

WOOD = "#6a3424"        # 붉은 갈색 기둥
WOOD2 = "#4a2a1e"
ROOF = "#2e3a52"        # 쪽빛 기와
ROOF2 = "#3a4864"
PAPER = "#f0e6cc"


def wood():
    return S._noise_mat("nj_wood", "#6a3424", "#743c2a", scale=10.0, rough=0.7, bump=0.08)


def wood_dark():
    return S._noise_mat("nj_wood_d", "#3e2418", "#48291c", scale=10.0, rough=0.75, bump=0.08)


def plank():
    return S._noise_mat("nj_plank", "#9a7048", "#a87c52", scale=12.0, rough=0.8, bump=0.06)


def stone():
    return S._noise_mat("nj_stone", "#8a8680", "#96918a", scale=7.0, rough=0.95, bump=0.2)


def rock():
    return S._noise_mat("nj_rock", "#6e6a68", "#7c7672", scale=3.0, rough=0.95, bump=0.35)


def rock_far():
    return S._noise_mat("nj_rockf", "#7e8494", "#8a90a0", scale=2.0, rough=0.95, bump=0.1)


def plaza():
    return S._brick_mat("nj_plaza", "#b0aaa0", "#bcb5aa", "#7e7870", scale=0.16)


def roof_tile():
    return S._noise_mat("nj_roof", ROOF, ROOF2, scale=18.0, rough=0.7, bump=0.15)


def paper(night=False, lit=True):
    if night and lit:
        return emit_mat("nj_paper_lit", "#ffcc88", 1.6)
    return M("nj_paper", PAPER, 0.85)


def leaf():
    return S._noise_mat("nj_leaf", "#3e6a34", "#4a7a3c", scale=6.0, rough=0.9, bump=0.1)


def house(B, x, y, yaw, w=7.0, d=6.0, h=4.2, floors=1, night=False, lit=True, lp=None, roof_col=None):
    """운무곡 집: 돌 기단 + 붉은 기둥 + 창호 살 벽 + 두 겹 처마 쪽빛 지붕. 정면이 로컬 -y."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def P(lx, ly, lz):
        return (x + lx * c - ly * s, y + lx * s + ly * c, lz)
    wd, wdd = wood(), wood_dark()
    rf = roof_tile() if roof_col is None else M("nj_roofc_%s" % roof_col.strip("#"), roof_col, 0.7)
    B.box(P(0, 0, 0.35), (w + 0.8, d + 0.8, 0.7), stone(), yaw)                                 # 기단
    B.box(P(0, -d / 2 - 0.9, 0.18), (w * 0.4, 1.2, 0.36), stone(), yaw)                          # 계단
    z0 = 0.7
    for f in range(floors):
        fw, fd = w - f * 1.6, d - f * 1.4
        hh = h if f == 0 else h * 0.75
        B.box(P(0, 0, z0 + hh / 2), (fw - 0.3, fd - 0.3, hh), paper(night, lit), yaw)               # 창호지 벽
        n = 4 if fw > 6 else 3
        for i in range(n + 1):                                                                    # 기둥
            lx = -fw / 2 + fw * i / n
            for ly in (-fd / 2, fd / 2):
                B.box(P(lx, ly, z0 + hh / 2), (0.36, 0.36, hh), wd, yaw)
        for ly in (-fd / 2, fd / 2):
            for zz in (z0 + 0.15, z0 + hh - 0.15):
                B.box(P(0, ly, zz), (fw + 0.2, 0.3, 0.3), wd, yaw)
        for lx in (-fw / 2, fw / 2):
            for zz in (z0 + 0.15, z0 + hh - 0.15):
                B.box(P(lx, 0, zz), (0.3, fd + 0.2, 0.3), wd, yaw)
        for i in range(n):                                                                        # 창살 (정면)
            cx = -fw / 2 + fw * (i + 0.5) / n
            cw = fw / n - 0.4
            for k in range(1, 4):
                B.box(P(cx - cw / 2 + cw * k / 4, -fd / 2 + 0.12, z0 + hh * 0.55), (0.06, 0.06, hh * 0.7), wdd, yaw)
            for k in range(1, 4):
                B.box(P(cx, -fd / 2 + 0.12, z0 + hh * 0.2 + hh * 0.7 * k / 4), (cw, 0.06, 0.06), wdd, yaw)
        if f == 0:
            B.box(P(0, -fd / 2 + 0.1, z0 + hh * 0.42), (fw / n - 0.5, 0.12, hh * 0.8), wdd, yaw)       # 미닫이 문
        # 처마 지붕 (사방 경사 + 살짝 들린 모서리)
        zr = z0 + hh
        ow, od = fw + 2.4, fd + 2.4
        B.cone(P(0, 0, zr), max(ow, od) * 0.72, max(ow, od) * 0.72 * 0.35, 1.6 if f < floors - 1 else 2.4, rf, sides=4,
               rot=math.radians(45 + yaw))
        B.box(P(0, 0, zr + 0.05), (ow, od, 0.22), wdd, yaw)                                         # 처마 판
        for sx in (-1, 1):
            for sy in (-1, 1):
                B.box(P(sx * (ow / 2 - 0.1), sy * (od / 2 - 0.1), zr + 0.35), (0.5, 0.5, 0.25), wdd, yaw)
        z0 = zr + (1.0 if f < floors - 1 else 0.0)
    top = z0 + 2.3
    B.box(P(0, 0, top), (w * 0.5, 0.45, 0.4), M("nj_ridge", "#1e2638", 0.7), yaw)                    # 용마루
    if lp is not None and night and lit:
        lp.append(P(0, -d / 2 - 1.6, 2.6) + (90.0,))
    return P(0, 0, top + 0.3)


def railing(B, x0, y0, x1, y1, h=1.3, step=2.0):
    """나무 난간 (기둥 + 가로대 둘)."""
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(L / step))
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    wd = wood()
    for i in range(n + 1):
        t = i / n
        B.box((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, h / 2), (0.28, 0.28, h), wd)
    for zz in (h * 0.55, h - 0.08):
        B.box(((x0 + x1) / 2, (y0 + y1) / 2, zz), (L, 0.16, 0.16), wd, yaw)


def lantern_string(B, x0, y0, x1, y1, z, n=7, night=False, lit=True, sag=1.0, lp=None, cols=("#d8402e", "#f0e2c0")):
    """등불 줄: 팽팽한 줄 + 짧은 끈에 매단 둥근 종이 등불 (밤에 켜짐)."""
    rope = M("nj_rope", "#2a2018", 0.9)
    L = math.hypot(x1 - x0, y1 - y0)
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    B.box(((x0 + x1) / 2, (y0 + y1) / 2, z), (L, 0.06, 0.06), rope, yaw)
    for i in range(n):
        t = (i + 1) / (n + 1)
        drop = 0.5 + sag * 0.6 * (1 - abs(2 * t - 1))
        x, y, zz = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z - drop - 0.55
        B.box((x, y, z - drop / 2), (0.04, 0.04, drop), rope)
        col = cols[i % len(cols)]
        body = emit_mat("nj_lant_%s" % col.strip("#"), col, 2.6) if (night and lit) else M("nj_lantd_%s" % col.strip("#"), col, 0.8)
        B.cone((x, y, zz - 0.42), 0.3, 0.45, 0.42, body, sides=14)
        B.cone((x, y, zz), 0.45, 0.3, 0.42, body, sides=14)
        B.cone((x, y, zz + 0.4), 0.22, 0.22, 0.1, M("nj_lcap", "#1a1414", 0.7), sides=14)
        B.cone((x, y, zz - 0.5), 0.22, 0.22, 0.09, M("nj_lcap", "#1a1414", 0.7), sides=14)
        if lp is not None and night and lit and i % 2 == 0:
            lp.append((x, y, zz - 0.2, 40.0))


def pinwheel_pole(B, x, y, h=5.0):
    """바람개비를 꽂는 장대 (바람개비 자체는 소품 pinwheel_big 으로 빙글 돈다)."""
    B.box((x, y, h / 2), (0.22, 0.22, h), wood_dark())
    return (x, y, h + 0.1)


def pinwheel_tower(B, x, y, h=16.0):
    """마을의 상징: 높은 나무 탑 (꼭대기 큰 바람개비 자리). 반환: 바람개비 중심."""
    wd = wood()
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((x + sx * 1.4, y + sy * 1.4, h / 2), (0.45, 0.45, h), wd)
    for z in range(2, int(h), 3):
        B.box((x, y - 1.4, z), (3.2, 0.25, 0.25), wd)
        B.box((x, y + 1.4, z), (3.2, 0.25, 0.25), wd)
        B.box((x - 1.4, y, z), (0.25, 3.2, 0.25), wd)
        B.box((x + 1.4, y, z), (0.25, 3.2, 0.25), wd)
    B.box((x, y, h + 0.2), (4.2, 4.2, 0.4), wood_dark())
    B.cone((x, y, h + 0.4), 3.2, 0.6, 2.0, roof_tile(), sides=4, rot=math.radians(45))
    return (x, y + 2.6, h - 1.0)


def spire(B, x, y, r, h, z0=-60.0, top=True, rng=None):
    """구름 바다에서 솟은 바위 봉우리: 층층이 어긋난 바위 덩어리 + 꼭대기 초록 숲과 소나무."""
    import random as _r
    rng = rng or _r.Random(int(x * 7 + y * 13))
    rk, rk2 = rock_far(), S._noise_mat("nj_rockf2", "#6e7484", "#7a8090", scale=2.0, rough=0.95, bump=0.1)
    n = 5
    z = z0
    cx, cy = x, y
    for i in range(n):
        seg_h = h / n
        rr = r * (1.0 - 0.1 * i) * rng.uniform(0.9, 1.1)
        cx += rng.uniform(-0.12, 0.12) * r
        cy += rng.uniform(-0.12, 0.12) * r
        B.cone((cx, cy, z), rr, rr * 0.9, seg_h + 0.5, rk if i % 2 else rk2, sides=9, rot=rng.uniform(0, 3))
        z += seg_h
    grn = M("nj_spire_moss", "#4e7a4a", 0.95)
    B.cone((cx, cy, z - 0.2), r * 0.62, r * 0.35, r * 0.25, grn, sides=9)
    if top:
        lf, lf2 = M("nj_pine_far", "#2e5a3e", 0.95), M("nj_pine_far2", "#3a6a48", 0.95)
        for k in range(4):
            a = k * 1.7 + rng.uniform(0, 1)
            px, py = cx + math.cos(a) * r * 0.3, cy + math.sin(a) * r * 0.3
            B.cone((px, py, z), r * 0.04, r * 0.03, r * 0.35, M("nj_pine_tr", "#5a3a2a", 0.9), sides=6)
            for j in range(3):
                B.cone((px, py, z + r * (0.18 + j * 0.13)), r * (0.24 - j * 0.06), r * (0.2 - j * 0.05), r * 0.1,
                       lf if j % 2 else lf2, sides=9)


def cloud_sea(B, rng, y0=-30.0, z=-30.0, span=500.0, depth=600.0):
    """구름 바다: 흰 바닥 판 + 납작하게 부푼 구름 덩어리 + 부드러운 안개 카드 (cloud_fog() 로 따로)."""
    cl = M("nj_cloud", "#f6f8fc", 0.95)
    cl2 = M("nj_cloud2", "#e6ecf4", 0.95)
    B.box((0, y0 - depth / 2, z - 2), (span * 2, depth, 2), cl2)
    for _ in range(140):
        x = rng.uniform(-span, span)
        y = rng.uniform(y0 - depth, y0 - 6)
        r = rng.uniform(10, 30)
        for j in range(3):
            B.cone((x + rng.uniform(-r, r) * 0.5, y + rng.uniform(-r, r) * 0.4, z - 1.5), r * rng.uniform(0.5, 0.8),
                   r * 0.25, r * rng.uniform(0.18, 0.3), cl if rng.random() < 0.6 else cl2, sides=16)


def cloud_fog(rng, y0=-30.0, z=-28.0, night=False):
    import ng_kit as N
    N.fog_field(rng, -160, 160, y0 - 200, y0 - 4, n=14, hmin=6.0, hmax=12.0, density=0.5,
                color="#3a3e5a" if night else "#f4f6fa", z=z, emit=0.15 if night else 0.6)


def waterfall(B, x, y, z_top, z_bot, w=6.0, glow=0.5):
    """멀리 절벽의 폭포 (하얀 물줄기 띠 + 아래 물보라)."""
    wf = emit_mat("nj_fall", "#eef6ff", glow)
    wf2 = M("nj_fall2", "#cfe2f2", 0.2)
    H = z_top - z_bot
    B.box((x, y, (z_top + z_bot) / 2), (w, 0.6, H), wf2)
    for k in range(5):
        B.box((x - w / 2 + w * (k + 0.5) / 5, y + 0.35, (z_top + z_bot) / 2), (w / 9, 0.2, H), wf)
    for k in range(6):
        B.cone((x + (k - 2.5) * w * 0.28, y + 1.5 + (k % 2) * 1.2, z_bot - 0.2), w * 0.32, w * 0.22, w * 0.14,
               M("nj_mist", "#f4f8fc", 0.95), sides=14)


def pine(B, x, y, s=1.0):
    """절벽 소나무 (옆으로 뻗은 층층 잎)."""
    tr = M("nj_pine_tr", "#5a3a2a", 0.9)
    lf = M("nj_pine_lf", "#2e5a3a", 0.9)
    lf2 = M("nj_pine_lf2", "#3a6a44", 0.9)
    B.cone((x, y, 0), 0.4 * s, 0.25 * s, 6.0 * s, tr, sides=7)
    for j, (dx, z, r) in enumerate(((1.2, 3.6, 2.2), (-1.0, 4.8, 1.8), (0.6, 5.9, 1.5), (0.0, 6.8, 1.0))):
        B.cone((x + dx * s, y, z * s), r * s, r * 0.85 * s, 0.7 * s, lf if j % 2 else lf2, sides=9)


def lights(pts, color=(1.0, 0.68, 0.36), radius=0.3, shadow=False):
    import ng_kit as N
    N.lights(pts, color=color, radius=radius, shadow=shadow)
