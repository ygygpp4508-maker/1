# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (39편): "방패만 100개 든 기사".

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- 내레이션: tts.py 줄별 wav 를 감정 태그(쉼/음량)로 이어 붙여 TOTAL 초(2분 45초)로 맞춤
- 게임 시스템 음성(sys): 살짝 겹친 맑은 울림
- 자막: 엔진 자막은 끄고 subs.json 으로 overlay.py 에서 아래 자막 하나 (3편 스타일 테두리)
- 인물: 직접 만든 sd_ 캐릭터 (머릿결 헤어 + 현실감 표정), 넘어짐/눕기 바닥 효과 없음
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


def hold(who, item, at=0, until=None, **kw):
    d = dict(who=who, do="hold", item=item, at=at, **kw)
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
    dl = d.get("delay")
    if dl is not None and "show" not in d and not (isinstance(dl, (int, float)) and dl <= 0):
        d["show"] = dl            # 늦게 시작하는 효과는 그때까지 숨김 (납작한 첫 모양이 미리 보이지 않게)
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

TALLS = {"br": 1.16, "brp": 1.16, "br0": 1.14, "ro": 0.96, "ro0": 0.62, "so": 0.98, "s2": 1.06, "s3": 0.95, "s4": 0.97, "ge": 1.26, "v1": 0.86, "v2": 1.02}
CAST_MAP = {k: "sd_" + k for k in TALLS}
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
    d = dict(who=who, do="sit", on="floor", at=at, sway=0.25, slow=3.0)   # 슬픈 장면: 크게 흔들지 않고 숨 쉬듯
    if f:
        d["face"] = f
    return d


def look(who, turn=0, nod=0, at=0.0):
    return dict(who=who, do="look", turn=turn, nod=nod, at=at)


def turn(who, yaw, at):
    return dict(who=who, do="turn", yaw=yaw, at=at)


def shake(who, a, b, t0, n, step=0.22):
    # 멈칫거리지 않고 부드럽게 오가도록 한 번 오가는 시간 전체를 이동에 쓴다
    return [dict(pose(who, a if k % 2 == 0 else b, t0 + k * step, keep=True), dur=step * 0.98) for k in range(n)]


def wob(who, a, b, t0, n, step=0.26):
    """shake 와 같되 두 손을 내젓는 동작용 (부드럽게 오감)."""
    return shake(who, a, b, t0, n, step)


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
MUSIC_DIR = "/mnt/project-files/39편_방패만_100개_든_기사/music/"
MARK = ("이 기사는, 칼이", "하지만 나는, 포기할", "그날 밤, 나는", "쾅! 그때", "로안. 내", "그때, 대포알이", "대장은 밤새")          # 곡이 바뀌는 줄
MUSIC = [(next(i for i, x in enumerate(LINES) if x["cap"].startswith(m)), "%d_" % (k + 1), 0.0, 0.0) for k, m in enumerate(MARK)]
MUSIC = [(a, p and next((f for f in sorted(os.listdir(MUSIC_DIR)) if f.startswith(p) and f.endswith(".wav")), None), o, g) for a, p, o, g in MUSIC]
CUT = 0.75          # 34번: 일곱 명이 고개를 돌리는 순간 음악이 뚝 끊김 (줄 시작 뒤 초)


PINS = []
LEAD = {}


def word_edges(w, ws, d):
    """낱말 경계 시각: 글자 수로 나눈 뒤, 쉼표·마침표 자리는 실제 녹음의 쉼(조용한 틈)에 맞춤. 장면과 자막이 말과 같이 바뀌게."""
    lens = np.array([len(re.sub(r"[^가-힣]", "", x)) + 0.4 + (1.2 if x[-1] in ".?!" else 0.5 if x[-1] == "," else 0) for x in ws])
    end = max(0.3, d - 0.40)                                 # 말이 끝나는 곳 (뒤 0.35초는 여유)
    edges = np.concatenate([[0], np.cumsum(lens)]) / lens.sum() * end
    edges[-1] = d
    n = int(0.01 * SR)
    r = np.sqrt(np.mean(w[: len(w) // n * n].reshape(-1, n) ** 2, 1))
    q = r < r.max() * 0.06
    gaps, a = [], None
    for k, v in enumerate(list(q) + [False]):
        if v and a is None:
            a = k
        elif not v and a is not None:
            if (k - a) >= 7 and a > 8 and k * 0.01 < end:
                gaps.append(((a * 0.35 + k * 0.65) * 0.01, (k - a) * 0.01))
            a = None
    marks = [k for k, x in enumerate(ws[:-1]) if x[-1] in ",.?!"]
    best = (1e9, ())
    import itertools
    m = min(len(marks), len(gaps))
    for mk_ in itertools.combinations(marks, m):
        for gp in itertools.combinations(gaps, m):
            c = sum(abs(edges[j + 1] - g[0]) - 1.2 * g[1] - (0.15 if ws[j][-1] in ".?!" else 0) for j, g in zip(mk_, gp))
            if c < best[0]:
                best = (c, tuple(zip(mk_, gp)))
    kx, vx = [0.0], [0.0]
    for j, g in best[1]:
        if abs(edges[j + 1] - g[0]) < 0.6:
            kx.append(edges[j + 1]); vx.append(g[0])
    kx.append(edges[-1]); vx.append(edges[-1])
    return np.interp(edges, kx, vx)


def fx_voice(x, spk):
    return x


def music_bed(subs, total, out):
    starts = [(subs[line]["t0"] + CUT if f is None else max(0.0, subs[line]["t0"] - 0.8)) if line else 0.0 for (line, f, _, _) in MUSIC] + [total]
    bed = np.zeros(int(total * SR) + SR * 2, np.float32)
    fade = int(1.5 * SR)
    for k, (_, f, off, db) in enumerate(MUSIC):
        if f is None:
            continue
        hard = k + 1 < len(MUSIC) and MUSIC[k + 1][1] is None
        seg = starts[k + 1] - starts[k] + (0.0 if hard else 1.5)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(off), "-t", str(seg), "-i", MUSIC_DIR + f, "-f", "f32le",
                              "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).copy()
        hop = SR // 2                                    # 조용히 시작해 점점 커지는 곡도 고르게: 6초 폭 크기의 60% 만큼 보정
        env = np.array([np.sqrt(np.mean(x[max(0, c - 3 * SR): c + 3 * SR] ** 2)) for c in range(0, len(x), hop)]) + 1e-4
        ref = np.sqrt(np.mean(env ** 2))
        gain = np.clip((ref / env) ** 0.6, 0.5, 5.0)
        x = x * np.interp(np.arange(len(x)), np.arange(len(env)) * hop, gain).astype(np.float32)
        x = x / (np.sqrt(np.mean(x ** 2)) + 1e-6) * 0.08 * 10 ** (db / 20)      # 곡마다 크기를 맞춤
        n = int(seg * SR)
        if len(x) < n:                                   # 짧은 곡은 처음부터 다시 (겹쳐서 이음)
            reps = [x]
            while sum(len(r) for r in reps) < n:
                reps.append(x)
            x = np.concatenate(reps)
        x = x[:n]
        if k:
            x[:fade] *= np.linspace(0, 1, fade)
        fo = int(0.03 * SR) if hard else fade
        x[-fo:] *= np.linspace(1, 0, fo)
        s0 = int(starts[k] * SR)
        bed[s0:s0 + len(x)] += x[: len(bed) - s0]
    bed = bed[: int(total * SR)]
    bed = np.clip(bed, -0.98, 0.98)
    bed = bed / (np.abs(bed).max() + 1e-6) * 0.5
    sf.write(out, bed, SR, subtype="PCM_16")



# ------------------------------------------------------------------ 표정: 새 표정 세트 rb_ (make_faces_rb.py) -> sd_<인물>_<표정>
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine_ext"))
from make_faces_rb import talk  # noqa: E402

WHO = {"br": "br", "brp": "br", "br0": "br", "ro": "ro", "ro0": "ro"}
SPK = {"kn": ("brp", "br", "br0"), "ro": ("ro",), "so": ("so",), "ge": ("ge",)}
TALK = True          # 말하는 입 움직임 끄기: False


def map_faces(beats):
    for b in beats:
        for d in b["do"]:
            if "face" in d and not d["face"].startswith("sd_"):
                d["face"] = "sd_%s_%s" % (WHO.get(d["who"], "extra"), d["face"])


def secs(v, wt):
    """'wN+x' 또는 초 -> 장면 시작부터의 초."""
    if isinstance(v, (int, float)):
        return float(v)
    m = re.match(r"w(\d+)\s*([+-]\s*[\d.]+)?$", v)
    return wt[min(int(m.group(1)), len(wt) - 1)] - wt[0] + (float(m.group(2).replace(" ", "")) if m.group(2) else 0.0)


def add_talk(beats, times):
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
        first = LEAD.get(b.get("line"), 0.0) if b.get("first") else 0.0
        end = tt[-1][1] - 0.40 - base                      # 줄 끝 0.35초 여유 동안은 입을 다묾
        ev = sorted((max(0.0, secs(d.get("at", 0), wt)), d["face"]) for d in b["do"] if d.get("do") == "face" and d["who"] == who)
        for j, (t, f) in enumerate(ev):
            t1 = min(end, ev[j + 1][0] if j + 1 < len(ev) else end)
            t = max(t, first)                                  # 입은 말이 시작될 때부터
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
                d["pose"] = p


def beat_texts():
    """장면마다 읽는 글: text 가 있는 장면들은 한 줄을 나눠 가짐 (합치면 그 줄과 같아야 함)."""
    out, k = [], 0
    for li, ln in enumerate(LINES):
        want, got = ln["tts"].split(), []
        while len(got) < len(want):
            b = BEATS[k]
            t = b.get("text", ln["tts"])
            got += t.split()
            out.append(dict(b, text=t, spk=ln["spk"], line=li, first=not got[: -len(t.split())]))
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
    name = sys.argv[3] if len(sys.argv) > 3 else "hundred_shields"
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
        d = PIN[i][1][-1] if PIN else len(w) / SR            # 줄을 다시 녹음해도 장면 길이는 그대로
        if L["spk"] == "sys":
            d -= 0.05                                       # 메아리 꼬리는 자막 길이에서 뺌
        ws = L["tts"].split()
        edges = word_edges(w, ws, d) if not PIN else np.array(PIN[i][1])          # 본 렌더 뒤에는 처음 녹음의 낱말 시각 그대로
        PINS.append([round(t, 4), [round(float(e), 4) for e in edges]])
        for k, x in enumerate(ws):
            words.append(x)
            times.append([round(t + edges[k], 3), round(t + edges[k + 1], 3)])
        if i:                                                # 장면은 말보다 살짝 먼저 바뀜 (짧은 첫마디도 그림이 보이게)
            LEAD[i] = round(min({1: 0.1, 15: 0.1, 40: 0.15, 56: 0.12, 47: 0.2, 50: 0.2}.get(i, 0.5), max(0.0, t - subs[-1]["t1"]) * 0.6 + 0.12), 3)
            times[-len(ws)][0] = round(t - LEAD[i], 3)
        subs.append(dict(i=i, t0=round(t, 3), t1=round(t + d, 3), text=L.get("cap", L["tts"]), spk=L["spk"],
                         we=[round(t + float(e), 3) for e in edges], cctv=False))
        t += len(w) / SR
        if i and subs[i - 1]["t1"] > subs[i]["t0"]:           # 자막이 다음 줄과 겹치지 않게
            subs[i - 1]["t1"] = subs[i]["t0"]
    sf.write(os.path.join(clip, "audio", "vo.wav"), vo, SR, subtype="PCM_16")
    json.dump(PINS, open(os.path.join(clip, "t0_new.json"), "w"))
    json.dump(dict(words=words, times=times, duration=TOTAL), open(os.path.join(clip, "timings.json"), "w"),
              ensure_ascii=False)
    json.dump(dict(words=[], times=[]), open(os.path.join(clip, "captions.json"), "w"))
    json.dump(dict(title=list(TITLE), subs=subs), open(os.path.join(clip, "subs.json"), "w"), ensure_ascii=False, indent=1)
    beats = beat_texts()
    solo_hide(beats)
    early(beats)
    seat_legs(beats)
    map_faces(beats)
    add_talk(beats, times)
    used = {k for b in beats for k in b["place"]}
    for b in beats:                       # 엔진이 avatar 의 height 를 쓰지 않으므로 몸 전체 크기를 직접 맞춤
        t_ = {k: TALLS[k] for k in b["place"] if k in TALLS}
        if t_:
            b["talls"] = {**t_, **b.get("talls", {})}
    json.dump(dict(cast={k: v for k, v in CAST_MAP.items() if k in used}, belly=False, beats=beats), open(os.path.join(clip, "plan.json"), "w"), ensure_ascii=False, indent=1)
    story = os.path.join(clip, "story.py")
    open(story, "w").write("import os, sys\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "
                           "\"..\", \"..\", \"tools\"))\nimport plan_story\nFPS, SEGMENTS, frames_of, build = "
                           "plan_story.load(os.path.dirname(os.path.abspath(__file__)))\n")
    os.environ.get("NOMUSIC") or music_bed(subs, TOTAL, os.path.join(clip, "audio", "music.wav"))
    print(json.dumps(dict(clip=clip, speech=round(speech, 1), gaps=round(sum(gaps), 1), end=round(t, 1), beats=len(beats),
                          cast=len(CAST_MAP))))


if __name__ == "__main__":
    main()
