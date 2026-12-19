# -*- coding: utf-8 -*-
"""10편 마법 마을 "루멘홀로우" 공용 부품 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK).

고딕 마법 마을 분위기만 참고한 오리지널 디자인: 기울어진 목조 상점, 비대칭 첨탑 학원(외벽 시계 바퀴),
원통 석탑(각인의 탑), 떠 있는 등불, 팔각 분수, 자갈 광장, 안개 계곡과 돌다리.
render/ 에 복사해서 setlib/wz_*.py 가 import 한다. import 되면 LOOKS 에 wz_ 룩을 등록한다.
그림자 가장자리 또렷하게 (해/달 각도 0.8도), 배경 흐림 최소, 블룸 낮게 (코르소 규칙).
"""
import math

import bpy

import sets as S
import sj_kit as J
from sets import Batch, emit_mat, mat

_DOF = ((18.0, 0.0), (10.0, 0.6), (5.5, 1.2))

S.LOOKS["wz_dusk"] = dict(        # 보랏빛 석양 + 따뜻한 등불 (세계관 소개, 수여식 날)
    exposure=0.25, sat=1.0, contrast=0.07, lift=(0.008, 0.0, 0.012),
    bloom=0.3, bloom_threshold=0.88, bloom_size=0.5,
    haze=dict(color="#6a5478", start=30.0, scale=120.0, max=0.8),
    dof=_DOF,
    sun=dict(energy=2.2, elev=10.0, az=-60.0, color="#ffae7a", angle=0.8),
    ambient=dict(color="#7a6a9a", strength=0.6),
    sky=[(0.0, "#f0a070"), (0.08, "#c87088"), (0.28, "#6a4a8a"), (0.6, "#2e2a5a"), (1.0, "#141432")],
    clouds=[(0.4, "#8a5a7a"), (0.8, "#e89a8a")])
S.LOOKS["wz_night"] = dict(       # 달밤 (밤 연습, 보스 오기 전)
    exposure=0.55, sat=0.95, contrast=0.08, lift=(0.0, 0.004, 0.016),
    bloom=0.3, bloom_threshold=0.88, bloom_size=0.5,
    haze=dict(color="#2c3456", start=30.0, scale=110.0, max=0.85),
    dof=_DOF,
    sun=dict(energy=1.6, elev=34.0, az=30.0, color="#b4c0ff", angle=0.8),
    ambient=dict(color="#4a5288", strength=0.6), night=True, no_stars=True,
    sky=[(0.0, "#3a3e6a"), (0.3, "#262a52"), (0.6, "#161a3a"), (1.0, "#0a0c20")],
    clouds=[(0.4, "#1e2240"), (0.8, "#2e3258")])
S.LOOKS["wz_doom"] = dict(        # 달에 금이 간 밤: 검푸른 하늘, 보라 기운, 등불이 꺼져 감
    exposure=0.85, sat=0.9, contrast=0.1, lift=(0.006, 0.0, 0.02),
    bloom=0.35, bloom_threshold=0.85, bloom_size=0.55,
    haze=dict(color="#22183a", start=24.0, scale=90.0, max=0.88),
    dof=_DOF,
    sun=dict(energy=1.3, elev=40.0, az=20.0, color="#a68aff", angle=0.8),
    ambient=dict(color="#4a3e8a", strength=0.75), night=True, no_stars=True, doom=True,
    sky=[(0.0, "#2a1e48"), (0.3, "#1a1236"), (0.6, "#0e0a24"), (1.0, "#050412")],
    clouds=[(0.4, "#1a1230"), (0.8, "#2a1e48")])
S.LOOKS["wz_doom_nm"] = dict(S.LOOKS["wz_doom"], no_moon=True)   # 달을 소품으로 따로 움직이는 장면
S.LOOKS["wz_gold"] = dict(        # 각성: 금빛이 광장을 채움 (같은 밤, 따뜻한 빛)
    exposure=0.45, sat=1.0, contrast=0.08, lift=(0.012, 0.006, 0.0),
    bloom=0.4, bloom_threshold=0.82, bloom_size=0.6,
    haze=dict(color="#4a3a2a", start=24.0, scale=90.0, max=0.8),
    dof=_DOF,
    sun=dict(energy=1.6, elev=40.0, az=20.0, color="#ffd78a", angle=0.8),
    ambient=dict(color="#6a5a3a", strength=0.6), night=True, no_stars=True,
    sky=[(0.0, "#4a3a2a"), (0.3, "#2a2036"), (0.6, "#14102a"), (1.0, "#080616")],
    clouds=[(0.4, "#2a2030"), (0.8, "#4a3a3a")])
S.LOOKS["wz_dawn"] = dict(        # 다음 날 아침: 맑은 금빛 햇살
    exposure=0.1, sat=1.0, contrast=0.06, lift=(0.008, 0.006, 0.006),
    bloom=0.25, bloom_threshold=0.9, bloom_size=0.5,
    haze=dict(color="#d8c8b8", start=40.0, scale=160.0, max=0.7),
    dof=_DOF,
    sun=dict(energy=3.0, elev=22.0, az=-50.0, color="#ffe2b8", angle=0.8),
    ambient=dict(color="#b8c0d8", strength=0.75),
    sky=[(0.0, "#f8d8b0"), (0.15, "#c8d4e8"), (0.5, "#8aa6d8"), (1.0, "#5a7ec0")],
    clouds=[(0.4, "#e8e0d8"), (0.8, "#f8f0e8")])
S.LOOKS["wz_tower"] = dict(       # 각인의 탑 안: 유리 돔으로 드는 달빛 + 벽 촛불
    exposure=0.45, sat=0.95, contrast=0.08, lift=(0.006, 0.004, 0.014),
    bloom=0.32, bloom_threshold=0.86, bloom_size=0.55, haze=None,
    dof=((16.0, 0.0), (10.0, 0.6), (5.5, 1.2)),
    sun=dict(energy=2.4, elev=78.0, az=10.0, color="#c4ccff", angle=0.8),
    ambient=dict(color="#5a5478", strength=0.55), lights=1.0, night=True, no_stars=True,
    sky=[(0.0, "#2a2a4a"), (0.5, "#141432"), (1.0, "#080818")],
    clouds=[(0.4, "#1a1a30"), (0.8, "#2a2a48")])

M = J.M


def cobble():
    return S._noise_mat("wz_cobble", "#7a7268", "#8c8478", scale=22.0, rough=0.92, bump=0.35)


def stone():
    return S._noise_mat("wz_stone", "#6e6a66", "#7e7a74", scale=8.0, rough=0.95, bump=0.25)


def stone_dark():
    return S._noise_mat("wz_stone_d", "#4a4744", "#56524e", scale=8.0, rough=0.95, bump=0.25)


def lit_window(night=True):
    return emit_mat("wz_win", "#ffc874", 2.4 if night else 0.6)


def shop(B, x, y, yaw, w=6.0, d=5.0, h=5.0, lean=0.0, wall="#c8b89a", roof="#3a3550", lit=True, night=True, sign=None):
    """기울어진 2층 목조 상점. 정면이 로컬 -y (yaw 회전). 2층이 앞으로 튀어나오고 살짝 기울었다."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def P(lx, ly, lz):
        return (x + lx * c - ly * s, y + lx * s + ly * c, lz)
    wm = M("wz_plaster_%s" % wall.strip("#"), wall, 0.9)
    tm = M("wz_timber", "#3a2a20", 0.85)
    rm = M("wz_roof_%s" % roof.strip("#"), roof, 0.8)
    B.box(P(0, 0, h / 2), (w, d, h), wm, yaw)
    B.box(P(lean, -0.4, h + h * 0.45), (w + 0.8, d + 0.8, h * 0.9), wm, yaw + lean * 3)       # 튀어나온 2층
    for lx in (-w / 2, -w / 6, w / 6, w / 2):                                                   # 기둥 보
        B.box(P(lx, -d / 2 - 0.05, h / 2), (0.35, 0.2, h), tm, yaw)
        B.box(P(lx + lean, -d / 2 - 0.45, h + h * 0.45), (0.3, 0.2, h * 0.9), tm, yaw + lean * 3)
    B.box(P(0, -d / 2 - 0.1, h), (w + 0.4, 0.35, 0.35), tm, yaw)
    B.box(P(lean, -d / 2 - 0.5, h + h * 0.45), (w + 0.8, 0.22, 0.25), tm, yaw + lean * 3)
    B.cone(P(lean * 1.5, -0.4, h * 1.9), (w + 1.6) * 0.72, 0.0, h * 1.3, rm, sides=4, rot=math.radians(45 + yaw))
    B.box(P(w * 0.3 + lean, 0.3, h * 2.5), (0.7, 0.7, h * 0.9), M("wz_chim", "#6a5a50", 0.9), yaw)          # 굴뚝
    win = lit_window(night) if lit else M("wz_win_off", "#2a2a3a", 0.3)
    B.box(P(-w * 0.25, -d / 2 - 0.08, h * 0.45), (w * 0.32, 0.12, h * 0.42), win, yaw)          # 진열창
    B.box(P(w * 0.25, -d / 2 - 0.08, h * 0.38), (w * 0.22, 0.12, h * 0.7), M("wz_door", "#4a3020", 0.8), yaw)
    for lx in (-w * 0.25, w * 0.25):
        B.box(P(lx + lean, -d / 2 - 0.55, h * 1.5), (w * 0.2, 0.1, h * 0.3), win, yaw + lean * 3)
    if sign:
        B.box(P(-w / 2 - 0.6, -d / 2 - 0.6, h * 0.95), (0.12, 1.2, 0.12), tm, yaw)
        B.box(P(-w / 2 - 0.6, -d / 2 - 1.0, h * 0.7), (0.1, 0.9, 0.7), M("wz_sign_%s" % sign.strip("#"), sign, 0.6), yaw)
    return P(-w * 0.25, -d / 2 - 1.2, h * 0.5)


def spire(B, x, y, r, h, roof_h, wall, roof, sides=8, win=None, rng=None):
    B.cone((x, y, 0), r, r * 0.95, h, wall, sides=sides)
    B.cone((x, y, h), r * 1.12, r * 1.12, 0.8, wall, sides=sides)
    B.cone((x, y, h + 0.8), r * 1.15, 0.0, roof_h, roof, sides=sides)
    if win is not None:
        for k in range(3):
            a = 2 * math.pi * k / 3 + (rng.uniform(0, 1) if rng else 0)
            z = h * (0.45 + 0.18 * k)
            B.box((x + r * math.cos(a), y + r * math.sin(a), z), (0.9, 0.9, 1.6), win, math.degrees(a))


def clock_wheel(B, x, y, z, R, yaw=0.0, night=True):
    """학원 외벽의 거대한 시계 바퀴 (금빛 테 + 바큇살 + 빛나는 문자 칸)."""
    gold = M("wz_gold", "#c9a24a", 0.4)
    glow = emit_mat("wz_clock_glow", "#ffe2a0", 1.6 if night else 0.4)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for k in range(36):
        a = 2 * math.pi * k / 36
        lx, lz = R * math.cos(a), R * math.sin(a)
        B.box((x + lx * c, y + lx * s, z + lz), (R * 0.19, 0.5, 0.5), gold, yaw + 0 * k)
    B.cone((x, y, z), R * 0.92, R * 0.92, 0.3, glow, sides=28)
    for k in range(12):
        a = 2 * math.pi * k / 12
        lx, lz = R * 0.75 * math.cos(a), R * 0.75 * math.sin(a)
        B.box((x + lx * c, y - 0.3 + lx * s, z + lz), (0.5, 0.3, 0.5), gold, yaw)
    for (L, ang) in ((R * 0.7, 60), (R * 0.5, 160)):
        a = math.radians(ang)
        B.box((x + math.cos(a) * L / 2 * c, y - 0.4, z + math.sin(a) * L / 2), (L if abs(math.cos(a)) > 0.5 else 0.3,
              0.25, 0.3 if abs(math.cos(a)) > 0.5 else L), gold, yaw)


def academy(B, rng, x, y, base_z=0.0, night=True):
    """루멘홀로우 학원: 절벽 위 비대칭 첨탑 무리 + 외벽 시계 바퀴. 정면은 +y (마을 쪽)."""
    wall = stone()
    roof = M("wz_roof_navy", "#26305a", 0.75)
    win = lit_window(night)
    rock = M("wz_cliff", "#4e4a52", 0.95)
    B.cone((x, y, -2), 48, 26, base_z + 2, rock, sides=9, rot=0.3)                     # 절벽 바위
    z0 = base_z
    B.box((x, y, z0 + 9), (46, 18, 18), wall)                                           # 본관
    for k in range(8):
        B.box((x - 20 + k * 5.6, y + 9.05, z0 + 10), (1.6, 0.3, 4.0), win)
        B.box((x - 20 + k * 5.6, y + 9.05, z0 + 4), (1.6, 0.3, 3.0), win)
    B.cone((x, y, z0 + 18), 26, 0.0, 10, roof, sides=4, rot=math.radians(45))
    clock_wheel(B, x + 4, y + 9.4, z0 + 11, 5.5, night=night)
    tow = [(-26, -2, 4.5, 34, 16), (-16, 8, 3.2, 26, 12), (22, 2, 5.5, 44, 20), (30, -8, 3.0, 22, 11),
           (8, -10, 3.8, 30, 14), (-6, -12, 2.6, 38, 12)]
    for (dx, dy, r, h, rh) in tow:
        spire(B, x + dx, y + dy, r, z0 + h, rh, wall, roof, win=win, rng=rng)


def stone_tower(B, x, y, r=10.0, h=48.0, night=True):
    """각인의 탑 (바깥): 원통 석탑, 꼭대기 유리 돔."""
    wall = stone()
    B.cone((x, y, 0), r, r * 0.92, h, wall, sides=24)
    for k in range(4):
        B.cone((x, y, 8 + k * 11), r * 1.03, r * 1.0, 0.8, stone_dark(), sides=24)
    B.cone((x, y, h), r * 1.08, r * 1.08, 1.2, stone_dark(), sides=24)
    B.cone((x, y, h + 1.2), r * 0.9, r * 0.2, r * 0.55, emit_mat("wz_dome", "#a8c4ff", 1.2 if night else 0.3), sides=24)
    win = lit_window(night)
    for k in range(10):
        a = 2 * math.pi * k / 10
        B.box((x + r * math.cos(a), y + r * math.sin(a), 18 + (k % 3) * 9), (1.2, 1.2, 2.6), win, math.degrees(a))


def lantern(B, x, y, z, night=True, lit=True):
    """떠 있는 등불 (육각 몸통 + 지붕 + 고리). 빛 위치 반환."""
    body = emit_mat("wz_lantern", "#ffc070", 3.2) if (lit and night) else (
        emit_mat("wz_lantern_day", "#ffd8a0", 0.8) if lit else M("wz_lantern_off", "#4a4238", 0.5))
    frame = M("wz_lframe", "#2a2420", 0.6)
    B.cone((x, y, z), 0.32, 0.32, 0.55, body, sides=6)
    B.cone((x, y, z + 0.55), 0.42, 0.05, 0.35, frame, sides=6)
    B.cone((x, y, z - 0.08), 0.38, 0.38, 0.08, frame, sides=6)
    return (x, y, z + 0.27)


def lantern_field(B, rng, x0, x1, y0, y1, n, zmin=6.0, zmax=11.0, night=True, lit=True, avoid=None):
    pts = []
    for _ in range(n * 3):
        if len(pts) >= n:
            break
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if avoid and avoid(x, y):
            continue
        pts.append(lantern(B, x, y, rng.uniform(zmin, zmax), night, lit))
    return pts


def fountain(B, x, y, frozen=False):
    """팔각 분수 (세라핀이 얼리는 장면은 frozen 소품을 따로 띄움)."""
    st = stone()
    B.cone((x, y, 0), 4.2, 4.2, 0.9, st, sides=8)
    B.cone((x, y, 0.9), 4.4, 4.4, 0.25, stone_dark(), sides=8)
    B.cone((x, y, 0.85), 3.7, 3.7, 0.12, M("wz_water", "#3a6a8a", 0.05), sides=8)
    B.cone((x, y, 0), 0.6, 0.5, 2.8, st, sides=8)
    B.cone((x, y, 2.8), 1.6, 1.6, 0.35, st, sides=8)
    B.cone((x, y, 3.15), 0.3, 0.2, 1.2, st, sides=8)
    B.cone((x, y, 4.35), 0.5, 0.0, 0.6, st, sides=8)


def scarecrow(B, x, y, yaw=0.0, broken=False):
    """부서진 연습 허수아비 (기둥 + 가로대 + 자루 머리 + 과녁)."""
    w = M("wz_wood", "#6a4a30", 0.9)
    sack = M("wz_sack", "#b8a27a", 0.95)
    B.box((x, y, 1.4), (0.3, 0.3, 2.8), w, yaw)
    if not broken:
        B.box((x, y, 2.2), (2.2, 0.25, 0.25), w, yaw)
        B.box((x, y, 3.1), (0.8, 0.7, 0.8), sack, yaw + 10)
    else:
        B.box((x + 0.6, y + 0.4, 0.15), (2.2, 0.25, 0.25), w, yaw + 35)                     # 떨어진 가로대
        B.box((x - 0.8, y + 0.6, 0.4), (0.8, 0.7, 0.8), sack, yaw + 50)                      # 떨어진 머리
    tgt = M("wz_target", "#c8b890", 0.9)
    red = M("wz_target_r", "#a03a2a", 0.9)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    B.cone((x - s * 0.2, y + c * 0.2 * -1, 1.6), 0.75, 0.75, 0.08, tgt, sides=16)
    B.cone((x - s * 0.25, y - c * 0.25, 1.6), 0.35, 0.35, 0.09, red, sides=16)


def burn(B, x, y, r=1.2):
    B.cone((x, y, 0.02), r, r, 0.03, M("wz_burn", "#1e1a18", 1.0), sides=10)


def leaf_pile(B, rng, x, y, r=1.6, n=40):
    cols = [M("wz_leaf%d" % i, c, 0.95) for i, c in enumerate(("#b8642a", "#8a4a22", "#c88a3a", "#6a3a1a"))]
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0, r) ** 0.7
        B.box((x + math.cos(a) * d, y + math.sin(a) * d, rng.uniform(0.02, 0.25) * (1 - d / (r + 0.1))),
              (0.32, 0.22, 0.03), rng.choice(cols), rng.uniform(0, 180))


def valley_and_bridge(B, rng, y=110.0, night=True):
    """마을 앞(+y) 안개 계곡과 돌다리."""
    st = stone()
    B.box((0, y + 40, -30), (600, 80, 2), M("wz_valley", "#1e2236" if night else "#4a5a6a", 0.95))
    for sx in (-1, 1):
        B.box((sx * 120, y + 2, -15), (220, 8, 32), M("wz_cliff_edge", "#3e3a44", 0.95))
    for k in range(9):                                                                   # 아치 돌다리
        B.box((0, y + 6 + k * 6, -1.0), (6, 6.2, 1.2), st)
    for k in range(4):
        B.box((0, y + 12 + k * 12, -12), (4, 4, 22), st)
    for k in range(18):
        B.box((-3.0, y + 6 + k * 3, 0.5), (0.4, 0.4, 1.0), stone_dark())
        B.box((3.0, y + 6 + k * 3, 0.5), (0.4, 0.4, 1.0), stone_dark())


def far_peaks(B, rng, night=True):
    J.far_ranges(B, rng, y=-420, night=night)
    J.far_ranges(B, rng, y=460, n=8, night=night)


def big_moon(loc=(-60, -300, 150), r=22.0, cracked=False):
    """커다란 둥근 달. cracked=True 면 반으로 쩍 갈라져 벌어진 달 + 사이의 보랏빛 틈 (보스가 나온 자리)."""
    import bmesh
    import wizard_props as WP
    obs = []
    if not cracked:
        me = bpy.data.meshes.new("wz_moon")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=40, radius=r)
        bm.to_mesh(me)
        bm.free()
        for p_ in me.polygons:
            p_.use_smooth = True
        me.materials.append(emit_mat("wz_moon", "#e6e4f4", 0.55))
        ob = bpy.data.objects.new("wz_moon", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = loc
        return [ob]
    for side in (-1, 1):
        me = bpy.data.meshes.new("wz_moon_half")
        bm = WP.half_moon_bm(r, side)
        bm.to_mesh(me)
        bm.free()
        for p_ in me.polygons:
            p_.use_smooth = True
        me.materials.append(emit_mat("wz_moon_c", "#d8d0f0", 0.5))
        ob = bpy.data.objects.new("wz_moon_half", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (loc[0] + side * 0.45 * r, loc[1], loc[2] + side * 0.05 * r)
        ob.rotation_euler = (0, math.radians(side * 9), 0)
        obs.append(ob)
    B = Batch("wz_rift")
    B.box((loc[0], loc[1] - 2.0, loc[2]), (0.55 * r, 0.3, 2.3 * r), emit_mat("wz_rift", "#6a34c0", 1.4))
    B.box((loc[0], loc[1] - 1.0, loc[2]), (0.12 * r, 0.3, 2.1 * r), emit_mat("wz_rift2", "#c8a8ff", 4.0))
    obs += B.build(shadows=False)
    return obs


def props_ring(B, rng, night=True):
    """광장 가장자리 소품: 등불 기둥, 나무 통, 상자, 벤치, 물약 병 진열대."""
    wood = M("wz_barrel", "#6a4a30", 0.85)
    band = M("wz_band", "#3a3a40", 0.5)
    crate = M("wz_crate", "#8a6a44", 0.9)
    pot = [M("wz_pot%d" % i, c, 0.2, 0.6 if night else 0.0) for i, c in enumerate(("#4ac08a", "#c04a8a", "#4a8ac0",
                                                                                  "#e0b040"))]
    for k in range(22):
        a = math.radians(-90 + k * 16.4 + rng.uniform(-3, 3))
        if abs(math.degrees(a) - 90) < 14:
            continue
        r = 21.5 + rng.uniform(-0.5, 0.8)
        x, y = math.cos(a) * r, math.sin(a) * r
        kind = k % 4
        if kind == 0:
            B.cone((x, y, 0), 0.6, 0.6, 1.3, wood, sides=12)
            B.cone((x, y, 0.25), 0.63, 0.63, 0.1, band, sides=12)
            B.cone((x, y, 1.0), 0.63, 0.63, 0.1, band, sides=12)
        elif kind == 1:
            B.box((x, y, 0.5), (1.0, 1.0, 1.0), crate, rng.uniform(0, 90))
            B.box((x + 0.3, y + 0.2, 1.3), (0.7, 0.7, 0.6), crate, rng.uniform(0, 90))
        elif kind == 2:
            B.box((x, y, 0.45), (2.4, 0.7, 0.12), wood, math.degrees(a) + 90)          # 벤치
            B.box((x, y, 0.22), (2.2, 0.5, 0.44), band, math.degrees(a) + 90)
        else:
            B.box((x, y, 0.6), (1.8, 0.8, 1.2), wood, math.degrees(a) + 90)             # 물약 진열대
            for j in range(4):
                dx = (j - 1.5) * 0.4
                B.cone((x + dx * math.sin(a) * -1, y + dx * math.cos(a), 1.2), 0.13, 0.08, 0.45, pot[j], sides=8)
