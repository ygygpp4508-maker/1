# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (27편): "재채기하면 1년이 지나가요".

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- 내레이션: tts.py 줄별 wav 를 감정 태그(쉼/음량)로 이어 붙여 TOTAL 초(2분 45초)로 맞춤
- 게임 시스템 음성(sys): 살짝 겹친 맑은 울림
- 자막: 엔진 자막은 끄고 subs.json 으로 overlay.py 에서 아래 자막 하나 (3편 스타일 테두리)
- 인물: 직접 만든 ac_ 캐릭터 (머릿결 헤어 + 현실감 표정), 넘어짐/눕기 바닥 효과 없음
- 음악: 10편부터 장면마다 곡을 바꿈 (CC0 곡 7개, 줄 번호에서 1.5초 겹치며 넘어감)
"""
import json
import os
import re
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
FAN = {"arms.swing": (105, 105), "arms.raise": (38, 38), "torso.pitch": 6}
SLASH = {"rarm.swing": 145, "rarm.raise": 42, "larm.swing": -20, "torso.twist": 26, "lleg.swing": 30, "rleg.swing": -26}
SLASH2 = {"rarm.swing": 70, "rarm.raise": -38, "larm.swing": 40, "torso.twist": -26, "lleg.swing": -24, "rleg.swing": 28}
CROSS = {"arms.swing": (62, 62), "arms.raise": (-48, -48), "head.nod": -6}
GUARD = {"arms.swing": (88, 88), "arms.raise": (48, 48), "torso.pitch": 4}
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
WAVE_SMALL = {"rarm.swing": 150, "rarm.raise": -20, "head.tilt": 8}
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



def run(who, x, y, at="w0", **kw):
    return dict(who=who, do="run", to=[x, y], at=at, **kw)


def swap(a, b, at):
    """a 를 감추고 같은 자리의 b 를 보여 줌."""
    return [dict(who=a, do="hide", at=at), dict(who=b, do="show", at=at)]


def pv(prop, at):
    """소품을 at 에 보이게 (나머지 시간은 숨김)."""
    return dict(show=at)


def panel(prop, x, y, z, name=None, show=None, hide=None, yaw=0, **kw):
    """떠 있는 게임 UI 판 (반투명 아님): 살짝 커지며 나타남."""
    if prop.startswith(("skill_", "rank_")):
        kw.setdefault("scale", 0.78)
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

MOP_TWO = {"rarm.swing": 70, "rarm.raise": -22, "larm.swing": 68, "larm.raise": -26, "torso.pitch": 8, "head.nod": 10}      # 대걸레 두 손
MOP_L = {"rarm.swing": 75, "rarm.raise": -40, "larm.swing": 74, "larm.raise": -6, "torso.twist": 22, "torso.pitch": 14, "head.nod": 14}
MOP_R = {"rarm.swing": 75, "rarm.raise": 4, "larm.swing": 68, "larm.raise": -44, "torso.twist": -22, "torso.pitch": 14, "head.nod": 14}
MOP_UP = {"rarm.swing": 125, "rarm.raise": -10, "larm.swing": 118, "larm.raise": -20, "torso.pitch": -8, "head.nod": -16, "lleg.swing": 18, "rleg.swing": -16}
MOP_DN = {"rarm.swing": 84, "rarm.raise": -34, "larm.swing": 66, "larm.raise": -20, "torso.twist": 26, "torso.pitch": 14, "lleg.swing": 26, "rleg.swing": -22}
CARRY_MOP = {"rarm.swing": 150, "rarm.raise": 16, "larm.swing": 4}      # 걸레를 앞 위로 세워 들고 걷기
STAND_MOP = {"rarm.swing": 60, "rarm.raise": 6, "larm.swing": 4, "head.nod": -4}
CAST_ARMS = {"arms.swing": (105, 105), "arms.raise": (14, 14), "head.nod": -10, "torso.pitch": -2, "lleg.swing": 14, "rleg.swing": -12}

W = dict(world_az=True, drift=0.12)      # 카메라가 계속 다가가는 속도 (%/프레임)

HUG = {"arms.swing": (88, 88), "arms.raise": (-16, -16), "head.nod": 6}
RUB = {"arms.swing": (62, 62), "arms.raise": (-30, -30), "torso.pitch": 30, "head.nod": 18}
RUB2 = {"arms.swing": (76, 50), "arms.raise": (-30, -30), "torso.pitch": 32, "head.nod": 18}
SPEAR_UP = {"rarm.swing": 150, "rarm.raise": 10, "larm.swing": 40, "torso.pitch": 4, "head.nod": 16}
SPEAR_DN = {"rarm.swing": 62, "rarm.raise": 0, "larm.swing": -20, "torso.pitch": 22, "head.nod": 18}
FISH_UP = {"rarm.swing": 150, "rarm.raise": 14, "larm.swing": 165, "larm.raise": 20, "head.nod": -10}
RPS_UP = {"rarm.swing": 140, "rarm.raise": -6, "head.nod": 2}
RPS_DN = {"rarm.swing": 78, "rarm.raise": -10, "torso.pitch": 6, "head.nod": 4}
SHOULDER_L = {"larm.swing": 74, "larm.raise": 30, "rarm.swing": 60, "rarm.raise": -30, "torso.pitch": 10, "head.nod": 12}
SHOULDER_R = {"rarm.swing": 74, "rarm.raise": 30, "larm.swing": 60, "larm.raise": -30, "torso.pitch": 10, "head.nod": 12}
DESK = {"arms.swing": (64, 64), "arms.raise": (-10, -10), "legs.swing": (98, 98), "legs.raise": (0, 0), "lleg.swing": 98, "rleg.swing": 98, "lleg.raise": 0, "rleg.raise": 0}
LEAN = {"torso.pitch": 16, "head.nod": 16, "arms.swing": (30, 30), "arms.raise": (-8, -8)}


def sitf(who, f=None, at=-1.0):
    d = dict(who=who, do="sit", on="floor", at=at)
    if f:
        d["face"] = f
    return d


def look(who, turn=0, nod=0, at=0.0):
    return dict(who=who, do="look", turn=turn, nod=nod, at=at)


def turn(who, yaw, at):
    return dict(who=who, do="turn", yaw=yaw, at=at)


def shake(who, a, b, t0, n, step=0.22):
    return [pose(who, a if k % 2 == 0 else b, t0 + k * step, keep=True) for k in range(n)]


def loopsfx(name, dur, g, step=3.5):
    return [[name, k * step, g] for k in range(int(dur / step) + 1)]


PHV = mk("cv", 0.0, 0.3, 1.2, 9.6, 6.6)


def board(name, z=1.4, y=0.0, show=None, hide=None, **kw):
    """세워 둔 큰 사진판."""
    d = P(name, 0.0, y, z, name=kw.pop("as_", name), **kw)
    if show is not None:
        d["show"] = show
    if hide is not None:
        d["hide"] = hide
    return d


def vshot(at, prop="cv", size=0.36, el=5, fov=50, **kw):
    return sh(at, "prop:" + prop, size, "chest", 0, el=el, fov=fov, move="push", amount=0.01, world_az=True, drift=0.05, **kw)


def look(who, turn=0, nod=0, at=0.0):
    return dict(who=who, do="look", turn=turn, nod=nod, at=at)


# 돌계단 줄 높이 (place 4번째 값: 음수 = 위로 올림)
R1, R2, R3, R4 = (2.0, 0.0), (-0.6, -1.3), (-3.2, -2.6), (-5.8, -3.9)


def row(r, xs, who):
    return {w: [x, r[0], 0, r[1]] for w, x in zip(who, xs)}


HOLDP = READ_PAPER
STARE = {"rarm.swing": 88, "rarm.raise": -20, "larm.swing": 60, "larm.raise": -24, "head.nod": 14, "torso.pitch": 4}
LOWOFFER = {"rarm.swing": 48, "rarm.raise": -6, "head.nod": 4}
CLAP = {"arms.swing": (66, 66), "arms.raise": (-30, -30)}
CLAP2 = {"arms.swing": (62, 62), "arms.raise": (-12, -12)}
SHRUG_S = {"arms.swing": (52, 52), "arms.raise": (4, 4), "head.tilt": 10}
SNEAK = {"arms.swing": (60, 60), "arms.raise": (-20, -20), "torso.pitch": 16, "head.nod": -6}
RUBEYE = {"arms.swing": (135, 135), "arms.raise": (-34, -34), "head.nod": 10}
CARRY_ON = {"torso.pitch": 14, "head.nod": -6}

CAST_MAP = dict({"d3": "ac_doha13", "ds": "ac_doha13s", "d4": "ac_doha14", "d5": "ac_doha15", "d6": "ac_doha16", "dm": "ac_dohaman", "dn": "ac_dohaman",
                 "ha": "ac_hanui", "bo": "ac_bom", "mo": "ac_mom", "fr": "ac_friend"}, **{"m%d" % k: "ac_mate%d" % k for k in range(8)})
HILL, STREET, CLASS, HOME, ADULT = "ac_hill", "ac_street", "ac_class", "ac_home", "ac_adult"
HM, HS, SD, HD, AD, AK = "ac_hill_morning", "ac_hill_sunset", "ac_street_day", "ac_home_day", "ac_adult_day", "ac_adult_dusk"
C13, C14, C16 = "ac_class_13", "ac_class_14", "ac_class_16"

SNIFF = {"torso.pitch": -12, "head.nod": -18, "rarm.swing": 100, "rarm.raise": -34, "rarm.twist": 0, "larm.swing": 20}       # 재채기 직전, 고개가 뒤로
SNEEZE = {"torso.pitch": 26, "head.nod": 6, "arms.swing": (-24, -24), "arms.raise": (24, 24)}              # 에취, 몸이 앞으로
NOSE = {"rarm.swing": 94, "rarm.raise": -10, "rarm.twist": 60, "larm.swing": 14, "head.nod": 6}                              # 코 막기
CUTE = {"arms.swing": (62, 62), "arms.raise": (0, 0), "arms.twist": (48, 48), "head.tilt": 12, "head.nod": 6}      # 두 손 모으고 코 찡긋 웃기
BLOW = {"torso.pitch": 14, "head.nod": -8, "arms.swing": (30, 30), "arms.raise": (-20, -20)}
WISH = {"arms.swing": (92, 92), "arms.raise": (-38, -38), "head.nod": 8}
REACH = {"rarm.swing": 95, "rarm.raise": 6, "torso.pitch": 8, "head.nod": 6}
TUG = {"larm.swing": 80, "larm.raise": 10, "head.nod": -20}


def plus(at, d):
    """"w2+0.1" 같은 시각에 d 초를 더함."""
    m = re.match(r"(w\d+)([+-][\d.]+)?$", at)
    return "%s%+.2f" % (m.group(1), float(m.group(2) or 0) + d)


def achoo(who, at, f="worried"):
    """재채기 한 번: 고개가 뒤로 갔다가 앞으로 (at = 터지는 순간)."""
    return [pose(who, SNIFF, plus(at, -0.35), keep=True), fc(who, f, plus(at, -0.35)), pose(who, SNEEZE, at, keep=True), fc(who, "scream", at)]


def boom(at, x=0.0, y=9.2, z=4.2, name="bm"):
    """재채기 바람 + 1년이 휙 지나가는 효과."""
    return [P("ac_achoo", x, y, z, name=name, show=at, delay=at, hide=plus(at, 0.42)),
            P("ac_yearwind", x, y + 1.6, 1.0, name=name + "y", show=plus(at, 0.1), delay=plus(at, 0.1), hide=plus(at, 0.9))]


def boomsfx(at):
    return [["ac_achoo", at, 0.55], ["ac_year", plus(at, 0.1), 0.45]]


def one(who, f="neutral", x=0.0, y=8.0, yaw=0):
    return {who: [x, y, yaw]}


def cu(at, who, az=6, el=0, size=0.40, fov=52, amount=0.08, move="push"):
    return sh(at, who, size, "chest", az, el=el, fov=fov, move=move, amount=amount, **W)


def two(at, who, el=4, size=0.3, fov=52, amount=0.06, move="push", az=0):
    return sh(at, who, size, "chest", az, el=el, fov=fov, move=move, amount=amount, **W)


def dog(kind, x, y, name="dog", yaw=0, **kw):
    return P("ac_dog_" + kind, x, y, 0, name=name, yaw=yaw, **kw)


BEATS = [
    # 1 나는 재채기를 하면, 1년이 지나간다
    B(CLASS, {"ds": [0.0, 8.0, 0], "d4": [0.0, 8.0, 0]}, look=C13,
      do=achoo("ds", "w2") + [dict(who="d4", do="hide", at=-1.0)] + swap("ds", "d4", "w2+0.45") + [fc("d4", "shock", "w2+0.45"), pose("d4", GUARD, "w2+0.5", keep=True)],
      props=boom("w2"), shots=[cu(0, "ds", 6), cu("w2+0.45", "d4", -6)], sfx=boomsfx("w2")),
    # 2 그런데 하필, 꽃가루 알레르기다
    B(STREET, {"d3": [0.0, 6.0, 0]}, look=SD,
      do=[fc("d3", "worried"), pose("d3", NOSE, "w1", keep=True), look("d3", 24, 0, "w1"), look("d3", -24, 0, "w2")],
      props=[P("ac_pollen", 0.0, 0.0, 0, name="pl")], shots=[cu(0, "d3", -6, el=2, fov=56)], sfx=[["ac_bees", 0.0, 0.4]]),
    # 3 오늘 벌써, 세 번이나 했다
    B(CLASS, one("d6"), look=C16,
      do=[fc("d6", "ashamed"), pose("d6", HANDS_LOOK, "w1", keep=True), fc("d6", "shock", "w2")],
      props=[P("ac_count1", 0.0, 6.0, 7.4, name="c1", show=0.0, hide="w1"), P("ac_count2", 0.0, 6.0, 7.4, name="c2", show="w1", hide="w2"), P("ac_count3", 0.0, 6.0, 7.4, name="c3", show="w2"), mk("view", 0.0, 7.4, -2.2, 8.8, 10.8)],
      shots=[vshot(0, "view", 0.7, el=-4, fov=54)], sfx=[["ac_pop", 0.05, 0.4], ["ac_pop", "w1", 0.4], ["ac_pop", "w2", 0.5]]),
    # 4 나는 도하. 오늘 아침까지만 해도, 열세 살이었다
    B(HILL, {"d3": [0.0, 8.0, 0]}, look=HM,
      do=[fc("d3", "smile"), pose("d3", WAVE_SMALL, 0.1, keep=True), pose("d3", THUMB, "w4", keep=True), fc("d3", "proud", "w4")],
      props=[P("ac_age13", 0.0, 6.0, 7.4, name="a13", show="w5"), mk("view", 0.0, 7.4, 0.0, 8.8, 10.8)],
      shots=[cu(0, "d3", 6), vshot("w5", "view", 0.68, el=4, fov=54)], sfx=[["ac_birds", 0.0, 0.4], ["ac_pop", "w5", 0.4]]),
    # 5a 강아지 콩이랑 언덕에 갔다가,
    B(HILL, {"d3": [1.6, -6.0, 0]}, look=HM, text="강아지 콩이랑 언덕에 갔다가,",
      do=[run("d3", 1.6, 11.0, 0.0, pace=0.62, stride=0.56), fc("d3", "laugh")],
      props=[fly("ac_dog_run", "dog", [(0.0, -1.6, -5.6, 0.0), (2.1, -1.6, 9.5, 0.0)])],
      shots=[sh(0, "d3", 0.33, "chest", 8, el=8, fov=56, follow=True, **W)], sfx=[["ac_run", 0.0, 0.5], ["ac_bark", 0.3, 0.45], ["ac_birds", 0.0, 0.35]]),
    # 5b 내 얼굴만 한 민들레를 찾았다
    B(HILL, {"d3": [-2.7, 1.8, 305]}, look=HM, text="내 얼굴만 한 민들레를 찾았다.",
      do=[fc("d3", "awe"), pose("d3", GUARD, 0.2, keep=True)],
      props=[P("ac_dandelion", 0.6, 0.0, 0, name="dd"), dog("sit", 3.0, 2.6), mk("view", 0.0, 1.2, 0.0, 10.6, 7.8)],
      shots=[vshot(0, "view", 0.5, el=4, fov=54)], sfx=[["ac_warm", 0.1, 0.45]]),
    # 6 도하: 빨리 어른이 되게 해 주세요! 후!
    B(HILL, {"d3": [-2.7, 1.8, 325]}, look=HM,
      do=[fc("d3", "smile"), pose("d3", WISH, 0.0, keep=True), pose("d3", BLOW, "w5+0.00", keep=True), fc("d3", "determined", "w5+0.00")],
      props=[P("ac_dandelion", 0.6, 0.0, 0, name="dd", hide="w5+0.20"), P("ac_dandelion_blow", 0.6, 0.0, 0, name="db", show="w5+0.20", delay="w5+0.20"), mk("view", 0.0, 1.2, 0.0, 10.6, 7.8), mk("cv2", -1.35, 1.6, 0.0, 6.6, 7.8)],
      tail=0.5, shots=[vshot(0, "cv2", 0.63, el=3, fov=52), vshot("w5-0.10", "view", 0.5, el=4, fov=54)], sfx=[["ac_blow", "w5+0.10", 0.6]]),
    # 7 그런데 홀씨 하나가, 내 콧속으로 쏙 들어왔다
    B(HILL, {"d3": [0.0, 7.0, 0]}, look=HM,
      do=[fc("d3", "awe"), look("d3", 0, -14, 0.0), fc("d3", "shock", "w4"), pose("d3", NOSE, "w4+0.2", keep=True), fc("d3", "worried", "w5")],
      props=[P("ac_seed_fly", 0.0, 8.1, 3.45, name="sf", show="w1", delay="w1", hide="w1+1.0")],
      shots=[cu(0, "d3", 0, size=0.5, fov=48)], sfx=[["ac_seed", 0.1, 0.45], ["ac_nose", "w4", 0.6]]),
    # 8 도하: 에, 에취!
    B(HILL, {"d3": [0.0, 7.0, 0]}, look=HM, do=achoo("d3", "w1"), tail=0.3, props=boom("w1", y=8.6), shots=[cu(0, "d3", -6, amount=0.14)], sfx=boomsfx("w1")),
    # 9a 눈을 떠 보니, 교실이었다
    B(CLASS, {"d4": [0.0, 8.0, 0], "m0": [3.8, 4.4, 0], "m1": [-3.8, 4.4, 0]}, look=C14, text="눈을 떠 보니, 교실이었다.",
      do=[fc("d4", "sleep"), fc("d4", "shock", "w2"), look("d4", 24, 0, "w2+0.2"), look("d4", -24, 0, "w2+0.6"), fc("m0", "smile"), fc("m1", "neutral")],
      shots=[two(0, ["d4", "m0", "m1"], el=4)], sfx=[["ac_class_amb", 0.0, 0.35]]),
    # 9b 달력은, 1년 뒤였다
    B(CLASS, {}, look=C14, text="달력은, 일 년 뒤였다.",
      props=[P("ac_calendar_flip", 0.0, 5.0, 3.9, name="cf", hide="w1"), P("ac_calendar", 0.0, 5.0, 3.9, name="ca", show="w1"), mk("cv", 0.0, 5.2, 1.2, 6.2, 5.4)],
      shots=[vshot(0)], sfx=[["ac_calendar", 0.0, 0.5], ["ac_sting", "w1", 0.35]]),
    # 10 하늬: 왜 그렇게 놀라? 우리 이제, 중학교 2학년이잖아
    B(CLASS, {"ha": [-2.3, 8.0, 340], "d4": [2.4, 7.8, 25]}, look=C14,
      do=[fc("ha", "smile"), pose("ha", CHAT, 0.1, keep=True), fc("d4", "shock"), fc("ha", "laugh", "w3")],
      shots=[cu(0, "ha", -8), two("w3", ["ha", "d4"])], sfx=[["ac_class_amb", 0.0, 0.3]]),
    # 11 하늬는, 웃을 때마다 코를 찡긋하는, 내 짝꿍이다
    B(CLASS, one("ha"), look=C14,
      do=[fc("ha", "laugh"), pose("ha", CUTE, "w3", keep=True), fc("ha", "smile", "w5")],
      shots=[cu(0, "ha", 4, size=0.48, fov=48)], sfx=[["ac_comic", "w3", 0.35]]),
    # 12 하늬도, 친구들도, 다들 1년을 살았는데, 나만 기억이 없었다
    B(CLASS, {"d4": [0.0, 8.4, 0], "ha": [3.4, 5.0, 0], "m2": [-3.4, 5.0, 0], "m3": [0.0, 3.4, 0]}, look=C14,
      do=[fc("d4", "worried"), pose("d4", THINK, "w5", keep=True)] + [fc(k, "smile") for k in ("ha", "m2", "m3")] + [pose("ha", CHAT, 0.2, keep=True), pose("m2", CHAT, "w1", keep=True)],
      shots=[two(0, ["d4", "ha", "m2"]), cu("w5", "d4", -6)], sfx=[["ac_class_amb", 0.0, 0.3], ["ac_empty", "w5", 0.35]]),
    # 13 솔직히 신났다. 시험도 숙제도, 전부 건너뛰었으니까
    B(CLASS, one("d4"), look=C14,
      do=[fc("d4", "laugh"), pose("d4", CHEER, "w1", keep=True), pose("d4", ARMS_X, "w4", keep=True), fc("d4", "smug", "w4")],
      props=[P("ac_test", 3.0, 5.0, 4.6, name="ts", show="w2", hide="w4+0.3"), P("ac_homework", -3.4, 5.0, 0.0, name="hw", show="w3", hide="w4+0.3")],
      shots=[sh(0, "d4", 0.33, "chest", 0, el=2, fov=54, move="push", amount=0.05, **W)], sfx=[["ac_pop", "w2", 0.4], ["ac_pop", "w3", 0.4], ["ac_whoosh", "w4+0.2", 0.45]]),
    # 14 에취! 두 번째. 이번엔, 엄마보다 키가 커졌다
    B(HOME, {"d4": [-2.4, 7.0, 0], "d5": [-2.4, 7.0, 0], "mo": [2.4, 7.0, 0]}, look=HD,
      do=[dict(who="d5", do="hide", at=-1.0), pose("d4", SNIFF, -0.5, keep=True), pose("d4", SNEEZE, 0.12, keep=True), fc("d4", "scream")] + swap("d4", "d5", 0.6)
         + [fc("d5", "awe", 0.6), look("d5", -30, 10, "w3"), fc("d5", "proud", "w4"), fc("mo", "smile"), fc("mo", "shock", "w3"), look("mo", 30, -14, "w3")],
      props=boom("w0+0.1", x=-2.4, y=8.4) + [P("ac_age15", 0.0, 5.0, 7.8, name="a15", show="w3"), mk("view", 0.0, 6.4, -2.2, 8.8, 11.0)],
      shots=[vshot(0, "view", 0.7, el=-4, fov=54)], sfx=boomsfx("w0+0.1") + [["ac_grow", "w3", 0.5]]),
    # 15a 에취! 세 번째. 열여섯 살
    B(CLASS, {"d5": [0.0, 8.0, 0], "d6": [0.0, 8.0, 0]}, look=C16, text="에취. 세 번째. 열여섯 살.",
      do=[dict(who="d6", do="hide", at=-1.0), pose("d5", SNIFF, -0.5, keep=True), pose("d5", SNEEZE, 0.12, keep=True), fc("d5", "scream")] + swap("d5", "d6", 0.6) + [fc("d6", "smile", 0.6), look("d6", 30, 0, "w2+0.4")],
      props=boom("w0+0.1") + [P("ac_age16", 0.0, 5.6, 7.8, name="a16", show="w2"), mk("view", 0.0, 7.4, -2.2, 8.8, 11.0)],
      shots=[vshot(0, "view", 0.7, el=-4, fov=54)], sfx=boomsfx("w0+0.1") + [["ac_pop", "w2", 0.4]]),
    # 15b 그런데, 하늬 자리가 비어 있었다
    B(CLASS, {"d6": [-1.7, 5.4, 312]}, look=C16, text="그런데, 하늬 자리가 비어 있었다.",
      do=[fc("d6", "smile"), fc("d6", "worried", "w2"), look("d6", 14, 18, "w1")],
      props=[mk("dv", 0.15, 2.8, 0.0, 7.4, 6.4)], shots=[vshot(0, "dv", 0.42, el=8, fov=54)], sfx=[["ac_empty", "w2", 0.5]]),
    # 16 반 친구: 하늬? 작년에 전학 갔잖아. 네가 제일 많이 울었어
    B(CLASS, {"fr": [-2.4, 7.8, 335], "d6": [2.5, 7.8, 30]}, look=C16,
      do=[fc("fr", "neutral"), pose("fr", CHAT, 0.1, keep=True), fc("fr", "worried", "w4"), fc("d6", "worried"), fc("d6", "shock", "w4")],
      shots=[cu(0, "fr", -8), two("w4", ["fr", "d6"])], sfx=[["ac_class_amb", 0.0, 0.25]]),
    # 17 나는, 작별 인사조차 기억나지 않았다
    B(CLASS, one("d6"), look=C16, do=[fc("d6", "calm_sad"), look("d6", 0, 16, "w1"), fc("d6", "teary", "w3")], shots=[cu(0, "d6", 8, amount=0.12)], sfx=[["ac_empty", 0.0, 0.35]]),
    # 18 더는 안 된다. 나는 코를 꽉 막고, 집으로 뛰었다
    B(STREET, {"d6": [0.0, -20.0, 0]}, look=SD,
      do=[run("d6", 0.0, 12.0, 0.0, pace=0.66, stride=0.58), fc("d6", "grit")],
      shots=[sh(0, "d6", "wide", "chest", 10, el=8, fov=56, follow=True, **W), sh("w3", "d6", "medium", "chest", -14, el=2, fov=54, follow=True, **W)],
      sfx=[["ac_run", 0.0, 0.6], ["ac_run", 1.9, 0.6]]),
    # 19 하필 온 동네에, 봄꽃이 활짝 피어 있었다
    B(STREET, {"d6": [0.0, 7.0, 180]}, look=SD, do=[pose("d6", GUARD, "w3", keep=True)],
      props=[P("ac_pollen", 0.0, 0.0, 0, name="pl")], shots=[sh(0, "d6", "wide", "chest", 0, el=8, fov=62, move="pull", amount=0.14, **W)], sfx=[["ac_bees", 0.0, 0.5]]),
    # 20 도하: 안 돼, 안 돼! 에, 에, 에취!
    B(STREET, {"d6": [0.0, 7.0, 0]}, look=SD,
      do=[fc("d6", "fear"), pose("d6", STOP, 0.0, keep=True), pose("d6", NOSE, "w2", keep=True), pose("d6", SNIFF, "w4", keep=True), pose("d6", SNEEZE, "w6", keep=True), fc("d6", "scream", "w6")],
      tail=0.3, props=[P("ac_pollen", 0.0, 0.0, 0, name="pl")] + boom("w6", y=8.6), shots=[cu(0, "d6", 4, size=0.42, amount=0.16)], sfx=[["ac_bees", 0.0, 0.35]] + boomsfx("w6")),
    # 21 스무 살. 서른 살. 아무리 참아도, 멈추지 않았다
    B(STREET, {"d6": [0.0, 7.0, 0], "dm": [0.0, 7.0, 0]}, look=SD,
      do=[dict(who="dm", do="hide", at=-1.0)] + swap("d6", "dm", "w2") + [q for k, who in ((0.0, "d6"), (0.55, "d6")) for q in (pose(who, SNIFF, k, keep=True), pose(who, SNEEZE, k + 0.3, keep=True))]
         + [q for k in range(4) for q in (pose("dm", SNIFF, "w2+%.2f" % (0.1 + 0.62 * k), keep=True), pose("dm", SNEEZE, "w2+%.2f" % (0.42 + 0.62 * k), keep=True))] + [fc("d6", "scream"), fc("dm", "scream")],
      props=[P("ac_age_roll", 0.0, 5.0, 7.8, name="ar"), P("ac_yearwind", 0.0, 9.8, 1.0, name="y1", show=0.3, delay=0.3, hide=1.1), P("ac_yearwind", 0.0, 9.8, 1.0, name="y2", show="w2", delay="w2", hide="w2+0.8"),
             P("ac_yearwind", 0.0, 9.8, 1.0, name="y3", show="w3", delay="w3", hide="w3+0.8"), mk("view", 0.0, 6.4, 0.0, 8.8, 11.4)],
      shots=[vshot(0, "view", 0.68, el=4, fov=56)], sfx=[["ac_achoo_chain", 0.1, 0.6]]),
    # 22 겨우 멈췄을 땐, 거울 속에 수염 난 아저씨가 있었다
    B(ADULT, {"dm": [-5.0, -2.2, 180], "dn": [-5.0, -7.6, 0]}, look=AD,
      do=[fc("dm", "shock"), fc("dn", "shock"), pose("dm", {"rarm.swing": 118, "rarm.raise": -30}, "w5", keep=True), pose("dn", {"larm.swing": 118, "larm.raise": -30}, "w5", keep=True)],
      props=[mk("mv", -4.6, -3.4, 0.0, 7.0, 8.0)],
      shots=[sh(0, "prop:mv", 0.5, "chest", 28, el=4, fov=54, move="push", amount=0.05, **W)], sfx=[["ac_mirror", "w2", 0.5]]),
    # 23 38살. 25번이나, 재채기를 한 거였다
    B(ADULT, one("dm"), look=AD, do=[fc("dm", "shock"), pose("dm", dict(HANDS_LOOK, **{"head.nod": 9}), "w2", keep=True), fc("dm", "worried", "w3")],
      props=[P("ac_age38", 0.0, 5.6, 7.8, name="a38", show=0.0), mk("view", 0.0, 7.2, -2.2, 8.8, 11.4)], shots=[vshot(0, "view", 0.7, el=-4, fov=56)], sfx=[["ac_sting", 0.05, 0.4]]),
    # 24 봄이: 아빠, 거울 보고 뭐 해?
    B(ADULT, {"bo": [2.5, 7.0, 40], "dm": [-2.2, 6.6, 0]}, look=AD,
      do=[fc("bo", "neutral"), pose("bo", TUG, 0.0, keep=True), fc("dm", "worried"), look("dm", -40, 10, "w1"), fc("dm", "shock", "w1")],
      shots=[two(0, ["bo", "dm"], size=0.32, az=-7)], sfx=[["ac_tug", 0.0, 0.5]]),
    # 25 도하: 아, 아빠? 내가?
    B(ADULT, one("dm"), look=AD, do=[fc("dm", "shock"), pose("dm", THUMB, "w2", keep=True), fc("dm", "scream", "w2")], shots=[cu(0, "dm", -6, amount=0.16)], sfx=[["ac_comic", "w2", 0.4]]),
    # 26 여덟 살 봄이. 내 딸이라고 했다
    B(ADULT, one("bo"), look=AD, do=[fc("bo", "smile"), pose("bo", WAVE_SMALL, "w2", keep=True), fc("bo", "laugh", "w3")], shots=[cu(0, "bo", 6, el=2)], sfx=[["ac_warm", "w2", 0.45]]),
    # 27 봄이: 에퓨! 헤헤, 나 이 소리, 엄마랑 똑같대
    B(ADULT, {"bo": [2.5, 7.4, 20], "dm": [-2.3, 6.2, 340]}, look=AD,
      do=[pose("bo", SNIFF, -0.4, keep=True), pose("bo", SNEEZE, 0.1, keep=True), fc("bo", "sleep"), pose("bo", CHAT, "w1", keep=True), fc("bo", "laugh", "w1"), fc("dm", "awe"), look("dm", -26, 16, 0.0), fc("dm", "laugh", "w4")],
      shots=[cu(0, "bo", 0, el=2), two("w4", ["bo", "dm"], size=0.32, az=-7)], sfx=[["ac_comic", 0.1, 0.45]]),
    # 28 봄이가, 코를 찡긋하며 웃었다. 어디서 본 얼굴 같았다
    B(ADULT, one("bo"), look=AD, do=[fc("bo", "laugh"), pose("bo", CUTE, "w1", keep=True), fc("bo", "smile", "w4")],
      shots=[cu(0, "bo", 4, size=0.48, fov=48)], sfx=[["ac_comic", "w1", 0.3], ["ac_empty", "w4", 0.3]]),
    # 29 웃다가, 나는 멈칫했다. 콩이가, 달려 나오지 않았다
    B(ADULT, {"dm": [1.8, 6.4, 0]}, look=AD, do=[fc("dm", "laugh"), fc("dm", "worried", "w2"), look("dm", -34, 16, "w3"), look("dm", 24, 16, "w4")],
      props=[P("ac_bed_empty", -2.2, 5.6, 0, name="bed"), mk("view", 0.0, 6.0, 0.0, 7.6, 7.0)], shots=[vshot(0, "view", 0.48, el=8, fov=54)], sfx=[["ac_empty", "w3", 0.5]]),
    # 30 벽엔 낡은 목줄만, 걸려 있었다
    B(ADULT, {}, look=AK, props=[P("ac_leash", 4.5, -7.5, 5.0, name="ls"), mk("lv", 4.5, -7.2, 2.8, 4.6, 4.6)], shots=[vshot(0, "lv", 0.36, el=2)], sfx=[["ac_leash", "w2", 0.5]]),
    # 31 콩이의 마지막 날도, 나는 기억나지 않았다
    B(ADULT, one("dm"), look=AK, do=[fc("dm", "calm_sad"), pose("dm", dict(SAD, **{"head.nod": 7, "torso.pitch": 6}), 0.2, keep=True), fc("dm", "teary", "w3")], shots=[cu(0, "dm", 8, amount=0.12)], sfx=[["ac_bell", 0.2, 0.25]]),
    # 32 봄이: 아빠가, 열세 살 아빠가 오면, 이 공책 주랬어
    B(ADULT, {"bo": [2.2, 7.4, 45], "dm": [-2.0, 6.8, 325]}, look=AK,
      do=[hold("bo", "ac_note", 0), pose("bo", dict(LOWOFFER, **{"head.nod": -14}), 0.0, keep=True), fc("bo", "smile"), fc("dm", "teary"), look("dm", -26, 10, 0.0), fc("dm", "shock", "w1")],
      shots=[two(0, ["bo", "dm"], size=0.32, az=-7)], sfx=[["ac_warm", "w4", 0.35]]),
    # 33 열세 살의 나에게. 네가 건너뛴 날들은, 내가 대신 살았어
    B(ADULT, one("dm"), look=AK, do=[hold("dm", "ac_note_open", 0), pose("dm", STARE, 0.0, keep=True), fc("dm", "calm_sad"), fc("dm", "awe", "w5")], shots=[cu(0, "dm", 8, amount=0.12)], sfx=[["ac_note", 0.0, 0.5], ["ac_letter", 0.3, 0.35]]),
    # 34a 콩이도, 끝까지 꼭 안아 줬어
    B(HOME, {"dm": [0.0, 5.0, 0]}, look=HD, text="콩이도, 끝까지 꼭 안아 줬어.",
      do=[sitf("dm"), pose("dm", {"arms.swing": (58, 58), "arms.raise": (-4, -4), "arms.twist": (42, 42), "head.nod": 10}, 0.05, keep=True), fc("dm", "calm_sad"), look("dm", 0, 20, 0.2)], props=[P("ac_dog_held", 0.0, 6.3, 1.1, name="dog")],
      shots=[sh(0, "dm", 0.33, "chest", 8, el=6, fov=52, move="push", amount=0.08, **W)], sfx=[["ac_bell", "w1", 0.3], ["ac_hug", "w2", 0.4]]),
    # 34b 그런데 그건, 네가 살았어야 할 날들이야
    B(HILL, {"dm": [-2.7, 7.0, 340], "d3": [2.7, 7.6, 25]}, look=HS, text="그런데 그건, 네가 살았어야 할 날들이야.",
      do=[fc("dm", "smile"), look("dm", -28, 5, 0.0), pose("dm", OFFER, "w3", keep=True), fc("d3", "teary"), look("d3", 30, -14, 0.0)], shots=[two(0, ["dm", "d3"])], sfx=[["ac_letter", 0.0, 0.35]]),
    # 35 소원은, 빈 사람만 되돌릴 수 있어. 그 민들레를, 다시 불어
    B(ADULT, {"dm": [-2.5, 6.4, 350], "bo": [3.1, 7.2, 25]}, look=AK,
      do=[hold("dm", "ac_note_open", 0), pose("dm", STARE, 0.0, keep=True), fc("dm", "awe"), fc("dm", "determined", "w5"), fc("bo", "neutral"), look("bo", 26, -20, 0.0)],
      shots=[cu(0, "dm", -8), two("w5", ["dm", "bo"], size=0.32, az=-7)], sfx=[["ac_letter", 0.0, 0.35], ["ac_sting", "w5", 0.3]]),
    # 36 공책 마지막 장엔, 콩이 발자국이, 꾹 찍혀 있었다
    B(ADULT, {}, look=AK, props=[P("ac_note_big", 0.0, 6.0, 1.4, name="nb"), mk("cv", 0.0, 6.3, -1.4, 9.6, 6.6)], shots=[vshot(0, size=0.9, el=0)], sfx=[["ac_note", 0.0, 0.45], ["ac_paw", "w4", 0.55]]),
    # 37 언덕엔 정말, 그 민들레가 그대로 있었다
    B(HILL, {"dm": [2.3, 3.0, 200], "bo": [-2.3, 3.2, 160]}, look=HS, do=[hold("bo", "ac_note", 0)],
      props=[P("ac_dandelion", 0.0, -1.0, 0, name="dd"), mk("view", 0.0, 1.4, 0.0, 11.0, 8.6)], shots=[vshot(0, "view", 0.49, el=6, fov=56)], sfx=[["ac_wind_sunset", 0.0, 0.45]]),
    # 38 불면, 전부 돌아간다. 그럼, 봄이는?
    B(HILL, {"dm": [-2.3, 7.0, 0], "bo": [2.4, 7.0, 0]}, look=HS, do=[fc("dm", "worried"), fc("dm", "shock", "w3"), look("dm", -36, 2, "w4"), fc("bo", "smile"), look("bo", 26, -20, "w4")],
      shots=[cu(0, "dm", 6), two("w3", ["dm", "bo"], size=0.32)], sfx=[["ac_wind_sunset", 0.0, 0.4]]),
    # 39 도하: 봄아. 아빠가 가면, 우리 아주 오래 못 봐
    B(HILL, {"dm": [-2.3, 6.4, 325], "bo": [2.5, 7.4, 45]}, look=HS, do=[sitf("dm"), fc("dm", "teary"), fc("bo", "neutral"), look("dm", -14, -6, "w2")], shots=[cu(0, "dm", -10, size=0.33, el=4), two("w3", ["dm", "bo"], size=0.32)], sfx=[["ac_wind_sunset", 0.0, 0.35]]),
    # 40 봄이: 괜찮아. 천천히 와. 나, 기다리는 거 잘해
    B(HILL, one("bo", y=7.0), look=HS, do=[fc("bo", "smile"), fc("bo", "teary", "w1"), fc("bo", "laugh", "w3"), pose("bo", FIST, "w5", keep=True)], shots=[cu(0, "bo", 6, el=2, size=0.44, amount=0.14)], sfx=[["ac_warm", "w1", 0.45]]),
    # 41 봄이는, 끝까지 웃었다. 그래서 내가, 울어 버렸다
    B(HILL, {"dm": [-2.1, 6.4, 335], "bo": [2.3, 7.0, 25]}, look=HS, do=[sitf("dm"), fc("bo", "laugh"), fc("dm", "teary"), fc("dm", "cry", "w4"), look("dm", 0, 14, "w4")], shots=[two(0, ["dm", "bo"], size=0.34, amount=0.12)], sfx=[["ac_hug", 0.2, 0.4], ["ac_wind_sunset", 0.0, 0.3]]),
    # 42 도하: 이제, 하루도 건너뛰지 않게 해 주세요. 후!
    B(HILL, {"dm": [-2.7, 1.8, 325], "bo": [3.6, 1.6, 35]}, look=HS,
      do=[dict(who="bo", do="hide", at=-1.0), fc("bo", "ac_bom_tearsmile"), dict(who="bo", do="show", at="w6-0.10"), fc("dm", "teary"), pose("dm", WISH, 0.0, keep=True), pose("dm", BLOW, "w6+0.00", keep=True), fc("dm", "determined", "w6+0.00"), pose("bo", WAVE_SMALL, "w6-0.10", keep=True)],
      props=[P("ac_dandelion", 0.6, 0.0, 0, name="dd", hide="w6+0.20"), P("ac_dandelion_blow", 0.6, 0.0, 0, name="db", show="w6+0.20", delay="w6+0.20"), mk("view", 0.5, 1.2, 0.0, 10.8, 8.2), mk("cv2", -1.35, 1.6, 0.0, 6.6, 7.8)],
      tail=0.7, shots=[vshot(0, "cv2", 0.63, el=3, fov=52), vshot("w6-0.10", "view", 0.44, el=4, fov=56)], sfx=[["ac_blow", "w6+0.10", 0.6], ["ac_rewind", "w6+0.40", 0.55]]),
    # 43 에취! 눈을 떠 보니, 콩이가 내 얼굴을 핥고 있었다
    B(HILL, {"d3": [1.3, 6.0, 0]}, look=HM,
      do=[sitf("d3"), pose("d3", {"larm.swing": 30, "larm.raise": 14, "rarm.swing": -28, "rarm.raise": 16, "head.nod": 14}, 0.05, keep=True), fc("d3", "sleep"), pose("d3", {"larm.swing": 30, "larm.raise": 10, "rarm.swing": -28, "rarm.raise": 16, "head.nod": -4}, "w1", keep=True), fc("d3", "shock", "w3"), fc("d3", "laugh", "w5")],
      props=[P("ac_dog_lick", -0.45, 6.7, 1.0, name="dog", show="w1")], shots=[sh(0, "d3", 0.33, "chest", 0, el=4, fov=52, move="push", amount=0.1, **W)], sfx=[["ac_achoo", 0.05, 0.5], ["ac_lick", "w4", 0.5], ["ac_birds", 0.5, 0.35]]),
    # 44 나는, 다시 열세 살이었다
    B(HILL, {"d3": [1.4, 7.4, 0]}, look=HM, do=[fc("d3", "awe"), pose("d3", HANDS_LOOK, 0.0, keep=True), pose("d3", CHEER, "w2", keep=True), fc("d3", "laugh", "w2")],
      props=[dog("happy", -2.2, 7.6), P("ac_age13", 0.0, 5.4, 7.4, name="a13", show="w2"), mk("view", 0.0, 7.0, 0.0, 8.8, 10.8)], shots=[vshot(0, "view", 0.68, el=4, fov=54)], sfx=[["ac_warm", "w2", 0.5], ["ac_bark", 0.2, 0.45]]),
    # 45 집까지 뛰어가서, 엄마를 꽉 안았다
    B(HOME, {"d3": [2.4, 6.6, 65], "mo": [-0.7, 6.2, 325]}, look=HD, do=[walk("d3", 1.7, 6.5, 0.0), pose("d3", HUG, "w2", keep=True), fc("d3", "teary"), fc("d3", "smile", "w3"), fc("mo", "shock"), fc("mo", "smile", "w3"), pose("mo", {"arms.swing": (50, 50), "arms.raise": (10, 10), "head.nod": 12}, "w3", keep=True)],
      props=[dog("sit", -3.2, 7.4)], shots=[two(0, ["d3", "mo"], amount=0.1)], sfx=[["ac_run", 0.0, 0.4], ["ac_hug", "w3", 0.5]]),
    # 46 시험도, 이제는 반가웠다. 숙제는, 아주 조금만
    B(CLASS, one("ds"), look=C13, do=[fc("ds", "laugh"), pose("ds", CHEER, "w1", keep=True), fc("ds", "worried", "w3"), pose("ds", SHRUG, "w3", keep=True)],
      props=[P("ac_test", 3.0, 5.0, 4.6, name="ts", show=0.0, hide="w3"), P("ac_homework", -3.4, 5.0, 0.0, name="hw", show="w3")], shots=[sh(0, "ds", 0.33, "chest", 0, el=2, fov=54, move="push", amount=0.05, **W)], sfx=[["ac_pop", 0.05, 0.4], ["ac_comic", "w3", 0.45]]),
    # 47 다음 날, 옆자리 하늬가, 코를 찡긋했다
    B(CLASS, {"ha": [-2.0, 8.0, 0], "ds": [2.1, 8.0, 0]}, look=C13, do=[fc("ds", "smile"), look("ds", 30, 0, "w2"), fc("ha", "neutral"), pose("ha", {"rarm.swing": 94, "rarm.raise": -10, "rarm.twist": 60, "head.nod": -8}, "w3", keep=True), fc("ha", "worried", "w3")], shots=[two(0, ["ha", "ds"], el=2)], sfx=[["ac_class_amb", 0.0, 0.3], ["ac_comic", "w3", 0.3]]),
    # 48 하늬: 에퓨!
    B(CLASS, one("ha"), look=C13, do=[pose("ha", SNIFF, -0.4, keep=True), pose("ha", SNEEZE, 0.1, keep=True), fc("ha", "sleep"), pose("ha", {"head.nod": 0}, 0.75, keep=True), fc("ha", "laugh", 0.75)], tail=0.4, shots=[cu(0, "ha", 0, size=0.44)], sfx=[["ac_comic", 0.1, 0.4]]),
    # 49 도하: 어? 방금, 그 소리는
    B(CLASS, one("ds"), look=C13, do=[fc("ds", "shock"), look("ds", 24, 0, 0.0), fc("ds", "awe", "w1")], shots=[cu(0, "ds", -6, size=0.46, amount=0.18)], sfx=[["ac_sting", 0.0, 0.45]]),
    # 50a 나는 천천히, 하루씩 가기로 했다
    B(HILL, {"d3": [1.6, 1.0, 0]}, look=HM, text="나는 천천히, 하루씩 가기로 했다.", do=[dict(walk("d3", 1.6, 11.6, 0.0), pace=0.42, stride=0.62), fc("d3", "smile")],
      props=[fly("ac_dog_run", "dog", [(0.0, -1.6, 1.4, 0.0), (2.55, -1.6, 9.3, 0.0)])], shots=[sh(0, "d3", 0.33, "chest", 0, el=6, fov=56, follow=True, **W)], sfx=[["ac_birds", 0.0, 0.4], ["ac_bell", 0.4, 0.3]]),
    # 50b 봄이가, 기다리니까
    B(HILL, {"d3": [0.0, 7.0, 0]}, look=HM, text="봄이가, 기다리니까.", tail=0.4, do=[fc("d3", "smile"), look("d3", 0, -14, 0.2), fc("d3", "laugh", "w1"), pose("d3", WAVE_SMALL, "w1", keep=True)],
      props=[dog("happy", -2.5, 7.4), fly("ac_seed", "sd", [(0.0, 3.4, 5.6, 5.2), (1.2, 2.3, 5.8, 6.0), (2.5, 0.7, 6.0, 6.6), (4.2, -1.4, 6.2, 7.4)])], shots=[cu(0, "d3", 0, el=-4, amount=0.1, move="pull")], sfx=[["ac_warm", "w1", 0.5]]),
]

for _b in BEATS:                                   # 어른 집: 붙박이장 가운데 칸엔 늘 전신 거울
    if _b["set"] == ADULT:
        _b["props"].append(P("ac_mirror", -5.0, -6.0, 0, name="mr"))

# ------------------------------------------------------------------ 음악·목소리
MUSIC_DIR = "/mnt/project-files/27편_재채기하면_1년이_지나가요/music/"
# (시작 줄(0부터), 파일, 곡 안 시작 초, 음량 dB)
MUSIC = [(0, "1_봄언덕_playful.wav", 0.0, 0.0), (7, "2_건너뛰기_bouncy.wav", 0.0, 0.0), (14, "3_멈추지않아_tense.wav", 0.0, -1.0),
         (23, "4_처음보는딸_gentle.wav", 0.0, 0.0), (31, "5_편지와작별_piano.wav", 0.0, 0.0), (42, "6_하루씩_hopeful.wav", 0.0, 0.0)]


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



# ------------------------------------------------------------------ 표정: 일반 이름 -> 27편 표정 (ac_<인물>_<표정>)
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
WHO = {"d3": "doha", "ds": "doha", "d4": "doha", "d5": "doha", "d6": "doha", "dm": "dohaman", "dn": "dohaman", "ha": "hanui", "bo": "bom", "mo": "mom"}


def _have(n):
    return os.path.exists(os.path.join(FACE_DIR, n + ".png")) or any(f.startswith(n + ".") for f in os.listdir(FACE_DIR))


def sp_face(who, f):
    if not f or f.startswith("ac_"):
        return f
    base = WHO.get(who, "extra")
    e = GEN.get(f, f)
    for c in [e] + FALLBACK.get(e, []) + ["neutral"]:
        if _have("ac_%s_%s" % (base, c)):
            return "ac_%s_%s" % (base, c)
    return f


def map_faces(beats):
    for b in beats:
        for d in b["do"]:
            if "face" in d:
                d["face"] = sp_face(d["who"], d["face"])


SEAT_LEG = 98.0      # 의자에 앉은 다리 swing (sit.py 결과): 상체 pose 가 다리를 펴서 일어서 버리지 않게 유지


def solo_hide(beats):
    """한 사람만 잡는 샷에서는 옆 사람을 숨김 (화면 끝에 소매 조각만 걸리는 것 방지). 다음 샷이 시작될 때 다시 보임."""
    for b in beats:
        who = list(b["place"])
        if len(who) < 2:
            continue
        vis = {w: True for w in who}
        for s in b["shots"]:
            on = s["on"]
            solo = isinstance(on, str) and on in b["place"]
            for w in who:
                want = (w == on) if solo else True
                if want != vis[w]:
                    at = -1.0 if s["at"] == 0 else s["at"]
                    b["do"].append(dict(who=w, do="show" if want else "hide", at=at))
                    vis[w] = want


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


def beat_texts():
    """장면마다 읽는 글: text 가 있는 장면들은 한 줄을 나눠 가짐 (합치면 그 줄과 같아야 함)."""
    out, k = [], 0
    for i, ln in enumerate(LINES):
        want, got = ln["tts"].split(), []
        while len(got) < len(want):
            b = BEATS[k]
            t = b.get("text", ln["tts"])
            got += t.split()
            out.append(dict(b, text=t, line=i))
            k += 1
        assert got == want, (got, want)
    assert k == len(BEATS), (k, len(BEATS))
    return out


def early(beats):
    """첫 프레임부터 손 소품·자세·표정이 잡혀 있게 (장면 시작에 팔이 튀는 것 방지): at 0 -> 장면 시작 전."""
    for b in beats:
        for d in b["do"]:
            if d.get("do") in ("pose", "hold", "face", "look") and d.get("at") in (0, 0.0) and not isinstance(d.get("at"), str):
                d["at"] = -1.0
            elif d.get("do") == "face" and d.get("at") == "w0":
                d["at"] = -1.0


TALK = os.environ.get("TALK", "1") == "1"            # 말하는 입 (끄려면 TALK=0)
TALKER = {"doha": ("d3", "ds", "d4", "d5", "d6"), "dad": ("dm",), "hanui": ("ha",), "friend": ("fr",), "bom": ("bo",)}
LETTER = {32, 33, 34}                                 # 공책을 읽는 목소리: 입을 움직이지 않음


def talking(beats, times, subs):
    """그 인물이 직접 말하는 대사에서만 말하는 입과 깜빡임을 넣음 (내레이션과 편지는 제외)."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine_ext"))
    from make_faces_rb import talk
    k = 0
    for i, b in enumerate(beats):
        n, first = len(b["text"].split()), k
        k += n
        who = next((w for w in TALKER.get(LINES[b["line"]]["spk"], ()) if w in b["place"]), None)
        if who is None or b["line"] in LETTER:
            continue
        t0 = times[first][0] if i else 0.0

        def sec(v):
            if isinstance(v, (int, float)):
                return v
            m = re.match(r"w(\d+)([+-][\d.]+)?$", v)
            return times[first + int(m.group(1))][0] - t0 + float(m.group(2) or 0)
        ev = sorted(((sec(d["at"]), d["face"]) for d in b["do"] if d.get("do") == "face" and d["who"] == who), key=lambda e: e[0])
        start, end = times[first][0] - t0, times[k - 1][1] - t0 - 0.4        # 줄 끝 여유 0.35초엔 입을 다묾
        for j, (a, f) in enumerate(ev):
            lo, hi = max(a, start), min(end, ev[j + 1][0] if j + 1 < len(ev) else end)
            if hi - lo > 0.2:
                b["do"] += talk(who, f, round(lo, 3), round(hi - 0.02, 3), seed=i)


def settle(beats):
    """재채기로 숙인 몸이 다음 자세에 남지 않게, 재채기한 사람의 다음 자세엔 몸통·고개 각도를 꼭 적음."""
    for b in beats:
        bent = set()
        for d in b["do"]:
            if d.get("do") != "pose" or not isinstance(d.get("pose"), dict):
                continue
            if d["pose"] in (SNIFF, SNEEZE):
                bent.add(d["who"])
            elif d["who"] in bent:
                d["pose"] = dict({"torso.pitch": 0, "head.nod": 0, "arms.raise": (0, 0), "arms.swing": (0, 0)}, **d["pose"])


def main():
    eng, vdir = sys.argv[1], sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else "achoo"
    clip = os.path.join(eng, "bounce", "clips", name)
    os.makedirs(os.path.join(clip, "audio"), exist_ok=True)
    wavs = []
    for i, L in enumerate(LINES):
        x, sr = sf.read(os.path.join(vdir, "line_%02d.wav" % (i + 1)), dtype="float32")
        if x.ndim > 1:
            x = x.mean(1)
        if sr != SR:
            n = int(len(x) * SR / sr)
            x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
        x = fx_voice(x, L["spk"])
        g = sum(GAIN.get(t, 0.0) for t in L["tag"].split())
        wavs.append(x * 10 ** (g / 20))
    speech = sum(len(w) for w in wavs) / SR
    lead, tail = 0.6, 2.4
    beats = beat_texts()
    extra = {b["line"]: b["tail"] for b in beats if b.get("tail")}          # 후 불기·재채기처럼 동작이 끝날 시간을 더 주는 줄
    pin = os.path.join(os.path.dirname(os.path.abspath(__file__)), "t0.json")
    PIN = json.load(open(pin)) if os.path.exists(pin) else None
    want = [0.3 + sum(PAUSE.get(t, 0.0) for t in LINES[i]["tag"].split()) for i in range(1, len(LINES))]
    scale = (TOTAL - speech - lead - tail - sum(v for k, v in extra.items() if k < len(LINES) - 1)) / sum(want)
    assert scale > 0, scale
    gaps = [w * scale + extra.get(k, 0.0) for k, w in enumerate(want)]
    vo = np.zeros(int(TOTAL * SR), np.float32)
    words, times, subs = [], [], []
    t = lead
    for i, (L, w) in enumerate(zip(LINES, wavs)):
        if i:
            t += gaps[i - 1]
        if PIN:                                             # 본 렌더 시작 뒤에는 줄 시작 시각을 고정 (장면 길이가 안 바뀌게)
            t = PIN[i][0]
        s = int(t * SR)
        vo[s:s + len(w)] += w[: len(vo) - s]
        d = len(w) / SR
        if L["spk"] == "sys":
            d -= 0.05                                       # 메아리 꼬리는 자막 길이에서 뺌
        ws = L["tts"].split()
        lens = np.array([len(x) + 1.0 for x in ws])
        edges = np.concatenate([[0], np.cumsum(lens)]) / lens.sum() * (PIN[i][1] if PIN else d)          # 장면 길이는 처음 녹음 기준 그대로
        for k, x in enumerate(ws):
            words.append(x)
            times.append([round(t + edges[k], 3), round(t + edges[k + 1], 3)])
        subs.append(dict(i=i, t0=round(t, 3), t1=round(t + d, 3), text=L.get("cap", L["tts"]), spk=L["spk"],
                         cctv=False))
        t += len(w) / SR
    sf.write(os.path.join(clip, "audio", "vo.wav"), vo, SR, subtype="PCM_16")
    json.dump(dict(words=words, times=times, duration=TOTAL), open(os.path.join(clip, "timings.json"), "w"),
              ensure_ascii=False)
    json.dump(dict(words=[], times=[]), open(os.path.join(clip, "captions.json"), "w"))
    json.dump(dict(title=list(TITLE), subs=subs), open(os.path.join(clip, "subs.json"), "w"), ensure_ascii=False, indent=1)
    solo_hide(beats)
    early(beats)
    settle(beats)
    seat_legs(beats)
    map_faces(beats)
    if TALK:
        talking(beats, times, subs)
    used = {k for b in beats for k in b["place"]}
    json.dump(dict(cast={k: v for k, v in CAST_MAP.items() if k in used}, belly=False, beats=beats), open(os.path.join(clip, "plan.json"), "w"), ensure_ascii=False, indent=1)
    story = os.path.join(clip, "story.py")
    open(story, "w").write("import os, sys\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "
                           "\"..\", \"..\", \"tools\"))\nimport plan_story\nFPS, SEGMENTS, frames_of, build = "
                           "plan_story.load(os.path.dirname(os.path.abspath(__file__)))\n")
    music_bed(subs, TOTAL, os.path.join(clip, "audio", "music.wav"))
    print(json.dumps(dict(clip=clip, speech=round(speech, 1), gaps=round(sum(gaps), 1), end=round(t, 1), beats=len(beats),
                          cast=len(CAST_MAP))))


if __name__ == "__main__":
    main()
