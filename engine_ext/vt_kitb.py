# -*- coding: utf-8 -*-
"""40편 "도둑 100명이 갇힌 금고" 세트B(친구 집 골목·회상 지붕)와 도둑 무리·나무문 소품 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 지어낸 동화풍 도시, 글씨·상표 없음.

render/ 에 복사해서 setlib/vt_alley·vt_roof 가 import 한다. import 되면 LOOKS 에 룩을 등록한다. (fk_kita, fk_kitc, kw_kita, yg_kita 필요)
룩: vt_alley_eve vt_alley_gold / vt_roof_night
소품 (kingdom_props 끝에서 BUILDERS / SIZES 에 합침): vt_crowd vt_crowd_look vt_crowd_sleep vt_crowd_cry vt_crowd_wide / vt_hdoor vt_hdoor_open vt_hdoor_opened
움직임은 48프레임 반복 드라이버, 문 열림만 1→30 키프레임.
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
_EVE = [(-0.2, "#f6b49c"), (0.0, "#f0a49c"), (0.08, "#d58cac"), (0.24, "#9a74b8"), (0.5, "#6456a0"), (1.0, "#3c3a7c")]
for _n, _e, _amb in (("eve", 0.12, "#a596d2"), ("gold", 0.12, "#b8a0c8")):
    S.LOOKS["vt_alley_" + _n] = dict(
        exposure=_e, sat=1.06, contrast=0.05, lift=(0.008, 0.003, 0.008), bloom=0.36, bloom_threshold=0.88, bloom_size=0.6,
        haze=dict(color="#b48ab4", start=34.0, scale=150.0, max=0.66), dof=_DOF, no_stars=True, night=True, lights=1.0, vt=_n,
        sun=dict(energy=1.25, elev=38.0, az=42.0, color="#ffd2c0", angle=8.0), ambient=dict(color=_amb, strength=0.7),
        sky=_EVE, clouds=[(0.5, "#c880a8"), (0.78, "#ffc0a8")])
S.LOOKS["vt_roof_night"] = dict(
    exposure=0.2, sat=1.04, contrast=0.05, lift=(0.0, 0.003, 0.014), bloom=0.4, bloom_threshold=0.86, bloom_size=0.6,
    haze=dict(color="#3f5a94", start=30.0, scale=170.0, max=0.7), dof=_DOF, no_stars=True, night=True, lights=1.0, vt="night",
    sun=dict(energy=1.7, elev=48.0, az=34.0, color="#d4e0ff", angle=5.0), ambient=dict(color="#7c92cc", strength=0.66),
    sky=[(-0.2, "#5a78b4"), (0.0, "#4e6cac"), (0.1, "#3a5494"), (0.35, "#263a74"), (1.0, "#16224e")], clouds=[(0.5, "#35508e"), (0.78, "#5672ae")])


# ------------------------------------------------------------------ 집
def slab(B, pts, y0, y1, m):
    """(x, z) 외곽을 y0→y1 로 뽑은 판 (앞면 +y)."""
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) > 0:
        pts = pts[::-1]
    K.loft(B, [[(x, y0, z) for x, z in pts], [(x, y1, z) for x, z in pts]], m)


def arch(cx, z0, w, h, n=18):
    """위가 둥근 창 모양 외곽."""
    r = w / 2
    return [(cx + r, z0), (cx + r, z0 + h - r)] + [(cx + r * math.cos(math.pi * i / n), z0 + h - r + r * math.sin(math.pi * i / n)) for i in range(1, n)] + [(cx - r, z0 + h - r), (cx - r, z0)]


def window(B, cx, y, z0, w, h, frame, lit, box=None, shutter=None):
    """둥근 머리 창: 굵은 테, 노란 불빛, 굵은 십자 살, 꽃 상자. 벽면 y 에서 +y 로 도드라짐."""
    slab(B, arch(cx, z0 - 0.18, w + 0.44, h + 0.4), y - 0.2, y + 0.16, frame)
    slab(B, arch(cx, z0, w, h), y - 0.1, y + 0.24, lit)
    A.plate(B, (cx, y + 0.1, z0 + h / 2 - 0.02), 0.17, h - 0.06, 0.24, frame, 0.05, 0.03, "y+")
    A.plate(B, (cx, y + 0.1, z0 + h * 0.46), w - 0.04, 0.17, 0.2, frame, 0.05, 0.03, "y+")
    A.plate(B, (cx, y + 0.2, z0 - 0.34), w + 0.7, 0.62, 0.24, frame, 0.08, 0.05)
    if shutter:
        for s in (-1, 1):
            A.plate(B, (cx + s * (w / 2 + 0.66), y - 0.05, z0 + h * 0.46), 0.74, h * 0.94, 0.2, shutter, 0.12, 0.05, "y+")
    if box:
        A.plate(B, (cx, y + 0.42, z0 - 0.62), w + 0.3, 0.6, 0.52, P("#9a5f3c", 0.8, 0.1), 0.08, 0.06)
        n = max(3, int(w / 0.42))
        for i in range(n):
            u = cx - w / 2 + 0.1 + (w - 0.2) * i / (n - 1)
            K.ball(B, (u, y + 0.44, z0 - 0.02 + 0.06 * (i % 2)), 0.27, 0.25, 0.24, P("#5a9a58", 0.85, 0.08), 16, 10)
            K.ball(B, (u, y + 0.6, z0 + 0.14 + 0.07 * (i % 2)), 0.17, 0.15, 0.17, P(box[i % len(box)], 0.75, 0.1), 16, 10)


def gable(B, w, d, h, rise, roof, trim, over=0.8, rows=5):
    """가파른 박공지붕 (용마루가 x 방향): 넓은 기와 단이 겹겹이, 처마는 살짝 들림."""
    hd = d / 2 + over
    f = lambda t: h - 0.35 + (rise + 0.35) * (0.86 * t + 0.14 * t * t) + 0.35 * (1 - t) ** 3            # noqa: E731  (t 0=처마, 1=용마루)
    x = w / 2 + 0.55
    for s in (-1, 1):
        for j in range(rows):
            t0, t1 = j / rows, min(1.0, (j + 1.25) / rows)
            y0, y1, z0, z1 = s * hd * (1 - t0), s * hd * (1 - t1), f(t0), f(t1)
            sec = [(y0, z0 + 0.12), (y0, z0 + 0.5), (y1, z1 + 0.2), (y1, z1 - 0.1)]
            if s < 0:
                sec = sec[::-1]
            K.loft(B, [[(xx, a, b) for a, b in sec] for xx in (-x - 0.02 * (j % 2), x + 0.02 * (j % 2))], roof)
    K.capsule(B, (-x - 0.1, 0, f(1.0) + 0.3), (x + 0.1, 0, f(1.0) + 0.3), 0.32, trim, 18)


def house(name, x, y, z, yaw, w, d, h, wall, roof, seed=0, rise=None, floors=1, lit="#ffd56e", e=1.5, door=True, chim=True):
    """동화풍 작은 집: 회벽, 굵은 나무 띠, 둥근 창, 겹친 기와. 앞은 +y."""
    wl, tr, rf = P(wall, 0.93, 0.05), P("#7a4f42", 0.8, 0.1), P(roof, 0.8, 0.12)
    rise = rise or d * 0.75
    gl, off = K.glow(lit, e), P("#5a6a98", 0.5, 0.3)
    B = SB(name)
    A.plate(B, (0, 0, -4.0), w, d, h + 4.0, wl, 0.08, 0.04)
    for s in (-1, 1):                                                     # 처마 밑 막음
        A.plate(B, (0, s * (d / 2 - 0.36), h - 0.12), w - 0.12, 0.6, 0.8, wl, 0.05, 0.03)
    for s in (-1, 1):                                                     # 박공 벽
        pts = [(-d / 2 + 0.05, h - 0.1), (d / 2 - 0.05, h - 0.1), (0.0, h + rise * 0.93)]
        rows = [[(xx, a, b) for a, b in pts] for xx in (s * (w / 2 - 0.4), s * (w / 2))]
        K.loft(B, rows, wl)
    A.plate(B, (0, 0, -4.0), w + 0.5, d + 0.5, 4.9, P("#9a8c94", 0.95, 0.04), 0.1, 0.08)
    for q in range(1, floors + 1):
        A.plate(B, (0, d / 2 - 0.1, h * q / floors - 0.28), w + 0.2, 0.42, 0.34, tr, 0.08, 0.05, "y+")
    for s in (-1, 1):
        A.plate(B, (s * (w / 2 - 0.16), d / 2 - 0.1, h / 2 + 0.3), 0.42, h - 0.8, 0.28, tr, 0.08, 0.05, "y+")
    n = max(2, int(w / 3.0))
    for q in range(floors):
        zz = 0.9 + h / floors * q + (h / floors - 3.0) * 0.45
        for i in range(n):
            cx = -w / 2 + w * (i + 0.5) / n
            if door and q == 0 and i == n // 2:
                slab(B, arch(cx, 0.6, 2.2, 3.9), d / 2 - 0.2, d / 2 + 0.2, tr)
                slab(B, arch(cx, 0.6, 1.7, 3.5), d / 2 - 0.1, d / 2 + 0.32, P(("#4f8f8a", "#b8654a", "#6a7fb0")[seed % 3], 0.7, 0.15))
                continue
            on = (seed * 3 + i * 2 + q) % 4 != 0
            window(B, cx, d / 2, zz + 0.5, 1.35, 2.0, tr, gl if on else off)
    if chim:
        A.plate(B, (w * 0.28, -d * 0.12, h), 1.2, 1.2, rise + 1.5, P("#a86a5c", 0.9, 0.05), 0.1, 0.08)
        A.plate(B, (w * 0.28, -d * 0.12, h + rise + 1.3), 1.55, 1.55, 0.4, tr, 0.12, 0.08)
    gable(B, w, d, h, rise, rf, P("#7a4f42", 0.8, 0.1))
    A.done(B, 40, (x, y, z), yaw)


def lamp_post(name, x, y, z, on=True):
    """동화풍 가로등: 굵은 기둥, 고리 팔, 둥근 등."""
    ir, gd = P("#3a4a5e", 0.55, 0.35), P("#d8a850", 0.45, 0.45)
    B = SB(name)
    W.lathe(B, 0, 0, W.curve([(0.55, -0.2), (0.55, 0.25), (0.32, 0.5), (0.2, 1.1), (0.17, 5.6), (0.26, 5.75), (0.16, 5.9)], 3), ir, 26)
    K.ball(B, (0, 0, 6.65), 0.62, 0.62, 0.68, K.glow("#ffdc84", 1.9), 32, 20)
    W.lathe(B, 0, 0, [(0.42, 5.95), (0.52, 6.12), (0.36, 6.2)], gd, 26)
    W.lathe(B, 0, 0, [(0.72, 7.12), (0.74, 7.22), (0.38, 7.5), (0.12, 7.66), (0.05, 7.95)], ir, 28)
    A.done(B, 45, (x, y, z))
    K.light((x, y + 0.3, z + 6.4), "#ffcf80", 130.0, 0.9).data.use_shadow = False


# ------------------------------------------------------------------ 도둑 한 명 (단순한 모양)
TOP = ("#d9a43a", "#8c3f56", "#5fa4c8", "#7d9a4e", "#c8643c", "#7a5c9c", "#e6d3ae", "#3f6a72", "#d98a94", "#4d5a86", "#a8784c", "#5f9c88")
PANTS = ("#4a4660", "#5c4638", "#3f5262", "#6a5a48", "#54405a")
HAIR = ("#3a2f3a", "#6a4532", "#c87a3c", "#8a6aa8", "#d8b060", "#4a5a6a", "#94423a", "#b8b0b8")
SKIN = ("#f2c6a2", "#e6b48c", "#f7d2b4", "#cf9a74")


def thief(B, x, y, yaw, s, h, i, mood):
    """둥근 머리와 몸, 점 눈의 도둑. 발이 z 0. s 굵기, h 전체 키. mood: stand look sleep cry."""
    a = math.radians(yaw)
    f, r = (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a))
    sit = mood == "sleep"
    top = (h * 0.62 if sit else h) - 1.32 * s                              # 목 높이
    nod = 0.34 if sit else 0.0                                             # 꾸벅 조는 머리
    side = (0.16 if i % 2 else -0.16) if sit else 0.0
    at = lambda u, v, w: (x + (u * r[0] + v * f[0]) * s, y + (u * r[1] + v * f[1]) * s, w)         # noqa: E731
    c, c2 = P(TOP[i * 7 % 12], 0.9, 0.06), P(TOP[(i * 5 + 3) % 12] if TOP[(i * 5 + 3) % 12] != TOP[i * 7 % 12] else "#f2e4c4", 0.9, 0.06)
    pt, hr, sk, dk = P(PANTS[i % 5], 0.9, 0.05), P(HAIR[i * 3 % 8], 0.85, 0.08), P(SKIN[i * 5 % 4], 0.8, 0.1), P("#2a2530", 0.5, 0.2)
    hip = 0.42 * s if sit else 0.3 * h - 0.25 * s
    # 다리와 신발
    for k in (-1, 1):
        if sit:
            K.capsule(B, at(0.34 * k, 0.1, 0.36 * s), at(0.46 * k, 1.25, 0.3 * s), 0.29 * s, pt, 16)
            K.ball(B, at(0.48 * k, 1.55, 0.36 * s), 0.27 * s, 0.27 * s, 0.36 * s, dk, 16, 10)
        else:
            K.capsule(B, at(0.32 * k, 0, 0.3 * s), at(0.32 * k, 0, hip + 0.3 * s), 0.29 * s, pt, 16)
            K.ball(B, at(0.34 * k, 0.16, 0.17 * s), 0.31 * s, 0.36 * s, 0.2 * s, dk, 18, 10)
    # 몸: 넓은 가로줄이 있는 사람과 없는 사람
    L = top - hip
    prof = [(0.5, 0.0), (0.7, 0.12), (0.76, 0.34), (0.68, 0.62), (0.5, 0.86), (0.28, 1.0)]
    pp = W.curve([(q * s, hip + t * L) for q, t in prof], 4)
    if i % 3 == 0:
        n = len(pp) - 1
        cuts = [round(n * j / 5) for j in range(6)]
        for j in range(5):
            K.loft(B, [K.oval(*at(0, nod * 0.3 * max(0, (zz - hip) / L), 0)[:2], zz, q, q, 26) for q, zz in pp[cuts[j]:cuts[j + 1] + 1]], c if j % 2 == 0 else c2, cap0=j == 0, cap1=j == 4)
    else:
        K.loft(B, [K.oval(*at(0, nod * 0.3 * max(0, (zz - hip) / L), 0)[:2], zz, q, q, 26) for q, zz in pp], c)
    if i % 4 == 1:                                                       # 목도리
        q = at(0, nod * 0.3, 0)
        W.torus(B, (q[0], q[1], top - 0.04 * s), 0.36 * s, 0.17 * s, c2, "z", 26, 10)
    # 머리
    hz = top + 0.52 * s
    hd = lambda u, v, w: at(u + side, v + nod, hz + w * s)                                       # noqa: E731
    K.ball(B, hd(0, 0, 0), 0.62 * s, 0.62 * s, 0.6 * s, sk, 26, 16)
    K.ball(B, hd(0, -0.14, 0.15), 0.65 * s, 0.65 * s, 0.58 * s, hr, 26, 16)
    kind = i % 7
    if kind == 0:                                                        # 털모자
        K.ball(B, hd(0, -0.1, 0.34), 0.68 * s, 0.68 * s, 0.5 * s, c2, 26, 14)
        q = hd(0, -0.1, 0.26)
        W.torus(B, q, 0.6 * s, 0.13 * s, c2, "z", 30, 10)
        K.ball(B, hd(0, -0.1, 0.9), 0.17 * s, 0.17 * s, 0.17 * s, P("#f2e4c4", 0.9, 0.05), 14, 10)
    elif kind in (1, 5):                                                 # 납작한 빵모자
        K.ball(B, hd(0, -0.06, 0.5), 0.8 * s, 0.8 * s, 0.26 * s, P(("#6a5a48", "#4a5a78")[kind == 5], 0.9, 0.05), 26, 12)
        K.ball(B, hd(0, 0.5, 0.4), 0.42 * s, 0.34 * s, 0.09 * s, P(("#54463a", "#3a4660")[kind == 5], 0.9, 0.05), 20, 10)
    elif kind == 2:                                                      # 동글동글 곱슬머리
        for j in range(7):
            t = TAU * j / 7
            K.ball(B, hd(0.42 * math.cos(t), -0.16 + 0.36 * math.sin(t), 0.5), 0.27 * s, 0.27 * s, 0.25 * s, hr, 16, 10)
        K.ball(B, hd(0, -0.14, 0.66), 0.32 * s, 0.32 * s, 0.24 * s, hr, 16, 10)
    elif kind == 3:                                                      # 쪽머리
        K.ball(B, hd(0, -0.3, 0.8), 0.3 * s, 0.3 * s, 0.28 * s, hr, 18, 12)
    elif kind == 4:                                                      # 동그란 챙 모자
        q = hd(0, -0.05, 0)
        z = hz + 0.38 * s
        W.lathe(B, q[0], q[1], [(0.3 * s, z), (0.92 * s, z - 0.02 * s), (0.95 * s, z + 0.06 * s), (0.6 * s, z + 0.14 * s), (0.56 * s, z + 0.42 * s), (0.4 * s, z + 0.56 * s), (0.05 * s, z + 0.58 * s)], P("#5a4c62", 0.85, 0.08), 28)
    # 얼굴
    for k in (-1, 1):
        if mood in ("sleep", "cry"):
            e = [hd(0.24 * k + 0.13 * u, 0.6 - 0.02 * abs(u), 0.03 + (0.05 * (abs(u) - 0.5) if mood == "sleep" else 0.06 * (0.5 - abs(u)))) for u in (-1, 0, 1)]
            for p, q in zip(e, e[1:]):
                K.capsule(B, p, q, 0.05 * s, dk, 10)
        else:
            K.ball(B, hd(0.23 * k, 0.57, 0.02), 0.09 * s, 0.09 * s, 0.13 * s, dk, 14, 10)
        if mood == "look":
            K.capsule(B, hd(0.13 * k, 0.62, 0.17), hd(0.4 * k, 0.52, 0.3), 0.055 * s, dk, 10)
        if mood == "cry":
            K.ball(B, hd(0.3 * k, 0.56, -0.2), 0.1 * s, 0.09 * s, 0.15 * s, P("#7cc8f0", 0.3, 0.4), 14, 10)
    if i % 5 == 2 and mood != "cry":                                     # 콧수염
        for k in (-1, 1):
            K.ball(B, hd(0.13 * k, 0.6, -0.2), 0.16 * s, 0.09 * s, 0.075 * s, hr, 14, 9)
    # 팔
    sh = top - 0.32 * s
    for k in (-1, 1):
        if mood == "cry":                                                 # 두 손으로 찐빵을 쥐고 묾
            el, hn = at(0.88 * k, 0.4, sh - 0.55 * s), at(0.5 * k, 0.92, hz - 0.86 * s)
        elif sit:
            el, hn = at(0.72 * k, 0.2, sh - 0.5 * s), at(0.42 * k, 0.85, 0.72 * s)
        elif mood == "look" and i % 2:                                    # 팔짱 낀 듯 허리에 손
            el, hn = at(0.98 * k, 0.05, sh - 0.55 * s), at(0.7 * k, 0.42, sh - 0.95 * s)
        else:
            el, hn = at(0.76 * k, 0.08, sh - 0.5 * s), at(0.8 * k, 0.2, sh - 1.05 * s)
        K.capsule(B, at(0.5 * k, nod * 0.2, sh), el, 0.2 * s, c, 14)
        K.capsule(B, el, hn, 0.19 * s, c, 14)
        K.ball(B, hn, 0.23 * s, 0.23 * s, 0.23 * s, sk, 16, 10)
    if mood == "cry":
        q, z = at(side, 0.98, 0), hz - 1.08 * s                          # 통통한 찐빵 (위에 주름 꼭지)
        K.ball(B, hd(0, 0.5, -0.33), 0.17 * s, 0.09 * s, 0.09 * s, P("#6a3438", 0.7, 0.1), 18, 10)       # 우물거리는 입
        for k in (-1, 1):
            K.ball(B, hd(0.36 * k, 0.44, -0.2), 0.17 * s, 0.15 * s, 0.15 * s, sk, 18, 12)                # 볼록한 볼
        K.ball(B, at(side + 0.04, 1.3, z + 0.27 * s), 0.2 * s, 0.15 * s, 0.14 * s, P("#6a3430", 0.8, 0.08), 18, 10)   # 베어 문 자리의 팥
        W.lathe(B, q[0], q[1], W.curve([(0.05 * s, z), (0.36 * s, z + 0.02 * s), (0.46 * s, z + 0.16 * s), (0.4 * s, z + 0.34 * s), (0.2 * s, z + 0.44 * s), (0.1 * s, z + 0.5 * s), (0.11 * s, z + 0.56 * s), (0.02 * s, z + 0.58 * s)], 4), P("#fff1d8", 0.85, 0.06), 30)


def gang(k, name, spots, mood, hop, turns=1):
    """spots [(x, y, yaw, 굵기, 키, 번호)]. 여섯 무리가 서로 다른 박자로 들썩 (48프레임 반복)."""
    for g in range(6):
        B = SB("%s%d" % (name, g))
        for sp in spots:
            if (sp[5] * 5 + sp[5] // 6) % 6 == g:
                thief(B, *sp, mood)
        for o in B.build():
            o.parent = k.root
            drive(o, "location", "%.3f*(0.5-0.5*cos(%d*frame*2*pi/48+%.2f))" % (hop, turns, TAU * g / 6), 2)


HS = (4.3, 3.6, 5.1, 3.9, 4.6, 3.4, 4.9, 4.1, 5.2, 3.7)                      # 키 (3.4 ~ 5.2)


def _twenty(look=None, sit=False):
    """네 줄 다섯 명씩, 폭 13, 깊이 5. 앞줄이 y 0, 뒤로 -4.8. 앞은 작은 사람, 뒤는 큰 사람."""
    out = []
    for j in range(4):
        for q in range(5):
            i = j * 5 + q
            x = -5.4 + 2.55 * q + (0.6 if j % 2 else 0.0) + 0.12 * math.sin(i * 2.3)
            y = -1.6 * j + 0.14 * math.sin(i * 1.7)
            h = sorted(HS[(i * 3 + 1 + n) % 10] for n in range(3))[0 if j == 0 else 1 if j < 3 else 2]
            yaw = 9.0 * math.sin(i * 1.9)
            if look:
                yaw = math.degrees(math.atan2(-(look[0] - x), look[1] - y))
            out.append((x, y * (1.02 if not sit else 1.0), yaw, 0.95 + 0.05 * (i % 3), h, i))
    return out


def vt_crowd(k):
    """도둑 스무 명, 살짝 들썩 (48프레임 반복). 폭 13, 앞줄 y 0 에서 뒤로 5."""
    gang(k, "vt_p_cr", _twenty(), "stand", 0.1)


def vt_crowd_look(k):
    """모두 앞 가운데 (0, 8) 를 노려봄."""
    gang(k, "vt_p_cl", _twenty((0.0, 8.0)), "look", 0.05)


def vt_crowd_sleep(k):
    """지쳐서 바닥에 앉아 조는 스무 명 (느리게 숨 쉼). 앉은 다리가 앞으로 나와 깊이가 조금 더 김."""
    gang(k, "vt_p_cs", [(x, y * 1.55, yw * 1.6, s, h, i) for x, y, yw, s, h, i in _twenty(sit=True)], "sleep", 0.07)


def vt_crowd_cry(k):
    """찐빵을 물고 우는 스무 명 (훌쩍이며 들썩)."""
    gang(k, "vt_p_cc", _twenty(), "cry", 0.14, 2)


def vt_crowd_wide(k):
    """백 명. 폭 22, 앞줄 y 0 에서 뒤로 14, 가운데 폭 5 는 비움 (양옆 네 줄씩, 모두 가운데 앞을 봄)."""
    out, i = [], 0
    for j in range(13):
        for sd in (-1, 1):
            for q in range(4):
                if i >= 100:
                    break
                x = sd * (3.5 + 2.08 * q + (0.0 if j % 2 else 0.9))
                x += 0.1 * math.sin(i * 2.3)
                y = -1.1 * j + 0.08 * math.sin(i * 1.7)
                h = HS[i * 7 % 10] * 0.94 + 0.03 * j
                yaw = math.degrees(math.atan2(x * 0.55, 9.0 - y * 0.3)) + 5.0 * math.sin(i * 1.3)
                out.append((x, y, yaw, 0.9 + 0.04 * (i % 3), max(3.4, min(5.2, h)), i))
                i += 1
    gang(k, "vt_p_cw", out, "stand", 0.09)


# ------------------------------------------------------------------ 친구 집 나무문
def _hdoor(k, ang):
    """초록 나무문. 원점 = 문구멍 가운데 바닥 (벽 바깥면이 y 0). 경첩은 화면 왼쪽(+x), 안쪽(-y)으로 열림. ang: 각도 또는 [(프레임, 각도)]."""
    gr, gr2, br, ir = P("#4f8a58", 0.75, 0.15), P("#447a4e", 0.75, 0.15), P("#d8a850", 0.45, 0.45), P("#7a5a34", 0.6, 0.3)
    B = SB("vt_p_hd")
    A.plate(B, (-1.75, 0.0, 3.47), 3.46, 6.86, 0.26, gr2, 0.08, 0.05, "y+")
    for i in range(4):
        A.plate(B, (-0.52 - 0.82 * i, 0.12, 3.47), 0.74, 6.5, 0.24, gr if i % 2 else P("#569460", 0.75, 0.15), 0.1, 0.07, "y+")
    for z in (1.15, 5.75):
        A.plate(B, (-1.7, 0.2, z), 3.0, 0.5, 0.26, gr2, 0.1, 0.06, "y+")
    K.cyl(B, (-1.75, 0.2, 4.55), (0, 1, 0), 0.56, 0.24, gr2, sides=40)      # 둥근 작은 창
    K.cyl(B, (-1.75, 0.3, 4.55), (0, 1, 0), 0.4, 0.22, K.glow("#ffd56e", 1.4), sides=36)
    K.cyl(B, (-3.0, 0.24, 3.55), (0, 1, 0), 0.1, 0.36, br, sides=18)       # 손잡이
    K.ball(B, (-3.0, 0.68, 3.55), 0.2, 0.17, 0.2, br, 24, 14)
    A.plate(B, (-2.96, 0.28, 2.66), 0.62, 0.34, 0.16, ir, 0.08, 0.04, "y+")    # 걸쇠와 작은 자물쇠
    pts = [(-2.96 + 0.17 * math.cos(t), 0.56, 2.44 + 0.24 * math.sin(t)) for t in (math.pi * i / 8 for i in range(9))]
    W.tube(B, [(pts[0][0], 0.56, 2.2)] + pts + [(pts[-1][0], 0.56, 2.2)], 0.055, P("#c8ccd4", 0.4, 0.5), 12, 3)
    A.plate(B, (-2.96, 0.42, 2.08), 0.52, 0.46, 0.28, br, 0.12, 0.06, "y+")
    K.cyl(B, (-2.96, 0.66, 2.1), (0, 1, 0), 0.075, 0.1, P("#4a3624", 0.7), sides=16)
    pv = S._link(bpy.data.objects.new("vt_p_hinge", None))
    pv.parent, pv.location = k.root, (1.75, -0.62, 0.04)
    for o in A.done(B, 45):
        o.parent = pv
    if isinstance(ang, (int, float)):
        pv.rotation_euler = (0, 0, math.radians(ang))
    else:
        for fr, a in ang:
            pv.rotation_euler = (0, 0, math.radians(a))
            pv.keyframe_insert("rotation_euler", index=2, frame=fr)
    return pv


def _spill(k, keys=None, e=420.0):
    """문틈으로 나오는 노란 빛 (앞바닥으로)."""
    ld = bpy.data.lights.new("vt_p_spill", "SPOT")
    ld.color, ld.energy, ld.spot_size, ld.spot_blend, ld.shadow_soft_size = S.hexcol("#ffd070")[:3], e, math.radians(120), 1.0, 0.8
    ld.use_shadow = False
    o = S._link(bpy.data.objects.new("vt_p_spill", ld))
    o.parent, o.location, o.rotation_euler = k.root, (0.0, -0.9, 5.2), (math.radians(62), 0, 0)
    for fr, v in keys or ():
        ld.energy = e * v
        ld.keyframe_insert("energy", frame=fr)


def vt_hdoor(k):
    _hdoor(k, 0.0)


def vt_hdoor_open(k):
    """1→30 에 안쪽으로 천천히 열림 (처음 천천히, 끝에서 부드럽게 멈춤)."""
    ease = lambda t: t * t * (3 - 2 * t)                                                      # noqa: E731
    fr = [1 + 29 * i / 10 for i in range(11)]
    _hdoor(k, [(f, 98.0 * ease(i / 10)) for i, f in enumerate(fr)])
    _spill(k, [(f, ease(i / 10)) for i, f in enumerate(fr)])


def vt_hdoor_opened(k):
    _hdoor(k, 98.0)
    _spill(k)


BUILDERS = {f.__name__: f for f in (vt_crowd, vt_crowd_look, vt_crowd_sleep, vt_crowd_cry, vt_crowd_wide, vt_hdoor, vt_hdoor_open, vt_hdoor_opened)}
SIZES = {n: dict(size=(13.0, 6.4, 5.6)) for n in ("vt_crowd", "vt_crowd_look", "vt_crowd_cry")}
SIZES.update({"vt_crowd_sleep": dict(size=(13.0, 9.4, 3.4)), "vt_crowd_wide": dict(size=(22.0, 14.6, 5.6)),
              "vt_hdoor": dict(size=(3.5, 0.9, 6.9)), "vt_hdoor_open": dict(size=(3.5, 4.2, 6.9)), "vt_hdoor_opened": dict(size=(3.5, 4.2, 6.9))})
