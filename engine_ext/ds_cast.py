# -*- coding: utf-8 -*-
"""12편 "알바생이라 무시하던 손님들, 사실 이 백화점은 내 생일 선물" 인물 (전부 자체 디자인, 상업용 OK).

몸은 기존 블록 몸, 옷은 ds_color 가 픽셀마다 칠함 (정장, 백화점 직원 조끼, 모피 코트, 명품풍 후드 = 오리지널 무늬),
머리는 10편 wz_hair 의 머릿결 메시 + 결 텍스처, 얼굴은 10편과 같은 만화 표정(코르소 선택).

    python ds_cast.py <engine_root> [name ...]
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
from sanjigi_cast import robe_skirt  # noqa: E402
from wizard_cast import glasses_mesh  # noqa: E402

hexc = MC.hexc


def shade(c, k):
    return np.clip(c * k, 0, 255)


def ds_color(part, p, n, spec):
    d = spec.get("ds")
    if not d:
        return None
    x, y, z = p
    front = n[2] < -0.5
    st = d["style"]
    base = hexc(d["color"])
    shirt = hexc(d.get("shirt", "#F6F5F1"))
    tie = hexc(d.get("tie", "#7A1E2A"))
    skin = hexc(spec["skin"])
    if part == "Torso":
        c = base.copy()
        if st == "suit":                                           # 정장: V 깃 + 셔츠 + 넥타이 + 단추
            v = 0.36 - (0.95 - y) * 0.36
            if front and abs(x) < v and y > -0.05:
                c = shirt
                if abs(x) < 0.07 and y < 0.9 and not d.get("no_tie"):
                    c = tie if y > 0.82 or int((y + 1) * 14) % 4 else shade(tie, 0.75)
            if front and abs(abs(x) - v - 0.06) < 0.06 and y > -0.05:
                c = shade(base, 0.72)                              # 옷깃
            if front and abs(x) < 0.03 and y <= -0.05:
                c = shade(base, 0.8)                               # 여밈
            if front and abs(x - 0.05) < 0.05 and (abs(y + 0.25) < 0.04 or abs(y + 0.55) < 0.04):
                c = hexc("#1a1a1a")                                # 단추
            if front and d.get("badge") and abs(x - 0.6) < 0.16 and abs(y - 0.45) < 0.06:
                c = hexc(d["badge"])                               # 금색 배지 / 명찰
            if front and d.get("pocket") and abs(x + 0.6) < 0.2 and abs(y - 0.5) < 0.05:
                c = hexc(d["pocket"])                              # 행커치프
        elif st == "staff":                                        # 백화점 직원: 흰 셔츠 + 조끼 + 명찰
            v = 0.3 - (0.95 - y) * 0.55
            if front and abs(x) < max(v, 0.0) + 0.001 and y > 0.4:
                c = shirt
                if abs(x) < 0.05 and y < 0.88:
                    c = tie
            if front and abs(x) < 0.03 and y <= 0.4:
                c = shade(base, 0.75)
            if front and abs(x - 0.06) < 0.045 and any(abs(y - b) < 0.035 for b in (0.25, -0.05, -0.35)):
                c = hexc("#D8C080")                                # 금 단추
            if front and d.get("tag", True) and abs(x - 0.58) < 0.2 and abs(y - 0.42) < 0.08:
                c = hexc("#E8D49A")                                # 이름표
                if abs(x - 0.58) < 0.15 and abs(y - 0.42) < 0.025:
                    c = hexc("#3a3020")
            if abs(n[0]) > 0.5 and y > 0.55:
                c = shirt                                          # 어깨 옆은 셔츠
        elif st == "fur":                                          # 모피 코트 (잔결 무늬) + 진주 목걸이
            k = 0.95 + 0.05 * np.sin(x * 6 + y * 9)                   # 부드러운 털결 (잔무늬는 움직일 때 반짝거려서 없앰)
            c = shade(base, k)
            if front and abs(x) < 0.32 - (0.95 - y) * 0.2 and y > 0.3:
                c = hexc(d.get("inner", "#5A1A2A"))
                r = (x / 0.3) ** 2 + ((y - 0.95) / 0.42) ** 2
                if abs(r - 1.0) < 0.12 and int((np.arctan2(y - 0.95, x) * 12)) % 2 == 0:
                    c = hexc("#F4EEE2")                            # 진주
        elif st == "hoodie_lux":                                   # 명품풍 후드 (오리지널 모노그램 줄)
            if front and -0.1 < y < 0.25:
                gx = int((x + 1) * 8)
                c = hexc(d.get("logo", "#D4AF5A")) if gx % 2 == 0 else shade(base, 1.3)
            if front and -0.75 < y < -0.35 and abs(x) < 0.6:
                c = shade(base, 0.8)
            if front and y > 0.6 and abs(abs(x) - 0.22) < 0.04:
                c = hexc(d.get("logo", "#D4AF5A"))
        if front and d.get("stain"):                               # 쏟아진 커피 자국 (가슴에서 아래로 흘러내림)
            ang = np.arctan2(y - 0.42, x + 0.1)
            rr = 0.17 + 0.05 * np.sin(ang * 5) + 0.03 * np.sin(ang * 11 + 1)
            if (x + 0.1) ** 2 + (y - 0.42) ** 2 < rr * rr:
                c = shade(c, 0.55) * 0.5 + hexc("#5a3a1e") * 0.5           # 젖은 커피 자국 (불규칙한 가장자리)
            for (sx, sy, r) in ((0.18, 0.55, 0.05), (-0.32, 0.5, 0.04), (0.12, 0.25, 0.04), (-0.28, 0.28, 0.035)):
                if (x - sx) ** 2 + (y - sy) ** 2 < r * r:
                    c = shade(c, 0.55) * 0.5 + hexc("#5a3a1e") * 0.5       # 튄 방울
            for (sx, top, bot) in ((-0.16, 0.3, -0.2), (0.0, 0.3, -0.45), (-0.05, 0.3, -0.05)):
                if abs(x - sx) < 0.022 and bot < y < top:
                    c = shade(c, 0.6) * 0.5 + hexc("#5a3a1e") * 0.5       # 흘러내린 줄기
        if y < -0.88 and st != "fur":
            c = shade(c, 0.85)
        return c
    if part in ("Left Arm", "Right Arm"):
        if y < -0.82:
            return skin
        if st == "staff":
            c = shirt.copy()
            if -0.82 <= y < -0.7:
                c = shade(shirt, 0.88)
            return c
        if st == "fur":
            k = 0.95 + 0.05 * np.sin(z * 6 + y * 9)
            c = shade(base, k)
            if y < -0.66:
                c = shade(base, 1.05)                              # 털 소매 끝
            return c
        c = base.copy()
        if st == "suit" and -0.82 <= y < -0.72:
            c = shirt                                              # 셔츠 소매 끝
        if st == "hoodie_lux" and -0.82 <= y < -0.7:
            c = shade(base, 0.8)
        return c
    if part in ("Left Leg", "Right Leg"):
        if y < -0.72:
            sc = hexc(d.get("shoes", "#1a1a1a"))
            return sc if y > -0.98 else shade(sc, 0.6)
        c = hexc(d.get("pants", d["color"]))
        if y > 0.9:
            c = shade(c, 0.7)
        return c
    return None


_k = MC.kingdom_color


def _color(part, p, n, spec):
    c = ds_color(part, p, n, spec)
    if c is not None:
        return c
    return _k(part, p, n, spec)


MC.kingdom_color = _color


def fur_collar():
    return [(0, 0.92, 0.0, 2.3, 0.3, 1.3), (-0.55, 0.55, -0.62, 0.5, 0.6, 0.16), (0.55, 0.55, -0.62, 0.5, 0.6, 0.16)]


def sunglasses():
    """선글라스 (머리 좌표, 얼굴 앞 -z)."""
    return [(-0.26, 0.02, -0.68, 0.34, 0.18, 0.04), (0.26, 0.02, -0.68, 0.34, 0.18, 0.04), (0, 0.06, -0.68, 0.2, 0.04, 0.03),
            (-0.66, 0.06, -0.345, 0.03, 0.04, 0.63), (0.66, 0.06, -0.345, 0.03, 0.04, 0.63)]


def earpiece():
    return [(0.69, -0.05, 0.0, 0.06, 0.12, 0.1)]


def D(skin, style, color, hair, seed, height=1.0, pants=None, shoes="#1a1a1a", tie="#7A1E2A", shirt="#F6F5F1",
      extras=(), glasses=False, **kw):
    ds = dict(style=style, color=color, pants=pants or color, shoes=shoes, tie=tie, shirt=shirt, **kw)
    return dict(skin=skin, height=height, shirt=dict(style="plain", color=color, accent=tie), sleeves="long",
                pants=dict(color=pants or color, shoes=shoes), hair=dict(style="none", color=hair[1]), ds=ds,
                extras=list(extras), ng_hair=hair, seed=seed, glasses=glasses)


def S(skin, style, color, accent, pants, hair, seed, height=1.0, shoes="#2a2a2a", sleeves="long", pstyle="long", extras=()):
    """평범한 손님 (make_cast 기본 옷 무늬)."""
    return dict(skin=skin, height=height, shirt=dict(style=style, color=color, accent=accent), sleeves=sleeves,
                pants=dict(color=pants, shoes=shoes, style=pstyle), hair=dict(style="none", color=hair[1]),
                extras=list(extras), ng_hair=hair, seed=seed)


STAFF_V, STAFF_T = "#1F4A3E", "#B89A4A"          # 백화점 직원 조끼 (진녹색) + 금색 넥타이
DS_CAST = {
    # 도현 (20): 백화점 1층 알바생. 흰 셔츠 + 진녹색 조끼 + 이름표, 결 있는 부스스한 웨이브 흑갈색 머리
    "ds_dohyun": D("#F2CDA8", "staff", STAFF_V, ("messy_kid", "#2a1c14"), 71, pants="#22252b", tie=STAFF_T),
    "ds_dohyun_c": D("#F2CDA8", "staff", STAFF_V, ("messy_kid", "#2a1c14"), 71, pants="#22252b", tie=STAFF_T, stain=True),
    "ds_dohyun_cn": D("#F2CDA8", "staff", STAFF_V, ("messy_kid", "#2a1c14"), 71, pants="#22252b", tie=STAFF_T, tag=False,
                      stain=True),
    # 수아 (20): 같은 유니폼, 높게 묶은 포니테일
    "ds_sua": D("#F7D9BE", "staff", STAFF_V, ("high_pony", "#3a2418"), 72, height=0.95, pants="#22252b", tie=STAFF_T),
    # 최 사모 (50대): 크림색 모피 코트 + 와인 원피스 + 진주, 웨이브 단발, 머리 위 선글라스
    "ds_lady": D("#F0CDB0", "fur", "#E6D8C0", ("long_wavy", "#2a1810"), 73, height=1.02, pants="#5A1A2A", shoes="#6A1A28",
                 inner="#5A1A2A", extras=[("Torso", robe_skirt(-2.2), "#E2D3BA"), ("Torso", fur_collar(), "#F0E6D4")]),
    # 재민 (20): 검정 명품풍 후드 + 금색 무늬, 연회색 바지, 흰 운동화, 언더컷
    "ds_son": D("#EEC8A6", "hoodie_lux", "#1c1c20", ("curly_short", "#1e1612"), 74, height=1.02, pants="#B8BCC4",
                shoes="#F4F4F4", logo="#D4AF5A"),
    # 박 매니저 (40대): 남색 정장 + 와인 넥타이 + 금 배지, 2:8 가르마, 얇은 안경
    "ds_mgr": D("#E8BE98", "suit", "#1E2A44", ("side_part", "#1a1410"), 75, height=1.04, tie="#7A1E2A", badge="#D4AF5A",
                glasses=True),
    # 회장 할아버지 (70대): 차콜 정장 + 남색 넥타이 + 행커치프, 뒤로 넘긴 흰머리
    "ds_gp": D("#E2B894", "suit", "#3A3A40", ("swept_back", "#e4e0da"), 76, height=1.05, tie="#22305A", pocket="#C8A24A"),
    # 비서 (30대): 검정 정장, 낮게 묶은 머리
    "ds_sec": D("#F5D3B6", "suit", "#16161a", ("low_pony", "#1a1410"), 77, height=0.98, tie="#16161a", no_tie=True),
}
for i in range(4):          # 경호원: 검정 정장 + 검정 넥타이 + 선글라스 + 이어피스
    DS_CAST["ds_guard%d" % i] = D(("#E2AE84", "#D9A57B", "#EEC6A6", "#C98D62")[i], "suit", "#141418",
                                  (("buzz", "#1a1410"), ("side_part", "#1e1612"), ("undercut", "#2a1c14"), ("buzz", "#2e2420"))[i],
                                  80 + i, height=1.1, tie="#0e0e10",
                                  extras=[("Head", sunglasses(), "#0c0c0e"), ("Head", earpiece(), "#1a1a1a")])
_SK = ["#F2C9A0", "#E8B48A", "#F5D0AE", "#D9A57B", "#F7D7B8", "#E2AE84", "#EEC6A6", "#C98D62"]
_HC = ["#1e1612", "#2a1c14", "#3a2418", "#4a2a18", "#5a3a22", "#1a1410", "#6b3b1e", "#7a4a26"]
_STAFF_H = [("side_part", 0), ("bob_bangs", 1), ("shaggy", 0), ("low_pony", 1)]
for i, (h, fem) in enumerate(_STAFF_H):      # 다른 직원들
    DS_CAST["ds_staff%d" % i] = D(_SK[(i + 2) % 8], "staff", STAFF_V, (h, _HC[(i * 3 + 1) % 8]), 90 + i,
                                  height=0.96 if fem else 1.02, pants="#22252b", tie=STAFF_T)
# 손님들: 평범한 옷 (기본 무늬) x 다양한 머리
_SHOP = [("collar", "#E8E4DA", "#2C3E66", "#3A4A6A", "long_wavy"), ("cardigan", "#C2694B", "#F3E6C8", "#4A3A2E", "side_part"),
         ("stripes", "#2C3E66", "#DDE4F0", "#6B6255", "half_up"), ("hoodie", "#8A9AB0", "#F0F0F0", "#2B2D33", "curly_short"),
         ("plain", "#B8A48A", "#B8A48A", "#3A3530", "long_side"), ("flannel", "#7A3A3A", "#2A1A1A", "#33363C", "shaggy"),
         ("collar", "#F2C6C2", "#FFFFFF", "#E8E4DA", "top_bun"), ("cardigan", "#3F6A5A", "#F0EAD8", "#2A2A2A", "swept_back")]
for i, (st, c, a, p, h) in enumerate(_SHOP):
    DS_CAST["ds_shop%d" % i] = S(_SK[i], st, c, a, p, (h, _HC[(i * 5 + 2) % 8]), 100 + i, height=0.98 + 0.04 * (i % 3),
                                 shoes=("#2a2a2a", "#F0F0F0", "#5a3a22")[i % 3])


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
                                      tint=[0.12, 0.12, 0.14], **glasses_mesh()))
    json.dump(av, open(os.path.join(out, "avatar.json"), "w"))
    print("hair", name, style, len(g["verts"]), "verts", flush=True)


if __name__ == "__main__":
    eng = sys.argv[1]
    for n in (sys.argv[2:] or list(DS_CAST)):
        build(eng, n, DS_CAST[n])
