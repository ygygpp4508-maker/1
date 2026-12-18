# -*- coding: utf-8 -*-
"""5편 "1cm 뜨기" 오리지널 캐릭터: 현대 동네 + 능력 학교 교복 (전부 코드로 직접 그린 자체 디자인, 2026-12).

make_cast.py 가 불러 쓴다. 옷 무늬는 ilcm_color() 가 픽셀마다 정하고 (spec["uni"]), 머리카락·꽃핀·안경·
의사 가운 자락 같은 입체 장식은 spec["extras"] = [(부위, 상자 목록, 색), ...] 블록 메시로 붙인다.

부위 좌표: 몸통 x ±1, y ±1, z ±0.5 / 머리 ±0.6 / 팔·다리 x,z ±0.5, y ±1. 앞쪽은 -z.
"""
import numpy as np


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


def shade(c, k):
    return np.clip(c * k, 0, 255)


# ------------------------------------------------------------------ 옷 색칠
def ilcm_color(part, p, n, spec):
    u = spec.get("uni")
    if not u:
        return None
    x, y, z = p
    front = n[2] < -0.5
    back = n[2] > 0.5
    side = abs(n[0]) > 0.5
    skin = hexc(spec["skin"])
    kind = u["kind"]
    base = hexc(u["color"])
    if part == "Torso":
        c = base.copy()
        if kind == "blazer":                          # 교복 재킷: V 깃 + 흰 셔츠 + 넥타이 + 명찰 + 단추
            shirt = hexc(u.get("shirt", "#F4F4F2"))
            tie = hexc(u.get("tie", "#B8282E"))
            if front:
                v = 0.42 * (y + 0.15) / 1.15           # V 깃 반폭
                if y > -0.15 and abs(x) < v:
                    c = shirt
                    if abs(x) < 0.07 + max(0, (0.05 - y) * 0.06) and y < 0.86:
                        c = tie
                        if int((y + 1) * 9) % 3 == 0:
                            c = shade(tie, 0.75)       # 넥타이 사선 줄무늬
                    if y > 0.86 and abs(x) < 0.12:
                        c = shade(tie, 0.85)           # 매듭
                elif y > -0.15 and abs(abs(x) - v) < 0.06:
                    c = shade(base, 0.72)              # 깃 선
                if abs(x + 0.55) < 0.17 and abs(y - 0.45) < 0.06:
                    c = hexc("#F2F2F2")                # 명찰
                if abs(x + 0.55) < 0.17 and abs(y - 0.45) < 0.02:
                    c = hexc("#303030")
                if abs(x - 0.55) < 0.13 and abs(y - 0.48) < 0.13:
                    c = hexc(u.get("badge", "#E8C24A"))  # 학교 문장
                if y <= -0.15 and abs(x - 0.12) < 0.05 and int((y + 1) * 6) % 2 == 0:
                    c = hexc("#D8C070")                # 단추
                if y <= -0.15 and abs(x) < 0.03:
                    c = shade(base, 0.75)
            if back and u.get("bolt"):                 # 류진: 등에 번개 마크
                yy = y - 0.05
                bx = 0.0
                if 0.1 < yy < 0.6:
                    bx = (yy - 0.1) * 0.9 - 0.1
                elif -0.1 < yy <= 0.1:
                    bx = 0.2 - (yy + 0.1) * 2.0
                elif -0.6 < yy <= -0.1:
                    bx = (yy + 0.1) * 0.9 + 0.2
                if -0.6 < yy < 0.6 and abs(x - bx) < 0.16:
                    c = hexc("#FFD21F")
                if -0.6 < yy < 0.6 and abs(abs(x - bx) - 0.16) < 0.03:
                    c = hexc("#C89A00")
            if y < -0.88:
                c = shade(c, 0.8)
            return c
        if kind == "hoodie":                           # 하준: 회색 후드티 (주머니, 끈, 등 후드)
            acc = hexc(u.get("accent", "#F0F0F0"))
            if front and -0.75 < y < -0.12 and abs(x) < 0.62:
                c = shade(base, 0.86)
                if abs(abs(x) - 0.62) < 0.04 or abs(y + 0.12) < 0.04:
                    c = shade(base, 0.74)
            if front and 0.2 < y < 0.88 and abs(abs(x) - 0.22) < 0.045:
                c = acc
            if front and y > 0.84 and abs(x) < 0.48:
                c = shade(base, 0.72)
            if back and y > 0.35 and abs(x) < 0.72:
                c = shade(base, 0.84)
                if abs(abs(x) - 0.72) < 0.04 or abs(y - 0.35) < 0.04:
                    c = shade(base, 0.7)
            if front and abs(x - 0.0) < 0.2 and abs(y - 0.32) < 0.14 and u.get("logo"):
                c = hexc(u["logo"])                    # 가슴 작은 로고
            if y < -0.86:
                c = shade(c, 0.8)
            return c
        if kind == "cardigan":                         # 소미: 연두 카디건 + 흰 블라우스 + 리본
            inner = hexc(u.get("inner", "#FFFFFF"))
            if front and abs(x) < 0.34:
                c = inner
                if y > 0.72 and abs(x) < 0.2:
                    c = hexc(u.get("ribbon", "#E0526E"))
            if front and abs(abs(x) - 0.38) < 0.04 and int((y + 1) * 5) % 2 == 0:
                c = hexc("#F5F0DC")
            if front and abs(abs(x) - 0.62) < 0.15 and -0.6 < y < -0.3:
                c = shade(base, 0.85)                  # 주머니
            if int((y + 1) * 14) % 2 == 0 and not front:
                c = shade(base, 0.94)                  # 니트 결
            if y < -0.86:
                c = shade(base, 0.8)
            return c
        if kind == "coat":                             # 의사 가운: 흰 가운 + 안쪽 셔츠/넥타이 + 청진기
            inner = hexc(u.get("inner", "#8FB8E0"))
            if front:
                v = 0.3 * (y + 0.3) / 1.3
                if y > -0.3 and abs(x) < v:
                    c = inner
                    if abs(x) < 0.05:
                        c = hexc(u.get("tie", "#2E4A7A"))
                if abs(x + 0.55) < 0.16 and abs(y - 0.4) < 0.12:
                    c = hexc("#DDE6F0")                # 가슴 주머니
                if abs(x + 0.5) < 0.03 and 0.28 < y < 0.6:
                    c = hexc("#2E6FD0")                # 펜
                if abs(x - 0.1) < 0.03 and y < -0.3 and int((y + 1) * 6) % 2 == 0:
                    c = hexc("#C8C8C8")
                if u.get("steth") and (abs(np.hypot(x - 0.0, y - 0.55) - 0.42) < 0.035 and y < 0.55):
                    c = hexc("#2A2A2A")
            if side and y < -0.5:
                c = shade(base, 0.92)
            return c
        if kind == "scrubs":                           # 간호사: 민트 수술복
            if front and y > 0.6 and abs(x) < 0.32 - (1.0 - y) * 0.3 + 0.12:
                c = shade(base, 0.8)
            if front and abs(x - 0.5) < 0.16 and abs(y - 0.3) < 0.12:
                c = shade(base, 0.88)
            return c
        if kind == "track":                            # 체육 선생님: 트레이닝복 (어깨 흰 줄, 지퍼)
            if (abs(abs(x) - 0.92) < 0.06) or (side and abs(z) < 0.08):
                c = hexc("#F2F2F2")
            if front and abs(x) < 0.035:
                c = hexc("#D8D8D8")
            if front and y > 0.82 and abs(x) < 0.35:
                c = shade(base, 0.75)
            return c
        if kind == "tee":                              # 동네 아이: 티셔츠 (가로 줄/로고)
            acc = hexc(u.get("accent", "#FFFFFF"))
            if u.get("stripe") and int((y + 1) * 3.5) % 2:
                c = acc
            if front and u.get("dot") and np.hypot(x, y - 0.2) < 0.32:
                c = acc
            if front and y > 0.86 and abs(x) < 0.35:
                c = shade(base, 0.75)
            return c
        if kind == "blouse":                           # 엄마: 블라우스 + 앞치마
            if front and abs(x) < 0.7 and y < 0.55:
                c = hexc(u.get("apron", "#F2E6CC"))
                if abs(y - 0.55) < 0.04 or abs(abs(x) - 0.7) < 0.03:
                    c = shade(hexc(u.get("apron", "#F2E6CC")), 0.8)
            if front and y > 0.8 and abs(x) < 0.3:
                c = hexc("#FFFFFF")
            return c
        return c
    if part in ("Left Arm", "Right Arm"):
        long_ = u.get("sleeves", "long") == "long"
        if y < -0.82:
            return skin
        if not long_ and y < 0.25:
            return skin
        arm = hexc(u.get("arm", u["color"]))
        c = arm.copy()
        if kind == "track" and abs(z) < 0.08 and (n[0] != 0):
            c = hexc("#F2F2F2")
        if kind == "track" and (abs(n[0]) > 0.5) and abs(z) < 0.1:
            c = hexc("#F2F2F2")
        if kind == "hoodie" and -0.82 <= y < -0.62:
            c = shade(arm, 0.82)                       # 시보리
        if kind == "cardigan" and -0.82 <= y < -0.66:
            c = shade(arm, 0.85)
        if kind == "blazer" and -0.82 <= y < -0.7:
            c = shade(arm, 0.78)
            if abs(x) < 0.1 and front:
                c = hexc("#D8C070")
        if kind == "blazer" and -0.86 <= y < -0.82:
            return hexc(u.get("shirt", "#F4F4F2"))
        if long_ and -0.82 <= y < -0.66 and kind not in ("hoodie", "cardigan", "blazer"):
            c = shade(c, 0.85)
        return c
    if part in ("Left Leg", "Right Leg"):
        pants = spec["pants"]
        pc, shoe = hexc(pants["color"]), hexc(pants["shoes"])
        if y < -0.72:
            c = shoe if y > -0.98 else shade(shoe, 0.6)
            if spec.get("burnt") and y <= -0.86:
                c = hexc("#2A2420")                    # 하준: 번개에 그을린 밑창
            if front and -0.9 < y < -0.78 and abs(x) < 0.35 and pants.get("lace"):
                c = hexc(pants["lace"])
            return c
        if pants.get("style") == "skirt":
            if y > 0.15:
                c = pc.copy()
                if pants.get("check") and (int((x + 1) * 5) + int((y + 1) * 5)) % 2 == 0:
                    c = shade(pc, 0.82)
                return c
            return hexc(pants.get("socks", "#F2F2F2")) if y < -0.35 else skin
        c = pc.copy()
        if pants.get("jeans") and front and abs(x) < 0.04:
            c = shade(pc, 0.85)
        if pants.get("stripe") and abs(n[0]) > 0.5 and abs(z) < 0.08:
            c = hexc("#F2F2F2")
        if y > 0.9:
            c = shade(pc, 0.75)
        return c
    return None


# ------------------------------------------------------------------ 입체 장식 (머리 좌표: 중심 0, ±0.6, 앞 -z)
def messy_hair():
    """하준: 덥수룩한 검은 머리, 앞머리가 눈썹까지 삐죽삐죽."""
    B = [(0, 0.66, 0.02, 1.32, 0.24, 1.3), (0, 0.28, 0.63, 1.3, 0.86, 0.14)]
    for sx in (-0.65, 0.65):
        B.append((sx, 0.3, 0.12, 0.12, 0.66, 1.1))
    for i, (x, l, zz) in enumerate([(-0.45, 0.34, -0.64), (-0.18, 0.42, -0.66), (0.1, 0.3, -0.64), (0.38, 0.4, -0.65)]):
        B.append((x, 0.62 - l / 2, zz, 0.3, l, 0.12))
    for (x, z, h, w) in [(-0.38, -0.25, 0.22, 0.36), (0.02, -0.1, 0.28, 0.4), (0.36, 0.0, 0.2, 0.34), (-0.15, 0.3, 0.24, 0.42),
                         (0.3, 0.35, 0.2, 0.34), (-0.48, 0.2, 0.16, 0.26)]:
        B.append((x, 0.78 + h / 2, z, w, h, w))
    B.append((0.62, 0.86, -0.2, 0.2, 0.16, 0.22))      # 삐친 머리
    return B


def spiky_hair():
    """류진: 위로 솟은 뾰족 머리 (검정 바탕)."""
    B = [(0, 0.64, 0.02, 1.3, 0.2, 1.28), (0, 0.3, 0.62, 1.28, 0.7, 0.14)]
    for sx in (-0.64, 0.64):
        B.append((sx, 0.35, 0.1, 0.1, 0.5, 1.1))
    for (x, z, h) in [(-0.42, -0.2, 0.42), (-0.12, -0.3, 0.56), (0.2, -0.22, 0.5), (0.46, -0.05, 0.4),
                      (-0.3, 0.25, 0.46), (0.1, 0.2, 0.6), (0.38, 0.35, 0.42)]:
        B.append((x, 0.74 + h / 2, z, 0.26, h, 0.26))
    for (x, l) in [(-0.4, 0.24), (-0.1, 0.18), (0.25, 0.28)]:
        B.append((x, 0.62 - l / 2, -0.65, 0.28, l, 0.1))
    return B


def spiky_streaks():
    """류진: 노란 브릿지 두 가닥."""
    return [(-0.12, 0.74 + 0.31, -0.3, 0.28, 0.62, 0.28), (0.46, 0.74 + 0.21, -0.05, 0.28, 0.42, 0.28),
            (0.25, 0.48, -0.66, 0.3, 0.3, 0.11)]


def bob_hair():
    """소미: 갈색 단발 + 일자 앞머리."""
    return [(0, 0.66, 0.02, 1.34, 0.24, 1.32), (0, 0.02, 0.6, 1.34, 1.24, 0.16),
            (-0.67, 0.02, 0.06, 0.16, 1.24, 1.18), (0.67, 0.02, 0.06, 0.16, 1.24, 1.18),
            (0, 0.5, -0.65, 1.26, 0.26, 0.12), (-0.67, -0.58, 0.06, 0.18, 0.08, 1.2), (0.67, -0.58, 0.06, 0.18, 0.08, 1.2)]


def flower_pin():
    """소미: 오른쪽 귀 위 흰 꽃핀 (꽃잎 5장)."""
    B = []
    import math
    for k in range(5):
        a = k * 2 * math.pi / 5
        B.append((0.48 + 0.13 * math.cos(a), 0.36 + 0.13 * math.sin(a), -0.68, 0.14, 0.14, 0.06))
    return B


def flower_center():
    return [(0.48, 0.36, -0.72, 0.1, 0.1, 0.06)]


def side_part():
    """엄마: 단정한 단발 웨이브."""
    return [(0, 0.66, 0.02, 1.32, 0.22, 1.3), (0, 0.1, 0.6, 1.32, 1.0, 0.16),
            (-0.66, 0.12, 0.06, 0.14, 1.0, 1.16), (0.66, 0.12, 0.06, 0.14, 1.0, 1.16),
            (-0.28, 0.52, -0.64, 0.7, 0.22, 0.1), (0.36, 0.56, -0.64, 0.5, 0.14, 0.1)]


def bald_side():
    """의사: 벗겨진 정수리 + 옆머리."""
    return [(-0.64, 0.25, 0.12, 0.1, 0.4, 1.0), (0.64, 0.25, 0.12, 0.1, 0.4, 1.0), (0, 0.22, 0.62, 1.2, 0.42, 0.1)]


def glasses():
    return [(-0.27, 0.08, -0.64, 0.42, 0.05, 0.04), (0.27, 0.08, -0.64, 0.42, 0.05, 0.04),
            (-0.27, -0.2, -0.64, 0.42, 0.05, 0.04), (0.27, -0.2, -0.64, 0.42, 0.05, 0.04),
            (-0.47, -0.06, -0.64, 0.05, 0.3, 0.04), (-0.07, -0.06, -0.64, 0.05, 0.3, 0.04),
            (0.07, -0.06, -0.64, 0.05, 0.3, 0.04), (0.47, -0.06, -0.64, 0.05, 0.3, 0.04),
            (0, 0.04, -0.64, 0.16, 0.04, 0.04), (-0.62, 0.06, -0.3, 0.04, 0.04, 0.66), (0.62, 0.06, -0.3, 0.04, 0.04, 0.66)]


def nurse_cap():
    return [(0, 0.66, 0.02, 1.3, 0.2, 1.28), (0, 0.25, 0.62, 1.28, 0.7, 0.12),
            (0, 0.82, -0.2, 0.7, 0.28, 0.5), (0, 0.6, 0.7, 0.42, 0.4, 0.4)]


def nurse_cap_white():
    return [(0, 0.88, -0.2, 0.74, 0.26, 0.52)]


def mask():
    return [(0, -0.3, -0.64, 0.84, 0.36, 0.06), (-0.5, -0.2, -0.4, 0.04, 0.04, 0.5), (0.5, -0.2, -0.4, 0.04, 0.04, 0.5)]


def coach_cap():
    return [(0, 0.72, 0.03, 1.32, 0.36, 1.3), (0, 0.58, -0.88, 1.0, 0.08, 0.6), (0, 0.92, 0.03, 0.2, 0.06, 0.2),
            (-0.63, 0.3, 0.2, 0.08, 0.4, 0.6), (0.63, 0.3, 0.2, 0.08, 0.4, 0.6)]


def whistle():
    """몸통 좌표: 목에 건 호루라기."""
    return [(-0.25, 0.7, -0.52, 0.06, 0.6, 0.04), (0.25, 0.7, -0.52, 0.06, 0.6, 0.04), (0, 0.38, -0.56, 0.3, 0.16, 0.12)]


def coat_skirt():
    """의사 가운 아랫자락 (몸통 좌표, 무릎까지)."""
    return [(-0.55, -1.6, 0.0, 0.92, 1.25, 1.08), (0.55, -1.6, 0.0, 0.92, 1.25, 1.08)]


def short_hair():
    return [(0, 0.66, 0.02, 1.3, 0.2, 1.28), (0, 0.28, 0.62, 1.28, 0.75, 0.14),
            (-0.64, 0.32, 0.1, 0.1, 0.55, 1.1), (0.64, 0.32, 0.1, 0.1, 0.55, 1.1), (0, 0.54, -0.64, 1.22, 0.18, 0.1)]


def ponytail():
    return [(0, 0.66, 0.02, 1.3, 0.22, 1.28), (0, 0.3, 0.62, 1.28, 0.7, 0.14),
            (-0.64, 0.3, 0.1, 0.1, 0.6, 1.1), (0.64, 0.3, 0.1, 0.1, 0.6, 1.1),
            (0, 0.52, -0.64, 1.2, 0.2, 0.1), (0, 0.45, 0.82, 0.3, 0.3, 0.3), (0, 0.02, 0.86, 0.26, 0.76, 0.24)]


def twin_tails():
    return [(0, 0.66, 0.02, 1.3, 0.22, 1.28), (0, 0.3, 0.62, 1.28, 0.7, 0.14), (0, 0.52, -0.64, 1.2, 0.2, 0.1),
            (-0.78, 0.0, 0.2, 0.24, 0.8, 0.24), (0.78, 0.0, 0.2, 0.24, 0.8, 0.24)]


def buzz():
    return [(0, 0.62, 0.02, 1.26, 0.12, 1.24), (0, 0.35, 0.61, 1.24, 0.5, 0.08),
            (-0.62, 0.35, 0.1, 0.06, 0.45, 1.0), (0.62, 0.35, 0.1, 0.06, 0.45, 1.0)]


def headband():
    return [(0, 0.48, 0.0, 1.32, 0.14, 1.3)]


def backpack():
    """몸통 좌표: 책가방."""
    return [(0, -0.05, 0.85, 1.5, 1.5, 0.7), (0, -0.4, 1.22, 1.1, 0.6, 0.12)]


def backpack_strap():
    return [(-0.6, 0.3, -0.52, 0.16, 1.2, 0.04), (0.6, 0.3, -0.52, 0.16, 1.2, 0.04)]


def baby_hair():
    return [(0, 0.7, 0.0, 0.5, 0.14, 0.5)]


# ------------------------------------------------------------------ 캐릭터
NAVY = "#1F2A55"
UNI_PANTS = dict(color="#2B2F3A", shoes="#1A1A1A")
ILCM_CAST = {
    # 하준 (주인공, 17): 회색 후드티 + 청바지, 덥수룩한 검은 머리, 밑창이 그을린 흰 운동화
    "c1_hajun": dict(skin="#F1C9A2", height=0.96, shirt=dict(style="plain", color="#8D9096", accent="#F0F0F0"), sleeves="long",
                     pants=dict(color="#3D5F8C", shoes="#F4F4F4", jeans=True, lace="#D8D8D8"), hair=dict(style="none", color="#1B1818"),
                     uni=dict(kind="hoodie", color="#8D9096", accent="#F0F0F0"), burnt=True,
                     extras=[("Head", messy_hair(), "#1B1818")]),
    # 하준 어린 시절 (유치원/초등)
    "c1_hajun_kid": dict(skin="#F4CFAA", height=0.72, shirt=dict(style="plain", color="#F2C14E", accent="#FFFFFF"), sleeves="short",
                         pants=dict(color="#3D5F8C", shoes="#F4F4F4", style="shorts"), hair=dict(style="none", color="#1B1818"),
                         uni=dict(kind="tee", color="#F2C14E", accent="#FFFFFF", sleeves="short", dot=True),
                         extras=[("Head", messy_hair(), "#1B1818"), ("Torso", backpack(), "#3B6FD1"), ("Torso", backpack_strap(), "#2C55A8")]),
    # 류진 (랭킹 1위 번개 능력자): 남색 교복 재킷(등에 번개), 노란 브릿지 뾰족 머리
    "c1_ryujin": dict(skin="#F0C49A", height=1.0, shirt=dict(style="plain", color=NAVY, accent="#FFD21F"), sleeves="long",
                      pants=dict(UNI_PANTS), hair=dict(style="none", color="#1E1A18"),
                      uni=dict(kind="blazer", color=NAVY, tie="#E0B020", badge="#FFD21F", bolt=True),
                      extras=[("Head", spiky_hair(), "#1E1A18"), ("Head", spiky_streaks(), "#FFD21F")]),
    # 소미 (옆집 친구): 연두 카디건 + 체크 치마 + 흰 꽃핀, 갈색 단발
    "c1_somi": dict(skin="#F6D2B0", height=0.92, shirt=dict(style="plain", color="#A8D86A", accent="#FFFFFF"), sleeves="long",
                    pants=dict(color="#8A6A4A", shoes="#F4A6B8", style="skirt", check=True, socks="#FFFFFF"),
                    hair=dict(style="none", color="#6B4127"),
                    uni=dict(kind="cardigan", color="#A8D86A", inner="#FFFFFF", ribbon="#E0526E"),
                    extras=[("Head", bob_hair(), "#6B4127"), ("Head", flower_pin(), "#FFFFFF"), ("Head", flower_center(), "#FFCC33")]),
    "c1_mom": dict(skin="#F2CBA8", height=1.06, shirt=dict(style="plain", color="#D6E7F2", accent="#FFFFFF"), sleeves="long",
                   pants=dict(color="#5A6A8A", shoes="#F2F2F2"), hair=dict(style="none", color="#2A1F1A"),
                   uni=dict(kind="blouse", color="#E9A8B8", apron="#F6EAD2"),
                   extras=[("Head", side_part(), "#2A1F1A")]),
    "c1_doctor": dict(skin="#E9BF98", height=1.1, shirt=dict(style="plain", color="#F6F6F6", accent="#8FB8E0"), sleeves="long",
                      pants=dict(color="#4A5A72", shoes="#2A2A2A"), hair=dict(style="none", color="#5A5A5A"),
                      uni=dict(kind="coat", color="#F6F6F6", inner="#8FB8E0", steth=True),
                      extras=[("Head", bald_side(), "#5A5A5A"), ("Head", glasses(), "#222222"), ("Torso", coat_skirt(), "#F2F2F2")]),
    "c1_nurse": dict(skin="#F5D0AD", height=1.02, shirt=dict(style="plain", color="#7FCBBE", accent="#FFFFFF"), sleeves="short",
                     pants=dict(color="#7FCBBE", shoes="#FFFFFF"), hair=dict(style="none", color="#2A1F1A"),
                     uni=dict(kind="scrubs", color="#7FCBBE", sleeves="short"),
                     extras=[("Head", nurse_cap(), "#2A1F1A"), ("Head", nurse_cap_white(), "#FFFFFF"), ("Head", mask(), "#BFE6F0")]),
    "c1_coach": dict(skin="#D9A77E", height=1.12, shirt=dict(style="plain", color="#2E7D32", accent="#FFFFFF"), sleeves="long",
                     pants=dict(color="#2E7D32", shoes="#FFFFFF", stripe=True), hair=dict(style="none", color="#151515"),
                     uni=dict(kind="track", color="#2E7D32"),
                     extras=[("Head", coach_cap(), "#1B5E20"), ("Torso", whistle(), "#D0D0D0")]),
    # 동네 능력자 아이들 (오프닝)
    "c1_fireboy": dict(skin="#E8B88E", height=0.78, shirt=dict(style="plain", color="#E2483A", accent="#FFD23F"), sleeves="short",
                       pants=dict(color="#3A3A44", shoes="#222222", style="shorts"), hair=dict(style="none", color="#1A1A1A"),
                       uni=dict(kind="tee", color="#E2483A", accent="#FFB020", sleeves="short", dot=True),
                       extras=[("Head", buzz(), "#1A1A1A"), ("Head", headband(), "#FFB020")]),
    "c1_zapgirl": dict(skin="#F6D2B0", height=0.78, shirt=dict(style="plain", color="#5B8BD0", accent="#FFFFFF"), sleeves="short",
                       pants=dict(color="#F2C14E", shoes="#FFFFFF", style="skirt"), hair=dict(style="none", color="#3A2418"),
                       uni=dict(kind="tee", color="#5B8BD0", accent="#FFFFFF", sleeves="short", stripe=True),
                       extras=[("Head", twin_tails(), "#3A2418")]),
    "c1_windkid": dict(skin="#F2C9A0", height=0.76, shirt=dict(style="plain", color="#9AD6E8", accent="#FFFFFF"), sleeves="short",
                       pants=dict(color="#6B6B6B", shoes="#3A6FD9", style="shorts"), hair=dict(style="none", color="#5A3A22"),
                       uni=dict(kind="tee", color="#9AD6E8", accent="#FFFFFF", sleeves="short"),
                       extras=[("Head", short_hair(), "#5A3A22")]),
}

# 같은 반 학생들 / 관중 (교복 변형 + 사복)
_HAIR = [("short", short_hair), ("pony", ponytail), ("bob", bob_hair), ("buzz", buzz), ("twin", twin_tails), ("messy", messy_hair)]
_HCOL = ["#1D1A1A", "#3B2A20", "#5A3A22", "#2A2A2A", "#7A4A2A", "#1D1A1A"]
_SKIN = ["#F2C9A0", "#EABF96", "#F6D6B6", "#D9AB82", "#F0C49A", "#E2AE84"]
for i in range(12):
    hn, hf = _HAIR[i % len(_HAIR)]
    girl = hn in ("pony", "bob", "twin")
    if i % 3 == 2:          # 사복
        top = ["#F2B6C0", "#BCDCAE", "#FFD59A", "#C9C3EF"][i % 4]
        spec = dict(skin=_SKIN[i % 6], height=0.92 + (i % 3) * 0.02, shirt=dict(style="plain", color=top, accent="#FFFFFF"),
                    sleeves="long", pants=dict(color=["#3D5F8C", "#6B6B6B", "#2B2F3A"][i % 3], shoes="#FFFFFF", jeans=True),
                    hair=dict(style="none", color=_HCOL[i % 6]), uni=dict(kind="hoodie", color=top, accent="#FFFFFF"),
                    extras=[("Head", hf(), _HCOL[i % 6])])
    else:                   # 교복 (남색 재킷 / 회색 니트)
        col = NAVY if i % 3 == 0 else "#6E7684"
        spec = dict(skin=_SKIN[i % 6], height=0.92 + (i % 3) * 0.02, shirt=dict(style="plain", color=col, accent="#FFFFFF"),
                    sleeves="long",
                    pants=(dict(color="#3A3F5A", shoes="#1A1A1A", style="skirt", check=True, socks="#F2F2F2") if girl
                           else dict(UNI_PANTS)),
                    hair=dict(style="none", color=_HCOL[i % 6]),
                    uni=dict(kind="blazer", color=col, tie=["#B8282E", "#2E6FD0", "#2E8A4A"][i % 3]),
                    extras=[("Head", hf(), _HCOL[i % 6])])
    if i % 4 == 1:
        spec["extras"] = spec["extras"] + [("Torso", backpack(), ["#3B6FD1", "#E2574C", "#F2B53A"][i % 3])]
    ILCM_CAST["c1_st%02d" % i] = spec

STUDENTS = ["c1_st%02d" % i for i in range(12)]
