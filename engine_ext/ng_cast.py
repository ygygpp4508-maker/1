# -*- coding: utf-8 -*-
"""9편 "대답하면 안 되는 밤" 인물 (전부 자체 디자인). 몸은 기존 블록 몸, 옷은 한복 색칠(sanjigi_cast.hanbok_color),
머리는 ng_hair 의 머릿결 메시 + 결 텍스처 (코르소 요청: 각진 머리 대신 현실감 있는 머릿결).

    python ng_cast.py <engine_root> [name ...]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_cast as MC  # noqa: E402
import ng_hair  # noqa: E402
from sanjigi_cast import chima, chima_pleats, hanbok_color, binyeo  # noqa: E402

_k = MC.kingdom_color


def _color(part, p, n, spec):
    c = hanbok_color(part, p, n, spec)
    if c is not None:
        return c
    return _k(part, p, n, spec)


MC.kingdom_color = _color


def apron():
    """앞치마 (치마 앞에 덧댄 판)."""
    return [(0, -1.35, -0.62, 1.4, 1.9, 0.06), (0, -0.4, -0.6, 1.6, 0.12, 0.08)]


def P(skin, h, jeo, git, goreum, lower, kind="female", shoes=None, hair=("long_tied", "#1c1410"), extras=(), height=1.0,
      flare=1.0, bottom=-2.8, seed=1, **hk):
    hb = dict(kind=kind, jeogori=jeo, git=git, goreum=goreum, lower=lower, **hk)
    ex = list(extras)
    if kind == "female":
        ex = [("Torso", chima(flare, bottom), lower), ("Torso", chima_pleats(flare, bottom), MC_shade(lower))] + ex
    return dict(skin=skin, height=height, shirt=dict(style="plain", color=jeo, accent=git), sleeves="long",
                pants=dict(color=lower, shoes=shoes or skin), hair=dict(style="none", color=hair[1]), hanbok=hb,
                extras=ex, ng_hair=hair, seed=seed)


def MC_shade(h, k=0.8):
    h = h.lstrip("#")
    return "#%02x%02x%02x" % tuple(int(int(h[i:i + 2], 16) * k) for i in (0, 2, 4))


NG_CAST = {
    # 서연 (14): 남색 무명 저고리 + 회색 치마, 맨발, 낮게 묶은 긴 생머리
    "ng_sy": P("#F2D0B0", 0, "#2E3A5A", "#1E2640", "#5A6A8A", "#7A7C82", hair=("long_tied", "#1a1310"), height=0.92,
               flare=0.95, bottom=-2.62, seed=3),
    # 도윤 (8): 연회색 바지저고리 잠옷 (푸른 줄), 결 있는 짧은 머리
    "ng_dy": P("#F4D4B6", 0, "#D8DCE4", "#8A9AB8", "#6A7AA0", "#C8CCD8", kind="male", hair=("bob_kid", "#2a1c14"),
               height=0.72, seed=5, daenim="#6A7AA0", belt="#6A7AA0"),
    # 엄마: 흰 저고리 + 갈색 치마 + 연한 앞치마, 어깨 아래 웨이브를 대충 묶음
    "ng_mom": P("#EFC9A6", 0, "#F2EEE4", "#8A6A4A", "#8A4A3A", "#6A5240", hair=("wave_tied", "#1e1410"), height=1.06,
                extras=[("Torso", apron(), "#E6DCC8")], seed=7),
    # 집 안의 엄마 (같은 옷, 머리는 풀어 내린 젖은 머리, 맨발)
    "ng_mom_wet": P("#E8C4A2", 0, "#ECE8DE", "#8A6A4A", "#8A4A3A", "#5E4838", hair=("long_down", "#100c0a"), height=1.06,
                    extras=[("Torso", apron(), "#DCD2BE")], seed=8),
    # 옆집 할아버지: 숱 적은 흰머리, 흰 바지저고리 + 회색 조끼
    "ng_gp": P("#E2B894", 0, "#EAE6DA", "#B8B0A0", "#8A8270", "#E0DCD0", kind="male", hair=("thin_old", "#d6d2ca"),
               height=1.0, shoes="#EDE6D6", seed=9, vest="#6A6A6E", daenim="#6A6A6E", belt="#6A6A6E"),
    # 마을 사람들
    "ng_v1": P("#DDA47A", 0, "#E8E2D2", "#B8AE98", "#B8AE98", "#B8B4A6", kind="male", hair=("short_man", "#1a1410"),
               height=1.1, shoes="#C8B88A", seed=11, vest="#4A5A6A", daenim="#4A5A6A", belt="#4A5A6A"),
    "ng_v2": P("#F0C8A4", 0, "#C8B8D0", "#6A4A6A", "#6A4A6A", "#4A4A5A", hair=("bun_woman", "#1e1612"), height=1.04,
               extras=[("Head", binyeo(), "#C8B070")], seed=12),
    "ng_v3": P("#E8B88E", 0, "#A8B898", "#4A5A3A", "#4A5A3A", "#5A5A4A", hair=("bun_woman", "#2a1c14"), height=1.0,
               extras=[("Head", binyeo(), "#9A8A50")], seed=13),
    "ng_v4": P("#D9A57B", 0, "#8A7A62", "#5A4A3A", "#5A4A3A", "#9A9080", kind="male", hair=("short_man", "#2a2018"),
               height=1.12, shoes="#C8B88A", seed=14, daenim="#5A4A3A", belt="#5A4A3A"),
}


def build(eng, name, spec):
    MC.build(eng, name, spec)
    out = os.path.join(eng, "assets", "avatars_classic", name)
    tex = os.path.join(out, "hair.png")
    ng_hair.strand_texture(tex, seed=spec["seed"], contrast=0.6 if MC.hexc(spec["ng_hair"][1]).mean() < 120 else 0.25)
    av = json.load(open(os.path.join(out, "avatar.json")))
    style, col = spec["ng_hair"]
    g = ng_hair.hair(style, spec["seed"])
    tint = [float(v) for v in MC.hexc(col) / 255.0]
    av["accessories"].insert(0, dict(id=name + "_ghair", name="Hair", part="Head", texture="hair.png", tint=tint, **g))
    json.dump(av, open(os.path.join(out, "avatar.json"), "w"))
    print("hair", name, style, len(g["verts"]), "verts")


if __name__ == "__main__":
    eng = sys.argv[1]
    for n in (sys.argv[2:] or list(NG_CAST)):
        build(eng, n, NG_CAST[n])
