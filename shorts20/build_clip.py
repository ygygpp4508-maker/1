# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (20편): "성적이 체력으로 보이는 학교, 꼴찌가 사실 불사신이었다".

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- 내레이션: tts.py 줄별 wav 를 감정 태그(쉼/음량)로 이어 붙여 TOTAL 초(2분 45초)로 맞춤
- 게임 시스템 음성(sys): 살짝 겹친 맑은 울림
- 자막: 엔진 자막은 끄고 subs.json 으로 overlay.py 에서 아래 자막 하나 (3편 스타일 테두리)
- 인물: 직접 만든 hp_ 캐릭터 (머릿결 헤어 + 현실감 표정), 넘어짐/눕기 바닥 효과 없음
- 음악: 10편부터 장면마다 곡을 바꿈 (CC0 곡 7개, 줄 번호에서 1.5초 겹치며 넘어감)
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

from story import LINES, TITLE

TOTAL = 165.0
SR = 48000
PAUSE = {"pause": 0.8, "slowly": 0.4, "dark": 0.3, "emotional": 0.35, "softly": 0.25, "tense": 0.2, "amazed": 0.3,
         "ominous": 0.3, "warmly": 0.3, "mysterious": 0.25, "intense": 0.1}
GAIN = {"softly": -1.0, "shouting": 2.0, "intense": 1.0}


def sh(at, on, size="medium", height="chest", az=0, **kw):
    d = dict(at=at, on=on, size=size, height=height, az=az)
    d.update(kw)
    return d


def face(who, f, at="w0"):
    return dict(who=who, do="face", face=f, at=at)


def pose(who, p, at="w0", f=None, keep=False):
    d = dict(who=who, do="pose", pose=p, at=at)
    if f:
        d["face"] = f
    if keep:
        d["keep"] = True
    return d


def walk(who, x, y, at="w0"):
    return dict(who=who, do="walk", to=[x, y], at=at)


def hold(who, item, at=0, until=None):
    d = dict(who=who, do="hold", item=item, at=at)
    if until is not None:
        d["until"] = until
    return d


def lie(who, x, y, yaw=0.0, at=0, f=None, z=0.0):
    d = dict(who=who, do="lie", x=x, y=y, z=z, yaw=yaw, at=at)
    if f:
        d["face"] = f
    return d


def mk(name, x, y, z, w, h):
    """보이지 않는 틀잡이 상자 (prop:<name> 샷)."""
    return dict(name=name, pos=[x, y, z], size=[w, w, h], color="none")


def P(prop, x, y, z=0.0, **kw):
    d = dict(prop=prop, name=kw.pop("name", prop), pos=[x, y, z])
    d.update(kw)
    return d


def B(set_, place, do=(), shots=(), sfx=(), props=(), look=None, fx=(), turkeys=(), flying=None, **kw):
    b = dict(set=set_, place=dict(place), do=list(do), shots=list(shots), sfx=[list(s) for s in sfx],
             fx=[list(f) for f in fx], life=[0, 0], props=list(props))
    if look:
        b["look"] = look
    if turkeys:
        b["turkeys"] = list(turkeys)
    if flying:
        b["flying"] = dict(flying)
    b.update(kw)
    return b




def spark(t, x, y, z, n=6, area=1.5, **kw):
    d = dict(pos=[x, y, z], n=n, area=area)
    d.update(kw)
    return ["sparkle", t, d]





def fc(who, f, at="w0"):
    return face(who, f, at)


# ------------------------------------------------------------------ 동작 (각도: swing 앞으로 +, raise 옆으로 +)
READY = {"larm.swing": 55, "rarm.swing": 25, "arms.raise": (-12, -8), "lleg.swing": 18, "rleg.swing": -14,
         "torso.pitch": 10, "head.nod": -4}
THROW = {"rarm.swing": 115, "rarm.raise": 8, "larm.swing": -30, "torso.twist": -22, "torso.pitch": 8,
         "lleg.swing": 26, "rleg.swing": -22}
FAN = {"arms.swing": (105, 105), "arms.raise": (38, 38), "torso.pitch": 6, "lleg.swing": 20, "rleg.swing": -16}
SLASH = {"rarm.swing": 145, "rarm.raise": 42, "larm.swing": -20, "torso.twist": 26, "lleg.swing": 30, "rleg.swing": -26}
SLASH2 = {"rarm.swing": 70, "rarm.raise": -38, "larm.swing": 40, "torso.twist": -26, "lleg.swing": -24, "rleg.swing": 28}
CROSS = {"arms.swing": (62, 62), "arms.raise": (-48, -48), "head.nod": -6}
GUARD = {"arms.swing": (88, 88), "arms.raise": (48, 48), "torso.pitch": 4, "lleg.swing": 14, "rleg.swing": -12}
RAISE_PIN = {"rarm.swing": 172, "rarm.raise": 8, "head.nod": -16}
HOLD_UP = {"rarm.swing": 130, "rarm.raise": -6, "head.nod": -8}
OFFER = {"rarm.swing": 75, "rarm.raise": -10, "head.nod": 6}
BOW = {"torso.pitch": 28, "head.nod": 16, "arms.swing": (-8, -8)}
KNEEL = {"torso.pitch": 42, "head.nod": 26, "arms.swing": (55, 55), "arms.raise": (-12, -12)}
KNEEL_UP = {"torso.pitch": 30, "head.nod": -8, "arms.swing": (55, 55), "arms.raise": (-12, -12)}
NUDGE = {"larm.swing": 60, "larm.raise": -40, "head.turn": 25, "torso.pitch": 4}
POINT = {"rarm.swing": 100, "rarm.raise": -8, "head.nod": -8}
LOOK_UP = {"head.nod": -28}
SCARED = {"arms.swing": (70, 70), "arms.raise": (-40, -40), "torso.pitch": 6, "head.nod": -10}
CHEER = {"arms.swing": (165, 165), "arms.raise": (20, 20), "head.nod": -10}
SHOUT = {"arms.swing": (30, 30), "arms.raise": (14, 14), "torso.pitch": -8, "head.nod": -10}
STOP = {"rarm.swing": 95, "rarm.raise": 30, "larm.swing": 20, "torso.pitch": 4}
AWAKE = {"arms.swing": (35, 35), "arms.raise": (42, 42), "head.nod": -12, "torso.pitch": -6}

WORK = {"arms.swing": (70, 70), "arms.raise": (-10, -10), "torso.pitch": 18, "head.nod": 14}
STEER = {"arms.swing": (78, 78), "arms.raise": (-14, -14), "torso.pitch": 8, "head.nod": -4}
STEER_L = {"arms.swing": (92, 64), "arms.raise": (-14, -14), "torso.twist": 16, "torso.roll": -8, "head.nod": -4}
STEER_R = {"arms.swing": (64, 92), "arms.raise": (-14, -14), "torso.twist": -16, "torso.roll": 8, "head.nod": -4}
ARMS_X = {"arms.swing": (-12, -12), "arms.raise": (34, 34), "torso.pitch": -8, "head.nod": -10}   # 허리에 손 (거만)
SHOVE = {"arms.swing": (95, 95), "arms.raise": (-6, -6), "torso.pitch": 14, "lleg.swing": 22, "rleg.swing": -18}
COUGH = {"torso.pitch": 30, "head.nod": 22, "rarm.swing": 70, "rarm.raise": -30, "larm.swing": 20}
TOUCH = {"rarm.swing": 92, "rarm.raise": 4, "torso.pitch": 6}
SHRUG = {"arms.swing": (24, 24), "arms.raise": (30, 30), "head.tilt": 10}

FIST = {"rarm.swing": 95, "rarm.raise": -24, "larm.swing": 8, "head.nod": -6, "torso.pitch": -4}
WAVE_SMALL = {"rarm.swing": 150, "rarm.raise": 20, "head.tilt": 8}
CHAT = {"rarm.swing": 55, "rarm.raise": 18, "larm.swing": 10, "head.tilt": 6}
LAUGH = {"arms.swing": (20, 20), "arms.raise": (10, 10), "torso.pitch": -10, "head.nod": -14}
HAMMER_UP = {"rarm.swing": 160, "rarm.raise": 10, "torso.pitch": -4, "larm.swing": 40}
HAMMER_DN = {"rarm.swing": 60, "rarm.raise": 10, "torso.pitch": 18, "head.nod": 14, "larm.swing": 40}
HIDE = {"torso.pitch": 34, "head.nod": -10, "arms.swing": (60, 60), "arms.raise": (-10, -10)}
THUMB = {"rarm.swing": 40, "rarm.raise": 55, "head.turn": -30, "head.tilt": 6}
HANDS_LOOK = {"arms.swing": (70, 70), "arms.raise": (-20, -20), "head.nod": 22}
SAD = {"head.nod": 22, "torso.pitch": 10, "arms.swing": (6, 6)}

SIT = {"lleg.swing": 80, "rleg.swing": 80, "arms.swing": (40, 40), "arms.raise": (-8, -8)}
CROUCH = {"torso.pitch": 40, "head.nod": -14, "arms.swing": (75, 75), "arms.raise": (-30, -30), "lleg.swing": 60, "rleg.swing": 60}
HUSH = {"rarm.swing": 120, "rarm.raise": -42, "head.nod": 4}
PRESS = {"rarm.swing": 40, "rarm.raise": -6, "torso.pitch": 14, "head.nod": 18}
BLOCK = {"arms.swing": (10, 10), "arms.raise": (78, 78), "torso.pitch": -2, "lleg.swing": 12, "rleg.swing": -10}
PEER = {"torso.pitch": 10, "head.nod": 8, "arms.swing": (30, 30), "arms.raise": (-10, -10)}
THINK = {"rarm.swing": 120, "rarm.raise": -38, "larm.swing": 40, "larm.raise": -30, "head.tilt": 10}
SCAN = {"rarm.swing": 70, "rarm.raise": -12, "head.nod": 14}
HAND_ON = {"rarm.swing": 60, "rarm.raise": -10, "head.nod": 8}



def run(who, x, y, at="w0"):
    return dict(who=who, do="run", to=[x, y], at=at)


def run(who, x, y, at="w0"):
    return dict(who=who, do="run", to=[x, y], at=at)


def swap(a, b, at):
    """a 를 감추고 같은 자리의 b 를 보여 줌."""
    return [dict(who=a, do="hide", at=at), dict(who=b, do="show", at=at)]


def pv(prop, at):
    """소품을 at 에 보이게 (나머지 시간은 숨김)."""
    return dict(show=at)


def panel(prop, x, y, z, name=None, show=None, hide=None, yaw=0, **kw):
    """떠 있는 게임 UI 판 (반투명 아님): 살짝 커지며 나타남."""
    d = P(prop, x, y, z, name=name or prop, yaw=yaw, **kw)
    if show is not None:
        d["show"] = show
    if hide is not None:
        d["hide"] = hide
    return d


def fly(prop, name, pts, **kw):
    """경로를 따라 움직이는 소품: pts = [(t, x, y, z), ...]."""
    return P(prop, pts[0][1], pts[0][2], pts[0][3], name=name, path=[[t, x, y, 0, z] for (t, x, y, z) in pts], **kw)


PUNCH = {"rarm.swing": 100, "rarm.raise": 4, "larm.swing": -30, "torso.twist": -24, "torso.pitch": 12, "lleg.swing": 28, "rleg.swing": -24}
DODGE = {"torso.roll": -16, "arms.swing": (40, 40), "arms.raise": (30, 30), "lleg.swing": 20, "rleg.swing": -10, "head.turn": 20}
HEAD_TAP = {"rarm.swing": 150, "rarm.raise": -40, "head.nod": 6, "head.tilt": 8}

SLUMP = {"torso.pitch": 40, "head.nod": 24, "arms.swing": (72, 72), "arms.raise": (-8, -8)}          # 책상에 엎드림
SLUMP_TURN = {"torso.pitch": 36, "head.nod": 18, "head.turn": 34, "arms.swing": (72, 72), "arms.raise": (-8, -8)}
SPREAD = {"arms.swing": (22, 22), "arms.raise": (78, 78), "torso.pitch": -2, "lleg.swing": 14, "rleg.swing": -12, "head.nod": -8}
FLINCH = {"arms.swing": (60, 60), "arms.raise": (-30, -30), "torso.pitch": 14, "head.nod": 12}
WRITE = {"rarm.swing": 48, "rarm.raise": -10, "larm.swing": 40, "larm.raise": -14, "head.nod": 18, "torso.pitch": 10}
LOOK_WIN = {"head.turn": 70, "head.nod": -4, "arms.swing": (40, 40), "arms.raise": (-8, -8)}
READ_PAPER = {"rarm.swing": 70, "rarm.raise": -18, "head.nod": 20, "torso.pitch": 6}

CAST_MAP = {"da": "hp_daon", "eu": "hp_eun", "so": "hp_sori", "te": "hp_teacher",
            "k0": "hp_class0", "k1": "hp_class1", "k2": "hp_class2", "k3": "hp_class3", "k4": "hp_class4", "k5": "hp_class5"}
CLASS, FIELD = "hp_classroom", "hp_field"
HALL = CLASS                         # 코르소: 시험도 같은 교실에서 (강당 안 씀)
W = dict(world_az=True)
BZ, BZS, BZK = 6.3, 4.35, 4.4        # 체력 막대 높이: 서 있음 / 의자에 앉음 / 바닥에 주저앉음
SEAT = {"da": ("c2_2", 2.0, 4.4), "so": ("c1_2", -2.0, 4.4), "eu": ("c1_0", -2.0, -3.6), "k0": ("c0_1", -6.0, 0.4),
        "k1": ("c3_1", 6.0, 0.4), "k2": ("c0_3", -6.0, 8.4), "k3": ("c3_3", 6.0, 8.4), "k4": ("c2_0", 2.0, -3.6),
        "k5": ("c0_2", -6.0, 4.4)}


def seated(*who):
    """의자에 이미 앉아 있음 (장면 시작 전에 앉기를 끝냄)."""
    out = []
    for w in who:
        out.append(dict(who=w, do="sit", on=SEAT[w][0], at=-1.5))
    return out


def quiz(*who):
    """쪽지 시험지 (코르소: 쪽지시험인데 쪽지가 없음): 앉은 아이 책상 위 작은 종이 (책상 크기 시험지의 0.5배)."""
    return [P("exam_desk_paper", SEAT[w][1], SEAT[w][2] - 1.4 + 0.15, 2.6, name="quiz_%s" % w, scale=0.5) for w in who]


def splace(*who):
    return {w: [SEAT[w][1], SEAT[w][2] - 1.4 + 0.2, 180] for w in who}


def bar(kind, x, y, z, name=None, show=None, hide=None, **kw):
    if kind.startswith("hp_bar") and "scale" not in kw:
        kw["scale"] = 0.65                         # 폭 4.0 막대를 머리 폭에 맞춤 (옆 사람 막대와 안 겹치게)
    return panel(kind, x, y, z, name=name or kind, show=show, hide=hide, **kw)



HS = {"eu": ("c1_1", -2.0, 0.4), "da": ("c2_1", 2.0, 0.4), "so": ("c2_2", 2.0, 4.4), "k0": ("c0_1", -6.0, 0.4),
      "k1": ("c1_2", -2.0, 4.4), "k3": ("c0_2", -6.0, 4.4), "k4": ("c3_2", 6.0, 4.4), "k2": ("c3_1", 6.0, 0.4), "k5": ("c1_3", -2.0, 8.4)}
HKIDS = ["eu", "da", "so", "k0", "k1", "k3", "k4", "k2", "k5"]
HKIDS_NO_DA = [k for k in HKIDS if k != "da"]
SLUMPED = ["k0", "k1", "so", "k3"]
DA_EU = (0.0, 0.7, 80.0)          # 은결 옆 통로에 선 다온 (은결을 봄)
HDESK_PAPERS = [P("exam_desk_paper", x, y, 2.6, name="ppr%d_%d" % (c, r)) for c, x in enumerate((-6.0, -2.0, 2.0, 6.0))
                for r, y in enumerate((-5.0, -1.0, 3.0, 7.0))]
SIT_UP = {"torso.pitch": 2, "head.nod": -6, "arms.swing": (48, 48), "arms.raise": (-8, -8)}
EU_UP = {"torso.pitch": 6, "head.nod": -14, "arms.swing": (60, 60), "arms.raise": (-8, -8)}   # 앉은 채 앞에 선 다온을 올려다봄
SHOVE_SIT = {"rarm.swing": 80, "rarm.raise": 6, "head.nod": -12, "torso.pitch": -4}


def hseated(*who):
    return [dict(who=w, do="sit", on=HS[w][0], at=-1.5) for w in who]


def hplace(*who):
    return {w: [HS[w][1], HS[w][2] - 0.2, 180] for w in who}

BEATS = [
    # 0 이 학교에선, 성적이 머리 위에 체력으로 뜬다 (교실, 아이들 머리 위로 막대가 하나씩 뜸)
    B(CLASS, {"da": [2.0, 9.0, 180], "so": [-4.0, 4.0, 30], "k0": [-6.0, 6.0, 40], "k1": [5.0, 6.0, 320], "k2": [-4.0, 1.5, 10]}, look="hp_class",
      do=[walk("da", 1.6, 6.4, 0), fc("da", "smile"), fc("so", "smile"), fc("k0", "laugh"), fc("k1", "smile"), fc("k2", "neutral"),
          dict(who="da", do="turn", yaw=0, at="w3")],
      props=[bar("hp_bar_80", -6.0, 6.0, BZ, name="b0", show="w2"), bar("hp_bar_55", 5.0, 6.0, BZ, name="b1", show="w2+0.3"),
             bar("hp_bar_80", -4.0, 1.5, BZ, name="b2", show="w3"), bar("hp_bar_30", -4.0, 4.0, BZ, name="b3", show="w3+0.3"),
             bar("hp_bar_0", 1.6, 6.4, BZ, name="b4", show="w4")],
      shots=[sh(0, ["so", "k0", "k1", "da"], "wide", "chest", 0, el=10, fov=66, move="push", amount=0.15, **W)],
      sfx=[["hp_bell", 0.0, 0.35], ["ding", "w2", 0.3], ["ding", "w3", 0.3], ["ding", "w4", 0.35]]),
    # 1 시험을 망치면 체력이 깎이고, 0이 되면 그 자리에서 쓰러진다 (k3 가 시험지를 보다 쓰러짐)
    B(CLASS, {"k3": [4.0, 3.0, 0], "k4": [0.0, 1.5, 40], "k5": [8.6, 1.0, 320]}, look="hp_class",
      do=[hold("k3", "test_paper", 0), pose("k3", READ_PAPER, 0.1, keep=True), fc("k3", "worried"), fc("k3", "shock", "w2"),
          pose("k3", FLINCH, "w2"), fc("k3", "pain", "w4"), dict(who="k3", do="fall_back", at="w7"),
          fc("k4", "worried"), fc("k4", "shock", "w7"), fc("k5", "fear", "w7")],
      props=[bar("hp_bar_80", 4.0, 3.0, BZ, name="b80", hide="w2"), bar("dmg_50", 4.0, 3.2, BZ + 1.2, name="d1", show="w2", hide="w4"),
             bar("hp_bar_10", 4.0, 3.0, BZ, name="b10", show="w2", hide="w4"), bar("dmg_10", 4.0, 3.2, BZ + 1.2, name="d2", show="w4", hide="w7"),
             bar("hp_bar_0", 4.0, 3.0, BZ, name="b0", show="w4", hide="w7")],
      shots=[sh(0, "k3", "medium", "chest", 10, el=4, fov=50), sh("w6", ["k3", "k4"], "wide", "high", 20, el=30, fov=62)],
      sfx=[["hp_hit", "w2", 0.6], ["hp_drop", "w2+0.1", 0.45], ["hp_hit", "w4", 0.6], ["hp_zero", "w4+0.25", 0.55]]),
    # 2 나는 다온. 체력 0. 전교 꼴찌다
    B(CLASS, {"da": [0.0, 4.0, 0], "k0": [-4.0, 1.0, 30], "k1": [4.0, 1.0, 330]}, look="hp_class",
      do=[fc("da", "smile"), pose("da", WAVE_SMALL, "w0+0.2"), fc("da", "laugh", "w3"), pose("da", HEAD_TAP, "w3"),
          fc("k0", "smug"), fc("k1", "laugh")],
      props=[bar("hp_bar_0", 0.0, 4.0, BZ, name="b0", show="w1"), bar("hp_bar_80", -4.0, 1.0, BZ, name="b1"), bar("hp_bar_55", 4.0, 1.0, BZ, name="b2")],
      shots=[sh(0, "da", "close", "chest", 0, el=2, fov=44), sh("w3", ["da", "k0", "k1"], "medium", "chest", 0, el=6, fov=58)],
      sfx=[["hp_zero", "w1+0.1", 0.4]]),
    # 3 그런데 이상하다. 나는 한 번도 쓰러진 적이 없다
    B(CLASS, {"da": [0.0, 4.0, 0]}, look="hp_class",
      do=[fc("da", "neutral"), pose("da", SHRUG, "w1"), fc("da", "smile", "w3")],
      props=[bar("hp_bar_0", 0.0, 4.0, BZ, name="b0")],
      shots=[sh(0, "da", "medium", "chest", 20, el=4, fov=52, move="pull", amount=0.18)],
      sfx=[["hp_sting", "w1", 0.35]]),
    # 4 은결: 체력 0이 아직도 학교에 붙어 있네?
    B(CLASS, {"eu": [0.0, -2.0, 0], "k0": [-4.0, -3.0, 20], "k1": [4.0, -3.0, 340], "da": [0.0, 5.0, 180]}, look="hp_class",
      do=[fc("eu", "smug"), pose("eu", ARMS_X, 0.1, keep=True), fc("k0", "laugh"), pose("k0", LAUGH, "w2"), fc("k1", "smug"), fc("da", "neutral")],
      props=[bar("hp_bar_9999", 0.0, -2.0, BZ + 0.3, name="b9"), bar("hp_bar_0", 0.0, 5.0, BZ, name="b0")],
      shots=[sh(0, "eu", "medium", "chest", 30, el=-6, fov=50, move="push", amount=0.15), sh("w3", ["eu", "k0", "k1"], "medium", "chest", 30, el=4, fov=58)]),
    # 5 전교 1등 은결. 체력 9999. 이 학교의 왕이다 (환호하는 아이들 사이의 은결)
    B(CLASS, {"eu": [0.0, -2.0, 0], "k0": [-3.4, 0.6, 30], "k1": [3.4, 0.6, 330], "k2": [-5.4, -1.2, 40], "k3": [5.4, -1.4, 320]}, look="hp_class",
      do=[fc("eu", "proud"), pose("eu", ARMS_X, 0.1, keep=True)] + [fc(k, "laugh") for k in ("k0", "k1", "k2", "k3")] +
         [pose("k0", CHEER, "w4"), pose("k1", CHEER, "w4+0.2"), pose("k2", CHEER, "w5")],
      props=[bar("hp_bar_9999", 0.0, -2.0, BZ + 0.3, name="b9", show="w3")],
      fx=[spark("w3", 0.0, -2.0, BZ + 0.3, n=6, area=1.8)],
      shots=[sh(0, "eu", "medium", "chest", 0, el=-14, fov=50, move="push", amount=0.15), sh("w4", ["eu", "k0", "k1"], "wide", "chest", 0, el=6, fov=62)],
      sfx=[["ding", "w3", 0.4], ["hp_infinity", "w3+0.1", 0.25]]),
    # 6 다들 내 체력 막대가, 고장 난 줄 알았다 (빈 막대를 가리키며 웃는 아이들)
    B(CLASS, {"da": [0.0, 3.0, 0], "k0": [-3.0, 5.6, 150], "k1": [3.2, 5.4, 210]}, look="hp_class",
      do=[fc("da", "smile"), pose("da", SHRUG, "w3"), fc("k0", "laugh"), pose("k0", POINT, "w1"), fc("k1", "laugh"), pose("k1", LAUGH, "w2")],
      props=[bar("hp_bar_0", 0.0, 3.0, BZ, name="b0")],
      shots=[sh(0, ["da", "k0", "k1"], "medium", "chest", 0, el=8, fov=58, **W), sh("w3", "da", "close", "chest", 0, el=2, fov=46)]),
    # 7 선생님: 쪽지 시험 시작한다. 틀리면 아픈 거, 다들 알지?
    B(CLASS, dict({"te": [-4.0, -8.6, 20]}, **splace("da", "so", "k0", "k1", "k2", "k3")), look="hp_class_noon",
      do=seated("da", "so", "k0", "k1", "k2", "k3") + [fc("te", "cold"), pose("te", POINT, "w3"), fc("te", "smug", "w4"),
          fc("da", "neutral"), fc("so", "worried"), fc("k0", "fear"), fc("k1", "worried")],
      props=quiz("da", "so", "k0", "k1", "k2", "k3") + [P("chalk_quiz", 0.0, -11.7, 4.2, name="chalk")],
      shots=[sh(0, "te", "medium", "chest", -30, el=6, fov=60), sh("w3", ["so", "da", "k0", "k1"], "wide", "high", 180, el=20, fov=64, **W)],
      sfx=[["hp_chalk", 0.2, 0.4], ["hp_tick", "w3", 0.3]]),
    # 8 문제를 틀릴 때마다, 빨간 숫자가 머리 위로 튀었다
    B(CLASS, splace("da", "so", "k0", "k1", "k2", "k3", "k5"), look="hp_class_noon",
      do=seated("da", "so", "k0", "k1", "k2", "k3", "k5") + [hold(k, "pencil", 0) for k in ("da", "so", "k0", "k1", "k2")] +
         [pose(k, WRITE, 0.2, keep=True) for k in ("da", "so", "k2", "k5")] +
         [pose("k0", FLINCH, "w1"), fc("k0", "pain", "w1"), pose("k1", FLINCH, "w3"), fc("k1", "pain", "w3"),
          pose("k3", FLINCH, "w5"), fc("k3", "pain", "w5")],
      props=quiz("da", "so", "k0", "k1", "k2", "k3", "k5") + [bar("dmg_20", -6.0, 0.4, BZS + 1.0, name="d0", show="w1", hide="w4"), bar("dmg_10", 6.0, 0.4, BZS + 1.0, name="d1", show="w3", hide="w6"),
             bar("dmg_50", 6.0, 8.4, BZS + 1.0, name="d2", show="w5")],
      shots=[sh(0, ["k0", "k1", "k3", "da"], "wide", "high", 200, el=30, fov=70, move="push", amount=0.1, **W)],
      sfx=[["hp_hit", "w1", 0.5], ["hp_hit", "w3", 0.5], ["hp_hit", "w5", 0.55], ["hp_tick", 0.0, 0.2]]),
    # 9 내 짝 소리는 한 문제를 틀리고, 책상에 엎드렸다
    B(CLASS, splace("da", "so"), look="hp_class_noon",
      do=seated("da", "so") + [hold("so", "pencil", 0), pose("so", WRITE, 0.1, keep=True), fc("so", "worried"), fc("so", "pain", "w5"),
          pose("so", SLUMP, "w6", keep=True), fc("so", "teary", "w7"), fc("da", "neutral"), fc("da", "worried", "w6")],
      props=quiz("da", "so") + [bar("hp_bar_30", -2.0, 4.4, BZS, name="b30", hide="w5"), bar("dmg_20", -2.0, 4.5, BZS + 1.1, name="d", show="w5"),
             bar("hp_bar_10", -2.0, 4.4, BZS, name="b10", show="w5")],
      shots=[sh(0, "so", "medium", "chest", 20, el=6, fov=50, move="push", amount=0.12)],
      sfx=[["hp_hit", "w5", 0.55], ["hp_drop", "w5+0.1", 0.4]]),
    # 10 소리: 다온아, 너는 안 아파?
    B(CLASS, splace("da", "so"), look="hp_class_noon",
      do=seated("da", "so") + [pose("so", SLUMP_TURN, -1.0, keep=True), fc("so", "teary")],
      props=quiz("da", "so") + [bar("hp_bar_10", -2.0, 4.4, BZS, name="b10")],
      shots=[sh(0, "so", "medium", "chest", 60, el=-4, fov=50, move="push", amount=0.1)]),
    # 11 다온: 응. 하나도 안 아파
    B(CLASS, splace("da", "so"), look="hp_class_noon",
      do=seated("da", "so") + [hold("da", "pencil", 0), fc("da", "smile"), dict(who="da", do="look", turn=-30, at=0.1),
          pose("so", SLUMP_TURN, -1.0, keep=True), fc("so", "teary")],
      props=quiz("da", "so") + [bar("hp_bar_0", 2.0, 4.4, BZS, name="b0")],
      shots=[sh(0, "da", "close", "chest", -20, el=2, fov=44)]),
    # 12 나도 이유를 몰랐다. 그날, 그 일이 있기 전까지는 (창밖을 보는 다온)
    B(CLASS, splace("da"), look="hp_class_noon",
      do=seated("da") + [fc("da", "calm_sad"), pose("da", LOOK_WIN, 0.3, keep=True)],
      props=quiz("da") + [bar("hp_bar_0", 2.0, 4.4, BZS, name="b0")],
      shots=[sh(0, "da", "medium", "chest", -50, el=4, fov=50, move="pull", amount=0.2)],
      sfx=[["hp_sting", "w4", 0.35]]),
    # 13 그리고 기말고사 날, 일이 터졌다 (강당 시험장 전경)
    B(HALL, hplace(*HKIDS), look="hp_class",
      do=hseated(*HKIDS) + [fc(k, "worried") for k in HKIDS] + [fc("da", "neutral")],
      props=HDESK_PAPERS + [P("chalk_final", 0.0, -11.7, 4.2, name="banner"), P("exam_clock", -8.4, -11.7, 9.0, name="clock")],
      shots=[sh(0, "prop:room", 1.0, "high", 180, el=26, fov=72, move="push", amount=0.12, **W)],
      frames=[dict(name="room", pos=[0.0, 0.0, 0.0], size=[20.0, 20.0, 7.0])],
      sfx=[["hp_bell", 0.0, 0.4], ["hp_sting", "w3", 0.4]]),
    # 14 역대 가장 어려운 시험이었다. 첫 문제부터, 막대들이 녹아내렸다
    B(HALL, hplace(*HKIDS), look="hp_class",
      do=hseated(*HKIDS) + [hold(k, "pencil", 0) for k in HKIDS] + [pose(k, WRITE, 0.2, keep=True) for k in HKIDS] +
         [fc(k, "worried") for k in HKIDS] + [fc(k, "fear", "w6") for k in ("k0", "k1", "so", "k3")],
      props=HDESK_PAPERS + [P("bar_melt", HS[k][1], HS[k][2], BZS, name="m%s" % k, show="w6", delay="w6+%.1f" % (0.2 * n))
                            for n, k in enumerate(("k0", "k1", "so", "k3", "k4"))],
      shots=[sh(0, ["k0", "k1", "so"], "medium", "chest", 160, el=14, fov=60, move="push", amount=0.1, **W),
             sh("w6", ["k0", "k1", "so", "k3"], "wide", "high", 200, el=28, fov=66, **W)],
      sfx=[["hp_pencil", 0.2, 0.4], ["hp_tick", 0.5, 0.25], ["hp_drop", "w6", 0.5]]),
    # 15 선생님: 다들 침착해! 체력이 0이 되면, 낙제반으로 떨어진다!
    B(HALL, dict({"te": [-3.8, -9.2, 10]}, **hplace(*HKIDS)), look="hp_class",
      do=hseated(*HKIDS) + [fc("te", "scream"), pose("te", STOP, 0.1), fc("te", "grit", "w3")] + [fc(k, "fear") for k in HKIDS],
      props=HDESK_PAPERS + [P("exam_clock", -8.4, -11.7, 9.0, name="clock")],
      shots=[sh(0, "te", "medium", "chest", 40, el=6, fov=50), sh("w3", ["te", "k0", "eu"], "wide", "chest", 0, el=10, fov=66)],
      sfx=[["hp_tick", 0.0, 0.25]]),
    # 16 문제를 넘길 때마다, 아이들의 체력이 뭉텅뭉텅 사라졌다
    B(HALL, hplace(*HKIDS), look="hp_class_dark",
      do=hseated(*HKIDS) + [hold(k, "pencil", 0) for k in HKIDS] + [pose(k, WRITE, 0.1, keep=True) for k in HKIDS] +
         [pose("k0", FLINCH, "w1"), fc("k0", "pain", "w1"), pose("k1", FLINCH, "w2"), fc("k1", "pain", "w2"),
          pose("so", FLINCH, "w3"), fc("so", "pain", "w3"), pose("k3", FLINCH, "w4"), fc("k3", "pain", "w4")],
      props=HDESK_PAPERS + [bar("dmg_50", HS[k][1], HS[k][2] + 0.2, BZS + 1.0, name="d%s" % k, show="w%d" % (n + 1), hide="w%d+0.9" % (n + 1))
                            for n, k in enumerate(("k0", "k1", "so", "k3"))] +
            [bar("hp_bar_10", HS[k][1], HS[k][2], BZS, name="b%s" % k, show="w%d" % (n + 1)) for n, k in enumerate(("k0", "k1", "so", "k3"))],
      shots=[sh(0, ["k0", "k1", "so", "k3"], "wide", "high", 180, el=22, fov=68, move="push", amount=0.1, **W)],
      sfx=[["hp_hit", "w1", 0.5], ["hp_hit", "w2", 0.5], ["hp_hit", "w3", 0.55], ["hp_hit", "w4", 0.55], ["hp_paper", 0.1, 0.4]]),
    # 17 하나, 둘, 아이들이 책상 위로 쓰러졌다
    B(HALL, hplace(*HKIDS), look="hp_class_dark",
      do=hseated(*HKIDS) + [fc(k, "pain") for k in ("k0", "k1", "so", "k3")] +
         [pose("k0", SLUMP, "w0", keep=True), fc("k0", "sleep", "w0+0.3"), pose("k1", SLUMP, "w1", keep=True), fc("k1", "sleep", "w1+0.3"),
          pose("so", SLUMP, "w2+0.3", keep=True), fc("so", "teary", "w2+0.6"), pose("k3", SLUMP, "w3", keep=True), fc("k3", "sleep", "w3+0.3"),
          fc("eu", "fear"), fc("da", "worried")],
      props=HDESK_PAPERS,
      shots=[sh(0, ["k0", "k1", "so", "k3"], "wide", "high", 200, el=30, fov=68, move="pull", amount=0.1, **W)],
      sfx=[["hp_zero", "w0", 0.4], ["hp_zero", "w1", 0.4], ["hp_zero", "w3", 0.4]]),
    # 18 은결: 내 체력이... 9999가 10이 됐어!
    B(HALL, hplace(*HKIDS), look="hp_class_dark",
      do=hseated(*HKIDS) + [pose(k, SLUMP, -1.0, keep=True) for k in SLUMPED] + [fc(k, "sleep") for k in SLUMPED] +
         [hold("eu", "pencil", 0), fc("eu", "fear"), pose("eu", FLINCH, "w3"), fc("eu", "scream", "w3")],
      props=HDESK_PAPERS + [bar("hp_bar_9999", HS["eu"][1], HS["eu"][2], BZS, name="b9", hide="w3"),
             bar("dmg_9989", HS["eu"][1], HS["eu"][2] + 0.2, BZS + 1.1, name="d", show="w3"), bar("hp_bar_10", HS["eu"][1], HS["eu"][2], BZS, name="b10", show="w3")],
      shots=[sh(0, "eu", "close", "chest", 0, el=4, fov=46), sh("w3", "eu", "medium", "chest", 20, el=10, fov=54)],
      sfx=[["hp_hit", "w3", 0.6], ["hp_drop", "w3+0.1", 0.55]]),
    # 19 전교 1등 은결마저, 마지막 문제 앞에서 무릎을 꿇었다
    B(HALL, hplace(*HKIDS), look="hp_class_dark",
      do=hseated(*HKIDS) + [pose(k, SLUMP, -1.0, keep=True) for k in SLUMPED] + [fc(k, "sleep") for k in SLUMPED] +
         [fc("eu", "fear"), pose("eu", SLUMP, "w5", keep=True), fc("eu", "teary", "w5+0.3"), fc("da", "worried")],
      props=HDESK_PAPERS + [bar("hp_bar_10", HS["eu"][1], HS["eu"][2], BZS, name="b10")],
      shots=[sh(0, ["eu", "da"], "wide", "high", 180, el=24, fov=66, move="push", amount=0.12, **W)],
      sfx=[["hp_zero", "w5", 0.35]]),
    # 20 은결: 이거 틀리면 난 끝이야. 1등이 아니면, 난 아무것도 아니야
    B(HALL, hplace("eu", "da"), look="hp_class_dark",
      do=hseated("eu", "da") + [pose("eu", SLUMP_TURN, -1.0, keep=True), fc("eu", "teary"), fc("eu", "cry", "w4")],
      props=HDESK_PAPERS + [bar("hp_bar_10", HS["eu"][1], HS["eu"][2], BZS, name="b10")],
      shots=[sh(0, "eu", "medium", "chest", 60, el=-4, fov=50, move="push", amount=0.1)]),
    # 21 그때, 나는 은결 옆으로 걸어갔다
    B(HALL, hplace(*HKIDS), look="hp_class_dark",
      do=hseated(*HKIDS) + [pose(k, SLUMP, -1.0, keep=True) for k in SLUMPED + ["eu"]] + [fc(k, "sleep") for k in SLUMPED] +
         [fc("eu", "teary"), dict(who="da", do="stand", at=0.1), fc("da", "determined"), walk("da", DA_EU[0], DA_EU[1], 0.8)],
      props=HDESK_PAPERS,
      shots=[sh(0, ["da", "eu"], "medium", "high", 180, el=22, fov=60, **W)],
      sfx=[]),
    # 22 은결: 저리 가, 꼴찌! 넌 체력이 0이잖아!
    B(HALL, dict({"da": [DA_EU[0], DA_EU[1], DA_EU[2]]}, **hplace("eu")), look="hp_class_dark",
      do=hseated("eu") + [pose("eu", EU_UP, 0.0, keep=True), fc("eu", "scream"), pose("eu", SHOVE_SIT, "w1"), fc("da", "neutral")],
      props=HDESK_PAPERS + [bar("hp_bar_0", DA_EU[0], DA_EU[1], BZ, name="b0"), bar("hp_bar_10", HS["eu"][1], HS["eu"][2], BZS, name="b10")],
      shots=[sh(0, "eu", "close", "chest", 195, el=8, fov=46, **W)]),
    # 23 다온: 응. 그래서 아는 게 있어
    B(HALL, dict({"da": [DA_EU[0], DA_EU[1], DA_EU[2]]}, **hplace("eu")), look="hp_class_dark",
      do=hseated("eu") + [pose("eu", EU_UP, 0.0, keep=True), fc("eu", "teary"), fc("da", "smile"), dict(who="da", do="nod", at="w0")],
      props=HDESK_PAPERS + [bar("hp_bar_0", DA_EU[0], DA_EU[1], BZ, name="b0")],
      shots=[sh(0, "da", "close", "chest", -35, el=2, fov=44, move="push", amount=0.15)]),
    # 24 나는 마지막 문제를, 일부러 크게 틀렸다. 머리 위로 숫자가 떴다
    B(HALL, dict({"da": [DA_EU[0], DA_EU[1], DA_EU[2]]}, **hplace("eu")), look="hp_class_dark",
      do=hseated("eu") + [pose("eu", EU_UP, 0.0, keep=True), fc("eu", "worried"), fc("eu", "shock", "w8"),
          hold("da", "test_paper_zero", 0), fc("da", "smug"), pose("da", HOLD_UP, "w3", keep=True), fc("da", "determined", "w7")],
      props=HDESK_PAPERS + [bar("hp_bar_0", DA_EU[0], DA_EU[1], BZ, name="b0"), bar("dmg_9999", DA_EU[0], DA_EU[1] + 0.2, BZ + 1.2, name="d", show="w8")],
      shots=[sh(0, ["da", "eu"], "medium", "high", 180, el=12, fov=58, **W), sh("w7", "da", "medium", "chest", 20, el=8, fov=58)],
      sfx=[["hp_paper", "w3", 0.5], ["hp_hit", "w8", 0.6]]),
    # 25 -9999. 그런데 내 막대는, 꿈쩍도 하지 않았다
    B(HALL, {"da": [DA_EU[0], DA_EU[1], DA_EU[2]]}, look="hp_class_dark",
      do=[hold("da", "test_paper_zero", 0), pose("da", HOLD_UP, 0.0, keep=True), fc("da", "determined")],
      props=HDESK_PAPERS + [bar("hp_bar_0", DA_EU[0], DA_EU[1], BZ, name="b0"), bar("dmg_9999", DA_EU[0], DA_EU[1] + 0.2, BZ + 1.2, name="d", hide="w5"),
             bar("dmg_zero", DA_EU[0], DA_EU[1] + 0.2, BZ + 1.2, name="z", show="w5")],
      fx=[spark("w5", DA_EU[0], DA_EU[1], BZ, n=6, area=1.4)],
      shots=[sh(0, "da", "medium", "chest", 20, el=8, fov=58, move="push", amount=0.1)],
      sfx=[["hp_nodamage", "w5", 0.6]]),
    # 26 은결: 어떻게... 왜 안 쓰러져?
    B(HALL, dict({"da": [DA_EU[0], DA_EU[1], DA_EU[2]]}, **hplace("eu")), look="hp_class_dark",
      do=hseated("eu") + [pose("eu", EU_UP, 0.0, keep=True), fc("eu", "awe")],
      props=HDESK_PAPERS + [bar("hp_bar_0", DA_EU[0], DA_EU[1], BZ, name="b0")],
      shots=[sh(0, "eu", "close", "chest", 195, el=8, fov=46, move="push", amount=0.12, **W)]),
    # 27 다온: 이미 0인 걸, 어떻게 더 깎아?
    B(HALL, dict({"da": [DA_EU[0], DA_EU[1], DA_EU[2]]}, **hplace("eu")), look="hp_class_dark",
      do=hseated("eu") + [pose("eu", EU_UP, 0.0, keep=True), fc("eu", "awe"), fc("da", "smug"), pose("da", SHRUG, "w1")],
      props=HDESK_PAPERS + [bar("hp_bar_0", DA_EU[0], DA_EU[1], BZ, name="b0")],
      shots=[sh(0, "da", "close", "chest", -35, el=2, fov=44)]),
    # 28 그 순간, 처음 체력이 0이 된 날이 떠올랐다 (회상: 해 질 녘 빈 교실)
    B(CLASS, splace("da"), look="hp_class_eve",
      do=seated("da") + [hold("da", "test_paper_zero", 0), pose("da", READ_PAPER, 0.1, keep=True), fc("da", "worried"), fc("da", "teary", "w4")],
      props=[bar("hp_bar_10", 2.0, 4.4, BZS, name="b10", hide="w4"), bar("dmg_10", 2.0, 4.6, BZS + 1.1, name="d", show="w4"),
             bar("hp_bar_0", 2.0, 4.4, BZS, name="b0", show="w4")],
      shots=[sh(0, "da", "medium", "chest", 30, el=8, fov=52, move="push", amount=0.15)],
      sfx=[["hp_hit", "w4", 0.45], ["hp_zero", "w4+0.25", 0.5]]),
    # 29 그날 나는 울지 않고, 이렇게 생각했다. 점수는, 내가 아니라고
    B(CLASS, splace("da"), look="hp_class_eve",
      do=seated("da") + [hold("da", "test_paper_zero", 0, until="w4"), pose("da", READ_PAPER, 0.0, keep=True), fc("da", "teary"),
          fc("da", "calm_sad", "w2"), pose("da", HAND_ON, "w4"), fc("da", "smile", "w5")],
      props=[bar("hp_bar_0", 2.0, 4.4, BZS, name="b0"), P("exam_desk_paper_zero", 2.0, 3.0, 2.6, name="paper", show="w4")],
      shots=[sh(0, "da", "close", "chest", 10, el=2, fov=44, move="push", amount=0.12)]),
    # 30 그때부터 막대는, 나를 아프게 하지 못했다 (숫자가 튀어도 웃는 다온)
    B(CLASS, splace("da", "so"), look="hp_class_noon",
      do=seated("da", "so") + [hold("da", "pencil", 0), pose("da", WRITE, 0.1, keep=True), fc("da", "smile"), fc("so", "awe", "w2")],
      props=quiz("da", "so") + [bar("hp_bar_0", 2.0, 4.4, BZS, name="b0"), bar("dmg_20", 2.0, 4.6, BZS + 1.1, name="d0", show="w0+0.2", hide="w1+0.3"),
             bar("dmg_zero", 2.0, 4.6, BZS + 1.1, name="z0", show="w1+0.3", hide="w2+0.4"), bar("dmg_50", 2.0, 4.6, BZS + 1.1, name="d1", show="w2+0.4", hide="w3+0.4"),
             bar("dmg_zero", 2.0, 4.6, BZS + 1.1, name="z1", show="w3+0.4")],
      shots=[sh(0, ["da", "so"], "medium", "chest", -20, el=8, fov=54, move="push", amount=0.12)],
      sfx=[["hp_nodamage", "w1+0.3", 0.45], ["hp_nodamage", "w3+0.4", 0.45]]),
    # 31 그리고 알았다. 막대를 깎는 건, 틀린 답이 아니었다 (쓰러진 시험장을 둘러보는 다온)
    B(HALL, dict({"da": [DA_EU[0], DA_EU[1], DA_EU[2]]}, **hplace(*HKIDS_NO_DA)), look="hp_class_dark",
      do=hseated(*HKIDS_NO_DA) + [pose(k, SLUMP, -1.0, keep=True) for k in SLUMPED + ["eu"]] + [fc(k, "sleep") for k in SLUMPED] +
         [fc("eu", "teary"), fc("da", "calm_sad"), dict(who="da", do="look", turn=40, at="w1"), dict(who="da", do="look", turn=-40, at="w3"), fc("da", "determined", "w4")],
      props=HDESK_PAPERS,
      shots=[sh(0, "prop:room", 1.0, "high", 180, el=30, fov=72, move="push", amount=0.1, **W)],
      frames=[dict(name="room", pos=[0.0, 0.0, 0.0], size=[20.0, 20.0, 7.0])]),
    # 32 점수를 무서워하는 마음이, 우리를 쓰러뜨리고 있었던 거다 (떨고 있는 아이들 얼굴)
    B(HALL, hplace(*HKIDS_NO_DA), look="hp_class_dark",
      do=hseated(*HKIDS_NO_DA) + [pose(k, FLINCH, -1.0, keep=True) for k in ("so", "k1")] + [pose(k, SLUMP, -1.0, keep=True) for k in ("k0", "k3", "eu")] +
         [fc("so", "fear"), fc("k1", "fear"), fc("k0", "sleep"), fc("k3", "sleep"), fc("eu", "teary")],
      props=HDESK_PAPERS + [bar("hp_bar_0", HS[k][1], HS[k][2], BZS - 0.6, name="z%s" % k) for k in ("so", "k1")],
      shots=[sh(0, "so", "medium", "chest", 0, el=6, fov=52, move="push", amount=0.12)]),
    # 33 다온: 다들 막대 보지 마! 그건 그냥 숫자야!
    B(HALL, dict({"da": [DA_EU[0], DA_EU[1], DA_EU[2]]}, **hplace(*HKIDS_NO_DA)), look="hp_class_dark",
      do=hseated(*HKIDS_NO_DA) + [pose(k, SLUMP, -1.0, keep=True) for k in SLUMPED + ["eu"]] + [fc(k, "sleep") for k in SLUMPED] +
         [fc("da", "scream"), pose("da", SHOUT, 0.2), pose("da", CHEER, "w3")],
      props=HDESK_PAPERS + [bar("hp_bar_0", DA_EU[0], DA_EU[1], BZ, name="b0")],
      shots=[sh(0, "da", "close", "chest", 15, el=14, fov=46, move="push", amount=0.1), sh("w3", ["da", "k1", "so", "eu"], "wide", "high", 180, el=20, fov=70, **W)]),
    # 34 소리가 먼저 고개를 들었다. 그리고 은결도
    B(HALL, hplace("so", "eu", "k1", "k3"), look="hp_class",
      do=hseated("so", "eu", "k1", "k3") + [pose(k, SLUMP, -1.0, keep=True) for k in ("so", "eu", "k1", "k3")] +
         [pose("so", SIT_UP, "w1", keep=True), fc("so", "awe", "w1+0.3"), pose("eu", SIT_UP, "w4", keep=True), fc("eu", "awe", "w4+0.3")],
      props=HDESK_PAPERS,
      shots=[sh(0, "so", "medium", "chest", 20, el=8, fov=52), sh("w3", "eu", "medium", "chest", 0, el=6, fov=50)]),
    # 35 은결: 그냥... 숫자일 뿐이라고?
    B(HALL, hplace("eu"), look="hp_class",
      do=hseated("eu") + [pose("eu", SIT_UP, -1.0, keep=True), fc("eu", "awe"), fc("eu", "smile", "w1")],
      props=HDESK_PAPERS + [bar("hp_bar_10", HS["eu"][1], HS["eu"][2], BZS, name="b10")],
      shots=[sh(0, "eu", "close", "chest", 10, el=4, fov=46, move="push", amount=0.12)]),
    # 36 아이들이 하나둘 일어설 때마다, 머리 위 막대가 유리처럼 깨졌다
    B(HALL, dict({"da": [DA_EU[0], DA_EU[1], DA_EU[2]]}, **hplace(*HKIDS_NO_DA)), look="hp_class",
      do=hseated(*HKIDS_NO_DA) + [pose(k, SLUMP, -1.0, keep=True) for k in ("k0", "k1", "k3", "k4")] + [pose(k, SIT_UP, -1.0, keep=True) for k in ("so", "eu")] +
         [pose("k0", SIT_UP, "w0", keep=True), pose("k1", SIT_UP, "w1", keep=True), pose("k3", SIT_UP, "w1+0.4", keep=True), pose("k4", SIT_UP, "w2", keep=True)] +
         [fc(k, "determined", "w2") for k in ("k0", "k1", "k3", "k4", "so", "eu")] + [fc("da", "smile")],
      props=HDESK_PAPERS + [bar("hp_bar_shatter", HS[k][1], HS[k][2], BZS, name="s%s" % k, show=sw, delay=sw) for k, sw in
             zip(("k0", "k1", "so", "k3", "eu"), ("w3", "w3+0.3", "w4", "w4+0.3", "w5"))],
      shots=[sh(0, ["k0", "k1", "so", "k3", "eu"], "wide", "chest", 180, el=14, fov=70, **W)],
      sfx=[["hp_glass", "w3", 0.5], ["hp_glass", "w4", 0.5], ["hp_glass", "w5", 0.55]]),
    # 37 선생님: 이럴 수가... 막대가 전부 깨지다니
    B(HALL, dict({"te": [-3.8, -9.2, 10]}, **hplace(*HKIDS_NO_DA)), look="hp_class_bright",
      do=hseated(*HKIDS_NO_DA) + [pose(k, SIT_UP, -1.0, keep=True) for k in HKIDS_NO_DA] + [fc("te", "awe"), pose("te", LOOK_UP, 0.3)],
      props=HDESK_PAPERS + [P("bar_shard_fade", 0.0, -2.0, 6.0, name="shards", delay=0.0)],
      shots=[sh(0, "te", "medium", "chest", 0, el=-4, fov=50, move="push", amount=0.12)],
      sfx=[["hp_sting", 0.2, 0.3]]),
    # 38 시험장을 누르던 무거운 공기가, 거짓말처럼 걷혔다 (햇살이 쏟아지는 강당)
    B(HALL, dict({"da": [DA_EU[0], DA_EU[1], DA_EU[2]]}, **hplace(*HKIDS_NO_DA)), look="hp_class_bright",
      do=hseated(*HKIDS_NO_DA) + [pose(k, SIT_UP, -1.0, keep=True) for k in HKIDS_NO_DA] + [fc(k, "smile") for k in HKIDS_NO_DA] +
         [fc("da", "laugh"), pose("k1", CHEER, "w3")],
      props=HDESK_PAPERS,
      fx=[spark("w2", 0.0, 0.0, 9.0, n=8, area=8.0)],
      shots=[sh(0, "prop:room", 1.0, "high", 180, el=22, fov=72, move="pull", amount=0.12, **W)],
      frames=[dict(name="room", pos=[0.0, 0.0, 0.0], size=[20.0, 20.0, 7.0])],
      sfx=[["hp_infinity", "w2", 0.2]]),
    # 39 은결은 떨리는 손으로, 마지막 문제를 다시 풀었다
    B(HALL, hplace("eu"), look="hp_class_bright",
      do=hseated("eu") + [hold("eu", "pencil", 0), pose("eu", WRITE, 0.2, keep=True), fc("eu", "determined")],
      props=HDESK_PAPERS,
      shots=[sh(0, "eu", "medium", "high", 30, el=24, fov=50, move="push", amount=0.15)],
      sfx=[["hp_pencil", 0.5, 0.45], ["hp_pencil", "w3", 0.45]]),
    # 40 은결: 틀려도... 괜찮은 거지?
    B(HALL, dict({"da": [DA_EU[0], DA_EU[1], DA_EU[2]]}, **hplace("eu")), look="hp_class_bright",
      do=hseated("eu") + [pose("eu", EU_UP, 0.0, keep=True), fc("eu", "smile"), fc("da", "smile"), dict(who="da", do="nod", at="w1")],
      props=HDESK_PAPERS,
      shots=[sh(0, "eu", "close", "chest", 195, el=6, fov=46, **W), sh("w1", ["eu", "da"], "medium", "chest", 180, el=8, fov=54, **W)]),
    # 41 그날 은결은 처음으로, 웃으면서 시험을 끝냈다
    B(HALL, dict({"da": [DA_EU[0], DA_EU[1], DA_EU[2]]}, **hplace(*HKIDS_NO_DA)), look="hp_class_bright",
      do=hseated(*HKIDS_NO_DA) + [pose(k, SIT_UP, -1.0, keep=True) for k in HKIDS_NO_DA] + [fc(k, "smile") for k in HKIDS_NO_DA] +
         [fc("eu", "laugh", "w2"), pose("eu", LAUGH, "w3"), fc("da", "laugh")],
      props=HDESK_PAPERS,
      shots=[sh(0, ["eu", "da"], "medium", "chest", 180, el=8, fov=56, move="pull", amount=0.2, **W)],
      sfx=[["hp_bell", "w4", 0.3]]),
    # 42 그날 이후, 우리 학교에서 머리 위 숫자가 사라졌다 (노을 운동장)
    B(FIELD, {"da": [-2.0, 4.0, 0], "so": [2.0, 4.0, 0], "k0": [-8.0, -4.0, 30], "k1": [-5.0, -6.0, 300], "k2": [6.0, -3.0, 210], "k3": [9.0, -5.0, 150]},
      look="hp_field",
      do=[fc("da", "laugh"), fc("so", "laugh"), walk("da", -2.0, 8.0, 0.2), walk("so", 2.0, 8.0, 0.3)] + [fc(k, "laugh") for k in ("k0", "k1", "k2", "k3")] +
         [pose("k0", CHEER, "w2"), pose("k2", WAVE_SMALL, "w3")],
      shots=[sh(0, ["da", "so"], "wide", "chest", 0, el=6, fov=64, follow=True, **W)],
      sfx=[["hp_bell", 0.3, 0.25]]),
    # 43 은결: 야, 다온. 다음 시험... 같이 공부할래?
    B(FIELD, {"eu": [1.2, 4.0, 270], "da": [-1.4, 4.0, 90]}, look="hp_field",
      do=[fc("eu", "smile"), hold("eu", "test_paper", 0), pose("eu", OFFER, "w2"), fc("da", "awe"), fc("da", "laugh", "w4")],
      shots=[sh(0, "eu", "close", "chest", 0, el=2, fov=46), sh("w3", ["eu", "da"], "medium", "chest", 0, el=4, fov=54, **W)]),
    # 44 그런데 딱 한 사람, 내 머리 위에만 숫자가 다시 떴다
    B(FIELD, {"da": [-1.4, 4.0, 0], "eu": [1.2, 4.0, 300]}, look="hp_field",
      do=[fc("da", "smile"), dict(who="da", do="look", nod=-24, at="w6"), fc("da", "shock", "w9"), fc("eu", "shock", "w9")],
      props=[bar("hp_bar_inf", -1.4, 4.0, BZ, name="inf", show="w9")],
      fx=[spark("w9", -1.4, 4.0, BZ, n=7, area=1.8)],
      shots=[sh(0, "da", "medium", "chest", 0, el=4, fov=52, move="push", amount=0.12), sh("w8", "da", "medium", "chest", 0, el=-8, fov=56)],
      sfx=[["hp_sting", "w6", 0.35], ["hp_infinity", "w9", 0.6]]),
    # 45 소리: 다온아, 네 체력... 무한대야?!
    B(FIELD, {"so": [2.6, 6.0, 230], "da": [-1.4, 4.0, 0]}, look="hp_field",
      do=[fc("so", "shock"), pose("so", POINT, 0.2), fc("so", "awe", "w2")],
      props=[bar("hp_bar_inf", -1.4, 4.0, BZ, name="inf")],
      shots=[sh(0, "so", "close", "chest", 0, el=4, fov=46)]),
    # 46 꼴찌의 체력은 0이 아니었다. 처음부터, 끝이 없었던 거다
    B(FIELD, {"da": [-1.4, 4.0, 0], "so": [2.6, 6.0, 230], "eu": [1.6, 2.0, 300]}, look="hp_field",
      do=[fc("da", "laugh"), pose("da", CHEER, "w4"), fc("so", "laugh"), fc("eu", "smile")],
      props=[bar("hp_bar_inf", -1.4, 4.0, BZ, name="inf")],
      fx=[spark("w4", -1.4, 4.0, BZ + 0.5, n=8, area=2.4)],
      shots=[sh(0, "da", "medium", "chest", -30, el=-6, fov=52, move="push", amount=0.15), sh("w4", ["da", "so", "eu"], "wide", "chest", 0, el=4, fov=62, **W)],
      sfx=[["hp_infinity", "w4", 0.35]]),
    # 47 그러니 숫자에 쓰러지지 마. 너는 점수보다, 훨씬 크니까 (카메라를 보고 웃는 다온, 노을 운동장)
    B(FIELD, {"da": [0.0, 4.0, 0], "so": [3.0, 3.0, 330], "eu": [-3.0, 3.0, 30]}, look="hp_field",
      do=[fc("da", "smile"), pose("da", WAVE_SMALL, "w3"), fc("so", "smile"), fc("eu", "smile")],
      props=[bar("hp_bar_inf", 0.0, 4.0, BZ, name="inf")],
      shots=[sh(0, "da", "close", "chest", 0, el=2, fov=44), sh("w3", ["da", "so", "eu"], "wide", "chest", 0, el=-4, fov=66, move="pull", amount=0.2, **W)]),
]
assert len(BEATS) == 48, len(BEATS)

# ------------------------------------------------------------------ 음악·목소리
MUSIC_DIR = "/mnt/project-files/20편_성적이_체력인_학교/music/"
MUSIC = [(0, "1_학교_whimsical_pizzicato.wav", 0.0, 0.0),
         (7, "2_쪽지시험_anxious_pizzicato.wav", 0.0, -1.0),
         (13, "3_위기_eerie_cinematic.wav", 0.0, 0.0),
         (21, "4_막아서기_intense_cinematic.wav", 0.0, 0.0),
         (28, "5_비밀_reflective_piano.wav", 0.0, 0.0),
         (33, "6_반격_epic_triumph.wav", 0.0, 0.0),
         (42, "7_엔딩_hopeful_kalimba.wav", 0.0, 0.0)]
def fx_voice(x, spk):
    """게임 시스템 음성(sys): 아주 짧은 겹침 두 번 (맑은 울림)."""
    def rate(y, r):
        n = int(len(y) / r)
        return np.interp(np.linspace(0, len(y) - 1, n), np.arange(len(y)), y).astype(np.float32)
    if spk != "sys":
        return x
    y = x.copy()
    out = np.zeros(len(y) + int(0.05 * SR), np.float32)
    out[:len(y)] += y
    for d, g in ((0.012, 0.45), (0.025, 0.2)):
        s = int(d * SR)
        out[s:s + len(y)] += y * g
    return out / (np.abs(out).max() + 1e-6) * 0.9


def music_bed(subs, total, out):
    starts = [max(0.0, subs[line]["t0"] - 0.8) if line else 0.0 for (line, _, _, _) in MUSIC] + [total]
    bed = np.zeros(int(total * SR) + SR * 2, np.float32)
    fade = int(1.5 * SR)
    for k, (_, f, off, db) in enumerate(MUSIC):
        seg = starts[k + 1] - starts[k] + 1.5
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(off), "-t", str(seg), "-i", MUSIC_DIR + f, "-f", "f32le",
                              "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).copy()
        rms = np.sqrt(np.mean(x[: int(min(len(x), 30 * SR))] ** 2)) + 1e-6       # 곡마다 크기를 맞춤
        x = x / rms * 0.08 * 10 ** (db / 20)
        n = int(seg * SR)
        if len(x) < n:                                   # 짧은 곡은 처음부터 다시 (겹쳐서 이음)
            reps = [x]
            while sum(len(r) for r in reps) < n:
                reps.append(x)
            x = np.concatenate(reps)
        x = x[:n]
        if k:
            x[:fade] *= np.linspace(0, 1, fade)
        x[-fade:] *= np.linspace(1, 0, fade)
        s0 = int(starts[k] * SR)
        bed[s0:s0 + len(x)] += x[: len(bed) - s0]
    bed = bed[: int(total * SR)]
    bed = np.clip(bed, -0.98, 0.98)
    bed = bed / (np.abs(bed).max() + 1e-6) * 0.5
    sf.write(out, bed, SR, subtype="PCM_16")



# ------------------------------------------------------------------ 표정: 일반 이름 -> 20편 표정 (hp_<인물>_<표정>)
FACE_DIR = "/home/user/eng/assets/generated/faces"
GEN = {"shock": "shock", "terror": "fear", "kg_fear": "fear", "worried": "worried", "kg_worry": "worried", "sus": "cold",
       "happy": "smile", "joy": "cheer", "kg_cheer": "cheer", "kg_wink": "smile", "neutral": "neutral", "pain": "pain",
       "teary": "teary", "cry": "cry", "sleep": "sleep", "angry": "grit", "kg_rage": "scream", "kg_sobangry": "grit",
       "kg_determined": "determined", "kg_battlecry": "scream", "kg_stunned": "awe", "smug": "smug", "kg_smirk": "smug",
       "kg_sneer": "cold", "kg_regret": "ashamed", "wz_kid_awe": "awe", "wz_elder_smile": "smile", "wz_elder_shock": "shock",
       "wz_elder_awe": "awe", "scream": "scream"}
FALLBACK = {"cheer": ["laugh", "smile", "proud"], "pain": ["struggle", "fear"], "teary": ["calm_sad", "worried"], "cry": ["teary", "calm_sad"],
            "smug": ["proud", "laugh", "smile"], "grit": ["determined", "struggle"], "scream": ["shock", "grit"], "awe": ["shock", "smile"],
            "ashamed": ["calm_sad", "worried"], "cold": ["neutral"], "determined": ["grit", "proud"], "sleep": ["neutral"],
            "fear": ["worried", "shock"], "laugh": ["smile"], "smile": ["proud", "neutral"]}
WHO = {"da": "daon", "eu": "eun", "so": "sori", "te": "teacher"}


def _have(n):
    return os.path.exists(os.path.join(FACE_DIR, n + ".png")) or any(f.startswith(n + ".") for f in os.listdir(FACE_DIR))


def sp_face(who, f):
    if not f or f.startswith("hp_"):
        return f
    base = WHO.get(who, "extra")
    e = GEN.get(f, f)
    for c in [e] + FALLBACK.get(e, []) + ["neutral"]:
        if _have("hp_%s_%s" % (base, c)):
            return "hp_%s_%s" % (base, c)
    return f


def map_faces(beats):
    for b in beats:
        for d in b["do"]:
            if "face" in d:
                d["face"] = sp_face(d["who"], d["face"])


SEAT_LEG = 98.0      # 의자에 앉은 다리 swing (sit.py 결과): 상체 pose 가 다리를 펴서 일어서 버리지 않게 유지


def seat_legs(beats):
    """의자에 앉은 사람의 pose 에 다리 키를 넣음 (act._legs_comp 가 torso.pitch 만큼 다리를 펴서 몸이 뜨는 것 방지).
    stand 이후의 pose 는 건드리지 않음."""
    for b in beats:
        seated = {d["who"]: True for d in b["do"] if d.get("do") == "sit" and d.get("on") not in (None, "floor")}
        stand_at = {d["who"] for d in b["do"] if d.get("do") == "stand"}
        for d in b["do"]:
            w = d.get("who")
            if d.get("do") == "pose" and w in seated and w not in stand_at and isinstance(d.get("pose"), dict):
                p = dict(d["pose"])
                if not any(k.startswith(("lleg", "rleg")) for k in p):
                    tp = p.get("torso.pitch", 0.0)
                    p["lleg.swing"] = p["rleg.swing"] = SEAT_LEG + tp
                d["pose"] = p


def main():
    eng, vdir = sys.argv[1], sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else "hp_school"
    clip = os.path.join(eng, "bounce", "clips", name)
    os.makedirs(os.path.join(clip, "audio"), exist_ok=True)
    wavs = []
    for i, L in enumerate(LINES):
        x, sr = sf.read(os.path.join(vdir, "line_%02d.wav" % i), dtype="float32")
        if x.ndim > 1:
            x = x.mean(1)
        if sr != SR:
            n = int(len(x) * SR / sr)
            x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
        x = fx_voice(x, L["spk"])
        g = sum(GAIN.get(t, 0.0) for t in L["tag"].split())
        wavs.append(x * 10 ** (g / 20))
    speech = sum(len(w) for w in wavs) / SR
    lead, tail = 0.6, 2.6
    want = [0.3 + sum(PAUSE.get(t, 0.0) for t in LINES[i]["tag"].split()) for i in range(1, len(LINES))]
    scale = (TOTAL - speech - lead - tail) / sum(want)
    gaps = [w * scale for w in want]
    vo = np.zeros(int(TOTAL * SR), np.float32)
    words, times, subs = [], [], []
    t = lead
    for i, (L, w) in enumerate(zip(LINES, wavs)):
        if i:
            t += gaps[i - 1]
        s = int(t * SR)
        vo[s:s + len(w)] += w[: len(vo) - s]
        d = len(w) / SR
        if L["spk"] == "sys":
            d -= 0.05                                       # 메아리 꼬리는 자막 길이에서 뺌
        ws = L["tts"].split()
        lens = np.array([len(x) + 1.0 for x in ws])
        edges = np.concatenate([[0], np.cumsum(lens)]) / lens.sum() * d
        for k, x in enumerate(ws):
            words.append(x)
            times.append([round(t + edges[k], 3), round(t + edges[k + 1], 3)])
        subs.append(dict(i=i, t0=round(t, 3), t1=round(t + d, 3), text=L.get("cap", L["tts"]), spk=L["spk"],
                         cctv=bool(BEATS[i].get("cctv"))))
        t += len(w) / SR
    sf.write(os.path.join(clip, "audio", "vo.wav"), vo, SR, subtype="PCM_16")
    json.dump(dict(words=words, times=times, duration=TOTAL), open(os.path.join(clip, "timings.json"), "w"),
              ensure_ascii=False)
    json.dump(dict(words=[], times=[]), open(os.path.join(clip, "captions.json"), "w"))
    json.dump(dict(title=list(TITLE), subs=subs), open(os.path.join(clip, "subs.json"), "w"), ensure_ascii=False, indent=1)
    beats = [dict({k: v for k, v in b.items() if k != "cctv"}, text=L["tts"]) for L, b in zip(LINES, BEATS)]
    seat_legs(beats)
    map_faces(beats)
    json.dump(dict(cast=CAST_MAP, beats=beats), open(os.path.join(clip, "plan.json"), "w"), ensure_ascii=False, indent=1)
    story = os.path.join(clip, "story.py")
    open(story, "w").write("import os, sys\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "
                           "\"..\", \"..\", \"tools\"))\nimport plan_story\nFPS, SEGMENTS, frames_of, build = "
                           "plan_story.load(os.path.dirname(os.path.abspath(__file__)))\n")
    music_bed(subs, TOTAL, os.path.join(clip, "audio", "music.wav"))
    print(json.dumps(dict(clip=clip, speech=round(speech, 1), gaps=round(sum(gaps), 1), end=round(t, 1), beats=len(beats),
                          cast=len(CAST_MAP))))


if __name__ == "__main__":
    main()
