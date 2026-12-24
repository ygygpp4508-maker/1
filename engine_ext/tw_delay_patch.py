"""19편: 키프레임 소품을 장면 중간(show 시점)에 맞춰 움직이게 하는 "delay" (초 또는 "wN") 지원.
usage: python tw_delay_patch.py <engine_root>"""
import sys, os
E = os.path.join(sys.argv[1], "bounce")
p = os.path.join(E, "tools", "plan_story.py"); s = open(p).read()
if '"delay"' not in s:
    s = s.replace('''            S.props.append(lp)
            continue''', '''            if pr.get("delay") is not None:          # 19편: keyframed prop starts at this time
                lp["delay"] = at(pr["delay"])
            S.props.append(lp)
            continue''', 1)
    open(p, "w").write(s)
p = os.path.join(E, "render", "sets.py"); s = open(p).read()
if 'p.get("delay")' not in s:
    s = s.replace('''            r = proplib.build(p["prop"])
''', '''            r = proplib.build(p["prop"])
            if p.get("delay"):                        # 19편: shift the prop's own keyframes (tw_props.shift_keys)
                import tw_props
                tw_props.shift_keys(r, int(round(p["delay"] * fps)))
''', 1)
    open(p, "w").write(s)
print("delay patch ok")

# 룩 이름 + 키 (예: "tw_plaza+gate_open") 지원
p = os.path.join(E, "render", "sets.py"); s = open(p).read()
if "# 19편: look+key" not in s:
    s = s.replace('''    if isinstance(override, str):
        base, override = override, None
''', '''    if isinstance(override, str):
        base, override = override, None
        if "+" in base:                               # 19편: look+key (예: tw_plaza+gate_open)
            base, *keys = base.split("+")
            override = {k: True for k in keys}
''', 1)
    open(p, "w").write(s)
print("look+key patch ok")
