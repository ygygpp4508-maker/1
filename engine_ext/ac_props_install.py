# -*- coding: utf-8 -*-
"""27편 소품(ac_props.py)을 엔진에 설치 (여러 번 실행해도 안전). gp_installa.py 에서 불러도 되고 따로 실행해도 된다.

    python ac_props_install.py <engine_root>

- render/ 에 ac_props.py 복사 (game_props.py 의 도우미를 씀: 15편 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("gp_box") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("ac_props.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end ac_props", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end ac_props"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# ac_props", """# ac_props (27편, engine_ext/ac_props_install.py)
try:
    import ac_props as _acp
    BUILDERS.update(_acp.BUILDERS)
    SIZES.update(_acp.SIZES)
except ImportError as _e:
    print("ac_props:", _e)
# end ac_props
""")
print("ac_props installed ->", eng)
