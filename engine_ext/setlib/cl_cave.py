"""cl_cave: 22편 검은 문 안쪽 동굴, 싸움이 끝난 자리 (engine_ext 2026-12, 전부 직접 모델링).

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 [-14..14, -16..12] 평평 (큰 얼룩, z=0). 가운데 [-10..10, -8..10] 비움.
- 벽: 큰 면으로 깎인 바위 껍질 한 겹 (겹친 바위 없음), 안쪽 면은 대략 |x| 13.5..15.5, y -17.5..13.5. 천장 약 13..17.
- 푸른 수정 무더기 6곳 (벽 가), 부서진 돌기둥 4개 (-10.5,-11) (10.8,-10.5) (-11.8,1) (11.8,4) + 누운 기둥 토막 (3.5,-12.5).
룩: cl_cave. 벽은 앞/뒤/왼/오른/천장 5 조각, 카메라가 밖이면 그 조각과 붙은 것이 숨는다.
"""
import math
import random

import bpy
from mathutils import Vector, noise

import cl_kit as C
import sets as S

CX, CY, RX, RY, SQ = 0.0, -2.0, 15.4, 15.4, 4.5


def _shell_pt(a, t):
    """a: 각도, t 0..1: 바닥 -> 천장 가운데."""
    if t < 0.6:
        z, k = -0.6 + 12.0 * (t / 0.6), 1.0 - 0.06 * (t / 0.6) ** 2
    else:
        q = (t - 0.6) / 0.4 * math.pi / 2
        z, k = 11.4 + 4.6 * math.sin(q), 0.94 * math.cos(q)
    c, s = math.cos(a), math.sin(a)
    x = RX * k * math.copysign(abs(c) ** (2 / SQ), c)
    y = RY * k * math.copysign(abs(s) ** (2 / SQ), s)
    p = Vector((CX + x, CY + y, z))
    n = noise.noise(p * 0.21) * 2.4 + noise.noise(p * 0.5 + Vector((7, 3, 1))) * 1.7
    out = Vector((x, y, 0)).normalized() if k > 0.05 else Vector((0, 0, 0))
    p += out * n * min(1.0, k * 1.6)
    if t >= 0.6:
        p.z += n * 0.9
    return p


def build(rng, lk):
    rng = random.Random(2203)
    mats = [C.M("cl_cv_rock%d" % i, c, 0.92, spec=0.15) for i, c in enumerate(("#6e7482", "#7c808c", "#626a7a"))]
    # ---------------- 바닥
    n = C._Nodes("cl_cv_floor", 0.88, 0.2)
    S.plane("cl_cv_floor", -22.0, -24.0, 22.0, 20.0, 0.0, n.done(n.blotch("#7c808c", "#6c7280", 0.16)))
    groups = {k: [] for k in ("front", "back", "left", "right", "top")}
    # ---------------- 바위 껍질 (큰 면, 각진 음영)
    NA, NT = 52, 12                                         # 격자를 흔들어 벽돌 줄처럼 보이지 않게
    P = [[_shell_pt(2 * math.pi * (i + (rng.uniform(-0.34, 0.34) if 0 < j < NT else 0.0) + 0.5 * (j % 2)) / NA,
                    (j + (rng.uniform(-0.34, 0.34) if 0 < j < NT else 0.0)) / NT) for i in range(NA)] for j in range(NT + 1)]
    faces = {k: [] for k in groups}
    for j in range(NT):
        for i in range(NA):
            i2 = (i + 1) % NA
            a = 2 * math.pi * (i + 0.5) / NA
            side = "right" if math.cos(a) > 0.7072 else "left" if math.cos(a) < -0.7072 else "front" if math.sin(a) > 0 else "back"
            key = "top" if (j + 0.5) / NT > 0.6 else side
            q = (P[j][i], P[j + 1][i], P[j + 1][i2], P[j][i2])
            tris = ((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3))
            for t in tris:
                faces[key].append(([tuple(q[k]) for k in t], rng.randint(0, 2)))
    for key, L in faces.items():
        me = bpy.data.meshes.new("cl_cv_" + key)
        me.from_pydata([v for f, _ in L for v in f], [], [(3 * k, 3 * k + 1, 3 * k + 2) for k in range(len(L))])
        for m in mats:
            me.materials.append(m)
        for k, (_, mi) in enumerate(L):
            me.polygons[k].material_index = mi
        groups[key].append(S._link(bpy.data.objects.new("cl_cv_" + key, me)))
    # ---------------- 벽 발치 바위 (바닥·벽 속으로 파묻힘)
    def rocks(key, pts):
        B = C.Batch("cl_cv_rocks_" + key)
        for k, (x, y, r) in enumerate(pts):
            C.K.lump(B, (x, y, r * 0.15), r, r * 0.9, r * 0.85, mats[k % 3], rng, 9, 6, 0.16)
        groups[key] += B.build()
    rocks("back", [(-7.0, -15.6, 1.9), (-2.4, -16.4, 1.5), (7.2, -15.8, 2.1)])
    rocks("left", [(-13.4, -6.0, 1.8), (-13.8, 6.5, 2.0)])
    rocks("right", [(13.5, -4.5, 2.0), (13.6, 9.2, 1.7)])
    rocks("front", [(-6.5, 12.6, 1.6), (6.0, 12.8, 1.8)])
    # ---------------- 푸른 수정 (조명 역할)
    cr = [C.crystal_mat("cl_cv_cry%d" % i, c, e) for i, (c, e) in enumerate((("#4cb4f4", 0.42), ("#7cd2fa", 0.5), ("#3c8ce8", 0.4)))]
    spots = [("back", -10.2, -14.2, 1.5, (0.3, 0.3)), ("back", 4.4, -15.4, 1.25, (0.0, 0.35)), ("back", 11.0, -14.0, 1.6, (-0.3, 0.3)),
             ("left", -13.3, -1.8, 1.3, (0.4, 0.0)), ("right", 13.2, 1.2, 1.4, (-0.4, 0.0)), ("left", -12.4, 10.0, 1.3, (0.3, -0.3))]
    for (key, x, y, s, (ox, oy)) in spots:
        B = C.Batch("cl_cv_cry")
        for k in range(5):                                   # 가운데 큰 것 + 둘레 4개, 밖으로 기움
            a = k * 1.571 + x
            dx, dy = (0.0, 0.0) if k == 4 else (math.cos(a), math.sin(a))
            L = (3.4 if k == 4 else rng.uniform(1.7, 2.4)) * s
            r = (0.62 if k == 4 else 0.42) * s
            d = Vector((dx * 0.45 + ox, dy * 0.45 + oy, 1.0)).normalized()
            p = Vector((x + dx * 0.5 * s, y + dy * 0.5 * s, -0.4))
            C.cyl(B, p, d, r * 0.85, L * 0.72, cr[k % 3], sides=6, r1=r)
            C.cyl(B, p + d * L * 0.7, d, r * 0.995, L * 0.34, cr[k % 3], sides=6, r1=0.03)
        groups[key] += B.build()
        C.light((x + ox * 3.4, y + oy * 3.4, 3.4 * s), "#a4d4ff", 300.0 * s, 1.2)
    # ---------------- 부서진 돌기둥
    st = C.noise("cl_cv_pillar", "#a4aabc", "#989fb2", scale=0.7, rough=0.85)
    sd2 = C.M("cl_cv_pillar_in", "#7c849a", 0.9)
    for (key, x, y, h) in (("back", -10.5, -11.0, 6.4), ("back", 10.8, -10.5, 4.0), ("left", -11.8, 1.0, 2.6), ("right", 11.8, 4.0, 5.2)):
        B = C.Batch("cl_cv_pil")
        B.box((x, y, 0.35), (3.0, 3.0, 0.9), sd2)
        N = 20
        jag = [h + (0.8 * math.sin(k * 0.9 + x) + rng.uniform(-0.35, 0.35)) for k in range(N)]
        ring = lambda r, zz: [(x + r * math.cos(2 * math.pi * k / N), y + r * math.sin(2 * math.pi * k / N), zz if isinstance(zz, float) else zz[k]) for k in range(N)]   # noqa: E731
        C.loft(B, [ring(1.1, 0.6), ring(1.02, jag)], st, False, False)
        C.loft(B, [ring(1.02, jag), ring(0.55, [v - 0.35 for v in jag]), ring(0.05, [h - 0.7] * N)], sd2, False, True)   # 부러진 단면 (속으로 오목)
        groups[key] += B.build()
    B = C.Batch("cl_cv_fallen")                              # 누운 토막
    C.cyl(B, (1.4, -12.9, 0.92), (1.0, 0.16, 0.0), 1.0, 4.6, st, sides=20)
    C.cyl(B, (1.3, -12.92, 0.92), (1.0, 0.16, 0.0), 0.72, 4.8, sd2, sides=20)
    fallen = B.build()
    for ob in fallen:                                        # 옆면만 매끈 (양 끝 판은 각지게)
        for q in ob.data.polygons:
            q.use_smooth = len(q.vertices) == 4
    groups["back"] += fallen
    # ---------------- 숨김
    for key, pp, nn in (("front", (0, 11.6, 0), (0, -1, 0)), ("back", (0, -15.2, 0), (0, 1, 0)), ("left", (-12.8, 0, 0), (1, 0, 0)),
                        ("right", (12.8, 0, 0), (-1, 0, 0)), ("top", (0, 0, 10.6), (0, 0, -1))):
        S.cutaway(groups[key], pp, nn)
    # ---------------- 인물용 빛 (또렷하게)
    C.area((0.0, 1.0, 11.0), "#e4ecff", 1000.0, size=14.0)
    C.area((-5.0, 11.0, 7.0), "#ffeedd", 520.0, size=9.0, rot=(math.radians(75), 0.0, math.radians(200)))
    C.area((0.0, -14.0, 9.0), "#8cc4ff", 600.0, size=9.0, rot=(math.radians(60), 0.0, 0.0))
