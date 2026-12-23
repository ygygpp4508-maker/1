# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (28편): "해적왕의 보물 상자".

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- 내레이션: tts.py 줄별 wav 를 감정 태그(쉼/음량)로 이어 붙여 TOTAL 초(2분 45초)로 맞춤
- 게임 시스템 음성(sys): 살짝 겹친 맑은 울림
- 자막: 엔진 자막은 끄고 subs.json 으로 overlay.py 에서 아래 자막 하나 (3편 스타일 테두리)
- 인물: 직접 만든 pk_ 캐릭터 (머릿결 헤어 + 현실감 표정), 넘어짐/눕기 바닥 효과 없음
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



def stroll(who, x, y, pace=0.6, stride=0.7, do="walk"):
    """장면 내내 천천히 걷기 (중간에 멈춰 서지 않게 거리를 넉넉히 둠)."""
    return dict(who=who, do=do, to=[x, y], at=0.0, pace=pace, stride=stride, stop=False)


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

CAST_MAP = {"ma": "pk_maru", "m2": "pk_maru", "mk": "pk_maru_king", "mc": "pk_maru_carry", "gr": "pk_gramp", "gc": "pk_gramp", "gk": "pk_gramp_hat", "ms": "pk_maru_sit", "gs": "pk_gramp_sit",
            "ky": "pk_king_young", "cp": "pk_cap", "c0": "pk_crew0", "c1": "pk_crew1", "c2": "pk_crew2", "wt": "pk_wet", "fr": "pk_friend"}
DECK, GAL, ISLE, BRIDGE, VF, VG = "pk_deck", "pk_galley", "pk_isle", "pk_bridge", "pk_vaultf", "pk_vaultg"
LEG, SUN, MORN, STORM = "pk_deck_legend", "pk_deck_sunset", "pk_deck_morning", "pk_deck_storm"
BBK = "pk_bridge_blue+broken"
GW, BB, VFL, VGL = "pk_galley_warm", "pk_bridge_blue", "pk_vault_front", "pk_vault_gold"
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
HAT_T = 2.5      # 모자가 머리에 앉는 순간 (장면 안 초)
HAT_LOW = {"arms.swing": (62, 62), "arms.raise": (0, 0), "head.nod": 14}
HAT_UP = {"arms.swing": (166, 166), "arms.raise": (0, 0), "head.nod": 0}
HAT_SEAT = {"arms.swing": (160, 160), "arms.raise": (0, 0), "head.nod": 0}
HAT_KEYS = [(1.42, 6.0, 2.75), (1.78, 6.15, 3.95), (2.02, 5.85, 5.05), (2.18, 5.0, 5.5), (2.32, 4.15, 5.45), (HAT_T, 4.0, 4.755)]


def hat_path():
    """모자가 지나가는 길: 가슴 앞 -> 얼굴 앞 -> 머리 위 -> 머리. 한 프레임마다 키를 둠 (Catmull-Rom)."""
    K = HAT_KEYS
    out = [[0.0, 0.0, K[0][1], 0.0, K[0][2]]]
    for f in range(int(round(K[0][0] * 24)), int(round(K[-1][0] * 24)) + 1):
        t = min(max(f / 24, K[0][0]), K[-1][0])
        i = max(j for j in range(len(K) - 1) if K[j][0] <= t + 1e-9)
        p = [K[max(i - 1, 0)], K[i], K[i + 1], K[min(i + 2, len(K) - 1)]]
        u = (t - p[1][0]) / (p[2][0] - p[1][0])
        yz = []
        for c in (1, 2):
            m1 = (p[2][c] - p[0][c]) / (p[2][0] - p[0][0]) * (p[2][0] - p[1][0]) if i else 0.0
            m2 = (p[3][c] - p[1][c]) / (p[3][0] - p[1][0]) * (p[2][0] - p[1][0]) if i + 2 < len(K) else 0.0
            yz.append((2 * u ** 3 - 3 * u ** 2 + 1) * p[1][c] + (u ** 3 - 2 * u ** 2 + u) * m1 + (3 * u ** 2 - 2 * u ** 3) * p[2][c] + (u ** 3 - u ** 2) * m2)
        out.append([round(f / 24, 4), 0.0, round(yz[0], 4), 0.0, round(yz[1], 4)])
    return out


HAT_ON = {"arms.swing": (150, 150), "arms.raise": (-22, -22), "head.nod": 4}
def ramp(who, a, b, at, d=0.0, n=6, step=0.07):
    """자세 a 에서 b 로 천천히: 짧은 자세로 잘게 나눠 팔이 한 번에 튀지 않게. at = "w3" 처럼 낱말 시각."""
    out = []
    for i in range(1, n + 1):
        u = i / n
        u = u * u * (3 - 2 * u)
        p = {k: tuple(x + (y - x) * u for x, y in zip(a.get(k, (0, 0)), v)) if isinstance(v, tuple) else a.get(k, 0) + (v - a.get(k, 0)) * u for k, v in b.items()}
        out.append(pose(who, p, "%s%+.2f" % (at, d + step * (i - 1)) if isinstance(at, str) else round(at + d + step * (i - 1), 3), keep=True))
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
TORCH_UP = {"rarm.swing": 106, "rarm.raise": -16, "larm.swing": 6, "head.nod": -4}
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


def sea(x=0.0, y=-26.0, z=-1.0, **kw):
    return P("pk_ship", x, y, z, **kw)


BEATS = [
    # 1 10년 전, 온 바다를 누비던 해적왕이 사라졌다
    B(DECK, {"ky": [0.0, 5.0, 180]}, look=LEG,
      do=[pose("ky", {"arms.swing": (-10, -10), "arms.raise": (10, 10), "head.nod": -4}, 0.0, keep=True), dict(who="ky", do="hide", at="w5")],
      props=[P("pk_spark", 0.0, 4.0, 1.0, name="sp", show="w5", delay="w5"), mk("cv", 0.0, 5.0, 0.0, 8.0, 9.0)],
      shots=[vshot(0, size=0.50, el=6, fov=56)],
      sfx=loopsfx("pk_sea", 4, 0.4) + [["pk_truth", "w4-0.3", 0.45]]),
    # 2a 내 보물 상자를 제대로 여는 자가,
    B(VF, {}, look=VFL, text="내 보물 상자를 제대로 여는 자가,",
      props=[P("pk_chest", 0.0, 5.0, 0, name="chest"), mk("cv", 0.0, 6.0, 0.0, 7.0, 6.5)],
      shots=[vshot(0, size=0.40, el=8, fov=54)],
      sfx=[["pk_cave", 0.0, 0.35]]),
    # 2b 다음 해적왕이다. 그 말만 남기고
    B(DECK, {"ky": [0.0, 7.0, 0]}, look=LEG, text="다음 해적왕이다. 그 말만 남기고.",
      do=[fc("ky", "proud"), fc("ky", "wink", "w2"), pose("ky", HAT_TIP, "w2", keep=True)],
      props=[P("pk_spark", 0.0, 2.0, 1.0, name="sp")],
      shots=[sh(0, "ky", 0.42, "chest", 6, el=-4, fov=54, move="push", amount=0.1, **W)],
      sfx=[["pk_warm", 0.0, 0.4]]),
    # 3 그런데 보물섬에 다녀온 해적들은, 전부 쫄딱 젖은 빈손이었다
    B(DECK, {"wt": [0.0, 7.0, 0], "c0": [3.6, 4.4, 345], "c1": [-3.6, 4.4, 15]}, look=SUN,
      do=fcs("sulky", "wt") + fcs("calm_sad", "c0", "c1") + [pose("wt", SHRUG, "w5", keep=True), look("c0", 0, 16, "w4"), look("c1", 0, 16, "w4")],
      props=[P("pk_splash", 0.0, 7.0, 0.0, name="spl", show="w4", delay="w4", hide="w4+0.7")],
      shots=[sh(0, ["wt", "c0", "c1"], 0.3, "chest", 0, el=6, fov=54, move="push", amount=0.08, **W)],
      sfx=[["pk_gull", 0.0, 0.35], ["pk_splash", "w4", 0.4], ["pk_comic", "w6", 0.35]]),
    # 4 다녀온 해적: 속았어! 보물 같은 건 없어!
    B(DECK, {"wt": [0.0, 7.0, 0]}, look=SUN,
      do=fcs("angry", "wt") + [pose("wt", SHOUT, 0.0, keep=True), pose("wt", SPREAD, "w1", keep=True)],
      shots=[sh(0, "wt", "medium", "chest", -6, el=0, fov=54, move="push", amount=0.1, **W)],
      sfx=[["pk_sea", 0.0, 0.3]]),
    # 5a 나는 마루. 해적선의 막내다
    B(DECK, {"ma": [0.0, 8.0, 0]}, look=SUN, text="나는 마루. 해적선의 막내다.",
      do=fcs("smile", "ma") + [pose("ma", WAVE_SMALL, "w1", keep=True)],
      shots=[sh(0, "ma", 0.40, "chest", 8, el=0, fov=52, move="push", amount=0.08, **W)],
      sfx=[["pk_sea", 0.0, 0.3], ["pk_gull", 0.6, 0.3]]),
    # 5b 힘도 없고, 제일 느렸다
    B(DECK, {"ma": [0.0, 1.0, 0], "c0": [3.4, 7.6, 0], "c1": [-3.4, 7.2, 0]}, look=SUN, text="힘도 없고, 제일 느렸다.",
      do=[hold("ma", "pk_bucket", 0), pose("ma", BUCKET, 0.0, keep=True), stroll("ma", 0.0, 7.0, 0.5, 0.7, "carry"), fc("ma", "grit"), run("c0", 3.4, 15.0, 0.0, pace=0.7, stride=0.6), run("c1", -3.4, 15.0, 0.0, pace=0.7, stride=0.6)] + fcs("laugh", "c0", "c1"),
      shots=[sh(0, "ma", 0.38, "chest", 0, el=8, fov=54, follow=True, **W)],
      sfx=[["pk_run_wood", 0.0, 0.4], ["pk_bucket", "w2", 0.45]]),
    # 6 선장: 너 같은 느림보는, 절대 해적왕 못 돼!
    B(DECK, {"cp": [-2.2, 6.6, 330], "ma": [2.6, 7.6, 40]}, look=SUN,
      do=[fc("cp", "rage"), pose("cp", POINT, 0.0, keep=True), fc("ma", "worried"), look("ma", 0, 16, "w2"), fc("ma", "calm_sad", "w3")],
      shots=[sh(0, "cp", "medium", "chest", -8, el=-4, fov=54, move="push", amount=0.06, **W), sh("w3", ["cp", "ma"], 0.3, "chest", 0, el=4, fov=52, **W)],
      sfx=[["pk_whoosh", 0.0, 0.35]]),
    # 7a 그래도 내 편이 하나 있었다
    B(GAL, {"ma": [0.0, 7.0, 0]}, look=GW, text="그래도 내 편이 하나 있었다.",
      do=[fc("ma", "calm_sad"), fc("ma", "smile", "w2"), look("ma", 35, 0, "w2")],
      shots=[sh(0, "ma", 0.40, "chest", -8, el=2, fov=52, move="push", amount=0.08, **W)],
      sfx=[["pk_kitchen", 0.0, 0.4]]),
    # 7b 다리를 저는, 요리사 할아버지
    B(GAL, {"gr": [0.0, 6.4, 0]}, look=GW, text="다리를 저는, 요리사 할아버지.",
      do=[hold("gr", "pk_ladle", 0), pose("gr", STAND_MOP, 0.0, keep=True), fc("gr", "smile"), fc("gr", "laugh", "w2"), pose("gr", {"rarm.swing": 100, "rarm.raise": 20, "head.tilt": 6}, "w2", keep=True)],
      shots=[sh(0, "gr", 0.38, "chest", 4, el=4, fov=54, move="push", amount=0.14, **W)],
      sfx=[["pk_kitchen", 0.0, 0.4]]),
    # 8a 나는 매일 무거운 물통을 대신 들고,
    B(DECK, {"ma": [1.5, 3.0, 0], "gr": [-2.7, 0.6, 0]}, look=SUN, text="나는 매일 무거운 물통을 대신 들고,",
      do=[hold("ma", "pk_bucket", 0), pose("ma", BUCKET, 0.0, keep=True), stroll("ma", 1.5, 9.0, 0.5, 0.7, "carry"), stroll("gr", -2.7, 6.6, 0.5, 0.7), fc("ma", "grit"), fc("ma", "smile", "w3"), fc("gr", "smile")],
      shots=[sh(0, ["ma", "gr"], 0.255, "chest", 0, el=6, fov=54, follow=True, **W)],
      sfx=[["pk_bucket", 0.2, 0.45], ["pk_step_stone", 0.0, 0.25]]),
    # 8b 내 빵을 나눠 드렸다
    B(GAL, {"ma": [2.4, 6.6, 35], "gr": [-2.4, 6.4, 325]}, look=GW, text="내 빵을 나눠 드렸다.",
      do=[hold("ma", "pk_bread", 0), pose("ma", LOWOFFER, 0.0, keep=True), pose("ma", OFFER, "w1", keep=True), hold("gr", "pk_bread", "w2"), pose("gr", LOWOFFER, "w2", keep=True), fc("ma", "smile"), fc("gr", "shock"), fc("gr", "smile", "w2")],
      shots=[sh(0, ["ma", "gr"], 0.3, "chest", 0, el=4, fov=52, move="push", amount=0.08, **W)],
      sfx=[["pk_bread", "w1-0.2", 0.5], ["pk_warm", "w2", 0.35]]),
    # 9 할아버지: 마루야. 왜 이 늙은이를 챙기냐
    B(GAL, {"gr": [-2.3, 6.6, 335], "ma": [2.4, 6.6, 30]}, look=GW,
      do=[sitf("gr"), sitf("ma"), fc("gr", "calm_sad"), look("gr", 24, 0, 0.0), fc("ma", "neutral")],
      shots=[sh(0, "gr", 0.36, "chest", -8, el=2, fov=52, move="push", amount=0.08, **W)],
      sfx=[["pk_kitchen", 0.0, 0.3]]),
    # 10 마루: 혼자 뒤에 있으면, 외롭잖아요
    B(GAL, {"ma": [2.3, 6.6, 25], "gr": [-2.4, 6.4, 335]}, look=GW,
      do=[sitf("ma"), sitf("gr"), hold("ma", "pk_bread", 0), pose("ma", {"rarm.swing": 74, "rarm.raise": -30}, 0.0, keep=True), fc("ma", "smile"), look("ma", -20, 0, 0.0), fc("gr", "awe")],
      shots=[sh(0, "ma", 0.32, "chest", 8, el=2, fov=52, move="push", amount=0.08, **W)],
      sfx=[["pk_kitchen", 0.0, 0.3]]),
    # 11 할아버지는, 한참 동안 말이 없었다
    B(GAL, {"gr": [-2.3, 6.6, 345], "ma": [2.4, 6.6, 15]}, look=GW,
      do=[sitf("gr"), sitf("ma"), fc("gr", "calm_sad"), look("gr", 0, 18, "w1"), fc("gr", "teary", "w2"), fc("ma", "smile")],
      shots=[sh(0, ["gr", "ma"], 0.3, "chest", 0, el=6, fov=52, move="push", amount=0.1, **W), sh("w2", "gr", 0.42, "chest", -6, el=2, fov=50, move="push", amount=0.08, **W)],
      sfx=[["pk_kitchen", 0.0, 0.3], ["pk_warm", "w2", 0.35]]),
    # 12a 마침내 보물섬
    B(ISLE, {}, look="pk_isle_day", text="마침내 보물섬.",
      props=[P("pk_ship", 0.6, 6.0, 0.0, name="ship"), mk("cv", 0.0, 0.0, 0.0, 14.0, 14.0)],
      shots=[vshot(0, size=0.55, el=7, fov=56)],
      sfx=[["pk_sea", 0.0, 0.5], ["pk_gull", 0.2, 0.4], ["pk_cheer_bell", 0.0, 0.35]]),
    # 12b 동굴 속엔, 낡은 출렁다리가 있었다
    B(BRIDGE, {"cp": [0.0, 7.0, 180], "c0": [2.2, 9.4, 180], "c1": [-2.2, 9.4, 180]}, look=BB, text="동굴 속엔, 낡은 출렁다리가 있었다.",
      do=[pose("cp", POINT, "w2", keep=True)],
      shots=[sh(0, ["cp", "c0", "c1"], "wide", "chest", 0, el=14, fov=58, move="push", amount=0.1, **W)],
      sfx=[["pk_cave", 0.0, 0.5], ["pk_creak", "w2", 0.5]]),
    # 13 뚝, 뚝. 다리가, 뒤에서부터 무너졌다
    B(BRIDGE, {"cp": [0.0, -2.0, 0], "c0": [1.5, -4.8, 0], "c1": [-1.5, -5.4, 0]}, look=BBK,
      do=[run("cp", 0.0, 9.5, 0.0, pace=0.36, stride=0.62), run("c0", 1.5, 6.7, 0.0, pace=0.36, stride=0.62), run("c1", -1.5, 6.1, 0.0, pace=0.36, stride=0.62)] + fcs("scream", "cp", "c0", "c1"),
      props=[P("pk_bridge_fall", 0.0, 0.0, 0.0, name="fall"), mk("cv", 0.0, 0.0, 0.0, 9.0, 9.0)],
      shots=[vshot(0, size=0.46, el=14, fov=56)],
      sfx=[["pk_snap", 0.0, 0.6], ["pk_snap", "w1", 0.65], ["pk_fall", "w2", 0.55], ["pk_run_wood", 0.0, 0.4]]),
    # 14 선장: 뛰어! 느린 늙은이는 버려!
    B(BRIDGE, {"cp": [0.0, 8.0, 0]}, look=BBK,
      do=[fc("cp", "scream"), pose("cp", SHOVE, 0.0, keep=True), fc("cp", "rage", "w1"), pose("cp", {"rarm.swing": 60, "rarm.raise": 60, "larm.swing": 20, "torso.twist": -14, "head.turn": -16}, "w1", keep=True), pose("cp", FIST, "w3", keep=True)],
      shots=[sh(0, "cp", "medium", "chest", -6, el=-2, fov=54, move="push", amount=0.1, **W)],
      sfx=[["pk_fall", 0.0, 0.35], ["pk_whoosh", "w1", 0.35]]),
    # 15a 보물은 앞에, 할아버지는 뒤에 있었다
    B(BRIDGE, {"ma": [1.6, 8.0, 0], "gr": [-1.4, -2.5, 0]}, look=BBK, text="보물은 앞에, 할아버지는 뒤에 있었다.",
      do=[fc("ma", "worried"), fc("ma", "shock", "w2"), look("ma", 40, 0, "w2"), fc("gr", "pain"), pose("gr", {"torso.pitch": 26, "head.nod": -8, "larm.swing": 50, "rarm.swing": 20}, 0.0, keep=True)],
      shots=[sh(0, "ma", 0.40, "chest", 8, el=0, fov=52, move="push", amount=0.05, **W), sh("w2", ["ma", "gr"], "wide", "chest", 0, el=10, fov=56, move="push", amount=0.1, **W)],
      sfx=[["pk_heart", 0.0, 0.5], ["pk_fall", "w3", 0.3]]),
    # 15b 나는, 뒤로 뛰었다
    B(BRIDGE, {"ma": [0.0, 10.0, 180]}, look=BBK, text="나는, 뒤로 뛰었다.",
      do=[run("ma", 0.0, -3.0, 0.0, pace=0.7, stride=0.6), fc("ma", "determined")],
      shots=[sh(0, "ma", 0.38, "chest", 0, el=12, fov=56, follow=True, **W)],
      sfx=[["pk_run_wood", 0.0, 0.6], ["pk_whoosh", 0.0, 0.4]]),
    # 16 마루: 할아버지! 업혀요!
    B(BRIDGE, {"ma": [2.0, 2.6, 40], "gr": [-2.0, 2.0, 330]}, look=BBK,
      do=[fc("ma", "scream"), pose("ma", OFFER, 0.0, keep=True), fc("ma", "determined", "w1"), fc("gr", "shock")],
      shots=[sh(0, ["ma", "gr"], 0.3, "chest", 0, el=4, fov=52, move="push", amount=0.12, **W)],
      sfx=[["pk_heart", 0.0, 0.45]]),
    # 17 할아버지: 바보야, 나를 업으면, 보물은 못 가진다
    B(BRIDGE, {"gr": [-2.0, 3.0, 340], "ma": [2.2, 3.0, 40]}, look=BBK,
      do=[fc("gr", "worried"), fc("gr", "calm_sad", "w3"), look("gr", 0, 12, "w3"), pose("gr", STOP, 0.0, keep=True), fc("ma", "determined")],
      shots=[sh(0, "gr", "medium", "chest", -8, el=0, fov=52, move="push", amount=0.08, **W)],
      sfx=[["pk_snap", "w2", 0.35]]),
    # 18a 마루: 괜찮아요.
    B(BRIDGE, {"ma": [0.0, 5.0, 10]}, look=BBK, text="괜찮아요.",
      do=[fc("ma", "smile")],
      shots=[sh(0, "ma", 0.46, "chest", 6, el=0, fov=50, move="push", amount=0.08, **W)]),
    # 18b 할아버지가 먼저예요 (업고 달림)
    B(BRIDGE, {"mc": [0.0, -3.0, 0]}, look=BBK, text="할아버지가 먼저예요.",
      do=[pose("mc", CARRY, -1.0, keep=True), dict(who="mc", do="carry", to=[0.0, 12.0], at=0.0, pace=0.62, stride=0.9, arms=(-34, 6), stop=False), fc("mc", "determined")],
      props=[P("pk_bridge_fall", 0.0, 0.0, 0.0, name="fall")],
      shots=[sh(0, "mc", 0.38, "chest", 6, el=8, fov=54, follow=True, **W)],
      sfx=[["pk_run_wood", 0.0, 0.6], ["pk_fall", 0.0, 0.5], ["pk_warm", "w1", 0.4]]),
    # 19 우리는 맨 꼴찌로, 마지막 방에 도착했다
    B(VG, {"ma": [2.3, -9.6, 0], "gr": [-2.3, -10.8, 0]}, look="pk_vault_dark",
      do=[stroll("ma", 2.3, 3.4), stroll("gr", -2.3, 2.2), fc("ma", "awe"), fc("gr", "neutral")],
      shots=[sh(0, ["ma", "gr"], "wide", "chest", 0, el=4, fov=52, follow=True, **W)],
      sfx=[["pk_step_stone", 0.0, 0.5], ["pk_cave", 0.0, 0.35]]),
    # 20 못생긴 돌 병사들 너머에, 해적왕의 상자가 있었다
    B(VF, {}, look=VFL,
      props=[P("pk_chest", 0.0, -14.0, 0, name="chest"), mk("cv", 0.0, 0.0, 0.0, 11.0, 13.0), mk("cz", 0.0, -13.0, 0.0, 8.0, 7.5)],
      shots=[vshot(0, size=0.60, el=6, fov=58), vshot("w4", "cz", size=0.42, el=7, fov=50)],
      sfx=[["pk_cave", 0.0, 0.45], ["pk_truth", "w4-0.3", 0.45]]),
    # 21a 선장이 뚜껑을 열었다
    B(VF, {"cp": [-2.7, 5.0, 305], "c0": [3.7, 1.0, 345]}, look=VFL, text="선장이 뚜껑을 열었다.",
      do=[fc("cp", "excited"), pose("cp", WORK, 0.0, keep=True), pose("cp", {"arms.swing": (100, 100), "arms.raise": (10, 10)}, "w2", keep=True)] + fcs("excited", "c0"),
      props=[P("pk_chest", 1.3, 5.0, 0, name="ch0", hide="w1"), P("pk_chest_open", 1.3, 5.0, 0, name="ch1", show="w1", delay="w1")],
      shots=[sh(0, ["cp", "c0"], 0.3, "chest", 0, el=10, fov=54, move="push", amount=0.08, **W)],
      sfx=[["pk_chest", "w1-0.1", 0.6]]),
    # 21b 안엔, 쪽지 한 장뿐이었다
    B(VF, {}, look=VFL, text="안엔, 쪽지 한 장뿐이었다.",
      props=[P("pk_note_big", 0.0, 5.0, 2.05, name="nt"), mk("cv", 0.0, 5.2, 0.9, 8.6, 6.4)],
      shots=[vshot(0, size=0.37, el=3)],
      sfx=[["pk_paper", 0.0, 0.5], ["pk_sting", "w2", 0.4]]),
    # 22 선장: 뒤를 봐? 감히, 날 놀려!
    B(VF, dict({"cp": [0.0, 6.0, 0]}, c0=[3.8, 3.0, 340], c1=[-3.8, 3.0, 20]), look=VFL,
      do=[hold("cp", "pk_note", 0), pose("cp", STARE, 0.0, keep=True), fc("cp", "suspicious"), fc("cp", "rage", "w2"), pose("cp", dict(FIST, **{"larm.swing": 16, "larm.raise": 14}), "w2", keep=True)] + fcs("shock", "c0", "c1"),
      shots=[sh(0, "cp", 0.36, "chest", -6, el=0, fov=52, move="push", amount=0.05, **W), sh("w2", "cp", 0.38, "chest", -4, el=-4, fov=54, move="push", amount=0.05, **W)],
      sfx=[["pk_comic", "w1", 0.35], ["pk_crumple", "w2", 0.5]]),
    # 23a 선장이 상자를 걷어차자,
    B(VF, {"cp": [-3.4, 4.6, 300]}, look=VFL, text="선장이 상자를 걷어차자,",
      do=[fc("cp", "rage"), pose("cp", {"rleg.swing": -30, "torso.pitch": 8, "arms.swing": (-20, 30)}, 0.0, keep=True), pose("cp", KICK, "w2-0.1", keep=True)],
      props=[P("pk_chest_kick", 1.6, 4.0, 0, name="ch", show=0.0, delay="w2")],
      shots=[sh(0, ["cp", "prop:ch"], "wide", "chest", 0, el=6, fov=54, move="push", amount=0.05, **W)],
      sfx=[["pk_kick", "w2", 0.65]]),
    # 23b 바닥이 열렸다
    B(VF, {"cp": [0.0, 5.2, 0], "c0": [2.7, 2.2, 0], "c1": [-2.7, 2.2, 0]}, look=VFL, text="바닥이 열렸다.",
      do=fcs("shock", "cp", "c0", "c1") + fcs("scream", "cp") + [pose(k, SPREAD, "w1", keep=True) for k in ("cp", "c0", "c1")] + [sink(k, 9.0, "w1+0.25", 0.5) for k in ("cp", "c0", "c1")] + [dict(who=k, do="hide", at="w1+0.8") for k in ("cp", "c0", "c1")],
      props=[P("pk_chest_opened", 0.0, -2.2, 0, name="cho"), P("pk_trap", 0.0, 4.0, 0, name="tr", delay="w1"), mk("cv", 0.0, 4.0, 0.0, 8.8, 9.0)],
      shots=[vshot(0, size=0.50, el=16, fov=56)],
      sfx=[["pk_trap", "w1-0.1", 0.65], ["pk_whoosh", "w1+0.3", 0.45]]),
    # 23c 모두, 바다로 쓸려 갔다
    B(ISLE, {"cp": [0.0, 6.0, 0, 2.3], "c0": [3.2, 4.4, 345, 2.4], "c1": [-3.2, 4.4, 15, 2.4]}, look="pk_isle_day", text="모두, 바다로 쓸려 갔다.",
      do=fcs("dizzy", "c0", "c1") + fcs("rage", "cp") + [pose("cp", CHEER_HAT, "w1", keep=True)],
      props=[P("pk_splash", x, y, 0.0, name="s%d" % k, delay=0.1 * k) for k, (x, y) in enumerate(((0.0, 7.6), (3.2, 5.9), (-3.2, 5.9)))],
      shots=[sh(0, ["cp", "c0", "c1"], 0.3, "chest", 0, el=8, fov=54, move="pull", amount=0.05, **W)],
      sfx=[["pk_slide", 0.0, 0.4], ["pk_splash", 0.05, 0.6], ["pk_splash", 0.3, 0.5], ["pk_comic", "w2", 0.3]]),
    # 24 나는, 구겨진 쪽지를 주워 폈다
    B(VF, {"ma": [0.0, 6.0, 0]}, look=VFL,
      do=[fc("ma", "worried"), pose("ma", {"torso.pitch": 34, "head.nod": -14, "rarm.swing": 60, "larm.swing": 10}, 0.0, keep=True), hold("ma", "pk_note", "w3"), pose("ma", STARE, "w3+0.05", keep=True), fc("ma", "neutral", "w3")],
      props=[P("pk_chest_opened", 0.0, -1.0, 0, name="cho"), P("pk_note_ball", -0.6, 8.0, 0, name="ball", hide="w3")],
      shots=[sh(0, "ma", 0.38, "chest", 6, el=8, fov=52, move="push", amount=0.12, **W)],
      sfx=[["pk_step_stone", 0.0, 0.35], ["pk_paper", "w3-0.3", 0.5]]),
    # 25a 뒤를 봐.
    B(VF, {}, look=VFL, text="뒤를 봐.",
      props=[P("pk_note_big", 0.0, 5.0, 2.05, name="nt"), mk("cv", 0.0, 5.2, 0.9, 8.6, 6.4)],
      shots=[vshot(0, size=0.40, el=3)],
      sfx=[["pk_heart", 0.0, 0.55]]),
    # 25b 나는, 천천히 뒤를 돌아봤다
    B(VF, {"ma": [0.0, 6.0, 180]}, look=VFL, text="나는, 천천히 뒤를 돌아봤다.",
      do=[fc("ma", "worried"), turn("ma", 0, "w1"), fc("ma", "awe", "w3")],
      shots=[sh(0, "ma", 0.40, "chest", 0, el=0, fov=52, move="push", amount=0.1, **W)],
      sfx=[["pk_heart", 0.0, 0.5], ["pk_cave", 0.0, 0.3]]),
    # 26a 거기엔, 할아버지가 서 있었다
    B(VG, {"gr": [0.0, 1.0, 0]}, look="pk_vault_dark", text="거기엔, 할아버지가 서 있었다.",
      do=[fc("gr", "neutral"), fc("gr", "smile", "w2")],
      shots=[sh(0, "gr", 0.38, "chest", 0, el=-2, fov=52, move="push", amount=0.12, **W)],
      sfx=[["pk_truth", 0.0, 0.45]]),
    # 26b 다리도, 절지 않고
    B(VG, {"gr": [0.0, -6.4, 0]}, look="pk_vault_dark", text="다리도, 절지 않고.",
      do=[stroll("gr", 0.0, 3.1, 0.75, 0.75), fc("gr", "smile")],
      shots=[sh(0, "gr", 0.38, "chest", 0, el=2, fov=52, follow=True, **W)],
      sfx=[["pk_step_stone", 0.0, 0.6]]),
    # 27a 할아버지가 횃불을 들었다
    B(VG, {"gr": [0.0, 4.0, 0]}, look="pk_vault_dark", text="할아버지가 횃불을 들었다.",
      do=[hold("gr", "pk_torch", 0), pose("gr", STAND_MOP, 0.0, keep=True), pose("gr", TORCH_UP, "w1", keep=True), fc("gr", "smug")],
      shots=[sh(0, "gr", 0.33, "chest", 6, el=-2, fov=54, move="pull", amount=0.05, **W)],
      sfx=[["pk_torch", "w1", 0.6]]),
    # 27b 돌 병사들의 등이, 전부 황금이었다
    B(VG, {"gr": [0.0, -3.0, 0]}, look=VGL, text="돌 병사들의 등이, 전부 황금이었다.",
      do=[hold("gr", "pk_torch", 0), pose("gr", TORCH_UP, 0.0, keep=True), fc("gr", "smile")],
      props=[P("pk_spark", 0.0, -6.0, 1.0, name="sp"), mk("cv", 0.0, 0.0, 0.0, 11.0, 13.0)],
      shots=[vshot(0, size=0.55, el=5, fov=58)],
      sfx=[["pk_gold", 0.0, 0.65]]),
    # 28a 그리고 할아버지는, 낡은 모자를 꺼내 썼다
    # 두 손에 든 모자를 얼굴 앞으로 올려 머리 위로 넘긴 뒤 내려 쓴다. 옷은 요리사 옷 그대로. 모자 소품과 머리에 쓴 모자는 같은 메시라 이어짐
    B(VG, {"gc": [0.0, 4.0, 0], "gk": [0.0, 4.0, 0]}, look=VGL, text="그리고 할아버지는, 낡은 모자를 꺼내 썼다.",
      do=[dict(who="gk", do="hide", at=-1.0), pose("gc", HAT_LOW, 0.0, keep=True), *ramp("gc", HAT_LOW, HAT_UP, 1.42, n=17, step=1 / 24),
          pose("gk", HAT_SEAT, 0.0, keep=True), dict(who="gc", do="hide", at=HAT_T), dict(who="gk", do="show", at=HAT_T),
          *ramp("gk", HAT_SEAT, {"arms.swing": (4, 4), "arms.raise": (6, 6), "head.nod": -4}, HAT_T + 0.14, n=9, step=1 / 24)] + fcs("calm_sad", "gc") + fcs("smug", "gk"),
      props=[P("pk_hat_big", 0.0, 6.0, 2.75, name="hat40", scale=2.93 / 6.0, path=hat_path(), hide=HAT_T)],
      shots=[sh(0, "gk", 0.36, "chest", 0, el=0, fov=52, move="push", amount=0.08, **W)],
      sfx=[["pk_hat", "w5-0.15", 0.6]]),
    # 28b 해적왕의 모자였다
    B(VG, {"gk": [0.0, 3.0, 0]}, look=VGL, text="해적왕의 모자였다.",
      do=[fc("gk", "proud"), pose("gk", ARMS_X, 0.0, keep=True)],
      props=[P("pk_spark", 0.0, -5.0, 1.0, name="sp")],
      shots=[sh(0, "gk", 0.38, "chest", 0, el=-6, fov=56, move="push", amount=0.1, **W)],
      sfx=[["pk_gold", 0.0, 0.5]]),
    # 29 마루: 할아버지가, 해적왕이었어요?
    B(VF, {"ma": [0.0, 6.0, 0]}, look=VFL,
      do=[fc("ma", "awe"), pose("ma", GUARD, 0.0, keep=True), *ramp("ma", GUARD, {"arms.swing": (16, 16), "arms.raise": (6, 6), "torso.pitch": 0}, "w1", 0.3), fc("ma", "shock", "w1")],
      shots=[sh(0, "ma", 0.42, "chest", 6, el=0, fov=52, move="push", amount=0.1, **W)],
      sfx=[["pk_cave", 0.0, 0.25]]),
    # 30 할아버지: 나도 옛날엔, 앞만 보고 달렸다
    B(DECK, {"ky": [0.0, 6.0, 0], "gk": [0.0, -40.0, 0]}, look=STORM, mute=True,
      do=[fc("ky", "determined"), pose("ky", POINT, 0.0, keep=True)],
      props=[P("pk_rain", 0.0, 0.0, 0, name="rain")],
      shots=[sh(0, "ky", 0.38, "chest", 8, el=-4, fov=56, move="push", amount=0.12, **W)],
      sfx=[["pk_storm", 0.0, 0.45]]),
    # 31a 폭풍 치던 밤, 뒤처진 친구가 나를 불렀지
    B(DECK, {"fr": [2.6, 0.0, 6]}, look=STORM, text="폭풍 치던 밤, 뒤처진 친구가 나를 불렀지.",
      do=[fc("fr", "fear"), pose("fr", {"rarm.swing": 95, "rarm.raise": 10, "torso.pitch": 14, "larm.swing": 30}, 0.0, keep=True), fc("fr", "scream", "w3")],
      props=[P("pk_rain", 0.0, -3.0, 0, name="rain")],
      shots=[sh(0, "fr", 0.38, "chest", 0, el=8, fov=54, move="push", amount=0.14, **W)],
      sfx=[["pk_storm", 0.0, 0.45], ["pk_thunder", "w2", 0.45]]),
    # 31b 나는, 돌아보지 않았다
    B(DECK, {"ky": [1.4, 8.0, 0], "fr": [-2.6, -3.0, 0]}, look=STORM, text="나는, 돌아보지 않았다.",
      do=[fc("ky", "cold"), fc("ky", "calm_sad", "w1"), look("ky", 0, 14, "w1"), fc("fr", "cry"), pose("fr", {"rarm.swing": 95, "rarm.raise": 10, "torso.pitch": 14}, 0.0, keep=True)],
      props=[P("pk_rain", 0.0, -6.0, 0, name="rain")],
      shots=[sh(0, ["ky", "fr"], "wide", "chest", 0, el=4, fov=54, move="push", amount=0.08, **W)],
      sfx=[["pk_storm", 0.0, 0.45]]),
    # 32a 금은 산더미인데,
    B(VG, {"gk": [0.0, 3.0, 0]}, look=VGL, text="금은 산더미인데,",
      do=[fc("gk", "calm_sad"), look("gk", 26, 0, 0.0)],
      shots=[sh(0, "gk", 0.38, "chest", 4, el=2, fov=54, move="push", amount=0.08, **W)]),
    # 32b 같이 웃을 친구가 없더구나
    B(VG, {"gk": [0.0, 4.0, 0]}, look=VGL, text="같이 웃을 친구가 없더구나.",
      do=[fc("gk", "calm_sad"), look("gk", 0, 14, "w1"), fc("gk", "teary", "w2")],
      shots=[sh(0, "gk", 0.44, "chest", -6, el=2, fov=50, move="push", amount=0.08, **W)]),
    # 33 그래서 해적왕은, 다리를 저는 요리사인 척, 맨 뒤에서 걸었다
    B(DECK, {"gr": [0.0, -1.0, 0], "c0": [2.6, 3.2, 0], "c1": [-2.6, 3.8, 0], "cp": [0.0, 5.0, 0]}, look=SUN,
      do=[stroll("gr", 0.0, 10.0, 0.45, 0.5), stroll("c0", 2.6, 13.2, 0.45, 0.5), stroll("c1", -2.6, 13.8, 0.45, 0.5), stroll("cp", 0.0, 15.0, 0.45, 0.5), fc("gr", "neutral"), fc("cp", "smug"), fc("gr", "calm_sad", "w5")] + fcs("neutral", "c0", "c1"),
      shots=[sh(0, ["gr", "c0", "c1"], "wide", "chest", 0, el=15, fov=56, follow=True, **W), sh("w4", "gr", "medium", "chest", 6, el=2, fov=52, follow=True, **W)],
      sfx=[["pk_sea", 0.0, 0.35], ["pk_run_wood", 0.0, 0.2]]),
    # 34 누가 돌아봐 주는지, 10년을 기다리면서
    B(DECK, {"gr": [0.0, 5.0, 0]}, look=LEG,
      do=[sitf("gr"), fc("gr", "calm_sad"), look("gr", 0, -14, "w2")],
      shots=[sh(0, "gr", 0.38, "chest", -8, el=6, fov=54, move="push", amount=0.12, **W)],
      sfx=[["pk_sea", 0.0, 0.35]]),
    # 35a 할아버지: 배를 99척이나 탔다
    B(VG, {"gk": [-2.0, 4.0, 335], "ma": [2.4, 4.6, 30]}, look=VGL, text="배를 아흔아홉 척이나 탔다.",
      do=[fc("gk", "calm_sad"), look("gk", 18, 6, 0.0), fc("ma", "worried")],
      shots=[sh(0, ["gk", "ma"], 0.3, "chest", 0, el=4, fov=52, move="push", amount=0.06, **W)]),
    # 35b 돌아와 준 건, 너 하나였다
    B(VG, {"gk": [-2.0, 4.0, 340], "ma": [2.4, 4.6, 30]}, look=VGL, text="돌아와 준 건, 너 하나였다.",
      do=[fc("gk", "tearsmile"), pose("gk", OFFER, "w2", keep=True), fc("ma", "awe")],
      shots=[sh(0, "gk", 0.42, "chest", -8, el=0, fov=50, move="push", amount=0.08, **W)],
      sfx=[["pk_warm", "w2", 0.4]]),
    # 36 마루: 저는 힘도 없고, 제일 느린데요
    B(VF, {"ma": [0.0, 6.0, 8]}, look=VFL,
      do=[fc("ma", "calm_sad"), look("ma", 0, 16, "w1"), pose("ma", HANDS_LOOK, "w1", keep=True), fc("ma", "teary", "w3")],
      shots=[sh(0, "ma", 0.42, "chest", 6, el=2, fov=52, move="push", amount=0.08, **W)]),
    # 37 할아버지: 느리니까, 뒤처진 사람이 보이는 거다
    B(VG, {"gk": [-2.0, 4.0, 340], "ma": [2.4, 4.6, 30]}, look=VGL,
      do=[fc("gk", "smile"), look("gk", 18, 4, 0.0), fc("ma", "teary"), fc("ma", "awe", "w2")],
      shots=[sh(0, "gk", 0.40, "chest", -8, el=0, fov=52, move="push", amount=0.05, **W), sh("w2", ["gk", "ma"], 0.3, "chest", 0, el=4, fov=52, move="push", amount=0.05, **W)],
      sfx=[["pk_warm", "w2", 0.45]]),
    # 38a 할아버지는 무릎을 꿇고,
    B(VG, {"gc": [-2.7, 4.0, 315, KNEELZ], "ma": [2.9, 4.0, 45]}, look=VGL, text="할아버지는 무릎을 꿇고,",
      do=[hold("gc", "pk_hat", 0), pose("gc", LOWOFFER, 0.0, keep=True), fc("gc", "smile"), fc("ma", "shock"), look("ma", 0, 10, 0.0)],
      shots=[sh(0, ["gc", "ma"], 0.3, "high", 0, el=4, fov=50, move="push", amount=0.06, **W)],
      sfx=[["pk_step_stone", 0.0, 0.3]]),
    # 38b 내 머리에 모자를 씌워 줬다
    B(VG, {"gc": [-2.7, 4.0, 315, KNEELZ], "ma": [2.9, 4.0, 45], "mk": [2.6, 4.0, 10]}, look=VGL, text="내 머리에 모자를 씌워 줬다.",
      do=[dict(who="mk", do="hide", at=-1.0), dict(who="ma", do="hide", at="w2"), dict(who="mk", do="show", at="w2"), dict(hold("gc", "pk_hat", 0, "w2"), arm="down"), pose("gc", LOWOFFER, 0.0, keep=True),
          *lift("gc", 0.1), fc("gc", "smile"), fc("ma", "shock"), look("ma", 0, 10, 0.0), fc("mk", "awe"), fc("mk", "teary", "w3")],
      shots=[sh(0, ["gc", "ma"], 0.3, "high", 0, el=4, fov=50, move="push", amount=0.05, **W), sh("w2", "mk", 0.42, "chest", 6, el=0, fov=52, move="push", amount=0.05, **W)],
      sfx=[["pk_hat", "w2-0.15", 0.6], ["pk_gold", "w2", 0.4]]),
    # 39 할아버지: 마루야. 네가, 다음 해적왕이다
    B(VG, {"gc": [-2.0, 4.0, 335], "mk": [2.3, 4.6, 25]}, look=VGL,
      do=[fc("gc", "smile"), look("gc", 18, 4, 0.0), fc("gc", "proud", "w1"), fc("mk", "teary"), pose("gc", {"larm.swing": 56, "larm.raise": 10}, "w1", keep=True)],
      props=[P("pk_spark", 0.0, -5.0, 1.0, name="sp")],
      shots=[sh(0, "gc", 0.40, "chest", -8, el=0, fov=52, move="push", amount=0.05, **W), sh("w1", ["gc", "mk"], 0.3, "chest", 0, el=2, fov=52, move="push", amount=0.08, **W)],
      sfx=[["pk_gold", "w2", 0.45]]),
    # 40 쪽지 뒷면엔, 한 줄이 더 있었다
    B(VG, {"mk": [0.0, 4.0, 0]}, look=VGL,
      do=[hold("mk", "pk_note", 0), pose("mk", STARE, 0.0, keep=True), fc("mk", "neutral"), fc("mk", "awe", "w3")],
      shots=[sh(0, "mk", 0.40, "chest", 6, el=2, fov=52, move="push", amount=0.1, **W)],
      sfx=[["pk_paper", 0.0, 0.5]]),
    # 41 할아버지: 돌아봐 줘서, 고맙다
    B(VG, {}, look=VGL,
      props=[P("pk_note_back", 0.0, 5.0, 2.05, name="nt"), mk("cv", 0.0, 5.2, 0.9, 8.6, 6.4)],
      shots=[vshot(0, size=0.38, el=3)],
      sfx=[["pk_warm", 0.2, 0.4]]),
    # 42 나는 할아버지를 안고, 한참을 울었다
    B(VG, {"mk": [1.3, 4.0, 60], "gc": [-1.3, 4.0, 300]}, look=VGL,
      do=[pose("mk", {"arms.swing": (58, 58), "arms.raise": (26, 26), "head.nod": 8}, 0.0, keep=True), pose("gc", {"arms.swing": (84, 84), "arms.raise": (22, 22), "head.nod": 12}, 0.0, keep=True), fc("mk", "cry"), fc("gc", "tearsmile")],
      props=[P("pk_spark", 0.0, -5.0, 1.0, name="sp")],
      shots=[sh(0, ["mk", "gc"], 0.34, "chest", 0, el=2, fov=50, move="push", amount=0.1, **W)],
      sfx=[["pk_warm", 0.2, 0.4]]),
    # 43 할아버지: 가거라. 이제, 네 배다
    B(DECK, {"gr": [-2.3, 6.0, 340], "mk": [2.3, 6.4, 20]}, look=MORN,
      do=[fc("gr", "smile"), *ramp("gr", {}, {"rarm.swing": 80, "rarm.raise": 30}, "w1"), fc("mk", "awe")],
      shots=[sh(0, ["gr", "mk"], 0.3, "chest", 0, el=4, fov=52, move="push", amount=0.08, **W)],
      sfx=[["pk_sea", 0.0, 0.4], ["pk_gull", 0.3, 0.35]]),
    # 44 마루: 같이 가요. 이번엔, 제 옆자리예요
    B(DECK, {"mk": [2.0, 6.4, 15], "gr": [-2.2, 6.0, 340]}, look=MORN,
      do=[fc("mk", "smile"), fc("mk", "laugh", "w3"), pose("mk", {"larm.swing": 10, "rarm.swing": 62, "rarm.raise": 6}, "w2", keep=True), fc("gr", "awe"), fc("gr", "tearsmile", "w3")],
      shots=[sh(0, "mk", 0.40, "chest", 8, el=0, fov=52, move="push", amount=0.05, **W), sh("w2", ["mk", "gr"], 0.3, "chest", 0, el=2, fov=52, move="push", amount=0.08, **W)],
      sfx=[["pk_warm", "w3", 0.45]]),
    # 45 나는 세상에서 제일 느린 해적왕이다
    B(DECK, {"mk": [0.0, 8.0, 0]}, look=MORN,
      do=[fc("mk", "proud"), pose("mk", ARMS_X, 0.0, keep=True), fc("mk", "wink", "w3")],
      shots=[sh(0, "mk", "medium", "chest", 6, el=-4, fov=54, move="push", amount=0.08, **W)],
      sfx=[["pk_cheer_bell", 0.0, 0.4]]),
    # 46 하지만 내 배에선, 아무도 뒤처지지 않는다
    B(DECK, {"mk": [2.4, 6.6, 0], "gr": [-2.4, 6.6, 0], "cp": [0.0, 1.2, 0], "c0": [6.0, 1.6, 0], "c1": [-6.0, 1.6, 0]}, look=MORN,
      do=[fc("mk", "laugh"), fc("gr", "laugh"), fc("cp", "flustered"), hold("cp", "pk_bucket", 0), pose("cp", BUCKET, 0.0, keep=True), *ramp("mk", {}, {"rarm.swing": 14, "rarm.raise": 108, "larm.raise": 8, "head.nod": -6}, "w3"), *ramp("c0", {}, {"rarm.swing": 24, "rarm.raise": 46, "larm.swing": 24, "larm.raise": 46, "head.nod": -4}, "w4"), *ramp("c1", {}, SIDE_UP, "w4", 0.1)] + fcs("cheer", "c0", "c1"),
      shots=[sh(0, ["mk", "gr"], 0.255, "chest", 0, el=14, fov=56, move="pull", amount=0.05, **W)],
      sfx=[["pk_sea", 0.0, 0.4], ["pk_cheer_bell", "w3", 0.45], ["pk_warm", "w4", 0.45]]),
]


# ------------------------------------------------------------------ 음악·목소리
MUSIC_DIR = "/mnt/project-files/28편_해적왕의_보물_상자/music/"
MUSIC = [(0, "1_해적왕의전설_mystic_harp.wav", 0.0, 0.0), (4, "2_느린막내_guitar_violin.wav", 0.0, -1.0), (11, "3_무너지는다리_suspense_strings.wav", 15.0, 0.0),
         (18, "4_뒤를봐_mysterious_harp.wav", 0.0, -1.0), (28, "5_돌아보지않았다_piano_violin.wav", 8.0, 0.0), (37, "6_다음해적왕_orchestra.wav", 0.0, 0.0)]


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



# ------------------------------------------------------------------ 표정: 새 표정 세트 rb_ (make_faces_rb.py) -> pk_<인물>_<표정>
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine_ext"))
from make_faces_rb import talk  # noqa: E402

WHO = {"ma": "maru", "m2": "maru", "mk": "maru", "mc": "maru", "gr": "gramp", "gc": "gramp", "gk": "gramp", "cp": "cap"}
SPK = {"maru": ("ma", "mk", "mc", "m2"), "gramp": ("gr", "gc", "gk"), "cap": ("cp",), "pir": ("wt",)}
TALK = True          # 말하는 입 움직임 끄기: False


def map_faces(beats):
    for b in beats:
        for d in b["do"]:
            if "face" in d and not d["face"].startswith("pk_"):
                d["face"] = "pk_%s_%s" % (WHO.get(d["who"], "extra"), d["face"])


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
        end = tt[-1][1] - 0.40 - base                      # 줄 끝 0.35초 여유 동안은 입을 다묾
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
                d["pose"] = p


def sit_cast(b):
    """앉은 장면의 마루·할아버지는 바지 윗단을 올린 옷으로 바꿈."""
    if not any(a.get("do") == "sit" for a in b["do"]):
        return b
    return json.loads(json.dumps(b, ensure_ascii=False).replace('"ma"', '"ms"').replace('"gr"', '"gs"'))


def beat_texts():
    """장면마다 읽는 글: text 가 있는 장면들은 한 줄을 나눠 가짐 (합치면 그 줄과 같아야 함)."""
    out, k = [], 0
    for ln in LINES:
        want, got = ln["tts"].split(), []
        while len(got) < len(want):
            b = BEATS[k]
            t = b.get("text", ln["tts"])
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


def main():
    eng, vdir = sys.argv[1], sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else "pirate_chest"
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
    add_talk(beats, times)
    beats = [sit_cast(b) for b in beats]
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
