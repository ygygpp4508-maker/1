# -*- coding: utf-8 -*-
"""22편 "모두가 비웃은 내 스킬은 청소, 그런데 보스가 얼룩이었다" 인물. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·애니·웹툰(로블록스 공식 에셋, 기존 헌터물 포함)의 인물·로고·의상을 따르지 않음.

몸은 블록 몸 + 옷 칠하기(cl_color), 머리는 cl_hair(새 스타일 comma_hair·swept_long·side_pony_front·perm_round, 그 밖엔 예전 스타일),
장갑 목·코트 자락·앞치마는 상자 부품(몸에서 0.06+, 부품끼리 같은 방향 면 0.04+), 번개·잎 배지와 머릿수건은 메시,
표정은 make_faces_cl.py (14~20편과 같은 원래 만화 표정).

    python cl_cast.py <engine_root> [name ...]
    python cl_cast.py --check [name ...]

주인공 우진: comma_hair 민트 (화면에서 #6FC7B5 근처) (10~21편 주인공 헤어·색과 다름).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gr_cast as GR  # noqa: E402
import game_cast as GM  # noqa: E402
import ng_hair  # noqa: E402
import cl_hair  # noqa: E402

MC = GR.MC
hexc, shade = GR.hexc, GR.shade
check_gaps = GR.check_gaps
ARMS, LEGS = ("Left Arm", "Right Arm"), ("Left Leg", "Right Leg")


# ------------------------------------------------------------------ 옷 칠하기 (모든 무늬 폭 0.1 이상, 가는 선·격자 없음)
def cl_color(part, p, n, spec):
    g = spec.get("cl")
    if not g:
        return None
    x, y, z = p
    front, back = n[2] < -0.5, n[2] > 0.5
    skin = hexc(spec["skin"])
    kind = g["kind"]
    C = {k: hexc(v) for k, v in g.items() if isinstance(v, str) and v.startswith("#")}
    M = C["main"]
    if part == "Torso":
        c = M.copy()
        if kind == "overall":                                   # 우진: 민소매 작업 점프슈트 + 흰 반소매 안옷
            top = n[1] > 0.5
            if y > 0.2 and abs(x) > 0.74:
                return C["inner"]
            if (front or back) and y > 0.2 and (abs(x) > 0.74 or (y > 0.62 and abs(x) < 0.36)):
                return C["inner"]
            if abs(n[0]) > 0.5 and y > 0.2:
                return C["inner"]
            if top:
                return M if 0.36 < abs(x) < 0.74 else C["inner"]
            if front and abs(x) < 0.07 and y > -0.5:
                c = C["dark"]                                   # 굵은 앞 지퍼 띠
            if front and 0.22 < x < 0.62 and -0.12 < y < 0.36:
                c = C["dark"] if y > 0.22 else shade(M, 0.9)    # 가슴 주머니 (덮개)
            if -0.66 < y < -0.48:
                c = C["dark"]                                   # 허리 띠
            return c
        if kind == "vest":                                      # 봉순 할머니: 점프슈트 + 앞 열린 단색 조끼
            V = C["vest"]
            if front and abs(x) < 0.34:
                if y > 0.66 and abs(x) < 0.12 + (y - 0.66) * 0.6:
                    return C["inner"]
                return C["dark"] if abs(x) < 0.07 else M
            if y < -0.8:
                return M
            if front and abs(x) < 0.46:
                return shade(V, 0.76)                           # 조끼 앞단
            if front and 0.56 < abs(x) < 0.9 and -0.56 < y < -0.2:
                return shade(V, 0.84 if y < -0.32 else 0.72)    # 조끼 주머니
            return shade(V, 0.76) if y < -0.68 else V
        if kind == "coat":                                      # 도진: 검정 롱코트 + 금색 깃
            if front and y > 0.5 and abs(x) < 0.1 + (y - 0.5) * 0.5:
                return C["inner"]
            if front and y > 0.4 and abs(x) < 0.24 + (y - 0.5) * 0.5:
                return C["trim"]
            if -0.66 < y < -0.46:
                return C["trim"] if front and abs(x) < 0.2 else C["belt"]
            return c
        if kind == "shirt":                                     # 도진 청소 수습: 흰 셔츠
            if front and y > 0.6 and abs(x) < 0.08 + (y - 0.6) * 0.5:
                return skin
            return shade(M, 0.86) if y > 0.86 else (C["pants"] if y < -0.86 else M)
        if kind == "healer":                                    # 서아: 흰 로브 + 연두 깃·앞단·허리띠
            if front and y > 0.56 and abs(x) < 0.04 + (y - 0.56) * 0.55:
                return skin
            if front and y > 0.3 and abs(x) < 0.2 + (y - 0.56) * 0.55:
                return C["trim"]
            if front and abs(x) < 0.09:
                return C["trim"]
            if -0.62 < y < -0.4:
                return C["sash"]
            return c
        if kind == "armor":                                     # 헌터: 단색 전투복 (가슴판은 상자)
            if y > 0.86:
                return C["trim"]
            if -0.72 < y < -0.5:
                return C["trim"] if front and abs(x) < 0.18 else C["belt"]
            return shade(M, 0.86) if y < -0.72 else M
        if kind == "robe":                                      # 헌터: 단색 로브
            if front and y > 0.5 and abs(x) < 0.06 + (y - 0.5) * 0.5:
                return C["inner"]
            if front and y > 0.24 and abs(x) < 0.2 + (y - 0.5) * 0.5:
                return C["trim"]
            if -0.6 < y < -0.38:
                return C["belt"]
            return c
        if kind == "casual":                                    # 시민: 평상복
            if g.get("open") and front and abs(x) < 0.3:
                return C["inner"] if abs(x) < 0.2 else shade(M, 0.8)
            if not g.get("open") and front and y > 0.8 and abs(x) < 0.3:
                return skin if g.get("scoop") else shade(M, 0.82)
            if g.get("band") and -0.1 < y < 0.24:
                return C["band"]
            return shade(M, 0.84) if y < -0.84 else c
        return None
    if part in ARMS:
        gl = C.get("glove")
        if gl is not None and y < g.get("glove_y", -0.4):
            return gl
        if kind == "overall":
            return C["inner"] if y > 0.3 else skin
        if kind == "shirt":
            return M if y > 0.1 else skin
        if y < -0.72:
            return skin
        if kind == "casual" and g.get("short"):
            return M if y > 0.25 else skin
        if kind == "casual" and y < -0.58:
            return shade(M, 0.84)
        return M
    if part in LEGS:
        S = C["shoe"]
        by = g.get("boot_y", -0.5)
        if y < by:
            return S if n[1] > -0.5 else shade(S, 0.6)
        if g.get("shorts"):
            return C["pants"] if y > 0.2 else skin
        return C["pants"]
    return None


_prev = MC.kingdom_color


def _color(part, p, n, spec):
    c = cl_color(part, p, n, spec)
    if c is not None:
        return c
    return _prev(part, p, n, spec)


MC.kingdom_color = _color


# ------------------------------------------------------------------ 상자 부품 (몸통 x ±1 y ±1 z ±0.5 / 팔·다리 x ±0.5 z ±0.5, 앞 -z)
def glove_cuffs(col, y=-0.36):
    """고무장갑 목: 팔 둘레에서 0.08 밖, 도톰한 테."""
    return [(a, [(0, y, 0, 1.16, 0.2, 1.16)], col) for a in ARMS]


def boot_cuffs(col, y=-0.44):
    return [(l, [(0, y, 0, 1.16, 0.16, 1.16)], col) for l in LEGS]


def towel(col):
    """허리에 걸친 접은 흰 수건 (왼 앞 허리): 긴 자락 + 접힌 짧은 자락."""
    return [("Torso", [(-0.55, -0.74, -0.61, 0.56, 0.62, 0.08)], col),
            ("Torso", [(-0.55, -0.62, -0.68, 0.48, 0.32, 0.1)], "#DCE6EE")]


def coat_tails(col, trim, y0=-0.62, y1=0.96):
    """롱코트 자락 (다리에 붙어 걸음을 따라 움직임): 앞 가운데가 트임. 앞단·아랫단 금색 띠."""
    out = []
    for l, sx in zip(LEGS, (-1, 1)):
        xi, xo = -sx * 0.44, sx * 0.58                          # 안쪽 끝, 바깥 끝
        cx, w = (xi + xo) / 2, abs(xo - xi)
        h, cy = y1 - y0, (y0 + y1) / 2
        out.append((l, [(cx, cy, 0, w, h, 1.16)], col))
        out.append((l, [(xi + sx * 0.13, cy - 0.02, -0.6, 0.14, h - 0.1, 0.16)], trim))
        out.append((l, [((xi + sx * 0.02 + sx * 0.63) / 2, y0 + 0.07, 0, abs(sx * 0.63 - xi - sx * 0.02), 0.14 + 0.08, 1.26)], trim))
    return out


def one_pad(arm, col, trim):
    """어깨판 하나 (한쪽만): 검은 판 2단 + 금색 테."""
    return [(arm, [(0, 0.9, 0, 1.2, 0.36, 1.2)], col), (arm, [(0, 0.66, 0, 1.3, 0.14, 1.3)], trim),
            (arm, [(0, 1.16, 0, 1.0, 0.2, 1.0)], trim)]


def pads(col):
    return [(a, GM.shoulder_pad(1), col) for a in ARMS]


def chest(col, w=1.5, y=0.3, h=0.84):
    """가슴판: 몸 앞면에서 0.07 띄운 판 (앞면 -0.67)."""
    return [("Torso", [(0, y, -0.62, w, h, 0.1)], col)]


def robe_tail(col, y0=-0.4, y1=0.96):
    out = []
    for l, sx in zip(LEGS, (-1, 1)):
        xi, xo = -sx * 0.44, sx * 0.58
        out.append((l, [((xi + xo) / 2, (y0 + y1) / 2, 0, abs(xo - xi), y1 - y0, 1.16)], col))
    return out


def robe_skirt(col, hem):
    """서아 짧은 로브 아랫자락 (몸통에 붙음, 옆·앞뒤 0.12) + 연두 아랫단."""
    return [("Torso", [(0, -1.2, 0, 2.24, 0.6, 1.24)], col), ("Torso", [(0, -1.46, 0, 2.34, 0.16, 1.34)], hem)]


def apron(col, pocket):
    """청소 앞치마: 가슴판 + 목끈 두 줄 + 허리끈 + 주머니 + 다리 앞 자락."""
    return [("Torso", GM.apron(-1.0, 0.5, 1.6), col), ("Torso", [(0, -0.42, -0.71, 0.9, 0.42, 0.06)], pocket)] + \
           [(l, [(0, 0.52, -0.61, 0.92, 0.96, 0.06)], col) for l in LEGS]


# ------------------------------------------------------------------ 메시 부품
def _ears(poly):
    """다각형을 삼각형으로 나눔 (귀 자르기)."""
    def cr(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    n = len(poly)
    I = list(range(n))
    if sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)) < 0:
        I.reverse()
    out = []
    while len(I) > 3:
        for k in range(len(I)):
            a, b, c = I[k - 1], I[k], I[(k + 1) % len(I)]
            A, B, Q = poly[a], poly[b], poly[c]
            if cr(A, B, Q) <= 1e-12:
                continue
            if any(cr(A, B, poly[m]) >= 0 and cr(B, Q, poly[m]) >= 0 and cr(Q, A, poly[m]) >= 0 for m in I if m not in (a, b, c)):
                continue
            out.append((a, b, c))
            I.pop(k)
            break
        else:
            break
    return out + [tuple(I)]


def prism(poly, z0, z1):
    """앞에서 본 볼록/오목 다각형(반시계, x 오른쪽 y 위) -> 두께 있는 판 (z0 앞, z1 뒤). 면마다 따로 꼭짓점."""
    V, N, U, F = [], [], [], []
    n = len(poly)
    tri = _ears(poly)
    for z, nz in ((z0, -1.0), (z1, 1.0)):
        o = len(V)
        for x, y in poly:
            V.append([x, y, z]), N.append([0, 0, nz]), U.append([0.5, 0.5])
        for t in tri:
            a, b, c = (np.array([*poly[i], 0.0]) for i in t)
            s = np.cross(b - a, c - a)[2] * nz
            F.append([o + i for i in (t if s > 0 else t[::-1])])
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        nx, ny = (y1 - y0), -(x1 - x0)
        L = math.hypot(nx, ny)
        s = 1 if area > 0 else -1
        nv = [s * nx / L, s * ny / L, 0.0]
        o = len(V)
        for q in ((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1)):
            V.append(list(q)), N.append(nv), U.append([0.5, 0.5])
        for t in ((0, 1, 2), (0, 2, 3)):
            a, b, c = (np.array(V[o + k]) for k in t)
            ok = np.dot(np.cross(b - a, c - a), nv) > 0
            F.append([o + k for k in (t if ok else t[::-1])])
    return dict(verts=V, normals=N, uvs=U, faces=F)


def bolt_badge(cx=0.36, cy=0.36, s=0.62, z=-0.73):
    """굵은 번개 (오리지널 단순 꼴). 가슴판 앞면(-0.67)에서 0.06 앞."""
    P = [(0.12, 0.5), (-0.3, -0.06), (-0.04, -0.06), (-0.14, -0.5), (0.3, 0.1), (0.04, 0.1)]
    return prism([(cx + x * s, cy + y * s) for x, y in P], z, z + 0.08)


def leaf_badge(cx=-0.56, cy=0.36, s=0.42, z=-0.61):
    """잎사귀 배지: 기울어진 잎 한 장."""
    P = []
    for i in range(9):
        t = i / 8
        P.append((0.30 * math.sin(math.pi * t) ** 0.9, -0.5 + t))
    for i in range(1, 8):
        t = 1 - i / 8
        P.append((-0.30 * math.sin(math.pi * t) ** 0.9, -0.5 + t))
    a = math.radians(-28)
    return prism([(cx + s * (x * math.cos(a) - y * math.sin(a)), cy + s * (x * math.sin(a) + y * math.cos(a))) for x, y in P],
                 z, z + 0.05)


def headscarf(hair_g):
    """머릿수건: 머리카락 겉면을 재서 그보다 0.06 밖으로 덮는 천 + 둘레 단 + 뒤 매듭 두 자락."""
    HV = np.array(hair_g["verts"])
    nu, nv = 56, 18
    hd = HV / np.linalg.norm(HV, axis=1, keepdims=True)
    hr = np.linalg.norm(HV, axis=1)

    def ss(x, a, b):
        u = min(1, max(0, (x - a) / (b - a)))
        return u * u * (3 - 2 * u)

    def pol_max(az):                                            # 덮는 끝: 앞은 이마선 위, 뒤는 목덜미 위
        a = abs((az + math.pi) % (2 * math.pi) - math.pi)
        return math.radians(50 + 26 * ss(a, 0.7, 1.7) + 22 * ss(a, 1.8, 2.9))
    R = np.zeros((nu, nv + 1))
    D = np.zeros((nu, nv + 1, 3))
    for i in range(nu):
        az = 2 * math.pi * i / nu
        for j in range(nv + 1):
            pol = pol_max(az) * j / nv
            d = np.array([math.sin(pol) * math.sin(az), math.cos(pol), -math.sin(pol) * math.cos(az)])
            D[i, j] = d
            m = hd @ d > math.cos(math.radians(6))
            R[i, j] = max(hr[m].max() if m.any() else 0.0, np.linalg.norm(ng_hair.on_surface(d, 0.05))) + 0.062
    R[:, 0] = R[:, 0].max()
    R0 = R.copy()
    for _ in range(6):                                          # 매끈하게 (머리카락 안으로는 안 들어감)
        S = R.copy()
        S[:, 1:-1] = (R[:, :-2] + R[:, 2:] + np.roll(R, 1, 0)[:, 1:-1] + np.roll(R, -1, 0)[:, 1:-1]) / 4
        S[:, -1] = (np.roll(R, 1, 0)[:, -1] + np.roll(R, -1, 0)[:, -1] + R[:, -2]) / 3
        S[:, 0] = R[:, 1].mean()
        R = np.maximum(S, R0)
    P = D * R[..., None]
    V = [list(P[0, 0])] + [list(P[i, j]) for i in range(nu) for j in range(1, nv + 1)]
    F = []

    def idx(i, j):
        return 0 if j == 0 else 1 + (i % nu) * nv + (j - 1)
    for i in range(nu):
        for j in range(nv):
            a, b, c, d = idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)
            for t in ((a, b, c), (a, c, d)):
                if len(set(t)) == 3:
                    q = [np.array(V[k]) for k in t]
                    ok = np.dot(np.cross(q[1] - q[0], q[2] - q[0]), sum(q)) > 0
                    F.append(list(t if ok else t[::-1]))
    # 둘레 단: 끝선을 따라 도는 도톰한 테 (천과 한 덩어리)
    o = len(V)
    seg = 10
    for i in range(nu):
        c = P[i, nv]
        e = P[i, nv] - P[i, nv - 1]
        e /= np.linalg.norm(e)
        d = D[i, nv]
        for k in range(seg):
            a = 2 * math.pi * k / seg
            V.append(list(c + 0.01 * d + 0.04 * (math.cos(a) * d + math.sin(a) * e)))
    for i in range(nu):
        for k in range(seg):
            a, b = o + i * seg + k, o + ((i + 1) % nu) * seg + k
            c, d = o + ((i + 1) % nu) * seg + (k + 1) % seg, o + i * seg + (k + 1) % seg
            q = [np.array(V[t]) for t in (a, b, c)]
            ok = np.dot(np.cross(q[1] - q[0], q[2] - q[0]), sum(q) / 3 - P[i, nv]) > 0
            F += [[a, b, c], [a, c, d]] if ok else [[a, c, b], [a, d, c]]
    # 뒤 매듭 + 두 자락
    kn = P[nu // 2, nv] + np.array([0, 0.02, 0.1])
    H = ng_hair.Hair(5)
    for sx in (-1, 1):
        H.add([kn + np.array([sx * (0.02 + 0.2 * s), 0.05 * math.sin(s * 3) - 0.3 * s * s, 0.05 + 0.05 * math.sin(s * 3)]) for s in np.linspace(0, 1, 14)],
              0.17, 0.05, lambda c: np.array([0, 0.15, 1.0]), taper=-0.25)
    H.add([kn + np.array([0.09 * (2 * s - 1), 0.0, 0.05]) for s in np.linspace(0, 1, 9)], 0.15, 0.13, lambda c: np.array([0, 0, 1.0]), taper=0.0)
    o = len(V)
    V += H.V
    F += [[a + o, b + o, c + o] for a, b, c in H.F]
    mg = dict(verts=[[round(float(v), 4) for v in p] for p in V], faces=F)
    _, N = GR._vnormals(mg)
    mg["normals"] = [[float(v) for v in nn] for nn in N]
    mg["uvs"] = [[0.5, 0.5]] * len(V)
    return mg


# ------------------------------------------------------------------ 인물 정의
def P(skin, hair, seed, height=1.0, extras=(), badge=None, scarf=None, **cl):
    return dict(skin=skin, height=height, shirt=dict(style="plain", color=cl["main"], accent=cl["main"]), sleeves="long",
                pants=dict(color=cl["pants"], shoes=cl["shoe"]), hair=dict(style="none", color=hair[1]), cl=cl,
                extras=list(extras), ng_hair=hair, seed=seed, glasses=False, badge=badge, scarf=scarf)


SKY, SKY_D = "#79B7DE", "#4F8DB8"
BLOND = "#F2DC6E"
DOJIN_SKIN = "#F3CFAE"

CL_CAST = {
    # 우진 18살 (주인공): 민트 쉼표머리, 하늘색 작업 점프슈트 + 흰 반소매, 노란 고무장갑, 흰 장화, 허리에 접은 흰 수건
    "cl_woojin": P("#F5D2B0", ("comma_hair", "#7AD3C1"), 221, height=0.95,
                   extras=glove_cuffs("#F4C92E") + boot_cuffs("#E3E8EC") + towel("#F6F8FA"),
                   light=0.25, kind="overall", main=SKY, dark=SKY_D, inner="#F4F6F8", pants=SKY, shoe="#F2F4F6", boot_y=-0.4,
                   glove="#F7D23E", glove_y=-0.4),
    # 백도진 25살 (1위 헌터): 뒤로 넘긴 레몬 금발, 검정·금색 롱코트 갑옷, 어깨판 하나, 가슴 금색 번개 배지
    "cl_dojin": P(DOJIN_SKIN, ("swept_long", BLOND), 222, height=1.05,
                  extras=chest("#3B3E4A") + coat_tails("#1B1C22", "#D8AE3C") + one_pad("Left Arm", "#2E3038", "#D8AE3C")
                  + [(a, [(0, -0.5, 0, 1.16, 0.22, 1.16)], "#D8AE3C") for a in ARMS], badge=("bolt", "#F7CB3C"),
                  light=0.42, kind="coat", main="#1E1F26", trim="#D8AE3C", inner="#3A3C46", belt="#3A2E1E", pants="#2A2B33", shoe="#17171B",
                  glove="#3A3C46", glove_y=-0.5),
    # 도진 청소 수습 (결말): 흰 셔츠 걷은 소매, 분홍 고무장갑, 노란 앞치마, 흰 머릿수건
    "cl_dojin_wash": P(DOJIN_SKIN, ("swept_long_tuck", BLOND), 222, height=1.05,
                       extras=apron("#F6D982", "#E9BF52") + glove_cuffs("#EE7FA6"), scarf="#F4F6F8",
                       light=0.42, kind="shirt", main="#ECEEF2", pants="#2A2B33", shoe="#F2F4F6", glove="#F590B4", glove_y=-0.4),
    # 서아 18살 (치유사): 남색 옆 포니테일 + 채운 앞머리, 흰색·연두 짧은 로브, 잎사귀 배지
    "cl_seoa": P("#F8D9C0", ("side_pony_front", "#2A3A72"), 223, height=0.88,
                 extras=robe_skirt("#F3F6F0", "#9CCB5A") + [(a, [(0, -0.52, 0, 1.18, 0.26, 1.18)], "#9CCB5A") for a in ARMS]
                 + boot_cuffs("#B98A5A", -0.5), badge=("leaf", "#5FA63C"),
                 light=0.75, kind="healer", main="#F3F6F0", trim="#A9D468", sash="#7DB548", pants="#DCE6CE", shoe="#A87848"),
    # 봉순 할머니 60대 (청소반 반장): 은회색 뽀글 파마, 보라 조끼, 하늘색 점프슈트, 빨간 고무장갑
    "cl_halmi": P("#EDC6A2", ("perm_round", "#C9CCD2"), 224, height=0.82,
                  extras=glove_cuffs("#D9503F") + boot_cuffs("#5E4A86"),
                  light=0.5, kind="vest", main=SKY, dark=SKY_D, vest="#7E5BB0", inner="#F4F6F8", pants=SKY, shoe="#6E589A", boot_y=-0.42,
                  glove="#E8624F", glove_y=-0.4),
}
# 헌터 6명 (남녀 섞음, 각기 다른 단색 갑옷·로브)
CL_CAST.update({
    "cl_hunter0": P("#E8B48A", ("curly_crop", "#2A1C16"), 225, height=1.04, extras=chest("#C2473B") + pads("#8E2C26"),
                    kind="armor", main="#A83A32", trim="#E0B0A0", belt="#4A2420", pants="#6A2A26", shoe="#3A1E1C", glove="#4A2420"),
    "cl_hunter1": P("#F7D7B8", ("wavy_front_v2", "#B8D4E8"), 226, height=0.93, extras=robe_tail("#2F6FA8"),
                    kind="robe", main="#3A7DBA", trim="#CFE6F5", belt="#1F4C78", inner="#1F4C78", pants="#2F6FA8", shoe="#23384E"),
    "cl_hunter2": P("#C98D62", ("undercut_v2", "#1C1714"), 227, height=1.08, extras=chest("#4E8A58") + pads("#2E5C3A"),
                    kind="armor", main="#3C7347", trim="#BFD8B0", belt="#26402C", pants="#2E5236", shoe="#22301F", glove="#26402C"),
    "cl_hunter3": P("#F2C9A0", ("braid_front_v2", "#7A3422"), 228, height=0.94, extras=chest("#E88A3A", 1.3) + pads("#B85E1E"),
                    kind="armor", main="#D4742A", trim="#F6D9B4", belt="#5E3418", pants="#7E4420", shoe="#4A2A18", glove="#5E3418"),
    "cl_hunter4": P("#EEC6A6", ("wavy_sweep", "#8C7A9E"), 229, height=1.0, extras=robe_tail("#5C3F86"),
                    kind="robe", main="#6B4A9A", trim="#D9C6EE", belt="#3A2658", inner="#3A2658", pants="#5C3F86", shoe="#2C2038"),
    "cl_hunter5": P("#F5D3B2", ("bob_bangs", "#D86A7C"), 230, height=0.92, extras=chest("#C6CDD6", 1.3) + pads("#8A94A2"),
                    kind="armor", main="#A7B0BD", trim="#EEF2F6", belt="#4A525E", pants="#5E6876", shoe="#3A404A", glove="#4A525E"),
    # 시민 3명 (평상복)
    "cl_citizen0": P("#EFC8A4", ("neat_part", "#3A2A20"), 231, height=1.0, kind="casual", main="#5B8C6E", open=True, inner="#F2F2EE",
                     pants="#4A5468", shoe="#EDEDEA", boot_y=-0.72),
    "cl_citizen1": P("#F7D6BC", ("long_front_v2", "#8A4E2C"), 232, height=0.92, kind="casual", main="#F0A08A", scoop=True, short=True,
                     pants="#3E5C8A", shoe="#F2F2EE", boot_y=-0.72),
    # 뒷모습 장면(14·15번)용: 긴 뒷머리가 등에 파고들지 않게 목 위에서 끝나는 단발
    "cl_citizen3": P("#F7D6BC", ("bob_kid", "#8A4E2C"), 232, height=0.92, kind="casual", main="#F0A08A", scoop=True, short=True,
                     pants="#3E5C8A", shoe="#F2F2EE", boot_y=-0.72),
    "cl_citizen2": P("#D9A57B", ("curly_short", "#241A14"), 233, height=0.97, kind="casual", main="#E4C255", band="#F4F1E4",
                     pants="#5A4A3E", shoe="#C8503C", boot_y=-0.72),
})


# ------------------------------------------------------------------ 조립
def hair_mesh(spec):
    if not spec.get("ng_hair"):
        return None
    return cl_hair.hair(spec["ng_hair"][0], spec["seed"])


def mesh_accessories(spec, hair_g=None):
    out = []
    if spec.get("badge"):
        k, col = spec["badge"]
        out.append(("Torso", bolt_badge() if k == "bolt" else leaf_badge(), col, "plain"))
    if spec.get("scarf"):
        out.append(("Head", headscarf(hair_g or hair_mesh(spec)), spec["scarf"], "plain"))
    return out


def build(eng, name, spec):
    MC.build(eng, name, spec)
    out = os.path.join(eng, "assets", "avatars_classic", name)
    av = json.load(open(os.path.join(out, "avatar.json")))
    g = hair_mesh(spec)
    if g is not None:
        ng_hair.strand_texture(os.path.join(out, "hair.png"), seed=spec["seed"],
                               contrast=0.6 if hexc(spec["ng_hair"][1]).mean() < 120 else 0.25)
        if spec["cl"].get("light"):                             # 밝은 머리색이 탁하지 않게 결 텍스처를 밝힘 (결 줄무늬는 그대로)
            from PIL import Image
            p = os.path.join(out, "hair.png")
            k = spec["cl"]["light"]
            Image.open(p).point(lambda v: int(255 - (255 - v) * k)).save(p)
        av["accessories"].insert(0, dict(id=name + "_ghair", name="Hair", part="Head", texture="hair.png",
                                         tint=[float(v) for v in hexc(spec["ng_hair"][1]) / 255.0], **g))
    for i, (part, mg, col, _k) in enumerate(mesh_accessories(spec, g)):
        av["accessories"].append(dict(id="%s_m%d" % (name, i), name="Gear%d" % i, part=part, texture=None,
                                      tint=[float(v) for v in hexc(col) / 255.0],
                                      **{k: mg[k] for k in ("verts", "normals", "uvs", "faces")}))
    json.dump(av, open(os.path.join(out, "avatar.json"), "w"))
    print("built", name, "hair", (spec.get("ng_hair") or ["-"])[0], "acc", len(av["accessories"]), flush=True)


def mesh_check(name, spec):
    ph, pa = GR.hair_mesh, GR.mesh_accessories
    GR.hair_mesh, GR.mesh_accessories = hair_mesh, mesh_accessories
    try:
        return GR.mesh_check(name, spec)
    finally:
        GR.hair_mesh, GR.mesh_accessories = ph, pa


if __name__ == "__main__":
    eng = sys.argv[1]
    if eng == "--check":
        nbad = 0
        names = sys.argv[2:] or list(CL_CAST)
        for n in names:
            s = CL_CAST[n]
            for b in check_gaps(s) + mesh_check(n, s):
                nbad += 1
                print(n, b)
        print("check:", len(names), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in (sys.argv[2:] or list(CL_CAST)):
        build(eng, n, CL_CAST[n])
