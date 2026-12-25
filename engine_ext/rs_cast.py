# -*- coding: utf-8 -*-
"""35편 "인간은 나 하나뿐인 로봇 학교" 은찬과 나나. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 영화·애니·게임의 로봇·인물·로고를 따르지 않음 (상표·글자 없음). 표정은 새로 리빌딩한 세트만:
    python make_faces_rb.py <engine_root> rs:ec,extra
    python rs_cast.py <engine_root> [name ...]   /   python rs_cast.py --check [name ...]

rs_ec / rs_ecx (상자 로봇 머리를 쓴 / 벗은 은찬), rs_ecu (평상복), rs_nn / rs_nnx (나나), rs_nnu (평상복).
로봇 머리 도형은 box_head(), nana_head() 가 (메시, 색) 목록으로 돌려줌. 소품 창에서 그대로 불러 쓸 수 있음 (머리 좌표: 중심 0, 앞 -z, 위 +y).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lg_cast as LG  # noqa: E402
import rs_hair  # noqa: E402

PK, DR, MU, CV, GP, SV = LG.PK, LG.DR, LG.MU, LG.CV, LG.GP, LG.SV
Q, prism, tube, loft, smooth, revolve = LG.Q, LG.prism, LG.tube, LG.loft, LG.smooth, LG.revolve
ARMS, LEGS, _ss = LG.ARMS, LG.LEGS, LG._ss
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = rs_hair

COPPER, TEAL = "#D9762B", "#1F6F78"
CARD, CARD_D, CARD_L = "#D3A56F", "#AD7E4B", "#E3BC8A"
SILVER, SILVER_D, SILVER_L, TAPE = "#AEB6C4", "#858E9F", "#D3D9E3", "#C6CDD8"
ORANGE, ORANGE_D, WHITE, WHITE_D, NAVY = "#FF9A3C", "#E37C1E", "#F7F8FB", "#DADDE6", "#2F3D66"
MINT, MINT_D, MINT_L, CORAL, SCREEN = "#6FE3C4", "#3FBF9E", "#C9F7EA", "#FF7F8E", "#20263A"
PAPER, RED, YEL, BLUE = "#FBF3DF", "#EF5B4C", "#FFCB3D", "#4C9BE8"
SKIN, SKIN_N = "#F5CFAE", "#F8DCC4"


# ------------------------------------------------------------------ 도형
def rbox(c, size, r, n=5):
    """모서리가 둥근 상자."""
    h = np.array(size, float) / 2
    r = min(r, *(h * 0.98))
    L = []
    for a in h:
        q = a - r + r * np.tan(np.linspace(0, math.pi / 4, n))
        L.append(np.concatenate([-q[::-1], [-(a - r) * 0.3, (a - r) * 0.3], q]) if a - r > 1e-3 else np.concatenate([-q[::-1], q[1:]]))
    V, N, F = [], [], []
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        for s in (-1, 1):
            o, nu, nv = len(V), len(L[u]), len(L[v])
            for a in L[u]:
                for b in L[v]:
                    p = np.zeros(3)
                    p[ax], p[u], p[v] = s * h[ax], a, b
                    q = np.clip(p, -(h - r), h - r)
                    d = p - q
                    d /= np.linalg.norm(d)
                    V.append(np.array(c, float) + q + d * r)
                    N.append(d)
            for i in range(nu - 1):
                for j in range(nv - 1):
                    a, b, e, f = o + i * nv + j, o + (i + 1) * nv + j, o + (i + 1) * nv + j + 1, o + i * nv + j + 1
                    F += [[a, b, e], [a, e, f]] if s > 0 else [[a, e, b], [a, f, e]]
    return DR._finish(V, F, N)


def tilt(m, deg, c, axis="z"):
    """c 를 중심으로 살짝 기울임."""
    a = math.radians(deg)
    M = dict(z=[[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]], x=[[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])[axis]
    return DR._finish((np.array(m["verts"]) - c) @ np.array(M).T + c, m["faces"])


def blob(cx, cy, r, z0, z1, seed, wob=0.06, n=40):
    """크레파스로 그린 듯 살짝 삐뚤한 동그라미 판."""
    f = lambda t: 1 + wob * (math.sin(2 * t + seed) + 0.6 * math.sin(3 * t + 2.1 * seed))
    return prism([(cx + r * f(t) * math.cos(t), cy + r * f(t) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)], z0, z1)


def heart(cx, cy, k, z0, z1, n=44):
    P = []
    for t in np.linspace(0, 2 * math.pi, n, endpoint=False):
        P.append((cx + k * 16 * math.sin(t) ** 3 / 16, cy + k * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16))
    return prism(P[::-1], z0, z1)


# ------------------------------------------------------------------ 은찬의 상자 로봇
def box_head():
    """앞이 크게 뚫린 골판지 상자 머리: 눈썹부터 턱까지 진짜 얼굴이 보임. 숟가락 안테나, 병뚜껑 나사, 은색 테이프."""
    walls = DR.join(rbox((0.83, 0.25, 0.02), (0.08, 1.3, 1.5), 0.025), rbox((-0.83, 0.25, 0.02), (0.08, 1.3, 1.5), 0.025), rbox((0, 0.25, 0.75), (1.7, 1.29, 0.08), 0.025),
                    rbox((0, 0.68, -0.735), (1.7, 0.44, 0.08), 0.025), rbox((0.755, 0.25, -0.735), (0.19, 1.29, 0.075), 0.025), rbox((-0.755, 0.25, -0.735), (0.19, 1.29, 0.075), 0.025))
    lid = rbox((0, 0.925, 0.005), (1.8, 0.09, 1.64), 0.035)
    rim = DR.join(rbox((0, 0.455, -0.74), (1.36, 0.06, 0.15), 0.025), rbox((0.655, 0.03, -0.74), (0.06, 0.86, 0.15), 0.025), rbox((-0.655, 0.03, -0.74), (0.06, 0.86, 0.15), 0.025))
    tape = DR.join(tilt(rbox((0.52, 0.84, -0.79), (0.3, 0.34, 0.1), 0.03), 9, (0.52, 0.84, -0.79)), tilt(rbox((-0.79, 0.12, -0.8), (0.3, 0.2, 0.12), 0.03), -7, (-0.79, 0.12, -0.8)),
                   rbox((0.86, 0.84, 0.28), (0.12, 0.34, 0.32), 0.03), rbox((-0.86, 0.84, -0.2), (0.12, 0.34, 0.32), 0.03), rbox((0.05, 0.84, 0.79), (0.34, 0.36, 0.1), 0.03))
    crimp = lambda t, y: 1 + (0.05 * math.cos(16 * t) if y < 0.5 else 0.0)
    cap = [(0.0, 0.0), (0.2, 0.0), (0.205, 0.03), (0.185, 0.09), (0.16, 0.115), (0.0, 0.12)]
    out = [(walls, CARD), (lid, CARD_L), (rim, CARD_D), (tape, TAPE)]
    for s in (-1, 1):
        out += [(LG._turn(revolve(cap, 96, wob=crimp), (s, 0, 0), (s * 0.86, 0.2, 0.0)), ORANGE), (LG._turn(revolve(LG._pill(0.105, 0.08, 0.15, 0.025), 32), (s, 0, 0), (s * 0.86, 0.2, 0.0)), PAPER)]
    han = loft(smooth([(0.02, 0.93, 0.02), (0.03, 1.12, 0.02), (0.05, 1.28, 0.02), (0.08, 1.42, 0.02)], 20), [0.05 - 0.014 * math.sin(math.pi * t) for t in np.linspace(0, 1, 20)], 16)
    bowl = tilt(DR.ball((0.115, 1.58, 0.02), (0.15, 0.215, 0.06), 36, 24), -12, (0.115, 1.58, 0.02))
    dent = tilt(DR.ball((0.115, 1.59, -0.028), (0.1, 0.15, 0.04), 32, 20), -12, (0.115, 1.58, 0.02))
    base = tilt(rbox((0.02, 0.985, 0.02), (0.34, 0.07, 0.24), 0.03), 0, (0, 0, 0))
    return out + [(DR.join(han, bowl), SILVER_L), (dent, SILVER_D), (base, TAPE)]


def box_body():
    """골판지 상자 몸통 + 가슴의 크레파스 그림 (계기판, 단추 셋) + 테이프."""
    ex = [("Torso", [(0, 0.04, 0, 2.1, 2.02, 1.34)], CARD), ("Torso", [(0, -0.9, 0, 2.2, 0.16, 1.44)], CARD_D)]
    ms = []
    add = lambda f, c: ms.append(("Torso", f, c, "grass"))
    add(lambda: prism([(-0.6, 0.02), (0.02, -0.02), (0.63, 0.03), (0.6, 0.36), (0.62, 0.7), (0.0, 0.72), (-0.62, 0.68), (-0.59, 0.35)][::-1], -0.73, -0.6), PAPER)
    arc = [(0.42 * math.cos(t), 0.14 + 0.42 * math.sin(t), -0.74) for t in np.linspace(0.12, math.pi - 0.1, 30)]
    add(lambda: loft(arc, [0.045] * 30, 14), BLUE)
    add(lambda: loft([(0, 0.15, -0.75), (0.09, 0.26, -0.75), (0.2, 0.41, -0.75)], (0.05, 0.045, 0.035), 14), RED)
    add(lambda: DR.ball((0, 0.15, -0.74), (0.075, 0.075, 0.06), 24, 14), RED)
    for i, (x, c) in enumerate(((-0.46, RED), (0.0, YEL), (0.45, BLUE))):
        add(lambda x=x, i=i: blob(x, -0.38 + 0.03 * (i % 2), 0.175, -0.74, -0.6, 1.3 + 2 * i), c)
        add(lambda x=x, i=i: blob(x - 0.02, -0.36 + 0.03 * (i % 2), 0.075, -0.785, -0.7, 0.4 + i), PAPER)
    add(lambda: DR.join(tilt(rbox((0.8, 0.9, -0.64), (0.36, 0.3, 0.17), 0.03), 0, (0, 0, 0)), rbox((-0.8, -0.62, -0.64), (0.36, 0.26, 0.17), 0.03), rbox((0.1, 0.62, 0.66), (0.5, 0.22, 0.13), 0.03),
                        rbox((-0.35, -0.3, 0.66), (0.26, 0.5, 0.13), 0.03)), TAPE)
    add(lambda: DR.ring_tube(DR._neck_path(0.62, 0.52, 1.03, 1.05), lambda a, b: (0.1, 0.09)), SILVER_D)
    return ex, ms


def sneakers():
    return LG.sneakers(WHITE, ORANGE) + [(l, [(0, -0.72, -0.56, 0.6, 0.12, 0.2)], WHITE_D) for l in LEGS]


def crotch(col):
    """두 다리 사이 틈으로 뒤가 비치지 않게 속을 메우는 토막 (다리 속에 숨음)."""
    return [("Torso", [(0, -1.02, 0, 0.24, 0.26, 0.7)], col)]


GREY = dict(kind="hoodie", main=SILVER, trim=SILVER, inner=SILVER, arm=SILVER)


def ec(head=True):
    ex, ms = box_body()
    ex += DR.cuffs(ARMS, -0.62, 0.2, SILVER_D, 1.12) + DR.cuffs(ARMS, 0.12, 0.16, TAPE, 1.12) + DR.cuffs(LEGS, 0.0, 0.16, TAPE, 1.1) + sneakers() + crotch(SILVER)
    if head:
        ms = ms + [("Head", (lambda i=i: box_head()[i][0]), c, "grass") for i, (_m, c) in enumerate(box_head())]
    return Q(SKIN, ("rs_curl_hat" if head else "rs_curl", COPPER), 3521, 0.84, ex, ms, ((-0.6, SILVER), (-2, WHITE)), 0.45, sleeve=-0.62, **GREY)


def ecu():
    pocket = lambda: prism([(-0.5, -0.8), (0.5, -0.8), (0.56, -0.5), (0.36, -0.14), (-0.36, -0.14), (-0.56, -0.5)], -0.66, -0.45)
    cords = [("Torso", (lambda s=s: loft(smooth([(s * 0.2, 0.88, -0.66), (s * 0.225, 0.7, -0.565), (s * 0.235, 0.52, -0.54), (s * 0.24, 0.3, -0.54)], 20), [0.045] * 20, 14)), WHITE, "grass") for s in (-1, 1)]
    ex = [("Torso", [(0, -0.9, 0, 2.1, 0.24, 1.14)], ORANGE_D)] + DR.cuffs(ARMS, -0.58, 0.22, ORANGE_D, 1.14) + sneakers() + crotch(NAVY)
    ms = [("Torso", lambda: DR.hood_down(0.86, 0.74, 0.7), ORANGE_D, "grass"), ("Torso", pocket, "#FFB469", "grass")] + cords
    return Q(SKIN, ("rs_curl", COPPER), 3521, 0.84, ex, ms, ((-0.6, NAVY), (-2, WHITE)), 0.45, sleeve=-0.62, kind="hoodie", main=ORANGE, trim=ORANGE, inner=ORANGE, arm=ORANGE)


# ------------------------------------------------------------------ 나나의 민트 로봇
HC, HR, HN = np.array([0.0, 0.13, 0.02]), np.array([0.86, 0.79, 0.82]), 2.9   # 둥근 로봇 머리: 가운데, 반지름, 둥근 네모 정도


def _super(d):
    d = np.array(d, float)
    return HC + d * (np.abs(d / HR) ** HN).sum() ** (-1 / HN)


def shell_head(nu=88, nv=56):
    V, F = [], []
    for j in range(nv + 1):
        for i in range(nu):
            t, a = math.pi * j / nv, 2 * math.pi * i / nu
            V.append(_super((math.sin(t) * math.sin(a), math.cos(t), -math.sin(t) * math.cos(a))))
    for j in range(nv):
        for i in range(nu):
            a, b, c, d = j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i
            F += ([[a, b, c]] if j else []) + ([[a, c, d]] if j < nv - 1 else [])
    m = np.array(V)
    k = F[len(F) // 2]
    if np.dot(np.cross(m[k[1]] - m[k[0]], m[k[2]] - m[k[0]]), m[k[0]] - HC) < 0:
        F = [f[::-1] for f in F]
    return DR._finish(V, F)


def patch(cx, cy, w, h, up, n=2.0, nr=14, nt=64, sink=0.05, sc=1.0):
    """로봇 머리 앞면에 붙는 도톰한 판. (cx, cy) 가운데, w/h 반폭, up 튀어나온 높이. 가장자리는 머리 속으로 묻힘."""
    V, F = [], []
    for j in range(nr + 1):
        q = j / nr
        for i in range(nt):
            t = 2 * math.pi * i / nt
            k = (abs(math.cos(t)) ** n + abs(math.sin(t)) ** n) ** (-1 / n) * q
            x, y = cx + w * k * math.cos(t), cy + h * k * math.sin(t)
            p = _super((x, y, -0.8))
            d = p - HC
            g = np.sign(d) * np.abs(d / HR) ** (HN - 1) / HR
            e = up - (up + sink) * _ss(q, 0.86, 1.0)
            V.append(p + g / np.linalg.norm(g) * e)
    for j in range(nr):
        for i in range(nt):
            a, b, c, d = j * nt + i, j * nt + (i + 1) % nt, (j + 1) * nt + (i + 1) % nt, (j + 1) * nt + i
            F += ([[a, b, c]] if j else []) + [[a, c, d]]
    m = np.array(V)
    k = F[-1]
    if np.cross(m[k[1]] - m[k[0]], m[k[2]] - m[k[0]])[2] > 0:
        F = [f[::-1] for f in F]
    return DR._finish(V, F)


def nana_head():
    """둥근 네모 로봇 머리: 까만 화면에 민트 눈 둘, 귀 자리의 둥근 장치, 하트 안테나."""
    out = [(shell_head(), MINT), (patch(0, 0.0, 0.66, 0.42, 0.045, 3.4), SCREEN)]
    out += [(DR.join(*[patch(s * 0.27, 0.03, 0.115, 0.17, 0.085, 2.4, 10, 40) for s in (-1, 1)]), "#8CFFE0"),
            (DR.join(*[patch(s * 0.27 - 0.035, 0.1, 0.04, 0.05, 0.115, 2.0, 8, 28) for s in (-1, 1)]), WHITE),
            (DR.join(*[patch(s * 0.5, -0.2, 0.075, 0.045, 0.08, 2.0, 8, 28) for s in (-1, 1)]), CORAL)]
    for s in (-1, 1):
        c = (s * 0.8, 0.1, 0.02)
        out += [(LG._turn(revolve(LG._pill(0.27, 0.0, 0.16, 0.06), 48), (s, 0, 0), c), WHITE), (LG._turn(revolve(LG._pill(0.17, 0.08, 0.22, 0.05), 40), (s, 0, 0), c), MINT_D)]
    rod = loft([(0, 0.88, 0.02), (0, 1.02, 0.02), (0, 1.2, 0.02)], (0.055, 0.045, 0.045), 16)
    base = revolve([(0.0, 0.84), (0.2, 0.84), (0.2, 0.93), (0.16, 0.975), (0.0, 0.98)], 40, c=(0, 0, 0.02))
    return out + [(DR.join(rod, base), WHITE), (heart(0, 1.36, 0.2, -0.05, 0.09), CORAL)]


def nana_body():
    """매끈한 민트 로봇 옷: 둥근 몸통, 흰 배판과 하트 불빛, 흰 이음 고리, 흰 장갑과 장화."""
    ms = []
    add = lambda p, f, c: ms.append((p, f, c, "grass"))
    add("Torso", lambda: rbox((0, 0.02, 0), (2.12, 2.1, 1.26), 0.2, 7), MINT)
    add("Torso", lambda: rbox((0, 0.12, -0.6), (1.16, 1.02, 0.2), 0.09, 6), WHITE)
    add("Torso", lambda: heart(0, 0.24, 0.24, -0.76, -0.66), CORAL)
    add("Torso", lambda: DR.join(*[rbox((x, -0.21, -0.69), (0.24, 0.13, 0.12), 0.05) for x in (-0.3, 0.0, 0.3)]), MINT_D)
    add("Torso", lambda: rbox((0, -0.74, 0), (2.2, 0.2, 1.36), 0.09, 6), MINT_D)
    add("Torso", lambda: DR.ring_tube(DR._neck_path(0.66, 0.58, 1.03, 1.05), lambda a, b: (0.13, 0.11)), WHITE)
    for a in ARMS:
        add(a, lambda: rbox((0, 0.42, 0), (1.18, 1.26, 1.18), 0.2, 6), MINT)
        add(a, lambda: rbox((0, -0.3, 0), (1.24, 0.22, 1.24), 0.1, 6), WHITE)
        add(a, lambda: rbox((0, -0.72, 0), (1.14, 0.7, 1.14), 0.18, 6), WHITE_D)
    for l in LEGS:
        add(l, lambda: rbox((0, -0.08, 0), (1.1, 0.2, 1.12), 0.09, 6), WHITE)
        add(l, lambda: rbox((0, -0.69, -0.03), (1.14, 0.54, 1.24), 0.16, 6), WHITE)
        add(l, lambda: rbox((0, -0.94, -0.03), (1.2, 0.19, 1.32), 0.07, 5), MINT_D)
    return ms


def pin():
    """민트색 머리핀 (굵은 막대 둘)."""
    out = []
    for y, az in ((0.34, 60), (0.23, 62)):
        a = math.radians(az)
        c = np.array([math.sin(a) * 0.79, y, -math.cos(a) * 0.79])
        t = np.array([math.cos(a), 0.0, math.sin(a)])
        out.append(loft([c - t * 0.13, c + np.array([math.sin(a), 0, -math.cos(a)]) * 0.012, c + t * 0.13], (0.045, 0.05, 0.045), 16))
    return DR.join(*out)


def nn(head=True):
    ms = nana_body()
    if head:
        ms = ms + [("Head", (lambda i=i: nana_head()[i][0]), c, "grass") for i, (_m, c) in enumerate(nana_head())]
    else:
        ms = ms + [("Head", pin, MINT, "grass")]
    return Q(SKIN_N, ("rs_none" if head else "rs_flip", TEAL), 3523, 0.82, crotch(MINT), ms, ((-2, MINT),), 0.6, sleeve=-0.4, kind="hoodie", main=MINT, trim=MINT, inner=MINT, arm=MINT)


def nnu():
    """민트 카디건 + 흰 블라우스 + 남색 주름치마."""
    ex = LG.shell(MINT, 1.02) + DR.cuffs(ARMS, -0.56, 0.22, MINT_D, 1.14) + [("Torso", [(s * 0.5, 0.03, -0.6, 0.16, 2.1, 0.2)], MINT_D) for s in (-1, 1)]
    ex += GP.pleats(NAVY, "#24304F") + [(l, [(0, -0.86, -0.04, 1.1, 0.26, 1.18)], "#4A3A4A") for l in LEGS]
    ms = [("Torso", (lambda y=y: DR.ball((0.5, y, -0.7), (0.075, 0.075, 0.05), 24, 14)), WHITE, "grass") for y in (0.2, -0.22, -0.64)]
    ms += MU.flaps(WHITE, z=-0.66, x0=0.04) + [("Torso", (lambda: DR.ball((0, 0.8, -0.68), (0.1, 0.1, 0.07), 26, 16)), CORAL, "grass"), ("Head", pin, MINT, "grass")]
    return Q(SKIN_N, ("rs_flip", TEAL), 3523, 0.82, ex, ms, ((0.0, "#24304F"), (-0.46, SKIN_N), (-0.74, WHITE), (-2, "#4A3A4A")), 0.6, sleeve=-0.62, kind="hoodie", main=WHITE, trim=WHITE, inner=WHITE, arm=MINT)


RS_CAST = {"rs_ec": ec(), "rs_ecx": ec(False), "rs_nn": nn(), "rs_nnx": nn(False), "rs_ecu": ecu(), "rs_nnu": nnu()}


def check(name):
    s = RS_CAST[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


def build(eng, name):
    PK.PK_CAST = dict(PK.PK_CAST, **RS_CAST)
    PK.build(eng, name)


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(RS_CAST)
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
