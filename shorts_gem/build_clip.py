# -*- coding: utf-8 -*-
"""Build a town-story-engine clip for "울면 눈물이 보석이 되는 세상".

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{story.py, plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- Narration: per-line Supertonic 3 wavs (tts.py) joined with pauses sized by the accent tags in story.py.
- Captions: engine word captions off (empty captions.json); subs.json holds the Korean subtitles for overlay.py.
- Staging: one beat per line. engine_ext adds "tear" (tears turn into gems and fall), "gems" (a pile on the floor),
  Korean price signs over heads ("signs" with "panel" colour).
"""
import json
import os
import sys

import numpy as np
import soundfile as sf

from story import LINES, TITLE
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musiclib"))
import musiclib as ML  # noqa: E402

SR = 48000
PAUSE = {"pause": 0.9, "whispers": 0.45, "slowly": 0.4, "crying": 0.4, "shocked": 0.45, "sighs": 0.35,
         "emotional": 0.3, "softly": 0.2, "tense": 0.3, "amazed": 0.35, "quietly": 0.25, "surprised": 0.2}
GAIN = {"whispers": -3.0, "softly": -1.5, "shouting": 2.0, "quietly": -1.5, "mocking": 1.0}

CAST = {"me": "k_me", "mom": "k_mom", "aunt": "k_mom1", "man": "k_man", "doctor": "k_teacher",
        "minho": "k_minho", "jiwoo": "k_jiwoo", "seojun": "k_seojun", "hana": "k_hana", "grandma": "k_grandma"}
KIDS = ["minho", "jiwoo", "seojun", "hana"]
BLUE = "#3f8cff"
BLUE_P = "#1d4ed8"      # price sign panel (blue, like a stat badge)

STUB = '''import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import plan_story
FPS, SEGMENTS, frames_of, build = plan_story.load(os.path.dirname(os.path.abspath(__file__)))
'''


def sh(at, on, size="medium", height="chest", az=0, **kw):
    d = dict(at=at, on=on, size=size, height=height, az=az)
    d.update(kw)
    return d


def B(set_, place, do=(), shots=(), sfx=(), life=(0, 0), look=None, **kw):
    b = dict(set=set_, place=place, do=list(do), shots=list(shots), sfx=[list(s) for s in sfx], life=list(life))
    if look:
        b["look"] = look
    b.update(kw)
    return b


def face(who, f, at="w0"):
    return dict(who=who, do="face", face=f, at=at)


def pose(who, p, at="w0", f=None, **kw):
    d = dict(who=who, do="pose", pose=p, at=at)
    if f:
        d["face"] = f
    d.update(kw)
    return d


def tear(who, at="w0", n=1, every=0.45, size=0.3, **kw):
    d = dict(who=who, do="tear", at=at, n=n, every=every, size=size, eye=4.55)
    d.update(kw)
    return d


def sign(text, over, show="w0", hide=None, panel=BLUE_P, color="#ffffff", size=0.42, **kw):
    d = dict(text=text, over=over, show=show, panel=panel, color=color, size=size, sfx="ui_pop")
    if hide:
        d["hide"] = hide
    d.update(kw)
    return d


def kids_mock(x0=-6.0, y0=0.5):
    return {"minho": [x0, y0, 40], "jiwoo": [x0 - 2.6, y0 - 1.4, 50], "seojun": [x0 - 1.2, y0 - 3.0, 35],
            "hana": [x0 - 4.0, y0 + 0.6, 55]}


def laugh_all(at="w0"):
    return [face(k, "grin" if i % 2 else "smug", at) for i, k in enumerate(KIDS)] + [pose("hana", "hips", at)]


SIT_ME = dict(who="me", do="sit", on="chair2", at=0)
SIT_MOM = dict(who="mom", do="sit", on="chair4", at=0)
DIN = {"me": [-4, -10.0, 0], "mom": [4, -10.0, 0]}
NIGHT = dict(exposure=-1.0, ambient=dict(color="#5d6fc4", strength=0.55), lights=0.35, sat=0.95)
MOM_FLOOR = [-1.0, 0.5, 20]            # bedroom carpet: where mom cries at night (the "bathroom" scenes)
RGEM = dict(pos=[-1.7, 2.3], n=1, r=0.01, size=0.6, rainbow=True)
PILE = dict(pos=[-0.6, 1.6], n=26, r=1.3, size=0.26, color=BLUE, heap=0.35)

BEATS = [
    # 0 이 세상에선, 울면 눈물이 보석이 됩니다.
    B("park", {"man": [0, 0.5, 10], "grandma": [-4.5, -1.5, 40]},
      do=[face("man", "cry", "w1"), tear("man", "w2+0.1", n=2, every=0.5, size=0.3),
          face("grandma", "shock", "w4")],
      shots=[sh(0, "man", "medium", "chest", 15, move="push", amount=0.12), sh("w4-0.2", "man", "close", "chest", 25)],
      sfx=[["whoosh", 0.0, 0.4]], life=(3, 1)),
    # 1 슬플수록, 더 크고 비싼 보석이 나옵니다.
    B("park", {"man": [0, 0.5, 10]},
      do=[face("man", "sob", "w0"), dict(who="man", do="look", nod=12, at="w0"),
          tear("man", "w1", n=4, every=0.55, size=0.3, grow=1.35)],
      shots=[sh(0, "man", "close", "chest", -20, move="push", amount=0.1)],
      gems=[dict(pos=[0.0, 1.4], n=5, r=0.7, size=0.3, color=BLUE)], life=(2, 0)),
    # 2 그래서 옆집 아줌마는, 매일 슬픈 드라마를 보며 부자가 됐습니다.
    B("bedroom", {"aunt": [-1.0, 0.5, 0]},
      do=[face("aunt", "sob", "w3"), tear("aunt", "w3", n=9, every=0.3, size=0.28),
          face("aunt", "joy", "w7"), pose("aunt", "both_arms_up", "w7", keep=True)],
      shots=[sh(0, "aunt", "medium", "chest", 20), sh("w6", "aunt", "wide", "high", -15)],
      gems=[dict(pos=[-1.0, 2.0], n=40, r=2.2, size=0.3, color=BLUE, heap=0.6),
            dict(pos=[3.0, -2.0], n=24, r=1.4, size=0.3, color="#22c55e", heap=0.5),
            dict(pos=[-4.5, 1.5], n=18, r=1.2, size=0.3, color="#e11d48", heap=0.4)],
      sfx=[["whoosh", 0.0, 0.4], ["s_gem_big", "w7", 0.5]]),
    # 3 그런데 우리 엄마는, 한 번도 울어 본 적이 없었습니다.
    B("driveway", {"mom": [0.5, 1.0, 10], "me": [-3.5, 2.0, 30]},
      do=[face("mom", "happy"), dict(who="mom", do="wave", at="w1"), face("me", "neutral")],
      shots=[sh(0, "mom", "close", "chest", 15, move="push", amount=0.1)], sfx=[["whoosh", 0.0, 0.4]]),
    # 4 그래서 우리 집은, 동네에서 제일 가난했습니다.
    B("driveway", {"mom": [0.5, 1.0, 10], "me": [-2.5, 1.5, 20]},
      do=[face("mom", "happy"), face("me", "sad", "w2"), dict(who="me", do="look", turn=-20, at="w3")],
      shots=[sh(0, ["mom", "me"], "medium", "chest", 10, move="pull")], look="dusk"),
    # 5 야, 너희 엄마는 울지도 않냐? 그러니까 거지지!
    B("school_front", dict(kids_mock(-4, 0.5), me=[3, 0.5, -40]),
      do=[pose("minho", "point", "w0", "grin"), face("jiwoo", "grin", "w1"), pose("seojun", "hips", "w3", "smug"),
          face("me", "teary", "w4")],
      shots=[sh(0, "minho", "close", "chest", 35), sh("w4", ["me"], "close", "chest", -25)],
      sfx=[["whoosh", 0.0, 0.4], ["ui_pop", "w0", 0.4]], life=(2, 0)),
    # 6 저는 아무 말도 못 했습니다. 그냥, 엄마가 미웠습니다.
    B("school_front", dict(kids_mock(-5, 0.5), me=[3, 0.5, -10]),
      do=[face("me", "sad", "w0"), face("me", "angry", "w5")] + laugh_all("w0"),
      shots=[sh(0, "me", "medium", "high", 0), sh("w4", "me", "close", "chest", 15, move="push", amount=0.1)]),
    # 7 그날 저녁, 저는 엄마한테 소리쳤습니다.
    B("dining_room", DIN, do=[SIT_ME, SIT_MOM, face("mom", "happy"), face("me", "angry", "w2")],
      shots=[sh(0, ["me", "mom"], "wide", "chest", 0)], sfx=[["whoosh", 0.0, 0.4], ["plate", "w1", 0.4]]),
    # 8 엄마는 왜 안 울어? 한 번만 울면 부자 되잖아!
    B("dining_room", DIN, do=[SIT_ME, SIT_MOM, face("me", "furious", "w0"), pose("me", "point", "w4"),
                              face("mom", "shock", "w2")],
      shots=[sh(0, "me", "close", "chest", 30), sh("w4", "me", "medium", "chest", 15)]),
    # 9 엄마는 잠깐 멈칫하더니, 웃으면서 말했습니다.
    B("dining_room", DIN, do=[SIT_ME, SIT_MOM, face("mom", "worried", "w0"), face("mom", "happy", "w2")],
      shots=[sh(0, "mom", "close", "chest", -30, move="hold")]),
    # 10 엄마는 슬픈 일이 하나도 없어서 그래.
    B("dining_room", DIN, do=[SIT_ME, SIT_MOM, face("mom", "happy", "w0"), dict(who="mom", do="nod", at="w3")],
      shots=[sh(0, "mom", "close", "chest", -20, move="push", amount=0.08)]),
    # 11 저는 그 말이, 너무 차갑게 들렸습니다.
    B("dining_room", DIN, do=[SIT_ME, SIT_MOM, face("me", "sad", "w0"), dict(who="me", do="look", turn=-30, at="w2")],
      shots=[sh(0, "me", "close", "chest", 25), sh("w3", ["me", "mom"], "wide", "high", 0)]),
    # 12 이상한 건, 엄마 눈이 매일 아침 빨갛다는 거였습니다.
    B("dining_room", DIN, do=[SIT_ME, SIT_MOM, face("mom", "teary", "w0"), face("me", "worried", "w1")],
      shots=[sh(0, ["me", "mom"], "wide", "chest", 0), sh("w2", "mom", "xclose", "chest", -10, move="push", amount=0.1)],
      sfx=[["whoosh", 0.0, 0.4], ["s_bell", "w3", 0.3]]),
    # 13 아, 양파 썰다가 그랬어.
    B("dining_room", DIN, do=[SIT_ME, SIT_MOM, face("mom", "happy", "w0"), pose("mom", "shrug", "w1")],
      shots=[sh(0, "mom", "close", "chest", -25)]),
    # 14 그리고 저는 매일 아침, 엄마가 주는 비타민을 먹었습니다.
    B("dining_room", DIN, do=[SIT_ME, SIT_MOM, dict(who="me", do="eat", item="cookie", at="w5", until="w6+0.8"),
                              face("me", "neutral"), face("mom", "happy")],
      shots=[sh(0, "me", "medium", "chest", 20)]),
    # 15 어느 날 밤, 화장실에서 이상한 소리가 들렸습니다.
    B("bedroom", {"me": [-8.0, -3.0, 0]},
      do=[dict(who="me", do="sleep", on="bed", at=0), face("me", "shock", "w3")],
      shots=[sh(0, "me", "medium", "high", 30, move="push", amount=0.1)], look=NIGHT,
      sfx=[["whoosh", 0.0, 0.4], ["s_tick", "w2", 0.3]]),
    # 16 문틈으로 보니, 엄마가 입을 틀어막고 울고 있었습니다.
    B("bedroom", {"mom": MOM_FLOOR}, look=NIGHT,
      do=[face("mom", "sob", "w0"), dict(who="mom", do="look", nod=14, at="w0"), tear("mom", "w3", n=5, every=0.5, size=0.28)],
      shots=[sh(0, "mom", "medium", "chest", 60, move="push", amount=0.15)], gems=[PILE]),
    # 17 엄마의 눈물이, 바닥에 보석으로 쌓이고 있었습니다.
    B("bedroom", {"mom": MOM_FLOOR}, look=NIGHT,
      do=[face("mom", "sob", "w0"), dict(who="mom", do="look", nod=14, at="w0"), tear("mom", "w0", n=6, every=0.45, size=0.28)],
      shots=[sh(0, "mom", "medium", "ground", 30, move="push", amount=0.1)], gems=[PILE]),
    # 18 다음 날, 저는 엄마 서랍에서 영수증 뭉치를 발견했습니다.
    B("bedroom", {"me": [7.2, 2.0, -70]},
      do=[dict(who="me", do="hold", item="homework", at="w4"), face("me", "shock", "w5")],
      shots=[sh(0, "me", "medium", "chest", -40), sh("w5", "me", "close", "chest", -20)],
      sfx=[["whoosh", 0.0, 0.4], ["wood_knock", "w3", 0.5]]),
    # 19 거기엔, 이렇게 적혀 있었습니다.
    B("bedroom", {"me": [7.2, 2.0, -40]},
      do=[dict(who="me", do="hold", item="homework", at=0), face("me", "worried")],
      shots=[sh(0, "me", "close", "high", -10)], sfx=[["cloth", "w1", 0.5]]),
    # 20 아이 심장약 한 달 치. 보석 서른 개가 필요함.  (receipt card in overlay)
    B("bedroom", {"me": [7.2, 2.0, -40]},
      do=[dict(who="me", do="hold", item="homework", at=0), face("me", "shock", "w4")],
      shots=[sh(0, "me", "xclose", "chest", -15, move="push", amount=0.08)], sfx=[["s_shutter", 0.0, 0.4]]),
    # 21 제가 매일 먹던 건, 비타민이 아니었습니다.
    B("bedroom", {"me": [7.2, 2.0, -40]},
      do=[dict(who="me", do="hold", item="homework", at=0), dict(who="me", do="shock", at="w3"),
          face("me", "terror", "w3")],
      shots=[sh(0, "me", "close", "chest", 15)], sfx=[["s_riser", "w3-1.84", 0.35]]),
    # 22 엄마는 매일 밤 몰래 울어서, 제 약값을 내고 있었습니다.
    B("doctor_office", {"mom": [-2.5, 1.0, 60], "doctor": [2.5, 1.0, -60]},
      do=[dict(who="mom", do="give", to="doctor", item="cookie", at="w5"), face("mom", "happy"),
          face("doctor", "neutral")],
      shots=[sh(0, "mom", "medium", "chest", 0), sh("w5", ["mom", "doctor"], "wide", "high", 0)],
      gems=[dict(pos=[0.0, 1.6], n=14, r=0.8, size=0.28, color=BLUE, heap=0.3)],
      sfx=[["whoosh", 0.0, 0.4], ["s_gem", "w5+0.3", 0.4]]),
    # 23 우리 집이 가난했던 건, 엄마가 안 울어서가 아니었습니다.
    B("baseplate_night", {"mom": [0, 0, 0]},
      do=[face("mom", "sob", "w0"), dict(who="mom", do="look", nod=14, at="w0"), tear("mom", "w1", n=6, every=0.5, size=0.28)],
      shots=[sh(0, "mom", "medium", "chest", 30, move="orbit")],
      gems=[dict(pos=[0, 1.3], n=30, r=1.6, size=0.26, color=BLUE, heap=0.4)], sfx=[["whoosh", 0.0, 0.5]]),
    # 24 엄마가 흘린 눈물은 전부, 제 심장 속에 있었습니다.
    B("bedroom", {"me": [5.5, 2.0, -20]},
      do=[face("me", "teary", "w0"), face("me", "sob", "w3"), tear("me", "w3", n=3, every=0.5, size=0.24)],
      shots=[sh(0, "me", "close", "chest", 10, move="push", amount=0.12)]),
    # 25 그날 밤, 엄마가 또 화장실에 들어가려고 했습니다.
    B("bedroom", {"mom": [-6.0, 2.8, -90], "me": [5.0, 2.0, -60]}, look=NIGHT,
      do=[dict(who="mom", do="walk", to=[-1.3, 1.5], at="w1"), face("mom", "sad"), face("me", "worried", "w3")],
      shots=[sh(0, None, "wide", "chest", 0), sh("w4", "me", "close", "chest", -25)],
      sfx=[["whoosh", 0.0, 0.4]]),
    # 26 저는 달려가서, 엄마를 꽉 안아 드렸습니다.
    B("bedroom", {"mom": [-1.3, 1.5, 30], "me": [7.0, 3.0, 90]}, look=NIGHT,
      do=[dict(who="me", do="run", to=[1.3, 1.5], at="w0"), dict(who="me", do="hug", to="mom", at="w2", face="sob"),
          face("mom", "shock", "w2")],
      shots=[sh(0, "me", "medium", "chest", 30, follow=True), sh("w2", ["me", "mom"], "medium", "chest", 0)],
      sfx=[["whoosh", "w0", 0.5]]),
    # 27 엄마, 이제 몰래 울지 마. 나 다 알아.
    B("bedroom", {"mom": [-1.3, 1.5, 30], "me": [1.3, 1.5, -30]}, look=NIGHT,
      do=[dict(who="me", do="hug", to="mom", at=0, face="sob"), face("mom", "teary", "w3")],
      shots=[sh(0, ["me", "mom"], "medium", "chest", 0, move="push", amount=0.1)]),
    # 28 엄마는 처음으로, 제 앞에서 눈물을 흘렸습니다.
    B("bedroom", {"mom": [-1.3, 1.5, 30], "me": [1.3, 1.5, -30]}, look=NIGHT,
      do=[face("mom", "teary", "w0"), face("mom", "joy", "w2"), face("me", "teary"),
          tear("mom", "w3", n=1, size=0.6, rainbow=True, drop=1.0, sfx_name="s_magic", gain=0.5)],
      shots=[sh(0, "mom", "close", "chest", -15, move="push", amount=0.1)]),
    # 29 그런데 그 눈물은, 파란 보석이 아니었습니다.
    B("bedroom", {"mom": [-1.3, 1.5, 30], "me": [1.3, 1.5, -30]}, look=NIGHT,
      do=[face("mom", "joy"), face("me", "shock", "w2")],
      shots=[sh(0, {"x": -1.7, "y": 2.3, "yaw": 0}, "medium", "chest", 20, move="push", amount=0.15),
             sh("w3", ["mom", "me"], "medium", "chest", -30)],
      gems=[RGEM], sfx=[["s_bell", "w2", 0.3]]),
    # 30 무지개 색으로 빛나는, 처음 보는 보석이었습니다.
    B("bedroom", {"mom": [-1.3, 1.5, 30], "me": [1.3, 1.5, -30]}, look=NIGHT,
      do=[face("mom", "joy"), face("me", "joy", "w2"), dict(who="me", do="shock", at="w2")],
      shots=[sh(0, ["mom", "me"], "medium", "chest", 15, move="orbit")],
      gems=[RGEM], sfx=[["s_magic", "w0", 0.4]]),
    # 31 아무도 몰랐습니다. 기쁨의 눈물이, 세상에서 가장 비싼 보석이 된다는 걸.
    B("bedroom", {"mom": [-1.3, 1.5, 30], "me": [1.3, 1.5, -30]}, look=NIGHT,
      do=[dict(who="me", do="hug", to="mom", at="w2", face="love"), face("mom", "joy", "w2")],
      shots=[sh(0, ["mom", "me"], "wide", "high", -20, move="orbit")], gems=[RGEM]),
    # 32 그 보석 하나로, 저는 수술을 받고 건강해졌습니다.
    B("doctor_office", {"me": [0.0, 1.0, 0], "mom": [-3.5, 1.5, 40], "doctor": [3.5, 1.0, -40]},
      do=[pose("me", "flex_r", "w3", "joy"), pose("doctor", "both_arms_up", "w3", "happy"), face("mom", "joy", "w3")],
      shots=[sh(0, ["me", "mom", "doctor"], "wide", "chest", 0), sh("w3", "me", "medium", "chest", 15)],
      sfx=[["whoosh", 0.0, 0.4], ["ui_confirm", "w3", 0.4]]),
    # 33 이제 엄마는, 밤에 몰래 울지 않습니다.
    B("bedroom", {"mom": [-8.0, -3.0, 0]}, look=NIGHT,
      do=[dict(who="mom", do="sleep", on="bed", at=0)],
      shots=[sh(0, "mom", "medium", "high", 20, move="push", amount=0.08)], sfx=[["whoosh", 0.0, 0.4]]),
    # 34 대신 저는 매일, 엄마를 웃게 만들 겁니다.
    B("park", {"me": [-1.2, 0.5, 30], "mom": [1.5, 0.5, -30]},
      do=[pose("me", "both_arms_up", "w1", "grin"), dict(who="me", do="hop", at="w2"), face("mom", "joy", "w2")],
      shots=[sh(0, ["me", "mom"], "medium", "chest", 0), sh("w2", "mom", "close", "chest", -20)],
      sfx=[["whoosh", 0.0, 0.4]], life=(3, 1)),
    # 35 언젠가 엄마가 또 울게 된다면, 그건 꼭 기쁨의 눈물이었으면 좋겠습니다.
    B("park", {"me": [-1.2, 1.0, 25], "mom": [1.2, 1.0, -25]}, look="dusk",
      do=[face("me", "happy"), face("mom", "happy"), dict(who="me", do="hug", to="mom", at="w4", face="love"),
          face("mom", "joy", "w4")],
      shots=[sh(0, ["me", "mom"], "medium", "chest", 0), sh("w4", ["me", "mom"], "medium", "high", 30, move="orbit")],
      sfx=[["s_bell", "w4", 0.3]]),
]
assert len(BEATS) == len(LINES), (len(BEATS), len(LINES))


def main():
    eng, vdir = sys.argv[1], sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else "gem_world"
    clip = os.path.join(eng, "bounce", "clips", name)
    os.makedirs(os.path.join(clip, "audio"), exist_ok=True)
    open(os.path.join(clip, "story.py"), "w").write(STUB)
    wavs = []
    for i, L in enumerate(LINES):
        x, sr = sf.read(os.path.join(vdir, "line_%02d.wav" % i), dtype="float32")
        if x.ndim > 1:
            x = x.mean(1)
        if sr != SR:
            n = int(len(x) * SR / sr)
            x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
        g = sum(GAIN.get(t, 0.0) for t in L["tag"].split())
        wavs.append(x * 10 ** (g / 20))
    lead, tail = 0.6, 2.0
    gaps = [0.32 + sum(PAUSE.get(t, 0.0) for t in LINES[i]["tag"].split()) for i in range(1, len(LINES))]
    speech = sum(len(w) for w in wavs) / SR
    total = round(lead + speech + sum(gaps) + tail, 2)
    vo = np.zeros(int(total * SR), np.float32)
    words, times, subs = [], [], []
    t = lead
    for i, (L, w) in enumerate(zip(LINES, wavs)):
        if i:
            t += gaps[i - 1]
        s = int(t * SR)
        vo[s:s + len(w)] += w[: len(vo) - s]
        d = len(w) / SR
        ws = L["tts"].split()
        lens = np.array([len(x) + 1.0 for x in ws])
        edges = np.concatenate([[0], np.cumsum(lens)]) / lens.sum() * d
        for k, x in enumerate(ws):
            words.append(x)
            times.append([round(t + edges[k], 3), round(t + edges[k + 1], 3)])
        subs.append(dict(i=i, t0=round(t, 3), t1=round(t + d, 3), text=L.get("cap", L["tts"]), spk=L["spk"]))
        t += d
    sf.write(os.path.join(clip, "audio", "vo.wav"), vo, SR, subtype="PCM_16")
    json.dump(dict(words=words, times=times, duration=total), open(os.path.join(clip, "timings.json"), "w"),
              ensure_ascii=False)
    json.dump(dict(words=[], times=[]), open(os.path.join(clip, "captions.json"), "w"))
    json.dump(dict(title=list(TITLE), subs=subs), open(os.path.join(clip, "subs.json"), "w"), ensure_ascii=False,
              indent=1)
    beats = [dict(b, text=L["tts"]) for L, b in zip(LINES, BEATS)]
    json.dump(dict(cast=CAST, beats=beats), open(os.path.join(clip, "plan.json"), "w"), ensure_ascii=False, indent=1)
    st = [s_["t0"] for s_ in subs]
    # mood music (musiclib, 7 self-made moods): line index -> mood from that line on
    MOOD = [(0, "mystery"), (2, "comic"), (3, "sad"), (12, "calm"), (15, "mystery"), (22, "sad"),
            (26, "emotional"), (32, "upbeat"), (33, "emotional")]
    cues = [(0.0 if i == 0 else st[i] - 0.4, m) for i, m in MOOD]
    m = ML.score(total, cues)
    sf.write(os.path.join(clip, "audio", "music.wav"), np.asarray(m, np.float32), ML.SR, subtype="PCM_16")
    print(json.dumps(dict(clip=clip, total=total, speech=round(speech, 1), beats=len(beats))))


if __name__ == "__main__":
    main()
