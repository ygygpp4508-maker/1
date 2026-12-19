# -*- coding: utf-8 -*-
"""14편 "지구행 마지막 우주선, 좌석은 하나" 소품 (전부 직접 모델링, 2026-12, 상업용 OK).

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (engine_ext/sp_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 1 스터드 = 캐릭터 키의 약 1/5. 글씨는 Black Han Sans (OFL).

반짝임(z-fighting) 방지 규칙: 서로 닿는 부품은 같은 평면에 면을 두지 않는다. 판 위에 붙는 부품은 앞면을
0.04 이상 띄우고, 둘러싸는 띠·고리는 반지름을 0.04 이상 키운다. 반투명 재질은 쓰지 않는다 (노이즈 반짝임 방지).

- shuttle: 지구행 셔틀 "하늘섬 7" (흰 몸통 + 주황 띠, 둥근 조종석 유리, 뒤로 젖힌 짧은 날개, 엔진 셋)
- station_ext / station_dark: 정거장 하늘섬 7호 바깥 모습 (가운데 기둥, 고리형 거주 구역, 태양광 날개, 온실 돔)
- earth: 지구 (바다, 대륙, 극지 얼음, 구름 껍질)
- meteor_s / meteor_m / meteor_big: 운석 (울퉁불퉁 돌, 큰 것은 붉게 달아오른 금)
- oxygen_can (손), oxygen_tank, oxygen_tank_ma (마 회장 소유 금색 꼬리표)
- score_board_ma / score_board_noah: 최종 포인트 전광판 (발표 / 뒤집힌 뒤)
- reactor_core (고장 불꽃), guard_bot, alarm_light / alarm_light_off, flight_sim, flight_yoke, holo_moa / holo_moa_red
"""
import math
import random

WHITE = "#eef1f5"
HULL2 = "#c9d0da"
ORANGE = "#ff8a2a"
DARK = "#1a1f2b"
STEEL = "#5a6274"
GUN = "#3a404c"
GLASS = "#0e2438"
CYAN = "#46e6ff"
RED = "#ff3646"
AMBER = "#ffb02e"
GOLD = "#ffcf5a"
GREEN = "#5bff9a"
FIRE = "#ff4a10"
FIRE2 = "#ffd24a"


# ------------------------------------------------------------------ 도우미
def _mesh(k, verts, faces, color, rough=0.5, emit=0.0, smooth=True, mats=None, extra=()):
    """자유 메시 하나. mats: 면마다 재질 번호 (0 = color, 1.. = extra 의 색)."""
    import bmesh
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    for i, f in enumerate(faces):
        try:
            fc = bm.faces.new([vs[j] for j in f])
            if mats:
                fc.material_index = mats[i]
        except ValueError:
            pass
    bm.normal_update()
    ob = k._ob(bm, color, (0, 0, 0), (0, 0, 0), rough, emit, 0.0, smooth)
    _add_mats(ob, extra)
    return ob


def _add_mats(ob, extra):
    import proplib
    for e in extra:
        col, rough, em = (e if isinstance(e, tuple) else (e, 0.6, 0.0))
        ob.data.materials.append(proplib._m(col, rough, em))


def _seg(k, p0, p1, r0, r1, color, rough=0.5, emit=0.0, sides=12):
    """p0 -> p1 원기둥 (끝 반지름 r0, r1)."""
    from mathutils import Vector
    a, b = Vector(p0), Vector(p1)
    d = b - a
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    return k.cyl(r0, d.length, tuple((a + b) / 2), color, rot=tuple(math.degrees(v) for v in q), r2=r1, sides=sides,
                 rough=rough, emit=emit, bevel=0.0)


def _tube(k, pts, radii, color, sides=12, rough=0.5, emit=0.0, flat=1.0, up=(0, 0, 1)):
    """곡선을 따라가는 매끈한 관. flat: up 방향 지름 배율 (1 = 원, 0.7 = 납작한 타원)."""
    from mathutils import Vector
    P = [Vector(p) for p in pts]
    n = len(P)
    if isinstance(radii, (int, float)):
        radii = [radii] * n
    T = []
    for i in range(n):
        d = P[min(n - 1, i + 1)] - P[max(0, i - 1)]
        T.append(d.normalized() if d.length > 1e-9 else Vector((0, 0, 1)))
    U = Vector(up)
    if abs(T[0].dot(U)) > 0.95:
        U = Vector((1, 0, 0))
    N = (U - T[0] * U.dot(T[0])).normalized()
    verts, faces, rings = [], [], []
    for i in range(n):
        if i:
            M = N - T[i] * N.dot(T[i])
            N = M.normalized() if M.length > 1e-9 else N
        Bv = T[i].cross(N)
        ring = []
        for s in range(sides):
            a = 2 * math.pi * s / sides
            v = P[i] + (N * math.cos(a) * flat + Bv * math.sin(a)) * max(radii[i], 0.004)
            ring.append(len(verts))
            verts.append(tuple(v))
        rings.append(ring)
    for i in range(n - 1):
        for s in range(sides):
            a, b = rings[i][s], rings[i][(s + 1) % sides]
            faces.append((a, b, rings[i + 1][(s + 1) % sides], rings[i + 1][s]))
    for end, rev in ((0, True), (n - 1, False)):
        c = len(verts)
        verts.append(tuple(P[end]))
        r = rings[end]
        for s in range(sides):
            f = (r[s], r[(s + 1) % sides], c)
            faces.append(f[::-1] if rev else f)
    return _mesh(k, verts, faces, color, rough, emit)


def _prism(k, pts2, thick, color, plane="xy", off=0.0, rough=0.5, emit=0.0):
    """2D 다각형 (볼록 아니어도 됨, 순서대로) 을 thick 두께로 세운 판. plane xy: 수평 (z=off), yz: 세로 (x=off),
    xz: 정면 판 (y=off)."""
    n = len(pts2)

    def P(a, b, w):
        return {"xy": (a, b, off + w), "yz": (off + w, a, b), "xz": (a, off + w, b)}[plane]
    verts = [P(a, b, -thick / 2) for a, b in pts2] + [P(a, b, thick / 2) for a, b in pts2]
    faces = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    ob = _mesh(k, verts, faces, color, rough, emit, smooth=False)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def _text(k, body, loc, size, color, emit=6.0, yaw=0.0, extrude=0.04):
    import cyber_kit as C
    ob = C.text(body, loc, size, color, emit=emit, yaw=yaw, extrude=extrude)
    ob.parent = k.root
    return ob


def _blob(k, r, center, seed, color, color2=None, rough=0.9, bump=0.28, sub=3, squash=(1, 1, 1), craters=6,
          vein=None, vein_t=0.62):
    """울퉁불퉁한 돌덩이 (운석). 노이즈로 부풀리고 구덩이를 판다. color2 / vein: 면마다 다른 재질."""
    import bmesh
    from mathutils import Vector, noise
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    off = Vector((rnd.uniform(-50, 50), rnd.uniform(-50, 50), rnd.uniform(-50, 50)))
    cr = [(Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized(), rnd.uniform(0.18, 0.42))
          for _ in range(craters)]
    for v in bm.verts:
        d = v.co.normalized()
        h = 1.0 + bump * noise.noise(d * 1.6 + off) + bump * 0.45 * noise.noise(d * 4.0 + off * 1.3)
        for c, cw in cr:
            a = d.angle(c)
            if a < cw:
                s = a / cw
                h -= 0.16 * (1 - s * s) - (0.07 * math.exp(-((s - 1) / 0.25) ** 2))
        v.co = Vector((d.x * squash[0], d.y * squash[1], d.z * squash[2])) * h * r + Vector(center)
    for f in bm.faces:
        c = f.calc_center_median() - Vector(center)
        dn = c.normalized()
        if vein is not None and abs(noise.noise(dn * 2.6 + off * 0.7)) < 0.035 and noise.noise(dn * 1.1 + off) > -0.1:
            f.material_index = 2
        elif color2 and noise.noise(dn * 2.4 + off * 0.5) > vein_t - 0.6:
            f.material_index = 1
    ob = k._ob(bm, color, (0, 0, 0), (0, 0, 0), rough, 0.0, 0.0, True)
    _add_mats(ob, [(color2 or color, rough, 0.0)] + ([(vein, 0.4, 5.0)] if vein else []))
    return ob


# ------------------------------------------------------------------ 셔틀
def _hull_r(t):
    """셔틀 몸통 반지름 (t = 0 꼬리 .. 1 코)."""
    if t < 0.08:
        return 3.6 + 5.0 * t
    if t < 0.62:
        return 4.0 + 0.4 * math.sin((t - 0.08) / 0.54 * math.pi)
    s = (t - 0.62) / 0.38
    return max(0.15, 4.0 * math.sqrt(max(0.0, 1 - s ** 1.8)))


def shuttle(k):
    """지구행 셔틀 '하늘섬 7': 길이 28 (y -14..14, 코가 +y), 폭 21, 몸통 중심 z 5.5."""
    zc, L0, L1 = 5.5, -14.0, 14.0
    n = 40
    ts = [i / (n - 1) for i in range(n)]
    ys = [L0 + (L1 - L0) * t for t in ts]
    pts = [(0, y, zc) for y in ys]
    _tube(k, pts, [_hull_r(t) for t in ts], WHITE, sides=28, rough=0.3, flat=0.8)
    # 주황 띠 두 줄 (몸통보다 0.06 크게)
    for (t0, t1) in ((0.30, 0.34), (0.38, 0.40)):
        tt = [t0 + (t1 - t0) * i / 3 for i in range(4)]
        _tube(k, [(0, L0 + (L1 - L0) * t, zc) for t in tt], [_hull_r(t) + 0.07 for t in tt], ORANGE, sides=28,
              rough=0.4, flat=(_hull_r(t0) * 0.8 + 0.07) / (_hull_r(t0) + 0.07))
    # 둥근 조종석 유리 (코 위)
    k.sphere(2.2, (0, 8.6, zc + 2.0), GLASS, scale=(1.0, 1.6, 0.62), rough=0.08)
    k.sphere(2.36, (0, 8.45, zc + 1.86), HULL2, scale=(1.0, 1.6, 0.5), rough=0.35)      # 유리 둘레 테
    # 옆 창문 줄 (몸통을 뚫고 0.1 나옴)
    for sx in (-1, 1):
        for i in range(5):
            y = -4.5 + i * 2.2
            t = (y - L0) / (L1 - L0)
            k.cyl(0.42, 0.6, (sx * (_hull_r(t) - 0.2), y, zc + 1.0), GLASS, rot=(0, 90, 0), sides=16, rough=0.1)
            k.cyl(0.52, 0.4, (sx * (_hull_r(t) - 0.22), y, zc + 1.0), HULL2, rot=(0, 90, 0), sides=16)
        # 탑승문 (왼쪽 앞)
        t = (2.0 - L0) / (L1 - L0)
    hx = _hull_r((-8.0 - L0) / (L1 - L0)) + 0.0
    k.box((0.5, 2.2, 3.0), (hx - 0.12, -8.0, zc - 0.2), HULL2, rough=0.35, bevel=0.12)
    k.box((0.5, 1.7, 2.6), (hx - 0.04, -8.0, zc - 0.2), "#aab3c0", rough=0.35, bevel=0.1)
    k.box((0.3, 0.12, 0.7), (hx + 0.16, -7.4, zc - 0.2), ORANGE, emit=2.0, bevel=0.02)
    _text(k, "하늘섬 7", (hx + 0.25, -1.8, zc - 0.45), 1.0, ORANGE, emit=0.0, yaw=-90)
    # 뒤로 젖힌 짧은 날개 (몸통 아래쪽에서 나옴, 끝이 위로 접힘)
    for sx in (-1, 1):
        wing = [(sx * 2.0, 4.0), (sx * 2.0, -10.5), (sx * 10.0, -11.5), (sx * 10.2, -8.8), (sx * 5.5, -1.0)]
        _prism(k, wing, 0.45, WHITE, "xy", off=zc - 1.6, rough=0.35)
        _prism(k, [(sx * 6.0, -3.6), (sx * 10.25, -10.9), (sx * 10.3, -9.2), (sx * 6.2, -2.6)], 0.57, ORANGE, "xy",
               off=zc - 1.6, rough=0.4)
        _prism(k, [(-11.4, zc - 1.5), (-8.8, zc - 1.5), (-9.6, zc + 1.6), (-10.9, zc + 1.8)], 0.36, WHITE, "yz",
               off=sx * 10.15, rough=0.35)
        k.sphere(0.22, (sx * 10.15, -9.7, zc + 1.75), RED if sx > 0 else GREEN, emit=8.0)
    # 꼬리 날개 하나 (위)
    _prism(k, [(-13.6, zc + 2.0), (-6.5, zc + 2.0), (-11.0, zc + 7.0), (-13.4, zc + 7.2)], 0.5, WHITE, "yz", off=0.0,
           rough=0.35)
    _prism(k, [(-13.45, zc + 6.0), (-11.6, zc + 6.0), (-10.9, zc + 7.1), (-13.5, zc + 7.3)], 0.6, ORANGE, "yz",
           off=0.0, rough=0.4)
    # 엔진 셋 (꼬리 뒤): 회색 노즐 + 안쪽 청록 불빛 판 (노즐 끝보다 0.06 앞)
    for (x, z) in ((-2.0, zc - 0.6), (2.0, zc - 0.6), (0.0, zc + 1.7)):
        k.cyl(1.25, 1.2, (x, L0 - 0.3, z), STEEL, rot=(90, 0, 0), r2=1.0, sides=24, rough=0.35)
        k.cyl(1.05, 1.0, (x, L0 - 1.2, z), GUN, rot=(90, 0, 0), r2=1.25, sides=24, rough=0.35)
        k.cyl(0.95, 0.14, (x, L0 - 1.7, z), CYAN, rot=(90, 0, 0), sides=24, emit=8.0)
    # 착륙 다리
    for (x, y) in ((-3.0, 6.5), (3.0, 6.5), (-3.4, -9.0), (3.4, -9.0)):
        _seg(k, (x * 0.7, y, zc - 2.4), (x, y, 0.35), 0.22, 0.18, STEEL)
        k.cyl(0.6, 0.25, (x, y, 0.15), GUN, sides=16)


# ------------------------------------------------------------------ 정거장 바깥
def _station(k, lit=True):
    """정거장 '하늘섬 7호': 가운데 기둥 (z 0..34), 고리 거주 구역 (반지름 24, z 17), 위 온실 돔, 태양광 날개."""
    win = AMBER if lit else "#3a2a20"
    wem = 5.0 if lit else 0.0
    k.cyl(5.0, 30.0, (0, 0, 17.0), HULL2, sides=32, rough=0.45)
    for z in (4.0, 9.0, 25.0, 30.0):                                     # 마디 고리 (기둥보다 0.6 큼)
        k.cyl(5.6, 1.0, (0, 0, z), STEEL, sides=32, rough=0.4)
    k.cyl(5.0, 2.2, (0, 0, 1.0), STEEL, r2=4.0, sides=32)
    k.cyl(3.5, 2.0, (0, 0, 0.6), GUN, r2=2.0, sides=24)                  # 아래 끝 (반지름 작아 겹침 없음)
    # 기둥 창 (기둥을 뚫고 0.08 나옴)
    for i in range(12):
        a = 2 * math.pi * i / 12
        for z in (6.5, 12.0, 22.0, 27.5):
            k.box((0.9, 0.3, 1.2), (5.0 * math.sin(a), 5.0 * math.cos(a) - 0.0, z), win, rot=(0, 0, -math.degrees(a)),
                  emit=wem, bevel=0.0)
    # 고리 거주 구역 + 바퀴살 넷
    k.torus(24.0, 3.2, (0, 0, 17.0), WHITE, seg=64, ring=16, rough=0.4)
    k.torus(24.0, 3.32, (0, 0, 17.0), ORANGE, seg=64, ring=16, rough=0.45, rot=(0, 0, 0)).scale = (1, 1, 0.16)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        _seg(k, (4.6 * math.cos(a), 4.6 * math.sin(a), 17.0), (21.2 * math.cos(a), 21.2 * math.sin(a), 17.0), 0.9,
             0.9, STEEL, sides=16)
    for i in range(48):                                                  # 고리 바깥 창 (고리 밖으로 0.1)
        a = 2 * math.pi * (i + 0.5) / 48
        if not lit and i % 5:
            col, em = "#2a1e18", 0.0
        elif not lit:
            col, em = RED, 4.0
        else:
            col, em = win, wem
        for dz in (-1.0, 1.0):
            r = 24.0 + math.sqrt(3.2 ** 2 - dz ** 2) - 0.1
            k.box((0.3, 1.0, 0.6), (r * math.cos(a), r * math.sin(a), 17.0 + dz), col,
                  rot=(0, 0, math.degrees(a)), emit=em, bevel=0.0)
    # 위 온실 돔 + 갈비 테
    k.sphere(5.2, (0, 0, 32.0), "#2f6a58", scale=(1, 1, 0.8), rough=0.15, emit=0.6 if lit else 0.0)
    for i in range(6):
        k.torus(5.3, 0.12, (0, 0, 32.0), STEEL, rot=(90, 0, i * 30), seg=40, ring=8).scale = (1, 1, 0.8)
    k.cyl(5.5, 0.6, (0, 0, 32.0), STEEL, sides=32)
    # 태양광 날개 (위 마디에서 양옆, 판 위 격자선은 0.05 띄움)
    for sx in (-1, 1):
        _seg(k, (sx * 5.0, 0, 29.0), (sx * 42.0, 0, 29.0), 0.5, 0.5, STEEL, sides=12)
        for j in range(3):
            x = sx * (12.0 + j * 10.0)
            for dy in (-1, 1):
                k.box((9.0, 6.0, 0.2), (x, dy * 4.0, 29.0), "#1b2c5a", rough=0.25, bevel=0.0)
                for g in range(1, 4):
                    k.box((0.08, 5.9, 0.3), (x - 4.5 + g * 2.25, dy * 4.0, 29.0), "#8aa0c8", bevel=0.0)
                k.box((8.9, 0.08, 0.38), (x, dy * 4.0, 29.0), "#8aa0c8", bevel=0.0)
    # 도킹 팔 (앞 +y, 셔틀이 붙는 자리)
    _seg(k, (0, 4.6, 12.0), (0, 13.0, 12.0), 1.6, 1.6, HULL2, sides=20)
    k.cyl(2.4, 1.0, (0, 13.4, 12.0), STEEL, rot=(90, 0, 0), sides=24)
    k.cyl(1.4, 0.2, (0, 13.95, 12.0), CYAN if lit else "#30363f", rot=(90, 0, 0), sides=24, emit=5.0 if lit else 0.0)
    # 이름
    _text(k, "하늘섬 7", (0, 5.35, 19.5), 2.0, ORANGE, emit=2.5 if lit else 0.0)
    # 깜빡임 없는 위치등
    for (x, y, z) in ((0, 0, 35.9), (42.3, 0, 29.0), (-42.3, 0, 29.0)):
        k.sphere(0.45, (x, y, z), RED, emit=8.0)


def station_ext(k):
    _station(k, True)


def station_dark(k):
    _station(k, False)


# ------------------------------------------------------------------ 지구
def earth(k, R=20.0):
    """지구: 반지름 20 (중심 z = 20). 바다, 대륙 (노이즈로 만든 가상의 모양), 극지 얼음, 0.5 위 구름 껍질."""
    import bmesh
    from mathutils import Vector, noise
    c = Vector((0, 0, R))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=6, radius=R)
    off = Vector((13.1, -7.7, 3.3))
    for f in bm.faces:
        d = f.calc_center_median().normalized()
        n = noise.noise(d * 1.7 + off) + 0.5 * noise.noise(d * 3.6 + off) + 0.25 * noise.noise(d * 8.0 - off)
        if abs(d.z) > 0.9:
            f.material_index = 3
        elif n > 0.36:
            f.material_index = 2 if (n > 0.62 or abs(d.z) < 0.25 and n > 0.5) else 1
        else:
            f.material_index = 0
    bmesh.ops.translate(bm, vec=c, verts=bm.verts)
    ob = k._ob(bm, "#1d5fbf", (0, 0, 0), (0, 0, 0), 0.35, 0.0, 0.0, True)
    _add_mats(ob, [("#3f9a4a", 0.8, 0.0), ("#b89a5a", 0.85, 0.0), ("#f4f8ff", 0.6, 0.0)])
    # 구름: 반지름 +0.5 껍질에서 노이즈가 높은 면만 남김
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=6, radius=R + 0.5)
    off2 = Vector((-31.0, 5.0, 17.0))
    kill = []
    for f in bm.faces:
        d = f.calc_center_median().normalized()
        n = noise.noise(Vector((d.x * 2.2, d.y * 2.2, d.z * 5.0)) + off2) + 0.4 * noise.noise(d * 7.0 + off2)
        if n < 0.42:
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bmesh.ops.translate(bm, vec=c, verts=bm.verts)
    k._ob(bm, "#ffffff", (0, 0, 0), (0, 0, 0), 0.9, 0.35, 0.0, True)


# ------------------------------------------------------------------ 운석
def meteor_s(k):
    _blob(k, 1.0, (0, 0, 1.0), 3, "#6a5a4c", "#5c4e42", bump=0.3, sub=3, squash=(1.15, 0.9, 0.85), craters=4)


def meteor_m(k):
    _blob(k, 3.0, (0, 0, 3.0), 11, "#5e5248", "#51473e", bump=0.32, sub=4, squash=(1.2, 1.0, 0.85), craters=7)
    for i, (dx, dz) in enumerate(((2.9, 1.2), (-2.6, -0.8))):        # 붙어 다니는 작은 돌 (본체와 0.3 이상 떨어짐)
        _blob(k, 0.6, (dx * 1.45, 1.0, 3.0 + dz), 40 + i, "#6a5a4c", bump=0.3, sub=2, craters=2)


def meteor_big(k):
    """거대 운석 (반지름 14): 어두운 돌 + 붉게 달아오른 금."""
    _blob(k, 14.0, (0, 0, 14.0), 27, "#5a4e44", "#4a4038", bump=0.3, sub=5, squash=(1.25, 1.0, 0.9), craters=10,
          vein=FIRE)


# ------------------------------------------------------------------ 산소
def oxygen_can(k):
    """손에 드는 산소 캔 (높이 1.2) + 투명하지 않은 하늘색 마스크."""
    k.cyl(0.28, 0.9, (0, 0, 0.45), WHITE, sides=20, rough=0.3)
    k.cyl(0.32, 0.18, (0, 0, 0.5), "#2f7ae5", sides=20, rough=0.4)
    k.cyl(0.28, 0.14, (0, 0, 0.93), WHITE, r2=0.14, sides=20, rough=0.3)
    k.cyl(0.1, 0.2, (0, 0, 1.06), STEEL, sides=12)
    k.cyl(0.06, 0.2, (0, 0.0, 1.2), RED, sides=10)
    _text(k, "O2", (0, 0.33, 0.5), 0.13, WHITE, emit=0.0, extrude=0.015)
    _tube(k, [(0.1, 0, 1.12), (0.3, 0.1, 1.2), (0.45, 0.25, 1.0), (0.45, 0.32, 0.75)], 0.035, "#cfd6e0", sides=8)
    k.cyl(0.2, 0.22, (0.45, 0.38, 0.6), "#9fdcff", r2=0.1, sides=16, rough=0.2)      # 마스크 컵
    k.torus(0.2, 0.025, (0.45, 0.38, 0.49), "#cfd6e0", seg=20, ring=6)


def _o2_tank(k, tag=False):
    """큰 산소 탱크 (높이 5.6): 몸통, 띠 둘 (0.06 크게), 밸브 바퀴, 압력계, 'O2' 판."""
    k.cyl(1.4, 0.5, (0, 0, 0.25), GUN, sides=28)
    k.cyl(1.3, 3.86, (0, 0, 2.37), "#e8edf3", sides=28, rough=0.3)
    k.sphere(1.3, (0, 0, 4.3), "#e8edf3", scale=(1, 1, 0.55), rough=0.3)
    for z in (1.3, 3.6):
        k.cyl(1.37, 0.3, (0, 0, z), "#2f7ae5", sides=28, rough=0.4)
    k.cyl(0.25, 0.7, (0, 0, 5.15), STEEL, sides=12)
    k.torus(0.42, 0.07, (0, 0, 5.4), RED, seg=20, ring=8)
    for a in range(0, 180, 60):
        r = math.radians(a)
        _seg(k, (-0.42 * math.cos(r), -0.42 * math.sin(r), 5.4), (0.42 * math.cos(r), 0.42 * math.sin(r), 5.4), 0.04,
             0.04, RED, sides=8)
    # 압력계 (몸통 앞에서 0.08 띄움)
    k.cyl(0.42, 0.2, (0.0, 1.36, 3.0), STEEL, rot=(90, 0, 0), sides=20)
    k.cyl(0.34, 0.16, (0.0, 1.46, 3.0), "#f4f8ff", rot=(90, 0, 0), sides=20, emit=0.6)
    k.box((0.05, 0.1, 0.28), (-0.08, 1.55, 3.08), RED, rot=(0, -30, 0), bevel=0.0)
    # O2 판
    k.box((1.3, 0.12, 0.8), (0, 1.33, 2.2), "#2f7ae5", bevel=0.04)
    _text(k, "O2", (0, 1.5, 2.2), 0.55, WHITE, emit=1.5)
    if tag:
        _seg(k, (0.9, 0.95, 4.3), (1.25, 1.45, 3.5), 0.03, 0.03, GOLD)
        k.box((0.9, 0.08, 1.2), (1.3, 1.6, 3.0), GOLD, rot=(0, 0, 0), bevel=0.04, rough=0.25)
        _text(k, "마", (1.3, 1.71, 3.15), 0.45, "#3a2a08", emit=0.0, extrude=0.02)
        _text(k, "SOLD", (1.3, 1.71, 2.65), 0.22, "#3a2a08", emit=0.0, extrude=0.02)


def oxygen_tank(k):
    _o2_tank(k)


def oxygen_tank_ma(k):
    _o2_tank(k, True)


# ------------------------------------------------------------------ 전광판
def _board_frame(k, accent):
    k.box((24.0, 0.3, 14.0), (0, -0.2, 7.0), "#090c14", bevel=0.0)                 # 앞면 y = -0.05
    for (sx, sz, x, z, d) in ((24.5, 0.5, 0, 0.0, 0.6), (24.5, 0.5, 0, 14.0, 0.6), (0.5, 14.4, -12.05, 7.0, 0.72),
                              (0.5, 14.4, 12.05, 7.0, 0.72)):
        k.box((sx, d, sz), (x, -0.15, z), "#2a3040", bevel=0.08)                    # 세로 테는 0.06 더 두껍게
    k.box((23.2, 0.08, 0.16), (0, 0.06, 12.3), accent, emit=8.0, bevel=0.0)       # 판에서 0.07 띄움
    for sx in (-1, 1):
        k.box((0.9, 0.6, 2.0), (sx * 8.0, -0.2, -0.9), STEEL, bevel=0.05)          # 매다는 다리


def _row(k, z, rank, name, score, col, big=False, bar=None):
    """한 줄: 화면 왼쪽(+x) 순위, 가운데 이름, 오른쪽(-x) 점수. 띠 판은 앞면 y 0.04, 글씨는 y 0.2."""
    h = 2.6 if big else 1.6
    k.box((22.4, 0.06, h), (0, 0.03, z), bar or "#141a28", emit=0.6 if bar else 0.0, bevel=0.0)
    s = 1.5 if big else 0.95
    _text(k, rank, (9.4, 0.2, z), s, col, emit=4.0)
    _text(k, name, (4.4 if big else 4.8, 0.2, z), s, "#ffffff", emit=5.0)
    if score is not None:
        _text(k, score, (-5.6, 0.2, z), s, col, emit=7.0)


def score_board_ma(k):
    """최종 포인트 발표 (가짜 순위): 1위 마 회장 1,200,000."""
    _board_frame(k, GOLD)
    _text(k, "최종 포인트", (0, 0.2, 13.2), 1.1, GOLD, emit=8.0)
    _row(k, 10.3, "1위", "마 회장", "1,200,000", GOLD, big=True, bar="#3a2a08")
    _row(k, 7.4, "2위", "주민 12", "8,200", CYAN)
    _row(k, 5.4, "3위", "주민 31", "5,100", CYAN)
    _row(k, 3.4, "4위", "주민 07", "2,900", CYAN)
    _row(k, 1.4, "꼴찌", "노아", "0", RED)


def score_board_noah(k):
    """뒤집힌 진짜 순위: 1위 노아 (나눈 숨 게이지 가득), 마 회장 0."""
    _board_frame(k, GREEN)
    _text(k, "진짜 포인트: 나눠 준 숨", (0, 0.2, 13.2), 1.0, GREEN, emit=8.0)
    _row(k, 10.3, "1위", "노아", None, GREEN, big=True, bar="#0a3a22")
    k.box((7.0, 0.06, 1.0), (-5.6, 0.13, 10.3), "#0f2a1c", bevel=0.0)              # 게이지 바탕 (띠 앞 0.04)
    for i in range(10):
        k.box((0.6, 0.08, 0.8), (-2.55 - i * 0.68, 0.24, 10.3), GREEN, emit=6.0, bevel=0.0)
    _row(k, 7.4, "2위", "주민 31", "5,100", CYAN)
    _row(k, 5.4, "3위", "주민 07", "2,900", CYAN)
    _row(k, 3.4, "4위", "주민 12", "1,800", CYAN)
    _row(k, 1.4, "꼴찌", "마 회장", "0", RED, bar="#3a0a10")


# ------------------------------------------------------------------ 원자로 (고장)
def _flame(k, base, s, a, rnd):
    """위로 휘며 솟는 물방울 모양 불꽃 하나 (바깥 주황, 안쪽 노랑은 0.55배 굵기로 같은 길)."""
    r = math.radians(a)
    ox, oy = math.cos(r), math.sin(r)
    lean = rnd.uniform(0.25, 0.45)
    pts = [(base[0] + ox * lean * s * (u ** 1.5) * 2.0, base[1] + oy * lean * s * (u ** 1.5) * 2.0,
            base[2] - 0.1 + 2.5 * s * u) for u in (0.0, 0.12, 0.3, 0.5, 0.72, 0.9, 1.0)]
    prof = [0.18, 0.5, 0.58, 0.5, 0.34, 0.16, 0.02]
    _tube(k, pts, [v * s for v in prof], FIRE, sides=14, emit=3.0)
    _tube(k, pts[1:-1], [v * s * 0.55 for v in prof[1:-2]] + [0.02], FIRE2, sides=12, emit=6.0)



def reactor_core(k):
    """고장 난 원자로 (높이 11): 기둥 넷 사이 붉게 꺼져 가는 노심, 금 간 덮개, 새어 나오는 불꽃과 연기."""
    rnd = random.Random(7)
    k.cyl(4.6, 0.8, (0, 0, 0.4), GUN, sides=40)
    k.cyl(3.8, 0.7, (0, 0, 1.05), STEEL, sides=40)
    k.cyl(1.7, 7.2, (0, 0, 4.9), "#5a1010", sides=32, emit=1.6, rough=0.2)      # 노심 (어둡게 꺼져 가는 빨강)
    for z in (2.4, 4.0, 5.6, 7.2):
        k.torus(1.85, 0.12, (0, 0, z), "#ff4a2a", seg=36, ring=8, emit=4.0)      # 남은 빛 고리 (노심보다 0.15 밖)
    k.cyl(3.0, 1.2, (0, 0, 9.0), STEEL, sides=40)
    k.cyl(2.2, 0.9, (0, 0, 9.95), GUN, sides=32)
    for i in range(4):                                                         # 기둥 넷
        a = math.radians(45 + 90 * i)
        k.box((0.9, 0.9, 7.6), (3.0 * math.cos(a), 3.0 * math.sin(a), 5.0), HULL2, rot=(0, 0, 45 + 90 * i),
              bevel=0.08)
    # 금 간 자리에서 위로 솟는 불꽃 (바깥 주황 + 안쪽 노랑: 같은 길을 따라 굵기만 달라 면이 겹치지 않음)
    for (a, z, R0, s) in ((30, 9.6, 2.6, 1.0), (160, 9.6, 2.4, 0.8), (250, 1.4, 3.4, 0.9), (330, 9.6, 2.2, 0.7),
                          (100, 1.4, 3.5, 0.6)):
        r = math.radians(a)
        cx, cy = R0 * math.cos(r), R0 * math.sin(r)
        k.box((1.0, 0.12, 0.2), (cx, cy, z - 0.05), "#120c0a", rot=(0, 0, a + 90), bevel=0.0)
        _flame(k, (cx, cy, z), s, a, rnd)
    for i in range(14):                                                        # 불똥
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(3.2, 5.0)
        k.box((0.09, 0.09, 0.09), (rr * math.cos(a), rr * math.sin(a), rnd.uniform(1.5, 10.5)), FIRE2,
              rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), 0), emit=12.0, bevel=0.0)
    for i in range(5):                                                         # 연기 (서로 반지름·중심이 달라 겹침 없음)
        k.sphere(rnd.uniform(0.9, 1.5), (rnd.uniform(-1.6, 1.6), rnd.uniform(-1.6, 1.6), 11.0 + i * 0.7),
                 "#6e6e78", scale=(1, 1, 0.75), rough=1.0)
    # 경고판 (앞)
    k.box((2.6, 0.2, 1.1), (0, 4.2, 1.9), "#2a0a0e", bevel=0.04)
    _text(k, "위험", (0, 4.42, 1.9), 0.65, RED, emit=8.0)
    for x in (-2.0, 2.0):                                                      # 굵은 관
        _tube(k, [(x, 3.6, 1.4), (x, 4.6, 2.0), (x * 1.4, 4.4, 6.5), (x * 1.0, 3.2, 8.6)], 0.32, STEEL, sides=12)


# ------------------------------------------------------------------ 경비 로봇
def guard_bot(k):
    """정거장 경비 로봇 (높이 7.2): 짙은 회색 몸, 주황 경고 줄무늬, 가로로 긴 붉은 눈 한 줄, 집게 손."""
    body = "#4a505c"
    for sx in (-1, 1):                                                         # 다리
        k.box((1.1, 1.6, 0.5), (sx * 0.85, 0.2, 0.25), GUN, bevel=0.12)
        _seg(k, (sx * 0.85, 0, 0.5), (sx * 0.95, -0.1, 2.0), 0.4, 0.45, body, sides=14)
        k.sphere(0.55, (sx * 0.95, -0.1, 2.1), GUN)
        _seg(k, (sx * 0.95, -0.1, 2.2), (sx * 0.8, 0, 3.4), 0.48, 0.5, body, sides=14)
    k.box((2.0, 1.4, 0.8), (0, 0, 3.6), GUN, bevel=0.15)                       # 골반
    v = []                                                                     # 몸통: 위가 넓은 사다리꼴 덩어리
    for (w, d, z) in ((1.1, 0.8, 3.9), (1.6, 1.0, 6.0)):
        v += [(-w, -d, z), (w, -d, z), (w, d, z), (-w, d, z)]
    _mesh(k, v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], body,
          rough=0.4, smooth=False)
    _prism(k, [(-1.1, 4.7), (1.1, 4.7), (1.25, 5.7), (-1.25, 5.7)], 0.1, ORANGE, "xz", off=1.08, rough=0.4)
    for x in (-0.75, -0.25, 0.25, 0.75):                                       # 경고 빗금 (판 앞 0.06)
        _prism(k, [(x - 0.12, 4.8), (x + 0.08, 4.8), (x + 0.28, 5.6), (x + 0.08, 5.6)], 0.06, "#1a1a1a", "xz",
               off=1.21, rough=0.5)
    k.cyl(0.24, 0.1, (0, 1.0, 4.25), CYAN, rot=(90, 0, 0), emit=5.0, sides=16)
    for sx in (-1, 1):                                                         # 어깨 + 팔 + 집게
        k.sphere(0.75, (sx * 2.05, 0, 5.75), ORANGE, scale=(1, 1, 0.85), rough=0.4)
        _seg(k, (sx * 2.15, 0, 5.3), (sx * 2.35, 0.3, 3.9), 0.34, 0.3, body, sides=14)
        k.sphere(0.38, (sx * 2.35, 0.3, 3.85), GUN)
        _seg(k, (sx * 2.35, 0.3, 3.8), (sx * 2.4, 0.9, 2.7), 0.3, 0.27, body, sides=14)
        k.box((0.64, 0.64, 0.4), (sx * 2.4, 0.95, 2.5), GUN, bevel=0.1)
        for dx in (-0.2, 0.2):
            k.box((0.15, 0.28, 0.65), (sx * 2.4 + dx, 1.0, 2.08), STEEL, rot=(0, -dx * 60, 0), bevel=0.05)
    # 머리: 낮고 넓은 팔각 투구 + 붉은 눈 한 줄 (투구 앞면보다 0.06 앞)
    _seg(k, (0, 0, 5.9), (0, 0, 6.3), 0.5, 0.5, GUN, sides=12)
    hv = []
    for z, s in ((6.2, 0.8), (6.6, 1.0), (7.35, 0.92), (7.6, 0.6)):
        for i in range(8):
            a = 2 * math.pi * (i + 0.5) / 8
            hv.append((1.2 * s * math.cos(a), 1.0 * s * math.sin(a), z))
    hf = [tuple(range(8))[::-1], tuple(range(24, 32))]
    for r in range(3):
        for i in range(8):
            j = (i + 1) % 8
            hf.append((r * 8 + i, r * 8 + j, (r + 1) * 8 + j, (r + 1) * 8 + i))
    _mesh(k, hv, hf, "#3a404c", rough=0.35, smooth=False)
    k.box((1.6, 0.3, 0.3), (0, 0.95, 6.95), "#140608", bevel=0.05)
    k.box((1.4, 0.12, 0.13), (0, 1.12, 6.95), RED, emit=10.0, bevel=0.0)
    _seg(k, (0.6, -0.3, 7.5), (0.75, -0.4, 8.3), 0.05, 0.04, STEEL, sides=8)
    k.sphere(0.1, (0.75, -0.4, 8.35), AMBER, emit=6.0)


# ------------------------------------------------------------------ 경보등
def _alarm(k, on=True):
    """벽·천장 경보등 (높이 1.3): 받침, 붉은 돔, 보호 철망."""
    k.cyl(0.6, 0.35, (0, 0, 0.175), GUN, sides=24)
    k.cyl(0.5, 0.2, (0, 0, 0.4), STEEL, sides=24)
    k.sphere(0.42, (0, 0, 0.5), "#e0101e" if on else "#5a1418", scale=(1, 1, 1.25), emit=3.5 if on else 0.0, rough=0.2)
    k.cyl(0.12, 0.4, (0, 0, 0.76), "#fff0e0" if on else "#4a2a2a", sides=12, emit=14.0 if on else 0.0)
    for i in range(4):
        k.torus(0.48, 0.03, (0, 0, 0.5), STEEL, rot=(90, 0, i * 45), seg=24, ring=6).scale = (1, 1, 1.25)
    k.torus(0.5, 0.035, (0, 0, 0.62), STEEL, seg=24, ring=6)


def alarm_light(k):
    _alarm(k, True)


def alarm_light_off(k):
    _alarm(k, False)


# ------------------------------------------------------------------ 비행 연습기 (판 할아버지 손수 만듦)
def flight_sim(k):
    """낡은 손수 만든 비행 연습기 (높이 7.5): 받침 위 고리에 매달린 앞이 트인 공 모양 칸, 안에 의자, 별 화면, 조종간."""
    import bmesh
    from mathutils import Vector
    k.cyl(3.6, 0.5, (0, 0, 0.25), GUN, sides=32)
    k.cyl(3.0, 0.36, (0, 0, 0.62), "#6a5a48", sides=32, rough=0.8)
    for sx in (-1, 1):                                                         # 받침 기둥 + 큰 고리
        k.box((0.6, 0.8, 3.6), (sx * 3.4, 0, 2.5), STEEL, bevel=0.06)
        k.sphere(0.4, (sx * 3.4, 0, 4.2), ORANGE)
    k.torus(3.4, 0.2, (0, 0, 4.2), STEEL, rot=(0, 90, 0), seg=48, ring=10)
    # 공 모양 칸: 앞(+y)을 잘라 낸 껍질, 두께 0.15 (solidify)
    c = Vector((0, 0, 4.2))
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=24, radius=2.9)
    from mathutils import Matrix
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-90), 3, "X"))
    kill = [f for f in bm.faces if f.calc_center_median().y > 1.0]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bmesh.ops.translate(bm, vec=c, verts=bm.verts)
    ob = k._ob(bm, "#dfe3e8", (0, 0, 0), (0, 0, 0), 0.5, 0.0, 0.0, True)
    md = ob.modifiers.new("sol", "SOLIDIFY")
    md.thickness = 0.15
    md.offset = -1.0
    # 덕지덕지 붙인 수리 판 (껍질 바깥 0.08 띄움)
    for (a, e, w, col) in ((200, 20, 1.0, "#9aa3ad"), (250, -25, 0.8, "#b07a3a"), (280, 35, 0.7, "#8a95a3"),
                           (140, -10, 0.9, "#b07a3a")):
        ra, re = math.radians(a), math.radians(e)
        d = Vector((math.cos(re) * math.sin(ra), math.cos(re) * math.cos(ra), math.sin(re)))
        q = Vector((0, 0, 1)).rotation_difference(d).to_euler()
        k.box((w, w * 0.8, 0.06), tuple(c + d * 3.1), col, rot=tuple(math.degrees(v) for v in q), bevel=0.0,
              rough=0.8)
    # 안: 의자, 뒤 별 화면, 조종간
    k.box((1.4, 1.2, 0.3), (0, 0.2, 2.6), "#7a2a20", bevel=0.1)
    k.box((1.4, 0.3, 1.5), (0, -0.55, 3.4), "#7a2a20", rot=(-12, 0, 0), bevel=0.1)
    k.box((1.6, 1.6, 1.3), (0, 0.1, 1.9), GUN, bevel=0.06)
    k.box((2.6, 0.12, 1.5), (0, 0.6, 4.6), "#06081a", rot=(-90 + 60, 0, 0), bevel=0.0)    # 앞 위 화면 (기울임)
    rnd = random.Random(5)
    sn, sz = Vector((0, math.cos(math.radians(-30)), math.sin(math.radians(-30)))), \
        Vector((0, -math.sin(math.radians(-30)), math.cos(math.radians(-30))))
    stars = []
    while len(stars) < 16:                                                     # 별 점: 서로 0.2 이상, 가운데 창은 피함
        u, v = rnd.uniform(-1.15, 1.15), rnd.uniform(-0.62, 0.62)
        if abs(u) < 0.45 and abs(v + 0.01) < 0.32 or any(math.hypot(u - a, v - b) < 0.2 for a, b in stars):
            continue
        stars.append((u, v))
        k.box((0.06, 0.12, 0.06), tuple(Vector((u, 0.6, 4.6)) + sz * v + sn * 0.08), "#ffffff", rot=(-30, 0, 0),
              emit=8.0, bevel=0.0)
    k.box((0.6, 0.12, 0.4), (0.0, 0.66, 4.55), CYAN, rot=(-30, 0, 0), emit=6.0, bevel=0.0)
    _seg(k, (0, 1.1, 2.6), (0, 1.2, 3.4), 0.07, 0.07, STEEL, sides=8)
    k.sphere(0.16, (0, 1.2, 3.45), RED)
    _tube(k, [(2.4, -1.0, 2.0), (3.2, -1.4, 1.2), (3.0, -0.6, 0.8)], 0.06, "#1a1a1a", sides=6)    # 늘어진 선
    _tube(k, [(-2.2, -1.3, 2.2), (-2.9, -1.8, 1.0), (-2.6, -1.0, 0.8)], 0.06, "#c03a2a", sides=6)


def flight_yoke(k):
    """셔틀 조종석 계기판 + 조종간 (폭 4.6, 높이 3.4): 기울어진 판, 레이더 화면 둘, 버튼, 양손 조종간."""
    k.box((4.6, 1.6, 2.0), (0, -0.4, 1.0), GUN, bevel=0.1)
    k.box((4.72, 1.8, 0.3), (0, -0.2, 2.2), STEEL, rot=(-28, 0, 0), bevel=0.06)       # 기울어진 위 판
    a = math.radians(-28)

    def on_panel(u, v, lift):
        """기울어진 판 위의 점 (u: x, v: 판 위 앞뒤, lift: 판 앞면에서 띄운 높이)."""
        ny, nz = math.sin(-a) * 1.0, math.cos(a)
        ty, tz = math.cos(a), math.sin(a)
        return (u, -0.2 + ty * v + ny * (0.15 + lift), 2.2 + tz * v + nz * (0.15 + lift))
    for sx in (-1, 1):                                                         # 레이더 화면 둘
        k.cyl(0.62, 0.14, on_panel(sx * 1.4, -0.1, 0.02), "#04121a", rot=(-28, 0, 0), sides=28, emit=0.5)
        k.torus(0.42, 0.025, on_panel(sx * 1.4, -0.1, 0.16), GREEN if sx < 0 else CYAN, rot=(-28, 0, 0), seg=28,
                ring=6, emit=6.0)
        _seg(k, on_panel(sx * 1.4, -0.1, 0.15), on_panel(sx * 1.4 + 0.22, 0.2, 0.15), 0.025, 0.025,
             GREEN if sx < 0 else CYAN, emit=6.0, sides=6)
        k.sphere(0.06, on_panel(sx * 1.4 - 0.2, 0.15, 0.14), RED, emit=8.0)
    for i in range(8):                                                         # 버튼 줄
        col = (AMBER, GREEN, CYAN, RED)[i % 4]
        k.box((0.16, 0.16, 0.14), on_panel(-0.84 + i * 0.24, 0.55, 0.02), col, rot=(-28, 0, 0), emit=5.0, bevel=0.02)
    k.box((0.9, 0.14, 0.5), on_panel(0, -0.45, 0.02), "#061014", rot=(62, 0, 0), emit=0.5, bevel=0.0)
    # 조종간: 앞으로 나온 기둥 + 양손 손잡이
    _seg(k, (0, 0.3, 1.3), (0, 1.5, 1.45), 0.16, 0.14, STEEL, sides=12)
    k.box((0.5, 0.4, 0.5), (0, 1.55, 1.45), GUN, bevel=0.08)
    _tube(k, [(-0.95, 1.6, 2.15), (-0.85, 1.6, 1.55), (-0.3, 1.6, 1.35), (0.3, 1.6, 1.35), (0.85, 1.6, 1.55),
              (0.95, 1.6, 2.15)], 0.1, "#2a2e36", sides=10)
    for sx in (-1, 1):
        k.cyl(0.14, 0.6, (sx * 0.96, 1.6, 2.25), ORANGE, rot=(0, sx * -8, 0), sides=12, rough=0.6)
        k.sphere(0.08, (sx * 0.99, 1.6, 2.6), RED if sx > 0 else CYAN, emit=6.0)


# ------------------------------------------------------------------ AI 모아 홀로그램
def _moa(k, col=CYAN, mood="calm"):
    """정거장 AI '모아': 둥근 투사기 위에 뜬 발광 선 얼굴 (불투명 발광, 높이 6.5). 둥근 육각 테, 눈 둘, 입."""
    k.cyl(1.4, 0.5, (0, 0, 0.25), GUN, sides=32)
    k.cyl(1.0, 0.3, (0, 0, 0.58), STEEL, sides=32)
    k.cyl(0.7, 0.1, (0, 0, 0.74), col, sides=32, emit=8.0)
    for i in range(6):                                                         # 투사 빛줄기 (가는 선)
        a = 2 * math.pi * i / 6
        _seg(k, (0.6 * math.cos(a), 0.6 * math.sin(a), 0.78), (1.9 * math.cos(a) * 1.0, 0.25 * math.sin(a), 2.0), 0.02,
             0.02, col, emit=4.0, sides=6)
    zc = 4.2
    ring = []
    for i in range(7):
        a = 2 * math.pi * i / 6 + math.pi / 2
        ring.append((2.1 * math.cos(a), 0.0, zc + 2.2 * math.sin(a)))
    pts = []
    for i in range(6):                                                         # 모서리를 둥글린 육각 테
        p, q, r = ring[i], ring[i + 1], ring[(i + 2) % 6]
        for s in (0.15, 0.5, 0.85):
            pts.append(tuple(p[j] + (q[j] - p[j]) * s for j in range(3)))
    pts.append(pts[0])
    _tube(k, pts, 0.08, col, sides=8, emit=7.0)
    for dz in (-1.5, 1.6):                                          # 뒤쪽 주사선 (얼굴보다 0.3 뒤)
        w = 1.6 - abs(dz) * 0.45
        k.box((w * 1.6, 0.03, 0.04), (0, -0.3, zc + dz), col, emit=1.0, bevel=0.0)
    if mood == "calm":
        for sx in (-1, 1):
            k.sphere(0.3, (sx * 0.75, 0.0, zc + 0.35), col, scale=(1.0, 0.25, 1.35), emit=9.0)
        _tube(k, [(-0.6, 0.0, zc - 0.85), (-0.25, 0.0, zc - 1.0), (0.25, 0.0, zc - 1.0), (0.6, 0.0, zc - 0.85)],
              0.06, col, sides=8, emit=8.0)
    else:
        for sx in (-1, 1):
            k.box((0.8, 0.08, 0.22), (sx * 0.75, 0.0, zc + 0.35), col, rot=(0, sx * 18, 0), emit=10.0, bevel=0.0)
        k.box((1.2, 0.08, 0.1), (0, 0.0, zc - 0.95), col, emit=9.0, bevel=0.0)


def holo_moa(k):
    _moa(k, CYAN, "calm")


def holo_moa_red(k):
    _moa(k, RED, "alert")


def _clean(fn):
    """매끈한 원기둥 뚜껑(n각형)에 생기는 검은 얼룩을 없앤다: 뚜껑은 평면 음영, 깎은 모서리는 법선 고정."""
    def b(k):
        fn(k)
        for ob in k.root.children_recursive:
            if ob.type != "MESH":
                continue
            for p in ob.data.polygons:
                if len(p.vertices) > 4:
                    p.use_smooth = False
            for md in ob.modifiers:
                if md.type == "BEVEL":
                    md.harden_normals = True
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _clean(globals()[n]) for n in (
    "shuttle station_ext station_dark earth meteor_s meteor_m meteor_big oxygen_can oxygen_tank oxygen_tank_ma "
    "score_board_ma score_board_noah reactor_core guard_bot alarm_light alarm_light_off flight_sim flight_yoke "
    "holo_moa holo_moa_red").split()}

SIZES = {
    "shuttle": dict(size=(21.0, 30.0, 12.5)), "station_ext": dict(size=(86.0, 30.0, 37.0)),
    "station_dark": dict(size=(86.0, 30.0, 37.0)), "earth": dict(size=(41.0, 41.0, 41.0)),
    "meteor_s": dict(size=(2.6, 2.0, 2.0)), "meteor_m": dict(size=(11.0, 7.0, 6.0)),
    "meteor_big": dict(size=(38.0, 30.0, 27.0)),
    "oxygen_can": dict(size=(0.9, 0.8, 1.35), hand=True),
    "oxygen_tank": dict(size=(2.8, 3.2, 5.6)), "oxygen_tank_ma": dict(size=(3.0, 3.4, 5.6)),
    "score_board_ma": dict(size=(25.0, 1.0, 15.0)), "score_board_noah": dict(size=(25.0, 1.0, 15.0)),
    "reactor_core": dict(size=(10.0, 10.0, 13.0)), "guard_bot": dict(size=(7.4, 3.0, 8.2)),
    "alarm_light": dict(size=(1.2, 1.2, 1.3)), "alarm_light_off": dict(size=(1.2, 1.2, 1.3)),
    "flight_sim": dict(size=(8.0, 7.4, 7.6)), "flight_yoke": dict(size=(4.6, 3.6, 3.0)),
    "holo_moa": dict(size=(4.6, 2.0, 6.6)), "holo_moa_red": dict(size=(4.6, 2.0, 6.6)),
}
