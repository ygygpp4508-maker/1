# -*- coding: utf-8 -*-
"""15편 "NPC가 몰래 플레이어를 키우는 게임" 확장을 엔진에 설치 (cs_install.py 다음에 실행, 여러 번 실행해도 안전).

    python sp_install.py <engine_root>

- render/: gm_kit.py(룩 gm_day/gm_sunset/gm_night/gm_glitch/gm_dungeon·부품), game_props.py(있으면), setlib/gm_*.py (+ .json)
- sets.py 끝에서 gm_kit import (gm_ 룩 등록), kingdom_props 에 game_props BUILDERS/SIZES 합침
- 인물: game_cast.py, 표정: make_faces_gm_ct.py (만화 표정), 효과음: make_sfx_gm.py
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for f in ("gm_kit.py", "game_props.py"):
    if os.path.exists(os.path.join(HERE, f)):
        shutil.copy(os.path.join(HERE, f), R)
for f in os.listdir(os.path.join(HERE, "setlib")):
    if f.startswith("gm_"):
        shutil.copy(os.path.join(HERE, "setlib", f), os.path.join(R, "setlib"))
if os.path.exists(os.path.join(HERE, "make_sfx_gm.py")) and "--no-sfx" not in sys.argv:
    subprocess.run([sys.executable, os.path.join(HERE, "make_sfx_gm.py"), eng], check=True)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        t = t[:t.index(marker)].rstrip() + "\n"
    open(path, "w", encoding="utf8").write(t + "\n\n" + code)


append_once(os.path.join(R, "sets.py"), "# gm looks", """# gm looks (15편, engine_ext/gm_install.py)
try:
    import gm_kit as _gmk  # noqa: F401  (registers gm_ looks)
except Exception as _e:
    print("gm_kit:", _e)
""")
append_once(os.path.join(R, "kingdom_props.py"), "# game_props", """# game_props (15편)
try:
    import game_props as _gp
    BUILDERS.update(_gp.BUILDERS)
    SIZES.update(_gp.SIZES)
except ImportError as _e:
    print("game_props:", _e)
""")
print("gm installed ->", eng)
append_once(os.path.join(eng, "bounce", "moves", "fall.py"), "# no floor fx", """# no floor fx (14편, 코르소: 누울 때 바닥에 생기는 터짐·먼지 효과가 어색함 -> 모든 넘어짐/눕기에서 없앰)
def _impact(scene, a, t, along, beside=2.2, n=4, burst=1.6):
    return
""")
