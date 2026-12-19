# -*- coding: utf-8 -*-
"""15편 "NPC가 몰래 플레이어를 키우는 게임" 인물 (전부 자체 디자인·직접 모델링, 상업용 OK. 기존 게임 캐릭터·옷을 따르지 않음).

몸은 기존 블록 몸 + 옷 칠하기(픽셀마다: 반팔 티, 조끼, 갑옷 코트, 줄무늬 셔츠, 앞치마, 로브),
머리는 10편 wz_hair 머릿결 메시 (+ 14편 가닥 콧수염), 표정은 make_faces_gm.py 의 현실감 표정(gm_*).
주인공 하루: curly_short 꿀빛 금발 (10~14편 주인공 messy_kid·wavy_short·shaggy·side_part 와 다름).

    python game_cast.py <engine_root> [name ...]
    python game_cast.py --check          # 부품 면 간격(몸 0.06, 부품끼리 0.04) + 머리 장신구·콧수염 간격 검사

겹쳐 반짝이는 곳 방지 규칙 (12편부터): 부품 면은 몸 면에서 0.06 이상, 부품끼리 같은 방향 면은 0.04 이상.
줄무늬는 굵게(한 줄 0.2 이상) 그려 멀리서 가는 선이 깜빡이지 않게 한다.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import space_cast as SC  # noqa: E402  (콧수염 가닥·검사 도구, wz_hair 훅)

WC, MC, hexc, shade = SC.WC, SC.MC, SC.hexc, SC.shade
check_gaps, mesh_check = SC.check_gaps, SC.mesh_check


def gm_color(part, p, n, spec):
    g = spec.get("gm")
    if not g:
        return None
    x, y, z = p
    front = n[2] < -0.5
    back = n[2] > 0.5
    skin = hexc(spec["skin"])
    kind = g["kind"]
    C = {k: hexc(v) for k, v in g.items() if isinstance(v, str) and v.startswith("#")}
    if part == "Torso":
        if kind == "starter":                        # 반팔 티 + 앞이 열린 조끼 + 허리띠
            c = C["tee"].copy()
            if not (front and abs(x) < 0.34):
                c = C["vest"].copy()
                if front and abs(abs(x) - 0.34) < 0.05:
                    c = shade(C["vest"], 0.75)             # 조끼 앞 여밈 테두리
                if front and abs(x - 0.66) < 0.16 and -0.3 < y < 0.0:
                    c = shade(C["vest"], 0.82)             # 조끼 주머니
            if y > 0.82 and abs(x) < 0.4 and (front or back):
                c = shade(C["tee"], 0.9)                   # 티 목둘레
            if -0.98 < y < -0.8:
                c = C["belt"]
        elif kind == "coat":                         # 갑옷 코트: 은색 테두리 + 가슴 가죽판 + 허리띠
            c = C["coat"].copy()
            if front and abs(x) < 0.07:
                c = C["trim"]                              # 앞 여밈 은색 테
            if y > 0.8:
                c = C["trim"]                              # 깃
            if front and 0.12 < abs(x) < 0.7 and 0.15 < y < 0.62:
                c = shade(C["coat"], 1.25)                 # 가슴 가죽판
            if -0.62 < y < -0.42:
                c = C["belt"]
                if front and abs(x) < 0.14:
                    c = C["trim"]                          # 버클
        elif kind == "stripe":                       # 로코: 굵은 가로 줄무늬 셔츠 (앞치마는 부품)
            band = int(math.floor((y + 1.0) / 0.25)) % 2
            c = C["shirt"].copy() if band else C["stripe"].copy()
            if y > 0.84:
                c = C["shirt"]
        elif kind == "smith":                        # 베라: 짙은 붉은 셔츠 (가죽 앞치마는 부품)
            c = C["shirt"].copy()
            if y > 0.82:
                c = shade(C["shirt"], 0.8)
        elif kind == "armor":                        # 카이 / 플레이어: 갑옷 재킷 + 가운데 띠 + 허리
            c = C["coat"].copy()
            if front and abs(x) < 0.16 and y > -0.4:
                c = C["trim"]                              # 가슴 가운데 띠
            if front and 0.3 < abs(x) < 0.8 and 0.2 < y < 0.65:
                c = shade(C["coat"], 1.35)                 # 가슴판
            if -0.62 < y < -0.42:
                c = C["belt"]
            if y > 0.84:
                c = C["trim"]
        elif kind == "robe":                         # 퀘스트 언니: 로브 + 금색 띠 + 목 장식
            c = C["robe"].copy()
            if -0.5 < y < -0.32:
                c = C["trim"]
            if front and y > 0.55 and abs(x) < 0.5 - (y - 0.55) * 0.6:
                c = shade(C["robe"], 0.82)                 # V 목선 안쪽
            if front and abs(x) < 0.05 and y < -0.5:
                c = C["trim"]
        elif kind == "tunic":                        # 마을 NPC: 튜닉 + 허리띠 (+ 앞치마 부품)
            c = C["tunic"].copy()
            if y > 0.82:
                c = shade(C["tunic"], 0.8)
            if -0.62 < y < -0.44:
                c = C["belt"]
        else:
            return None
        return c
    if part in ("Left Arm", "Right Arm"):
        if y < -0.72 and not g.get("gloves"):
            return skin                                    # 손
        if kind == "starter":
            return C["tee"] if y > 0.35 else (shade(C["tee"], 0.9) if y > 0.28 else skin)   # 반팔
        if kind == "coat":
            if y < -0.58:
                return C["trim"]                           # 소매 끝 은색
            return C["coat"]
        if kind == "stripe":
            if y < -0.2:
                return skin                                # 걷어 올린 소매
            band = int(math.floor((y + 1.0) / 0.25)) % 2
            return C["shirt"] if band else C["stripe"]
        if kind == "smith":
            return C["shirt"] if y > -0.15 else skin       # 걷어 올린 소매 (굵은 팔뚝)
        if kind == "armor":
            if y < -0.6:
                return C["glove"] if "glove" in C else C["trim"]
            return C["coat"] if y < 0.5 else C["trim"]
        if kind == "robe":
            return C["trim"] if y < -0.56 else C["robe"]
        if kind == "tunic":
            return C["tunic"] if y > -0.1 else skin
    if part in ("Left Leg", "Right Leg"):
        if kind == "starter":
            if y > -0.05:
                return C["shorts"]                         # 반바지
            if y > -0.62:
                return skin
            c = C["shoe"]
            if abs(y + 0.7) < 0.06:
                return C["shoe2"]                          # 운동화 띠
            return c
        if y < -0.6:
            return C.get("boots", hexc("#3a2e26"))
        return C.get("pants", hexc("#3a3a44"))
    return None


_prev = MC.kingdom_color


def _color(part, p, n, spec):
    c = gm_color(part, p, n, spec)
    if c is not None:
        return c
    return _prev(part, p, n, spec)


MC.kingdom_color = _color


def G(skin, hair, seed, height=1.0, extras=(), **gm):
    """gm: kind + 색들. hair: (style, color)."""
    main = gm.get("tee") or gm.get("coat") or gm.get("shirt") or gm.get("robe") or gm.get("tunic")
    spec = dict(skin=skin, height=height, shirt=dict(style="plain", color=main, accent=main), sleeves="long",
                pants=dict(color=gm.get("pants", "#3a3a44"), shoes=gm.get("boots", "#3a2e26")),
                hair=dict(style="none", color=hair[1]), gm=gm, extras=list(extras), ng_hair=hair, seed=seed, glasses=False)
    return spec


# ------------------------------------------------------------------ 부품 (몸통 x ±1, y ±1, z ±0.5 / 팔·다리 x ±0.5, z ±0.5)
def apron(y0=-1.0, y1=0.55, w=1.6, color_gap=0.08):
    """몸통 앞 앞치마 판 (앞면 -0.5 에서 0.08 띄움) + 목끈 두 줄."""
    return [(0, (y0 + y1) / 2, -0.5 - color_gap - 0.03, w, y1 - y0, 0.06),
            (-0.5, 0.79, -0.5 - color_gap - 0.03, 0.12, 0.5, 0.06), (0.5, 0.79, -0.5 - color_gap - 0.03, 0.12, 0.5, 0.06)]


def apron_leg():
    """앞치마 아랫단 (다리 앞, 앞면 -0.5 에서 0.08 띄움): 무릎 위까지."""
    return [(0, 0.55, -0.61, 1.06, 0.9, 0.06)]


def apron_pocket():
    return [(0, -0.45, -0.68, 0.9, 0.4, 0.04)]                    # 앞치마 앞 -0.64 에서 0.04 앞


def belly(c=0.0):
    """통통한 배 (몸 앞면 -0.5 앞 0.06): 셔츠색 덧판."""
    return [(0, -0.3, -0.62, 1.7, 1.1, 0.12)]                    # z -0.68..-0.56


def shoulder_pad(side):
    """어깨 보호대 (팔 좌표): 팔 위 1.0 에서 0.06 위, 옆 ±0.5 에서 0.08 밖."""
    return [(0, 0.9, 0, 1.16, 0.32, 1.16), (0, 1.14, 0, 1.3, 0.16, 1.3)]


def cape(L=1.7, z0=0.58):
    """짧은 망토 (몸 뒤 0.5 에서 0.08 띄움) + 어깨 걸이."""
    return [(0, 1.0 - L / 2, z0 + 0.04, 2.1, L, 0.08), (0, 1.05, 0.0, 2.2, 0.1, 1.28)]


def cape_clasp():
    return [(-0.62, 0.86, -0.66, 0.2, 0.2, 0.06), (0.62, 0.86, -0.66, 0.2, 0.2, 0.06)]   # 어깨 걸이 앞 -0.64 에서 앞


def boot_cuff():
    return [(0, -0.56, 0, 1.12, 0.1, 1.12)]


def wrist_guard():
    return [(0, -0.48, 0, 1.14, 0.3, 1.14)]


def robe_skirt():
    """로브 아랫자락 (다리 좌표): 다리 둘레 ±0.5 에서 0.07 밖, 무릎 아래까지."""
    return [(0, 0.2, 0, 1.14, 1.4, 1.14)]


def scarf():
    """베라 머릿수건 대신 목 스카프 (몸통 윗면 1.0 위로 살짝): 목 둘레."""
    return [(0, 0.9, 0, 1.4, 0.22, 1.2)]


SKIN = ["#F5D0AE", "#F2C9A0", "#E8B48A", "#F7D7B8", "#D9A57B", "#EEC6A6", "#C98D62", "#F5D3B2"]

GAME_CAST = {
    # 하루 13살 (주인공, 초보): 연회색 반팔 + 낡은 갈색 조끼, 파란 반바지, 흰·빨강 운동화. 꿀빛 금발 곱슬.
    "gm_haru": G("#F3CDA8", ("curly_short", "#C9A060"), 151, height=0.86, kind="starter", tee="#D8DCE0", vest="#7A5A3E",
                 belt="#4A3A2C", shorts="#3E6AB0", shoe="#F2F2EE", shoe2="#D8443A"),
    # 하루 (1위가 된 뒤): 남색 가죽 갑옷 코트 + 은색 테, 짧은 남색 망토, 갈색 장화
    "gm_haru_hero": G("#F3CDA8", ("curly_short", "#C9A060"), 151, height=0.86, kind="coat", coat="#26365E", trim="#C8CED8",
                      belt="#5A3E28", pants="#2E3038", boots="#5A3E28",
                      extras=[("Torso", cape(1.6), "#1E2C50"), ("Torso", cape_clasp(), "#C8CED8")]
                      + [(l, boot_cuff(), "#6A4A30") for l in ("Left Leg", "Right Leg")]
                      + [(a, wrist_guard(), "#5A3E28") for a in ("Left Arm", "Right Arm")]),
    # 로코 아저씨 (NPC 상인, 40대 통통): 크림·초록 줄무늬 셔츠(걷은 소매) + 짙은 초록 앞치마, 밤색 웨이브 + 말린 콧수염
    "gm_roko": G("#E8B890", ("wavy_short+curl", "#6A3A22"), 152, height=1.02, kind="stripe", shirt="#F1E6CC", stripe="#5E8A5A",
                 pants="#5A4A3A", boots="#3A2C22",
                 extras=[("Torso", belly(), "#F1E6CC"), ("Torso", [(0, -0.22, -0.79, 1.7, 1.5, 0.06)], "#2F5A3A"),
                         ("Torso", [(-0.55, 0.78, -0.79, 0.14, 0.44, 0.06), (0.55, 0.78, -0.79, 0.14, 0.44, 0.06)], "#2F5A3A"),
                         ("Torso", [(0.0, -0.55, -0.85, 0.8, 0.36, 0.04)], "#3E6E48")]
                 + [(l, apron_leg(), "#2F5A3A") for l in ("Left Leg", "Right Leg")]),
    # 베라 할머니 (NPC 대장장이): 회색 올림머리, 짙은 붉은 셔츠(걷은 소매), 가죽 앞치마, 팔 토시 없음
    "gm_bera": G("#E6B896", ("top_bun", "#B8B6B2"), 153, height=0.9, kind="smith", shirt="#8A2E2A", pants="#3A3230",
                 boots="#2E2622",
                 extras=[("Torso", apron(-1.0, 0.5, 1.7), "#7A5232")] + [(l, apron_leg(), "#7A5232") for l in ("Left Leg", "Right Leg")]
                 + [("Torso", [(0.0, -0.5, -0.70, 0.7, 0.34, 0.04)], "#5E3E24")]),
    # 카이 15살 (서버 1위): 짙은 와인 레드 뾰족 머리, 검정·빨강 갑옷 재킷, 어깨 보호대
    "gm_kai": G("#EFC6A2", ("spiky", "#7A1A26"), 154, height=0.94, kind="armor", coat="#1E1E24", trim="#B8262E", belt="#3A3A42",
                glove="#2A2A30", pants="#22222A", boots="#3A1A1E",
                extras=[(a, shoulder_pad(1), "#B8262E") for a in ("Left Arm", "Right Arm")]
                + [(l, boot_cuff(), "#B8262E") for l in ("Left Leg", "Right Leg")]),
    # 퀘스트 언니 (NPC): 남색 긴 옆머리, 연보라 로브 + 금색 띠
    "gm_quest": G("#F6D6BE", ("long_side", "#24305A"), 155, height=0.94, kind="robe", robe="#A894C8", trim="#D8B860",
                  pants="#A894C8", boots="#5A4A6A",
                  extras=[(l, robe_skirt(), "#9A86BA") for l in ("Left Leg", "Right Leg")]),
    # 새 초보 소녀 (엔딩): 검정 양갈래, 연회색 반팔 + 초록 조끼, 남색 반바지
    "gm_newbie": G("#F6D2B4", ("twin_tails", "#1A1614"), 156, height=0.8, kind="starter", tee="#E2E4E6", vest="#4E7A5A",
                   belt="#3A3A3A", shorts="#2E3E6A", shoe="#F2F2EE", shoe2="#3E7AD8"),
}

# 다른 플레이어 6명: 갑옷 색·헤어 다양 (주인공과 다른 스타일)
_PL = [("#2E5E3E", "#D8C060", ("undercut", "#1a1410")), ("#5A2E6A", "#E0C8F0", ("high_pony", "#C86A2A")),
       ("#6A4A1E", "#E8B850", ("buzz", "#2a1c14")), ("#1E4A6A", "#7ADAF0", ("bob_bangs", "#E8E0D0")),
       ("#6A1E2A", "#F0A040", ("side_part", "#3a2418")), ("#3A3A42", "#7AE070", ("long_wavy", "#5a3a22"))]
for _i, (_c, _t, _h) in enumerate(_PL):
    GAME_CAST["gm_pl%d" % _i] = G(SKIN[_i], _h, 160 + _i, height=0.9 + 0.03 * (_i % 3), kind="armor", coat=_c, trim=_t,
                                  belt="#2e2e34", pants="#2a2a30", boots="#3a2e26",
                                  extras=([(a, shoulder_pad(1), _t) for a in ("Left Arm", "Right Arm")] if _i % 2 == 0 else []))
# 마을 NPC 4명: 경비(청록 튜닉), 빵집(흰 앞치마), 주민 둘
_NP = [("#3E7A7A", ("swept_back", "#2a1c14"), None), ("#C8A070", ("bob_girl", "#5a3a22"), "#F4F0E8"),
       ("#7A6A9A", ("mop_kid", "#3a2418"), None), ("#9A5A3A", ("low_pony", "#1e1612"), "#E8D8B8")]
for _i, (_c, _h, _ap) in enumerate(_NP):
    ex = [("Torso", apron(-1.0, 0.4, 1.5), _ap)] if _ap else []
    GAME_CAST["gm_npc%d" % _i] = G(SKIN[(_i + 3) % 8], _h, 170 + _i, height=0.95 + 0.03 * (_i % 2), kind="tunic", tunic=_c,
                                   belt="#3a2e26", pants="#4a4038", boots="#3a2e26", extras=ex)


def build(eng, name, spec):
    WC.build(eng, name, spec)


if __name__ == "__main__":
    eng = sys.argv[1]
    if eng == "--check":
        nbad = 0
        for n, s in GAME_CAST.items():
            for b in check_gaps(s) + mesh_check(n, s):
                nbad += 1
                print(n, b)
        print("check:", len(GAME_CAST), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in (sys.argv[2:] or list(GAME_CAST)):
        build(eng, n, GAME_CAST[n])
