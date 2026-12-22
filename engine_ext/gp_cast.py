# -*- coding: utf-8 -*-
"""26편 "졸업 사진 속 모르는 아이" 인물. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·애니·영화의 인물·로고·의상을 따르지 않음.

mu_cast(24편)·dr_cast(23편)의 몸·메시 부품·검사를 그대로 쓰고, 교복(카디건+리본+주름치마 / 후드 교복), 옛 교복, 별 배지,
조끼+호루라기, 베레모+카메라, 등에 업힌 동생만 더함. 머리는 gp_hair, 표정은 make_faces_gp.py (원래 만화 표정).

    python gp_cast.py <engine_root> [name ...]
    python gp_cast.py --check [name ...]

gp_kid_snow: 동생은 몸통에 붙은 부품이라 걷기·뛰기에서 어긋나지 않음. 두 팔은 뒤로 30~40도 젖히고 거의 흔들지 않게 쓸 것.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mu_cast as MU  # noqa: E402
import gp_hair  # noqa: E402

DR, CV, MC, P, BTN = MU.DR, MU.CV, MU.MC, MU.P, MU.BTN
hexc, shade, prism, tube = MU.hexc, MU.shade, MU.prism, MU.tube
ARMS, LEGS = DR.ARMS, DR.LEGS
DR.dr_hair = MU.mu_hair = gp_hair
KINDS = ("cardi", "hoodie", "old", "vest", "bib")


# ------------------------------------------------------------------ 옷 칠하기
def gp_color(part, p, n, spec):
    g = spec.get("dr") or {}
    if g.get("kind") not in KINDS:
        return None
    x, y, z = p
    front, back = n[2] < -0.5, n[2] > 0.5
    skin, M = hexc(spec["skin"]), hexc(g["main"])
    if part in LEGS:                                            # 위에서부터 (아랫끝 높이, 색)
        for lim, col in g["legs"]:
            if y > lim:
                c = skin if col == "skin" else hexc(col)
                return c
        return hexc(g["legs"][-1][1])
    k = g["kind"]
    if part == "Torso":
        if k == "cardi":                                        # 카디건 속 흰 셔츠 + 치마허리
            if y < -0.8:
                return hexc(g["waist"])
            return hexc(g["inner"]) if front and abs(x) < (0.62 if y < 0.84 else 0.42) else M
        if k == "hoodie":                                       # 후드 달린 교복 상의: 흰 셔츠 깃이 보이는 앞섶 + 앞단 + 아랫단
            if y < -0.82:
                return hexc(g["trim"])
            if front and y > 0.35 and abs(x) < (y - 0.35) * 0.6:
                return hexc(g["inner"])
            return hexc(g["trim"]) if front and abs(x) < 0.12 else M
        if k == "old":
            if y < -0.86:
                return hexc(g["belt"])
            return shade(M, 0.8) if front and abs(x) < 0.12 else M
        if k == "vest":                                         # V 자로 파인 조끼 + 흰 셔츠
            if y < -0.84:
                return hexc(g["belt"])
            if front and y > -0.05 and abs(x) < 0.06 + (y + 0.05) * 0.5:
                return hexc(g["inner"])
            return shade(M, 0.82) if front and abs(x) < 0.1 else M
        if k == "bib":                                          # 멜빵바지
            if y < -0.1 or (front and y < 0.42 and abs(x) < 0.7):
                return hexc(g["pants"])
            if (front or back or n[1] > 0.5) and 0.34 < abs(x) < 0.66:
                return shade(hexc(g["pants"]), 0.88)
            return M
    if part in ARMS:
        if y < g.get("sleeve", -0.68):
            return skin
        return hexc(g.get("arm", g["main"]))
    return None


_prev = MC.kingdom_color


def _color(part, p, n, spec):
    c = gp_color(part, p, n, spec)
    return c if c is not None else _prev(part, p, n, spec)


MC.kingdom_color = _color


# ------------------------------------------------------------------ 메시 부품
def loft(path, rads, nv=20):
    """굵기가 변하는 둥근 관 (양 끝은 둥글게 막음)."""
    C, R = [np.array(p, float) for p in path], list(rads)
    d0, d1 = C[0] - C[1], C[-1] - C[-2]
    d0, d1 = d0 / np.linalg.norm(d0), d1 / np.linalg.norm(d1)
    q = [math.radians(a) for a in (15, 35, 55, 72, 84)]
    C2 = [C[0] + d0 * R[0] * math.sin(a) for a in reversed(q)] + C + [C[-1] + d1 * R[-1] * math.sin(a) for a in q]
    R2 = [R[0] * math.cos(a) for a in reversed(q)] + R + [R[-1] * math.cos(a) for a in q]
    V, F = [], []
    n = len(C2)
    s = None
    for i in range(n):
        t = C2[min(n - 1, i + 1)] - C2[max(0, i - 1)]
        t = t / np.linalg.norm(t)
        s = np.cross(t, [0, 0, 1.0] if abs(t[2]) < 0.9 else [1.0, 0, 0]) if s is None else s - t * np.dot(s, t)
        s = s / np.linalg.norm(s)
        u = np.cross(t, s)
        for k in range(nv):
            a = 2 * math.pi * k / nv
            V.append(C2[i] + (s * math.cos(a) + u * math.sin(a)) * R2[i])
    for i in range(n - 1):
        for k in range(nv):
            a, b, c, d = i * nv + k, (i + 1) * nv + k, (i + 1) * nv + (k + 1) % nv, i * nv + (k + 1) % nv
            F += [[a, b, c], [a, c, d]]
    for e, c in ((0, C2[0] + d0 * R2[0] * 0.05), (n - 1, C2[-1] + d1 * R2[-1] * 0.05)):
        m = len(V)
        V.append(c)
        for k in range(nv):
            a, b = e * nv + k, e * nv + (k + 1) % nv
            F.append([a, m, b] if e else [a, b, m])
    f = F[2 * nv * 6]
    ctr = np.mean(C2[5:8], axis=0)
    if np.dot(np.cross(np.array(V[f[1]]) - V[f[0]], np.array(V[f[2]]) - V[f[0]]), np.array(V[f[0]]) - ctr) < 0:
        F = [g[::-1] for g in F]
    return DR._finish(V, F)


def smooth(pts, n=18):
    """조절점을 지나는 매끈한 곡선."""
    from cl_hair import curve
    far = [np.array(p, float) + [0, 50, 0] for p in pts]         # 머리 면 밀어내기를 피해 멀리서 계산
    return [q - [0, 50, 0] for q in curve(far, n)]


def bow(y=0.72):
    """짧고 도톰한 리본: 양쪽 고리 + 짧은 꼬리 + 매듭."""
    loops = [prism([(s * 0.05, y + 0.07), (s * 0.4, y + 0.19), (s * 0.44, y - 0.02), (s * 0.4, y - 0.17), (s * 0.05, y - 0.07)], -0.7, -0.56) for s in (-1, 1)]
    tails = [prism([(s * 0.03, y - 0.03), (s * 0.14, y - 0.03), (s * 0.29, y - 0.42), (s * 0.1, y - 0.46)], -0.64, -0.52) for s in (-1, 1)]
    return DR.join(*loops), DR.join(*tails), prism([(-0.11, y - 0.12), (0.11, y - 0.12), (0.11, y + 0.12), (-0.11, y + 0.12)], -0.76, -0.56)


def star(cx, cy, r, z0, z1, k=0.5):
    pts = []
    for i in range(10):
        a = math.pi / 2 + math.pi * i / 5
        q = r if i % 2 == 0 else r * k
        pts.append((cx + q * math.cos(a), cy + q * math.sin(a)))
    return prism(pts, z0, z1)


def neck_ring(rx, rz, yf, yb, r):
    return DR.ring_tube(DR._neck_path(rx, rz, yf, yb), lambda a, b: (r, r))


def pleats(col, dark, y0=-0.22):
    """굵은 주름치마: 다리마다 겉판 + 앞뒤로 도드라진 굵은 주름 두 줄 (걸음과 앉기를 따라 움직임)."""
    out = []
    for l, sx in zip(LEGS, (-1, 1)):
        xi, xo = -sx * 0.44, sx * 0.6
        out.append((l, [((xi + xo) / 2, (y0 + 0.96) / 2, 0, abs(xo - xi), 0.96 - y0, 1.16)], dark))
        out.append((l, [(sx * q, (y0 + 0.9) / 2 - 0.03, 0, 0.36, 0.9 - y0 + 0.06, 1.3) for q in (-0.24, 0.3)], col))
    return out


def whistle():
    """호루라기: 둥근 몸통 + 부는 곳 (도톰하게)."""
    return DR.join(DR.disc(0.0, -0.5, 0.17, -0.8, -0.6, 28), prism([(0.02, -0.46), (0.36, -0.46), (0.36, -0.33), (0.02, -0.33)], -0.765, -0.635))


def cord(y=-0.33, z=-0.71, x=0.5):
    """목에 거는 굵은 줄 (V 자)."""
    out = [tube(smooth([(s * x, 1.05, 0.0), (s * (x + 0.02), 1.04, -0.36), (s * x, 0.9, -0.63), (s * 0.3, 0.35, z), (s * 0.03, y, z)], 24), 0.045) for s in (-1, 1)]
    return DR.join(*out)


def brow(s, y=0.315, w=0.3, h=0.085):
    """굵은 눈썹 한쪽 (얼굴 곡면을 따라 휜 도톰한 띠)."""
    a = [s * (0.075 + w * i / 8) / 0.6 for i in range(9)]
    return loft([(0.625 * math.sin(q), y + 0.03 * math.sin(math.pi * i / 8), -0.625 * math.cos(q)) for i, q in enumerate(a)],
                [h / 2 * (1 - 0.25 * i / 8) for i in range(9)], 14)


def stache():
    """도톰한 콧수염: 가운데에서 양옆으로 가늘어짐."""
    out = []
    for s in (-1, 1):
        out.append(loft([(0.64 * math.sin(s * a), y, -0.64 * math.cos(s * a)) for a, y in ((0.06, -0.165), (0.17, -0.175), (0.3, -0.2), (0.42, -0.215), (0.52, -0.19))],
                        (0.062, 0.07, 0.06, 0.045, 0.028), 16))
    return DR.join(*out)


BERET_RIM = (0.4, 0.27, 0.12)


def beret(off):
    """한쪽으로 기운 납작한 베레모 + 꼭지."""
    c = np.array([0.05, 0.6, 0.06])
    tilt, pit = math.radians(-8), math.radians(13)
    R = np.array([[math.cos(tilt), -math.sin(tilt), 0], [math.sin(tilt), math.cos(tilt), 0], [0, 0, 1]]) @ \
        np.array([[1, 0, 0], [0, math.cos(pit), -math.sin(pit)], [0, math.sin(pit), math.cos(pit)]])
    b = DR.ball((0, 0, 0), (0.95, 0.3, 0.93), 48, 24)
    V = np.array(b["verts"])
    V[:, 1] = np.where(V[:, 1] < 0, V[:, 1] * 0.9, V[:, 1])
    st = loft([(0, 0.25, 0), (0.02, 0.35, 0), (0.05, 0.41, 0)], (0.05, 0.045, 0.04), 12)
    top = DR._finish(V @ R.T + c, b["faces"])
    st = DR._finish(np.array(st["verts"]) @ R.T + c, st["faces"])
    band = CV.ring_band(CV.rim_line(*BERET_RIM), off, h=0.2)
    CV._fix_winding_outward(band)
    g = band.mesh()
    _, N = DR.GR._vnormals(g)
    g.update(normals=[[float(v) for v in n] for n in N], uvs=[[0.5, 0.5]] * len(g["verts"]))
    m, _ = CV.dome(CV.rim_line(*BERET_RIM), lambda t, az: off - 0.045)      # 띠 안쪽을 채우는 속모자
    CV._fix_winding_outward(m)
    d = m.mesh()
    _, N = DR.GR._vnormals(d)
    d.update(normals=[[float(v) for v in n] for n in N], uvs=[[0.5, 0.5]] * len(d["verts"]))
    return DR.join(top, st, d), g


def camera(y=-0.12):
    """목에 거는 낡은 사진기 (자체 디자인): 갈색 몸통, 은색 윗판, 굵은 렌즈."""
    return [("Torso", [(0, y, -0.8, 0.98, 0.52, 0.36)], "#7A5236"), ("Torso", [(0, y + 0.31, -0.8, 0.9, 0.16, 0.28)], "#C9CCD2")], \
           [("Torso", lambda: DR.disc(0, y, 0.23, -1.14, -0.9, 32), "#C9CCD2", "plain"), ("Torso", lambda: DR.disc(0, y, 0.165, -1.19, -1.0, 32), "#23262E", "plain"),
            ("Torso", lambda: DR.disc(0.32, y + 0.42, 0.075, -0.87, -0.73, 20), "#C9CCD2", "plain"),
            ("Torso", lambda: DR.join(*[tube(smooth([(s * 0.52, 1.05, 0.0), (s * 0.54, 1.04, -0.36), (s * 0.54, 0.88, -0.64), (s * 0.5, 0.5, -0.68), (s * 0.44, y + 0.2, -0.72)], 24), 0.05) for s in (-1, 1)]),
             "#4A3222", "plain")]


# ------------------------------------------------------------------ 업힌 여동생 (모두 몸통에 붙음. 몸 뒤 = +z)
HC = np.array([1.1, 1.72, 0.6])                               # 동생 머리 가운데: 오빠 어깨 위에 기댐
YCOAT, YDARK = "#F5C93C", "#E0AC22"


def _turn(pts, yaw=-8, roll=14):
    """동생 머리 좌표 -> 몸통 좌표 (고개를 오빠 쪽으로 기울임)."""
    a, b = math.radians(yaw), math.radians(roll)
    Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    Rz = np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]])
    return np.array(pts, float) @ (Rz @ Ry).T + HC


def _place(m):
    return DR._finish(_turn(m["verts"]), m["faces"])


def _arc(cx, cy, w, sag, R=0.425, r=0.022):
    pts = []
    for t in np.linspace(-1, 1, 11):
        x, y = cx + w * t, cy + sag * (1 - t * t)
        pts.append((x, y, -math.sqrt(max(0.01, R * R - x * x - y * y))))
    return tube(pts, r)


def sister():
    fr = []
    for k in range(9):                                          # 모자 아래로 나온 앞머리 (굵은 가닥)
        a = math.radians(-64 + 16 * k)
        fr.append(loft([(0.42 * math.sin(a), 0.24, -0.42 * math.cos(a)), (0.485 * math.sin(a), 0.12, -0.485 * math.cos(a)), (0.485 * math.sin(a), 0.07 - 0.14 * (abs(k - 4) / 4) ** 2, -0.485 * math.cos(a))],
                       (0.07, 0.065, 0.03), 10))
    back = DR.ball((0, -0.02, 0.15), (0.46, 0.43, 0.42), 28, 18)
    hat = DR.ball((0, 0.13, 0.03), (0.5, 0.42, 0.5), 32, 20)
    V = np.array(hat["verts"])
    V[:, 1] = np.maximum(V[:, 1], 0.12)
    ring = tube([(0.52 * math.sin(a), 0.19, 0.03 - 0.52 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], 0.075, True, 14)
    T = lambda f: (lambda: _place(f))
    body = loft(smooth([(0.22, -0.3, 1.14), (0.34, 0.12, 1.14), (0.56, 0.62, 1.1), (0.86, 1.08, 0.98), (1.04, 1.4, 0.76)], 16), list(np.linspace(0.54, 0.31, 16)), 28)
    arm = lambda pts: loft(smooth(pts, 18), list(np.linspace(0.17, 0.14, 18)), 16)
    a1 = [(1.04, 1.16, 0.62), (0.98, 1.25, 0.2), (0.84, 1.22, -0.36), (0.56, 1.02, -0.82), (0.2, 0.86, -0.98)]
    a2 = [(0.1, 0.98, 0.98), (-0.5, 1.2, 0.8), (-0.88, 1.26, 0.2), (-0.8, 1.2, -0.34), (-0.62, 0.96, -0.8), (-0.3, 0.68, -0.98)]
    legs = [loft(smooth([(s * 0.35, -0.35, 1.12), (s * 0.72, -0.42, 0.95), (s * 0.84, -0.62, 0.86), (s * 0.84, -0.86, 0.9)], 14), list(np.linspace(0.23, 0.17, 14)), 18) for s in (-1, 1)]
    boots = [DR.ball((s * 0.84, -0.98, 0.84), (0.19, 0.15, 0.26), 20, 14) for s in (-1, 1)]
    return [("Torso", lambda: body, YCOAT, "grass"), ("Torso", lambda: DR.join(arm(a1), arm(a2)), YCOAT, "grass"),
            ("Torso", lambda: DR.join(DR.ball((0.12, 0.83, -0.99), 0.155), DR.ball((-0.2, 0.6, -1.0), 0.155)), "#FFF3D6", "grass"),
            ("Torso", lambda: DR.join(*legs), "#6E5A86", "grass"), ("Torso", lambda: DR.join(*boots), "#8A4B32", "grass"),
            ("Torso", T(DR.ball((0, 0, 0), 0.4, 32, 22)), "#F8D9BE", "grass"), ("Torso", T(back), "#4A3A5E", "grass"),
            ("Torso", T(DR.join(*fr)), "#4A3A5E", "grass"), ("Torso", T(DR._finish(V, hat["faces"])), YCOAT, "grass"),
            ("Torso", T(ring), YDARK, "grass"), ("Torso", T(DR.ball((0, 0.6, 0.03), 0.12)), "#FFF3D6", "grass"),
            ("Torso", T(DR.join(_arc(-0.15, -0.05, 0.075, -0.035), _arc(0.15, -0.05, 0.075, -0.035), _arc(0, -0.19, 0.045, -0.02))), "#2B2226", "grass")]


def scarf():
    """빨간 목도리: 목을 도는 도톰한 천 + 앞에 늘어진 한쪽 끝."""
    return DR.join(DR.ring_tube(DR._neck_path(0.62, 0.56, 0.98, 1.05), lambda a, b: (0.17, 0.19)),
                   loft([(-0.36, 0.9, -0.66), (-0.42, 0.6, -0.7), (-0.44, 0.3, -0.7), (-0.44, 0.0, -0.7)], (0.13, 0.15, 0.16, 0.16), 18))


# ------------------------------------------------------------------ 베레모 쓴 머리: 모자 속 머리카락은 지움
def hair_mesh(spec):
    g = gp_hair.hair(spec["ng_hair"][0], spec["seed"])
    return CV.cut_hair(g, CV.rim_line(*BERET_RIM), 0.12) if spec.get("beret") else g


_macc = DR.mesh_accessories


def mesh_accessories(spec, hair_g=None):
    out = _macc(spec)
    if spec.get("beret"):
        off = CV.hat_offset(hair_mesh(spec), CV.rim_line(*BERET_RIM), base=0.06)
        top, band = beret(off)
        out += [("Head", top, spec["beret"], "grass"), ("Head", band, DR_BAND, "grass")]
    return out


DR_BAND = "#8E3F2C"
DR.hair_mesh, DR.mesh_accessories = hair_mesh, mesh_accessories

# ------------------------------------------------------------------ 인물 정의
WINE, WINE_D, CREAM, CREAM_D, WHITE = "#9C2F47", "#7E2439", "#F6E7C8", "#E3CFA6", "#FAFAFC"
GRAY, SOCK, OLD, GOLD, BRICK = "#8E949F", "#3B3340", "#27325C", "#F0C24B", "#B4553A"


def Q(skin, hair, seed, height, extras=(), meshes=(), legs=(), light=0.5, **dr):
    """legs: ((아랫끝 y, 색), ...) 위에서부터."""
    return P(skin, hair, seed, height=height, extras=extras, meshes=meshes, legs=legs, light=light, pants=dr.pop("pants", "#444444"), shoe="#333333", **dr)


def girl(skin, hair, seed, height, light=0.5):
    """여자 교복: 크림색 카디건 + 흰 셔츠 + 와인색 리본 + 굵은 주름치마 + 짙은 양말."""
    ex = MU.open_shell(CREAM) + MU.sleeves(CREAM, CREAM_D, -0.55, 1.16, 0.2) + pleats(WINE, WINE_D)
    ms = MU.flaps(WHITE, z=-0.66, x0=0.04) + [("Torso", (lambda i=i: bow()[i]), c, "grass") for i, c in enumerate((WINE, WINE_D, WINE_D))]
    return Q(skin, hair, seed, height, ex, ms, ((-0.12, WINE_D), (-0.46, "skin"), (-0.76, SOCK), (-0.9, "#5A3426"), (-2, "#3A2018")), light, kind="cardi", main=CREAM,
             inner=WHITE, waist=WINE_D, arm=CREAM, sleeve=-0.62)


def boy(skin, hair, seed, height, light=0.5):
    """남자 교복: 와인색 후드 달린 상의 + 흰 셔츠 깃 + 회색 바지."""
    ex = [("Torso", [(s * 0.56, -0.44, -0.59, 0.56, 0.44, 0.08)], WINE_D) for s in (-1, 1)] + DR.cuffs(ARMS, -0.6, 0.2, WINE_D, 1.14)
    ms = [("Torso", lambda: DR.hood_down(0.84, 0.74, 0.7), "#A83850", "plain")]
    return Q(skin, hair, seed, height, ex, ms, ((-0.72, GRAY), (-0.88, "#F1F1EE"), (-2, "#C9CBCF")), light, kind="hoodie", main=WINE, trim=WINE_D, inner=WHITE, arm=WINE)


def old_kid(extra_mesh=()):
    """30년 전 옛 교복: 짙은 남색 목닫이 + 큰 금색 단추 3개 + 노란 별 배지."""
    ms = [("Torso", lambda: neck_ring(0.66, 0.54, 1.0, 1.06, 0.13), "#1C2547", "plain")] if not extra_mesh else []
    ms += [("Torso", BTN(0, y, 0.15), GOLD, "plain") for y in (0.4, -0.08, -0.56)]
    ms += [("Torso", lambda: star(0.56, 0.36, 0.34, -0.66, -0.52), "#FFD21F", "grass"), ("Torso", lambda: star(0.56, 0.36, 0.2, -0.72, -0.6), "#FFEFA0", "grass")]
    return Q("#F4CFAC", ("soft_fringe", "#3F5388"), 263, 0.86, DR.cuffs(ARMS, -0.58, 0.18, "#1C2547", 1.14), list(ms) + list(extra_mesh),
             ((-0.74, OLD), (-0.9, "#2A2A30"), (-2, "#17171B")), 0.5, kind="old", main=OLD, belt="#1C2547")


def grandpa(skin, hair, seed, height, shorts, stache_=True):
    cb, cm = camera()
    pants = "#5D7391"
    legs = ((-0.06, pants), (-0.52, "skin"), (-0.7, "#F2EBDD"), (-2, "#6B4630")) if shorts else ((-0.72, pants), (-0.88, "#6B4630"), (-2, "#3F281B"))
    ms = cm + ([("Head", stache, "#F4F4F2", "stache_")] if stache_ else [])
    ex = cb + MU.sleeves("#F3E6CC", "#DCC9A2", 0.0 if shorts else -0.5, 1.14, 0.18)
    if shorts:
        ex += DR.cuffs(LEGS, -0.02, 0.2, "#4C607C", 1.14)
    s = Q(skin, hair, seed, height, ex, ms, legs, 0.5, kind="bib", main="#F3E6CC", pants=pants, sleeve=-0.02 if shorts else -0.58)
    return dict(s, beret=BRICK)


GP_CAST = {
    # 채이 13살 (주인공): 벚꽃 분홍 웨이브 양 갈래 + 채운 앞머리, 크림색 카디건 교복
    "gp_chae": girl("#FBE0CC", ("low_twins", "#F7AFC0"), 261, 0.86, 0.3),
    "gp_chae_pj": P("#FBE0CC", ("low_twins", "#F7AFC0"), 261, height=0.86, extras=DR.slippers("#F7AFC0", "#FFFFFF"),
                    meshes=[("Torso", BTN(0, y), "#FFFFFF", "plain") for y in (0.2, -0.2, -0.6)], light=0.3, kind="pajama", main="#FBEFA6", trim="#FFFBE0",
                    cuff="#FFFBE0", pants="#FBEFA6", hem="#FFFBE0", ankle=-0.5, shoe="#F7AFC0", boot_y=-0.76),
    # 로운 13살: 폭신한 레몬 노랑 곱슬, 와인색 후드 교복
    "gp_roun": boy("#F3CBA4", ("cloud_curl", "#F3D657"), 262, 0.86, 0.3),
    # 담임 문가람 43살: 회색 섞인 남색 넘긴 머리, 굵은 눈썹, 갈색 조끼, 짙은 초록 넥타이, 호루라기
    "gp_teach": Q("#EFC49C", ("slick_back", "#66759A"), 264, 1.08, MU.sleeves(WHITE, "#DFE3EA", -0.52, 1.14, 0.2),
                  [("Head", (lambda s=s: brow(s)), "#38425F", "grass") for s in (-1, 1)] + MU.flaps(WHITE, z=-0.63) +
                  [("Torso", lambda: prism([(-0.11, 0.66), (0.11, 0.66), (0.17, 0.02), (0, -0.16), (-0.17, 0.02)], -0.59, -0.47), "#1F5A3E", "plain"),
                   ("Torso", lambda: prism([(-0.15, 0.88), (0.15, 0.88), (0.1, 0.6), (-0.1, 0.6)], -0.7, -0.47), "#184831", "plain"),
                   ("Torso", cord, "#D8453A", "plain"), ("Torso", whistle, "#F2C230", "grass")],
                  ((-0.76, "#4B4F5C"), (-0.9, "#4A3024"), (-2, "#2A1B14")), 0.6, kind="vest", main="#8A5E3C", inner=WHITE, belt="#3A3D48", arm=WHITE, sleeve=-0.58),
    # 13살 문가람 (사진 속 그 애)
    "gp_kid": old_kid(),
    "gp_kid_snow": old_kid([("Torso", scarf, "#D8332F", "grass")] + sister()),
    # 사진사 할아버지와 어린 모습
    "gp_grand": grandpa("#EFC6A0", ("short_salt", "#F1F2F4"), 265, 1.0, False),
    "gp_gkid": grandpa("#F3CDA8", ("soft_fringe", "#8A5634"), 266, 0.74, True, False),
}

# 반 친구 28명: 머리 모양 여자 7종 x 2, 남자 7종 x 2, 색은 모두 다르게 (분홍·레몬 노랑·남색·청록 없음)
_G = ("bob_inward", "bun_fringe", "side_pony_front", "bob_side", "tidy_tail", "bob_bangs", "wave_long")
_B = ("short_salt", "neat_part", "curly_crop", "comma_hair", "quiff_back", "curtain_part", "perm_round")
_GC = ("#2E2624", "#C4692F", "#7A4630", "#A8382E", "#8E6FB8", "#5A3A2C", "#B98A5A", "#D98A3C", "#3A2C2A", "#6E4A86", "#E3C9A0", "#94502E", "#B5562F", "#7E2F2E")
_BC = ("#3A2E2A", "#5E4030", "#B0592C", "#8C5A38", "#2C2826", "#9A9DA6", "#6A3426", "#D07A34", "#9C4A34", "#7C6A5C", "#A03E30", "#B5703A", "#C79A66", "#B9A68C")
_SK = ("#F8DCC4", "#EFC6A0", "#F3CDA8", "#DDA97C", "#FBE3D0", "#E6B78E", "#C98F64")
_HT = (0.86, 0.90, 0.83, 0.88, 0.81, 0.92, 0.85, 0.80, 0.89, 0.84, 0.91, 0.82, 0.87, 0.88)
for _i in range(28):                                            # 짝수 = 여자, 홀수 = 남자
    _k = _i // 2
    _g = _i % 2 == 0
    GP_CAST["gp_mate%d" % _i] = (girl if _g else boy)(_SK[(_i * 3 + _k) % 7], ((_G if _g else _B)[_k % 7], (_GC if _g else _BC)[_k]), 270 + _i,
                                                      _HT[(_k * 5 + (0 if _g else 3)) % 14], 0.6)


def hair_dig(spec):
    """가슴 앞으로 내린 다발(갈래머리·옆 꽁지)은 고개를 15도 돌리고 6도 끄덕이는 데까지, 옷에 닿는 것을 0.2 까지 허용."""
    if spec["ng_hair"][0] in ("low_twins", "side_pony_front"):
        return DR.hair_dig_check(spec, yaw=(-15, 0, 15), nod=(-6, 0, 6), tol=0.2)
    return DR.hair_dig_check(spec)


if __name__ == "__main__":
    eng = sys.argv[1]
    if eng == "--check":
        nbad = 0
        names = sys.argv[2:] or list(GP_CAST)
        for n in names:
            s = GP_CAST[n]
            for b in DR.check_gaps(s) + DR.mesh_check(n, s) + DR.side_check(s) + hair_dig(s):
                nbad += 1
                print(n, b)
        print("check:", len(names), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in (sys.argv[2:] or list(GP_CAST)):
        DR.build(eng, n, GP_CAST[n])
