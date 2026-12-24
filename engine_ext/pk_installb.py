# -*- coding: utf-8 -*-
"""28편 세트B(pk_bridge, pk_vaultf, pk_vaultg)와 소품 pk_bridge_fall 을 26편 엔진 위에 설치 (gp_kitb, mu_kitb, mu_kitc, dr_kitb 필요). 여러 번 실행해도 안전.

    python pk_installb.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
for f in ("pk_kitb.py", "pk_bridge_prop.py"):
    shutil.copy(os.path.join(HERE, f), R)
for n in ("pk_bridge", "pk_vaultf", "pk_vaultg"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", n + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# pk setB looks begin", "# pk setB looks end", """
try:
    import pk_kitb as _pkb  # noqa: F401  (28편, engine_ext/pk_installb.py: registers pk_bridge / pk_vault looks)
except Exception as _e:
    print("pk_kitb:", _e)
""")
block(os.path.join(R, "kingdom_props.py"), "# pk bridge prop begin", "# pk bridge prop end", """
try:
    import pk_bridge_prop as _pkbp
    BUILDERS.update(_pkbp.BUILDERS)
    SIZES.update(_pkbp.SIZES)
except ImportError as _e:
    print("pk_bridge_prop:", _e)
""")
print("pk setB installed ->", sys.argv[1])
