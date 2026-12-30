# -*- coding: utf-8 -*-
"""43편 클로즈업 소품(lg_close.py)을 엔진에 설치 (여러 번 실행해도 안전). 세트 설치와 따로 실행해도 된다.

    python lg_close_install.py <engine_root>

- render/ 에 lg_close.py 복사 (fk_props, game_props 의 도우미를 씀: 36편 묶음까지 깐 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("vt_c_bolt") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("lg_close.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end lg_close", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end lg_close"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# lg_close", """# lg_close (43편, engine_ext/lg_close_install.py)
try:
    import lg_close as _lgc
    BUILDERS.update(_lgc.BUILDERS)
    SIZES.update(_lgc.SIZES)
except ImportError as _e:
    print("lg_close:", _e)
# end lg_close
""")
print("lg_close installed ->", eng)
