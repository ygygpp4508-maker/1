# -*- coding: utf-8 -*-
"""Build a town-story-engine clip for "거짓말을 하면 코가 길어지는 세상".

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip_name>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- Narration: per-line Supertonic 3 wavs (tts.py) joined with pauses sized by the accent tags (TAGS) so the
  whole voice track is exactly TOTAL seconds.
- Captions: the engine's word captions are switched off (empty captions.json); subs.json holds the Korean
  subtitle chunks for overlay.py (no speaker names).
- Staging: one beat per narration line, on the engine sets (+ engine_ext classroom).
"""
import json
import os
import sys

import numpy as np
import soundfile as sf

from story import LINES, TITLE  # noqa: F401
import audio as AU

TOTAL = 165.0
SR = 48000

# accent tags (same as elevenlabs_대본.md) -> pause before the line (s) and gain (dB)
TAGS = ["mysterious", "curious", "serious", "proudly", "happy", "sighs", "sadly", "mocking laughs", "sad softly",
        "nervous", "hesitant", "annoyed", "pause softly", "warmly chuckles", "surprised", "guilty softly",
        "disappointed", "sad whispers", "quietly", "curious", "slowly", "childlike nervous", "nostalgic",
        "childlike cheeky", "nostalgic sighs", "softly emotional", "whispers", "slowly warmly", "shocked whispers",
        "crying softly", "tense", "warmly tired", "crying shouting", "crying", "determined", "firmly",
        "shouting determined", "amazed", "emotional softly", "warmly", "proudly softly", "warmly emotional",
        "laughs playfully"]
PAUSE = {"pause": 0.9, "whispers": 0.55, "slowly": 0.45, "crying": 0.45, "shocked": 0.5, "sighs": 0.4,
         "emotional": 0.35, "softly": 0.25, "tense": 0.3, "amazed": 0.3, "nostalgic": 0.3, "quietly": 0.3}
GAIN = {"whispers": -3.0, "softly": -1.5, "shouting": 2.0, "quietly": -1.5, "mocking": 1.0}

CAST = {"me": "k_me", "dad": "k_dad", "liar": "k_liar", "grandma": "k_grandma", "teacher": "k_teacher",
        "minho": "k_minho", "jiwoo": "k_jiwoo", "seojun": "k_seojun", "hana": "k_hana",
        "mom1": "k_mom1", "dad2": "k_dad2", "mom2": "k_mom2", "man": "k_man"}
NOSE = {"me": 0.12, "dad": 2.6, "liar": 0.7, "grandma": 0.3, "teacher": 0.28, "minho": 0.22, "jiwoo": 0.3,
        "seojun": 0.26, "hana": 0.2, "mom1": 0.3, "dad2": 0.35, "mom2": 0.25, "man": 0.45}
KIDS = ["minho", "jiwoo", "seojun", "hana"]


def sh(at, on, size="medium", height="chest", az=0, **kw):
    d = dict(at=at, on=on, size=size, height=height, az=az)
    d.update(kw)
    return d


def B(set_, place, do=(), shots=(), noses=None, sfx=(), life=(0, 0), look=None, **kw):
    n = {k: NOSE[k] for k in place}
    n.update(noses or {})
    b = dict(set=set_, place=place, noses=n, do=list(do), shots=list(shots), sfx=[list(s) for s in sfx],
             life=list(life))
    if look:
        b["look"] = look
    b.update(kw)
    return b


def face(who, f, at="w0"):
    return dict(who=who, do="face", face=f, at=at)


def pose(who, p, at="w0", f=None):
    d = dict(who=who, do="pose", pose=p, at=at)
    if f:
        d["face"] = f
    return d


def grow(who, by=0.25, at="w0"):
    return dict(who=who, do="nose", by=by, at=at, sfx="boing")


def kids_mock(x0=-6.0, y0=0.5):
    return {"minho": [x0, y0, 40], "jiwoo": [x0 - 2.6, y0 - 1.4, 50], "seojun": [x0 - 1.2, y0 - 3.0, 35],
            "hana": [x0 - 4.0, y0 + 0.6, 55]}


def laugh_all(at="w0"):
    return [face(k, "grin" if i % 2 else "smug", at) for i, k in enumerate(KIDS)] + [
        pose("minho", "point", at), pose("hana", "hips", at)]


DN = 2.6               # dad's nose now
YOUNG = 1.3            # dad's nose in the flashbacks
BEATS = [
    # 0 town: the rule
    B("park", {"liar": [0, 0.5, 0], "grandma": [-3.2, 1.0, 50], "mom1": [5, -2.5, -60], "man": [-7, -3.0, 70]},
      do=[pose("liar", "wave", "w0", "happy"), grow("liar", 0.6, "w6"), dict(who="liar", do="shock", at="w6+0.1"),
          pose("grandma", "point", "w7", "shock")],
      shots=[sh(0, ["liar", "grandma"], "wide", "high", 15), sh("w5-0.15", "liar", "close", "chest", 25, punch="w6+0.1")],
      sfx=[["whoosh", 0.0, 0.5], ["ui_pop", "w2", 0.6]], life=(3, 1)),
    # 1 dad's nose is the longest
    B("park", {"dad": [3, 0.5, -60], "dad2": [-3, -0.5, 40], "mom2": [-5, 1.5, 50]},
      do=[dict(who="dad", do="walk", to=[-0.5, 0.8], at="w0"), face("dad", "happy", "w0"),
          dict(who="dad2", do="shock", at="w3"), pose("mom2", "hands_on_face", "w3", "shock")],
      shots=[sh(0, "dad", "medium", "chest", 30, follow=True), sh("w3", ["dad2", "mom2"], "medium", "chest", 20)],
      sfx=[["ui_pop", "w3", 0.6]], life=(3, 1)),
    # 2 long nose = liar
    B("park", {"liar": [2, 0, -20], "grandma": [-1.2, 1.5, 40], "mom1": [-3.8, 0.0, 45], "man": [-5.4, 2.0, 40],
               "dad2": [5.5, -0.5, -60]},
      do=[pose("liar", "cover", "w0", "cry"), pose("grandma", "point", "w1", "angry"), pose("mom1", "point", "w2", "angry"),
          face("man", "grin", "w2"), face("dad2", "smug", "w3")],
      shots=[sh(0, None, "wide", "high", 5), sh("w3", "liar", "close", "chest", -20)],
      sfx=[["ui_pop", "w2", 0.5]]),
    # 3 classroom: my nose never grew
    B("classroom", {"me": [0, 1.0, 10], "teacher": [4, -1.0, -40], "minho": [-3.5, 0.5, 30]},
      do=[face("me", "happy"), dict(who="teacher", do="point", xy=[0, 1.0], at="w2"), face("minho", "shock", "w4")],
      shots=[sh(0, None, "wide", "chest", 0), sh("w2", "me", "close", "chest", 20)],
      sfx=[["whoosh", 0.0, 0.6], ["s_bell", "w2", 0.5]]),
    # 4 most honest kid
    B("classroom", {"teacher": [3.5, -1.0, -30], "me": [0.4, 0.5, 15], "minho": [-2.5, 2.0, 25],
                    "jiwoo": [-4.6, 0.5, 30], "seojun": [-1.0, 3.6, 10], "hana": [-6.2, 2.2, 35]},
      do=[pose("teacher", "both_arms_up", "w1", "joy"), pose("me", "flex_r", "w3", "joy")] +
         [face(k, "happy", "w2") for k in KIDS],
      shots=[sh(0, ["teacher", "me"], "medium", "chest", -10), sh("w3", None, "wide", "high", 10)],
      sfx=[["u_crowd_cheer", "w3", 0.35], ["ui_confirm", "w2", 0.4]]),
    # 5 dad ducks at the door
    B("driveway", {"dad": [0.5, -7.0, 0], "me": [-3.5, 2.0, 20]},
      do=[dict(who="dad", do="walk", to=[0.5, 0.0], at="w0"), pose("dad", "facepalm", "w5"),
          face("dad", "worried", "w5"), face("me", "neutral", "w0")],
      shots=[sh(0, None, "wide", "chest", 10), sh("w5", "dad", "medium", "chest", 25)],
      sfx=[["whoosh", 0.0, 0.5], ["door_open", "w1", 0.6], ["wood_knock", "w6", 0.7]], life=(0, 0)),
    # 6 friends giggle at me
    B("school_front", dict(kids_mock(-5, 0.5), me=[3, 0.5, -40]),
      do=laugh_all("w1") + [face("me", "sad", "w1")],
      shots=[sh(0, None, "wide", "chest", 0), sh("w2", "me", "close", "chest", -30)],
      sfx=[["whoosh", 0.0, 0.5], ["ui_pop", "w2", 0.5]], life=(2, 0)),
    # 7 "your dad's nose!"
    B("school_front", dict(kids_mock(-4, 0.5), me=[3, 0.5, -40]),
      do=[pose("minho", "point", "w0", "grin"), face("jiwoo", "grin", "w2"), pose("seojun", "hips", "w4", "smug"),
          face("me", "teary", "w4")],
      shots=[sh(0, "minho", "close", "chest", 35), sh("w4", ["me"], "close", "chest", -25)],
      sfx=[["ui_pop", "w0", 0.5], ["ui_pop", "w4", 0.5]], life=(0, 0)),
    # 8 I said nothing; ashamed
    B("school_front", dict(kids_mock(-5, 0.5), me=[3, 0.5, -10]),
      do=[face("me", "sad", "w0"), pose("me", "cover", "w4", "cry")] + laugh_all("w0"),
      shots=[sh(0, "me", "medium", "high", 0), sh("w4", "me", "close", "chest", 15, move="pull")],
      sfx=[["whoosh", "w4", 0.4]], life=(0, 0)),
    # 9 next week: parents' day
    B("classroom", {"teacher": [0, -2.0, 0], "me": [-3, 1.5, 20], "jiwoo": [3, 1.5, -20], "hana": [5, 3, -30]},
      do=[pose("teacher", "point", "w1", "happy"), face("me", "worried", "w2")],
      shots=[sh(0, "teacher", "medium", "chest", 0), sh("w2", "me", "close", "chest", 25)],
      sfx=[["whoosh", 0.0, 0.5], ["s_tick", "w1", 0.6]]),
    # 10 at dinner I said
    B("dining_room", {"me": [-4, -10.0, 0], "dad": [4, -10.0, 0]},
      do=[dict(who="me", do="sit", on="chair2", at=0), dict(who="dad", do="sit", on="chair4", at=0),
          face("dad", "happy"), face("me", "worried", "w2")],
      shots=[sh(0, ["me", "dad"], "wide", "chest", 0), sh("w2", "me", "medium", "chest", 15)],
      sfx=[["whoosh", 0.0, 0.5], ["plate", "w1", 0.4]]),
    # 11 "Dad, don't come that day"
    B("dining_room", {"me": [-4, -10.0, 0], "dad": [4, -10.0, 0]},
      do=[dict(who="me", do="sit", on="chair2", at=0), dict(who="dad", do="sit", on="chair4", at=0),
          face("me", "angry", "w0"), face("dad", "shock", "w2")],
      shots=[sh(0, "me", "close", "chest", 30)], sfx=[["ui_pop", "w0", 0.4]]),
    # 12 dad paused, then smiled
    B("dining_room", {"me": [-4, -10.0, 0], "dad": [4, -10.0, 0]},
      do=[dict(who="me", do="sit", on="chair2", at=0), dict(who="dad", do="sit", on="chair4", at=0),
          face("dad", "worried", "w0"), face("dad", "happy", "w3")],
      shots=[sh(0, "dad", "close", "chest", -30, move="hold"), sh("w3", "dad", "close", "chest", -15)]),
    # 13 "Sure, I'm busy that day anyway"
    B("dining_room", {"me": [-4, -10.0, 0], "dad": [4, -10.0, 0]},
      do=[dict(who="me", do="sit", on="chair2", at=0), dict(who="dad", do="sit", on="chair4", at=0),
          face("dad", "happy", "w0"), dict(who="dad", do="nod", at="w2")],
      shots=[sh(0, "dad", "medium", "chest", -25)]),
    # 14 his nose grew 1 cm
    B("dining_room", {"me": [-4, -10.0, 0], "dad": [4, -10.0, 0]},
      do=[dict(who="me", do="sit", on="chair2", at=0), dict(who="dad", do="sit", on="chair4", at=0),
          grow("dad", 0.3, "w3"), face("me", "shock", "w3+0.1")],
      shots=[sh(0, "dad", "close", "chest", -35, punch="w3+0.05")], noses={"dad": DN},
      sfx=[["s_riser", "w3-1.84", 0.5]]),
    # 15 I knew, but pretended not to
    B("dining_room", {"me": [-4, -10.0, 0], "dad": [4, -10.0, 0]},
      do=[dict(who="me", do="sit", on="chair2", at=0), dict(who="dad", do="sit", on="chair4", at=0),
          face("me", "sad", "w0"), dict(who="me", do="look", turn=-30, at="w3"), face("dad", "happy")],
      shots=[sh(0, "me", "close", "chest", 25), sh("w3", ["me", "dad"], "wide", "high", 0)], noses={"dad": DN + 0.3}),
    # 16 parents' day: everyone's parents came, but not dad
    B("classroom", {"me": [0, 2.0, 0], "jiwoo": [-3, 2.0, 0], "hana": [3, 2.0, 0], "mom1": [-12, 4, 90],
                    "dad2": [-12, 6, 90], "mom2": [12, 4, -90], "man": [12, 6, -90]},
      do=[dict(who="mom1", do="walk", to=[-7, 5.5], at="w1"), dict(who="mom2", do="walk", to=[7, 5.5], at="w1"),
          dict(who="dad2", do="walk", to=[-5, 6.5], at="w2"), dict(who="man", do="walk", to=[5, 6.5], at="w2"),
          dict(who="mom1", do="wave", at="w4"), dict(who="jiwoo", do="wave", at="w4"), face("me", "sad", "w5")],
      shots=[sh(0, None, "wide", "chest", 180), sh("w5", "me", "close", "chest", 0)],
      sfx=[["whoosh", 0.0, 0.5], ["ui_pop", "w4", 0.5]]),
    # 17 strangely, not happy
    B("classroom", {"me": [0, 2.0, 0], "mom2": [4, 5, -60]},
      do=[face("me", "teary", "w0"), dict(who="me", do="look", turn=40, at="w1")],
      shots=[sh(0, "me", "close", "chest", 10, move="pull")]),
    # 18 home: dad was still at work
    B("bedroom", {"me": [-2, 3, 0]},
      do=[dict(who="me", do="walk", to=[5, 1.5], at="w1"), face("me", "neutral")],
      shots=[sh(0, "me", "wide", "chest", 20, follow=True)],
      sfx=[["whoosh", 0.0, 0.5], ["door_close", "w0", 0.5]]),
    # 19 a notebook in dad's drawer
    B("bedroom", {"me": [7.2, 2.0, -70]},
      do=[dict(who="me", do="hold", item="homework", at="w4"), face("me", "shock", "w4")],
      shots=[sh(0, "me", "medium", "chest", -40), sh("w4", "me", "close", "chest", -20, punch="w4+0.1")],
      sfx=[["wood_knock", "w3", 0.5], ["s_bell", "w4", 0.6]]),
    # 20 dates and short lines
    B("bedroom", {"me": [7.2, 2.0, -40]},
      do=[dict(who="me", do="hold", item="homework", at=0), face("me", "worried")],
      shots=[sh(0, "me", "close", "high", -10)], sfx=[["cloth", "w1", 0.5]]),
    # 21 "I didn't break the vase" (page)
    B("bedroom", {"me": [7.2, 2.0, -40]},
      do=[dict(who="me", do="hold", item="homework", at=0), face("me", "shock")],
      shots=[sh(0, "me", "xclose", "chest", -15)], sfx=[["s_shutter", 0.0, 0.5]]),
    # 22 flashback: vase at seven
    B("dining_room", {"me": [-1.5, -1.0, 20], "dad": [3, -2.0, -30]},
      do=[dict(who="me", do="shock", at="w0"), pose("me", "shrug", "w2", "smug"), grow("dad", 0.25, "w3")],
      shots=[sh(0, "me", "medium", "chest", 15), sh("w3", "dad", "close", "chest", -30)],
      noses={"dad": YOUNG}, props=[dict(prop="plates_broken", pos=[0.5, 0.5, 0])], look="dusk",
      sfx=[["plate", "w0", 0.8], ["whoosh", 0.0, 0.5]]),
    # 23 "I did my homework" (page)
    B("bedroom", {"me": [7.2, 2.0, -40]},
      do=[dict(who="me", do="hold", item="homework", at=0), face("me", "worried")],
      shots=[sh(0, "me", "xclose", "chest", 15)], sfx=[["s_shutter", 0.0, 0.5]]),
    # 24 flashback: playing instead of homework
    B("park", {"me": [0, 0.5, 0], "minho": [-3, 1.0, 30], "seojun": [3, 0.0, -30], "dad": [9, -6, -40]},
      do=[dict(who="me", do="hop", at="w0"), dict(who="minho", do="hop", at="w1"), face("me", "joy"),
          grow("dad", 0.25, "w3"), face("dad", "worried", "w3")],
      shots=[sh(0, ["me", "minho", "seojun"], "wide", "high", 0), sh("w3", "dad", "close", "chest", -20)],
      noses={"dad": YOUNG + 0.25}, look="dusk", sfx=[["whoosh", 0.0, 0.5]]),
    # 25 dad's own lies for me
    B("bedroom", {"me": [7.2, 2.0, -40]},
      do=[dict(who="me", do="hold", item="homework", at=0), face("me", "teary", "w2")],
      shots=[sh(0, "me", "close", "chest", -25, move="push", amount=0.15)], sfx=[["ui_pop", "w2", 0.4]]),
    # 26 the front page said
    B("bedroom", {"me": [7.2, 2.0, -40]},
      do=[dict(who="me", do="hold", item="homework", at=0), face("me", "worried")],
      shots=[sh(0, "me", "medium", "high", 20)], sfx=[["s_riser", "w2", 0.4]]),
    # 27 the rule (page)
    B("bedroom", {"me": [7.2, 2.0, -40]},
      do=[dict(who="me", do="hold", item="homework", at=0), face("me", "shock", "w4")],
      shots=[sh(0, "me", "xclose", "chest", 0, move="push", amount=0.1)], sfx=[["s_bell", "w0", 0.4]]),
    # 28 then I understood
    B("bedroom", {"me": [7.2, 2.0, -40]},
      do=[dict(who="me", do="hold", item="homework", at=0), dict(who="me", do="shock", at="w1"),
          face("me", "terror", "w1")],
      shots=[sh(0, "me", "close", "chest", 15, punch="w1+0.05")], sfx=[["s_riser_burst", "w1", 0.5]]),
    # 29 half of dad's nose = my lies
    B("baseplate_night", {"dad": [0, 0, 0]},
      do=[face("dad", "sad", "w0")],
      shots=[sh(0, "dad", "medium", "chest", 30, move="orbit")], noses={"dad": DN + 0.3},
      sfx=[["whoosh", 0.0, 0.6], ["s_bell", "w1", 0.4]]),
    # 30 the door opens, dad ducks in
    B("bedroom", {"me": [5.0, 2.0, -40], "dad": [-3, 4.5, 90]},
      do=[dict(who="dad", do="walk", to=[1.5, 2.5], at="w1"), face("me", "shock", "w1"), pose("dad", "facepalm", "w2")],
      shots=[sh(0, None, "wide", "chest", 0), sh("w4", ["me", "dad"], "medium", "chest", 0)],
      noses={"dad": DN + 0.3}, sfx=[["door_open", "w0", 0.7]]),
    # 31 "it's fine, not heavy at all" -> grows
    B("bedroom", {"me": [4.8, 2.0, -40], "dad": [1.5, 2.3, 40]},
      do=[face("dad", "happy", "w0"), dict(who="dad", do="nod", at="w3"), grow("dad", 0.3, "w6"),
          face("me", "teary", "w6+0.1")],
      shots=[sh(0, "dad", "close", "chest", -20), sh("w6-0.1", "dad", "close", "chest", -10, punch="w6+0.05")],
      noses={"dad": DN + 0.3}, sfx=[["s_riser", "w6-1.84", 0.4]]),
    # 32 "Dad, please stop!"
    B("bedroom", {"me": [4.8, 2.0, -40], "dad": [1.5, 2.3, 40]},
      do=[pose("me", "both_arms_up", "w0", "scream"), face("dad", "shock", "w2")],
      shots=[sh(0, "me", "close", "ground", 0, punch="w1")], noses={"dad": DN + 0.6},
      sfx=[["whoosh", "w0", 0.5]]),
    # 33 I cried in front of dad
    B("bedroom", {"me": [4.4, 2.0, -40], "dad": [1.8, 2.3, 40]},
      do=[pose("me", "cover", "w0", "sob"), dict(who="dad", do="hug", to="me", at="w3", until="w5"), face("dad", "teary", "w3")],
      shots=[sh(0, ["me", "dad"], "medium", "chest", 0), sh("w3", ["me", "dad"], "close", "high", 20)],
      noses={"dad": DN + 0.6}, sfx=[["u_rain_light", 0.0, 0.25]]),
    # 34 my 13th birthday; friends mock dad again
    B("school_front", dict(kids_mock(-5, 0.5), me=[2.5, 0.5, -30], dad=[8, -2, -40]),
      do=laugh_all("w4") + [face("me", "happy", "w0"), face("me", "angry", "w5"), face("dad", "worried", "w5")],
      shots=[sh(0, "me", "medium", "chest", 10), sh("w4", None, "wide", "chest", -10)],
      noses={"dad": DN + 0.6}, sfx=[["whoosh", 0.0, 0.5], ["ui_pop", "w4", 0.5]], life=(2, 0)),
    # 35 I said loudly
    B("school_front", dict(kids_mock(-5, 0.5), me=[2.5, 0.5, -60], dad=[8, -2, -40]),
      do=[face("me", "angry"), pose("me", "hips", "w1")] + laugh_all("w0"),
      shots=[sh(0, "me", "close", "ground", -40, punch="w2")], noses={"dad": DN + 0.6},
      sfx=[["s_riser", "w2-1.0", 0.35]]),
    # 36 "my dad never lied!"
    B("school_front", dict(kids_mock(-5, 0.5), me=[2.5, 0.5, -60], dad=[8, -2, -40]),
      do=[dict(who="me", do="point", xy=[-5, 0.5], at="w0", angry=True), face("me", "furious", "w0"),
          face("minho", "shock", "w4"), face("jiwoo", "shock", "w4"), face("dad", "shock", "w3")],
      shots=[sh(0, ["me", "minho"], "medium", "chest", 0), sh("w4", ["minho", "jiwoo"], "medium", "chest", 30)],
      noses={"dad": DN + 0.6}, sfx=[["whoosh", "w0", 0.4]]),
    # 37 my nose grew for the first time
    B("school_front", dict(kids_mock(-5, 0.5), me=[2.5, 0.5, -30], dad=[8, -2, -40]),
      do=[grow("me", 0.4, "w5"), dict(who="me", do="shock", at="w5+0.1"), face("minho", "shock", "w5"),
          pose("jiwoo", "hands_on_face", "w5", "shock")],
      shots=[sh(0, "me", "close", "chest", -10, move="hold"), sh("w5-0.1", "me", "xclose", "chest", -25, punch="w5+0.05")],
      noses={"dad": DN + 0.6}, sfx=[["s_riser_fear", "w5-7.15", 0.3], ["u_crowd_panic", "w5+0.3", 0.25]]),
    # 38 dad laughed and cried
    B("school_front", {"me": [3, 0.5, 50], "dad": [6.5, 0.0, -40]},
      do=[face("dad", "teary", "w0"), pose("dad", "hands_on_face", "w2"), face("dad", "joy", "w3")],
      shots=[sh(0, "dad", "close", "chest", 20), sh("w3", ["me", "dad"], "medium", "chest", 0)],
      noses={"dad": DN + 0.6, "me": 0.52}),
    # 39 dad's nose stopped growing
    B("park", {"me": [-1.5, 0.5, 20], "dad": [1.5, 0.5, -20], "grandma": [-6, -2, 40]},
      do=[dict(who="me", do="walk", to=[-1.5, 3.5], at="w0"), dict(who="dad", do="walk", to=[1.5, 3.5], at="w0"),
          face("me", "happy"), face("dad", "happy"), face("grandma", "happy", "w2")],
      shots=[sh(0, ["me", "dad"], "wide", "chest", -15, follow=True), sh("w3", "dad", "close", "chest", -20)],
      noses={"dad": DN + 0.6, "me": 0.52}, sfx=[["whoosh", 0.0, 0.5]], life=(3, 1)),
    # 40 sunset: my lies are mine now
    B("park", {"me": [-1.5, 1.0, 25], "dad": [1.5, 1.0, -25]},
      do=[face("me", "happy"), dict(who="me", do="look", turn=30, at="w2")],
      shots=[sh(0, "me", "close", "chest", 25)], look="dusk", noses={"dad": DN + 0.6, "me": 0.52},
      sfx=[["whoosh", 0.0, 0.4]]),
    # 41 the hug
    B("park", {"me": [-1.2, 1.0, 25], "dad": [1.2, 1.0, -25]},
      do=[dict(who="me", do="hug", to="dad", at="w2", face="love"), face("dad", "joy", "w2")],
      shots=[sh(0, ["me", "dad"], "medium", "chest", 0), sh("w3", ["me", "dad"], "wide", "high", 30, move="orbit")],
      look="dusk", noses={"dad": DN + 0.6, "me": 0.52}, sfx=[["s_bell", "w2", 0.4]]),
    # 42 noses bumped a little
    B("park", {"me": [-1.2, 1.0, 25], "dad": [1.2, 1.0, -25]},
      do=[dict(who="me", do="hug", to="dad", at=0, until="w2", face="love"), face("me", "blushing", "w2"),
          face("dad", "grin", "w2")],
      shots=[sh(0, ["me", "dad"], "close", "chest", 15, move="push")], look="dusk",
      noses={"dad": DN + 0.6, "me": 0.52}, sfx=[["u_pop", "w2", 0.6], ["boing", "w2+0.05", 0.5]]),
]
assert len(BEATS) == len(LINES), (len(BEATS), len(LINES))


def main():
    eng, vdir = sys.argv[1], sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else "nose_world"
    clip = os.path.join(eng, "bounce", "clips", name)
    os.makedirs(os.path.join(clip, "audio"), exist_ok=True)
    wavs = []
    for i in range(len(LINES)):
        x, sr = sf.read(os.path.join(vdir, "line_%02d.wav" % i), dtype="float32")
        if x.ndim > 1:
            x = x.mean(1)
        if sr != SR:
            n = int(len(x) * SR / sr)
            x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
        g = sum(GAIN.get(t, 0.0) for t in TAGS[i].split())
        wavs.append(x * 10 ** (g / 20))
    speech = sum(len(w) for w in wavs) / SR
    lead, tail = 0.6, 1.2
    want = [0.3 + sum(PAUSE.get(t, 0.0) for t in TAGS[i].split()) for i in range(1, len(LINES))]
    scale = (TOTAL - speech - lead - tail) / sum(want)
    gaps = [w * scale for w in want]
    vo = np.zeros(int(TOTAL * SR), np.float32)
    words, times, subs = [], [], []
    pin = None
    if os.environ.get("PIN"):          # keep the line starts of an earlier build (only re-voiced lines move)
        pin = [s_["t0"] for s_ in json.load(open(os.environ["PIN"], encoding="utf8"))["subs"]]
    t = lead
    for i, (L, w) in enumerate(zip(LINES, wavs)):
        if i:
            t += gaps[i - 1]
        if pin:
            t = pin[i] if i else min(pin[0], max(0.2, pin[1] - 0.45 - len(w) / SR))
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
    json.dump(dict(words=words, times=times, duration=TOTAL), open(os.path.join(clip, "timings.json"), "w"),
              ensure_ascii=False)
    json.dump(dict(words=[], times=[]), open(os.path.join(clip, "captions.json"), "w"))
    json.dump(dict(title=list(TITLE), subs=subs), open(os.path.join(clip, "subs.json"), "w"), ensure_ascii=False,
              indent=1)
    beats = []
    for L, b in zip(LINES, BEATS):
        b = dict(b, text=L["tts"])
        b["do"] = [dict(d) for d in b["do"]]
        for d in b["do"]:                 # nose verb: pass the sfx through the beat's sfx list
            if d.get("do") == "nose" and d.pop("sfx", None):
                b["sfx"] = b["sfx"] + [["boing", d["at"], 0.55]]
        props = b.pop("props", None)
        if props:
            b["props"] = props
        beats.append(b)
    json.dump(dict(cast=CAST, beats=beats), open(os.path.join(clip, "plan.json"), "w"), ensure_ascii=False, indent=1)
    # original music bed (audio.py), 165 s
    secs = [(0, "intro"), (14, "light"), (36, "light"), (58, "soft"), (80, "soft"), (104, "soft"),
            (128, "climax"), (146, "outro")]
    try:
        m = AU.music(TOTAL, secs)
        sf.write(os.path.join(clip, "audio", "music.wav"), np.asarray(m, np.float32), AU.SR, subtype="PCM_16")
    except Exception as e:  # noqa: BLE001
        print("music failed:", e)
    print(json.dumps(dict(clip=clip, speech=round(speech, 1), gaps=round(sum(gaps), 1), beats=len(beats))))


if __name__ == "__main__":
    main()
