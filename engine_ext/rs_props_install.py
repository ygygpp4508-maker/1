# -*- coding: utf-8 -*-
"""35편 소품(rs_props.py)을 엔진에 설치 (여러 번 실행해도 안전). 세트 설치와 따로 실행해도 된다.

    python rs_props_install.py <engine_root>

- render/ 에 rs_props.py 복사 (29편 yg_props.py 까지 깔린 엔진)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("rs_cat") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("rs_props.py", "rs_props_heads.npz"):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end rs_props", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end rs_props"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# rs_props", """# rs_props (35편, engine_ext/rs_props_install.py)
try:
    import rs_props as _rsp
    BUILDERS.update(_rsp.BUILDERS)
    SIZES.update(_rsp.SIZES)
except ImportError as _e:
    print("rs_props:", _e)
# end rs_props
""")
print("rs_props installed ->", eng)
