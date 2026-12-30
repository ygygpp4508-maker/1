# -*- coding: utf-8 -*-
"""43편 인물 둘째 묶음 헤어 (레벨 1만 뽑는 길드). zt_hair_b 까지의 스타일을 고르는 통로. 이어지지 않던 fk_hair 의 스타일만 더함 (새 모양 없이 색과 조합만 새로)."""
import fk_hair as FH
import zt_hair_b as ZB
from dr_hair import back_fall  # noqa: F401  (dr_cast 가 찾는 이름)
from wl_hair_b import braid_axis, side_braid  # noqa: F401  (wl_cast_b 가 찾는 이름)


def hair(style, seed=1):
    return FH.hair(style, seed) if style in FH.STYLES else ZB.hair(style, seed)
