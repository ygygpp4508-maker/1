# -*- coding: utf-8 -*-
"""12편 백화점 확장을 엔진에 설치 (wz_install.py 다음, 여러 번 실행해도 안전).
    python ds_install.py <engine_root>
- render/: ds_props.py (소품), ds_kit.py (백화점 부품·룩, 있으면), setlib/ds_*
- sets.py 끝에서 ds_kit import, kingdom_props 에 ds_props BUILDERS/SIZES 합침
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for f in ("ds_props.py", "ds_kit.py"):
    if os.path.exists(os.path.join(HERE, f)):
        shutil.copy(os.path.join(HERE, f), R)
for f in os.listdir(os.path.join(HERE, "setlib")):
    if f.startswith("ds_"):
        shutil.copy(os.path.join(HERE, "setlib", f), os.path.join(R, "setlib"))


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        t = t[:t.index(marker)].rstrip() + "\n"
    open(path, "w", encoding="utf8").write(t + "\n\n" + code)


append_once(os.path.join(R, "sets.py"), "# ds looks", """# ds looks (12편, engine_ext/ds_install.py)
try:
    import ds_kit as _dsk  # noqa: F401
except Exception as _e:
    print("ds_kit:", _e)
""")
append_once(os.path.join(R, "kingdom_props.py"), "# ds_props", """# ds_props (12편)
try:
    import ds_props as _dp
    BUILDERS.update(_dp.BUILDERS)
    SIZES.update(_dp.SIZES)
except ImportError as _e:
    print("ds_props:", _e)
""")
print("ds installed ->", eng)
