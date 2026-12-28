# -*- coding: utf-8 -*-
"""sd_bridge: 깊은 골짜기에 걸린 넓은 돌다리 위 (39편 engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5). 빈 무대 [-7.5..7.5, -5..16]
- 다리: x -8.6..8.6, y -34..45. 양옆 돌난간 x ±8.9 (높이 1.9, 8 마다 둥근 기둥).
- 뒤 가운데 (0,-34) 아치 성문 (닫힌 나무문 폭 6.4, 높이 7.8), 양옆 둥근 탑 (±7.4,-34.6). 성문 너머 언덕 위 마을.
- 난간 너머 깊은 골짜기와 강, 성문 양옆 절벽의 폭포 (±12.8,-33).
- 앞쪽(+y, 반대로 볼 때): 다리 끝 y 45, 풀밭과 남색·겨자색 천막, 먼 산.
룩: sd_bridge_day, sd_bridge_eve, sd_bridge_night, sd_bridge_storm, sd_bridge_dawn, sd_bridge_morn
"""
import sd_kita as Z


def build(rng, lk):
    k = lk.get("sd", "day")
    lit = k in ("night", "eve", "storm")
    Z.land()
    Z.bridge()
    Z.gatehouse(lit)
    for sx in (-1, 1):
        Z.waterfall(sx * 12.8, -33.0, 8.4, k)
    Z.hill_village(lit, rng)
    Z.camp(lit)
    Z.light(k)
