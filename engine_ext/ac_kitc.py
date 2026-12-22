# -*- coding: utf-8 -*-
"""27편 세트C 공용: 룩 등록 + 도우미 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음). gp_kitc(26편)·mu_kitc(24편) 위에 얹음.

룩: ac_adult_day(부드러운 오후 빛) ac_adult_dusk(노을 진 저녁, 스탠드 켜짐)
반짝임 방지: 바닥 무늬는 재질 안에서 색만 바꿈. 붙는 부품은 0.04 이상 띄우거나 파묻음. 반투명 재질 없음.
"""
import gp_kitc as K
import sets as S

_NOSUN = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)

S.LOOKS["ac_adult_day"] = dict(
    exposure=0.06, sat=1.07, contrast=0.05, lift=(0.006, 0.003, 0.0),
    bloom=0.28, bloom_threshold=0.94, bloom_size=0.55, haze=None, dof=K._DOF,
    sun=dict(energy=2.8, elev=34.0, az=150.0, color="#ffe4b8", angle=2.5),
    ambient=dict(color="#dcdce8", strength=0.68), room="day",
    sky=[(0.0, "#fdf0d8"), (0.1, "#dcecf4"), (0.35, "#98cdf0"), (0.8, "#68aae4")],
    clouds=[(0.5, "#f2f2f2"), (0.75, "#ffffff")])
S.LOOKS["ac_adult_dusk"] = dict(
    exposure=0.12, sat=1.08, contrast=0.05, lift=(0.01, 0.004, 0.008),
    bloom=0.36, bloom_threshold=0.9, bloom_size=0.6, haze=None, dof=K._DOF, sun=dict(_NOSUN),
    ambient=dict(color="#c4a4b8", strength=0.6), room="dusk", lights=1.0,
    sky=[(-0.2, "#f7a878"), (0.0, "#fbb47c"), (0.12, "#f69a86"), (0.35, "#c47ca6"), (0.8, "#7a62a8")],
    clouds=[(0.5, "#f8b49c"), (0.75, "#ffd8b8")])


def blob(B, axis, c, u, z, pts, m, t=0.06):
    """벽 그림 안의 도톰한 색 덩어리: pts = [(du, dz, ru, rz)] 타원들. axis 'x': 벽면 y=c, 앞은 +y."""
    for du, dz, ru, rz in pts:
        K.ball(B, (u + du, c, z + dz) if axis == "x" else (c, u + du, z + dz),
               ru if axis == "x" else t, t if axis == "x" else ru, rz, m, 24, 10)
