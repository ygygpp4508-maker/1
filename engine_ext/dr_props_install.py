# -*- coding: utf-8 -*-
"""23편 소품(dr_props.py)을 엔진에 설치 (여러 번 실행해도 안전). dr_installa.py 에서 불러도 되고 따로 실행해도 된다.

    python dr_props_install.py <engine_root>

- render/ 에 dr_props.py 복사 (game_props.py 의 도우미를 씀: 15편 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("dr_peng") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("dr_props.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end dr_props", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end dr_props"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# dr_props", """# dr_props (23편, engine_ext/dr_props_install.py)
try:
    import dr_props as _drp
    BUILDERS.update(_drp.BUILDERS)
    SIZES.update(_drp.SIZES)
except ImportError as _e:
    print("dr_props:", _e)
# end dr_props
""")
print("dr_props installed ->", eng)
