# -*- coding: utf-8 -*-
"""15편 "NPC가 몰래 플레이어를 키우는 게임" 공용 부품 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK).

판타지 게임 속 시작 마을 "새싹 마을": 크림색 벽 + 주황·청록·보라 지붕의 동글동글한 집, 연한 돌바닥 광장, 가운데 빛나는
시작 지점 발판, 노점 상점, 대장간, 퀘스트 게시판, 분수. 실존 게임(로블록스·마인크래프트 등)의 로고·건물·아이템 모양을
따르지 않은 오리지널 구성. render/ 에 복사해서 setlib/gm_*.py 가 import 한다. import 되면 LOOKS 에 gm_ 룩을 등록한다.

반짝임(깜빡임) 방지 규칙:
- 면이 같은 평면에서 겹치는 곳 없음: 붙이는 부품은 0.04 이상 띄우거나, 아예 몸통 안으로 파묻어 교차시킨다.
- 바닥에 놓는 판은 바닥보다 0.04 이상 위 (윗면), 아랫면은 바닥 아래로 파묻음.
- 가는 선·촘촘한 격자 무늬 없음 (돌바닥 줄눈은 재질 얼룩으로만).
그림자 가장자리 또렷하게 (해 각도 0.8도), 배경 흐림 최소, 블룸 낮게.
"""
import math

import sets as S
from sets import Batch, emit_mat

M = S.mat
_DOF = ((18.0, 0.0), (10.0, 0.6), (5.5, 1.2))
_SKY_DAY = [(0.0, "#eaf4fc"), (0.15, "#bfe0f8"), (0.5, "#72b8f0"), (1.0, "#3e86dc")]

S.LOOKS["gm_day"] = dict(          # 맑은 낮: 파란 하늘, 뭉게구름, 따뜻한 해
    exposure=0.12, sat=1.06, contrast=0.06, lift=(0.006, 0.006, 0.01),
    bloom=0.2, bloom_threshold=0.92, bloom_size=0.5,
    haze=dict(color="#cfe2f4", start=50.0, scale=220.0, max=0.7), dof=_DOF,
    sun=dict(energy=3.5, elev=42.0, az=-35.0, color="#fff4e0", angle=0.8),
    ambient=dict(color="#bccce4", strength=0.78),
    sky=_SKY_DAY, clouds=[(0.4, "#eef4fa"), (0.8, "#ffffff")])
S.LOOKS["gm_sunset"] = dict(       # 노을 (로그아웃 시간, 새벽 마지막 도전)
    exposure=0.2, sat=1.02, contrast=0.07, lift=(0.008, 0.002, 0.01),
    bloom=0.26, bloom_threshold=0.9, bloom_size=0.5,
    haze=dict(color="#e8b090", start=50.0, scale=180.0, max=0.7), dof=_DOF,
    sun=dict(energy=2.7, elev=11.0, az=-55.0, color="#ffb47e", angle=0.8),
    ambient=dict(color="#a890b0", strength=0.72),
    sky=[(0.0, "#ffc08a"), (0.1, "#f49a7e"), (0.32, "#b07aa4"), (0.7, "#4a4478"), (1.0, "#22244e")],
    clouds=[(0.4, "#d48a86"), (0.8, "#ffd0a8")])
S.LOOKS["gm_night"] = dict(        # 밤: 쪽빛 하늘 + 따뜻한 가로등 (NPC들이 몰래 수다)
    exposure=0.55, sat=1.0, contrast=0.07, lift=(0.004, 0.004, 0.016),
    bloom=0.3, bloom_threshold=0.86, bloom_size=0.5,
    haze=dict(color="#2a3060", start=50.0, scale=200.0, max=0.6), dof=_DOF,
    sun=dict(energy=1.4, elev=42.0, az=30.0, color="#aab6ff", angle=0.8),
    ambient=dict(color="#6a6890", strength=0.85), lights=1.0, night=True,
    sky=[(0.0, "#2c2e60"), (0.3, "#1a1e48"), (1.0, "#0a0c24")], clouds=[(0.4, "#24284e"), (0.8, "#3a3e6a")])
S.LOOKS["gm_glitch"] = dict(       # 삭제 공지: 보랏빛 하늘 + 붉은 경고빛 (같은 밤)
    exposure=0.6, sat=0.98, contrast=0.08, lift=(0.012, 0.0, 0.02),
    bloom=0.32, bloom_threshold=0.84, bloom_size=0.55,
    haze=dict(color="#3a1e48", start=40.0, scale=160.0, max=0.65), dof=_DOF,
    sun=dict(energy=1.6, elev=40.0, az=20.0, color="#d0a0ff", angle=0.8),
    ambient=dict(color="#6a4a80", strength=0.9), lights=0.7, night=True, glitch=True,
    sky=[(0.0, "#5a1e4a"), (0.3, "#2e1640"), (1.0, "#0e0818")], clouds=[(0.4, "#3a1a3e"), (0.8, "#6a2a5a")])
S.LOOKS["gm_dungeon"] = dict(      # 숨겨진 던전: 푸른 수정빛 + 횃불 (실내)
    exposure=0.6, sat=1.02, contrast=0.08, lift=(0.004, 0.006, 0.018),
    bloom=0.32, bloom_threshold=0.84, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=0.8, shadow=False),
    ambient=dict(color="#4a5a88", strength=0.85), lights=1.0, night=True,
    sky=[(0.0, "#0a0c18"), (1.0, "#0a0c18")], clouds=[(0.5, "#0a0c18"), (0.75, "#0a0c18")])

CREAM = "#f2e6cc"
ROOFS = ("#e8803a", "#3aa8a0", "#8a6ac8", "#d85a5a", "#4a8ad8")


def _cached(name, fn):
    m = S.bpy.data.materials.get(name) if hasattr(S, "bpy") else None
    return m if m is not None else fn()


def plaza_stone():
    return S._noise_mat("gm_stone", "#d8d2c4", "#cfc8b8", scale=7.0, rough=0.8, bump=0.03, detail=2.0)


def grass():
    return S._noise_mat("gm_grass", "#6aae4a", "#78ba56", scale=10.0, rough=0.95, bump=0.06, detail=2.0)


def dirt():
    return S._noise_mat("gm_dirt", "#b89a6e", "#c4a87c", scale=8.0, rough=0.95, bump=0.04, detail=2.0)


def wood():
    return S._noise_mat("gm_wood", "#8a5a36", "#946440", scale=10.0, rough=0.75, bump=0.05)


def wood_dark():
    return M("gm_wood_dark", "#5a3a26", 0.8)


def wall():
    return S._noise_mat("gm_wall", CREAM, "#ece0c4", scale=6.0, rough=0.85, bump=0.02)


def rock():
    return S._noise_mat("gm_rock", "#7a7a84", "#868690", scale=4.0, rough=0.9, bump=0.12, detail=3.0)


def rock_dark():
    return S._noise_mat("gm_rockd", "#3a3c4a", "#44475a", scale=4.0, rough=0.9, bump=0.14, detail=3.0)


def lamp_mat(lk, color="#ffd890", strength=4.0):
    if lk.get("night"):
        return emit_mat("gm_lamp_on_%s" % color.strip("#"), color, strength)
    return M("gm_lamp_off_%s" % color.strip("#"), color, 0.4)


def glow(color, strength=3.0):
    return emit_mat("gm_glow_%s_%d" % (color.strip("#"), int(strength * 10)), color, strength)


def ball(B, c, rx, ry, rz, material, seg=16, rings=9):
    """둥근 덩어리 (타원체) 를 Batch 에 직접 추가 (잎 뭉치, 수풀, 언덕, 슬라임 같은 둥근 것)."""
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    vs.append((c[0], c[1], c[2] - rz))
    for i in range(1, rings):
        th = math.pi * i / rings
        z, r = -math.cos(th), math.sin(th)
        for k in range(seg):
            a = 2 * math.pi * k / seg
            vs.append((c[0] + rx * r * math.cos(a), c[1] + ry * r * math.sin(a), c[2] + rz * z))
    vs.append((c[0], c[1], c[2] + rz))
    top = len(vs) - 1
    for k in range(seg):
        fs.append((o, o + 1 + (k + 1) % seg, o + 1 + k))
    for i in range(rings - 2):
        b0 = o + 1 + i * seg
        b1 = b0 + seg
        for k in range(seg):
            k2 = (k + 1) % seg
            fs.append((b0 + k, b0 + k2, b1 + k2, b1 + k))
    last = o + 1 + (rings - 2) * seg
    for k in range(seg):
        fs.append((last + k, last + (k + 1) % seg, top))


# ------------------------------------------------------------------ 집, 나무, 소품
def house(B, x, y, yaw, w=7.0, d=6.0, h=4.6, roof=None, rng=None, lk=None, lp=None, door=True):
    """동글동글한 게임 마을 집: 크림 벽 + 나무 기둥 모서리 + 둥근 지붕(원뿔 4면) + 창 + 문 + 굴뚝."""
    lk = lk or {}
    roof = roof or ROOFS[int((x * 7 + y * 3)) % len(ROOFS)]
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def P(a, b, z):
        return (x + a * c - b * s, y + a * s + b * c, z)
    B.box((x, y, h / 2 - 0.1), (w, d, h + 0.2), wall(), yaw)
    for sa in (-1, 1):
        for sb in (-1, 1):
            B.box(P(sa * (w / 2 - 0.05), sb * (d / 2 - 0.05), h / 2 - 0.1), (0.5, 0.5, h + 0.2), wood(), yaw)
    B.box((x, y, h + 0.05), (w + 0.5, d + 0.5, 0.3), wood_dark(), yaw)
    rm = M("gm_roof_%s" % roof.strip("#"), roof, 0.6)
    B.cone((x, y, h + 0.17), max(w, d) * 0.78, 0.25, max(w, d) * 0.55, rm, sides=4, rot=math.radians(45 + yaw))
    B.box(P(w * 0.25, 0.0, h + max(w, d) * 0.3), (0.8, 0.8, 2.2), M("gm_chim", "#a0604a", 0.8), yaw)
    win = lamp_mat(lk, "#ffd68a", 2.5) if lk.get("night") else M("gm_win", "#7ab4d8", 0.2)
    for a in (-w * 0.28, w * 0.28):
        B.box(P(a, -d / 2 - 0.08, h * 0.58), (1.3, 0.2, 1.2), win, yaw)                  # 창 (벽에서 0.03 튀어나옴)
        B.box(P(a, -d / 2 - 0.12, h * 0.58 - 0.75), (1.6, 0.3, 0.2), wood_dark(), yaw)  # 창턱 (창보다 0.04 앞)
        if lp is not None and lk.get("night"):
            lp.append(P(a, -d / 2 - 1.0, h * 0.58) + (40.0,))
    if door:
        B.box(P(0, -d / 2 - 0.08, 1.15), (1.5, 0.2, 2.5), wood_dark(), yaw)
        B.box(P(0.45, -d / 2 - 0.2, 1.1), (0.16, 0.08, 0.16), M("gm_knob", "#d8b048", 0.3), yaw)


def tree(B, x, y, s=1.0, rng=None, col=None):
    """동그란 잎 뭉치 나무 (게임 느낌: 굵은 줄기 + 둥근 잎 덩어리 셋)."""
    tr = M("gm_trunk", "#7a5032", 0.9)
    cols = ("#4a9a44", "#56a84c", "#3e8a3c")
    k = int(abs(x * 13 + y * 7)) % 3
    lf = M("gm_leaf_%d" % k, col or cols[k], 0.9)
    B.cone((x, y, -0.1), 0.55 * s, 0.4 * s, 4.4 * s, tr, sides=8)
    for (dx, dy, z, r) in ((0, 0, 5.6, 2.5), (1.5, 0.5, 4.6, 1.8), (-1.4, -0.4, 4.8, 1.9)):
        ball(B, (x + dx * s, y + dy * s, z * s), r * s, r * s, r * 0.9 * s, lf, seg=14, rings=8)


def bush(B, x, y, r=1.2, col="#4e9a46"):
    m = M("gm_bush_%s" % col.strip("#"), col, 0.9)
    ball(B, (x, y, r * 0.35), r, r, r * 0.75, m, seg=12, rings=7)


def fence(B, x0, y0, x1, y1, h=1.3, step=2.2):
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(L / step))
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    for k in range(n + 1):
        t = k / n
        B.box((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, h / 2 - 0.1), (0.3, 0.3, h + 0.2), wood())
    for z in (h * 0.45, h * 0.85):
        B.box(((x0 + x1) / 2, (y0 + y1) / 2, z), (L, 0.16, 0.18), wood_dark(), yaw)


def lamp_post(B, x, y, lk, lp=None, h=4.2):
    B.cone((x, y, -0.1), 0.18, 0.14, h, M("gm_post", "#3a3a44", 0.5), sides=8)
    B.box((x, y, h + 0.25), (0.7, 0.7, 0.7), lamp_mat(lk, "#ffd890", 5.0))
    B.cone((x, y, h + 0.58), 0.6, 0.1, 0.4, M("gm_post", "#3a3a44", 0.5), sides=4, rot=math.radians(45))
    if lp is not None and lk.get("night"):
        lp.append((x, y, h - 0.4, 120.0))


def crate(B, x, y, s=1.2, yaw=0.0, z=0.0):
    B.box((x, y, z + s / 2 - 0.05), (s, s, s), wood(), yaw)
    B.box((x, y, z + s / 2 - 0.05), (s + 0.08, s * 0.25, s + 0.08), wood_dark(), yaw)   # 띠 (상자보다 0.04 밖)


def barrel(B, x, y, r=0.6, h=1.4):
    B.cone((x, y, -0.05), r, r, h, wood(), sides=14)
    for z in (0.25, h - 0.35):
        B.cone((x, y, z), r + 0.05, r + 0.05, 0.12, M("gm_hoop", "#4a4a52", 0.4), sides=14)


def crystal(B, x, y, s=1.0, col="#7ad8ff", tilt=0.0, z=0.0):
    m = glow(col, 2.4)
    B.cone((x, y, z - 0.2), 0.5 * s, 0.05 * s, 2.6 * s, m, sides=6, rot=tilt)


def torch(B, x, y, z, lk, lp=None):
    B.box((x, y, z - 0.5), (0.25, 0.25, 1.2), wood_dark())
    B.cone((x, y, z + 0.05), 0.28, 0.32, 0.25, M("gm_torch_cup", "#4a4a52", 0.5), sides=8)
    B.cone((x, y, z + 0.28), 0.24, 0.02, 0.7, glow("#ffa040", 5.0), sides=8)
    if lp is not None:
        lp.append((x, y, z + 0.8, 90.0))


def banner(B, x, y, col="#d8443a", h=7.0, yaw=0.0):
    B.cone((x, y, -0.1), 0.15, 0.12, h, M("gm_pole", "#c8c0a8", 0.5), sides=8)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    B.box((x + 0.95 * c, y + 0.95 * s, h - 1.6), (1.7, 0.08, 2.6), M("gm_ban_%s" % col.strip("#"), col, 0.7), yaw)


def lights(pts, color=(1.0, 0.72, 0.4), radius=0.3, shadow=False):
    import ng_kit as N
    return N.lights(pts, color=color, radius=radius, shadow=shadow)


def text(body, loc, size, color, emit=3.0, yaw=0.0, extrude=0.04):
    import cyber_kit as C
    return C.text(body, loc, size, color, emit=emit, yaw=yaw, extrude=extrude)


def far_hills(B, rng, y0=-70.0, span=260.0, col="#5a9a50"):
    m = M("gm_hill_%s" % col.strip("#"), col, 0.95)
    for k in range(14):
        x = -span / 2 + k * span / 13 + rng.uniform(-6, 6)
        r = rng.uniform(22, 36)
        B.cone((x, y0 - rng.uniform(0, 30), -r * 0.6), r, r * 0.3, r * 1.1, m, sides=14)
