# -*- coding: utf-8 -*-
"""6편 사이버 미래 도시 캐릭터 (신용 점수가 0이 되면 지워지는 세상). 전부 코드로 직접 그린 자체 디자인.

make_cast.py 가 불러 쓴다. 옷 무늬는 cyber_color() 가 픽셀마다 정하고, 장식은 spec["extras"].
spec["ghost"] = 0~1 (불투명도): blender_render 에서 몸이 그만큼 비쳐 보이게 (cyber_install.py 패치).
spec["holo"] = True: 옷/피부를 청록 단색으로 바꾼 홀로그램 버전.

부위 좌표: 몸통 x ±1, y ±1, z ±0.5 / 머리 ±0.6 / 팔·다리 x,z ±0.5, y ±1. 앞쪽은 -z.
"""
import math

import numpy as np


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


def shade(c, k):
    return np.clip(c * k, 0, 255)


# ------------------------------------------------------------------ 옷 색칠
def cyber_color(part, p, n, spec):
    cy = spec.get("cyber")
    if not cy or part not in ("Torso", "Left Arm", "Right Arm"):
        return None
    x, y, z = p
    front = n[2] < -0.5
    back = n[2] > 0.5
    base = hexc(cy["color"])
    acc = hexc(cy.get("accent", "#20E3E3"))
    glow = hexc(cy.get("glow", "#3EF0FF"))
    skin = hexc(spec["skin"])
    st = cy["style"]
    if part == "Torso":
        c = base.copy()
        if st == "tech":                                     # 테크웨어 바람막이: 높은 깃, 사선 발광 라인, 지퍼
            if y > 0.78:
                c = shade(base, 0.8)
            if front and abs(x - 0.12) < 0.035 and y < 0.78:
                c = acc                                      # 비대칭 지퍼
            if (front or back) and abs((y - 0.1) - 0.55 * x) < 0.05:
                c = glow                                     # 사선 발광 라인
            if front and -0.7 < y < -0.4 and (abs(x + 0.55) < 0.25 or abs(x - 0.7) < 0.2):
                c = shade(base, 0.86)                        # 주머니
            if y < -0.86:
                c = shade(acc, 0.9)
        elif st == "suit":                                   # 흰 정장 + 금 넥타이
            if front and y > 0.1 and abs(x) < 0.42 - (0.95 - y) * 0.35:
                c = hexc(cy.get("shirt", "#F6F2E8"))
                if abs(x) < 0.07 and y < 0.9:
                    c = acc                                  # 넥타이
            if front and abs(abs(x) - 0.42) < 0.06 and y > -0.2:
                c = shade(base, 0.82)                        # 옷깃
            if front and abs(x) < 0.05 and -0.6 < y < 0.0 and int((y + 1) * 6) % 2 == 0:
                c = acc                                      # 금 단추
            if front and abs(x + 0.6) < 0.18 and abs(y - 0.45) < 0.05:
                c = acc                                      # 가슴 포켓 금줄
        elif st == "coverall":                               # 보안 엔지니어 작업복: 반사띠, 가슴 주머니
            if abs(y + 0.3) < 0.07 or abs(y - 0.25) < 0.035:
                c = acc
            if front and abs(x + 0.45) < 0.28 and 0.35 < y < 0.75:
                c = shade(base, 0.82)
            if front and abs(x) < 0.03:
                c = shade(base, 0.7)
            if front and abs(x - 0.5) < 0.22 and abs(y - 0.55) < 0.1:
                c = glow                                     # 사원증
        elif st == "hood":                                   # 낡은 후드 (엔딩 아빠)
            if front and -0.75 < y < -0.15 and abs(x) < 0.6:
                c = shade(base, 0.82)
            if front and y > 0.25 and abs(abs(x) - 0.22) < 0.05:
                c = acc
            if back and y > 0.4 and abs(x) < 0.7:
                c = shade(base, 0.85)
            if (int((x + 1) * 7) + int((y + 1) * 9)) % 11 == 0:
                c = shade(base, 0.9)                         # 해진 얼룩
        elif st == "street":                                 # 시민: 크롭 재킷 + 발광 가슴 패치
            if y > 0.0:
                c = shade(base, 1.0)
            else:
                c = acc
            if front and abs(x - 0.45) < 0.15 and abs(y - 0.45) < 0.1:
                c = glow
            if abs(y) < 0.04:
                c = glow
        elif st == "uniform":                                # 학생/선생님 교복: 단정한 재킷, 발광 이름표
            if front and y > 0.6 and abs(x) < 0.35 - (0.95 - y):
                c = hexc("#F4F4F4")
            if front and abs(x) < 0.04 and y < 0.6:
                c = shade(base, 0.78)
            if front and abs(x + 0.5) < 0.2 and abs(y - 0.4) < 0.06:
                c = glow
            if y < -0.86:
                c = acc
        return c
    # 팔
    if y < -0.82:
        return hexc(cy["glove"]) if cy.get("glove") else skin
    c = base.copy()
    if st == "tech":
        if abs(y + 0.35) < 0.06:
            c = glow                                         # 소매 발광 밴드
        if y < -0.66:
            c = shade(base, 0.8)
    elif st == "suit":
        if y < -0.7:
            c = hexc(cy.get("shirt", "#F6F2E8"))
            if abs(y + 0.76) < 0.04:
                c = acc                                      # 금 커프스
    elif st == "coverall":
        if abs(y + 0.2) < 0.06:
            c = acc
    elif st == "street":
        if y < 0.1:
            c = acc
        if abs(y + 0.4) < 0.04:
            c = glow
    elif st == "uniform":
        if y < -0.66:
            c = shade(base, 0.8)
    return c


# ------------------------------------------------------------------ 장식 (블록 메시)
def necklace():
    """은색 별 목걸이 (가슴 위, 몸통 앞 -z)."""
    B = [(0.0, 0.78, -0.53, 0.5, 0.05, 0.04)]
    for sx in (-1, 1):
        B.append((sx * 0.3, 0.84, -0.52, 0.18, 0.05, 0.04))
    B += [(0.0, 0.62, -0.56, 0.2, 0.2, 0.06), (0.0, 0.62, -0.56, 0.14, 0.28, 0.05), (0.0, 0.62, -0.56, 0.28, 0.1, 0.05)]
    return B


def bang_streak():
    """한쪽 앞머리 민트 브릿지."""
    return [(-0.38, 0.4, -0.66, 0.26, 0.42, 0.08)]


def glasses():
    return [(-0.27, 0.1, -0.62, 0.36, 0.24, 0.04), (0.27, 0.1, -0.62, 0.36, 0.24, 0.04),
            (0.0, 0.14, -0.62, 0.18, 0.05, 0.04), (-0.58, 0.12, -0.35, 0.04, 0.05, 0.55),
            (0.58, 0.12, -0.35, 0.04, 0.05, 0.55)]


def lens():
    return [(-0.27, 0.1, -0.635, 0.28, 0.16, 0.02), (0.27, 0.1, -0.635, 0.28, 0.16, 0.02)]


def stubble():
    return [(0.0, -0.45, -0.61, 0.9, 0.18, 0.04), (-0.4, -0.25, -0.61, 0.14, 0.3, 0.04),
            (0.4, -0.25, -0.61, 0.14, 0.3, 0.04)]


def goggles():
    """회장의 금테 열화상 고글 (이마 위로 올려 씀)."""
    return [(0.0, 0.42, -0.63, 1.22, 0.1, 0.06), (-0.3, 0.42, -0.66, 0.46, 0.28, 0.08),
            (0.3, 0.42, -0.66, 0.46, 0.28, 0.08), (-0.63, 0.42, 0.0, 0.06, 0.1, 1.26),
            (0.63, 0.42, 0.0, 0.06, 0.1, 1.26), (0.0, 0.42, 0.63, 1.22, 0.1, 0.06)]


def goggle_lens():
    return [(-0.3, 0.42, -0.71, 0.36, 0.18, 0.02), (0.3, 0.42, -0.71, 0.36, 0.18, 0.02)]


def headset():
    """투명 홀로그램 헤드셋 (귀 + 눈앞 바이저 한 줄)."""
    return [(-0.66, 0.05, 0.0, 0.12, 0.42, 0.42), (0.66, 0.05, 0.0, 0.12, 0.42, 0.42),
            (0.0, 0.72, 0.0, 1.3, 0.08, 0.2), (0.45, 0.05, -0.55, 0.5, 0.06, 0.14)]


def twin_tails():
    return [(-0.78, 0.25, 0.25, 0.28, 0.28, 0.28), (0.78, 0.25, 0.25, 0.28, 0.28, 0.28),
            (-0.86, -0.25, 0.3, 0.22, 0.8, 0.22), (0.86, -0.25, 0.3, 0.22, 0.8, 0.22)]


def hood_up():
    return [(0.0, 0.66, 0.06, 1.42, 0.3, 1.42), (-0.7, 0.1, 0.1, 0.1, 1.1, 1.3), (0.7, 0.1, 0.1, 0.1, 1.1, 1.3),
            (0.0, 0.1, 0.72, 1.42, 1.1, 0.1)]


def collar_up():
    """테크 재킷 높은 깃 (목 둘레)."""
    return [(0.0, 1.06, -0.48, 1.2, 0.2, 0.08), (-0.58, 1.06, 0.0, 0.08, 0.2, 0.95),
            (0.58, 1.06, 0.0, 0.08, 0.2, 0.95), (0.0, 1.06, 0.48, 1.2, 0.2, 0.08)]


def armband():
    return [(0.0, -0.35, 0.0, 1.06, 0.12, 1.06)]


# ------------------------------------------------------------------ 캐스트
SK_Y = "#F4D2B2"
YUNA = dict(skin=SK_Y, height=0.95, shirt=dict(style="collar", color="#F2F4F7", accent="#3EF0FF"), sleeves="long",
            pants=dict(color="#1D2230", shoes="#F2F4F7"), hair=dict(style="bob", color="#16171C"),
            cyber=dict(style="tech", color="#F2F4F7", accent="#9AA6B8", glow="#33E6FF"),
            extras=[("Head", bang_streak(), "#5EF2C8"), ("Torso", necklace(), "#D8DEE6"), ("Torso", collar_up(), "#DDE2EA")])


def _ghost(spec, a):
    d = dict(spec)
    d["ghost"] = a
    return d


DAD = dict(skin="#E6B48E", height=1.12, shirt=dict(style="collar", color="#6B7380", accent="#FF8A2A"), sleeves="long",
           pants=dict(color="#4A505A", shoes="#26282C"), hair=dict(style="buzz", color="#2A2420"),
           cyber=dict(style="coverall", color="#6B7380", accent="#FF8A2A", glow="#7DF9FF"),
           extras=[("Head", glasses(), "#1A1A1A"), ("Head", lens(), "#9FE8FF"), ("Head", stubble(), "#3A302A")])

CYBER_CAST = {
    "cy_yuna": YUNA,
    "cy_yuna_g1": _ghost(YUNA, 0.6),        # 손끝부터 비침 (온몸 살짝)
    "cy_yuna_g2": _ghost(YUNA, 0.33),       # 무릎까지 반투명
    "cy_yuna_g3": _ghost(YUNA, 0.14),       # 윤곽선만 남은 유리 실루엣
    "cy_dad": DAD,
    "cy_dad_holo": dict(DAD, holo=True, ghost=0.55),
    "cy_dad_hood": dict(skin="#E6B48E", height=1.12, shirt=dict(style="hoodie", color="#3B3F47", accent="#8A8F99"),
                        sleeves="long", pants=dict(color="#2E3138", shoes="#1E1E1E"), hair=dict(style="buzz", color="#2A2420"),
                        cyber=dict(style="hood", color="#3B3F47", accent="#8A8F99", glow="#8A8F99"),
                        extras=[("Head", glasses(), "#1A1A1A"), ("Head", lens(), "#9FE8FF"), ("Head", stubble(), "#3A302A"),
                                ("Head", hood_up(), "#33363D")]),
    "cy_boss": dict(skin="#EDC4A0", height=1.15, shirt=dict(style="collar", color="#F7F7F4", accent="#E8B83A"),
                    sleeves="long", pants=dict(color="#EDEDE8", shoes="#C9A23A"), hair=dict(style="slick", color="#8E8E92"),
                    cyber=dict(style="suit", color="#F7F7F4", accent="#E8B83A", glow="#FFD86A", shirt="#1E1E22"),
                    extras=[("Head", goggles(), "#E8B83A"), ("Head", goggle_lens(), "#FF3B4E")]),
    "cy_minseo": dict(skin="#F6D6BC", height=0.93, shirt=dict(style="collar", color="#B79BF2", accent="#FFFFFF"),
                      sleeves="long", pants=dict(color="#2A2340", shoes="#FFFFFF", style="skirt"),
                      hair=dict(style="bob", color="#8C5BE0"),
                      cyber=dict(style="uniform", color="#3A3F6B", accent="#B79BF2", glow="#C9A9FF"),
                      extras=[("Head", twin_tails(), "#8C5BE0"), ("Head", headset(), "#9FF3FF")]),
    "cy_teacher": dict(skin="#EEC4A2", height=1.12, shirt=dict(style="collar", color="#2D3248", accent="#FFFFFF"),
                       sleeves="long", pants=dict(color="#22263A", shoes="#151515"), hair=dict(style="bun", color="#2A1C14"),
                       cyber=dict(style="uniform", color="#2D3248", accent="#3EF0FF", glow="#3EF0FF"),
                       extras=[("Head", glasses(), "#C0C6D0")]),
}
# 학생 / 시민 엑스트라 (색 조합만 다르게)
_ST = [("#E2475C", "#1E2233", "#FFD23F", "bowl", "#1A1A1A"), ("#2AC3A6", "#262A3A", "#FF4FD8", "spiky", "#3A2A1E"),
       ("#F2A33A", "#1F2430", "#3EF0FF", "ponytail", "#5A2E1A"), ("#5B6CFF", "#141824", "#7CFF6B", "slick", "#2A2A2A"),
       ("#FF4FA3", "#1D1B2B", "#3EF0FF", "bob", "#F2E6D0"), ("#7ED957", "#22303A", "#FF8A2A", "buzz", "#1E1E1E"),
       ("#9AA6B8", "#2A2E38", "#FF3B4E", "bun", "#C9C9C9"), ("#FFD23F", "#2B2440", "#5BF7FF", "spiky", "#E04646")]
_SK = ["#F2C9A0", "#D9A57B", "#F5D0AE", "#C98D62", "#F7D7B8", "#E2AE84", "#EEC6A6", "#B57A52"]
for i, (c, pc, g, hs, hc) in enumerate(_ST):
    CYBER_CAST["cy_citizen%d" % i] = dict(
        skin=_SK[i], height=1.0 + 0.04 * (i % 4), shirt=dict(style="collar", color=c, accent=pc), sleeves="long",
        pants=dict(color=pc, shoes=("#F2F4F7", "#1E1E1E")[i % 2], style="skirt" if i in (2, 4) else "long"),
        hair=dict(style=hs, color=hc), cyber=dict(style="street", color=c, accent=pc, glow=g))
for i in range(4):
    CYBER_CAST["cy_student%d" % i] = dict(
        skin=_SK[(i * 3) % 8], height=0.93, shirt=dict(style="collar", color="#3A3F6B", accent="#FFFFFF"), sleeves="long",
        pants=dict(color="#2A2E45", shoes="#F2F4F7", style="skirt" if i % 2 else "long"),
        hair=dict(style=("spiky", "ponytail", "buzz", "bob")[i], color=("#1A1A1A", "#4A2A1A", "#2A2A2A", "#6B3B1E")[i]),
        cyber=dict(style="uniform", color="#3A3F6B", accent=("#3EF0FF", "#FF4FD8", "#7CFF6B", "#FFD23F")[i],
                   glow=("#3EF0FF", "#FF4FD8", "#7CFF6B", "#FFD23F")[i]))
CYBER_CAST["cy_vanish"] = dict(CYBER_CAST["cy_citizen6"], ghost=0.3)
CYBER_CAST["cy_boss_g"] = dict(CYBER_CAST["cy_boss"], ghost=0.4)


def holo_tint(img):
    """옷 텍스처를 청록 홀로그램 단색으로 (밝기만 남기고, 가로 스캔라인)."""
    from PIL import Image
    a = np.asarray(img.convert("RGB"), dtype=np.float32)
    lum = (a @ np.array([0.3, 0.59, 0.11], np.float32)) / 255.0
    lum = 0.35 + 0.65 * lum
    lines = 0.82 + 0.18 * (np.arange(a.shape[0]) % 8 < 5)[:, None]
    col = np.array([90, 235, 255], np.float32)
    out = np.clip(lum[..., None] * lines[..., None] * col, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGB")
