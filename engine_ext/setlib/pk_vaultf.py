# -*- coding: utf-8 -*-
"""pk_vaultf: 28편 돌 병사와 상자가 있는 달빛 방, 입구에서 상자 쪽을 봄 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0 평평, 캐릭터 키 약 5)
- 가운데 길 [-5..5, -24..16] 비움. 양옆 돌 병사 두 줄씩(x ±7.0, ±10.7), 한 줄 8명, 모두 +y(입구)를 봄: 앞면은 못생긴 회색 돌.
- 상자 자리 (0,-14,0) 먼 곳, (0,5,0) 가까운 곳 (둘 다 바닥 빈 채). (0,-19,0) 위 천장의 둥근 구멍으로 달빛이 떨어짐. 뒤 벽(y -29)에 별과 파도 돌무늬.
- 벽 안쪽 x ±14.6, 카메라 쪽 벽 y 24 (카메라가 밖이면 숨음), 천장 19.
룩: pk_vault_front.
"""
import math

import pk_kitb as P


def build(rng, lk):
    P.vault(lk, 1)
    k = P.area((0.0, -19.0, 18.4), "#dbe8ff", 2600.0, size=5.0)                                          # 구멍에서 떨어지는 달빛
    k.data.use_shadow = True
    P.area((0.0, -13.0, 9.0), "#b4ccff", 420.0, size=8.0, rot=(math.radians(-70), 0.0, 0.0))
    for y in (-10.0, 3.0, 16.0):
        P.area((0.0, y, 17.0), "#e4ecff", 900.0, size=9.0)
    P.area((-6.0, 17.0, 9.0), "#ffeedd", 700.0, size=8.0, rot=(math.radians(68), 0.0, math.radians(200)))
    P.front_fill("#eef0ff", 0.75)
