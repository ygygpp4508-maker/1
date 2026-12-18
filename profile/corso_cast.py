# -*- coding: utf-8 -*-
"""코르소 채널 프로필 캐릭터 (자체 디자인, 코드로 그림). make_cast.build() 로 만든다.

    python corso_cast.py <engine_root>
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine_ext"))
import make_cast as M  # noqa: E402


def letter_c():
    """가슴 왼쪽(보는 쪽 오른쪽)의 블록 'C' 마크. 몸통 앞면 z=-0.5."""
    x, y, z, d = -0.56, 0.36, -0.515, 0.03
    return [(x, y + 0.2, z, 0.34, 0.08, d), (x, y - 0.2, z, 0.34, 0.08, d), (x + 0.13, y, z, 0.08, 0.48, d)]


import numpy as np  # noqa: E402

BODY, SLEEVE, TEE, RIB, RIB2 = (M.hexc(h) for h in ("#3E86E0", "#F4EEDF", "#FFFFFF", "#1F2F5C", "#F4EEDF"))


def varsity(part, p, n, spec):
    """야구점퍼(바시티 재킷): 하늘색 몸판, 크림색 소매, 남색/크림 줄무늬 시보리, 안에 흰 티."""
    if spec.get("outfit") != "varsity" or part not in ("Torso", "Left Arm", "Right Arm"):
        return None
    x, y, z = p
    front = n[2] < -0.5
    rib = lambda v: RIB if int(v * 18) % 3 else RIB2
    if part == "Torso":
        if y > 0.86:
            return rib(y)                                    # 목 시보리
        if y < -0.8:
            return rib(-y)                                   # 밑단 시보리
        if front and abs(x) < 0.17:
            return TEE                                       # 열린 앞섶 사이 흰 티
        if front and abs(abs(x) - 0.22) < 0.035 and int((y + 1) * 3.3 + 0.5) % 2 == 0 and abs(((y + 1) * 3.3) % 1 - 0.5) > 0.3:
            return SLEEVE                                    # 똑딱단추
        return BODY
    if y < -0.82:
        return M.hexc(spec["skin"])
    if y < -0.62:
        return rib(-y)                                       # 소매 시보리
    return SLEEVE


_prev = M.cyber_color
M.cyber_color = lambda part, p, n, spec: varsity(part, p, n, spec) if spec.get("outfit") == "varsity" else _prev(part, p, n, spec)

ORANGE_HOODIE = dict(skin="#F4CDA6", height=1.0, shirt=dict(style="hoodie", color="#FF8A2B", accent="#D9610F"),
             sleeves="long", pants=dict(color="#2E3A55", shoes="#F5F5F5"), hair=dict(style="spiky", color="#3B2416"),
             extras=[("Torso", letter_c(), "#FFF3DC")])

CORSO = dict(skin="#F4CDA6", height=1.0, outfit="varsity", shirt=dict(style="plain", color="#3E86E0", accent="#F4EEDF"),
             sleeves="long", pants=dict(color="#2B2F3A", shoes="#F5F5F5"), hair=dict(style="spiky", color="#3B2416"),
             extras=[("Torso", letter_c(), "#F4EEDF")])

if __name__ == "__main__":
    M.build(sys.argv[1], "k_corso", CORSO)
