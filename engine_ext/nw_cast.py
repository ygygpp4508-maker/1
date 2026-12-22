# -*- coding: utf-8 -*-
"""25편 "하루 먼저 오는 신문" 인물. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·애니·영화·신문사의 인물·로고·의상을 따르지 않음.

dr_cast(23편)·mu_cast(24편)의 몸·옷 칠하기·메시 부품·검사를 그대로 쓰고, 신문 가방·카메라·금빛 띠·콧수염·우비만 더함.
머리는 nw_hair (새 스타일 windswept, braid_fringe, bald_side, bowl_kid), 표정은 make_faces_nw.py (원래 만화 표정).

    python nw_cast.py <engine_root> [name ...]
    python nw_cast.py --check [name ...]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cl_cast as CL  # noqa: E402
import cv_cast as CV  # noqa: E402
import dr_cast as DR  # noqa: E402
import mu_cast as MU  # noqa: E402
import nw_hair  # noqa: E402
from ng_hair import Hair, on_surface  # noqa: E402

MC, P, BTN = DR.MC, DR.P, DR.BTN
hexc, shade = DR.hexc, DR.shade
ball, disc, tube = DR.ball, DR.disc, MU.tube
ARMS, LEGS = DR.ARMS, DR.LEGS


# ------------------------------------------------------------------ 옷 칠하기 (jacket: 은찬 점퍼, vest: 소이 셔츠+조끼, mayor: 시장 정장)
def _dust(part, p, c, tone):
    """먼지 묻은 자국: 크고 불규칙하게 번진 얼룩 (가장자리는 넓고 부드럽게, 동그란 점이나 작은 점 없음)."""
    o = 1.7 * (ARMS + LEGS + ("Torso",)).index(part)
    x, y, z = p[0] + 0.6 * p[2], p[1], p[2] - 0.4 * p[0]
    x, y = x + 0.22 * math.sin(3.1 * y + o), y + 0.2 * math.sin(3.7 * x + 2 * o)
    f = math.sin(2.6 * x + 1.4 * y + o) + math.sin(-1.7 * x + 3.3 * y + 1.9 * z + 2.3 * o) + 0.45 * math.sin(6.1 * x - 4.3 * y + o)
    k = min(1.0, max(0.0, (f - 0.25) / 1.1))
    k = 0.5 * k * k * (3 - 2 * k)
    return c * (1 - k) + tone * k


def nw_color(part, p, n, spec):
    g = spec.get("dr") or {}
    kind = g.get("kind")
    if kind not in ("jacket", "vest", "mayor"):
        return None
    x, y, z = p
    front = n[2] < -0.5
    M = hexc(g["main"])
    c = None
    if part == "Torso":
        if kind == "jacket":
            c = M
            if front and y > 0.5 and abs(x) < (y - 0.5) * 0.8:
                c = hexc(g["tee"])
            elif front and abs(x) < 0.1:
                c = hexc(g["trim"])                              # 앞 여밈
        elif kind == "vest":
            c = hexc(g["vest"]) if y > 0.9 and abs(x) > 0.5 else (hexc(g["skirt"]) if y < -0.9 else M)
        else:
            c = M
            if front and y > 0.1:
                w = 0.1 + (y - 0.1) * 0.42
                if abs(x) < w:
                    c = hexc(g["tie"]) if abs(x) < 0.12 else hexc(g["inner"])
                elif abs(x) < w + 0.2:
                    c = hexc(g["trim"])                          # 깃
    elif "dust" not in g:
        return None                                              # 팔·다리는 dr_color 그대로
    else:
        c = DR.dr_color(part, p, n, spec)
    if c is not None and "dust" in g:
        c = _dust(part, p, np.array(c, float), hexc(g["dust"]))
    return c


_prev = MC.kingdom_color


def _color(part, p, n, spec):
    c = nw_color(part, p, n, spec)
    return c if c is not None else _prev(part, p, n, spec)


MC.kingdom_color = _color


# ------------------------------------------------------------------ 메시 도우미
def rbox(c, size, r=0.08, rot=0.0, nu=32, nv=16):
    """모서리가 둥근 상자. rot: 앞에서 본 기울기(도)."""
    h = np.array(size, float) / 2 - r
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    R = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1.0]])
    V, N, F = [], [], []
    rows = [math.pi * (j + 0.5) / nv for j in range(nv)]
    for t in rows:
        for i in range(nu):
            a = 2 * math.pi * (i + 0.5) / nu
            d = np.array([math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a)])
            V.append(np.array(c) + R @ (np.sign(d) * h + d * r))
            N.append(R @ d)
    for j in range(nv - 1):
        for i in range(nu):
            a, b, e, f = j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i
            F += [[a, b, e], [a, e, f]]
    for j, sg in ((0, 1), (nv - 1, -1)):                          # 위아래 뚜껑
        m = len(V)
        V.append(np.array(c) + R @ np.array([0, sg * (h[1] + r), 0]))
        N.append(R @ np.array([0, sg, 0.0]))
        for i in range(nu):
            q = [j * nu + i, j * nu + (i + 1) % nu, m]
            F.append(q[::-1] if sg > 0 else q)
    for k, f in enumerate(F):
        p = [V[i] for i in f]
        if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), N[f[0]] + N[f[1]] + N[f[2]]) < 0:
            F[k] = f[::-1]
    return DR._finish(V, F, N)


BELLY = (np.array([0.0, -0.22, -0.24]), np.array([0.94, 0.7, 0.62]))   # 시장 배: 가운데, 세 축 반지름


def _sdf(p, belly):
    d = CV._sdf_box(p)
    if belly:
        q = (p - BELLY[0]) / BELLY[1]
        k0 = np.linalg.norm(q)
        e = k0 * (k0 - 1) / max(1e-6, np.linalg.norm(q / BELLY[1]))
        h = max(0.0, 0.2 - abs(d - e)) / 0.2                     # 배와 가슴 사이를 부드럽게 이음
        d = min(d, e) - h * h * 0.05
    return d


def _grad(p, belly):
    g = np.array([_sdf(p + d, belly) - _sdf(p - d, belly) for d in np.eye(3) * 0.02])
    return g / max(1e-9, np.linalg.norm(g))


def band(key, w, th, gap, belly=False, closed=False, per=14):
    """몸 면을 따라 감기는 납작한 띠 (가방끈·금빛 띠). 단면은 모서리가 둥근 납작한 네모."""
    K = [np.array(k, float) for k in key]
    pts = []
    for a, b in zip(K[:-1], K[1:]):
        pts += [a * (1 - t) + b * t for t in np.linspace(0, 1, per, endpoint=False)]
    if not closed:
        pts.append(K[-1])
    n = len(pts)

    def fit(p):                                                   # 몸 면에서 딱 gap 만큼
        for _ in range(12):
            p = p + _grad(p, belly) * (gap - _sdf(p, belly))
        return p
    for _ in range(4):
        pts = [fit(p) for p in pts]
        pts = [(pts[i - 1] + 2 * pts[i] + pts[(i + 1) % n]) / 4 if closed or 0 < i < n - 1 else pts[i] for i in range(n)]
    nrm = [_grad(p, belly) for p in pts]
    for _ in range(3):
        nrm = [(nrm[i - 1] + 2 * nrm[i] + nrm[(i + 1) % n]) if closed or 0 < i < n - 1 else nrm[i] for i in range(n)]
        nrm = [v / np.linalg.norm(v) for v in nrm]
    prof = [(-0.5, 0.0), (-0.5, 0.65), (-0.46, 0.92), (-0.38, 1.0), (0.38, 1.0), (0.46, 0.92), (0.5, 0.65), (0.5, 0.0)]
    m = len(prof)
    V, F = [], []
    for i in range(n):
        t = pts[(i + 1) % n] - pts[i - 1] if closed or 0 < i < n - 1 else (pts[1] - pts[0] if i == 0 else pts[-1] - pts[-2])
        b = np.cross(t, nrm[i])
        b /= np.linalg.norm(b)
        V += [pts[i] + b * u * w + nrm[i] * v * th for u, v in prof]
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(m):
            a, b, c, d = i * m + k, i * m + (k + 1) % m, j * m + (k + 1) % m, j * m + k
            F += [[a, b, c], [a, c, d]]
    f = F[6]                                                      # 윗면이 바깥을 보게
    if np.dot(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]), nrm[0]) < 0:
        F = [q[::-1] for q in F]
    return DR._finish(V, F)


# ------------------------------------------------------------------ 은찬: 신문 가방 (등 뒤 허리. 앞에서는 넓은 끈과 어깨 너머 신문 두 부가 보임)
BAG, BAG_D, STRAP = "#9A6438", "#74481F", "#6B4220"
PAPER, INK = "#F3EFE4", "#8E929B"
ROLLS = [((-0.8, 0.0, 0.94), (-0.86, 1.5, 0.98), 0.135), ((-0.5, 0.0, 0.9), (-0.47, 1.17, 0.95), 0.13),
         ((0.38, 0.0, 0.92), (0.44, 0.84, 0.95), 0.13)]


def _along(a, b, t):
    return np.array(a) * (1 - t) + np.array(b) * t


def _unit(a, b):
    d = np.array(b, float) - np.array(a, float)
    return d / np.linalg.norm(d)


def roll(a, b, r, nu=28, hole=False):
    """말아 놓은 신문: 윗면이 평평하고 가운데가 살짝 파인 원기둥 (파인 바닥은 INK 원기둥이 보임)."""
    a, t = np.array(a, float), _unit(a, b)
    h = float(np.linalg.norm(np.array(b, float) - a))
    s = np.cross(t, [0, 0, 1.0])
    s /= np.linalg.norm(s)
    u = np.cross(t, s)
    e = 0.02
    prof = [(0.0, 0, 0, -1), (r, 0, 0, -1), (r, 0, 1, 0), (r, h - e, 1, 0), (r, h - e, 0.9, 0.44), (r - e, h, 0.44, 0.9), (r - e, h, 0, 1), (0.0, h, 0, 1)]
    if hole:                                                      # 겉 두루마리는 가운데를 비움
        prof = prof[:-1] + [(r * 0.5, h, 0, 1), (r * 0.5, h, -1, 0), (r * 0.5, h - 0.07, -1, 0)]
    V, N, F = [], [], []
    for q, y, nr, ny in prof:
        for i in range(nu):
            w = 2 * math.pi * i / nu
            d = s * math.cos(w) + u * math.sin(w)
            V.append(a + t * y + d * q)
            N.append((d * nr + t * ny) / math.hypot(nr, ny))
    for k in range(0, len(prof) - 1):
        if k in (1, 3, 5) or (hole and k == 7):
            continue
        for i in range(nu):
            j = (i + 1) % nu
            p, q, x, y = k * nu + i, k * nu + j, (k + 1) * nu + j, (k + 1) * nu + i
            for f in ([p, q, x], [p, x, y]):
                g = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
                if np.linalg.norm(g) > 1e-9:
                    F.append(f if np.dot(g, N[p] + N[y]) > 0 else f[::-1])
    return DR._finish(V, F, N)


def news_bag():
    out = [("Torso", lambda: rbox((-0.1, -0.17, 0.95), (1.72, 1.12, 0.72), 0.13), BAG, "plain"),
           ("Torso", lambda: rbox((-0.1, -0.02, 1.32), (1.5, 0.72, 0.2), 0.08), BAG_D, "plain"),                         # 덮개
           ("Torso", lambda: rbox((-0.1, -0.36, 1.43), (0.3, 0.24, 0.16), 0.05), "#E3B64A", "plain"),                    # 잠금쇠
           ("Torso", lambda: rbox((-0.03, 0.4, 0.95), (0.56, 0.72, 0.24), 0.07, 5), PAPER, "plain"),                     # 접은 신문
           ("Torso", lambda: rbox((-0.04, 0.6, 0.95), (0.4, 0.12, 0.35), 0.03, 5), INK, "plain"),
           ("Torso", lambda: band([(-0.92, -0.45, 0.8), (-1.12, -0.46, 0.3), (-1.12, -0.44, -0.3), (-0.85, -0.3, -0.62), (0.0, 0.36, -0.62), (0.62, 0.86, -0.62),
                                   (0.76, 1.12, -0.25), (0.77, 1.12, 0.25), (0.7, 0.8, 0.62), (0.6, 0.2, 0.8)], 0.27, 0.075, 0.08), STRAP, "plain")]
    for a, b, r in ROLLS:
        out.append(("Torso", lambda a=a, b=b, r=r: roll(a, b, r, hole=True), PAPER, "plain"))
        out.append(("Torso", lambda a=a, b=b, r=r: roll(_along(a, b, 0.6), _along(a, b, 1.0) - _unit(a, b) * 0.045, r * 0.5 + 0.034), INK, "plain"))
        out.append(("Torso", lambda a=a, b=b, r=r: roll(_along(a, b, 0.78), _along(a, b, 0.88), r + 0.045), INK, "plain"))
    return out


# ------------------------------------------------------------------ 소이: 목에 건 카메라 (상표 없음)
def camera():
    y, z = -0.2, -0.86
    side = [(0.3, y + 0.1, z), (0.35, 0.2, -0.81), (0.41, 0.6, -0.8), (0.5, 0.95, -0.72), (0.61, 1.07, -0.4), (0.67, 1.07, 0.0), (0.56, 1.07, 0.42)]
    strap = [(-q[0],) + q[1:] for q in side] + [(0.0, 1.05, 0.72)] + side[::-1]          # 목 뒤로 한 바퀴
    return [("Torso", lambda: rbox((0, y, z), (0.7, 0.44, 0.3), 0.07), "#24262C", "plain"),
            ("Torso", lambda: rbox((0, y + 0.24, z), (0.28, 0.18, 0.22), 0.05), "#24262C", "plain"),
            ("Torso", lambda: disc(0, y, 0.18, z - 0.3, z, 32), "#4A4E58", "plain"),
            ("Torso", lambda: disc(0, y, 0.115, z - 0.35, z, 28), "#1B2E57", "plain"),
            ("Torso", lambda: rbox((-0.24, y + 0.24, z), (0.13, 0.12, 0.13), 0.04), "#D8443C", "plain")] + \
           [("Torso", lambda: tube([np.array(q) for q in nw_hair.curve(strap, 72, -9)], 0.04), "#33363E", "plain")]


def braid_tie():
    c, t = nw_hair.braid_band()
    return tube([c - t * 0.075, c - t * 0.03, c + t * 0.03, c + t * 0.075], 0.15, nv=20)


# ------------------------------------------------------------------ 시장: 둥근 배, 금빛 띠, 둥근 콧수염
SASH = [(-1.0, -0.72, -0.5), (-0.55, -0.3, -0.9), (0.0, 0.2, -0.8), (0.5, 0.72, -0.62), (0.68, 1.1, -0.3), (0.68, 1.1, 0.3), (0.4, 0.62, 0.62),
        (-0.2, 0.0, 0.62), (-0.8, -0.62, 0.62), (-1.1, -0.8, 0.3), (-1.1, -0.8, -0.2), (-1.0, -0.72, -0.5)]


def _on_belly(x, y, gap=0.0):
    c, r = BELLY
    return (x, y, c[2] - r[2] * math.sqrt(1 - ((x - c[0]) / r[0]) ** 2 - ((y - c[1]) / r[1]) ** 2) - gap)


def round_stache(seed=5):
    """코 밑에서 양쪽으로 봉긋하게 부풀고 끝이 살짝 말려 올라간 콧수염 (결 있는 가닥)."""
    H = Hair(seed)
    rng = H.rng
    for sx in (-1, 1):
        ax = []
        for s in np.linspace(0, 1, 22):
            x = sx * (0.012 + 0.285 * s)
            y = -0.11 - 0.04 * math.sin(math.pi * min(1, s * 1.25)) + 0.05 * max(0, s - 0.6) / 0.4
            q = on_surface(np.array([x, y, -0.6]), 0.125)
            ax.append(np.array([x, y, q[2]]))
        for ring, n in ((0.55, 6), (1.0, 14)):
            for k in range(n):
                a = 2 * math.pi * k / n
                pts = []
                for i, c in enumerate(ax):
                    s = i / 21
                    r = (0.032 + 0.036 * math.sin(math.pi * min(1.0, s * 1.3 + 0.12)) ** 1.0) * (1 - 0.75 * max(0, s - 0.55) / 0.45) * ring
                    pts.append(c + np.array([0, math.cos(a) * r, math.sin(a) * r * 0.8]))
                H.add(pts, 0.05 * rng.uniform(0.9, 1.1), 0.03, lambda c, A=np.array(ax): (lambda q: q / max(1e-6, np.linalg.norm(q)))(c - A[np.argmin(((A - c) ** 2).sum(1))] + np.array([0, 0, -0.01])), taper=0.6)
    return H.mesh()


# ------------------------------------------------------------------ 꼬마: 노란 우비
def raincoat(col, dark):
    out = [("Torso", [(0, 0.1, 0, 2.14, 1.68, 1.24)], col), ("Torso", [(0, -1.0, 0, 2.3, 0.7, 1.42)], col), ("Torso", [(0, -1.36, 0, 2.38, 0.14, 1.5)], dark),
           ("Torso", [(0, -0.22, -0.63, 0.3, 2.0, 0.28)], dark)]
    for a in ARMS:
        out += [(a, [(0, 0.2, 0, 1.18, 1.3, 1.18)], col), (a, [(0, -0.5, 0, 1.34, 0.22, 1.34)], dark)]
    return out


# ------------------------------------------------------------------ 인물 정의
NAVY = "#28365F"
EUN_SKIN, EUN_HAIR = "#F6D2AF", ("windswept", "#1F6F73")
MUST, MUST_D = "#E0A92E", "#B98318"


def eun(**kw):
    """은찬의 바깥 옷: 겨자색 점퍼 + 신문 가방."""
    ex = [("Torso", [(0, -0.9, 0, 2.12, 0.22, 1.12)], MUST_D)] + DR.cuffs(ARMS, -0.62, 0.2, MUST_D)
    collar = lambda: DR.ring_tube(DR._neck_path(0.56, 0.57, 0.99, 1.02), lambda a, b: (0.1, 0.1))
    return P(EUN_SKIN, EUN_HAIR, 251, height=0.9, extras=ex, meshes=[("Torso", collar, MUST_D, "plain")] + news_bag(), light=0.62, kind="jacket", main=MUST,
             trim=MUST_D, tee="#F7F5EE", pants=NAVY, shoe="#F7F7F4", sole="#D3D6DB", boot_y=-0.68, **kw)


def folk(skin, hair, seed, height, main, trim, pants, shoe, extras=(), meshes=(), light=0.6, **kw):
    return P(skin, hair, seed, height=height, extras=extras, meshes=meshes, light=light, **dict(dict(kind="plain", main=main, trim=trim, cuff=trim, pants=pants, shoe=shoe, boot_y=-0.74), **kw))


NW_CAST = {
    # 은찬 14살 (주인공, 신문 배달부): 바람에 흩날린 청록 머리, 겨자색 점퍼, 남색 바지, 흰 운동화, 갈색 신문 가방
    "nw_eun": eun(),
    # 하늘색 잠옷 (가방 없음)
    "nw_eun_pj": P(EUN_SKIN, EUN_HAIR, 251, height=0.9, meshes=[("Torso", BTN(0, y), "#FFFFFF", "plain") for y in (0.2, -0.2, -0.6)], light=0.62,
                   kind="pajama", main="#8CCDF0", trim="#C4E6F8", cuff="#C4E6F8", pants="#8CCDF0", hem="#C4E6F8", ankle=-0.72, shoe=EUN_SKIN, boot_y=-0.72),
    # 먼지 얼룩이 묻은 점퍼
    "nw_eun_dust": eun(dust="#C3B8A4"),
    # 소이 14살 (학교 신문 기자): 한쪽으로 땋아 내린 살구색 머리, 흰 셔츠, 갈색 조끼, 남색 치마, 검은 카메라
    "nw_soi": P("#FADCC3", ("braid_fringe", "#F0AC86"), 252, height=0.88,
                extras=MU.open_shell("#8A5A3A") + DR.cuffs(ARMS, -0.6, 0.2, "#DDE3EC") + DR.skirt_tail(NAVY, "#3B4C80", -0.12),
                meshes=MU.flaps("#EEF1F6", z=-0.72) + camera() + [("Torso", braid_tie, "#2F7E78", "plain")], light=0.35,
                kind="vest", main="#F8F9FC", vest="#8A5A3A", skirt=NAVY, cuff="#DDE3EC", pants=NAVY, ankle=-0.16, shoe="#6B4128", sole="#3D2619", boot_y=-0.7),
    # 시장님 50대: 민머리에 회색 옆머리, 둥근 회색 콧수염, 남색 정장, 금빛 띠
    "nw_mayor": P("#EFBF98", ("bald_side", "#A9ADB5"), 253, height=1.08, extras=[("Torso", [(0, -0.93, 0, 2.1, 0.2, 1.12)], "#22305E")] + DR.cuffs(ARMS, -0.66, 0.14, "#F6F7FA"),
                  meshes=[("Torso", lambda: ball(*BELLY, 40, 26), "#2B3B70", "plain"), ("Torso", lambda: band(SASH, 0.5, 0.06, 0.07, True, True), "#C4922A", "plain"),
                          ("Torso", lambda: band(SASH, 0.32, 0.12, 0.07, True, True), "#F2C94C", "plain"), ("Head", round_stache, "#A9ADB5", "stache")] +
                         [("Torso", lambda x=x, y=y: ball(_on_belly(x, y, 0.02), (0.085, 0.085, 0.06)), "#E8BE4A", "plain") for x, y in ((0.32, -0.12), (0.32, -0.5))],
                  light=0.6, kind="mayor", main="#2B3B70", trim="#3F5494", inner="#FBFBFD", tie="#B53A46", cuff="#2B3B70", pants="#232F5A", shoe="#23242B", boot_y=-0.8),
    # 꼬마 5살: 노란 우비 느낌 외투, 밤색 바가지 머리
    "nw_kid": P("#FBDDC2", ("bowl_kid", "#8A4B2C"), 254, height=0.58, extras=raincoat("#F8D037", "#E2AC1C"),
                meshes=[("Torso", lambda: DR.hood_down(0.84, 0.76, 0.7), "#EDBE28", "plain")] + [("Torso", BTN(0, y, 0.11, -0.775), "#FFFFFF", "plain") for y in (0.45, 0.0, -0.45)],
                light=0.6, kind="plain", main="#F8D037", trim="#F8D037", cuff="#FBDDC2", pants="#5E86B8", shoe="#E8584A", boot_y=-0.45),
    # 광장 사람 6명 (남 0·2·4, 여 1·3·5)
    "nw_folk0": folk("#E8B88F", ("short_salt", "#3C414D"), 255, 1.03, "#4E9A66", "#3B7C50", "#5A5F6C", "#F2F2EE",
                     meshes=[("Torso", lambda: DR.hood_down(0.84, 0.74, 0.7), "#438A5A", "plain")]),
    "nw_folk1": folk("#F7D6BA", ("bob_inward", "#A8402F"), 256, 0.94, "#FFF6E6", "#F0E0C2", "#2E8C8C", "#7A4A30", extras=DR.skirt_tail("#2E8C8C", "#23706F", -0.35),
                     ankle=-0.4, light=0.55),
    "nw_folk2": folk("#D9A679", ("curly_tousle", "#D8A545"), 257, 0.99, "#F4EDDC", "#E0D5BC", "#6F7F4E", "#7A4A30", kind="dungaree", hem="#8F9E6C", boot_y=-0.66, ankle=-0.66,
                     meshes=[("Torso", BTN(sx * 0.5, 0.36), "#8A5A36", "plain") for sx in (-1, 1)]),
    "nw_folk3": folk("#F3CBA6", ("bun_fringe", "#2F2B36"), 258, 0.95, "#F09AB2", "#DB7C97", "#5A5470", "#EDEBE6", open=True, inner="#FFFFFF"),
    "nw_folk4": folk("#E6B48E", ("neat_part", "#E4E2DC"), 259, 1.0, "#8A6748", "#A6825E", "#5C4634", "#33261E", kind="suit", inner="#F8F5EC", tie="#3F7A5A", light=0.45),
    "nw_folk5": folk("#FBE0CA", ("bob_side", "#8E5FB0"), 260, 0.96, "#F7E07A", "#E6C750", "#6A86C8", "#F4F4F0", light=0.55),
}


# ------------------------------------------------------------------ 조립 (dr_cast 의 build 와 검사에 새 헤어를 꽂음)
_dr_fall = DR.fall_mesh


def hair_mesh(spec):
    return nw_hair.hair(spec["ng_hair"][0], spec["seed"])


def fall_mesh(spec):
    """몸통에 붙는 머리: 소이의 땋은 머리, 물결 긴 머리의 등 뒤쪽."""
    return nw_hair.braid_fall(spec["seed"]) if spec["ng_hair"][0] == "braid_fringe" else _dr_fall(spec)


DR.dr_hair, DR.hair_mesh, DR.fall_mesh = nw_hair, hair_mesh, fall_mesh


def check(names):
    nbad = 0
    for n in names:
        s = NW_CAST[n]
        for b in DR.check_gaps(s) + DR.mesh_check(n, s) + DR.side_check(s) + DR.hair_dig_check(s):
            nbad += 1
            print(n, b)
    print("check:", len(names), "cast,", nbad, "close faces")
    return nbad


if __name__ == "__main__":
    if sys.argv[1] == "--check":
        sys.exit(1 if check(sys.argv[2:] or list(NW_CAST)) else 0)
    for n in (sys.argv[2:] or list(NW_CAST)):
        DR.build(sys.argv[1], n, NW_CAST[n])
