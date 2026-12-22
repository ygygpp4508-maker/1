# -*- coding: utf-8 -*-
"""26편 "졸업 사진 속 모르는 아이" 세트C 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 집·마을·학교·상표의 디자인을 따르지 않음. 글씨·로고 없음.
render/ 에 복사해서 setlib/gp_room·gp_snow·gp_gym 이 import 한다. import 되면 LOOKS 에 룩을 등록한다 (24편 mu_kitc 부품 재사용).

룩: gp_room_night(스탠드 노란빛) gp_room_morning gp_snow_day(함박눈 흐린 아침, 살짝 바랜 색) gp_gym_day
반짝임 방지: 바닥 무늬는 재질 안에서 색만 바꿈. 붙는 부품은 0.04 이상 띄우거나 파묻음. 반투명 재질 없음.
"""
import math

import mu_kitc as K
import sets as S

M, glow, ball, cyl, light, area, loft, oval, rbox = K.M, K.glow, K.ball, K.cyl, K.light, K.area, K.loft, K.oval, K.rbox
Batch, SB, Nodes, window_frame, cached = K.Batch, K.SB, K.Nodes, K.window_frame, K.cached
front_fill, ceil_mat, cut, wall_open, capsule, pot_plant, ss = K.front_fill, K.ceil_mat, K.cut, K.wall_open, K.capsule, K.pot_plant, K.ss
grid_mesh, steps, bev, smooth, planks, brick_mat = K.grid_mesh, K.steps, K.bev, K.smooth, K.planks, K.brick_mat
star, noise = K.D.star, K.C.noise

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_NOSUN = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)

S.LOOKS["gp_room_night"] = dict(
    exposure=0.3, sat=1.08, contrast=0.05, lift=(0.008, 0.004, 0.012),
    bloom=0.42, bloom_threshold=0.87, bloom_size=0.6, haze=None, dof=_DOF, sun=dict(_NOSUN),
    ambient=dict(color="#8c8cc4", strength=0.6), room="night", night=True, no_stars=True, lights=1.0,
    sky=[(-0.2, "#4458a0"), (0.0, "#3a4e96"), (0.15, "#2a3a80"), (0.4, "#1c2864"), (1.0, "#121a48")],
    clouds=[(0.5, "#2c3c80"), (0.75, "#465a9e")])
S.LOOKS["gp_room_morning"] = dict(
    exposure=0.1, sat=1.07, contrast=0.05, lift=(0.006, 0.003, 0.0),
    bloom=0.3, bloom_threshold=0.93, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=3.3, elev=33.0, az=156.0, color="#ffe6bc", angle=2.0),
    ambient=dict(color="#d8dcec", strength=0.72), room="day",
    sky=[(0.0, "#fdf0dc"), (0.1, "#d4eaf8"), (0.35, "#8ecaf2"), (0.8, "#5ea6e6")],
    clouds=[(0.5, "#eef2f6"), (0.75, "#ffffff")])
S.LOOKS["gp_snow_day"] = dict(
    exposure=-0.02, sat=0.86, contrast=0.05, lift=(0.012, 0.008, 0.004),
    bloom=0.24, bloom_threshold=0.97, bloom_size=0.5,
    haze=dict(color="#e2e2e4", start=30.0, scale=95.0, max=0.86), dof=_DOF,
    sun=dict(energy=1.9, elev=48.0, az=38.0, color="#fff2e0", angle=9.0),
    ambient=dict(color="#b4c0dc", strength=0.72),
    sky=[(-0.2, "#e6e4e4"), (0.0, "#e2e2e4"), (0.12, "#d2d6de"), (0.4, "#b8c2d0"), (1.0, "#a2afc2")],
    clouds=[(0.4, "#ccd2dc"), (0.75, "#eceef0")])
S.LOOKS["gp_gym_day"] = dict(
    exposure=0.12, sat=1.07, contrast=0.05, lift=(0.006, 0.003, 0.0),
    bloom=0.3, bloom_threshold=0.93, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=3.0, elev=38.0, az=76.0, color="#ffe8c0", angle=2.0),
    ambient=dict(color="#d6d8e8", strength=0.72),
    sky=[(0.0, "#eaf5fa"), (0.1, "#c4e6f8"), (0.35, "#86c6f0"), (0.8, "#569ee4")],
    clouds=[(0.5, "#e6eff6"), (0.75, "#ffffff")])


def rug_floor(name, cols, w, c, rings, rough=0.52):
    """넓은 나무 널 + 둥근 깔개 (모두 재질 안의 색, 두께 0). rings [(반지름, 색)] 큰 것부터."""
    def mk(nm):
        n = Nodes(nm, rough, 0.3)
        i = n.math("FLOOR", n.math("DIVIDE", n.x, w))
        a = n.math("GREATER_THAN", n.math("FLOORED_MODULO", i, 2.0), 0.5)
        b = n.math("GREATER_THAN", n.math("FLOORED_MODULO", i, 3.0), 1.5)
        col = n.mix(b, n.mix(a, cols[0], cols[1]), cols[2])
        dx, dy = n.math("SUBTRACT", n.x, c[0]), n.math("SUBTRACT", n.y, c[1])
        r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", dx, dx), n.math("MULTIPLY", dy, dy)))
        for rad, cc in rings:
            col = n.mix(n.math("LESS_THAN", r, rad), col, cc)
        return n.done(col)
    return cached(name, mk)


def flower(B, c, r, col, mid):
    """종이꽃: 도톰한 꽃잎 5장 + 가운데 (+y 를 봄)."""
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        ball(B, (c[0] + math.cos(a) * r * 0.58, c[1], c[2] + math.sin(a) * r * 0.58), r * 0.52, r * 0.3, r * 0.52, col, 16, 9)
    ball(B, (c[0], c[1] + r * 0.2, c[2]), r * 0.34, r * 0.26, r * 0.34, mid, 14, 8)


def curtain(B, axis, c, u0, u1, z0, z1, m, r=0.34):
    """굵은 주름 커튼. axis 'x': y=c 에서 x u0..u1 / 'y': x=c 에서 y u0..u1. 이웃 주름은 끝 높이가 0.05 씩 다름."""
    n = max(1, int(round((u1 - u0) / (r * 1.45))))
    for k in range(n + 1):
        u = u0 + (u1 - u0) * k / n
        e = 0.05 * (k % 2)
        cyl(B, (u, c, z0 + e) if axis == "x" else (c, u, z0 + e), (0, 0, 1), r, z1 - z0 + e, m, sides=18)
