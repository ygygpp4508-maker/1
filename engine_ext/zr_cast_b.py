# -*- coding: utf-8 -*-
"""37편 "측정기가 고장 난 줄 알았다" 인물 둘째 묶음: 교장 선생님, 성 병사, 학생 넷. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·만화·영화의 인물·교복·문장을 따르지 않음 (상표·글자 없음). 몸·옷 칠하기·검사와 천 부품은 앞편 틀(fk_cast, wl_cast, pk_cast)을 불러 쓰고 고치지 않음.
    python make_faces_rb.py <engine_root> zr:yo,extra          (이 묶음은 zr_extra_*)
    python zr_cast_b.py <engine_root> [name ...]   /   python zr_cast_b.py --check [name ...]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fk_cast as A  # noqa: E402
import cv_cast as CV  # noqa: E402
import zr_hair_b  # noqa: E402

PK, DR, MU, GP, WL = A.PK, A.DR, A.MU, A.GP, A.WL
Q, loft, prism, cloth, smooth, BTN = A.Q, A.loft, A.prism, A.cloth, WL.smooth, A.BTN
ARMS, LEGS = A.ARMS, A.LEGS
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = zr_hair_b

SKY, SKY_D, CREAM, CREAM_D, NAVY, NAVY_D = "#7DBDE6", "#5A9DCB", "#FBF1DA", "#E9D9B4", "#2C3B66", "#212D50"
BRASS, BRASS_D, WHITE = "#D9A441", "#B07F2A", "#F4F3EF"
TEAL, TEAL_D = "#1E5E66", "#16474E"
hem = lambda lim: (lambda u, v: (1 if v > lim else 0, 0.0, 0.0))


def shoes(col, sole="#4A3428", y=-0.62):
    """낮은 신. 안쪽 면은 다리 속에서 멈춰 걸을 때 서로 파고들지 않음."""
    return [A.WL_foot(l, -0.97, y, 1.13, col, 0.44) for l in LEGS] + [A.WL_foot(l, -1.03, -0.86, 1.25, sole, 0.485) for l in LEGS]


# ------------------------------------------------------------------ 교장 선생님
def brows():
    """눈썹 자리에서 옆으로 길게 늘어진 흰 눈썹."""
    out = []
    for s in (-1, 1):
        P = [(s * 0.655 * math.sin(a), y, -0.655 * math.cos(a)) for a, y in ((0.13, 0.27), (0.3, 0.325), (0.5, 0.32), (0.72, 0.25), (0.86, 0.13), (0.92, 0.0))]
        out.append(loft(smooth(P, 30), list(np.interp(np.linspace(0, 1, 30), [0, 0.2, 0.6, 1], [0.028, 0.055, 0.05, 0.016])), 16))
    return DR.join(*out)


def stache():
    """입 위에 얹힌 몽실한 흰 콧수염 두 쪽."""
    out = []
    for s in (-1, 1):
        P = [(s * 0.67 * math.sin(a), y, -0.67 * math.cos(a)) for a, y in ((0.02, -0.125), (0.16, -0.135), (0.34, -0.17), (0.52, -0.25), (0.64, -0.36))]
        k = np.linspace(0, 1, 26)
        out.append(loft(smooth(P, 26), list(np.interp(k, [0, 0.35, 0.75, 1], [0.045, 0.062, 0.062, 0.03]) * (1 + 0.06 * np.sin(17 * k))), 16))
    return DR.join(*out)


def glasses(cx=0.225, R=0.15, y0=-0.005, t=0.026, half=True):
    """굵은 테 안경 (렌즈 면 없음). half: 윗변이 곧고 아래가 둥근 반달, 아니면 동그란 테. 다리는 옆머리에 붙어 들어감."""
    Z = 0.725

    def at(x, y):
        return [Z * math.sin(x / Z), y, -Z * math.cos(x / Z)]
    out = []
    for s in (-1, 1):
        arc = np.linspace(math.pi, 2 * math.pi, 28) if half else np.linspace(0, 2 * math.pi, 48, endpoint=False)
        L = [at(s * cx + R * math.cos(q), y0 + R * math.sin(q)) for q in arc] + ([at(s * cx + x, y0) for x in np.linspace(R, -R, 12)[1:-1]] if half else [])
        out.append(WL.tube(L, t, True))
        y = y0 if half else y0 + 0.04
        out.append(WL.tube([tuple(p) for p in smooth([at(s * (cx + R - 0.004), y), at(s * (cx + R + 0.08), y + 0.01), (s * 0.625, y + 0.03, -0.42), (s * 0.645, y + 0.04, -0.2), (s * 0.6, y + 0.04, 0.05)], 24)], t))
    g = cx - R
    y = y0 if half else y0 + 0.05
    out.append(WL.tube([at(x, y + 0.025 * (1 - (x / g) ** 2)) for x in np.linspace(-g, g, 7)], t))
    return DR.join(*out)


def head_master():
    ms = cloth("Torso", (TEAL, BRASS), y0=-1.16, y1=1.045, size=lambda v: (1.06 + 0.07 * v, 0.64 + 0.1 * v), n=8, fold=0.012, kf=9, nv=50)
    for a, p in zip(ARMS, (0.0, 1.2)):                            # 아래로 갈수록 넓어지는 소매
        ms += cloth(a, (TEAL, BRASS), y0=-0.6, y1=1.11, size=lambda v: (0.6 + 0.1 * v * v, 0.6 + 0.1 * v * v), n=4.5, fold=0.012, kf=7, cells=hem(0.87), nv=40, phase=p)
    for l, p in zip(LEGS, (0.0, 1.1)):
        ms += cloth(l, (TEAL_D, BRASS), y0=-0.8, y1=0.98, size=lambda v: (0.605 + 0.03 * v, 0.62 + 0.09 * v), n=5, fold=0.024, kf=8, cells=hem(0.9), nv=44, phase=p)
    ms += [("Torso", BTN(0, y, 0.115, -0.73 - 0.02 * (0.6 - y)), BRASS, "plain") for y in (-0.3, -0.62, -0.94)]
    ms += [("Torso", lambda: DR.ring_tube(DR._neck_path(0.72, 0.6, 0.98, 1.1), lambda a, b: (0.13, 0.13)), TEAL_D, "grass")]
    ms += [("Head", brows, WHITE, "grass"), ("Head", stache, WHITE, "grass"), ("Head", glasses, BRASS, "grass")]
    return Q("#F0C9A6", ("zr_elder", WHITE), 3711, 1.05, shoes("#5B4030"), ms, ((-0.6, TEAL_D), (-2, "#5B4030")), 0.1, kind="hoodie", main=TEAL, trim=TEAL, inner=TEAL, arm=TEAL, sleeve=-0.62)


# ------------------------------------------------------------------ 성 병사
HELM_RIM = (0.43, 0.32, 0.05)                                    # 투구 테 높이 (앞, 옆, 뒤)


def helm(off, col, dark):
    """둥근 놋쇠 투구: 매끈한 반구 + 굵은 테 + 이마에서 뒤로 넘는 굵은 등줄 + 꼭지."""
    r, top = 0.6 + max(off, 0.12) + 0.02, 1.06
    rim = CV.rim_line(*HELM_RIM)
    nu, nv = 96, 26
    V, F = [], []
    for j in range(nv):
        t = 0.5 * math.pi * j / nv
        for i in range(nu):
            a = 2 * math.pi * i / nu
            y0 = rim(a)
            k = math.cos(t) ** 0.85 * r
            V.append((k * math.sin(a), y0 + (top - y0) * math.sin(t), -k * math.cos(a)))
    V += [(0, top, 0), (0, 0.35, 0)]
    for j in range(nv):
        for i in range(nu):
            p, q = j * nu + i, j * nu + (i + 1) % nu
            F += [[p, q, p + nu], [q, q + nu, p + nu]] if j < nv - 1 else [[p, q, nu * nv]]
    F += [[(i + 1) % nu, i, nu * nv + 1] for i in range(nu)]
    W = np.array(V)
    if sum(np.dot(W[f[0]] - (0, 0.4, 0), np.cross(W[f[1]] - W[f[0]], W[f[2]] - W[f[0]])) for f in F[:nu * 8]) < 0:
        F = [f[::-1] for f in F]
    band = DR.ring_tube(lambda a: np.array([r * math.sin(a), rim(a) + 0.03, -r * math.cos(a)]), lambda a, b: (0.055, 0.085), 110, 18)
    P = []
    for t in np.linspace(0.06, math.pi - 0.06, 50):              # 등줄
        a, q = (0.0, t) if t < math.pi / 2 else (math.pi, math.pi - t)
        k = math.cos(q) ** 0.85 * r
        P.append((0, rim(a) + (top - rim(a)) * math.sin(q) + 0.01, -k * math.cos(a)))
    return [(DR._finish(W, F), col), (band, dark), (loft(P, [0.075] * 50, 16), dark), (DR.ball((0, top + 0.09, 0), (0.12, 0.13, 0.12), 32, 20), dark)]


PK.HAT_FN["zr_helm"] = (HELM_RIM, helm)


def ring_badge(c, R, r):
    """동그라미 문장: 도톰한 고리 하나."""
    c = np.array(c, float)
    return WL.tube([c + [R * math.cos(t), R * math.sin(t), 0] for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)], r, True)


def soldier():
    ms = cloth("Torso", (SKY, CREAM), y0=-1.14, y1=1.045, size=lambda v: (1.06 + 0.05 * v, 0.65 + 0.07 * v), n=9, nv=50)
    for l, p in zip(LEGS, (0.0, 1.1)):                            # 다리를 따라 움직이는 겉옷 자락
        ms += cloth(l, (SKY, CREAM), y0=0.18, y1=0.98, size=lambda v: (0.605 + 0.03 * v, 0.64 + 0.08 * v), n=5, fold=0.016, kf=7, cells=hem(0.82), nv=26, phase=p)
    ms += [("Torso", lambda: prism([(-0.5, -0.6), (0.5, -0.6), (0.5, 0.9), (-0.5, 0.9)], -0.79, -0.5), CREAM, "grass"),
           ("Torso", lambda: ring_badge((0, 0.2, -0.8), 0.25, 0.065), BRASS, "grass"),
           ("Torso", lambda: A.fur_ring(-0.72, 1.08, 0.7, 0.13, 0.0, 9.0, 0), "#7A5234", "grass"), ("Torso", lambda: DR.ball((0, -0.72, -0.84), (0.17, 0.15, 0.08), 32, 18), BRASS, "grass"),
           ("Torso", lambda: DR.ring_tube(DR._neck_path(0.68, 0.56, 0.98, 1.07), lambda a, b: (0.12, 0.12)), SKY_D, "grass")]
    for a in ARMS:                                               # 어깨 받이 + 장갑
        ms += cloth(a, (SKY, CREAM), y0=0.42, y1=1.11, size=lambda v: (0.61 + 0.05 * v, 0.61 + 0.05 * v), n=4.5, cells=hem(0.78), nv=24)
        ms.append((a, lambda: A.fur_ring(-0.44, 0.53, 0.53, 0.1, 0.0, 5.0, 0), "#6B4730", "grass"))
    ex = [(a, [(0, -0.75, 0, 1.13, 0.58, 1.13)], "#8F6440") for a in ARMS] + [A.WL_foot(l, -0.98, -0.42, 1.13, "#6B4730", 0.44) for l in LEGS] + [A.WL_foot(l, -1.03, -0.86, 1.25, "#3F2C20", 0.485) for l in LEGS]
    return dict(Q("#EDBE98", ("sv_crop", "#74432C"), 3712, 1.06, ex, ms, ((-0.45, NAVY), (-2, "#6B4730")), 0.45, kind="hoodie", main=SKY, trim=SKY, inner=SKY, arm=NAVY, sleeve=-0.5), pkhat=("zr_helm", BRASS, BRASS_D))


# ------------------------------------------------------------------ 학생 넷
def school(skirt=False):
    """하늘색 학교 망토(크림 테, 놋쇠 단추) + 크림 셔츠 + 남색 바지 또는 치마바지."""
    ms = cloth("Torso", (SKY, CREAM), y0=-0.72, y1=1.07, size=lambda v: (1.07 + 0.05 * v, 0.67 + 0.1 * v), n=10, gap=lambda v: 0.12 + 0.34 * v ** 0.8, fold=0.03, kf=9, cells=hem(0.88), nv=50, dip=0.12)
    for a, p in zip(ARMS, (0.0, 0.9)):
        ms += cloth(a, (SKY, CREAM), y0=-0.3, y1=1.085, size=lambda v: (0.605 + 0.07 * v, 0.605 + 0.07 * v), n=4.5, fold=0.022, kf=7, cells=hem(0.85), nv=36, phase=p)
    ms += [("Torso", lambda: DR.ring_tube(DR._neck_path(0.66, 0.6, 0.94, 1.08), lambda a, b: (0.105, 0.105)), CREAM, "grass"), ("Torso", lambda: DR.ball((0, 0.78, -0.77), (0.15, 0.15, 0.085), 32, 18), BRASS, "grass")]
    if skirt:
        for l, p in zip(LEGS, (0.0, 1.1)):
            ms += cloth(l, (NAVY, NAVY_D), y0=-0.2, y1=0.98, size=lambda v: (0.605 + 0.03 * v, 0.63 + 0.08 * v), n=5, fold=0.028, kf=9, cells=hem(0.88), nv=36, phase=p)
    return ms


def pupil(skin, hair, seed, h, light, skirt=False, extra=(), shoe="#7A4E33"):
    legs = ((-0.05, NAVY_D), (-0.44, "skin"), (-0.62, CREAM), (-2, shoe)) if skirt else ((-0.62, NAVY), (-2, shoe))
    return Q(skin, hair, seed, h, shoes(shoe), school(skirt) + list(extra), legs, light, kind="cardi", main=CREAM, inner=CREAM, waist=NAVY, arm=CREAM, sleeve=-0.62)


ZR_CAST_B = {
    "zr_pr": head_master(), "zr_sd": soldier(),
    "zr_s1": pupil("#FADBC3", ("sv_braids", "#BC8C60"), 3721, 0.9, 0.45, True),
    "zr_s2": pupil("#C98F66", ("zr_curl", "#2A2730"), 3722, 0.93, 0.35, extra=[("Head", lambda: glasses(0.24, 0.2, 0.03, 0.03, False), "#8A3F34", "grass")], shoe="#4E3A30"),
    "zr_s3": pupil("#F1C7A2", ("zr_wave", "#8C9150"), 3723, 0.95, 0.45, True, shoe="#5B4434"),
    "zr_s4": pupil("#FBDCC4", ("wl_shag", "#F3AE7A"), 3724, 0.96, 0.45),
}


def check(name):
    s = ZR_CAST_B[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(dict(s, ng_hair=("zr_elder0", WHITE)) if name == "zr_pr" else s))


def build(eng, name):
    PK.PK_CAST = dict(PK.PK_CAST, **ZR_CAST_B)
    PK.build(eng, name)


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(ZR_CAST_B)
    if eng == "--check":
        nbad = 0
        for n in names:
            for b in check(n):
                nbad += 1
                print(n, b)
        print("check:", len(names), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in names:
        build(eng, n)
