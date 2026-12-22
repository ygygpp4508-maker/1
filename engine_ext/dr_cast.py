# -*- coding: utf-8 -*-
"""23편 "세상의 모든 문이 뒤섞인 날" 인물. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·애니·영화의 인물·로고·의상을 따르지 않음.

몸은 블록 몸 + 옷 칠하기(dr_color), 머리는 dr_hair(새 스타일 bed_hair·bob_inward·bob_side·wave_long·dad_beard·soft_bun,
그 밖엔 예전 스타일), 외투·망토·슬리퍼는 상자 부품(몸에서 0.06+, 부품끼리 같은 방향 면 0.04+),
단추·열쇠구멍 배지·털 깃·넘긴 모자·거품은 메시, 표정은 make_faces_dr.py (원래 만화 표정).

    python dr_cast.py <engine_root> [name ...]
    python dr_cast.py --check [name ...]     # 상자·메시 겹침 + 머리카락이 몸·옷 속으로 파고드는지(고개 돌림·끄덕임 포함)

주인공 지오: 체리빛 붉은 까치집 (10~22편 주인공 헤어·색과 다름).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gr_cast as GR  # noqa: E402
import cl_cast as CL  # noqa: E402
import ng_hair  # noqa: E402
import dr_hair  # noqa: E402

MC = GR.MC
hexc, shade = GR.hexc, GR.shade
check_gaps, prism = GR.check_gaps, CL.prism
ARMS, LEGS = ("Left Arm", "Right Arm"), ("Left Leg", "Right Leg")
NECK = np.array([0.0, -0.5, 0.0])                               # 머리 좌표에서 목 관절 (몸통 좌표 y 1.0)


# ------------------------------------------------------------------ 옷 칠하기 (모든 무늬 폭 0.1 이상, 가는 선·격자 없음)
def dr_color(part, p, n, spec):
    g = spec.get("dr")
    if not g:
        return None
    x, y, z = p
    front, back = n[2] < -0.5, n[2] > 0.5
    skin = hexc(spec["skin"])
    kind = g["kind"]
    C = {k: hexc(v) for k, v in g.items() if isinstance(v, str) and v.startswith("#")}
    M = C["main"]
    if part == "Torso":
        if kind == "pajama":                                    # 단색 잠옷 윗도리: 둥근 깃 + 앞단
            if front and y > 0.62 and abs(x) < (y - 0.62) * 0.55:
                return skin
            if front and y > 0.42 and abs(x) < 0.2 + (y - 0.42) * 0.62:
                return C["trim"]                                # 깃
            if front and abs(x) < 0.15:
                return shade(M, 0.93)                           # 앞단
            return C["trim"] if y < -0.84 else M
        if kind == "dungaree":                                  # 유나: 흰 긴소매 + 청 멜빵바지
            if y < -0.1:
                return C["pants"]
            if front and y < 0.48 and abs(x) < 0.7:
                return C["pants"]
            if (front or back or n[1] > 0.5) and 0.34 < abs(x) < 0.66:
                return shade(C["pants"], 0.9)                   # 멜빵 끈
            return M
        if kind == "robe":                                      # 문지기·목욕 가운: 여민 깃 + 띠
            if front and y > 0.55 and abs(x) < (y - 0.55) * 0.5:
                return C.get("inner", skin)
            if front and y > 0.1 and abs(x) < 0.16 + max(0.0, y - 0.55) * 0.5:
                return C["trim"]
            if -0.66 < y < -0.42:
                return C["belt"]
            return M
        if kind == "suit":                                      # 앵커·양복: 깃 + 안옷 (+ 넥타이)
            if front and y > -0.1 and abs(x) < 0.08 + (y + 0.1) * 0.3:
                if "tie" in C and abs(x) < 0.1:
                    return C["tie"]
                return C["inner"]
            if front and y > 0.0 and abs(x) < 0.26 + (y + 0.1) * 0.3:
                return C["trim"]
            return M
        if kind == "plain":                                     # 스웨터·후드티·카디건·외투 속
            if g.get("open") and front and abs(x) < 0.3:
                return C["inner"] if abs(x) < 0.2 else C["trim"]
            if y > 0.86 or y < -0.82:
                return C["trim"]
            return M
        return None
    if part in ARMS:
        if "glove" in C and y < -0.5:
            return C["glove"]
        if y < -0.72:
            return skin
        return C["cuff"] if y < -0.52 and "cuff" in C else M
    if part in LEGS:
        P_ = C["pants"]
        if "ankle" in g and g["boot_y"] < y < g["ankle"]:
            return skin
        if y < g.get("boot_y", -0.72):
            S = C["shoe"]
            if "sole" in C and y < -0.86:
                return C["sole"]
            return S if n[1] > -0.5 else shade(S, 0.7)
        if "hem" in C and y < g.get("ankle", -0.72) + 0.16:
            return C["hem"]
        return P_
    return None


_prev = MC.kingdom_color


def _color(part, p, n, spec):
    c = dr_color(part, p, n, spec)
    return c if c is not None else _prev(part, p, n, spec)


MC.kingdom_color = _color


# ------------------------------------------------------------------ 상자 부품 (몸통 x ±1 y ±1 z ±0.5 / 팔·다리 x ±0.5 z ±0.5, 앞 -z)
def slippers(col, strap):
    """슬리퍼: 발 둘레 바닥창 + 발등 덮개. 뒤꿈치는 트임."""
    out = []
    for l in LEGS:
        out += [(l, [(0, -0.935, -0.05, 1.16, 0.25, 1.34)], strap), (l, [(0, -0.72, -0.2, 1.24, 0.34, 0.92)], col)]
    return out


def parka(col, dark, fur):
    """두꺼운 방한 외투: 두 단으로 부푼 몸통, 앞 덮개, 주머니, 엉덩이까지 오는 아랫단, 부푼 소매와 털 소매 끝."""
    out = [("Torso", [(0, 0.42, 0, 2.14, 0.92, 1.26)], col), ("Torso", [(0, -0.46, 0, 2.2, 0.8, 1.48)], col),
           ("Torso", [(0, -1.1, 0, 2.28, 0.44, 1.58)], col), ("Torso", [(0, -1.36, 0, 2.18, 0.16, 1.48)], dark),
           ("Torso", [(0, -0.26, -0.77, 0.3, 2.06, 0.16)], dark)]
    out += [("Torso", [(sx * 0.6, -0.5, -0.74, 0.54, 0.46, 0.14)], dark) for sx in (-1, 1)]
    for a in ARMS:
        out += [(a, [(0, 0.46, 0, 1.18, 0.84, 1.18)], col), (a, [(0, -0.2, 0, 1.28, 0.6, 1.28)], col),
                (a, [(0, -0.54, 0, 1.36, 0.2, 1.36)], fur)]
    return out


def capelet(col, gold):
    """문지기의 짧은 망토: 어깨와 가슴 위를 덮는 겉판 + 금색 아랫단. 팔 위쪽 덮개는 팔을 따라 움직임."""
    out = [("Torso", [(0, 0.63, 0, 2.12, 0.86, 1.24)], col), ("Torso", [(0, 0.17, 0, 2.18, 0.16, 1.34)], gold)]
    for a in ARMS:
        out += [(a, [(0, 0.66, 0, 1.16, 0.84, 1.16)], col), (a, [(0, 0.21, 0, 1.28, 0.16, 1.28)], gold)]
    return out


def skirt_tail(col, hem, y0=-0.5):
    """로브 자락 (다리에 붙어 걸음을 따라 움직임) + 아랫단 띠."""
    out = []
    for l, sx in zip(LEGS, (-1, 1)):
        xi, xo = -sx * 0.44, sx * 0.58
        out += [(l, [((xi + xo) / 2, (y0 + 0.96) / 2, 0, abs(xo - xi), 0.96 - y0, 1.16)], col),
                (l, [((xi + xo) / 2 + sx * 0.03, y0 + 0.05, 0, abs(xo - xi) + 0.04, 0.18, 1.26)], hem)]
    return out


def cuffs(parts, y, h, col, w=1.16):
    return [(q, [(0, y, 0, w, h, w)], col) for q in parts]


# ------------------------------------------------------------------ 메시 부품
def _finish(V, F, N=None):
    mg = dict(verts=[[round(float(v), 4) for v in p] for p in V], faces=[list(map(int, f)) for f in F])
    if N is None:
        _, N = GR._vnormals(mg)
    mg["normals"] = [[float(v) for v in n] for n in N]
    mg["uvs"] = [[0.5, 0.5]] * len(V)
    return mg


def join(*ms):
    out = dict(verts=[], normals=[], uvs=[], faces=[])
    for m in ms:
        o = len(out["verts"])
        for k in ("verts", "normals", "uvs"):
            out[k] += m[k]
        out["faces"] += [[i + o for i in f] for f in m["faces"]]
    return out


def ball(c, r, nu=20, nv=14):
    """둥근 덩어리 (r: 수 또는 세 축 반지름)."""
    r = np.array([r] * 3 if np.isscalar(r) else r, float)
    V, N, F = [], [], []
    for j in range(nv + 1):
        for i in range(nu):
            t, a = math.pi * j / nv, 2 * math.pi * i / nu
            d = np.array([math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a)])
            V.append(np.array(c) + d * r)
            q = d / r
            N.append(q / np.linalg.norm(q))
    for j in range(nv):
        for i in range(nu):
            a, b, c2, d = j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i
            F += ([[a, b, c2]] if j else []) + ([[a, c2, d]] if j < nv - 1 else [])
    return _finish(V, F, N)


def disc(cx, cy, r, z0, z1, n=20):
    return prism([(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)], z0, z1)


def ring_tube(path, rad, nu=72, nv=18):
    """목 둘레를 도는 관. path(a) -> 중심, rad(a, b) -> 굵기 (a: 0 = 앞 가운데, b: 단면 각)."""
    V, F = [], []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        c, t = path(a), path(a + 0.01) - path(a - 0.01)
        t /= np.linalg.norm(t)
        s = np.cross(t, np.array([0, 1.0, 0]))
        s /= np.linalg.norm(s)
        u = np.cross(s, t)
        for k in range(nv):
            b = 2 * math.pi * k / nv
            rs, ru = rad(a, b)
            V.append(c + s * math.cos(b) * rs + u * math.sin(b) * ru)
    V = np.array(V)
    for i in range(nu):
        for k in range(nv):
            a, b, c, d = i * nv + k, ((i + 1) % nu) * nv + k, ((i + 1) % nu) * nv + (k + 1) % nv, i * nv + (k + 1) % nv
            F += [[a, b, c], [a, c, d]]
    P = V[F[0]]                                                 # 바깥을 보게 방향 맞춤
    if np.dot(np.cross(P[1] - P[0], P[2] - P[0]), P.mean(0) - path(0.0)) < 0:
        F = [f[::-1] for f in F]
    return _finish(V, F)


def _neck_path(rx, rz, y_front, y_back, dz=0.0):
    return lambda a: np.array([rx * math.sin(a), y_front + (y_back - y_front) * (0.5 - 0.5 * math.cos(a)), -rz * math.cos(a) + dz])


def fur_collar():
    """크림색 털 깃: 목을 도는 도톰하고 몽실몽실한 관 (굵은 굴곡, 잔털 없음)."""
    def rad(a, b):
        k = 1 + 0.09 * math.sin(13 * a + 2 * math.sin(b)) + 0.06 * math.sin(3 * b + 5 * a)
        return 0.2 * k, 0.19 * k
    return ring_tube(_neck_path(0.76, 0.6, 0.99, 1.06), rad, nu=120, nv=22)


def hood_down(y=0.9, z=0.72, w=0.72, r0=0.13, y0=1.0, e=1.6):
    """뒤로 넘긴 모자: 목 뒤에 접혀 늘어진 도톰한 천 (앞은 가늘게 목을 감쌈)."""
    def rad(a, b):
        k = (0.5 - 0.5 * math.cos(a)) ** e                    # 0 앞 -> 1 뒤
        return r0 + (0.28 - r0) * k, r0 + (0.34 - r0) * k
    mg = ring_tube(lambda a: np.array([w * math.sin(a), y0 + (y - y0) * (0.5 - 0.5 * math.cos(a)),
                                       -(0.56 if math.cos(a) > 0 else z) * math.cos(a)]), rad)
    V = [list(v) for v in mg["verts"]]
    for v, n in zip(V, mg["normals"]):                          # 어깨 윗면(y 1.0)과 거의 나란한 곳은 위아래로 벌려 반짝임 방지
        if v[2] < 0.56 and 0.94 < v[1] < 1.06 and n[1] > 0.6:
            v[1] = 0.94 if v[1] < 1.02 else 1.06
    return _finish(V, mg["faces"])


def keyhole_badge(cy=0.6):
    """금색 둥근 배지 + 짙은 열쇠구멍 (망토 앞면 -0.62 위)."""
    hole = [(0.1 * math.sin(t), 0.06 + 0.1 * math.cos(t)) for t in np.linspace(math.radians(152), -math.radians(152), 17)]
    hole += [(-0.1, -0.17), (0.1, -0.17)]
    k = 1.25
    return disc(0, cy, 0.32, -0.74, -0.6, 32), prism([(k * x, cy + k * y) for x, y in hole], -0.79, -0.7)


def foam(seed=3):
    """머리 위 샴푸 거품: 크고 작은 둥근 덩어리 (정수리를 덮고 한쪽으로 조금 흘러내림)."""
    import random
    r = random.Random(seed)
    out = []
    spots = [(0, 90, 0.36, 0.1)] + [(a, 58, 0.3, 0.05) for a in range(0, 360, 60)] + [(a + 24, 36, 0.24, 0.05) for a in range(0, 360, 45)]
    spots += [(75, 12, 0.19, 0.06), (118, 6, 0.17, 0.06), (-100, 14, 0.18, 0.06), (180, 10, 0.2, 0.06), (30, 78, 0.27, 0.34), (200, 74, 0.22, 0.32)]
    for a, e, rad, off in spots:
        a, e = math.radians(a + r.uniform(-6, 6)), math.radians(e)
        d = np.array([math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)])
        out.append(ball(ng_hair.on_surface(d, 0.05 + off), rad * r.uniform(0.92, 1.08)))
    return join(*out)


def mesh_accessories(spec, hair_g=None):
    """(부위, 메시, 색, 종류)."""
    return [(p, m(), c, k) for p, m, c, k in spec["meshes"]]


BTN = lambda cx, cy, r=0.12, z=-0.5: (lambda: disc(cx, cy, r, z - 0.065, z + 0.06, 28))


# ------------------------------------------------------------------ 인물 정의
def P(skin, hair, seed, height=1.0, extras=(), meshes=(), **dr):
    return dict(skin=skin, height=height, shirt=dict(style="plain", color=dr["main"], accent=dr["main"]), sleeves="long",
                pants=dict(color=dr["pants"], shoes=dr["shoe"]), hair=dict(style="none", color=hair[1]), dr=dr,
                extras=list(extras), meshes=list(meshes), ng_hair=hair, seed=seed, glasses=False)


YEL, YEL_D = "#F7D34F", "#FBE48E"
NAVY, GOLD = "#263A72", "#E2B63E"
DAD_SKIN = "#EDBF97"
RED = "#D23B34"

DR_CAST = {
    # 지오 14살 (주인공): 체리빛 까치집, 노란 단색 잠옷 + 흰 단추 3개, 하늘색 슬리퍼
    "dr_jio": P("#F6D3B3", ("bed_hair", "#C8404F"), 231, height=0.88, extras=slippers("#7CC4EA", "#F3F6F8"),
                meshes=[("Torso", BTN(0, y), "#FFFFFF", "plain") for y in (0.2, -0.2, -0.6)],
                light=0.5, kind="pajama", main=YEL, trim=YEL_D, cuff=YEL_D, pants=YEL, hem=YEL_D, ankle=-0.5, shoe="#7CC4EA", boot_y=-0.76),
    # 유나 14살: 라벤더 안말음 단발, 흰 긴소매 + 청 멜빵바지, 주황 운동화
    "dr_yuna": P("#F9DCC4", ("bob_inward", "#B49CE0"), 232, height=0.86,
                 extras=[("Torso", [(0, -0.16, -0.6, 0.72, 0.36, 0.08)], "#3A66A2")],
                 meshes=[("Torso", BTN(sx * 0.5, 0.36), "#F5C542", "plain") for sx in (-1, 1)],
                 light=0.4, kind="dungaree", main="#F6F7FA", cuff="#E3E8F0", pants="#4677B8", hem="#6E9AD2", shoe="#F28A35", sole="#FFFFFF",
                 boot_y=-0.62, ankle=-0.62),
    # 문지기 아이: 하늘빛 물결 긴 머리, 남색 짧은 망토(금 테), 흰 로브, 금색 열쇠구멍 배지
    "dr_keeper": P("#FAE3D2", ("wave_long", "#98D3F2"), 233, height=0.78,
                   extras=capelet(NAVY, GOLD) + skirt_tail("#F4F5FA", GOLD) + cuffs(ARMS, -0.56, 0.2, GOLD),
                   meshes=[("Torso", lambda: keyhole_badge()[0], "#F2C94A", "plain"), ("Torso", lambda: keyhole_badge()[1], "#1C2850", "plain")],
                   light=0.35, kind="robe", main="#F4F5FA", trim="#F4F5FA", inner="#F4F5FA", belt=GOLD, pants="#E6E9F3", shoe=NAVY, boot_y=-0.66),
    # 아빠 40대: 짧은 검은 머리 + 짧은 턱수염, 두꺼운 빨간 방한 외투(크림색 털 깃, 넘긴 모자), 검은 바지, 방한 부츠, 장갑
    "dr_dad": P(DAD_SKIN, ("dad_beard", "#2B2422"), 234, height=1.05,
                extras=parka(RED, "#A92B28", "#F6EBD3") + cuffs(LEGS, -0.42, 0.2, "#F6EBD3", 1.18),
                meshes=[("Torso", lambda: hood_down(0.86, 0.9, 0.7, 0.05, 0.8, 2.6), "#BC322D", "plain"), ("Torso", fur_collar, "#F6EBD3", "plain")],
                kind="plain", main=RED, trim=RED, glove="#33363F", pants="#26272D", shoe="#6B4A33", sole="#3A2A20", boot_y=-0.42),
    # 아빠 집 (결말): 베이지 스웨터
    "dr_dad_home": P(DAD_SKIN, ("dad_beard", "#2B2422"), 234, height=1.05,
                     meshes=[("Torso", lambda: ring_tube(_neck_path(0.64, 0.53, 0.96, 1.05), lambda a, b: (0.12, 0.11)), "#D3B98F", "plain")],
                     kind="plain", main="#E2CBA4", trim="#CDB188", cuff="#CDB188", pants="#3B4658", shoe="#F1EEE6", boot_y=-0.74),
    # 뉴스 앵커: 단정한 밤색 단발, 남색 재킷
    "dr_news": P("#F5D3B4", ("bob_side", "#7A4A30"), 235, height=0.95, light=0.6, kind="suit", main="#27396B", trim="#3B528F", inner="#F7F7FA",
                 cuff="#3B528F", pants="#222C4C", shoe="#1E2132", boot_y=-0.8, meshes=[("Torso", BTN(-0.58, 0.42), "#F0C24B", "plain")]),
    # 길 잃은 사람 0: 파란 잠옷 남자
    "dr_lost0": P("#EFC39C", ("short_salt", "#6A4632"), 236, height=1.0, extras=slippers("#F0F0EA", "#C9CDD6"),
                  meshes=[("Torso", BTN(0, y), "#FFFFFF", "plain") for y in (0.2, -0.2, -0.6)], light=0.7,
                  kind="pajama", main="#4F86D6", trim="#8DB4EC", cuff="#8DB4EC", pants="#4F86D6", hem="#8DB4EC", ankle=-0.5, shoe="#F0F0EA",
                  boot_y=-0.76),
    # 1: 머리 감다 온 여자 (샴푸 거품 + 흰 목욕 가운)
    "dr_lost1": P("#F8D8BE", ("bob_inward", "#6B3E2A"), 237, height=0.94,
                  extras=skirt_tail("#F7F8FB", "#DCE4EE", -0.2) + cuffs(ARMS, -0.6, 0.24, "#DCE4EE"),
                  meshes=[("Head", foam, "#FFFFFF", "grass")], light=0.7, kind="robe", main="#F7F8FB", trim="#DCE4EE", belt="#C6D3E4",
                  pants="#F8D8BE", shoe="#F2A7BC", boot_y=-0.8),
    # 2: 양복 윗도리 + 잠옷 바지 남자
    "dr_lost2": P("#E9B88E", ("neat_part", "#1F1A19"), 238, height=1.04, extras=slippers("#8A5A3C", "#5E3C28"), light=0.8, kind="suit",
                  main="#3A3F4B", trim="#525968", inner="#FFFFFF", tie="#C23B45", cuff="#FFFFFF", pants="#9ED0C2", hem="#C6E6DC", ankle=-0.5,
                  shoe="#8A5A3C", boot_y=-0.76),
    # 3: 주황 앞치마 여자
    "dr_lost3": P("#F3CBA6", ("bun_fringe", "#8C4A26"), 239, height=0.95, extras=CL.apron("#F08A2C", "#D56F18"), light=0.6, kind="plain",
                  main="#FFF3DC", trim="#EFDDBB", cuff="#EFDDBB", pants="#5C6F92", shoe="#F4F4F0", boot_y=-0.74),
    # 4: 초록 후드 소년
    "dr_lost4": P("#D9A579", ("curly_crop", "#2A1D18"), 240, height=0.8,
                  extras=[("Torso", [(0, -0.42, -0.6, 1.1, 0.5, 0.08)], "#348049")],
                  meshes=[("Torso", lambda: hood_down(0.84, 0.74, 0.7), "#39894F", "plain")], light=0.7, kind="plain", main="#47A05F", trim="#348049",
                  cuff="#348049", pants="#6A6F7C", shoe="#F2F2EE", sole="#D8D8D2", boot_y=-0.7),
    # 5: 할머니 (은회색 올림머리, 분홍 카디건)
    "dr_lost5": P("#EFC9A8", ("soft_bun", "#D3D6DC"), 241, height=0.84, light=0.5, kind="plain", open=True, main="#EE9DB4", trim="#DB7F9B",
                  inner="#FBF5EC", cuff="#DB7F9B", pants="#8A7E9E", shoe="#6B5A74", boot_y=-0.74),
}


# ------------------------------------------------------------------ 조립
def hair_mesh(spec):
    return dr_hair.hair(spec["ng_hair"][0], spec["seed"])


def fall_mesh(spec):
    """몸통에 붙는 긴 뒷머리 (문지기)."""
    return dr_hair.back_fall(spec["seed"]) if spec["ng_hair"][0] == "wave_long" else None


def bleed(path, parts, px=14):
    """몸 텍스처의 칠한 조각 가장자리 색을 바깥으로 번지게 함 (다리 윗면 모서리 등에 바탕색이 가는 선으로 비치던 것 방지)."""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.open(path)
    a = np.array(im)
    m = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(m)
    for p in parts.values():
        if p.get("texture") == "body.png":
            uv = np.array(p["uvs"]) * np.array(im.size)
            for f in p["faces"]:
                d.polygon([tuple(uv[i]) for i in f], fill=255)
    ok = np.array(m.filter(ImageFilter.MinFilter(3))) > 0
    for _ in range(px):
        for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
            src, so = np.roll(a, sh, ax), np.roll(ok, sh, ax)
            new = so & ~ok
            a[new] = src[new]
            ok = ok | new
    Image.fromarray(a).save(path)


def build(eng, name, spec):
    MC.build(eng, name, spec)
    out = os.path.join(eng, "assets", "avatars_classic", name)
    av = json.load(open(os.path.join(out, "avatar.json")))
    bleed(os.path.join(out, "body.png"), av["parts"])
    hc = hexc(spec["ng_hair"][1])
    tex = os.path.join(out, "hair.png")
    ng_hair.strand_texture(tex, seed=spec["seed"], contrast=0.6 if hc.mean() < 120 else 0.25)
    if spec["dr"].get("light"):                                 # 밝은 머리색이 탁하지 않게 (결 줄무늬는 그대로)
        from PIL import Image
        k = spec["dr"]["light"]
        Image.open(tex).point(lambda v: int(255 - (255 - v) * k)).save(tex)
    tint = [float(v) for v in hc / 255.0]
    head = [dict(id=name + "_ghair", name="Hair", part="Head", texture="hair.png", tint=tint, **hair_mesh(spec))]
    fall = fall_mesh(spec)
    if fall:
        head.append(dict(id=name + "_gfall", name="HairFall", part="Torso", texture="hair.png", tint=tint, **fall))
    av["accessories"] = head + av["accessories"]
    for i, (part, mg, col, _k) in enumerate(mesh_accessories(spec)):
        av["accessories"].append(dict(id="%s_m%d" % (name, i), name="Gear%d" % i, part=part, texture=None,
                                      tint=[float(v) for v in hexc(col) / 255.0], **mg))
    json.dump(av, open(os.path.join(out, "avatar.json"), "w"))
    print("built", name, "hair", spec["ng_hair"][0], "acc", len(av["accessories"]), flush=True)


def mesh_check(name, spec):
    """gr_cast 검사에서, 몸 면과 나란한 메시는 같은 쪽을 보는 면(실제로 겹쳐 보이는 면)만 셈. 몸 속에 묻힌 뒷면은 뺌."""
    ph, pa = GR.hair_mesh, GR.mesh_accessories
    GR.hair_mesh, GR.mesh_accessories = hair_mesh, mesh_accessories
    try:
        bad = [b for b in GR.mesh_check(name, spec) if b[0] != "surface_parallel"]
    finally:
        GR.hair_mesh, GR.mesh_accessories = ph, pa
    for i, (part, mg, col, _k) in enumerate(mesh_accessories(spec)):
        V, N = np.array(mg["verts"]), np.array(mg["normals"])
        if part == "Head":
            sd, gn = np.array([ng_hair.sdf_head(v) for v in V]), np.array([ng_hair.grad(v) for v in V])
        else:
            h = GR.BODY[part]
            sd, gn = GR._sdf_box_np(V, h), np.array([GR._box_grad(v, h) for v in V])
        hid = np.zeros(len(V), bool)                             # 옷 상자 속에 완전히 묻혀 안 보이는 점은 뺌
        for q, boxes, _c in spec["extras"]:
            for b in boxes if q == part else ():
                hid |= (np.abs(V - np.array(b[:3])) < np.array(b[3:]) / 2 - 0.02).all(1)
        k = int((~hid & (np.abs(sd) < 0.05) & ((N * gn).sum(1) > math.cos(math.radians(30)))).sum())
        if k > 2:
            bad.append(("surface_parallel", part, i, col, k))
    return bad


def _solids(spec):
    """몸통 좌표의 몸·옷 상자 (몸통과 팔. 팔은 내린 자세)."""
    out = [("Torso", (0, 0, 0, 2, 2, 1))] + [(a, (sx * 1.5, 0, 0, 1, 2, 1)) for a, sx in zip(ARMS, (-1, 1))]
    off = {"Torso": 0.0, "Left Arm": -1.5, "Right Arm": 1.5}
    for part, boxes, _c in spec["extras"]:
        if part in off:
            out += [(part, (b[0] + off[part],) + tuple(b[1:])) for b in boxes]
    return out


def side_check(spec, lim=0.02):
    """몸통 상자와 팔 상자(내린 자세)의 앞·뒤 면이 거의 같은 깊이로 나란히 겹쳐 반짝일 곳. 다른 색일 때만 문제라 색도 봄."""
    ex = [(p, b, c) for p, bs, c in spec["extras"] for b in bs]
    bad = []
    for p, b, c in ex:
        for q, d, e in ex:
            if p != "Torso" or q not in ARMS or c == e:
                continue
            dx = -1.5 if q == ARMS[0] else 1.5
            ov = all(abs(b[i] - d[i] - (dx if i == 0 else 0)) < (b[i + 3] + d[i + 3]) / 2 - 1e-3 for i in (0, 1))
            for s in (-1, 1):
                g = abs((b[2] + s * b[5] / 2) - (d[2] + s * d[5] / 2))
                if ov and g < lim:
                    bad.append(("side_parallel", q, c, e, round(g, 3)))
    return bad


def hair_dig_check(spec, yaw=(-25, 0, 25), nod=(-12, 0, 12), tol=0.035):
    """머리카락 꼭짓점이 몸·옷 상자 속으로 tol 넘게 들어간 수. 고개를 돌리고 끄덕여 가며 셈."""
    bad = []
    st = spec["ng_hair"][0].replace("dad_beard", "dad_short")   # 턱수염은 턱과 함께 깃 속에 들어가는 게 맞아서 뺌
    H = np.array(dr_hair.hair(st, spec["seed"])["verts"]) - NECK
    sets = []
    for a in yaw:
        for b in nod:
            ca, sa, cb, sb = (f(math.radians(v)) for v in (a, b) for f in (math.cos, math.sin))
            Rx = np.array([[1, 0, 0], [0, cb, -sb], [0, sb, cb]])
            Ry = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]])
            sets.append(("yaw%d nod%d" % (a, b), H @ (Ry @ Rx).T + np.array([0, 1.0, 0])))
    fall = fall_mesh(spec)
    if fall:
        sets.append(("fall", np.array(fall["verts"])))
    for tag, V in sets:
        for part, (cx, cy, cz, w, h, d) in _solids(spec):
            q = np.minimum.reduce([w / 2 - abs(V[:, 0] - cx), h / 2 - abs(V[:, 1] - cy), d / 2 - abs(V[:, 2] - cz)])
            k = int((q > tol).sum())
            if k:
                bad.append(("hair_dig", tag, part, k, round(float(q.max()), 3)))
    return bad


if __name__ == "__main__":
    eng = sys.argv[1]
    if eng == "--check":
        nbad = 0
        names = sys.argv[2:] or list(DR_CAST)
        for n in names:
            s = DR_CAST[n]
            for b in check_gaps(s) + mesh_check(n, s) + side_check(s) + hair_dig_check(s):
                nbad += 1
                print(n, b)
        print("check:", len(names), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in (sys.argv[2:] or list(DR_CAST)):
        build(eng, n, DR_CAST[n])
