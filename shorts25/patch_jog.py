# -*- coding: utf-8 -*-
"""엔진에 "jog" 걸음(짧은 보폭 달리기, 초당 약 12칸)을 더함: 긴 줄에서 달리다 중간에 멈춰 서지 않게. usage: python patch_jog.py <engine_root>"""
import os
import sys

B = os.path.join(sys.argv[1], "bounce")
p = os.path.join(B, "moves", "walk.py")
t = open(p, encoding="utf8").read()
if '# jog (25편)' not in t:
    t += '\n\n# jog (25편)\nP["gaits"]["jog"] = dict(P["gaits"]["run"], amp=22.0, lean=13.0)\n'
    t = t.replace('gait in ("run", "scurry")', 'gait in ("run", "scurry", "jog")')
    open(p, "w", encoding="utf8").write(t)
p = os.path.join(B, "tools", "plan_story.py")
t = open(p, encoding="utf8").read()
if '"jog"' not in t:
    a = 'if verb in ("walk", "run", "scurry", "carry"):'
    assert a in t
    t = t.replace(a, 'if verb in ("walk", "run", "scurry", "carry", "jog"):').replace('d.get("stop", verb != "run")', 'd.get("stop", verb not in ("run", "jog"))')
    open(p, "w", encoding="utf8").write(t)
print("jog installed")
