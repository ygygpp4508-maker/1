# -*- coding: utf-8 -*-
"""27편 세트C(ac_adult + 소품 ac_mirror·ac_dandelion·ac_seed)를 26편 엔진 위에 설치 (gp_kitc 필요). 여러 번 실행해도 안전.

    python ac_installc.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
for f in ("ac_kitc.py", "ac_dandelion.py"):
    shutil.copy(os.path.join(HERE, f), R)
for e in (".py", ".json"):
    shutil.copy(os.path.join(HERE, "setlib", "ac_adult" + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# ac looks C begin", "# ac looks C end", """
try:
    import ac_kitc as _acc  # noqa: F401  (registers ac_adult looks)
except Exception as _e:
    print("ac_kitc:", _e)
""")
block(os.path.join(R, "kingdom_props.py"), "# ac_dandelion begin", "# ac_dandelion end", """
try:
    import ac_dandelion as _acd
    BUILDERS.update(_acd.BUILDERS)
    SIZES.update(_acd.SIZES)
except ImportError as _e:
    print("ac_dandelion:", _e)
""")
print("ac set C installed ->", sys.argv[1])
