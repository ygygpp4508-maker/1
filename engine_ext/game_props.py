# -*- coding: utf-8 -*-
"""15편 "NPC가 플레이어를 키우는 게임" 소품 (전부 직접 모델링, 2026-12, 상업용 OK).

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (gm_install.py 가 space_props 와 같은 방식으로 설치).
바닥 z = 0, 앞 = +y (카메라 쪽), 1 스터드 = 캐릭터 키의 약 1/5. 글씨는 Black Han Sans (OFL, 상업용 OK).
어떤 기존 게임의 로고·아이템·캐릭터와도 닮지 않은 창작 판타지 게임 세계 소품이다.

반짝임(z-fighting) 방지 규칙: 같은 방향을 보는 면은 서로 0.04 이상 떨어뜨린다. 판 위 글씨·장식은 판 앞면에서
0.06 이상 띄우고, 감싸는 띠·고리는 0.04 이상 크게, 위에 얹는 판은 가장자리를 0.05 이상 안쪽으로 넣는다.
반투명 재질은 쓰지 않는다 (노이즈 반짝임 방지). 바닥에 깔리는 효과(그림자 얼룩·파동·먼지 고리)는 만들지 않는다.

손 소품 (+y = 몸에서 멀어지는 방향, 손잡이가 원점 근처):
- sword_legend: 전설 칼 (은빛 날, 푸른 빛 가장자리·가운데 홈, 날개 모양 가드, 푸른 보석)
- sword_fire: 카이의 불꽃 검 (검붉은 날, 주황 가장자리, 날을 따라 솟는 불꽃 혀)
- hammer: 베라의 대장장이 망치, coin: 금화 (세워진 모양), quest_scroll: 퀘스트 두루마리
놓는 소품:
- slime (통통한 초록 젤리, 눈), coin_pile (금화 더미), anvil (모루, 높이 1.0), torch, crystal, banner
- wish_chest (닫힘) / wish_chest_open (열림, 빛줄기), spawn_beam (시작 지점 빛기둥, 반지름 2)
- npc_marker (머리 위 노란 느낌표), name_tag_haru ("Lv.1 하루"), price_tag ("1코인"), glitch_shards (디지털 조각)
- leaderboard_kai / leaderboard_haru: 서버 순위표 20x10, 화면 중심 높이 9 (z 4..14), 뒷면 y = 0.12
- notice_delete: 시스템 공지 창 (삭제 목록 맨 위 "상인 로코"), choice_panel: 소원 선택 창
"""
import math
import random

# ------------------------------------------------------------------ 색
SILVER = "#d9e2ec"
SILVER2 = "#aab6c4"
BLUE_GLOW = "#4fd2ff"
NAVY = "#1d2b5a"
GOLD = "#f2c04a"
GOLD2 = "#c8922a"
GOLD_DK = "#8a5a14"
WOOD = "#8a5a32"
WOOD_DK = "#5a3a20"
IRON = "#3b3f47"
IRON2 = "#5b616c"
LEATHER = "#6a3f24"
FIRE = "#ff5a14"
FIRE2 = "#ffc23a"
EMBER = "#ff2e1a"
BLADE_DK = "#2e2427"
RUBY = "#e0213a"
SLIME = "#5fd85a"
SLIME_DK = "#2f8a36"
PANEL = "#141a33"
PANEL2 = "#1f2850"
WHITE = "#f4f6fb"
INK = "#14110e"
PAPER = "#efdcb0"
PAPER_DK = "#c9a874"
MAGENTA = "#ff3fd0"
CYAN = "#3ff0ff"
RED = "#ff3a4a"
RED_DK = "#5a0f1c"
YELLOW = "#ffd640"
LIME = "#7dff6a"
HONEY = "#c9a060"
WINE = "#8a1f3a"
PURPLE = "#7a4dff"


# ------------------------------------------------------------------ 도우미
def _add_mats(ob, extra):
    import proplib
    for e in extra:
        col, rough, em = (e if isinstance(e, tuple) else (e, 0.6, 0.0))
        ob.data.materials.append(proplib._m(col, rough, em))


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
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    ob = k._ob(bm, color, (0, 0, 0), (0, 0, 0), rough, emit, 0.0, smooth)
    _add_mats(ob, extra)
    return ob


def _seg(k, p0, p1, r0, r1, color, rough=0.5, emit=0.0, sides=12):
    """p0 -> p1 원기둥 (끝 반지름 r0, r1)."""
    from mathutils import Vector
    a, b = Vector(p0), Vector(p1)
    d = b - a
    q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    return k.cyl(r0, d.length, tuple((a + b) / 2), color, rot=tuple(math.degrees(v) for v in q), r2=r1, sides=sides,
                 rough=rough, emit=emit, bevel=0.0)


def _tube(k, pts, radii, color, sides=12, rough=0.5, emit=0.0, flat=1.0, up=(0, 0, 1)):
    """곡선을 따라가는 매끈한 관 (끝은 막음). flat: up 방향 지름 배율."""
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
    for end in (0, n - 1):
        c = len(verts)
        verts.append(tuple(P[end]))
        r = rings[end]
        for s in range(sides):
            faces.append((r[s], r[(s + 1) % sides], c))
    return _mesh(k, verts, faces, color, rough, emit)


def _prism(k, pts2, thick, color, plane="xz", off=0.0, rough=0.5, emit=0.0):
    """2D 다각형을 thick 두께로 세운 판. plane xz: 정면 판 (y = off 가 가운데), xy: 수평 (z = off), yz: 옆 판."""
    import bmesh
    n = len(pts2)

    def P(a, b, w):
        return {"xy": (a, b, off + w), "yz": (off + w, a, b), "xz": (a, off + w, b)}[plane]
    verts = [P(a, b, -thick / 2) for a, b in pts2] + [P(a, b, thick / 2) for a, b in pts2]
    faces = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    ob = _mesh(k, verts, faces, color, rough, emit, smooth=False)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def _lathe(k, prof, color, center=(0, 0, 0), sides=32, rough=0.5, emit=0.0, scale=(1, 1, 1)):
    """(r, z) 단면을 z 축으로 돌린 회전체. prof 의 첫·끝 r 이 0 이면 뾰족하게 닫힘."""
    verts, faces, rings = [], [], []
    cx, cy, cz = center
    for (r, z) in prof:
        ring = []
        if r < 1e-6:
            ring = [len(verts)] * sides
            verts.append((cx, cy, cz + z * scale[2]))
        else:
            for s in range(sides):
                a = 2 * math.pi * s / sides
                ring.append(len(verts))
                verts.append((cx + r * math.cos(a) * scale[0], cy + r * math.sin(a) * scale[1], cz + z * scale[2]))
        rings.append(ring)
    for i in range(len(rings) - 1):
        A, B = rings[i], rings[i + 1]
        for s in range(sides):
            q = [A[s], A[(s + 1) % sides], B[(s + 1) % sides], B[s]]
            u = []
            for v in q:
                if v not in u:
                    u.append(v)
            if len(u) >= 3:
                faces.append(tuple(u))
    for ring, rev in ((rings[0], True), (rings[-1], False)):
        if len(set(ring)) > 1:
            faces.append(tuple(ring[::-1] if rev else ring))
    return _mesh(k, verts, faces, color, rough, emit)


def _text(k, body, loc, size, color, emit=4.0, yaw=0.0, extrude=0.03, align="CENTER"):
    """한글 글씨 (Black Han Sans, OFL). 기본은 +y 쪽을 바라봄. 두께 extrude*2 (가운데 = loc)."""
    import cyber_kit as C
    ob = C.text(body, loc, size, color, emit=emit, yaw=yaw, extrude=extrude, align=align)
    ob.parent = k.root
    return ob


def _group(k, fn, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """fn(k) 이 만드는 부품을 빈 물체 아래에 묶어 옮기고 돌린다 (열린 뚜껑, 세운 칼 등)."""
    import bpy
    piv = bpy.data.objects.new(k.name + "_grp", None)
    bpy.context.scene.collection.objects.link(piv)
    piv.parent = k.root
    piv.location = loc
    piv.rotation_euler = tuple(math.radians(a) for a in rot)
    piv.scale = (scale, scale, scale)
    before = set(o.name for o in bpy.data.objects)
    fn(k)
    for o in bpy.data.objects:
        if o.name not in before and o.parent == k.root:
            o.parent = piv
    return piv


def _star_pts(cx, cz, R, r, n=5, rot=90.0):
    pts = []
    for i in range(2 * n):
        a = math.radians(rot + 180.0 * i / n)
        rr = R if i % 2 == 0 else r
        pts.append((cx + rr * math.cos(a), cz + rr * math.sin(a)))
    return pts


def _round_rect(w, h, r, n=5, cx=0.0, cz=0.0):
    pts = []
    for (sx, sz, a0) in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        ox, oz = cx + sx * (w / 2 - r), cz + sz * (h / 2 - r)
        for i in range(n + 1):
            a = math.radians(a0 + 90.0 * i / n)
            pts.append((ox + r * math.cos(a), oz + r * math.sin(a)))
    return pts


def _plate(k, w, h, thick, color, cx=0.0, y=0.0, cz=0.0, r=0.3, rough=0.5, emit=0.0):
    """모서리가 둥근 정면 판 (y 가 가운데, 앞면 = y + thick/2)."""
    return _prism(k, _round_rect(w, h, min(r, w / 2 - 0.01, h / 2 - 0.01), 5, cx, cz), thick, color, "xz", y, rough,
                  emit)


# ------------------------------------------------------------------ 칼 날
def _blade(k, y0, L, w, th, color, tip=0.55, taper=0.82, rough=0.18, emit=0.0):
    """마름모 단면 칼날: y0 에서 시작해 +y 로 L, 끝 tip 길이는 뾰족. 너비 w -> w*taper."""
    verts, faces = [], []
    n = 8
    rings = []
    for i in range(n + 1):
        t = i / n
        y = y0 + (L - tip) * t
        ww = w * (1 - (1 - taper) * t) / 2
        rings.append([len(verts) + j for j in range(4)])
        verts += [(ww, y, 0), (0, y, th / 2), (-ww, y, 0), (0, y, -th / 2)]
    tipv = len(verts)
    verts.append((0, y0 + L, 0))
    for i in range(n):
        A, B = rings[i], rings[i + 1]
        for j in range(4):
            faces.append((A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j]))
    last = rings[-1]
    for j in range(4):
        faces.append((last[j], last[(j + 1) % 4], tipv))
    faces.append(tuple(rings[0][::-1]))
    ob = _mesh(k, verts, faces, color, rough, emit, smooth=False)
    return ob


def _blade_edge(y0, L, w, tip, taper, side, frac=0.92):
    """칼날 가장자리 점들 (side = +1/-1), 끝 쪽 frac 까지."""
    pts = []
    for i in range(9):
        t = i / 8 * frac
        y = y0 + (L - tip) * t
        pts.append((side * w * (1 - (1 - taper) * t) / 2, y, 0))
    return pts


def sword_legend(k):
    """전설 칼 (상점 1코인): 은빛 마름모 날 + 푸른 빛 가장자리·가운데 홈, 날개 가드, 푸른 보석, 남색 손잡이."""
    y0, L, w, th, tip, tp = 0.18, 3.3, 0.46, 0.12, 0.6, 0.8
    _blade(k, y0, L, w, th, SILVER, tip, tp, rough=0.16)
    for sd in (-1, 1):                                                  # 가장자리 빛 (날 모서리를 감싸는 가는 관)
        _tube(k, _blade_edge(y0 + 0.1, L - 0.1, w, tip, tp, sd, 0.95), 0.028, BLUE_GLOW, sides=8, emit=7.0)
    for sz in (-1, 1):                                                  # 가운데 홈 빛 (양면 등줄기)
        _tube(k, [(0, y0 + 0.25 + i * 0.3, sz * th / 2) for i in range(9)], 0.03, BLUE_GLOW, sides=8, emit=8.0)
    # 날개 모양 가드 (끝이 앞으로 휨) + 가운데 보석
    _tube(k, [(-0.86, 0.5, 0), (-0.6, 0.2, 0), (-0.3, 0.1, 0), (0, 0.08, 0), (0.3, 0.1, 0), (0.6, 0.2, 0),
              (0.86, 0.5, 0)], [0.04, 0.09, 0.12, 0.13, 0.12, 0.09, 0.04], SILVER2, sides=14, rough=0.25)
    for sx in (-1, 1):
        k.sphere(0.07, (sx * 0.88, 0.53, 0), BLUE_GLOW, emit=6.0)
    k.sphere(0.2, (0, 0.06, 0), "#1f8bff", scale=(1.0, 1.0, 1.0), rough=0.1, emit=2.5)
    # 손잡이 + 감은 띠 + 폼멜
    k.cyl(0.11, 0.86, (0, -0.4, 0), NAVY, rot=(90, 0, 0), sides=16, rough=0.7)
    for i in range(5):
        k.torus(0.112, 0.035, (0, -0.72 + i * 0.16, 0), SILVER2, rot=(90, 0, 0), seg=18, ring=6)
    k.cyl(0.16, 0.12, (0, -0.86, 0), SILVER2, rot=(90, 0, 0), sides=16)
    k.sphere(0.15, (0, -1.0, 0), BLUE_GLOW, scale=(1, 1.2, 1), emit=5.0)


def _flame_tongue(k, base, out, length, r, col, emit, curl=(0, 1, 0)):
    """칼날에서 솟는 물방울 모양 불꽃 혀: base 에서 out 방향으로 나가다 curl 쪽으로 휨."""
    pts, rad = [], []
    prof = [0.55, 0.9, 1.0, 0.85, 0.6, 0.32, 0.08]
    for i, p in enumerate(prof):
        u = i / (len(prof) - 1)
        d = [out[j] * (1 - u * 0.55) + curl[j] * u * 0.9 for j in range(3)]
        pts.append(tuple(base[j] + d[j] * length * u for j in range(3)))
        rad.append(r * p)
    _tube(k, pts, rad, col, sides=12, emit=emit)


def sword_fire(k):
    """카이의 불꽃 검: 검붉은 마름모 날, 주황 빛 가장자리, 날 양옆으로 솟는 불꽃 혀, 뿔 가드, 루비."""
    y0, L, w, th, tip, tp = 0.18, 3.4, 0.5, 0.13, 0.62, 0.78
    _blade(k, y0, L, w, th, BLADE_DK, tip, tp, rough=0.3)
    for sd in (-1, 1):
        _tube(k, _blade_edge(y0 + 0.1, L - 0.1, w, tip, tp, sd, 0.95), 0.032, FIRE, sides=8, emit=7.0)
    for sz in (-1, 1):
        _tube(k, [(0, y0 + 0.25 + i * 0.3, sz * th / 2) for i in range(9)], 0.03, FIRE2, sides=8, emit=9.0)
    # 불꽃 혀 (서로 겹치지 않게 간격 0.55, 크기 번갈아)
    for i, yy in enumerate((0.7, 1.25, 1.8, 2.35, 2.85)):
        t = (yy - y0) / (L - tip)
        ex = w * (1 - (1 - tp) * t) / 2
        for sd in (-1, 1):
            big = (i + (sd > 0)) % 2 == 0
            col, em = (FIRE, 5.0) if big else (FIRE2, 7.0)
            _flame_tongue(k, (sd * (ex + 0.02), yy, 0), (sd, 0.15, 0), 0.62 if big else 0.42,
                          0.15 if big else 0.11, col, em)
    # 뿔 모양 가드 + 루비
    _tube(k, [(-0.8, 0.42, 0), (-0.55, 0.12, 0), (-0.25, 0.06, 0), (0, 0.06, 0), (0.25, 0.06, 0), (0.55, 0.12, 0),
              (0.8, 0.42, 0)], [0.03, 0.1, 0.13, 0.14, 0.13, 0.1, 0.03], "#1c1416", sides=14, rough=0.35)
    k.sphere(0.2, (0, 0.04, 0), RUBY, rough=0.1, emit=2.5)
    k.cyl(0.115, 0.86, (0, -0.4, 0), "#3a0d14", rot=(90, 0, 0), sides=16, rough=0.7)
    for i in range(5):
        k.torus(0.117, 0.035, (0, -0.72 + i * 0.16, 0), "#1c1416", rot=(90, 0, 0), seg=18, ring=6)
    k.cyl(0.16, 0.12, (0, -0.86, 0), "#1c1416", rot=(90, 0, 0), sides=16)
    k.sphere(0.15, (0, -1.0, 0), EMBER, scale=(1, 1.2, 1), emit=5.0)


def hammer(k):
    """베라의 대장장이 망치: 나무 자루 (+y 로 1.9), 끝에 쇠 머리 (x 방향), 가죽 손잡이."""
    k.cyl(0.1, 1.9, (0, 0.35, 0), WOOD, rot=(90, 0, 0), sides=14, rough=0.75)
    k.cyl(0.14, 0.7, (0, -0.25, 0), LEATHER, rot=(90, 0, 0), sides=14, rough=0.8)
    for y in (-0.62, 0.12):
        k.cyl(0.18, 0.08, (0, y, 0), IRON2, rot=(90, 0, 0), sides=14)
    # 머리: 가운데 몸통 + 양쪽 때리는 면 (원기둥, 몸통보다 0.06 큼)
    k.box((0.7, 0.44, 0.44), (0, 1.38, 0), IRON, rough=0.35, bevel=0.05)
    for sx in (-1, 1):
        k.cyl(0.28, 0.18, (sx * 0.42, 1.38, 0), IRON2, rot=(0, 90, 0), sides=20, rough=0.3)
    k.box((0.5, 0.5, 0.12), (0, 1.38, 0), GOLD2, rough=0.4, bevel=0.02)       # 머리 가운데 띠 (0.06 크게)


def coin(k):
    """금화 하나 (세워진 모양, 지름 1.0, 앞 +y): 테두리 + 가운데 별 무늬 (면에서 0.05 돋음)."""
    k.cyl(0.5, 0.14, (0, 0, 0.5), GOLD, rot=(90, 0, 0), sides=32, rough=0.28)
    for sy in (-1, 1):
        k.torus(0.44, 0.035, (0, sy * 0.07, 0.5), GOLD2, rot=(90, 0, 0), seg=32, ring=8, rough=0.3)
        _prism(k, _star_pts(0, 0.5, 0.27, 0.12), 0.06, GOLD2, "xz", sy * 0.1, rough=0.3)


# ------------------------------------------------------------------ 슬라임
def slime(k, color=SLIME, dark=SLIME_DK):
    """통통한 초록 젤리 슬라임 (폭 2.4, 높이 2.2): 물방울 몸, 큰 눈 둘 (흰자·눈동자·빛), 작은 입."""
    prof = [(0.0, 0.03), (0.85, 0.03), (1.12, 0.12), (1.22, 0.36), (1.2, 0.7), (1.08, 1.05), (0.86, 1.4),
            (0.58, 1.72), (0.3, 1.98), (0.1, 2.16), (0.0, 2.22)]
    _lathe(k, prof, color, sides=36, rough=0.14)
    _tube(k, [(0.0, 0.0, 2.1), (0.08, 0.0, 2.3), (0.22, 0.0, 2.32), (0.28, 0.0, 2.2)], [0.08, 0.07, 0.05, 0.03],
          color, sides=10, rough=0.14)                                    # 꼭대기 말린 꼬리
    for sx in (-1, 1):                                                    # 눈: 몸 앞면에 반쯤 박힘
        ex, ez = sx * 0.42, 1.05
        k.sphere(0.27, (ex, 1.0, ez), WHITE, scale=(0.85, 0.55, 1.1), rough=0.2)
        k.sphere(0.15, (ex + sx * -0.02, 1.13, ez - 0.03), INK, scale=(0.9, 0.5, 1.1), rough=0.15)
        k.sphere(0.05, (ex + sx * -0.06, 1.2, ez + 0.06), WHITE, emit=3.0)
    _tube(k, [(-0.18, 1.12, 0.62), (-0.06, 1.15, 0.55), (0.06, 1.15, 0.55), (0.18, 1.12, 0.62)], 0.035, dark,
          sides=8)
    for sx in (-1, 1):                                                    # 볼 홍조 (몸에서 비스듬히 박힘)
        k.sphere(0.13, (sx * 0.78, 0.86, 0.68), "#ff8fa0", scale=(1.0, 0.35, 0.6), rough=0.6)


# ------------------------------------------------------------------ 코인 더미
def coin_pile(k):
    """금화 더미 (폭 3.4, 높이 1.4): 금빛 언덕에 비스듬히 박힌 동전들 + 앞쪽 동전 탑 셋 + 보석 몇 개."""
    from mathutils import Vector, noise
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0)
    for v in bm.verts:
        d = v.co.copy()
        h = 1.0 + 0.08 * noise.noise(d * 2.2 + Vector((3.1, 1.7, 0.4)))
        v.co = Vector((d.x * 1.55 * h, d.y * 1.25 * h, max(d.z, -0.05) * 0.95 * h))
    k._ob(bm, GOLD2, (0, 0, 0.0), (0, 0, 0), 0.35, 0.0, 0.0, True)
    rnd = random.Random(15)
    placed = []
    tries = 0
    while len(placed) < 26 and tries < 2000:                              # 언덕 위 동전: 서로 0.62 이상
        tries += 1
        a = rnd.uniform(0, 2 * math.pi)
        e = rnd.uniform(0.15, 1.35)
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        p = Vector((d.x * 1.55, d.y * 1.25, d.z * 0.95))
        if p.z < 0.08 or any((p - q).length < 0.62 for q in placed):
            continue
        placed.append(p)
        nrm = Vector((d.x / 1.55, d.y / 1.25, d.z / 0.95)).normalized()
        tilt = Vector((rnd.uniform(-.35, .35), rnd.uniform(-.35, .35), 0))
        ax = (nrm + tilt).normalized()
        q = Vector((0, 0, 1)).rotation_difference(ax).to_euler()
        k.cyl(0.3, 0.08, tuple(p + nrm * 0.0), GOLD, rot=tuple(math.degrees(v) for v in q), sides=24, rough=0.25)
    for (x, y, n) in ((-1.5, 1.35, 5), (1.45, 1.2, 4), (0.4, 1.7, 2)):   # 앞쪽 동전 탑 (0.01 틈 = 홈)
        for i in range(n):
            k.cyl(0.3, 0.1, (x + rnd.uniform(-0.02, 0.02), y + rnd.uniform(-0.02, 0.02), 0.05 + i * 0.11), GOLD,
                  sides=24, rough=0.25)
    for (p, c) in (((-0.6, 0.9, 0.95), "#3fd0ff"), ((0.8, 0.75, 0.9), RUBY), ((0.1, -0.3, 1.0), "#5fff8a")):
        k.sphere(0.17, p, c, scale=(1, 1, 0.8), rough=0.08, emit=1.5)


# ------------------------------------------------------------------ 모루
def anvil(k):
    """대장간 모루 (윗면 높이 2.0 = 세트 약속): 나무 그루터기 받침 (높이 1.0, 쇠 띠) 위에 쇠 모루 (높이 1.0)."""
    k.cyl(0.85, 1.0, (0, 0, 0.5), "#7a5634", sides=28, rough=0.85, bevel=0.04)
    k.cyl(0.8, 0.05, (0, 0, 0.99), "#b08a5a", sides=28, rough=0.8)                # 나이테 윗면 (0.015 위)
    for z in (0.22, 0.8):
        k.cyl(0.89, 0.12, (0, 0, z), IRON2, sides=28, rough=0.4)
    _group(k, _anvil_top, (0, 0, 1.0))


def _anvil_top(k):
    """쇠 모루 (길이 2.4, 폭 0.9, 높이 0.97): 옆 실루엣 판 + 뿔 + 받침, 윗면 닳은 쇠 판."""
    sil = [(-1.0, 0.72), (-0.55, 0.62), (-0.32, 0.45), (-0.32, 0.3), (0.32, 0.3), (0.32, 0.45), (0.55, 0.62),
           (0.85, 0.68), (0.85, 0.95), (-1.0, 0.95)]
    _prism(k, sil, 0.9, IRON, "xz", 0.0, rough=0.4)
    _tube(k, [(0.84, 0, 0.82), (1.05, 0, 0.84), (1.25, 0, 0.87), (1.42, 0, 0.9)], [0.2, 0.15, 0.09, 0.02], IRON,
          sides=16, rough=0.4)                                             # 뿔 (앞 +x)
    k.box((1.1, 0.75, 0.3), (0, 0, 0.15), IRON2, rough=0.5, bevel=0.06)    # 받침
    k.box((1.3, 1.0, 0.1), (0, 0, 0.05), IRON, rough=0.55, bevel=0.03)
    k.box((1.6, 0.78, 0.05), (-0.1, 0, 0.975), "#8d96a3", rough=0.25, bevel=0.0)   # 윗면 쇠 판 (가장자리 0.06 안)
    k.box((0.14, 0.14, 0.08), (-0.7, 0, 0.96), INK, bevel=0.0)             # 네모 구멍


# ------------------------------------------------------------------ 두루마리
def quest_scroll(k):
    """퀘스트 두루마리 (폭 1.2, 높이 1.5, 앞 +y): 펼친 양피지 + 위아래 나무 막대 + 글씨 + 빨간 봉랍."""
    _plate(k, 1.0, 1.2, 0.03, PAPER, 0, 0.0, 0.75, r=0.04, rough=0.85)
    for z in (0.12, 1.38):
        k.cyl(0.07, 1.2, (0, 0, z), WOOD, rot=(0, 90, 0), sides=12, rough=0.7)
        for sx in (-1, 1):
            k.sphere(0.1, (sx * 0.64, 0, z), WOOD_DK)
    _text(k, "퀘스트", (0, 0.07, 1.13), 0.24, "#5a2e10", emit=0.0, extrude=0.015)
    for i, w in enumerate((0.7, 0.6, 0.66)):                               # 글줄 (판 앞 0.05)
        k.box((w, 0.02, 0.045), (0, 0.06, 0.9 - i * 0.13), PAPER_DK, bevel=0.0)
    k.cyl(0.13, 0.05, (0.25, 0.07, 0.38), "#b0141e", rot=(90, 0, 0), sides=20, rough=0.4)
    _prism(k, _star_pts(0.25, 0.38, 0.07, 0.03), 0.03, "#ff5a5a", "xz", 0.105)


# ------------------------------------------------------------------ 순위표
def _leaderboard(k, rows, accent):
    """서버 순위표 20x10 (z 4..14, 가운데 9). 판 뒷면 y 0.12, 판 앞 y 0.42, 줄 띠 앞 0.5, 글씨 0.6."""
    zc = 9.0
    _plate(k, 20.0, 10.0, 0.3, PANEL, 0, 0.27, zc, r=0.5, rough=0.5)
    # 금 테 (판보다 앞으로 0.25 더 나옴, 판 가장자리를 감쌈)
    pts_o, pts_i = _round_rect(20.6, 10.6, 0.75, 6, 0, zc), _round_rect(19.4, 9.4, 0.25, 6, 0, zc)
    for i in range(len(pts_o)):
        a, b = pts_o[i], pts_o[(i + 1) % len(pts_o)]
        c, d = pts_i[(i + 1) % len(pts_i)], pts_i[i]
        _prism(k, [a, b, c, d], 0.5, GOLD, "xz", 0.42, rough=0.3)
    # 머리 띠 + 제목 + 왕관
    _plate(k, 9.0, 1.5, 0.3, accent, 0, 0.55, 14.25, r=0.5, rough=0.4)
    _text(k, "서버 순위", (0, 0.77, 14.2), 0.95, WHITE, emit=3.0)
    crown = [(-0.6, 0), (0.6, 0), (0.75, 0.75), (0.35, 0.35), (0, 0.85), (-0.35, 0.35), (-0.75, 0.75)]
    _prism(k, [(x, 15.05 + z) for x, z in crown], 0.25, GOLD, "xz", 0.55, rough=0.3, emit=0.6)
    for i, (rank, name, lv, col) in enumerate(rows):
        big = i == 0
        z = 12.2 - i * 1.65 - (0.0 if big else 0.4)
        h = 1.8 if big else 1.3
        _plate(k, 18.2, h, 0.06, col if big else PANEL2, 0, 0.47, z, r=0.25, emit=0.5 if big else 0.0)
        s = 1.0 if big else 0.72
        tc = WHITE if big else "#d6dcf5"
        _text(k, rank, (7.6, 0.6, z), s, GOLD if big else "#9fb0e8", emit=4.0)
        _text(k, name, (1.6, 0.6, z), s, tc, emit=4.0)
        _text(k, lv, (-6.0, 0.6, z), s * 0.9, LIME if big else "#9fe8a8", emit=4.0)
        if big:
            _prism(k, [(x * 0.55 + 5.5, z + 0.25 + zz * 0.55) for x, zz in crown], 0.08, GOLD, "xz", 0.62,
                   emit=1.5)


def leaderboard_kai(k):
    """서버 순위표 (한 달 뒤): 1위 카이, 2위 하루."""
    _leaderboard(k, [("1위", "카이", "Lv.99", WINE), ("2위", "하루", "Lv.87", None), ("3위", "별빛기사", "Lv.80", None),
                     ("4위", "구름토끼", "Lv.76", None), ("5위", "모래곰", "Lv.71", None)], WINE)


def leaderboard_haru(k):
    """서버 순위표 (결승 뒤): 1위 하루, 2위 카이."""
    _leaderboard(k, [("1위", "하루", "Lv.99", "#9a6a1a"), ("2위", "카이", "Lv.98", None),
                     ("3위", "별빛기사", "Lv.80", None), ("4위", "구름토끼", "Lv.76", None),
                     ("5위", "모래곰", "Lv.71", None)], "#9a6a1a")


# ------------------------------------------------------------------ 시스템 창
def _window(k, w, h, head_col, title, accent, z0=0.0):
    """떠 있는 시스템 창: 판 (앞면 y 0.1) + 머리 띠 (앞 0.2) + 테두리 빛 관 + 제목 글씨 (y 0.28)."""
    zc = z0 + h / 2
    _plate(k, w, h, 0.2, PANEL, 0, 0.0, zc, r=0.35)
    _plate(k, w - 0.3, 1.0, 0.1, head_col, 0, 0.15, z0 + h - 0.65, r=0.25, emit=0.8)
    pts = _round_rect(w + 0.08, h + 0.08, 0.38, 5, 0, zc)
    _tube(k, [(x, 0.0, z) for x, z in pts + pts[:1]], 0.07, accent, sides=8, emit=5.0)
    _text(k, title, (0, 0.27, z0 + h - 0.65), 0.55, WHITE, emit=4.0)
    return zc


def notice_delete(k):
    """시스템 공지 창 (폭 9, 높이 7.2): "공지: 업데이트에서 오래된 NPC 삭제" + 삭제 목록 (맨 위 "상인 로코", 빨강)."""
    w, h = 9.0, 7.2
    _window(k, w, h, "#b0182c", "시스템 공지", RED)
    _prism(k, [(-3.95, 6.25), (-3.25, 6.25), (-3.6, 6.85)], 0.06, YELLOW, "xz", 0.26, emit=4.0)   # 경고 삼각형
    k.box((0.07, 0.04, 0.22), (-3.6, 0.31, 6.5), INK, bevel=0.0)
    k.box((0.07, 0.04, 0.07), (-3.6, 0.31, 6.33), INK, bevel=0.0)
    _text(k, "공지: 업데이트에서", (0, 0.18, 5.55), 0.5, WHITE, emit=3.5)
    _text(k, "오래된 NPC 삭제", (0, 0.18, 4.9), 0.5, "#ff8a96", emit=4.0)
    _text(k, "삭제 목록", (2.9, 0.18, 4.15), 0.32, "#9fb0e8", emit=3.0)
    rows = (("1. 상인 로코", True), ("2. 경비 NPC", False), ("3. 빵집 NPC", False), ("4. 주민 NPC", False))
    for i, (s, top) in enumerate(rows):
        z = 3.5 - i * 0.78
        _plate(k, 7.8, 0.66, 0.06, RED_DK if top else PANEL2, 0, 0.13, z, r=0.15, emit=0.6 if top else 0.0)
        _text(k, s, (2.6, 0.22, z), 0.42 if top else 0.36, "#ff4a5a" if top else "#c0c8e6",
              emit=5.0 if top else 2.5, align="LEFT", yaw=0.0).location.x = 3.5
        if top:
            _text(k, "삭제 예정", (-2.6, 0.22, z), 0.32, RED, emit=5.0)
    _text(k, "업데이트까지 D-1", (0, 0.18, 0.4), 0.3, "#9fb0e8", emit=2.5)


def choice_panel(k):
    """소원 선택 창 (폭 8, 높이 7): 전설 무기 / 코인 100억 개 / 맨 아래 작은 글씨 "이 NPC를 지워지지 않게"."""
    w, h = 8.0, 7.0
    _window(k, w, h, "#6a4a10", "소원을 고르세요", GOLD)
    for i, (label, icon) in enumerate((("전설 무기", "sword"), ("코인 100억 개", "coin"))):
        z = 5.0 - i * 1.6
        _plate(k, 7.0, 1.25, 0.1, PANEL2, 0, 0.15, z, r=0.3, emit=0.0)
        _plate(k, 0.95, 0.95, 0.06, "#0c1024", 2.9, 0.23, z, r=0.2)
        if icon == "sword":                                               # 작은 칼 아이콘 (판 앞 0.06)
            _prism(k, [(2.62, z - 0.32), (2.72, z - 0.4), (3.18, z + 0.18), (3.2, z + 0.36), (3.02, z + 0.28)],
                   0.04, SILVER, "xz", 0.3, emit=1.5)
            _prism(k, [(2.62, z - 0.12), (2.7, z - 0.2), (2.92, z + 0.0), (2.84, z + 0.08)], 0.04, BLUE_GLOW,
                   "xz", 0.3, emit=4.0)
        else:
            _prism(k, _round_rect(0.6, 0.6, 0.29, 6, 2.9, z), 0.04, GOLD, "xz", 0.3, emit=2.0)
            _prism(k, _star_pts(2.9, z, 0.18, 0.08), 0.04, GOLD2, "xz", 0.35, emit=1.0)
        _text(k, label, (0.6, 0.28, z), 0.55, WHITE, emit=4.0)
    for x in (-2.4, -0.8, 0.8, 2.4):                                     # 구분 점선
        k.box((0.9, 0.04, 0.05), (x, 0.13, 1.45), "#3a4680", bevel=0.0)
    _text(k, "이 NPC를 지워지지 않게", (0, 0.18, 0.85), 0.26, "#aeb6d6", emit=2.0)


# ------------------------------------------------------------------ 소원 상자
def _chest_body(k, L, D, H, open_=False):
    t = 0.15
    k.box((L, D, 0.2), (0, 0, 0.1), WOOD_DK, rough=0.7, bevel=0.03)                     # 바닥
    for sy in (-1, 1):
        k.box((L, t, H - 0.2), (0, sy * (D / 2 - t / 2), 0.2 + (H - 0.2) / 2), WOOD, rough=0.7, bevel=0.02)
    for sx in (-1, 1):
        k.box((t, D - 2 * t - 0.002, H - 0.2), (sx * (L / 2 - t / 2), 0, 0.2 + (H - 0.2) / 2), WOOD, rough=0.7,
              bevel=0.02)
    # 금 띠: 벽 바깥 0.05, 모서리 기둥 (벽보다 0.06 큼)
    for x in (-L / 2 + 0.55, L / 2 - 0.55):
        k.box((0.26, D + 0.1, H - 0.05), (x, 0, (H - 0.05) / 2), GOLD, rough=0.3, bevel=0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box((0.22, 0.22, H - 0.06), (sx * (L / 2 - 0.05), sy * (D / 2 - 0.05), (H - 0.06) / 2), GOLD2,
                  rough=0.3, bevel=0.04)
    k.box((L + 0.06, D + 0.06, 0.12), (0, 0, 0.3), GOLD2, rough=0.35, bevel=0.02)       # 아래 테
    # 자물쇠 판 + 별 열쇠 구멍 (앞)
    _plate(k, 0.6, 0.7, 0.1, GOLD, 0, D / 2 + 0.07, H - 0.35, r=0.12, rough=0.3)
    _prism(k, _star_pts(0, H - 0.35, 0.17, 0.08), 0.04, "#7a3aff" if not open_ else "#c9a0ff", "xz",
           D / 2 + 0.14, emit=3.0)
    if open_:                                                               # 안: 금빛 바닥 (벽 윗면보다 0.3 아래)
        k.box((L - 2 * t - 0.06, D - 2 * t - 0.06, 0.12), (0, 0, H - 0.3), "#ffe08a", emit=6.0, bevel=0.0)


def _chest_lid(k, L, D, yoff=0.0):
    """반원통 뚜껑: 축은 x, 단면 가운데 y = yoff, 안쪽 바닥 z = 0. 금 띠는 반지름 0.05 크고 바닥에서 0.04 위,
    양 끝 테는 반지름 0.06 작고 뚜껑 끝에서 바깥으로 0.06 나옴 (같은 평면 없음)."""
    R = D / 2 + 0.04

    def halfcyl(Rr, x0, x1, z0, color, rough):
        n = 18
        verts, faces = [], []
        for x in (x0, x1):
            for i in range(n + 1):
                a = math.pi * i / n
                verts.append((x, yoff - Rr * math.cos(a), z0 + Rr * math.sin(a) * (1 - z0 / max(Rr, 1e-6) * 0.0)))
        m = n + 1
        for i in range(n):
            faces.append((i, i + 1, m + i + 1, m + i))
        faces.append(tuple(range(m)))
        faces.append(tuple(range(m, 2 * m)))
        faces.append((0, m, 2 * m - 1, m - 1))
        return _mesh(k, verts, faces, color, rough, smooth=True)
    halfcyl(R, -L / 2 - 0.04, L / 2 + 0.04, 0.0, WOOD, 0.7)
    for x in (-L / 2 + 0.55, L / 2 - 0.55):
        halfcyl(R + 0.05, x - 0.13, x + 0.13, 0.04, GOLD, 0.3)
    for sx in (-1, 1):
        x0 = sx * (L / 2 + 0.04)
        halfcyl(R - 0.06, min(x0, x0 + sx * 0.06), max(x0, x0 + sx * 0.06), 0.04, GOLD2, 0.3)
    k.sphere(0.2, (0, yoff, R + 0.08), "#9a6aff", rough=0.1, emit=3.0)       # 꼭대기 보석


def _wish_chest(k, open_):
    L, D, H = 3.0, 2.0, 1.6
    R = D / 2 + 0.04
    _chest_body(k, L, D, H, open_)
    if not open_:
        _chest_lid_at(k, L, D, (0, 0, H), 0.0, 0.0)
        return
    _chest_lid_at(k, L, D, (0, -R, H), R, 110.0)                            # 경첩 = 뒤 위 모서리
    rnd = random.Random(4)
    for i, a in enumerate((-38, -18, 0, 18, 38)):                            # 위로 퍼지는 빛줄기 (가늘게, 불투명 발광)
        r = math.radians(a)
        L2 = 4.2 if i % 2 == 0 else 3.2
        _seg(k, (math.sin(r) * 0.3, 0.1 + 0.05 * i, H - 0.2), (math.sin(r) * L2, 0.3, H - 0.2 + math.cos(r) * L2),
             0.09, 0.015, "#ffe9a0", emit=6.0, sides=8)
    pts = []
    while len(pts) < 10:                                                     # 반짝이 (서로 0.45 이상)
        p = (rnd.uniform(-1.6, 1.6), rnd.uniform(-0.2, 0.9), rnd.uniform(H + 0.6, H + 3.6))
        if any(math.dist(p, q) < 0.45 for q in pts):
            continue
        pts.append(p)
        s = rnd.uniform(0.08, 0.15)
        k.sphere(s, p, "#fff3c0", scale=(0.45, 0.45, 1.6), emit=8.0)
        k.sphere(s, p, "#fff3c0", scale=(1.6, 0.45, 0.45), emit=8.0)


def _chest_lid_at(k, L, D, loc, yoff, ang):
    _group(k, lambda kk: _chest_lid(kk, L, D, yoff), loc, rot=(ang, 0, 0))


def wish_chest(k):
    """소원 상자 (닫힘): 폭 3, 깊이 2, 몸통 높이 1.6 + 반원통 뚜껑 (전체 높이 약 2.7). 금 띠·별 자물쇠."""
    _wish_chest(k, False)


def wish_chest_open(k):
    """소원 상자 (열림): 뚜껑이 뒤로 110도 젖혀지고, 안이 금빛으로 빛나며 빛줄기·반짝이가 솟음."""
    _wish_chest(k, True)


# ------------------------------------------------------------------ 시작 지점 빛기둥
def spawn_beam(k):
    """시작 지점 빛기둥 (반지름 2, 높이 14): 바닥 0.05 위 얇은 원판 + 빛 고리 + 가는 빛 기둥 다발 + 떠오르는 고리."""
    k.cyl(2.0, 0.1, (0, 0, 0.1), "#2a3a6a", sides=48, rough=0.4)                         # z 0.05..0.15
    k.torus(1.85, 0.06, (0, 0, 0.17), CYAN, seg=48, ring=8, emit=6.0)
    k.torus(1.2, 0.05, (0, 0, 0.17), WHITE, seg=40, ring=8, emit=5.0)
    k.cyl(0.55, 0.06, (0, 0, 0.2), CYAN, sides=32, emit=4.0)                            # 가운데 원 (판 위 0.02)
    k.cyl(0.32, 13.0, (0, 0, 0.2 + 6.5), "#c9fbff", sides=20, emit=8.0, bevel=0.0)      # 가운데 기둥
    for i in range(10):                                                                  # 둘레 가는 빛줄기
        a = 2 * math.pi * i / 10
        hgt = 7.5 + 3.5 * ((i * 7) % 5) / 4
        x, y = 1.35 * math.cos(a), 1.35 * math.sin(a)
        _seg(k, (x, y, 0.2), (x * 0.92, y * 0.92, 0.2 + hgt), 0.07, 0.01, CYAN, emit=6.0, sides=8)
    for j, z in enumerate((2.5, 5.0, 7.5, 10.0)):                                       # 떠오르는 고리
        k.torus(1.6 - j * 0.22, 0.045, (0, 0, z), CYAN, seg=40, ring=6, emit=6.0 - j)


# ------------------------------------------------------------------ 머리 위 표시
def npc_marker(k):
    """머리 위 노란 느낌표 (폭 0.8, 높이 1.7, 바닥 z 0 = 아래 점 아래 끝). 진한 테두리판이 0.06 뒤."""
    bar = [(-0.22, 0.62), (0.22, 0.62), (0.3, 1.66), (-0.3, 1.66)]
    _prism(k, bar, 0.16, YELLOW, "xz", 0.0, emit=3.5, rough=0.4)
    k.cyl(0.2, 0.16, (0, 0.0, 0.22), YELLOW, rot=(90, 0, 0), sides=24, emit=3.5)
    out = [(-0.32, 0.52), (0.32, 0.52), (0.42, 1.76), (-0.42, 1.76)]
    _prism(k, out, 0.1, "#9a6a00", "xz", -0.14, rough=0.5)
    k.cyl(0.3, 0.1, (0, -0.14, 0.22), "#9a6a00", rot=(90, 0, 0), sides=24)


def name_tag_haru(k):
    """머리 위 이름표 "Lv.1 하루" (폭 2.6, 높이 0.7, 바닥 z 0). 앞·뒤 모두 글씨."""
    _plate(k, 2.6, 0.7, 0.12, "#10142a", 0, 0.0, 0.35, r=0.3, rough=0.5)
    for yaw, sy in ((0.0, 1), (180.0, -1)):
        _plate(k, 0.86, 0.5, 0.04, "#2a8a3a", sy * 0.78 if sy > 0 else -0.78 * -1, sy * 0.09, 0.35, r=0.2,
               emit=1.0)
        lx = 0.78 if sy > 0 else -0.78
        _text(k, "Lv.1", (lx, sy * 0.13, 0.35), 0.3, WHITE, emit=3.0, yaw=yaw)
        _text(k, "하루", (-0.42 * sy, sy * 0.1, 0.35), 0.4, WHITE, emit=3.0, yaw=yaw)


def name_tag_newbie(k):
    """머리 위 이름표 "Lv.1 새싹" (새 초보, name_tag_haru 와 같은 판). 앞·뒤 모두 글씨."""
    _plate(k, 2.6, 0.7, 0.12, "#10142a", 0, 0.0, 0.35, r=0.3, rough=0.5)
    for yaw, sy in ((0.0, 1), (180.0, -1)):
        _plate(k, 0.86, 0.5, 0.04, "#2a8a3a", sy * 0.78 if sy > 0 else -0.78 * -1, sy * 0.09, 0.35, r=0.2,
               emit=1.0)
        lx = 0.78 if sy > 0 else -0.78
        _text(k, "Lv.1", (lx, sy * 0.13, 0.35), 0.3, WHITE, emit=3.0, yaw=yaw)
        _text(k, "새싹", (-0.42 * sy, sy * 0.1, 0.35), 0.4, WHITE, emit=3.0, yaw=yaw)


def price_tag(k):
    """"1코인" 가격표 (카드 폭 1.0, 높이 0.62, 끈 고리 포함 높이 1.1). 앞·뒤 글씨."""
    card = [(-0.5, 0.0), (0.5, 0.0), (0.5, 0.48), (0.28, 0.62), (-0.28, 0.62), (-0.5, 0.48)]
    _prism(k, card, 0.04, "#fff4d6", "xz", 0.0, rough=0.8)
    k.cyl(0.05, 0.06, (0, 0, 0.5), INK, rot=(90, 0, 0), sides=12)
    _tube(k, [(0, 0, 0.5), (-0.12, 0, 0.75), (0, 0, 1.08), (0.12, 0, 0.75), (0.02, 0, 0.52)], 0.015, "#b01e28",
          sides=6)
    for yaw, sy in ((0.0, 1), (180.0, -1)):
        _text(k, "1코인", (0, sy * 0.05, 0.24), 0.26, "#b01e28", emit=0.0, yaw=yaw, extrude=0.008)


# ------------------------------------------------------------------ 디지털 조각
def glitch_shards(k):
    """떠다니는 디지털 깨짐 조각 (폭 4, 높이 0.5..4.5): 납작한 네모 조각들 (자홍·청록·흰색 발광), 서로 안 겹침."""
    rnd = random.Random(29)
    cols = (MAGENTA, CYAN, WHITE, "#8a5bff")
    pts = []
    tries = 0
    while len(pts) < 34 and tries < 4000:
        tries += 1
        s = rnd.choice((0.18, 0.24, 0.32, 0.42))
        p = (rnd.uniform(-2.0, 2.0), rnd.uniform(-1.2, 1.2), rnd.uniform(0.5, 4.5))
        if any(math.dist(p, q) < (s + qs) * 0.95 for q, qs in pts):
            continue
        pts.append((p, s))
        c = cols[len(pts) % 4]
        w = s * rnd.choice((1.0, 1.6, 2.4))
        k.box((w, 0.05, s), p, c, rot=(rnd.uniform(-25, 25), rnd.uniform(-30, 30), rnd.uniform(-40, 40)),
              emit=5.0 if c != WHITE else 4.0, bevel=0.0)


# ------------------------------------------------------------------ 던전·경기장 장식
def torch(k):
    """벽·기둥 횃불 (높이 2.2): 쇠 받침 + 나무 자루 + 쇠 그릇 + 불꽃 (안 노랑, 겉 주황 혀 셋)."""
    k.cyl(0.32, 0.12, (0, 0, 0.06), IRON, sides=16)
    k.cyl(0.09, 1.3, (0, 0, 0.75), WOOD_DK, sides=12, rough=0.75)
    for z in (0.45, 1.05):
        k.cyl(0.13, 0.1, (0, 0, z), IRON2, sides=12)
    k.cyl(0.36, 0.32, (0, 0, 1.52), IRON, r2=0.2, sides=16, rough=0.4)
    k.torus(0.36, 0.04, (0, 0, 1.69), IRON2, seg=20, ring=6)
    k.sphere(0.24, (0, 0, 1.78), FIRE2, scale=(1, 1, 1.4), emit=8.0)
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.4
        base = (0.16 * math.cos(a), 0.16 * math.sin(a), 1.72)
        _tube(k, [base, (base[0] * 1.3, base[1] * 1.3, 1.95 + 0.05 * i), (base[0] * 0.6, base[1] * 0.6, 2.18 + 0.06 * i),
                      (0, 0, 2.3 + 0.07 * i)], [0.15, 0.14, 0.08, 0.01], FIRE, sides=10, emit=5.0)


def crystal(k):
    """빛나는 수정 무리 (폭 2.6, 높이 3.2): 바위 받침 + 서로 다른 각도의 육각 수정 다섯."""
    from mathutils import Vector
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    rnd = random.Random(3)
    for v in bm.verts:
        v.co = Vector((v.co.x * 1.3, v.co.y * 1.0, max(v.co.z, -0.2) * 0.45 + 0.2)) * rnd.uniform(0.93, 1.05)
    k._ob(bm, "#4a4458", (0, 0, 0), (0, 0, 0), 0.85, 0.0, 0.0, False)
    spec = ((0.0, 0.0, 0.0, 0.0, 3.0, 0.34, "#5fe8ff"), (-0.6, 0.1, -22, 8, 2.0, 0.26, "#a070ff"),
            (0.6, -0.1, 20, -6, 2.2, 0.28, "#5fe8ff"), (-0.2, 0.55, -8, 28, 1.5, 0.2, "#c8a0ff"),
            (0.35, 0.45, 26, 20, 1.3, 0.18, "#8ff6ff"))
    for (x, y, ry, rx, Lh, r, col) in spec:
        prof = [(0.0, 0.0), (r * 0.8, 0.0), (r, 0.15), (r, Lh * 0.75), (0.0, Lh)]
        ob = _lathe(k, prof, col, center=(0, 0, 0), sides=6, rough=0.12, emit=2.2)
        for p in ob.data.polygons:
            p.use_smooth = False
        ob.location = (x, y, 0.35)
        ob.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rnd.uniform(0, 60)))


def banner(k, cloth="#2a3f9a", trim=GOLD):
    """경기장·광장 깃발 (높이 7.5): 나무 기둥 + 가로대 + 제비꼬리 천 + 칼·별 문장 (천 앞 0.06)."""
    k.cyl(0.13, 7.4, (0, -0.25, 3.7), WOOD_DK, sides=12, rough=0.7)
    k.sphere(0.2, (0, -0.25, 7.5), trim, rough=0.3)
    k.cyl(0.08, 2.8, (0, 0.0, 6.9), WOOD, rot=(0, 90, 0), sides=10)
    for sx in (-1, 1):
        k.sphere(0.12, (sx * 1.45, 0.0, 6.9), trim)
    cl = [(-1.2, 6.8), (1.2, 6.8), (1.2, 2.6), (0.0, 3.3), (-1.2, 2.6)]
    _prism(k, cl, 0.05, cloth, "xz", 0.16, rough=0.85)
    tr = [(-1.25, 6.75), (1.25, 6.75), (1.25, 6.55), (-1.25, 6.55)]
    _prism(k, tr, 0.05, trim, "xz", 0.23, rough=0.4)
    _prism(k, _star_pts(0, 5.3, 0.62, 0.27), 0.04, trim, "xz", 0.23, rough=0.35)
    _prism(k, [(-0.07, 3.9), (0.07, 3.9), (0.07, 4.75), (0.0, 4.95), (-0.07, 4.75)], 0.04, SILVER, "xz", 0.23)
    _prism(k, [(-0.3, 4.62), (0.3, 4.62), (0.3, 4.7), (-0.3, 4.7)], 0.04, trim, "xz", 0.29)


def sword_wood(k):
    """초보 나무칼: 둥글게 깎은 밝은 나무 날 (나뭇결 줄 둘, 날 면에서 0.04 돋음), 막대 가드, 천 감은 손잡이."""
    y0, L, w, th, tip, tp = 0.18, 2.6, 0.42, 0.16, 0.45, 0.9
    _blade(k, y0, L, w, th, "#c79a5e", tip, tp, rough=0.8)
    for sz in (-1, 1):                                                 # 나뭇결 (등줄기를 따라 가는 관)
        _tube(k, [(0, y0 + 0.2 + i * 0.25, sz * th / 2) for i in range(8)], 0.025, "#9a6e3a", sides=6, rough=0.85)
    k.box((0.9, 0.16, 0.24), (0, 0.08, 0), "#8a5a32", rough=0.8, bevel=0.06)
    k.cyl(0.1, 0.8, (0, -0.38, 0), "#7a8a9a", rot=(90, 0, 0), sides=14, rough=0.9)
    for i in range(4):
        k.torus(0.1, 0.03, (0, -0.68 + i * 0.2, 0), "#5a6a7a", rot=(90, 0, 0), seg=16, ring=6)
    k.sphere(0.14, (0, -0.86, 0), "#8a5a32", rough=0.8)


def sword_legend_up(k):
    """진열대에 세운 전설 칼 (노점 카운터 위): 바닥 z 0 = 받침 밑면, 칼끝이 위 (전체 높이 약 4.95)."""
    k.box((1.0, 0.6, 0.14), (0, 0, 0.07), WOOD_DK, rough=0.7, bevel=0.04)
    k.cyl(0.24, 0.16, (0, 0, 0.21), GOLD2, sides=20, rough=0.35)                 # 폼멜 받침 (판 위)
    k.box((0.14, 0.14, 1.3), (0, -0.32, 0.79), WOOD_DK, rough=0.7, bevel=0.03)   # 뒤 기둥 (칼과 0.1 띄움)
    k.box((0.5, 0.14, 0.12), (0, -0.32, 1.38), WOOD, rough=0.7, bevel=0.03)
    _group(k, sword_legend, (0, 0, 0.29 + 1.15 - 0.0), rot=(90, 0, 0))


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


NAMES = ("sword_wood sword_legend sword_legend_up sword_fire hammer coin quest_scroll slime coin_pile anvil leaderboard_kai leaderboard_haru "
         "notice_delete choice_panel wish_chest wish_chest_open spawn_beam npc_marker name_tag_haru name_tag_newbie price_tag "
         "glitch_shards torch crystal banner").split()
BUILDERS = {n: _clean(globals()[n]) for n in NAMES}

_SW = dict(hand=True, grip=(0.0, 0.0, -2.25), hold_rot=(-90.0, 0.0, 0.0))
SIZES = {
    "sword_wood": dict(size=(0.9, 3.7, 0.3), **_SW), "sword_legend_up": dict(size=(1.8, 0.6, 4.95)),
    "sword_legend": dict(size=(1.8, 4.7, 0.4), **_SW), "sword_fire": dict(size=(2.2, 4.8, 0.4), **_SW),
    "hammer": dict(size=(1.0, 2.0, 0.6), hand=True, grip=(0.0, 0.0, -1.0), hold_rot=(-90.0, 0.0, 0.0)),
    "coin": dict(size=(1.0, 0.25, 1.0), hand=True), "quest_scroll": dict(size=(1.4, 0.2, 1.5), hand=True),
    "slime": dict(size=(2.5, 2.5, 2.35)), "coin_pile": dict(size=(3.6, 3.4, 1.4)), "anvil": dict(size=(2.5, 1.8, 2.0)),
    "leaderboard_kai": dict(size=(20.6, 0.8, 16.0)), "leaderboard_haru": dict(size=(20.6, 0.8, 16.0)),
    "notice_delete": dict(size=(9.2, 0.4, 7.3)), "choice_panel": dict(size=(8.2, 0.4, 7.1)),
    "wish_chest": dict(size=(3.2, 2.2, 2.8)), "wish_chest_open": dict(size=(4.0, 3.2, 5.6)),
    "spawn_beam": dict(size=(4.0, 4.0, 13.2)), "npc_marker": dict(size=(0.9, 0.3, 1.8)),
    "name_tag_haru": dict(size=(2.6, 0.3, 0.7)), "name_tag_newbie": dict(size=(2.6, 0.3, 0.7)), "price_tag": dict(size=(1.0, 0.1, 1.1), hand=True),
    "glitch_shards": dict(size=(4.6, 2.8, 4.8)), "torch": dict(size=(0.8, 0.8, 2.4)),
    "crystal": dict(size=(2.6, 2.0, 3.4)), "banner": dict(size=(3.0, 0.6, 7.7)),
}
