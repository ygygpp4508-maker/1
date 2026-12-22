# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (26편): "졸업 사진 속 모르는 아이".

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- 내레이션: tts.py 줄별 wav 를 감정 태그(쉼/음량)로 이어 붙여 TOTAL 초(2분 45초)로 맞춤
- 게임 시스템 음성(sys): 살짝 겹친 맑은 울림
- 자막: 엔진 자막은 끄고 subs.json 으로 overlay.py 에서 아래 자막 하나 (3편 스타일 테두리)
- 인물: 직접 만든 cl_ 캐릭터 (머릿결 헤어 + 현실감 표정), 넘어짐/눕기 바닥 효과 없음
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

CAST_MAP = dict({"ch": "gp_chae", "c2": "gp_chae", "r2": "gp_roun", "cp": "gp_chae_pj", "ro": "gp_roun", "te": "gp_teach", "ki": "gp_kid", "ks": "gp_kid_snow", "gr": "gp_grand", "gk": "gp_gkid"},
                **{"m%d" % k: "gp_mate%d" % k for k in range(28)})
CLASS, STEPS, CORR, STAIR, BELFRY, ROOM, SNOW, GYM = "gp_class", "gp_steps", "gp_corr", "gp_stair", "gp_belfry", "gp_room", "gp_snow", "gp_gym"
CDAY, RNIGHT, BNIGHT, SDAY, GDAY = "gp_class_day", "gp_room_night", "gp_belfry_night", "gp_snow_day", "gp_gym_day"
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
WAVE_L = {"rarm.swing": 12, "rarm.raise": 120, "head.tilt": 6}
WAVE_M = {"rarm.swing": 12, "rarm.raise": 98, "head.tilt": 6}
SHRUG_S = {"arms.swing": (52, 52), "arms.raise": (4, 4), "head.tilt": 10}
SNEAK = {"arms.swing": (60, 60), "arms.raise": (-20, -20), "torso.pitch": 16, "head.nod": -6}
RUBEYE = {"arms.swing": (135, 135), "arms.raise": (-34, -34), "head.nod": 10}
CARRY_ON = {"torso.pitch": 14, "head.nod": -6}

GROUP = {}
# 옆 사람과 소매가 같은 면에서 겹치면 번갈아 깜빡이므로 4.2씩 띄운다 (팔 포함 몸 너비 4)
for _r, _xs, _who in ((R1, (0.0, 4.2, -4.2), ("te", "ch", "ro")), (R2, (6.3, 2.1, -2.1, -6.3), ("m0", "m1", "m2", "m3")),
                       (R3, (4.2, 0.0, -4.2), ("m4", "m5", "m6")), (R4, (6.3, 2.1, -2.1, -6.3), ("m7", "m8", "m9", "m10"))):
    GROUP.update(row(_r, _xs, _who))

BEATS = [
    # 1 우리 반은, 30명이다
    B(CLASS, {"ch": [0.0, 9.0, 0], "ro": [-2.7, 7.4, 0], "m0": [2.7, 7.4, 0], "m1": [4.6, 5.2, 0], "m2": [-4.6, 5.2, 0], "m3": [1.5, 4.9, 0], "m4": [-1.5, 4.9, 0]}, look=CDAY,
      do=[fc("ch", "smile")] + [fc(k, "smile") for k in ("ro", "m0", "m1", "m2", "m3", "m4")] + [pose("ch", WAVE_SMALL, "w1", keep=True), pose("ro", CHEER, "w2", keep=True), pose("m0", WAVE_SMALL, "w2", keep=True)],
      props=[P("gp_num30", 0.0, 6.0, 7.6, name="n30", show="w1+0.1"), mk("view", 0.0, 7.4, -2.6, 9.0, 11.0)],
      shots=[vshot(0, "view", 0.64, el=2, fov=56)],
      sfx=[["gp_class_amb", 0.0, 0.35], ["gp_pop", "w1+0.1", 0.45]]),
    # 2a 그런데 졸업 사진엔,
    B(CLASS, {"ch": [0.0, 8.0, 0]}, look=CDAY, text="그런데 졸업 사진엔,",
      do=[hold("ch", "gp_ph_a", 0), pose("ch", HOLDP, 0.0, keep=True), fc("ch", "neutral"), fc("ch", "worried", "w2")],
      shots=[sh(0, "ch", 0.40, "chest", -8, el=2, fov=52, move="push", amount=0.1, **W)],
      sfx=[["gp_paper", 0.0, 0.5]]),
    # 2b 31명이 찍혀 있었다
    B(CLASS, {}, look=CDAY, text="서른한 명이 찍혀 있었다.",
      props=[board("gp_pic_a", z=0.7, y=6.0), P("gp_num31", 0.0, 6.4, 8.5, name="n31", show="w0+0.2"), mk("cv", 0.0, 6.3, 0.2, 9.6, 9.8)],
      shots=[vshot(0, size=0.47, fov=60)],
      sfx=[["gp_count", 0.0, 0.5], ["gp_sting", "w0+0.2", 0.4]]),
    # 3a 나는 채이. 세 번을 다시 셌다
    B(CLASS, {"ch": [0.0, 8.0, 0]}, look=CDAY, text="나는 채이. 세 번을 다시 셌다.",
      do=[fc("ch", "smile"), pose("ch", WAVE_SMALL, 0.0), hold("ch", "gp_ph_a", "w2"), pose("ch", STARE, "w2+0.1", keep=True), fc("ch", "determined", "w2")],
      shots=[sh(0, "ch", 0.40, "chest", 8, el=0, fov=52, move="push", amount=0.06, **W), sh("w3", "ch", 0.46, "chest", -6, el=2, fov=50, move="push", amount=0.08, **W)],
      sfx=[["gp_count", "w3", 0.55]]),
    # 3b 그래도, 31명
    B(CLASS, {"ch": [1.6, 8.0, 0], "ro": [-3.0, 6.4, 330]}, look=CDAY, text="그래도, 서른한 명.",
      do=[hold("ch", "gp_ph_a", 0), pose("ch", STARE, 0.0, keep=True), fc("ch", "shock"), fc("ro", "worried"), look("ro", 30, 0, 0.0)],
      shots=[sh(0, "ch", 0.42, "chest", 0, el=-2, fov=54, move="push", amount=0.12, **W)],
      sfx=[["gp_sting", "w1", 0.4]]),
    # 4 맨 뒷줄 끝. 처음 보는 남자애가, 웃고 있었다
    B(CLASS, {}, look=CDAY,
      props=[board("gp_pic_a", y=6.0, hide="w3"), board("gp_zoom_a", y=6.0, show="w3"), mk("cv", 0.0, 6.3, 1.2, 9.6, 6.6)],
      shots=[vshot(0), vshot("w3", size=0.37)],
      sfx=[["gp_paper", 0.0, 0.4], ["gp_eerie", "w3", 0.5]]),
    # 5 로운: 야, 얘 누구야? 넌 알아?
    B(CLASS, {"ro": [-2.3, 8.0, 335], "ch": [2.4, 8.0, 30]}, look=CDAY,
      do=[hold("ro", "gp_ph_a", 0), pose("ro", OFFER, 0.0, keep=True), fc("ro", "shock"), fc("ch", "worried"), pose("ch", SHRUG, "w3", keep=True)],
      shots=[sh(0, "ro", 0.40, "chest", -8, el=0, fov=52, move="push", amount=0.06, **W), sh("w3", ["ro", "ch"], 0.3, "chest", 0, el=4, fov=52, **W)],
      sfx=[["gp_comic", 0.0, 0.35]]),
    # 6a 반 애들한테 전부 물어봤다
    B(CLASS, {"ch": [2.6, 7.6, 55], "m6": [-2.4, 7.4, 330]}, look=CDAY, text="반 애들한테 전부 물어봤다.",
      do=[hold("ch", "gp_ph_a", 0), pose("ch", LOWOFFER, 0.0, keep=True), fc("ch", "determined")] + [fc(k, "neutral") for k in ("m6",)] + [look("m6", -12, 12, 0.0), pose("m6", SHRUG, "w3", keep=True)],
      shots=[sh(0, ["ch", "m6"], 0.3, "chest", 0, el=4, fov=52, move="push", amount=0.05, **W)],
      sfx=[["gp_class_amb", 0.0, 0.3]]),
    # 6b 아는 애가, 한 명도 없었다
    B(CLASS, {"m8": [0.0, 6.4, 0], "m9": [4.7, 4.4, 0], "m10": [-4.7, 4.4, 0]}, look=CDAY, text="아는 애가, 한 명도 없었다.",
      do=[pose(k, SHRUG_S, "w%d" % j, keep=True) for j, k in enumerate(("m9", "m8", "m10"))] + [fc(k, "worried") for k in ("m8", "m9", "m10")] + [look(k, 14, 0, "w2") for k in ("m8", "m9", "m10")] + [look(k, -14, 0, "w2+0.35") for k in ("m8", "m9", "m10")],
      shots=[sh(0, ["m8", "m9", "m10"], 0.27, "chest", 0, el=2, fov=52, move="push", amount=0.05, **W)],
      sfx=[["gp_comic", "w0", 0.3], ["gp_comic", "w1", 0.3], ["gp_comic", "w2", 0.35]]),
    # 7a 그런데 호랑이 담임 선생님은,
    B(CLASS, {"te": [0.0, 7.0, 0]}, look=CDAY, text="그런데 호랑이 선생님은,",
      do=[fc("te", "cold"), pose("te", ARMS_X, 0.0, keep=True)],
      shots=[sh(0, "te", "medium", "chest", 6, el=-8, fov=56, move="push", amount=0.1, **W)],
      sfx=[["gp_whoosh", 0.0, 0.35]]),
    # 7b 사진을 보자마자 얼굴이 하얘졌다
    B(CLASS, {"te": [-2.2, 7.0, 330], "ch": [2.6, 7.6, 50]}, look=CDAY, text="사진을 보자 얼굴이 하얘졌다.",
      do=[hold("ch", "gp_ph_a", 0), pose("ch", LOWOFFER, 0.0, keep=True), fc("ch", "neutral"), fc("te", "cold"), fc("te", "fear", "w1"), pose("te", FLINCH, "w1", keep=True), fc("ch", "shock", "w2")],
      shots=[sh(0, ["te", "ch"], 0.3, "chest", 0, el=4, fov=52, **W), sh("w1+0.3", "te", 0.5, "chest", -10, el=0, fov=50, move="push", amount=0.12, **W)],
      sfx=[["gp_heart", "w1", 0.5], ["gp_sting", "w1", 0.4]]),
    # 8 담임: 이 사진, 당장 갖다 버려!
    B(CLASS, {"te": [-2.2, 7.0, 330], "ch": [2.8, 7.4, 40], "ro": [0.4, 5.0, 0]}, look=CDAY,
      do=[fc("te", "scream"), pose("te", POINT, 0.0, keep=True), fc("ch", "shock"), fc("ro", "fear")],
      shots=[sh(0, "te", "medium", "chest", -8, el=-4, fov=54, move="push", amount=0.06, **W), sh("w2", ["te", "ch"], 0.3, "chest", 0, el=4, fov=52, **W)],
      sfx=[["gp_whoosh", 0.0, 0.4]]),
    # 9 수상했다. 그래서 나는, 사진을 몰래 챙겼다
    B(CLASS, {"ch": [0.0, 8.0, 0]}, look="gp_class_sunset",
      do=[hold("ch", "gp_ph_a", 0), fc("ch", "cold"), pose("ch", THINK, 0.0), pose("ch", STARE, "w1", keep=True), look("ch", 14, 0, "w2"), look("ch", -14, 0, "w3"), look("ch", 0, 0, "w4"), fc("ch", "smug", "w4")],
      shots=[sh(0, "ch", 0.40, "chest", 8, el=0, fov=50, move="push", amount=0.05, **W), sh("w1", "ch", 0.36, "chest", -6, el=6, fov=52, move="push", amount=0.08, **W)],
      sfx=[["gp_paper", "w3", 0.55]]),
    # 10a 그날 밤, 사진을 다시 봤다
    B(ROOM, {"cp": [0.0, 7.0, 0]}, look=RNIGHT, text="그날 밤, 다시 봤다.",
      do=[hold("cp", "gp_ph_a", 0), pose("cp", STARE, 0.0, keep=True), fc("cp", "neutral"), fc("cp", "worried", "w2")],
      shots=[sh(0, "cp", 0.40, "chest", -8, el=4, fov=52, move="push", amount=0.1, **W)],
      sfx=[["gp_cricket", 0.0, 0.35]]),
    # 10b 그 애가, 한 줄 앞에 서 있었다
    B(ROOM, {}, look=RNIGHT, text="그 애가, 한 줄 앞에 있었다.",
      props=[board("gp_pic_a", y=6.0, hide="w2"), board("gp_pic_b", y=6.0, show="w2", hide="w4"), board("gp_zoom_b", y=6.0, show="w4"), mk("cv", 0.0, 6.3, 1.2, 9.6, 6.6)],
      shots=[vshot(0)],
      sfx=[["gp_slide", "w2-0.1", 0.6], ["gp_eerie", "w2", 0.5]]),
    # 11a 눈을 비비고, 다시 봤다
    B(ROOM, {"cp": [0.0, 7.0, 0]}, look=RNIGHT, text="눈을 비비고, 다시 봤다.",
      do=[pose("cp", RUBEYE, 0.0, keep=True), fc("cp", "worried"), pose("cp", {"arms.swing": (60, 60), "arms.raise": (-20, -20), "head.nod": 14}, "w2", keep=True), fc("cp", "awe", "w2")],
      shots=[sh(0, "cp", "medium", "chest", 6, el=2, fov=52, move="push", amount=0.12, **W)]),
    # 11b 또, 한 줄 앞
    B(ROOM, {}, look=RNIGHT, text="또, 한 줄 앞.",
      props=[board("gp_zoom_b", y=6.0, hide="w1"), board("gp_zoom_c", y=6.0, show="w1"), mk("cv", 0.0, 6.3, 1.2, 9.6, 6.6)],
      shots=[vshot(0)],
      sfx=[["gp_slide", "w1-0.1", 0.65], ["gp_heart", "w1", 0.5]]),
    # 12 채이: 우, 움직였어!
    B(ROOM, {"cp": [0.0, 7.0, 0]}, look=RNIGHT,
      do=[fc("cp", "scream"), pose("cp", SCARED, 0.0, keep=True), pose("cp", GUARD, "w1", keep=True)],
      shots=[sh(0, "cp", "medium", "chest", -6, el=2, fov=56, move="push", amount=0.14, **W)],
      sfx=[["gp_sting", 0.0, 0.5]]),
    # 13b 그 애는 맨 앞줄까지 와 있었다
    B(ROOM, {}, look="gp_room_morning", 
      props=[board("gp_pic_c", y=6.0, hide="w1"), board("gp_pic_d", y=6.0, show="w1", hide="w3"), board("gp_zoom_d", y=6.0, show="w3"), mk("cv", 0.0, 6.3, 1.2, 9.6, 6.6)],
      shots=[vshot(0), vshot("w3", size=0.37)],
      sfx=[["gp_slide", "w1-0.1", 0.65], ["gp_eerie", "w3", 0.5]]),
    # 14 로운: 이거 귀신이잖아! 태우자!
    B(CLASS, {"ro": [-2.4, 8.0, 335], "ch": [2.6, 7.6, 35]}, look=CDAY,
      do=[fc("ro", "scream"), pose("ro", FAN, 0.0, keep=True), hold("ro", "gp_match", "w2"), pose("ro", HOLD_UP, "w2", keep=True), hold("ch", "gp_ph_d", 0), pose("ch", STARE, 0.0, keep=True), fc("ch", "shock")],
      shots=[sh(0, "ro", "medium", "chest", -8, el=0, fov=54, move="push", amount=0.06, **W), sh("w2", ["ro", "ch"], 0.3, "chest", 0, el=4, fov=52, **W)],
      sfx=[["gp_comic", 0.0, 0.4], ["gp_whoosh", "w2", 0.35]]),
    # 15 채이: 잠깐. 얘, 뭘 가리키고 있어
    B(CLASS, {"ch": [2.2, 8.0, 20], "ro": [-2.6, 7.6, 330]}, look=CDAY,
      do=[hold("ch", "gp_ph_d", 0), pose("ch", STARE, 0.0, keep=True), fc("ch", "determined"), fc("ch", "awe", "w2"), fc("ro", "worried"), look("ro", -35, 10, "w1")],
      shots=[sh(0, "ch", 0.40, "chest", 8, el=0, fov=52, move="push", amount=0.1, **W)],
      sfx=[["gp_truth", "w2", 0.35]]),
    # 16a 손끝이 가리킨 곳은,
    B(CLASS, {}, look=CDAY, text="손끝이 가리킨 곳은,",
      props=[board("gp_zoom_point", y=6.0), mk("cv", 0.0, 6.3, 1.2, 9.6, 6.6)],
      shots=[vshot(0, size=0.37)],
      sfx=[["gp_slide", 0.0, 0.4]]),
    # 16b 학교 종탑이었다
    B(STEPS, {}, look="gp_steps_day", text="학교 종탑이었다.",
      props=[mk("tv", 5.0, 2.0, 0.0, 12.0, 21.0)],
      shots=[sh(0, "prop:tv", 0.8, "chest", 25, el=-7, fov=66, move="pull", amount=0.03, **W)],
      sfx=[["gp_bell", 0.1, 0.5]]),
    # 17 우리는 밤에, 몰래 학교로 숨어들었다
    B(STEPS, {"ch": [2.2, 14.0, 180], "ro": [-2.2, 15.6, 180]}, look="gp_steps_night",
      do=[walk("ch", 2.2, 9.0, 0.0), walk("ro", -2.2, 10.6, 0.0), fc("ch", "determined"), fc("ro", "fear"), turn("ro", 330, "w3"), look("ro", 20, 0, "w4")],
      shots=[sh(0, ["ch", "ro"], 0.3, "chest", 0, el=8, fov=58, move="push", amount=0.05, **W)],
      sfx=[["gp_wind", 0.0, 0.4], ["gp_cricket", 0.0, 0.3]]),
    # 18 로운: 나 안 무서워. 진짜 안 무서워. 손만 잡아 줘
    B(CORR, {"ro": [-1.9, 4.0, 0], "ch": [1.9, 4.6, 0]}, look="gp_corr_night",
      do=[fc("ro", "smug"), pose("ro", ARMS_X, 0.0, keep=True), fc("ro", "worried", "w3"), fc("ro", "teary", "w6"), pose("ro", {"larm.swing": 40, "larm.raise": 40, "rarm.swing": 60, "rarm.raise": -30, "head.tilt": 8}, "w6", keep=True), fc("ch", "neutral"), look("ch", 14, 0, "w6"), fc("ch", "cold", "w6")],
      shots=[sh(0, "ro", "medium", "chest", -8, el=0, fov=54, move="push", amount=0.05, **W), sh("w5", ["ro", "ch"], 0.3, "chest", 0, el=4, fov=52, move="push", amount=0.05, **W)],
      sfx=[["gp_wind", 0.0, 0.3], ["gp_comic", "w6", 0.4]]),
    # 19 삐걱. 계단을 오르는데, 로운이가 멈춰 섰다
    B(STAIR, {"ch": [2.0, 1.0, 0], "ro": [-2.0, -1.0, 0]}, look="gp_stair_night",
      do=[walk("ch", 1.9, 3.9, 0.0), walk("ro", -2.0, 2.2, 0.0), fc("ch", "worried"), fc("ro", "worried"), fc("ro", "fear", "w3"), look("ro", 30, 0, "w3"), fc("ch", "shock", "w4"), look("ch", 14, 0, "w4")],
      shots=[sh(0, ["ch", "ro"], 0.3, "chest", 0, el=8, fov=54, move="push", amount=0.05, **W)],
      sfx=[["gp_creak", 0.0, 0.65], ["gp_step_wood", "w1", 0.5]]),
    # 20 로운: 채이야. 우리 둘인데, 왜 발소리가 셋이야?
    B(STAIR, {"ro": [-2.0, 4.0, 340], "ch": [2.2, 4.0, 25]}, look="gp_stair_night",
      do=[fc("ro", "fear"), pose("ro", SCARED, 0.0, keep=True), fc("ch", "worried"), fc("ch", "shock", "w4"), pose("ch", GUARD, "w5", keep=True)],
      props=[P("gp_steps3", 0.0, 2.0, 7.4, name="st3", show="w3", delay="w3"), mk("view", 0.0, 3.4, 0.0, 8.8, 10.4)],
      shots=[sh(0, "ro", "medium", "chest", -8, el=0, fov=54, move="push", amount=0.05, **W), vshot("w3", "view", 0.58, el=4, fov=54)],
      sfx=[["gp_heart", 0.0, 0.5], ["gp_step3", "w3", 0.65]]),
    # 21 우리는 종탑 꼭대기까지, 죽어라 뛰었다 (앞으로 달려오다가, 컷이 바뀌면 등을 보이며 계단 쪽으로)
    B(STAIR, {"ch": [2.8, -8.6, 0], "ro": [-2.8, -9.4, 0], "c2": [2.8, 7.4, 180], "r2": [-2.8, 8.6, 180]}, look="gp_stair_night",
      do=[run("ch", 2.8, 9.6, 0.0, pace=0.7, stride=0.59), run("ro", -2.8, 8.8, 0.0, pace=0.7, stride=0.59), fc("ch", "scream"), fc("ro", "scream"),
          dict(who="c2", do="hide", at=-1.0), dict(who="r2", do="hide", at=-1.0), dict(who="ch", do="hide", at="w3"), dict(who="ro", do="hide", at="w3"),
          dict(who="c2", do="show", at="w3"), dict(who="r2", do="show", at="w3"),
          run("c2", 2.8, -6.4, "w3-0.15", pace=0.66, stride=0.48), run("r2", -2.8, -5.2, "w3-0.15", pace=0.66, stride=0.48)],
      shots=[sh(0, ["ch", "ro"], 0.28, "chest", 0, el=10, fov=56, follow=True, **W), sh("w3", ["c2", "r2"], 0.29, "chest", 0, el=15, fov=56, follow=True, **W)],
      sfx=[["gp_run_wood", 0.0, 0.65], ["gp_heart", 0.0, 0.4]]),
    # 22 거기엔, 먼지 쌓인 나무 상자가 하나 있었다
    B(BELFRY, {"ch": [3.3, 1.2, 40], "ro": [-3.3, 1.2, 320]}, look=BNIGHT,
      do=[hold("ch", "gp_flash", 0), pose("ch", OFFER, 0.0, keep=True), fc("ch", "awe"), fc("ro", "worried"), look("ro", -20, 14, "w2")],
      props=[P("gp_box", 0.0, 2.6, 0, name="box")],
      shots=[sh(0, ["ch", "ro"], 0.3, "chest", 0, el=4, fov=64, move="push", amount=0.12, **W)],
      sfx=[["gp_wind", 0.0, 0.35], ["gp_truth", "w2", 0.3]]),
    # 23a 상자 안엔, 30년 전 졸업장
    B(BELFRY, {"ch": [2.8, -0.8, 15], "ro": [-2.8, -0.8, 345]}, look=BNIGHT, text="상자 안엔, 삼십 년 전 졸업장이 한 장.",
      do=[pose("ch", PEER, 0.0, keep=True), pose("ro", PEER, 0.0, keep=True), fc("ch", "awe"), fc("ro", "awe")],
      props=[P("gp_box_open", 0.0, 2.6, 0, name="box"), P("gp_dust", 0.0, 2.6, 0, name="dust", hide=1.4)],
      shots=[sh(0, ["ch", "ro"], 0.3, "chest", 0, el=25, fov=54, move="push", amount=0.08, **W)],
      sfx=[["gp_box", 0.0, 0.65], ["gp_dust", 0.15, 0.5]]),
    # 24a 그리고 별 모양 배지
    B(BELFRY, {}, look=BNIGHT, text="그리고 별 배지.",
      props=[P("gp_star_big", 0.0, 2.0, 2.0, name="star"), mk("cv", 0.0, 2.2, 1.0, 7.4, 7.4)],
      shots=[vshot(0, size=0.42)],
      sfx=[["gp_star", 0.1, 0.55]]),
    # 24b 사진 속 그 애가, 달고 있던 거였다
    B(BELFRY, {}, look=BNIGHT, text="사진 속 그 애 거였다.",
      props=[board("gp_zoom_d", y=5.5), mk("cv", 0.0, 5.8, 1.2, 9.6, 6.6)],
      shots=[vshot(0, size=0.37)],
      sfx=[["gp_truth", "w3", 0.45]]),
    # 25a 채이: 졸업장 이름이, 한가람?
    B(BELFRY, {}, look=BNIGHT, text="졸업장 이름이, 한가람?",
      props=[P("gp_diploma_big", 0.0, 5.5, 1.4, name="dip"), mk("cv", 0.0, 5.8, 1.2, 9.6, 6.6)],
      shots=[vshot(0)],
      sfx=[["gp_paper", 0.0, 0.4]]),
    # 25b 이거, 우리 담임 선생님이잖아!
    B(BELFRY, {"ch": [2.3, 4.0, 20], "ro": [-2.3, 4.0, 340]}, look=BNIGHT, text="이거, 우리 담임 선생님이잖아.",
      do=[hold("ch", "gp_diploma_flat", 0), pose("ch", STARE, 0.0, keep=True), fc("ch", "scream"), fc("ro", "shock"), pose("ro", GUARD, "w2", keep=True)],
      shots=[sh(0, ["ch", "ro"], 0.3, "chest", 0, el=2, fov=52, move="push", amount=0.12, **W)],
      sfx=[["gp_sting", "w1", 0.55]]),
    # 26a 그때, 문이 벌컥 열렸다
    B(BELFRY, {"ch": [3.8, 5.0, 60], "ro": [1.2, 6.6, 60]}, look=BNIGHT, text="그때, 문이 벌컥 열렸다.",
      do=[fc("ch", "shock"), fc("ro", "scream"), turn("ch", 120, "w1"), turn("ro", 120, "w1"), pose("ro", GUARD, "w2", keep=True)],
      props=[P("gp_door", -8.0, -3.0, 0, name="d0", yaw=0, hide="w2"), P("gp_door_slam", -8.0, -3.0, 0, name="d1", yaw=0, show="w2", delay="w2"), mk("dv", -6.2, -1.6, 0.0, 6.0, 8.0)],
      shots=[sh(0, "prop:dv", 0.46, "chest", -12, el=4, fov=54, move="push", amount=0.06, **W)],
      sfx=[["gp_heart", 0.0, 0.5], ["gp_slam", "w2", 0.7]]),
    # 26b 세 번째 발소리의 주인이었다
    B(BELFRY, {"te": [-1.0, -2.0, 0]}, look=BNIGHT, text="세 번째 발소리였다.",
      do=[walk("te", -0.4, 3.0, 0.0), fc("te", "cold")],
      shots=[sh(0, "te", "wide", "chest", 0, el=-4, fov=54, move="push", amount=0.1, **W)],
      sfx=[["gp_step_wood", 0.0, 0.6]]),
    # 27 담임: 그 사진, 안 버렸구나
    B(BELFRY, {"te": [-2.2, 4.0, 335], "ch": [2.6, 4.2, 40]}, look=BNIGHT,
      do=[fc("te", "calm_sad"), look("te", 0, 10, "w2"), hold("ch", "gp_ph_d", 0), pose("ch", HOLDP, 0.0, keep=True), fc("ch", "worried")],
      shots=[sh(0, "te", "medium", "chest", -8, el=2, fov=52, move="push", amount=0.08, **W)],
      sfx=[["gp_wind", 0.0, 0.3]]),
    # 28 선생님은 한참 만에, 입을 열었다
    B(BELFRY, {"te": [0.0, -2.6, 0], "ch": [3.5, 2.4, 30], "ro": [-3.5, 2.4, 330]}, look=BNIGHT,
      do=[sitf("te"), sitf("ch"), sitf("ro"), fc("te", "calm_sad"), look("te", 0, 14, 0.0), look("te", 0, -2, "w3"), fc("ch", "worried"), fc("ro", "worried")],
      shots=[sh(0, ["te", "ch", "ro"], "wide", "chest", 0, el=8, fov=54, move="push", amount=0.08, **W)],
      sfx=[["gp_wind", 0.0, 0.3]]),
    # 29a 담임: 30년 전 졸업식 날, 눈이 엄청 왔어
    B(STEPS, {}, look="gp_steps_snow", text="삼십 년 전 졸업식 날, 눈이 엄청 왔어.",
      props=[P("gp_snowfall", 0.0, -9.0, 0, name="snow"), mk("sv", 0.0, 0.0, 0.0, 12.0, 14.0)],
      shots=[sh(0, "prop:sv", 0.6, "chest", 0, el=6, fov=54, move="push", amount=0.08, **W)],
      sfx=[["gp_snow_wind", 0.0, 0.5]]),
    # 29b 그날 아침, 동생이 쓰러졌지
    B(SNOW, {"ks": [0.0, 4.0, 15]}, look=SDAY, text="그날 아침, 동생이 쓰러졌지.",
      do=[fc("ks", "fear"), look("ks", 30, 0, "w2")],
      props=[P("gp_snowfall", 0.0, -9.0, 0, name="snow")],
      shots=[sh(0, "ks", "medium", "chest", 14, el=4, fov=52, move="push", amount=0.08, **W)],
      sfx=[["gp_snow_wind", 0.0, 0.4], ["gp_heart", "w2", 0.4]]),
    # 30 열세 살 선생님은, 동생을 업고 눈길을 달렸다
    B(SNOW, {"ks": [0.0, -21.5, 0]}, look=SDAY,
      do=[run("ks", 0.0, 12.0, 0.0, pace=0.62, stride=0.56), fc("ks", "grit")],
      props=[P("gp_snowfall", 0.0, -35.5, 0, name="snow")],
      shots=[sh(0, "ks", "wide", "chest", 12, el=8, fov=54, follow=True, **W), sh("w4", "ks", "medium", "chest", -20, el=2, fov=54, follow=True, **W)],
      sfx=[["gp_snow_step", 0.0, 0.6], ["gp_snow_step", 1.9, 0.6], ["gp_snow_wind", 0.0, 0.4]]),
    # 31a 동생은 살았다
    B(SNOW, {"ks": [0.0, 4.0, 340]}, look=SDAY, text="동생은 살았다.",
      do=[fc("ks", "teary"), fc("ks", "smile", "w1")],
      props=[P("gp_snowfall", 0.0, -9.0, 0, name="snow")],
      shots=[sh(0, "ks", "medium", "chest", -12, el=2, fov=52, move="push", amount=0.1, **W)],
      sfx=[["gp_warm", "w1", 0.45]]),
    # 31b 하지만 학교에 왔을 땐, 모두 떠난 뒤였다
    B(STEPS, {"ki": [0.0, 13.0, 180]}, look="gp_steps_snow", text="하지만 학교엔, 아무도 없었다.",
      do=[pose("ki", {"torso.pitch": 8, "head.nod": 16, "arms.swing": (4, 4)}, "w2", keep=True), fc("ki", "calm_sad")],
      props=[P("gp_snowfall", 0.0, -9.0, 0, name="snow")],
      shots=[sh(0, "ki", "wide", "chest", 0, el=6, fov=60, move="pull", amount=0.14, **W)],
      sfx=[["gp_snow_wind", 0.0, 0.5]]),
    # 32a 담임: 나만, 졸업 사진에 없어
    B(BELFRY, {"te": [0.0, 2.0, 0]}, look=BNIGHT, text="나만, 졸업 사진에 없어.",
      do=[sitf("te"), pose("te", {"rarm.swing": 80, "rarm.raise": -16, "head.nod": 14}, 0.0, keep=True), fc("te", "calm_sad"), fc("te", "teary", "w2")],
      shots=[sh(0, "te", 0.33, "chest", 8, el=4, fov=52, move="push", amount=0.08, **W)]),
    # 32b 그게 참, 오래 남더라
    B(BELFRY, {"te": [-2.4, 2.0, 340], "ch": [2.6, 2.6, 30]}, look=BNIGHT, text="그게 참, 오래 남더라.",
      do=[sitf("te"), sitf("ch"), fc("te", "teary"), fc("te", "smile", "w2"), fc("ch", "teary"), look("ch", 12, 0, 0.0)],
      shots=[sh(0, ["te", "ch"], 0.3, "chest", 0, el=6, fov=52, move="push", amount=0.08, **W)],
      sfx=[["gp_wind", 0.0, 0.25]]),
    # 33 사진 속 그 애는, 귀신이 아니었다
    B(BELFRY, {}, look=BNIGHT,
      props=[board("gp_zoom_d", y=5.5), mk("cv", 0.0, 5.8, 1.2, 9.6, 6.6)],
      shots=[vshot(0, size=0.37)],
      sfx=[["gp_truth", "w3", 0.5]]),
    # 34 30년 동안 졸업을 기다린, 선생님의 마음이었다
    B(STEPS, {"ki": [2.0, 9.0, 15], "te": [-2.2, 8.0, 345]}, look="gp_steps_day",
      do=[fc("ki", "smile"), fc("te", "teary"), look("te", -30, 10, "w3"), look("ki", 30, -10, "w4"), fc("te", "smile", "w5")],
      shots=[sh(0, "ki", "medium", "chest", 4, el=0, fov=52, move="push", amount=0.05, **W), sh("w3", ["ki", "te"], 0.3, "chest", 0, el=2, fov=52, move="push", amount=0.05, **W)],
      sfx=[["gp_warm", "w4", 0.5]]),
    # 35 채이: 로운아. 애들 다 불러
    B(CLASS, {"ch": [2.2, 8.0, 25], "ro": [-2.5, 7.8, 330]}, look=CDAY,
      do=[fc("ch", "determined"), pose("ch", FIST, "w1", keep=True), fc("ro", "worried"), fc("ro", "smile", "w2"), pose("ro", FIST, "w2", keep=True)],
      shots=[sh(0, ["ch", "ro"], 0.3, "chest", 0, el=0, fov=52, move="push", amount=0.12, **W)],
      sfx=[["gp_whoosh", 0.0, 0.35]]),
    # 36 다음 날, 우리는 졸업식을 하나 더 열었다
    B(GYM, {"te": [0.0, 3.0, 0], "m0": [2.8, -1.6, 350], "m1": [-2.8, -1.6, 10], "ro": [-4.6, 3.4, 30], "ch": [4.6, 3.4, 330]}, look=GDAY,
      do=[fc("te", "shock"), pose("te", GUARD, "w2", keep=True)] + [fc(k, "laugh") for k in ("m0", "m1", "ro", "ch")] + [pose(k, WAVE_SMALL, "w%d" % (1 + j), keep=True) for j, k in enumerate(("m0", "m1"))] + [q for k in ("ro", "ch") for q in shake(k, CLAP, CLAP2, 0.2, 12, 0.24)],
      props=[P("gp_confetti", 0.0, -2.0, 0, name="cf")],
      shots=[sh(0, ["te", "ch", "ro"], 0.3, "chest", 0, el=8, fov=58, move="pull", amount=0.08, **W)],
      sfx=[["gp_popper", "w1", 0.55], ["gp_popper", "w3", 0.5], ["gp_clap", "w2", 0.5]]),
    # 37a 채이: 한가람. 30년 지각했지만,
    B(GYM, {"ch": [0.0, 4.0, 0]}, look=GDAY, text="한가람. 삼십 년 지각했지만,",
      do=[hold("ch", "gp_diploma_flat", 0), pose("ch", STARE, 0.0, keep=True), fc("ch", "proud")],
      shots=[sh(0, "ch", 0.40, "chest", 6, el=0, fov=52, move="push", amount=0.08, **W)],
      sfx=[["gp_paper", 0.0, 0.4]]),
    # 37b 졸업을 축하합니다!
    B(GYM, {"ch": [2.5, 4.0, 50], "te": [-2.4, 4.0, 320], "m0": [1.6, -1.6, 0], "m1": [-1.6, -1.6, 0]}, look=GDAY, text="졸업을 축하합니다.",
      do=[hold("ch", "gp_diploma", 0), pose("ch", LOWOFFER, 0.0, keep=True), fc("ch", "laugh"), fc("te", "teary"), fc("m0", "laugh"), fc("m1", "laugh"), pose("m0", WAVE_SMALL, "w1", keep=True), pose("m1", WAVE_SMALL, "w1", keep=True)],
      props=[P("gp_confetti", 0.0, -2.0, 0, name="cf")],
      shots=[sh(0, ["ch", "te"], 0.3, "chest", 0, el=4, fov=52, move="push", amount=0.08, **W)],
      sfx=[["gp_popper", "w1", 0.55], ["gp_clap", 0.2, 0.55]]),
    # 38 호랑이 선생님이, 아이처럼 엉엉 울었다
    B(GYM, {"te": [0.0, 4.0, 0], "ch": [3.2, 1.6, 340], "ro": [-3.2, 1.6, 20]}, look=GDAY,
      do=[hold("te", "gp_diploma", 0), fc("te", "teary"), fc("te", "cry", "w2"), pose("te", {"rarm.swing": 60, "rarm.raise": -30, "larm.swing": 130, "larm.raise": -34, "head.nod": 12}, "w2", keep=True), fc("ch", "smile"), fc("ro", "cry")],
      shots=[sh(0, "te", "medium", "chest", -6, el=2, fov=52, move="push", amount=0.05, **W), sh("w3", ["te", "ch", "ro"], "wide", "chest", 0, el=4, fov=52, **W)],
      sfx=[["gp_warm", "w1", 0.45]]),
    # 39a 사진도 다시 찍었다
    B(STEPS, {"gr": [2.2, 12.0, 25]}, look="gp_steps_day", text="사진도 다시 찍었다.",
      do=[fc("gr", "smile"), pose("gr", OFFER, 0.0, keep=True)],
      props=[P("gp_camera_old", -1.6, 12.6, 0, name="cam")],
      shots=[sh(0, ["gr", "prop:cam"], "wide", "chest", 0, el=2, fov=52, move="push", amount=0.08, **W)],
      sfx=[["gp_pop", 0.1, 0.35]]),
    # 39b 이번엔 선생님이, 맨 앞줄 가운데
    B(STEPS, GROUP, look="gp_steps_day", text="선생님은, 맨 앞줄 가운데.",
      do=[fc("te", "laugh")] + [fc(k, "smile") for k in ("ch", "ro", "m0", "m1", "m2", "m3", "m4", "m5", "m6", "m7", "m8", "m9", "m10")],
      shots=[sh(0, ["te", "ch", "ro"], 0.245, "chest", 0, el=8, fov=56, move="push", amount=0.04, **W)],
      sfx=[["gp_warm", "w1", 0.4]]),
    # 40 사진사 할아버지: 자, 웃어요! 하나, 둘, 셋!
    B(STEPS, {"gr": [1.9, 11.6, 10]}, look="gp_steps_day",
      do=[fc("gr", "laugh"), pose("gr", CHEER, "w1"), pose("gr", HOLD_UP, "w2", keep=True)],
      props=[P("gp_camera_old", -2.0, 12.4, 0, name="cam", show="w2"), P("gp_flashpop", -2.0, 13.4, 4.4, name="fl", show="w4+0.1", delay="w4+0.1")],
      shots=[sh(0, "gr", "medium", "chest", 6, el=0, fov=52, **W), sh("w2", ["gr", "prop:cam"], "wide", "chest", 0, el=2, fov=52, move="push", amount=0.06, **W)],
      sfx=[["gp_shutter", "w4+0.1", 0.65]]),
    # 41 찰칵. 옛날 사진 속 그 애는, 손을 흔들며 사라졌다
    B(CLASS, {}, look="gp_class_sunset",
      props=[board("gp_zoom_wave", y=6.0, hide="w4"), board("gp_pic_wave", y=6.0, show="w4", hide="w6"), board("gp_pic_gone", y=6.0, show="w6"), mk("cv", 0.0, 6.3, 1.2, 9.6, 6.6)],
      shots=[vshot(0, size=0.37), vshot("w4")],
      sfx=[["gp_shutter", 0.0, 0.5], ["gp_vanish", "w6-0.2", 0.6]]),
    # 42a 새 사진엔 우리 반 30명, 선생님까지 31명
    B(CLASS, {}, look=CDAY, text="새 사진엔, 선생님까지 서른한 명.",
      props=[board("gp_pic_new", z=0.7, y=6.0), P("gp_num31", 0.0, 6.4, 8.5, name="n31", show="w3"), mk("cv", 0.0, 6.3, 0.2, 9.6, 9.8)],
      shots=[vshot(0, size=0.47, fov=60)],
      sfx=[["gp_paper", 0.0, 0.45], ["gp_pop", "w3", 0.45]]),
    # 42b 이제 딱 맞았다
    B(CLASS, {"ch": [2.5, 8.0, 15], "ro": [-2.7, 8.0, 345]}, look=CDAY, text="이제 딱 맞았다.",
      do=[fc("ch", "laugh"), fc("ro", "neutral"), hold("ro", "gp_ph_new2", 0), pose("ro", STARE, 0.0, keep=True), pose("ch", FIST, "w1", keep=True)],
      shots=[sh(0, ["ch", "ro"], 0.3, "chest", 0, el=2, fov=52, move="push", amount=0.08, **W)],
      sfx=[["gp_warm", "w1", 0.4]]),
    # 43 로운: 채이야. 다시 세 봐. 32명이야
    B(CLASS, {"ro": [-2.2, 8.0, 345], "ch": [2.4, 7.8, 30]}, look=CDAY,
      do=[hold("ro", "gp_ph_new2", 0), pose("ro", STARE, 0.0, keep=True), fc("ro", "worried"), fc("ro", "fear", "w4"), fc("ch", "smile"), fc("ch", "shock", "w4")],
      props=[P("gp_num32", 0.0, 6.0, 7.6, name="n32", show="w4"), mk("view", 0.0, 7.4, 0.0, 8.8, 10.8)],
      shots=[sh(0, "ro", 0.40, "chest", -8, el=0, fov=52, move="push", amount=0.06, **W), vshot("w4-0.05", "view", 0.58, el=4, fov=54)],
      sfx=[["gp_heart", 0.0, 0.4], ["gp_sting", "w4", 0.5]]),
    # 44 맨 뒷줄 끝. 처음 보는 꼬마가, 낡은 카메라를 메고 웃고 있었다
    B(CLASS, {}, look=CDAY,
      props=[board("gp_pic_new2", y=6.0, hide="w3"), board("gp_zoom_new2", y=6.0, show="w3"), mk("cv", 0.0, 6.3, 1.2, 9.6, 6.6)],
      shots=[vshot(0), vshot("w3", size=0.37)],
      sfx=[["gp_eerie", 0.0, 0.35], ["gp_truth", "w6", 0.45]]),
    # 45 평생 남만 찍어 주느라, 사진엔 한 번도 못 들어간 사람
    B(STEPS, {"gr": [1.8, 12.0, 0]}, look="gp_steps_day",
      do=[fc("gr", "calm_sad"), look("gr", 30, 10, 0.0), fc("gr", "smile", "w6"), look("gr", 0, 0, "w6")],
      props=[P("gp_camera_old", -2.0, 12.4, 0, name="cam", hide="w4")],
      shots=[sh(0, ["gr", "prop:cam"], "wide", "chest", 0, el=4, fov=52, move="push", amount=0.04, **W), sh("w4", "gr", "medium", "chest", 6, el=0, fov=52, move="push", amount=0.05, **W)],
      sfx=[["gp_wind", 0.0, 0.2]]),
    # 46 사진사 할아버지였다
    B(STEPS, {"gr": [-2.0, 9.0, 345], "gk": [2.0, 10.0, 15]}, look="gp_steps_day",
      do=[fc("gr", "smile"), fc("gk", "laugh"), look("gr", -30, 12, 0.0), look("gk", 30, -12, 0.0), pose("gk", WAVE_L, "w1", keep=True), *[pose("gk", WAVE_M if k % 2 else WAVE_L, "w1+%.2f" % (0.35 * k), keep=True) for k in range(1, 9)], look("gk", 0, 0, "w1+0.6"), look("gr", 0, 0, "w1+0.6"), fc("gr", "laugh", "w1+0.6")],
      shots=[sh(0, ["gr", "gk"], 0.3, "chest", 0, el=2, fov=52, move="pull", amount=0.08, **W)],
      sfx=[["gp_warm", 0.2, 0.5], ["gp_shutter", "w1+1.6", 0.5]]),
]

for _b in BEATS:                                   # 업은 동생: 두 팔은 뒤로 받친 채 고정
    if "ks" in _b["place"]:
        _b["do"].insert(0, pose("ks", {"arms.swing": (-35, -35), "arms.raise": (4, 4), "torso.pitch": 10, "head.nod": -6}, -1.0, keep=True))

# ------------------------------------------------------------------ 음악·목소리
MUSIC_DIR = "/mnt/project-files/26편_졸업_사진_속_모르는_아이/music/"
MUSIC = [(0, "1_수수께끼_pizzicato_waltz.wav", 0.0, 0.0), (9, "2_한줄앞으로_music_box.wav", 0.0, 0.0), (16, "3_밤학교_suspense_strings.wav", 0.0, -1.0),
         (26, "4_눈오는날_nostalgic_piano.wav", 0.0, 0.0), (34, "5_늦은졸업식_uplifting_violin.wav", 5.0, 0.0), (41, "6_다시세보니_warm_piano_flute.wav", 0.0, 0.0)]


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



# ------------------------------------------------------------------ 표정: 일반 이름 -> 26편 표정 (gp_<인물>_<표정>)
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
WHO = {"ch": "chae", "c2": "chae", "r2": "roun", "cp": "chae", "ro": "roun", "te": "teach"}


def _have(n):
    return os.path.exists(os.path.join(FACE_DIR, n + ".png")) or any(f.startswith(n + ".") for f in os.listdir(FACE_DIR))


def sp_face(who, f):
    if not f or f.startswith("gp_"):
        return f
    base = WHO.get(who, "extra")
    e = GEN.get(f, f)
    for c in [e] + FALLBACK.get(e, []) + ["neutral"]:
        if _have("gp_%s_%s" % (base, c)):
            return "gp_%s_%s" % (base, c)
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
    for ln in LINES:
        want, got = ln["tts"].split(), []
        while len(got) < len(want):
            b = BEATS[k]
            t = b.get("text", ln["tts"])
            got += t.split()
            out.append(dict(b, text=t))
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


def main():
    eng, vdir = sys.argv[1], sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else "grad_photo"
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
    lead, tail = 0.6, 2.6
    pin = os.path.join(os.path.dirname(os.path.abspath(__file__)), "t0.json")
    PIN = json.load(open(pin)) if os.path.exists(pin) else None
    want = [0.3 + sum(PAUSE.get(t, 0.0) for t in LINES[i]["tag"].split()) for i in range(1, len(LINES))]
    scale = (TOTAL - speech - lead - tail) / sum(want)
    gaps = [w * scale for w in want]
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
    beats = beat_texts()
    solo_hide(beats)
    early(beats)
    seat_legs(beats)
    map_faces(beats)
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
