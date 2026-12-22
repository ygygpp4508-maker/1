# -*- coding: utf-8 -*-
"""24편 뗏목 소품(mu_raft.py)을 엔진에 설치 (여러 번 실행해도 안전). mu_installa.py 에서 불러도 되고 따로 실행해도 된다.

    python mu_raft_install.py <engine_root>

- render/ 에 mu_raft.py, mu_raft_letters.json 복사 (game_props.py 의 도우미를 씀: 15편 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("mu_raft") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("mu_raft.py", "mu_raft_letters.json"):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end mu_raft", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end mu_raft"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# mu_raft", """# mu_raft (24편, engine_ext/mu_raft_install.py)
try:
    import mu_raft as _mur
    BUILDERS.update(_mur.BUILDERS)
    SIZES.update(_mur.SIZES)
except ImportError as _e:
    print("mu_raft:", _e)
# end mu_raft
""")
print("mu_raft installed ->", eng)
