# -*- coding: utf-8 -*-
"""32편 괴물 소품(lv_mon_a.py)을 엔진에 설치 (여러 번 실행해도 안전).

    python lv_mon_a_install.py <engine_root>

- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("lv_golem") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("lv_mon_a.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end lv_mon_a", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end lv_mon_a"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# lv_mon_a", """# lv_mon_a (32편, engine_ext/lv_mon_a_install.py)
try:
    import lv_mon_a as _lvma
    BUILDERS.update(_lvma.BUILDERS)
    SIZES.update(_lvma.SIZES)
except ImportError as _e:
    print("lv_mon_a:", _e)
# end lv_mon_a
""")
print("lv_mon_a installed ->", eng)
