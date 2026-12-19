# -*- coding: utf-8 -*-
"""11편 "매일 밤 지도가 바뀌는 성" 인물 (전부 자체 디자인).

몸은 기존 블록 몸 + 겨울 외투(wizard_cast 의 칠하기 재사용: 외투색/깃/안쪽 스웨터/허리 띠),
목도리·털모자 블록, 머리는 9편 ng_hair 머릿결 메시, 표정은 만화 표정(코르소: 이전 스타일이 낫다).

    python castle_cast.py <engine_root> [name ...]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wizard_cast as WC  # noqa: E402

W = WC.W
shade = WC.MC_shade


def scarf(tail=1):
    """목도리 (몸통 좌표: 가운데 0, 위 +y, 앞 -z): 목 둘레 + 앞으로 늘어진 꼬리."""
    out = [(0, 0.86, 0, 1.36, 0.26, 1.16), (0, 0.72, 0, 1.24, 0.1, 1.12)]          # 몸통 앞면(z -0.5)과 겹치지 않게 띄움
    if tail:
        out += [(0.42, 0.34, -0.58, 0.32, 0.86, 0.08), (0.42, -0.12, -0.59, 0.34, 0.1, 0.09)]
    return out


def collar():
    """외투 털 깃 (몸통 좌표)."""
    return [(0, 1.0, 0.1, 2.1, 0.28, 0.9), (-0.72, 0.82, -0.56, 0.5, 0.36, 0.08), (0.72, 0.82, -0.56, 0.5, 0.36, 0.08)]


def buttons(col_y=(0.55, 0.15, -0.25)):
    return [(0.0, y, -0.555, 0.12, 0.12, 0.07) for y in col_y]          # 옷면에서 띄움 (반짝임 방지)


def coat_skirt():
    """긴 외투 자락 (몸통 좌표): 몸통 아래(y -1)부터 시작해서 내린 손과 겹치지 않음, 면도 몸통과 안 겹침."""
    return [(0, -1.335, 0.0, 2.12, 0.64, 1.14), (0, -1.86, 0.02, 2.22, 0.5, 1.2), (0, -2.2, 0.04, 2.3, 0.3, 1.26)]


def sleeve():
    """외투 소매 (팔 좌표): 팔보다 사방으로 0.07 커서 팔 면과 겹치지 않음 (앞면 z-fighting 없음)."""
    return [(0, -0.3, 0.0, 1.14, 1.0, 1.14)]


def C(skin, coat, trim, hair, seed, height=1.0, inner="#E8E2D4", scarf_col=None, shoes="#3a2a20", fur=False, glasses=False,
      long_coat=False, extras=()):
    ex = []
    if scarf_col:
        ex.append(("Torso", scarf(), scarf_col))
    if fur:
        ex.append(("Torso", collar(), trim))
    ex.append(("Torso", buttons(), shade(trim, 0.8)))
    ex += list(extras)
    d = W(skin, coat, trim, hair, seed, height=height, inner=inner, sash=shade(coat, 0.78), shoes=shoes, extras=(),
          skirt=False, glasses=glasses)
    # wizard_cast 의 소매(앞면이 팔 앞면과 같은 면)와 도포 자락(손과 겹침) 대신 띄운 소매·자락
    d["extras"] = ([("Torso", coat_skirt(), coat)] if long_coat else []) + \
        [("Left Arm", sleeve(), coat), ("Right Arm", sleeve(), coat)] + ex
    return d


CASTLE_CAST = {
    # 하린 13살 (주인공, 내레이션): 붉은 더플 외투, 크림 목도리, 긴 흑갈색 생머리
    "cs_harin": C("#F6D6BC", "#A8323A", "#E9DCC4", ("long_down", "#2a1c16"), 71, height=0.92, inner="#EFE6D6",
                  scarf_col="#EDE3CF", shoes="#4A2E24", long_coat=True),
    # 도겸 14살: 남색 패딩 점퍼 + 회색 털 깃, 짧은 머리
    "cs_dogyeom": C("#E9BE98", "#22345E", "#BFC3C8", ("short_man", "#1e1612"), 72, height=0.98, inner="#3A3A40",
                    shoes="#2A2420", fur=True),
    # 준호 12살: 올리브 초록 코트 + 체크 목도리, 동그란 안경, 단정한 머리
    "cs_junho": C("#F2CBA6", "#4E6A3A", "#D9C9A0", ("bob_kid", "#2a1e16"), 73, height=0.88, inner="#E0D6C0",
                  scarf_col="#B4483A", shoes="#3A2A20", glasses=True),
    # 소미 7살: 노란 외투, 분홍 목도리, 묶은 머리
    "cs_somi": C("#F8DCC4", "#E8B23A", "#FFF2D6", ("long_tied", "#3a2418"), 74, height=0.66, inner="#FFF6E6",
                 scarf_col="#E88AA0", shoes="#8A3A3A", long_coat=True),
    # 태오 10살: 주황 패딩, 겁 많은 꼬마, 부스스한 단발
    "cs_taeo": C("#EBC09A", "#D8642A", "#F2E2C8", ("bob_kid", "#4a2e1c"), 75, height=0.78, inner="#4A5A6A",
                 shoes="#2E2A28", fur=True),
    # 첫 번째 길 잃은 아이 (성지기의 진짜 모습): 아주 낡은 갈색 모직 외투, 기운 자국, 회색 목도리
    "cs_keeperboy": C("#EED2B6", "#6A5038", "#A89478", ("bob_kid", "#3a2a1c"), 76, height=0.84, inner="#C8BCA8",
                      scarf_col="#8A8A86", shoes="#2E241C", long_coat=True),
}
# 초상화 속 옛날 아이들 (낡은 겨울 외투)
_OLD = [("#5A4A3A", "#A89478"), ("#4A4A5A", "#B0A890"), ("#6A3A30", "#C8B090"), ("#3E4E3A", "#B8AC90")]
_HAIR = [("bob_kid", "#2a1c14"), ("long_down", "#3a2418"), ("short_man", "#1e1612"), ("long_tied", "#4a2e1c")]
_SK = ["#F2C9A0", "#F5D0AE", "#E8B48A", "#F7D7B8"]
for _i in range(4):
    CASTLE_CAST["cs_old%d" % _i] = C(_SK[_i], _OLD[_i][0], _OLD[_i][1], _HAIR[_i], 80 + _i, height=0.82,
                                     inner="#C8BCA8", scarf_col="#7A7A74" if _i % 2 else None, shoes="#2E241C")


def build(eng, name, spec):
    WC.build(eng, name, spec)


if __name__ == "__main__":
    eng = sys.argv[1]
    for n in (sys.argv[2:] or list(CASTLE_CAST)):
        build(eng, n, CASTLE_CAST[n])
