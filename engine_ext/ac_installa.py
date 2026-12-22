# -*- coding: utf-8 -*-
"""27편 세트A(ac_hill·ac_street + 소품 ac_pollen)를 26편까지의 엔진 위에 설치 (mu_kita, mu_kitc, dr_kitb 필요). 여러 번 실행해도 안전.

    python ac_installa.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
for f in ("ac_kita.py", "ac_pollen.py"):
    shutil.copy(os.path.join(HERE, f), R)
for s in ("ac_hill", "ac_street"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# ac looks A begin", "# ac looks A end", """
try:
    import ac_kita as _aca  # noqa: F401  (registers ac_hill / ac_street looks)
except Exception as _e:
    print("ac_kita:", _e)
""")
block(os.path.join(R, "kingdom_props.py"), "# ac_pollen begin", "# ac_pollen end", """
try:
    import ac_pollen as _acp
    BUILDERS.update(_acp.BUILDERS)
    SIZES.update(_acp.SIZES)
except ImportError as _e:
    print("ac_pollen:", _e)
""")
print("ac sets A installed ->", sys.argv[1])
