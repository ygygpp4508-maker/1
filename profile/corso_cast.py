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


CORSO = dict(skin="#F4CDA6", height=1.0, shirt=dict(style="hoodie", color="#FF8A2B", accent="#D9610F"),
             sleeves="long", pants=dict(color="#2E3A55", shoes="#F5F5F5"), hair=dict(style="spiky", color="#3B2416"),
             extras=[("Torso", letter_c(), "#FFF3DC")])

if __name__ == "__main__":
    M.build(sys.argv[1], "k_corso", CORSO)
