# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (22편): "모두가 비웃은 내 스킬은 청소, 그런데 보스가 얼룩이었다".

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

MOP_TWO = {"rarm.swing": 62, "rarm.raise": -22, "larm.swing": 58, "larm.raise": -26, "torso.pitch": 8, "head.nod": 10}      # 대걸레 두 손
MOP_L = {"rarm.swing": 58, "rarm.raise": -40, "larm.swing": 60, "larm.raise": -6, "torso.twist": 22, "torso.pitch": 14, "head.nod": 14}
MOP_R = {"rarm.swing": 62, "rarm.raise": 4, "larm.swing": 54, "larm.raise": -44, "torso.twist": -22, "torso.pitch": 14, "head.nod": 14}
MOP_UP = {"rarm.swing": 125, "rarm.raise": -10, "larm.swing": 118, "larm.raise": -20, "torso.pitch": -8, "head.nod": -16, "lleg.swing": 18, "rleg.swing": -16}
MOP_DN = {"rarm.swing": 55, "rarm.raise": -34, "larm.swing": 50, "larm.raise": -20, "torso.twist": 26, "torso.pitch": 14, "lleg.swing": 26, "rleg.swing": -22}
STAND_MOP = {"rarm.swing": 50, "rarm.raise": 6, "larm.swing": 4, "head.nod": -4}
CAST_ARMS = {"arms.swing": (105, 105), "arms.raise": (14, 14), "head.nod": -10, "torso.pitch": -2, "lleg.swing": 14, "rleg.swing": -12}

CAST_MAP = {"wo": "cl_woojin", "dj": "cl_dojin", "dw": "cl_dojin_wash", "se": "cl_seoa", "ha": "cl_halmi",
            "h0": "cl_hunter0", "h1": "cl_hunter1", "h2": "cl_hunter2", "h3": "cl_hunter3", "h4": "cl_hunter4", "h5": "cl_hunter5",
            "z0": "cl_citizen0", "z1": "cl_citizen1", "z2": "cl_citizen2"}
ST, LOBBY, CAVE, WC = "cl_street", "cl_hall", "cl_cave", "cl_toilet"
DAY, NIGHT, STARS, DAWN = "cl_street_day", "cl_street_night", "cl_street_stars", "cl_street_dawn"
W = dict(world_az=True)
BX, BY = 0.0, -16.0                  # 보스 발밑
BIG = 2.0                            # 두 배로 커진 보스
CORE = (0.0, -9.0, 18.6)             # 두 배 보스의 가슴 한 점
STONE = P("awaken_stone", 0.0, -10.0, 0.8, name="stone")
HZ = 7.4                             # 머리 위 카드 높이


def boss(kind="ink_king", scale=BIG, name=None, **kw):
    return P(kind, BX, BY, 0, name=name or "boss", scale=scale, **kw)


def mopping(who, t0, n=3, step=0.55):
    """대걸레를 좌우로 미는 동작 (n번)."""
    return [pose(who, MOP_L if k % 2 == 0 else MOP_R, t0 + k * step, keep=True) for k in range(n)]


def tear(kind="sky_tear_open", **kw):
    return P(kind, 0.0, -34.0, 34.0, name=kw.pop("name", "tear"), **kw)


HUNT = ["h0", "h1", "h2", "h3", "h4", "h5"]
RING = {"h0": [-6.4, 1.0, 155], "h1": [6.4, 1.0, 205], "h2": [-8.4, 5.0, 150], "h3": [8.4, 5.0, 210], "h4": [-4.0, 5.0, 170], "h5": [4.0, 5.0, 190]}

BEATS = [
    # 0 모두가 비웃은 내 스킬은, 청소였다 (각성석 앞, 머리 위에 '청소' 카드, 웃는 사람들)
    B(LOBBY, {"wo": [0.0, -5.0, 0], "h0": [-3.8, -2.6, 320], "h1": [3.8, -2.6, 40], "h2": [-6.0, -4.6, 300], "h3": [6.0, -4.6, 60]}, look="cl_hall_day",
      do=[fc("wo", "shock"), fc("wo", "worried", "w3")] + [fc(k, "laugh") for k in ("h0", "h1", "h2", "h3")] +
         [pose("h0", POINT, "w1"), pose("h1", LAUGH, 0.2), pose("h2", LAUGH, "w1"), pose("h3", POINT, "w2")],
      props=[STONE, panel("skill_clean", 0.0, -5.0, HZ, name="card", show=0.15)],
      fx=[spark(0.2, 0.0, -5.0, HZ, n=6, area=1.8)],
      shots=[sh(0, "wo", "medium", "chest", 0, el=4, fov=52, move="push", amount=0.12, **W), sh("w3", ["wo", "h0", "h1"], "wide", "chest", 0, el=8, fov=60, **W)],
      sfx=[["cl_awaken", 0.0, 0.5], ["cl_card", 0.15, 0.4], ["cl_fail", "w3", 0.45]]),
    # 1 하늘에 검은 문이 열리고, 괴물이 쏟아지는 세상
    B(ST, {"z0": [-3.0, 0.0, 350], "z1": [3.4, 1.0, 10], "h0": [0.0, 6.0, 180]}, look=DAY + "+no_gate",
      do=[fc("z0", "scream"), fc("z1", "fear"), run("z0", -7.0, 13.0, "w1"), run("z1", 7.0, 13.0, "w1+0.1"), fc("h0", "determined"), pose("h0", READY, 0.2, keep=True)],
      props=[P("black_gate", 0.0, -18.0, 3.0, name="gate")] +
            [fly("ink_mob", "m%d" % k, [(0.0, 0.0, -16.0, 4.0), ("w2", x * 0.5, -10.0, 1.5), ("w4", x, y, 0.0), ("w7", x * 1.1, y + 2.0, 0.0)])
             for k, (x, y) in enumerate(((-7.0, -5.0), (-2.4, -6.0), (2.6, -5.4), (7.0, -4.6)))],
      shots=[sh(0, "h0", "wide", "chest", 0, el=6, fov=66, move="push", amount=0.1, **W)],
      sfx=[["cl_ink_bubble", 0.0, 0.4], ["cl_boss_rise", "w2", 0.3]]),
    # 2 열여덟 살이 되면, 누구나 스킬을 하나씩 받는다 (각성석에 손을 얹는 아이)
    B(LOBBY, {"h1": [0.0, -5.0, 180]}, look="cl_hall_day",
      do=[pose("h1", TOUCH, "w1", keep=True), fc("h1", "awe")],
      props=[STONE],
      fx=[spark("w4", 0.0, -9.4, 3.4, n=8, area=1.8)],
      shots=[sh(0, ["h1", "prop:stone"], "medium", "chest", 50, el=8, fov=62, move="push", amount=0.1, **W)],
      sfx=[["cl_awaken", "w3", 0.5]]),
    # 3 불꽃, 번개, 얼음. 그리고 나는, 청소
    B(LOBBY, {"h0": [6.0, -4.0, 0], "h1": [2.0, -4.0, 0], "h2": [-2.0, -4.0, 0], "wo": [-6.0, -4.0, 0]}, look="cl_hall_day",
      do=[fc("h0", "proud"), fc("h1", "smug"), fc("h2", "smile"), pose("h0", FIST, "w0"), pose("h1", FIST, "w1"), pose("h2", FIST, "w2"),
          fc("wo", "neutral"), fc("wo", "shock", "w5"), dict(who="wo", do="look", nod=-18, at="w5")],
      props=[panel("skill_fire", 6.0, -4.0, HZ, name="c0", show=0.05), panel("skill_bolt", 2.0, -4.0, HZ, name="c1", show="w1"),
             panel("skill_ice", -2.0, -4.0, HZ, name="c2", show="w2", hide="w3"), panel("skill_clean", -6.0, -4.0, HZ, name="c3", show="w5")],
      shots=[sh(0, ["h0", "h1", "h2"], "medium", "chest", 0, el=6, fov=60, **W), sh("w3", "wo", "medium", "chest", 0, el=-2, fov=60, move="push", amount=0.06, **W)],
      sfx=[["cl_fire", 0.05, 0.4], ["cl_bolt", "w1", 0.35], ["cl_ice", "w2", 0.4], ["cl_fail", "w5", 0.5]]),
    # 4 백도진: 청소? 푸하하, 걸레질이 스킬이라고?
    B(LOBBY, {"dj": [0.0, -3.0, 0], "h0": [-3.6, -4.6, 340], "h1": [3.6, -4.6, 20]}, look="cl_hall_day",
      do=[fc("dj", "smug"), pose("dj", LAUGH, "w1"), fc("dj", "laugh", "w1"), pose("dj", ARMS_X, "w3", keep=True), fc("h0", "laugh"), fc("h1", "laugh")],
      shots=[sh(0, "dj", "medium", "chest", 15, el=-6, fov=48, move="push", amount=0.15)]),
    # 5 우리나라 1위 헌터, 백도진. S급이다
    B(LOBBY, {"dj": [0.0, -4.0, 0], "h2": [-4.0, -1.6, 220], "h3": [4.0, -1.6, 140], "h4": [-6.0, -3.6, 250], "h5": [6.0, -3.6, 110]}, look="cl_hall_day",
      do=[fc("dj", "proud"), pose("dj", ARMS_X, 0.0, keep=True)] + [fc(k, "awe") for k in ("h2", "h3", "h4", "h5")] + [pose("h4", CHEER, "w3"), pose("h5", CHEER, "w3+0.2")],
      props=[panel("rank_s", 0.0, -4.0, HZ + 0.1, name="rank", show="w3")],
      fx=[spark("w3", 0.0, -4.0, HZ + 0.1, n=6, area=2.0)],
      shots=[sh(0, "dj", "medium", "chest", 0, el=-8, fov=64, move="push", amount=0.05, **W)],
      sfx=[["cl_bolt", 0.1, 0.35], ["cl_card", "w3", 0.45]]),
    # 6 그날부터 나는 우진이 아니라, 빗자루라고 불렸다
    B(LOBBY, {"wo": [0.0, 2.0, 0], "h0": [-3.6, -0.6, 320], "h1": [3.6, -0.6, 40]}, look="cl_hall_day",
      do=[hold("wo", "mop", 0), pose("wo", STAND_MOP, 0.0, keep=True), fc("wo", "calm_sad"), fc("h0", "laugh"), pose("h0", POINT, "w3"), fc("h1", "smug"), pose("h1", LAUGH, "w4")],
      shots=[sh(0, "wo", "medium", "chest", 0, el=2, fov=52, move="push", amount=0.15, **W)],
      sfx=[["cl_mop_drop", 0.2, 0.4]]),
    # 7 내 일은 헌터들이 싸우고 간 자리를, 닦는 것이었다 (동굴 바닥 얼룩을 닦음)
    B(CAVE, {"wo": [0.0, 2.0, 0], "ha": [5.4, -1.0, 30]}, look="cl_cave",
      do=[hold("wo", "mop", 0), hold("ha", "mop", 0), fc("wo", "neutral"), fc("ha", "smile")] + mopping("wo", 0.1, 6) + mopping("ha", 0.35, 5),
      props=[P("ink_puddle", 0.0, 5.6, 0, name="p0", hide="w4"), P("ink_wipe", 0.0, 5.6, 0, name="p1", show="w4", delay="w4-0.05"),
             P("ink_puddle_small", 6.6, 2.0, 0, name="p2"), P("ink_puddle_small", -6.0, -2.0, 0, name="p3"), P("bucket", -3.0, 1.0, 0, name="bucket")],
      shots=[sh(0, ["wo", "ha"], "wide", "high", 0, el=22, fov=60, move="push", amount=0.12, **W)],
      sfx=[["cl_wipe", 0.2, 0.45], ["cl_wipe", 1.3, 0.45], ["cl_wipe_big", "w4", 0.5]]),
    # 8 봉순 할머니: 얘야. 얼룩은 힘으로 지우는 게 아니란다
    B(CAVE, {"ha": [1.8, 1.0, 40], "wo": [-2.2, 2.0, 270]}, look="cl_cave",
      do=[hold("ha", "mop", 0), pose("ha", STAND_MOP, 0.0, keep=True), fc("ha", "smile"), hold("wo", "mop", 0), pose("wo", STAND_MOP, 0.0, keep=True), fc("wo", "neutral")],
      shots=[sh(0, "ha", "close", "chest", 14, el=2, fov=46, move="push", amount=0.12, **W)]),
    # 9 어디서 시작됐는지, 그 한 점을 찾는 거지 (얼룩 한가운데를 콕)
    B(CAVE, {"ha": [2.0, -0.4, 30], "wo": [-2.6, 0.4, 300]}, look="cl_cave",
      do=[hold("ha", "mop", 0), pose("ha", MOP_TWO, "w1", keep=True), fc("ha", "smug"), fc("wo", "awe"), dict(who="wo", do="look", nod=16, at=0.1)],
      props=[P("ink_puddle", 0.6, 4.6, 0, name="p0", hide="w3"), P("ink_wipe", 0.6, 4.6, 0, name="p1", show="w3", delay="w3-0.05"),
             P("clean_shine", 0.6, 4.6, 0.02, name="shine", show="w5")],
      shots=[sh(0, ["ha", "wo"], "wide", "high", 0, el=28, fov=56, move="push", amount=0.12, **W)],
      sfx=[["cl_core", "w2", 0.4], ["cl_wipe", "w3", 0.5], ["cl_squeak", "w4", 0.4]]),
    # 10 20년 경력, 청소반 봉순 할머니였다
    B(CAVE, {"ha": [0.0, 3.0, 0]}, look="cl_cave",
      do=[hold("ha", "mop", 0), pose("ha", STAND_MOP, 0.0, keep=True), fc("ha", "proud"), fc("ha", "laugh", "w3")],
      props=[P("bucket", 2.4, 2.6, 0, name="bucket")],
      fx=[spark("w2", 0.0, 3.0, 4.8, n=5, area=1.6)],
      shots=[sh(0, "ha", "medium", "chest", -15, el=-6, fov=50, move="push", amount=0.12, **W)],
      sfx=[["cl_mop_drop", 0.1, 0.45]]),
    # 11 그런데 이상했다. 내가 닦은 자리엔, 괴물이 다시 나오지 않았다
    B(CAVE, {"wo": [0.0, 3.0, 180]}, look="cl_cave",
      do=[hold("wo", "mop", 0), pose("wo", STAND_MOP, 0.0, keep=True), fc("wo", "worried"), dict(who="wo", do="turn", yaw=0, at="w5")],
      props=[P("clean_shine", 0.0, -1.4, 0.02, name="shine", scale=1.5), P("ink_puddle_small", -7.0, -4.0, 0, name="p0"), P("ink_puddle_small", 7.0, -4.0, 0, name="p1"),
             P("ink_mob", -7.0, -4.0, 0, name="m0", show="w2"), P("ink_mob", 7.0, -4.0, 0, name="m1", show="w2+0.2")],
      shots=[sh(0, ["wo", "prop:m0", "prop:m1"], "wide", "high", 0, el=22, fov=64, move="push", amount=0.1, **W)],
      sfx=[["cl_sting", "w1", 0.35], ["cl_ink_bubble", "w2", 0.35]]),
    # 12 서아: 우진아, 네가 닦은 곳만 깨끗해. 이거 우연 아니야
    B(CAVE, {"se": [2.2, 1.6, 40], "wo": [-2.2, 2.6, 310]}, look="cl_cave",
      do=[fc("se", "awe"), pose("se", CHAT, "w1"), fc("se", "determined", "w4"), hold("wo", "mop", 0), pose("wo", STAND_MOP, 0.0, keep=True), fc("wo", "neutral")],
      props=[P("clean_shine", -0.4, 5.0, 0.02, name="shine")],
      shots=[sh(0, "se", "close", "chest", 14, el=2, fov=46, **W), sh("w4", ["se", "wo"], "medium", "chest", 0, el=6, fov=54, **W)]),
    # 13 치유사 서아만, 내 스킬을 눈여겨봤다
    B(CAVE, {"se": [2.4, 1.4, 40], "wo": [-2.2, 2.4, 315]}, look="cl_cave",
      do=[fc("se", "smile"), dict(who="se", do="nod", at="w2"), hold("wo", "mop", 0), pose("wo", STAND_MOP, 0.0, keep=True), fc("wo", "awe"), fc("wo", "smile", "w2")],
      props=[P("light_heal", 2.4, 1.4, 0.1, name="heal")],
      fx=[spark(0.3, 2.4, 1.4, 4.0, n=5, area=1.6)],
      shots=[sh(0, ["se", "wo"], "medium", "chest", 0, el=4, fov=52, move="push", amount=0.12, **W)]),
    # 14 그리고 그날 밤, 하늘이 통째로 찢어졌다
    B(ST, {"z0": [-3.0, 6.0, 180], "z1": [2.0, 7.0, 180], "z2": [5.0, 5.0, 170]}, look=NIGHT,
      do=[fc(k, "shock") for k in ("z0", "z1", "z2")] + [dict(who=k, do="look", nod=-26, at="w2") for k in ("z0", "z1", "z2")] + [pose("z0", SCARED, "w4", keep=True)],
      props=[tear("sky_tear", show="w3", delay="w3-0.05")],
      shots=[sh(0, ["z0", "z1", "z2"], "wide", "chest", 0, el=-16, fov=74, move="pull", amount=0.1, **W)],
      sfx=[["cl_sky_tear", "w3", 0.7]]),
    # 15 나타난 건 검은 보스, 먹물왕. 빌딩보다 컸다
    B(ST, {"z0": [-3.0, 9.0, 180], "z1": [3.0, 9.6, 180]}, look=NIGHT,
      do=[fc("z0", "fear"), fc("z1", "fear"), pose("z0", SCARED, "w3", keep=True), pose("z1", SCARED, "w3+0.2", keep=True)],
      props=[tear(), boss("ink_king_rise", 1.25, delay=0.0, hide=2.0), boss("ink_king", 1.25, name="boss2", show=2.0, delay=2.0)],
      shots=[sh(0, ["z0", "z1"], "wide", "chest", 0, el=-12, fov=78, move="push", amount=0.1, **W)],
      sfx=[["cl_boss_rise", 0.0, 0.65], ["cl_boss_roar", "w4", 0.6]]),
    # 16 백도진: 비켜! 저건 내가 한 방에 끝낸다!
    B(ST, {"dj": [0.0, 4.0, 180], "h0": [-3.6, 6.0, 180], "h1": [3.6, 6.0, 180]}, look=NIGHT,
      do=[fc("dj", "determined"), pose("dj", STOP, 0.1), fc("dj", "smug", "w3"), pose("dj", FIST, "w3", keep=True), fc("h0", "worried"), fc("h1", "worried")],
      shots=[sh(0, "dj", "medium", "chest", 200, el=-2, fov=50, move="push", amount=0.15, **W)],
      sfx=[["cl_whoosh", 0.0, 0.4]]),
    # 17 백도진의 번개가, 보스의 가슴에 꽂혔다
    B(ST, {"dj": [0.0, 6.0, 180]}, look=NIGHT,
      do=[fc("dj", "scream"), pose("dj", RAISE_PIN, 0.1), pose("dj", THROW, "w1", keep=True)],
      props=[tear(), boss("ink_king", 1.0), P("bolt_strike", BX, BY + 4.4, 9.0, name="bolt", show="w2", delay="w2-0.05"),
             P("hit_burst", BX, BY + 5.0, 10.0, name="hit", show="w2+0.15", delay="w2+0.1", scale=1.6)],
      shots=[sh(0, "dj", "wide", "chest", 12, el=-8, fov=72, move="push", amount=0.1, **W)],
      sfx=[["cl_bolt", "w2", 0.75]]),
    # 18 그런데 보스가, 두 배로 커졌다
    B(ST, {"dj": [0.0, 9.0, 180]}, look=NIGHT,
      do=[fc("dj", "smug"), pose("dj", STOP, "w2", keep=True), fc("dj", "shock", "w2")],
      props=[tear(), boss("ink_king_grow", 1.0, delay="w2")],
      shots=[sh(0, "dj", "wide", "chest", 0, el=-14, fov=80, move="pull", amount=0.12, **W)],
      sfx=[["cl_boss_grow", "w2", 0.7]]),
    # 19 백도진: 뭐야?! 왜 때릴수록 커지는 거야!
    B(ST, {"dj": [0.0, 6.0, 180]}, look=NIGHT,
      do=[fc("dj", "shock"), pose("dj", DODGE, 0.1), fc("dj", "scream", "w1")],
      shots=[sh(0, "dj", "close", "chest", 195, el=0, fov=46, move="push", amount=0.15, **W)]),
    # 20 헌터 100명이 공격을 퍼부었다. 보스는 그때마다 더 커졌다
    B(ST, dict(RING), look=NIGHT,
      do=[fc(k, "scream") for k in HUNT] + [pose(k, (THROW, CAST_ARMS)[n % 2], 0.1 + 0.15 * n, keep=True) for n, k in enumerate(HUNT)],
      props=[tear(), boss("ink_king", 1.7, hide="w4"), boss("ink_king", 2.0, name="boss2", show="w4")] +
            [fly(("atk_fire", "atk_ice")[n % 2], "a%d" % n, [(0.2 + 0.25 * n, RING[k][0], RING[k][1] - 1, 4.0), (0.8 + 0.25 * n, BX + (n - 2.5) * 0.9, BY + 7.0, 9.0 + n)],
                 show=0.2 + 0.25 * n, hide=0.8 + 0.25 * n) for n, k in enumerate(HUNT)] +
            [P("hit_burst", BX + (n - 2.5) * 0.9, BY + 8.2, 9.0 + n, name="b%d" % n, show=0.8 + 0.25 * n, delay=0.75 + 0.25 * n, scale=1.3) for n in range(6)],
      shots=[sh(0, ["h2", "h3"], "wide", "chest", 0, el=-6, fov=78, move="push", amount=0.1, **W)],
      sfx=[["cl_fire", 0.2, 0.5], ["cl_ice", 0.45, 0.45], ["cl_fire", 0.7, 0.5], ["cl_ice", 0.95, 0.45], ["cl_boss_grow", "w4", 0.65]]),
    # 21 검은 물이 도시를 덮고, 1위 헌터마저 쓰러졌다
    B(ST, {"dj": [0.0, 6.0, 0], "h0": [-6.0, 4.0, 340], "h1": [6.0, 4.4, 20]}, look=NIGHT,
      do=[fc("dj", "grit"), pose("dj", FLINCH, "w2"), fc("h0", "fear"), fc("h1", "fear"), dict(who="dj", do="fall_back", at="w5"), fc("dj", "pain", "w5"), run("h0", -13.0, 13.0, "w3"), run("h1", 13.0, 13.0, "w3+0.1")],
      props=[P("ink_spread", 0.0, -5.0, 0, name="sp", delay=0.0), P("ink_puddle", -10.0, -2.0, 0, name="p1"), P("ink_puddle", 10.0, -3.0, 0, name="p2")],
      shots=[sh(0, "dj", "wide", "high", 0, el=26, fov=66, move="pull", amount=0.12, **W)],
      sfx=[["cl_ink_spread", 0.0, 0.6], ["cl_boss_roar", "w3", 0.4]]),
    # 22 서아: 안 돼, 치유도 안 통해!
    B(ST, {"se": [0.0, 1.6, 0], "dj": [1.6, 5.0, 90]}, look=NIGHT,
      do=[pose("se", HAND_ON, 0.1, keep=True), fc("se", "scream"), fc("se", "teary", "w2"), lie("dj", 1.6, 5.0, yaw=90, at=-1.0, f="pain"), dict(who="se", do="look", nod=18, at=0.0)],
      props=[P("light_heal", 0.4, 5.0, 0.1, name="heal", hide="w2")],
      shots=[sh(0, ["se", "dj"], "medium", "chest", 25, el=14, fov=58, move="push", amount=0.12, **W)],
      sfx=[["cl_fail", "w2", 0.35]]),
    # 23 모두가 도망칠 때, 나는 바닥을 봤다
    B(ST, {"wo": [0.0, 2.0, 0], "z0": [-5.0, -6.0, 0], "z1": [5.0, -7.0, 0], "h2": [-8.0, -4.0, 0], "h3": [8.4, -5.0, 0]}, look=NIGHT,
      do=[hold("wo", "mop", 0), pose("wo", STAND_MOP, 0.0, keep=True), fc("wo", "neutral"), dict(who="wo", do="look", nod=24, at="w3")] +
         [run(k, x, 14.0, 0.0) for k, x in (("z0", -5.6), ("z1", 5.6), ("h2", -9.0), ("h3", 9.4))] + [fc(k, "scream") for k in ("z0", "z1", "h2", "h3")],
      props=[P("ink_footprint", 0.0, 7.6, 0, name="foot", scale=0.8)],
      shots=[sh(0, "wo", "wide", "chest", 0, el=10, fov=60, move="push", amount=0.18, **W)]),
    # 24 보스의 발자국이, 어디서 많이 보던 모양으로 번지고 있었다
    B(ST, {"wo": [0.0, -2.6, 0]}, look=NIGHT,
      do=[hold("wo", "mop", 0), pose("wo", STAND_MOP, 0.0, keep=True), fc("wo", "worried"), dict(who="wo", do="look", nod=26, at=0.0), fc("wo", "shock", "w5")],
      props=[mk("view", 0.0, 4.6, 0.0, 7, 9), P("ink_footprint", 0.0, 3.6, 0, name="foot", scale=0.8, hide="w3"), P("ink_spread", 0.0, 3.6, 0, name="sp", show="w3", delay="w3-1.0", scale=0.55)],
      shots=[sh(0, "prop:view", 1.0, "chest", 0, el=36, fov=60, move="push", amount=0.05, **W)],
      sfx=[["cl_ink_spread", "w3", 0.5], ["cl_sting", "w5", 0.35]]),
    # 25 우진: 저거, 괴물이 아니야. 얼룩이야
    B(ST, {"wo": [0.0, 3.0, 180]}, look=NIGHT,
      do=[hold("wo", "mop", 0), pose("wo", STAND_MOP, 0.0, keep=True), fc("wo", "awe"), fc("wo", "determined", "w3")],
      shots=[sh(0, "wo", "close", "chest", 192, el=0, fov=44, move="push", amount=0.2, **W)],
      sfx=[["cl_core", "w3", 0.45]]),
    # 26 얼룩은 세게 문지를수록 번진다. 때릴수록 커졌던 이유였다
    B(ST, {"h0": [-4.0, 1.0, 180], "h1": [4.0, 1.4, 180]}, look=NIGHT,
      do=[fc("h0", "scream"), fc("h1", "scream"), pose("h0", THROW, "w1", keep=True), pose("h1", CAST_ARMS, "w2", keep=True)],
      props=[boss("ink_king_grow", 0.9, delay="w3"), tear(),
             fly("atk_fire", "a0", [("w1", -4.0, 0.0, 4.0), ("w3", -0.8, BY + 5.0, 10.0)], show="w1", hide="w3"),
             P("hit_burst", -0.8, BY + 6.0, 10.0, name="hit", show="w3", delay="w3-0.05", scale=1.6)],
      shots=[sh(0, ["h0", "h1"], "wide", "chest", 0, el=-15, fov=86, **W)],
      sfx=[["cl_fire", "w1", 0.5], ["cl_boss_grow", "w3", 0.6]]),
    # 27 나는 대걸레 하나를 들고, 보스 앞으로 걸어갔다
    B(ST, {"wo": [0.0, 14.0, 180]}, look=NIGHT,
      do=[hold("wo", "mop", 0), walk("wo", 0.0, 6.0, 0.0), fc("wo", "determined")],
      props=[tear(), boss()],
      shots=[sh(0, "wo", "wide", "chest", 0, el=-14, fov=80, follow=True, **W)],
      sfx=[["cl_boss_roar", "w3", 0.4]]),
    # 28 백도진: 미쳤어? 대걸레로 뭘 하겠다고!
    B(ST, {"dj": [3.0, 8.0, 100], "se": [5.4, 9.0, 110]}, look=NIGHT,
      do=[pose("dj", KNEEL_UP, -1.0, keep=True), fc("dj", "shock"), fc("dj", "scream", "w1"), fc("se", "worried")],
      shots=[sh(0, "dj", "medium", "chest", -20, el=4, fov=50, move="push", amount=0.12)]),
    # 29 우진: 청소요. 그게 제 일이거든요
    B(ST, {"wo": [0.0, 6.0, 180]}, look=NIGHT,
      do=[hold("wo", "mop", 0), pose("wo", MOP_TWO, 0.0, keep=True), dict(who="wo", do="look", turn=40, at=0.1), fc("wo", "smile"), fc("wo", "determined", "w2")],
      shots=[sh(0, "wo", "close", "chest", 205, el=0, fov=44, move="push", amount=0.15, **W)],
      sfx=[["cl_mop_drop", 0.05, 0.45]]),
    # 30 보스의 주먹이 떨어졌다. 나는 그 주먹을, 쓱 닦았다
    B(ST, {"wo": [0.0, 7.0, 180]}, look=NIGHT,
      do=[hold("wo", "mop", 0), pose("wo", MOP_UP, "w1", keep=True), fc("wo", "grit"), pose("wo", MOP_DN, "w5", keep=True), fc("wo", "determined", "w5")],
      props=[tear(), boss("ink_king_punch", delay=0.0, hide="w5+0.2"), boss("ink_king_punch_nofist", name="b2", show="w5+0.2"), P("wipe_arc", 0.0, 4.6, 4.2, name="arc", show="w5", delay="w5-0.05", scale=1.6)],
      shots=[sh(0, "wo", "wide", "chest", 22, el=-10, fov=80, **W), sh("w4", "wo", "wide", "chest", 100, el=2, fov=62, **W)],
      sfx=[["cl_whoosh", "w0", 0.5], ["cl_boss_punch", "w2", 0.6], ["cl_wipe_big", "w5", 0.75]]),
    # 31 주먹이, 사라졌다
    B(ST, {"wo": [0.0, 7.0, 180]}, look=NIGHT,
      do=[hold("wo", "mop", 0), pose("wo", MOP_DN, 0.0, keep=True), fc("wo", "awe")],
      props=[tear(), boss("ink_king_punch_nofist")],
      fx=[spark(0.1, 0.0, 2.0, 5.0, n=10, area=3.0)],
      shots=[sh(0, "wo", "wide", "chest", 20, el=-10, fov=80, move="push", amount=0.1, **W)],
      sfx=[["cl_vanish", 0.05, 0.7]]),
    # 32 백도진: 지, 지워졌어?!
    B(ST, {"dj": [3.0, 8.0, 100], "se": [5.6, 7.0, 100]}, look=NIGHT,
      do=[fc("dj", "shock"), pose("dj", SCARED, 0.1, keep=True), fc("se", "awe")],
      shots=[sh(0, "dj", "close", "chest", -16, el=2, fov=44, move="push", amount=0.2)],
      sfx=[["cl_sting", 0.0, 0.35]]),
    # 33 팔을 닦으면 팔이, 다리를 닦으면 다리가 지워졌다
    B(ST, {"wo": [6.0, 4.0, 160]}, look=NIGHT,
      do=[hold("wo", "mop", 0), pose("wo", MOP_UP, 0.0), pose("wo", MOP_DN, "w1", keep=True), run("wo", -5.0, 2.0, "w2"), pose("wo", MOP_DN, "w4", keep=True), fc("wo", "determined")],
      props=[mk("view", 0.0, 3.0, 0.0, 8, 6), tear(), boss("ink_king_nofist", hide="w1+0.2"), boss("ink_king_noarm", name="b2", show="w1+0.2", hide="w4+0.2"), boss("ink_king_noarm_noleg", name="b3", show="w4+0.2"),
             P("wipe_arc", 9.0, -8.0, 14.0, name="a0", show="w1", delay="w1-0.05", scale=3.2), P("wipe_arc", -5.0, -7.0, 5.0, name="a1", show="w4", delay="w4-0.05", scale=3.0)],
      fx=[spark("w1+0.2", 9.0, -8.0, 14.0, n=8, area=3.0), spark("w4+0.2", -5.0, -8.0, 5.0, n=8, area=3.0)],
      shots=[sh(0, "prop:view", 1.0, "chest", 0, el=-14, fov=82, **W)],
      sfx=[["cl_wipe_big", "w1", 0.7], ["cl_vanish", "w1+0.25", 0.5], ["cl_wipe_big", "w4", 0.7], ["cl_vanish", "w4+0.25", 0.5]]),
    # 34 하지만 지운 자리에서, 검은 물이 다시 차올랐다
    B(ST, {"wo": [0.0, 8.0, 180]}, look=NIGHT,
      do=[hold("wo", "mop", 0), pose("wo", MOP_TWO, 0.0, keep=True), fc("wo", "shock"), dict(who="wo", do="look", nod=-20, at="w2")],
      props=[tear(), boss("ink_king_refill", delay="w2", hide="w2+1.5"), boss("ink_king", name="b2", show="w2+1.5", delay="w2+1.5")],
      shots=[sh(0, "wo", "wide", "chest", -14, el=-14, fov=80, move="pull", amount=0.08, **W)],
      sfx=[["cl_refill", "w2", 0.65], ["cl_boss_roar", "w4", 0.45]]),
    # 35 봉순 할머니: 우진아! 시작된 한 점을 찾아라!
    B(ST, {"ha": [-3.0, 11.0, 160]}, look=NIGHT,
      do=[hold("ha", "mop", 0), fc("ha", "scream"), pose("ha", HOLD_UP, 0.1, keep=True)],
      shots=[sh(0, "ha", "medium", "chest", 0, el=-4, fov=48, move="push", amount=0.15)],
      sfx=[["cl_mop_drop", 0.0, 0.4]]),
    # 36 그때 보였다. 보스의 가슴 한가운데, 동전만 한 점 하나
    B(ST, {"wo": [0.0, 8.0, 180]}, look=NIGHT,
      do=[hold("wo", "mop", 0), pose("wo", MOP_TWO, 0.0, keep=True), fc("wo", "awe"), dict(who="wo", do="look", nod=-22, at=0.0)],
      props=[tear(), boss("ink_king_core"), mk("chest", CORE[0], CORE[1], 11.0, 16, 18)],
      shots=[sh(0, "wo", "close", "chest", 192, el=-2, fov=46, **W), sh("w2", "prop:chest", 1.0, "chest", 0, el=-4, fov=56, move="push", amount=0.35, **W)],
      fx=[spark("w5", CORE[0], CORE[1] + 0.6, CORE[2], n=5, area=1.4)],
      sfx=[["cl_core", "w2", 0.6]]),
    # 37 서아: 내가 길을 열게! 뛰어!
    B(ST, {"se": [3.0, 9.0, 170]}, look=NIGHT,
      do=[fc("se", "determined"), pose("se", CAST_ARMS, 0.1, keep=True), fc("se", "scream", "w3")],
      props=[P("light_step", 0.6, 11.0, 1.4, name="s0", show="w1"), P("light_step", 5.6, 12.0, 4.0, name="s1", show="w2")],
      fx=[spark("w1", 3.0, 8.0, 4.0, n=6, area=1.6)],
      shots=[sh(0, "se", "medium", "chest", 0, el=2, fov=52, move="push", amount=0.12)],
      sfx=[["cl_step_light1", "w1", 0.5], ["cl_step_light2", "w2", 0.5]]),
    # 38 서아의 빛을 밟고, 나는 보스의 가슴까지 뛰어올랐다
    B(ST, {"wo": [0.0, 9.0, 180]}, look=NIGHT,
      do=[hold("wo", "mop", 0), fc("wo", "determined"), run("wo", 0.0, -3.0, 0.1), dict(who="wo", do="fly", h=5.0, dur=0.7, at=0.2), dict(who="wo", do="fly", h=10.0, dur=0.7, at="w2"),
          dict(who="wo", do="fly", h=16.0, dur=0.9, at="w4"), pose("wo", MOP_UP, "w5", keep=True)],
      props=[mk("top", 0.0, -3.0, 13.5, 9, 9), tear(), boss("ink_king_core")] +
            [P("light_step", x, y, z, name="s%d" % k, show=t) for k, (x, y, z, t) in enumerate(((0.0, 6.0, 1.6, 0.0), (0.6, 4.0, 4.4, 0.3), (-0.6, 1.6, 7.6, "w2"), (0.6, -0.8, 11.0, "w3"), (0.0, -3.0, 15.4, "w4")))],
      shots=[sh(0, "wo", "wide", "chest", 40, el=-4, fov=76, **W), sh("w3", "prop:top", 1.0, "chest", 40, el=-4, fov=66, **W)],
      sfx=[["cl_step_light1", 0.1, 0.5], ["cl_step_light2", "w1", 0.5], ["cl_step_light3", "w2", 0.5], ["cl_step_light4", "w4", 0.5], ["cl_whoosh", "w5", 0.45]]),
    # 39 우진: 스킬, 청소
    B(ST, {"wo": [0.0, -3.0, 180]}, look=NIGHT,
      do=[hold("wo", "mop", 0), dict(who="wo", do="fly", h=16.0, dur=0.3, at=-1.5), pose("wo", MOP_UP, -1.0, keep=True), fc("wo", "determined")],
      props=[boss("ink_king_core"), mk("me", 0.0, -3.0, 16.0, 4, 7), P("light_step", 0.0, -3.0, 15.4, name="s4"), panel("skill_clean", 0.0, -3.0, 16.0 + HZ, name="card", show="w1", yaw=55)],
      fx=[spark("w1", 0.0, -3.0, 21.0, n=8, area=2.4)],
      shots=[sh(0, "prop:me", 1.0, "chest", 55, el=-4, fov=56, move="push", amount=0.15, **W)],
      sfx=[["cl_card", "w1", 0.55]]),
    # 40 딱 한 번 닦았다. 보스가, 물처럼 씻겨 내려갔다
    B(ST, {"wo": [0.0, 7.0, 180]}, look=NIGHT,
      do=[hold("wo", "mop", 0), pose("wo", MOP_DN, 0.0, keep=True), fc("wo", "awe", "w4"), fc("wo", "determined")],
      props=[boss("ink_king_core", hide="w3"), boss("ink_king_wash", name="b2", show="w3", delay="w3-0.05"), P("wipe_arc", CORE[0], CORE[1] + 1.0, CORE[2], name="arc", show="w1", delay="w1-0.05", scale=3.6),
             P("water_splash", 0.0, -8.0, 0.2, name="spl", show="w5", delay="w5-0.05", scale=2.4)],
      fx=[spark("w1", CORE[0], CORE[1] + 1.0, CORE[2], n=10, area=3.0), spark("w4", 0.0, -8.0, 12.0, n=10, area=6.0)],
      shots=[sh(0, "wo", "wide", "chest", 0, el=-14, fov=80, **W)],
      sfx=[["cl_wipe_big", "w1", 0.8], ["cl_boss_wash", "w3", 0.75], ["cl_splash", "w5", 0.5]]),
    # 41 검은 하늘까지 닦이고, 그 자리에 별이 쏟아졌다
    B(ST, {"wo": [0.0, 6.0, 180], "se": [3.0, 7.0, 170], "ha": [-3.0, 7.0, 190]}, look=STARS,
      do=[hold("wo", "mop", 0), pose("wo", STAND_MOP, 0.0, keep=True)] + [dict(who=k, do="look", nod=-24, at=0.1) for k in ("wo", "se", "ha")] + [fc(k, "awe") for k in ("wo", "se", "ha")],
      props=[P("sky_tear_wipe", 0.0, -34.0, 34.0, name="tear", delay=0.0)] +
            [fly("big_star", "st%d" % k, [("w3+%.2f" % (0.18 * k), x, -28.0, 40.0), ("w3+%.2f" % (0.18 * k + 1.5), x - 7.0, -26.0, 10.0)], show="w3+%.2f" % (0.18 * k), hide="w3+%.2f" % (0.18 * k + 1.5))
             for k, x in enumerate((-10.0, 4.0, 14.0, -3.0, 9.0))],
      shots=[sh(0, ["wo", "se", "ha"], "wide", "chest", 0, el=-16, fov=74, move="pull", amount=0.1, **W)],
      sfx=[["cl_wipe_big", 0.0, 0.6], ["cl_stars", "w3", 0.6]]),
    # 42 검은 문은 괴물의 집이 아니었다. 세상에 묻은, 얼룩이었던 거다
    B(ST, {"wo": [0.0, 4.0, 160]}, look=STARS,
      do=[hold("wo", "mop", 0), fc("wo", "calm_sad"), pose("wo", MOP_UP, "w4"), pose("wo", MOP_DN, "w6", keep=True), fc("wo", "smile", "w6")],
      props=[P("black_gate", 0.0, -9.0, 0.6, name="gate", hide="w6+0.2", scale=0.7), P("wipe_arc", 0.0, -6.4, 6.0, name="arc", show="w6", delay="w6-0.05", scale=3.0),
             P("clean_shine", 0.0, -7.0, 0.02, name="shine", show="w6+0.2", scale=1.4)],
      fx=[spark("w6+0.2", 0.0, -8.0, 6.0, n=10, area=4.0)],
      shots=[sh(0, ["wo", "prop:gate"], "wide", "chest", 20, el=4, fov=62, move="push", amount=0.12, **W)],
      sfx=[["cl_core", "w4", 0.35], ["cl_wipe_big", "w6", 0.7]]),
    # 43 다음 날, 내 등급이 다시 나왔다. 측정 불가
    B(LOBBY, {"wo": [0.0, -5.0, 0], "h0": [-4.0, -2.4, 220], "h1": [4.0, -2.4, 140], "h2": [-6.4, -4.4, 250], "h3": [6.4, -4.4, 110]}, look="cl_hall_day",
      do=[fc("wo", "neutral"), fc("wo", "awe", "w6"), hold("wo", "mop", 0), pose("wo", STAND_MOP, 0.0, keep=True)] + [fc(k, "neutral") for k in ("h0", "h1", "h2", "h3")] +
         [fc(k, "shock", "w6") for k in ("h0", "h1", "h2", "h3")] + [pose("h0", SCARED, "w6"), pose("h3", CHEER, "w7")],
      props=[STONE, panel("rank_x", 0.0, -5.0, HZ + 0.6, name="rank", show="w6")],
      fx=[spark("w6", 0.0, -5.0, HZ + 0.6, n=10, area=3.0)],
      shots=[sh(0, "wo", "wide", "chest", 0, el=2, fov=60, move="push", amount=0.15, **W)],
      sfx=[["cl_awaken", 0.2, 0.5], ["cl_card", "w6", 0.55], ["cl_sting", "w6+0.1", 0.35]]),
    # 44 백도진: 저기... 우진이 형. 청소 좀, 가르쳐 줘
    B(LOBBY, {"dj": [-1.8, 0.0, 290], "wo": [1.8, 0.0, 70]}, look="cl_hall_day",
      do=[fc("dj", "worried"), pose("dj", BOW, "w1", keep=True), fc("dj", "teary", "w3"), hold("wo", "mop", 0), pose("wo", STAND_MOP, 0.0, keep=True), fc("wo", "neutral")],
      shots=[sh(0, ["dj", "wo"], "medium", "chest", 0, el=4, fov=54, move="push", amount=0.12, **W)]),
    # 45 우진: 좋아요. 일단, 화장실부터요
    B(LOBBY, {"wo": [1.8, 0.0, 60], "dj": [-1.8, 0.0, 290]}, look="cl_hall_day",
      do=[hold("wo", "mop", 0), pose("wo", STAND_MOP, 0.0, keep=True), fc("wo", "smile"), fc("wo", "smug", "w2"), fc("dj", "shock", "w2")],
      shots=[sh(0, "wo", "close", "chest", 32, el=2, fov=46, move="push", amount=0.12, **W)],
      sfx=[["cl_squeak", "w2", 0.4]]),
    # 46 1위 헌터는 그날, 변기를 12개 닦았다
    B(WC, {"dw": [-2.0, -3.6, 150], "wo": [5.0, -1.0, 130], "ha": [8.0, -2.4, 110]}, look="cl_toilet",
      do=[hold("dw", "toilet_brush", 0), fc("dw", "teary"), dict(who="dw", do="look", turn=70, at=0.1), pose("dw", MOP_L, 0.1, keep=True), pose("dw", MOP_R, 0.7, keep=True), pose("dw", MOP_L, 1.3, keep=True), pose("dw", MOP_R, 1.9, keep=True),
          fc("wo", "smile"), pose("wo", THUMB, "w3"), fc("ha", "laugh"), pose("ha", LAUGH, "w2")],
      props=[P("clean_shine", -2.0, -6.2, 0.02, name="shine", show="w4", scale=0.6)],
      fx=[spark("w4", -2.0, -7.0, 2.6, n=6, area=1.6)],
      shots=[sh(0, ["dw", "wo"], "medium", "chest", 0, el=10, fov=58, **W), sh("w3", "dw", "medium", "chest", 75, el=6, fov=58, move="push", amount=0.1, **W)],
      sfx=[["cl_squeak", 0.2, 0.45], ["cl_squeak", 0.9, 0.45], ["cl_flush", "w3", 0.5]]),
    # 47 하찮은 스킬은 없다. 아직 닦을 곳을, 못 찾았을 뿐이다 (아침 네거리, 대걸레를 멘 우진)
    B(ST, {"wo": [0.0, 5.0, 0], "se": [3.2, 3.6, 20], "ha": [-3.2, 3.6, 340], "dw": [6.0, 2.6, 30]}, look=DAWN,
      do=[hold("wo", "mop", 0), pose("wo", STAND_MOP, 0.0, keep=True), fc("wo", "smile"), fc("se", "smile"), fc("ha", "laugh"), fc("dw", "smile"), pose("se", WAVE_SMALL, "w4")],
      props=[P("clean_shine", 0.0, 7.4, 0.02, name="shine", show="w3", scale=0.7)],
      fx=[spark("w5", 0.0, 5.0, 6.0, n=8, area=3.0)],
      shots=[sh(0, "wo", "close", "chest", 0, el=2, fov=44, **W), sh("w3", ["wo", "se", "ha"], "medium", "chest", 0, el=-4, fov=62, move="pull", amount=0.1, **W)],
      sfx=[["cl_core", "w5", 0.35]]),
]
assert len(BEATS) == 48, len(BEATS)

# ------------------------------------------------------------------ 음악·목소리
MUSIC_DIR = "/mnt/project-files/22편_청소_스킬_헌터/music/"
MUSIC = [(0, "1_비웃음.wav", 0.0, 0.0), (7, "2_청소반.wav", 0.0, 0.0), (14, "3_먹물왕.wav", 0.0, 0.0), (25, "4_얼룩.wav", 0.0, 0.0),
         (33, "5_청소시작.wav", 0.0, 0.0), (41, "6_별.wav", 0.0, 0.0), (44, "7_엔딩.wav", 0.0, 0.0)]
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



# ------------------------------------------------------------------ 표정: 일반 이름 -> 22편 표정 (cl_<인물>_<표정>)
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
WHO = {"wo": "woojin", "dj": "dojin", "dw": "dojin", "se": "seoa", "ha": "halmi"}


def _have(n):
    return os.path.exists(os.path.join(FACE_DIR, n + ".png")) or any(f.startswith(n + ".") for f in os.listdir(FACE_DIR))


def sp_face(who, f):
    if not f or f.startswith("cl_"):
        return f
    base = WHO.get(who, "extra")
    e = GEN.get(f, f)
    for c in [e] + FALLBACK.get(e, []) + ["neutral"]:
        if _have("cl_%s_%s" % (base, c)):
            return "cl_%s_%s" % (base, c)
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
    name = sys.argv[3] if len(sys.argv) > 3 else "clean_skill"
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
