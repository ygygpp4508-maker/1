# -*- coding: utf-8 -*-
"""7편 모래시계 마을 소품 (proplib 확장). kingdom_props.py 끝에서 BUILDERS / SIZES 에 합쳐진다.
전부 sand_kit 의 둥근 모델링 (회전체, 둥근 상자, 절차적 재질)으로 직접 만듦. 각진 상자 소품 안 씀.

builder(k): bpy 오브젝트를 만들고 k.root 에 붙인다 (k.root 는 원점, prop() 이 위치/회전/크기를 줌).
"""
import math
import os
import random

try:                                   # propinfo(plan 단계, bpy 없음)은 SIZES 만 읽는다
    import bpy
    import sand_kit as K
    import sets as S
except ImportError:
    bpy = K = S = None

_MATS = {}


def _m():
    if not _MATS:
        _MATS.update(K.mats())
        _MATS["gold"] = K.brass_mat("sd_gold", "#f2c64a")
        _MATS["chain"] = K.brass_mat("sd_chain", "#8a8a90")
        _MATS["rope"] = K.cloth_mat("sd_rope", "#a88a5e", "#8a6e48")
        _MATS["skin"] = _skin()
        _MATS["glow"] = S.emit_mat("sd_lantern_glow", "#ffb45a", 7.0)
        _MATS["scratch"] = S.emit_mat("sd_scratch", "#fff4dc", 1.6)
        _MATS["paste"] = K.sand_mat("sd_paste", "#c9a26e", "#d8b47e", ripple=False)
        _MATS["paper"] = K.cloth_mat("sd_paper", "#f4f0e6", "#e8e2d4")
        _MATS["pencil"] = S.mat("sd_pencil", "#f2b632", 0.5)
        _MATS["red"] = S.mat("sd_red", "#c8303a", 0.4)
        _MATS["bell"] = K.brass_mat("sd_bell", "#b8902e")
    return _MATS


def _skin():
    m, nt, b = K._principled("sd_giantskin", 0.55)
    b.inputs["Base Color"].default_value = S.hexcol("#f7d2ac")
    try:
        b.inputs["Subsurface Weight"].default_value = 0.15
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.5, 0.3)
    except KeyError:
        pass
    return m


def _adopt(k, fn):
    """fn() 이 만든 새 오브젝트를 전부 k.root 아래로."""
    before = set(bpy.data.objects)
    fn()
    for ob in set(bpy.data.objects) - before:
        if ob.parent is None and ob is not k.root:
            ob.parent = k.root


def _lights_off(k):
    pass


# ------------------------------------------------------------------ 기둥 (뒤집힘세 대비)
def pillar_rich(k):
    """세금 낸 집: 굵은 돌기둥 + 황동 고리 + 쇠사슬."""
    m = _m()

    def f():
        K.lathe("sd_prich", [(1.1, 0), (1.15, 0.4), (0.9, 0.6), (0.85, 6.4), (1.0, 6.6), (1.1, 7.0)], m["stone"], 32,
                wobble=0.03)
        for z in (1.4, 4.6):
            K.lathe("sd_pring", [(0.88, z), (1.02, z + 0.08), (1.02, z + 0.3), (0.88, z + 0.38)], m["brass"], 32)
        M = K.Merge("sd_chainlinks")
        for i in range(16):                       # 쇠사슬 고리 (둥근 알)
            a = i * 0.45
            M.pebble((1.05 * math.cos(a), 1.05 * math.sin(a), 2.0 + i * 0.13), 0.16, m["chain"], squash=0.6, seed=i)
        M.build()
    _adopt(k, f)


def pillar_poor(k):
    """세금 못 낸 집: 가는 낡은 나무 기둥 + 해진 끈."""
    m = _m()

    def f():
        ob = K.lathe("sd_ppoor", [(0.42, 0), (0.38, 2.0), (0.4, 3.5), (0.34, 5.6), (0.3, 5.8)], m["wood_dark"], 12,
                     wobble=0.05)
        ob.rotation_euler = (0.05, -0.04, 0)
        K.lathe("sd_prope", [(0.45, 2.2), (0.5, 2.3), (0.46, 2.5)], m["rope"], 12, wobble=0.04)
        frayed = K.lathe("sd_prope2", [(0.05, 0), (0.04, 1.0)], m["rope"], 6)
        frayed.location = (0.45, 0, 1.3)
        frayed.rotation_euler = (0, 0.3, 0)
    _adopt(k, f)


# ------------------------------------------------------------------ 광장 소품
def sand_gauge(level):
    """모래 눈금 탑: 둥근 돌 받침 + 굵은 유리 원통 (안의 모래 높이 = level 0~1) + 황동 테 + 나무 눈금판 + 지붕 판."""
    def b(k):
        m = _m()

        def f():
            K.lathe("sd_gbase", [(2.6, 0), (2.6, 0.9), (2.2, 1.1), (2.1, 1.8), (2.5, 2.0), (2.5, 2.4)], m["stone"], 40,
                    wobble=0.05)
            K.lathe("sd_gtube", [(1.5, 2.4), (1.5, 10.2)], K.glass_mat("sd_gglass", "#eaf4ff", 0.35), 40,
                    cap_top=False, cap_bottom=False)
            K.lathe("sd_gsand", [(1.38, 2.4), (1.38, 2.4 + 7.6 * level - 0.15), (1.2, 2.4 + 7.6 * level),
                                 (0.0, 2.4 + 7.6 * level)], m["sand"], 40, cap_top=False)
            for z in (2.4, 6.3, 10.2):
                K.lathe("sd_gring", [(1.5, z - 0.2), (1.68, z - 0.12), (1.68, z + 0.12), (1.5, z + 0.2)], m["brass"], 40)
            K.lathe("sd_gtop", [(2.4, 10.4), (2.6, 10.6), (2.6, 11.0), (2.3, 11.2), (0.0, 11.2)], m["wood"], 40,
                    cap_bottom=True)
            for i in range(9):                 # 나무 눈금판 (앞, +y 쪽)
                z = 2.6 + i * 0.95
                K.blob_box("sd_gtick", (0, 1.75, z), (0.9 if i % 2 == 0 else 0.5, 0.12, 0.14), m["wood_dark"],
                           round_=0.04, wobble=0.0, levels=0)
            for s_ in (-1, 1):
                K.lathe("sd_gpost", [(0.22, 2.4), (0.2, 10.4)], m["wood"], 10, loc=(s_ * 2.0, 0.6, 0))
        _adopt(k, f)
    return b


def bell_post(k):
    """종 기둥: 나무 아치 + 황동 종."""
    m = _m()

    def f():
        for s in (-1, 1):
            K.lathe("sd_bpost", [(0.3, 0), (0.25, 7.0)], m["wood"], 10, loc=(s * 1.8, 0, 0))
        beam = K.lathe("sd_bbeam", [(0.28, -2.3), (0.3, 2.3)], m["wood"], 10)
        beam.location = (0, 0, 7.0)
        beam.rotation_euler = (0, math.radians(90), 0)
        K.lathe("sd_bell", [(0.0, 4.7), (1.05, 4.75), (1.0, 5.1), (0.75, 5.8), (0.55, 6.5), (0.12, 6.75), (0.0, 6.8)],
                m["bell"], 32)
    _adopt(k, f)


def gold_basket(k):
    """뒤집힘세 바구니: 둥근 엮은 바구니 + 금반지·금화·은수저."""
    m = _m()

    def f():
        K.lathe("sd_basket", [(0.9, 0), (1.3, 0.3), (1.5, 1.0), (1.55, 1.3), (1.4, 1.3), (1.35, 1.0), (0.0, 0.25)],
                m["rope"], 28, cap_top=False)
        M = K.Merge("sd_coins")
        rng = random.Random(3)
        for i in range(60):
            r = 1.2 * math.sqrt(rng.random())
            a = rng.uniform(0, 6.28)
            M.pebble((r * math.cos(a), r * math.sin(a), 1.0 + rng.uniform(0, 0.4) - r * 0.2), 0.22, m["gold"],
                     squash=0.25, seed=i, yaw=a)
        M.build()
    _adopt(k, f)


def gold_pile(k):
    """시계지기 금고: 금 항아리 산더미 + 쏟아진 금화."""
    m = _m()

    def f():
        rng = random.Random(5)
        for i in range(14):
            x, y = rng.uniform(-6, 6), rng.uniform(-2.5, 2.5)
            s = rng.uniform(0.9, 1.5)
            K.pot(m, x, y, s, mat=m["gold"])
        M = K.Merge("sd_vcoins")
        for i in range(500):
            r = 7.5 * math.sqrt(rng.random())
            a = rng.uniform(0, 6.28)
            x, y = r * math.cos(a), 0.45 * r * math.sin(a)
            M.pebble((x, y, max(0.0, 1.4 - r * 0.18) * rng.random()), 0.22, m["gold"], squash=0.25, seed=i, yaw=a)
        M.build()
    _adopt(k, f)


def gold_pot(k):
    m = _m()
    _adopt(k, lambda: K.pot(m, 0, 0, 1.0, mat=m["gold"]))


def vault_door(k):
    """금고 문: 흙벽 아치 + 두꺼운 나무문 + 황동 둥근 자물쇠."""
    m = _m()

    def f():
        K.blob_box("sd_vwall", (0, 0, 4.0), (1.6, 12.0, 8.0), m["adobe"][2], round_=0.6, wobble=0.12)
        K.blob_box("sd_vhole", (0.3, 0, 3.0), (1.4, 5.4, 6.0), m["dark"], round_=1.2, wobble=0.0)
        K.blob_box("sd_vdoor", (0.75, -1.3, 2.9), (0.35, 2.5, 5.6), m["wood_dark"], round_=0.12, wobble=0.0)
        lk = K.lathe("sd_vlock", [(0.0, 0), (0.6, 0), (0.62, 0.15), (0.5, 0.3), (0.0, 0.32)], m["brass"], 32)
        lk.location = (0.92, 0.0, 3.0)
        lk.rotation_euler = (0, math.radians(90), 0)
    _adopt(k, f)


def coin_rain(k):
    """머리 위로 쏟아지는 금화 (작은 구름 모양으로 흩어짐)."""
    m = _m()

    def f():
        M = K.Merge("sd_rain")
        rng = random.Random(11)
        for i in range(40):
            M.pebble((rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2), rng.uniform(0, 6)), 0.14, m["gold"],
                     squash=0.25, seed=i, yaw=rng.uniform(0, 6))
        M.build(shadows=False)
    _adopt(k, f)


def sand_mound(k):
    """시계지기가 파묻힌 모래 더미 (가운데 머리만 나오게 구멍)."""
    m = _m()

    def f():
        prof = [(4.5, 0.0), (3.8, 0.6), (2.6, 1.5), (1.6, 2.4), (1.0, 2.75), (0.8, 2.7)]
        K.lathe("sd_mound", prof, m["sand"], 40, wobble=0.25, cap_top=False)
    _adopt(k, f)


# ------------------------------------------------------------------ 유리 끝 (금지된 곳)
def glass_carving(k):
    """유리벽에 손톱으로 긁어 쓴 글씨 + 큰 손이 모래시계를 뒤집는 낙서 (+y 쪽에서 읽힘)."""
    m = _m()

    def f():
        K.text("우리는 장난감이 아니다", (0, 0.02, 6.2), 0.85, m["scratch"], rot=(90, 0, 180), extrude=0.0)
        # 낙서: 모래시계 (두 삼각형) + 손 (둥근 상자) + 회전 화살표
        L = K.Merge("sd_doodle")

        def line(p0, p1, w=0.07):
            dx, dz = p1[0] - p0[0], p1[1] - p0[1]
            L_ = math.hypot(dx, dz)
            n = max(2, int(L_ / 0.12))
            for i in range(n + 1):
                t = i / n
                L.pebble((p0[0] + dx * t, 0.03, p0[1] + dz * t), w, m["scratch"], squash=0.3, seed=i)
        for p0, p1 in [((-1.2, 1.0), (1.2, 1.0)), ((-1.2, 4.4), (1.2, 4.4)), ((-1.2, 1.0), (1.2, 4.4)),
                       ((1.2, 1.0), (-1.2, 4.4))]:
            line(p0, p1)
        for i in range(10):
            a0, a1 = math.radians(200 + i * 14), math.radians(200 + (i + 1) * 14)
            line((2.6 + 1.6 * math.cos(a0), 2.7 + 2.2 * math.sin(a0)), (2.6 + 1.6 * math.cos(a1), 2.7 + 2.2 * math.sin(a1)))
        line((2.8, 4.9), (3.8, 4.4)), line((3.8, 4.4), (4.6, 5.0)), line((4.6, 5.0), (3.4, 5.6)), line((3.4, 5.6), (2.8, 4.9))
        line((3.6, 4.1), (3.6, 1.2), 0.09)
        for ob in L.build(shadows=False):
            ob.rotation_euler = (0, 0, math.radians(180))
        # 모래 반죽으로 덮였던 자국 (반쯤 벗겨진 덩어리)
        for i, (x, z, s) in enumerate(((-6.6, 7.9, 0.8), (6.4, 2.0, 0.9), (-5.8, 0.9, 0.7))):
            K.blob_box("sd_paste", (x, 0.08, z), (s * 2.0, 0.12, s * 1.1), m["paste"], round_=0.05, wobble=0.08, seed=i)
    _adopt(k, f)


# ------------------------------------------------------------------ 등불 글자 (부감)
def lantern_word(k):
    """마을 바닥에 등불 수천 개로 쓴 "그만!" (위에서 내려다봐야 읽힘). 글씨 = 등불 알갱이 + 밑에 퍼진 빛."""
    m = _m()

    def f():
        cu = bpy.data.curves.new("sd_word", "FONT")
        cu.body = "그만!"
        cu.size = 22.0
        cu.align_x, cu.align_y = "CENTER", "CENTER"
        try:
            cu.font = bpy.data.fonts.load(K.FONT, check_existing=True)
        except Exception:
            pass
        tmp = bpy.data.objects.new("sd_wordtmp", cu)
        bpy.context.scene.collection.objects.link(tmp)
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
        bpy.data.objects.remove(tmp)
        import bmesh
        from mathutils.bvhtree import BVHTree
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        tree = BVHTree.FromBMesh(bm)
        rng = random.Random(2)
        M = K.Merge("sd_lanterns")
        from mathutils import Vector
        n = 0
        x = -40.0
        while x < 40.0:
            y = -16.0
            while y < 16.0:
                jx, jy = x + rng.uniform(-0.25, 0.25), y + rng.uniform(-0.25, 0.25)
                hit = tree.ray_cast(Vector((jx, jy, 5.0)), Vector((0, 0, -1)))
                if hit[0] is not None:
                    M.pebble((-jx, -jy, 0.6), 0.32, m["glow"], squash=1.0, seed=n)
                    n += 1
                y += 0.85
            x += 0.85
        bm.free()
        M.build(shadows=False)
        print("lanterns", n)
    _adopt(k, f)


# ------------------------------------------------------------------ 거인 (얼굴, 손)
def _face_mat(face):
    m, nt, b = K._principled("sd_gface_" + face, 0.55)
    img = bpy.data.images.load(os.path.join(S.ROOT, "assets", "generated", "faces", face + ".png"), check_existing=True)
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = img
    tx.interpolation = "Cubic"
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(tx.outputs["Alpha"], mix.inputs[0])
    mix.inputs[6].default_value = S.hexcol("#f2c9a0")
    nt.links.new(tx.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m


def giant_head(face):
    """거인 아이 얼굴: 로블록스풍 둥근 머리 (캐릭터와 같은 얼굴 그림) + 헝클어진 머리. 크기 약 60스터드."""
    def b(k):
        m = _m()

        def f():
            h = K.blob_box("sd_ghead", (0, 0, 30), (60, 56, 56), m["skin"], round_=14.0, wobble=0.6, levels=1)
            # 얼굴 판 (+y 쪽, 캐릭터 얼굴 그림을 그대로 크게)
            me = bpy.data.meshes.new("sd_gfaceplane")
            s = 24.0
            me.from_pydata([(-s, 0, -s), (s, 0, -s), (s, 0, s), (-s, 0, s)], [], [(0, 1, 2, 3)])
            uv = me.uv_layers.new()
            for li, (u, v) in enumerate(((1, 0), (0, 0), (0, 1), (1, 1))):
                uv.data[li].uv = (u, v)
            fm = _face_mat(face)
            try:
                fm.surface_render_method = "BLENDED"
            except Exception:
                pass
            me.materials.append(fm)
            fp = bpy.data.objects.new("sd_gface", me)
            bpy.context.scene.collection.objects.link(fp)
            fp.location = (0, 28.3, 28)
            hair = K.blob_box("sd_ghair", (0, -4, 56), (64, 58, 16), K.cloth_mat("sd_ghairm", "#5a3a22", "#4a2e1a"),
                              round_=7.0, wobble=2.0, levels=1)
            # 몸: 목 + 잠옷 상체 + 어깨 (머리만 둥둥 떠 보이지 않게, 책상 너머로 몸이 이어짐)
            pj = K.cloth_mat("sd_pj0", "#5b7fc8", "#4e70b6")
            K.lathe("sd_gneck", [(9.0, -6), (9.5, 0), (9.0, 4)], m["skin"], 32)
            K.blob_box("sd_gtorso", (0, -6, -46), (104, 40, 84), pj, round_=15.0, wobble=0.5, levels=1)
            K.lathe("sd_gcollar", [(10.5, -6.5), (13.5, -4.5), (12.5, -2.5)], K.cloth_mat("sd_pj1", "#eef2fa", "#dfe6f2"), 32)
        _adopt(k, f)
    return b


def giant_hand(k):
    """거인 손 (로블록스풍 둥근 손 + 잠옷 소매 줄무늬). 크기 약 30스터드 굵기, 원점 = 손끝."""
    m = _m()

    def f():
        K.blob_box("sd_ghand", (0, 0, 19), (26, 22, 22), m["skin"], round_=8.0, wobble=0.4, levels=1)
        for i, x in enumerate((-9.0, -3.0, 3.0, 9.0)):          # 손가락 네 개 (살짝 굽힘)
            K.blob_box("sd_gfinger", (x, 1.0 + abs(x) * 0.1, 6.5 + abs(x) * 0.25), (5.6, 19, 12 - abs(x) * 0.3),
                       m["skin"], round_=2.6, wobble=0.15, levels=1, seed=i)
        K.blob_box("sd_gthumb", (15.0, 4.0, 15.0), (7, 9, 15), m["skin"], round_=3.2, wobble=0.2, levels=1)
        sl = K.cloth_mat("sd_pj0", "#5b7fc8", "#4e70b6")
        # 팔: 손목에서 어깨 쪽(뒤 위, 거인 몸이 있는 -y 쪽)으로 길게 뻗어 화면 밖까지 이어짐 (잘린 팔 X)
        arm = K.lathe("sd_gsleeve", [(16.5, 0), (17.5, 2), (18.5, 60), (20.0, 140), (21.5, 230), (22.0, 340)], sl, 48,
                      wobble=0.6)
        arm.location = (0, 0, 28)
        arm.rotation_euler = (math.radians(55), 0, 0)
        for i in range(6):                                   # 소매 주름 (밋밋한 원통 방지)
            fold = K.lathe("sd_gfold", [(17.6 + i * 0.5, 0), (18.6 + i * 0.5, 2.5), (17.6 + i * 0.5, 5)], sl, 48,
                           wobble=0.3)
            fold.rotation_euler = (math.radians(55), 0, 0)
            fold.location = (0, -math.sin(math.radians(55)) * (20 + i * 30), 28 + math.cos(math.radians(55)) * (20 + i * 30))
        K.lathe("sd_gcuff", [(17.2, 28), (18.2, 29), (18.2, 33), (17.2, 34)], K.cloth_mat("sd_pj1", "#eef2fa", "#dfe6f2"),
                48)
    _adopt(k, f)


def fingerprint(k):
    """유리에 찍힌 거대한 지문 (반투명 소용돌이 줄)."""
    m = _m()

    def f():
        M = K.Merge("sd_fprint")
        mat = S.emit_mat("sd_fpm", "#fff2dc", 0.5, alpha=0.35)
        for r in range(2, 26, 2):
            n = int(r * 5)
            for i in range(n):
                a = 2 * math.pi * i / n
                M.pebble((r * math.cos(a) * 0.8, 0, r * math.sin(a)), 0.45, mat, squash=0.4, seed=i)
        M.build(shadows=False)
    _adopt(k, f)


# ------------------------------------------------------------------ 집 안
def tie_pillar(k):
    """집 안 나무 기둥 + 가죽 끈 (가족이 몸을 묶는 기둥)."""
    m = _m()

    def f():
        K.lathe("sd_tpil", [(0.55, 0), (0.5, 0.3), (0.45, 7.5), (0.55, 8.0)], m["wood"], 16, wobble=0.04)
        for z in (2.2, 3.0):
            K.lathe("sd_tstrap", [(0.48, z), (0.56, z + 0.08), (0.56, z + 0.28), (0.48, z + 0.36)], m["wood_dark"], 16)
    _adopt(k, f)


def oven(k):
    """흙 화덕 (돔) + 불빛 + 빵 바구니."""
    m = _m()

    def f():
        K.lathe("sd_oven", [(2.2, 0), (2.2, 1.0), (2.0, 2.0), (1.6, 3.0), (0.8, 3.6), (0.0, 3.8)], m["adobe"][2], 32,
                wobble=0.08)
        K.blob_box("sd_ovenmouth", (0, 2.0, 1.4), (1.6, 0.6, 1.3), m["fire"], round_=0.5, wobble=0.0)
        K.light((0, 3.0, 1.5), "#ff9a4a", 220.0, radius=0.6)
        K.lathe("sd_breadb", [(0.7, 0), (1.0, 0.4), (1.05, 0.6), (0.95, 0.6), (0.0, 0.1)], m["rope"], 24,
                loc=(3.2, 1.0, 0), cap_top=False)
        M = K.Merge("sd_bread")
        for i, (x, y) in enumerate(((3.0, 0.8), (3.4, 1.2), (3.2, 1.1))):
            M.pebble((x, y, 0.55), 0.38, K.clay_mat("sd_breadm", "#c98a44"), squash=0.55, seed=i)
        M.build()
    _adopt(k, f)


# ------------------------------------------------------------------ 거인 아이 전신 (책상 너머에 앉은 모습)
# 캐릭터와 같은 블록 비율 (U=90): 몸통 2U x 1U x 2U, 팔 0.9U 굵기, 머리 둥근 상자 + 같은 얼굴 그림.
# 원점 = 몸통 가운데 바닥 높이(책상 윗면 z=0 과 같은 높이). 어깨 회전축 = (+-135, 0, 105).
# 움직이는 팔은 giant_arm 소품 (원점 = 어깨 회전축) 으로 따로 두고, 같은 어깨 자리에 놓아 늘 몸에 붙어 있게 한다.
GK_SHOULDER = (135.0, 0.0, 105.0)


def _gk_arm(m, sl, name, piv, pitch, yaw):
    """어깨 회전축 piv 에서 아래로 뻗은 블록 팔 (소매 + 손). pitch: 앞으로 든 각도, yaw: 안쪽으로 모은 각도."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    K.blob_box(name + "_sl", (0, 0, -35), (80, 80, 150), sl, round_=14.0, wobble=0.4, levels=1).parent = root
    K.blob_box(name + "_cuff", (0, 0, -112), (84, 84, 10), K.cloth_mat("sd_pj1", "#eef2fa", "#dfe6f2"),
               round_=4.0, wobble=0.2, levels=1).parent = root
    K.blob_box(name + "_hand", (0, 0, -160), (74, 74, 86), m["skin"], round_=18.0, wobble=0.3, levels=1).parent = root
    root.location = piv
    root.rotation_euler = (math.radians(pitch), 0, math.radians(yaw))
    return root


def giant_kid(face, left=(72.0, -25.0), right=None):
    """거인 아이 전신. left/right = (pitch, yaw) 이면 그 팔을 몸에 붙여 만든다 (None 이면 giant_arm 으로 따로)."""
    def b(k):
        m = _m()

        def f():
            pj = K.cloth_mat("sd_pj0", "#5b7fc8", "#4e70b6")
            pj2 = K.cloth_mat("sd_pj2", "#3f5f9e", "#37548c")
            K.blob_box("sd_gktorso", (0, 0, 30), (180, 90, 180), pj, round_=16.0, wobble=0.5, levels=1)
            for i in range(5):                                   # 잠옷 줄무늬
                K.blob_box("sd_gkstripe", (0, 45.5, -40 + i * 36), (176, 2, 8), K.cloth_mat("sd_pj1", "#eef2fa", "#dfe6f2"),
                           round_=0.8, wobble=0.1, levels=0)
            K.blob_box("sd_gkcollar", (0, 0, 123), (70, 60, 10), K.cloth_mat("sd_pj1", "#eef2fa", "#dfe6f2"),
                       round_=4.0, wobble=0.2, levels=1)
            # 다리 (의자에 앉아 책상 밑으로)
            for x in (-46, 46):
                K.blob_box("sd_gkthigh", (x, 80, -105), (86, 190, 86), pj2, round_=14.0, wobble=0.4, levels=1)
                K.blob_box("sd_gkshin", (x, 160, -240), (84, 84, 200), pj2, round_=14.0, wobble=0.4, levels=1)
            # 의자
            wood = K.wood_mat("sd_chairw", "#6a4428", "#7e5434", 0.08)
            K.blob_box("sd_gkseat", (0, 30, -160), (230, 220, 24), wood, round_=4.0, wobble=0.0, levels=0)
            K.blob_box("sd_gkback", (0, -60, -40), (220, 20, 200), wood, round_=4.0, wobble=0.0, levels=0)
            # 머리 (둥근 상자) + 얼굴 그림 + 머리카락
            K.blob_box("sd_gkhead", (0, 0, 180), (112, 104, 104), m["skin"], round_=30.0, wobble=0.8, levels=2)
            me = bpy.data.meshes.new("sd_gkfaceplane")
            s = 44.0
            me.from_pydata([(-s, 0, -s), (s, 0, -s), (s, 0, s), (-s, 0, s)], [], [(0, 1, 2, 3)])
            uv = me.uv_layers.new()
            for li, (u, v) in enumerate(((1, 0), (0, 0), (0, 1), (1, 1))):
                uv.data[li].uv = (u, v)
            fm = _face_mat(face)
            try:
                fm.surface_render_method = "BLENDED"
            except Exception:
                pass
            me.materials.append(fm)
            fp = bpy.data.objects.new("sd_gkface", me)
            bpy.context.scene.collection.objects.link(fp)
            fp.location = (0, 52.6, 176)
            hm = K.cloth_mat("sd_ghairm", "#5a3a22", "#4a2e1a")
            K.blob_box("sd_gkhair", (0, -6, 228), (120, 112, 26), hm, round_=12.0, wobble=2.5, levels=2)
            K.blob_box("sd_gkhairb", (0, -46, 190), (118, 24, 80), hm, round_=10.0, wobble=2.0, levels=1)
            for i, x in enumerate((-30, -6, 20)):                 # 앞머리 몇 가닥 (얼굴 그림 위쪽만)
                K.blob_box("sd_gkbang", (x, 46, 222), (30, 18, 22), hm, yaw=10 - i * 10, round_=8.0, wobble=1.5,
                           levels=1, seed=i)
            K.light((0, 130, 200), "#ffd8b0", 1.6e5, radius=30.0)   # 얼굴을 비추는 은은한 스탠드 반사광
            sx, sy, sz = GK_SHOULDER
            if left:
                _gk_arm(m, pj, "sd_gkarmL", (-sx, sy, sz), left[0], left[1])
            if right:
                _gk_arm(m, pj, "sd_gkarmR", (sx, sy, sz), right[0], right[1])
        _adopt(k, f)
    return b


def giant_arm(k):
    """거인 아이 오른팔만 (원점 = 어깨 회전축). path 의 pitch/yaw 로 어깨에서 돌려 손을 뻗는다."""
    m = _m()

    def f():
        a = _gk_arm(m, K.cloth_mat("sd_pj0", "#5b7fc8", "#4e70b6"), "sd_gkarmR", (0, 0, 0), 0, 0)
        a.rotation_euler = (0, 0, 0)
    _adopt(k, f)


BUILDERS = {
    "pillar_rich": pillar_rich, "pillar_poor": pillar_poor, "bell_post": bell_post, "gold_basket": gold_basket,
    "gold_pile": gold_pile, "gold_pot": gold_pot, "vault_door": vault_door, "coin_rain": coin_rain,
    "sand_mound": sand_mound, "glass_carving": glass_carving, "lantern_word": lantern_word, "giant_hand": giant_hand,
    "fingerprint": fingerprint, "tie_pillar": tie_pillar, "oven": oven,
    "gauge_30": sand_gauge(0.85), "gauge_3": sand_gauge(0.1),
    "giant_head": giant_head("happy"), "giant_head_wow": giant_head("shock"),
    "giant_kid": giant_kid("happy"), "giant_kid_wow": giant_kid("shock", right=(72.0, 25.0)),
    "giant_kid_both": giant_kid("happy", right=(72.0, 25.0)), "giant_arm": giant_arm,
}
SIZES = {
    "pillar_rich": dict(size=(2.4, 2.4, 7.0)), "pillar_poor": dict(size=(1.0, 1.0, 5.8)),
    "bell_post": dict(size=(4.2, 1.0, 7.4)), "gold_basket": dict(size=(3.1, 3.1, 1.6)),
    "gold_pile": dict(size=(15.0, 7.0, 3.0)), "gold_pot": dict(size=(1.6, 1.6, 1.7)),
    "vault_door": dict(size=(1.8, 12.0, 8.0)), "coin_rain": dict(size=(3.2, 3.2, 6.0)),
    "sand_mound": dict(size=(9.0, 9.0, 2.8)), "glass_carving": dict(size=(12.0, 0.4, 8.0)),
    "lantern_word": dict(size=(80.0, 32.0, 1.2)), "giant_hand": dict(size=(30.0, 28.0, 66.0)),
    "fingerprint": dict(size=(42.0, 1.0, 50.0)), "tie_pillar": dict(size=(1.2, 1.2, 8.0)),
    "oven": dict(size=(4.4, 4.4, 3.8)), "gauge_30": dict(size=(5.2, 5.2, 11.2)), "gauge_3": dict(size=(5.2, 5.2, 11.2)),
    "giant_head": dict(size=(60.0, 56.0, 64.0)), "giant_head_wow": dict(size=(60.0, 56.0, 64.0)),
    "giant_kid": dict(size=(360.0, 120.0, 250.0)), "giant_kid_wow": dict(size=(360.0, 120.0, 250.0)),
    "giant_kid_both": dict(size=(360.0, 120.0, 250.0)), "giant_arm": dict(size=(84.0, 84.0, 200.0)),
}
