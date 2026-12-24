# -*- coding: utf-8 -*-
"""31편 "무덤에서 깨어난 왕의 첫 출근" 인물 둘째 묶음: 우직 장군, 부엌지기의 두 후손, 천 년 전 백성 3명, 요즘 동네 사람 5명.
완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK). 실제 게임·애니·영화의 인물·로고·의상, 실제 왕조의 문양·갑옷을 따르지 않음.

pk_cast(28편)의 몸·옷 칠하기·모자 틀·검사를 그대로 쓰고, 청동 갑옷, 호박 머리핀, 누더기 천, 안전모만 더함. 머리는 kw_hair_b.
표정은 새로 리빌딩한 세트만 (make_faces_rb.py):
    python make_faces_rb.py <engine_root> kw:extra
    python kw_cast_b.py <engine_root> [name ...]
    python kw_cast_b.py --check [name ...]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pk_cast as PK  # noqa: E402
import kw_hair_b  # noqa: E402

GP, DR, MU, CV, CL = PK.GP, PK.DR, PK.MU, PK.CV, PK.DR.CL
P, Q, BTN, prism, loft, smooth, tube, shade_hex = PK.P, PK.Q, PK.BTN, PK.prism, PK.loft, PK.smooth, PK.tube, PK.shade_hex
ARMS, LEGS, _ss = PK.ARMS, PK.LEGS, PK._ss
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = kw_hair_b

BRONZE, BRONZE_HI, BRONZE_DK = "#B5793A", "#DDA85C", "#7F5227"
FUR, CLOTH, LEATHER = "#A88660", "#7C3B34", "#4A3024"
AMBER, AMBER_HI, MAID_HAIR = "#F0A02C", "#FFD27A", "#7A4A2E"


# ------------------------------------------------------------------ 메시 부품
def _barrel(rows, nu=96, p=7.0):
    """둥근 네모 단면(초타원)을 쌓아 만든 닫힌 몸통 껍데기. rows: (y, x 반지름, z 반지름) 아래에서 위로."""
    V, F = [], []
    for y, rx, rz in rows:
        for i in range(nu):
            a = 2 * math.pi * i / nu
            s, c = math.sin(a), -math.cos(a)
            V.append((rx * math.copysign(abs(s) ** (2 / p), s), y, rz * math.copysign(abs(c) ** (2 / p), c)))
    n = len(rows)
    for j in range(n - 1):
        for i in range(nu):
            a, b = j * nu + i, j * nu + (i + 1) % nu
            F += [[a, b, b + nu], [a, b + nu, a + nu]]
    for j in (0, n - 1):
        m = len(V)
        V.append((0.0, rows[j][0], 0.0))
        for i in range(nu):
            a, b = j * nu + i, j * nu + (i + 1) % nu
            F.append([b, a, m] if j == 0 else [a, b, m])
    W = np.array(V)
    if sum(np.dot(W[f[0]], np.cross(W[f[1]], W[f[2]])) for f in F) < 0:
        F = [f[::-1] for f in F]
    return DR._finish(V, F)


def breastplate():
    """가슴과 배를 감싸는 둥근 청동 갑옷 (모서리를 굴림)."""
    return _barrel([(-0.7, 0.88, 0.4), (-0.7, 1.05, 0.71), (-0.62, 1.07, 0.76), (-0.3, 1.07, 0.85), (0.1, 1.07, 0.88), (0.45, 1.07, 0.85), (0.72, 1.07, 0.76), (0.84, 1.06, 0.7), (0.84, 0.88, 0.4)])


def plate_bands():
    """배 부분의 굵은 청동 띠 두 줄."""
    f = lambda y, z: _barrel([(y - 0.11, 1.02, z - 0.04), (y - 0.08, 1.09, z + 0.02), (y, 1.095, z + 0.04), (y + 0.08, 1.09, z + 0.02), (y + 0.11, 1.02, z - 0.04)])
    return DR.join(f(-0.2, 0.9), f(-0.52, 0.85))


def _disc(cx, cy, r, z0, z1, e=0.03, nu=44):
    """모서리를 굴린 원판 (z0 = 앞, z1 = 뒤)."""
    prof = [(0.0, z0), (r - e, z0), (r, z0 + e), (r, z1), (0.0, z1)]
    V, F, m = [], [], len(prof)
    for i in range(nu):
        a = 2 * math.pi * i / nu
        V += [(cx + max(q, 0.002) * math.cos(a), cy + max(q, 0.002) * math.sin(a), z) for q, z in prof]
    for i in range(nu):
        for j in range(m - 1):
            a, b = i * m + j, ((i + 1) % nu) * m + j
            F += [[a, b, b + 1], [a, b + 1, a + 1]]
    W = np.array(V)
    if sum(np.dot(W[f[0]], np.cross(W[f[1]], W[f[2]])) for f in F) < 0:
        F = [f[::-1] for f in F]
    return DR._finish(V, F)


def shoulder(sx):
    """어깨 갑옷: 팔을 따라 움직이는 둥근 청동 덮개."""
    return _barrel([(0.3, 0.45, 0.45), (0.3, 0.6, 0.62), (0.4, 0.64, 0.67), (0.68, 0.65, 0.68), (0.9, 0.62, 0.65), (1.05, 0.56, 0.58), (1.15, 0.44, 0.46), (1.2, 0.28, 0.3), (1.215, 0.1, 0.1)], p=5.0)


def shoulder_rim(sx):
    """어깨 갑옷 아랫단의 굵은 띠."""
    return _barrel([(0.2, 0.5, 0.5), (0.2, 0.66, 0.69), (0.25, 0.71, 0.74), (0.38, 0.71, 0.74), (0.43, 0.66, 0.69), (0.43, 0.5, 0.5)], p=5.0)


def fur():
    """어깨까지 넓게 덮는 두툼한 털 깃 (굵은 굴곡만, 잔털 없음)."""
    def rad(a, b):
        k = 1 + 0.085 * math.sin(13 * a + 2 * math.sin(b)) + 0.055 * math.sin(3 * b + 5 * a)
        return 0.25 * k, 0.23 * k
    return DR.ring_tube(DR._neck_path(0.92, 0.8, 0.84, 1.1), rad, nu=130, nv=22)


def pin(az=38, y=0.4, off=0.115):
    """호박색 머리핀: 도톰한 막대 + 가운데 둥근 호박 구슬. (막대, 구슬)"""
    from ng_hair import on_surface
    pt = lambda a, yy, o: on_surface(np.array([math.sin(math.radians(a)), yy, -math.cos(math.radians(a))]), o)
    bar = loft([pt(az + 15 * t, y + 0.05 - 0.11 * t, off) for t in np.linspace(-1, 1, 9)], [0.05, 0.056, 0.058, 0.058, 0.058, 0.058, 0.058, 0.056, 0.05], 16)
    return bar, DR.ball(pt(az, y + 0.05, off + 0.045), 0.092, 24, 16)


def pins(**k):
    return [("Head", (lambda i=i: pin(**k)[i]), c, "grass") for i, c in enumerate((AMBER, AMBER_HI))]


def specs():
    """입과 눈썹을 가리지 않는 작은 둥근 안경 (렌즈 면 없음)."""
    keep = MU.GX, MU.GY, MU.GR_
    MU.GX, MU.GY, MU.GR_ = 0.232, 0.035, 0.19
    try:
        return MU.glasses()
    finally:
        MU.GX, MU.GY, MU.GR_ = keep


def rope():
    """허리에 묶은 굵은 새끼줄 매듭과 늘어진 끝."""
    k = DR.ball((0.22, -0.54, -0.68), (0.13, 0.12, 0.1), 22, 14)
    t = [loft(smooth([(0.22, -0.56, -0.69), (0.22 + s * 0.07, -0.74, -0.71), (0.22 + s * 0.1, -0.92, -0.7)], 10), [0.055] * 10, 12) for s in (-1, 1)]
    return DR.join(k, *t)


HELM_RIM = (0.42, 0.12, -0.12)


def helmet(off, col, band, visor):
    """배달용 둥근 안전모 (무늬·글자 없음): 도톰한 모자 + 굵은 테 + 짧은 챙."""
    rim = CV.rim_line(*HELM_RIM)
    b = CV.ring_band(lambda a: rim(a) + 0.09, off + 0.1, h=0.13)
    CV._fix_winding_outward(b)
    w = lambda a: _ss(math.cos(a), 0.25, 0.75)
    br, _ = PK._brim(rim, off + 0.11, lambda a: 0.08 + 0.22 * w(a), lambda a: 0.02 * w(a), lambda a: 0.03 + 0.12 * w(a), th=0.07)
    return [(PK._crown(rim, off + 0.05, 0.1), col), (br, visor), (PK._norm(b.mesh()), band)]


PK.HAT_FN["helm"] = (HELM_RIM, helmet)


# ------------------------------------------------------------------ 옷 부품
def patches(*q):
    """기운 천 조각: (부위, x, y, 폭, 높이, 색) 앞면."""
    return [(p, [(x, y, -0.58 if p in LEGS else -0.5, w, h, 0.2)], c) for p, x, y, w, h, c in q]


def rag_skirt(col, hem, y0=(-0.3, -0.42)):
    """좌우 길이가 다른 해진 자락 (다리를 따라 움직임)."""
    out = []
    for i in (0, 1):
        out += DR.skirt_tail(col, hem, y0[i])[2 * i:2 * i + 2]
    return out


def robe(skin, hair, seed, height, main, trim, inner, belt, pants, shoe, extras=(), meshes=(), light=0.4, cuff=None, boot_y=-0.76, **kw):
    return P(skin, hair, seed, height=height, extras=list(extras), meshes=list(meshes), light=light, kind="robe", main=main, trim=trim, inner=inner, belt=belt,
             cuff=cuff or trim, pants=pants, shoe=shoe, boot_y=boot_y, **kw)


def general():
    ex = [("Torso", [(0, -0.86, 0, 2.2, 0.24, 1.32)], LEATHER)] + DR.skirt_tail(CLOTH, BRONZE_DK, -0.2)
    for l, sx in zip(LEGS, (-1, 1)):                                    # 허벅지 청동 판 + 청동 장화
        ex += [(l, [(sx * 0.07, 0.36, -0.7, 0.8, 0.74, 0.16)], BRONZE), (l, [(sx * 0.07, 0.36, -0.8, 0.34, 0.5, 0.12)], BRONZE_HI)]
        ex += [(l, [(0, -0.62, 0, 1.14, 0.42, 1.14)], BRONZE), (l, [(0, -0.4, 0, 1.24, 0.16, 1.24)], BRONZE_DK)]
    for a in ARMS:                                                       # 팔 보호대
        ex += [(a, [(0, -0.34, 0, 1.18, 0.5, 1.18)], BRONZE), (a, [(0, -0.1, 0, 1.28, 0.14, 1.28)], BRONZE_DK), (a, [(0, -0.58, 0, 1.28, 0.14, 1.28)], BRONZE_DK)]
    me = [("Torso", breastplate, BRONZE, "grass"), ("Torso", plate_bands, BRONZE_DK, "grass"), ("Torso", fur, FUR, "grass"),
          ("Torso", lambda: _disc(0, 0.33, 0.3, -1.0, -0.8), BRONZE_HI, "grass"), ("Torso", lambda: _disc(0, 0.33, 0.16, -1.08, -0.9), BRONZE_DK, "grass"),
          ("Torso", lambda: _disc(0, -0.86, 0.19, -0.8, -0.6), BRONZE_HI, "grass")]
    for a, sx in zip(ARMS, (-1, 1)):
        me += [(a, (lambda sx=sx: shoulder(sx)), BRONZE, "grass"), (a, (lambda sx=sx: shoulder_rim(sx)), BRONZE_DK, "grass")]
    return Q("#E0A67C", ("gen_tie", "#8B7565"), 331, 1.10, ex, me, ((-0.4, "#4F3A30"), (-0.9, LEATHER), (-2, "#2A1B15")), 0.6,
             kind="old", main=CLOTH, belt=LEATHER, arm=CLOTH, sleeve=-0.72)


INDIGO, INDIGO_D, IVORY = "#3F5F9C", "#2C4474", "#F4ECD8"

KW_CAST_B = {
    # 우직 장군: 덩치 큰 체형, 뒤로 묶은 회갈색 머리와 짧은 수염, 청동 갑옷, 털 깃
    "kw_gen": general(),
    # 둘째 딸 (옛 쪽빛 긴 옷): 낮은 쪽머리 + 호박색 머리핀
    "kw_maid2": robe("#F6D3B3", ("maid_low", MAID_HAIR), 332, 0.92, INDIGO, IVORY, IVORY, INDIGO_D, INDIGO_D, "#4A3024",
                     DR.skirt_tail(INDIGO, INDIGO_D, -0.62) + DR.cuffs(ARMS, -0.56, 0.2, IVORY, 1.16) + [("Torso", [(0, -0.54, 0, 2.14, 0.28, 1.24)], INDIGO_D)], pins()),
    # 셋째 딸 (백 년 전쯤): 앞머리 있는 올림머리 + 호박색 머리핀, 이끼색 원피스에 크림색 앞치마
    "kw_maid3": P("#F6D3B3", ("bun_fringe", MAID_HAIR), 333, height=0.94,
                  extras=DR.skirt_tail("#5F7F5C", "#47644A", -0.5) + CL.apron(IVORY, "#E2D5B8")[:2] + [(l, [(0, 0.42, -0.6, 0.94, 0.96, 0.24)], IVORY) for l in LEGS] +
                  DR.cuffs(ARMS, -0.56, 0.2, IVORY, 1.16),
                  meshes=[("Torso", lambda: DR.ring_tube(DR._neck_path(0.64, 0.53, 0.96, 1.05), lambda a, b: (0.12, 0.12)), IVORY, "plain")] + pins(), light=0.4, kind="plain", main="#5F7F5C", trim="#47644A", cuff=IVORY, pants="#5A4436", shoe="#3E2A20", boot_y=-0.7),
    # 천 년 전 굶주린 백성: 할아버지 / 아주머니 / 아이
    "kw_poor0": robe("#DDAE86", ("dad_beard", "#C2BDB4"), 334, 0.94, "#A08D72", "#7E6C55", "#C9B794", "#6A5540", "#75654F", "#5C4634",
                     rag_skirt("#A08D72", "#7E6C55") + [("Torso", [(0, -0.54, 0, 2.14, 0.2, 1.14)], "#C4A05E")] +
                     patches(("Torso", 0.56, 0.22, 0.5, 0.46, "#6F7F86"), ("Left Leg", -0.1, 0.42, 0.44, 0.42, "#B9774F")), [("Torso", rope, "#C4A05E", "grass")]),
    "kw_poor1": dict(robe("#E3B48C", ("soft_bun", "#4E3B30"), 335, 0.92, "#8C6E5E", "#6B5146", "#CDBB9B", "#54423A", "#6B5146", "#4F3B2E",
                          rag_skirt("#75695C", "#5A5047", (-0.5, -0.4)) + [("Torso", [(0, -0.54, 0, 2.14, 0.2, 1.14)], "#54423A")] +
                          patches(("Torso", -0.55, -0.05, 0.48, 0.44, "#A9936C"), ("Right Leg", 0.1, 0.3, 0.46, 0.4, "#8A9A7A"))), pkhat=("band", "#BFB196", "#9C8E74")),
    "kw_poor2": robe("#E9BC95", ("wet_droop", "#5D4534"), 336, 0.66, "#93855F", "#73673F", "#CDBB9B", "#5F4B38", "#84755A", "#E9BC95",
                     rag_skirt("#93855F", "#73673F", (0.12, 0.0)) + [("Torso", [(0, -0.54, 0, 2.14, 0.2, 1.14)], "#C4A05E")] +
                     patches(("Torso", 0.5, 0.1, 0.52, 0.48, "#A8604A")), [("Torso", rope, "#C4A05E", "grass")], boot_y=-0.8),
    # 요즘 동네 사람: 할머니(누빔 조끼, 안경) / 배달원 아저씨 / 학생 / 야근한 회사원 / 엄마
    "kw_ppl0": Q("#F0CBA9", ("perm_round", "#CFCDD0"), 341, 0.84,
                 [("Torso", [(0, y, 0, 2.12 + 0.02 * i, 0.56, 1.24 + 0.1 * (i % 2))], c) for i, (y, c) in enumerate(((0.6, "#5E8C7A"), (0.02, "#6E9C8A"), (-0.56, "#5E8C7A")))] + DR.cuffs(ARMS, -0.56, 0.2, "#E3CBA8", 1.14),
                 [("Head", specs, "#7A4038", "grass"), ("Torso", lambda: DR.ring_tube(DR._neck_path(0.66, 0.55, 1.0, 1.06), lambda a, b: (0.13, 0.12)), "#F3E3C6", "plain")],
                 ((-0.74, "#8A5570"), (-0.9, "#EDE6DA"), (-2, "#B9AFA2")), 0.3, kind="hoodie", main="#F3E3C6", trim="#F3E3C6", inner="#F3E3C6", arm="#F3E3C6"),
    "kw_ppl1": dict(Q("#DFA67B", ("short_salt", "#3A2C27"), 342, 1.03,
                      [("Torso", [(0, 0.0, 0, 2.12, 2.04, 1.16)], "#2F6DB0"), ("Torso", [(0, -0.12, 0, 2.2, 0.26, 1.26)], "#F1EBDC"), ("Torso", [(0, -0.98, 0, 2.2, 0.2, 1.26)], "#234F82")] +
                      [(a, [(0, 0.2, 0, 1.12, 1.5, 1.12)], "#2F6DB0") for a in ARMS] + DR.cuffs(ARMS, -0.02, 0.22, "#F1EBDC", 1.22) + DR.cuffs(ARMS, -0.74, 0.3, "#33363F", 1.2),
                      [("Torso", lambda: DR.ring_tube(DR._neck_path(0.68, 0.57, 1.02, 1.08), lambda a, b: (0.13, 0.14)), "#234F82", "plain")],
                      ((-0.62, "#3A3F4C"), (-0.9, "#2A2C34"), (-2, "#1B1C22")), 0.6, kind="old", main="#2F6DB0", belt="#234F82", arm="#2F6DB0", sleeve=-0.72), pkhat=("helm", "#F1EBDC", "#2F6DB0", "#33363F")),
    "kw_ppl2": Q("#F5D2B0", ("soft_fringe", "#2F2A33"), 343, 0.90, DR.cuffs(ARMS, -0.58, 0.2, "#C4573F", 1.14) + [("Torso", [(0, -0.46, -0.53, 1.1, 0.44, 0.24)], "#C4573F")] +
                 [("Torso", CV.backpack(), "#3E4F78"), ("Torso", CV.backpack_pocket(), "#2F3C5E"), ("Torso", CV.pack_straps(), "#2F3C5E")],
                 [("Torso", lambda: DR.ring_tube(DR._neck_path(0.7, 0.57, 0.98, 1.0), lambda a, b: (0.15, 0.17)), "#C4573F", "plain")],
                 ((-0.72, "#6C7280"), (-0.88, "#F3F1EA"), (-2, "#CFCBC0")), 0.6, kind="old", main="#DB6E52", belt="#C4573F", arm="#DB6E52", sleeve=-0.7),
    "kw_ppl3": P("#EFC6A0", ("curtain_part", "#2E2622"), 344, height=1.0, extras=DR.cuffs(ARMS, -0.64, 0.16, "#F7F7FA", 1.12),
                 meshes=MU.flaps("#F7F7FA", z=-0.66, x0=0.12) + [("Torso", lambda: prism([(-0.1, 0.5), (0.13, 0.5), (0.26, -0.22), (0.1, -0.42), (-0.07, -0.26)], -0.62, -0.47), "#8E4A5C", "plain"),
                                                             ("Torso", lambda: prism([(-0.13, 0.7), (0.16, 0.7), (0.12, 0.44), (-0.09, 0.44)], -0.76, -0.47), "#6E3646", "plain"), ("Head", specs, "#2B2B33", "grass")],
                 light=0.7, kind="suit", main="#6E7482", trim="#565B68", inner="#F7F7FA", cuff="#F7F7FA", pants="#565B68", shoe="#3A2C25", boot_y=-0.8),
    "kw_ppl4": Q("#F8D8BC", ("tidy_tail", "#8A4B34"), 345, 0.95, MU.open_shell("#E58E7A") + MU.sleeves("#E58E7A", "#C9705E", -0.55, 1.16, 0.2) + DR.skirt_tail("#4E6E96", "#3C587C", -0.56),
                 [("Torso", BTN(-0.62, y, 0.1, -0.66), "#FFF3DE", "plain") for y in (0.4, -0.1, -0.6)], ((-0.6, "#4E6E96"), (-0.76, "skin"), (-2, "#8C5A3C")), 0.4,
                 kind="cardi", main="#E58E7A", inner="#FBF3E4", waist="#3C587C", arm="#E58E7A", sleeve=-0.62),
}
PK.PK_CAST.update(KW_CAST_B)


def build(eng, name):
    PK.build(eng, name)


def hair_dig(s):
    st, col = s["ng_hair"]
    return DR.hair_dig_check(dict(s, ng_hair=(st + "0", col))) if st == "gen_tie" else PK.hair_dig(s)


def check(name):
    s = KW_CAST_B[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(hair_dig(s))


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(KW_CAST_B)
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
