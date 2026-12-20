# -*- coding: utf-8 -*-
"""16편 "저주로 고양이가 된 전설의 검사" 사람 인물 (전부 자체 디자인·직접 모델링, 상업용 OK. 기존 작품 인물·옷을 따르지 않음).

몸은 기존 블록 몸 + 옷 칠하기(픽셀마다), 머리는 10편 wz_hair 머릿결 메시 (+ 가닥 수염 '+short_beard'),
표정은 코르소 지시 "표정 원래꺼" → 만화 표정 (make_faces_ct.py: 엔진 기본 표정 + kg_ 표정을 ct_<인물>_<표정> 으로 복사).
주인공 단비: half_up 구릿빛 주황 (10~15편 주인공 messy_kid·wavy_short·shaggy·side_part·curly_short·braid_side 와 다름).

    python cat_cast.py <engine_root> [name ...]
    python cat_cast.py --check          # 부품 면 간격(몸 0.06, 부품끼리 0.04) + 머리 장신구·수염 간격 검사

겹쳐 반짝이는 곳 방지 규칙 (12편부터): 부품 면은 몸 면에서 0.06 이상, 부품끼리 같은 방향 면은 0.04 이상. 반투명 재질 없음.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import space_cast as SC  # noqa: E402  (콧수염 가닥 '+curl', 검사 도구, wz_hair 훅)
import ninja_cast as NC  # noqa: E402  (얼굴 앞 띄우기 _front_z)
from ng_hair import Hair  # noqa: E402

WC, MC, hexc, shade = SC.WC, SC.MC, SC.hexc, SC.shade
W_HAIR = SC.W_HAIR
check_gaps = SC.check_gaps


# ------------------------------------------------------------------ 짧은 수염 (두철): 콧수염 + 턱을 덮는 짧은 수염, 머릿결 가닥
def _short_beard(H, rng):
    """코 밑 콧수염(입 위로만) + 턱·볼 아래 짧은 수염 (입 상자 |x|<0.15, y -0.395..-0.23 앞은 지나지 않음).
    모든 가닥은 얼굴 면에서 0.05 이상 띄움."""
    on_surface = W_HAIR.on_surface
    for sx in (-1, 1):                                            # 콧수염: 짧고 숱 많게, 입꼬리에서 살짝 내려옴
        for k in range(18):
            x0 = sx * rng.uniform(0.01, 0.06)
            y0 = rng.uniform(-0.158, -0.17)
            gap = 0.052 + 0.03 * (k % 4) / 3.0 + rng.uniform(0, 0.006)
            L = rng.uniform(0.85, 1.0)
            pts = []
            for s in np.linspace(0, 1, 20):
                x = x0 + sx * 0.25 * L * min(1.0, s * 1.2)
                y = y0 - 0.02 * s
                if abs(x) > 0.16:
                    y -= 0.08 * L * ((abs(x) - 0.16) / 0.1) ** 1.3
                q = on_surface(np.array([x, y, -0.6]), gap)
                pts.append(np.array([x, y, q[2]]))
            H.add(pts, rng.uniform(0.05, 0.062), 0.04, lambda c: np.array([0, 0, -1.0]), taper=0.7)
    for k in range(72):                                           # 턱수염: 볼 아래~턱, 짧게 (턱 끝 아래 0.12 정도)
        u = (k + rng.uniform(0.1, 0.9)) / 72 * 2 - 1
        x0 = u * 0.5
        y0 = -0.43 + 0.30 * abs(u) ** 1.6                         # 가운데 -0.43(벌린 입 아래), 바깥 -0.13 (볼)
        if abs(x0) < 0.2:
            y0 = min(y0, -0.42)
        gap = 0.075 + 0.035 * (k % 5) / 4.0 + rng.uniform(0, 0.006)
        L = rng.uniform(0.2, 0.28) * (1.0 - 0.25 * abs(u))
        pts = []
        z_lock = None
        for s in np.linspace(0, 1, 16):
            y = y0 - L * s
            x = x0 * (1.0 - 0.12 * s) + 0.008 * math.sin(s * 6 + k)
            if y > -0.5 or z_lock is None:
                z = NC._front_z(x, max(y, -0.5), gap)
                if y <= -0.5:
                    z_lock = z
            else:
                z = z_lock
            pts.append(np.array([x, y, z]))
        H.add(pts, rng.uniform(0.07, 0.09), 0.05, lambda c: np.array([0, 0, -1.0]), taper=0.55)


_prev_hair = WC.wz_hair.hair


def _hair(style, seed=1):
    if not style.endswith("+short_beard"):
        return _prev_hair(style, seed)
    base = style.split("+")[0]
    g = _prev_hair(base, seed)
    H = Hair(seed + 7)
    _short_beard(H, H.rng)
    m = H.mesh()
    o = len(g["verts"])
    SC.STACHE_FROM[style] = o
    g = dict(g)
    g["verts"] = list(g["verts"]) + m["verts"]
    g["normals"] = list(g["normals"]) + m["normals"]
    g["uvs"] = list(g["uvs"]) + m["uvs"]
    g["faces"] = list(g["faces"]) + [[a + o, b + o, c + o] for a, b, c in m["faces"]]
    return g


WC.wz_hair.hair = _hair


# ------------------------------------------------------------------ 옷 칠하기
def ct_color(part, p, n, spec):
    g = spec.get("ct")
    if not g:
        return None
    x, y, z = p
    front = n[2] < -0.5
    back = n[2] > 0.5
    skin = hexc(spec["skin"])
    kind = g["kind"]
    C = {k: hexc(v) for k, v in g.items() if isinstance(v, str) and v.startswith("#")}
    if part == "Torso":
        if kind == "smith":                          # 단비: 크림 셔츠 + 열린 목깃 + 허리띠 (가죽 앞치마는 부품)
            c = C["shirt"].copy()
            if y > 0.8 and abs(x) < 0.45 and (front or back):
                c = shade(C["shirt"], 0.86)                # 셔츠 깃
            if front and y > 0.62 and abs(x) < 0.16 - (y - 0.62) * 0.0:
                c = shade(skin, 0.97)                      # 열린 목 (V 대신 작은 네모)
            if -0.98 < y < -0.8:
                c = C["belt"]
            return c
        if kind == "vest":                           # 두철: 짙은 회색 반팔 셔츠 + 붉은 갈색 조끼 (검은 앞치마는 부품)
            c = C["vest"].copy()
            if front and abs(x) < 0.3:
                c = C["shirt"].copy()
            if front and abs(abs(x) - 0.3) < 0.06:
                c = shade(C["vest"], 0.72)                 # 조끼 여밈 테두리
            if back and abs(y - 0.2) < 0.12:
                c = shade(C["vest"], 0.82)                 # 등 바느질 띠 (굵게)
            if y > 0.84 and abs(x) < 0.42 and (front or back):
                c = shade(C["shirt"], 0.85)
            if -0.98 < y < -0.78:
                c = C["belt"]
            return c
        if kind == "coat":                           # 천휘: 남색 긴 코트 + 은색 깃·앞 여밈, 가죽 허리띠
            c = C["coat"].copy()
            if y > 0.82:
                c = C["trim"]                              # 깃
            if front and abs(x) < 0.08 and y < 0.82:
                c = shade(C["coat"], 0.72)                 # 앞 여밈 (단추는 부품)
            if front and 0.4 < abs(x) < 0.82 and 0.2 < y < 0.55:
                c = shade(C["coat"], 1.22)                 # 가슴 덧판
            if -0.66 < y < -0.46:
                c = C["belt"]
                if front and abs(x) < 0.16:
                    c = C["trim"]                          # 버클
            return c
        if kind == "leather":                        # 경비대장: 가죽 갑옷 + 철 가슴판 칠 + 허리띠
            c = C["leather"].copy()
            if (front or back) and abs(x) < 0.78 and 0.05 < y < 0.78:
                c = C["metal"].copy()                      # 가슴판(칠)
                if abs(y - 0.42) < 0.06:
                    c = shade(C["metal"], 0.8)
            if (front or back) and abs(x) < 0.08 and y > 0.78:
                c = shade(C["leather"], 0.78)
            if -0.66 < y < -0.46:
                c = C["belt"]
                if front and abs(x) < 0.14:
                    c = C["metal"]
            if y < -0.66 and int(math.floor((x + 1.0) / 0.5)) % 2 == 0:
                c = shade(C["leather"], 0.85)              # 허리 아래 가죽 띠 (굵게)
            return c
        if kind == "tunic":                          # 마을 사람: 튜닉 + 허리띠
            c = C["tunic"].copy()
            if y > 0.82:
                c = shade(C["tunic"], 0.82)
            if "belt" in C and -0.62 < y < -0.44:
                c = C["belt"]
            return c
        if kind == "dress":                          # 마을 아주머니·여자아이: 원피스 + 앞 끈 + 허리끈
            c = C["dress"].copy()
            if y > 0.82:
                c = C["trim"]
            if front and abs(x) < 0.06 and y > 0.2:
                c = C["trim"]
            if -0.5 < y < -0.34:
                c = C["trim"]
            return c
        return None
    if part in ("Left Arm", "Right Arm"):
        if y < -0.72 and not g.get("gloves"):
            return skin                                    # 손
        if kind == "smith":                                # 걷어 올린 소매 (말린 단)
            if y > 0.0:
                return C["shirt"]
            if y > -0.18:
                return shade(C["shirt"], 0.82)
            return skin
        if kind == "vest":
            return C["shirt"] if y > 0.3 else skin         # 반팔 (팔뚝 덧판은 부품)
        if kind == "coat":
            if y < -0.56:
                return C["trim"]                           # 소매 끝 은색
            return C["coat"]
        if kind == "leather":
            if y < -0.5:
                return C["glove"]
            return C["leather"] if y < 0.45 else C["metal"]
        if kind == "tunic":
            return C["tunic"] if y > (-0.1 if g.get("roll") else -0.72) else skin
        if kind == "dress":
            return C["dress"] if y > 0.25 else skin
    if part in ("Left Leg", "Right Leg"):
        if y < -0.6:
            return C.get("boots", hexc("#3a2e26"))
        if kind == "dress":
            return skin if y < 0.0 else C["dress"]
        return C.get("pants", hexc("#3a3a44"))
    return None


_prev_color = MC.kingdom_color


def _color(part, p, n, spec):
    c = ct_color(part, p, n, spec)
    if c is not None:
        return c
    return _prev_color(part, p, n, spec)


MC.kingdom_color = _color


def P(skin, hair, seed, height=1.0, extras=(), no_hair=False, **ct):
    """ct: kind + 색들. hair: (style, color)."""
    main = ct.get("shirt") or ct.get("coat") or ct.get("leather") or ct.get("tunic") or ct.get("dress")
    return dict(skin=skin, height=height, shirt=dict(style="plain", color=main, accent=main), sleeves="long",
                pants=dict(color=ct.get("pants", "#3a3a44"), shoes=ct.get("boots", "#3a2e26")),
                hair=dict(style="none", color=hair[1]), ct=ct, extras=list(extras), ng_hair=hair, seed=seed,
                glasses=False, no_hair=no_hair)


# ------------------------------------------------------------------ 부품 (몸통 x ±1, y ±1, z ±0.5 / 팔·다리 x ±0.5, y ±1, z ±0.5 / 머리 ±0.6)
def apron(y0=-1.0, y1=0.55, w=1.6):
    """몸통 앞 앞치마 판 (앞면 -0.5 에서 0.08 띄움) + 목끈 두 줄 (어깨 위로 넘어감)."""
    return [(0, (y0 + y1) / 2, -0.61, w, y1 - y0, 0.06),
            (-0.5, 0.79, -0.61, 0.12, 0.5, 0.06), (0.5, 0.79, -0.61, 0.12, 0.5, 0.06)]


def apron_leg(L=0.9):
    """앞치마 아랫단 (다리 앞, 앞면 -0.5 에서 0.08 띄움): 걸을 때 다리와 같이 움직임."""
    return [(0, 1.0 - L / 2, -0.61, 1.06, L, 0.06)]


def apron_pocket(x=0.0, y=-0.45, w=0.9):
    return [(x, y, -0.68, w, 0.4, 0.04)]                          # 앞치마 앞 -0.64 에서 0.04 앞


def tool_pouch():
    """허리 공구 주머니 (앞치마 앞 오른쪽 아래, 앞면 -0.64 에서 0.02 앞에 뒷면, 앞면 -0.76) + 덮개 + 주머니에 꽂힌 줄 손잡이."""
    return [(0.6, -0.72, -0.71, 0.5, 0.42, 0.1),                  # z -0.76..-0.66
            (0.6, -0.5, -0.76, 0.56, 0.1, 0.12)]                  # 덮개 z -0.82..-0.70


def pouch_handle():
    return [(0.48, -0.38, -0.71, 0.08, 0.26, 0.06)]               # 줄(공구) 손잡이 (덮개 위로 나옴)


def soot():
    """볼 그을음 자국 (얼굴 앞면 -0.6 에서 0.06 띄움, 작은 판)."""
    return [(0.3, -0.12, -0.67, 0.16, 0.07, 0.02)]                # 뒷면 -0.66


def big_forearm():
    """두철의 두꺼운 팔뚝 (팔 좌표, 둘레 ±0.5 에서 0.08 밖)."""
    return [(0, -0.22, 0, 1.16, 0.9, 1.16)]                       # y -0.67..0.23


def wrist_wrap():
    return [(0, -0.55, 0, 1.28, 0.14, 1.28)]                       # 팔뚝 덧판(±0.58) 에서 0.06 밖


def coat_skirt(L=1.3):
    """긴 코트 아랫자락 (다리 좌표, 다리 둘레 ±0.5 에서 0.07 밖, 무릎 아래까지)."""
    return [(0, 0.98 - L / 2, 0, 1.14, L, 1.14)]


def buttons():
    """코트 앞 은색 단추 (몸통 앞 -0.5 에서 0.06 띄움)."""
    return [(0.18, yy, -0.58, 0.12, 0.12, 0.04) for yy in (0.6, 0.25, -0.1)]


def back_scabbard():
    """등에 멘 검집 (몸통 뒤 0.5 에서 0.08 띄움) + 오른쪽 어깨 위로 나온 손잡이·코등이 + 가슴을 지나는 멜빵."""
    return [(0.38, -0.1, 0.66, 0.2, 1.7, 0.16),                   # 검집 z 0.58..0.74
            (0.38, 0.8, 0.66, 0.44, 0.08, 0.26)]                  # 코등이 (손잡이는 어깨 위로 안 나옴: 머리카락과 겹침 방지)


def scabbard_tip():
    return [(0.38, -0.98, 0.66, 0.26, 0.08, 0.22)]                # 검집 끝 은색 쇠 (검집 둘레 0.03 밖, 아래)


def sash():
    """멜빵 끈 (앞) - 대각선 대신 왼쪽 어깨에서 내려오는 세로 끈."""
    return [(-0.5, 0.45, -0.58, 0.16, 1.0, 0.04), (-0.5, 0.45, 0.58, 0.16, 1.0, 0.04)]


def boot_cuff():
    return [(0, -0.56, 0, 1.12, 0.1, 1.12)]


def helm():
    """경비대장 철 투구 (머리 ±0.6 바깥 0.07, 얼굴 열림) + 코 가리개 + 정수리 판."""
    return [(0, 0.66, 0.02, 1.34, 0.36, 1.34), (0, 0.9, 0.02, 0.9, 0.14, 0.9),
            (-0.67, 0.15, 0.1, 0.1, 0.75, 1.1), (0.67, 0.15, 0.1, 0.1, 0.75, 1.1),
            (0, 0.15, 0.67, 1.24, 0.75, 0.1)]


def helm_rim():
    return [(0, 0.48, 0.02, 1.46, 0.06, 1.46), (0, 0.28, -0.69, 0.12, 0.42, 0.06)]   # 챙 테두리, 코 가리개


def shoulder_guard():
    """어깨 가죽 보호대 (팔 위 1.0 에서 0.06 위, 옆 ±0.5 에서 0.08 밖)."""
    return [(0, 0.86, 0, 1.16, 0.4, 1.16), (0, 1.12, 0, 1.3, 0.12, 1.3)]


def spear():
    """경비대장 창: 오른손에 세워 쥔 자루 (팔 좌표, 손 앞 -0.5 에서 0.06 띄움) + 쇠 창날 (단색 부품 두 개)."""
    return [(0, -0.2, -0.64, 0.14, 4.6, 0.12)]                    # 자루 y -2.5..2.1, z -0.70..-0.58


def spear_head():
    return [(0, 2.45, -0.64, 0.26, 0.7, 0.08), (0, 2.12, -0.64, 0.4, 0.1, 0.2)]   # 창날 + 물림쇠


def scarf_kid():
    return [(0, 0.9, 0, 1.4, 0.22, 1.2)]


def basket_arm():
    """장바구니를 팔에 건 모습 대신 등 뒤 작은 봇짐 (몸통 뒤 0.5 에서 0.08)."""
    return [(0, 0.1, 0.78, 1.2, 1.0, 0.4)]


SKIN = ["#F5D0AE", "#F2C9A0", "#E8B48A", "#F7D7B8", "#D9A57B", "#EEC6A6", "#C98D62", "#F5D3B2"]

CAT_CAST = {
    # 단비 13살 (주인공, 대장장이 소녀): half_up 구릿빛 주황, 크림 셔츠(걷은 소매), 짙은 갈색 가죽 앞치마, 갈색 바지, 가죽 장화, 공구 주머니
    "ct_danbi": P("#F3CBA6", ("half_up", "#C2622A"), 181, height=0.86, kind="smith", shirt="#EFE4CC", belt="#4A3222",
                  pants="#6A4A32", boots="#4A3020",
                  extras=[("Torso", apron(-1.0, 0.5, 1.66), "#4A2E1E"), ("Torso", tool_pouch(), "#7A5638"),
                          ("Torso", pouch_handle(), "#2E2A28")]  # 볼 그을음 판은 코르소 지시로 뺌 (얼굴 앞 블럭)
                  + [(l, apron_leg(0.8), "#4A2E1E") for l in ("Left Leg", "Right Leg")]
                  + [(l, boot_cuff(), "#5E3E28") for l in ("Left Leg", "Right Leg")]),
    # 두철 장인 (50대, 덩치 큼): swept_back 짙은 회색 + 짧은 수염, 붉은 갈색 조끼, 두꺼운 팔, 검은 가죽 앞치마
    "ct_ducheol": P("#D9A47C", ("swept_back+short_beard", "#55575C"), 182, height=1.12, kind="vest", shirt="#3E4046",
                    vest="#8A3E2A", belt="#2A2420", pants="#3A3430", boots="#2A221E",
                    extras=[("Torso", apron(-1.0, 0.45, 1.76), "#1E1C1C"), ("Torso", apron_pocket(-0.4, -0.45, 0.6), "#2E2A2A")]
                    + [(a, big_forearm(), "#D9A47C") for a in ("Left Arm", "Right Arm")]
                    + [(a, wrist_wrap(), "#4A3A2E") for a in ("Left Arm", "Right Arm")]
                    + [(l, apron_leg(1.0), "#1E1C1C") for l in ("Left Leg", "Right Leg")]),
    # 천휘 (백 년 전 검사, 30대): long_side 은백색, 남색 긴 코트 + 은색 단추·깃, 등에 멘 검집
    "ct_cheonhwi": P("#EFC8A4", ("long_side", "#DCDDE2"), 183, height=1.04, kind="coat", coat="#1E2A4E", trim="#C4CAD4",
                     belt="#3A2A20", pants="#262A36", boots="#1E1C22",
                     extras=[("Torso", buttons(), "#C4CAD4"), ("Torso", back_scabbard(), "#2A2230"),
                             ("Torso", scabbard_tip(), "#C4CAD4")]
                     + [(l, coat_skirt(1.3), "#1E2A4E") for l in ("Left Leg", "Right Leg")]),
    # 경비대장 (철 투구, 가죽 갑옷, 창)
    "ct_guard": P("#E0AE86", ("none", "#2a1c14"), 184, height=1.06, no_hair=True, kind="leather", leather="#6A4A2E",
                  metal="#8A9098", belt="#2E241C", glove="#3A2A1E", pants="#3A3430", boots="#2A2018",
                  extras=[("Head", helm(), "#7E848C"), ("Head", helm_rim(), "#5E646C"),
                          ("Right Arm", spear(), "#6A4E30"), ("Right Arm", spear_head(), "#B8BEC6")]
                  + [(a, shoulder_guard(), "#5A3E26") for a in ("Left Arm", "Right Arm")]
                  + [(l, boot_cuff(), "#5A3E26") for l in ("Left Leg", "Right Leg")]),
}

# 장터 마을 사람 6명 (옷·헤어 다양, 아이 둘: vil4 남자아이, vil5 여자아이)
_V = [
    ("tunic", dict(tunic="#5E7A4A", belt="#3A2E22", roll=True), ("side_part", "#3a2418"), 1.0, "#4A4238", "#3A2E26", []),
    ("dress", dict(dress="#9A4E5A", trim="#E8DCC4"), ("low_pony", "#1e1612"), 0.94, "#4A4238", "#5A3E2E",
     [("Torso", apron(-1.0, 0.35, 1.5), "#E6DCC8")]),
    ("tunic", dict(tunic="#4A6A8A", belt="#2E2A26"), ("buzz", "#2a1c14"), 1.02, "#3A3A40", "#2E2A26", []),
    ("dress", dict(dress="#C8A060", trim="#6A4A2E"), ("top_bun", "#A8A4A0"), 0.9, "#4A4238", "#4A3A2E",
     [("Torso", basket_arm(), "#8A6A40")]),
    ("tunic", dict(tunic="#C87A3A", belt="#4A3A2A"), ("mop_kid", "#2a1c14"), 0.74, "#5A5048", "#3A2E26",
     [("Torso", scarf_kid(), "#3E6A8A")]),
    ("dress", dict(dress="#5A8A7A", trim="#F0E6D0"), ("twin_tails", "#4a2a18"), 0.72, "#4A4238", "#6A3A3A", []),
]
for _i, (_k, _c, _h, _ht, _pants, _boots, _ex) in enumerate(_V):
    CAT_CAST["ct_vil%d" % _i] = P(SKIN[(_i + 2) % 8], _h, 190 + _i, height=_ht, kind=_k, pants=_pants, boots=_boots,
                                  extras=_ex, **_c)


def build(eng, name, spec):
    if spec.get("no_hair"):
        MC.build(eng, name, spec)            # 투구 아래 머리 없음 (겹침 방지)
    else:
        WC.build(eng, name, spec)


def mesh_check(name, spec, min_gap=0.04):
    if spec.get("no_hair"):
        return []
    return SC.mesh_check(name, spec, min_gap)


if __name__ == "__main__":
    eng = sys.argv[1]
    if eng == "--check":
        nbad = 0
        for n, s in CAT_CAST.items():
            for b in check_gaps(s) + mesh_check(n, s):
                nbad += 1
                print(n, b)
        print("check:", len(CAT_CAST), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in (sys.argv[2:] or list(CAT_CAST)):
        build(eng, n, CAT_CAST[n])
