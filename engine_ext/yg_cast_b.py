# -*- coding: utf-8 -*-
"""29편 "으르렁산의 전설의 열매" 인물 둘째 묶음: 황금 냄비단 단장 벨로와 단원 2명, 마을 할머니, 맛 사냥꾼 한 명.
완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK). 실제 만화·게임·애니·영화의 인물·로고·의상을 따르지 않음.

pk_cast(28편)의 몸·옷 칠하기·모자 틀·검사를 그대로 쓰고, 뒤집어쓴 냄비 투구, 망토, 둥근 배, 말린 콧수염만 더함.
표정은 새로 리빌딩한 세트만 (make_faces_rb.py):
    python make_faces_rb.py <engine_root> yg:bello,extra
    python yg_cast_b.py <engine_root> [name ...]
    python yg_cast_b.py --check [name ...]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pk_cast as PK  # noqa: E402

GP, DR, MU, CV = PK.GP, PK.DR, PK.MU, PK.CV
Q, BTN, loft, smooth, tube, shade_hex = PK.Q, PK.BTN, PK.loft, PK.smooth, PK.tube, PK.shade_hex
ARMS, LEGS, _ss = PK.ARMS, PK.LEGS, PK._ss

GOLD, GOLD_HI, GOLD_DK = "#F4B92F", "#FFE07A", "#CC8A1E"
PURPLE, PURPLE_D, WHITE, WHITE_D = "#7A4BA8", "#57337C", "#FBFAF4", "#DDD9CF"


# ------------------------------------------------------------------ 메시 부품
def _revolve(prof, nu=72, tilt=0.0, c=(0, 0, 0)):
    """(반지름, 높이) 닫힌 단면을 돌린 회전체 (바깥에서 안쪽으로 돈 단면). tilt: 뒤로 젖힘(도)."""
    V, F, m = [], [], len(prof)
    a = math.radians(tilt)
    for i in range(nu):
        t = 2 * math.pi * i / nu
        for r, y in prof:
            x, z = max(r, 0.002) * math.sin(t), -max(r, 0.002) * math.cos(t)
            V.append((c[0] + x, c[1] + y * math.cos(a) - z * math.sin(a), c[2] + y * math.sin(a) + z * math.cos(a)))
    for i in range(nu):
        for j in range(m - 1):
            p, q = i * m, ((i + 1) % nu) * m
            F += [[p + j, q + j, q + j + 1], [p + j, q + j + 1, p + j + 1]]
    W = np.array(V)
    vol = sum(np.dot(W[f[0]], np.cross(W[f[1]], W[f[2]])) for f in F)                 # 바깥을 보게
    if vol < 0:
        F = [f[::-1] for f in F]
    return DR._finish(V, F)


POT_Y, POT_TILT = 0.335, 9.0
POT_RIM = (0.44, 0.335, 0.24)                                      # 냄비 테두리 높이 (앞, 옆, 뒤)


def pot(off, h=0.6, knob=False):
    """뒤집어쓴 금빛 냄비: 도톰한 테, 둥근 모서리, 양옆 손잡이. 앞이 살짝 들림 (눈썹이 다 보임)."""
    ri = 0.6 + off + 0.015
    ro = ri + 0.065
    e = 0.17
    arc = [(ro - e + e * math.cos(q), h - e + e * math.sin(q)) for q in np.linspace(0, math.pi / 2, 9)]
    prof = [(ri, 0.02), (ri + 0.02, 0.0), (ro + 0.05, 0.0), (ro + 0.085, 0.03), (ro + 0.085, 0.07), (ro + 0.05, 0.1), (ro + 0.005, 0.115), (ro, 0.16)] + arc + \
           [(0.3, h + 0.012), (0.0, h + 0.016), (0.0, h - 0.06), (ri - 0.12, h - 0.07), (ri, h - 0.2), (ri, 0.02)]
    c = (0, POT_Y, 0)
    out = [(_revolve(prof, 88, POT_TILT, c), GOLD)]
    y = h * 0.5
    band = [(ro - 0.03, y - 0.055), (ro + 0.03, y - 0.055), (ro + 0.05, y - 0.03), (ro + 0.05, y + 0.03), (ro + 0.03, y + 0.055), (ro - 0.03, y + 0.055), (ro - 0.03, y - 0.055)]
    out.append((_revolve(band, 88, POT_TILT, c), GOLD_HI))
    a = math.radians(POT_TILT)
    H = []
    for s in (-1, 1):
        P = smooth([(s * (ro - 0.03), 0.27, -0.21), (s * (ro + 0.17), 0.28, -0.2), (s * (ro + 0.25), 0.285, 0.0), (s * (ro + 0.17), 0.28, 0.2), (s * (ro - 0.03), 0.27, 0.21)], 26)
        H.append(loft([(x, POT_Y + yy * math.cos(a) - z * math.sin(a), yy * math.sin(a) + z * math.cos(a)) for x, yy, z in P], [0.06] * len(P), 16))
    out.append((DR.join(*H), GOLD_DK))
    if knob:                                                         # 단장 냄비 위의 별 모양 대신 둥근 꼭지 (직접 만든 장식)
        K = [(0.0, h - 0.02), (0.1, h - 0.02), (0.075, h + 0.05), (0.13, h + 0.12), (0.135, h + 0.18), (0.09, h + 0.24), (0.0, h + 0.26), (0.0, h - 0.02)]
        out.append((_revolve(K, 40, POT_TILT, c), PURPLE))
    return out


PK.HAT_FN["pot"] = (POT_RIM, pot)


def curl_stache():
    """양 끝이 말려 올라간 가는 콧수염."""
    out = []
    for s in (-1, 1):
        A = smooth([(a, b, 0.0) for a, b in ((0.02, -0.105), (0.12, -0.13), (0.24, -0.145), (0.36, -0.105), (0.43, -0.02), (0.41, 0.055), (0.345, 0.062))], 30)
        P = [(s * x, y, -math.sqrt(max(0.0, 0.645 ** 2 - x * x)) - 0.03 * (x / 0.43) ** 2) for x, y in [(q[0], q[1]) for q in A]]
        n = len(P)
        out.append(loft(P, [0.047 * (1 - 0.72 * (i / (n - 1)) ** 1.3) * min(1.0, 0.62 + i / 8.0) for i in range(n)], 16))
    return DR.join(*out)


def goatee():
    """턱 끝의 작은 물방울 수염."""
    return loft([(0, -0.42, -0.6), (0, -0.47, -0.63), (0, -0.54, -0.64), (0, -0.62, -0.62), (0, -0.68, -0.6)], (0.03, 0.075, 0.07, 0.04, 0.01), 18)


def tummy(r=(0.925, 0.77, 0.47), c=(0, -0.17, -0.34)):
    """둥글게 나온 배."""
    return DR.ball(c, r, 44, 30)


def cape_mesh(L=3.1, flare=0.62):
    """어깨에서 내려오는 도톰한 망토 (몸통에 붙음). 팔이 지나가는 높이까지는 몸 폭 안쪽이라 팔과 닿지 않음."""
    nu, nv, th = 48, 34, 0.09
    V, F = [], []
    for sd in (0, 1):
        for j in range(nv + 1):
            t = j / nv
            y = 0.97 - L * t
            w = 0.9 + 0.07 * _ss(t, 0.0, 0.2) + 0.32 * _ss(-y, 1.0, 2.2)
            for i in range(nu + 1):
                u = 2 * i / nu - 1
                amp = 0.075 * _ss(t, 0.12, 0.9)
                z = 0.63 + flare * t ** 1.5 + amp * (1 + math.cos(3 * math.pi * u + 0.6)) - 0.05 * u * u * (1 - t)
                V.append((w * u, y, z + (th if sd == 0 else 0)))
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
    k = np.cross(np.subtract(V[f[1]], V[f[0]]), np.subtract(V[f[2]], V[f[0]]))
    if k[2] < 0:
        F = [g[::-1] for g in F]
    return DR._finish(V, F)


def cape_neck():
    """망토 깃: 목을 두르는 도톰한 고리."""
    return DR.ring_tube(DR._neck_path(0.72, 0.6, 0.98, 1.1), lambda a, b: (0.13, 0.13 + 0.05 * (0.5 - 0.5 * math.cos(a))))


def clasp():
    return DR.ball((0, 0.93, -0.72), (0.15, 0.15, 0.09), 28, 18)


def pack_roll():
    """배낭 위에 얹은 둘둘 만 담요."""
    return loft([(x, 1.0, 0.92) for x in (-0.86, -0.82, -0.4, 0.4, 0.82, 0.86)], (0.2, 0.27, 0.28, 0.28, 0.27, 0.2), 28)


# ------------------------------------------------------------------ 인물 정의
def bello(L=3.1, flare=0.62, legs=((-0.42, "#4A3A5E"), (-0.9, "#5B3424"), (-2, "#2E1C15"))):
    ex = DR.cuffs(ARMS, -0.52, 0.26, PURPLE, 1.18) + [("Torso", [(0, -0.9, 0, 2.12, 0.18, 1.12)], PURPLE_D)]
    me = [("Torso", tummy, WHITE, "grass"), ("Torso", lambda: cape_mesh(L, flare), PURPLE, "grass"), ("Torso", cape_neck, PURPLE_D, "grass"), ("Torso", clasp, GOLD, "grass"),
          ("Head", curl_stache, "#6B3A22", "grass"), ("Head", goatee, "#6B3A22", "grass")] + \
         [("Torso", (lambda s=s, y=y, z=z: DR.ball((s * 0.3, y, z), (0.085, 0.085, 0.05), 22, 14)), GOLD, "grass") for s in (-1, 1) for y, z in ((0.14, -0.755), (-0.2, -0.785), (-0.54, -0.735))]
    s = Q("#F0BF98", ("slick_back", "#6B3A22"), 311, 1.10, ex, me, legs, 0.4, kind="hoodie", main=WHITE, trim=WHITE, inner=WHITE, belt=PURPLE_D, arm=WHITE, sleeve=-0.6)
    return dict(s, pkhat=("pot", 0.86, True))


def potter(skin, hair, seed, height, pants, round_=False, sleeve=0.05, meshes=()):
    me = []
    if round_:
        me.append(("Torso", lambda: tummy((0.925, 0.77, 0.38), (0, -0.17, -0.33)), PURPLE, "grass"))
    s = Q(skin, hair, seed, height, DR.cuffs(ARMS, sleeve, 0.2, WHITE_D, 1.16), me + list(meshes), ((-0.5, pants), (-0.9, "#5B3424"), (-2, "#2E1C15")), 0.4,
          kind="vest", main=PURPLE, inner=WHITE, belt="#4A3226", arm=WHITE, sleeve=sleeve)
    return dict(s, pkhat=("pot", 0.7))


def shawl():
    """어깨에 두른 도톰한 숄."""
    return DR.ring_tube(lambda a: np.array([1.0 * math.sin(a), 1.03 - 0.24 * max(0.0, math.cos(a)) ** 2, -0.62 * math.cos(a)]) * np.array([0.82, 1, 1.0]), lambda a, b: (0.11, 0.2))


YG_CAST_B = {
    # 황금 냄비단 단장 벨로: 배가 나온 큰 체형, 금빛 냄비 투구, 말린 콧수염, 보라 망토, 흰 요리사 윗도리
    "yg_bello": bello(),
    "yg_bello_sit": bello(L=1.75, flare=0.12),                          # 의자에 앉을 때: 망토가 짧아 의자를 뚫지 않음
    # 단원: 땅딸막하고 덥수룩한 수염 / 키 크고 마른 단발
    "yg_pot0": potter("#D9A074", ("wire_beard", "#A8532B"), 312, 0.92, "#5A5E48", True),
    "yg_pot1": potter("#F6D3B3", ("bob_inward", "#E8C06A"), 313, 1.06, "#46586E", sleeve=-0.4),
    # 마을 할머니: 연보라 섞인 은빛 쪽머리, 이끼색 윗옷, 자두색 치마, 겨자색 숄, 둥근 안경
    "yg_vil0": Q("#F1CBA8", ("soft_bun", "#C9C3DA"), 318, 0.86, DR.cuffs(ARMS, -0.5, 0.2, "#6E8450", 1.14) + DR.skirt_tail("#8C4F68", "#6E3A50", -0.5),
                 [("Torso", shawl, "#E2A83C", "grass"), ("Head", MU.glasses, "#5A4636", "plain")], ((-0.62, "#8C4F68"), (-0.9, "#5B3424"), (-2, "#2E1C15")), 0.2,
                 kind="vest", main="#8AA362", inner="#F6EBD6", belt="#8C4F68", arm="#8AA362"),
    # 맛 사냥꾼: 벽돌빛 단발, 청록 조끼, 황갈색 챙 모자, 담요를 얹은 배낭
    "yg_vil2": dict(Q("#C98F64", ("bob_side", "#8E3B2E"), 315, 0.98, DR.cuffs(ARMS, -0.05, 0.2, "#D9C79E", 1.16) + [("Torso", CV.backpack(), "#A8673A"), ("Torso", CV.backpack_pocket(), "#7F4A28"), ("Torso", CV.pack_straps(), "#7F4A28")],
                      [("Torso", pack_roll, "#D9603F", "grass")], ((-0.5, "#6B5A44"), (-0.9, "#4A3226"), (-2, "#2A1D17")), 0.5,
                      kind="vest", main="#2F8078", inner="#F3E4C2", belt="#4A3226", arm="#F3E4C2", sleeve=-0.05), pkhat=("wide", "#C79A5C", "#2F6E4E")),
}
PK.PK_CAST.update(YG_CAST_B)


def build(eng, name):
    PK.build(eng, name)


def check(name):
    s = YG_CAST_B[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(YG_CAST_B)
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
