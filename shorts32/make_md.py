# -*- coding: utf-8 -*-
"""story.py -> 사람이 보는 대본.md. usage: python make_md.py"""
import os
from story import LINES
HERE = os.path.dirname(os.path.abspath(__file__))
D = "/mnt/project-files/32편_레벨이_거꾸로_내려가는_용사/대본.md"
NAME = {"narr": "가온(내레이션)", "hero": "가온", "elder": "촌장", "bami": "밤이", "gran": "나무꾼 할머니", "maou": "마왕"}
rows = ["| %d | %s | %s |" % (i, NAME[l["spk"]], l["cap"]) for i, l in enumerate(LINES, 1)]
open(D, "w", encoding="utf8").write(open(HERE + "/대본_머리말.md", encoding="utf8").read() + "\n## 대본\n| 번호 | 화자 | 대사(자막) |\n|---|---|---|\n" + "\n".join(rows) + "\n")
print(len(rows))
