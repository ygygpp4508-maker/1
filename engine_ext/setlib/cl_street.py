"""cl_street: 22편 도시 큰 네거리 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨·상표 없음).

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 아스팔트 z=0 (횡단보도·노란 선은 바닥 재질 안의 색: 겹친 판 없음). 먹물 얼룩은 z 0.06 그대로 놓으면 됨.
  횡단보도: 앞 y 10..14, 뒤 y -24..-20, 양옆 |x| 17.5..21.5.
- 빈 무대 [-16..16, -14..14]. 보스 자리 (0,-16): 둘레 반지름 10 도 비움. 뒤로 큰길 (x -7..7) 이 뚫려 하늘이 열림.
- 보도 (윗면 z 0.3): 뒤 y<-25.5 |x|>7, 양옆 |x|>22.5 (y>4 / y<-13).
- 빌딩: 뒤 줄 y<-28, 양옆 |x|>26, 높이 14~34. 앞쪽(+y) 빌딩 줄은 y>62 (반대 방향 샷의 배경).
- 부서진 차 (-20.5,-8) (20.5,1), 가로등 (±8.2,-26.5) (±23.4,-14) (±23.4,5.2), 화단.
- 검은 문: 낮 룩에서만 하늘 멀리 (-5,-165,74), 폭 약 26. 키 no_gate 로 끔.
룩: cl_street_day (기본) / cl_street_night / cl_street_stars / cl_street_dawn.
"""
import math
import random

import bpy

import cl_kit as C
import sets as S

PAL = (("#d8c4a4", "#a8835e"), ("#9fb4c8", "#64809c"), ("#d49a80", "#9c6450"), ("#c9ccd2", "#7f8896"), ("#a9bda4", "#6c8a6e"),
       ("#b8a8c8", "#7c6a96"))


def tower(B, x0, x1, y0, y1, h, pal, faces, mode, rng, shop=True, big=1.0):
    """블록 빌딩: 몸통 + 층 띠 + 지붕 테 + 굵은 창 판. faces: 창을 낼 면 (dx, dy) 목록."""
    wall = C.noise("cl_bw_" + pal[0][1:], pal[0], pal[0], scale=0.3, rough=0.85)
    trim = C.M("cl_bt_" + pal[1][1:], pal[1], 0.75)
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    B.box((cx, cy, h / 2 - 0.2), (w, d, h + 0.4), wall)
    B.box((cx, cy, h + 0.35), (w + 0.9, d + 0.9, 1.1), trim)
    B.box((cx, cy, 4.75), (w + 0.5, d + 0.5, 0.6), trim)
    if rng.random() < 0.7:
        B.box((cx + rng.uniform(-0.15, 0.15) * w, cy, h + 1.9), (w * 0.42, d * 0.42, 2.6), trim)
    night = mode in ("night", "stars")
    if night:
        lit = [C.glow(c, 1.0) for c in ("#ffd890", "#ffc878", "#ffe8b8")]
        off = C.M("cl_win_off", "#343a5c", 0.35, spec=0.5)
    else:
        lit = [C.glow(c, 0.8) for c in (("#bfe2f4", "#a8d4ee", "#d2ecf8") if mode == "day" else ("#ffe4b0", "#ffd498", "#fff0d0"))]
        off = C.M("cl_win_day", "#5f86a8" if mode == "day" else "#94869c", 0.3, spec=0.5)
    ww, wh, px, pz = 2.5 * big, 2.5 * big, 4.3 * big, 4.7 * big
    for (dx, dy) in faces:
        span = w if dy else d
        nx = max(1, int((span - 1.4) // px))
        nz = max(1, int((h - 5.6) // pz))
        fx, fy = cx + dx * w / 2, cy + dy * d / 2

        def put(u, z, su, sz, out, m):                       # out: 벽 앞으로 나온 길이 (나머지는 벽 속)
            t = out + min(0.6, out * 2 + 0.2)                                    # 벽 속 깊이도 판마다 다르게 (묻힌 뒷면끼리도 안 겹침)
            c = out - t / 2
            B.box((fx + dx * c + (u if dy else 0.0), fy + dy * c + (u if dx else 0.0), z),
                  (su, t, sz) if dy else (t, su, sz), m)
        for i in range(nx):
            u = (i - (nx - 1) / 2) * px
            for j in range(nz):
                z = 5.9 + wh / 2 + j * pz
                put(u, z, ww + 0.5, wh + 0.5, 0.1, trim)
                put(u, z, ww, wh, 0.2, lit[rng.randint(0, 2)] if rng.random() < (0.5 if night else 0.42) else off)
        if shop:                                             # 1층: 넓은 진열창 + 문 + 단색 차양
            put(-span * 0.12, 2.35, span * 0.5, 2.7, 0.12, lit[0] if rng.random() < 0.75 else off)
            put(span * 0.31, 1.95, 1.9, 3.7, 0.16, trim)
            put(0.0, 4.15, span * 0.86, 0.5, 1.2, C.M("cl_awn_%d" % (int(cx) % 3), ("#d8705c", "#4f9c9a", "#e0ac4c")[int(cx) % 3], 0.8))


def car(name, x, y, yaw, color, side):
    """부서진 차 (오리지널 둥근 상자형): 찌그러진 앞, 들린 보닛, 빠진 앞바퀴 -> 한쪽으로 기움."""
    root = S._link(bpy.data.objects.new(name, None))
    root.location = (x, y, 0.0)
    root.rotation_euler = (0.0, 0.0, math.radians(yaw))
    tilt = S._link(bpy.data.objects.new(name + "_t", None))
    tilt.parent = root
    tilt.rotation_euler = (math.radians(3.0 * side), math.radians(3.5), 0.0)
    tilt.location = (0.0, 0.0, 0.05)
    paint = C.M("cl_car_" + color[1:], color, 0.4, spec=0.45)
    dark = C.M("cl_car_dark", "#2a2e38", 0.6)
    glass = C.M("cl_car_glass", "#6c8ca4", 0.2, spec=0.6)
    P = lambda *a, **k: C.profile(*a, parent=tilt, **k)      # noqa: E731
    R = lambda *a, **k: C.rbox(*a, parent=tilt, **k)         # noqa: E731
    P(name + "_body", [(-4.0, 0.75), (3.5, 0.75), (3.75, 1.25), (3.3, 1.75), (2.2, 2.05), (1.6, 2.2), (-3.7, 2.25), (-4.1, 1.8)], 3.5, paint, bevel=0.2)
    P(name + "_cab", [(-3.2, 2.0), (1.5, 2.0), (0.6, 3.55), (-2.4, 3.6)], 2.95, paint, bevel=0.2)
    for sd in (-1, 1):                                       # 옆 창 (캐빈 옆면에서 0.06 나옴)
        P(name + "_sw", [(-2.7, 2.38), (-1.05, 2.38), (-1.05, 3.28), (-2.15, 3.28)], 0.3, glass, bevel=0.04, loc=(0.0, sd * 1.385, 0.0))
        P(name + "_sw2", [(-0.75, 2.38), (0.9, 2.38), (0.38, 3.28), (-0.75, 3.28)], 0.3, glass, bevel=0.04, loc=(0.0, sd * 1.385, 0.0))
    a = math.atan2(1.55, -0.9)                               # 앞 유리 (비스듬)
    R(name + "_ws", (1.07, 0.0, 2.78), (1.25, 2.4, 0.16), glass, bevel=0.04, rot=(0.0, -a, 0.0))
    R(name + "_hood", (2.5, 0.12, 2.62), (1.9, 3.0, 0.16), paint, bevel=0.06, rot=(math.radians(4), math.radians(-34), math.radians(5)))
    R(name + "_eng", (2.55, 0.0, 1.95), (1.3, 2.2, 0.5), dark, bevel=0.1)
    R(name + "_bump", (3.72, 0.35, 0.95), (0.4, 3.1, 0.5), dark, bevel=0.12, rot=(math.radians(7), 0.0, math.radians(-9)))
    R(name + "_bumpr", (-4.12, 0.0, 1.0), (0.4, 3.3, 0.5), dark, bevel=0.12)
    B = C.Batch(name + "_wheels")
    tire, hub = C.M("cl_tire", "#23252c", 0.8), C.M("cl_hub", "#b4bac4", 0.4)
    for (wx, sd) in ((-2.5, -1), (-2.5, 1), (2.35, -side)):
        C.cyl(B, (wx, sd * 1.32, 0.78), (0, sd, 0), 0.8, 0.62, tire, sides=24)
        C.cyl(B, (wx, sd * 1.8, 0.78), (0, sd, 0), 0.42, 0.22, hub, sides=16)
    for ob in B.build():
        ob.parent = tilt
    F = C.Batch(name + "_loose")                             # 빠져서 바닥에 누운 바퀴 + 떨어진 문짝
    C.cyl(F, (4.1, side * 2.9, -0.05), (0, 0, 1), 0.8, 0.63, tire, sides=24)
    C.cyl(F, (4.1, side * 2.9, 0.3), (0, 0, 1), 0.42, 0.36, hub, sides=16)
    for ob in F.build():
        ob.parent = root


def far_gate():
    """하늘 멀리 뜬 검은 문 (굵은 타원 테 + 소용돌이 팔 3개, 발광 불투명)."""
    cx, cy, cz, rx, rz = -5.0, -165.0, 74.0, 11.0, 15.5
    B = C.SB("cl_far_gate")
    n = 72
    rim, deep, arm = C.glow("#4a2c78", 1.0), C.glow("#140a26", 1.0), C.glow("#7c4cc0", 1.0)
    rings = []
    for k in range(n):                                       # 테: 타원을 따라 도는 굵은 관
        a = 2 * math.pi * k / n
        rings.append([(cx + (rx + 1.5 * math.cos(t)) * math.cos(a), cy + 1.5 * math.sin(t), cz + (rz + 1.5 * math.cos(t)) * math.sin(a))
                      for t in (2 * math.pi * j / 12 for j in range(12))])
    C.loft(B, rings + [rings[0]], rim, False, False)
    vs, fs = B.parts.setdefault(deep, ([], []))
    o = len(vs)
    vs += [(cx + rx * math.cos(2 * math.pi * k / n), cy, cz + rz * math.sin(2 * math.pi * k / n)) for k in range(n)]
    fs.append(tuple(o + k for k in reversed(range(n))))
    vs, fs = B.parts.setdefault(arm, ([], []))
    for s in range(3):
        o, m = len(vs), 28
        for k in range(m + 1):
            t = k / m
            a = s * 2.094 + t * 3.6
            for q in (-1, 1):
                r = 0.08 + 0.78 * t + q * 0.075 * math.sin(math.pi * min(1.0, t * 1.02 + 0.02))
                vs.append((cx + rx * r * math.cos(a), cy + 1.0, cz + rz * r * math.sin(a)))
        for k in range(m):
            p = o + 2 * k
            fs.append((p, p + 1, p + 3, p + 2))
    for ob in B.build(shadows=False):
        ob.name = "cl_far_gate"


def sky_stars():
    """하늘 가득 굵은 별 (먼 반구, 크기 3단, 서로 떨어지게). 가운데를 향한 별 판이라 카메라가 움직여도 안정."""
    rng = random.Random(2222)
    B = C.Batch("cl_stars")
    mats = [C.glow(c, s) for c, s in (("#fffbe8", 2.2), ("#cfe6ff", 1.9), ("#ffeeb0", 2.2))]
    pts = []
    tries = 0
    while len(pts) < 460 and tries < 20000:
        tries += 1
        az, el = rng.uniform(0, 2 * math.pi), math.asin(rng.uniform(0.1, 0.99))
        r = 4.8 if len(pts) < 50 else (3.3 if len(pts) < 190 else 2.2)
        p = (260 * math.cos(el) * math.sin(az), 260 * math.cos(el) * math.cos(az), 260 * math.sin(el))
        if all(sum((p[i] - q[i]) ** 2 for i in range(3)) > (r * 2.0 + q[3] * 2.0 + 3.0) ** 2 for q in pts):
            pts.append(p + (r,))
    for k, p in enumerate(pts):
        C.star(B, p[:3], p[3], mats[k % 3], rot=rng.uniform(-0.4, 0.4))
    B.build(shadows=False)


def build(rng, lk):
    rng = random.Random(2201)
    mode = lk.get("street", "day")
    night = mode in ("night", "stars")
    # ---------------- 바닥 (한 장, 칠은 재질 안에서)
    road = C.road_mat("cl_road", "#5c616c", "#666b76", "#e6e5de", "#e8b444",
                      [(-14.4, 14.4, 10.0, 14.0, "x", -14.4, 3.2), (-6.4, 6.4, -24.0, -20.0, "x", -6.4, 3.2),
                       (17.5, 21.5, -11.2, 1.6, "y", -11.2, 3.2), (-21.5, -17.5, -11.2, 1.6, "y", -11.2, 3.2)],
                      [(-0.35, 0.35, -200.0, -27.0), (-0.35, 0.35, 18.0, 200.0),
                       (25.0, 200.0, -5.35, -4.65), (-200.0, -25.0, -5.35, -4.65)])
    S.plane("cl_road", -240.0, -240.0, 240.0, 240.0, 0.0, road)
    # ---------------- 보도 (윗면 0.3, 연석 테)
    W = C.Batch("cl_walk")
    wm = C.tile_mat("cl_walk_m", "#c2beb6", "#b6b2aa", "#a29e98", tile=3.0, gw=0.16, rough=0.8)
    curb = C.M("cl_curb", "#dcd8ce", 0.75)
    blocks = []
    for sd in (-1, 1):
        blocks += [(sd * 7.0, sd * 130.0, -140.0, -25.5), (sd * 22.5, sd * 130.0, -25.5, -13.0), (sd * 22.5, sd * 130.0, 4.0, 56.0)]
    for (xa, xb, ya, yb) in blocks:
        x0, x1 = min(xa, xb), max(xa, xb)
        W.box(((x0 + x1) / 2, (ya + yb) / 2, -0.05), (x1 - x0, yb - ya, 0.7), wm)
    cb = 0.6                                                 # 연석: 보도 밖으로 0.1 나오고 0.05 높음, 서로 끝을 비켜 놓음
    for sd in (-1, 1):
        W.box((sd * 7.2, -82.7, -0.03), (cb, 114.6, 0.72), curb)
        W.box((sd * 14.8, -25.7, 0.0), (14.6, cb, 0.78), curb)
        W.box((sd * 22.7, -19.2, -0.03), (cb, 12.3, 0.72), curb)
        W.box((sd * 72.6, -13.2, 0.0), (100.3, cb, 0.78), curb)
        W.box((sd * 72.6, 4.2, 0.0), (100.3, cb, 0.78), curb)
        W.box((sd * 22.7, 30.1, -0.03), (cb, 51.0, 0.72), curb)
    W.build()
    # ---------------- 빌딩
    T = C.Batch("cl_towers")
    p = 0
    for sd in (-1, 1):                                       # 뒤 줄 (앞면 y=-29.., 큰길 옆 줄지어 멀어짐)
        x, first = 9.6, True
        for (w, h) in (((10.0, 20.0), (11.0, 31.0), (12.0, 24.0)) if sd < 0 else ((10.0, 25.0), (11.0, 18.0), (12.0, 33.0))):
            a, b = sd * x, sd * (x + w)
            tower(T, min(a, b), max(a, b), -46.0, -29.0 - (0.0 if first else 0.8), h, PAL[p % 6], [(0, 1)] + ([(-sd, 0)] if first else []), mode, rng)
            x += w + 0.8
            first = False
            p += 1
        y = -47.5
        for k, (d, h) in enumerate(((16.0, 30.0 if sd < 0 else 17.0), (18.0, 22.0 if sd < 0 else 28.0), (20.0, 26.0 if sd < 0 else 20.0))):
            a, b = sd * (10.2 + 0.7 * k), sd * 26.0
            tower(T, min(a, b), max(a, b), y - d, y, h, PAL[(p + 2) % 6], [(0, 1), (-sd, 0)], mode, rng, shop=False, big=1.25)
            y -= d + 1.2
            p += 1
        for k, (ya, yb, h) in enumerate(((-27.0, -15.5, 27.0 if sd > 0 else 16.0), (6.8, 20.0, 19.0 if sd > 0 else 28.0), (21.0, 36.0, 24.0), (37.0, 54.0, 17.0))):
            a, b = sd * (27.0 + 0.6 * (k % 2)), sd * 41.0     # 양옆 (안쪽 면 |x|>26)
            tower(T, min(a, b), max(a, b), ya, yb, h, PAL[(p + 1) % 6], [(-sd, 0), (0, -1 if k else 1)], mode, rng)
            p += 1
        for k, x in enumerate((46.0, 60.5, 75.0)):            # 옆 큰길 멀리
            for (ya, yb) in ((-28.0, -15.8), (6.8, 21.0)):
                a, b = sd * x, sd * (x + 13.0)
                tower(T, min(a, b), max(a, b), ya, yb, (18.0, 24.0, 15.0)[k], PAL[(p + k) % 6], [(-sd, 0), (0, 1 if ya < 0 else -1)], mode, rng, shop=False, big=1.25)
        tower(T, min(sd * 100, sd * 116), max(sd * 100, sd * 116), -40.0, 30.0, 17.0, PAL[p % 6], [(-sd, 0)], mode, rng, shop=False, big=1.8)
    for k, x in enumerate((-44.0, -26.0, -9.0, 9.0, 26.0, 44.0)):   # 큰길 끝(뒤) + 반대편(앞)
        tower(T, x - 7.8, x + 7.8, -142.0, -124.0 - k % 2, (16.0, 24.0, 13.0, 18.0, 27.0, 15.0)[k], PAL[k % 6], [(0, 1)], mode, rng, shop=False, big=1.8)
        tower(T, x - 7.8, x + 7.8, 62.0 + k % 2, 80.0, (22.0, 30.0, 17.0, 24.0, 32.0, 19.0)[k], PAL[(k + 3) % 6], [(0, -1)], mode, rng)
    T.build()
    # ---------------- 가로등·화단
    G = C.SB("cl_lamps")
    lamps = []
    for sd in (-1, 1):
        lamps.append(C.lamp(G, sd * 8.2, -26.5, night, arm=(0.0, 1.0)))
        lamps.append(C.lamp(G, sd * 23.4, -14.0, night, arm=(-sd, 0.0)))
        lamps.append(C.lamp(G, sd * 23.4, 5.2, night, arm=(-sd, 0.0)))
    G.build()
    P = C.SB("cl_beds")
    for sd in (-1, 1):
        C.planter(P, sd * 13.2, -27.2, 5.0, 1.9, rng, z0=0.3)
        C.planter(P, sd * 24.8, 12.5, 2.0, 6.0, rng, tree=True, z0=0.3)
        C.planter(P, sd * 24.6, -20.5, 2.0, 5.0, rng, tree=True, z0=0.3)
    for ob in P.build():
        if ob.data.materials[0].name in ("cl_planter", "cl_soil"):
            for q in ob.data.polygons:
                q.use_smooth = False
    # ---------------- 부서진 차
    car("cl_carA", -20.5, -8.0, 62.0, "#4f86c6", 1)
    car("cl_carB", 20.5, 1.0, -118.0, "#e0a63e", -1)
    # ---------------- 하늘
    if mode == "day" and not lk.get("no_gate"):
        far_gate()
    if mode == "stars":
        sky_stars()
    # ---------------- 빛
    if night:
        warm = "#ffd49a"
        for (x, y, z) in lamps:
            C.light((x, y, z), warm, 700.0, 0.8)
        cool = "#e0d4f0" if mode == "night" else "#c0d8ff"
        C.area((0.0, 26.0, 13.0), cool, 2600.0, size=24.0, rot=(math.radians(62), 0.0, math.radians(180)))
        C.area((0.0, -34.0, 24.0), "#9a7cf0" if mode == "night" else "#7cb0ff", 3000.0, size=20.0, rot=(math.radians(50), 0.0, 0.0))   # 뒤 테두리 빛
        C.area((0.0, -2.0, 24.0), "#ffe6c4", 900.0, size=26.0)
