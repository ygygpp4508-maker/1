# -*- coding: utf-8 -*-
"""43편 소품(lg_props.py)을 엔진에 설치 (여러 번 실행해도 안전). 세트 설치와 따로 실행해도 된다.

    python lg_props_install.py <engine_root>

- render/ 에 lg_props.py 복사 (fk_props, game_props, tw_props, vt_props 의 도우미를 씀: 36편과 40편 묶음까지 깐 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("lg_lv1") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("lg_props.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end lg_props", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end lg_props"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# lg_props", """# lg_props (43편, engine_ext/lg_props_install.py)
try:
    import lg_props as _lgp
    BUILDERS.update(_lgp.BUILDERS)
    SIZES.update(_lgp.SIZES)
except ImportError as _e:
    print("lg_props:", _e)
# end lg_props
""")
print("lg_props installed ->", eng)
