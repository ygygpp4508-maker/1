# -*- coding: utf-8 -*-
"""28편 "해적왕의 보물 상자" 인물. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·애니·영화의 인물·로고·의상을 따르지 않음 (해골 무늬·밀짚모자 없음).

gp_cast(26편)의 몸·옷 칠하기·메시 부품·검사를 그대로 쓰고, 줄무늬 옷, 긴 외투, 삼각 모자, 넓은 모자, 머릿수건, 업힌 할아버지만 더함.
머리는 pk_hair, 표정은 make_faces_rb.py (새 표정 세트):
    python make_faces_rb.py <engine_root> pk:maru,gramp,cap,extra
    python pk_cast.py <engine_root> [name ...]
    python pk_cast.py --check [name ...]

pk_maru_carry: 할아버지는 몸통에 붙은 부품. 두 팔은 뒤로 30~40도 젖히고 거의 흔들지 않게 쓸 것.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gp_cast as GP  # noqa: E402
import pk_hair  # noqa: E402

DR, MU, CV, MC = GP.DR, GP.MU, GP.CV, GP.MC
P, Q, BTN, prism, tube, loft, smooth = GP.P, GP.Q, GP.BTN, GP.prism, GP.tube, GP.loft, GP.smooth
hexc, shade = GP.hexc, GP.shade
ARMS, LEGS = GP.ARMS, GP.LEGS
DR.dr_hair = MU.mu_hair = GP.gp_hair = pk_hair
GP.KINDS += ("stripe",)
_ss = CV._ss


# ------------------------------------------------------------------ 옷 칠하기 (stripe: 굵은 가로 줄무늬)
def pk_color(part, p, n, spec):
    g = spec.get("dr") or {}
    if g.get("kind") != "stripe" or part in LEGS:
        return None
    y = p[1]
    M, S = hexc(g["main"]), hexc(g["stripe"])
    if part == "Torso":
        if y < -0.8:
            return hexc(g["belt"])
        return S if any(abs(y - c) < 0.15 for c in (0.56, 0.02, -0.52)) else M
    if part in ARMS:
        return (S if abs(y - 0.56) < 0.15 else M) if y > g["sleeve"] else hexc(spec["skin"])
    return None


_prev = MC.kingdom_color


def _color(part, p, n, spec):
    c = pk_color(part, p, n, spec)
    return c if c is not None else _prev(part, p, n, spec)


MC.kingdom_color = _color


# ------------------------------------------------------------------ 모자
TRI_RIM, WIDE_RIM, BAND_RIM = (0.39, 0.31, 0.26), (0.38, 0.3, 0.24), (0.38, 0.22, 0.04)


def _norm(g):
    g = dict(g)
    _, N = DR.GR._vnormals(g)
    g["normals"] = [[float(v) for v in n] for n in N]
    g["uvs"] = [[0.5, 0.5]] * len(g["verts"])
    return g


def _brim(rim, off, out_fn, up_fn, bend_fn, th=0.075, nu=120, nt=10):
    """모자 챙 한 바퀴 (닫힌 입체). 방위 az 마다 안쪽 테두리에서 (바깥 out, 위 up) 까지 휘어 올라감. 바깥 끝선도 돌려줌."""
    V, F, edge = [], [], []
    m = 2 * (nt + 1)
    for i in range(nu):
        az = 2 * math.pi * i / nu
        o, u, b = out_fn(az), up_fn(az), bend_fn(az)
        r0, y0 = 0.6 + off - 0.05, rim(az) + 0.05
        e = np.array([math.sin(az), 0, -math.cos(az)])
        L = []
        for j in range(nt + 1):
            t = j / nt
            L.append(np.array([2 * t * (1 - t) * b + t * t * o, t * t * u]))
        top, bot = [], []
        for j in range(nt + 1):
            d = L[min(nt, j + 1)] - L[max(0, j - 1)]
            d = d / np.linalg.norm(d)
            nn = np.array([-d[1], d[0]])
            top.append(L[j] + nn * th / 2)
            bot.append(L[j] - nn * th / 2)
        for q in top + bot[::-1]:
            V.append(e * (r0 + q[0]) + np.array([0, y0 + q[1], 0]))
        edge.append(e * (r0 + L[-1][0]) + np.array([0, y0 + L[-1][1], 0]))
    for i in range(nu):
        for j in range(m):
            a, b_, c, d = i * m + j, ((i + 1) % nu) * m + j, ((i + 1) % nu) * m + (j + 1) % m, i * m + (j + 1) % m
            F += [[a, b_, c], [a, c, d]]
    f = F[0]                                                     # 윗면이 위·안쪽을 보게
    k = np.cross(np.array(V[f[1]]) - V[f[0]], np.array(V[f[2]]) - V[f[0]])
    if k[1] < 0:
        F = [g[::-1] for g in F]
    return DR._finish(V, F), edge


def _crown(rim, off, h, flat=0.0):
    """머리통을 덮는 모자 몸통: 위가 둥글고 도톰."""
    m, _ = CV.dome(rim, lambda t, az: off - 0.03 + h * _ss(t, 0.05, 0.75) - flat * _ss(t, 0.75, 1.0), nu=72, nv=24)
    CV._fix_winding_outward(m)
    return _norm(m.mesh())


def _corner(az, corners, p=1.0):
    """모서리에 가까운 정도 0~1 (양옆 모서리 사이 가운데가 0)."""
    az = az % (2 * math.pi)
    cs = sorted(c % (2 * math.pi) for c in corners)
    for i, a in enumerate(cs):
        b = cs[(i + 1) % len(cs)] + (2 * math.pi if i == len(cs) - 1 else 0)
        z = az if az >= a else az + 2 * math.pi
        if a <= z <= b:
            t = (z - a) / (b - a)
            d = 1 - abs(2 * t - 1)                                # 모서리까지 거리 (모서리는 둥글게)
            return (1 - (math.sqrt(d * d + 0.0625) - 0.25) / (math.sqrt(1.0625) - 0.25)) ** (2.0 * p)
    return 0.0


def tricorn(off, col="#27446E", top="#32568A", gold="#F2B63A", star="#FFE08A"):
    """해적왕의 낡은 삼각 모자: 앞·양 뒤가 접혀 선 챙, 금빛 테, 앞에 별 하나. [(메시, 색)]"""
    rim = CV.rim_line(*TRI_RIM)
    cs = [math.radians(a) for a in (78, 180, -78)]
    w = lambda az: _corner(az, cs)
    br, edge = _brim(rim, off, lambda a: 0.27 + 0.42 * w(a), lambda a: 0.44 - 0.2 * w(a), lambda a: 0.27 + 0.12 * w(a))
    zf = edge[0][2]                                              # 앞 챙 끝의 z
    yc = (edge[0][1] + TRI_RIM[0]) / 2 + 0.05
    st = GP.star(0, yc, 0.2, zf - 0.075, zf + 0.1, 0.5)
    V = np.array(st["verts"])
    V[:, 2] += (V[:, 1] - yc) * -0.12                            # 앞 챙 기울기에 맞춤
    band = CV.ring_band(rim, off + 0.045, h=0.1)
    CV._fix_winding_outward(band)
    return [(_crown(rim, off, 0.17), top), (br, col), (tube(edge, 0.05, True, 14), gold), (DR._finish(V, st["faces"]), star), (_norm(band.mesh()), col)]


def wide_hat(off, col="#24252C", band="#8E2B2B"):
    """선장의 넓은 검은 모자 (무늬 없음): 양옆이 살짝 들린 넓은 챙 + 높은 몸통 + 붉은 띠."""
    rim = CV.rim_line(*WIDE_RIM)
    s = lambda a: math.sin(a) ** 2
    br, _ = _brim(rim, off, lambda a: 0.44 + 0.26 * s(a), lambda a: 0.13 + 0.23 * s(a) ** 2, lambda a: 0.3 + 0.08 * s(a), th=0.085)
    b = CV.ring_band(rim, off + 0.06, h=0.3)
    CV._fix_winding_outward(b)
    return [(_crown(rim, off, 0.32, 0.08), col), (br, col), (_norm(b.mesh()), band)]


def bandana(off, col, dark):
    """머릿수건: 매끈한 천 + 이마 단 + 뒤 매듭과 두 꼬리."""
    rim = CV.rim_line(*BAND_RIM)
    b = CV.ring_band(rim, off + 0.045, h=0.15)
    CV._fix_winding_outward(b)
    z = 0.6 + off
    knot = DR.ball((0, 0.12, z + 0.1), (0.13, 0.11, 0.1), 24, 14)
    tails = [loft([(s * 0.03, 0.1, z + 0.12), (s * 0.14, 0.0, z + 0.17), (s * 0.2, -0.16, z + 0.17), (s * 0.24, -0.3, z + 0.13)], (0.05, 0.08, 0.095, 0.05), 14) for s in (-1, 1)]
    return [(_crown(rim, off + 0.03, -0.02), col), (_norm(b.mesh()), dark), (DR.join(knot, *tails), dark)]


HAT_FN = dict(tri=(TRI_RIM, tricorn), wide=(WIDE_RIM, wide_hat), band=(BAND_RIM, bandana))
_ghm, _gacc = DR.hair_mesh, DR.mesh_accessories


def hair_mesh(spec):
    h = spec.get("pkhat")
    if not h:
        return _ghm(spec)
    return CV.cut_hair(pk_hair.hair(spec["ng_hair"][0], spec["seed"]), CV.rim_line(*HAT_FN[h[0]][0]), 0.1)


def hat_off(spec):
    """모자가 머리카락을 뚫지 않는 거리 (모자 테 높이의 머리카락 기준. 뒤로 묶은 꽁지는 뺌)."""
    g = pk_hair.hair(spec["ng_hair"][0], spec["seed"])
    rim = CV.rim_line(*HAT_FN[spec["pkhat"][0]][0])
    V = np.array(g["verts"])
    az = np.arctan2(V[:, 0], -V[:, 2])
    lim = np.array([rim(a) for a in az])
    near = V[(V[:, 1] > lim - 0.03) & (V[:, 1] < lim + 0.12)]
    return float(np.percentile([pk_hair_sdf(v) for v in near], 99.5)) + 0.04


pk_hair_sdf = CV.sdf_head


def mesh_accessories(spec, hair_g=None):
    out = _gacc(spec)
    h = spec.get("pkhat")
    if h:
        out += [("Head", g, c, "grass") for g, c in HAT_FN[h[0]][1](max(0.09, min(0.13 if h[0] == "band" else 0.2, hat_off(spec))), *h[1:])]
    return out


DR.hair_mesh, DR.mesh_accessories = hair_mesh, mesh_accessories


# ------------------------------------------------------------------ 옷 부품
def coat(col, dark, gold, y0=-0.62):
    """긴 외투: 앞을 연 겉판 + 소매 + 넓은 접은 소매단 + 다리를 따라 움직이는 긴 자락."""
    return MU.open_shell(col) + MU.sleeves(col, dark, -0.5, 1.32, 0.3) + DR.skirt_tail(col, dark, y0) + \
        [("Torso", [(0, -0.72, 0, 2.18, 0.2, 1.4)], dark)]


def _open_neck(a):
    """앞이 트인 깃: 앞쪽은 몸통 속으로 내려가 숨어, 고개를 숙여도 수염을 뚫지 않음."""
    p = np.array(DR._neck_path(0.7, 0.58, 1.0, 1.1)(a), float)
    f = _ss(-p[2], 0.0, 0.42)                                    # 앞쪽 정도
    return p + np.array([0.0, -0.45 * f, 0.26 * f])


def coat_meshes(dark, gold, open_neck=False):
    """넓은 깃 + 큰 금빛 단추 4개."""
    path = _open_neck if open_neck else DR._neck_path(0.7, 0.58, 1.0, 1.1)
    return MU.flaps(dark, z=-0.74, x0=0.34) + [("Torso", BTN(s * 0.74, y, 0.135, -0.61), gold, "plain") for s in (-1, 1) for y in (0.26, -0.3)] + \
        [("Torso", lambda: DR.ring_tube(path, lambda a, b: (0.12, 0.15 + 0.05 * (0.5 - 0.5 * math.cos(a)))), dark, "plain")]


def towel(col, dark):
    """허리에 두른 흰 행주: 허리띠 + 오른 다리를 따라 움직이는 늘어진 천."""
    return [("Torso", [(0, -0.84, 0, 2.14, 0.26, 1.16)], col), ("Right Leg", [(0.1, 0.42, -0.62, 0.62, 0.96, 0.12)], col), ("Right Leg", [(0.1, -0.02, -0.63, 0.7, 0.14, 0.22)], dark)]


def knee(col, dark):
    """무릎에 감은 천."""
    return [("Left Leg", [(0, -0.24, 0, 1.16, 0.42, 1.16)], col), ("Left Leg", [(0, -0.24, 0, 1.26, 0.14, 1.26)], dark)]


def drops():
    """머리와 어깨에 맺힌 큰 물방울 (불투명)."""
    out = []
    for part, c, r in (("Head", (0.42, 0.4, -0.62), 0.08), ("Head", (-0.52, -0.12, -0.5), 0.085), ("Head", (0.62, -0.3, -0.42), 0.08), ("Torso", (-0.55, 0.25, -0.54), 0.12),
                       ("Torso", (0.5, -0.3, -0.54), 0.13)):
        m = loft([(c[0], c[1] + r * 1.7, c[2]), (c[0], c[1] + r * 0.9, c[2]), (c[0], c[1], c[2]), (c[0], c[1] - r * 0.3, c[2])], (r * 0.12, r * 0.55, r, r * 0.95), 18)
        out.append((part, (lambda m=m: m), "#8FD0F5", "grass"))
    return out


# ------------------------------------------------------------------ 업힌 할아버지 (모두 몸통에 붙음. 몸 뒤 = +z)
K = 0.9                                                        # 할아버지 머리 배율
HC = np.array([0.0, 2.64, 0.6])                              # 할아버지 머리 가운데: 마루 머리 바로 뒤 위
G_SKIN, SILVER = "#E9BE98", "#D5D9E2"
BEIGE, BEIGE_D, APRON, BOOT = "#DCC7A0", "#C2A97C", "#FAFAF6", "#6B4630"


def _turn(pts, yaw=0, roll=5):
    a, b = math.radians(yaw), math.radians(roll)
    Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    Rz = np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]])
    return np.array(pts, float) @ (Rz @ Ry).T


def _place(m, keep=False):
    V = _turn(np.array(m["verts"]) * K) + HC
    if not keep:
        return DR._finish(V, m["faces"])
    return dict(verts=[[round(float(v), 4) for v in p] for p in V], normals=[list(map(float, n)) for n in _turn(m["normals"])], uvs=m["uvs"], faces=m["faces"])


def _headblock(R=0.57, H=0.57, E=0.2, nu=48):
    """둥근 원통 머리."""
    prof = [(0.0, H)] + [(R - E + E * math.sin(q), H - E + E * math.cos(q)) for q in np.linspace(0, math.pi / 2, 8)] + \
           [(R - E + E * math.sin(q), -H + E + E * math.cos(q)) for q in np.linspace(math.pi / 2, math.pi, 8)] + [(0.0, -H)]
    V, F = [], []
    m = len(prof)
    for i in range(nu):
        a = 2 * math.pi * i / nu
        V += [(r * math.sin(a), y, -r * math.cos(a)) for r, y in prof]
    for i in range(nu):
        for j in range(m - 1):
            a, b, c, d = i * m + j, ((i + 1) % nu) * m + j, ((i + 1) % nu) * m + j + 1, i * m + j + 1
            F += [[a, b, c], [a, c, d]]
    f = F[2 * 8]
    if np.dot(np.cross(np.subtract(V[f[1]], V[f[0]]), np.subtract(V[f[2]], V[f[0]])), np.array(V[f[0]])) < 0:
        F = [g[::-1] for g in F]
    return DR._finish(V, F)


def _on_face(pts, r, R=0.572):
    """얼굴 곡면 위의 굵은 선. pts: (x, y)."""
    return tube([(x, y, -math.sqrt(R * R - x * x)) for x, y in pts], r)


def _arc(cx, cy, w, h, n=13):
    return [(cx + w * t, cy + h * (1 - t * t)) for t in np.linspace(-1, 1, n)]


def _block(p0, p1, w, h, r=0.09, up=(0, 1, 0), n=5):
    """p0 에서 p1 로 뻗은 둥근 모서리 네모 기둥 (폭 w, 두께 h). 다른 인물의 팔다리와 같은 네모난 모양."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0
    L = np.linalg.norm(d)
    d = d / L
    x = np.cross(np.array(up, float), d)
    x /= np.linalg.norm(x)
    M = np.stack([x, np.cross(d, x), d], 1)                    # 열: 폭, 두께, 길이 방향
    H = np.array([w, h, L]) / 2 - r
    q = np.linspace(0, math.pi / 2, n)
    az = [(k * math.pi / 2 + t, sx, sy) for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))) for t in q]
    el = [(t - math.pi / 2, -1) for t in q] + [(t, 1) for t in q]
    V, N, F, m = [], [], [], len(az)
    for e, sz in el:
        for t, sx, sy in az:
            v = np.array([math.cos(e) * math.cos(t), math.cos(e) * math.sin(t), math.sin(e)])
            V.append((p0 + p1) / 2 + M @ (np.array([sx, sy, sz]) * H + v * r))
            N.append(M @ v)
    for i in range(len(el) - 1):
        for j in range(m):
            p, k = i * m + j, i * m + (j + 1) % m
            F += [[p, k, k + m], [p, k + m, p + m]]
    t = (len(el) - 1) * m
    F += [[0, j + 1, j] for j in range(1, m - 1)] + [[t, t + j, t + j + 1] for j in range(1, m - 1)]
    return DR._finish(V, F, N)


def _limb(p0, p1, w, h, cut):
    """한 기둥을 cut 자리에서 나눠 (윗부분, 끝부분) 두 덩어리로. 끝부분은 살짝 커서 면이 겹치지 않음."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    c = p0 + (p1 - p0) * cut
    return _block(p0, p1 - (p1 - p0) * 0.08, w, h), _block(c, p1, w + 0.05, h + 0.05)


def gramp_back():
    """업힌 할아버지: 등 뒤에 똑바로 업혀 얼굴은 마루 머리 위로, 두 팔은 어깨 너머 앞으로, 두 다리는 허리 양옆 앞으로."""
    face = [_on_face(_arc(s * 0.2, 0.02, 0.105, 0.075), 0.026) for s in (-1, 1)] + [_on_face(_arc(s * 0.2, 0.225, 0.08, 0.025), 0.022) for s in (-1, 1)] + \
           [_on_face(_arc(0, -0.22, 0.09, -0.045), 0.024)]
    body = _block((0, 0.12, 1.24), (0, 2.1, 0.98), 1.9, 0.92, up=(0, 0, -1))
    arms = [_limb((s * 1.32, 1.72, 1.1), (s * 1.36, 1.3, -0.86), 0.62, 0.56, 0.8) for s in (-1, 1)]
    cuffs = [_block((s * 1.352, 1.42, -0.32), (s * 1.357, 1.386, -0.46), 0.71, 0.65, 0.05) for s in (-1, 1)]
    legs = [_limb((s * 1.02, 0.3, 1.0), (s * 1.42, -1.05, -0.84), 0.74, 0.72, 0.76) for s in (-1, 1)]
    return [("Torso", lambda: body, BEIGE, "grass"),
            ("Torso", lambda: DR.join(*[a[0] for a in arms]), BEIGE, "grass"), ("Torso", lambda: DR.join(*[a[1] for a in arms]), G_SKIN, "grass"),
            ("Torso", lambda: DR.join(*cuffs), BEIGE_D, "grass"),
            ("Torso", lambda: DR.join(*[a[0] for a in legs]), "#7A6248", "grass"), ("Torso", lambda: DR.join(*[a[1] for a in legs]), BOOT, "grass"),
            ("Torso", lambda: _place(_headblock()), G_SKIN, "grass"), ("Torso", lambda: _place(DR.join(*face)), "#1A171A", "grass"),
            ("Torso", lambda: _place(pk_hair.hair("silver_braid", 302), True), SILVER, "hair")]


# ------------------------------------------------------------------ 인물 정의
CREAM, CREAM_D, TEAL, BROWN, CLOTH, CLOTH_D = "#FBF0D9", "#E9D7B0", "#2F9C95", "#7A5236", "#FAFAF6", "#D9DDE3"
NAVY, NAVY_D, GOLD, RED, RED_D = "#2C4A78", "#203658", "#F2B63A", "#A8322F", "#7E2225"
M_SKIN, M_HAIR = "#F6CFA9", ("sea_tail", "#F2835D")
G_HAIR, Y_HAIR = ("silver_braid", SILVER), ("silver_braid", "#5A3828")


def hair_tie():
    """꽁지를 묶은 끈 (도톰한 고리)."""
    c = pk_hair.SEA_TIE
    return DR.ring_tube(lambda a: c + np.array([0.15 * math.sin(a), 0.03 * math.cos(a), 0.145 * math.cos(a)]), lambda a, b: (0.055, 0.07), 40, 14)


def maru(extra=(), hair=M_HAIR, **kw):
    ex = DR.cuffs(ARMS, 0.02, 0.24, CREAM_D, 1.18) + list(kw.pop("extras", ()))
    s = Q(M_SKIN, hair, 301, 0.88, ex, [("Torso", lambda: DR.ring_tube(DR._neck_path(0.64, 0.53, 0.96, 1.05), lambda a, b: (0.12, 0.11)), TEAL, "plain"), ("Head", hair_tie, TEAL, "grass")] + list(extra),
          ((-0.62, BROWN), (-0.72, shade_hex(BROWN)), (-0.9, "#4A3226"), (-2, "#2E2019")), 0.3, kind="stripe", main=CREAM, stripe=TEAL, belt=BROWN, sleeve=0.02)
    return dict(s, **kw)


def shade_hex(c, k=0.8):
    return "#%02X%02X%02X" % tuple(int(round(float(v) * k)) for v in hexc(c))


def coated(skin, hair, seed, height, col, dark, gold, inner, waist, pants, light=0.4, meshes=(), open_neck=False, **kw):
    s = Q(skin, hair, seed, height, coat(col, dark, gold), coat_meshes(dark, gold, open_neck) + list(meshes), ((-0.42, pants), (-0.9, "#4A3226"), (-2, "#2A1D17")), light,
          kind="cardi", main=col, inner=inner, waist=waist, arm=col, sleeve=-0.68)
    return dict(s, **kw)


def crew(skin, hair, seed, height, vest, shirt, pants, band, band_d, light=0.6, extras=(), sleeve=0.1, meshes=()):
    s = Q(skin, hair, seed, height, DR.cuffs(ARMS, sleeve, 0.2, shade_hex(shirt, 0.88), 1.16) + list(extras), meshes, ((-0.56, pants), (-0.9, "#4A3226"), (-2, "#2A1D17")), light,
          kind="vest", main=vest, inner=shirt, belt="#4A3226", arm=shirt, sleeve=sleeve)
    return dict(s, pkhat=("band", band, band_d))


def gramp(**kw):
    """요리사 옷: 가슴 앞치마까지만. 바지에는 흰 천을 두지 않음 (앞치마 아랫자락, 붕대 없음)."""
    bib = list(kw.pop("add", ())) + [("Torso", DR.CL.GM.apron(kw.pop("hem", -0.56), 0.5, 1.6), APRON), ("Torso", [(0, -0.24, -0.71, 0.84, 0.32, 0.06)], "#E4E2D8")]
    return dict(P(G_SKIN, G_HAIR, 302, height=1.0, extras=bib, light=0.2, kind="plain", main=BEIGE, trim=BEIGE_D, cuff=BEIGE_D, pants="#7A6248", shoe=BOOT, boot_y=-0.62), **kw)


def waist(col, top=-0.63):
    """앉은 장면용 바지 윗단: 다리 사이로 밝은 옷자락이 보이지 않게 몸통 맨 아래를 바지 색으로 감쌈."""
    return ("Torso", [(0, (top - 1.01) / 2, 0, 2.03, top + 1.01, 1.03)], col)


PK_CAST = {
    # 마루 15살 (주인공): 바람에 날리는 산호빛 주황 머리를 뒤로 짧게 묶음, 굵은 청록 줄무늬 옷, 걷은 소매
    "pk_maru": maru(),
    "pk_maru_sit": maru(extras=[waist(BROWN)]),
    "pk_maru_king": maru(pkhat=("tri",)),
    "pk_maru_carry": maru(extra=gramp_back()),
    # 요리사 할아버지 / 해적왕
    "pk_gramp": gramp(),
    "pk_gramp_sit": gramp(add=[waist("#7A6248", -0.46)], hem=-0.4),
    "pk_gramp_hat": gramp(pkhat=("tri",)),
    "pk_gramp_coat": coated(G_SKIN, G_HAIR, 302, 1.0, NAVY, NAVY_D, GOLD, BEIGE, BROWN, "#7A6248", 0.2, open_neck=True),
    "pk_gramp_king": coated(G_SKIN, G_HAIR, 302, 1.0, NAVY, NAVY_D, GOLD, BEIGE, BROWN, "#7A6248", 0.2, pkhat=("tri",), open_neck=True),
    "pk_king_young": coated("#EFC39C", Y_HAIR, 302, 1.04, NAVY, NAVY_D, GOLD, "#F4EBD6", BROWN, "#4B4A55", 0.6, pkhat=("tri",), open_neck=True),
    # 쇠수염 선장: 철사처럼 갈라진 검푸른 수염, 붉은 외투, 넓은 검은 모자, 굵은 눈썹
    "pk_cap": coated("#E2A982", ("wire_beard", "#34476B"), 303, 1.12, RED, RED_D, GOLD, "#EFE3CC", "#2B2A30", "#33343D", 0.6, pkhat=("wide",), open_neck=True,
                     meshes=[("Head", (lambda s=s: GP.brow(s, 0.235, 0.34, 0.125)), "#22304D", "grass") for s in (-1, 1)]),
    # 선원 3명: 땅딸막한 형 / 키 큰 마른 형 / 옆으로 묶은 누나
    "pk_crew0": crew("#D9A074", ("wire_beard", "#4A2F25"), 304, 0.92, "#6E7F4A", "#F1E4C8", "#4E5A73", "#C8443C", "#9C312D", extras=[("Torso", CV.belly(), "#6E7F4A")]),
    "pk_crew1": crew("#F0C8A2", ("short_salt", "#8A5A36"), 305, 1.1, "#8A5B3C", "#9FC4D6", "#5C4A3C", "#E0A43A", "#B9812A", sleeve=-0.4),
    "pk_crew2": crew("#C98F64", ("side_pony_front", "#3A2622"), 306, 0.98, "#5B4B86", "#F6EBD6", "#6A4A3A", "#3E8F6E", "#2D6E54"),
    # 다녀온 해적: 축 처진 젖은 머리, 큰 물방울
    "pk_wet": Q("#EDBE97", ("wet_droop", "#5E4636"), 307, 1.02, DR.cuffs(ARMS, -0.5, 0.2, "#5B7382", 1.14), drops(), ((-0.6, "#4A4338"), (-0.9, "#3A2A20"), (-2, "#241A14")), 0.6,
                kind="vest", main="#6B5A48", inner="#7E97A5", belt="#3A2A20", arm="#7E97A5"),
    # 해적왕의 옛 친구: 밝은 밀색 곱슬머리, 초록 조끼
    "pk_friend": Q("#F6D2AE", ("cloud_curl", "#E3BE7C"), 308, 1.0, DR.cuffs(ARMS, 0.0, 0.22, "#E9DDC4", 1.16), (), ((-0.6, "#6B5138"), (-0.9, "#4A3226"), (-2, "#2A1D17")), 0.3,
                   kind="vest", main="#3F8A55", inner="#FBF3E2", belt="#5A3C28", arm="#FBF3E2", sleeve=0.0),
}


# ------------------------------------------------------------------ 조립·검사
def build(eng, name):
    """업힌 할아버지의 머리카락에는 머릿결 텍스처를 입힘."""
    spec = PK_CAST[name]
    DR.build(eng, name, spec)
    f = os.path.join(eng, "assets", "avatars_classic", name, "avatar.json")
    av = json.load(open(f))
    for i, (_p, _m, _c, k) in enumerate(mesh_accessories(spec)):
        if k == "hair":
            next(a for a in av["accessories"] if a["id"] == "%s_m%d" % (name, i))["texture"] = "hair.png"
    json.dump(av, open(f, "w"))


def hair_dig(spec):
    """수염은 턱과 함께 깃 위로 내려오므로 빼고 봄. 옆 꽁지는 고개를 15도까지."""
    st, col = spec["ng_hair"]
    if st in ("silver_braid", "wire_beard"):
        return DR.hair_dig_check(dict(spec, ng_hair=(st + "0", col)))
    if st in ("low_twins", "side_pony_front"):
        return DR.hair_dig_check(spec, yaw=(-15, 0, 15), nod=(-6, 0, 6), tol=0.2)
    return DR.hair_dig_check(spec)


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(PK_CAST)
    if eng == "--check":
        nbad = 0
        for n in names:
            s = PK_CAST[n]
            for b in DR.check_gaps(s) + DR.mesh_check(n, s) + DR.side_check(s) + hair_dig(s):
                nbad += 1
                print(n, b)
        print("check:", len(names), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in names:
        build(eng, n)
