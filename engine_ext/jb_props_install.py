# -*- coding: utf-8 -*-
"""21편 소품(jb_props.py)을 엔진에 설치 (여러 번 실행해도 안전). hp_props 가 먼저 설치되어 있어야 함.

    python jb_props_install.py <engine_root>

- render/ 에 jb_props.py 복사 (game_props.py 의 도우미를 씀: 20편 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("card_king") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
shutil.copy(os.path.join(HERE, "jb_props.py"), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end jb_props", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end jb_props"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# jb_props", """# jb_props (21편, engine_ext/jb_props_install.py)
try:
    import jb_props as _jbp
    BUILDERS.update(_jbp.BUILDERS)
    SIZES.update(_jbp.SIZES)
except ImportError as _e:
    print("jb_props:", _e)
# end jb_props
""")
print("jb_props installed ->", eng)
