# -*- coding: utf-8 -*-
"""28편 소품(pk_props.py)을 엔진에 설치 (여러 번 실행해도 안전). 세트 설치와 따로 실행해도 된다.

    python pk_props_install.py <engine_root>

- render/ 에 pk_props.py 와 쪽지 그림 pk_tex/ 복사 (gp_props.py, mu_raft.py 의 도우미를 씀: 26편 묶음까지 깐 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("pk_chest") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("pk_props.py",):
    shutil.copy(os.path.join(HERE, _f), R)
shutil.copytree(os.path.join(HERE, "pk_tex"), os.path.join(R, "pk_tex"), dirs_exist_ok=True)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end pk_props", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end pk_props"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# pk_props", """# pk_props (28편, engine_ext/pk_props_install.py)
try:
    import pk_props as _pkp
    BUILDERS.update(_pkp.BUILDERS)
    SIZES.update(_pkp.SIZES)
except ImportError as _e:
    print("pk_props:", _e)
# end pk_props
""")
print("pk_props installed ->", eng)
