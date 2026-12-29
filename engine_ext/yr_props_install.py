# -*- coding: utf-8 -*-
"""41편 소품(yr_props.py)을 엔진에 설치 (여러 번 실행해도 안전). 세트 설치와 따로 실행해도 된다.

    python yr_props_install.py <engine_root>

- render/ 에 yr_props.py 복사 (game_props, tw_props, dr_props, gp_props 의 도우미를 씀: 26편 묶음까지 깐 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("yr_stand") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("yr_props.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end yr_props", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end yr_props"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# yr_props", """# yr_props (41편, engine_ext/yr_props_install.py)
try:
    import yr_props as _yrp
    BUILDERS.update(_yrp.BUILDERS)
    SIZES.update(_yrp.SIZES)
except ImportError as _e:
    print("yr_props:", _e)
# end yr_props
""")
print("yr_props installed ->", eng)
