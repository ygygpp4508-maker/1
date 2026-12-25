# -*- coding: utf-8 -*-
"""36편 새 대본 "한 명이 가짜인 대피소" 새 인물. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK). 상표·글자 없음.
몸·옷 칠하기·검사와 옷 부품은 fk_cast(새봄·보리), fk_cast_b(대피소 사람들)를 불러 쓰고 고치지 않음.
- fk_sb_b : fk_sb 와 같은 차림의 맨발 새봄
- fk_nk   : 다른 대피소의 여덟 살 여자아이 (검은 단발, 분홍 머리핀, 하늘색 털옷)
- fk_n1~n3 : 다른 대피소 어른 남자,  fk_n4~n6 : 어른 여자
    python make_faces_rb.py <engine_root> fk:sb,extra
    python fk2_cast.py <engine_root> [name ...]   /   python fk2_cast.py --check [name ...]
"""
import math
import os
import sys
import types

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fk_cast_b as B  # noqa: E402
import fk_cast as A  # noqa: E402
import fk_hair  # noqa: E402
import fk_hair_b  # noqa: E402
import gp_hair  # noqa: E402
import kw_hair  # noqa: E402
import mu_hair  # noqa: E402
import wl_hair  # noqa: E402

PK, DR, MU, GP = A.PK, A.DR, A.MU, A.GP
Q, loft, prism, cloth, ARMS, LEGS, FUR = A.Q, A.loft, A.prism, A.cloth, A.ARMS, A.LEGS, A.FUR

# 두 묶음의 머리를 함께 찾는 창구 (같은 이름은 fk_hair 가 먼저)
_hair = types.ModuleType("fk2_hair")
_hair.__dict__.update({k: v for k, v in fk_hair.__dict__.items() if not k.startswith("__")})


def _pick(style, seed=1):
    for m in (fk_hair, gp_hair, mu_hair, wl_hair, kw_hair):
        if style in m.STYLES:
            return m.hair(style, seed)
    return fk_hair_b.hair(style, seed)


_hair.hair = _pick
DR.dr_hair = MU.mu_hair = GP.gp_hair = PK.pk_hair = _hair


# ------------------------------------------------------------------ 맨발
def _lump(c, r, e=0.6, nu=48, nv=32):
    g = DR.ball((0, 0, 0), 1.0, nu, nv)
    U = np.array(g["verts"])
    return DR._finish(np.sign(U) * np.abs(U) ** e * np.array(r) + np.array(c), g["faces"])


TOES = ((-0.33, 0.135, -0.86), (-0.1, 0.105, -0.87), (0.085, 0.098, -0.845), (0.255, 0.09, -0.805), (0.405, 0.082, -0.75))


def foot(s):
    """앞으로 나온 도톰한 발등 + 굵은 발가락 다섯 (엄지가 안쪽). s = 바깥쪽 방향."""
    g = DR.ball((0, 0, 0), 1.0, 64, 44)
    U = np.array(g["verts"])
    P = np.sign(U) * np.abs(U) ** 0.55 * np.array([0.475, 0.17, 0.46]) + np.array([0.0, -0.86, -0.4])
    k = np.clip((-0.3 - P[:, 2]) / 0.56, 0, 1)                    # 발끝으로 갈수록 낮아지는 발등
    P[:, 1] = -1.03 + (P[:, 1] + 1.03) * (1 - 0.42 * k)
    P[:, 2] += 0.09 * k * (P[:, 0] * s + 0.3)                      # 새끼발가락 쪽이 조금 짧음
    return DR.join(DR._finish(P, g["faces"]), *[_lump((s * x, -1.03 + r * 0.98, z + 0.045), (r * 1.02, r * 0.98, r * 1.9), 0.8) for x, r, z in TOES])


def sb_b():
    ms = A.jacket() + A.muffs() + A.braid_tie()
    for l, s in zip(LEGS, (-1, 1)):
        ms += [(l, (lambda s=s: foot(s)), A.SKIN_S, "plain"), (l, lambda: A.fur_ring(-0.55, 0.49, 0.49, 0.085, 0.0, 6.0, 0), A.PANTS, "grass")]
    return Q(A.SKIN_S, ("fk_wave", A.LILAC), 3601, 0.92, [], ms, ((-0.55, A.PANTS), (-2, "skin")), 0.45, kind="hoodie", main=A.TEAL, trim=A.TEAL, inner=A.TEAL, arm=A.TEAL, sleeve=-0.6)


# ------------------------------------------------------------------ 겨울 외투 부품
def coat(col, dark, fur, cells=None, puff=0.0, y0=-1.15, ys=(0.3, -0.25, -0.8), btn="#EBD9B0", k=1.0, sleeve=-0.5):
    """앞을 여민 도톰한 외투: 몸통 + 소매 + 앞단 + 단추 + 털 깃. cells 로 누빔·양털·민무늬."""
    c = lambda n: cells(n) if cells else (lambda u, v: (0, 0.0, 0.0))
    out = cloth("Torso", (col,), y0=y0, y1=1.04, size=lambda v: (1.06 + 0.05 * v, 0.68 + 0.11 * v), n=8, cells=c(4), puff=puff, nv=84 if puff else 50, m=260)
    for a, s in zip(ARMS, (0.0, 1.7)):
        out += cloth(a, (col,), y0=sleeve, y1=1.12, size=lambda v: (0.6 + 0.02 * v, 0.6 + 0.02 * v), n=4.5, cells=c(3), puff=puff * 0.9, nv=56)
        out.append((a, (lambda s=s: A.fur_ring(sleeve - 0.03, 0.53, 0.53, 0.125, s)), fur, "grass"))
    z = -0.86 - 0.75 * puff
    out.append(("Torso", lambda: prism([(-0.15, y0 + 0.07), (0.15, y0 + 0.07), (0.15, 0.86), (-0.15, 0.86)], z, -0.55), dark, "grass"))
    out += [("Torso", A.BTN(0, y, 0.095, z + 0.03), btn, "plain") for y in ys]
    return out + [("Torso", A.collar, fur, "grass")]


FLEECE = lambda n: A.fleece
QUILT = A.rows


def pin(col, y=0.4, a0=33, a1=55, r=0.715):
    """앞머리 옆에 꽂은 굵은 머리핀 (머리 바깥)."""
    P = [(r * math.sin(math.radians(a)), y + 0.05 * (a - a0) / (a1 - a0), -r * math.cos(math.radians(a))) for a in np.linspace(a0, a1, 16)]
    return [("Head", lambda: loft(P, [0.045 + 0.02 * math.sin(math.pi * i / 15) for i in range(16)], 16), col, "grass")]


def nk():
    S, SD = "#8CC9EA", "#63A9D2"
    bx, bm = A.boots("#D98BA0", FUR, -0.48)
    ms = coat(S, SD, "#FBF6EA", FLEECE, 0.08, y0=-1.0, ys=(0.3, -0.15, -0.6), btn="#F08BA8") + bm + pin("#F2709A")
    return Q("#FBDCC6", ("amber_bob", "#25232E"), 3621, 0.62, bx, ms, ((-0.48, "#5B6C93"), (-0.86, "#D98BA0"), (-2, A.SOLE)), 0.45, kind="hoodie", main=S, trim=S, inner=S, arm=S, sleeve=-0.6)


def folk(skin, hair, seed, h, col, dark, fur, pants, boot, light, cells=None, puff=0.0, extra=(), **kw):
    bx, bm = A.boots(boot, fur, -0.44)
    return Q(skin, hair, seed, h, bx, coat(col, dark, fur, cells, puff, **kw) + bm + list(extra), ((-0.44, pants), (-0.86, boot), (-2, "#3A2C25")), light, kind="hoodie", main=col, trim=col, inner=col, arm=col, sleeve=-0.6)


FK2_CAST = {
    "fk_sb_b": sb_b(), "fk_nk": nk(),
    "fk_n1": folk("#EDBE98", ("quiff_back", "#C9672C"), 3631, 1.08, "#D9A22B", "#B27F18", "#EFE3C8", "#4A4438", "#5E4632", 0.45, QUILT, 0.08),
    "fk_n2": folk("#C98F66", ("wl_shag", "#6E5138"), 3632, 1.12, "#565B66", "#3F434D", "#C9BBA4", "#2E3038", "#443830", 0.4, btn="#C9BBA4"),
    "fk_n3": folk("#F4D0B2", ("curtain_part", "#E6D08C"), 3633, 1.03, "#A97445", "#855630", "#F3E7D0", "#59677A", "#4B382C", 0.4, FLEECE, 0.08),
    "fk_n4": folk("#F8D8C2", ("wl_sweep", "#DDA244"), 3634, 0.97, "#E58FA8", "#C76C89", "#FBF3EA", "#6A5470", "#8A6150", 0.45, QUILT, 0.08),
    "fk_n5": folk("#EBC09C", ("tidy_tail", "#94816E"), 3635, 0.99, "#7CC7AE", "#54A48B", "#F6F0E0", "#3E5560", "#6B5443", 0.4),
    "fk_n6": folk("#D9A27C", ("peach_buns", "#A84F62"), 3636, 0.95, "#8E8B47", "#6C6A31", "#EADDBF", "#4A3B34", "#6A4A38", 0.4, FLEECE, 0.08),
}


def check(name):
    s = FK2_CAST[name]
    return list(DR.check_gaps(s)) + list(DR.mesh_check(name, s)) + list(DR.side_check(s)) + list(PK.hair_dig(s))


def build(eng, name):
    PK.PK_CAST = dict(PK.PK_CAST, **FK2_CAST)
    PK.build(eng, name)
    if "_sb" in name:
        A.dye(eng, name)


if __name__ == "__main__":
    eng = sys.argv[1]
    names = sys.argv[2:] or list(FK2_CAST)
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
