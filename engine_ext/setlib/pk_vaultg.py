# -*- coding: utf-8 -*-
"""pk_vaultg: 28편 같은 방을 상자 쪽에서 입구를 돌아봄 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0 평평, 캐릭터 키 약 5)
- pk_vaultf 를 180도 돌린 방. 가운데 길 [-5..5, -16..24] 비움. 병사는 모두 -y(입구)를 봄: 이쪽에서는 황금과 보석 등이 보임.
- 상자 자리 (0,19,0) (보통 카메라 뒤). 화면 안쪽 끝 y -29 에 아치 입구, 굴 안에서 푸른 빛.
룩: pk_vault_gold (횃불빛, 눈부신 황금) / pk_vault_dark (횃불을 들기 전, 어두운 달빛).
"""
import math

import pk_kitb as P


def build(rng, lk):
    P.vault(lk, -1)
    if lk.get("gold"):
        for y in (-22.0, -11.0, 0.0, 11.0):
            P.area((0.0, y, 16.6), "#ffe4b8", 850.0, size=9.0)
        for sd in (-1, 1):                                                                               # 등을 비추는 낮은 빛
            for y in (-14.0, 2.0, 16.0):
                P.area((sd * 3.4, y + 5.0, 6.5), "#ffe8c4", 90.0, size=5.0, rot=(math.radians(82), 0.0, math.radians(180 + sd * 24)))
        P.area((-5.0, 17.0, 9.0), "#fff4e6", 300.0, size=8.0, rot=(math.radians(68), 0.0, math.radians(200)))
        P.front_fill("#fff2e0", 0.55)
    else:
        for y in (-18.0, -4.0, 10.0):
            P.area((0.0, y, 16.6), "#a8c0ff", 200.0, size=9.0)
        P.moonbeam((-1.0, 13.5, 18.4), (0.0, 1.2, 3.0), 36.0, 11000.0)                                    # 가운데 인물만 또렷하게
        P.front_fill("#bccdff", 0.22)
