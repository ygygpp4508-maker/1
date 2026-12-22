# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (25편): "하루 먼저 오는 신문".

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


def jog(who, x, y, at="w0"):
    """짧은 보폭 달리기 (초당 약 12칸): 장면 끝까지 멈추지 않게 멀리 잡음."""
    return dict(who=who, do="jog", to=[x, y], at=at)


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
MOP_DN = {"rarm.swing": 84, "rarm.raise": -20, "larm.swing": 66, "larm.raise": -20, "torso.twist": 26, "torso.pitch": 14, "lleg.swing": 26, "rleg.swing": -22}
CARRY_MOP = {"rarm.swing": 150, "rarm.raise": 16, "larm.swing": 4}      # 걸레를 앞 위로 세워 들고 걷기
STAND_MOP = {"rarm.swing": 60, "rarm.raise": 6, "larm.swing": 4, "head.nod": -4}
CAST_ARMS = {"arms.swing": (105, 105), "arms.raise": (14, 14), "head.nod": -10, "torso.pitch": -2, "lleg.swing": 14, "rleg.swing": -12}

HANDS_UP = {"arms.swing": (165, 165), "arms.raise": (-24, -24), "head.nod": 12}      # 손으로 머리 가리기
LEAN = {"torso.pitch": 16, "head.nod": 16, "arms.swing": (30, 30), "arms.raise": (-8, -8)}
BEDSIT = {"arms.swing": (52, 52), "arms.raise": (-20, -20), "head.nod": 8}
TUCK = {"arms.swing": (14, 14), "arms.raise": (-8, -8), "head.nod": 4}
PHOTO = {"rarm.swing": 70, "larm.swing": -50, "arms.raise": (6, 6), "torso.pitch": 12, "lleg.swing": 44, "rleg.swing": -36, "head.nod": -8}      # 신문 사진: 달리는 순간

CAST_MAP = {"eu": "nw_eun", "ep": "nw_eun_pj", "ed": "nw_eun_dust", "so": "nw_soi", "ma": "nw_mayor", "ki": "nw_kid",
            "f0": "nw_folk0", "f1": "nw_folk1", "f2": "nw_folk2", "f3": "nw_folk3", "f4": "nw_folk4", "f5": "nw_folk5"}
PLAZA, ALLEY, ROOF, ROOM, LUNCH, CLUB, TOP, PRESSR = "nw_plaza", "nw_alley", "nw_roof", "nw_room", "nw_lunch", "nw_club", "nw_top", "nw_press"
DAY, GOLD, DUSK, MORN = "nw_plaza_day", "nw_plaza_gold", "nw_plaza_dusk", "nw_plaza_morning"
DAWN, RAIN, NOON = "nw_alley_dawn", "nw_alley_rain", "nw_alley_day"
DARK, LIGHT = "nw_press_dark", "nw_press_dawn"
W = dict(world_az=True, drift=0.12)      # 카메라가 계속 다가가는 속도 (%/프레임)
READ2 = {"arms.swing": (78, 78), "arms.raise": (-20, -20), "head.nod": 16, "torso.pitch": 4}      # 신문을 두 손으로 봄
READ_UP = {"arms.swing": (92, 92), "arms.raise": (-18, -18), "head.nod": 2}
UMB = {"rarm.swing": 95, "rarm.raise": -34, "larm.swing": 6}
TRAY = {"arms.swing": (78, 78), "arms.raise": (-14, -14), "head.nod": -4}
CAM = {"arms.swing": (62, 62), "arms.raise": (-34, -34), "head.nod": 8}      # 목에 건 카메라를 두 손으로 잡음
HUG = {"arms.swing": (70, 70), "arms.raise": (-22, -22), "torso.pitch": 14, "head.nod": 14}
TEAR0 = {"arms.swing": (84, 84), "arms.raise": (-26, -26), "head.nod": 12}
TEAR1 = {"arms.swing": (78, 78), "arms.raise": (26, 26), "head.nod": 8}
LAUGHBIG = {"arms.swing": (-10, -10), "arms.raise": (32, 32), "torso.pitch": -12, "head.nod": -16}


def sitf(who, f=None, at=-1.0):
    d = dict(who=who, do="sit", on="floor", at=at)
    if f:
        d["face"] = f
    return d


def look(who, turn=0, nod=0, at=0.0):
    return dict(who=who, do="look", turn=turn, nod=nod, at=at)


def turn(who, yaw, at):
    return dict(who=who, do="turn", yaw=yaw, at=at)


def loopsfx(name, dur, g, step=3.5):
    return [[name, k * step, g] for k in range(int(dur / step) + 1)]


def tower(kind):
    return P("nw_tower_" + kind, 0.0, -20.0, 0, name="tower")


def page(prop, **kw):
    """신문 클로즈업: 세워 둔 큰 신문 (폭 9)."""
    return P(prop, 0.0, 0.0, kw.pop("z", 0.2), name="page", **kw)


CLOSE = dict(world_az=True, drift=0.05)
PF = mk("pf", 0.75, 2.0, 0.0, 3.8, 5.6)      # 신문 든 인물 전체 틀 (신문이 왼쪽으로 튀어나옴)
PFP = mk("pf", 0.75, 6.0, 0.0, 3.8, 5.6)
ROOM_CV = mk("cv", 0.0, 4.8, -1.1, 8.3, 6.9)


def rpage(prop, **kw):
    """방 안 신문 클로즈업: 침대 앞, 천장에 안 닿게 조금 작게."""
    return P(prop, 0.0, 4.5, 0.1, name="page", scale=0.86, **kw)


PV_TOP = mk("cv", 0.0, 0.3, -1.4, 9.6, 8.0)      # 위쪽 절반 신문

BEATS = [
    # 1 내일 신문 일 면에, 내 얼굴이 실렸다
    B(ALLEY, {"eu": [0.0, 2.0, 0]}, look=DAWN,
      do=[hold("eu", "nw_hand_top", 0), pose("eu", READ2, 0.0, keep=True), fc("eu", "worried"), fc("eu", "shock", "w4"), look("eu", 0, -10, "w4")],
      props=[PF],
      shots=[sh(0, "prop:pf", 0.5, "chest", -10, el=2, fov=52, move="push", amount=0.14, **W)],
      sfx=[["nw_paper", 0.0, 0.5], ["nw_sting", "w4", 0.45], ["nw_bird", 0.6, 0.25]]),
    # 2 제목은, 도시를 구하고 사라진 소년
    B(ALLEY, {}, look=DAWN, props=[page("nw_page_top"), PV_TOP],
      shots=[sh(0, "prop:cv", 0.5, "chest", 0, el=3, fov=48, move="push", amount=0.03, **CLOSE)],
      sfx=[["nw_whoosh", 0.0, 0.35], ["nw_truth", "w3", 0.4]]),
    # 3a 나는 신문 배달부 은찬
    B(ALLEY, {"eu": [1.2, -9.0, 0]}, look=DAWN, text="나는 신문 배달부 은찬.",
      do=[dict(walk("eu", 1.2, 9.0, 0.0), rarm=14), hold("eu", "nw_hand_bundle", 0), fc("eu", "smile"), look("eu", -10, -4, "w2")],
      shots=[sh(0, "eu", "wide", "chest", -8, el=4, fov=52, follow=True, **W)],
      sfx=[["nw_step", 0.0, 0.4], ["nw_bird", 0.0, 0.35]]),
    # 3b 일주일 전부터, 내일 신문이 하루 먼저 온다
    B(ALLEY, {"eu": [1.8, 0.0, 30]}, look=DAWN, text="일주일 전부터, 내일 신문이 하루 먼저 온다.",
      do=[fc("eu", "neutral"), look("eu", 20, 16, "w2"), fc("eu", "shock", "w3"), pose("eu", LEAN, "w3", keep=True)],
      props=[fly("nw_land_old", "np", [("w1", -5.0, 9.0, 7.0), ("w2", -1.6, 3.4, 0.0), ("w9", -1.6, 3.4, 0.0)], show="w1")],
      shots=[sh(0, "eu", "wide", "chest", -4, el=15, fov=54, move="push", amount=0.06, **W)],
      sfx=[["nw_throw", "w1", 0.45], ["nw_thud", "w2", 0.6], ["nw_warm", "w4", 0.3]]),
    # 4 신문은, 한 번도 틀린 적이 없다
    B(ALLEY, {"eu": [0.0, 2.0, 15]}, look=DAWN,
      do=[hold("eu", "nw_hand_old", 0), pose("eu", READ2, 0.0, keep=True), fc("eu", "neutral"), fc("eu", "proud", "w3"), look("eu", -10, -6, "w3")],
      props=[PF],
      shots=[sh(0, "prop:pf", 0.5, "chest", 8, el=0, fov=52, move="push", amount=0.1, **W)],
      sfx=[["nw_paper", 0.0, 0.45]]),
    # 5 소나기가 온다던 날엔, 나만 우산을 썼다
    B(ALLEY, {"eu": [1.9, 2.6, 0], "f0": [-3.6, -9.0, 0], "f1": [6.6, -11.0, 0]}, look=RAIN,
      do=[hold("eu", "nw_umbrella", 0), pose("eu", UMB, 0.0, keep=True), fc("eu", "smug"), run("f0", -3.6, 30.0, 0.0), run("f1", 6.6, 30.0, 0.4), fc("f0", "scream"), fc("f1", "teary"),
          pose("f0", HANDS_UP, 0.0, keep=True), look("eu", -20, 0, "w3")],
      props=[P("nw_rainfall", 0.0, 0.0, 0, name="rain")],
      shots=[sh(0, "eu", 0.4, "chest", 0, el=4, fov=54, move="push", amount=0.05, **W)],
      sfx=[["nw_umbrella", 0.1, 0.5]] + loopsfx("nw_rain", 3.2, 0.5) + [["nw_run", 0.3, 0.35]]),
    # 6a 급식에 돈가스가 나온 날엔,
    B(LUNCH, {"eu": [0.0, 0.5, 0], "f2": [2.8, -3.2, 0], "f3": [-2.8, -3.6, 0]}, look="nw_lunch_day", text="급식에 돈가스가 나온 날엔,",
      do=[jog("eu", 0.0, 27.0, 0.0), jog("f2", 2.8, 23.0, 0.0), jog("f3", -2.8, 22.6, 0.0), fc("eu", "laugh"), fc("f2", "scream"), fc("f3", "grit")],
      shots=[sh(0, "eu", "wide", "chest", 0, el=4, fov=56, follow=True, **W)],
      sfx=[["nw_lunchbell", 0.0, 0.45], ["nw_run", 0.1, 0.5]]),
    # 6b 내가 일등으로 달렸다
    B(LUNCH, {"eu": [0.0, 3.0, 0], "f2": [3.4, -2.0, 21], "f3": [-3.4, -2.0, 340]}, look="nw_lunch_day", text="내가 일등으로 달렸다.",
      do=[hold("eu", "nw_tray", 0), pose("eu", TRAY, 0.0, keep=True), fc("eu", "proud"), fc("f2", "teary"), fc("f3", "shock")],
      shots=[sh(0, "eu", 0.42, "chest", 4, el=6, fov=54, move="push", amount=0.1, **W)],
      sfx=[["nw_warm", 0.1, 0.5]]),
    # 7 소이: 너 요즘, 왜 이렇게 운이 좋아?
    B(CLUB, {"so": [0.0, 3.0, 0]}, look="nw_club_day",
      do=[fc("so", "cold"), pose("so", CHAT, 0.0, keep=True), look("so", 12, 0, "w2")],
      shots=[sh(0, "so", "medium", "chest", -10, el=0, fov=52, move="push", amount=0.12, **W)],
      sfx=[["nw_whoosh", 0.0, 0.3]]),
    # 8 학교 신문 기자, 소이. 눈치가 너무 빠르다
    B(CLUB, {"so": [-2.3, 3.0, 320], "eu": [2.6, 2.6, 30]}, look="nw_club_day",
      do=[pose("so", CAM, 0.0, keep=True), fc("so", "smug"), fc("eu", "worried"), pose("eu", FLINCH, "w4", keep=True), fc("eu", "shock", "w4"), look("eu", 30, 0, "w4")],
      shots=[sh(0, ["so", "eu"], "wide", "chest", 0, el=4, fov=52, move="push", amount=0.06, **W)],
      sfx=[["nw_shutter", "w3", 0.6], ["nw_pop", "w4", 0.35]]),
    # 9 그런데 오늘은, 내가 사라진다고 했다
    B(ALLEY, {"eu": [0.0, 0.0, 0]}, look=DAWN,
      do=[hold("eu", "nw_hand_top", 0), pose("eu", READ2, 0.0, keep=True), fc("eu", "worried"), fc("eu", "fear", "w3")],
      shots=[sh(0, "eu", "wide", "chest", 6, el=14, fov=52, move="push", amount=0.16, **W)],
      sfx=[["nw_silence", 0.0, 0.5], ["nw_sting", "w3", 0.35]]),
    # 10 하필 신문은, 아래쪽 절반이 찢겨 있었다
    B(ALLEY, {}, look=DAWN, props=[page("nw_page_top"), mk("cv2", 0.0, 0.3, -1.5, 8.4, 6.4)],
      shots=[sh(0, "prop:cv2", 0.39, "chest", 0, el=2, fov=48, move="push", amount=0.03, **CLOSE)],
      sfx=[["nw_tear", "w3", 0.4]]),
    # 11a 은찬: 저녁 여섯 시. 축제 광장의
    B(ALLEY, {"eu": [0.0, 2.0, 350]}, look=DAWN, text="저녁 여섯 시. 축제 광장의",
      do=[hold("eu", "nw_hand_top", 0), pose("eu", READ2, 0.0, keep=True), fc("eu", "fear")],
      props=[PF],
      shots=[sh(0, "prop:pf", 0.5, "chest", 10, el=2, fov=52, move="push", amount=0.08, **W)],
      sfx=[["nw_tick", 0.0, 0.4]]),
    # 11b 시계탑이, 무너진다고?
    B(PLAZA, {"f0": [5.0, -4.0, 30], "f3": [-5.0, -3.0, 330]}, look="nw_plaza_day+no_cross", text="시계탑이, 무너진다고?",
      props=[tower("day"), mk("tv", 0.0, -20.0, 0.0, 12.0, 34.0)],
      do=[fc("f0", "smile"), fc("f3", "laugh")],
      shots=[sh(0, "prop:tv", 0.82, "chest", 6, el=-6, fov=58, move="push", amount=0.05, **W)],
      sfx=[["nw_bell", 0.0, 0.5]]),
    # 12 온 도시가 모이는, 바로 그 시간이었다
    B(PLAZA, {"f0": [6.4, 0.0, 31], "f1": [2.2, 1.0, 30], "f2": [-2.2, 1.0, 330], "f3": [-6.4, 0.0, 330], "f4": [4.4, -4.6, 0], "f5": [-4.4, -4.6, 0]}, look="nw_plaza_gold+no_flags",
      do=[fc(k, "laugh") for k in ("f0", "f2", "f4")] + [fc(k, "smile") for k in ("f1", "f3", "f5")] + [pose("f4", CHEER, 0.3, keep=True), pose("f5", CHEER, 0.5, keep=True)],
      props=[tower("558")],
      shots=[sh(0, ["f0", "f1", "f2", "f3"], "wide", "chest", 0, el=6, fov=56, move="pull", amount=0.08, **W)],
      sfx=[["nw_crowd", 0.0, 0.5]]),
    # 13a 솔직히 무서웠다
    B(ROOM, {"ep": [0.0, 0.0, 0]}, look="nw_room_day", text="솔직히 무서웠다.",
      do=[dict(who="ep", do="sit", on="bed", at=-2.0), pose("ep", BEDSIT, 0.0, keep=True), fc("ep", "fear")],
      shots=[sh(0, "ep", "medium", "chest", -8, el=4, fov=52, move="push", amount=0.1, **W)]),
    # 13b 나는, 이불 속에 숨었다
    B(ROOM, {"ep": [0.0, 0.0, 0]}, look="nw_room_day", text="나는, 이불 속에 숨었다.",
      do=[dict(who="ep", do="sit", on="bed", at=-2.0), pose("ep", TUCK, 0.0, keep=True), fc("ep", "fear"), look("ep", 14, 0, "w2")],
      props=[P("nw_blanket_sit", 0.0, 0.0, 1.4, name="blk")],
      shots=[sh(0, "prop:blk", 0.36, "chest", 0, el=6, fov=52, move="push", amount=0.1, **W)],
      sfx=[["nw_blanket", 0.0, 0.55]]),
    # 14 그러자 신문 글자가, 스르륵 바뀌었다
    B(ROOM, {}, look="nw_room_day", props=[rpage("nw_page_change", delay="w3-0.1"), ROOM_CV],
      shots=[sh(0, "prop:cv", 0.5, "chest", 0, el=3, fov=48, move="push", amount=0.02, **CLOSE)],
      sfx=[["nw_morph", "w3-0.1", 0.65]]),
    # 15 아무도 구하지 못했다
    B(ROOM, {}, look="nw_room_day", props=[rpage("nw_page_bad"), ROOM_CV],
      shots=[sh(0, "prop:cv", 0.53, "chest", 0, el=2, fov=48, move="push", amount=0.08, **CLOSE)],
      sfx=[["nw_sting", 0.1, 0.5]]),
    # 16a 나는 이불을 걷어찼다
    B(ROOM, {"ep": [0.0, 0.0, 0]}, look="nw_room_day", text="나는 이불을 걷어찼다.",
      do=[dict(who="ep", do="sit", on="bed", at=-2.0), pose("ep", TUCK, 0.0, keep=True), fc("ep", "grit"), fc("ep", "determined", "w1")],
      props=[P("nw_blanket_sit", 0.0, 0.0, 1.4, name="b0", hide="w1"), P("nw_blanket_sit_off", 0.0, 0.0, 1.4, name="b1", show="w1", hide="w1+0.65", delay="w1")],
      shots=[sh(0, "ep", "wide", "chest", 6, el=4, fov=52, move="push", amount=0.1, **W)],
      sfx=[["nw_blanket", "w1-0.1", 0.7]]),
    # 16b 사라지는 것보다, 그게 더 무서웠다
    B(ALLEY, {"eu": [0.0, -12.0, 0]}, look=NOON, text="사라지는 것보다, 그게 더 무서웠다.",
      do=[jog("eu", 0.0, 24.0, 0.0), fc("eu", "determined")],
      shots=[sh(0, "eu", "wide", "chest", -6, el=2, fov=54, follow=True, **W)],
      sfx=[["nw_run", 0.0, 0.5]]),
    # 17 은찬: 다들 피하세요! 시계탑이 무너져요!
    B(PLAZA, {"eu": [0.0, 2.0, 0], "f0": [5.2, -3.0, 31], "f3": [-5.2, -3.0, 330]}, look=DAY,
      do=[fc("eu", "scream"), pose("eu", FAN, 0.0, keep=True), pose("eu", CHEER, "w2", keep=True), fc("f0", "neutral"), fc("f3", "cold")],
      props=[tower("day")],
      shots=[sh(0, "eu", 0.4, "chest", -4, el=-4, fov=58, move="push", amount=0.08, **W)],
      sfx=[["nw_crowd", 0.0, 0.35], ["nw_whoosh", "w2", 0.35]]),
    # 18 시장: 하하하. 저 시계탑은, 백 년 동안 끄떡없었단다!
    B(PLAZA, {"ma": [0.0, 2.0, 0]}, look=DAY,
      do=[fc("ma", "laugh"), pose("ma", LAUGHBIG, 0.0, keep=True), pose("ma", THUMB, "w1", keep=True), fc("ma", "proud", "w3"), pose("ma", ARMS_X, "w3", keep=True)],
      props=[tower("day")],
      shots=[sh(0, "ma", "medium", "chest", 8, el=-6, fov=56, move="push", amount=0.06, **W)],
      sfx=[["nw_crowd", 0.2, 0.3]]),
    # 19 아무도 안 믿었다. 소이만 빼고
    B(PLAZA, {"eu": [1.9, 3.0, 0], "so": [-2.4, -1.0, 0], "f1": [5.6, -3.6, 160], "f4": [-6.2, -4.0, 200]}, look=DAY,
      do=[fc("eu", "teary"), pose("eu", SAD, 0.0, keep=True), walk("so", -2.4, 3.0, "w2"), fc("so", "neutral"), fc("so", "determined", "w3"), look("eu", 30, 0, "w4"), fc("eu", "awe", "w4")],
      props=[tower("day")],
      shots=[sh(0, ["eu", "so"], "wide", "chest", 0, el=4, fov=52, move="push", amount=0.05, **W)],
      sfx=[["nw_silence", 0.0, 0.35], ["nw_step", "w2", 0.35], ["nw_warm", "w3", 0.35]]),
    # 20 소이: 증거를 찾자. 기자는, 증거로 말하는 거야
    B(CLUB, {"so": [0.0, 3.0, 5]}, look="nw_club_day",
      do=[fc("so", "determined"), pose("so", FIST, 0.1, keep=True), pose("so", POINT, "w3", keep=True), fc("so", "smug", "w3")],
      shots=[sh(0, "so", "medium", "chest", 8, el=-2, fov=54, move="push", amount=0.08, **W)],
      sfx=[["nw_whoosh", 0.0, 0.35]]),
    # 21 신문 구석에, 아주 작은 기사가 있었다
    B(CLUB, {}, look="nw_club_day", props=[page("nw_page_corner"), PV_TOP],
      shots=[sh(0, "prop:cv", 0.5, "chest", 0, el=3, fov=48, move="push", amount=0.05, **CLOSE)],
      sfx=[["nw_paper", 0.0, 0.45], ["nw_truth", "w2", 0.4]]),
    # 22 은찬: 다섯 시 정각. 시장님 머리에, 비둘기가 똥을 싼다?
    B(CLUB, {"eu": [2.2, 3.0, 21], "so": [-2.3, 3.0, 340]}, look="nw_club_day",
      do=[hold("eu", "nw_hand_top", 0), pose("eu", READ2, 0.0, keep=True), fc("eu", "neutral"), fc("eu", "awe", "w5"), look("eu", 20, -4, "w5"), fc("so", "neutral"), look("so", -20, 6, 0.0), fc("so", "laugh", "w5")],
      props=[mk("pf", 3.1, 3.0, 0.0, 3.8, 5.6)],
      shots=[sh(0, "prop:pf", 0.5, "chest", 4, el=2, fov=52, **W), sh("w3", ["eu", "so"], "wide", "chest", 0, el=4, fov=50, move="push", amount=0.05, **W)],
      sfx=[["nw_coo", "w5", 0.5]]),
    # 23 우리는 그 기사를, 수백 장 찍어 냈다
    B(CLUB, {"eu": [4.0, 0.4, 20], "so": [-4.0, 0.4, 340]}, look="nw_club_day",
      do=[fc("eu", "laugh"), fc("so", "laugh"), pose("eu", FIST, 0.2, keep=True), pose("so", CHEER, 0.3, keep=True)],
      props=[P("nw_copystream", 0.0, -1.55, 0, name="cs"), P("nw_stack", 1.9, 3.0, 0, name="s1", show="w3"), P("nw_stack", -1.9, 3.0, 0, name="s2", show="w4")],
      shots=[sh(0, ["eu", "so"], "wide", "chest", 0, el=8, fov=52, move="push", amount=0.06, **W)],
      sfx=[["nw_copy", 0.0, 0.6], ["nw_copy", 2.0, 0.5], ["nw_pop", "w3", 0.35], ["nw_pop", "w4", 0.35]]),
    # 24a 그리고 나는, 내가 제일 잘하는 걸 했다
    B(ALLEY, {"eu": [0.0, 2.0, 0]}, look=NOON, text="그리고 나는, 내가 제일 잘하는 걸 했다.",
      do=[hold("eu", "nw_hand_flyer", 0), pose("eu", FIST, 0.0, keep=True), fc("eu", "determined"), fc("eu", "smug", "w4")],
      shots=[sh(0, "eu", 0.4, "chest", -14, el=-6, fov=56, move="push", amount=0.04, **W)],
      sfx=[["nw_whoosh", 0.0, 0.35]]),
    # 24b 배달
    B(ALLEY, {"eu": [2.0, 0.0, 20]}, look=NOON, text="배달.",
      do=[pose("eu", FIST, 0.0, keep=True), pose("eu", THROW, 0.15, keep=True), fc("eu", "scream")],
      props=[fly("nw_flyer", "f1", [(0.15, 0.2, 2.4, 3.4), (0.8, -4.0, 9.0, 2.6)], show=0.15), fly("nw_flyer", "f2", [(0.3, 3.6, 2.4, 4.4), (0.95, 7.0, 9.0, 6.4)], show=0.3)],
      shots=[sh(0, "eu", "wide", "chest", 0, el=0, fov=58, **W)],
      sfx=[["nw_throw", 0.1, 0.6], ["nw_throw", 0.35, 0.5]]),
    # 25a 지붕 위로,
    B(ROOF, {"eu": [0.0, -8.0, 0]}, look="nw_roof_day", text="지붕 위로,",
      do=[jog("eu", 0.0, 14.0, 0.0), fc("eu", "laugh")],
      props=[P("nw_flyers", 0.0, -2.0, 0, name="fl")],
      shots=[sh(0, "eu", "wide", "chest", 8, el=8, fov=56, follow=True, **W)],
      sfx=[["nw_run", 0.0, 0.5], ["nw_throw", 0.2, 0.4]]),
    # 25b 창문 안으로,
    B(ROOM, {"f1": [2.6, 2.4, 20]}, look="nw_room_day", text="창문 안으로,",
      do=[fc("f1", "neutral"), fc("f1", "shock", 0.4), pose("f1", FLINCH, 0.45, keep=True)],
      props=[fly("nw_flyer", "f1p", [(0.0, -4.0, -3.0, 6.4), (0.45, 1.2, 3.6, 4.2), (0.9, 0.6, 4.4, 1.6)])],
      shots=[sh(0, "f1", 0.38, "chest", 0, el=4, fov=52, **W)],
      sfx=[["nw_glass", 0.0, 0.5], ["nw_throw", 0.1, 0.5]]),
    # 25c 시장님 손에도 한 장
    B(PLAZA, {"eu": [2.4, 2.4, 25], "ma": [-2.6, 2.0, 330]}, look=GOLD, text="시장님 손에도 한 장.",
      do=[hold("eu", "nw_hand_flyer", 0, "w2"), pose("eu", OFFER, 0.0, keep=True), hold("ma", "nw_hand_flyer", "w2"), pose("ma", READ_PAPER, "w2", keep=True), fc("eu", "smile"), fc("ma", "neutral"), fc("ma", "shock", "w2")],
      props=[tower("day")],
      shots=[sh(0, ["eu", "ma"], "wide", "chest", 0, el=4, fov=52, move="push", amount=0.06, **W)],
      sfx=[["nw_paper", "w2", 0.5]]),
    # 26 시장: 비둘기? 이런 엉터리 신문을 봤나!
    B(PLAZA, {"ma": [0.0, 2.0, 0]}, look=GOLD,
      do=[hold("ma", "nw_hand_flyer", 0), pose("ma", READ_PAPER, 0.0, keep=True), fc("ma", "cold"), fc("ma", "scream", "w1"), pose("ma", SHOUT, "w1", keep=True)],
      props=[tower("5"), P("nw_pigeon_fly", 6.0, -4.0, 9.0, name="pg", path=[["w1", 7.0, -5.0, 90, 10.0], ["w5", 1.2, 0.6, 90, 9.0]], show="w1")],
      shots=[sh(0, "ma", 0.4, "chest", -6, el=-2, fov=56, move="push", amount=0.05, **W)],
      sfx=[["nw_flap", "w2", 0.5], ["nw_coo", "w4", 0.4]]),
    # 27a 다섯 시 정각
    B(PLAZA, {}, look=GOLD, text="다섯 시 정각.", props=[P("nw_clock_5", 0.0, 0.0, 0.5, name="ck", delay=0.2)],
      shots=[sh(0, "prop:ck", 0.6, "chest", 0, el=2, fov=50, move="push", amount=0.05, **CLOSE)],
      sfx=[["nw_bell", 0.5, 0.65]]),
    # 27b 철퍽
    B(PLAZA, {"ma": [0.0, 2.0, 0]}, look=GOLD, text="철퍽.",
      do=[fc("ma", "smug"), fc("ma", "shock", 0.35), pose("ma", ARMS_X, 0.0, keep=True), pose("ma", {"arms.swing": (20, 20), "arms.raise": (24, 24)}, 0.4, keep=True)],
      props=[tower("5"), P("nw_poop", 0.0, 2.0, 5.42, name="po", hide=0.42), P("nw_poop_head", 0.0, 2.0, 5.42, name="ph", show=0.375, delay=0.375), P("nw_pigeon_fly", 0.6, 1.0, 9.4, name="pg", path=[[0.0, 0.6, 1.0, 270, 9.2], [1.6, -7.0, -3.0, 270, 11.0]])],
      shots=[sh(0, "ma", 0.4, "chest", 0, el=2, fov=54, move="push", amount=0.1, **W)],
      sfx=[["nw_splat", 0.37, 0.8], ["nw_flap", 0.5, 0.4]]),
    # 28a 광장이 조용해졌다
    B(PLAZA, {"f0": [4.6, 1.6, 0], "f1": [0.0, 3.0, 0], "f2": [-4.6, 1.6, 0], "f4": [2.4, -3.4, 0], "f5": [-2.4, -3.4, 0]}, look="nw_plaza_gold+no_flags", text="광장이 조용해졌다.",
      do=[hold("f0", "nw_hand_flyer", 0), hold("f1", "nw_hand_flyer", 0), hold("f2", "nw_hand_flyer", 0)] + [pose(k, READ_PAPER, 0.0, keep=True) for k in ("f0", "f1", "f2")]
      + [fc(k, "shock") for k in ("f0", "f1", "f2", "f4", "f5")],
      props=[tower("5")],
      shots=[sh(0, ["f0", "f1", "f2"], "wide", "chest", 0, el=4, fov=52, move="push", amount=0.08, **W)],
      sfx=[["nw_silence", 0.0, 0.7]]),
    # 28b 그리고 모두가, 뛰기 시작했다
    B(PLAZA, {"f0": [5.4, -10.5, 0], "f1": [0.0, -9.5, 0], "f2": [-5.4, -10.5, 0], "f4": [2.7, -13.5, 0], "f5": [-2.7, -13.5, 0], "ma": [0.0, -15.0, 0]}, look="nw_plaza_gold+no_flags", text="그리고 모두가, 뛰기 시작했다.",
      do=[jog("f0", 5.4, 29.0, 0.1), jog("f1", 0.0, 30.0, 0.0), jog("f2", -5.4, 29.0, 0.15), jog("f4", 2.7, 25.0, 0.1), jog("f5", -2.7, 25.0, 0.2), jog("ma", 0.0, 22.0, 0.1)] + [fc(k, "scream") for k in ("f0", "f1", "f2", "f4", "f5", "ma")],
      props=[tower("5"), P("nw_flyers", 0.0, 0.0, 0, name="fl")],
      shots=[sh(0, ["f0", "f1", "f2"], "wide", "chest", 0, el=9, fov=66, follow=True, **W)],
      sfx=[["nw_stampede", 0.0, 0.7]]),
    # 29 소이: 됐어! 광장이 텅 비었어!
    B(PLAZA, {"so": [-2.3, 3.0, 351], "eu": [2.3, 3.0, 10]}, look=DUSK + "+no_front",
      do=[fc("so", "laugh"), pose("so", CHEER, 0.0, keep=True), fc("eu", "laugh"), pose("eu", FIST, "w1", keep=True)],
      props=[tower("558")],
      shots=[sh(0, ["so", "eu"], "wide", "chest", 0, el=-4, fov=60, move="push", amount=0.05, **W)],
      sfx=[["nw_warm", 0.0, 0.5]]),
    # 30 그때, 시계탑 꼭대기에서 우는 소리가 들렸다
    B(PLAZA, {"so": [-2.2, 7.0, 180], "eu": [2.2, 7.0, 180]}, look="nw_plaza_dusk+no_cross+no_front",
      do=[look("so", 0, -24, "w1"), look("eu", 0, -24, "w1")],
      props=[tower("558")],
      shots=[sh(0, ["so", "eu"], "wide", "chest", 0, el=-9, fov=66, move="push", amount=0.06, **W)],
      sfx=[["nw_rumble", 0.0, 0.45], ["nw_sting", "w3", 0.4]]),
    # 31 꼬마: 엄마, 어디 있어?
    B(TOP, {"ki": [0.0, 1.0, 0]}, look="nw_top_dusk",
      do=[sitf("ki"), fc("ki", "cry")],
      shots=[sh(0, "ki", 0.3, "chest", 0, el=8, fov=52, move="push", amount=0.12, **W)],
      sfx=[["nw_tick", 0.0, 0.5]]),
    # 32 남은 시간은, 2분
    B(PLAZA, {}, look=DUSK, props=[P("nw_clock_big", 0.0, 0.0, 0.5, name="ck")],
      shots=[sh(0, "prop:ck", 0.62, "chest", 0, el=2, fov=50, move="push", amount=0.08, **CLOSE)],
      sfx=[["nw_tick", 0.0, 0.7], ["nw_crack", "w1", 0.5]]),
    # 33 소이: 가지 마! 너, 사라진다며!
    B(PLAZA, {"so": [-2.3, 3.0, 330], "eu": [2.5, 1.0, 160]}, look=DUSK + "+no_front",
      do=[fc("so", "scream"), pose("so", STOP, 0.0, keep=True), fc("so", "teary", "w2"), turn("eu", 20, "w2"), fc("eu", "calm_sad")],
      props=[tower("crack")],
      shots=[sh(0, ["so", "eu"], "wide", "chest", 0, el=2, fov=52, move="push", amount=0.08, **W)],
      sfx=[["nw_rumble", 0.0, 0.5]]),
    # 34 은찬: 배달부는, 중간에 안 돌아가
    B(PLAZA, {"eu": [0.0, 1.0, 10]}, look=DUSK,
      do=[fc("eu", "neutral"), fc("eu", "smile", "w1"), fc("eu", "determined", "w3")],
      props=[tower("crack")],
      shots=[sh(0, "eu", "medium", "chest", -8, el=-2, fov=54, move="push", amount=0.12, **W)],
      sfx=[["nw_warm", "w1", 0.35], ["nw_rumble", 0.0, 0.35]]),
    # 35a 찰칵. 소이가 찍은 내 모습은,
    B(PLAZA, {"so": [0.0, 4.0, 0]}, look=DUSK + "+no_front", text="찰칵. 소이가 찍은 내 모습은,",
      do=[pose("so", CAM, 0.0, keep=True), fc("so", "teary")],
      shots=[sh(0, "so", "medium", "chest", 6, el=0, fov=52, move="push", amount=0.1, **W)],
      sfx=[["nw_shutter", 0.0, 0.75]]),
    # 35b 신문 속 그 사진이었다
    B(PLAZA, {"eu": [0.0, 1.0, 345]}, look=DUSK + "+no_front", text="신문 속 그 사진이었다.",
      do=[pose("eu", PHOTO, 0.0, keep=True), fc("eu", "determined")],
      props=[tower("crack")],
      shots=[sh(0, "eu", 0.42, "chest", -6, el=-2, fov=56, move="push", amount=0.03, **W)],
      sfx=[["nw_truth", 0.1, 0.5]]),
    # 36a 아이를 안은 순간,
    B(TOP, {"eu": [0.0, -0.6, 0], "ki": [0.0, 1.5, 180]}, look="nw_top_dusk", text="아이를 안은 순간,",
      do=[pose("eu", HUG, 0.0, keep=True), fc("eu", "worried"), fc("eu", "shock", "w2"), fc("ki", "cry")],
      shots=[sh(0, "eu", 0.4, "chest", 24, el=6, fov=52, move="push", amount=0.1, **W)],
      sfx=[["nw_crack", "w2", 0.6]]),
    # 36b 바닥이 무너졌다
    B(TOP, {"eu": [0.0, -0.6, 0], "ki": [0.0, 1.5, 180]}, look="nw_top_dusk_hole", text="바닥이 무너졌다.", belly=False,
      do=[pose("eu", HUG, 0.0, keep=True), fc("eu", "scream"), fc("ki", "scream"), dict(who="eu", do="sink", to=13.0, dur=0.9, at=0.45), dict(who="ki", do="sink", to=13.0, dur=0.9, at=0.45)],
      props=[P("nw_floor_break", 0.0, 0.0, -0.2, name="fb", delay=0.2)],
      shots=[sh(0, "eu", "wide", "chest", 0, el=18, fov=54, **W)],
      sfx=[["nw_crack", 0.0, 0.7], ["nw_fall", 0.4, 0.6]]),
    # 36c 도시는 살았고, 나는 사라졌다
    B(PLAZA, {"so": [-4.6, 6.0, 170]}, look="nw_plaza_dusk+no_cross+no_front", text="도시는 살았고, 나는 사라졌다.",
      do=[pose("so", GUARD, 0.6, keep=True)],
      props=[P("nw_tower_fall", 0.0, -20.0, 0, name="tw", delay=0.0), mk("tv", 0.0, -20.0, 0.0, 14.0, 30.0)],
      shots=[sh(0, "prop:tv", 0.6, "chest", 0, el=-3, fov=58, move="pull", amount=0.03, **W)],
      sfx=[["nw_collapse", 0.0, 0.85], ["nw_silence", 2.0, 0.5]]),
    # 37 눈을 떠 보니, 시계탑 밑 지하 인쇄소였다
    B(PRESSR, {"ed": [0.0, 3.3, 0]}, look=DARK,
      do=[sitf("ed"), fc("ed", "sleep"), fc("ed", "worried", "w1"), look("ed", 24, -8, "w3"), look("ed", -24, -8, "w5"), fc("ed", "awe", "w5")],
      props=[P("nw_press_off", 0.0, -5.0, 0, name="pr")],
      shots=[sh(0, "ed", "medium", "chest", -8, el=4, fov=52, **W), sh("w3", "ed", "wide", "chest", 0, el=10, fov=58, move="pull", amount=0.12, **W)],
      sfx=[["nw_drip", 0.0, 0.6]]),
    # 38 산더미 같은 옛날 신문이, 우리를 받아 준 거였다
    B(PRESSR, {"ed": [2.5, 4.4, 18], "ki": [-2.5, 4.8, 342]}, look=DARK,
      do=[sitf("ed"), sitf("ki"), fc("ki", "teary"), fc("ki", "smile", "w4"), fc("ed", "smile"), look("ed", 25, 8, "w4")],
      props=[P("nw_press_off", 0.0, -5.0, 0, name="pr"), P("nw_stack", 5.4, 3.0, 0, name="s1"), P("nw_stack", -5.4, 3.0, 0, name="s2")],
      shots=[sh(0, ["ed", "ki"], 0.32, "chest", 0, el=10, fov=54, move="push", amount=0.06, **W)],
      sfx=[["nw_soft", 0.0, 0.5], ["nw_warm", "w4", 0.35]]),
    # 39a 내일 신문은 전부, 이 낡은 인쇄기에서 왔다
    B(PRESSR, {"ed": [3.0, 5.0, 160]}, look=DARK, text="내일 신문은 전부, 이 낡은 인쇄기에서 왔다.",
      do=[pose("ed", PEER, 0.0, keep=True)],
      props=[P("nw_press_off", 0.0, -5.0, 0, name="pr")],
      shots=[sh(0, ["ed", "prop:pr"], "wide", "chest", -6, el=6, fov=54, move="push", amount=0.08, **W)],
      sfx=[["nw_drip", 0.0, 0.45]]),
    # 39b 어제로 보내기
    B(PRESSR, {}, look=DARK, text="단추엔, 어제로 보내기.", props=[P("nw_button", 0.0, 0.0, 1.4, name="bt")],
      shots=[sh(0, "prop:bt", 0.5, "chest", 0, el=2, fov=48, move="push", amount=0.08, **CLOSE)],
      sfx=[["nw_truth", 0.0, 0.5]]),
    # 40 소이: 찾았다! 온 도시가 밤새, 너만 찾았어!
    B(PRESSR, {"so": [-2.1, 6.2, 335], "ed": [2.1, 6.2, 20]}, look=LIGHT,
      do=[fc("so", "scream"), pose("so", CHEER, 0.05), fc("so", "cry", "w1"), pose("so", FAN, "w1", keep=True), look("so", -30, 0, "w3"), fc("ed", "shock"), look("ed", 35, 0, "w1"), fc("ed", "smile", "w3")],
      shots=[sh(0, ["so", "ed"], 0.4, "chest", 0, el=4, fov=52, move="push", amount=0.08, **W)],
      props=[P("nw_press_off", 0.0, -5.0, 0, name="pr")],
      sfx=[["nw_run", 0.0, 0.4], ["nw_warm", "w1", 0.45]]),
    # 41 소이가 오늘 아침 신문을 내밀었다. 이번엔, 아래쪽 절반이 있었다
    B(PRESSR, {"so": [-2.1, 6.2, 340], "ed": [2.1, 6.2, 20]}, look=LIGHT,
      do=[hold("so", "nw_hand_full", 0, "w4"), pose("so", OFFER, 0.0, keep=True), pose("so", SAD, "w5", keep=True), hold("ed", "nw_hand_full", "w4"), pose("ed", READ2, "w4", keep=True), fc("so", "smile"), fc("ed", "neutral"), fc("ed", "shock", "w6"), look("so", -30, 0, 0.0)],
      props=[mk("pf", 3.0, 6.2, 0.0, 3.8, 5.6), P("nw_press_off", 0.0, -5.0, 0, name="pr")],
      shots=[sh(0, ["so", "ed"], 0.4, "chest", 0, el=4, fov=52, **W), sh("w4", "so", 0.62, "chest", -14, el=0, fov=50, **W), sh("w5", "prop:pf", 0.5, "chest", 6, el=2, fov=52, move="push", amount=0.08, **W)],
      sfx=[["nw_paper", "w4", 0.5], ["nw_sting", "w6", 0.35]]),
    # 42 사라진 소년, 지하에서 무사히 발견
    B(PLAZA, {}, look="nw_plaza_morning+no_flags+no_front", props=[page("nw_page_full", z=0.2), mk("cv", 0.0, 0.3, 0.0, 9.6, 8.4)],
      shots=[sh(0, "prop:cv", 0.42, "chest", 0, el=3, fov=48, move="push", amount=0.04, **CLOSE)],
      sfx=[["nw_truth", "w2", 0.5]]),
    # 43a 이걸 보내야, 어제의 내가 도시를 구한다
    B(PRESSR, {"ed": [0.0, 6.0, 0]}, look=LIGHT, text="이걸 보내야, 어제의 내가 도시를 구한다.",
      do=[hold("ed", "nw_hand_full", 0), pose("ed", READ2, 0.0, keep=True), fc("ed", "awe"), fc("ed", "determined", "w2"), look("ed", 0, -8, "w2")],
      props=[PFP, P("nw_press_off", 0.0, -5.0, 0, name="pr")],
      shots=[sh(0, "prop:pf", 0.5, "chest", -8, el=2, fov=52, move="push", amount=0.14, **W)],
      sfx=[["nw_warm", 0.0, 0.4]]),
    # 43b 그래서, 아래쪽은 찢었다
    B(PLAZA, {}, look="nw_plaza_morning+no_flags+no_front", text="그래서, 아래쪽은 찢었다.", props=[page("nw_page_tear", delay="w1", z=2.5), mk("cv", 0.0, 0.3, 0.5, 10.4, 14.8)],
      shots=[sh(0, "prop:cv", 0.74, "chest", 0, el=3, fov=48, move="push", amount=0.03, **CLOSE)],
      sfx=[["nw_tear", "w1", 0.75]]),
    # 44 소이: 야! 살았다는 얘기를, 왜 찢어?
    B(PRESSR, {"so": [-2.2, 6.2, 330], "ed": [1.6, 6.2, 10]}, look=LIGHT,
      do=[hold("ed", "nw_hand_top", 0), pose("ed", READ_PAPER, 0.0, keep=True), fc("ed", "smile"), fc("so", "scream"), pose("so", FAN, 0.0, keep=True), pose("so", POINT, "w3", keep=True)],
      props=[P("nw_press_off", 0.0, -5.0, 0, name="pr")],
      shots=[sh(0, ["so", "ed"], 0.34, "chest", -4, el=4, fov=52, move="push", amount=0.05, **W)],
      sfx=[["nw_pop", 0.0, 0.4]]),
    # 45 은찬: 다 알고 뛰면, 용기가 아니잖아
    B(PRESSR, {"ed": [0.0, 6.0, 10]}, look=LIGHT,
      do=[hold("ed", "nw_hand_top", 0), pose("ed", READ_PAPER, 0.0, keep=True), fc("ed", "smile"), look("ed", 10, -6, 0.0), fc("ed", "proud", "w3")],
      props=[PFP, P("nw_press", 0.0, -5.0, 0, name="pr")],
      shots=[sh(0, "prop:pf", 0.5, "chest", -8, el=0, fov=52, move="push", amount=0.12, **W)],
      sfx=[["nw_warm", 0.0, 0.45], ["nw_press", 0.0, 0.25]]),
    # 46a 나는 단추를 눌렀다
    B(PRESSR, {}, look=LIGHT, text="나는 단추를 눌렀다.", props=[P("nw_button_push", 0.0, 0.0, 1.4, name="bt", delay="w1")],
      shots=[sh(0, "prop:bt", 0.5, "chest", 0, el=2, fov=48, move="push", amount=0.05, **CLOSE)],
      sfx=[["nw_button", "w1", 0.75]]),
    # 46b 오늘의 마지막 배달
    B(PRESSR, {"ed": [3.1, 5.4, 161], "so": [-3.1, 5.4, 200]}, look=LIGHT, text="오늘의 마지막 배달.",
      do=[pose("ed", WAVE_SMALL, 0.3, keep=True)],
      props=[P("nw_press", 0.0, -5.0, 0, name="pr"), P("nw_sendpaper", 0.0, -5.0, 0, name="sp", delay=0.1)],
      shots=[sh(0, ["ed", "so"], 0.38, "chest", 0, el=6, fov=54, move="push", amount=0.06, **W)],
      sfx=[["nw_press", 0.0, 0.5], ["nw_send", 0.2, 0.7]]),
    # 46c 받는 사람은, 어제의 나
    B(ALLEY, {"eu": [0.0, -1.0, 0]}, look=DAWN, text="받는 사람은, 어제의 나.",
      do=[fc("eu", "neutral"), look("eu", 25, 14, "w1+0.3"), fc("eu", "awe", "w2"), pose("eu", LEAN, "w2+0.3", keep=True)],
      props=[fly("nw_land_top", "np", [(0.3, -5.0, 9.0, 8.0), ("w1+0.2", -2.0, 2.6, 0.0), (9.0, -2.0, 2.6, 0.0)], show=0.3)],
      shots=[sh(0, "eu", "wide", "chest", 0, el=15, fov=54, move="pull", amount=0.08, **W)],
      sfx=[["nw_throw", 0.4, 0.45], ["nw_thud", "w1+0.2", 0.6], ["nw_bird", 0.6, 0.4], ["nw_warm", "w3", 0.4]]),
]

# ------------------------------------------------------------------ 음악·목소리
MUSIC_DIR = "/mnt/project-files/25편_하루_먼저_오는_신문/music/"
MUSIC = [(0, "1_새벽신문_mystery_playful.wav", 0.0, 0.0), (8, "2_예고_suspense.wav", 0.0, -1.0), (16, "3_배달작전_upbeat.wav", 0.0, -1.0),
         (28, "4_시계탑_epic_tension.wav", 12.0, -1.0), (36, "5_지하인쇄소_quiet_piano.wav", 0.0, 0.0), (41, "6_어제의나_hopeful.wav", 60.0, 0.0)]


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



# ------------------------------------------------------------------ 표정: 일반 이름 -> 25편 표정 (nw_<인물>_<표정>)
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
WHO = {"eu": "eun", "ep": "eun", "ed": "eun", "so": "soi", "ma": "mayor"}


def _have(n):
    return os.path.exists(os.path.join(FACE_DIR, n + ".png")) or any(f.startswith(n + ".") for f in os.listdir(FACE_DIR))


def sp_face(who, f):
    if not f or f.startswith("nw_"):
        return f
    base = WHO.get(who, "extra")
    e = GEN.get(f, f)
    for c in [e] + FALLBACK.get(e, []) + ["neutral"]:
        if _have("nw_%s_%s" % (base, c)):
            return "nw_%s_%s" % (base, c)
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
    name = sys.argv[3] if len(sys.argv) > 3 else "early_paper"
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
    for b in beats:                                         # 꼬마는 실제로 작게 (엔진은 avatar height 를 쓰지 않음)
        if "ki" in b["place"]:
            b["talls"] = {"ki": 0.62}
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
