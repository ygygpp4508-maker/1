# -*- coding: utf-8 -*-
"""34편 "세상에서 제일 약한 자물쇠" 인물 둘째 묶음: 마을 사람들. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·애니·영화의 인물·의상, 실제 상표·글자·제복을 따르지 않음. 몸·옷 칠하기·검사는 pk_cast(28편), 갑옷 틀은 kw_cast_b(31편),
회전체·모자 테·배·목도리는 sv_cast(33편) 부품을 쓰고 둥근 앞치마, 빵 굽는 모자, 양털 조끼, 그을음, 눈덩이만 더함. 머리는 wl_hair_b.
표정은 새로 리빌딩한 세트만:
    python make_faces_rb.py <engine_root> wl:jb,extra        (마을 사람은 wl_extra_*)
    python wl_cast_b.py <engine_root> [name ...]   /   python wl_cast_b.py --check [name ...]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kw_cast_b as KW  # noqa: E402
import sv_cast as SV  # noqa: E402
import wl_hair_b  # noqa: E402
from ng_hair import on_surface  # noqa: E402

PK, DR, MU, CV, GP = SV.PK, SV.DR, SV.MU, SV.CV, SV.GP
Q, prism, loft, smooth = PK.Q, PK.prism, PK.loft, PK.smooth
ARMS, LEGS, _ss = PK.ARMS, PK.LEGS, PK._ss
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = wl_hair_b

MUSTARD, MUSTARD_D = "#DDA32F", "#B87F1E"
FLOUR, SOOT, SOOT_L = "#FFFDF6", "#5A4E48", "#A2978C"
LEATHER, LEATHER_D, LEATHER_L = "#8A5A38", "#6A4329", "#A8744A"
NAVY, NAVY_D = "#35497C", "#26365F"


# ------------------------------------------------------------------ 메시 부품
def sheet(w, y0, y1, zf, th=0.09, nx=28, ny=26):
    """몸 앞을 감싸는 도톰한 천 한 장. w(y) = 반폭, zf(x, y) = 바깥 면의 z (앞 -)."""
    V, F, m = [], [], nx + 1
    for back in (0, 1):
        for j in range(ny + 1):
            y = y0 + (y1 - y0) * j / ny
            for i in range(m):
                x = w(y) * (2 * i / nx - 1)
                V.append((x, y, zf(x, y) + th * back))
    n = m * (ny + 1)
    for j in range(ny):
        for i in range(nx):
            a = j * m + i
            F += [[a, a + m, a + m + 1], [a, a + m + 1, a + 1], [n + a, n + a + m + 1, n + a + m], [n + a, n + a + 1, n + a + m + 1]]
    edge = [i for i in range(m)] + [j * m + nx for j in range(1, ny + 1)] + [ny * m + i for i in range(nx - 1, -1, -1)] + [j * m for j in range(ny - 1, 0, -1)]
    for a, b in zip(edge, edge[1:] + edge[:1]):
        F += [[a, b, n + b], [a, n + b, n + a]]
    W = np.array(V, float)
    if sum(np.dot(W[f[0]], np.cross(W[f[1]], W[f[2]])) for f in F) < 0:
        F = [f[::-1] for f in F]
    return DR._finish(V, F)


def round_corner(w, y0, r=0.22):
    """아래 모서리를 둥글린 반폭."""
    return lambda y: w - r * (1 - math.sqrt(max(0.0, 1 - max(0.0, (y0 + r - y) / r) ** 2)))


def belly_z(rx, ry, rz, cy, cz, gap, base):
    """배(타원체) 앞면에서 gap 만큼 뜬 면. 배 밖에서는 몸 앞 base."""
    def f(x, y):
        q = 1 - (x / rx) ** 2 - ((y - cy) / ry) ** 2
        return min(base, cz - rz * math.sqrt(max(0.0, q)) - gap)
    return f


def straps(col, x=0.46, z=-0.68):
    """앞치마 목끈: 가슴에서 어깨를 넘어 목 뒤로."""
    P = [(x, 0.5, z), (x, 0.86, z + 0.03), (x + 0.02, 1.08, -0.42), (x, 1.12, 0.0), (x - 0.06, 1.1, 0.4), (x - 0.2, 0.98, 0.6), (0.0, 0.92, 0.62)]
    return [("Torso", lambda: DR.join(*[loft(smooth([(s * a, b, c) for a, b, c in P], 48), [0.062] * 48, 14) for s in (-1, 1)]), col, "grass")]


def blot(part, c, r, col, seed=0, long=1.0, h0=0.064):
    """둥글둥글한 얼룩 한 덩이 (도톰한 판이라 겹쳐 반짝이지 않음). part Head 면 c = (방위, 높이)."""
    def make():
        V, F, nu, nr = [], [], 30, 7
        for j in range(nr + 1):
            t = j / nr
            for i in range(nu):
                a = 2 * math.pi * i / nu
                k = r * t * (1 + 0.12 * math.sin(2 * a + seed) + 0.07 * math.sin(3 * a + 2.1 * seed) + 0.035 * math.sin(7 * a + seed))
                h = h0 * (1 - t ** 5) - 0.03 * t ** 5
                u, v = k * long * math.cos(a), k * math.sin(a)
                u, v = u * math.cos(0.5) - v * math.sin(0.5), u * math.sin(0.5) + v * math.cos(0.5)
                if part == "Head":
                    q = math.radians(c[0]) + u / 0.6
                    V.append((math.sin(q) * (0.6 + h), c[1] + v, -math.cos(q) * (0.6 + h)))
                else:
                    x, y = c[0] + u, c[1] + v
                    V.append((x, y, c[2](x, y) - h))
        for j in range(nr):
            for i in range(nu):
                a, b = j * nu + i, j * nu + (i + 1) % nu
                F += [[a, a + nu, b + nu], [a, b + nu, b]] if j else [[a, a + nu, b + nu]]
        W = np.array(V, float)
        f = F[nu * 3]
        n = np.cross(W[f[1]] - W[f[0]], W[f[2]] - W[f[0]])
        o = W[f[0]] * [1, 0, 1] if part == "Head" else np.array([0, 0, -1.0])
        if np.dot(n, o) < 0:
            F = [g[::-1] for g in F]
        return DR._finish(V, F)
    return (part, make, col, "grass")


def soot(part, c, r, seed=0):
    """그을음: 옅은 잿빛 번짐 위에 작고 짙은 자국."""
    k = 0.45 * r
    d = (c[0] + (math.degrees(k * 0.4) if part == "Head" else k * 0.4), c[1] - k * 0.3) + tuple(c[2:])
    return [blot(part, c, r, SOOT_L, seed, 1.4, 0.05), blot(part, d, 0.52 * r, SOOT, seed + 2, 1.3, 0.095)]


def curl_stache(big=True):
    """끝이 동그랗게 말려 올라간 콧수염 (굵은 곱슬 다발 세 겹). big=False: 짧은 것."""
    out = []
    at = lambda s, a, y, o=0.045: (s * (0.6 + o) * math.sin(a), y, -(0.6 + o) * math.cos(a))
    for s in (-1, 1):
        if big:
            for dy, o in ((0.0, 0.055), (0.03, 0.04)):           # 입은 가리지 않게 코밑에만
                P = [(0.03, -0.115), (0.16, -0.13), (0.32, -0.165), (0.49, -0.17), (0.63, -0.115), (0.64, -0.03), (0.56, -0.02), (0.545, -0.07)]
                P = P if dy == 0 else P[:4]
                out.append(loft(smooth([at(s, a, y + dy, o) for a, y in P], 30), list(np.interp(np.linspace(0, 1, 30), [0, 0.25, 0.6, 1], [0.042, 0.056, 0.046, 0.028])), 14))
        else:
            out.append(loft(smooth([at(s, a, y) for a, y in ((0.03, -0.12), (0.14, -0.125), (0.27, -0.145), (0.36, -0.165))], 16), list(np.interp(np.linspace(0, 1, 16), [0, 0.4, 1], [0.036, 0.046, 0.028])), 14))
    return DR.join(*out)


BAKE_RIM = (0.45, 0.36, 0.22)


def baker_hat(off, col="#FBF6EA", band="#E6DAC0"):
    """짧고 납작한 빵 굽는 모자: 도톰한 테 + 위가 조금 넓은 낮은 몸통 (굵은 주름 여덟)."""
    off = max(off, 0.12)
    ri = 0.6 + off
    prof = [(ri - 0.05, 0.0), (ri + 0.03, 0.0), (ri + 0.1, 0.08), (ri + 0.11, 0.19), (ri + 0.04, 0.28), (0.45, 0.325), (0.0, 0.335), (0.0, 0.05), (ri - 0.05, 0.0)]
    top = SV.revolve(prof, 112, 6, (0, 0.57, 0.02), wob=lambda t, h: 1 + 0.022 * math.cos(8 * t) * _ss(h, 0.1, 0.5))
    return [(PK._crown(CV.rim_line(*BAKE_RIM), off, 0.0), band), (SV._band(BAKE_RIM, off + 0.055, 0.2), band), (top, col)]


PK.HAT_FN["bake"] = (BAKE_RIM, baker_hat)


def bow_at(c, k=1.0):
    """도톰한 리본: 고리 둘 + 꼬리 둘 + 매듭."""
    c = np.array(c, float)
    out = [DR.ball(c, (0.085 * k, 0.09 * k, 0.09 * k), 22, 14)]
    for s in (-1, 1):
        lp = [(0.03, 0.0, -0.03), (0.17, 0.11, -0.06), (0.31, 0.1, -0.04), (0.33, -0.02, -0.03), (0.18, -0.06, -0.04), (0.04, 0.0, -0.03)]
        out.append(loft(smooth([c + k * np.array([s * a, b, d]) for a, b, d in lp], 30), [0.055 * k] * 30, 14))
        out.append(loft(smooth([c + k * np.array([s * a, b, d]) for a, b, d in ((0.03, -0.03, -0.02), (0.11, -0.16, -0.05), (0.17, -0.31, -0.03))], 12), list(np.linspace(0.05, 0.075, 12) * k), 14))
    return DR.join(*out)


def braid_parts(hair_col, seed, low, out, fat, tie_col, bow=False):
    e = wl_hair_b.braid_axis(low, out)[-1]
    c = (-e[0], e[1], e[2])
    ms = [("Head", lambda: wl_hair_b.side_braid(seed, low, out, fat), hair_col, "hair"), ("Head", lambda: DR.ball(c, (0.165 * fat, 0.085, 0.16 * fat), 32, 16), tie_col, "grass")]
    return ms + ([("Head", lambda: bow_at((c[0], c[1], c[2] - 0.16 * fat), 0.95), tie_col, "grass")] if bow else [])


def shawl(col, dark):
    """어깨를 덮는 도톰한 숄: 몸통·팔 덮개 + 앞에서 엇갈려 매듭지은 두 자락."""
    ex = [("Torso", [(0, 0.63, 0, 2.12, 0.86, 1.24)], col), ("Torso", [(0, 0.19, 0, 2.18, 0.16, 1.34)], dark)]
    for a in ARMS:                                              # 아랫단 높이를 몸통과 맞춤
        ex += [(a, [(0, 0.645, 0, 1.16, 0.85, 1.16)], col), (a, [(0, 0.195, 0, 1.28, 0.16, 1.28)], dark)]
    tails = [lambda s=s: loft(smooth([(s * 0.03, 0.3, -0.76), (s * 0.12, 0.12, -0.79), (s * 0.2, -0.12, -0.77)], 14), list(np.linspace(0.08, 0.13, 14)), 16) for s in (-1, 1)]
    ring = lambda: DR.ring_tube(DR._neck_path(0.68, 0.57, 0.9, 1.1), lambda a, b: (0.14, 0.15))
    return ex, [("Torso", ring, col, "plain"), ("Torso", lambda: DR.ball((0, 0.33, -0.76), (0.14, 0.13, 0.11), 26, 16), dark, "grass")] + [("Torso", t, col, "grass") for t in tails]


def fleece(col):
    """몽실몽실한 양털 조끼: 앞이 트인 두 판과 등판 (굵은 굴곡만)."""
    out = []
    bump = lambda x, y, z: 0.045 * math.sin(7.5 * x + 1.3 * math.sin(5 * y)) * math.cos(6.5 * y + 2 * z)
    for s, y0 in ((-1, -0.78), (1, -0.78)):
        g = DR.ball((0, 0, 0), 1.0, 56, 40)
        V = np.array(g["verts"])
        P = np.sign(V) * np.abs(V) ** 0.42                       # 모서리가 둥근 상자
        P = P * [0.38, 0.9, 0.64] + [s * 0.71, 0.02, 0.0]
        P = P + V * np.array([[bump(*p)] for p in P])
        out.append(DR._finish(P, g["faces"]))
    g = DR.ball((0, 0, 0), 1.0, 64, 40)
    V = np.array(g["verts"])
    P = np.sign(V) * np.abs(V) ** 0.42 * [1.0, 0.89, 0.2] + [0, 0.02, 0.51]
    P = P + V * np.array([[bump(*p)] for p in P])
    out.append(DR._finish(P, g["faces"]))
    return [("Torso", (lambda m=m: m), col, "grass") for m in out]


def flower(c, r, petal, core="#F6CF5A"):
    c = np.array(c, float)
    ps = [DR.ball(c + [r * 0.8 * math.cos(a), r * 0.8 * math.sin(a), 0.0], (r * 0.62, r * 0.62, r * 0.42), 18, 12) for a in np.linspace(0, 2 * math.pi, 5, endpoint=False) + math.pi / 2]
    return DR.join(*ps), petal, DR.ball(c + [0, 0, -r * 0.3], (r * 0.5, r * 0.5, r * 0.4), 18, 12), core


def flowers(part, items):
    out = []
    for c, r, col in items:
        p, pc, k, kc = flower(c, r, col)
        out += [(part, (lambda p=p: p), pc, "grass"), (part, (lambda k=k: k), kc, "grass")]
    return out


def snow_on(spots):
    """머리에 소복이 앉은 눈: 크기가 다른 납작한 덩이 셋씩. (방위, 높이각, 반지름)"""
    ms = []
    for a, e, r in spots:
        for da, de, k in ((0, 0, 1.0), (17, -7, 0.72), (-15, 6, 0.64)):
            x, y = math.radians(a + da / max(0.35, math.cos(math.radians(e)))), math.radians(min(88, e + de))
            d = np.array([math.sin(x) * math.cos(y), math.sin(y), -math.cos(x) * math.cos(y)])
            ms.append(DR.ball(on_surface(d, 0.15), (r * k * 1.15, r * k * 0.75, r * k * 1.15), 24, 16))
    return DR.join(*ms)


# ------------------------------------------------------------------ 빵집 아저씨
BK_SKIN, BK_HAIR, SHIRT, SHIRT_D = "#EFC19A", "#7B4A2C", "#C98F5E", "#A8714A"
APR, APR_D = "#F6F0E2", "#DCD0B8"


def baker():
    bz = belly_z(0.98, 0.86, 0.5, -0.14, -0.38, 0.1, -0.64)
    tum = lambda: DR.ball((0, -0.14, -0.38), (0.97, 0.84, 0.5), 48, 32)
    apron = lambda: sheet(round_corner(0.84, -1.0, 0.2), -1.0, 0.56, bz)
    ex = DR.cuffs(ARMS, -0.06, 0.24, SHIRT_D, 1.18) + [(l, [(-sx * 0.05, 0.46, -0.66, 0.92, 1.0, 0.12)], APR) for l, sx in zip(LEGS, (-1, 1))]
    ex += [("Torso", [(0, -0.62, 0.02, 2.14, 0.17, 1.14)], APR_D)]
    ms = [("Torso", tum, SHIRT, "grass"), ("Torso", apron, APR, "grass"), ("Torso", SV.neck_ring, SHIRT_D, "plain"), ("Head", curl_stache, BK_HAIR, "grass")] + straps(APR_D)
    ms += [blot("Torso", (0.36, -0.4, bz), 0.2, FLOUR, 1), blot("Torso", (-0.42, 0.06, bz), 0.15, FLOUR, 4), blot("Head", (-47, -0.12), 0.085, FLOUR, 2)]
    ms += [blot(a, (sx * 0.1, 0.42, lambda x, y: -0.5), 0.16, FLOUR, 3 + sx) for a, sx in zip(ARMS, (-1, 1))]
    return dict(Q(BK_SKIN, ("wl_crop", BK_HAIR), 3411, 1.02, ex, ms, ((-0.68, "#7A624C"), (-0.92, "#5B3D2A"), (-2, "#35241A")), 0.45,
                  kind="hoodie", main=SHIRT, trim=SHIRT, inner=SHIRT, arm=SHIRT, sleeve=-0.06), pkhat=("bake",))


def baker_young():
    fz = lambda x, y: -0.68
    ex = DR.cuffs(ARMS, -0.06, 0.24, "#8FA0A8", 1.18) + [(l, [(-sx * 0.05, 0.46, -0.66, 0.92, 1.0, 0.12)], APR) for l, sx in zip(LEGS, (-1, 1))]
    ex += [("Torso", [(0, -0.62, 0.02, 2.14, 0.17, 1.14)], APR_D)]
    ms = [("Torso", lambda: sheet(round_corner(0.8, -1.0, 0.2), -1.0, 0.56, fz), APR, "grass"), ("Torso", SV.neck_ring, "#8FA0A8", "plain"), ("Head", lambda: curl_stache(False), BK_HAIR, "grass")] + straps(APR_D, z=-0.72)
    ms += [*soot("Torso", (0.34, -0.42, fz), 0.27, 1), *soot("Torso", (-0.36, 0.1, fz), 0.22, 4), *soot("Head", (46, -0.08), 0.12, 2), *soot("Head", (-52, 0.1), 0.085, 5)]
    ms += [*soot(ARMS[0], (-0.08, 0.36, lambda x, y: -0.5), 0.2, 2), *soot(LEGS[1], (0.0, 0.3, lambda x, y: -0.72), 0.2, 6)]
    return Q(BK_SKIN, ("curly_tousle", BK_HAIR), 3412, 1.0, ex, ms, ((-0.68, "#6C6258"), (-0.92, "#5B3D2A"), (-2, "#35241A")), 0.45,
             kind="hoodie", main="#B9C6CB", trim="#B9C6CB", inner="#B9C6CB", arm="#B9C6CB", sleeve=-0.06)


# ------------------------------------------------------------------ 할머니 / 꼬마 / 60년 전 할머니
SILVER, CHEST = "#DADDE6", "#8A5232"


def granny():
    ex, ms = shawl(MUSTARD, MUSTARD_D)
    ex = ex + DR.skirt_tail(NAVY, NAVY_D, -0.66) + DR.cuffs(ARMS, -0.58, 0.2, "#D9CBB2", 1.14) + [("Torso", [(0, -0.88, 0, 2.12, 0.2, 1.12)], NAVY_D)]
    return Q("#F0CDAE", ("wl_gather", SILVER), 3413, 0.82, ex, ms + braid_parts(SILVER, 3413, -1.55, 0.05, 1.12, NAVY), ((-0.7, NAVY), (-2, "#5A3E2E")), 0.2,
             kind="hoodie", main="#F2E8D4", trim="#F2E8D4", inner="#F2E8D4", arm="#F2E8D4", sleeve=-0.68)


def kid():
    G, GD, W_ = "#6FA257", "#527F40", "#FBF3E0"
    ex = SV.dress(G, GD, 0.02) + DR.cuffs(ARMS, 0.3, 0.2, GD, 1.16) + [("Torso", [(0, -0.72, 0, 2.12, 0.2, 1.12)], GD)]
    ms = [("Torso", SV.neck_ring, W_, "plain")] + braid_parts(CHEST, 3414, -1.45, 0.0, 1.0, MUSTARD, True)
    return Q("#F8D6B8", ("wl_gather_f", CHEST), 3414, 0.62, ex, ms, ((0.0, G), (-0.62, "skin"), (-0.8, W_), (-2, "#7A4A30")), 0.4,
             kind="hoodie", main=G, trim=G, inner=W_, arm=W_, sleeve=-0.6)


def granny_kid():
    N, ND = "#46598C", "#33446F"
    ex = DR.skirt_tail(N, ND, -0.14) + DR.cuffs(ARMS, -0.54, 0.2, ND, 1.16) + [("Torso", [(0, -0.9, 0, 2.12, 0.18, 1.12)], ND)]
    ring = lambda: DR.ring_tube(DR._neck_path(0.68, 0.58, 0.94, 1.04), lambda a, b: (0.15, 0.15))
    tail = lambda: prism([(0.2, 0.92), (0.5, 0.92), (0.57, 0.3), (0.57, 0.08), (0.2, 0.08), (0.2, 0.3)], -0.84, -0.7)
    ms = [("Torso", ring, MUSTARD, "plain"), ("Torso", tail, MUSTARD, "grass"), ("Torso", lambda: prism([(0.16, 0.18), (0.61, 0.18), (0.61, 0.33), (0.16, 0.33)], -0.89, -0.68), MUSTARD_D, "grass")]
    ms += [("Torso", (lambda y=y: SV.dot(0, y, -0.53, 0.095)), "#E8DCC0", "grass") for y in (-0.2, -0.6)]
    return Q("#F6D3B6", ("wl_gather_f", "#74462C"), 3415, 0.62, ex, ms + braid_parts("#74462C", 3415, -1.45, 0.06, 1.0, ND), ((-0.3, "#8C7C6A"), (-0.72, "#8C7C6A"), (-2, "#5E4030")), 0.4,
             kind="hoodie", main=N, trim=N, inner=N, arm=N, sleeve=-0.6)


# ------------------------------------------------------------------ 대장장이
RED_HAIR = "#B5482A"


def chest(rx=1.08, rz=0.74):
    return KW._barrel([(-0.93, 0.8, 0.4), (-0.93, rx - 0.02, rz - 0.14), (-0.86, rx, rz - 0.1), (-0.4, rx, rz - 0.02), (0.1, rx, rz), (0.5, rx, rz), (0.86, rx, rz - 0.06), (1.03, rx - 0.05, rz - 0.14), (1.09, rx - 0.2, rz - 0.28), (1.09, 0.5, 0.2)])


def smith():
    S, SD = "#7D8A94", "#626E78"
    fz = lambda x, y: -0.9 + 0.1 * abs(x) ** 3
    w = round_corner(0.86, -1.02, 0.2)
    ex = [(a, [(0, 0.55, 0, 1.2, 1.02, 1.2)], S) for a in ARMS] + DR.cuffs(ARMS, 0.02, 0.26, SD, 1.3)
    ex += [(l, [(-sx * 0.05, 0.42, -0.7, 0.94, 1.08, 0.12)], LEATHER) for l, sx in zip(LEGS, (-1, 1))]
    ex += [(l, [(0, -0.72, 0, 1.12, 0.6, 1.12)], "#4A3226") for l in LEGS]
    ms = [("Torso", chest, S, "grass"), ("Torso", lambda: sheet(w, -1.02, 0.6, fz), LEATHER, "grass"),
          ("Torso", lambda: sheet(round_corner(0.5, -0.66, 0.14), -0.66, -0.2, lambda x, y: fz(x, y) - 0.07), LEATHER_D, "grass"),
          ("Torso", lambda: KW._barrel([(-0.76, 0.95, 0.6), (-0.76, 1.13, 0.77), (-0.6, 1.13, 0.77), (-0.6, 0.95, 0.6)]), LEATHER_D, "grass")]
    ms += straps(LEATHER_D, 0.5, -0.96)
    return Q("#D99E73", ("wl_smith", RED_HAIR), 3416, 1.12, ex, ms, ((-0.44, "#5A5149"), (-2, "#3A271D")), 0.45, kind="hoodie", main=S, trim=S, inner=S, arm=S, sleeve=0.04)


def smith_young():
    C, CD = "#8C7B62", "#6D5F4A"
    ex = MU.open_shell(C) + MU.sleeves(C, CD, -0.52, 1.26, 0.22) + DR.skirt_tail(C, CD, 0.1) + KW.patches((ARMS[1], 0.0, 0.0, 0.5, 0.46, "#5F7480"), (LEGS[0], -0.1, 0.5, 0.46, 0.42, "#A5633F"))
    ex = [(p, [(b[0], b[1], b[2] - (0.16 if p in ARMS + LEGS and len(bs) == 1 and b[5] == 0.2 else 0.0)) + tuple(b[3:]) for b in bs], c) for p, bs, c in ex]
    ms = [("Torso", (lambda s=s: prism([(s * x, y) for x, y in ((0.16, 1.0), (0.86, 1.0), (0.82, 0.66), (0.42, 0.44))], -0.8, -0.64)), CD, "grass") for s in (-1, 1)]
    return Q("#DDA57B", ("wl_smith0", RED_HAIR), 3417, 1.10, ex, ms, ((-0.5, "#5B5F6B"), (-2, "#453024")), 0.45, kind="cardi", main=C, inner="#D8CDB6", waist="#5B4634", arm=C, sleeve=-0.56)


# ------------------------------------------------------------------ 십 년 뒤 새로 온 아이
def newcomer():
    C, CD = "#8398AA", "#667B8D"
    ex = MU.sleeves(C, CD, -0.42, 1.18, 0.2) + DR.skirt_tail(C, CD, 0.06) + [("Torso", [(0, -0.05, 0, 2.12, 2.0, 1.16)], C), ("Torso", [(0, -0.1, -0.62, 0.3, 1.86, 0.12)], CD)]
    ex += [("Torso", [(0.56, -0.34, -0.63, 0.56, 0.5, 0.16)], "#B98A5C"), ("Torso", [(-0.58, 0.26, -0.63, 0.46, 0.44, 0.16)], "#A6606A"), (LEGS[0], [(-0.12, 0.44, -0.64, 0.5, 0.42, 0.14)], "#7F9A6E"),
           (ARMS[1], [(0.0, 0.34, -0.62, 0.48, 0.44, 0.16)], "#C9A65C")]
    ms = [("Torso", SV.neck_ring, CD, "plain"), ("Head", lambda: snow_on([(10, 74, 0.17), (-60, 58, 0.14), (95, 52, 0.15), (170, 60, 0.18), (-140, 42, 0.13)]), "#F7FAFF", "grass"),
          ("Torso", lambda: DR.join(*[DR.ball(c, r, 24, 14) for c, r in (((0.84, 1.05, -0.14), (0.15, 0.09, 0.2)), ((0.8, 1.05, 0.12), (0.17, 0.12, 0.19)), ((-0.84, 1.05, 0.08), (0.15, 0.11, 0.21)), ((-0.8, 1.05, -0.2), (0.16, 0.08, 0.16)))]), "#F7FAFF", "grass")]
    return Q("#F1CBAA", ("wl_shag", "#8D7F74"), 3418, 0.66, ex, ms, ((-0.5, "#6B6470"), (-0.74, "#6B6470"), (-2, "#5C463A")), 0.35, kind="hoodie", main=C, trim=C, inner=C, arm=C, sleeve=-0.46)


# ------------------------------------------------------------------ 마을 사람들
def flower_lady():
    D, DD, A = "#B8627A", "#97495F", "#F4E9D2"
    ex = DR.skirt_tail(D, DD, -0.6) + DR.cuffs(ARMS, 0.0, 0.22, A, 1.18) + [(l, [(-sx * 0.05, 0.42, -0.7, 0.86, 0.96, 0.12)], A) for l, sx in zip(LEGS, (-1, 1))]
    ex += [("Torso", [(0, -0.72, 0, 2.14, 0.2, 1.14)], "#6F9A62")]
    ms = [("Torso", lambda: sheet(lambda y: 0.66, -0.1, 0.52, lambda x, y: -0.65), A, "grass"), ("Torso", lambda: sheet(round_corner(0.62, -0.68, 0.24), -0.68, -0.14, lambda x, y: -0.82, 0.24), "#6F9A62", "grass"), ("Torso", SV.neck_ring, A, "plain")]
    ms += straps("#E0D0B0", 0.44, -0.69) + flowers("Torso", [((-0.36, 0.04, -0.82), 0.17, "#F2A33C"), ((0.02, 0.12, -0.84), 0.18, "#FFF7EA"), ((0.38, 0.03, -0.82), 0.17, "#8C7BD0")])
    return dict(Q("#EFC4A0", ("soft_bun", "#5C3A2C"), 3421, 0.96, ex, ms, ((-0.7, D), (-2, "#6B4630")), 0.45, kind="hoodie", main=D, trim=D, inner=D, arm=D, sleeve=0.0), pkhat=("band", "#6F9A62", "#54794A"))


def postman():
    J, JD, C = "#3F7F86", "#2E6067", "#F1E6CE"
    ex = MU.open_shell(J) + DR.cuffs(ARMS, -0.5, 0.24, JD, 1.18) + [("Torso", [(0, -0.92, 0, 2.2, 0.2, 1.3)], JD)]
    ms = MU.flaps(C, z=-0.7, x0=0.1) + SV.satchel(LEATHER, LEATHER_D)
    ms = [(p, (lambda f=f: DR._finish(np.array(f()["verts"]) - [0, 0, 0.1], f()["faces"])) if c in (LEATHER, LEATHER_D) else f, c, k) for p, f, c, k in ms]
    ms += [("Torso", lambda: DR.join(prism([(0.28, -0.42), (0.6, -0.42), (0.6, -0.08), (0.28, -0.08)], -0.83, -0.75)), "#FFFDF4", "grass"), ("Torso", lambda: prism([(0.5, -0.42), (0.76, -0.42), (0.76, -0.16), (0.5, -0.16)], -0.92, -0.86), "#F0D9A8", "grass")]
    return dict(Q("#E3B089", ("sv_crop", "#3B2D28"), 3422, 1.03, ex, ms, ((-0.6, "#5E6470"), (-2, "#3B2A20")), 0.5, kind="cardi", main=J, inner=C, waist=JD, arm=J, sleeve=-0.6), pkhat=("flat", J, JD, "#25484D"))


def shepherd():
    S, SD, F_ = "#8FA85E", "#738A48", "#F3EBD9"
    ex = DR.cuffs(ARMS, -0.5, 0.2, SD, 1.15) + [(l, [(0, -0.6, 0, 1.14, 0.5, 1.14)], LEATHER_L) for l in LEGS] + DR.cuffs(LEGS, -0.34, 0.16, LEATHER_D, 1.24)
    ker = lambda: DR.join(DR.ring_tube(DR._neck_path(0.68, 0.6, 0.98, 1.07), lambda a, b: (0.13, 0.13)), prism([(-0.3, 0.92), (0.3, 0.92), (0.0, 0.5)], -0.76, -0.6))
    ms = fleece(F_) + [("Torso", ker, "#C8573E", "plain")]
    return Q("#DDA87E", ("curly_tousle", "#D0A45C"), 3423, 1.0, ex, ms, ((-0.34, "#7B6A55"), (-2, "#4A3324")), 0.35, kind="hoodie", main=S, trim="#5B4634", inner=S, arm=S, sleeve=-0.56)


WL_CAST_B = {"wl_bk": baker(), "wl_gr": granny(), "wl_kd": kid(), "wl_sm": smith(), "wl_nw": newcomer(), "wl_gr_kid": granny_kid(), "wl_bk_y": baker_young(), "wl_sm_y": smith_young(),
             "wl_v0": flower_lady(), "wl_v1": postman(), "wl_v2": shepherd()}
PK.PK_CAST.update(WL_CAST_B)


def check(name):
    s = WL_CAST_B[name]
    h = dict(s, ng_hair=("wl_smith0", s["ng_hair"][1])) if s["ng_hair"][0] == "wl_smith" else s      # 턱수염은 턱과 함께 가슴 위로 내려옴
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(h))


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(WL_CAST_B)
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
