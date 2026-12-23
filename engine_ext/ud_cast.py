# -*- coding: utf-8 -*-
"""30편 "드래곤을 중고로 샀어요" 인물. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·애니·영화의 인물·로고·의상을 따르지 않음. 몸·옷 칠하기·모자 틀·검사는 pk_cast(28편)를 그대로 쓰고
비행 안경, 짧은 망토, 요리사 모자, 마법사 모자, 투구 같은 새 부품만 더함. 표정은 새로 리빌딩한 세트만:
    python make_faces_rb.py <engine_root> ud:narae,sebin,extra
    python ud_cast.py <engine_root> [name ...]   /   python ud_cast.py --check [name ...]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pk_cast as PK  # noqa: E402
import ud_hair  # noqa: E402

DR, MU, CV, GP = PK.DR, PK.MU, PK.CV, PK.GP
Q, BTN, prism, tube, loft, smooth, shade_hex = PK.Q, PK.BTN, PK.prism, PK.tube, PK.loft, PK.smooth, PK.shade_hex
ARMS, LEGS, _ss = PK.ARMS, PK.LEGS, PK._ss
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = ud_hair

CREAM, CREAM_D, RED, RED_D, NAVY, NAVY_D = "#FBF1DA", "#E8D8B4", "#E2503F", "#B93A2E", "#2C4270", "#1F3054"
BROWN, BROWN_D, GOLD, GOLD_D, WHITE, WHITE_D = "#8A5732", "#5E3A22", "#F2B93A", "#C78A24", "#FAFAF7", "#DADDE4"
SKY, SKY_TIP, OLIVE = "#6EC1F2", "#4AA0DF", "#5F6B34"


# ------------------------------------------------------------------ 메시 부품
def _solid(V, F):
    """바깥을 보게 뒤집어 마무리."""
    W = np.array(V, float)
    if sum(np.dot(W[f[0]], np.cross(W[f[1]], W[f[2]])) for f in F) < 0:
        F = [f[::-1] for f in F]
    return DR._finish(V, F)


def revolve(prof, nu=64, tilt=0.0, c=(0, 0, 0), wob=None, axis="y"):
    """(반지름, 높이) 닫힌 단면을 돌린 회전체. wob(각, 높이비율) = 반지름 배율. axis z = 앞(-z)으로 볼록."""
    V, F, m, a = [], [], len(prof), math.radians(tilt)
    hs = [p[1] for p in prof]
    h0, h1 = min(hs), max(hs)
    for i in range(nu):
        t = 2 * math.pi * i / nu
        for r, y in prof:
            r = max(r, 0.002) * (wob(t, (y - h0) / (h1 - h0)) if wob else 1.0)
            p = np.array([r * math.sin(t), y, -r * math.cos(t)]) if axis == "y" else np.array([r * math.sin(t), r * math.cos(t), -y])
            V.append((c[0] + p[0], c[1] + p[1] * math.cos(a) - p[2] * math.sin(a), c[2] + p[1] * math.sin(a) + p[2] * math.cos(a)))
    for i in range(nu):
        for j in range(m - 1):
            p, q = i * m, ((i + 1) % nu) * m
            F += [[p + j, q + j, q + j + 1], [p + j, q + j + 1, p + j + 1]]
    return _solid(V, F)


def goggles(off=0.128):
    """이마 위로 올려 쓴 비행 안경: 가죽 끈, 금빛 둥근 테 두 개, 도톰한 유리. 앞머리 끝과 눈썹보다 위."""
    R = 0.6 + off
    y = lambda a: 0.565 - 0.19 * (0.5 - 0.5 * math.cos(a))
    strap = DR.ring_tube(lambda a: np.array([R * math.sin(a), y(a), -R * math.cos(a)]), lambda a, b: (0.04, 0.075), 72, 16)
    rims, glass = [], []
    for s in (-1, 1):
        a = s * 0.3
        c = (math.sin(a) * (R + 0.01), 0.625, -math.cos(a) * (R + 0.01))
        for prof, out in (([(0.0, -0.06), (0.185, -0.06), (0.2, -0.04), (0.2, 0.06), (0.185, 0.085), (0.16, 0.085), (0.15, 0.06), (0.15, -0.02), (0.0, -0.02)], rims),
                          ([(0.0, 0.025), (0.175, 0.025), (0.175, 0.045), (0.12, 0.075), (0.06, 0.088), (0.0, 0.092)], glass)):
            m = revolve(prof, 40, 0, (0, 0, 0), axis="z")
            V = np.array(m["verts"])
            t, u = -a, math.radians(24)                                # 바깥을 보게 돌리고 살짝 위를 봄
            Rx = np.array([[1, 0, 0], [0, math.cos(u), -math.sin(u)], [0, math.sin(u), math.cos(u)]])
            Ry = np.array([[math.cos(t), 0, math.sin(t)], [0, 1, 0], [-math.sin(t), 0, math.cos(t)]])
            out.append(DR._finish(V @ (Ry @ Rx).T + np.array(c), m["faces"]))
    bridge = loft([(-0.08, 0.625, -R - 0.03), (0.0, 0.63, -R - 0.035), (0.08, 0.625, -R - 0.03)], (0.035, 0.035, 0.035), 12)
    return strap, DR.join(*rims, bridge), DR.join(*glass)


def hair_tie():
    """포니테일을 묶은 도톰한 흰 끈."""
    c, n = ud_hair.PONY_TIE + ud_hair.PONY_N * 0.1, ud_hair.PONY_N
    u = np.array([1.0, 0, 0])
    v = np.cross(n, u)
    return DR.ring_tube(lambda a: c + (u * math.cos(a) + v * math.sin(a)) * 0.165, lambda a, b: (0.065, 0.085), 44, 16)


def short_vest(col, dark):
    """앞을 연 짧은 조끼 (허리 위까지): 좌우 앞판 + 등판 + 도톰한 아랫단."""
    out = [("Torso", [(s * 0.77, 0.27, 0, 0.6, 1.36, 1.22)], col) for s in (-1, 1)] + [("Torso", [(0, 0.23, 0.33, 1.94, 1.34, 0.66)], col)]
    return out + [("Torso", [(s * 0.77, -0.42, -0.12, 0.7, 0.16, 1.12)], dark) for s in (-1, 1)] + [("Torso", [(0, -0.44, 0.33, 1.9, 0.14, 0.76)], dark)]


def cape_mesh(L=1.75, flare=0.3):
    """어깨에서 내려오는 짧은 망토. 팔이 지나가는 폭 안쪽이라 팔과 닿지 않음."""
    nu, nv, th = 44, 28, 0.09
    V, F = [], []
    for sd in (0, 1):
        for j in range(nv + 1):
            t = j / nv
            for i in range(nu + 1):
                u = 2 * i / nu - 1
                z = 0.63 + flare * t ** 1.4 + 0.06 * _ss(t, 0.12, 0.9) * (1 + math.cos(3 * math.pi * u + 0.6)) - 0.05 * u * u * (1 - t)
                V.append(((0.9 + 0.07 * _ss(t, 0.0, 0.2)) * u, 0.97 - L * t - 0.05 * t * u * u, z + (th if sd == 0 else 0)))
    s, B = nu + 1, (nu + 1) * (nv + 1)
    for j in range(nv):
        for i in range(nu):
            a = j * s + i
            F += [[a, a + s, a + s + 1], [a, a + s + 1, a + 1], [B + a, B + a + s + 1, B + a + s], [B + a, B + a + 1, B + a + s + 1]]
        for a, fl in ((j * s, 0), (j * s + nu, 1)):
            q = [[a, B + a, B + a + s], [a, B + a + s, a + s]]
            F += [f[::-1] for f in q] if fl else q
    for i in range(nu):
        for a, fl in ((i, 1), (nv * s + i, 0)):
            q = [[a, B + a, B + a + 1], [a, B + a + 1, a + 1]]
            F += [f[::-1] for f in q] if fl else q
    f = F[2 * nu * 4]
    if np.cross(np.subtract(V[f[1]], V[f[0]]), np.subtract(V[f[2]], V[f[0]]))[2] < 0:
        F = [g[::-1] for g in F]
    return DR._finish(V, F)


def collar(a0=0.12, b0=0.13):
    return DR.ring_tube(DR._neck_path(0.7, 0.58, 0.98, 1.1), lambda a, b: (a0, b0 + 0.05 * (0.5 - 0.5 * math.cos(a))))


def neck_ring():
    return DR.ring_tube(DR._neck_path(0.64, 0.53, 0.96, 1.05), lambda a, b: (0.12, 0.11))


def dot(x, y, z, r=0.1):
    return DR.ball((x, y, z), (r, r, r * 0.6), 22, 14)


# ------------------------------------------------------------------ 주인공 둘
def narae():
    ms = [("Head", lambda: ud_hair.hair("sky_tip", 321), SKY_TIP, "hair"), ("Head", hair_tie, WHITE, "grass")]
    ms += [("Head", (lambda i=i: goggles()[i]), c, "grass") for i, c in enumerate((BROWN, GOLD, "#BFE9F5"))]
    ms += [("Torso", neck_ring, CREAM_D, "plain")] + [("Torso", (lambda s=s: dot(s * 0.6, -0.12, -0.63, 0.1)), GOLD, "grass") for s in (-1, 1)]
    ex = short_vest(RED, RED_D) + DR.cuffs(ARMS, 0.1, 0.2, CREAM_D, 1.16) + DR.cuffs(LEGS, 0.24, 0.16, NAVY_D, 1.14) + DR.cuffs(LEGS, -0.5, 0.18, BROWN_D, 1.16) + [("Torso", [(0, -0.88, 0, 2.12, 0.2, 1.12)], BROWN_D)]
    return Q("#F7D2B0", ("sky_pony", SKY), 321, 0.84, ex, ms, ((0.24, NAVY), (-0.5, "skin"), (-0.9, BROWN), (-2, "#3A2519")), 0.35,
             kind="cardi", main=CREAM, inner=CREAM, waist=NAVY, arm=CREAM, sleeve=0.1)


def sebin():
    ms = [("Torso", cape_mesh, NAVY, "grass"), ("Torso", collar, NAVY_D, "grass"), ("Torso", lambda: dot(0, 0.92, -0.7, 0.13), GOLD, "grass")]
    ms += [("Torso", (lambda s=s, y=y: dot(s * 0.34, y, -0.52, 0.105)), GOLD, "grass") for s in (-1, 1) for y in (0.42, 0.02, -0.38)]
    ex = DR.cuffs(ARMS, -0.54, 0.2, NAVY, 1.16) + [("Torso", [(0, -0.84, 0, 2.12, 0.22, 1.12)], NAVY_D), ("Torso", [(0, -0.84, -0.6, 0.44, 0.34, 0.12)], GOLD)] + DR.cuffs(LEGS, -0.34, 0.16, GOLD_D, 1.14)
    return Q("#FBDFC8", ("olive_sweep", OLIVE), 322, 0.88, ex, ms, ((-0.34, WHITE), (-0.92, NAVY), (-2, "#16203A")), 0.4,
             kind="hoodie", main=WHITE, trim=WHITE, inner=WHITE, arm=WHITE, sleeve=-0.6)


# ------------------------------------------------------------------ 모자 (pk_cast 의 모자 틀에 더함)
CHEF_RIM, HELM_RIM, WIZ_RIM, CAP_RIM = (0.42, 0.33, 0.24), (0.42, 0.24, -0.06), (0.42, 0.33, 0.24), (0.42, 0.33, 0.2)


def _band(rim, off, h):
    b = CV.ring_band(CV.rim_line(*rim), off, h=h)
    CV._fix_winding_outward(b)
    return PK._norm(b.mesh())


def chef_hat(off, col=WHITE, dark=WHITE_D):
    """요리사 모자: 곧은 띠 + 위에서 몽글하게 부푼 주름 천."""
    ri = 0.6 + off
    prof = [(ri - 0.04, 0.0), (ri + 0.02, 0.02), (ri + 0.12, 0.14), (ri + 0.16, 0.28), (ri + 0.1, 0.42), (ri - 0.08, 0.52), (0.36, 0.57), (0.0, 0.58), (0.0, 0.2), (ri - 0.06, 0.12), (ri - 0.04, 0.0)]
    puff = revolve(prof, 120, 7, (0, 0.62, 0.02), wob=lambda t, h: 1 + 0.045 * math.cos(9 * t) * _ss(h, 0.05, 0.4))
    return [(PK._crown(CV.rim_line(*CHEF_RIM), off, 0.0), col), (_band(CHEF_RIM, off + 0.05, 0.3), dark), (puff, col)]


def wizard_hat(off, col="#3B3F8F", star="#FFE08A"):
    """끝이 뒤로 구부러진 뾰족 모자: 넓은 챙 + 원뿔 + 앞 별."""
    rim = CV.rim_line(*WIZ_RIM)
    br, _ = PK._brim(rim, off, lambda a: 0.4, lambda a: 0.06 + 0.05 * math.cos(2 * a), lambda a: 0.22, th=0.08)
    r0, H = 0.6 + off + 0.02, 1.2
    prof = [(r0 - 0.06, 0.0), (r0, 0.0)] + [(r0 * (1 - q) ** 0.9 + 0.05 * q, H * q) for q in np.linspace(0.06, 0.97, 26)] + [(0.0, H), (0.0, 0.3), (r0 - 0.06, 0.12), (r0 - 0.06, 0.0)]
    V0 = revolve(prof, 72, 6, (0, 0.47, 0.0))
    V = np.array(V0["verts"])
    q = np.clip((V[:, 1] - 0.95) / 0.75, 0, 1)                     # 위쪽 절반이 뒤로, 옆으로 구부러짐
    V[:, 2] += 0.42 * q ** 2
    V[:, 0] += 0.14 * q ** 2
    V[:, 1] -= 0.16 * q ** 2
    cone = DR._finish(V, V0["faces"])
    zf = -(0.6 + off + 0.02)
    st = GP.star(0, 0.86, 0.15, zf + 0.09, zf + 0.3, 0.5)
    return [(br, col), (cone, col), (DR._finish(st["verts"], st["faces"]), star)]


def helm(off, col="#AEB7C4", dark="#7F8998", plume="#D8453A"):
    """기사 투구: 둥근 쇠 모자, 도톰한 테, 뒤로 넘어가는 붉은 깃털 장식."""
    P = smooth([(0, 0.72, -0.42), (0, 0.98, -0.2), (0, 1.1, 0.15), (0, 1.02, 0.52), (0, 0.72, 0.86), (0, 0.34, 1.02)], 26)
    pl = loft(P, [0.05 + 0.13 * math.sin(math.pi * (0.08 + 0.86 * q)) ** 0.8 for q in np.linspace(0, 1, 26)], 22)
    return [(PK._crown(CV.rim_line(*HELM_RIM), off + 0.02, 0.06), col), (_band(HELM_RIM, off + 0.075, 0.13), dark), (pl, plume)]


def cap(off, col="#3F7A57", dark="#2D5B40"):
    """상인의 도톰하고 납작한 모자 + 깃털."""
    ri = 0.6 + off
    prof = [(ri - 0.05, 0.0), (ri + 0.02, 0.0), (ri + 0.09, 0.07), (ri + 0.11, 0.17), (ri + 0.03, 0.29), (0.42, 0.37), (0.0, 0.39), (0.0, 0.05), (ri - 0.05, 0.0)]
    top = revolve(prof, 80, 8, (0.03, 0.56, 0.02))
    F = smooth([(-0.6, 0.6, -0.44), (-0.76, 0.86, -0.36), (-0.84, 1.14, -0.1), (-0.78, 1.34, 0.24)], 20)
    fe = loft(F, [0.03 + 0.1 * math.sin(math.pi * q) for q in np.linspace(0, 1, 20)], 16)
    return [(PK._crown(CV.rim_line(*CAP_RIM), off, 0.0), col), (_band(CAP_RIM, off + 0.05, 0.2), dark), (top, col), (fe, "#F4C64E")]


PK.HAT_FN.update(chef=(CHEF_RIM, chef_hat), wiz=(WIZ_RIM, wizard_hat), helm=(HELM_RIM, helm), cap=(CAP_RIM, cap))


# ------------------------------------------------------------------ 옛 주인 6명과 관중 2명
def tummy(rz=0.38):
    return DR.ball((0, -0.17, -0.33), (0.925, 0.77, rz), 44, 30)


def pads(col, dark):
    """두 겹 어깨 갑옷 (팔을 따라 움직임)."""
    return [(a, [(0, 0.86, 0, 1.2, 0.4, 1.2)], dark) for a in ARMS] + [(a, [(0, 1.12, 0, 1.34, 0.2, 1.34)], col) for a in ARMS]


def shawl():
    return DR.ring_tube(lambda a: np.array([0.82 * math.sin(a), 1.03 - 0.24 * max(0.0, math.cos(a)) ** 2, -0.62 * math.cos(a)]), lambda a, b: (0.11, 0.2))


def farmer():
    ex = DR.cuffs(ARMS, 0.0, 0.2, "#C9632E", 1.16)
    ms = [("Torso", tummy, "#5478A6", "grass"), ("Torso", neck_ring, "#D8433A", "plain")] + [("Torso", (lambda s=s: dot(s * 0.5, 0.42, -0.55, 0.11)), GOLD, "grass") for s in (-1, 1)]
    return dict(Q("#DDA678", ("short_salt", "#6B4226"), 331, 1.0, ex, ms, ((-0.5, "#5478A6"), (-0.92, "#6E5A3C"), (-2, "#33271A")), 0.5, kind="bib", main="#EE8A44", pants="#5478A6", arm="#EE8A44", sleeve=0.0), pkhat=("wide", "#E3BE72", "#B8483A"))


def chef():
    ex = DR.cuffs(ARMS, -0.5, 0.2, WHITE_D, 1.16) + [("Torso", [(0, -0.86, 0, 2.12, 0.22, 1.12)], "#C8453C")]
    ms = [("Torso", lambda: tummy(0.42), WHITE, "grass"), ("Torso", neck_ring, "#D8433A", "plain"), ("Head", GP.stache, "#2E2622", "grass")]
    ms += [("Torso", (lambda s=s, y=y, z=z: dot(s * 0.28, y, z, 0.085)), "#D8433A", "grass") for s in (-1, 1) for y, z in ((0.14, -0.7), (-0.24, -0.735))]
    return dict(Q("#F3C8A0", ("slick_back", "#2E2622"), 332, 0.98, ex, ms, ((-0.6, "#5C6270"), (-0.92, "#3A3F4B"), (-2, "#22252D")), 0.5, kind="hoodie", main=WHITE, trim=WHITE, inner=WHITE, arm=WHITE, sleeve=-0.56), pkhat=("chef",))


def granny():
    ex = DR.cuffs(ARMS, -0.5, 0.2, "#D9799A", 1.14) + DR.skirt_tail("#5F8FB8", "#456F96", -0.5)
    ms = [("Torso", shawl, "#8E72B8", "grass"), ("Head", MU.glasses, "#C78A24", "plain")]
    return Q("#EFC9A8", ("perm_round", "#E9E7EE"), 333, 0.80, ex, ms, ((-0.62, "#5F8FB8"), (-0.9, "#6B4A5E"), (-2, "#3A2833")), 0.2, kind="vest", main="#F2A0B8", inner="#FFF6E8", belt="#5F8FB8", arm="#F2A0B8")


def knight():
    ex = DR.cuffs(ARMS, -0.3, 0.6, "#8F99A8", 1.2) + [("Torso", [(0, -0.84, 0, 2.14, 0.24, 1.14)], "#6B4A30"), ("Torso", [(0, -0.84, -0.61, 0.42, 0.36, 0.12)], GOLD)] + DR.cuffs(LEGS, -0.1, 0.36, "#8F99A8", 1.16) + pads("#AEB7C4", "#8F99A8")
    ms = [("Torso", lambda: DR.ball((0, 0.2, -0.34), (0.9, 0.66, 0.36), 44, 30), "#AEB7C4", "grass"), ("Torso", collar, "#7F8998", "grass")]
    return dict(Q("#E2B083", ("wavy_short", "#7A3E22"), 334, 1.10, ex, ms, ((-0.4, "#4A5468"), (-2, "#7F8998")), 0.6, kind="hoodie", main="#C2CAD5", trim="#C2CAD5", inner="#C2CAD5", arm="#4A5468", sleeve=-0.68), pkhat=("helm",))


def merchant():
    ms = [("Torso", neck_ring, "#F4E3BC", "plain")]
    s = PK.coated("#C98F64", ("curtain_part", "#3A2A24"), 335, 1.04, "#A8456B", "#7E2F4E", GOLD, "#F6E8C8", "#5E3A22", "#5B4B3A", 0.5, meshes=ms, open_neck=True)
    return dict(s, pkhat=("cap",))


def wizard():
    ex = DR.cuffs(ARMS, -0.46, 0.3, "#C78A24", 1.24) + DR.skirt_tail("#3F4C9E", "#C78A24", -0.62) + [("Torso", [(0, -0.6, 0, 2.12, 0.2, 1.12)], "#C78A24")]
    return dict(Q("#F1CBA8", ("silver_braid", "#EDEFF5"), 336, 1.02, ex, [], ((-0.7, "#3F4C9E"), (-2, "#3A2A4E")), 0.2, kind="hoodie", main="#3F4C9E", trim="#3F4C9E", inner="#3F4C9E", arm="#3F4C9E", sleeve=-0.6), pkhat=("wiz",))


def fan_girl():
    ex = DR.cuffs(ARMS, 0.12, 0.2, "#E9B53A", 1.16) + GP.pleats("#F7CE55", "#E0A42E", -0.1) + [("Torso", [(0, -0.86, 0, 2.14, 0.2, 1.14)], "#E0A42E")]
    return Q("#F8D8BE", ("low_twins", "#E8743C"), 337, 0.82, ex, [("Torso", neck_ring, WHITE, "plain")], ((-0.4, "skin"), (-0.7, WHITE), (-0.9, "#C2503E"), (-2, "#6E2A22")), 0.3, kind="cardi", main="#F7CE55", inner="#F7CE55", waist="#E0A42E", arm="#F7CE55", sleeve=0.12)


def fan_boy():
    ex = DR.cuffs(ARMS, 0.02, 0.2, "#DDE9D2", 1.16)
    return Q("#B97B50", ("curly_crop", "#33241E"), 338, 0.94, ex, [("Torso", neck_ring, "#3E8E5A", "plain")], ((-0.56, "#6B5E8C"), (-0.92, "#E9E6DF"), (-2, "#8A8794")), 0.6, kind="stripe", main="#F6F6EC", stripe="#55A86B", belt="#6B5E8C", sleeve=0.02)


UD_CAST = {
    "ud_narae": narae(),
    "ud_sebin": sebin(),
    # 붕붕이의 옛 주인들: 농부, 요리사, 할머니, 기사, 상인, 마법사
    "ud_own0": farmer(), "ud_own1": chef(), "ud_own2": granny(), "ud_own3": knight(), "ud_own4": merchant(), "ud_own5": wizard(),
    # 대회 관중
    "ud_vil0": fan_girl(), "ud_vil1": fan_boy(),
}


def check(name):
    s = UD_CAST[name]
    dig = PK.hair_dig(s) if s["ng_hair"][0] != "sky_pony" else DR.hair_dig_check(s)
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(dig)


def build(eng, name):
    PK.PK_CAST = dict(PK.PK_CAST, **UD_CAST)
    PK.build(eng, name)


if __name__ == "__main__":
    names = sys.argv[2:] or list(UD_CAST)
    if sys.argv[1] == "--check":
        bad = 0
        for n in names:
            for b in check(n):
                bad += 1
                print(n, b)
        print("check:", len(names), "cast,", bad, "close faces")
        sys.exit(1 if bad else 0)
    for n in names:
        build(sys.argv[1], n)
