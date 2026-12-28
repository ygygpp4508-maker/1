# -*- coding: utf-8 -*-
"""40편 소품(vt_props.py)을 엔진에 설치 (여러 번 실행해도 안전). 세트 설치와 따로 실행해도 된다.

    python vt_props_install.py <engine_root>

- render/ 에 vt_props.py 복사 (game_props, tw_props, dr_props, gp_props 의 도우미를 씀: 26편 묶음까지 깐 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("vt_sack") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("vt_props.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end vt_props", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end vt_props"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# vt_props", """# vt_props (40편, engine_ext/vt_props_install.py)
try:
    import vt_props as _vtp
    BUILDERS.update(_vtp.BUILDERS)
    SIZES.update(_vtp.SIZES)
except ImportError as _e:
    print("vt_props:", _e)
# end vt_props
""")
print("vt_props installed ->", eng)
