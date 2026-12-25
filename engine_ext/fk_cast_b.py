# -*- coding: utf-8 -*-
"""36편 "밤마다 한 명이 가짜로 바뀌는 대피소" 인물 둘째 묶음: 대피소 사람들 여섯과 그 흙인형. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·애니·영화의 인물·의상, 실제 상표·글자·제복을 따르지 않음. 몸·옷 칠하기·검사는 앞편 틀(pk/sv/wl_cast)을 쓰고
누빈 방한 조끼, 털외투, 귀 덮는 털모자, 흙인형의 금만 더함. 머리는 fk_hair_b.
표정은 새로 리빌딩한 세트만:
    python make_faces_rb.py <engine_root> fk:sb,extra        (대피소 사람은 fk_extra_*)
    python fk_cast_b.py <engine_root> [name ...]   /   python fk_cast_b.py --check [name ...]
이름_d = 같은 차림의 흙인형 (볼의 굵은 금 + 흙색 손).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wl_cast_b as WL  # noqa: E402
import fk_hair_b  # noqa: E402

KW, SV, PK, DR, MU, CV, GP = WL.KW, WL.SV, WL.PK, WL.DR, WL.MU, WL.CV, WL.GP
Q, prism, loft, smooth = PK.Q, PK.prism, PK.loft, PK.smooth
ARMS, LEGS, _ss, hexc = PK.ARMS, PK.LEGS, PK._ss, PK.hexc
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = WL.wl_hair_b = fk_hair_b

CRACK, CLAY = "#B8693E", "#C67B4E"
LEATHER, LEATHER_D = "#8A5A38", "#6A4329"


# ------------------------------------------------------------------ 흙인형: 손 색과 볼의 금
_prev = PK.MC.kingdom_color


def _color(part, p, n, spec):
    if spec.get("clay") and part in ARMS and p[1] < spec["dr"].get("sleeve", -0.68):
        return hexc(CLAY)
    return _prev(part, p, n, spec)


PK.MC.kingdom_color = _color


def crack(pts, w=0.044, h=0.055):
    """얼굴 곡면 위의 굵은 금 한 줄: 모난 꺾임, 양 끝은 뾰족. pts = (방위 도, 높이)."""
    P = [np.array([math.radians(a) * 0.6, y]) for a, y in pts]
    C, W = [], []
    n = 9
    L = np.cumsum([0] + [np.linalg.norm(b - a) for a, b in zip(P, P[1:])])
    for i, (a, b) in enumerate(zip(P, P[1:])):
        for k in range(n + (i == len(P) - 2)):
            t = k / n
            q = (L[i] + t * (L[i + 1] - L[i])) / L[-1]
            C.append(a + (b - a) * t)
            W.append(w * min(1.0, 0.12 + 1.5 * min(q * 1.6, 1 - q)) * (1.15 if k == 0 and 0 < i else 1.0))
    V, F, m = [], [], 7
    prof = [(-1.0, -0.03), (-0.8, 0.55 * h), (-0.4, 0.92 * h), (0, h), (0.4, 0.92 * h), (0.8, 0.55 * h), (1.0, -0.03)]
    for i, c in enumerate(C):
        t = C[min(len(C) - 1, i + 1)] - C[max(0, i - 1)]
        t = t / np.linalg.norm(t)
        s = np.array([-t[1], t[0]])
        for u, d in prof:
            x, y = c + s * u * W[i]
            r = 0.6 + d
            V.append((r * math.sin(x / 0.6), y, -r * math.cos(x / 0.6)))
    for i in range(len(C) - 1):
        for j in range(m - 1):
            a, b = i * m + j, (i + 1) * m + j
            F += [[a, b, b + 1], [a, b + 1, a + 1]]
    for e in (0, len(C) - 1):
        F += [[e * m, e * m + j, e * m + j + 1] if e else [e * m, e * m + j + 1, e * m + j] for j in range(1, m - 1)]
    W3 = np.array(V)
    f = F[2 * 3 + (m - 1) * 2 * 4]
    if np.dot(np.cross(W3[f[1]] - W3[f[0]], W3[f[2]] - W3[f[0]]), W3[f[0]] * [1, 0, 1]) < 0:
        F = [g[::-1] for g in F]
    return DR._finish(V, F)


CRACKS = (((66, 0.07), (54, 0.0), (51, -0.1), (39, -0.17), (34, -0.3)), ((51, -0.1), (60, -0.2), (54, -0.31)), ((39, -0.17), (30, -0.15)))


def clay(spec, side=1, lines=CRACKS):
    ms = [("Head", (lambda L=L: crack([(side * a, y) for a, y in L])), CRACK, "grass") for L in lines]
    return dict(spec, clay=True, meshes=list(spec["meshes"]) + ms)


# ------------------------------------------------------------------ 옷 부품
def quilt(rx=1.13, rz=0.73, puff=0.1, y0=-1.0, y1=1.04, n=3):
    """굵게 누빈 방한 조끼 몸통: 도톰한 단 n 줄이 한 덩어리로 이어짐."""
    rows = [(y0, 0.85, 0.42)]
    for k in range(n * 12 + 1):
        t = k / (n * 12)
        b = math.sqrt(abs(math.sin(math.pi * n * t)))
        e = _ss(t, 0.86, 1.0)
        rows.append((y0 + 0.02 + (y1 - y0 - 0.02) * t, rx - 0.05 + 0.05 * b - 0.17 * e, rz - puff + puff * b - 0.1 * e))
    return KW._barrel(rows + [(y1 + 0.02, 0.5, 0.25)])


def soft_box(c, r, e=0.42, bump=0.0, nu=64, nv=44, f=6.0, seed=0.0):
    """모서리가 둥근 덩어리. bump > 0 이면 몽실몽실한 털 (굵은 굴곡만)."""
    g = DR.ball((0, 0, 0), 1.0, nu, nv)
    U = np.array(g["verts"])
    P = np.sign(U) * np.abs(U) ** e * np.array(r) + np.array(c)
    if bump:
        x, y, z = P.T
        k = np.sin(f * x + 1.3 * np.sin(0.8 * f * y + seed) + seed) * np.cos(f * 0.95 * y + 0.5 * f * z + seed) + 0.6 * np.sin(f * z + 1.7 * y + seed)
        P = P + U * (bump * k)[:, None]
    return DR._finish(P, g["faces"])


def tall_collar(r=0.16, y0=0.98, y1=1.08, rx=0.72, rz=0.62):
    return lambda: DR.ring_tube(DR._neck_path(rx, rz, y0, y1), lambda a, b: (r, r * 1.05))


FLAP_RIM = (0.42, 0.24, 0.02)


def flap_hat(off, col, dark, fur):
    """귀 덮는 털모자: 둥근 몸통 + 접어 올린 도톰한 앞 털단 + 양쪽 귀 덮개와 뒤 덮개."""
    off = max(off, 0.11)
    r = 0.6 + off
    out = [(PK._crown(CV.rim_line(*FLAP_RIM), off, 0.1), col)]
    seam = DR.ring_tube(lambda a: np.array([(r + 0.02) * math.sin(a), 0.4 - 0.1 * (0.5 - 0.5 * math.cos(a)), -(r + 0.02) * math.cos(a)]), lambda a, b: (0.085, 0.13), 96, 16)
    out.append((seam, dark))

    def patch(az, y0, y1, w, th, bump, inn=0.0, seed=0.0):
        """머리 둘레를 따라 휜 도톰한 조각."""
        g = DR.ball((0, 0, 0), 1.0, 48, 30)
        U = np.array(g["verts"])
        P = np.sign(U) * np.abs(U) ** 0.55
        a = az + P[:, 0] * w
        y = (y0 + y1) / 2 + P[:, 1] * (y1 - y0) / 2
        d = r + inn + th * P[:, 2]
        d = d + bump * np.maximum(0, P[:, 2]) * np.sin(9 * a + 1.2 * np.sin(9 * y + seed) + seed) * np.cos(10 * y + seed)
        V = np.stack([d * np.sin(a), y, -d * np.cos(a)], 1)
        F = g["faces"]
        W = np.array(V)
        c = W.mean(0)
        if sum(np.dot(W[f[0]] - c, np.cross(W[f[1]] - W[f[0]], W[f[2]] - W[f[0]])) for f in F) < 0:
            F = [f[::-1] for f in F]
        return DR._finish(V, F)
    out.append((patch(0.0, 0.4, 0.86, 0.62, 0.1, 0.022, 0.05), fur))
    for s in (-1, 1):
        out.append((patch(s * math.radians(97), -0.4, 0.34, 0.36, 0.075, 0.018, 0.0, s), fur))
        out.append((patch(s * math.radians(97), -0.33, 0.4, 0.27, 0.06, 0.0, 0.085), col))
    return out


PK.HAT_FN["flap"] = (FLAP_RIM, flap_hat)


def buttons(col, x, ys, z, r=0.1):
    return [("Torso", (lambda y=y: SV.dot(x, y, z, r)), col, "grass") for y in ys]


def boots(col, cuff, top=-0.34):
    """두 짝이 한 덩어리로 보이지 않게 안쪽을 비운 방한 장화."""
    out = []
    for l, sx in zip(LEGS, (-1, 1)):
        out += [(l, [(sx * 0.05, (top - 1.02) / 2, 0, 1.04, top + 1.02, 1.14)], col), (l, [(sx * 0.12, top, 0, 1.0, 0.16, 1.26)], cuff)]
    return out


def shell(col):
    """앞을 연 외투 몸통: 어깨 윗면까지 덮음."""
    return [("Torso", [(sx * 0.77, -0.01, 0, 0.6, 2.1, 1.22)], col) for sx in (-1, 1)] + [("Torso", [(0, -0.05, 0.33, 1.94, 1.94, 0.66)], col)]


def long_sleeves(col, roll, y0, w, h):
    return [q for a in ARMS for q in ((a, [(0, (1.06 + y0) / 2, 0, w, 1.06 - y0, w)], col), (a, [(0, y0, 0, w + 0.12, h, w + 0.12)], roll))]


def gloves(col, cuff):
    out = []
    for a in ARMS:
        out += [(a, [(0, -0.78, 0, 1.26, 0.54, 1.26)], col), (a, [(0, -0.5, 0, 1.38, 0.22, 1.38)], cuff)]
    return out


# ------------------------------------------------------------------ 강 대장
def captain():
    O, OD, N, ND = "#EE8A2E", "#C96B1C", "#2B3A5E", "#1F2B48"
    ex = [(a, [(0, 0.36, 0, 1.18, 1.36, 1.18)], N) for a in ARMS] + DR.cuffs(ARMS, -0.42, 0.24, ND, 1.3) + boots("#4A3A32", "#33281F")
    ms = [("Torso", quilt, O, "grass"), ("Torso", lambda: prism([(-0.11, 0.86), (0.11, 0.86), (0.11, -0.96), (-0.11, -0.96)], -0.82, -0.5), OD, "grass"), ("Torso", tall_collar(0.17, 0.99, 1.09), O, "plain"),
          ("Torso", lambda: DR.ring_tube(DR._neck_path(0.6, 0.5, 1.06, 1.16), lambda a, b: (0.1, 0.12)), N, "plain")]
    ms += [("Torso", (lambda s=s: soft_box((s * 0.55, -0.5, -0.73), (0.27, 0.2, 0.09), 0.5, nu=36, nv=24)), OD, "grass") for s in (-1, 1)]
    return Q("#E0AC80", ("fk_cap", "#2A2C35"), 3611, 1.12, ex, ms, ((-0.4, "#4B4E58"), (-2, "#2B211B")), 0.7, kind="hoodie", main=N, trim=N, inner=N, arm=N, sleeve=-0.44)


# ------------------------------------------------------------------ 의사 선생님
def specs():
    """굵은 테의 둥근 안경 (렌즈 면 없음). 눈썹과 입을 가리지 않는 크기."""
    keep = MU.GX, MU.GY, MU.GR_
    MU.GX, MU.GY, MU.GR_ = 0.246, 0.03, 0.207
    try:
        return MU.glasses()
    finally:
        MU.GX, MU.GY, MU.GR_ = keep


def doctor():
    W, WD, S = "#E9ECEB", "#C9D0D6", "#6FA3A6"
    ex = shell(W) + long_sleeves(W, WD, -0.5, 1.32, 0.3) + DR.skirt_tail(W, WD, -0.42) + [("Torso", [(0, -0.72, 0, 2.18, 0.2, 1.4)], WD)]
    ms = SV.muffler("#8D939E", "#737986") + [("Head", specs, "#4A2E24", "grass")] + buttons("#C9CFD6", -0.72, (-0.05, -0.45), -0.63, 0.09)
    return Q("#F3CDAE", ("maid_low", "#4A2E22"), 3612, 1.0, ex, ms, ((-0.5, "#4C5566"), (-2, "#3A2C26")), 0.5, kind="cardi", main=W, inner=S, waist="#4C5566", arm=W, sleeve=-0.68)


# ------------------------------------------------------------------ 할머니
def granny():
    P_, PD, G, GD = "#8C3A6B", "#6B2951", "#5F6C80", "#4A5567"
    ex, ms = WL.shawl(P_, PD)
    ms[0] = ("Torso", lambda: DR.ring_tube(DR._neck_path(0.7, 0.54, 1.09, 1.1), lambda a, b: (0.15, 0.14)), PD, "plain")
    ex = ex + DR.skirt_tail(G, GD, -0.68) + DR.cuffs(ARMS, -0.56, 0.22, "#DCCFB8", 1.16) + [("Torso", [(0, -0.88, 0, 2.12, 0.2, 1.12)], GD)]
    return Q("#EFC9A8", ("soft_bun", "#DDE0E8"), 3613, 0.82, ex, ms, ((-0.72, G), (-2, "#5A3E2E")), 0.2, kind="hoodie", main="#EFE6D4", trim="#EFE6D4", inner="#EFE6D4", arm="#EFE6D4", sleeve=-0.66)


# ------------------------------------------------------------------ 목수 청년
def carpenter(glove=True):
    G, GD = "#4E8A52", "#3B6E41"
    ex = [(a, [(0, 0.33, 0, 1.16, 1.4, 1.16)], G) for a in ARMS] + [("Torso", [(0, -0.05, 0, 2.1, 1.98, 1.16)], G), ("Torso", [(0, 0.02, -0.6, 0.26, 1.64, 0.12)], GD), ("Torso", [(0, -0.88, 0, 2.2, 0.24, 1.42)], LEATHER)]
    ex += (gloves("#8F5A34", "#6B4126") if glove else DR.cuffs(ARMS, -0.46, 0.22, GD, 1.28)) + boots("#7A5234", "#5E3D26", -0.44)
    ms = [("Torso", (lambda s=s: prism([(s * x, y) for x, y in ((0.06, 1.0), (0.62, 1.0), (0.6, 0.7), (0.3, 0.52))], -0.76, -0.6)), GD, "grass") for s in (-1, 1)] + buttons("#EFE0BE", 0, (0.2, -0.2, -0.56), -0.67, 0.085)
    ms += [("Torso", lambda: DR.ring_tube(DR._neck_path(0.64, 0.53, 0.98, 1.07), lambda a, b: (0.13, 0.12)), GD, "plain"), ("Torso", lambda: soft_box((0.6, -0.92, -0.74), (0.24, 0.24, 0.13), 0.5, nu=36, nv=24), LEATHER_D, "grass")]
    return Q("#E8B88E", ("perm_round", "#D3B07A"), 3614, 1.06, ex, ms, ((-0.46, "#5E5A52"), (-2, "#3E2A1D")), 0.35, kind="hoodie", main=G, trim=G, inner=G, arm=G, sleeve=-0.44)


# ------------------------------------------------------------------ 우편배달부 아저씨
def stache():
    """입 위에 얹힌 도톰한 빗자루 콧수염 (굵은 두 쪽)."""
    out = []
    for s in (-1, 1):
        P = [(s * 0.66 * math.sin(a), y, -0.66 * math.cos(a)) for a, y in ((0.02, -0.115), (0.16, -0.125), (0.31, -0.15), (0.43, -0.2))]
        out.append(loft(smooth(P, 20), list(np.interp(np.linspace(0, 1, 20), [0, 0.35, 0.75, 1], [0.05, 0.062, 0.05, 0.028])), 16))
    return DR.join(*out)


def postman():
    B, BD, F_ = "#3E76BE", "#2B5894", "#E9DCC3"
    ex = [("Torso", [(0, 0.01, 0, 2.12, 2.1, 1.2)], B), ("Torso", [(0, -0.1, -0.62, 0.32, 1.84, 0.14)], BD)] + long_sleeves(B, BD, -0.44, 1.28, 0.24) + DR.skirt_tail(B, BD, 0.0)
    ms = [("Torso", tall_collar(0.17, 0.98, 1.08), F_, "plain"), ("Head", stache, "#6B4A34", "grass")] + buttons("#F0C860", 0.36, (0.36, -0.1, -0.56), -0.65, 0.095)
    ms += [(p, (lambda f=f: DR._finish(np.array(f()["verts"]) * [-1, 1, 1] + np.array([[0, 0, 0.1 * math.tanh(6 * v[2])] for v in f()["verts"]]), [q[::-1] for q in f()["faces"]])), c, k) for p, f, c, k in SV.satchel(LEATHER, LEATHER_D)]
    return dict(Q("#E6B48C", ("sv_crop", "#6B4A34"), 3615, 1.0, ex, ms, ((-0.4, "#55596A"), (-2, "#3B2A20")), 0.5, kind="hoodie", main=B, trim=B, inner=B, arm=B, sleeve=-0.5), pkhat=("flap", B, BD, F_))


# ------------------------------------------------------------------ 가수 누나
def singer():
    R, RD, HAIR = "#7E1F33", "#5E1526", "#9A4326"
    ms = [("Torso", lambda: soft_box((0, -0.02, 0.0), (1.13, 1.05, 0.8), 0.3, 0.032, 96, 64), R, "grass")]
    ms += [(a, (lambda i=i: soft_box((0, 0.26, 0), (0.65, 0.8, 0.66), 0.3, 0.03, 60, 44, seed=1 + i)), R, "grass") for i, a in enumerate(ARMS)]
    ms += [(a, (lambda i=i: soft_box((0, -0.5, 0), (0.74, 0.16, 0.75), 0.5, 0.03, 60, 24, 7.0, 3 + i)), RD, "grass") for i, a in enumerate(ARMS)]
    ms += [(l, (lambda i=i, s=s: soft_box((s * 0.07, 0.24, 0), (0.62, 0.84, 0.72), 0.3, 0.03, 60, 48, seed=5 + i)), R, "grass") for i, (l, s) in enumerate(zip(LEGS, (-1, 1)))]
    ms += [(l, (lambda i=i, s=s: soft_box((s * 0.08, -0.56, 0), (0.66, 0.13, 0.78), 0.5, 0.026, 60, 24, 7.0, 7 + i)), RD, "grass") for i, (l, s) in enumerate(zip(LEGS, (-1, 1)))]
    ms += [("Torso", lambda: fk_hair_b.wave_back(3617), HAIR, "hair")]
    ms += [("Torso", DR.fur_collar, RD, "plain")] + buttons("#E8C46A", 0, (0.3, -0.2, -0.68), -0.85, 0.11)
    return Q("#F6D2B8", ("fk_wave", HAIR), 3616, 0.98, [], ms, ((-0.5, "#3A3440"), (-2, "#3A2320")), 0.4, kind="hoodie", main=R, trim=R, inner=R, arm=R, sleeve=-0.6)


FK_CAST_B = {"fk_cp": captain(), "fk_dr": doctor(), "fk_gr": granny(), "fk_cj": carpenter(), "fk_pm": postman(), "fk_sg": singer()}
FK_CAST_B.update({"fk_cp_d": clay(captain()), "fk_dr_d": clay(doctor(), -1), "fk_gr_d": clay(granny()), "fk_cj_d": clay(carpenter(False), -1), "fk_pm_d": clay(postman()), "fk_sg_d": clay(singer(), -1)})
PK.PK_CAST.update(FK_CAST_B)


def check(name):
    s = FK_CAST_B[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(FK_CAST_B)
    if eng == "--check":
        nbad = 0
        for n in names:
            for b in check(n):
                nbad += 1
                print(n, b)
        print("check:", len(names), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in names:
        PK.build(eng, n)
