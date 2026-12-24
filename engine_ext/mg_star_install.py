# -*- coding: utf-8 -*-
"""32편 별 소품(mg_star.py)을 엔진에 설치 (여러 번 실행해도 안전).

    python mg_star_install.py <engine_root>

- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("mg_star_hang") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("mg_star.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end mg_star", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end mg_star"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# mg_star", """# mg_star (32편, engine_ext/mg_star_install.py)
try:
    import mg_star as _mgst
    BUILDERS.update(_mgst.BUILDERS)
    SIZES.update(_mgst.SIZES)
except ImportError as _e:
    print("mg_star:", _e)
# end mg_star
""")
print("mg_star installed ->", eng)
