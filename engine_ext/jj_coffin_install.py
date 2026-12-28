# -*- coding: utf-8 -*-
"""38편 관 소품(jj_coffin.py)을 엔진에 설치 (여러 번 실행해도 안전). 세트 설치와 따로 실행해도 된다.

    python jj_coffin_install.py <engine_root>

- render/ 에 jj_coffin.py 복사 (game_props, tw_props, dr_props, gp_props 의 도우미를 씀: 26편 묶음까지 깐 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("jj_cof") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("jj_coffin.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end jj_coffin", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end jj_coffin"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# jj_coffin", """# jj_coffin (38편, engine_ext/jj_coffin_install.py)
try:
    import jj_coffin as _jjcof
    BUILDERS.update(_jjcof.BUILDERS)
    SIZES.update(_jjcof.SIZES)
except ImportError as _e:
    print("jj_coffin:", _e)
# end jj_coffin
""")
print("jj_coffin installed ->", eng)
