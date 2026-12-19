# -*- coding: utf-8 -*-
"""10편 "F급 쓰레기 지팡이가 태초의 지팡이였다" 인물 (전부 자체 디자인).

몸은 기존 블록 몸, 옷은 마법사 로브(wizard_color 가 픽셀마다 칠함 + 아랫자락/소매/후드/망토 블록),
머리는 9편 ng_hair 의 머릿결 메시 + 결 텍스처, 얼굴은 make_faces_wz 의 현실감 표정(wz_*).

    python wizard_cast.py <engine_root> [name ...]
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_cast as MC  # noqa: E402
import ng_hair  # noqa: E402
import wz_hair  # noqa: E402
from sanjigi_cast import robe_skirt, robe_sleeve  # noqa: E402

hexc = MC.hexc


def shade(c, k):
    return np.clip(c * k, 0, 255)


def wizard_color(part, p, n, spec):
    w = spec.get("wiz")
    if not w:
        return None
    x, y, z = p
    front = n[2] < -0.5
    base, trim, inner = hexc(w["robe"]), hexc(w["trim"]), hexc(w.get("inner", "#E8E2D4"))
    sash = hexc(w.get("sash", w["trim"]))
    if part == "Torso":
        c = base.copy()
        if front:
            v = 0.12 + (y - 0.2) * 0.45 if y > 0.2 else 0.12
            if abs(x) < v:
                c = inner                                         # V 넥 안쪽 셔츠
            elif abs(x) < v + 0.09:
                c = trim                                          # 앞섶 테두리
            if w.get("emblem") and 0.15 < y < 0.55 and 0.35 < x < 0.7:
                c = trim if (int((x - 0.35) * 30) + int((y - 0.15) * 30)) % 3 == 0 else c   # 가슴 자수
        if -0.55 < y < -0.32:
            c = sash                                              # 허리띠
            if front and abs(x) < 0.12:
                c = shade(sash, 0.7)
        if w.get("patch") and n[2] < -0.5 and -0.9 < y < -0.6 and -0.75 < x < -0.4:
            c = hexc(w["patch"])                                  # 기운 자국 (리안)
        return c
    if part in ("Left Arm", "Right Arm"):
        if y < -0.7 and not w.get("long_sleeve"):
            return hexc(spec["skin"])                             # 손
        c = base.copy()
        if w.get("long_sleeve") and y < -0.62:
            c = shade(base, 0.92)                                 # 손등까지 덮은 소매 (5살 리안)
        return c
    if part in ("Left Leg", "Right Leg"):
        if y < -0.7:
            return hexc(w.get("shoes", "#3a2a20"))
        return shade(base, 0.85)
    return None


_k = MC.kingdom_color


def _color(part, p, n, spec):
    c = wizard_color(part, p, n, spec)
    if c is not None:
        return c
    return _k(part, p, n, spec)


MC.kingdom_color = _color


def hood_back():
    """등 뒤로 내린 후드 (몸통 좌표)."""
    return [(0, 0.95, 0.62, 1.5, 0.35, 0.3), (0, 0.65, 0.72, 1.2, 0.5, 0.14), (0, 0.38, 0.74, 0.7, 0.3, 0.1)]


def cape(length=2.6):
    """세라핀의 짧은 망토 (몸통 좌표)."""
    return [(0, 1.0 - length / 2, 0.62, 2.1, length, 0.08), (0, 0.98, 0.2, 2.16, 0.12, 0.86)]


def cape_trim(length=2.6):
    return [(0, 1.0 - length + 0.06, 0.67, 2.12, 0.1, 0.04), (-1.03, 1.0 - length / 2, 0.62, 0.06, length, 0.1),
            (1.03, 1.0 - length / 2, 0.62, 0.06, length, 0.1)]


def clasp():
    return [(-0.62, 0.86, -0.53, 0.16, 0.16, 0.06), (0.62, 0.86, -0.53, 0.16, 0.16, 0.06)]


def glasses_mesh():
    """원로 마법사의 둥근 금테 안경 (매끈한 고리 메시, 머리 좌표)."""
    import math
    V, N, F = [], [], []

    def ring(cx, cy, cz, R, r, axis="z", seg=32, rs=8):
        o = len(V)
        for i in range(seg):
            a = 2 * math.pi * i / seg
            for j in range(rs):
                b = 2 * math.pi * j / rs
                if axis == "z":
                    nx, ny, nz = math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)
                    V.append([cx + (R + r * math.cos(b)) * math.cos(a), cy + (R + r * math.cos(b)) * math.sin(a),
                              cz + r * math.sin(b)])
                N.append([nx, ny, nz])
        for i in range(seg):
            for j in range(rs):
                a, b = o + i * rs + j, o + ((i + 1) % seg) * rs + j
                c, d = o + ((i + 1) % seg) * rs + (j + 1) % rs, o + i * rs + (j + 1) % rs
                F.extend([[a, b, c], [a, c, d]])

    def bar(p0, p1, r=0.018, rs=8):
        o = len(V)
        import numpy as _np
        p0, p1 = _np.array(p0, float), _np.array(p1, float)
        d = (p1 - p0) / _np.linalg.norm(p1 - p0)
        u = _np.cross(d, [0, 1, 0]) if abs(d[1]) < 0.9 else _np.cross(d, [1, 0, 0])
        u /= _np.linalg.norm(u)
        v = _np.cross(d, u)
        for p in (p0, p1):
            for j in range(rs):
                b = 2 * math.pi * j / rs
                nn = u * math.cos(b) + v * math.sin(b)
                V.append(list(p + nn * r))
                N.append(list(nn))
        for j in range(rs):
            a, b = o + j, o + (j + 1) % rs
            F.extend([[a, b, b + rs], [a, b + rs, a + rs]])

    for cx in (-0.26, 0.26):
        ring(cx, -0.04, -0.64, 0.15, 0.018)
    bar((-0.11, -0.02, -0.64), (0.11, -0.02, -0.64))
    for sx in (-1, 1):
        bar((sx * 0.41, -0.02, -0.64), (sx * 0.61, 0.0, -0.55))
        bar((sx * 0.61, 0.0, -0.55), (sx * 0.61, 0.0, 0.1))
    return dict(verts=[[round(c, 4) for c in p] for p in V], normals=[[round(float(c), 4) for c in n] for n in N],
                uvs=[[0.0, 0.0]] * len(V), faces=F)


def glasses():
    """(옛 블록 안경, 안 씀)"""
    out = []
    for cx in (-0.26, 0.26):
        for k in range(10):
            import math
            a = 2 * math.pi * k / 10
            out.append((cx + math.cos(a) * 0.15, -0.04 + math.sin(a) * 0.15, -0.64, 0.06, 0.06, 0.03))
    out += [(0.0, -0.02, -0.64, 0.22, 0.04, 0.03), (-0.6, -0.0, -0.32, 0.03, 0.04, 0.62), (0.6, -0.0, -0.32, 0.03, 0.04, 0.62)]
    return out


def wz_sleeve(long=False):
    """넓은 소매 (팔 좌표, 팔은 x,z ±0.5 / y -1..1). 팔 면과 딱 겹치는 면이 없게 사방 0.08 띄움
    (겹치면 손과 소매가 번갈아 튀어나와 보임: 코르소 지적)."""
    bot = -1.06 if long else -0.8
    return [(0, (0.46 + bot) / 2, 0, 1.16, 0.46 - bot, 1.16), (0, bot + 0.22, 0.44, 1.08, 0.5, 0.46)]


def wz_cuff(long=False):
    bot = -1.06 if long else -0.8
    return [(0, bot + 0.07, 0, 1.24, 0.14, 1.24)]


def W(skin, robe, trim, hair, seed, height=1.0, inner="#E8E2D4", sash=None, shoes="#3a2a20", extras=(), hood=False,
      cape_col=None, long_sleeve=False, skirt=True, patch=None, emblem=False, glasses=False):
    ex = []
    if skirt:
        ex.append(("Torso", robe_skirt(-2.45), robe))
    for arm in ("Left Arm", "Right Arm"):
        ex += [(arm, wz_sleeve(long_sleeve), robe), (arm, wz_cuff(long_sleeve), trim)]
    if hood:
        ex.append(("Torso", hood_back(), MC_shade(robe, 0.85)))
    if cape_col:
        ex += [("Torso", cape(), cape_col), ("Torso", cape_trim(), trim), ("Torso", clasp(), trim)]
    ex += list(extras)
    return dict(skin=skin, height=height, shirt=dict(style="plain", color=robe, accent=trim), sleeves="long",
                pants=dict(color=robe, shoes=shoes), hair=dict(style="none", color=hair[1]),
                wiz=dict(robe=robe, trim=trim, inner=inner, sash=sash or trim, shoes=shoes, long_sleeve=long_sleeve,
                         patch=patch, emblem=emblem),
                extras=ex, ng_hair=hair, seed=seed, glasses=glasses)


def MC_shade(h, k=0.8):
    h = h.lstrip("#")
    return "#%02x%02x%02x" % tuple(int(int(h[i:i + 2], 16) * k) for i in (0, 2, 4))


WIZ_CAST = {
    # 리안 15살: 낡은 회색 후드 로브, 기운 자국, 부스스한 갈색 머리
    "wz_lian": W("#F2CDA8", "#6E6C6A", "#8E8A82", ("messy_kid", "#5a3a22"), 31, height=1.0, inner="#D8D0C0",
                 sash="#4A3E34", shoes="#4A3A2E", hood=True, patch="#8A7E6A"),
    # 리안 5살: 같은 회색 로브가 커서 소매가 손등을 덮음 (키 0.62)
    "wz_lian5": W("#F5D3B2", "#74726F", "#8E8A82", ("mop_kid", "#5a3a22"), 32, height=0.62, inner="#D8D0C0",
                  sash="#4A3E34", shoes="#4A3A2E", hood=True, long_sleeve=True),
    # 세라핀 15살: 흰 로브 + 은 자수 망토, 검푸른 긴 생머리 (코르소: 여자는 긴 머리, 은발은 할머니 같음)
    "wz_sera": W("#F7DCC4", "#EEEAE2", "#B9C2CE", ("long_bangs", "#24222e"), 33, height=1.0, inner="#FFFFFF",
                 sash="#9FAAB8", shoes="#DADDE2", cape_col="#E4E6EC"),
    "wz_sera5": W("#F8E0CA", "#EEEAE2", "#B9C2CE", ("twin_tails", "#24222e"), 34, height=0.62, inner="#FFFFFF",
                  sash="#9FAAB8", shoes="#DADDE2", cape_col="#E4E6EC"),
    # 원로 마법사: 진청색 로브, 금 테두리, 숱 적은 회색 머리, 둥근 안경
    "wz_elder": W("#E2B894", "#22305A", "#C9A24A", ("swept_back", "#bdbab4"), 35, height=1.08, inner="#E8E0CC",
                  sash="#C9A24A", shoes="#2A2420", emblem=False, glasses=True),
}
# 학생들 (5살 꼬마들, 15살 학생들), 어른 마법사, 마을 사람: 로브 색 x 머리 x 피부
_SK = ["#F2C9A0", "#E8B48A", "#F5D0AE", "#D9A57B", "#F7D7B8", "#E2AE84", "#EEC6A6", "#C98D62"]
_ROBES = [("#6E1E2A", "#D9B25A"), ("#1E4A3A", "#C8C8B0"), ("#2A3A6E", "#D9B25A"), ("#8A6A2A", "#3A2A18"),
          ("#4A2A5E", "#C9B0E0"), ("#2E2E36", "#A8323A"), ("#7A3E1E", "#E8C890"), ("#3A5A7A", "#E0E4EA")]
# (코르소) 헤어를 진짜 다양하게: 인물마다 다른 스타일 + 색. 짝수 = 남자, 홀수 = 여자.
_MH = ["shaggy", "side_part", "spiky", "curly_short", "undercut", "wavy_short", "buzz", "mop_kid", "messy_kid",
       "swept_back"]
_FH = ["high_pony", "long_wavy", "bob_girl", "twin_tails", "braid_side", "top_bun", "half_up", "curly_long",
       "low_pony", "long_side", "bob_bangs", "long_bangs"]
_HC = ["#1e1612", "#2a1c14", "#3a2418", "#4a2a18", "#5a3a22", "#1a1410", "#6b3b1e", "#7a4a26", "#2e2420", "#8a5a30",
       "#a0704a", "#3e2a22"]


_PICK = {"st": ["shaggy", "top_bun", "spiky", "curly_long", "undercut", "long_side", "buzz", "long_wavy"],
         "kid": ["curly_short", "long_wavy", "wavy_short", "half_up", "mop_kid", "low_pony", "spiky", "bob_bangs"],
         "ad": ["side_part", "high_pony", "swept_back", "bob_girl", "shaggy", "long_bangs"]}


def _hair(i, female, kid=False):
    if female:
        st = _FH[i % len(_FH)]
    else:
        st = _MH[i % len(_MH)]
        if kid and st in ("undercut", "buzz", "swept_back"):
            st = ("mop_kid", "messy_kid", "spiky")[i % 3]
    return (st, _HC[(i * 5 + (3 if female else 0)) % len(_HC)])


for i in range(8):
    rb, tr = _ROBES[i]
    WIZ_CAST["wz_st%d" % i] = W(_SK[i], rb, tr, (_PICK["st"][i], _HC[(i * 5 + 1) % len(_HC)]), 40 + i, height=1.0,
                                shoes=("#2A2018", "#4A3A2E")[i % 2], hood=i % 3 == 0)
    WIZ_CAST["wz_kid%d" % i] = W(_SK[(i + 3) % 8], rb, tr, (_PICK["kid"][i], _HC[(i * 7 + 4) % len(_HC)]), 50 + i, height=0.62,
                                 shoes=("#2A2018", "#4A3A2E")[i % 2])
for i in range(6):
    rb, tr = _ROBES[(i + 4) % 8]
    WIZ_CAST["wz_ad%d" % i] = W(_SK[(i + 5) % 8], MC_shade(rb, 0.85), tr, (_PICK["ad"][i], _HC[(i * 3 + 8) % len(_HC)]), 60 + i,
                                height=1.06 + 0.04 * (i % 3), shoes="#2A2018", hood=i % 2 == 0)


def build(eng, name, spec):
    MC.build(eng, name, spec)
    out = os.path.join(eng, "assets", "avatars_classic", name)
    tex = os.path.join(out, "hair.png")
    ng_hair.strand_texture(tex, seed=spec["seed"], contrast=0.6 if hexc(spec["ng_hair"][1]).mean() < 120 else 0.25)
    av = json.load(open(os.path.join(out, "avatar.json")))
    style, col = spec["ng_hair"]
    g = wz_hair.hair(style, spec["seed"])
    tint = [float(v) for v in hexc(col) / 255.0]
    av["accessories"].insert(0, dict(id=name + "_ghair", name="Hair", part="Head", texture="hair.png", tint=tint, **g))
    if spec.get("glasses"):
        av["accessories"].append(dict(id=name + "_glasses", name="Glasses", part="Head", texture=None,
                                      tint=[0.78, 0.6, 0.26], **glasses_mesh()))
    json.dump(av, open(os.path.join(out, "avatar.json"), "w"))
    print("hair", name, style, len(g["verts"]), "verts", flush=True)


if __name__ == "__main__":
    eng = sys.argv[1]
    for n in (sys.argv[2:] or list(WIZ_CAST)):
        build(eng, n, WIZ_CAST[n])
