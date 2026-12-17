# -*- coding: utf-8 -*-
"""왕국 전투 영상용 오리지널 캐릭터 (검이 주인을 고르는 세상).

make_cast.py 가 불러 쓴다. 옷 무늬는 kingdom_color() 가 픽셀마다 정하고, 투구/왕관/망토/수염 같은 장식은
spec["extras"] = [(부위, 상자 목록, 색), ...] 로 블록 메시를 붙인다. 전부 코드로 직접 그린 자체 디자인.

부위 좌표: 몸통 x ±1, y ±1, z ±0.5 / 머리 ±0.6 / 팔·다리 x,z ±0.5, y ±1. 앞쪽은 -z.
"""
import math

import numpy as np


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


def shade(c, k):
    return np.clip(c * k, 0, 255)


GOLD = "#E8B83A"
LEATHER = "#6B4428"


# ------------------------------------------------------------------ 문장 (가슴 무늬)
def emblem_hit(kind, x, y):
    """가슴 가운데(0, 0.15) 기준 무늬 모양 안이면 True."""
    u, v = x, y - 0.15
    if kind == "sword":            # 청람 왕국: 위로 선 검
        return (abs(u) < 0.07 and -0.45 < v < 0.4) or (abs(v + 0.18) < 0.06 and abs(u) < 0.25) or \
               (abs(u) < 0.1 and -0.55 < v < -0.45)
    if kind == "flame":            # 적국 흑염: 불꽃
        r = math.hypot(u, v + 0.1)
        ang = math.atan2(v + 0.1, u)
        top = 0.28 + 0.16 * max(0.0, math.sin(ang)) * (0.6 + 0.4 * math.cos(6 * ang))
        return r < top and v < 0.42
    if kind == "crown":
        if -0.15 < v < 0.02 and abs(u) < 0.36:
            return True
        return 0.02 <= v < 0.28 and abs(u) < 0.36 and (abs(u) % 0.24) < 0.1
    if kind == "wheat":            # 마을 사람
        return (abs(u) < 0.04 and -0.4 < v < 0.3) or (abs(abs(u) - 0.1) < 0.05 and -0.1 < v < 0.3 and
                                                      int((v + 1) * 12) % 2 == 0)
    return False


# ------------------------------------------------------------------ 옷 색칠
def kingdom_color(part, p, n, spec):
    k = spec.get("kingdom")
    if not k:
        return None
    x, y, z = p
    front = n[2] < -0.5
    back = n[2] > 0.5
    side = abs(n[0]) > 0.5
    skin = hexc(spec["skin"])
    style = k["torso"]
    base = hexc(k["color"])
    acc = hexc(k.get("accent", GOLD))
    metal = hexc(k.get("metal", "#9AA3AE"))
    emb = k.get("emblem")
    emb_col = hexc(k.get("emblem_color", "#FFFFFF"))

    if part == "Torso":
        belt = -0.62 < y < -0.42
        if style == "armor":                         # 판금 갑옷
            c = metal.copy()
            if front and abs(x) < 0.75 and y > -0.4:
                c = shade(metal, 1.12)               # 가슴판
            if abs(y + 0.05) < 0.025 or abs(y + 0.3) < 0.025:
                c = shade(metal, 0.7)                # 판 이음새
            if (front or back) and (abs(x) > 0.9 or y > 0.88):
                c = acc                              # 테두리
            if front and emb and emblem_hit(emb, x, y):
                c = emb_col
            if belt:
                c = hexc(LEATHER)
                if front and abs(x) < 0.14:
                    c = hexc(GOLD)
            if front and y < -0.62 and int((x + 1) * 3) % 2 == 0:
                c = shade(metal, 0.85)               # 허리 비늘
            return c
        if style == "tabard":                        # 사슬 갑옷 위 문장 겉옷
            c = metal.copy()
            if int((x + 1) * 14) % 2 ^ int((y + 1) * 14) % 2:
                c = shade(metal, 0.86)               # 사슬 무늬
            if (front or back) and abs(x) < 0.62:
                c = base.copy()
                if abs(abs(x) - 0.58) < 0.04:
                    c = acc
                if front and emb and emblem_hit(emb, x, y):
                    c = emb_col
            if belt:
                c = hexc(LEATHER)
                if front and abs(x) < 0.12:
                    c = hexc(GOLD)
            return c
        if style == "royal":                         # 왕족 더블릿
            c = base.copy()
            if front and abs(x) < 0.08:
                c = acc                              # 가운데 금줄
            if front and abs(abs(x) - 0.3) < 0.04 and int((y + 1) * 5) % 2 == 0:
                c = acc                              # 금단추
            if y > 0.72:
                c = hexc("#F4F1EA")                  # 흰 털 깃
                if int((x + 2) * 5) % 3 == 0 and int((y + 1) * 10) % 2 == 0 and not side:
                    c = hexc("#222222")
            if front and abs((x + 1) - (1 - y) * 1.0) < 0.12 and y < 0.72:
                c = hexc(k.get("sash", "#C8303A"))   # 어깨띠
            if belt:
                c = acc
            return c
        if style == "tunic":                         # 견습 기사 튜닉
            c = base.copy()
            if front and y > 0.55 and abs(x) < (y - 0.55) * 0.9:
                c = skin                             # V넥
            if front and y > 0.55 and abs(abs(x) - (y - 0.55) * 0.9) < 0.05:
                c = acc
            if front and emb and emblem_hit(emb, x * 1.6, (y - 0.15) * 1.6 + 0.15 + 0.05):
                c = emb_col
            if belt:
                c = hexc(LEATHER)
                if front and abs(x) < 0.12:
                    c = hexc(GOLD)
            if y < -0.85:
                c = acc                              # 밑단
            return c
        if style == "peasant":                       # 마을 사람
            c = base.copy()
            if front and abs(x) < 0.7 and y < 0.4:
                c = acc                              # 앞치마
            if belt:
                c = hexc("#C8A878")                  # 새끼줄 허리띠
            if front and y > 0.75 and abs(x) < 0.3:
                c = skin
            return c
        return None

    if part in ("Left Arm", "Right Arm"):
        arms = k.get("arms", "sleeve")
        if arms == "armor":
            if y < -0.8:
                return shade(metal, 0.6)             # 건틀릿
            c = metal.copy()
            if y > 0.45:
                c = shade(metal, 1.1)                # 어깨
            if abs(y - 0.45) < 0.04 or abs(y + 0.2) < 0.04:
                c = shade(metal, 0.7)
            if abs(y + 0.62) < 0.08:
                c = acc                              # 팔목 띠
            return c
        if arms == "mail":
            if y < -0.82:
                return hexc(LEATHER)                 # 가죽 장갑
            c = metal.copy()
            if int((x + 1) * 14) % 2 ^ int((y + 1) * 14) % 2:
                c = shade(metal, 0.86)
            if y > 0.55:
                c = base
            return c
        if y < -0.82:
            return hexc(LEATHER) if k.get("gloves") else skin
        sl = hexc(k.get("sleeve", k["color"]))
        if arms == "short" and y < 0.2:
            return skin
        c = sl.copy()
        if -0.82 <= y < -0.62:
            c = acc if k["torso"] != "peasant" else shade(sl, 0.8)   # 소매 끝
        return c

    if part in ("Left Leg", "Right Leg"):
        legs = k.get("legs", "boots")
        pc = hexc(spec["pants"]["color"])
        boot = hexc(spec["pants"]["shoes"])
        if legs == "armor":
            if y < -0.72:
                return shade(metal, 0.55)
            c = metal.copy()
            if abs(y + 0.05) < 0.16 and front:
                c = shade(metal, 1.15)               # 무릎판
            if y > 0.6:
                c = pc                               # 허벅지 천
            return c
        if y < -0.35:
            c = boot.copy()
            if abs(y + 0.4) < 0.05:
                c = shade(boot, 1.25)                # 부츠 접힌 단
            if y < -0.95:
                c = shade(boot, 0.6)
            return c
        c = pc.copy()
        if y > 0.9:
            c = shade(pc, 0.75)
        return c
    return None


# ------------------------------------------------------------------ 장식 블록 (머리 기준 ±0.6, 앞 -z)
def helmet_full(plume=None):
    """얼굴까지 덮는 기사 투구 + 눈 틈. (색은 따로: 틈은 검정 extras)"""
    B = [(0, 0.05, 0.0, 1.36, 1.36, 1.36),        # 통
         (0, 0.78, 0.0, 1.1, 0.2, 1.1),           # 윗판
         (0, 0.3, -0.7, 0.18, 0.7, 0.08)]         # 코 가리개 능선
    return B


def helmet_slit():
    return [(-0.3, 0.18, -0.69, 0.42, 0.1, 0.04), (0.3, 0.18, -0.69, 0.42, 0.1, 0.04)]


def plume():
    return [(0, 1.0, 0.1, 0.18, 0.3, 0.5), (0, 1.12, 0.35, 0.18, 0.3, 0.5), (0, 1.05, 0.62, 0.18, 0.35, 0.35),
            (0, 0.85, 0.75, 0.18, 0.4, 0.2)]


def kettle_helm():
    return [(0, 0.66, 0.0, 1.34, 0.34, 1.34), (0, 0.88, 0.0, 1.0, 0.16, 1.0),
            (0, 0.5, 0.0, 1.7, 0.06, 1.7)]       # 챙


def open_helm():
    return [(0, 0.66, 0.02, 1.34, 0.36, 1.34), (0, 0.9, 0.02, 0.9, 0.14, 0.9),
            (-0.64, 0.15, 0.1, 0.1, 0.75, 1.1), (0.64, 0.15, 0.1, 0.1, 0.75, 1.1),
            (0, 0.15, 0.64, 1.28, 0.75, 0.1),
            (0, 0.25, -0.68, 0.12, 0.5, 0.06)]   # 코 가리개


def crown():
    B = []
    for (cx, cz, sx, sz) in [(0, -0.62, 1.32, 0.08), (0, 0.62, 1.32, 0.08), (-0.62, 0, 0.08, 1.32), (0.62, 0, 0.08, 1.32)]:
        B.append((cx, 0.78, cz, sx, 0.22, sz))
    for (px, pz) in [(-0.5, -0.62), (0, -0.62), (0.5, -0.62), (-0.5, 0.62), (0, 0.62), (0.5, 0.62),
                     (-0.62, 0), (0.62, 0)]:
        B.append((px, 0.98, pz, 0.14, 0.2, 0.1 if abs(pz) > 0.5 else 0.14))
    return B


def crown_gem():
    return [(0, 0.78, -0.67, 0.16, 0.14, 0.04)]


def headband():
    return [(0, 0.38, -0.62, 1.3, 0.12, 0.05), (0, 0.38, 0.62, 1.3, 0.12, 0.05),
            (-0.62, 0.38, 0, 0.05, 0.12, 1.3), (0.62, 0.38, 0, 0.05, 0.12, 1.3),
            (0.15, 0.3, 0.72, 0.14, 0.3, 0.1), (0.32, 0.22, 0.72, 0.14, 0.3, 0.1)]   # 뒤로 날리는 끈


def beard():
    return [(0, -0.48, -0.64, 1.2, 0.26, 0.1), (-0.55, -0.2, -0.5, 0.14, 0.6, 0.3), (0.55, -0.2, -0.5, 0.14, 0.6, 0.3),
            (0, -0.66, -0.6, 0.6, 0.18, 0.12), (0, -0.2, -0.65, 0.5, 0.08, 0.06)]   # 콧수염


def cape(length=3.2):
    """몸통 등 뒤 망토 (몸통 좌표)."""
    top = 0.98
    return [(0, top - length / 2, 0.6, 2.06, length, 0.08), (0, 0.98, 0.3, 2.1, 0.1, 0.62)]


def cape_clasp():
    return [(-0.75, 0.88, -0.53, 0.22, 0.22, 0.06), (0.75, 0.88, -0.53, 0.22, 0.22, 0.06)]


def pauldron():
    return [(0, 0.9, 0, 1.2, 0.36, 1.2), (0, 0.66, 0, 1.12, 0.14, 1.12)]


def scar():
    return [(0.32, 0.12, -0.605, 0.05, 0.4, 0.01)]


def scabbard():
    """왼쪽 허리 칼집 (몸통 좌표, 뒤로 비스듬히는 못 하므로 세로)."""
    return [(-1.08, -1.1, -0.1, 0.16, 1.5, 0.22), (-1.08, -0.38, -0.1, 0.24, 0.08, 0.3)]


def hood():
    return [(0, 0.62, 0.05, 1.4, 0.3, 1.4), (-0.67, 0.1, 0.1, 0.1, 1.1, 1.3), (0.67, 0.1, 0.1, 0.1, 1.1, 1.3),
            (0, 0.1, 0.68, 1.4, 1.1, 0.1), (0, 0.55, 0.9, 0.5, 0.4, 0.3)]


def feather_cap():
    return [(0, 0.68, 0.0, 1.3, 0.22, 1.3), (0, 0.6, -0.4, 1.4, 0.06, 0.7), (0.55, 0.95, 0.3, 0.08, 0.5, 0.14)]


def veil_tiara():
    return [(0, 0.74, -0.5, 1.0, 0.12, 0.08), (0, 0.84, -0.54, 0.18, 0.12, 0.04)]


def chef_hat():
    return [(0, 0.7, 0, 1.2, 0.2, 1.2), (0, 1.0, 0, 1.3, 0.45, 1.3)]


def quiver():
    return [(0.5, 0.2, 0.68, 0.4, 1.5, 0.4)]


def knight_hair():
    """쌍둥이 머리: 옆으로 넘긴 긴 앞머리 + 목까지 내려오는 뒷머리 + 작게 묶은 꽁지 (이번 영상 전용)."""
    B = [(0, 0.68, 0.04, 1.32, 0.2, 1.3),                       # 정수리
         (0, 0.2, 0.64, 1.32, 1.0, 0.16),                       # 뒷머리 (목까지)
         (-0.65, 0.22, 0.1, 0.12, 0.9, 1.12), (0.65, 0.32, 0.1, 0.12, 0.7, 1.12),   # 옆머리 (왼쪽이 더 김)
         (-0.66, -0.3, -0.3, 0.12, 0.35, 0.3)]                  # 왼쪽 귀밑 한 가닥
    for i, (x, l) in enumerate([(-0.45, 0.42), (-0.15, 0.36), (0.15, 0.28), (0.42, 0.2)]):   # 옆으로 쓸린 앞머리
        B.append((x, 0.6 - l / 2, -0.64, 0.32, l, 0.1))
    B.append((-0.25, 0.72, -0.5, 0.8, 0.16, 0.3))              # 앞머리 볼륨
    B.append((0, 0.1, 0.8, 0.26, 0.26, 0.2))                   # 묶은 매듭
    B.append((0, -0.2, 0.84, 0.18, 0.45, 0.14))                # 꽁지
    return B


# ------------------------------------------------------------------ 캐릭터
SKIN_HERO = "#F2C9A0"
KINGDOM_CAST = {
    # 나 (청람 왕국 견습 기사, 13살)
    "kg_hero": dict(skin=SKIN_HERO, height=1.06, shirt=dict(style="tunic", color="#2E6FD0", accent="#F2F2F2"),
                    sleeves="long", pants=dict(color="#E9E2D0", shoes="#5A3A22"),
                    hair=dict(style="none", color="#2A1C14"),
                    kingdom=dict(torso="tunic", color="#2E6FD0", accent="#F2D16B", emblem="sword",
                                 emblem_color="#F4F4F4", arms="sleeve", sleeve="#E9E2D0", gloves=True),
                    extras=[("Head", knight_hair(), "#2A1C14"), ("Head", headband(), "#F2F2F2"),
                            ("Torso", scabbard(), "#5A3A22")]),
    # 형 (적국 왕자, 투구 벗은 모습): 나와 같은 얼굴/피부/머리
    "kg_twin": dict(skin=SKIN_HERO, height=1.06, shirt=dict(style="armor", color="#1E1E24", accent="#C8303A"),
                    sleeves="long", pants=dict(color="#2A1416", shoes="#111111"),
                    hair=dict(style="none", color="#2A1C14"),
                    kingdom=dict(torso="armor", color="#1E1E24", accent="#C8303A", metal="#34343C",
                                 emblem="flame", emblem_color="#E2462E", arms="armor", legs="armor"),
                    extras=[("Head", knight_hair(), "#2A1C14"), ("Torso", cape(3.4), "#9E1F2A"),
                            ("Torso", cape_clasp(), GOLD), ("Left Arm", pauldron(), "#2A2A31"),
                            ("Right Arm", pauldron(), "#2A2A31"), ("Head", scar(), "#B5735A")]),
    # 형 (투구 쓴 모습): 얼굴이 안 보임
    "kg_twin_helm": dict(skin=SKIN_HERO, height=1.06, shirt=dict(style="armor", color="#1E1E24", accent="#C8303A"),
                         sleeves="long", pants=dict(color="#2A1416", shoes="#111111"),
                         hair=dict(style="none", color="#000000"),
                         kingdom=dict(torso="armor", color="#1E1E24", accent="#C8303A", metal="#34343C",
                                      emblem="flame", emblem_color="#E2462E", arms="armor", legs="armor"),
                         extras=[("Torso", cape(3.4), "#9E1F2A"), ("Torso", cape_clasp(), GOLD),
                                 ("Left Arm", pauldron(), "#2A2A31"), ("Right Arm", pauldron(), "#2A2A31"),
                                 ("Head", helmet_full(), "#2C2C33"), ("Head", helmet_slit(), "#0A0A0A"),
                                 ("Head", plume(), "#C8303A")]),
    # 아빠 (청람 왕국 장군)
    "kg_dad": dict(skin="#E3AE84", height=1.15, shirt=dict(style="armor", color="#2E6FD0", accent=GOLD),
                   sleeves="long", pants=dict(color="#2A3A5C", shoes="#3A2618"),
                   hair=dict(style="slick", color="#8C8C8C"),
                   kingdom=dict(torso="tabard", color="#2E6FD0", accent=GOLD, metal="#A7AFB9",
                                emblem="sword", emblem_color="#F4F4F4", arms="armor", legs="armor"),
                   extras=[("Torso", cape(3.6), "#1F3F8A"), ("Torso", cape_clasp(), GOLD),
                           ("Left Arm", pauldron(), "#B8C0CA"), ("Right Arm", pauldron(), "#B8C0CA"),
                           ("Head", beard(), "#8C8C8C"), ("Head", scar(), "#B5735A")]),
    # 청람 왕
    "kg_king": dict(skin="#F0C49C", height=1.12, shirt=dict(style="royal", color="#5B2E8C", accent=GOLD),
                    sleeves="long", pants=dict(color="#3A2050", shoes="#2A1A12"),
                    hair=dict(style="bob", color="#D8D8D8"),
                    kingdom=dict(torso="royal", color="#5B2E8C", accent=GOLD, sash="#2E6FD0",
                                 arms="sleeve", sleeve="#5B2E8C"),
                    extras=[("Torso", cape(3.8), "#B0242E"), ("Head", crown(), GOLD), ("Head", crown_gem(), "#2E9AE0"),
                            ("Head", beard(), "#D8D8D8")]),
    # 청람 병사
    "kg_soldier": dict(skin="#E8B88E", height=1.1, shirt=dict(style="tabard", color="#2E6FD0", accent="#F2F2F2"),
                       sleeves="long", pants=dict(color="#4B4B52", shoes="#3A2618"),
                       hair=dict(style="none", color="#000000"),
                       kingdom=dict(torso="tabard", color="#2E6FD0", accent="#F2F2F2", metal="#9AA3AE",
                                    emblem="sword", emblem_color="#F4F4F4", arms="mail"),
                       extras=[("Head", open_helm(), "#A7AFB9")]),
    # 적국 병사
    "kg_enemy": dict(skin="#D9A57B", height=1.1, shirt=dict(style="tabard", color="#8E1B24", accent="#1A1A1A"),
                     sleeves="long", pants=dict(color="#2A2A2A", shoes="#1A1A1A"),
                     hair=dict(style="none", color="#000000"),
                     kingdom=dict(torso="tabard", color="#8E1B24", accent="#1A1A1A", metal="#55555E",
                                  emblem="flame", emblem_color="#F2A33A", arms="mail"),
                     extras=[("Head", kettle_helm(), "#3A3A42")]),
    # 마을 사람 (군중)
    "kg_villager": dict(skin="#F4CDA8", height=1.05, shirt=dict(style="peasant", color="#A0743E", accent="#EFE6D0"),
                        sleeves="long", pants=dict(color="#5B4632", shoes="#3A2618"),
                        hair=dict(style="ponytail", color="#6B3B1E"),
                        kingdom=dict(torso="peasant", color="#7E9A52", accent="#EFE6D0", arms="sleeve",
                                     sleeve="#7E9A52")),
    "kg_villager2": dict(skin="#D9A57B", height=1.12, shirt=dict(style="peasant", color="#A0743E", accent="#D8C8A8"),
                         sleeves="long", pants=dict(color="#4B3A2E", shoes="#2A1A12"),
                         hair=dict(style="buzz", color="#2A2018"),
                         kingdom=dict(torso="peasant", color="#A0743E", accent="#D8C8A8", arms="short")),
    # ---- 배경 인물 (군중을 다양하게)
    "kg_guard": dict(skin="#E2AE84", height=1.14, shirt=dict(style="armor", color="#C9A23A", accent="#2E6FD0"),
                     sleeves="long", pants=dict(color="#2E6FD0", shoes="#3A2618"), hair=dict(style="none", color="#000000"),
                     kingdom=dict(torso="armor", color="#C9A23A", accent="#2E6FD0", metal="#D9B64E",
                                  emblem="crown", emblem_color="#2E6FD0", arms="armor", legs="armor"),
                     extras=[("Head", helmet_full(), "#D9B64E"), ("Head", helmet_slit(), "#0A0A0A"),
                             ("Head", plume(), "#2E6FD0"), ("Torso", cape(3.0), "#2E6FD0")]),
    "kg_archer": dict(skin="#F2C8A2", height=1.08, shirt=dict(style="tunic", color="#3E7A3A", accent="#C8A878"),
                      sleeves="long", pants=dict(color="#4B3A2E", shoes="#3A2618"), hair=dict(style="none", color="#000000"),
                      kingdom=dict(torso="tunic", color="#3E7A3A", accent="#C8A878", arms="sleeve", sleeve="#2F5E2C",
                                   gloves=True),
                      extras=[("Head", hood(), "#2F5E2C"), ("Torso", quiver(), LEATHER)]),
    "kg_noble": dict(skin="#F7D7B8", height=1.06, shirt=dict(style="royal", color="#2E9A8E", accent=GOLD),
                     sleeves="long", pants=dict(color="#2E9A8E", shoes="#F2F2F2", style="skirt"),
                     hair=dict(style="bun", color="#C88A3A"),
                     kingdom=dict(torso="royal", color="#2E9A8E", accent=GOLD, sash="#F2F2F2", arms="sleeve",
                                  sleeve="#2E9A8E", legs="boots"),
                     extras=[("Head", veil_tiara(), GOLD)]),
    "kg_merchant": dict(skin="#D9A57B", height=1.1, shirt=dict(style="peasant", color="#C8692E", accent="#F2E2B8"),
                        sleeves="long", pants=dict(color="#3A3A42", shoes="#2A1A12"), hair=dict(style="none", color="#000000"),
                        kingdom=dict(torso="peasant", color="#C8692E", accent="#F2E2B8", arms="sleeve", sleeve="#C8692E"),
                        extras=[("Head", feather_cap(), "#7A2E5C"), ("Head", beard(), "#3A2418")]),
    "kg_baker": dict(skin="#F4CDA8", height=1.1, shirt=dict(style="peasant", color="#F2F2F2", accent="#E0D2B8"),
                     sleeves="long", pants=dict(color="#6B5A4E", shoes="#2B2B2B"), hair=dict(style="none", color="#000000"),
                     kingdom=dict(torso="peasant", color="#F2F2F2", accent="#E8C8A0", arms="short"),
                     extras=[("Head", chef_hat(), "#FAFAFA")]),
    "kg_kid": dict(skin="#F5D0AE", height=0.82, shirt=dict(style="peasant", color="#E0B83A", accent="#F2E6C8"),
                   sleeves="short", pants=dict(color="#6B4428", shoes="#3A2618"), hair=dict(style="bowl", color="#1E1E1E"),
                   kingdom=dict(torso="tunic", color="#E0B83A", accent="#8E5A2E", arms="short")),
    "kg_girl": dict(skin="#F7D7B8", height=0.84, shirt=dict(style="peasant", color="#D86A8E", accent="#F2F2F2"),
                    sleeves="short", pants=dict(color="#D86A8E", shoes="#F2F2F2", style="skirt"),
                    hair=dict(style="bob", color="#8A4B22"),
                    kingdom=dict(torso="peasant", color="#D86A8E", accent="#F2F2F2", arms="short", legs="boots")),
    "kg_enemy_captain": dict(skin="#C98D62", height=1.16, shirt=dict(style="armor", color="#3A2A2A", accent="#E2462E"),
                             sleeves="long", pants=dict(color="#2A1416", shoes="#111111"), hair=dict(style="none", color="#000000"),
                             kingdom=dict(torso="armor", color="#3A2A2A", accent="#E2462E", metal="#4A3E3E",
                                          emblem="flame", emblem_color="#E2462E", arms="armor", legs="armor"),
                             extras=[("Head", open_helm(), "#4A3E3E"), ("Head", beard(), "#1A1A1A"),
                                     ("Left Arm", pauldron(), "#5A4A4A"), ("Right Arm", pauldron(), "#5A4A4A"),
                                     ("Torso", cape(3.2), "#3A0E12")]),
    "kg_enemy_archer": dict(skin="#E2AE84", height=1.08, shirt=dict(style="tunic", color="#5A1A20", accent="#1A1A1A"),
                            sleeves="long", pants=dict(color="#2A2A2A", shoes="#1A1A1A"), hair=dict(style="none", color="#000000"),
                            kingdom=dict(torso="tunic", color="#5A1A20", accent="#1A1A1A", emblem="flame",
                                         emblem_color="#F2A33A", arms="sleeve", sleeve="#2A2A2A", gloves=True),
                            extras=[("Head", hood(), "#1E1E22"), ("Torso", quiver(), "#2A1A12")]),
}
