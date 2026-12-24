# -*- coding: utf-8 -*-
"""18편 "사형수 100명이 풀섬에 보내졌다" 확장을 엔진(render_pack/17 위)에 설치. 여러 번 실행해도 안전.

    python gr_install.py <engine_root> [--no-sfx]

- render/: gr_kit.py(룩 gr_court/gr_fog/gr_meadow/gr_night/gr_eerie/gr_heart/gr_wither/gr_dawn, 부품),
  gr_props.py(있으면), setlib/gr_*.py (+ .json)
- sets.py 끝에서 gr_kit import (gr_ 룩 등록), kingdom_props 에 gr_props BUILDERS/SIZES 합침 (있으면)
- 인물: gr_cast.py, 표정: make_faces_gr.py, 효과음: make_sfx_gr.py (각 창에서)
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for f in ("gr_kit.py", "gr_props.py"):
    if os.path.exists(os.path.join(HERE, f)):
        shutil.copy(os.path.join(HERE, f), R)
for f in os.listdir(os.path.join(HERE, "setlib")):
    if f.startswith("gr_"):
        shutil.copy(os.path.join(HERE, "setlib", f), os.path.join(R, "setlib"))
if os.path.exists(os.path.join(HERE, "make_sfx_gr.py")) and "--no-sfx" not in sys.argv:
    subprocess.run([sys.executable, os.path.join(HERE, "make_sfx_gr.py"), eng], check=True)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        t = t[:t.index(marker)].rstrip() + "\n"
    open(path, "w", encoding="utf8").write(t + "\n\n" + code)


append_once(os.path.join(R, "sets.py"), "# gr looks", """# gr looks (18편, engine_ext/gr_install.py)
try:
    import gr_kit as _grk  # noqa: F401  (registers gr_ looks)
except Exception as _e:
    print("gr_kit:", _e)
""")
if os.path.exists(os.path.join(HERE, "gr_props.py")):
    append_once(os.path.join(R, "kingdom_props.py"), "# gr_props", """# gr_props (18편)
try:
    import gr_props as _grp
    BUILDERS.update(_grp.BUILDERS)
    SIZES.update(_grp.SIZES)
except ImportError as _e:
    print("gr_props:", _e)
""")
print("gr installed ->", eng)
