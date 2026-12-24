# -*- coding: utf-8 -*-
"""34편 소품(wl_props.py)을 엔진에 설치 (여러 번 실행해도 안전). 세트 설치와 따로 실행해도 된다.

    python wl_props_install.py <engine_root>

- render/ 에 wl_props.py 복사 (29편 yg_props.py 까지 깔린 엔진)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("wl_cat") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("wl_props.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end wl_props", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end wl_props"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# wl_props", """# wl_props (34편, engine_ext/wl_props_install.py)
try:
    import wl_props as _wlp
    BUILDERS.update(_wlp.BUILDERS)
    SIZES.update(_wlp.SIZES)
except ImportError as _e:
    print("wl_props:", _e)
# end wl_props
""")
print("wl_props installed ->", eng)
