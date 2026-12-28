# -*- coding: utf-8 -*-
"""39편 "방패만 100개 든 기사" 인물 둘째 묶음: 병사 넷, 대장 갈고, 해바라기 마을 사람 둘. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 나라의 군복·문장, 유명 작품의 인물·의상을 따르지 않음 (문양·글자 없음). 몸·옷 칠하기·검사와 천 부품은 앞편 틀을 불러 쓰고 고치지 않음.
    python make_faces_rb.py <engine_root> sd:br,ro,extra      (이 묶음은 sd_extra_*)
    python sd_cast_b.py <engine_root> [name ...]   /   python sd_cast_b.py --check [name ...]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fk_cast_b as FK  # noqa: E402
import fk_cast as A  # noqa: E402
import cv_cast as CV  # noqa: E402
import sd_hair_b  # noqa: E402

PK, DR, MU, GP, WL, KW = A.PK, A.DR, A.MU, A.GP, A.WL, FK.KW
Q, loft, prism, cloth, smooth, BTN = A.Q, A.loft, A.prism, A.cloth, WL.smooth, A.BTN
ARMS, LEGS = A.ARMS, A.LEGS
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = sd_hair_b

NAVY, NAVY_D, MUST, MUST_D = "#34487E", "#25345F", "#D9A53A", "#B27F22"
IRON, IRON_D = "#A3ABB5", "#727B88"
BOOT, SOLE = "#6E4A33", "#422D20"
hem = lambda lim: (lambda u, v: (1 if v > lim else 0, 0.0, 0.0))


def boots(col, sole, y=-0.5):
    return [A.WL_foot(l, -0.98, y, 1.13, col, 0.44) for l in LEGS] + [A.WL_foot(l, -1.03, -0.86, 1.25, sole, 0.485) for l in LEGS]


def ring(col, r=0.13, y0=0.98, y1=1.08, rx=0.68, rz=0.58):
    return ("Torso", lambda: DR.ring_tube(DR._neck_path(rx, rz, y0, y1), lambda a, b: (r, r)), col, "grass")


def sash(col, dark, y=-0.66, h=0.14, rx=1.2, rz=0.84, x=0.4):
    """허리를 도는 도톰한 띠 + 앞의 매듭과 두 자락."""
    ms = [("Torso", lambda: KW._barrel([(y - h, rx - 0.16, rz - 0.16), (y - h, rx, rz), (y + h, rx, rz), (y + h, rx - 0.16, rz - 0.16)]), col, "grass"),
          ("Torso", lambda: DR.ball((x, y, -rz - 0.03), (0.16, 0.15, 0.11), 26, 16), dark, "grass")]
    return ms + [("Torso", (lambda s=s: loft(smooth([(x + s * 0.05, y - 0.05, -rz - 0.04), (x + s * 0.12, y - 0.22, -rz - 0.08), (x + s * 0.16, y - 0.42, -rz - 0.07)], 14), list(np.linspace(0.07, 0.115, 14)), 16)), col, "grass") for s in (-1, 1)]


def stache(k=1.0):
    """입 위에 얹힌 몽실한 콧수염 두 쪽 (끝이 아래로)."""
    out = []
    for s in (-1, 1):
        P = [(s * 0.67 * math.sin(a), y, -0.67 * math.cos(a)) for a, y in ((-0.05, -0.13), (0.16, -0.135), (0.32, -0.165), (0.46, -0.225), (0.55, -0.3))]
        t = np.linspace(0, 1, 26)
        out.append(loft(smooth(P, 26), list(k * np.interp(t, [0, 0.35, 0.75, 1], [0.045, 0.062, 0.058, 0.028]) * (1 + 0.06 * np.sin(17 * t))), 16))
    return DR.join(*out)


def curl_stache():
    """양 끝이 위로 동그랗게 말린 커다란 콧수염."""
    out = []
    for s in (-1, 1):
        P = [(s * 0.68 * math.sin(a), y, -0.68 * math.cos(a)) for a, y in ((-0.06, -0.12), (0.2, -0.13), (0.42, -0.18), (0.66, -0.19), (0.88, -0.12), (0.98, 0.0), (0.93, 0.1), (0.82, 0.1), (0.78, 0.02))]
        t = np.linspace(0, 1, 60)
        out.append(loft(smooth(P, 60), list(np.interp(t, [0, 0.22, 0.5, 0.75, 1], [0.042, 0.066, 0.064, 0.045, 0.026])), 18))
    return DR.join(*out)


def freckles():
    """볼의 큼직한 주근깨 셋씩."""
    return DR.join(*[DR.ball(tuple(np.array(_on(s * x, y))), (0.034, 0.03, 0.03), 18, 12) for s in (-1, 1) for x, y in ((0.27, -0.1), (0.37, -0.065), (0.355, -0.155))])


def _on(x, y, r=0.588):
    return (r * math.sin(x / r), y, -r * math.cos(x / r))


# ------------------------------------------------------------------ 투구와 모자
POT_RIM = (0.45, 0.33, 0.08)                                     # 테 높이 (앞, 옆, 뒤): 얼굴이 다 보임


def pot_helm(off, col, dark):
    """둥근 냄비 모양 투구: 매끈한 반구 + 밖으로 벌어진 굵은 테 + 납작한 꼭지."""
    r, top = 0.6 + max(off, 0.12) + 0.02, 1.02
    rim = CV.rim_line(*POT_RIM)
    nu, nv = 96, 26
    V, F = [], []
    for j in range(nv):
        t = 0.5 * math.pi * j / nv
        for i in range(nu):
            a = 2 * math.pi * i / nu
            y0 = rim(a)
            k = math.cos(t) ** 0.5 * r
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
    band = DR.ring_tube(lambda a: np.array([(r + 0.03) * math.sin(a), rim(a) + 0.02, -(r + 0.03) * math.cos(a)]), lambda a, b: (0.075, 0.07), 110, 18)
    ears = []
    for s in (-1, 1):                                            # 냄비처럼 양옆에 달린 둥근 손잡이
        y = rim(s * math.pi / 2) + 0.2
        ears.append(loft(smooth([(s * (r - 0.05), y, -0.2), (s * (r + 0.15), y, -0.19), (s * (r + 0.21), y, 0.0), (s * (r + 0.15), y, 0.19), (s * (r - 0.05), y, 0.2)], 26), [0.055] * 26, 16))
    return [(DR._finish(W, F), col), (DR.join(band, *ears), dark), (DR.ball((0, top + 0.07, 0), (0.12, 0.11, 0.12), 32, 20), dark)]


CAP_RIM = (0.39, 0.33, 0.24)


def plume(root, col, tip):
    """모자 옆에서 솟아 뒤로 휘는 통통한 깃털: 굵은 깃대 위로 겹쳐 붙은 깃 다발."""
    P = np.array(smooth([root, (root[0] + 0.05, root[1] + 0.42, root[2] + 0.06), (root[0] + 0.3, root[1] + 0.78, root[2] + 0.18), (root[0] + 0.72, root[1] + 0.8, root[2] + 0.32), (root[0] + 1.02, root[1] + 0.52, root[2] + 0.42)], 60))
    n = len(P)
    body, end = [], []
    for s in (-1, 1):
        for i in range(4, n - 2, 4):
            t = i / (n - 1)
            T = P[min(n - 1, i + 1)] - P[i - 1]
            T /= np.linalg.norm(T)
            S = np.cross(T, [0.35, 0.0, -1.0])
            S /= np.linalg.norm(S)
            w = 0.27 * math.sin(math.pi * (0.16 + 0.76 * t))
            L = [P[i], P[i] + s * S * w * 0.55 + T * 0.09, P[i] + s * S * w + T * 0.23]
            (end if t > 0.72 else body).append(loft(smooth(L, 10), list(np.interp(np.linspace(0, 1, 10), [0, 0.5, 1], [0.05, 0.075, 0.03])), 12))
    stem = loft([tuple(p) for p in P], list(np.interp(np.linspace(0, 1, n), [0, 0.6, 1], [0.06, 0.055, 0.04])), 14)
    return [(DR.join(stem, *body), col), (DR.join(*end), tip)]


def _along(edge, a):
    """챙 끝선(방위 등간격 점들)을 방위 a 에서 부드럽게 이은 점."""
    q = (a % (2 * math.pi)) / (2 * math.pi) * len(edge)
    i = int(q) % len(edge)
    return edge[i] + (edge[(i + 1) % len(edge)] - edge[i]) * (q - int(q))


def flat_hat(off, col, dark, gold):
    """대장의 납작하고 커다란 모자: 낮은 몸통, 옆이 들린 넓은 챙, 굵은 금테, 옆에 꽂은 깃털."""
    rim = CV.rim_line(*CAP_RIM)
    s = lambda a: math.sin(a) ** 2
    br, edge = PK._brim(rim, off, lambda a: 0.29 + 0.35 * s(a), lambda a: 0.15 + 0.15 * s(a), lambda a: 0.24 + 0.08 * s(a), th=0.1)
    b = CV.ring_band(CV.rim_line(*[q + 0.13 for q in CAP_RIM]), off + 0.06, h=0.2)   # 챙 윗면에서만 보이게
    CV._fix_winding_outward(b)
    x = 0.6 + off + 0.04
    return [(PK._crown(rim, off, 0.2, 0.12), col), (br, col), (DR.ring_tube(lambda a: _along(edge, a), lambda a, b: (0.065, 0.065), 140, 18), gold), (PK._norm(b.mesh()), gold),
            (DR.ball((x * 0.76, 0.6, -x * 0.62), (0.13, 0.13, 0.13), 28, 18), dark)] + plume((x * 0.8, 0.62, -x * 0.52), "#F6EBD2", "#EE7A4E")


PK.HAT_FN.update(sd_pot=(POT_RIM, pot_helm), sd_flat=(CAP_RIM, flat_hat))


# ------------------------------------------------------------------ 병사
def uniform(fat=False):
    """남색 누비 윗옷(허벅지까지) + 겨자색 띠와 깃. 손은 맨손."""
    d = 0.12 if fat else 0.0
    ms = cloth("Torso", (NAVY,), y0=-1.12, y1=1.045, size=lambda v: (1.06 + (0.09 if fat else 0.04) * v, 0.68 + 0.1 * v + d * math.sin(math.pi * min(1, 0.12 + 0.8 * v))), n=7 if fat else 8, cells=A.rows(4), puff=0.075, nv=84, m=260)
    for a, s in zip(ARMS, (0.0, 1.7)):
        ms += cloth(a, (NAVY,), y0=-0.5, y1=1.11, size=lambda v: (0.6 + 0.02 * v, 0.6 + 0.02 * v), n=4.5, cells=A.rows(3), puff=0.06, nv=56)
        ms.append((a, lambda: A.fur_ring(-0.53, 0.54, 0.54, 0.105, 0.0, 5.0, 0), MUST, "grass"))
    for l, p in zip(LEGS, (0.0, 1.1)):
        ms += cloth(l, (NAVY_D, MUST), y0=0.2, y1=0.98, size=lambda v: (0.605 + 0.03 * v, 0.65 + 0.08 * v), n=5, fold=0.016, kf=7, cells=hem(0.8), nv=26, phase=p)
    return ms + [ring(MUST)] + sash(MUST, MUST_D, rz=0.95 + 0.8 * d, rx=1.24 if fat else 1.2)


def soldier(skin, hair, seed, h, light, hat=False, fat=False, extra=()):
    s = Q(skin, hair, seed, h, boots(BOOT, SOLE), uniform(fat) + list(extra), ((0.26, NAVY_D), (-0.5, "#55607A"), (-2, BOOT)), light, kind="hoodie", main=NAVY, trim=NAVY, inner=NAVY, arm=NAVY, sleeve=-0.6)
    return dict(s, pkhat=("sd_pot", IRON, IRON_D)) if hat else s


# ------------------------------------------------------------------ 대장 갈고
PUR, PUR_D, GOLD, GOLD_D = "#6E2A66", "#4C1B49", "#E3B041", "#B98423"


def epaulette(sx):
    """어깨보다 큰 둥근 금장식 + 굵은 술."""
    c = np.array([sx * 0.06, 1.1, 0.0])
    top = DR.ball(tuple(c), (0.82, 0.24, 0.8), 56, 28)
    T = []
    for k in range(22):
        a = 2 * math.pi * k / 22
        e = np.array([math.sin(a), 0, math.cos(a)])
        if e[0] * sx < -0.35:                                     # 목 쪽에는 술이 없음
            continue
        p = c + e * 0.74
        T.append(loft(smooth([tuple(p), tuple(p + e * 0.06 + (0, -0.16, 0)), tuple(p + e * 0.07 + (0, -0.38, 0))], 10), list(np.linspace(0.08, 0.095, 10)), 14))
    return top, DR.join(*T)


def general():
    size = lambda v: (1.08 + 0.1 * v, 0.72 + 0.44 * math.sin(math.pi * min(1.0, 0.1 + 0.78 * v)) ** 1.3)
    ms = cloth("Torso", (PUR, GOLD), y0=-1.14, y1=1.05, size=size, n=4.6, fold=0.008, kf=8, cells=hem(0.94), nv=60)
    zf = lambda y: -size((1.05 - y) / 2.19)[1]
    ms += [("Torso", BTN(s * 0.32, y, 0.11, zf(y) + 0.02), GOLD, "plain") for y in (0.45, 0.08, -0.29) for s in (-1, 1)]
    for a, p in zip(ARMS, (0.0, 1.2)):
        ms += cloth(a, (PUR,), y0=-0.42, y1=1.11, size=lambda v: (0.61 + 0.04 * v, 0.61 + 0.04 * v), n=4.5, fold=0.01, kf=7, nv=36, phase=p)
        ms += [(a, lambda: A.fur_ring(-0.36, 0.6, 0.6, 0.15, 0.0, 5.0, 0), PUR_D, "grass"), (a, lambda: A.fur_ring(-0.12, 0.6, 0.6, 0.075, 0.0, 5.0, 0), GOLD, "grass")]
    for a, sx in zip(ARMS, (-1, 1)):
        ms += [(a, (lambda sx=sx: epaulette(sx)[0]), GOLD, "grass"), (a, (lambda sx=sx: epaulette(sx)[1]), GOLD_D, "grass")]
    for l, p in zip(LEGS, (0.0, 1.1)):
        ms += cloth(l, (PUR, GOLD), y0=0.1, y1=0.98, size=lambda v: (0.605 + 0.03 * v, 0.7 + 0.08 * v), n=5, fold=0.016, kf=7, cells=hem(0.82), nv=30, phase=p)
    y = -0.72
    rx, rz = 1.25, size((1.05 - y) / 2.19)[1] + 0.07
    ms += [("Torso", lambda: KW._barrel([(y - 0.15, rx - 0.2, rz - 0.2), (y - 0.15, rx, rz), (y + 0.15, rx, rz), (y + 0.15, rx - 0.2, rz - 0.2)]), "#2F2430", "grass"),
           ("Torso", lambda: DR.ball((0, y, -rz - 0.01), (0.25, 0.21, 0.1), 36, 20), GOLD, "grass"), ring(GOLD, 0.14, 1.0, 1.1, 0.72, 0.62), ("Head", curl_stache, "#23202A", "grass")]
    return dict(Q("#E6A885", ("sv_crop", "#2A2631"), 3921, 1.26, boots("#2F2832", "#1D1820", -0.3), ms, ((0.16, PUR), (-0.3, "#EFE3C6"), (-2, "#2F2832")), 0.45, kind="hoodie", main=PUR, trim=PUR, inner=PUR, arm=PUR, sleeve=-0.6), pkhat=("sd_flat", PUR, PUR_D, GOLD))


# ------------------------------------------------------------------ 해바라기 마을 사람
def mari():
    """마리 할머니: 해바라기 노랑 긴 치마옷 + 살구색 앞치마."""
    D, DD, AP, APD = "#F0C24B", "#CF9A2B", "#F2A77E", "#D9805A"
    ms = cloth("Torso", (D,), y0=-1.12, y1=1.045, size=lambda v: (1.06 + 0.06 * v, 0.66 + 0.1 * v), n=8, fold=0.012, kf=9, nv=50)
    for a, p in zip(ARMS, (0.0, 1.2)):
        ms += cloth(a, (D, "#FFF6E2"), y0=-0.35, y1=1.11, size=lambda v: (0.61 + 0.05 * v, 0.61 + 0.05 * v), n=4.5, fold=0.014, kf=7, cells=hem(0.88), nv=40, phase=p)
    for l, p in zip(LEGS, (0.0, 1.1)):
        ms += cloth(l, (D, DD), y0=-0.55, y1=0.98, size=lambda v: (0.605 + 0.03 * v, 0.64 + 0.12 * v), n=5, fold=0.024, kf=8, cells=hem(0.9), nv=44, phase=p)
    for l, s in zip(LEGS, (-1, 1)):                               # 다리를 따라 움직이는 앞치마 자락 + 주머니
        ms += [(l, (lambda s=s: FK.soft_box((-s * 0.1, 0.32, -0.56), (0.37, 0.62, 0.32), 0.3, nu=52, nv=40)), AP, "grass"), (l, (lambda s=s: FK.soft_box((-s * 0.08, 0.36, -0.72), (0.22, 0.2, 0.24), 0.4, nu=40, nv=30)), APD, "grass")]
    ms += [("Torso", lambda: FK.soft_box((0, -0.28, -0.6), (0.7, 0.86, 0.26), 0.3, nu=64, nv=44), AP, "grass"),
           ("Torso", lambda: KW._barrel([(-0.24, 1.0, 0.76), (-0.24, 1.18, 0.93), (-0.06, 1.18, 0.93), (-0.06, 1.0, 0.76)]), APD, "grass"), ring("#FFF6E2", 0.13)]
    return Q("#F1C8A4", ("sd_bun", "#F0F0EE"), 3922, 0.86, boots("#8A5A3E", "#5A3A28", -0.66), ms, ((-0.42, D), (-0.66, "#FFF6E2"), (-2, "#8A5A3E")), 0.2, kind="hoodie", main=D, trim=D, inner=D, arm=D, sleeve=-0.62)


def toto():
    """토토 아저씨: 크림 셔츠, 둥근 배 위로 팽팽한 초록 조끼."""
    S, V, VD = "#FBEFD2", "#4E9A5B", "#37784A"
    size = lambda v: (1.08 + 0.08 * v, 0.7 + 0.4 * math.sin(math.pi * min(1.0, 0.06 + 0.76 * v)) ** 1.4)
    ms = cloth("Torso", (V, VD), y0=-0.86, y1=1.045, size=size, n=4.4, fold=0.006, kf=8, cells=hem(0.92), nv=56)
    zf = lambda y: -size((1.045 - y) / 1.905)[1]
    ms += [("Torso", BTN(0, y, 0.105, zf(y) + 0.02), "#F2C24A", "plain") for y in (0.4, 0.02, -0.36)]
    for a, p in zip(ARMS, (0.0, 1.2)):
        ms += cloth(a, (S, "#E6D3A6"), y0=-0.1, y1=1.11, size=lambda v: (0.61 + 0.06 * v, 0.61 + 0.06 * v), n=4.5, fold=0.016, kf=7, cells=hem(0.86), nv=36, phase=p)
    ms += [ring("#E9643C", 0.15, 0.98, 1.08), ("Torso", lambda: DR.ball((0, 0.83, -0.78), (0.15, 0.14, 0.12), 28, 18), "#E9643C", "grass"), ("Head", lambda: stache(1.15), "#7A4A2C", "grass")]
    return Q("#EDB990", ("curtain_part", "#7A4A2C"), 3923, 1.02, [("Torso", [(0, -0.92, 0, 2.12, 0.2, 1.24)], "#8A6243")] + boots("#7A4E33", "#4A3122"), ms, ((-0.5, "#8A6243"), (-2, "#7A4E33")), 0.45, kind="hoodie", main=S, trim=S, inner=S, arm=S, sleeve=-0.2)


SD_CAST_B = {
    "sd_so": soldier("#F6CFAE", ("sd_barley", "#DDB468"), 3911, 0.98, 0.45, fat=True, extra=[("Head", freckles, "#D08F62", "plain")]),
    "sd_ge": general(),
    "sd_s2": soldier("#E2B187", ("sv_crop", "#2B2A33"), 3912, 1.12, 0.45, True),
    "sd_s3": soldier("#F8D8BE", ("amber_bob", "#7F98AE"), 3913, 0.96, 0.4),
    "sd_s4": soldier("#E8BA94", ("sv_crop", "#ECECEA"), 3914, 1.03, 0.2, True, extra=[("Head", stache, "#F4F3EF", "grass")]),
    "sd_v1": mari(), "sd_v2": toto(),
}


def check(name):
    s = SD_CAST_B[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


def build(eng, name):
    PK.PK_CAST = dict(PK.PK_CAST, **SD_CAST_B)
    PK.build(eng, name)


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(SD_CAST_B)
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
