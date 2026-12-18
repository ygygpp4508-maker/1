# -*- coding: utf-8 -*-
"""8편 "키가 친구 수만큼 자라는 학교" 확장을 엔진에 설치 (sand_install.py 다음에 실행, 여러 번 실행해도 안전).

    python school_install.py <engine_root>

1) 키 늘리기/줄이기: beat "talls": {"kt": 1.9} (처음 키 배율), 동작 {"do": "tall", "to": 1.2, "dur": 0.5}
   -> 발밑 기준으로 몸 전체 배율. 카메라 구도(bounds)와 땅 닿기도 배율을 따름. 자랄 때 살짝 튕김(오버슈트).
2) 머리 위 친구 숫자: beat "friends": {"kt": [30, "f"]}, 동작 {"do": "friends", "to": 29, "state": "x", "dur": 0.6}
   state: g = 초록(진짜 친구), f = 초록인데 가끔 회색으로 지직 깜빡(가짜 친구), x = 회색, r = 빨강
   -> "친구 N명" 글자(Black Han Sans, OFL)가 머리 위에서 카메라를 바라봄. 숫자가 바뀌면 굴러가듯 올라가거나 떨어짐.
3) 세트/소품: school_kit.py, school_props.py, setlib/hb_*.py, 룩 hb_*
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
B = os.path.join(eng, "bounce")
R = os.path.join(B, "render")
for f in ("school_kit.py", "school_props.py"):
    if os.path.exists(os.path.join(HERE, f)):
        shutil.copy(os.path.join(HERE, f), R)
for f in os.listdir(os.path.join(HERE, "setlib")):
    if f.startswith("hb_"):
        shutil.copy(os.path.join(HERE, "setlib", f), os.path.join(R, "setlib"))


def patch(path, marker, old, new):
    t = open(path, encoding="utf8").read()
    if marker in t:
        return
    assert old in t, (path, old[:60])
    t = t.replace(old, new, 1)
    open(path, "w", encoding="utf8").write(t)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        t = t[:t.index(marker)].rstrip() + "\n"
    open(path, "w", encoding="utf8").write(t + "\n\n" + code)


# ------------------------------------------------------------------ core/anim.py
A = os.path.join(B, "core", "anim.py")
patch(A, "hb8_tall_at", '''    def bounds(self, t, hair=0.6):''', '''    def tall_at(self, t):  # hb8_tall_at: body scale (engine_ext 8편)
        keys = getattr(self, "tall_keys", None)
        if not keys:
            return 1.0
        keys = sorted(keys)
        g = keys[0][1]
        for (t0, val, dur) in keys:
            if t >= t0 + dur:
                g = val
            elif t > t0:
                u = (t - t0) / max(1e-6, dur)
                u = 1 - (1 - u) ** 3 + 0.18 * math.sin(u * math.pi) * (1 - u)     # springy overshoot
                g = g + (val - g) * u
                break
            else:
                break
        return g

    def friends_at(self, t):
        keys = getattr(self, "friend_keys", None)
        if not keys:
            return None
        keys = sorted(keys, key=lambda k: k[0])
        v, st = keys[0][2], keys[0][3]
        for (t0, a, b, s, dur) in keys:
            if t >= t0 + dur:
                v, st = b, s
            elif t >= t0:
                u = (t - t0) / max(1e-6, dur)
                u = u * u * (3 - 2 * u)
                v, st = a + (b - a) * u, s
                break
            else:
                break
        return int(round(v)), st

    def bounds(self, t, hair=0.6):''')
patch(A, "hb8_bounds", '''        pts, head = body_points(w["eul"])
        yw = w["yaw"]''', '''        pts, head = body_points(w["eul"])
        _s = self.tall_at(t)  # hb8_bounds
        if _s != 1.0:
            pts = [(a * _s, b * _s, c * _s) for a, b, c in pts]
            head = tuple(v * _s for v in head)
            hair = hair * _s
        yw = w["yaw"]''')
patch(A, "hb8_ground", '''            z = z - g * lowest_point(eul)
        return dict(loc=''', '''            z = z - g * lowest_point(eul) * self.tall_at(t)  # hb8_ground
        return dict(loc=''')
patch(A, "hb8_bake", '''                if getattr(a, "nose_keys", None):                     # nose length''',
      '''                if getattr(a, "tall_keys", None):  # hb8_bake
                    fr["actors"][a.name]["tall"] = round(a.tall_at(t), 4)
                if getattr(a, "friend_keys", None):
                    fv = a.friends_at(t)
                    fr["actors"][a.name]["fr"] = [fv[0], fv[1]]
                    fr["actors"][a.name]["top"] = round(a.bounds(t)["top"], 3)
                if getattr(a, "nose_keys", None):                     # nose length''')

# ------------------------------------------------------------------ tools/plan_story.py
PS = os.path.join(B, "tools", "plan_story.py")
patch(PS, "hb8_init", '''    for name, L in (b.get("noses") or {}).items():''', '''    for name, L in (b.get("talls") or {}).items():      # hb8_init: "talls": {"kt": 1.9}
        if name in actors:
            actors[name].tall_keys = [(0.0, float(L), 0.0)]
    for name, F in (b.get("friends") or {}).items():    # "friends": {"kt": [30, "f"]}
        if name in actors:
            actors[name].friend_keys = [(0.0, float(F[0]), float(F[0]), F[1] if len(F) > 1 else "g", 0.0)]
    for name, L in (b.get("noses") or {}).items():''')
patch(PS, "hb8_verbs", '''        if verb == "nose":                               # engine_ext: grow / shrink the nose''',
      '''        if verb == "tall":                               # hb8_verbs: grow / shrink the whole body
            if not getattr(a, "tall_keys", None):
                a.tall_keys = [(0.0, 1.0, 0.0)]
            cur = sorted(a.tall_keys)[-1][1]
            to = d.get("to", cur + d.get("by", 0.1))
            a.tall_keys.append((t, float(to), d.get("dur", 0.5)))
            if d.get("sfx", "boing"):
                S.effect(t, "sfx", name=d.get("sfx", "boing"), gain=d.get("gain", 0.55))
            continue
        if verb == "friends":
            if not getattr(a, "friend_keys", None):
                a.friend_keys = [(0.0, 0.0, 0.0, "g", 0.0)]
            last = sorted(a.friend_keys, key=lambda k: k[0])[-1]
            cur = last[2]
            to = d.get("to", cur + d.get("by", 1))
            a.friend_keys.append((t, float(cur), float(to), d.get("state", last[3]), d.get("dur", 0.35)))
            continue
        if verb == "nose":                               # engine_ext: grow / shrink the nose''')

# ------------------------------------------------------------------ render/blender_render.py
BR = os.path.join(R, "blender_render.py")
patch(BR, "hb8_scale", '''        r.keyframe_insert("rotation_euler", frame=f)
        r.hide_render = not st.get("vis", True)''', '''        r.keyframe_insert("rotation_euler", frame=f)
        if "tall" in st:  # hb8_scale
            r.scale = (st["tall"],) * 3
            r.keyframe_insert("scale", frame=f)
        r.hide_render = not st.get("vis", True)''')
patch(BR, "hb8_counter", '''bsets.build_effects(data)
bsets.precompute_shot_hides(frames, data["fps"])''', '''# hb8_counter: 머리 위 "친구 N명" (engine_ext 8편)
import school_counter as _hbc
_hbc.build(frames, rigs)
bsets.build_effects(data)
bsets.precompute_shot_hides(frames, data["fps"])''')
patch(BR, "hb8_apply", '''    bsets.update_effects(scn.frame_current, data, fr)''', '''    _hbc.update(fr, (scn.frame_current - 1) / data["fps"])  # hb8_apply
    bsets.update_effects(scn.frame_current, data, fr)''')
shutil.copy(os.path.join(HERE, "school_counter.py"), R)

# ------------------------------------------------------------------ props + looks
KP = os.path.join(R, "kingdom_props.py")
append_once(KP, "# school_props", """# school_props (8편)
try:
    import school_props as _hp
    BUILDERS.update(_hp.BUILDERS)
    SIZES.update(_hp.SIZES)
except ImportError as _e:
    print("school_props:", _e)
""")
append_once(os.path.join(R, "sets.py"), "# hb looks", open(os.path.join(HERE, "school_looks.py"), encoding="utf8").read())
print("school installed ->", eng)

# ------------------------------------------------------------------ 자리 (sit "on")
PI = os.path.join(B, "core", "propinfo.py")
append_once(PI, "# hb seats", """# hb seats (8편)
SEATS["hb_cafe"] = {"c1": (11.0, 5.2, 0.0, 1.55), "c2": (14.6, 5.2, 0.0, 1.55), "c3": (11.0, 9.2, 180.0, 1.55),
                    "c4": (14.6, 9.2, 180.0, 1.55), "c5": (5.7, 1.0, 0.0, 1.55), "c6": (7.5, 1.0, 0.0, 1.55)}
SEATS["hb_library"] = {"l1": (-5.0, -3.3, 0.0, 1.6), "l2": (-7.2, -3.3, 0.0, 1.6), "l3": (-2.8, -3.3, 0.0, 1.6)}
SEATS["hb_hall"] = {"locker": (-14.0, -4.4, 0.0, 6.5)}
SEATS["hb_field"] = {"sand": (21.0, 0.0, 0.0, 0.1)}
""")
