# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (24편): "무인도에 라이벌과 단둘이 떨어졌다".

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

CAST_MAP = {"se": "mu_seo", "ka": "mu_kang", "sk": "mu_seo_kid", "kk": "mu_kang_kid", "b0": "mu_bully0", "b1": "mu_bully1", "b2": "mu_bully2",
            "re": "mu_resc", "m0": "mu_mate0", "m1": "mu_mate1", "m2": "mu_mate2", "m3": "mu_mate3"}
BEACH, JUNGLE, FALL, CAVE, DECK, HALL, ALLEY, CLASS = "mu_beach", "mu_jungle", "mu_fall", "mu_cave", "mu_deck", "mu_hall", "mu_alley", "mu_class"
DAY, SUNSET, NIGHT, GALE, DAWN = "mu_beach_day", "mu_beach_sunset", "mu_beach_night", "mu_beach_gale", "mu_beach_dawn"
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


FIRE = P("mu_fire", 0.0, 1.0, 0, name="fire")
LINE = P("mu_line", 0.0, 0.0, 0, name="line")

BEATS = [
    # 1 눈을 떠 보니, 무인도였다
    B(BEACH, {"se": [0.0, 3.0, 0]}, look=DAY,
      do=[sitf("se", "sleep"), fc("se", "sleep"), fc("se", "worried", "w1"), fc("se", "shock", "w3"), look("se", 0, -6, "w3")],
      shots=[sh(0, "se", "medium", "chest", -8, el=4, fov=50, **W), sh("w3", "se", "wide", "chest", 6, el=8, fov=66, move="pull", amount=0.12, **W)],
      sfx=[["mu_wave", 0.0, 0.5], ["mu_gull", "w2", 0.4]]),
    # 2a 수학여행 배에서 파도에 휩쓸린 건,
    B(DECK, {"se": [2.3, 2.0, 180], "ka": [-2.3, 1.6, 180], "m0": [6.0, 5.0, 200], "m1": [-6.0, 5.0, 160]}, look="mu_deck_storm", text="수학여행 배에서 파도에 휩쓸린 건,",
      do=[fc(k, "shock") for k in ("se", "ka", "m0", "m1")] + [turn("se", 15, "w1"), turn("ka", 345, "w1"), fc("se", "scream", "w2"), fc("ka", "scream", "w2"), pose("se", GUARD, "w2", keep=True), pose("ka", GUARD, "w2", keep=True)],
      props=[P("mu_wave_big", 0.0, -13.0, 0, name="wave", delay=1.1), P("mu_rain", 0.0, 0.0, 0, name="rain")],
      shots=[sh(0, ["se", "ka"], "wide", "chest", 0, el=4, fov=60, move="push", amount=0.05, **W)],
      sfx=[["mu_gale", 0.0, 0.4], ["mu_bigwave", 0.6, 0.7], ["mu_plunge", "w3", 0.5]]),
    # 2b 나까지 딱 두 명
    B(BEACH, {"se": [3.0, 2.0, 0], "ka": [-3.0, 0.6, 0]}, look=DAY, text="나까지 딱 두 명.",
      do=[sitf("se"), sitf("ka"), fc("se", "worried"), fc("ka", "worried"), look("se", 45, 0, "w1"), look("ka", -45, 0, "w1"), fc("se", "shock", "w2"), fc("ka", "shock", "w2")],
      shots=[sh(0, ["se", "ka"], "wide", "chest", 0, el=8, fov=54, move="push", amount=0.05, **W)],
      sfx=[["mu_wave", 0.0, 0.4], ["mu_sting", "w2", 0.35]]),
    # 3a 나는 전교 1등 서준
    B(BEACH, {"se": [0.0, 2.0, 0]}, look=DAY, text="나는 전교 일 등 서준.",
      do=[hold("se", "mu_notebook", 0), fc("se", "proud"), pose("se", READ_PAPER, 0.0, keep=True), look("se", 0, -4, "w1")],
      shots=[sh(0, "se", "medium", "chest", -10, el=0, fov=52, move="push", amount=0.12, **W)],
      sfx=[["mu_pop", "w1", 0.35]]),
    # 3b 내 옆에 있는 건, 싸움 1등 강두
    B(BEACH, {"se": [2.9, 2.0, 20], "ka": [-2.6, 2.0, 345]}, look=DAY, text="내 옆에 있는 건, 싸움 일 등 강두.",
      do=[fc("se", "worried"), look("se", 40, 0, 0.0), fc("ka", "cold"), pose("ka", ARMS_X, 0.0, keep=True), fc("ka", "smug", "w4")],
      shots=[sh(0, ["se", "ka"], "wide", "chest", 0, el=2, fov=52, move="push", amount=0.05, **W), sh("w4", "ka", "medium", "chest", 8, el=-4, fov=56, move="push", amount=0.12, **W)],
      sfx=[["mu_whoosh", "w3", 0.4], ["mu_sting", "w4", 0.35]]),
    # 4 우리는 3년째, 말 한마디 안 하는 사이다
    B(HALL, {"se": [2.3, -3.0, 0], "ka": [-2.3, -3.0, 0]}, look="mu_hall_day",
      do=[walk("se", 2.3, 1.4, 0.0), walk("ka", -2.3, 1.4, 0.0), fc("se", "cold"), fc("ka", "cold"), look("se", -40, -4, "w3"), look("ka", 40, -4, "w3")],
      shots=[sh(0, ["se", "ka"], "wide", "chest", 0, el=4, fov=52, **W)],
      sfx=[["mu_step_sand", 0.0, 0.0]]),
    # 5 강두: 야! 여기부터 내 땅이다. 넘어오지 마!
    B(BEACH, {"se": [2.6, 2.4, 45], "ka": [-2.4, 2.0, 320]}, look=DAY,
      do=[hold("ka", "mu_stick", 0), fc("ka", "scream"), pose("ka", POINT, 0.0, keep=True), fc("se", "cold"), fc("se", "shock", "w4")],
      props=[LINE],
      shots=[sh(0, "ka", "medium", "chest", -14, el=0, fov=54, move="push", amount=0.08, **W), sh("w4", ["se", "ka"], "wide", "chest", 0, el=8, fov=52, **W)],
      sfx=[["mu_drawline", 0.0, 0.3]]),
    # 6 녀석은 모래 위에, 선을 쭉 그었다
    B(BEACH, {"ka": [-1.5, -4.0, 0], "se": [3.4, -0.6, 50]}, look=DAY,
      do=[hold("ka", "mu_stick", 0), walk("ka", -1.5, 2.4, 0.0), fc("ka", "determined"), fc("se", "worried"), pose("se", SHRUG, "w4", keep=True)],
      props=[LINE],
      shots=[sh(0, ["ka", "se"], "wide", "chest", 0, el=11, fov=50, move="push", amount=0.04, **W)],
      sfx=[["mu_drawline", "w0", 0.5], ["mu_drawline", "w3", 0.6]]),
    # 7 계산해 봤다. 혼자 살아남을 확률, 3%
    B(BEACH, {"se": [0.0, 2.0, 0]}, look=DAY,
      do=[fc("se", "neutral"), pose("se", THINK, 0.0, keep=True), fc("se", "fear", "w5"), pose("se", SCARED, "w5+0.1", keep=True)],
      props=[P("mu_pct_3", 0.0, 0.0, 7.6, name="pct", show="w5"), mk("view", 0.0, 1.0, 0.0, 6.5, 9.5)],
      shots=[sh(0, "se", 0.42, "chest", -6, el=2, fov=54, move="push", amount=0.04, **W), sh("w5-0.1", "prop:view", 0.62, "chest", 0, el=0, fov=54, **W)],
      sfx=[["mu_count", "w3", 0.5], ["mu_pop", "w5", 0.5]]),
    # 8a 나는 책에서 본 대로 불을 피웠다
    B(BEACH, {"se": [0.0, 0.6, 0]}, look=DAY, text="나는 책에서 본 대로 불을 피웠다.",
      do=[hold("se", "mu_stick", 0)] + shake("se", RUB, RUB2, 0.1, 12) + [fc("se", "determined")],
      props=[P("mu_firewood", 0.0, 3.9, 0, name="wood", scale=0.8)],
      shots=[sh(0, "se", 0.34, "chest", 10, el=12, fov=54, move="push", amount=0.06, **W)],
      sfx=[["mu_rub", 0.0, 0.6], ["mu_rub", 1.9, 0.4]]),
    # 8b 세 시간째, 연기도 안 났다
    B(BEACH, {"se": [1.2, 1.4, 0], "ka": [-3.6, -1.4, 330]}, look=SUNSET, text="세 시간째, 연기도 안 났다.",
      do=[sitf("se"), fc("se", "teary"), pose("se", SAD, 0.0, keep=True), fc("ka", "smug"), pose("ka", ARMS_X, 0.0, keep=True)],
      props=[P("mu_firewood", 1.2, 6.2, 0, name="wood", scale=0.8)],
      shots=[sh(0, ["se", "ka"], "wide", "chest", 0, el=8, fov=52, move="push", amount=0.06, **W)],
      sfx=[["mu_wave", 0.0, 0.35]]),
    # 9 강두: 비켜 봐
    B(BEACH, {"ka": [0.0, 1.0, 0]}, look=SUNSET,
      do=[fc("ka", "smug"), pose("ka", FIST, 0.1, keep=True)],
      shots=[sh(0, "ka", "medium", "chest", 8, el=-8, fov=58, move="push", amount=0.12, **W)],
      sfx=[["mu_whoosh", 0.0, 0.4]]),
    # 10 강두는, 10초 만에 불을 피웠다. 힘으로
    B(BEACH, {"ka": [-2.2, 0.6, 325], "se": [2.8, 0.2, 35]}, look=SUNSET,
      do=[hold("ka", "mu_stick", 0, "w5")] + shake("ka", RUB, RUB2, 0.05, 9, 0.12) + [pose("ka", FIST, "w6", keep=True), fc("ka", "grit"), fc("ka", "proud", "w6"), fc("se", "cold"), fc("se", "shock", "w5"), pose("se", GUARD, "w5", keep=True)],
      props=[P("mu_firewood", 0.0, 2.6, 0, name="wood", hide="w5"), P("mu_fire_grow", 0.0, 2.6, 0, name="fg", show="w5", delay="w5")],
      shots=[sh(0, ["ka", "se"], "wide", "chest", 0, el=8, fov=52, move="push", amount=0.06, **W)],
      sfx=[["mu_rub", 0.0, 0.6], ["mu_ignite", "w5-0.1", 0.7], ["mu_fire", "w5+0.4", 0.4]]),
    # 11 대신 강두는, 물고기를 한 마리도 못 잡았다
    B(BEACH, {"ka": [-0.8, -13.0, 0]}, look=DAY,
      do=[hold("ka", "mu_spear", 0), pose("ka", SPEAR_UP, 0.0, keep=True), pose("ka", SPEAR_DN, "w1", keep=True), pose("ka", SPEAR_UP, "w2", keep=True), pose("ka", SPEAR_DN, "w4", keep=True), fc("ka", "determined"), fc("ka", "grit", "w2"), fc("ka", "teary", "w5")],
      props=[P("mu_fish_swim", 3.7, -11.6, -0.15, name="fish"), P("mu_splash", -0.8, -11.2, 0.55, name="s1", show="w1+0.1", hide="w3", delay="w1+0.1"), P("mu_splash", -1.4, -11.2, 0.55, name="s2", show="w4+0.1", delay="w4+0.1")],
      shots=[sh(0, "ka", 0.4, "chest", -6, el=6, fov=54, move="push", amount=0.04, **W)],
      sfx=[["mu_wave", 0.0, 0.3], ["mu_splash", "w1+0.1", 0.55], ["mu_splash", "w4+0.1", 0.55]]),
    # 12 서준: 물속 물고기는 떠 보여. 보이는 곳보다, 아래를 노려
    B(BEACH, {"se": [2.2, -4.0, 25], "ka": [-2.8, -9.6, 320]}, look=DAY,
      do=[fc("se", "neutral"), pose("se", CHAT, 0.1), pose("se", THUMB, "w4"), fc("se", "proud", "w6"), pose("se", POINT, "w6", keep=True), hold("ka", "mu_spear", 0, None), pose("ka", STAND_MOP, 0.0, keep=True), fc("ka", "worried"), fc("ka", "awe", "w6")],
      shots=[sh(0, "se", "medium", "chest", 4, el=2, fov=52, move="push", amount=0.05, **W), sh("w4", ["se", "ka"], "wide", "chest", 0, el=8, fov=54, **W)],
      sfx=[["mu_wave", 0.0, 0.3]]),
    # 13 첨벙. 팔뚝만큼 큰 물고기가 잡혔다
    B(BEACH, {"ka": [0.0, -11.0, 0]}, look=DAY,
      do=[hold("ka", "mu_spear", 0, "w1"), pose("ka", SPEAR_UP, 0.0, keep=True), pose("ka", SPEAR_DN, "w0+0.1", keep=True), dict(who="ka", do="hold", item="mu_fishhand", at="w1"), pose("ka", FISH_UP, "w1+0.1", keep=True), fc("ka", "determined"), fc("ka", "laugh", "w1")],
      props=[P("mu_splash", 0.0, -9.2, 0.55, name="s", show="w0+0.2", delay="w0+0.2")],
      shots=[sh(0, "ka", 0.42, "chest", 6, el=2, fov=56, move="push", amount=0.05, **W)],
      sfx=[["mu_splash", "w0+0.15", 0.7], ["mu_warm", "w3", 0.4]]),
    # 14 강두: 반 줄게. 선, 넘어와
    B(BEACH, {"se": [2.6, 1.4, 40], "ka": [-2.6, 1.4, 320]}, look=SUNSET,
      do=[hold("ka", "mu_fishstick", 0), pose("ka", OFFER, 0.0, keep=True), fc("ka", "neutral"), look("ka", 30, 8, "w2"), fc("se", "shock"), fc("se", "awe", "w2")],
      props=[LINE],
      shots=[sh(0, "ka", "medium", "chest", -8, el=2, fov=54, move="push", amount=0.05, **W), sh("w2", ["se", "ka"], "wide", "chest", 0, el=10, fov=52, **W)],
      sfx=[["mu_wave", 0.0, 0.3], ["mu_warm", "w2", 0.35]]),
    # 15 그날 밤, 모래 위의 선이 지워졌다
    B(BEACH, {"se": [2.6, 1.6, 20], "ka": [-2.6, 1.6, 340]}, look=NIGHT,
      do=[sitf("se"), sitf("ka"), fc("se", "smile"), fc("ka", "smile"), look("se", 30, 6, "w3"), look("ka", -30, 6, "w3")],
      props=[P("mu_line", 0.0, 0.0, 0, name="l0", hide="w3"), P("mu_line_wash", 0.0, 0.0, 0, name="l1", show="w3", delay="w3")],
      shots=[sh(0, ["se", "ka"], "wide", "chest", 0, el=22, fov=54, move="push", amount=0.05, **W)],
      sfx=[["mu_cricket", 0.0, 0.3], ["mu_wave", "w2", 0.55]]),
    # 16a 나는 지도를 그리고,
    B(JUNGLE, {"se": [0.0, 0.0, 0]}, look="mu_jungle_day", text="나는 지도를 그리고,",
      do=[hold("se", "mu_map", 0), pose("se", READ_PAPER, 0.0, keep=True), look("se", 25, -4, "w2"), fc("se", "determined")],
      shots=[sh(0, "se", 0.46, "chest", -10, el=4, fov=54, **W)],
      sfx=[["mu_leaf", 0.1, 0.45]]),
    # 16b 강두는 길을 뚫었다
    B(JUNGLE, {"ka": [-1.4, 0.0, 0], "se": [1.8, -4.0, 0]}, look="mu_jungle_day", text="강두는 길을 뚫었다.",
      do=[hold("ka", "mu_stick", 0), pose("ka", SLASH, 0.05, keep=True), pose("ka", SLASH2, 0.45, keep=True), pose("ka", SLASH, 0.95, keep=True), fc("ka", "scream"), fc("se", "awe")],
      props=[P("mu_leaves", 0.0, -2.0, 0, name="lv")],
      shots=[sh(0, ["ka", "se"], "wide", "chest", 0, el=2, fov=56, move="push", amount=0.08, **W)],
      sfx=[["mu_leaf", 0.05, 0.55], ["mu_leaf", 0.5, 0.55], ["mu_whoosh", 0.9, 0.4]]),
    # 17a 폭포도 찾고,
    B(FALL, {"se": [2.3, 3.0, 180], "ka": [-2.3, 3.0, 180]}, look="mu_fall_day", text="폭포도 찾고,",
      do=[fc("se", "awe"), fc("ka", "awe"), pose("se", CHEER, 0.3, keep=True), pose("ka", CHEER, 0.4, keep=True)],
      shots=[sh(0, ["se", "ka"], "wide", "chest", 0, el=-4, fov=68, move="pull", amount=0.08, **W)],
      sfx=[["mu_fall", 0.0, 0.6]]),
    # 17b 멧돼지한테 쫓기기도 했다
    B(JUNGLE, {"se": [2.6, -12.0, 0], "ka": [-2.6, -10.6, 0]}, look="mu_jungle_day", text="멧돼지한테 쫓기기도 했다.",
      do=[run("se", 2.6, 7.0, 0.0), run("ka", -2.6, 8.4, 0.0), fc("se", "scream"), fc("ka", "scream")],
      props=[P("mu_boar_run", 0.0, -21.0, 0, name="boar", path=[[0.0, 0.0, -17.5, 0, 0.0], [2.6, 0.0, 2.2, 0, 0.0]])],
      shots=[sh(0, ["se", "ka"], "wide", "chest", 0, el=14, fov=56, follow=True, **W)],
      sfx=[["mu_boar_run", 0.0, 0.6], ["mu_run_leaf", 0.0, 0.5], ["mu_boar", "w1", 0.5]]),
    # 18 강두: 뛰어, 전교 1등!
    B(JUNGLE, {"ka": [-2.5, -6.0, 0], "se": [2.6, -8.0, 0]}, look="mu_jungle_day",
      do=[run("ka", -2.5, 5.0, 0.0), run("se", 2.6, 3.0, 0.0), fc("ka", "scream"), look("ka", -35, 0, "w1"), fc("se", "teary")],
      props=[P("mu_boar_run", 0.2, -17.0, 0, name="boar", path=[[0.0, 0.2, -14.0, 0, 0.0], [1.8, 0.2, -2.6, 0, 0.0]])],
      shots=[sh(0, ["ka", "se"], 0.3, "chest", 0, el=14, fov=56, follow=True, **W)],
      sfx=[["mu_run_leaf", 0.0, 0.5], ["mu_boar", "w0", 0.5], ["mu_boar_run", 0.1, 0.5]]),
    # 19 그런데 사흘째 아침, 하늘이 이상했다
    B(BEACH, {"se": [2.3, 3.0, 180], "ka": [-2.3, 3.0, 180]}, look=GALE,
      do=[look("se", 0, -14, "w2"), look("ka", 0, -14, "w2"), fc("se", "worried"), fc("ka", "worried"), turn("se", 20, "w4"), fc("se", "shock", "w4")],
      props=[P("mu_leaves", 0.0, -3.0, 0, name="lv")],
      shots=[sh(0, ["se", "ka"], "wide", "chest", 0, el=-5, fov=62, move="push", amount=0.05, **W)],
      sfx=[["mu_gale", 0.0, 0.5], ["mu_thunder", "w3", 0.4]]),
    # 20 서준: 태풍이야. 오늘 밤이면, 이 해변은 전부 잠겨
    B(BEACH, {"se": [2.4, 2.0, 25], "ka": [-3.0, 1.0, 320]}, look=GALE,
      do=[fc("se", "fear"), pose("se", FAN, 0.0, keep=False), pose("se", SHOUT, "w4", keep=True), fc("se", "scream", "w5"), fc("ka", "worried"), fc("ka", "shock", "w5")],
      shots=[sh(0, "se", "medium", "chest", 6, el=0, fov=54, move="push", amount=0.05, **W), sh("w3", ["se", "ka"], "wide", "chest", 0, el=4, fov=52, **W)],
      sfx=loopsfx("mu_gale", 3.6, 0.4)),
    # 21 우리는 온종일, 뗏목을 만들었다
    B(BEACH, {"ka": [-3.6, -1.6, 330], "se": [3.4, 1.0, 45]}, look=GALE,
      do=[hold("ka", "mu_logcarry", 0, "w2"), walk("ka", -3.4, 1.2, 0.0), pose("ka", WORK, "w2+0.1", keep=True), hold("se", "mu_rope", 0), pose("se", WORK, 0.0, keep=True), fc("ka", "grit"), fc("se", "determined")],
      props=[P("mu_raft_part1", 0.0, 0.6, 0, name="r1", hide="w2"), P("mu_raft_part2", 0.0, 0.6, 0, name="r2", show="w2")],
      shots=[sh(0, ["ka", "se"], "wide", "chest", 0, el=9, fov=54, move="push", amount=0.06, **W)],
      sfx=[["mu_log", "w1", 0.5], ["mu_tie", "w2", 0.5], ["mu_log", "w2", 0.6], ["mu_gale", 0.0, 0.3]]),
    # 22 서준: 통나무가 모자라. 이 뗏목은, 한 명밖에 못 타
    B(BEACH, {"se": [2.6, 5.2, 25], "ka": [-2.6, 5.2, 330]}, look=GALE,
      do=[fc("se", "worried"), pose("se", SHRUG, 0.1), fc("se", "calm_sad", "w4"), look("se", 0, 16, "w4"), fc("ka", "worried"), fc("ka", "shock", "w4")],
      props=[P("mu_raft", 0.0, -0.4, 0, name="raft")],
      shots=[sh(0, "se", "medium", "chest", 4, el=2, fov=54, move="push", amount=0.05, **W), sh("w2", ["se", "ka"], "wide", "chest", 0, el=8, fov=54, move="push", amount=0.04, **W)],
      sfx=[["mu_gale", 0.0, 0.35], ["mu_sting", "w4", 0.4]]),
    # 23 우리는 가위바위보로 정하기로 했다
    B(BEACH, {"se": [2.7, 2.0, 60], "ka": [-2.7, 2.0, 300]}, look=GALE,
      do=[pose(k, RPS_UP, 0.0, keep=True) for k in ("se", "ka")] + [pose(k, RPS_DN, "w1", keep=True) for k in ("se", "ka")] + [fc("se", "determined"), fc("ka", "determined"), fc("se", "shock", "w3"), fc("ka", "shock", "w3")],
      props=[P("mu_rps_rock", 2.5, 1.0, 7.4, name="p1", show="w1+0.3"), P("mu_rps_rock", -2.5, 1.0, 7.4, name="p2", show="w1+0.3"), mk("view", 0.0, 1.8, 0.0, 9.0, 9.6)],
      shots=[sh(0, "prop:view", 0.5, "chest", 0, el=2, fov=52, move="push", amount=0.02, **W)],
      sfx=[["mu_rps", "w1-0.4", 0.6], ["mu_tie_ding", "w2", 0.5]]),
    # 24 그런데, 37번을 내리 비겼다
    B(BEACH, {"se": [2.7, 2.0, 60], "ka": [-2.7, 2.0, 300]}, look=GALE,
      do=[pose(k, RPS_UP, 0.0, keep=True) for k in ("se", "ka")] + [pose(k, RPS_DN, 0.25, keep=True) for k in ("se", "ka")] + [pose(k, RPS_UP, "w1", keep=True) for k in ("se", "ka")]
      + [pose(k, RPS_DN, "w1+0.3", keep=True) for k in ("se", "ka")] + [pose(k, SAD, "w3+0.1", keep=True) for k in ("se", "ka")] + [fc("se", "grit"), fc("ka", "grit"), fc("se", "teary", "w3"), fc("ka", "teary", "w3")],
      props=[P("mu_rps_scissors", 2.5, 1.0, 7.4, name="a1", show=0.3, hide="w1"), P("mu_rps_scissors", -2.5, 1.0, 7.4, name="a2", show=0.3, hide="w1"),
             P("mu_rps_paper", 2.5, 1.0, 7.4, name="b1", show="w1+0.3"), P("mu_rps_paper", -2.5, 1.0, 7.4, name="b2", show="w1+0.3"), P("mu_tally", 0.0, 5.4, 0, name="tally", show="w3-0.05"), mk("view", 0.0, 1.8, 0.0, 9.0, 9.6), mk("view2", 0.0, 3.6, -1.5, 9.0, 8.0)],
      shots=[sh(0, "prop:view", 0.5, "chest", 0, el=2, fov=52, move="push", amount=0.02, **W), sh("w3", "prop:view2", 0.62, "chest", 0, el=16, fov=62, move="push", amount=0.04, **W)],
      sfx=[["mu_tie_ding", 0.3, 0.5], ["mu_tie_ding", "w1+0.3", 0.5], ["mu_tie_ding", "w3", 0.5]]),
    # 25 강두: 됐다. 조금만 쉬고, 다시 해
    B(BEACH, {"ka": [-1.6, 2.0, 340], "se": [2.8, 1.0, 40]}, look=GALE,
      do=[fc("ka", "calm_sad"), pose("ka", HUSH, 0.0), pose("ka", SHRUG, "w1"), fc("ka", "neutral", "w3"), fc("se", "worried")],
      props=[P("mu_raft", 0.0, -5.0, 0, name="raft", yaw=20)],
      shots=[sh(0, ["ka", "se"], 0.36, "chest", -4, el=2, fov=52, move="push", amount=0.06, **W)],
      sfx=[["mu_gale", 0.0, 0.3]]),
    # 26 모닥불 앞에서, 강두가 먼저 입을 열었다
    B(BEACH, {"se": [2.9, -2.0, 20], "ka": [-2.9, -2.0, 340]}, look=NIGHT,
      do=[sitf("se"), sitf("ka"), fc("se", "calm_sad"), fc("ka", "calm_sad"), look("ka", -30, 0, "w3"), fc("ka", "neutral", "w3")],
      props=[P("mu_fire", 0.0, 3.6, 0, name="fire")],
      shots=[sh(0, ["se", "ka"], "wide", "chest", 0, el=8, fov=52, move="push", amount=0.06, **W)],
      sfx=[["mu_fire", 0.0, 0.5], ["mu_cricket", 0.0, 0.25]]),
    # 27a 강두: 시험 전날마다, 내 사물함에 있던 요약 노트
    B(HALL, {"ka": [0.2, -2.6, 345]}, look="mu_hall_day", text="시험 전날마다, 내 사물함에 있던 요약 노트.",
      do=[fc("ka", "neutral"), hold("ka", "mu_notebook", "w3"), pose("ka", READ_PAPER, "w3+0.1", keep=True), fc("ka", "awe", "w3"), fc("ka", "smile", "w5")],
      props=[P("mu_locker", 3.0, -5.4, 0, name="lock")],
      shots=[sh(0, ["ka", "prop:lock"], 0.42, "chest", -6, el=4, fov=52, move="push", amount=0.06, **W)],
      sfx=[["mu_locker", 0.05, 0.55], ["mu_truth", "w4", 0.35]]),
    # 27b 그거, 너지?
    B(BEACH, {"ka": [-1.4, -1.0, 330], "se": [5.4, -1.0, 30]}, look=NIGHT, text="그거, 너지?",
      do=[sitf("ka"), sitf("se"), fc("ka", "smug"), look("ka", -20, 0, 0.0), fc("se", "shock")],
      props=[P("mu_fire", 2.6, 3.4, 0, name="fire")],
      shots=[sh(0, "ka", "medium", "chest", -14, el=2, fov=52, move="push", amount=0.1, **W)],
      sfx=[["mu_fire", 0.0, 0.45]]),
    # 28 들켰다. 3년이나 숨겼는데
    B(BEACH, {"se": [1.4, 1.0, 20]}, look=NIGHT,
      do=[sitf("se"), fc("se", "shock"), fc("se", "worried", "w2"), look("se", -25, 6, "w2")],
      props=[P("mu_fire", -2.2, 5.0, 0, name="fire")],
      shots=[sh(0, "se", "medium", "chest", 10, el=2, fov=52, move="push", amount=0.12, **W)],
      sfx=[["mu_sting", 0.0, 0.4], ["mu_fire", 0.2, 0.4]]),
    # 29 서준: 너야말로. 3년 전 내 생일에, 왜 안 왔어?
    B(BEACH, {"se": [2.8, -2.0, 25], "ka": [-2.9, -2.0, 340]}, look=NIGHT,
      do=[sitf("se"), sitf("ka"), fc("se", "calm_sad"), fc("se", "teary", "w6"), look("se", 25, 0, 0.0), fc("ka", "neutral"), fc("ka", "shock", "w5"), look("ka", 20, 14, "w7"), fc("ka", "calm_sad", "w7")],
      props=[P("mu_fire", 0.0, 3.6, 0, name="fire")],
      shots=[sh(0, "se", "medium", "chest", 10, el=2, fov=52, move="push", amount=0.05, **W), sh("w5", ["se", "ka"], "wide", "chest", 0, el=6, fov=52, move="push", amount=0.05, **W)],
      sfx=[["mu_fire", 0.0, 0.4]]),
    # 30a 강두: 그날 널 괴롭히러 가던 형들이 있었어
    B(ALLEY, {"b0": [0.0, -3.0, 0], "b1": [4.3, -4.4, 0], "b2": [-4.3, -4.4, 0]}, look="mu_alley_dusk", text="그날 널 괴롭히러 가던 형들이 있었어.",
      do=[walk("b0", 0.0, 3.0, 0.0), walk("b1", 4.3, 1.6, 0.0), walk("b2", -4.3, 1.6, 0.0), fc("b0", "smug"), fc("b1", "laugh"), fc("b2", "smug")],
      shots=[sh(0, ["b0", "b1", "b2"], "wide", "chest", 0, el=0, fov=52, move="push", amount=0.03, **W)],
      sfx=[["mu_step_sand", 0.0, 0.4]]),
    # 30b 골목에서, 내가 막았다
    B(ALLEY, {"kk": [0.0, 3.6, 0], "b0": [0.0, -3.0, 0], "b1": [5.6, -4.0, 0], "b2": [-5.6, -4.0, 0]}, look="mu_alley_dusk", text="골목에서, 내가 막았다.",
      do=[pose("kk", BLOCK, "w0", keep=True), fc("kk", "determined"), fc("b0", "shock"), fc("b1", "cold"), fc("b2", "cold")],
      shots=[sh(0, "kk", 0.42, "chest", 0, el=2, fov=56, move="push", amount=0.1, **W)],
      sfx=[["mu_whoosh", 0.0, 0.45], ["mu_truth", "w1", 0.35]]),
    # 31a 그날부터였다
    B(ALLEY, {"kk": [0.0, 1.0, 20]}, look="mu_alley_dusk", text="그날부터였다.",
      do=[sitf("kk"), fc("kk", "teary"), pose("kk", {"arms.swing": (50, 50), "arms.raise": (-10, -10), "head.nod": 10}, 0.0, keep=True)],
      shots=[sh(0, "kk", 0.4, "chest", -8, el=6, fov=52, move="push", amount=0.08, **W)]),
    # 31b 강두가, 싸움 1등이 된 건
    B(BEACH, {"se": [2.8, -2.0, 25], "ka": [-2.9, -2.0, 340]}, look=NIGHT, text="강두가, 싸움 일 등이 된 건.",
      do=[sitf("se"), sitf("ka"), fc("se", "teary"), look("se", 30, 0, 0.0), fc("ka", "calm_sad"), look("ka", 14, 12, 0.0), fc("ka", "smile", "w4")],
      props=[P("mu_fire", 0.0, 3.6, 0, name="fire")],
      shots=[sh(0, ["se", "ka"], "wide", "chest", 0, el=6, fov=50, move="push", amount=0.08, **W)],
      sfx=[["mu_fire", 0.0, 0.4], ["mu_warm", "w3", 0.3]]),
    # 32 강두가 잠들자, 나는 몰래 일어났다
    B(BEACH, {"se": [3.2, 0.0, 30], "ka": [-1.6, 2.4, 0]}, look=NIGHT,
      do=[lie("ka", -1.6, 2.4, 90, -1.0, f="sleep", z=0.9), fc("ka", "sleep"), fc("se", "calm_sad"), look("se", 30, 14, 0.0), pose("se", HUSH, "w3", keep=True)],
      props=[P("mu_bigleaf", -2.0, 2.4, 0, name="leaf", yaw=90, scale=1.45)],
      shots=[sh(0, ["se", "ka"], "wide", "chest", 0, el=9, fov=48, move="push", amount=0.05, **W)],
      sfx=[["mu_cricket", 0.0, 0.4]]),
    # 33a 뗏목을 깎아 글씨를 새기고,
    B(BEACH, {}, look=NIGHT, text="뗏목을 깎아 글씨를 새기고,",
      props=[P("mu_carve1", 0.0, 0.0, 0.2, name="carve"), mk("cv", 0.0, 0.3, -2.0, 9.4, 6.2)],
      shots=[sh(0, "prop:cv", 0.33, "chest", 0, el=5, fov=50, move="push", amount=0.01, world_az=True, drift=0.03)],
      sfx=[["mu_carve", 0.0, 0.65]]),
    # 33b 산으로 숨었다. 녀석이 타야 하니까
    B(JUNGLE, {"se": [0.6, 3.0, 180]}, look="mu_jungle_night", text="산으로 숨었다. 녀석이 타야 하니까.",
      do=[walk("se", 0.6, -2.0, 0.0), turn("se", 20, "w2"), fc("se", "calm_sad"), fc("se", "smile", "w4")],
      shots=[sh(0, "se", "wide", "chest", 8, el=6, fov=54, **W), sh("w2", "se", "medium", "chest", 6, el=2, fov=52, move="push", amount=0.1, **W)],
      sfx=[["mu_leaf", 0.0, 0.45], ["mu_cricket", 0.0, 0.3]]),
    # 34 그런데 동굴 안에, 누가 먼저 숨어 있었다
    B(CAVE, {"se": [2.6, -5.0, 0], "ka": [-2.6, 1.4, 335]}, look="mu_cave_dusk",
      do=[walk("se", 2.6, -1.0, 0.0), sitf("ka"), fc("ka", "worried"), fc("se", "worried"), look("se", 35, 4, "w3"), fc("se", "shock", "w4"), look("ka", -35, -6, "w5"), fc("ka", "shock", "w5")],
      shots=[sh(0, ["se", "ka"], "wide", "chest", 0, el=6, fov=54, move="push", amount=0.05, **W)],
      sfx=[["mu_drip", 0.0, 0.5], ["mu_sting", "w4", 0.45]]),
    # 35 서준: 강두? 네가 왜 여기 있어!
    B(CAVE, {"se": [2.4, 0.6, 35], "ka": [-5.5, 1.0, 310]}, look="mu_cave_dusk",
      do=[fc("se", "scream"), pose("se", POINT, "w1", keep=True), fc("ka", "shock")],
      shots=[sh(0, "se", "medium", "chest", 10, el=0, fov=54, move="push", amount=0.1, **W)],
      sfx=[["mu_whoosh", 0.0, 0.35]]),
    # 36 강두: 너야말로 왜 여기 있냐! 너 타라고 숨었는데!
    B(CAVE, {"se": [2.6, 0.6, 40], "ka": [-2.4, 0.8, 320]}, look="mu_cave_dusk",
      do=[fc("ka", "scream"), pose("ka", FIST, 0.1, keep=True), pose("ka", SHOUT, "w4", keep=True), fc("se", "shock"), fc("se", "awe", "w5")],
      shots=[sh(0, "ka", "medium", "chest", -10, el=0, fov=54, move="push", amount=0.05, **W), sh("w4", ["se", "ka"], "wide", "chest", 0, el=2, fov=52, move="push", amount=0.06, **W)],
      sfx=[["mu_whoosh", 0.0, 0.35], ["mu_truth", "w4", 0.35]]),
    # 37a 우리는 동시에, 바다를 봤다
    B(CAVE, {"se": [2.3, -1.0, 40], "ka": [-2.3, -1.0, 320]}, look="mu_cave_dusk", text="우리는 동시에, 바다를 봤다.",
      do=[fc("se", "shock"), fc("ka", "shock"), turn("se", 180, "w2"), turn("ka", 180, "w2")],
      shots=[sh(0, ["se", "ka"], "wide", "chest", 0, el=4, fov=52, move="push", amount=0.06, **W)],
      sfx=[["mu_whoosh", "w2", 0.4]]),
    # 37b 뗏목이, 혼자 떠나고 있었다
    B(CAVE, {"se": [3.4, -4.6, 180], "ka": [-3.4, -4.6, 180]}, look="mu_cave_dusk", text="뗏목이, 혼자 떠나고 있었다.",
      do=[pose("se", GUARD, "w1", keep=True), pose("ka", GUARD, "w1", keep=True), fc("se", "scream"), fc("ka", "scream")],
      props=[P("mu_raft_far", 0.0, -44.0, -13.6, name="raft", path=[[0.0, 0.6, -44.0, 0, -13.6], [4.0, -1.2, -58.0, 0, -13.6]])],
      shots=[sh(0, ["se", "ka"], "wide", "chest", 0, el=14, fov=56, move="push", amount=0.06, **W)],
      sfx=[["mu_wave", 0.0, 0.5], ["mu_sting", "w1", 0.4]]),
    # 38 곧 태풍이 덮쳤다. 우리는 서로를 꽉 붙잡고, 버텼다
    B(CAVE, {"se": [2.45, 2.0, 10], "ka": [-2.45, 2.0, 350]}, look="mu_cave_storm",
      do=[pose("se", SHOULDER_R, "w3", keep=True), pose("ka", SHOULDER_L, "w3", keep=True), fc("se", "fear"), fc("ka", "grit"), fc("se", "grit", "w5")],
      props=[P("mu_rain", 0.0, -26.0, -4.0, name="rain")],
      shots=[sh(0, ["se", "ka"], "wide", "chest", 0, el=6, fov=56, move="push", amount=0.05, **W), sh("w3", ["se", "ka"], 0.42, "chest", 0, el=2, fov=50, move="push", amount=0.06, **W)],
      sfx=[["mu_thunder", 0.0, 0.6]] + loopsfx("mu_rain", 5.0, 0.4) + loopsfx("mu_gale", 5.0, 0.35)),
    # 39 그리고 아침. 뱃고동이 울렸다
    B(BEACH, {"se": [2.3, 4.0, 180], "ka": [-2.3, 4.0, 180]}, look=DAWN,
      do=[fc("se", "awe"), fc("ka", "awe"), pose("se", CHEER, "w3", keep=True), pose("ka", CHEER, "w3+0.1", keep=True)],
      props=[P("mu_ship", 0.0, -52.0, 0.3, name="ship", yaw=70)],
      shots=[sh(0, ["se", "ka"], "wide", "chest", 0, el=4, fov=52, move="push", amount=0.06, **W)],
      sfx=[["mu_wave", 0.0, 0.35], ["mu_horn", "w2-0.2", 0.7]]),
    # 40 구조대원: 찾았다! 둘 다, 무사하다!
    B(BEACH, {"re": [0.0, 1.4, 0], "se": [4.6, -1.0, 30], "ka": [-4.6, -1.0, 330]}, look=DAWN,
      do=[fc("re", "laugh"), pose("re", CHEER, 0.1, keep=True), fc("se", "cry"), fc("ka", "laugh")],
      props=[P("mu_boat", 0.0, -9.5, 0.3, name="boat", yaw=90)],
      shots=[sh(0, ["re", "se", "ka"], "wide", "chest", 0, el=4, fov=52, move="push", amount=0.05, **W)],
      sfx=[["mu_warm", "w1", 0.45], ["mu_wave", 0.0, 0.3]]),
    # 41 구조대는 떠내려온 뗏목을 보고, 이 섬을 찾아왔다고 했다
    B(DECK, {"re": [-3.2, 3.6, 330], "se": [3.4, 3.6, 30]}, look="mu_deck_day",
      do=[fc("re", "smile"), pose("re", OFFER, "w1", keep=True), fc("se", "neutral"), fc("se", "shock", "w2"), look("se", 25, 6, "w2")],
      props=[P("mu_raft", 0.0, -1.0, 0, name="raft", yaw=0)],
      shots=[sh(0, ["re", "se"], "wide", "chest", 0, el=12, fov=54, move="push", amount=0.05, **W)],
      sfx=[["mu_wave", 0.0, 0.3], ["mu_gull", "w3", 0.35]]),
    # 42 뗏목엔, 글씨가 두 줄 있었다
    B(DECK, {"se": [2.3, 1.0, 10], "ka": [-2.3, 1.0, 350]}, look="mu_deck_day",
      do=[pose("se", LEAN, 0.0, keep=True), pose("ka", LEAN, 0.0, keep=True), fc("se", "worried"), fc("ka", "worried"), fc("se", "shock", "w2"), fc("ka", "shock", "w3")],
      shots=[sh(0, ["se", "ka"], "medium", "chest", 0, el=-4, fov=52, move="push", amount=0.06, **W)],
      sfx=[["mu_truth", "w2", 0.45]]),
    # 43 강두를 구해 주세요. 그 아래엔, 서준이를 구해 주세요
    B(DECK, {}, look="mu_deck_day",
      props=[P("mu_carve2_b", 0.0, 0.0, 0.2, name="carve", delay="w4"), mk("cv", 0.0, 0.3, -2.0, 9.4, 6.2)],
      shots=[sh(0, "prop:cv", 0.33, "chest", 0, el=5, fov=50, move="push", amount=0.01, world_az=True, drift=0.03)],
      sfx=[["mu_carve", "w0", 0.35], ["mu_truth", "w4", 0.55]]),
    # 44a 37번 비긴 이유도, 그제야 알았다
    B(DECK, {"se": [2.4, 1.6, 30], "ka": [-2.4, 1.6, 330]}, look="mu_deck_day", text="서른일곱 번 비긴 이유도, 그제야 알았다.",
      do=[fc("se", "teary"), fc("ka", "calm_sad"), look("se", 30, 0, "w3"), look("ka", -30, 0, "w3"), fc("ka", "shock", "w3")],
      shots=[sh(0, "se", "medium", "chest", 6, el=2, fov=52, move="push", amount=0.05, **W), sh("w3", ["se", "ka"], "wide", "chest", 0, el=2, fov=50, **W)],
      sfx=[["mu_wave", 0.0, 0.25]]),
    # 44b 둘 다, 지려고 했던 거다
    B(DECK, {"se": [2.4, 1.6, 30], "ka": [-2.4, 1.6, 330]}, look="mu_deck_day", text="둘 다, 지려고 했던 거다.",
      do=[fc("se", "laugh"), fc("ka", "laugh"), pose("se", LAUGH, "w2", keep=True), pose("ka", LAUGH, "w2+0.1", keep=True)],
      shots=[sh(0, ["se", "ka"], 0.4, "chest", 0, el=2, fov=50, move="push", amount=0.06, **W)],
      sfx=[["mu_warm", 0.1, 0.5]]),
    # 45 강두: 야. 여기부터 내 자리다. 넘어와도 돼
    B(CLASS, {"ka": [-2.25, 1.5, 0], "se": [2.25, 1.5, 0]}, look="mu_class_day",
      do=[dict(who="ka", do="sit", on="front_r", at=-2.0), dict(who="se", do="sit", on="front_l", at=-2.0), pose("se", DESK, 0.0, keep=True), pose("ka", DESK, 0.0, keep=True), fc("ka", "cold"), look("ka", -25, 0, 0.0), fc("ka", "smug", "w4"), fc("se", "shock"), look("se", 25, 0, 0.0), fc("se", "smile", "w5")],
      props=[P("mu_chalkline", 0.0, 3.2, 2.6, name="chalk")],
      shots=[sh(0, "ka", "medium", "chest", -8, el=4, fov=52, **W), sh("w4", ["se", "ka"], "wide", "chest", 0, el=12, fov=50, move="push", amount=0.05, **W)],
      sfx=[["mu_chalk", "w1", 0.5], ["mu_warm", "w4", 0.4]]),
    # 46 혼자면 3%. 둘이면, 계산할 필요도 없었다
    B(CLASS, {"ka": [-2.25, 1.5, 0], "se": [2.25, 1.5, 0]}, look="mu_class_day",
      do=[dict(who="ka", do="sit", on="front_r", at=-2.0), dict(who="se", do="sit", on="front_l", at=-2.0), pose("se", DESK, 0.0, keep=True), pose("ka", DESK, 0.0, keep=True), fc("ka", "neutral"), fc("se", "smile"), fc("se", "laugh", "w4"), fc("ka", "laugh", "w4"), look("se", 25, 0, "w3"), look("ka", -25, 0, "w3")],
      props=[P("mu_chalkline", 0.0, 3.2, 2.6, name="chalk")],
      shots=[sh(0, "se", "medium", "chest", 8, el=4, fov=52, **W), sh("w3", ["se", "ka"], "wide", "chest", 0, el=8, fov=50, move="pull", amount=0.05, **W)],
      sfx=[["mu_warm", "w3", 0.5]]),
]

# ------------------------------------------------------------------ 음악·목소리
MUSIC_DIR = "/mnt/project-files/24편_무인도에_떨어진_라이벌_둘/music/"
MUSIC = [(0, "1_표류_playful.wav", 0.0, 0.0), (7, "2_섬모험_ukulele.wav", 0.0, -1.0), (18, "3_태풍_tense_cinematic.wav", 0.0, -1.0),
         (25, "4_모닥불_acoustic_guitar.wav", 0.0, 0.0), (31, "5_떠나는뗏목_emotional_orchestra.wav", 0.0, -1.0), (38, "6_아침_hopeful_folk.wav", 40.0, 0.0)]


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



# ------------------------------------------------------------------ 표정: 일반 이름 -> 24편 표정 (mu_<인물>_<표정>)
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
WHO = {"se": "seo", "sk": "seo", "ka": "kang", "kk": "kang"}


def _have(n):
    return os.path.exists(os.path.join(FACE_DIR, n + ".png")) or any(f.startswith(n + ".") for f in os.listdir(FACE_DIR))


def sp_face(who, f):
    if not f or f.startswith("mu_"):
        return f
    base = WHO.get(who, "extra")
    e = GEN.get(f, f)
    for c in [e] + FALLBACK.get(e, []) + ["neutral"]:
        if _have("mu_%s_%s" % (base, c)):
            return "mu_%s_%s" % (base, c)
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
    name = sys.argv[3] if len(sys.argv) > 3 else "isle_two"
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
            t = PIN[i]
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
                         cctv=False))
        t += len(w) / SR
    sf.write(os.path.join(clip, "audio", "vo.wav"), vo, SR, subtype="PCM_16")
    json.dump(dict(words=words, times=times, duration=TOTAL), open(os.path.join(clip, "timings.json"), "w"),
              ensure_ascii=False)
    json.dump(dict(words=[], times=[]), open(os.path.join(clip, "captions.json"), "w"))
    json.dump(dict(title=list(TITLE), subs=subs), open(os.path.join(clip, "subs.json"), "w"), ensure_ascii=False, indent=1)
    beats = beat_texts()
    early(beats)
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
