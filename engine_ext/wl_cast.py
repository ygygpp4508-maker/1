# -*- coding: utf-8 -*-
"""34편 "세상에서 제일 약한 자물쇠" 주인공 제비. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 영화·애니·게임의 인물·로고·의상을 따르지 않음 (상표·글자 없음). 몸·옷 칠하기·모자 틀·검사는 pk_cast(28편)를 그대로 쓰고
천 덮개(망토, 조각 이불), 열쇠 꾸러미, 구리 냄비, 가죽 앞치마만 더함. 표정은 새로 리빌딩한 세트만:
    python make_faces_rb.py <engine_root> wl:jb,extra
    python wl_cast.py <engine_root> [name ...]   /   python wl_cast.py --check [name ...]

망토와 이불은 몸통 덮개 + 두 팔 덮개로 나뉘어 팔 덮개가 팔을 따라 움직이므로, 팔을 들거나 뻗어도 뚫리지 않음.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sv_cast as SV  # noqa: E402
import wl_hair  # noqa: E402

PK, DR, MU, CV, GP = SV.PK, SV.DR, SV.MU, SV.CV, SV.GP
Q, prism, tube, loft, smooth, revolve = SV.Q, SV.prism, SV.tube, SV.loft, SV.smooth, SV.revolve
ARMS, LEGS, _ss = SV.ARMS, SV.LEGS, SV._ss
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = wl_hair

NIGHT, SILVER = "#1C2340", "#C9D3E8"
WINE, WINE_D, WINE_L = "#7A2F4F", "#5B2039", "#9A4668"
CREAM, CREAM_D, INK, BOOT, BOOT_D = "#F6EBD3", "#E2D2AE", "#34363F", "#7A4B2C", "#55331D"
BRASS, BRASS_L, BRASS_D = "#D9A441", "#F3CF7A", "#8C6A3A"
LEATHER, LEATHER_D = "#A9683A", "#7F4A27"
COPPER, COPPER_L, COPPER_D = "#B9613A", "#DB8A5E", "#7E3D22"
QUILT = ("#C95F4B", "#E9C46A", "#5E8C8A", "#F1E3C6", "#8A6BA0")
SKIN = "#F5CFAE"


# ------------------------------------------------------------------ 천 덮개 (위아래가 막힌 입체, 면끼리 겹치지 않음)
def _section(a, b, n, g, zin=-0.4, m=132):
    """둥근 네모 단면 (x 반폭 a, z 반폭 b). g > 0 이면 앞 가운데 |x| < g 가 몸 속으로 들어가 열림. 앞 가장자리에서 뒤를 돌아 반대 가장자리까지."""
    f0 = math.atan2(g, b) if g else 0.0
    F = np.linspace(f0, 2 * math.pi - f0, 721)
    r = (np.abs(np.sin(F) / a) ** n + np.abs(np.cos(F) / b) ** n) ** (-1 / n)
    P = np.stack([r * np.sin(F), -r * np.cos(F)], 1)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    k = m - 6 if g else m + 1
    q = np.linspace(0, s[-1], k)
    P = np.stack([np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])], 1)
    if not g:
        return P[:-1]
    e = [(g - 0.035, -b + 0.02), (g - 0.05, -b + 0.06), (g - 0.05, zin)]
    return np.concatenate([[(x, z) for x, z in e[::-1]], P, [(-x, z) for x, z in e]])


def drape(y0, y1, size, n, gap=None, fold=0.0, kf=9, nv=40, cells=None, puff=0.0, m=132, phase=0.0, wave=0.0, dip=0.0):
    """위 y1 에서 아래 y0 까지 내려오는 천. size(v) -> (a, b), gap(v) -> 앞 열림 반폭.
    dip: 턱이 닿는 목 앞쪽 윗선을 이만큼 낮춤.
    cells(i 칸 비율, v) -> (색 번호, 칸 안 좌표 p, q). 색 번호마다 메시 하나씩 돌려줌."""
    vs = np.concatenate([[0.0, 0.012, 0.03], np.linspace(0.06, 0.985, nv), [1.0]])
    inset = lambda v: 0.035 * (1 - _ss(v, 0.0, 0.05)) + 0.03 * _ss(v, 0.985, 1.0)
    G, C = [], []
    for v in vs:
        a, b = size(v)
        S = _section(a - inset(v), b - inset(v), n, gap(v) if gap else 0.0, m=m)
        row, cr = [], []
        for i, (x, z) in enumerate(S):
            u = i / len(S)
            w = fold * _ss(v, 0.1, 1.0) * math.cos(2 * math.pi * kf * u + phase)
            c, p, q = cells(u, v) if cells else (0, 0.0, 0.0)
            w += puff * (1 - p ** 4) * (1 - q ** 4)
            edge = abs(z) > 0.45 or abs(x) > 0.45
            h = np.array([x, z]) / math.hypot(x, z)
            if gap and abs(x) < gap(v) + 0.03 and z < 0:
                w = 0.0 if not edge else w * 0.3
            low = dip * (1 - _ss(abs(x), 0.5, 0.82)) * _ss(-z, 0.25, 0.45) * (1 - _ss(v, 0.0, 0.6))
            row.append((x + h[0] * w, y1 + (y0 - y1) * v - low + wave * _ss(v, 0.7, 1.0) * math.sin(2 * math.pi * (kf - 2) * u + 1.0), z + h[1] * w))
            cr.append(c)
        G.append(row)
        C.append(cr)
    G = np.array(G)
    nv_, nu = G.shape[:2]
    parts = {}

    def add(col, tri):
        V, F, ix = parts.setdefault(col, ([], [], {}))
        f = []
        for key, pt in tri:
            if key not in ix:
                ix[key] = len(V)
                V.append(pt)
            f.append(ix[key])
        F.append(f)
    for j in range(nv_ - 1):
        for i in range(nu):
            k = (i + 1) % nu
            q = [((j, i), G[j, i]), ((j, k), G[j, k]), ((j + 1, k), G[j + 1, k]), ((j + 1, i), G[j + 1, i])]
            um, vm = (i + 0.5) / nu, (vs[j] + vs[j + 1]) / 2
            c = cells(um, vm)[0] if cells else 0
            add(c, [q[0], q[1], q[2]])
            add(c, [q[0], q[2], q[3]])
    for j, up in ((0, True), (nv_ - 1, False)):                    # 위아래 마개
        c = cells(0.5, 0.0 if up else 1.0)[0] if cells else 0
        E = G[j]
        flat = np.full(len(E), y1 - 0.03) if up else E[:, 1]       # 윗면은 어깨 위로 평평하게 두고 바깥 테두리만 낮춤
        I = np.stack([np.clip(E[:, 0], -0.86, 0.86), flat, np.clip(E[:, 2], -0.47, 0.47)], 1)   # 몸 속으로 곧게 들어가는 안쪽 선 (앞 열린 곳을 가로지르지 않음)
        mid = np.array([0.0, flat.mean(), 0.0])
        for i in range(nu):
            k = (i + 1) % nu
            e0, e1, n0, n1 = (("e", j, i), E[i]), (("e", j, k), E[k]), (("i", j, i), I[i]), (("i", j, k), I[k])
            for t in ([n0, e0, e1], [n0, e1, n1], [(("c", j), mid), n0, n1]):
                if np.linalg.norm(np.cross(t[1][1] - t[0][1], t[2][1] - t[0][1])) > 1e-7:
                    add(c, t if up else t[::-1])
    out = {}
    for c, (V, F, _ix) in parts.items():
        out[c] = (np.array(V), F)
    V, F = out[cells(0.5, 0.5)[0] if cells else 0]                 # 바깥을 보게 방향 맞춤 (뒤 가운데 면 기준)
    s = 0.0
    for f in F:
        A, B, D = V[f[0]], V[f[1]], V[f[2]]
        nrm, ctr = np.cross(B - A, D - A), (A + B + D) / 3
        if abs(nrm[1]) < 0.5 * np.linalg.norm(nrm):
            s += float(nrm[0] * ctr[0] + nrm[2] * ctr[2])
    side = -1 if s < 0 else 1
    res = {}
    for c, (V, F) in out.items():
        fx = []
        for f in F:
            fx.append(f if side > 0 else f[::-1])
        res[c] = (V, fx)
    return res


def cloth(part, cols, **k):
    """drape 를 부품 목록으로."""
    M = drape(**k)
    return [(part, (lambda V=V, F=F: DR._finish(V, F)), cols[c], "grass") for c, (V, F) in M.items()]


def cape():
    """허리 위까지 오는 짧은 망토. 앞은 목에서 여미고 아래로 벌어짐. 아랫단은 짙은 자주."""
    band = lambda u, v: (1 if v > 0.855 else 0, 0.0, 0.0)
    out = cloth("Torso", (WINE, WINE_D), y0=-0.02, y1=1.075, size=lambda v: (1.06 + 0.03 * v, 0.665 + 0.085 * v), n=10, gap=lambda v: 0.13 + 0.34 * v ** 0.8, fold=0.034, kf=11, cells=band, dip=0.12)
    for a, ph in zip(ARMS, (0.0, 0.9)):
        out += cloth(a, (WINE, WINE_D), y0=0.06, y1=1.085, size=lambda v: (0.6 + 0.05 * v, 0.6 + 0.05 * v), n=4.5, fold=0.024, kf=8, cells=band, phase=ph)
    ring = lambda: DR.ring_tube(DR._neck_path(0.66, 0.6, 0.94, 1.08), lambda a, b: (0.1, 0.1))
    return out + [("Torso", ring, WINE_L, "grass"), ("Torso", lambda: DR.ball((0, 0.8, -0.75), (0.145, 0.145, 0.085), 30, 18), BRASS_L, "grass")]


def quilt():
    """어깨에 두른 두꺼운 조각 이불. 칸마다 도톰하게 부풀고, 색은 칸을 따라 나뉨."""
    def grid(nu, nv, s0):
        def f(u, v):
            a, b = min(u, 0.99999) * nu, min(v, 0.99999) * nv
            i, j = int(a), int(b)
            return (i * 2 + j * 3 + s0 + (i * j) % 2) % 5, 2 * (a - i) - 1, 2 * (b - j) - 1
        return f
    out = cloth("Torso", QUILT, y0=-0.98, y1=1.055, size=lambda v: (1.07 + 0.03 * v, 0.7 + 0.2 * v), n=9, gap=lambda v: 0.34 + 0.2 * v, cells=grid(11, 4, 0), puff=0.075, nv=56, m=182)
    for a, s0 in zip(ARMS, (1, 3)):
        out += cloth(a, QUILT, y0=-0.42, y1=1.15, size=lambda v: (0.62 + 0.07 * v, 0.62 + 0.07 * v), n=4.5, cells=grid(8, 3, s0), puff=0.07, nv=48, m=152)
    roll = lambda: DR.ring_tube(lambda a: np.array([0.86 * math.sin(a), 1.11 - 0.11 * max(0.0, math.cos(a)), -0.72 * math.cos(a)]), lambda a, b: (0.13, 0.13))
    return out + [("Torso", roll, "#F1E3C6", "grass")]


# ------------------------------------------------------------------ 열쇠, 허리띠, 장화
def key(x, y, z, ang, k=1.0):
    """굵은 열쇠 하나: 둥근 고리 + 몸대 + 이빨 두 개 (고리에서 아래로 늘어짐)."""
    ring = tube([(0.115 * math.sin(t), -0.13 + 0.115 * math.cos(t), 0) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)], 0.042, True, 12)
    rod = loft([(0, -0.27, 0), (0, -0.4, 0), (0, -0.62, 0)], (0.045, 0.045, 0.045), 14)
    teeth = [prism([(0.0, h - 0.045), (w, h - 0.045), (w, h + 0.045), (0.0, h + 0.045)], -0.038, 0.038) for h, w in ((-0.58, 0.16), (-0.46, 0.12))]
    m = DR.join(ring, rod, *teeth)
    V = np.array(m["verts"]) * k
    a = math.radians(ang)
    V = np.stack([V[:, 0] * math.cos(a) - V[:, 1] * math.sin(a) + x, V[:, 0] * math.sin(a) + V[:, 1] * math.cos(a) + y, V[:, 2] + z], 1)
    return DR._finish(V, m["faces"])


def keys(x=0.56, y=-0.86):
    """허리띠에 걸린 큰 고리와 굵은 열쇠 세 개."""
    hoop = lambda: tube([(x + 0.13 * math.sin(t), y - 0.03 + 0.13 * math.cos(t), -0.74) for t in np.linspace(0, 2 * math.pi, 32, endpoint=False)], 0.036, True, 12)
    return [("Torso", hoop, BRASS_D, "grass"), ("Torso", lambda: key(x - 0.05, y - 0.05, -0.83, -24), BRASS, "grass"),
            ("Torso", lambda: key(x + 0.05, y - 0.06, -0.75, 22, 0.92), "#B9BEC8", "grass"), ("Torso", lambda: key(x, y - 0.08, -0.93, -1, 0.96), BRASS_L, "grass")]


def belt():
    b = [("Torso", [(0, -0.925, 0, 2.12, 0.3, 1.22)], BOOT_D)]
    buckle = lambda: tube([(-0.15, -1.0, -0.66), (0.15, -1.0, -0.66), (0.15, -0.8, -0.66), (-0.15, -0.8, -0.66)], 0.042, True, 12)
    return b, [("Torso", buckle, BRASS, "grass")]


def boots():
    """목이 접힌 갈색 장화."""
    return DR.cuffs(LEGS, -0.3, 0.22, BOOT_D, 1.16) + DR.cuffs(LEGS, -0.62, 0.46, BOOT, 1.08) + [(l, [(0, -0.92, -0.03, 1.16, 0.2, 1.24)], BOOT_D) for l in LEGS]


LEG = ((-0.3, INK), (-2, BOOT))
SHIRT = dict(kind="hoodie", main=CREAM, trim=CREAM, inner=CREAM_D, arm=CREAM)


# ------------------------------------------------------------------ 찌그러진 구리 냄비
POT_RIM = (0.47, 0.35, 0.2)


def pot(off):
    """투구처럼 쓴 냄비: 뒤로 살짝 젖혀 앞머리와 눈이 보임. 옆으로 뻗은 긴 손잡이(-x), 우그러진 자국."""
    ri, h, tilt, c = 0.6 + off, 0.52, 10, (0, 0.345, 0.03)
    dents = ((0.62, 0.62, 0.17), (3.7, 0.5, 0.15), (5.6, 0.4, 0.1), (2.2, 0.7, 0.13))

    def wob(t, y):
        w = 1.0
        for a, yy, d in dents:
            q = abs((t - a + math.pi) % (2 * math.pi) - math.pi)
            w -= d * math.exp(-(q / 0.25) ** 2 - ((y - yy) / 0.24) ** 2)
        return w
    ys = np.linspace(0.09, h - 0.12, 14)
    arc = [(ri - 0.02 + 0.12 * math.cos(q), h - 0.12 + 0.12 * math.sin(q)) for q in np.linspace(0, math.pi / 2, 9)]
    prof = [(ri, 0.0), (ri + 0.13, 0.0), (ri + 0.155, 0.03), (ri + 0.13, 0.075)] + [(ri + 0.1, y) for y in ys] + arc + [(0.3, h + 0.01), (0.0, h + 0.012), (0.0, h - 0.06), (ri - 0.1, h - 0.08), (ri, h - 0.2), (ri, 0.0)]
    body = revolve(prof, 110, tilt, c, wob)
    a = math.radians(tilt)
    P = [(-(ri + 0.05), 0.27, 0.0), (-(ri + 0.3), 0.31, 0.0), (-(ri + 0.62), 0.33, 0.0), (-(ri + 0.92), 0.3, 0.0)]
    T = lambda p: (p[0], c[1] + p[1] * math.cos(a) - p[2] * math.sin(a), c[2] + p[1] * math.sin(a) + p[2] * math.cos(a))
    han = loft([T(p) for p in smooth(P, 18)], [0.085 - 0.02 * math.sin(math.pi * t) for t in np.linspace(0, 1, 18)], 18)
    e = T(P[-1])
    eye = tube([(e[0] - 0.13 + 0.115 * math.cos(t), e[1] - 0.01 + 0.115 * math.sin(t), e[2]) for t in np.linspace(0, 2 * math.pi, 30, endpoint=False)], 0.045, True, 12)
    riv = DR.join(*[DR.ball(T((-(ri + 0.115), 0.27, s * 0.17)), (0.05, 0.055, 0.055), 18, 12) for s in (-1, 1)])
    plate = loft([T((-(ri + 0.07), 0.27, z)) for z in np.linspace(-0.22, 0.22, 7)], [0.07] * 7, 16)
    return [(body, COPPER), (DR.join(han, eye, plate), COPPER_D), (riv, COPPER_L)]


PK.HAT_FN["wlpot"] = (POT_RIM, pot)


# ------------------------------------------------------------------ 앞치마, 목도리
def apron(w, y1, low, hide=False):
    """가죽 앞치마: 도톰한 가슴판 + 다리를 따라 움직이는 자락 + 큰 주머니 + 어깨끈."""
    bib = lambda: prism([(-w / 2, -1.13), (w / 2, -1.13), (w / 2, -0.12), (w / 2 - 0.2, 0.12), (w / 2 - 0.24, y1), (-w / 2 + 0.24, y1), (-w / 2 + 0.2, 0.12), (-w / 2, -0.12)], -0.7, -0.58)
    pocket = lambda: prism([(-0.42, -0.2), (0.42, -0.2), (0.42, -0.5), (0.32, -0.62), (-0.32, -0.62), (-0.42, -0.5)], -0.78, -0.66)
    lip = lambda: loft([(x, -0.2, -0.775) for x in np.linspace(-0.4, 0.4, 7)], [0.045] * 7, 14)
    xs = w / 2 - 0.34
    if hide:                                                     # 목도리를 두른 때: 끈의 양 끝이 목도리 속에서 끝남
        front, back = [(xs, y1 - 0.14, -0.63), (xs, 0.75, -0.625), (xs - 0.02, 0.94, -0.5)], [(xs - 0.04, 1.02, 0.42), (xs - 0.03, 0.88, 0.6)]
        runs = [front, back + [(0.2, 0.0, 0.6), (0.05, -0.7, 0.62)]]
    else:
        runs = [[(xs, y1 - 0.14, -0.63), (xs + 0.02, 0.96, -0.63), (xs + 0.02, 1.085, -0.4), (xs + 0.02, 1.09, 0.3), (xs, 0.95, 0.6), (0.2, 0.0, 0.6), (0.05, -0.7, 0.62)]]
    strap = lambda: DR.join(*[loft(smooth([(s * x, y, z) for x, y, z in q], 60), [0.062] * 60, 14) for s in (-1, 1) for q in runs])
    ex = [("Torso", [(0, -0.94, 0.03, 2.1, 0.27, 1.18)], LEATHER_D)]
    for l, sx in zip(LEGS, (-1, 1)):
        hw = w / 4 + 0.02
        ex += [(l, [(sx * (hw - 0.5) - sx * 0.02, (0.96 + low) / 2, -0.62, 2 * hw, 0.96 - low, 0.07)], LEATHER)]
    return ex, [("Torso", bib, LEATHER, "grass"), ("Torso", pocket, LEATHER_D, "grass"), ("Torso", lip, "#C98A55", "grass"), ("Torso", strap, LEATHER_D, "grass")]


def scarf():
    """그 망토로 만든 자주색 목도리: 목을 두른 천 + 앞으로 내린 한 가닥 (짙은 아랫단)."""
    ring = lambda: DR.ring_tube(DR._neck_path(0.7, 0.62, 0.93, 1.03), lambda a, b: (0.16, 0.15))
    tail = lambda: prism([(0.2, 0.96), (0.56, 0.96), (0.66, 0.34), (0.24, 0.3)], -0.91, -0.76)
    hem = lambda: prism([(0.24, 0.3), (0.66, 0.34), (0.69, 0.16), (0.25, 0.12)], -0.91, -0.76)
    return [("Torso", ring, WINE, "grass"), ("Torso", tail, WINE, "grass"), ("Torso", hem, WINE_D, "grass")]


def hair_tie():
    c = np.array(wl_hair.TIE) + [0, 0.0, 0.03]
    return DR.ring_tube(lambda a: c + np.array([0.15 * math.sin(a), 0.03 * math.cos(a), 0.14 * math.cos(a)]), lambda a, b: (0.055, 0.065), 40, 14)


# ------------------------------------------------------------------ 인물
S_JB = 3401


def jb(over=None, hat=None, style="wl_sweep"):
    bx, bm = belt()
    ex = bx + boots() + DR.cuffs(ARMS, -0.6, 0.2, CREAM_D, 1.14)
    s = Q(SKIN, (style, NIGHT), S_JB, 0.90, ex, bm + keys() + (over or cape()), LEG, 0.45, sleeve=-0.66, **SHIRT)
    return dict(s, pkhat=hat) if hat else s


def jw():
    ax, am = apron(1.9, 0.62, -0.42)
    ex = ax + boots() + DR.cuffs(ARMS, -0.02, 0.24, CREAM_D, 1.18)
    return Q(SKIN, ("wl_sweep", NIGHT), S_JB, 0.90, ex, MU.flaps("#FFF6E2", z=-0.62) + am, LEG, 0.45, sleeve=0.0, **SHIRT)


def jo():
    ax, am = apron(1.64, 0.5, -0.12, True)
    ex = ax + boots() + DR.cuffs(ARMS, 0.02, 0.24, CREAM_D, 1.18)
    ms = am + scarf() + [("Head", hair_tie, WINE_L, "grass")]
    return Q("#F1C7A2", ("wl_tied", NIGHT), 3402, 1.04, ex, ms, LEG, 0.45, sleeve=0.04, **SHIRT)


WL_CAST = {"wl_jb": jb(), "wl_jb_pot": jb(hat=("wlpot",), style="wl_sweep_hat"), "wl_jb_quilt": jb(over=quilt()), "wl_jo": jo(), "wl_jw": jw()}


def check(name):
    s = WL_CAST[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


def dye(eng, name):
    """머리: 검남색에서 끝의 은색으로 이어지는 그라데이션을 머릿결 그림에 곱해 넣음 (경계선 없음)."""
    out = os.path.join(eng, "assets", "avatars_classic", name)
    f = os.path.join(out, "hair.png")
    im = np.asarray(Image.open(f).convert("RGB"), dtype=np.float32)
    k = np.array([_ss(v, 0.68, 1.0) for v in np.linspace(0.0, 1.0, im.shape[0])])[:, None, None]   # 그림 맨 위 = 뿌리
    col = PK.hexc(NIGHT) * (1 - k) + PK.hexc(SILVER) * k
    Image.fromarray(np.clip(im * col / 255.0, 0, 255).astype(np.uint8)).save(f)
    f = os.path.join(out, "avatar.json")
    av = json.load(open(f))
    next(a for a in av["accessories"] if a["id"] == name + "_ghair")["tint"] = [1.0, 1.0, 1.0]
    json.dump(av, open(f, "w"))


def build(eng, name):
    PK.PK_CAST = dict(PK.PK_CAST, **WL_CAST)
    PK.build(eng, name)
    dye(eng, name)


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(WL_CAST)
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
