"""giant_desk: 거인 아이의 방 (7편). 큰 나무 책상 위 모래시계 전체(원점, 높이 약 62), 옆에 공책·연필·지우개,
뒤쪽 스탠드 조명 + 밤 창문. 모래시계 안에는 작은 원형 마을(밤 불빛). 룩: giant_room / sand_dawn(창가 아침). (engine_ext, 2026-12)"""
import math

import sand_kit as K
import sets as S


def build(rng, lk):
    m = K.mats()
    dawn = lk.get("name") == "sand_dawn"
    desk = K.wood_mat("sd_desk", "#7a5232", "#946640", 0.08)
    K.blob_box("sd_desktop", (0, -40, -3), (420, 260, 6), desk, round_=2.0, wobble=0.0, levels=0)
    for lx in (-200, 200):                       # 책상 다리 + 서랍 (밑이 허공으로 보이지 않게)
        for ly in (-160, 80):
            K.blob_box("sd_deskleg", (lx, ly, -178), (14, 14, 344), desk, round_=2.0, wobble=0.0, levels=0)
    K.blob_box("sd_deskapron", (0, 88, -20), (412, 6, 34), desk, round_=1.5, wobble=0.0, levels=0)
    K.blob_box("sd_drawer", (150, -40, -40), (110, 250, 70), desk, round_=2.0, wobble=0.0, levels=0)
    K.blob_box("sd_floor", (0, -60, -352), (1400, 900, 4), K.wood_mat("sd_floorw", "#5e3e26", "#6e4a2e", 0.1),
               round_=1.0, wobble=0.0, levels=0)
    s = 0.25                         # 마을 세트 대비 축소 (유리 반지름 20, 높이 59)
    # 모래시계: 유리 + 나무 틀 + 아래 모래 + 윗 모래 + 모래 줄기
    def r(z):
        return K.bulb_radius(z / s) * s
    prof = [(r(z), z) for z in [i * 1.0 for i in range(0, int(K.NECK_Z * s) + 1)]]
    prof[-1] = (0.75, K.NECK_Z * s)
    prof += [(r(2 * K.NECK_Z * s - z), 2 * K.NECK_Z * s - z) for _, z in reversed(prof[:-1])]
    g = K.lathe("sd_hgglass", prof, m["glass"], sides=96, cap_top=False, cap_bottom=False)
    g.visible_shadow = False
    top = 2 * K.NECK_Z * s
    R = 23.0
    pprof = [(0.9, -2.5), (1.0, -1.5), (0.8, -0.5)] + [(0.7 + (0.2 if i % 3 == 0 else 0) + 0.12 * math.sin(i / 12 * math.pi), i * top / 12)
                                                         for i in range(13)] + [(1.0, top + 0.5), (0.9, top + 1.5)]
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        K.lathe("sd_hgpillar", pprof, m["wood"], 24, loc=(R * math.cos(a), R * math.sin(a), 0))
    for z0, sg in ((-3.0, 1), (top + 1.0, -1)):
        K.lathe("sd_hgdisc", [(0, 0), (R + 3, 0), (R + 3.4, 0.6 * sg), (R + 3, 1.2 * sg), (R + 2, 2.4 * sg), (0, 2.4 * sg)],
                m["wood"], 96, loc=(0, 0, z0), cap_top=False, cap_bottom=False)
    K.lathe("sd_hgsand", [(r(0.5) - 0.3, 0.2), (r(3) - 0.3, 3.0), (6.0, 3.6), (0.0, 4.6)], m["sand"], 64)
    K.lathe("sd_hgtop", [(0.0, K.NECK_Z * s + 4), (r(K.NECK_Z * s - 10) - 0.3, K.NECK_Z * s + 10), (r(K.NECK_Z * s - 22) - 0.3, K.NECK_Z * s + 22), (0.0, K.NECK_Z * s + 22.5)],
            m["sand_dark"], 64).visible_shadow = False
    K.lathe("sd_hgfall", [(0.1, 4.0), (0.08, K.NECK_Z * s + 1)], m["fall"], 8, cap_top=False, cap_bottom=False)
    # 작은 마을: 둥근 집 점들 + 밤 창불
    M = K.Merge("sd_minivillage")
    win = S.emit_mat("sd_miniwin", "#ffb45a", 4.0 if not dawn else 0.8)
    for ring_r, n in ((6.5, 10), (10.0, 16), (13.5, 20)):
        for i in range(n):
            a = 2 * math.pi * i / n + ring_r
            x, y = ring_r * math.cos(a), ring_r * math.sin(a)
            M.pebble((x, y, 0.9), 0.8, m["adobe"][i % 4], squash=0.9, seed=i)
            M.pebble((x * 1.06, y * 1.06, 0.9), 0.18, win, squash=1.0, seed=i + 99)
    M.build()
    # 공책, 연필, 지우개
    K.blob_box("sd_notebook", (60, -10, 0.8), (40, 54, 1.6), K.cloth_mat("sd_nbcover", "#2f6f8f", "#28607b"),
               yaw=-12, round_=0.6, wobble=0.0, levels=0)
    K.blob_box("sd_pages", (60.5, -9.5, 1.7), (38, 52, 0.3), K.cloth_mat("sd_pagesm", "#f4f0e6", "#e8e2d4"), yaw=-12,
               round_=0.1, wobble=0.0, levels=0)
    pen = K.lathe("sd_pencil", [(0.0, 0), (1.4, 5.0), (1.4, 60.0), (1.5, 61.0), (1.5, 66.0)],
                  S.mat("sd_pencilm", "#f2b632", 0.5), 6, smooth=False)
    pen.location = (40, 34, 1.5)
    pen.rotation_euler = (math.radians(90), 0, math.radians(110))
    K.blob_box("sd_eraser", (-48, 26, 2.6), (12, 7, 5.2), S.mat("sd_eraserm", "#f08aa0", 0.7), yaw=20, round_=1.2,
               wobble=0.0, levels=0)
    # 스탠드 조명 (황동 갓 + 팔)
    K.lathe("sd_lampbase", [(14, 0), (14, 2), (10, 3.2), (2, 4)], m["brass"], 48, loc=(-130, -70, 0))
    arm = K.lathe("sd_lamparm", [(1.4, 0), (1.2, 110)], m["brass"], 16)
    arm.location = (-130, -70, 3)
    arm.rotation_euler = (math.radians(-18), math.radians(12), 0)
    K.lathe("sd_lampshade", [(4, 0), (26, -22), (27, -24), (5, -2)], m["brass"], 48, loc=(-110, -38, 112),
            cap_top=False, cap_bottom=False)
    if not dawn:
        import bpy
        L = bpy.data.lights.new("sd_desklamp", "SPOT")
        L.energy = 6.0e6
        L.spot_size = math.radians(75)
        L.spot_blend = 0.6
        L.color = (1.0, 0.85, 0.62)
        L.shadow_soft_size = 6.0
        ob = bpy.data.objects.new("sd_desklamp", L)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (-110, -38, 104)
        ob.rotation_euler = (math.radians(20), math.radians(-34), 0)
        K.light((-110, -38, 100), "#ffd090", 3.0e5, radius=8.0)
    # 뒤 벽 + 창문 (밤: 별, 새벽: 해)
    wall = K.adobe_mat("sd_roomwall", "#d8cbb8", "#e4d8c6")
    K.blob_box("sd_backwall", (0, -330, 150), (900, 8, 420), wall, round_=1.0, wobble=0.0, levels=0)
    sky = S.emit_mat("sd_window_sky", "#ffd8a0" if dawn else "#1a2448", 3.0 if dawn else 0.8)
    K.blob_box("sd_window", (110, -325, 150), (150, 4, 120), sky, round_=2.0, wobble=0.0, levels=0)
    for dx in (-75, 0, 75):
        K.blob_box("sd_winframe", (110 + dx, -323, 150), (5, 6, 126), m["wood"], round_=1.0, wobble=0.0, levels=0)
    for dz in (-60, 60):
        K.blob_box("sd_winframe", (110, -323, 150 + dz), (156, 6, 5), m["wood"], round_=1.0, wobble=0.0, levels=0)
    if dawn:
        K.lathe("sd_sun", [(0, 0), (22, 0), (22, 1), (0, 1)], S.emit_mat("sd_sunm", "#fff0c0", 12.0), 48,
                loc=(0, 0, 0)).location = (130, -320, 150)
        import bpy
        L = bpy.data.lights.new("sd_dawnsun", "SUN")
        L.energy = 4.0
        L.color = (1.0, 0.82, 0.55)
        L.angle = math.radians(0.8)
        ob = bpy.data.objects.new("sd_dawnsun", L)
        bpy.context.scene.collection.objects.link(ob)
        ob.rotation_euler = (math.radians(68), 0, math.radians(200))
    K.light((0, 120, 80), "#c8b8a8", 2.0e5, radius=40.0)       # 방 앞쪽 은은한 채움 빛
