# -*- coding: utf-8 -*-
"""36편 새 판 새세트(룩 fk_hall_dark fk_hall_red fk_out_dawn fk_out_far)를 엔진 위에 설치. 여러 번 실행해도 안전.

    python fk2_install_set.py <engine_root>
세트A(fk_installa.py)와 세트C(fk_installc.py)를 먼저 설치해 두어야 함.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
for f in ("fk_kita.py", "fk_kitc.py"):
    if not os.path.exists(os.path.join(R, f)):
        sys.exit("fk2_install_set: %s 가 없습니다. 세트A, 세트C 를 먼저 설치하세요." % f)
shutil.copy(os.path.join(HERE, "fk2_kit.py"), R)


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# fk2 looks begin", "# fk2 looks end", """
try:
    import fk2_kit as _fk2  # noqa: F401  (registers fk_hall_dark / fk_hall_red / fk_out_dawn / fk_out_far)
except Exception as _e:
    print("fk2_kit:", _e)
""")
print("fk2 looks installed ->", sys.argv[1])
