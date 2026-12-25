# -*- coding: utf-8 -*-
"""36편 소품(fk2_props.py)을 엔진에 설치 (여러 번 실행해도 안전). 세트 설치와 따로 실행해도 된다.

    python fk2_props_install.py <engine_root>

- render/ 에 fk2_props.py 복사 (game_props, tw_props, dr_props, gp_props 의 도우미를 씀: 26편 묶음까지 깐 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("fk_radio_on") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("fk2_props.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end fk2_props", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end fk2_props"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# fk2_props", """# fk2_props (36편, engine_ext/fk2_props_install.py)
try:
    import fk2_props as _fk2p
    BUILDERS.update(_fk2p.BUILDERS)
    SIZES.update(_fk2p.SIZES)
except ImportError as _e:
    print("fk2_props:", _e)
# end fk2_props
""")
print("fk2_props installed ->", eng)
