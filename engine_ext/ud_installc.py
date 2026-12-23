# -*- coding: utf-8 -*-
"""30편 세트C(ud_barn)를 29편 엔진 위에 설치 (gp_kitb, gp_kitc, mu_kita, pk_kita, yg_kitb 필요). 여러 번 실행해도 안전.

    python ud_installc.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
for need in ("gp_kitb", "gp_kitc", "mu_kita", "pk_kita", "yg_kitb"):
    assert os.path.exists(os.path.join(R, need + ".py")), need + ".py 가 없음: 29편 엔진부터 설치하세요"
shutil.copy(os.path.join(HERE, "ud_kitc.py"), R)
for e in (".py", ".json"):
    shutil.copy(os.path.join(HERE, "setlib", "ud_barn" + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# ud looks C begin", "# ud looks C end", """
try:
    import ud_kitc as _udc  # noqa: F401  (registers ud_barn looks)
except Exception as _e:
    print("ud_kitc:", _e)
""")
print("ud set C installed ->", sys.argv[1])
