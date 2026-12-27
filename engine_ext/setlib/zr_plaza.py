# -*- coding: utf-8 -*-
"""zr_plaza: 성벽 안 마법 학교 앞 광장 (37편 engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5). 빈 무대 [-7..7, -5..16]
- 낮은 단: 가운데 (0,-7), 폭 10, 깊이 4 (y -9..-5), 윗면 z 0.5. 측정기를 (0,-7,0.5) 에 놓음.
- 뒤: 크림색 둥근 학교 (가운데 (0,-42), 앞면 y -31.7), 하늘색 지붕 탑 셋, 산호색 깃발. 앞쪽(+y)에는 집들과 성문.
- 양옆 x ±9 낮은 돌난간, 그 밖은 꽃덤불과 둥근 나무, 세로 깃발.
룩: zr_plaza_day, zr_plaza_dark, zr_plaza_gold
"""
import zr_kita as Z

K, P = Z.K, Z.P


def build(rng, lk):
    k = lk.get("zr", "day")
    lit = k == "dark"
    Z.ground("zr_ground", y0=-24.0)
    B = K.Batch("zr_dais")
    Z.plate(B, (0, -7.0, -0.3), 10.0, 4.0, 0.8, P("#efe2c6", 0.85), 0.9, 0.1)
    Z.plate(B, (0, -7.0, -0.3), 10.9, 4.9, 0.55, P(Z.STONE, 0.9), 1.1, 0.08)
    K.smooth(B.build(), 40)
    before = set(Z.S.bpy.data.objects)
    Z.school(lit)
    e = Z.S._link(Z.S.bpy.data.objects.new("zr_school", None))
    e.location = (0.0, -42.0, 0.0)
    e.scale = (0.86, 0.86, 0.86)
    for o in set(Z.S.bpy.data.objects) - before - {e}:
        o.parent = e
    for sx in (-1, 1):
        Z.balustrade(sx * 9.0, -11.0, 19.0, (-11.0, -3.5, 4.0, 11.5, 19.0))
        Z.hedge(sx * 11.0, -8.0, 13, 0.0, 2.05, rng)
        Z.hedge(sx * 5.2, -26.0, 5, sx * 2.1, 0.0, rng)
        Z.banner(sx * 7.6, -11.0, 11.5, 0.6 if sx > 0 else 2.2)
        Z.banner(sx * 10.6, 0.2, 9.6, 1.4 if sx > 0 else 3.0, 1)
        Z.banner(sx * 10.6, 14.0, 9.6, 2.4 if sx > 0 else 0.2)
    Z.garland((7.6, -11.0, 11.0), (-7.6, -11.0, 11.0), 1.3, 11, (Z.CORAL, Z.WHITE, "#5aa9d6"))
    Z.trees(((14.5, -9.0, 1.35), (-14.5, -8.0, 1.35), (15.5, 4.0, 1.2), (-15.5, 5.5, 1.25), (15.0, 16.0, 1.3), (-15.0, 17.0, 1.2),
             (12.5, -23.0, 1.35), (-12.5, -23.0, 1.35), (20.0, -27.0, 1.7), (-20.0, -27.0, 1.7), (8.5, 32.0, 1.4), (-8.5, 33.0, 1.4)), rng)
    Z.city(lit=lit)
    Z.gate_dress(rng)
    Z.fill(k)
