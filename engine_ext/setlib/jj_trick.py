# -*- coding: utf-8 -*-
"""jj_trick: 관 속 비밀 회상용 단순 무대 (38편 engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 가운데 (0,4), 바닥 반지름 17 의 둥근 그릇 모양 무대. 바닥이 이음매 없이 벽으로 말려 올라가 어느 쪽에서 봐도 빈 곳이 없음.
- 남보라에서 옥빛으로 이어지는 그림 같은 색. 뒤와 옆을 언덕 세 겹이 감쌈 (가운데에서 15 바깥, 높이 6 아래, 앞쪽은 바닥 밑으로 사라짐). 나머지는 모두 빈 무대.
룩: jj_trick_blue, jj_trick_red (범인 분위기 자주색)
"""
import math

import jj_kitb as J

F, K, S = J.F, J.K, J.S
CY, R0, RC = 4.0, 17.0, 8.0
C = {"blue": dict(z=("#4fb8a4", "#4a86b4", "#4a4f9e", "#33307a"), flo="#357c88", mid="#58ab9e", hill=("#3f7fa4", "#48689e", "#4a5496"), key="#fff0dc", fill="#e8ecff"),
     "red": dict(z=("#c4608a", "#96427e", "#642e6e", "#3a1e50"), flo="#6c2c56", mid="#9c4a74", hill=("#8c3a72", "#76336c", "#602c64"), key="#ffe6dc", fill="#ffe2ea")}


def paint(nm, c):
    """큰 붓 결: 높이에 따른 네 가지 색이 넓게 굽이치며 이어짐. 스스로도 살짝 빛나 그늘지지 않음."""
    def mk(name):
        n = K.Nodes(name, 0.95, 0.03)
        mm = n.math
        r = lambda v, a, b: F.D.ramp01(n, v, a, b)                                             # noqa: E731
        nz = F.noise(n, 0.075, 1.0)
        h = mm("ADD", n.z, mm("MULTIPLY", mm("SUBTRACT", nz, 0.5), 11.0))
        col = n.mix(r(h, 0.0, 5.0), c["z"][0], c["z"][1])
        col = n.mix(r(h, 4.0, 11.0), col, c["z"][2])
        col = n.mix(r(h, 10.0, 20.0), col, c["z"][3])
        dy = mm("SUBTRACT", n.y, CY)
        d = mm("SQRT", mm("ADD", mm("MULTIPLY", n.x, n.x), mm("MULTIPLY", dy, dy)))
        d = mm("ADD", d, mm("MULTIPLY", mm("SUBTRACT", nz, 0.5), 5.0))
        fl = n.mix(r(d, 3.0, 13.0), c["mid"], c["flo"])
        col = n.mix(r(n.z, 1.6, 0.0), col, fl)
        n.nt.links.new(col, n.b.inputs["Emission Color"])
        n.b.inputs["Emission Strength"].default_value = 0.22
        return n.done(col)
    return K.cached(nm, mk)


def build(rng, lk):
    k = lk.get("jj", "blue")
    c = C[k]
    prof = [(0.05, 0.0)] + [(R0 * i / 8, 0.0) for i in range(1, 9)]
    prof += [(R0 + RC * math.sin(a), RC * (1 - math.cos(a))) for a in (math.radians(90 * i / 18) for i in range(1, 19))]
    prof += [(R0 + RC, z) for z in (12.0, 18.0, 26.0, 36.0, 46.0)] + [(R0 + RC - 6, 50.0), (0.05, 51.0)]
    B = K.SB("jj_b_bowl")
    n = 96
    K.loft(B, [[(r * math.cos(J.TAU * i / n), CY + r * math.sin(J.TAU * i / n), z) for i in range(n)][::-1] for r, z in prof], paint("jj_b_paint_" + k, c), cap0=True, cap1=True)
    for o in B.build(shadows=False):
        o.visible_shadow = False
    for i, (R, h, a) in enumerate(((19.6, 5.4, 0.9), (17.4, 3.8, 0.75), (15.4, 2.3, 0.55))):             # 무대를 감싸는 언덕 세 겹 (두툼한 종이 오림 느낌)
        B = K.SB("jj_b_hill%d" % i)
        rows = []
        for j in range(161):
            t = math.radians(-148 + 296 * j / 160)                       # 0 = 뒤(-y). 앞쪽(카메라 자리)으로 갈수록 바닥 밑으로 사라짐
            z = h + a * math.sin(4.0 * t + 2.1 * i) + 0.4 * a * math.sin(9.0 * t + 1.3 * i)
            z = -0.7 + (z + 0.7) * (1.0 - K.ss((abs(math.degrees(t)) - 48.0) / 82.0))
            rows.append([((R + d) * math.sin(t), CY - (R + d) * math.cos(t), max(zz, -1.4)) for d, zz in ((0.35, -1.4), (0.35, z - 0.16), (0.2, z), (-0.2, z), (-0.35, z - 0.16), (-0.35, -1.4))])
        K.loft(B, rows, J.P(c["hill"][2 - i], 0.95, 0.03))
        J.A.done(B, 50, shadows=False)
    K.area((0.0, 3.0, 13.0), c["key"], 380.0, size=7.0).data.use_shadow = True
    K.area((0.0, 15.0, 13.0), c["key"], 320.0, size=9.0)
    K.front_fill(c["fill"], 1.05, 10.0)
    S.sun(0.5, 12.0, 180.0, c["fill"], 20.0, False).data.specular_factor = 0.0
    J.foot_key(c["key"], 1.7)
