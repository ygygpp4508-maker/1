# -*- coding: utf-8 -*-
"""8편 한빛중학교 캐릭터 (전부 자체 디자인). 기존 블록 몸 그대로, 교복·체육복·헤어·장식만 새로.
옷 무늬는 school_color() 가 픽셀마다 정함 (make_cast.paint_body 가 부름). 부위 좌표: 몸통 x ±1, y ±1, z ±0.5 (앞 -z),
머리 ±0.6 (앞 -z).
"""
import numpy as np


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


def shade(c, k):
    return np.clip(c * k, 0, 255)


def school_color(part, p, n, spec):
    sc = spec.get("school")
    if not sc or part not in ("Torso", "Left Arm", "Right Arm"):
        return None
    x, y, z = p
    front = n[2] < -0.5
    back = n[2] > 0.5
    side = abs(n[0]) > 0.5
    base = hexc(sc["color"])
    shirt = hexc(sc.get("shirt", "#F7F7F4"))
    tie = hexc(sc.get("tie", "#B8323A"))
    skin = hexc(spec["skin"])
    st = sc["style"]
    if part == "Torso":
        c = base.copy()
        if st in ("blazer", "blazer_open"):
            v = 0.42 - (0.95 - y) * 0.42 if st == "blazer" else 0.5
            if front and abs(x) < v and y > -0.2:
                c = shirt if st == "blazer" else hexc(sc.get("inner", "#D23C3C"))
                if st == "blazer" and abs(x) < 0.07 and y < 0.88:
                    c = tie if int((y + 1) * 10) % 3 else shade(tie, 0.7)     # 줄무늬 넥타이
                if st == "blazer_open" and y > 0.5 and abs(abs(x) - 0.2) < 0.04:
                    c = hexc("#F0F0F0")                                       # 후드 끈
            if st == "blazer_open" and front and abs(x) < 0.5 and y <= -0.2:
                c = hexc(sc.get("inner", "#D23C3C"))
            if front and abs(abs(x) - v - 0.05) < 0.05 and y > -0.2:
                c = shade(base, 0.78)                                         # 옷깃
            if front and abs(x - 0.62) < 0.2 and abs(y - 0.48) < 0.07:
                c = hexc(sc.get("tag", "#F4F1E6"))                            # 명찰
            if front and abs(x + 0.6) < 0.22 and abs(y - 0.5) < 0.16:
                c = shade(base, 0.86)                                         # 가슴 주머니 + 교표
                if abs(x + 0.6) < 0.07 and abs(y - 0.52) < 0.07:
                    c = hexc("#E2B23A")
            if st == "blazer" and front and abs(x) < 0.5 and abs(abs(x) - 0.48) < 0.04 and -0.7 < y < -0.2:
                pass
            if front and abs(x + 0.05 if st == "blazer" else x - 0.55) < 0.05 and -0.6 < y < -0.1 and int((y + 1) * 5) % 2 == 0:
                c = hexc("#2A2A2A")                                           # 단추
            if y < -0.88:
                c = shade(c, 0.85)
        elif st == "gym":                                                     # 체육복: 옆 줄 두 개 + 지퍼 + 목깃
            if (side or front) and abs(abs(x) - 0.92) < 0.05:
                c = hexc(sc.get("stripe", "#FFFFFF"))
            if side and (abs(z - 0.08) < 0.06 or abs(z + 0.08) < 0.06):
                c = hexc(sc.get("stripe", "#FFFFFF"))
            if front and abs(x) < 0.03:
                c = shade(base, 0.7)
            if y > 0.85:
                c = shade(base, 0.8)
            if front and abs(x + 0.55) < 0.15 and abs(y - 0.5) < 0.1:
                c = hexc("#E2B23A")
        elif st == "vest":                                                    # 니트 조끼 + 셔츠
            if front and y > 0.55 and abs(x) < 0.42 - (0.95 - y) * 0.9:
                c = shirt
            if (int((x + 1) * 8) + int((y + 1) * 8)) % 2 == 0:
                c = shade(c, 0.94)
        elif st == "cardi":                                                   # 교복 위 카디건 (단추)
            if front and abs(x) < 0.3:
                c = shirt
                if abs(x) < 0.06 and y > 0.4:
                    c = tie
            if front and abs(abs(x) - 0.34) < 0.04 and int((y + 1) * 5) % 2 == 0:
                c = hexc("#5A3A20")
        elif st == "track":                                                   # 선생님 트레이닝복
            if (front or back) and abs(y - 0.35) < 0.08:
                c = hexc(sc.get("stripe", "#FFFFFF"))
            if front and abs(x) < 0.03:
                c = shade(base, 0.7)
        return c
    # 팔
    if y < -0.82:
        return skin
    sl = sc.get("sleeve", sc["color"])
    c = hexc(sl)
    if st == "vest" or st == "cardi" and False:
        c = hexc(sc.get("shirt", "#F7F7F4"))
    if st in ("gym", "track") and side and (abs(z) < 0.06):
        c = hexc(sc.get("stripe", "#FFFFFF"))
    if st in ("blazer", "blazer_open") and -0.82 <= y < -0.62:
        c = shade(c, 0.8) if st == "blazer" else hexc(sc.get("inner", "#D23C3C"))
    return c


# ------------------------------------------------------------------ 머리 장식 (블록 조각, 머리 기준)
def messy():
    """민호: 부스스한 갈색 머리 (위로 뻗친 덩어리 + 옆 삐침)."""
    return [(0, 0.68, 0.02, 1.32, 0.24, 1.3), (0, 0.3, 0.62, 1.3, 0.8, 0.14), (-0.65, 0.32, 0.05, 0.1, 0.6, 1.15),
            (0.65, 0.32, 0.05, 0.1, 0.6, 1.15), (-0.3, 0.5, -0.64, 0.6, 0.26, 0.1), (0.25, 0.47, -0.64, 0.5, 0.32, 0.1),
            (-0.35, 0.86, -0.15, 0.4, 0.26, 0.4), (0.15, 0.9, 0.1, 0.42, 0.3, 0.42), (0.4, 0.84, -0.3, 0.3, 0.2, 0.3),
            (-0.15, 0.84, 0.4, 0.4, 0.22, 0.3), (0.72, 0.55, 0.2, 0.16, 0.22, 0.22), (-0.72, 0.6, -0.1, 0.14, 0.18, 0.2)]


def twoblock():
    """강태: 투블럭 (옆은 짧게, 위는 한쪽으로 넘긴 앞머리)."""
    return [(0, 0.62, 0.05, 1.34, 0.22, 1.28), (0, 0.3, 0.62, 1.28, 0.6, 0.12), (-0.63, 0.25, 0.1, 0.06, 0.45, 1.0),
            (0.63, 0.25, 0.1, 0.06, 0.45, 1.0), (0.15, 0.8, -0.1, 1.1, 0.22, 1.0), (-0.45, 0.62, -0.66, 0.7, 0.14, 0.18),
            (-0.6, 0.48, -0.7, 0.3, 0.3, 0.1)]


def chain():
    """강태 은색 목걸이 체인."""
    out = []
    for k in range(9):
        x = -0.4 + 0.1 * k
        y = 0.75 - 0.25 * (1 - ((x / 0.4) ** 2))
        out.append((x, y, -0.53, 0.09, 0.09, 0.04))
    return out


def glasses():
    """지우: 둥근 안경 (테 + 다리)."""
    return [(-0.26, 0.05, -0.64, 0.36, 0.05, 0.03), (-0.26, -0.21, -0.64, 0.36, 0.05, 0.03),
            (-0.43, -0.08, -0.64, 0.05, 0.3, 0.03), (-0.09, -0.08, -0.64, 0.05, 0.3, 0.03),
            (0.26, 0.05, -0.64, 0.36, 0.05, 0.03), (0.26, -0.21, -0.64, 0.36, 0.05, 0.03),
            (0.43, -0.08, -0.64, 0.05, 0.3, 0.03), (0.09, -0.08, -0.64, 0.05, 0.3, 0.03),
            (0.0, -0.0, -0.64, 0.18, 0.04, 0.03), (-0.62, 0.0, -0.3, 0.03, 0.04, 0.65), (0.62, 0.0, -0.3, 0.03, 0.04, 0.65)]


def bob_bangs():
    """지우: 일자 앞머리 단발."""
    return [(0, 0.66, 0.02, 1.34, 0.26, 1.32), (0, 0.02, 0.6, 1.34, 1.25, 0.16), (-0.67, 0.02, 0.08, 0.14, 1.25, 1.15),
            (0.67, 0.02, 0.08, 0.14, 1.25, 1.15), (0, 0.42, -0.65, 1.3, 0.38, 0.1)]


def curly():
    """준서: 곱슬머리 (작은 덩어리 여러 개)."""
    out = [(0, 0.62, 0.02, 1.3, 0.2, 1.28), (0, 0.3, 0.62, 1.26, 0.7, 0.14)]
    k = 0
    for x in (-0.45, -0.15, 0.15, 0.45):
        for z in (-0.45, -0.15, 0.15, 0.45):
            out.append((x + 0.04 * (k % 3), 0.8 + 0.05 * (k % 2), z, 0.36, 0.3, 0.36))
            k += 1
    for x in (-0.4, 0.0, 0.4):
        out.append((x, 0.5, -0.66, 0.36, 0.3, 0.14))
    for sx in (-0.68, 0.68):
        out += [(sx, 0.4, -0.2, 0.16, 0.36, 0.36), (sx, 0.4, 0.25, 0.16, 0.36, 0.36)]
    return out


def headband():
    return [(0, 0.62, 0.0, 1.36, 0.16, 1.34)]


def short_pony():
    """하늘: 짧은 포니테일 + 옆머리."""
    return [(0, 0.66, 0.02, 1.32, 0.22, 1.3), (0, 0.3, 0.62, 1.28, 0.7, 0.14), (-0.64, 0.3, 0.1, 0.1, 0.62, 1.1),
            (0.64, 0.3, 0.1, 0.1, 0.62, 1.1), (0, 0.52, -0.64, 1.2, 0.2, 0.1), (0, 0.4, 0.78, 0.26, 0.26, 0.2),
            (0, 0.15, 0.86, 0.22, 0.45, 0.2)]


def backpack():
    """민호: 큰 책가방 (등 + 어깨끈)."""
    return [(0, -0.05, 0.85, 1.5, 1.6, 0.7), (0, -0.4, 1.22, 1.1, 0.7, 0.14), (-0.55, 0.2, -0.52, 0.18, 1.6, 0.04),
            (0.55, 0.2, -0.52, 0.18, 1.6, 0.04), (-0.55, 0.95, 0.0, 0.18, 0.08, 1.05), (0.55, 0.95, 0.0, 0.18, 0.08, 1.05)]


def backpack_zip():
    return [(0, 0.35, 1.21, 1.2, 0.06, 0.02), (0.3, -0.4, 1.3, 0.2, 0.2, 0.04)]


def whistle():
    return [(0, 0.3, -0.53, 0.2, 0.2, 0.08)] + [(-0.3 + 0.075 * k, 0.75 - 0.4 * (1 - ((k - 4) / 4) ** 2), -0.52, 0.06, 0.06, 0.03) for k in range(9)]


def sketchbook():
    return []


_SK = ["#F2C9A0", "#E8B48A", "#F5D0AE", "#D9A57B", "#F7D7B8", "#E2AE84", "#EEC6A6", "#C98D62"]

SCHOOL_CAST = {
    "hb_minho": dict(skin="#F2C9A0", height=1.0, shirt=dict(style="hoodie", color="#2B3A5C", accent="#FFFFFF"),
                     sleeves="long", pants=dict(color="#3A4258", shoes="#F2F2F2"), hair=dict(style="none", color="#000000"),
                     school=dict(style="blazer", color="#26355A", tie="#B8323A", tag="#F4F1E6"),
                     extras=[("Head", messy(), "#7A4E2A"), ("Torso", backpack(), "#E0663A"), ("Torso", backpack_zip(), "#3A2A20")]),
    "hb_kangtae": dict(skin="#E8B48A", height=1.0, shirt=dict(style="hoodie", color="#26355A", accent="#FFFFFF"),
                       sleeves="long", pants=dict(color="#2A3046", shoes="#1E1E1E"), hair=dict(style="none", color="#000000"),
                       school=dict(style="blazer_open", color="#26355A", inner="#D23C3C"),
                       extras=[("Head", twoblock(), "#1C1612"), ("Torso", chain(), "#D8DCE0")]),
    "hb_jiwoo": dict(skin="#F7D7B8", height=1.0, shirt=dict(style="cardigan", color="#F2C230", accent="#FFFFFF"),
                     sleeves="long", pants=dict(color="#3A4258", shoes="#2A2A2A", style="skirt"),
                     hair=dict(style="none", color="#000000"),
                     school=dict(style="cardi", color="#F2C230", shirt="#F7F7F4", tie="#B8323A", sleeve="#F2C230"),
                     extras=[("Head", bob_bangs(), "#3A2418"), ("Head", glasses(), "#2A2A2A")]),
    "hb_seojun": dict(skin="#D9A57B", height=1.0, shirt=dict(style="collar", color="#4E8A5A", accent="#FFFFFF"),
                      sleeves="long", pants=dict(color="#3A4258", shoes="#5A3A2A"), hair=dict(style="none", color="#000000"),
                      school=dict(style="vest", color="#4E8A5A", shirt="#F7F7F4", sleeve="#F7F7F4"),
                      extras=[("Head", curly(), "#2A1E16")]),
    "hb_haneul": dict(skin="#F5D0AE", height=1.0, shirt=dict(style="hoodie", color="#2F6FC0", accent="#FFFFFF"),
                      sleeves="long", pants=dict(color="#2F6FC0", shoes="#F2F2F2"), hair=dict(style="none", color="#000000"),
                      school=dict(style="gym", color="#2F6FC0", stripe="#FFFFFF"),
                      extras=[("Head", short_pony(), "#4A2A18"), ("Head", headband(), "#F2F2F2")]),
    "hb_teacher": dict(skin="#EEC6A6", height=1.08, shirt=dict(style="hoodie", color="#3A3F4A", accent="#FFFFFF"),
                       sleeves="long", pants=dict(color="#3A3F4A", shoes="#F2F2F2"), hair=dict(style="buzz", color="#2A2018"),
                       school=dict(style="track", color="#3A3F4A", stripe="#E0663A"),
                       extras=[("Torso", whistle(), "#D8DCE0")]),
}
# 따까리 / 학생들: 교복 변형 (재킷, 조끼, 카디건, 체육복) x 헤어 x 피부
_V = [("blazer", "bowl", "#1E1E1E"), ("vest", "spiky", "#3A2418"), ("blazer", "slick", "#2A2018"),
      ("cardi", "bob", "#4A2A18"), ("gym", "buzz", "#1E1E1E"), ("blazer", "ponytail", "#2A1A12"),
      ("vest", "bun", "#3A2A20"), ("gym", "spiky", "#5A3A22")]
for i, (st, hs, hc) in enumerate(_V):
    col = {"blazer": "#26355A", "vest": "#4E5A8A", "cardi": "#C9B48A", "gym": "#2F6FC0"}[st]
    SCHOOL_CAST["hb_st%d" % i] = dict(
        skin=_SK[i], height=1.0, shirt=dict(style="hoodie", color=col, accent="#FFFFFF"), sleeves="long",
        pants=dict(color="#3A4258" if st != "gym" else col, shoes=("#F2F2F2", "#2A2A2A")[i % 2],
                   style="skirt" if i in (3, 5, 6) else "long"),
        hair=dict(style=hs, color=hc),
        school=dict(style=st, color=col, shirt="#F7F7F4", tie=("#B8323A", "#2A4A8A")[i % 2],
                    sleeve=("#F7F7F4" if st == "vest" else col), stripe="#FFFFFF", inner="#D23C3C"))
