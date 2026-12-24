# -*- coding: utf-8 -*-
"""32편 "레벨이 거꾸로 내려가는 용사" 주요 인물. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·만화·애니의 인물, 옷, 문양을 따르지 않음. 몸·옷 칠하기·검사는 pk_cast(28편)와 kw_cast(31편)를 그대로 쓰고 갑옷, 망토, 제빵 모자, 비녀만 더함.
    python make_faces_rb.py <engine_root> lv:hero,bami,gran,elder,maou,extra
    python lv_cast.py <engine_root> [name ...]   /   python lv_cast.py --check [name ...]
마왕과 마을 사람들은 lv_cast_b.py (머리 함수를 갈아 끼우므로 한 프로세스에서 함께 불러오지 말 것).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pk_cast as PK  # noqa: E402
import lv_hair  # noqa: E402

DR, MU, CV, GP = PK.DR, PK.MU, PK.CV, PK.GP
Q, BTN, prism, tube, loft, smooth = PK.Q, PK.BTN, PK.prism, PK.tube, PK.loft, PK.smooth
ARMS, LEGS = PK.ARMS, PK.LEGS
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = lv_hair

WHITE, WHITE_D, CRIMSON, CRIMSON_D, GOLD = "#F2F0EA", "#DAD8D2", "#C23B4A", "#9A2A38", "#E8B23C"
OLD_WHITE, OLD_WHITE_D, OLD_CRIMSON, OLD_CRIMSON_D, OLD_GOLD = "#CFCBC2", "#B5B0A5", "#A5505A", "#84404A", "#B79A5C"
NAVY, NAVY_D, BOOT, BOOT_D = "#2C3A66", "#202B4E", "#7A4C2E", "#553320"
BLOND, BLOND_D, CREAM, CREAM_D = "#F2B632", "#C98A1E", "#FAF0DA", "#E5D5B2"


# ------------------------------------------------------------------ 메시 부품
def lathe_y(prof, c=(0, 0, 0), tilt=(0.0, 0.0), nu=64, sq=2.0, rz=1.0):
    """y 축을 도는 닫힌 회전체. prof: 축에서 시작해 축에서 끝나는 (반지름, y). tilt: (앞뒤, 옆) 기울기(도). sq: 2 = 원, 클수록 네모."""
    V, F, m = [], [], len(prof)
    for i in range(nu):
        a = 2 * math.pi * i / nu
        k = (abs(math.cos(a)) ** sq + abs(math.sin(a)) ** sq) ** (-1 / sq)
        V += [(r * k * math.sin(a), y, -r * rz * k * math.cos(a)) for r, y in prof]
    for i in range(nu):
        for j in range(m - 1):
            a, b, c_, d = i * m + j, ((i + 1) % nu) * m + j, ((i + 1) % nu) * m + j + 1, i * m + j + 1
            F += [[a, b, c_], [a, c_, d]]
    if sum(np.dot(V[f[0]], np.cross(V[f[1]], V[f[2]])) for f in F) < 0:
        F = [f[::-1] for f in F]
    p, q = (math.radians(t) for t in tilt)
    R = np.array([[math.cos(q), -math.sin(q), 0], [math.sin(q), math.cos(q), 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
    return DR._finish(np.array(V) @ R.T + np.array(c, float), F)


def band(arms, y, h, col, w=1.13):
    """팔을 두르는 띠. 몸통 쪽 면은 팔 옆면 바로 안에서 멈춰, 팔을 들 때 옷 앞면을 파고들지 않음."""
    i = 0.45 if w < 1.2 else 0.4                                 # 겹쳐 감은 띠끼리 안쪽 면이 같은 자리에 오지 않게
    return [(a, [((-1 if a == ARMS[0] else 1) * (w / 2 - i) / 2, y, 0, w / 2 + i, h, w)], col) for a in arms]


def pads(col, trim):
    """작은 어깨판: 팔 윗머리만 살짝 덮는 둥근 네모 뚜껑 + 테. 팔을 따라 움직이고 몸통 쪽으로는 나오지 않음."""
    out = []
    for a, s in zip(ARMS, (-1, 1)):
        prof = [(0.0, 0.74), (0.585, 0.74)] + [(0.37 + 0.245 * math.cos(q), 0.912 + 0.222 * math.sin(q)) for q in np.linspace(0, math.pi / 2, 12)] + [(0.0, 1.136)]

        def clip(m, x=-0.44):
            """몸통 쪽은 팔 옆면 안에서 자름."""
            V = np.array(m["verts"])
            V[:, 0] = np.maximum(V[:, 0] * s, x) * s
            return DR._finish(V, m["faces"])
        cap = clip(lathe_y(prof, (s * 0.04, 0, 0), sq=5.0))
        rim = clip(tube([(s * 0.04 + 0.6 * k * math.sin(t), 0.755, -0.6 * k * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)
                         for k in [(abs(math.cos(t)) ** 5 + abs(math.sin(t)) ** 5) ** -0.2]], 0.055, True, 14), -0.39)
        out += [(a, (lambda m=cap: m), col, "plain"), (a, (lambda m=rim: m), trim, "plain")]
    return out


def cape(col, torn=False, nu=72, nv=26, th=0.06):
    """허리까지 오는 짧은 망토: 등 뒤로 굵은 주름이 지며 아래로 갈수록 뒤로 뜸. torn: 해진 끝."""
    def tear(u):
        if not torn:
            return 0.03 * math.cos(3 * math.pi * u)
        saw = lambda x, w: abs((x / w) % 1.0 - 0.5) * 2
        return 0.13 * saw(u + 0.13, 0.37) + 0.1 * saw(u, 0.61) + (0.2 * max(0.0, 1 - abs(u + 0.42) / 0.11)) + (0.15 * max(0.0, 1 - abs(u - 0.55) / 0.09))
    V, F, n = [], [], nv + 1
    for side in (0, 1):                                          # 0 바깥(뒤), 1 안쪽
        for i in range(nu + 1):
            u = -1 + 2 * i / nu
            yb = -0.9 + tear(u)
            for j in range(n):
                v = j / nv
                z = 0.74 + 0.03 * math.sin(math.pi * v) + 0.17 * v ** 1.5 + (0.012 + 0.04 * v) * math.cos(4.5 * math.pi * u) - (0.05 * u * u) - th * side
                V.append(((0.84 + 0.13 * v) * u, 1.05 + (yb - 1.05) * v, z))
    o = (nu + 1) * n
    for i in range(nu):
        for j in range(nv):
            a, b, c, d = i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1
            F += [[a, c, b], [a, d, c], [o + a, o + b, o + c], [o + a, o + c, o + d]]
    rim = [i * n for i in range(nu + 1)] + [nu * n + j for j in range(1, n)] + [i * n + nv for i in range(nu - 1, -1, -1)] + [j for j in range(nv - 1, 0, -1)]
    for p, q in zip(rim, rim[1:] + rim[:1]):
        F += [[p, q, o + q], [p, o + q, o + p]]
    if sum(np.dot(V[f[0]], np.cross(V[f[1]], V[f[2]])) for f in F) < 0:
        F = [f[::-1] for f in F]
    m = DR._finish(V, F)
    collar = DR.ring_tube(DR._neck_path(0.7, 0.6, 0.99, 1.08), lambda a, b: (0.12 + 0.03 * (0.5 - 0.5 * math.cos(a)), 0.1 + 0.03 * (0.5 - 0.5 * math.cos(a))))
    return [("Torso", lambda: m, col, "plain"), ("Torso", lambda: collar, col, "plain")]


CHEST = [(-1.04, 1.04), (-0.42, 1.04), (0.0, 0.7), (0.42, 1.04), (1.04, 1.04), (1.04, 0.02), (0.0, -0.26), (-1.04, 0.02)]


def armor(white, white_d, gold):
    """흰 가슴 갑옷: 등판, 가슴판(아래가 뾰족한 둥근 산 모양), 배판, 허리띠. -> (상자, 메시)"""
    ex = [("Torso", [(0, 0.1, 0.17, 2.1, 1.88, 0.86)], white), ("Torso", [(0, -0.4, -0.4, 2.2, 0.9, 0.5)], white_d), ("Torso", [(0, -0.9, 0, 2.28, 0.22, 1.42)], BOOT)]
    edge = tube([(-1.06, 0.03, -0.72), (-0.5, -0.12, -0.735), (0.0, -0.26, -0.74), (0.5, -0.12, -0.735), (1.06, 0.03, -0.72)], 0.065, False, 14)
    neck = tube([(-0.44, 1.03, -0.71), (-0.22, 0.86, -0.73), (0.0, 0.69, -0.74), (0.22, 0.86, -0.73), (0.44, 1.03, -0.71)], 0.055, False, 14)
    drop = prism([(0, 0.02), (0.15, 0.24), (0, 0.46), (-0.15, 0.24)], -0.8, -0.7)
    buckle = prism([(-0.2, -1.0), (0.2, -1.0), (0.2, -0.8), (-0.2, -0.8)], -0.79, -0.66)
    return ex, [("Torso", lambda: prism(CHEST, -0.74, -0.2), white, "plain"), ("Torso", lambda: DR.join(edge, neck), gold, "plain"), ("Torso", lambda: drop, gold, "plain"), ("Torso", lambda: buckle, gold, "plain")]


def boots(col, dark):
    return DR.cuffs(LEGS, -0.71, 0.62, col, 1.13) + DR.cuffs(LEGS, -0.4, 0.17, dark, 1.23)


def bracers(col, gold, arms=ARMS):
    return band(arms, -0.33, 0.44, col) + band(arms, -0.13, 0.12, gold, 1.26) + band(arms, -0.53, 0.12, gold, 1.26)


def bandage(arm):
    """팔에 겹겹이 감은 붕대 (폭이 다른 띠가 번갈아 겹침)."""
    return [b for k, (w, c) in enumerate(((1.13, "#EFE6D0"), (1.26, "#E2D6BA")) * 2) for b in band([arm], 0.02 - 0.17 * k, 0.19, c, w)]


def scars():
    """가슴 화면 왼쪽의 금 간 자국과 넓은 긁힌 자국."""
    crack = [(0.62, 0.86), (0.5, 0.62), (0.66, 0.46), (0.5, 0.2)]
    w = 0.045
    poly = [(x - w * (0.4 if i in (0, 3) else 1), y) for i, (x, y) in enumerate(crack)] + [(x + w * (0.4 if i in (0, 3) else 1), y) for i, (x, y) in reversed(list(enumerate(crack)))]
    twig = [(0.6, 0.5), (0.82, 0.36), (0.8, 0.29), (0.57, 0.42)]
    cut = [[(-0.82, 0.68), (-0.56, 0.57), (-0.32, 0.38), (-0.6, 0.49)], [(-0.9, 0.38), (-0.72, 0.31), (-0.54, 0.16), (-0.75, 0.24)]]
    return [("Torso", lambda: DR.join(prism(poly, -0.79, -0.7), prism(twig, -0.79, -0.7)), "#5E5A55", "plain"), ("Torso", lambda: DR.join(*[prism(p, -0.785, -0.7) for p in cut]), "#A9A498", "plain")]


# ------------------------------------------------------------------ 가온
def mane(style):
    """짙은 결 + 얼굴 옆 땋은 한 가닥과 진홍 매듭."""
    e = np.array(lv_hair.SIDE_BRAID[-1])
    return [("Head", lambda: lv_hair.hair(style + "_deep", 321), BLOND_D, "hair"), ("Head", lambda: {k: v for k, v in lv_hair.side_braid().items() if k != "end"}, BLOND, "hair"),
            ("Head", lambda: DR.ball(e + [0, 0.0, 0], (0.092, 0.07, 0.092), 24, 14), CRIMSON, "grass")]


def hero(old=False):
    w, wd, g, c, cd = (OLD_WHITE, OLD_WHITE_D, OLD_GOLD, OLD_CRIMSON, OLD_CRIMSON_D) if old else (WHITE, WHITE_D, GOLD, CRIMSON, CRIMSON_D)
    ex, ms = armor(w, wd, g)
    style = "lion_mane_old" if old else "lion_mane"
    ex = ex + boots(BOOT, BOOT_D) + (bracers(w, g, ARMS[:1]) + bandage(ARMS[1]) if old else bracers(w, g))
    ms = ms + pads(w, g) + cape(c, old) + (scars() if old else []) + mane(style)
    return Q("#F8D9BA", (style, BLOND), 321, 1.0, ex, ms, ((-0.4, NAVY), (-0.86, BOOT), (-2, BOOT_D)), 0.45, kind="vest", main=w, inner=NAVY_D, belt=BOOT, arm=NAVY)


def vest_front(col, z=-0.65):
    """V 목선 조끼 앞판 (가운데가 여며짐)."""
    return prism([(0.0, 0.24), (0.46, 1.07), (1.015, 1.07), (1.015, -0.92), (-1.015, -0.92), (-1.015, 1.07), (-0.46, 1.07)], z, -0.2)


def hero_home():
    ex = [("Torso", [(0, 0.08, 0.2, 2.04, 2.0, 0.9)], CRIMSON), ("Torso", [(0, -0.89, 0, 2.12, 0.16, 1.5)], CRIMSON_D), ("Torso", [(0, -0.32, -0.6, 0.16, 1.06, 0.2)], CRIMSON_D)]
    ex += band(ARMS, -0.06, 0.24, CREAM_D, 1.18) + boots("#6A4128", "#4A2C1A")
    ms = MU.flaps(CREAM, z=-0.79, x0=0.05) + [("Torso", lambda: vest_front(CRIMSON), CRIMSON, "plain")]
    ms += [("Torso", BTN(0, y, 0.085, -0.72), GOLD, "plain") for y in (0.04, -0.3, -0.64)] + mane("lion_mane")
    return Q("#F8D9BA", ("lion_mane", BLOND), 321, 1.0, ex, ms, ((-0.4, "#8A6138"), (-0.86, "#6A4128"), (-2, "#4A2C1A")), 0.45, kind="vest", main=CRIMSON, inner=CREAM, belt="#8A6138", arm=CREAM, sleeve=-0.06)


# ------------------------------------------------------------------ 밤이
def baker_hat(col="#FFF8E8", band="#E9DCC0"):
    """작고 납작한 제빵 모자: 낮은 띠 + 폭신하게 부푼 납작한 윗부분."""
    t, c = (7, -6), (0.03, 0.6, 0.03)
    b = lathe_y([(0.0, 0.0), (0.47, 0.0), (0.5, 0.03), (0.5, 0.17), (0.0, 0.17)], c, t)
    puff = lathe_y([(0.0, 0.13), (0.46, 0.13)] + [(0.46 + 0.12 * math.cos(q), 0.25 + 0.115 * math.sin(q)) for q in np.linspace(-math.pi / 2, math.pi / 2, 14)] + [(0.24, 0.39), (0.0, 0.4)], c, t)
    return [("Head", lambda: puff, col, "grass"), ("Head", lambda: b, band, "grass")]


def bread(cx=0.0, cy=-0.02):
    """앞치마의 둥근 빵 그림 (글자 없음)."""
    loaf = prism([(cx + 0.3 * math.cos(t), cy + (0.2 if math.sin(t) > 0 else 0.13) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)], -0.77, -0.66)
    cuts = DR.join(*[prism([(cx + x - 0.035, cy - 0.02), (cx + x + 0.02, cy - 0.02), (cx + x + 0.055, cy + 0.12), (cx + x, cy + 0.12)], -0.815, -0.72) for x in (-0.15, -0.01, 0.13)])
    return [("Torso", lambda: loaf, "#D98E3F", "plain"), ("Torso", lambda: cuts, "#F6D79A", "plain")]


def bami(big=False):
    S, SD, A, AD, P_ = ("#6FB7A6", "#4F9586", "#FBEFD2", "#E3D0A2", "#6B5A4A") if big else ("#86C5EE", "#5F9FCB", "#FBEFD2", "#E3D0A2", "#7A6A5C")
    ex = [("Torso", [(0, -0.23, -0.6, 1.5, 1.46, 0.14)], A), ("Torso", [(0, -0.6, 0, 2.14, 0.18, 1.22)], AD), ("Torso", [(s * 0.5, 0.76, 0, 0.24, 0.62, 1.22) for s in (-1, 1)], AD)]
    ex += [(l, [(-s * 0.06, 0.58, -0.62, 0.76, 0.76, 0.12)], A) for l, s in zip(LEGS, (-1, 1))]
    ex += MU.sleeves(S, SD, 0.02, 1.13, 0.2)
    ms = baker_hat() + [("Torso", lambda: DR.ring_tube(DR._neck_path(0.64, 0.53, 1.0, 1.06), lambda a, b: (0.1, 0.09)), SD, "plain")] + (bread() if big else [])
    return Q("#F7D2B0", ("mop", "#7B4526"), 322 + big, 0.74 if big else 0.62, ex, ms, ((-0.6, P_), (-0.86, "#B4653A"), (-2, "#F0E6D2")), 0.55, kind="vest", main=S, inner=S, belt=S, arm=S, sleeve=0.02)


# ------------------------------------------------------------------ 할머니, 촌장
def hairpin():
    """머리 뭉치를 가로지르는 굵은 나무 비녀."""
    c = lv_hair.bun_center() + np.array([0, 0.03, 0])
    d = np.array([1.0, 0.16, -0.06])
    d /= np.linalg.norm(d)
    bar = loft([c + d * t for t in (-0.52, -0.46, 0.0, 0.42, 0.47)], (0.03, 0.05, 0.055, 0.06, 0.06), 16)
    return [("Head", lambda: DR.join(bar, DR.ball(c + d * 0.52, 0.095, 24, 16)), "#8A5230", "grass")]


def gran():
    G, GD, SH = "#4E8A54", "#376A3E", "#F5EBD4"
    ex = [("Torso", [(0, 0.08, 0.2, 2.04, 2.0, 0.9)], G), ("Torso", [(0, -0.74, 0, 2.14, 0.24, 1.4)], "#6A4128")]
    ex += band(ARMS, -0.3, 0.24, "#E0D0A8", 1.18) + DR.cuffs(LEGS, -0.7, 0.5, "#5E3E28", 1.13) + [("Torso", [(s * 0.6, -0.3, -0.68, 0.46, 0.42, 0.12) for s in (-1, 1)], GD)]
    ms = [("Torso", lambda: vest_front(G), G, "plain"), ("Torso", lambda: prism([(-0.2, -0.88), (0.2, -0.88), (0.2, -0.6), (-0.2, -0.6)], -0.78, -0.64), GOLD, "plain")]
    ms += [("Torso", lambda: DR.ring_tube(DR._neck_path(0.64, 0.53, 1.0, 1.06), lambda a, b: (0.11, 0.1)), "#D9694A", "plain")] + hairpin()
    return Q("#F0C8A2", ("top_bun", "#CDD0D7"), 323, 0.80, ex, ms, ((-0.46, "#8A6442"), (-0.88, "#5E3E28"), (-2, "#3F2919")), 0.55, kind="vest", main=G, inner=SH, belt="#6A4128", arm=SH, sleeve=-0.3)


def elder():
    O, OD = "#C99A4A", "#A0742E"
    ex = MU.sleeves(O, OD, -0.56, 1.13, 0.22) + DR.skirt_tail(O, OD, -0.56) + [("Torso", [(0, -0.56, 0, 2.14, 0.24, 1.3)], "#6E4A2C")]
    s = DR.P("#EBC19A", ("elder_beard", "#F3F2EE"), 324, height=0.90, extras=ex, light=0.35, kind="robe", main=O, trim=OD, inner="#F3E6C6", belt=O, pants=OD, shoe="#5E3E28", boot_y=-0.66,
             meshes=[("Torso", lambda: DR.ring_tube(DR._neck_path(0.66, 0.55, 0.98, 1.06), lambda a, b: (0.1, 0.1)), OD, "plain")])
    return dict(s, pkhat=("band", "#7A5134", "#5C3A24"))


LV_CAST = {"lv_hero": hero(), "lv_hero_old": hero(True), "lv_hero_home": hero_home(), "lv_bami": bami(), "lv_bami_big": bami(True), "lv_gran": gran(), "lv_elder": elder()}


def build(eng, name, cast=None):
    """따로 색을 입힌 머리카락에도 머릿결 텍스처를 입힘 (PK.build)."""
    PK.PK_CAST = dict(PK.PK_CAST, **(cast or LV_CAST))
    PK.build(eng, name)


def check(name):
    """면 겹침. 용사의 짙은 결은 같은 머리를 가닥별로 나눈 것이라 머리끼리의 검사는 뺌. 촌장 수염은 턱과 함께 깃 위로 내려오므로 머리만 봄."""
    s = LV_CAST[name]
    st, col = s["ng_hair"]
    hair_k = [i for i, m in enumerate(DR.mesh_accessories(s)) if m[3] == "hair"]
    bad = DR.check_gaps(s) + DR.side_check(s) + DR.hair_dig_check(dict(s, ng_hair=("elder_beard0", col)) if st == "elder_beard" else s)
    for b in DR.mesh_check(name, s):
        if b[0] == "hair_touch" and b[1] in hair_k or b[0] == "mesh_parallel" and b[2] in hair_k and b[3] in hair_k or b[0] == "surface_parallel" and b[1] == "Head" and b[2] in hair_k:
            continue
        bad.append(b)
    return bad


if __name__ == "__main__":
    names = sys.argv[2:] or list(LV_CAST)
    if sys.argv[1] == "--check":
        nbad = 0
        for n in names:
            for b in check(n):
                nbad += 1
                print(n, b)
        print("check:", len(names), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in names:
        build(sys.argv[1], n)
