# -*- coding: utf-8 -*-
"""35편 "접속을 끊을 수 없는 게임" 주인공 지한. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·애니의 인물·로고·의상을 따르지 않음 (상표·글자 없음). 몸·옷 칠하기·검사는 앞편 틀을 그대로 쓰고 헤드셋, 바이저, 운동화만 더함.
표정은 새로 리빌딩한 세트만:
    python make_faces_rb.py <engine_root> lg:jh,extra
    python lg_cast.py <engine_root> [name ...]   /   python lg_cast.py --check [name ...]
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
import lg_hair  # noqa: E402
import ng_hair  # noqa: E402

PK, DR, MU, CV, GP = SV.PK, SV.DR, SV.MU, SV.CV, SV.GP
Q, prism, tube, loft, smooth, revolve = SV.Q, SV.prism, SV.tube, SV.loft, SV.smooth, SV.revolve
ARMS, LEGS, _ss = SV.ARMS, SV.LEGS, SV._ss
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = lg_hair

LAV, LAV_D, LIME, LIME_D = "#B9A2E8", "#9C84D2", "#B6FF3C", "#86CC22"
BLACK, BLACK_L, WHITE, WHITE_D = "#23252F", "#353846", "#F7F8FB", "#DADDE6"
JEAN, CREAM, CREAM_D, SKY, SKY_D, GRAY = "#5D6F8C", "#F6EBD3", "#E6D6B4", "#8CC7E8", "#6BA9CF", "#858B99"
SKIN = "#F5CFAE"
# 머리색: 겉머리 뿌리, 겉머리 끝, 안쪽 층 뿌리, 안쪽 층 끝
DYE = {"lg_jh": (LAV, "#C7B3F0", "#A4EC34", LIME), "lg_jr": ("#A796CB", "#B4A5D4", "#9CC65C", "#B2D873")}
DYE["lg_jh_hs"] = DYE["lg_jo"] = DYE["lg_jh"]


# ------------------------------------------------------------------ 헤드셋, 바이저
def _turn(m, z_to, c, k=1.0):
    """y 축으로 돌려 만든 부품을 z_to 방향으로 눕혀 c 에 놓음."""
    y = np.array(z_to, float) / np.linalg.norm(z_to)
    x = np.cross(y, [0, 0, 1.0] if abs(y[2]) < 0.9 else [0, 1.0, 0])
    x /= np.linalg.norm(x)
    M = np.stack([x, y, np.cross(x, y)], 1)
    return DR._finish((np.array(m["verts"]) * k) @ M.T + np.array(c), m["faces"])


def _pill(r, h0, h1, e, inner=0.0):
    """모서리가 둥근 납작한 원통의 단면."""
    q = np.linspace(0, math.pi / 2, 7)
    return [(0.0, h0)] + [(r - e + e * math.sin(a), h0 + e - e * math.cos(a)) for a in q] + [(r - e + e * math.cos(a), h1 - e + e * math.sin(a)) for a in q] + [(0.0, h1)]


def cup(c, d, k=1.0):
    """귀덮개: 짙은 쿠션 + 흰 몸통 + 라임 고리와 단추. d = 바깥 방향."""
    pad, body, ring, cap = (lambda: revolve(_pill(0.265, 0.0, 0.17, 0.06), 44)), (lambda: revolve(_pill(0.29, 0.11, 0.3, 0.075), 48)), (lambda: revolve(_pill(0.2, 0.2, 0.345, 0.035), 44)), (lambda: revolve(_pill(0.12, 0.25, 0.39, 0.04), 36))
    return [((lambda f=f: _turn(f(), d, c, k)), col) for f, col in ((pad, BLACK_L), (body, WHITE), (ring, LIME), (cap, WHITE_D))]


def neck_set():
    """목에 걸친 통통한 헤드셋: 띠는 모자 위로 목 뒤를 돌고, 귀덮개는 가슴 위쪽에 놓임."""
    P = [(0.56, 0.62, -0.74), (0.72, 0.9, -0.66), (0.86, 1.09, -0.34), (0.9, 1.13, 0.1), (0.8, 1.17, 0.56), (0.46, 1.2, 0.92), (0, 1.21, 1.03)]
    P = P + [(-x, y, z) for x, y, z in P[-2::-1]]
    out = [("Torso", lambda: loft(smooth(P, 80), [0.09] * 80, 18), WHITE, "grass"), ("Torso", lambda: loft(smooth(P[3:-3], 50), [0.118] * 50, 18), BLACK_L, "grass")]
    for s in (-1, 1):
        out += [("Torso", f, col, "grass") for f, col in cup((s * 0.54, 0.45, -0.58), (s * 0.1, 0.05, -1.0), 1.12)]
    return out


def head_set():
    """머리에 쓴 헤드셋 + 이마 위로 올린 라임 바이저 (눈과 표정이 보임)."""
    T = [CV.on_surface(np.array([math.sin(a), math.cos(a), 0.02]), 0.2) for a in np.linspace(-R95, R95, 60)]
    out = [("Head", lambda: loft(T, [0.075] * 60, 18), WHITE, "grass"), ("Head", lambda: loft(T[14:46], [0.1] * 32, 18), BLACK_L, "grass")]
    for s in (-1, 1):
        out += [("Head", f, col, "grass") for f, col in cup((s * 0.62, -0.07, 0.02), (s, 0, 0), 0.95)]
    return out + [("Head", lambda: _visor(86, 0.165, 0.055, 0.2), WHITE, "grass"), ("Head", lambda: _visor(52, 0.118, 0.06, 0.235), LIME, "grass")]


R95 = math.radians(95)


def _visor(az, h, th, off, nu=90, nk=36):
    """이마 위에 얹힌 둥근 띠. 양 끝은 귀덮개로 내려가며 가늘어짐."""
    V, F = [], []
    for i in range(nu):
        a = math.radians(az) * (2 * i / (nu - 1) - 1)
        q = abs(a) / math.radians(86)
        yc = 0.53 - 0.42 * _ss(q, 0.62, 1.0)
        e = (1 - 0.66 * _ss(q, 0.6, 0.85)) * max(0.02, 1 - (abs(a) / math.radians(az)) ** 14) ** 0.5
        c = CV.on_surface(np.array([math.sin(a), yc / 0.8, -math.cos(a)]), off)
        n = ng_hair.grad(c)
        side = np.array([math.cos(a), 0, math.sin(a)])
        up = np.cross(side, n)
        up = up / np.linalg.norm(up)
        up = up if up[1] > 0 or up[2] > 0.3 else -up
        for k in range(nk):
            b = 2 * math.pi * k / nk
            f = lambda v: math.copysign(abs(v) ** 0.55, v)
            V.append(c + n * th * min(1.0, 0.4 + e) * f(math.cos(b)) + up * h * e * f(math.sin(b)))
    for i in range(nu - 1):
        for k in range(nk):
            p, q2, r, s = i * nk + k, (i + 1) * nk + k, (i + 1) * nk + (k + 1) % nk, i * nk + (k + 1) % nk
            F += [[p, q2, r], [p, r, s]]
    for o, fl in ((0, False), ((nu - 1) * nk, True)):
        V.append(np.mean(V[o:o + nk], axis=0))
        F += [[o + k, o + (k + 1) % nk, len(V) - 1][::-1 if fl else 1] for k in range(nk)]
    W = np.array(V)
    m = F[(nu // 2) * nk * 2 + 1]                                  # 앞 가운데 바깥 면 (k = 0) 기준으로 방향 맞춤
    if np.dot(np.cross(W[m[1]] - W[m[0]], W[m[2]] - W[m[0]]), ng_hair.grad(W[m[0]])) < 0:
        F = [f[::-1] for f in F]
    return DR._finish(V, F)


# ------------------------------------------------------------------ 옷
def sneakers(sole=LIME, up=WHITE):
    """통통한 운동화: 몸통 + 두꺼운 밑창."""
    out = [(l, [(0, -0.76, -0.03, 1.1, 0.34, 1.16)], up) for l in LEGS] + [(l, [(0, -0.92, -0.04, 1.18, 0.2, 1.28)], sole) for l in LEGS]
    return out


def shell(col, back=0.97):
    """앞을 연 윗옷 (어깨까지 덮음): 좌우 앞판 + 등판. back: 등판 윗선."""
    return [("Torso", [(s * 0.77, -0.01, 0, 0.6, 2.1, 1.22)], col) for s in (-1, 1)] + [("Torso", [(0, back - 1.055, 0.33, 1.94, 2.11, 0.66)], col)]


def jacket():
    """앞을 연 검은 반팔 후드 재킷: 앞섶과 아랫단, 소매 끝에 굵은 라임 줄."""
    ex = shell(BLACK) + MU.sleeves(BLACK, LIME, 0.12, 1.16, 0.22)
    ex += [("Torso", [(s * 0.5, 0.03, -0.6, 0.18, 2.1, 0.22)], LIME) for s in (-1, 1)]
    ex += [("Torso", [(s * 0.78, -0.62, -0.03, 0.66, 0.24, 1.3)], LIME) for s in (-1, 1)] + [("Torso", [(0, -0.62, 0.35, 2.1, 0.2, 0.72)], LIME)]
    return ex, [("Torso", lambda: DR.hood_down(0.86, 0.74, 0.7), BLACK_L, "grass")]


TEE = dict(kind="hoodie", main=WHITE, trim=WHITE, inner=WHITE)
SHOES = (-0.6, -2)


def jh(style="lg_leaf", gear=None):
    ex, ms = jacket()
    return Q(SKIN, (style, LAV), 3511, 0.88, ex + sneakers(), ms + (gear or neck_set)(), ((-0.6, JEAN), (-2, WHITE)), 0.45, sleeve=0.12, arm=BLACK, **TEE)


def jr():
    """병실의 지한: 크림색 옷 + 하늘색 카디건 + 폭신한 실내화."""
    ex = shell(SKY, 1.02) + DR.cuffs(ARMS, -0.56, 0.24, SKY_D, 1.14) + [("Torso", [(s * 0.5, 0.03, -0.6, 0.16, 2.1, 0.2)], SKY_D) for s in (-1, 1)]
    ex += [(l, [(0, -0.84, -0.04, 1.12, 0.34, 1.2)], SKY) for l in LEGS]
    ms = [("Torso", (lambda y=y: DR.ball((0.5, y, -0.7), (0.075, 0.075, 0.05), 24, 14)), WHITE, "grass") for y in (0.25, -0.2, -0.65)]
    ms += [("Torso", SV.neck_ring, SKY_D, "grass")]
    return Q(SKIN, ("lg_leaf_long", "#A796CB"), 3513, 0.98, ex, ms, ((-0.7, CREAM), (-2, SKIN)), 0.45, sleeve=-0.66, kind="hoodie", main=CREAM, trim=CREAM_D, inner=SKIN, arm=SKY)


def jo():
    """집에 온 지한: 라임색 후드티 + 회색 바지."""
    pocket = lambda: prism([(-0.5, -0.8), (0.5, -0.8), (0.56, -0.5), (0.36, -0.14), (-0.36, -0.14), (-0.56, -0.5)], -0.66, -0.45)
    cords = [("Torso", (lambda s=s: loft(smooth([(s * 0.2, 0.88, -0.66), (s * 0.225, 0.7, -0.565), (s * 0.235, 0.52, -0.54), (s * 0.24, 0.3, -0.54)], 20), [0.045] * 20, 14)), WHITE, "grass") for s in (-1, 1)]
    ex = [("Torso", [(0, -0.9, 0, 2.1, 0.24, 1.14)], LIME_D)] + DR.cuffs(ARMS, -0.58, 0.22, LIME_D, 1.14) + sneakers(LAV_D)
    ms = [("Torso", lambda: DR.hood_down(0.86, 0.74, 0.7), LIME_D, "grass"), ("Torso", pocket, "#9BE033", "grass")] + cords
    return Q(SKIN, ("lg_leaf", LAV), 3511, 0.98, ex, ms, ((-0.6, GRAY), (-2, WHITE)), 0.45, sleeve=-0.62, kind="hoodie", main="#B0F43E", trim="#B0F43E", inner="#B0F43E", arm="#B0F43E")


LG_CAST = {"lg_jh": jh(), "lg_jh_hs": jh("lg_leaf_hs", head_set), "lg_jr": jr(), "lg_jo": jo()}


def check(name):
    s = LG_CAST[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


def dye(eng, name):
    """머릿결 그림을 두 칸으로 붙임: 왼쪽 겉머리 색, 오른쪽 안쪽 층 색. 뿌리에서 끝으로 살짝 밝아짐."""
    out = os.path.join(eng, "assets", "avatars_classic", name)
    f = os.path.join(out, "hair.png")
    ng_hair.strand_texture(f, seed=LG_CAST[name]["seed"], contrast=0.42)
    im = np.asarray(Image.open(f).convert("L"), dtype=np.float32) / 255.0
    im = 1 - (1 - im) * 0.62                                     # 밝은 머리색이 탁하지 않게
    v = np.linspace(0, 1, im.shape[0])[:, None, None]
    a, b, c, d = [PK.hexc(x) for x in DYE[name]]
    k = np.array([_ss(t, 0.5, 0.68) for t in v[:, 0, 0]])[:, None, None]   # 안쪽 층도 뿌리 쪽은 겉머리 색 (가르마 사이로 라임이 비치지 않게)
    outer, inner = a * (1 - v) + b * v, c * (1 - v) + d * v
    halves = [im[:, :, None] * x for x in (outer, outer * (1 - k) + inner * k)]
    Image.fromarray(np.clip(np.concatenate(halves, 1), 0, 255).astype(np.uint8)).save(f)
    f = os.path.join(out, "avatar.json")
    av = json.load(open(f))
    next(x for x in av["accessories"] if x["id"] == name + "_ghair")["tint"] = [1.0, 1.0, 1.0]
    json.dump(av, open(f, "w"))


def build(eng, name):
    PK.PK_CAST = dict(PK.PK_CAST, **LG_CAST)
    PK.build(eng, name)
    dye(eng, name)


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(LG_CAST)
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
