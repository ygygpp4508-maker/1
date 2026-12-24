"""sand_rim: 마을 바깥, 금지된 유리 끝 (7편). 바람 결 모래 언덕이 -y 쪽 거대한 곡면 유리벽까지 올라감.
유리 너머는 거인의 방 (어두운 나무 바닥, 멀리 스탠드 불빛). 카메라는 +y 에서 유리 쪽을 봄. 룩: sand_dusk. (engine_ext, 2026-12)"""
import math

from mathutils import Vector, noise

import sand_kit as K
import sets as S


def build(rng, lk):
    m = K.mats()
    GY = -14.0          # 유리 위치 (원점에서 -y)

    def h(x, y):
        d = max(0.0, y - GY)
        base = 1.6 * noise.noise(Vector((x * 0.04, y * 0.04, 0.5))) + 0.6 * noise.noise(Vector((x * 0.11, y * 0.11, 2.0)))
        ramp = 3.0 * math.exp(-d / 6.0)                 # 유리에 기대 쌓인 모래
        flat = min(1.0, max(0.0, (14.0 - math.hypot(x, y - 2)) / 8.0))
        return (base + ramp) * (1.0 - 0.8 * flat) + 0.0
    g = K.terrain("sd_rimground", 120.0, 200, h, m["sand"])
    for v in g.data.vertices:
        if v.co.y < GY - 0.5:
            v.co.z = -0.5
    # 곡면 유리벽 (반지름 큰 원의 일부)
    Rr = 300.0
    cy = GY - Rr
    verts, faces = [], []
    n = 80
    for i in range(n + 1):
        a = math.radians(-25 + 50 * i / n)
        x, y = Rr * math.sin(a), cy + Rr * math.cos(a)
        for z in (-2.0, 140.0):
            verts.append((x, y, z))
    for i in range(n):
        faces.append((i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1))
    gl = K._mesh_ob("sd_rimglass", verts, faces, m["glass"])
    gl.visible_shadow = False
    # 유리 아래 받침 나무 테 + 황동 띠 (유리 너머로 보이는 모래시계 바닥판)
    K.blob_box("sd_rimbase", (0, GY - 6, -3), (420, 8, 6), m["wood"], round_=1.5, wobble=0.2, levels=0)
    # 유리 너머: 거인의 방 바닥(나무)과 먼 벽, 스탠드 불빛
    floor = K.wood_mat("sd_giantfloor", "#5a3a22", "#6e4a2c", 0.05)
    S.plane("sd_outfloor", -900, -900, 900, GY - 12, -30.0, floor)
    wall = K.adobe_mat("sd_giantwall", "#3a3040", "#443848")
    K.blob_box("sd_outwall", (0, -260, 200), (1800, 10, 500), wall, round_=2.0, wobble=0.0, levels=0)
    K.light((140, -150, 160), "#ffcf8a", 2.0e6, radius=20.0)
    # 유리 너머 거대한 물건들: 연필꽂이 컵 + 쌓인 책 (크기 비교)
    cup = K.clay_mat("sd_cup", "#3a6a9a")
    K.lathe("sd_bigcup", [(40, 0), (42, 120), (44, 124), (40, 124)], cup, 64, loc=(-140, -170, -30), cap_top=False)
    for i, c in enumerate(("#8a2a2a", "#2a4a7a", "#d8c8a0")):
        K.blob_box("sd_bigbook", (110, -160, -30 + 18 * i + 9), (190, 130, 18), K.cloth_mat("sd_book%d" % i, c),
                   yaw=8 * i - 6, round_=3.0, wobble=0.0, levels=0)
    # 유리 가에 쌓인 바위 몇 개 + 마른 풀
    M = K.Merge("sd_rimrocks")
    for i in range(14):
        x = rng.uniform(-40, 40)
        y = rng.uniform(GY + 1, GY + 12)
        M.pebble((x, y, h(x, y)), rng.uniform(0.8, 2.2), m["stone"], squash=0.6, seed=i, yaw=rng.uniform(0, 3))
    M.build()
    G = K.Merge("sd_grass")
    gm = K.leaf_mat("sd_drygrass", "#9a8a4a", "#b8a660")
    for i in range(60):
        x, y = rng.uniform(-30, 30), rng.uniform(GY + 2, 20)
        z = h(x, y)
        for j in range(5):
            a = rng.uniform(0, 6.28)
            L = rng.uniform(0.6, 1.4)
            G.add([(x, y, z), (x + 0.08, y, z), (x + math.cos(a) * 0.4, y + math.sin(a) * 0.4, z + L)], [(0, 1, 2)], gm)
    G.build(shadows=False)
