# -*- coding: utf-8 -*-
"""7편 모래시계 마을 캐릭터. 코르소 요청: 기존 블록 캐릭터 몸 디자인 그대로, 표정·헤어·의상만 새로.
옷 무늬는 왕국 스타일(tunic/peasant/royal/tabard)을 사막 색으로 다시 칠하고, 장식(머플러, 고글, 두건, 금관)은 블록 메시.
부위 좌표: 머리 ±0.6 (앞 -z), 몸통 x ±1, y ±1, z ±0.5.
"""


def scarf():
    """붉은 모래 머플러 (목 둘레 + 뒤로 늘어진 끝)."""
    return [(0.0, 0.95, -0.5, 1.25, 0.28, 0.1), (-0.6, 0.95, 0.0, 0.1, 0.28, 1.05), (0.6, 0.95, 0.0, 0.1, 0.28, 1.05),
            (0.0, 0.95, 0.5, 1.25, 0.28, 0.1), (0.35, 0.55, 0.56, 0.32, 0.6, 0.08), (0.45, 0.2, 0.58, 0.28, 0.45, 0.07)]


def goggles_up():
    """이마 위 놋쇠 고글."""
    return [(0.0, 0.5, -0.63, 1.24, 0.1, 0.06), (-0.62, 0.5, 0.0, 0.06, 0.1, 1.26), (0.62, 0.5, 0.0, 0.06, 0.1, 1.26),
            (0.0, 0.5, 0.63, 1.24, 0.1, 0.06), (-0.27, 0.5, -0.68, 0.42, 0.3, 0.1), (0.27, 0.5, -0.68, 0.42, 0.3, 0.1)]


def goggle_glass():
    return [(-0.27, 0.5, -0.74, 0.3, 0.2, 0.02), (0.27, 0.5, -0.74, 0.3, 0.2, 0.02)]


def headscarf():
    """세아의 두건 (머리 위 + 뒤로 묶은 매듭)."""
    return [(0.0, 0.68, 0.02, 1.34, 0.26, 1.32), (0.0, 0.45, 0.66, 1.3, 0.5, 0.1), (-0.66, 0.4, 0.05, 0.08, 0.5, 1.2),
            (0.66, 0.4, 0.05, 0.08, 0.5, 1.2), (0.0, 0.48, 0.8, 0.34, 0.24, 0.2), (0.12, 0.2, 0.86, 0.16, 0.4, 0.06)]


def braid():
    return [(-0.55, -0.1, -0.35, 0.22, 0.25, 0.22), (-0.6, -0.4, -0.38, 0.2, 0.25, 0.2), (-0.62, -0.7, -0.4, 0.18, 0.25, 0.18)]


def freckles():
    return [(-0.32, -0.08, -0.605, 0.05, 0.05, 0.02), (-0.24, -0.14, -0.605, 0.05, 0.05, 0.02),
            (0.32, -0.08, -0.605, 0.05, 0.05, 0.02), (0.24, -0.14, -0.605, 0.05, 0.05, 0.02)]


def shawl():
    return [(0.0, 0.85, 0.0, 2.15, 0.35, 1.12), (0.0, 0.5, 0.56, 1.9, 0.6, 0.08)]


def apron_flour():
    return [(-0.3, -0.3, -0.53, 0.22, 0.14, 0.02), (0.25, -0.55, -0.53, 0.16, 0.1, 0.02)]


def tall_hat():
    """시계지기의 높은 금관 모자."""
    return [(0.0, 0.75, 0.0, 1.3, 0.2, 1.3), (0.0, 1.1, 0.0, 1.1, 0.6, 1.1), (0.0, 1.5, 0.0, 0.8, 0.3, 0.8),
            (0.0, 1.72, 0.0, 0.3, 0.16, 0.3)]


def hat_gem():
    return [(0.0, 1.1, -0.57, 0.24, 0.24, 0.05)]


def long_beard():
    return [(0.0, -0.45, -0.62, 1.0, 0.3, 0.08), (0.0, -0.8, -0.6, 0.7, 0.5, 0.12), (0.0, -1.15, -0.58, 0.4, 0.35, 0.1),
            (-0.4, -0.2, -0.61, 0.2, 0.3, 0.05), (0.4, -0.2, -0.61, 0.2, 0.3, 0.05)]


def robe_trim():
    """흰 로브의 금실 테두리 (가슴 V + 소매 끝)."""
    return [(-0.25, 0.6, -0.53, 0.12, 0.8, 0.03), (0.25, 0.6, -0.53, 0.12, 0.8, 0.03), (0.0, -0.95, -0.53, 2.0, 0.1, 0.03)]


def mustache():
    return [(-0.22, -0.28, -0.62, 0.36, 0.1, 0.05), (0.22, -0.28, -0.62, 0.36, 0.1, 0.05)]


def guard_vest():
    return [(0.0, 0.2, 0.0, 2.08, 1.3, 1.08)]


def wrap_hat():
    return [(0.0, 0.7, 0.0, 1.36, 0.28, 1.34), (0.0, 0.88, 0.0, 1.0, 0.16, 1.0)]


SAND_CAST = {
    "sd_doyun": dict(skin="#E8B48A", height=0.9, shirt=dict(style="peasant", color="#E9DCC0", accent="#7A5232"),
                     sleeves="long", pants=dict(color="#6B4A30", shoes="#3A2618"), hair=dict(style="spiky", color="#5A3A22"),
                     extras=[("Torso", scarf(), "#B8463A"), ("Head", goggles_up(), "#B88A3A"),
                             ("Head", goggle_glass(), "#8FD0E0")]),
    "sd_seah": dict(skin="#F2C9A0", height=0.88, shirt=dict(style="tunic", color="#E6D7B8", accent="#2F6F8F"),
                    sleeves="long", pants=dict(color="#5A4632", shoes="#3A2618", style="skirt"),
                    hair=dict(style="none", color="#1E1A18"),
                    extras=[("Head", headscarf(), "#3E8AB0"), ("Head", braid(), "#1E1A18"), ("Head", freckles(), "#B07A54")]),
    "sd_grandma": dict(skin="#E8BC98", height=0.98, shirt=dict(style="peasant", color="#C9A070", accent="#F2EAD8"),
                       sleeves="long", pants=dict(color="#8A6A4A", shoes="#3A2A1C", style="skirt"),
                       hair=dict(style="bun", color="#E8E4DE"),
                       extras=[("Torso", shawl(), "#B5643C"), ("Torso", apron_flour(), "#FFFFFF")]),
    "sd_keeper": dict(skin="#EAC4A0", height=1.16, shirt=dict(style="royal", color="#F4F0E6", accent="#D9A93A"),
                      sleeves="long", pants=dict(color="#EDE8DC", shoes="#C9A23A", style="skirt"),
                      hair=dict(style="slick", color="#D8D8D8"),
                      extras=[("Head", tall_hat(), "#D9A93A"), ("Head", hat_gem(), "#C8303A"),
                              ("Head", long_beard(), "#E2E2E2"), ("Torso", robe_trim(), "#D9A93A")]),
    "sd_guard": dict(skin="#D9A57B", height=1.12, shirt=dict(style="tabard", color="#B08A5A", accent="#6B4A2A"),
                     sleeves="long", pants=dict(color="#6B4A30", shoes="#2A1A12"), hair=dict(style="none", color="#000000"),
                     extras=[("Head", wrap_hat(), "#E0D2B0"), ("Head", mustache(), "#2A1C14")]),
}
_C = [("#C9A070", "#F2EAD8", "buzz", "#2A1C14"), ("#B5643C", "#E8D8B8", "ponytail", "#3A2418"),
      ("#2F6F8F", "#E6D7B8", "bowl", "#1A1A1A"), ("#8A9A5A", "#F0E6CC", "bun", "#5A3A22"),
      ("#C7902F", "#F2E6C8", "spiky", "#2A2018"), ("#E9DCC0", "#8A5A3A", "bob", "#6B3B1E"),
      ("#9C4A3A", "#E8D8B8", "slick", "#4A3A2A"), ("#6E5A8A", "#EADFC8", "ponytail", "#1E1A18")]
_SK = ["#F2C9A0", "#D9A57B", "#F5D0AE", "#C98D62", "#F7D7B8", "#E2AE84", "#EEC6A6", "#B57A52"]
for i, (c, a, hs, hc) in enumerate(_C):
    SAND_CAST["sd_villager%d" % i] = dict(
        skin=_SK[i], height=0.98 + 0.05 * (i % 4), shirt=dict(style="peasant", color=c, accent=a), sleeves="long",
        pants=dict(color=("#6B4A30", "#8A6A4A", "#4A3A2A")[i % 3], shoes="#3A2618",
                   style="skirt" if i in (1, 3, 5, 7) else "long"),
        hair=dict(style=hs, color=hc), extras=[("Head", wrap_hat(), a)] if i in (0, 4, 6) else [])

# 왕국 옷 칠하기(kingdom_color) 를 사막 색으로: torso 스타일 = shirt style
for _n, _s in SAND_CAST.items():
    _s["kingdom"] = dict(torso=_s["shirt"]["style"], color=_s["shirt"]["color"], accent=_s["shirt"]["accent"],
                         arms="sleeve", sleeve=_s["shirt"]["color"])
