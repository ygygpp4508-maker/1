# -*- coding: utf-8 -*-
"""31편 세트 소품(kw_props2.py)을 엔진에 설치 (여러 번 실행해도 안전). 세트 설치와 따로 실행해도 된다.

    python kw_props2_install.py <engine_root>

- render/ 에 kw_props2.py 복사 (game_props, tw_props, yg_props 의 도우미를 씀: 29편 묶음까지 깐 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("kw_coffin") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("kw_props2.py",):
    shutil.copy(os.path.join(HERE, _f), R)
if not os.path.exists(os.path.join(R, "kw_lamp_part.py")):                      # 기준 등불: 세트A 설치가 넣은 것이 있으면 그대로 씀
    shutil.copy(os.path.join(HERE, "kw_lamp_part.py"), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end kw_props2", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end kw_props2"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# kw_props2", """# kw_props2 (31편, engine_ext/kw_props2_install.py)
try:
    import kw_props2 as _kwp2
    BUILDERS.update(_kwp2.BUILDERS)
    SIZES.update(_kwp2.SIZES)
except ImportError as _e:
    print("kw_props2:", _e)
# end kw_props2
""")
print("kw_props2 installed ->", eng)
