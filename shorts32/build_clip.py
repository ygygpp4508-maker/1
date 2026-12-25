# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (32편): "1분 뒤가 보이는 안경".

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- 내레이션: tts.py 줄별 wav 를 감정 태그(쉼/음량)로 이어 붙여 TOTAL 초(2분 45초)로 맞춤
- 게임 시스템 음성(sys): 살짝 겹친 맑은 울림
- 자막: 엔진 자막은 끄고 subs.json 으로 overlay.py 에서 아래 자막 하나 (3편 스타일 테두리)
- 인물: 직접 만든 mg_ 캐릭터 (머릿결 헤어 + 현실감 표정), 넘어짐/눕기 바닥 효과 없음
- 음악: 10편부터 장면마다 곡을 바꿈 (CC0 곡 6개, 줄 번호에서 1.5초 겹치며 넘어감)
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
WAVE_SMALL = {"rarm.swing": 150, "rarm.raise": 20, "head.tilt": 8}
CHAT = {"rarm.swing": 55, "rarm.raise": 18, "larm.swing": 10, "head.tilt": 6}
LAUGH = {"arms.swing": (20, 20), "arms.raise": (10, 10), "torso.pitch": -10, "head.nod": -14}
HAMMER_UP = {"rarm.swing": 160, "rarm.raise": 10, "torso.pitch": -4, "larm.swing": 40}
HAMMER_DN = {"rarm.swing": 60, "rarm.raise": 10, "torso.pitch": 18, "head.nod": 14, "larm.swing": 40}
HIDE = {"torso.pitch": 34, "head.nod": -10, "arms.swing": (60, 60), "arms.raise": (-10, -10)}
THUMB = {"rarm.swing": 40, "rarm.raise": 55, "head.turn": -30, "head.tilt": 6}
HANDS_LOOK = {"arms.swing": (70, 70), "arms.raise": (-20, -20), "head.nod": 22}
SAD = {"head.nod": 10, "torso.pitch": 8, "arms.swing": (6, 6)}

SIT = {"lleg.swing": 80, "rleg.swing": 80, "arms.swing": (40, 40), "arms.raise": (-8, -8)}
CROUCH = {"torso.pitch": 40, "head.nod": -14, "arms.swing": (75, 75), "arms.raise": (-30, -30), "lleg.swing": 60, "rleg.swing": 60}
HUSH = {"rarm.swing": 120, "rarm.raise": -42, "head.nod": 4}
PRESS = {"rarm.swing": 40, "rarm.raise": -6, "torso.pitch": 14, "head.nod": 18}
BLOCK = {"arms.swing": (10, 10), "arms.raise": (78, 78), "torso.pitch": -2, "lleg.swing": 12, "rleg.swing": -10}
PEER = {"torso.pitch": 10, "head.nod": 8, "arms.swing": (30, 30), "arms.raise": (-10, -10)}
THINK = {"rarm.swing": 120, "rarm.raise": -38, "larm.swing": 40, "larm.raise": -30, "head.tilt": 10}
SCAN = {"rarm.swing": 70, "rarm.raise": -12, "head.nod": 14}
HAND_ON = {"rarm.swing": 60, "rarm.raise": -10, "head.nod": 8}



def stroll(who, x, y, pace=0.6, stride=0.7, do="walk", at=0.0):
    """장면 내내 천천히 걷기 (중간에 멈춰 서지 않게 거리를 넉넉히 둠)."""
    return dict(who=who, do=do, to=[x, y], at=at, pace=pace, stride=stride, stop=False)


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

CAST_MAP = {"he": "mg_hero", "hg": "mg_hero_g", "gl": "mg_girl", "gs": "mg_girl_sock", "te": "mg_teach", "kd": "mg_kid", "ck": "mg_cook",
            **{"c%d" % i: "mg_c%d" % i for i in range(9)}}
CL, BD, HA, ST, GY, GD, YA, CF, LO = "mg_class", "mg_board", "mg_hall", "mg_stairs", "mg_gym", "mg_gymdoor", "mg_yard", "mg_cafe", "mg_lost"
CD, CS, BDD, BDO, HAD, STD, GDAY = "mg_class_day", "mg_class_sun", "mg_board_day", "mg_board_day+door_open", "mg_hall_day", "mg_stairs_day", "mg_gym_day"
GDIM, GF, GDD, YD, CFD, LD = "mg_gym_dim", "mg_gym_fest", "mg_gymdoor_day", "mg_yard_day", "mg_cafe_day", "mg_lost_day"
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


def sitf(who, f=None, at=-2.5):
    d = dict(who=who, do="sit", on="floor", at=at, sway=0.25, slow=3.0)   # 슬픈 장면: 크게 흔들지 않고 숨 쉬듯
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
WAVE_L = {"rarm.swing": 12, "rarm.raise": 138, "head.tilt": 6}
WAVE_M = {"rarm.swing": 12, "rarm.raise": 116, "head.tilt": 6}
SHRUG_S = {"arms.swing": (52, 52), "arms.raise": (4, 4), "head.tilt": 10}
SNEAK = {"arms.swing": (60, 60), "arms.raise": (-20, -20), "torso.pitch": 16, "head.nod": -6}
RUBEYE = {"arms.swing": (135, 135), "arms.raise": (-34, -34), "head.nod": 10}
CARRY_ON = {"torso.pitch": 14, "head.nod": -6}

KNEELZ = 1.55                       # 무릎 꿇은 높이 (다리는 바닥 아래로, 화면은 허리 위만)
CARRY = {"arms.swing": (-35, -35), "arms.raise": (4, 4), "torso.pitch": 12, "head.nod": -6}
HAT_ON = {"arms.swing": (150, 150), "arms.raise": (-22, -22), "head.nod": 4}
def _lr(p):
    """arms.* 묶음을 larm.*, rarm.* 로 풀어, 한 팔 자세에서 두 팔 자세로 갈 때도 팔이 툭 떨어지지 않게."""
    out = {}
    for k, v in p.items():
        g, c = k.split(".")
        if g in ("arms", "legs"):
            lv, rv = v if isinstance(v, (tuple, list)) else (v, v)
            out.update({"l%s.%s" % (g[:3], c): lv, "r%s.%s" % (g[:3], c): rv})
        else:
            out[k] = v
    return out


def ramp(who, a, b, at, d=0.0, n=6, step=0.07):
    """자세 a 에서 b 로 천천히: 짧은 자세로 잘게 나눠 팔이 한 번에 튀지 않게. at = "w3" 처럼 낱말 시각."""
    a, b = _lr(a), _lr(b)
    b = {**{k: 0 for k in a}, **b}                      # a 에만 있던 관절도 천천히 제자리로
    out = []
    for i in range(1, n + 1):
        u = i / n
        u = u * u * (3 - 2 * u)
        p = {k: tuple(x + (y - x) * u for x, y in zip(a.get(k, (0, 0)), v)) if isinstance(v, tuple) else a.get(k, 0) + (v - a.get(k, 0)) * u for k, v in b.items()}
        out.append(pose(who, p, "%s%+.2f" % (at, d + step * (i - 1)), keep=True))
    return out


def lift(who, t, n=6, step=0.08):
    """모자를 천천히 들어 올림: 낮게 내민 자세 -> 높이 내민 자세를 잘게 나눠 팔이 튀지 않게."""
    out = []
    for i in range(1, n + 1):
        u = i / n
        u = u * u * (3 - 2 * u)
        out.append(pose(who, {"rarm.swing": 48 + 56 * u, "rarm.raise": -6 - 6 * u, "larm.swing": 60 * u, "larm.raise": -4 * u, "head.nod": 4 - 10 * u}, "w0+%.2f" % (t + step * (i - 1)), keep=True))
    return out


GIVE_HAT = {"arms.swing": (104, 104), "arms.raise": (-12, -12), "head.nod": -6}
TORCH_UP = {"rarm.swing": 106, "rarm.raise": 26, "larm.swing": 6, "head.nod": -4}
HAT_TIP = {"rarm.swing": 86, "rarm.raise": 30, "larm.swing": 6, "head.nod": -4, "head.tilt": 5}
SIDE_UP = {"arms.swing": (10, 10), "arms.raise": (112, 112), "head.nod": -4}      # 얼굴을 가리지 않는 만세
CHEER_HAT = {"arms.swing": (14, 14), "arms.raise": (112, 112), "head.nod": -6}      # 챙 넓은 모자를 쓴 사람의 만세 (팔이 챙을 뚫지 않게 옆으로)
BUCKET = {"arms.swing": (68, 68), "arms.raise": (-16, -16), "torso.pitch": -4, "head.nod": 2}
KICK = {"rleg.swing": 70, "lleg.swing": -8, "torso.pitch": -10, "arms.swing": (30, -30), "arms.raise": (24, 24)}
HOLD2 = {"arms.swing": (74, 74), "arms.raise": (-20, -20), "head.nod": 16, "torso.pitch": 4}
CREW = {"c0": [4.2, 3.4, 335], "c1": [-4.2, 3.4, 25], "c2": [-1.6, 1.0, 0]}


def fcs(f, *who):
    return [fc(k, f) for k in who]


def sink(who, to, at, dur=0.5):
    return dict(who=who, do="sink", to=to, at=at, dur=dur)


HERE = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(HERE, "beats.py"), encoding="utf8").read(), "beats.py", "exec"))      # BEATS

# ------------------------------------------------------------------ 음악·목소리
MUSIC_DIR = "/mnt/project-files/32편_1분_뒤가_보이는_안경/music/"
MUSIC_AT = [(0, 1, 0.0, 0.0), (6, 2, 0.0, 0.0), (11, 3, 0.0, 0.0), (22, 4, 0.0, 0.5), (30, 5, 0.0, 0.0), (39, 6, 0.0, 0.0)]          # (시작 줄, 곡 번호, 곡 안 시작 초, dB)
MUSIC = [(ln, next((f for f in sorted(os.listdir(MUSIC_DIR)) if f.startswith("%d_" % k)), "%d_.wav" % k), off, db) for ln, k, off, db in MUSIC_AT]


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



# ------------------------------------------------------------------ 표정: 새 표정 세트 rb_ (make_faces_rb.py) -> mg_<인물>_<표정>
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine_ext"))
from make_faces_rb import talk  # noqa: E402

WHO = {"he": "hero", "hg": "hero", "gl": "girl", "gs": "girl", "te": "teach", "kd": "kid"}
SPK = {"hero": ("he", "hg"), "girl": ("gl", "gs"), "teach": ("te",), "kid": ("kd",)}
TALK = True          # 말하는 입 움직임 끄기: False


def map_faces(beats):
    for b in beats:
        for d in b["do"]:
            if "face" in d and not d["face"].startswith("mg_"):
                d["face"] = "mg_%s_%s" % (WHO.get(d["who"], "extra"), d["face"])


def secs(v, wt):
    """'wN+x' 또는 초 -> 장면 시작부터의 초."""
    if isinstance(v, (int, float)):
        return float(v)
    m = re.match(r"w(\d+)\s*([+-]\s*[\d.]+)?$", v)
    return wt[min(int(m.group(1)), len(wt) - 1)] - wt[0] + (float(m.group(2).replace(" ", "")) if m.group(2) else 0.0)


def add_talk(beats, times, extra):
    """대사 장면에서 말하는 인물의 표정을 말하는 입으로 움직임 (내레이션에는 쓰지 않음)."""
    k = 0
    for i, b in enumerate(beats):
        n = len(b["text"].split())
        tt = times[k:k + n]
        k += n
        who = next((w for w in SPK.get(b["spk"], ()) if w in b["place"]), None)
        if not TALK or who is None or b.get("mute"):
            continue
        base = 0.0 if i == 0 else tt[0][0]
        wt = [t[0] for t in tt]
        ex = extra.get(k, 0.0)                             # 다시 녹음해 길어진 줄은 그만큼 입도 더 움직임 (다음 장면 전까지)
        end = min(tt[-1][1] + ex - 0.40, (times[k][0] if k < len(times) else TOTAL) - 0.05) - base                      # 줄 끝 0.35초 여유 동안은 입을 다묾
        ev = sorted((max(0.0, secs(d.get("at", 0), wt)), d["face"]) for d in b["do"] if d.get("do") == "face" and d["who"] == who)
        for j, (t, f) in enumerate(ev):
            t1 = min(end, ev[j + 1][0] if j + 1 < len(ev) else end)
            if t1 - t > 0.2:
                b["do"] += talk(who, f, t + 0.02, t1 - 0.02, seed=i * 10 + j)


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
                if solo and w != on and b["place"][w][:2] == b["place"][on][:2]:
                    continue                                  # 같은 자리에서 바뀌는 짝 (swap) 은 do 에서 직접 숨기고 보임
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
                    p["legs.twist"] = 0.0                     # 다리를 벌리지 않고 책상 밑으로 곧게
                d["pose"] = p


def beat_texts():
    """장면마다 읽는 글: text 가 있는 장면들은 한 줄을 나눠 가짐 (합치면 그 줄과 같아야 함)."""
    out, k = [], 0
    for ln in LINES:
        want, got = ln["key"].split(), []
        while len(got) < len(want):
            b = BEATS[k]
            t = b.get("text", ln["key"])
            got += t.split()
            out.append(dict(b, text=t, spk=ln["spk"]))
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


SHIFT = {24: -0.30}          # 앞 줄에서 이어지는 줄은 조금 먼저 시작 (초)


def main():
    eng, vdir = sys.argv[1], sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else "king_shift"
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
    words, times, subs, extra = [], [], [], {}
    t = lead
    for i, (L, w) in enumerate(zip(LINES, wavs)):
        if i:
            t += gaps[i - 1]
        if PIN:                                             # 본 렌더 시작 뒤에는 장면 시각을 고정 (줄이 길어지면 소리와 자막만 조금 밀림)
            t = PIN[i][0]
            t0 = max(t + SHIFT.get(i + 1, 0.0), vend - 0.12) if i else t            # 줄 끝 0.35초는 여유라 앞 줄 말끝과 0.23초 이상 떨어짐
            if t0 > t + 0.01:
                print("줄 %d 밀림 +%.2f" % (i + 1, t0 - t))
        else:
            t0 = t
        s = int(t0 * SR)
        vo[s:s + len(w)] += w[: len(vo) - s]
        d = len(w) / SR
        if L["spk"] == "sys":
            d -= 0.05                                       # 메아리 꼬리는 자막 길이에서 뺌
        vend = t0 + len(w) / SR
        ws = L["key"].split()
        lens = np.array([len(x) + 1.0 for x in ws])
        edges = np.concatenate([[0], np.cumsum(lens)]) / lens.sum() * (PIN[i][1] if PIN else d)          # 장면 길이는 처음 녹음 기준 그대로
        for k, x in enumerate(ws):
            words.append(x)
            times.append([round(t + edges[k], 3), round(t + edges[k + 1], 3)])
        if PIN and L["key"] != L["tts"] and d - PIN[i][1] > 0.1:
            extra[len(words)] = d - PIN[i][1]
        subs.append(dict(i=i, t0=round(t0, 3), t1=round(t0 + d, 3), text=L.get("cap", L["tts"]), spk=L["spk"],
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
    add_talk(beats, times, extra)
    if os.environ.get("DRY"):                          # 아직 없는 인물·소품은 28편 것으로 대신하거나 빼고 구도만 봄
        sys.path.insert(0, os.path.join(eng, "bounce", "render"))
        src = "".join(open(os.path.join(eng, "bounce", "render", f), encoding="utf8").read() for f in os.listdir(os.path.join(eng, "bounce", "render")) if f.startswith("mg_") and f.endswith(".py"))
        import importlib
        try:
            reg = set(importlib.import_module("props").PROPS)
        except Exception:
            reg = set()
        have = reg | set(re.findall(r"mg_[a-z0-9_]+", src)) | {p["prop"] for b in beats for p in b["props"] if p.get("prop", "").startswith("mg_sec_")}
        for b in beats:
            b["props"] = [p for p in b["props"] if p.get("color") == "none" or p.get("prop") in have]
            b["do"] = [d for d in b["do"] if d.get("do") != "hold" or d["item"] in have]
        for k_, a_ in {k: "yg_vil0" if k[0] == "c" else "yg_mujin_nolid" for k in CAST_MAP}.items():
            if not os.path.isdir(os.path.join(eng, "assets", "avatars_classic", CAST_MAP[k_])):
                CAST_MAP[k_] = a_
    used = {k for b in beats for k in b["place"]}
    json.dump(dict(cast={k: v for k, v in CAST_MAP.items() if k in used}, belly=False, beats=beats), open(os.path.join(clip, "plan.json"), "w"), ensure_ascii=False, indent=1)
    story = os.path.join(clip, "story.py")
    open(story, "w").write("import os, sys\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "
                           "\"..\", \"..\", \"tools\"))\nimport plan_story\nFPS, SEGMENTS, frames_of, build = "
                           "plan_story.load(os.path.dirname(os.path.abspath(__file__)))\n")
    # 안경 속 "1분 뒤" 장면의 구간(초): overlay.py 가 여기에만 안경테를 얹음. n번째 프레임(1부터)의 시각은 (n-1)/24
    sys.path.insert(0, os.path.join(eng, "bounce", "tools"))
    import plan_story
    _fps, segs, frames_of, _ = plan_story.load(clip)
    json.dump([[round((frames_of(s[1], s[2])[0] - 0.5) / _fps, 4), round((frames_of(s[1], s[2])[1] - 0.5) / _fps, 4)]
               for s, b in zip(segs, beats) if b.get("lens")], open(os.path.join(clip, "lens.json"), "w"))
    if not os.environ.get("DRY"):
        music_bed(subs, TOTAL, os.path.join(clip, "audio", "music.wav"))
    print(json.dumps(dict(clip=clip, speech=round(speech, 1), gaps=round(sum(gaps), 1), end=round(t, 1), beats=len(beats),
                          cast=len(CAST_MAP))))


if __name__ == "__main__":
    main()
