# -*- coding: utf-8 -*-
"""13편 "운무곡의 유망주 닌자" 인물 (전부 자체 디자인, 상업용 OK. 기존 작품의 의상·문양을 따르지 않음).

몸은 기존 블록 몸 + 짧은 여밈 상의(wizard_cast 의 칠하기: 상의색/여밈 테두리/안쪽 옷/허리띠),
넓은 소매, 긴 목도리(바람에 날리는 꼬리), 정강이 감개, 팔 토시, 등 뒤 짧은 대나무 통(두루마리).
머리는 10편 wz_hair 머릿결 메시, 표정은 만화 표정(코르소 선택).
그림자 닌자(흑무의 졸개): 먹빛 옷 + 두건 + 하얀 민무늬 가면 (얼굴을 덮음).

    python ninja_cast.py <engine_root> [name ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wizard_cast as WC  # noqa: E402

W = WC.W
shade = WC.MC_shade


def scarf(tail=1.0, side=0.42):
    """긴 목도리 (몸통 좌표: 가운데 0, 위 +y, 앞 -z): 목 둘레 + 등 뒤로 길게 늘어진 두 꼬리."""
    out = [(0, 0.88, 0, 1.4, 0.3, 1.14), (0, 0.72, 0, 1.28, 0.12, 1.08)]
    if tail:
        out += [(side, 0.3, 0.62, 0.34, 1.0 * tail, 0.08), (side + 0.12, -0.35 * tail, 0.66, 0.3, 0.7 * tail, 0.07),
                (side - 0.3, 0.45, 0.6, 0.3, 0.7 * tail, 0.07)]
    return out


def shin_wrap():
    """정강이 감개 (다리 좌표: x,z ±0.5 / y -1..1). 다리 면과 0.06 띄움 (겹침 깜빡임 방지)."""
    out = []
    for k in range(4):
        y = -0.62 + k * 0.22
        out.append((0, y, 0, 1.12, 0.14, 1.12))
    return out


def arm_guard():
    """팔 토시 (팔 좌표, 손목 위)."""
    return [(0, -0.5, 0, 1.12, 0.36, 1.12), (0, -0.33, 0, 1.18, 0.06, 1.18)]


def quiver():
    """등에 멘 짧은 대나무 통 (몸통 좌표) + 끈."""
    return [(-0.35, 0.1, 0.72, 0.36, 1.5, 0.36), (-0.35, 0.88, 0.72, 0.42, 0.08, 0.42)]


def strap():
    return [(0.0, 0.1, -0.53, 0.14, 2.0, 0.05)]


def hood():
    """그림자 닌자 두건 (머리 좌표, 머리 ±0.6): 정수리와 옆, 뒤를 덮음."""
    return [(0, 0.62, 0.02, 1.34, 0.18, 1.34), (-0.64, 0.05, 0.04, 0.1, 1.22, 1.3), (0.64, 0.05, 0.04, 0.1, 1.22, 1.3),
            (0, 0.05, 0.64, 1.34, 1.22, 0.1), (0, 0.48, -0.63, 1.34, 0.3, 0.08)]


def mask():
    """하얀 민무늬 가면 (얼굴 앞)."""
    return [(0, -0.05, -0.64, 1.1, 0.86, 0.06)]


def mask_eyes():
    return [(-0.22, 0.02, -0.68, 0.24, 0.08, 0.03), (0.22, 0.02, -0.68, 0.24, 0.08, 0.03)]


def N(skin, top, trim, hair, seed, height=1.0, inner="#2a2a30", sash="#3a2a20", scarf_col=None, shoes="#2a2420",
      wrap="#d8d0c0", guard=None, back=True, extras=(), long_coat=False, glasses=False, tail=1.0):
    ex = []
    if scarf_col:
        ex.append(("Torso", scarf(tail), scarf_col))
    for leg in ("Left Leg", "Right Leg"):
        ex.append((leg, shin_wrap(), wrap))
    for arm in ("Left Arm", "Right Arm"):
        ex.append((arm, arm_guard(), guard or shade(top, 0.7)))
    if back:
        ex += [("Torso", quiver(), "#8a6a3a"), ("Torso", strap(), "#4a3424")]
    ex += list(extras)
    return W(skin, top, trim, hair, seed, height=height, inner=inner, sash=sash, shoes=shoes, extras=ex,
             skirt=long_coat, glasses=glasses)


NINJA_CAST = {
    # 한결 17살 (주인공 유망주): 짙은 남청 상의 + 하늘색 여밈, 바람에 날리는 긴 하늘색 목도리, 흐트러진 흑발
    "nj_hangyeol": N("#F2CBA6", "#1E2C4A", "#7EC8F0", ("shaggy", "#1a1410"), 131, height=1.0, inner="#E8ECF2",
                     sash="#7EC8F0", scarf_col="#8ED4F8", shoes="#1e1e24", wrap="#E6E2DA", guard="#2A3A5E", tail=1.3),
    # 다온 17살 (친구, 의술 닌자): 연두빛 상의 + 크림 여밈, 높이 묶은 머리
    "nj_daon": N("#F7D8C0", "#5E8A4A", "#F0E6C8", ("high_pony", "#2a1c14"), 132, height=0.96, inner="#F6F0E0",
                 sash="#C8A04A", scarf_col="#F0E6C8", shoes="#3a2a20", wrap="#EFE8D8", tail=0.6),
    # 태강 18살 (라이벌): 검붉은 상의 + 검정 여밈, 넘긴 머리, 큰 키
    "nj_taegang": N("#E6B892", "#6A1E22", "#1E1A1A", ("swept_back", "#1e1612"), 133, height=1.06, inner="#2A2222",
                    sash="#1E1A1A", scarf_col=None, shoes="#1a1616", wrap="#C8BCAA", guard="#2A1A1A"),
    # 여울 사부 (할머니 스승): 회백 긴 겉옷 + 쪽빛 테두리, 흰머리 올림머리
    "nj_master": N("#E2B894", "#B8B4AA", "#2E4468", ("top_bun", "#d8d4cc"), 134, height=0.94, inner="#E8E2D4",
                   sash="#2E4468", scarf_col=None, shoes="#2a2420", wrap="#B8B4AA", guard="#2E4468", back=False,
                   long_coat=True),
}
# 시험관 셋 (상급 닌자): 같은 쪽빛 제복, 머리 모양만 다르게
_EX = [("undercut", "#1e1612", "#E8B48A"), ("side_part", "#2a1c14", "#F2C9A0"), ("buzz", "#1a1410", "#D9A57B")]
for _i, (_h, _c, _s) in enumerate(_EX):
    NINJA_CAST["nj_exam%d" % _i] = N(_s, "#2E3E56", "#B8C4D4", (_h, _c), 140 + _i, height=1.02, inner="#D8DEE6",
                                     sash="#B8C4D4", shoes="#1e1e24", wrap="#D0D4DA", guard="#1E2A3A")
# 마을 아이들 (바람개비를 드는 아이들) 6명
_KT = [("#C8503A", "#F2E2C0"), ("#3A6EA8", "#F0F0E8"), ("#E0A030", "#5A3A1A"), ("#5A8A5A", "#F0E6C8"),
       ("#8A4A9A", "#F0E0F0"), ("#D06A8A", "#FFF0F4")]
_KH = [("mop_kid", "#2a1c14"), ("twin_tails", "#1e1612"), ("messy_kid", "#3a2418"), ("bob_bangs", "#2a1c14"),
       ("curly_short", "#1a1410"), ("half_up", "#3a2418")]
_KS = ["#F5D0AE", "#F2C9A0", "#E8B48A", "#F7D7B8", "#EEC6A6", "#F5D3B2"]
for _i in range(6):
    NINJA_CAST["nj_kid%d" % _i] = N(_KS[_i], _KT[_i][0], _KT[_i][1], _KH[_i], 150 + _i, height=0.66,
                                    inner="#F6F0E0", sash=_KT[_i][1], shoes="#3a2a20", wrap="#EFE8D8", back=False)
# 마을 어른들 (축제) 4명
_AT = [("#7A5A3A", "#E8D8B8", "long_bangs", "#1e1612"), ("#3A4A6A", "#D8D0C0", "side_part", "#2a1c14"),
       ("#8A3A3A", "#F0E0C8", "low_pony", "#2a1c14"), ("#4A5A3A", "#E0D8C0", "wavy_short", "#3a2418")]
for _i, (_t, _r, _h, _c) in enumerate(_AT):
    NINJA_CAST["nj_ad%d" % _i] = N(_KS[_i], _t, _r, (_h, _c), 160 + _i, height=1.0, inner="#EFE8D8", sash=_r,
                                   shoes="#2a2420", wrap="#D8D0C0", back=False, long_coat=_i % 2 == 0)
# 그림자 닌자 (흑무의 연기 졸개): 먹빛 옷, 두건, 하얀 가면. 머리카락 없음
for _i in range(8):
    d = N("#2a2a30", "#16161c", "#2a2a34", ("buzz", "#0e0e12"), 170 + _i, height=1.0 + 0.03 * (_i % 3), inner="#0e0e12",
          sash="#3a1a3a", shoes="#0e0e12", wrap="#1e1e26", guard="#0e0e12", back=False,
          extras=[("Head", hood(), "#141418"), ("Head", mask(), "#ECE8E0"), ("Head", mask_eyes(), "#0a0a0e")])
    d["no_hair"] = True
    NINJA_CAST["nj_shadow%d" % _i] = d


def build(eng, name, spec):
    if spec.get("no_hair"):
        WC.MC.build(eng, name, spec)          # 머릿결 헤어 없이 (두건)
    else:
        WC.build(eng, name, spec)


if __name__ == "__main__":
    eng = sys.argv[1]
    for n in (sys.argv[2:] or list(NINJA_CAST)):
        build(eng, n, NINJA_CAST[n])
