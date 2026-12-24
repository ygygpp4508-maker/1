# -*- coding: utf-8 -*-
"""31편 "무덤에서 깨어난 왕의 첫 출근" 주요 인물. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 왕조·편의점·게임·애니의 의상과 상징을 따르지 않음 (지어낸 노을국의 해와 산 무늬, 가게 상징은 작은 등불).
몸·옷 칠하기·검사는 pk_cast(28편)를 그대로 쓰고 나무 왕관, 짧은 망토, 가게 조끼, 앞치마만 더함.
    python make_faces_rb.py <engine_root> kw:king,nare,kong,extra
    python kw_cast.py <engine_root> [name ...]   /   python kw_cast.py --check [name ...]
다른 인물(그 딸들, 장군, 백성, 동네 사람)은 kw_cast_b.py.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pk_cast as PK  # noqa: E402
import kw_hair  # noqa: E402
from ng_hair import on_surface  # noqa: E402

DR, MU, CV, GP = PK.DR, PK.MU, PK.CV, PK.GP
Q, BTN, prism, tube, loft, smooth = PK.Q, PK.BTN, PK.prism, PK.tube, PK.loft, PK.smooth
ARMS, LEGS = PK.ARMS, PK.LEGS
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = kw_hair

SILVER, VIOLET = "#E9EAF4", "#A88BE0"
HAIR_BANDS = (SILVER, "#D8D1EF", "#C8B9EA", "#B8A1E5", VIOLET)     # 은백에서 보라로
NAVY, NAVY_D, GOLD, GOLD_L, TEAL = "#24305E", "#1A2347", "#E0AE3E", "#FFD766", "#1F6B70"
PLUM, PLUM_D, AMBER, AMBER_L, CREAM = "#6B3A5B", "#50294A", "#F2A531", "#FFD27A", "#FBF1DC"
WOOD, WOOD_D = "#8A5230", "#5F3620"
BROWN_HAIR = "#7A4A2E"
OCHRE, OCHRE_D, OLD_WHITE, FLAX = "#C48F3E", "#9E6F2A", "#F4EEDF", "#E6D6B0"


# ------------------------------------------------------------------ 왕관 (나무 / 금: 같은 모양)
def crown(col, dark, y0=0.64, R=0.37, th=0.075, c=(0.0, 0.03)):
    """정수리에 얹은 작은 왕관: 둥근 띠에서 나뭇잎 세 장이 솟음. 잎맥과 아래 테는 짙은 색."""
    leaf = [math.radians(a) for a in (-54, 0, 54)]
    w = math.radians(27)

    def top(a):
        a = (a + math.pi) % (2 * math.pi) - math.pi
        return 0.15 + max(0.3 * (1 - (abs(a - q) / w) ** 1.45) if abs(a - q) < w else 0.0 for q in leaf)

    nu, V, F = 240, [], []
    prof = [(-0.5, 0.0), (0.5, 0.0), (0.5, 0.35), (0.5, 0.7), (0.42, 0.95), (0.0, 1.0), (-0.42, 0.95), (-0.5, 0.7), (-0.5, 0.35)]
    m = len(prof)
    at = lambda a, r, y: np.array([c[0] + r * math.sin(a), y, c[1] - r * math.cos(a)])
    for i in range(nu):
        a = 2 * math.pi * i / nu
        V += [at(a, R + 0.10 * (t * top(a)) + q * th, y0 + t * top(a)) for q, t in prof]
    for i in range(nu):
        for j in range(m):
            p, q, r, s = i * m + j, ((i + 1) % nu) * m + j, ((i + 1) % nu) * m + (j + 1) % m, i * m + (j + 1) % m
            F += [[p, q, r], [p, r, s]]
    if sum(np.dot(V[f[0]], np.cross(V[f[1]], V[f[2]])) for f in F) < 0:
        F = [f[::-1] for f in F]
    rim = tube([at(a, R, y0 + 0.02) for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)], 0.088, True, 14)
    ribs = [loft([at(q, R + 0.045 + 0.1 * y, y0 + y) for y in (0.12, 0.2, 0.28, 0.35)], (0.02, 0.032, 0.03, 0.014), 12) for q in leaf]
    body = DR._finish(V, F)
    return [("Head", lambda: body, col, "grass"), ("Head", lambda: rim, dark, "grass"), ("Head", lambda: DR.join(*ribs), dark, "grass")]


# ------------------------------------------------------------------ 왕의 옷
def _tri(cx, y0, w, h, z0, z1):
    """산 하나 (봉우리를 조금 깎음)."""
    return prism([(cx - w / 2, y0), (cx + w / 2, y0), (cx + 0.05, y0 + h), (cx - 0.05, y0 + h)], z0, z1)


def king_sleeves(y0=-0.58):
    """넓은 소매. 몸통 쪽 면은 몸통 옆면(팔 가운데에서 0.5) 바로 앞에서 멈춰, 팔을 들 때 옷 앞면에 계단처럼 파고들지 않음."""
    out = []
    for a, s in zip(ARMS, (-1, 1)):
        out += [(a, [(s * 0.035, (0.94 + y0) / 2, 0, 1.06, 0.94 - y0, 1.13)], NAVY), (a, [(s * 0.06, y0, 0, 1.13, 0.24, 1.25)], GOLD)]
    return out


def robe():
    """발목 위까지 오는 긴 왕의 옷: 넓은 소매 + 다리를 따라 움직이는 자락 + 금빛 아랫단."""
    return king_sleeves() + DR.skirt_tail(NAVY, GOLD, -0.5) + [("Torso", [(0, 0.08, -0.5, 0.32, 0.88, 0.2)], GOLD)]


def robe_meshes(belt=True):
    """자락의 산 무늬, 금빛 목깃. belt: 허리의 해와 산 띠 무늬 (조끼를 입으면 가려져 뺌)."""
    ms = [("Torso", lambda: DR.ring_tube(DR._neck_path(0.66, 0.55, 1.0, 1.06), lambda a, b: (0.11, 0.1)), GOLD, "plain")]
    for l, sx in zip(LEGS, (-1, 1)):
        ms.append((l, (lambda sx=sx: DR.join(_tri(sx * 0.3 - 0.0, -0.42, 0.46, 0.4, -0.69, -0.52), _tri(-sx * 0.16, -0.42, 0.44, 0.27, -0.69, -0.52))), GOLD, "plain"))
    if belt:
        ms.append(("Torso", lambda: DR.join(*[_tri(s * x, -0.63, w, h, -0.72, -0.58) for s in (-1, 1) for x, w, h in ((0.44, 0.34, 0.22), (0.8, 0.3, 0.15))]), NAVY_D, "plain"))
        ms.append(("Torso", lambda: DR.disc(0, -0.5, 0.23, -0.75, -0.58, 40), GOLD_L, "plain"))
    return ms


SASH = [("Torso", [(0, -0.5, 0, 2.14, 0.34, 1.28)], GOLD)]


def cape():
    """어깨를 덮는 짧은 망토 + 금빛 아랫단. 팔 위쪽은 팔을 따라 움직임."""
    out = [("Torso", [(0, 0.55, 0, 2.12, 1.02, 1.3)], TEAL), ("Torso", [(0, 0.03, 0, 2.18, 0.16, 1.4)], GOLD)]
    for a in ARMS:
        out += [(a, [(0, 0.6, 0, 1.3, 0.94, 1.22)], TEAL), (a, [(0, 0.12, 0, 1.38, 0.16, 1.36)], GOLD)]
    return out


def clasp():
    """망토를 여민 작은 해 모양 단추."""
    return [("Torso", BTN(0, 0.72, 0.17, -0.67), GOLD_L, "plain")]


# ------------------------------------------------------------------ 가게 조끼 (왕과 나래가 같음)
def vest():
    return [("Torso", [(0, 0.07, 0.2, 2.04, 1.98, 0.9)], PLUM), ("Torso", [(0, -0.86, 0, 2.2, 0.18, 1.42)], AMBER)]


V_PTS = [(0.0, 0.3), (0.44, 1.05)]                              # 앞 목선


def vest_meshes(trim_top=V_PTS[1][1]):
    """앞판(V 목선) + 호박색 테두리 + 가슴의 작은 등불 그림 + 글자 없는 이름표."""
    (x0, y0), (x1, y1) = V_PTS
    front = prism([(x0, y0), (x1, y1), (1.015, y1), (1.015, -0.92), (-1.015, -0.92), (-1.015, y1), (-x1, y1)], -0.65, -0.2)
    k = (trim_top - y0) / (y1 - y0)
    trim = tube([(x1 * t, y0 - 0.02 + (y1 - y0) * abs(t), -0.645) for t in (-k, -k / 2, 0, k / 2, k)], 0.06, False, 14)
    ends = DR.join(*[tube([(s * x1 * k, trim_top - 0.02, -0.645), (s * x1 * (k + 0.03), trim_top + 0.02, -0.6), (s * x1 * (k + 0.05), trim_top + 0.02, -0.45)], 0.06, False, 14) for s in (-1, 1)])
    trim = DR.join(trim, ends)
    cx, cy = 0.28, 0.02
    glow = DR.disc(cx, cy, 0.235, -0.71, -0.6, 36)
    lamp = prism([(cx - 0.08, cy - 0.12), (cx + 0.08, cy - 0.12), (cx + 0.13, cy), (cx + 0.08, cy + 0.1), (cx - 0.08, cy + 0.1), (cx - 0.13, cy)], -0.755, -0.68)
    caps = DR.join(prism([(cx - 0.09, cy - 0.17), (cx + 0.09, cy - 0.17), (cx + 0.09, cy - 0.115), (cx - 0.09, cy - 0.115)], -0.8, -0.68),
                   prism([(cx - 0.1, cy + 0.095), (cx + 0.1, cy + 0.095), (cx + 0.04, cy + 0.175), (cx - 0.04, cy + 0.175)], -0.8, -0.68))
    tag = prism([(-0.48, -0.08), (-0.12, -0.08), (-0.12, 0.12), (-0.48, 0.12)], -0.71, -0.6)
    clip = prism([(-0.42, 0.08), (-0.18, 0.08), (-0.18, 0.17), (-0.42, 0.17)], -0.76, -0.6)
    return [("Torso", lambda: front, PLUM, "plain"), ("Torso", lambda: trim, AMBER, "plain"), ("Torso", lambda: glow, CREAM, "plain"), ("Torso", lambda: lamp, AMBER, "plain"),
            ("Torso", lambda: caps, PLUM_D, "plain"), ("Torso", lambda: tag, CREAM, "plain"), ("Torso", lambda: clip, AMBER, "plain")]


# ------------------------------------------------------------------ 나래 집안의 호박색 머리핀
def hairpin(az=38, y=0.4, off=0.115):
    """도톰한 막대 + 가운데 둥근 호박 구슬. kw_cast_b.pin 과 같은 모양·자리 (그 파일을 불러오면 머리 함수가 바뀌므로 옮겨 적음)."""
    pt = lambda a, yy, o: on_surface(np.array([math.sin(math.radians(a)), yy, -math.cos(math.radians(a))]), o)
    bar = loft([pt(az + 15 * t, y + 0.05 - 0.11 * t, off) for t in np.linspace(-1, 1, 9)], [0.05, 0.056, 0.058, 0.058, 0.058, 0.058, 0.058, 0.056, 0.05], 16)
    return [("Head", lambda: bar, "#F0A02C", "grass"), ("Head", lambda: DR.ball(pt(az, y + 0.05, off + 0.045), 0.092, 24, 16), AMBER_L, "grass")]


# ------------------------------------------------------------------ 인물 정의
def king(extras=(), meshes=(), belt=True):
    fall = [("Torso", (lambda b=b: kw_hair.king_fall(b)), c, "hair") for b, c in enumerate(HAIR_BANDS)]
    return DR.P("#F8DCC4", ("king_long", SILVER), 311, height=1.0, extras=robe() + (SASH if belt else []) + list(extras), meshes=robe_meshes(belt) + list(meshes) + fall,
                light=0.3, kind="robe", main=NAVY, trim=GOLD, inner=NAVY_D, belt=NAVY, pants=NAVY_D, shoe="#3B2A22", boot_y=-0.62)


def nare():
    ex = vest() + DR.cuffs(ARMS, -0.6, 0.2, "#EADBBB", 1.14)
    ms = MU.flaps(CREAM, z=-0.79, x0=0.05) + vest_meshes(0.86) + hairpin()
    return Q("#F9DAC0", ("amber_bob", BROWN_HAIR), 315, 0.94, ex, ms, ((-0.7, "#2D3A63"), (-0.86, "#F1ECE0"), (-2, "#C9C2B4")), 0.5, kind="vest", main=PLUM, inner=CREAM, belt="#2D3A63", arm=CREAM)


def kong():
    Y, YD, O, OD = "#E3AE2F", "#BC8A1C", "#F07F2C", "#CF6319"
    ex = [("Torso", [(0, -0.03, 0, 2.18, 1.9, 1.3)], Y), ("Torso", [(0, -0.98, 0, 2.08, 0.2, 1.2)], YD), ("Torso", [(0, -0.1, -0.68, 0.24, 1.7, 0.14)], YD)]
    ex += [("Torso", [(s * 0.6, -0.5, -0.67, 0.56, 0.4, 0.14)], YD) for s in (-1, 1)] + MU.sleeves(Y, YD, -0.72, 1.24, 0.2)
    muffler = lambda: DR.ring_tube(DR._neck_path(0.7, 0.62, 0.9, 1.02), lambda a, b: (0.17, 0.17))

    tail = lambda: prism([(0.24, 0.98), (0.54, 0.98), (0.62, 0.3), (0.62, 0.06), (0.24, 0.06), (0.24, 0.3)], -0.92, -0.78)
    band = lambda: prism([(0.2, 0.2), (0.66, 0.2), (0.66, 0.34), (0.2, 0.34)], -0.97, -0.74)
    return Q("#F6CFAE", ("bowl_sprout", "#2B2729"), 316, 0.62, ex, [("Torso", muffler, O, "plain"), ("Torso", tail, O, "grass"), ("Torso", band, OD, "grass")],
             ((-0.66, "#8D929C"), (-0.88, "#4E6FA8"), (-2, "#F1ECE0")), 0.8, kind="vest", main=Y, inner=Y, belt="#8D929C", arm=Y)


def maid():
    ex = MU.sleeves(OLD_WHITE, OCHRE, -0.42, 1.14, 0.2) + DR.skirt_tail(OCHRE, OCHRE_D, -0.52)
    ex += [("Torso", [(0, -0.72, 0, 2.12, 0.62, 1.2)], OCHRE), ("Torso", [(0, -0.5, 0, 2.18, 0.2, 1.34)], OCHRE_D), ("Torso", [(0, -0.8, -0.63, 1.5, 0.44, 0.16)], FLAX), ("Torso", [(0, 0.05, -0.5, 0.32, 0.94, 0.2)], OCHRE)]
    ex += [(l, [(-sx * 0.06, 0.28, -0.67, 0.76, 1.2, 0.14)], FLAX) for l, sx in zip(LEGS, (-1, 1))]
    e = kw_hair.BRAID_AX[-1]
    ms = [("Torso", kw_hair.low_braid, BROWN_HAIR, "hair"), ("Torso", lambda: DR.ball((e[0], e[1] + 0.0, e[2]), (0.165, 0.085, 0.16), 32, 16), AMBER, "grass")] + hairpin()
    ms += [("Torso", lambda: DR.ring_tube(DR._neck_path(0.64, 0.53, 1.0, 1.06), lambda a, b: (0.1, 0.09)), OCHRE, "plain")]
    return DR.P("#F6D2B4", ("amber_braid", BROWN_HAIR), 317, height=0.76, extras=ex, meshes=ms, light=0.5, kind="robe", main=OLD_WHITE, trim=OCHRE, inner=OLD_WHITE, belt=OCHRE_D,
                pants="#8E6528", shoe="#7A5A3C", boot_y=-0.72)


CLOAKED = dict(extras=cape(), meshes=clasp())
KW_CAST = {
    "kw_king_work": king(vest(), vest_meshes() + crown(WOOD, WOOD_D), belt=False),
    "kw_king": king(CLOAKED["extras"], CLOAKED["meshes"] + crown(WOOD, WOOD_D)),
    "kw_king_gold": king(CLOAKED["extras"], CLOAKED["meshes"] + crown("#F2C043", "#C98A1E")),
    "kw_king_past": king(),
    "kw_nare": nare(), "kw_kong": kong(), "kw_maid": maid(),
}


def build(eng, name, cast=None):
    """몸통에 붙은 긴 머리에도 머릿결 텍스처를 입힘 (PK.build)."""
    PK.PK_CAST = dict(PK.PK_CAST, **(cast or KW_CAST))
    PK.build(eng, name)


def mesh_check(name, spec):
    """긴 머리의 색 띠끼리는 같은 가닥을 길이로 나눈 것(면이 겹치지 않고 이어짐)이라 뺌."""
    return [b for b in DR.mesh_check(name, spec) if not (b[0] == "mesh_parallel" and b[4] in HAIR_BANDS and b[5] in HAIR_BANDS)]


def fall_check(spec):
    """몸통에 붙은 긴 머리가 옷 상자(망토·조끼·소매)와 0.02 안으로 닿는 꼭짓점. 어깨 위(머리 속 뿌리)는 뺌."""
    bad = []
    for part, m, _c, k in spec["meshes"]:
        if part != "Torso" or k != "hair":
            continue
        V = np.array(m()["verts"])
        for q, (cx, cy, cz, w, h, d) in DR._solids(spec):
            g = np.minimum.reduce([w / 2 - abs(V[:, 0] - cx), h / 2 - abs(V[:, 1] - cy), d / 2 - abs(V[:, 2] - cz)])
            if (g > -0.02).any():
                bad.append(("fall_touch", q, int((g > -0.02).sum()), round(float(g.max()), 3)))
    return bad


if __name__ == "__main__":
    names = sys.argv[2:] or list(KW_CAST)
    if sys.argv[1] == "--check":
        nbad = 0
        for n in names:
            s = KW_CAST[n]
            for b in DR.check_gaps(s) + mesh_check(n, s) + DR.side_check(s) + DR.hair_dig_check(s) + fall_check(s):
                nbad += 1
                print(n, b)
        print("check:", len(names), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in names:
        build(sys.argv[1], n)
