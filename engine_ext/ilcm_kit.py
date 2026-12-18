# -*- coding: utf-8 -*-
"""5편 "1cm 뜨기" 룩 + 세트 도우미 (sets.py 끝에서 import). 2026-12.

룩: ilcm_day(맑은 오전), ilcm_storm(먹구름 낮), ilcm_purple(보랏빛 각성), ilcm_rain(비 오는 하교길),
ilcm_sunset(노을), ilcm_night(밤 동네), ilcm_room_night(밤 방 스탠드). 해 각도(angle)는 1도 이하로 작게 해서
그림자 가장자리가 번지지 않게 (코르소 피드백: 그림자 마감).
"""
import math

import sets as S
from sets import mat, emit_mat

S.LOOKS["ilcm_day"] = dict(
    exposure=0.05, sat=1.1, contrast=0.05, lift=(0.0, 0.0, 0.0),
    bloom=0.3, bloom_threshold=0.9, bloom_size=0.55,
    haze=dict(color="#d4eaf8", start=70.0, scale=180.0, max=0.6),
    dof=((18.0, 0.0), (10.0, 2.5), (5.5, 5.0)),
    sun=dict(energy=2.9, elev=50.0, az=-35.0, color="#fff2de", angle=0.8),
    ambient=dict(color="#aab4f0", strength=0.62),
    sky=[(0.0, "#d6eefa"), (0.06, "#acd8f6"), (0.25, "#62aef2"), (0.7, "#2f7ee6")])
S.LOOKS["ilcm_storm"] = dict(
    exposure=0.1, sat=0.95, contrast=0.12, lift=(0.0, 0.0, 0.015),
    bloom=0.55, bloom_threshold=0.85, bloom_size=0.6,
    haze=dict(color="#3a4256", start=35.0, scale=90.0, max=0.75),
    dof=((18.0, 0.5), (10.0, 3.5), (5.5, 6.5)),
    sun=dict(energy=1.6, elev=58.0, az=30.0, color="#c4ccff", angle=0.8),
    ambient=dict(color="#6a74a8", strength=0.7),
    sky=[(0.0, "#59607a"), (0.1, "#3f465e"), (0.4, "#262b3e"), (1.0, "#14172a")],
    clouds=[(0.45, "#2a2e40"), (0.7, "#4c5270")])
S.LOOKS["ilcm_purple"] = dict(
    exposure=0.15, sat=1.12, contrast=0.1, lift=(0.012, 0.0, 0.03),
    bloom=0.7, bloom_threshold=0.8, bloom_size=0.65,
    haze=dict(color="#4a3470", start=35.0, scale=90.0, max=0.7),
    dof=((18.0, 0.5), (10.0, 3.5), (5.5, 6.5)),
    sun=dict(energy=2.0, elev=60.0, az=20.0, color="#d8c4ff", angle=0.8),
    ambient=dict(color="#8a6ad0", strength=0.8),
    sky=[(0.0, "#8a6ac8"), (0.1, "#5a3e9a"), (0.4, "#2e1f5a"), (1.0, "#160e30")],
    clouds=[(0.45, "#2e2050"), (0.7, "#7a5ab8")])
S.LOOKS["ilcm_rain"] = dict(
    exposure=0.05, sat=0.95, contrast=0.06, lift=(0.0, 0.0, 0.015),
    bloom=0.4, bloom_threshold=0.85, bloom_size=0.55,
    haze=dict(color="#9aa6b8", start=30.0, scale=110.0, max=0.75),
    dof=((18.0, 0.5), (10.0, 3.0), (5.5, 6.0)),
    sun=dict(energy=1.3, elev=60.0, az=-30.0, color="#e4ecf6", angle=0.8),
    ambient=dict(color="#a4b0c8", strength=0.85),
    sky=[(0.0, "#b4bcc8"), (0.2, "#9aa4b4"), (1.0, "#6e7a8e")],
    clouds=[(0.4, "#7c8696"), (0.8, "#b8c0cc")])
S.LOOKS["ilcm_sunset"] = dict(S.LOOKS["dusk"], sun=dict(energy=3.0, elev=16.0, az=-70.0, color="#ffb070", angle=0.8),
                              haze=dict(color="#f2a37a", start=80.0, scale=200.0, max=0.55))
S.LOOKS["ilcm_night"] = dict(S.LOOKS["night"], sun=dict(energy=3.6, elev=50.0, az=35.0, color="#d8deff", angle=0.8),
                             ambient=dict(color="#5a62b8", strength=0.5))
S.LOOKS["ilcm_room_night"] = dict(S.LOOKS["room"], exposure=0.05, ambient=dict(color="#6a70b8", strength=0.45),
                                  lights=1.0, night=True)
S.LOOKS["ilcm_hall"] = dict(S.LOOKS["hall"])

_M = {}


def M(name, color, rough=0.8, emit=0.0):
    key = (name, color, emit)
    if key not in _M:
        _M[key] = emit_mat("il_" + name, color, emit) if emit else mat("il_" + name, color, rough)
    return _M[key]


def apartment(B, x, y, yaw, w=34.0, d=11.0, floors=12, num="101", night=False, rng=None, text=True):
    """한국식 판상형 아파트 (흰 벽, 층마다 베란다 창 줄, 옥상 물탱크, 측면 동 번호). 정면 = 로컬 +y."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def L(lx, ly, lz):
        return (x + lx * c - ly * s, y + lx * s + ly * c, lz)
    fh = 3.0
    H = floors * fh
    wall, band, glass = M("apt_wall", "#eeeae2", 0.85), M("apt_band", "#c9c3b8", 0.8), M("apt_glass", "#8fb4cc", 0.25)
    lit = M("apt_lit", "#ffd98a", emit=2.2)
    B.box(L(0, 0, H / 2), (w, d, H), wall, yaw)
    B.box(L(0, 0, H + 1.2), (w * 0.3, d * 0.6, 2.4), band, yaw)                      # 옥상 물탱크
    B.box(L(0, 0, 0.6), (w + 0.4, d + 0.4, 1.2), band, yaw)
    units = max(2, int(w / 4.2))
    for f in range(floors):
        z = 1.6 + f * fh
        B.box(L(0, d / 2 + 0.35, z - 0.25), (w, 0.7, 0.35), band, yaw)              # 베란다 난간 줄
        for u in range(units):
            lx = -w / 2 + (u + 0.5) * w / units
            on = night and rng is not None and rng.random() < 0.45
            B.box(L(lx, d / 2 + 0.05, z + 0.85), (w / units - 0.7, 0.12, 1.7), lit if on else glass, yaw)
    for side in (-1, 1):                                                              # 측면 띠
        B.box(L(side * (w / 2 + 0.05), 0, H - 3.0), (0.12, d * 0.8, 3.0), M("apt_stripe", "#5a8fd6", 0.6), yaw)
    if text:
        import sets_school as SS
        for side in (-1, 1):
            p = L(side * (w / 2 + 0.2), 0, H - 3.0)
            SS.text(num, p, 2.2, "#ffffff", rot=(math.radians(90), 0, math.radians(yaw + (90 if side > 0 else -90))),
                    extrude=0.05)


def round_tree(B, x, y, s, rng, leaf=None):
    leaf = leaf or M("leaf", "#4fae4a", 0.8)
    trunk = M("trunk", "#7a4a2c", 0.9)
    B.cone((x, y, 0), 0.45 * s, 0.35 * s, 3.0 * s, trunk, 6)
    for k in range(3):
        ox, oy = rng.uniform(-0.8, 0.8) * s, rng.uniform(-0.8, 0.8) * s
        z = (2.8 + k * 1.2) * s
        r = (2.5 - k * 0.5) * s
        B.cone((x + ox, y + oy, z), r, r * 0.9, 1.3 * s, leaf, 9, rng.uniform(0, 1))
        B.cone((x + ox, y + oy, z + 1.3 * s), r * 0.9, r * 0.35, 1.1 * s, leaf, 9, rng.uniform(0, 1))


def street_lamp(B, x, y, yaw, night=False):
    pole = M("lamp_pole", "#5d6670", 0.4)
    B.box((x, y, 4.2), (0.3, 0.3, 8.4), pole)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    B.box((x - s * 1.0, y + c * 1.0, 8.3), (0.3, 2.2, 0.25), pole, yaw)
    B.box((x - s * 2.0, y + c * 2.0, 8.1), (0.8, 1.2, 0.3), M("lamp_glow", "#fff3c4", emit=6.0 if night else 1.2), yaw)


def fence(B, x0, y0, x1, y1, h=4.0):
    """초록 철망 울타리 (기둥 + 위아래 관 + 성긴 철망 줄)."""
    g, net = M("fence_post", "#3f7a52", 0.5), M("fence_net", "#5f9a72", 0.6)
    L = math.hypot(x1 - x0, y1 - y0)
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    n = max(1, int(L / 4.0))
    for k in range(n + 1):
        u = k / n
        B.box((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, h / 2), (0.22, 0.22, h), g)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    for z in (0.3, h - 0.1):
        B.box((mx, my, z), (L, 0.14, 0.14), g, yaw)
    for j in range(1, 8):
        B.box((mx, my, j * h / 8), (L, 0.05, 0.05), net, yaw)
