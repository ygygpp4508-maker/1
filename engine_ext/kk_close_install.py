# -*- coding: utf-8 -*-
"""38편 클로즈업 소품(kk_close.py)을 엔진에 설치 (여러 번 실행해도 안전). 세트 설치와 따로 실행해도 된다.

    python kk_close_install.py <engine_root>

- render/ 에 kk_close.py 복사 (fk_props, game_props 의 도우미를 씀: 36편 묶음까지 깐 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("kk_c_coins") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("kk_close.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end kk_close", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end kk_close"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# kk_close", """# kk_close (38편, engine_ext/kk_close_install.py)
try:
    import kk_close as _kkc
    BUILDERS.update(_kkc.BUILDERS)
    SIZES.update(_kkc.SIZES)
except ImportError as _e:
    print("kk_close:", _e)
# end kk_close
""")
print("kk_close installed ->", eng)
