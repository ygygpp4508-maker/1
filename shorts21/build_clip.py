# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (21편): "매일 아침 직업이 바뀌는 마을, 오늘 내 카드는 '왕'이었다".

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- 내레이션: tts.py 줄별 wav 를 감정 태그(쉼/음량)로 이어 붙여 TOTAL 초(2분 45초)로 맞춤
- 게임 시스템 음성(sys): 살짝 겹친 맑은 울림
- 자막: 엔진 자막은 끄고 subs.json 으로 overlay.py 에서 아래 자막 하나 (3편 스타일 테두리)
- 인물: 직접 만든 hp_ 캐릭터 (머릿결 헤어 + 현실감 표정), 넘어짐/눕기 바닥 효과 없음
- 음악: 10편부터 장면마다 곡을 바꿈 (CC0 곡 7개, 줄 번호에서 1.5초 겹치며 넘어감)
"""
import json
import math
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

CAST_MAP = {"ta": "jb_taeo", "tk": "jb_taeo_king", "ts": "jb_taeo_king_sit", "ki": "jb_king", "kr": "jb_king_robe", "mi": "jb_miru", "re": "jb_ren",
            "sa": "jb_sage", "ba": "jb_baker", "t0": "jb_town0", "t1": "jb_town1", "t2": "jb_town2", "t3": "jb_town3",
            "t4": "jb_town4", "t5": "jb_town5"}
SQ, TW, TH = "jb_square", "jb_tower_in", "jb_throne"
W = dict(world_az=True)
CK, CA = 6.5, 7.4                     # 머리 위 카드 가운데 높이: 아이 / 어른
CS = 0.6                              # 카드 크기 (폭 1.6 x 높이 2.2 의 0.6배)
KIDS = ("ta", "tk", "ts", "mi", "re")
CLOCK = mk("clockface", 0.0, -23.0, 24.0, 9.0, 9.0)
GEARS = mk("gears", 0.0, -7.0, 13.0, 16.0, 14.0)
GEAR_C = mk("gearC", 5.76, -7.0, 20.68, 7.2, 7.2)
GEAR_B = mk("gearB", -5.67, -7.0, 6.02, 6.0, 6.0)
MESH_AC = (3.6, -6.6, 17.8)
MESH_AB = mk("meshAB", -3.78, -7.0, 8.35, 4.0, 4.0)

CLIMB = {"arms.swing": (165, 150), "arms.raise": (10, 10), "head.nod": -20, "lleg.swing": 30, "rleg.swing": -10}
PUSH_G = {"arms.swing": (92, 92), "arms.raise": (-6, -6), "torso.pitch": 20, "lleg.swing": 26, "rleg.swing": -20, "head.nod": -4}
SCRATCH = {"rarm.swing": 150, "rarm.raise": -36, "head.tilt": 12, "larm.swing": 10}
PLEAD = {"torso.pitch": 24, "head.nod": -12, "arms.swing": (70, 70), "arms.raise": (-20, -20)}
CRADLE = {"arms.swing": (70, 70), "arms.raise": (-22, -22), "head.nod": 18, "torso.pitch": 6}
SWEEP_HI = {"rarm.swing": 165, "rarm.raise": -10, "larm.swing": 150, "larm.raise": -10, "head.nod": -22, "torso.pitch": -6}
SWEEP_HI2 = {"rarm.swing": 150, "rarm.raise": 14, "larm.swing": 135, "larm.raise": 14, "head.nod": -22, "torso.pitch": -4, "torso.twist": 14}
SWEEP = {"arms.swing": (60, 60), "arms.raise": (-14, -14), "torso.pitch": 22, "head.nod": 16}


def card(kind, x, y, z, name=None, show=None, hide=None, **kw):
    kw.setdefault("scale", CS)
    kw.setdefault("face_cam", True)
    return panel(kind, x, y + 0.1, z, name=name or kind, show=show, hide=hide, **kw)


def cz(who):
    return CK if who in KIDS else CA


def cards(place, kinds, show=None):
    """place 의 사람들 머리 위에 카드 (kinds: who -> card kind)."""
    return [card(k, place[w][0], place[w][1], cz(w), name="c_" + w, show=show) for w, k in kinds.items()]


def falls(place, kinds, at=0.0, step=0.35, **kw):
    """카드가 위에서 살랑이며 내려와 머리 위에 멈춤 (2초): card_fall_<직업>."""
    out = []
    for n, (w, k) in enumerate(kinds.items()):
        out.append(card("card_fall_" + k, place[w][0], place[w][1], cz(w), name="f_" + w, delay=at + n * step, **kw))
    return out


def fall_sfx(at=0.0, n=1, step=0.35, gain=0.35):
    s = []
    for k in range(n):
        s.append(["jb_card_fall", at + k * step if isinstance(at, (int, float)) else at, gain])
    s.append(["jb_card_ding", (at + 1.75 + (n - 1) * step) if isinstance(at, (int, float)) else at, 0.4])
    return s


def kids_in(set_, look, place, **kw):
    return B(set_, place, look=look, **kw)


# 광장 자리
SQP = {"ta": [0.0, 0.0, 0], "re": [3.4, 1.6, 330], "mi": [-3.2, 1.4, 20], "ba": [-5.2, -2.6, 30], "t0": [5.4, -3.0, 330],
       "t1": [-7.0, 0.6, 40], "t2": [7.0, 0.4, 320], "t3": [-2.8, -5.0, 10], "t4": [2.8, -5.4, 350], "kr": [0.4, -7.6, 0]}


def sqp(*who, **over):
    d = {w: list(SQP[w]) for w in who}
    d.update({k: list(v) for k, v in over.items()})
    return d


BEATS = [
    # 0 우리 마을에선, 매일 아침 직업이 바뀐다 (시계탑 광장 아침, 태오가 걸어 들어옴)
    B(SQ, dict(sqp("t0", "t1", "t2", "t3", "ba"), ta=[2.0, 9.0, 180]), look="jb_morning",
      do=[walk("ta", 0.0, 2.0, 0), dict(who="ta", do="turn", yaw=0, at="w3"), fc("ta", "smile"), fc("t0", "smile"), fc("t1", "neutral"),
          fc("t2", "smile"), fc("t3", "neutral"), fc("ba", "smile")],
      shots=[sh(0, ["t0", "t1", "t2", "ta"], "wide", "high", 0, el=14, fov=70, move="push", amount=0.12, **W)],
      sfx=[["jb_tick", 0.0, 0.18]]),
    # 1 아침 종이 울리면, 머리 위로 오늘의 직업 카드가 떨어진다
    B(SQ, sqp("t0", "t1", "t2", "t3", "t4", "ba"), look="jb_morning",
      do=[pose(w, LOOK_UP, "w1") for w in ("t0", "t1", "t2", "t3", "t4", "ba")] + [fc(w, "awe", "w2") for w in ("t0", "t1", "t2", "ba")],
      props=falls(SQP, {"t0": "knight", "t1": "shepherd", "t2": "smith", "ba": "knight"}, at=1.4, step=0.3),
      shots=[sh(0, CLOCK, "medium", "chest", 0, el=-18, fov=50), sh("w3", ["t0", "t2"], "medium", "chest", -10, el=4, fov=60, **W)],
      sfx=[["jb_bell", 0.0, 0.5]] + fall_sfx(1.4, 4, 0.3)),
    # 2 어제의 빵집 주인이 오늘은 기사가 되고, 어제의 기사는 양치기가 된다
    B(SQ, dict(sqp("ba"), t1=[3.0, 1.0, 340]), look="jb_morning",
      do=[fc("ba", "shock"), pose("ba", SHRUG, "w2"), fc("ba", "smile", "w4"), fc("t1", "worried"), pose("t1", SCRATCH, "w4")],
      props=cards(dict(ba=SQP["ba"], t1=[3.0, 1.0]), {"ba": "card_knight", "t1": "card_shepherd"}) + [P("sheep", 5.0, 2.4, 0.0, yaw=320)],
      shots=[sh(0, "ba", "medium", "chest", -30, el=4, fov=54), sh("w3", ["t1"], "medium", "chest", -10, el=6, fov=62)],
      sfx=[["jb_sheep_bell", "w4", 0.4]]),
    # 3 나는 태오. 지금까지 뽑은 직업이, 365개다
    B(SQ, sqp("ta"), look="jb_morning",
      do=[fc("ta", "smile"), pose("ta", WAVE_SMALL, "w0+0.2"), fc("ta", "proud", "w3"), pose("ta", SHRUG, "w3")],
      props=[panel("text_365", 1.2, 0.4, 5.6, name="n365", show="w4", scale=0.8)],
      shots=[sh(0, "ta", "close", "chest", 0, el=2, fov=44), sh("w3", "ta", "medium", "chest", -15, el=4, fov=54, move="pull", amount=0.15)],
      sfx=[["ding", "w4", 0.4]]),
    # 4 렌: 어제는 양치기, 그제는 빵집. 넌 잘하는 게 하나도 없잖아
    B(SQ, {"re": [1.6, -1.0, 340], "ta": [-1.8, 2.4, 160], "t3": [4.4, -2.6, 330]}, look="jb_morning",
      do=[fc("re", "smug"), pose("re", ARMS_X, 0.1, keep=True), fc("re", "laugh", "w4"), pose("re", POINT, "w4"), fc("t3", "laugh"),
          fc("ta", "neutral")],
      shots=[sh(0, "re", "medium", "chest", 20, el=-4, fov=52, move="push", amount=0.12), sh("w4", ["re", "ta"], "medium", "chest", 40, el=4, fov=58)]),
    # 5 맞는 말이었다. 같은 직업이 두 번 나온 적이 없으니까
    B(SQ, sqp("ta"), look="jb_morning",
      do=[fc("ta", "calm_sad"), pose("ta", SHRUG, "w1"), fc("ta", "smile", "w3")],
      shots=[sh(0, "ta", "medium", "chest", 25, el=4, fov=52, move="pull", amount=0.15)]),
    # 6 그런데 그날 아침, 내 카드에 적힌 글자는
    B(SQ, sqp("ta", "re", "mi"), look="jb_morning",
      do=[pose("ta", LOOK_UP, "w1"), fc("ta", "awe", "w1"), fc("re", "neutral"), fc("mi", "worried"), pose("mi", LOOK_UP, "w2")],
      props=falls(SQP, {"ta": "king"}, at=0.6, scale=0.85),
      shots=[sh(0, "ta", "medium", "low", 0, el=-20, fov=56, move="push", amount=0.12)],
      sfx=[["jb_card_fall", 0.6, 0.4], ["jb_tick", 0.2, 0.2]]),
    # 7 왕이었다
    B(SQ, sqp("ta"), look="jb_morning",
      do=[fc("ta", "shock"), pose("ta", SCARED, 0.1)],
      props=[card("card_king", 0.0, 0.0, CK, name="ck")],
      fx=[spark(0.1, 0.0, 0.0, CK, n=8, area=1.6)],
      shots=[sh(0, "ta", "close", "chest", 0, el=-8, fov=46)],
      sfx=[["jb_card_king", 0.0, 0.55]]),
    # 8 마을 사람: 왕이라고?! 저 꼬마가?
    B(SQ, dict(sqp("ta", "re", "mi", "ba", "t0", "t1", "t2")), look="jb_morning",
      do=[fc(w, "shock") for w in ("re", "mi", "ba", "t0", "t1", "t2")] + [pose("t0", POINT, "w1"), pose("ba", SCARED, "w0"),
          pose("re", SCRATCH, "w2"), fc("ta", "worried")],
      props=[card("card_king", 0.0, 0.0, CK, name="ck")],
      shots=[sh(0, ["ta", "re", "mi", "ba", "t0"], "wide", "chest", 0, el=8, fov=68, move="push", amount=0.1, **W)],
      sfx=[["jb_sting", 0.0, 0.4]]),
    # 9 그리고 진짜 왕의 카드엔, 청소부라고 적혀 있었다 (왕 머리 위로 청소부 카드)
    B(SQ, {"kr": [0.0, -2.0, 0], "sa": [-3.4, -3.2, 20], "t3": [3.6, -2.8, 340]}, look="jb_morning",
      do=[fc("kr", "neutral"), pose("kr", LOOK_UP, "w1"), fc("kr", "awe", "w4"), fc("sa", "shock", "w4"), pose("sa", SCARED, "w4"),
          fc("t3", "shock", "w4")],
      props=falls({"kr": [0.0, -2.0]}, {"kr": "cleaner"}, at=0.3),
      shots=[sh(0, "kr", "medium", "chest", 0, el=-6, fov=52), sh("w4", ["kr", "sa", "t3"], "medium", "chest", 10, el=4, fov=60)],
      sfx=fall_sfx(0.3) + [["jb_sting", "w4", 0.35]]),
    # 10 왕: 허허, 오늘은 빗자루로구나. 잘 부탁하네, 꼬마 임금님 (청소부 차림 왕, 망토 입은 태오)
    B(SQ, {"ki": [1.8, -0.6, 300], "tk": [-1.8, 0.6, 60]}, look="jb_morning",
      do=[hold("ki", "broom", 0), fc("ki", "laugh"), fc("ki", "smile", "w3"), pose("ki", BOW, "w4"), fc("tk", "worried"), fc("tk", "awe", "w4")],
      props=[card("card_cleaner", 1.8, -0.6, CA + 0.1, name="cc"), card("card_king", -1.8, 0.6, CK, name="ck")],
      shots=[sh(0, "ki", "medium", "chest", -20, el=2, fov=50), sh("w4", ["ki", "tk"], "medium", "chest", 0, el=4, fov=56, **W)],
      sfx=[["jb_broom", 0.3, 0.3]]),
    # 11 사람들은 웃었다. 하루짜리 왕이라고 (왕좌에 앉은 꼬마 왕, 웃는 사람들)
    B(TH, {"ts": [0.0, -10.0, 0], "re": [-3.4, -4.0, 160], "t0": [3.4, -4.4, 200], "t1": [-4.6, -0.6, 150], "t2": [4.6, -0.8, 210],
           "sa": [5.6, -9.6, 250]}, look="jb_noon",
      do=[dict(who="ts", do="sit", on="throne", at=-1.5), fc("ts", "worried")] + [fc(w, "laugh") for w in ("re", "t0", "t1", "t2")] +
         [pose("re", LAUGH, "w0"), pose("t0", POINT, "w1"), pose("t1", LAUGH, "w2"), fc("sa", "smug")],
      shots=[sh(0, ["re", "t0", "ts"], "wide", "chest", 55, el=12, fov=66, **W), sh("w2", "ts", "medium", "chest", 0, el=6, fov=52)]),
    # 12 그날이 가장 긴 하루가 될 줄은, 아무도 몰랐다
    B(TH, {"ts": [0.0, -10.0, 0]}, look="jb_noon",
      do=[dict(who="ts", do="sit", on="throne", at=-1.5), fc("ts", "calm_sad"), fc("ts", "worried", "w2")],
      shots=[sh(0, "ts", "medium", "chest", 0, el=8, fov=50, move="pull", amount=0.35)],
      sfx=[["jb_tick", 0.0, 0.25]]),
    # 13 정오, 광장의 큰 시계가 멈췄다
    B(SQ, sqp("t0", "t1", "t2", "t3", "ba"), look="jb_noon",
      do=[pose(w, LOOK_UP, "w2") for w in ("t0", "t1", "t2", "t3", "ba")] + [fc(w, "shock", "w3") for w in ("t0", "t1", "t2", "ba")],
      shots=[sh(0, CLOCK, "medium", "chest", 0, el=-16, fov=46, move="push", amount=0.15), sh("w3", ["t0", "t1", "t2", "ba"], "wide", "low", 0, el=-10, fov=66, **W)],
      sfx=[["jb_tick", 0.0, 0.3], ["jb_clock_stop", 0.0, 0.6]]),
    # 14 재상: 큰일입니다! 자정까지 시계가 멈추면, 오늘 직업이 영원히 굳어 버립니다!
    B(SQ, {"sa": [3.0, -6.0, 200], "tk": [-1.4, 1.0, 20], "ki": [-4.4, -0.6, 30]}, look="jb_noon",
      do=[run("sa", 0.8, -1.0, 0), fc("sa", "fear"), pose("sa", SHOUT, "w2"), fc("tk", "shock", "w1"), fc("ki", "worried", "w5"), hold("ki", "broom", 0)],
      props=[card("card_sage", 0.8, -1.0, CA, name="cs", show="w1"), card("card_king", -1.4, 1.0, CK, name="ck")],
      shots=[sh(0, ["sa", "tk"], "medium", "chest", 0, el=4, fov=60, **W), sh("w4", ["sa", "tk"], "medium", "chest", -20, el=4, fov=56, **W)],
      sfx=[["jb_rush", 0.0, 0.25], ["jb_sting", "w5", 0.4]]),
    # 15 빵집 주인은 영원히 기사로, 왕은 영원히 청소부로
    B(SQ, {"ba": [-2.0, 0.0, 20], "ki": [2.4, -0.4, 340]}, look="jb_noon",
      do=[fc("ba", "worried"), pose("ba", SCRATCH, "w1"), hold("ki", "broom", 0), fc("ki", "calm_sad", "w3")],
      props=[card("card_knight", -2.0, 0.0, CA, name="cb"), card("card_cleaner", 2.4, -0.4, CA + 0.1, name="cc")],
      shots=[sh(0, "ba", "medium", "chest", -30, el=4, fov=52), sh("w3", "ki", "medium", "chest", -15, el=4, fov=52, move="push", amount=0.1)]),
    # 16 그리고 나는, 영원히 아무것도 모르는 왕으로
    B(SQ, {"tk": [0.0, 0.0, 0]}, look="jb_noon",
      do=[fc("tk", "fear"), pose("tk", SAD, "w2")],
      props=[card("card_king", 0.0, 0.0, CK, name="ck")],
      shots=[sh(0, "tk", "close", "chest", 0, el=4, fov=44, move="push", amount=0.18)],
      sfx=[["jb_sting", "w3", 0.3]]),
    # 17 사람들이 시계탑으로 몰려갔지만, 아무도 고칠 줄 몰랐다 (탑 안)
    B(TW, {"t0": [-3.0, 8.0, 180], "t1": [2.0, 8.4, 180], "t2": [4.6, 7.6, 180], "ba": [-5.0, 8.6, 180], "t3": [0.0, 8.8, 180]}, look="jb_tower_dim",
      do=[run("t0", -4.0, -1.0, 0), run("t1", 1.0, -2.0, 0.15), run("t2", 4.6, 0.0, 0.3), run("ba", -6.8, 2.0, 0.2), run("t3", -0.6, 1.4, 0.4)] +
         [pose("t0", SCRATCH, "w4"), pose("t1", LOOK_UP, "w4"), pose("t2", SHRUG, "w5"), pose("ba", SCRATCH, "w5")] +
         [fc(w, "worried", "w4") for w in ("t0", "t1", "t2", "ba", "t3")],
      shots=[sh(0, GEARS, "wide", "chest", 0, el=4, fov=72), sh(1.3, ["t0", "t1", "t2", "ba", "t3"], "wide", "chest", 180, el=6, fov=68, follow=True, **W)],
      sfx=[["jb_rush", 0.0, 0.4]]),
    # 18 렌: 난 오늘 목수인데, 망치를 처음 잡아 봐!
    B(TW, {"re": [-4.6, -2.4, 10]}, look="jb_tower_dim",
      do=[hold("re", "hammer", 0), fc("re", "worried"), pose("re", HAMMER_UP, "w2"), pose("re", dict(HAMMER_DN, **{"head.nod": 0}), "w3"), fc("re", "pain", "w3+0.2"),
          pose("re", dict(FLINCH, **{"head.nod": -2}), "w4")],
      props=[card("card_carpenter", -4.6, -2.4, CK, name="cr")],
      shots=[sh(0, "re", "medium", "chest", 20, el=2, fov=52)],
      sfx=[["jb_hammer", "w3", 0.5]]),
    # 20 해가 지기 시작했다. 톱니바퀴는 꿈쩍도 하지 않았다 (노을빛 탑 안, 톱니를 밀어 보는 사람들)
    B(TW, {"t0": [-6.4, -2.6, 180], "ba": [-4.6, -2.8, 180], "t3": [5.6, -2.8, 180], "t1": [3.6, -2.6, 180]}, look="jb_tower_dim",
      do=[pose(w, PUSH_G, 0.2, keep=True) for w in ("t0", "ba", "t3", "t1")] + [fc(w, "grit") for w in ("t0", "ba", "t3", "t1")] +
         [fc(w, "worried", "w5") for w in ("t0", "ba")],
      shots=[sh(0, GEARS, "wide", "chest", 0, el=2, fov=74, move="pull", amount=0.12), sh("w3", ["t0", "ba", "t3", "t1"], "wide", "high", 0, el=18, fov=70, **W)],
      sfx=[["jb_gear_grind", "w3", 0.45]]),
    # 21 재상: 임금님! 명령을 내려 주십시오!
    B(TW, {"sa": [1.2, -0.4, 140], "tk": [-1.6, 2.8, 20], "t0": [3.6, -1.6, 160], "t1": [-4.6, 1.0, 200]}, look="jb_tower_dim",
      do=[fc("sa", "worried"), pose("sa", PLEAD, "w1"), fc("tk", "shock"), dict(who="t0", do="turn", yaw=150, at=0.2),
          fc("t0", "worried"), fc("t1", "worried")],
      props=[card("card_king", -1.6, 2.8, CK, name="ck")],
      shots=[sh(0, "sa", "medium", "chest", 25, el=2, fov=52), sh("w2", "tk", "medium", "chest", 0, el=2, fov=52)]),
    # 22 태오: 명령이라니... 난 아무것도 제대로 못 하는데
    B(TW, {"tk": [0.0, 2.0, 0]}, look="jb_tower_dim",
      do=[fc("tk", "teary"), pose("tk", dict(SAD, **{"head.nod": 9}), "w2")],
      shots=[sh(0, "tk", "close", "chest", 10, el=4, fov=44, move="push", amount=0.12)]),
    # 23 그때, 빗자루를 든 진짜 왕이 내 옆에 섰다
    B(TW, {"tk": [-1.0, 2.0, 0], "ki": [4.6, 4.0, 250]}, look="jb_tower_dim",
      do=[hold("ki", "broom", 0), walk("ki", 1.9, 2.3, 0.2), dict(who="ki", do="turn", yaw=0, at="w5"), fc("ki", "smile"),
          fc("tk", "teary"), dict(who="tk", do="look", turn=40, at="w4")],
      shots=[sh(0, "tk", "close", "chest", 0, el=2, fov=46), sh("w5", ["tk", "ki"], "medium", "chest", 0, el=4, fov=58, **W)],
      sfx=[["jb_broom", "w2", 0.25]]),
    # 24 왕: 태오야. 왕은 다 잘하는 사람이 아니란다
    B(TW, {"tk": [-1.2, 2.0, 30], "ki": [1.9, 2.3, 330]}, look="jb_tower_dim",
      do=[hold("ki", "broom", 0), fc("ki", "calm_sad"), fc("ki", "smile", "w2"), fc("tk", "worried")],
      shots=[sh(0, "ki", "medium", "chest", -30, el=0, fov=50), sh("w2", ["ki", "tk"], "medium", "chest", 0, el=4, fov=56, **W)]),
    # 25 왕: 누가 무엇을 잘하는지, 알아보는 사람이지
    B(TW, {"tk": [-1.2, 2.0, 30], "ki": [1.9, 2.3, 330]}, look="jb_tower_lit",
      do=[hold("ki", "broom", 0), fc("ki", "smile"), pose("ki", {"larm.swing": 60, "larm.raise": -10, "head.nod": 8}, "w2"), fc("tk", "awe", "w2")],
      shots=[sh(0, "tk", "close", "chest", 20, el=2, fov=46), sh("w2", ["ki", "tk"], "medium", "chest", -20, el=4, fov=54, move="push", amount=0.1, **W)],
      sfx=[["jb_sting", "w2", 0.3]]),
    # 26 그 순간, 내가 해 본 365개의 직업이 떠올랐다 (태오 둘레에 카드들이 하나씩 떠오름)
    B(TW, {"tk": [0.0, 1.0, 0]}, look="jb_tower_lit",
      do=[fc("tk", "awe"), pose("tk", LOOK_UP, "w1")],
      props=[card("card_" + k, 3.0 * math.sin(math.radians(a)), 1.0 - 1.4 * math.cos(math.radians(a)) + 1.4, 3.6 + 1.1 * (n % 2),
                  name="ring%d" % n, show="w1+%.2f" % (0.25 * n)) for n, (k, a) in
             enumerate([("carpenter", -90), ("smith", -55), ("shepherd", -20), ("knight", 20), ("baker", 55), ("cleaner", 90)])],
      fx=[spark("w1", 0.0, 1.0, 4.0, n=8, area=3.0)],
      shots=[sh(0, "tk", "medium", "chest", 0, el=2, fov=70, move="pull", amount=0.15)],
      sfx=[["jb_sparkle", "w1", 0.45]]),
    # 27 나는 모든 일을 하루씩 해 봤다. 그래서 모두의 진짜 솜씨를 안다
    B(TW, {"tk": [0.0, 1.0, 0]}, look="jb_tower_lit",
      do=[fc("tk", "neutral"), fc("tk", "determined", "w4"), pose("tk", FIST, "w5")],
      props=[card("card_" + k, 3.0 * math.sin(math.radians(a)), 1.0 - 1.4 * math.cos(math.radians(a)) + 1.4, 3.6 + 1.1 * (n % 2),
                  name="ring%d" % n, hide="w4") for n, (k, a) in
             enumerate([("carpenter", -90), ("smith", -55), ("shepherd", -20), ("knight", 20), ("baker", 55), ("cleaner", 90)])],
      shots=[sh(0, "tk", "medium", "chest", 30, el=4, fov=56), sh("w4", "tk", "close", "chest", 0, el=0, fov=44)],
      sfx=[["jb_sting", "w4", 0.35]]),
    # 28 태오: 미루! 넌 오늘 양치기지만, 쇠는 네가 제일 잘 다뤄. 톱니를 맡아 줘!
    B(TW, {"tk": [-2.0, 2.4, 60], "mi": [2.6, 1.0, 250]}, look="jb_tower_lit",
      do=[pose("tk", POINT, "w0"), fc("tk", "determined"), hold("mi", "shepherd_staff", 0, "w5"), fc("mi", "shock"), fc("mi", "determined", "w5"),
          dict(who="mi", do="nod", at="w7")],
      props=[card("card_shepherd", 2.6, 1.0, CK, name="cm")],
      shots=[sh(0, "tk", "medium", "chest", -30, el=2, fov=52), sh("w4", "mi", "medium", "chest", 20, el=2, fov=50)]),
    # 29 태오: 렌, 망치 내려놔! 넌 나무 타기 선수잖아. 시곗바늘로 올라가!
    B(TW, {"tk": [-2.0, 2.4, 60], "re": [2.4, 1.2, 250]}, look="jb_tower_lit",
      do=[pose("tk", POINT, "w0"), fc("tk", "determined"), hold("re", "hammer", 0, "w2"), fc("re", "shock"), fc("re", "smug", "w4"),
          run("re", 8.0, -4.8, "w4"), pose("re", CLIMB, "w6+0.4")],
      props=[card("card_carpenter", 2.4, 1.2, CK, name="cr", hide="w4")],
      shots=[sh(0, ["tk", "re"], "medium", "chest", 20, el=4, fov=60, **W), sh("w5", "re", "wide", "chest", 30, el=10, fov=64, **W)],
      sfx=[["jb_climb", "w6+0.4", 0.4]]),
    # 30 태오: 빵집 아저씨! 반죽 기계 기름 좀 주세요!
    B(TW, {"tk": [-2.0, 2.4, 60], "ba": [3.0, 1.6, 250]}, look="jb_tower_lit",
      do=[pose("tk", POINT, "w0"), fc("tk", "smile"), fc("ba", "shock"), hold("ba", "oil_can", "w2"), fc("ba", "laugh", "w3"),
          pose("ba", HOLD_UP, "w3")],
      props=[card("card_knight", 3.0, 1.6, CA, name="cb")],
      shots=[sh(0, "tk", "medium", "chest", -30, el=2, fov=52), sh("w2", ["ba", "tk"], "medium", "chest", 20, el=4, fov=60, **W)],
      sfx=[["jb_oil", "w3", 0.35]]),
    # 31 카드가 아니라 진짜 솜씨대로, 마을 전체가 움직이기 시작했다 (모두가 일함)
    B(TW, {"mi": [-6.0, -3.4, 180], "ba": [4.0, -3.6, 180], "t0": [-2.0, 5.0, 180], "t1": [2.4, 6.0, 180], "t2": [-7.2, 1.4, 160],
           "tk": [0.0, 2.6, 180]}, look="jb_tower_lit",
      do=[hold("mi", "hammer", 0), pose("mi", HAMMER_UP, 0.3), pose("mi", HAMMER_DN, 0.7), pose("mi", HAMMER_UP, 1.1), pose("mi", HAMMER_DN, 1.5),
          pose("mi", HAMMER_UP, 1.9), pose("mi", HAMMER_DN, 2.3), fc("mi", "determined"),
          hold("ba", "oil_can", 0), pose("ba", WORK, 0.3, keep=True), fc("ba", "smile"),
          run("t0", -3.0, -0.6, 0.2), run("t1", 1.6, -0.4, 0.4), fc("t0", "determined"), fc("t1", "smile"), pose("t2", PUSH_G, 0.4, keep=True),
          pose("tk", POINT, "w2")],
      props=[P("gear_spark", -5.7, -5.2, 3.4, name="sp1", delay=0.7), P("gear_spark", -5.7, -5.2, 3.4, name="sp2", delay=1.5),
             P("oil_drip", 4.6, -5.2, 5.0, name="oil", delay=0.4)],
      shots=[sh(0, ["mi", "ba", "t0", "t1"], "wide", "high", 0, el=16, fov=74, move="push", amount=0.1, **W),
             sh("w4", ["mi", "ba"], "wide", "high", 30, el=20, fov=64, **W)],
      sfx=[["jb_hammer", 0.7, 0.4], ["jb_hammer", 1.5, 0.4], ["jb_hammer", 2.3, 0.4], ["jb_rush", 0.2, 0.3], ["jb_gear_turn", "w4", 0.3]]),
    # 33 재상: 이럴 수가... 저 아이가 모두의 솜씨를 알고 있다니
    B(TW, {"sa": [2.4, 4.4, 330], "tk": [-2.2, -0.6, 340], "t0": [-5.0, -2.6, 20]}, look="jb_tower_lit",
      do=[hold("sa", "scroll", 0), fc("sa", "awe"), fc("sa", "smile", "w3"), pose("tk", POINT, "w1"), fc("tk", "determined"), fc("t0", "determined")],
      shots=[sh(0, "sa", "medium", "chest", 10, el=2, fov=50), sh("w3", ["tk", "t0"], "medium", "chest", 20, el=6, fov=60, **W)]),
    # 34 자정까지 남은 시간, 1분 (밤 광장, 시계)
    B(SQ, sqp("t3", "t4", "t1", "t2"), look="jb_night+t_2359+clock_run",
      do=[pose(w, LOOK_UP, 0.2) for w in ("t3", "t4", "t1", "t2")] + [fc(w, "worried") for w in ("t3", "t4", "t1", "t2")],
      props=[panel("text_1min", 0.0, -21.4, 28.6, name="n1", show="w3", scale=1.2)],
      shots=[sh(0, CLOCK, "medium", "chest", 0, el=-10, fov=60, move="hold", amount=0.0)],
      sfx=[["jb_tick", 0.0, 0.45]]),
    # 35 미루: 태오야! 마지막 톱니가 안 맞아!
    B(TW, {"mi": [4.0, -3.0, 200], "tk": [0.6, 2.2, 140]}, look="jb_tower_lit",
      do=[hold("mi", "clock_gear_hand", 0), pose("mi", HOLD_UP, 0.1), fc("mi", "fear"), fc("tk", "shock", "w1")],
      shots=[sh(0, "mi", "medium", "chest", -20, el=2, fov=52), sh("w2", GEAR_C, "medium", "chest", 0, el=-10, fov=56)],
      sfx=[["jb_gear_grind", "w1", 0.5]]),
    # 36 그때 진짜 왕이, 빗자루로 톱니를 쓱쓱 쓸어냈다 (A-B 맞물림 먼지를 머리 위로 든 빗자루로)
    B(TW, {"ki": [-4.6, -3.6, 180], "tk": [4.6, 3.2, 210]}, look="jb_tower_lit",
      do=[hold("ki", "broom", 0), pose("ki", SWEEP_HI, "w2"), pose("ki", SWEEP_HI2, "w3"), pose("ki", SWEEP_HI, "w3+0.4"), pose("ki", SWEEP_HI2, "w4"),
          fc("ki", "determined"), fc("tk", "awe", "w3")],
      props=[P("dust_puff", -3.8, -6.0, 8.0, name="dust", yaw=180, delay="w4")],
      shots=[sh(0, "ki", "medium", "chest", 25, el=6, fov=62, **W), sh("w3", ["ki"], "wide", "chest", -35, el=6, fov=66, **W)],
      sfx=[["jb_broom", "w2", 0.45], ["jb_broom", "w4", 0.45]]),
    # 37 왕: 청소부도, 꽤 쓸모가 있지 않으냐?
    B(TW, {"ki": [-4.0, 0.6, 40], "tk": [-0.6, 2.2, 230]}, look="jb_tower_lit",
      do=[hold("ki", "broom", 0), fc("ki", "laugh"), fc("ki", "smile", "w2"), fc("tk", "laugh", "w3"), pose("tk", LAUGH, "w3")],
      shots=[sh(0, "ki", "medium", "chest", 0, el=2, fov=50), sh("w3", "tk", "medium", "chest", 0, el=2, fov=52)]),
    # 38 철컥. 시계가 다시 돌기 시작했다
    B(TW, {"tk": [0.0, 3.0, 180], "mi": [4.0, 0.0, 200], "ba": [-4.0, 0.4, 160], "t0": [-6.6, 2.2, 150]}, look="jb_tower_lit",
      do=[fc(w, "shock") for w in ("tk", "mi", "ba", "t0")] + [fc(w, "laugh", "w2") for w in ("tk", "mi", "ba", "t0")] +
         [dict(who=w, do="turn", yaw=y, at="w1+0.3") for w, y in (("tk", 10), ("mi", 330), ("ba", 30), ("t0", 40))] +
         [pose("mi", CHEER, "w2"), pose("ba", CHEER, "w2+0.2"), pose("t0", CHEER, "w3")],
      props=[P("gear_spark", 3.6, -6.6, 17.8, name="spC", delay=0.15)],
      fx=[spark(0.2, 3.6, -6.6, 17.8, n=6, area=3.0)],
      shots=[sh(0, GEAR_C, "medium", "chest", 0, el=-8, fov=54), sh("w2", ["tk", "mi", "ba", "t0"], "wide", "chest", -10, el=12, fov=72, **W)],
      sfx=[["jb_clunk", 0.05, 0.7], ["jb_gear_turn", 0.3, 0.5]]),
    # 39 자정의 종이 울렸고, 마을 사람들은 서로를 끌어안았다 (밤 광장 축제)
    B(SQ, dict(sqp("t0", "t1", "t2", "t3", "ba", "re"), tk=[-0.6, 2.0, 90], mi=[1.0, 2.0, 270]), look="jb_midnight",
      do=[dict(who="mi", do="hug", to="tk", at="w3", until="w5"), fc("t0", "laugh"),
          fc("t1", "laugh"), fc("t2", "laugh"), fc("t3", "smile"), fc("ba", "laugh"), fc("re", "laugh"),
          pose("ba", CHEER, "w1"), pose("re", CHEER, "w2"), pose("t1", CHEER, "w3"), pose("t2", CHEER, "w3+0.2")],
      fx=[spark("w1", 0.0, -20.0, 30.0, n=10, area=6.0), spark("w4", 0.0, 2.0, 6.0, n=6, area=2.4)],
      shots=[sh(0, CLOCK, "wide", "chest", 0, el=-10, fov=62), sh("w2", ["tk", "mi", "re", "ba"], "medium", "chest", 0, el=4, fov=60, **W)],
      sfx=[["jb_midnight_bell", 0.0, 0.6], ["jb_cheer_bells", "w2", 0.4]]),
    # 40 다음 날 아침, 다시 카드가 떨어졌다
    B(SQ, sqp("t0", "t1", "t2", "ba", "kr"), look="jb_dawn",
      do=[pose(w, LOOK_UP, "w1") for w in ("t0", "t1", "t2", "ba", "kr")] + [fc(w, "smile", "w2") for w in ("t0", "t1", "t2", "ba", "kr")],
      props=falls(SQP, {"t0": "baker", "t1": "smith", "ba": "baker", "kr": "king"}, at=0.6, step=0.3),
      shots=[sh(0, ["t0", "t1", "t2", "ba"], "wide", "chest", 0, el=10, fov=70, move="push", amount=0.1, **W)],
      sfx=fall_sfx(0.6, 4, 0.3)),
    # 41 그런데 내 카드에는, 아무것도 적혀 있지 않았다
    B(SQ, sqp("ta"), look="jb_dawn",
      do=[pose("ta", LOOK_UP, 0.1), fc("ta", "awe"), fc("ta", "shock", "w3")],
      props=falls(SQP, {"ta": "blank"}, at=0.0),
      shots=[sh(0, "ta", "medium", "low", 0, el=-18, fov=54, move="push", amount=0.12)],
      sfx=fall_sfx(0.0) + [["jb_sting", "w3", 0.35]]),
    # 42 렌: 태오... 네 카드 백지잖아?
    B(SQ, sqp("ta", "re", "mi"), look="jb_dawn",
      do=[fc("re", "shock"), pose("re", POINT, "w1"), fc("mi", "awe"), fc("ta", "worried")],
      props=[card("card_blank", 0.0, 0.0, CK, name="cb"), card("card_carpenter", 3.4, 1.6, CK, name="cr"), card("card_shepherd", -3.2, 1.4, CK, name="cm")],
      shots=[sh(0, "re", "medium", "chest", -20, el=2, fov=52), sh("w2", ["ta", "re", "mi"], "medium", "chest", 0, el=6, fov=60, **W)]),
    # 43 왕: 백지가 아니란다. 시계가 묻는 거야. 무엇이 되고 싶으냐고
    B(SQ, {"ta": [-1.0, 1.0, 40], "kr": [1.6, 0.0, 300]}, look="jb_dawn",
      do=[fc("kr", "smile"), pose("kr", HAND_ON, "w2"), fc("kr", "laugh", "w4"), fc("ta", "awe")],
      props=[card("card_blank", -1.0, 1.0, CK, name="cb"), card("card_king", 1.6, 0.0, CA + 0.1, name="ck")],
      shots=[sh(0, "kr", "medium", "chest", -30, el=2, fov=50), sh("w4", ["kr", "ta"], "medium", "chest", 0, el=4, fov=56, **W)],
      sfx=[["jb_sparkle", "w3", 0.35]]),
    # 44 365개의 직업을 거친 아이에게, 시계는 처음으로 선택을 맡겼다
    B(SQ, sqp("ta"), look="jb_dawn",
      do=[fc("ta", "awe"), pose("ta", HOLD_UP, "w4"), fc("ta", "smile", "w5")],
      props=[card("card_blank_reveal", 0.0, 0.0, CK, name="cb", scale=0.45)],
      fx=[spark("w4", 0.0, 0.0, CK, n=8, area=1.8)],
      shots=[sh(0, ["ta"], "wide", "low", 0, el=-14, fov=64, move="push", amount=0.15), sh("w4", "ta", "close", "chest", 0, el=-4, fov=46)],
      sfx=[["jb_sparkle", "w4", 0.45]]),
    # 45 태오: 그럼 저는, 모두의 솜씨를 알아봐 주는 사람이 될래요
    B(SQ, sqp("ta", "re", "mi"), look="jb_dawn",
      do=[fc("ta", "smile"), pose("ta", FIST, "w4"), fc("ta", "laugh", "w5"), fc("re", "smile", "w5"), fc("mi", "laugh", "w5")],
      props=[card("card_blank", 0.0, 0.0, CK, name="cb")],
      shots=[sh(0, "ta", "close", "chest", 10, el=2, fov=46), sh("w4", ["ta", "re", "mi"], "medium", "chest", 0, el=6, fov=60, **W)]),
    # 46 그날 이후, 우리 마을은 카드보다 서로의 솜씨를 먼저 보게 됐다
    B(SQ, {"ba": [-4.0, -1.6, 70], "t0": [-1.4, -1.0, 280], "mi": [3.6, -0.6, 330], "re": [6.0, -3.0, 300], "t2": [1.4, -4.6, 10]}, look="jb_morning",
      do=[dict(who="ba", do="give", to="t0", item="bread_basket", at="w2"), fc("ba", "laugh"), fc("t0", "smile"), hold("mi", "shepherd_staff", 0),
          fc("mi", "smile"), fc("re", "laugh"), pose("re", WAVE_SMALL, "w4"), fc("t2", "smile")],
      props=[P("sheep", 5.2, 1.0, 0.0, yaw=300), P("bread_basket", -5.0, 0.2, 0.0)],
      shots=[sh(0, ["ba", "t0", "mi", "re"], "wide", "chest", 0, el=10, fov=70, move="push", amount=0.1, **W)],
      sfx=[["jb_sheep_bell", "w5", 0.35]]),
    # 47 아무것도 못 한다던 하루들이, 사실은 전부 연습이었다 (시계탑 앞 세 친구)
    B(SQ, {"ta": [0.0, 2.0, 0], "mi": [-2.6, 2.4, 15], "re": [2.6, 2.4, 345]}, look="jb_dawn",
      do=[fc("ta", "smile"), pose("ta", WAVE_SMALL, "w3"), fc("mi", "smile"), fc("re", "smile")],
      props=[card("card_blank", 0.0, 2.0, CK, name="cb")],
      shots=[sh(0, "ta", "close", "chest", 0, el=2, fov=46), sh("w2", ["ta", "mi", "re"], "medium", "chest", 0, el=-4, fov=62, move="pull", amount=0.2, **W)],
      sfx=[["jb_cheer_bells", "w3", 0.25]]),
]
assert len(BEATS) == 46, len(BEATS)

# 틀잡이 상자를 샷에 쓰면 prop:<name> 으로 바꾸고 소품 목록에 넣음
for _b in BEATS:
    for _s in _b["shots"]:
        _on = _s.get("on")
        if isinstance(_on, dict) and "name" in _on:
            _b.setdefault("frames", [])
            if not any(p.get("name") == _on["name"] for p in _b["frames"]):
                _b["frames"].append(dict(name=_on["name"], pos=_on["pos"], size=_on["size"]))
            _s["on"] = "prop:" + _on["name"]

# 세트 키 (룩 + 키): 시계 째깍/멈춤, 종 흔들림, 톱니 부러짐·먼지·고침·돎
for _i, _b in enumerate(BEATS):
    lk = _b.get("look", "")
    if _b["set"] == SQ and lk in ("jb_morning", "jb_dawn", "jb_night"):
        _b["look"] = lk + "+clock_run"
    if _b["set"] == TW:
        _b["look"] = lk + ("+gear_broken" if _i < 36 else "+gear_fixed+gears_turn")
BEATS[1]["look"] = "jb_morning+clock_run+bell_swing"
BEATS[13]["look"] = "jb_noon+clock_stop_30"
BEATS[34]["look"] = "jb_tower_lit+gear_broken+gear_dust_ab"
BEATS[36]["look"] = "jb_tower_lit+gear_fixed+gears_start_4"
BEATS[37]["look"] = "jb_midnight+bell_swing"

# ------------------------------------------------------------------ 음악·목소리
MUSIC_DIR = "/mnt/project-files/21편_직업이_매일_바뀌는_마을/music/"
MUSIC = [(0, "1_마을_joyful_piano_flute.wav", 0.0, 0.0),
         (13, "2_시계멈춤_mysterious_piano_strings.wav", 0.0, 0.0),
         (22, "3_진짜왕_heartwarming_piano.wav", 0.0, -1.0),
         (27, "4_솜씨대로_warm_guitar_piano_strings.wav", 0.0, 0.0),
         (32, "5_자정_hopeful_strings_piano.wav", 0.0, 0.0),
         (38, "6_엔딩_dreamy_harp_strings.wav", 0.0, 0.0)]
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



# ------------------------------------------------------------------ 표정: 일반 이름 -> 21편 표정 (jb_<인물>_<표정>)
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
WHO = {"ta": "taeo", "tk": "taeo", "ts": "taeo", "ki": "king", "kr": "king", "mi": "miru", "re": "ren", "sa": "sage", "ba": "baker"}


def _have(n):
    return os.path.exists(os.path.join(FACE_DIR, n + ".png")) or any(f.startswith(n + ".") for f in os.listdir(FACE_DIR))


def sp_face(who, f):
    if not f or f.startswith("jb_"):
        return f
    base = WHO.get(who, "extra")
    e = GEN.get(f, f)
    for c in [e] + FALLBACK.get(e, []) + ["neutral"]:
        if _have("jb_%s_%s" % (base, c)):
            return "jb_%s_%s" % (base, c)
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
    name = sys.argv[3] if len(sys.argv) > 3 else "job_town"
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
