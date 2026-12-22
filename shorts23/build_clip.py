# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (23편): "세상의 모든 문이 뒤섞인 날".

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

CAST_MAP = {"jo": "dr_jio", "yu": "dr_yuna", "ke": "dr_keeper", "da": "dr_dad", "dh": "dr_dad_home", "ne": "dr_news",
            "l0": "dr_lost0", "l1": "dr_lost1", "l2": "dr_lost2", "l3": "dr_lost3", "l4": "dr_lost4", "l5": "dr_lost5"}
HOME, BATH, ICE, SAND, HUB, SEA, CLOUD = "dr_home", "dr_bath", "dr_ice", "dr_desert", "dr_hub", "dr_sea", "dr_cloud"
DAY, DUSK, NIGHT = "dr_hub_day", "dr_hub_dusk", "dr_hub_night"
W = dict(world_az=True, drift=0.12)      # 카메라가 계속 다가가는 속도 (%/프레임): 긴 장면에서 인물·글씨가 잘리지 않게 느리게
SLOTS = (-12.0, -6.0, 0.0, 6.0, 12.0)          # 광장 앞줄 문 자리 (y=-12)


def door(color, state, x, y, t0=None, t1=None, name=None, yaw=0, **kw):
    """문 소품. state: '', 'open_ice', 'wide_sea', 'shut_home', 'lock', 'locked' ... t0 부터 t1 까지 보임(움직이는 문은 t0 에 시작)."""
    d = P("dr_door_" + color + ("_" + state if state else ""), x, y, 0, name=name or "d_%s_%s" % (color, state or "c"), yaw=yaw, **kw)
    if t0 is not None:
        d["show"] = t0
        if state.startswith(("open", "shut", "lock")) and state != "locked":
            d["delay"] = t0
    if t1 is not None:
        d["hide"] = t1
    return d


def opening(color, world, x, y, t, **kw):
    """닫힌 문이 t 에 열림 (두 소품을 바꿔 끼움)."""
    n = kw.pop("name", "o_%s_%g" % (color, x))
    return [door(color, "", x, y, None, t, name=n + "a", **kw), door(color, "open_" + world, x, y, t, None, name=n + "b", **kw)]


def locking(color, x, y, t, **kw):
    n = "k_%s_%g" % (color, x)
    return [door(color, "", x, y, None, t, name=n + "a", **kw), door(color, "lock", x, y, t, None, name=n + "b", **kw)]


def peng(kind, x, y, yaw=0, name="peng", **kw):
    return P("dr_peng" + ("_" + kind if kind else ""), x, y, 0, name=name, yaw=yaw, **kw)


def pwalk(pts, kind="walk", name="peng", **kw):
    """펭귄 이동: pts = [(t, x, y, yaw)]."""
    return P("dr_peng_" + kind, pts[0][1], pts[0][2], 0, name=name, path=[[t, x, y, yaw, 0.0] for (t, x, y, yaw) in pts], **kw)


def key(kind="giant", **kw):
    return P("dr_key_" + kind, 0.0, -34.0, 33.0, name=kw.pop("name", "key"), **kw)


COL = ("red", "blue", "green", "yellow", "wood")


def row(skip=(), state=""):
    return [door(c, state, x, -12.0, name="r%d" % k) for k, (c, x) in enumerate(zip(COL, SLOTS)) if k not in skip]


PEE1 = {"arms.swing": (42, 42), "arms.raise": (-34, -34), "torso.pitch": 16, "head.nod": -8, "lleg.swing": 12, "rleg.swing": -8, "torso.roll": 6}
PEE2 = {"arms.swing": (42, 42), "arms.raise": (-34, -34), "torso.pitch": 16, "head.nod": -8, "lleg.swing": -8, "rleg.swing": 12, "torso.roll": -6}
KNOB = {"rarm.swing": 88, "rarm.raise": 2, "torso.pitch": 4}
KNOB_L = {"larm.swing": 88, "larm.raise": 2, "torso.pitch": 4}
HUG = {"arms.swing": (88, 88), "arms.raise": (-16, -16), "head.nod": 6}
ANGRY_CALL = {"rarm.swing": 128, "rarm.raise": -34, "larm.swing": 10, "head.nod": -4}


def dance(who, t0, n=5, step=0.4):
    return [pose(who, PEE1 if k % 2 == 0 else PEE2, t0 + k * step, keep=True) for k in range(n)]


BEATS = [
    # 1 아침에 화장실 문을 열었더니, 남극이었다
    B(HOME, {"jo": [1.7, 0.2, 180]}, look="dr_home_day",
      do=[pose("jo", KNOB, "w1", keep=True), fc("jo", "sleep"), dict(who="jo", do="turn", yaw=20, at="w4-0.2"), pose("jo", SHRUG, "w4", keep=True), fc("jo", "shock", "w3")],
      props=opening("white", "ice", 0.0, -7.0, "w2", name="wd") + [P("dr_snow_burst", 0.0, -6.0, 0, name="burst", show="w3", delay="w3")],
      shots=[sh(0, "jo", 0.31, "chest", 20, el=6, fov=56, move="push", amount=0.08, **W), sh("w4", "jo", "medium", "chest", 14, el=2, fov=56, move="push", amount=0.12, **W)],
      sfx=[["dr_open_magic", "w2", 0.6], ["dr_wind_ice", "w3", 0.45]]),
    # 2 쾅 닫고, 다시 열었다. 이번엔 펭귄이 서 있었다
    B(HOME, {"jo": [2.4, 0.2, 180]}, look="dr_home_day",
      do=[pose("jo", KNOB, 0.0, keep=True), fc("jo", "scream"), pose("jo", SHRUG, "w4", keep=True), fc("jo", "shock", "w4")],
      props=[door("white", "shut_ice", 0.0, -7.0, 0.0, "w3", name="a"), door("white", "open_ice", 0.0, -7.0, "w3", None, name="b"), peng("", -0.6, -4.0, show="w4")],
      shots=[sh(0, "jo", 0.31, "chest", 16, el=6, fov=56, move="push", amount=0.05, **W), sh("w4", ["prop:peng", "jo"], "wide", "chest", 12, el=6, fov=50, move="push", amount=0.15, **W)],
      sfx=[["dr_shut", 0.05, 0.65], ["dr_open_magic", "w3", 0.5], ["dr_peng", "w5", 0.55]]),
    # 3a 옆집은 냉장고를 열자 사막
    B(HOME, {"l5": [4.6, 0.0, 200]}, look="dr_home_day", text="옆집은 냉장고를 열자 사막,",
      do=[pose("l5", KNOB, "w0", keep=True), fc("l5", "neutral"), fc("l5", "shock", "w3")],
      props=[P("dr_fridge", 6.6, -5.0, 0, name="f0", hide="w1"), P("dr_fridge_open_desert", 6.6, -5.0, 0, name="f1", show="w1", delay="w1"), P("dr_sand_burst", 6.6, -4.4, 0.6, name="s", show="w3", delay="w3", scale=0.7), door("white", "", 0.0, -7.0)],
      shots=[sh(0, "l5", 0.33, "chest", 0, el=6, fov=56, move="push", amount=0.08, **W)],
      sfx=[["dr_open", "w1", 0.5], ["dr_sand", "w2", 0.5]]),
    # 3b 윗집은 옷장을 열자 바다였다
    B(HOME, {"l0": [0.8, 0.2, 180]}, look="dr_home_day", text="윗집은 옷장을 열자 바다였다.",
      do=[pose("l0", KNOB, "w0", keep=True), pose("l0", GUARD, "w3", keep=True), fc("l0", "shock", "w2")],
      props=[P("dr_wardrobe", 0.0, -5.6, 0, name="c0", hide="w1"), P("dr_wardrobe_open_sea", 0.0, -5.6, 0, name="c1", show="w1", delay="w1"), P("dr_splash", 0.0, -4.2, 0.4, name="s", show="w3", delay="w3")],
      shots=[sh(0, "l0", 0.33, "chest", 28, el=6, fov=58, move="push", amount=0.12, **W)],
      sfx=[["dr_open", "w1", 0.5], ["dr_wave", "w2", 0.55]]),
    # 4 뉴스 앵커
    B(HOME, {"ne": [0.0, -0.9, 0]}, look="dr_home_day",
      do=[fc("ne", "worried"), pose("ne", CHAT, "w1"), fc("ne", "scream", "w4"), pose("ne", STOP, "w5", keep=True)],
      props=[P("dr_news_desk", 0.0, 0.0, 0, name="desk")],
      shots=[sh(0, "ne", 0.44, "chest", 0, el=2, fov=56, face_y=0.49, move="push", amount=0.02, world_az=True, drift=0.05)],
      sfx=[["dr_news", 0.0, 0.5]]),
    # 5 하지만 나는 이미, 화장실이 너무 급했다
    B(HOME, {"jo": [0.6, 1.4, 0]}, look="dr_home_day",
      do=dance("jo", 0.0, 7, 0.36) + [fc("jo", "grit"), fc("jo", "teary", "w3")],
      props=[door("white", "wide_ice", 0.0, -7.0), peng("", -2.2, 1.2, 10)],
      shots=[sh(0, ["jo", "prop:peng"], "medium", "chest", -6, el=4, fov=58, move="push", amount=0.03, **W)],
      sfx=[["dr_peng", "w4", 0.4]]),
    # 6 남극으로 뛰어든 순간, 등 뒤에서 문이 닫혔다
    B(ICE, {"jo": [0.6, -5.4, 0]}, look="dr_ice_day",
      do=[run("jo", 1.0, -2.2, 0.0), fc("jo", "grit"), fc("jo", "shock", "w6"), dict(who="jo", do="turn", yaw=180, at="w6+0.1")],
      props=[door("white", "wide_home", 0.0, -7.0, None, "w5", name="a"), door("white", "shut_home", 0.0, -7.0, "w5", None, name="b"), peng("flap", -3.4, -4.0, 20)],
      shots=[sh(0, ["jo", "prop:peng"], "wide", "chest", 6, el=8, fov=62, move="push", amount=0.03, **W)],
      sfx=[["dr_step_run", 0.0, 0.45], ["dr_wind_ice", 0.2, 0.35], ["dr_shut", "w6", 0.65]]),
    # 7 얼른 다시 열자, 우리 집이 아니었다. 사막이었다
    B(ICE, {"jo": [1.8, 1.2, 180]}, look="dr_ice_day",
      do=[pose("jo", KNOB, 0.0, keep=True), fc("jo", "worried"), dict(who="jo", do="turn", yaw=20, at="w5-0.2"), pose("jo", SHRUG, "w5", keep=True), fc("jo", "shock", "w4")],
      props=opening("white", "desert", 0.0, -5.0, "w2", name="wd") + [P("dr_sand_burst", -0.6, -3.6, 0, name="s", show="w6", delay="w6", scale=0.7), peng("", -2.6, 0.2, 150)],
      shots=[sh(0, "jo", "wide", "chest", 22, el=6, fov=62, move="push", amount=0.12, **W), sh("w6", "jo", "medium", "chest", 14, el=2, fov=56, **W)],
      sfx=[["dr_open_magic", "w2", 0.55], ["dr_sting", "w4", 0.3], ["dr_sand", "w6", 0.5]]),
    # 8 지오: 우리 집, 어디 갔어!
    B(SAND, {"jo": [1.4, 1.4, 0]}, look="dr_desert_day",
      do=[pose("jo", SHOUT, 0.0, keep=True), fc("jo", "scream")],
      props=[peng("", -2.2, 1.8, 0)],
      shots=[sh(0, ["jo", "prop:peng"], 0.42, "chest", 0, el=1, fov=56, move="pull", amount=0.03, **W)],
      sfx=[["dr_sand", 0.0, 0.35]]),
    # 9 펭귄 한 마리가, 뒤뚱뒤뚱 나를 따라왔다
    B(SAND, {"jo": [1.6, -3.0, 0]}, look="dr_desert_day",
      do=[walk("jo", 1.4, 2.6, 0.0), fc("jo", "worried"), dict(who="jo", do="look", turn=-50, at="w3"), fc("jo", "neutral", "w3")],
      props=[pwalk([(0.0, -2.4, -4.4, 0), (4.0, -2.2, 1.6, 0)])],
      shots=[sh(0, ["jo", "prop:peng"], "wide", "chest", 6, el=8, fov=56, **W)],
      sfx=[["dr_peng_step", 0.1, 0.5], ["dr_peng", "w3", 0.5], ["dr_peng_step", 1.7, 0.5]]),
    # 10 문을 열 때마다, 세상이 통째로 바뀌었다
    B(SAND, {"jo": [0.0, 3.0, 180]}, look="dr_desert_day",
      do=[pose("jo", THROW, 0.05), pose("jo", SPREAD, "w3", keep=True), fc("jo", "determined"), fc("jo", "awe", "w3")],
      props=opening("blue", "sea", 5.4, -4.0, 0.2) + opening("red", "cloud", 0.0, -5.0, "w2") + opening("green", "light", -5.4, -4.0, "w3") + [peng("flap", 2.4, 1.4, 180)],
      shots=[sh(0, "jo", "wide", "chest", 0, el=10, fov=70, move="push", amount=0.15, **W)],
      sfx=[["dr_open_magic", 0.2, 0.5], ["dr_open_magic", "w2", 0.5], ["dr_open_magic", "w3", 0.5], ["dr_whoosh", "w4", 0.4]]),
    # 11a 파도치는 바닷가
    B(SEA, {"jo": [0.0, -1.0, 0]}, look="dr_sea_day", text="파도치는 바닷가,",
      do=[run("jo", 1.0, 7.0, 0.0), fc("jo", "awe")],
      props=[door("blue", "wide_desert", 0.0, -3.0), pwalk([(0.0, -3.4, -0.6, 0), (2.0, -3.0, 5.2, 0)])],
      shots=[sh(0, "jo", "wide", "chest", -8, el=10, fov=66, **W)],
      sfx=[["dr_wave", 0.0, 0.6]]),
    # 11b 구름 위 풍차
    B(CLOUD, {"jo": [0.4, 0.0, 60]}, look="dr_cloud_day", text="구름 위 풍차,",
      do=[walk("jo", 1.8, 0.8, 0.0), fc("jo", "smile")],
      props=[pwalk([(0.0, -2.8, -0.4, 300), (2.0, -1.4, 0.4, 300)])],
      shots=[sh(0, ["jo", "prop:peng"], 0.34, "chest", -10, el=4, fov=62, move="push", amount=0.03, **W)],
      sfx=[["dr_cloud", 0.0, 0.5]]),
    # 11c 그리고 문만 가득한 광장
    B(HUB, {"jo": [0.0, 6.0, 180]}, look=DAY, text="그리고 문만 가득한 광장.",
      do=[fc("jo", "awe"), dict(who="jo", do="look", nod=-16, at=0.0)],
      props=row() + [peng("", -2.6, 5.4, 180)],
      shots=[sh(0, "jo", "wide", "chest", 8, el=4, fov=78, move="pull", amount=0.2, **W)],
      sfx=[["dr_truth", 0.1, 0.4]]),
    # 12 유나: 지오야! 너도 갇혔어? 난 벌써 문 47개째야!
    B(HUB, {"yu": [1.2, -5.0, 0], "jo": [-5.4, 4.6, 200]}, look=DAY,
      do=[run("yu", 1.2, 2.4, 0.0), fc("yu", "scream"), pose("yu", CHAT, "w3"), pose("yu", SHRUG, "w5", keep=True), fc("yu", "teary", "w5"), fc("jo", "shock")],
      props=row(skip=(3,)) + [door("yellow", "wide_sea", 6.0, -12.0, name="yd")],
      shots=[sh(0, "yu", "wide", "chest", -6, el=6, fov=58, **W), sh("w3", "yu", "medium", "chest", -8, el=2, fov=50, move="push", amount=0.12, **W)],
      sfx=[["dr_step_run", 0.0, 0.4]]),
    # 13 내 친구 유나였다. 광장엔, 길 잃은 사람이 가득했다
    B(HUB, {"jo": [1.8, 8.0, 180], "yu": [-1.8, 8.0, 180], "l0": [-6.0, -2.0, 30], "l1": [5.6, -3.0, 330], "l2": [0.4, -4.0, 60], "l3": [-9.0, -6.0, 80], "l4": [9.4, 0.0, 280], "l5": [3.0, 1.0, 20]}, look=DAY,
      do=[walk("l0", 2.0, -1.0, 0.0), walk("l3", -3.0, -7.0, 0.2), run("l4", -4.0, 2.0, "w3"), pose("l1", SHRUG, 0.2, keep=True), pose("l2", THINK, 0.1, keep=True), fc("jo", "smile"), fc("yu", "smile"),
          pose("l5", PEER, 0.1, keep=True)] + [fc(k, "worried") for k in ("l0", "l1", "l2", "l3", "l4", "l5")] + [dict(who="jo", do="look", turn=40, at=0.1), dict(who="yu", do="look", turn=-40, at=0.1)],
      props=row(),
      shots=[sh(0, ["jo", "yu"], "medium", "chest", 0, el=6, fov=60, **W), sh("w3", ["jo", "yu", "l0", "l1", "l2", "l5"], "wide", "chest", 0, el=14, fov=60, move="push", amount=0.05, **W)]),
    # 14 잠옷 입은 사람, 머리 감다 온 사람까지
    B(HUB, {"l0": [3.0, 1.0, 10], "l2": [7.4, -4.0, 340], "l1": [-3.0, 1.0, 350], "l5": [-7.6, -4.0, 10]}, look=DAY,
      do=[fc("l0", "teary"), pose("l0", SHRUG, 0.1, keep=True), fc("l2", "worried"), fc("l1", "scream"), pose("l1", GUARD, "w3", keep=True), fc("l5", "shock")],
      props=row(),
      shots=[sh(0, "l0", "medium", "chest", 0, el=2, fov=52, move="push", amount=0.1, **W), sh("w3", "l1", "medium", "chest", 0, el=2, fov=52, move="push", amount=0.1, **W)],
      sfx=[["dr_bubble", "w3", 0.4]]),
    # 15 그때 하늘에, 거대한 열쇠가 나타났다
    B(HUB, {"jo": [1.6, 8.0, 180], "yu": [-1.6, 8.0, 180], "l0": [6.0, 2.0, 180], "l3": [-6.0, 2.0, 180]}, look=DUSK,
      do=[dict(who=k, do="look", nod=-24, at="w1") for k in ("jo", "yu", "l0", "l3")] + [fc(k, "shock") for k in ("jo", "yu", "l0", "l3")] + [pose("l3", SCARED, "w3", keep=True)],
      props=row() + [key("appear", show="w2", delay="w2")],
      shots=[sh(0, ["jo", "yu"], "wide", "chest", 0, el=-9, fov=66, **W)],
      sfx=[["dr_key_rise", "w2-0.2", 0.7]]),
    # 16 철컥. 문이 하나씩, 잠기기 시작했다
    B(HUB, {"l4": [4.6, -6.4, 180], "l3": [-4.6, -6.4, 180]}, look=DUSK,
      do=[pose("l4", KNOB, 0.0, keep=True), fc("l4", "scream"), pose("l4", SCARED, "w2", keep=True), pose("l3", KNOB, "w1", keep=True), pose("l3", SCARED, "w4", keep=True), fc("l3", "fear")],
      props=locking("wood", 12.0, -12.0, 0.1) + locking("yellow", 6.0, -12.0, "w1") + locking("green", 0.0, -12.0, "w2") + locking("blue", -6.0, -12.0, "w3") + locking("red", -12.0, -12.0, "w4"),
      shots=[sh(0, ["l4", "l3"], 0.24, "chest", 0, el=8, fov=62, move="push", amount=0.06, **W)],
      sfx=[["dr_lock", 0.05, 0.65], ["dr_lock", "w1", 0.55], ["dr_lock", "w2", 0.55], ["dr_lock", "w3", 0.55], ["dr_lock", "w4", 0.6]]),
    # 17 문지기: 자정이 되면, 모든 문이 잠겨. 영원히
    B(HUB, {"ke": [0.0, 0.0, 0]}, look=DUSK,
      do=[hold("ke", "dr_keyring", 0), fc("ke", "cold")],
      props=row(state="locked"),
      shots=[sh(0, "ke", 0.5, "chest", 0, el=-1, fov=58, move="push", amount=0.03, **W)],
      sfx=[["dr_gong", 0.0, 0.4]]),
    # 18 열쇠 꾸러미를 든 아이. 문지기였다
    B(HUB, {"ke": [0.0, -1.0, 0], "jo": [3.2, 1.6, 205], "yu": [-3.2, 1.6, 155]}, look=DUSK,
      do=[hold("ke", "dr_keyring", 0), fc("ke", "cold"), fc("jo", "shock"), fc("yu", "shock")],
      props=row(state="locked") + [key()],
      shots=[sh(0, ["ke", "jo", "yu"], "wide", "chest", 0, el=-2, fov=66, move="push", amount=0.03, **W)],
      sfx=[["dr_lock", "w1", 0.35]]),
    # 19 지오: 집으로 가는 문은, 어디 있어?
    B(HUB, {"jo": [1.6, 2.0, 300], "ke": [-2.2, 0.6, 110]}, look=DUSK,
      do=[fc("jo", "scream"), pose("jo", SHOUT, 0.0, keep=True), hold("ke", "dr_keyring", 0), fc("ke", "neutral")],
      props=row(state="locked"),
      shots=[sh(0, "jo", "medium", "chest", -30, el=2, fov=52, move="push", amount=0.15, **W)]),
    # 20 문지기: 딱 하나 있어. 그런데 넌, 맨 처음에 지나쳤어
    B(HUB, {"ke": [0.0, 1.0, 20], "jo": [9.0, 3.4, 260]}, look=DUSK,
      do=[hold("ke", "dr_keyring", 0), fc("ke", "neutral"), fc("ke", "smug", "w4"), dict(who="ke", do="nod", at="w1"), fc("jo", "shock")],
      props=row(state="locked"),
      shots=[sh(0, "ke", "medium", "chest", 6, el=2, fov=50, **W), sh("w3", "ke", "medium", "chest", 14, el=0, fov=52, move="push", amount=0.15, **W)],
      sfx=[["dr_sting", "w4", 0.4]]),
    # 21 남은 시간은, 10분
    B(HUB, {"jo": [1.6, 8.0, 180], "yu": [-1.6, 8.0, 180]}, look=DUSK,
      do=[fc("jo", "shock"), fc("yu", "fear"), dict(who="jo", do="look", nod=-18, at=0.0), dict(who="yu", do="look", nod=-18, at=0.0)],
      props=row(state="locked") + [P("dr_timer_10", 0.0, -11.0, 13.5, name="timer", scale=1.5)],
      shots=[sh(0, ["jo", "yu"], "wide", "chest", 0, el=-8, fov=64, move="push", amount=0.12, **W)],
      sfx=[["dr_tick", 0.0, 0.6]]),
    # 22a 우리는 문을 닥치는 대로 열었다
    B(HUB, {"jo": [3.6, -5.0, 180], "yu": [-3.6, -5.0, 180]}, look=DUSK, text="우리는 문을 닥치는 대로 열었다.",
      do=[pose("jo", KNOB, 0.0, keep=True), pose("yu", KNOB, 0.1, keep=True), fc("jo", "determined"), fc("yu", "determined"), pose("jo", THROW, "w2", keep=True), pose("yu", THROW, "w3", keep=True)],
      props=opening("yellow", "cloud", 6.0, -12.0, "w1") + opening("green", "desert", 0.0, -12.0, "w2") + opening("blue", "sea", -6.0, -12.0, "w3") + [door("red", "locked", -12.0, -12.0), door("wood", "locked", 12.0, -12.0), peng("flap", 0.0, -3.6, 180)],
      shots=[sh(0, ["jo", "yu"], "wide", "chest", 0, el=10, fov=64, move="push", amount=0.15, **W)],
      sfx=[["dr_open", "w1", 0.5], ["dr_open", "w2", 0.5], ["dr_open", "w3", 0.5]]),
    # 22b 구름 위, 사막
    B(CLOUD, {"jo": [2.4, 0.0, 180], "yu": [-2.2, 0.4, 180]}, look="dr_cloud_day", text="구름 위, 사막,",
      do=[run("jo", 2.0, -3.6, 0.0), run("yu", -1.6, -3.2, 0.1), fc("jo", "determined"), fc("yu", "determined")],
      props=[door("green", "wide_desert", 0.0, -7.0), pwalk([(0.0, 0.0, 3.0, 180), (2.0, 0.0, -2.0, 180)])],
      shots=[sh(0, ["jo", "yu"], "wide", "chest", 0, el=8, fov=54, **W)],
      sfx=[["dr_step_run", 0.0, 0.45], ["dr_cloud", 0.0, 0.35]]),
    # 22c 모르는 집 욕실
    B(BATH, {"l4": [2.8, 1.0, 310], "jo": [-0.8, 2.8, 100], "yu": [-3.4, 2.2, 80]}, look="dr_bath", text="모르는 집 욕실.",
      do=[fc("l4", "scream"), pose("l4", GUARD, 0.2, keep=True), fc("jo", "shock"), fc("yu", "shock")],
      shots=[sh(0, ["l4", "jo", "yu"], "wide", "chest", 0, el=5, fov=50, **W)],
      sfx=[["dr_oops", "w1", 0.5]]),
    # 23 유나: 으악, 죄송합니다!
    B(BATH, {"yu": [0.0, 2.0, 0], "jo": [-2.6, 1.4, 10]}, look="dr_bath",
      do=[fc("yu", "scream"), pose("yu", BOW, "w1", keep=True), pose("jo", BOW, "w1+0.1", keep=True), fc("jo", "worried")],
      shots=[sh(0, ["yu", "jo"], "medium", "chest", 0, el=2, fov=54, **W)],
      sfx=[["dr_oops", "w1", 0.5]]),
    # 24 그런데 이상했다. 유나가 여는 문은, 전부 바다였다
    B(HUB, {"yu": [0.0, -6.0, 180], "jo": [3.4, 3.0, 190]}, look=NIGHT,
      do=[pose("yu", KNOB, "w2", keep=True), fc("yu", "worried"), pose("yu", SHRUG, "w6", keep=True), fc("jo", "worried"), pose("jo", THINK, 0.2, keep=True)],
      props=opening("yellow", "sea", 6.0, -12.0, "w2") + opening("green", "sea", 0.0, -12.0, "w3") + opening("blue", "sea", -6.0, -12.0, "w4") + [door("red", "locked", -12.0, -12.0), door("wood", "locked", 12.0, -12.0)],
      shots=[sh(0, ["yu", "jo"], "wide", "chest", 4, el=8, fov=66, move="push", amount=0.15, **W)],
      sfx=[["dr_sting", 0.1, 0.35], ["dr_open", "w2", 0.45], ["dr_open", "w3", 0.45], ["dr_wave", "w4", 0.5]]),
    # 25 유나: 우리 언니가, 작년에 바닷가로 이사 갔거든. 보고 싶다
    B(HUB, {"yu": [1.0, -6.6, 20], "jo": [7.6, -4.0, 250]}, look=NIGHT,
      do=[fc("yu", "calm_sad"), fc("yu", "teary", "w6"), pose("yu", SAD, "w6", keep=True), fc("jo", "neutral")],
      props=[door("green", "wide_sea", 0.0, -12.0)],
      shots=[sh(0, "yu", "medium", "chest", -6, el=2, fov=52, move="push", amount=0.05, **W)],
      sfx=[["dr_wave", 0.0, 0.35]]),
    # 26 그 순간, 머릿속이 번쩍했다
    B(HUB, {"jo": [0.0, 2.0, 0]}, look=NIGHT,
      do=[pose("jo", THINK, 0.0, keep=True), fc("jo", "neutral"), fc("jo", "shock", "w3"), pose("jo", AWAKE, "w3", keep=True)],
      props=row(state="locked") + [P("dr_bulb", 0.0, 2.0, 6.0, name="bulb", show="w3")],
      shots=[sh(0, "jo", "medium", "chest", -6, el=0, fov=58, move="push", amount=0.15, **W)],
      sfx=[["dr_idea", "w3", 0.6]]),
    # 27 지오: 문은 뒤섞인 게 아니야. 보고 싶은 사람한테, 이어진 거야!
    B(HUB, {"jo": [2.6, -1.0, 320], "yu": [-2.0, 0.0, 60]}, look=NIGHT,
      do=[fc("jo", "determined"), pose("jo", CHAT, 0.1), pose("jo", POINT, "w4", keep=True), fc("jo", "awe", "w4"), fc("yu", "awe", "w5"), dict(who="yu", do="turn", yaw=180, at="w5")],
      props=[door("blue", "wide_sea", -2.0, -12.0), door("red", "locked", -12.0, -12.0), door("wood", "locked", 12.0, -12.0), P("dr_heart_line", -2.0, -0.4, 2.4, name="line", show="w6")],
      shots=[sh(0, "jo", "medium", "chest", -14, el=2, fov=50, **W), sh("w4", ["jo", "yu"], "wide", "chest", 10, el=8, fov=62, move="push", amount=0.12, **W)],
      sfx=[["dr_truth", "w6", 0.55]]),
    # 28 그럼 내 첫 번째 문은, 왜 남극이었을까
    B(HUB, {"jo": [0.0, 3.0, 0]}, look=NIGHT,
      do=[fc("jo", "worried"), fc("jo", "calm_sad", "w5"), dict(who="jo", do="look", nod=16, turn=-24, at="w1")],
      props=row(state="locked") + [peng("", -2.6, 3.6, 30)],
      shots=[sh(0, ["jo", "prop:peng"], "medium", "chest", -8, el=4, fov=58, move="push", amount=0.03, **W)]),
    # 29 남극엔, 3년째 기지에서 일하는 아빠가 있다
    B(ICE, {"da": [0.0, 1.0, 15]}, look="dr_ice_storm",
      do=[hold("da", "dr_phone", 0), pose("da", READ_PAPER, 0.0, keep=True), fc("da", "calm_sad"), fc("da", "smile", "w4")],
      props=[P("dr_snow", 0.0, -9.0, 0, name="snow")],
      shots=[sh(0, "da", 0.4, "chest", -18, el=4, fov=60, **W), sh("w3", "da", "medium", "chest", -10, el=2, fov=50, move="push", amount=0.12, **W)],
      sfx=[["dr_wind_ice", 0.0, 0.4]]),
    # 30 마지막 통화에서, 나는 화를 냈다. 하나도 안 보고 싶다고
    B(HOME, {"jo": [0.0, 1.0, 20]}, look="dr_home_eve",
      do=[hold("jo", "dr_phone", 0), pose("jo", ANGRY_CALL, 0.0, keep=True), fc("jo", "grit"), fc("jo", "scream", "w3"), fc("jo", "teary", "w7")],
      props=[door("white", "", 0.0, -7.0)],
      shots=[sh(0, "jo", 0.44, "chest", -8, el=2, fov=58, move="push", amount=0.03, **W)]),
    # 31 그런데 문은, 내 거짓말에 속지 않았다
    B(HUB, {"jo": [0.0, 1.0, 180]}, look=NIGHT,
      do=[fc("jo", "teary"), dict(who="jo", do="turn", yaw=20, at="w3"), pose("jo", HANDS_LOOK, "w3+0.4", keep=True)],
      props=[door("white", "wide_ice", 0.0, -12.0), P("dr_heart_line", 0.0, 0.4, 2.4, name="line", show="w1"), peng("", -3.0, 0.4, 340)],
      shots=[sh(0, "jo", "wide", "chest", 14, el=8, fov=62, move="push", amount=0.15, **W)],
      sfx=[["dr_truth", "w1", 0.5]]),
    # 32 지오: 펭귄아! 네가 온 문, 기억나?
    B(HUB, {"jo": [1.2, 1.0, 310]}, look=NIGHT,
      do=[pose("jo", KNEEL_UP, 0.0, keep=True), fc("jo", "determined"), fc("jo", "scream", "w0")],
      props=row(state="locked") + [peng("flap", -2.2, 2.6, 125)],
      shots=[sh(0, ["jo", "prop:peng"], "medium", "chest", -4, el=6, fov=56, move="push", amount=0.12, **W)],
      sfx=[["dr_peng", "w3", 0.6]]),
    # 33 펭귄이 배를 깔고, 총알처럼 미끄러졌다
    B(HUB, {"jo": [2.0, -5.0, 0], "yu": [-2.0, -6.0, 0]}, look=NIGHT,
      do=[run("jo", 2.4, 6.0, 0.1), run("yu", -2.4, 5.0, 0.2), fc("jo", "determined"), fc("yu", "shock")],
      props=row(state="locked") + [pwalk([(0.0, 0.0, -4.0, 0), (0.7, 0.0, 0.0, 0), (3.2, 0.4, 11.0, 0)], kind="slide")],
      shots=[sh(0, ["jo", "yu", "prop:peng"], "wide", "chest", -14, el=10, fov=60, follow=True, **W)],
      sfx=[["dr_slide", 0.2, 0.6], ["dr_step_run", 0.3, 0.45], ["dr_whoosh", "w3", 0.45]]),
    # 34 남은 시간 1분. 등 뒤에서, 문들이 줄줄이 잠겼다
    B(HUB, {"jo": [2.0, -8.0, 0], "yu": [-2.0, -8.6, 0]}, look=NIGHT,
      do=[run("jo", 1.9, 2.4, 0.0), run("yu", -1.9, 1.8, 0.0), fc("jo", "grit"), fc("yu", "fear")],
      props=locking("wood", 12.0, -12.0, "w3") + locking("yellow", 6.0, -12.0, "w4") + locking("green", 0.0, -12.0, "w5") + locking("blue", -6.0, -12.0, "w6") + locking("red", -12.0, -12.0, "w7") + [P("dr_timer_1", 0.0, -11.0, 12.5, name="timer", scale=1.5), mk("view", 0.0, 2.0, 0.0, 7, 6)],
      shots=[sh(0, "prop:view", 0.33, "chest", 0, el=4, fov=66, move="push", amount=0.02, **W)],
      sfx=[["dr_tick", 0.0, 0.45], ["dr_lock_run", "w3", 0.6], ["dr_step_run", 0.0, 0.4]]),
    # 35 유나: 지오야! 저기, 마지막 문이야! 뛰어!
    B(HUB, {"yu": [2.6, 3.0, 200], "jo": [-3.4, 4.6, 180]}, look=NIGHT,
      do=[pose("yu", POINT, "w1", keep=True), fc("yu", "scream"), fc("jo", "determined"), run("jo", -1.4, -7.0, "w4")],
      props=[door("white", "", 0.0, -12.0), door("red", "locked", -12.0, -12.0), door("blue", "locked", -6.0, -12.0), door("yellow", "locked", 6.0, -12.0), door("wood", "locked", 12.0, -12.0), peng("flap", 0.4, -7.6, 180)],
      shots=[sh(0, "yu", "medium", "chest", 190, el=2, fov=52, **W), sh("w2", ["yu", "jo", "prop:peng"], "wide", "chest", 4, el=10, fov=62, move="push", amount=0.12, **W)],
      sfx=[["dr_step_run", "w4", 0.4]]),
    # 36 문을 열자, 눈보라가 쏟아졌다
    B(HUB, {"jo": [0.8, -5.6, 180]}, look=NIGHT,
      do=[pose("jo", KNOB, 0.0, keep=True), fc("jo", "determined"), pose("jo", GUARD, "w2", keep=True), fc("jo", "grit", "w2")],
      props=opening("white", "storm", 0.0, -12.0, "w1", name="wd") + [P("dr_snow_burst", 0.0, -11.0, 0, name="burst", show="w2", delay="w2")],
      shots=[sh(0, "jo", "wide", "chest", 20, el=6, fov=62, move="push", amount=0.1, **W)],
      sfx=[["dr_open", "w1", 0.55], ["dr_storm", "w1+0.3", 0.65]]),
    # 37 그 끝에, 빨간 외투 하나가 서 있었다
    B(ICE, {"jo": [2.2, 5.0, 180], "da": [-1.8, -4.0, 160]}, look="dr_ice_storm",
      do=[fc("jo", "awe"), dict(who="da", do="turn", yaw=0, at="w3+0.2"), fc("da", "shock", "w3")],
      props=[P("dr_snow", 0.0, -9.0, 0, name="snow")],
      shots=[sh(0, ["jo", "da"], "wide", "chest", 0, el=4, fov=56, move="push", amount=0.05, **W), sh("w3", "da", "medium", "chest", 0, el=2, fov=56, move="push", amount=0.1, **W)],
      sfx=[["dr_storm", 0.0, 0.4], ["dr_warm", "w3", 0.35]]),
    # 38 지오: 아빠! 거짓말이었어. 보고 싶었어!
    B(ICE, {"jo": [0.6, 6.0, 180], "da": [0.0, -1.6, 0]}, look="dr_ice_storm",
      do=[fc("jo", "teary"), fc("jo", "cry", "w1"), run("jo", 0.1, 1.25, 0.0, stop=True), pose("jo", HUG, 1.1, keep=True), pose("da", HUG, 0.9, keep=True), fc("da", "teary")],
      props=[P("dr_snow", 0.0, -9.0, 0, name="snow")],
      shots=[sh(0, ["jo", "da"], 0.42, "chest", 48, el=4, fov=52, **W), sh("w2", ["jo", "da"], "medium", "chest", 74, el=2, fov=54, move="push", amount=0.06, **W)],
      sfx=[["dr_step_run", 0.0, 0.3], ["dr_warm", 1.1, 0.45]]),
    # 39 아빠: 지오야. 아빠도 종일, 집에 가는 문을 찾고 있었어
    B(ICE, {"da": [1.2, -1.0, 340], "jo": [-1.9, 0.4, 120]}, look="dr_ice_storm",
      do=[fc("da", "teary"), fc("da", "smile", "w4"), pose("da", HAND_ON, "w1", keep=True), fc("jo", "teary")],
      props=[P("dr_snow", 0.0, -9.0, 0, name="snow")],
      shots=[sh(0, ["da", "jo"], 0.38, "chest", 0, el=2, fov=56, move="push", amount=0.03, **W)],
      sfx=[["dr_wind_ice", 0.0, 0.25]]),
    # 40 자정까지 3초. 우리는 손잡이를, 같이 잡았다
    B(ICE, {"da": [2.0, 0.6, 195], "jo": [-1.4, 0.6, 165]}, look="dr_ice_storm",
      do=[fc("da", "determined"), fc("jo", "determined"), pose("da", KNOB, "w4", keep=True), pose("jo", KNOB_L, "w4+0.1", keep=True), dict(who="da", do="look", turn=-30, at="w2"), dict(who="jo", do="look", turn=30, at="w2")],
      props=[P("dr_snow", 0.0, -9.0, 0, name="snow"), door("white", "", 0.0, -3.4), P("dr_timer_3", 0.0, -5.0, 10.0, name="timer", hide="w3")],
      shots=[sh(0, ["da", "jo"], "wide", "chest", 0, el=2, fov=66, move="push", amount=0.05, **W), sh("w3", ["da", "jo"], 0.5, "chest", 0, el=6, fov=54, move="push", amount=0.06, **W)],
      sfx=[["dr_tick", 0.0, 0.6], ["dr_gong", "w5", 0.4]]),
    # 41 문이 열렸다. 우리 집이었다
    B(HOME, {"da": [1.7, -3.6, 0], "jo": [-1.5, -3.4, 0]}, look="dr_home_eve",
      do=[walk("da", 1.7, 0.6, 0.1), walk("jo", -1.5, 0.8, 0.1), fc("da", "awe"), fc("jo", "awe"), fc("jo", "laugh", "w2"), fc("da", "smile", "w2")],
      props=[door("white", "wide_storm", 0.0, -7.0)],
      shots=[sh(0, ["da", "jo"], "wide", "chest", 6, el=4, fov=60, move="push", amount=0.12, **W)],
      sfx=[["dr_open_magic", 0.0, 0.6], ["dr_warm", "w2", 0.5]]),
    # 42 철컥. 세상의 모든 문이, 제자리로 돌아왔다
    B(HUB, {"l0": [6.0, -4.0, 180], "l1": [0.0, -4.0, 180], "l5": [-6.0, -4.0, 180], "ke": [-2.6, 1.6, 10]}, look=DAY,
      do=[walk("l0", 6.0, -9.0, "w1"), walk("l1", 0.0, -9.0, "w1+0.1"), walk("l5", -6.0, -9.0, "w1+0.2"), hold("ke", "dr_keyring", 0), fc("ke", "smile")],
      props=[door("red", "wide_home", -12.0, -12.0), door("wood", "wide_home", 12.0, -12.0)] + opening("yellow", "home", 6.0, -12.0, "w1") + opening("green", "home", 0.0, -12.0, "w1") + opening("blue", "home", -6.0, -12.0, "w1"),
      shots=[sh(0, ["ke", "l1"], 0.36, "chest", 0, el=5, fov=60, move="push", amount=0.06, **W)],
      sfx=[["dr_key_turn", 0.0, 0.65], ["dr_warm", "w3", 0.45]]),
    # 43 유나네 언니는, 유나네 옷장에서 걸어 나왔다고 한다
    B(HOME, {"yu": [-2.4, 0.4, 130], "l3": [0.4, -4.0, 0]}, look="dr_home_day",
      do=[walk("l3", 0.6, 0.0, "w1"), fc("l3", "smile"), pose("l3", WAVE_SMALL, "w4"), fc("yu", "shock"), fc("yu", "laugh", "w3"), pose("yu", CHEER, "w3")],
      props=[P("dr_wardrobe_open_sea", 0.0, -5.6, 0, name="ward", delay=-2.0)],
      shots=[sh(0, ["yu", "l3"], "wide", "chest", 10, el=6, fov=56, move="push", amount=0.12, **W)],
      sfx=[["dr_warm", "w3", 0.4]]),
    # 44 모든 게 완벽했다. 딱 하나만 빼고
    B(HOME, {"dh": [1.7, 1.0, 340], "jo": [-1.6, 1.2, 20]}, look="dr_home_eve",
      do=[fc("dh", "smile"), fc("jo", "laugh"), fc("jo", "worried", "w4"), dict(who="jo", do="look", turn=-40, at="w4")],
      props=[door("white", "", 0.0, -7.0)],
      shots=[sh(0, ["dh", "jo"], "medium", "chest", 0, el=2, fov=54, **W), sh("w3", "jo", "close", "chest", -10, el=0, fov=48, move="push", amount=0.15, **W)],
      sfx=[["dr_sting", "w3", 0.35], ["dr_peng", "w5", 0.4]]),
    # 45 아빠: 지오야. 욕조에 왜, 펭귄이 있니?
    B(BATH, {"dh": [3.0, 1.4, 350]}, look="dr_bath",
      do=[fc("dh", "shock"), dict(who="dh", do="turn", yaw=215, at="w2-0.3"), pose("dh", POINT, "w2", keep=True)],
      props=[P("dr_peng_bath", 0.0, -2.6, 1.7, name="peng")],
      shots=[sh(0, "dh", "medium", "chest", 6, el=2, fov=54, **W), sh("w2", ["prop:peng", "dh"], "wide", "chest", -6, el=8, fov=56, move="push", amount=0.15, **W)],
      sfx=[["dr_bubble", 0.0, 0.5], ["dr_peng", "w3", 0.55]]),
    # 46 보고 싶으면, 보고 싶다고 말하자. 문은 이미, 다 알고 있으니까
    B(HOME, {"jo": [0.0, 1.6, 0], "dh": [3.0, 0.4, 350], "yu": [-3.2, 0.6, 15]}, look="dr_home_eve",
      do=[fc("jo", "smile"), fc("dh", "smile"), fc("yu", "laugh"), pose("yu", WAVE_SMALL, "w4"), fc("jo", "laugh", "w5")],
      props=opening("white", "light", 0.0, -7.0, "w5", name="wd") + [peng("flap", -1.5, 2.8, 0, show="w4")],
      shots=[sh(0, "jo", "close", "chest", 0, el=2, fov=46, **W), sh("w4", ["jo", "dh", "yu"], 0.5, "chest", 0, el=2, fov=56, move="pull", amount=0.04, **W)],
      sfx=[["dr_open_magic", "w5", 0.5]]),
]

# ------------------------------------------------------------------ 음악·목소리
MUSIC_DIR = "/mnt/project-files/23편_모든_문이_뒤섞인_날/music/"
MUSIC = [(0, "1_화장실_xylophone.wav", 0.0, 0.0), (9, "2_문너머_folk_adventure.wav", 0.0, 0.0), (14, "3_자정_tense_orchestra.wav", 0.0, -1.0),
         (23, "4_진실_dreamy_violin_piano.wav", 0.0, 0.0), (31, "5_달려라_soaring_strings.wav", 40.0, 0.0),
         (36, "6_아빠_emotional_strings.wav", 0.0, 0.0), (41, "7_엔딩_joyful_guitar.wav", 0.0, 0.0)]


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



# ------------------------------------------------------------------ 표정: 일반 이름 -> 23편 표정 (dr_<인물>_<표정>)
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
WHO = {"jo": "jio", "yu": "yuna", "ke": "keeper", "da": "dad", "dh": "dad"}


def _have(n):
    return os.path.exists(os.path.join(FACE_DIR, n + ".png")) or any(f.startswith(n + ".") for f in os.listdir(FACE_DIR))


def sp_face(who, f):
    if not f or f.startswith("dr_"):
        return f
    base = WHO.get(who, "extra")
    e = GEN.get(f, f)
    for c in [e] + FALLBACK.get(e, []) + ["neutral"]:
        if _have("dr_%s_%s" % (base, c)):
            return "dr_%s_%s" % (base, c)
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
    name = sys.argv[3] if len(sys.argv) > 3 else "door_day"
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
