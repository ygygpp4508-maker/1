# -*- coding: utf-8 -*-
"""16편 "고양이가 된 전설의 검사" 확장을 엔진에 설치 (cs_install.py 다음에 실행, 여러 번 실행해도 안전).

    python sp_install.py <engine_root>

- render/: ct_kit.py(룩 gm_day/gm_sunset/gm_night/gm_glitch/gm_dungeon·부품), cat_props.py(있으면), setlib/gm_*.py (+ .json)
- sets.py 끝에서 ct_kit import (ct_ 룩 등록), kingdom_props 에 cat_props BUILDERS/SIZES 합침
- 인물: game_cast.py, 표정: make_faces_gm.py, 효과음: make_sfx_ct.py
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for f in ("ct_kit.py", "cat_props.py", "cat_creature.py"):
    if os.path.exists(os.path.join(HERE, f)):
        shutil.copy(os.path.join(HERE, f), R)
for f in os.listdir(os.path.join(HERE, "setlib")):
    if f.startswith("ct_"):
        shutil.copy(os.path.join(HERE, "setlib", f), os.path.join(R, "setlib"))
if os.path.exists(os.path.join(HERE, "make_sfx_ct.py")) and "--no-sfx" not in sys.argv:
    subprocess.run([sys.executable, os.path.join(HERE, "make_sfx_ct.py"), eng], check=True)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        t = t[:t.index(marker)].rstrip() + "\n"
    open(path, "w", encoding="utf8").write(t + "\n\n" + code)


append_once(os.path.join(R, "sets.py"), "# ct looks", """# ct looks (16편, engine_ext/gm_install.py)
try:
    import ct_kit as _ctk  # noqa: F401  (registers gm_ looks)
except Exception as _e:
    print("ct_kit:", _e)
""")
append_once(os.path.join(R, "kingdom_props.py"), "# cat_creature", """# cat_creature (16편: 고양이 호떡 변형 소품)
try:
    import cat_creature as _cc
    BUILDERS.update(_cc.BUILDERS)
    SIZES.update(_cc.SIZES)
except ImportError as _e:
    print("cat_creature:", _e)
""")
append_once(os.path.join(R, "kingdom_props.py"), "# cat_props", """# cat_props (16편)
try:
    import cat_props as _cp
    BUILDERS.update(_cp.BUILDERS)
    SIZES.update(_cp.SIZES)
except ImportError as _e:
    print("cat_props:", _e)
""")
append_once(os.path.join(eng, "bounce", "core", "propinfo.py"), "# ct seats", """# ct seats (16편: 단비 대장간 의자, 등받이 -y 쪽 -> +y 를 보고 앉음)
SEATS["ct_smithy"] = {"chair": (-3.0, 2.0, 0.0, 2.0)}
""")
print("ct installed ->", eng)
append_once(os.path.join(eng, "bounce", "moves", "fall.py"), "# no floor fx", """# no floor fx (14편, 코르소: 누울 때 바닥에 생기는 터짐·먼지 효과가 어색함 -> 모든 넘어짐/눕기에서 없앰)
def _impact(scene, a, t, along, beside=2.2, n=4, burst=1.6):
    return
""")
