# -*- coding: utf-8 -*-
"""41편 클로즈업 소품(yr_close.py)을 엔진에 설치 (여러 번 실행해도 안전). 세트 설치와 따로 실행해도 된다.

    python yr_close_install.py <engine_root>

- render/ 에 yr_close.py 복사 (fk_props, game_props 의 도우미를 씀: 36편 묶음까지 깐 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("vt_c_bolt") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("yr_close.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end yr_close", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end yr_close"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# yr_close", """# yr_close (41편, engine_ext/yr_close_install.py)
try:
    import yr_close as _vtc
    BUILDERS.update(_vtc.BUILDERS)
    SIZES.update(_vtc.SIZES)
except ImportError as _e:
    print("yr_close:", _e)
# end yr_close
""")
print("yr_close installed ->", eng)
