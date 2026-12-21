# -*- coding: utf-8 -*-
"""19편 "999번 죽은 소년" 확장을 엔진(render_pack/18 위)에 설치. 여러 번 실행해도 안전.

    python tw_install.py <engine_root> [--no-sfx]

- render/: tw_kit.py(룩 tw_plaza/tw_dungeon/tw_moss/tw_boss/tw_top/tw_heart/tw_victory, 부품),
  tw_props.py(있으면), setlib/tw_*.py (+ .json)
- sets.py 끝에서 tw_kit import (tw_ 룩 등록), kingdom_props 에 tw_props BUILDERS/SIZES 합침 (있으면)
- 인물: tw_cast.py, 표정: make_faces_tw.py, 효과음: make_sfx_tw.py (각 창에서)
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for f in ("tw_kit.py", "tw_props.py"):
    if os.path.exists(os.path.join(HERE, f)):
        shutil.copy(os.path.join(HERE, f), R)
for f in os.listdir(os.path.join(HERE, "setlib")):
    if f.startswith("tw_"):
        shutil.copy(os.path.join(HERE, "setlib", f), os.path.join(R, "setlib"))
if os.path.exists(os.path.join(HERE, "make_sfx_tw.py")) and "--no-sfx" not in sys.argv:
    subprocess.run([sys.executable, os.path.join(HERE, "make_sfx_tw.py"), eng], check=True)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        t = t[:t.index(marker)].rstrip() + "\n"
    open(path, "w", encoding="utf8").write(t + "\n\n" + code)


append_once(os.path.join(R, "sets.py"), "# tw looks", """# tw looks (19편, engine_ext/tw_install.py)
try:
    import tw_kit as _twk  # noqa: F401  (registers tw_ looks)
except Exception as _e:
    print("tw_kit:", _e)
""")
if os.path.exists(os.path.join(HERE, "tw_props.py")):
    append_once(os.path.join(R, "kingdom_props.py"), "# tw_props", """# tw_props (18편)
try:
    import tw_props as _twp
    BUILDERS.update(_twp.BUILDERS)
    SIZES.update(_twp.SIZES)
except ImportError as _e:
    print("tw_props:", _e)
""")
print("tw installed ->", eng)
