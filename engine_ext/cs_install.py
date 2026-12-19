# -*- coding: utf-8 -*-
"""11편 "매일 밤 지도가 바뀌는 성" 확장을 엔진에 설치 (wz_install.py 다음에 실행, 여러 번 실행해도 안전).

    python cs_install.py <engine_root>

- render/: castle_kit.py(룩·부품), castle_props.py(지도·깃펜·초상화·문·그림자 등), setlib/cs_*.py
- assets/cs_tex/: castle_tex.py 로 그린 지도·초상화·골목 그림
- sets.py 끝에서 castle_kit import (cs_ 룩 등록), kingdom_props 에 castle_props BUILDERS/SIZES 합침
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for f in ("castle_kit.py", "castle_props.py"):
    shutil.copy(os.path.join(HERE, f), R)
for f in os.listdir(os.path.join(HERE, "setlib")):
    if f.startswith("cs_"):
        shutil.copy(os.path.join(HERE, "setlib", f), os.path.join(R, "setlib"))
subprocess.run([sys.executable, os.path.join(HERE, "make_sfx_cs.py"), eng], check=True)
subprocess.run([sys.executable, os.path.join(HERE, "castle_tex.py"), eng, os.path.join(eng, "assets", "cs_tex")], check=True)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        t = t[:t.index(marker)].rstrip() + "\n"
    open(path, "w", encoding="utf8").write(t + "\n\n" + code)


append_once(os.path.join(R, "sets.py"), "# cs looks", """# cs looks (11편, engine_ext/cs_install.py)
try:
    import castle_kit as _csk  # noqa: F401  (registers cs_ looks)
except Exception as _e:
    print("castle_kit:", _e)
""")
append_once(os.path.join(R, "kingdom_props.py"), "# castle_props", """# castle_props (11편)
try:
    import castle_props as _cp
    BUILDERS.update(_cp.BUILDERS)
    SIZES.update(_cp.SIZES)
except ImportError as _e:
    print("castle_props:", _e)
""")
print("cs installed ->", eng)

# 11편: pose 에 dur (천천히 이어지는 동작) — plan_story.py
_ps = os.path.join(sys.argv[1] if len(sys.argv) > 1 else "/home/user/eng", "bounce", "tools", "plan_story.py")
_t = open(_ps, encoding="utf8").read()
_a = '            A.pose(a, t, d["pose"], face=d.get("face"))\n'
if _a in _t:
    open(_ps, "w", encoding="utf8").write(_t.replace(_a, '            A.pose(a, t, d["pose"], face=d.get("face"), dur=d.get("dur"))   # dur (s): slow, eased travel (11편)\n'))
