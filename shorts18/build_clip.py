# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (18편): "사형수 100명이 풀섬에 보내졌다".

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- 내레이션: tts.py 줄별 wav 를 감정 태그(쉼/음량)로 이어 붙여 TOTAL 초(2분 45초)로 맞춤
- 게임 시스템 음성(sys): 살짝 겹친 맑은 울림
- 자막: 엔진 자막은 끄고 subs.json 으로 overlay.py 에서 아래 자막 하나 (3편 스타일 테두리)
- 인물: 직접 만든 gm_ 캐릭터 (머릿결 헤어 + 현실감 표정), 넘어짐/눕기 바닥 효과 없음
- 음악: 10편부터 장면마다 곡을 바꿈 (CC0 곡 6개, 줄 번호에서 1.5초 겹치며 넘어감)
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


CAST_MAP = {"ry": "gr_ryu", "jn": "gr_jin", "ja": "gr_jin_ankle", "jg": "gr_jin_grass", "sh": "gr_soha", "of": "gr_officer",
            "p0": "gr_pris0", "p1": "gr_pris1", "p2": "gr_pris2", "p3": "gr_pris3", "p4": "gr_pris4", "p5": "gr_pris5",
            "g0": "gr_grassman", "g1": "gr_grassman_crouch"}
COURT, ISLAND, GRAVE, HEART, SHORE = "gr_court", "gr_island", "gr_grave", "gr_heart", "gr_shore"
W = dict(world_az=True)
ROCK = (6.0, -6.0)             # 풀섬 평평한 바위 (윗면 2.2)
SEED = (0.0, -9.5, 0.8)        # 고목 뿌리 사이 씨앗 자리
BEAST = (0.0, -3.0)            # 풀 짐승 자리 (+y 를 봄)
CRACK = (-6.0, -2.0, 1.2)      # 해안 바위 틈
ROW = [-7.5, -4.5, -1.5, 1.5, 4.5, 7.5]


def grow(prop, x, y, z, at, yaw=0.0, dur=0.9, name=None, s1=1.0):
    """풀이 자라 오름: 크기 0.05 -> s1 (path scale)."""
    return P(prop, x, y, z, name=name or prop, yaw=yaw,
             path=[[at, x, y, yaw, z, 0.0, 0.05], [at + "+%.2f" % dur if isinstance(at, str) else at + dur, x, y, yaw, z, 0.0, s1]])


def swap(a, b, at):
    """a 를 감추고 같은 자리의 b 를 보여 줌 (풀이 덮인 모습 등)."""
    return [dict(who=a, do="hide", at=at), dict(who=b, do="show", at=at)]


BEATS = [
    # 0 사형수 100명이 풀섬으로 보내졌다 (처형장: 줄 선 사형수들을 감독관 뒤에서, 숫자판 100)
    B(COURT, dict({"p%d" % k: [ROW[k], 2.0, 180] for k in range(6)}, ry=[-3.0, 4.6, 180], jn=[0.0, 4.6, 180], sh=[3.0, 4.6, 180],
                  of=[0.0, -5.5, 0]), look="gr_court",
      do=[fc("ry", "worried"), fc("jn", "cold"), fc("sh", "cold"), fc("of", "cold")] + [fc("p%d" % k, "worried") for k in range(6)],
      props=[P("counter_100", 0.0, 6.0, 8.5, name="count", yaw=0, show="w1")],
      shots=[sh(0, ["p0", "p5", "ry", "sh"], "wide", "high", 180, el=26, fov=66, move="push", amount=0.15, **W)],
      sfx=[["gr_gong", 0.05, 0.6], ["gr_chain", "w1", 0.4]]),
    # 1 그리고 섬에서 돌아온 건, 단 1명이었다 (안개 바다 위 배 한 척이 홀로)
    B(SHORE, {}, look="gr_fog",
      props=[P("boat", 6.0, 14.0, 0, name="boat", yaw=90, path=[[0.0, 10.0, 12.0, 90], ["w5", 2.0, 12.0, 90]])],
      shots=[sh(0, "prop:boat", 1.2, "chest", 0, el=6, fov=56, move="push", amount=0.1, **W)],
      sfx=[["gr_wave", 0.0, 0.5], ["gr_boat_creak", "w2", 0.4], ["gr_sting", "w4", 0.4]]),
    # 2 나는 류. 궁궐의 정원사였다 (회상: 풀 덤불을 다듬는 류)
    B(COURT, {"ry": [-2.0, 0.0, 300]}, look="gr_dawn",
      do=[fc("ry", "smile"), pose("ry", WORK, 0.2, keep=True), fc("ry", "proud", "w2")],
      props=[P("grass_tuft", 0.2, -0.6, 0, name="t1", size="M"), P("grass_tuft", 1.6, 1.2, 0, name="t2", size="S"),
             P("plum_tree", 3.0, -3.0, 0, name="plum")],
      shots=[sh(0, "ry", "medium", "chest", 20, el=4, fov=52, move="push", amount=0.15)]),
    # 3 왕의 매화나무를 죽였다는 누명을 쓰고, 사형수가 됐다
    B(COURT, {"ry": [-2.0, 1.0, 330], "of": [3.0, 3.5, 120]}, look="gr_court",
      do=[fc("ry", "shock"), pose("ry", SCARED, "w1"), fc("of", "cold"), pose("of", POINT, 0.3), fc("ry", "teary", "w5")],
      props=[P("plum_tree_dead", 2.0, -3.0, 0, name="plum")],
      shots=[sh(0, "prop:plum", 1.0, "chest", 20, el=8, fov=56, **W), sh("w3", "ry", "close", "chest", 10, el=2, fov=44, move="push", amount=0.2)],
      sfx=[["gr_chain", "w5", 0.5]]),
    # 4 감독관: 섬 한가운데의 천년 씨앗을 가져오는 자. 모든 죄를 사면한다
    B(COURT, dict({"p%d" % k: [ROW[k], 2.0, 180] for k in range(6)}, ry=[-3.0, 4.6, 180], jn=[0.0, 4.6, 180], sh=[3.0, 4.6, 180],
                  of=[0.0, -5.5, 0]), look="gr_court",
      do=[hold("of", "scroll_decree", 0), pose("of", HOLD_UP, 0.1, keep=True), fc("of", "cold"), fc("ry", "worried"), fc("jn", "smug", "w5"),
          fc("sh", "determined", "w5")],
      shots=[sh(0, "of", "medium", "chest", 0, el=-6, fov=50, move="push", amount=0.15),
             sh("w5", ["ry", "jn", "sh"], "medium", "chest", 180, el=4, fov=56, **W)],
      sfx=[["gr_gong", "w5", 0.5]]),
    # 5 그렇게 우리는, 안개 너머의 섬에 내던져졌다 (물가에서 해안으로 걸어 올라옴)
    B(SHORE, {"ry": [-2.0, 7.6, 180], "jn": [1.5, 8.0, 180], "sh": [-5.0, 8.4, 180], "p0": [4.0, 8.6, 180], "p1": [-8.0, 8.8, 180],
              "p2": [6.5, 8.8, 180]}, look="gr_fog",
      do=[walk("ry", -2.0, 2.0, 0.1), walk("jn", 1.5, 2.6, 0.2), walk("sh", -5.0, 3.0, 0.3), walk("p0", 4.0, 3.2, 0.2),
          walk("p1", -8.0, 3.4, 0.4), walk("p2", 6.5, 3.6, 0.3), fc("ry", "worried"), fc("jn", "cold"), fc("sh", "cold")],
      props=[P("boat", 6.0, 14.0, 0, name="boat", yaw=90, path=[[0.0, 6.0, 14.0, 90], ["w4", 12.0, 16.0, 70]])],
      shots=[sh(0, ["ry", "jn", "sh"], "wide", "chest", 0, el=8, fov=60, move="pull", amount=0.15)],
      sfx=[["gr_wave", 0.0, 0.5], ["gr_footstep_grass", 0.6, 0.3]]),
    # 6 섬은 숨이 멎을 만큼 아름다웠다. 온 땅이 눈부신 초록 풀로 덮여 있었다 (뒤에서 섬 전경, 그리고 류 얼굴)
    B(ISLAND, {"ry": [-2.0, 10.0, 180], "jn": [1.0, 10.6, 180], "sh": [-4.6, 10.8, 180]}, look="gr_meadow",
      do=[fc("ry", "awe"), fc("jn", "awe"), fc("sh", "awe"), dict(who="ry", do="look", turn=-20, at="w3")],
      shots=[sh(0, ["ry", "jn", "sh"], "wide", "high", 180, el=18, fov=68, move="push", amount=0.2),
             sh("w5", "ry", "close", "chest", 10, el=2, fov=44)],
      sfx=[["gr_wind", 0.0, 0.4], ["gr_wind", 3.0, 0.35]]),
    # 7 진: 이게 지옥이라고? 천국이잖아
    B(ISLAND, {"jn": [-2.0, 2.0, 20], "ry": [2.0, 3.2, 300]}, look="gr_meadow",
      do=[fc("jn", "laugh"), pose("jn", CHEER, "w1"), fc("ry", "worried")],
      shots=[sh(0, "jn", "medium", "chest", 0, el=-4, fov=50, move="push", amount=0.15)],
      sfx=[["gr_wind", 0.0, 0.3]]),
    # 8 덩치 큰 사형수 진이, 웃으며 풀밭에 털썩 주저앉았다
    B(ISLAND, {"jn": [-2.0, 2.0, 20], "ry": [2.0, 3.4, 300], "sh": [-5.6, 4.0, 40]}, look="gr_meadow",
      do=[fc("jn", "laugh"), dict(who="jn", do="sit", on="floor", at="w3"), fc("ry", "worried"), fc("sh", "cold")],
      shots=[sh(0, "jn", "wide", "chest", 15, el=8, fov=56)],
      sfx=[["gr_footstep_grass", "w4", 0.5]]),
    # 9 그리고 10초 뒤, 그의 발목을 풀이 감아 오르기 시작했다 (발목 풀이 자라 오름)
    B(ISLAND, {"jn": [-2.0, 2.0, 20], "ja": [-2.0, 2.0, 20]}, look="gr_meadow",
      do=[dict(who="jn", do="sit", on="floor", at=0), dict(who="ja", do="sit", on="floor", at=0), fc("jn", "smile"),
          fc("ja", "worried", "w3")] + swap("jn", "ja", "w3"),
      props=[grow("grass_tuft", -2.6, 3.4, 0, "w3", name="gt1", s1=0.8), grow("grass_tuft", -1.2, 3.6, 0, "w3+0.3", name="gt2", s1=0.6)],
      shots=[sh(0, "jn", "medium", "chest", 10, el=6, fov=50), sh("w3", "ja", "close", "ground", 10, el=14, fov=46, move="push", amount=0.2)],
      sfx=[["gr_grass_creep", "w3", 0.6], ["gr_heartbeat", "w5", 0.4]]),
    # 10 진: 뭐야, 이거 안 떨어져!
    B(ISLAND, {"ja": [-2.0, 2.0, 20]}, look="gr_meadow",
      do=[dict(who="ja", do="sit", on="floor", at=0), fc("ja", "fear"), pose("ja", SCARED, 0.2)],
      props=[P("grass_tuft", -2.6, 3.4, 0, name="gt1", scale=0.8)],
      shots=[sh(0, "ja", "close", "chest", 0, el=2, fov=44, move="push", amount=0.15)],
      sfx=[["gr_grass_creep", 0.2, 0.5]]),
    # 11 나는 그의 팔을 잡아 일으켰다. 움직이자, 풀은 힘없이 끊어졌다
    B(ISLAND, {"ja": [-2.0, 2.0, 20], "jn": [-2.0, 2.0, 20], "ry": [0.4, 2.6, 290]}, look="gr_meadow",
      do=[dict(who="ja", do="sit", on="floor", at=0), dict(who="ry", do="help_up", target="ja", at="w1"), fc("ry", "determined"),
          fc("ja", "fear"), fc("jn", "shock")] + swap("ja", "jn", "w4"),
      props=[P("grass_tuft", -2.6, 3.4, 0, name="gt1", scale=0.8, hide="w4")],
      shots=[sh(0, ["ry", "ja"], "medium", "chest", 20, el=6, fov=54)],
      sfx=[["gr_grass_snap", "w4", 0.6]]),
    # 12 류: 멈추지 마요. 이 섬에선, 멈추면 풀이 됩니다
    B(ISLAND, {"ry": [0.4, 2.6, 330], "jn": [-2.0, 2.0, 60]}, look="gr_meadow",
      do=[fc("ry", "determined"), pose("ry", STOP, 0.2), fc("jn", "shock")],
      shots=[sh(0, "ry", "close", "chest", 0, el=0, fov=44, move="push", amount=0.15)]),
    # 13 정원사는 안다. 풀은, 가만히 있는 곳에 뿌리를 내린다 (풀을 쓰다듬는 손)
    B(ISLAND, {"ry": [0.0, 0.0, 0]}, look="gr_meadow",
      do=[pose("ry", KNEEL, 0, keep=True), fc("ry", "calm_sad")],
      props=[P("grass_tuft", 0.0, 1.4, 0, name="gt", size="M")],
      shots=[sh(0, "ry", "close", "high", 20, el=20, fov=44, move="push", amount=0.15)]),
    # 14 사형수들은 흩어져 걷기 시작했다. 하지만 밤이 되자, 문제가 생겼다
    B(ISLAND, {"p0": [-6.0, 8.0, 180], "p1": [-2.0, 9.0, 180], "p2": [3.0, 8.4, 180], "p3": [7.0, 9.2, 180], "ry": [0.5, 6.0, 180],
               "sh": [-3.0, 6.4, 180]}, look="gr_night",
      do=[walk("p0", -10.0, -4.0, 0), walk("p1", -4.0, -6.0, 0.2), walk("p2", 6.0, -6.0, 0.1), walk("p3", 11.0, -3.0, 0.3),
          walk("ry", 0.5, -2.0, 0.2), walk("sh", -3.0, -1.6, 0.3), fc("ry", "worried"), fc("sh", "cold")],
      shots=[sh(0, ["ry", "sh", "p1", "p2"], "wide", "high", 0, el=26, fov=64, move="push", amount=0.1)],
      sfx=[["gr_footstep_grass", 0.4, 0.3], ["gr_footstep_grass", 1.0, 0.3], ["gr_wind", "w4", 0.4]]),
    # 15 소하: 계속 걸으면서 어떻게 자? 사람은 언젠가 멈춰야 해
    B(ISLAND, {"ry": [0.5, 6.0, 180], "sh": [-2.2, 6.4, 180]}, look="gr_night",
      do=[walk("ry", 0.5, -4.0, 0), walk("sh", -2.2, -3.6, 0), fc("sh", "worried"), fc("ry", "worried")],
      shots=[sh(0, ["sh", "ry"], "medium", "chest", 10, el=4, fov=52, follow=True)],
      sfx=[["gr_footstep_grass", 0.3, 0.3], ["gr_footstep_grass", 0.9, 0.3]]),
    # 16 칼잡이 사형수 소하의 말이 맞았다. 그때, 풀이 한 포기도 없는 곳이 보였다 (달빛 바위)
    B(ISLAND, {"ry": [2.0, 2.0, 225], "sh": [-0.6, 2.6, 225]}, look="gr_night",
      do=[fc("sh", "worried"), fc("ry", "awe", "w4"), dict(who="ry", do="look", turn=-15, at="w4")],
      props=[mk("rock", ROCK[0], ROCK[1], 1.1, 7, 2.2)],
      shots=[sh(0, "sh", "close", "chest", 10, el=2, fov=44), sh("w4", "prop:rock", 1.0, "chest", 30, el=14, fov=56, move="push", amount=0.2, **W)],
      sfx=[["gr_sting", "w5", 0.35]]),
    # 17 류: 바위 위로 올라가요. 흙이 없으면, 뿌리도 못 내려요
    B(ISLAND, {"ry": [2.0, 2.0, 225], "sh": [-0.6, 2.6, 225], "p1": [-4.0, 4.0, 225], "p2": [-1.0, 5.6, 225]}, look="gr_night",
      do=[fc("ry", "determined"), dict(who="ry", do="point", xy=list(ROCK), at=0.2), run("sh", 3.6, -2.6, "w2"),
          run("p1", 1.0, -3.6, "w2+0.2"), run("p2", 2.6, -1.0, "w3")],
      shots=[sh(0, "ry", "medium", "chest", -20, el=4, fov=52)],
      sfx=[["gr_footstep_grass", "w2", 0.4]]),
    # 18 그날 밤, 바위에 오르지 못한 사람들은 아침에 풀무덤이 되어 있었다
    B(ISLAND, {"ry": [3.0, -1.6, 0], "sh": [5.6, -1.2, 20]}, look="gr_meadow",
      do=[fc("ry", "shock"), fc("sh", "fear")],
      props=[P("grass_mound", -4.0, 2.0, 0, name="m1", var=0), P("grass_mound", -7.0, -1.0, 0, name="m2", var=1, yaw=40),
             P("grass_mound", -1.0, 5.0, 0, name="m3", var=2, yaw=300), P("grass_mound", -9.0, 4.0, 0, name="m4", var=0, yaw=200)],
      shots=[sh(0, "prop:m1", 1.4, "high", 330, el=30, fov=62, move="push", amount=0.15, **W), sh("w5", ["ry", "sh"], "medium", "chest", 0, el=4, fov=50)],
      sfx=[["gr_wind", 0.0, 0.35], ["gr_heartbeat", "w5", 0.4]]),
    # 19 100명이던 사형수는, 30명으로 줄어 있었다
    B(ISLAND, {"ry": [3.0, -1.6, 0], "sh": [5.6, -1.2, 20], "jn": [0.6, -1.0, 340], "p0": [-1.6, -2.4, 0], "p3": [8.0, -2.0, 20]},
      look="gr_meadow",
      do=[fc("ry", "calm_sad"), fc("sh", "calm_sad"), fc("jn", "worried"), fc("p0", "worried"), fc("p3", "fear")],
      props=[P("counter_100", 3.0, 3.0, 8.0, name="c1", yaw=0, hide="w2"), P("counter_30", 3.0, 3.0, 8.0, name="c2", yaw=0, show="w2")],
      shots=[sh(0, ["p0", "ry", "sh", "p3"], "wide", "chest", 0, el=10, fov=62, move="pull", amount=0.1, **W)],
      sfx=[["gr_sting", "w2", 0.45]]),
    # 20 섬 한가운데로 갈수록, 풀이 이상해졌다 (풀무덤 길)
    B(GRAVE, {"ry": [0.0, 8.0, 180], "sh": [-1.6, 9.2, 180], "jn": [1.6, 9.6, 180]}, look="gr_eerie",
      do=[walk("ry", 0.0, 1.0, 0), walk("sh", -1.6, 2.2, 0.2), walk("jn", 1.6, 2.6, 0.3), fc("ry", "worried"), fc("sh", "worried")],
      shots=[sh(0, ["ry", "sh", "jn"], "wide", "chest", 0, el=8, fov=60, follow=True)],
      sfx=[["gr_footstep_grass", 0.3, 0.3], ["gr_footstep_grass", 1.0, 0.3]]),
    # 21 풀덤불마다, 사람이 웅크린 모양이었다
    B(GRAVE, {"g0": [-4.6, -1.0, 30], "g1": [4.6, -3.0, 330]}, look="gr_eerie",
      props=[P("grass_mound", -5.0, 3.0, 0, name="m1", var=1, yaw=20)],
      shots=[sh(0, "g1", "medium", "chest", 0, el=8, fov=48, move="push", amount=0.25)],
      sfx=[["gr_heartbeat", 0.4, 0.35]]),
    # 22 소하: 이 풀들... 설마 우리보다 먼저 온 사람들이야?
    B(GRAVE, {"sh": [-1.6, 1.0, 140], "ry": [0.6, 0.4, 160], "g1": [4.6, -3.0, 330]}, look="gr_eerie",
      do=[fc("sh", "fear"), pose("sh", SCARED, 0.3), fc("ry", "shock")],
      shots=[sh(0, "sh", "close", "chest", 0, el=2, fov=44, move="push", amount=0.15)]),
    # 23 꽃밭 사이엔 녹슨 죄수 팻말들이 꽂혀 있었다. 50년 전 날짜였다
    B(GRAVE, {"ry": [-3.0, -2.4, 270]}, look="gr_eerie",
      do=[pose("ry", KNEEL, 0, keep=True), fc("ry", "shock", "w5")],
      props=[P("sign_rusty", -4.5, -4.0, 0, name="sign", var=0, yaw=0)],
      shots=[sh(0, "prop:sign", 0.6, "chest", 10, el=4, fov=42, move="push", amount=0.25, **W), sh("w5", "ry", "close", "chest", 0, el=2, fov=44)],
      sfx=[["gr_sting", "w5", 0.4]]),
    # 24 이 섬은 해마다 사형수를 받아 삼키고, 더 넓게 자라나고 있었다 (높이서 본 풀무덤 들판)
    B(GRAVE, {"ry": [0.0, 1.0, 180], "sh": [-1.6, 2.2, 180], "jn": [1.6, 2.6, 180]}, look="gr_eerie",
      do=[fc("ry", "calm_sad")],
      shots=[sh(0, ["ry", "sh", "jn"], "wide", "high", 0, el=50, fov=70, move="pull", amount=0.25, **W)],
      sfx=[["gr_wind", 0.0, 0.4], ["gr_heartbeat", "w4", 0.35]]),
    # 25 그리고 섬 한가운데, 거대한 나무 아래서 천년 씨앗이 빛나고 있었다
    B(HEART, {"ry": [-1.6, 9.0, 180], "sh": [-4.0, 9.6, 180], "jn": [1.6, 9.8, 180]}, look="gr_heart",
      do=[fc("ry", "awe"), fc("sh", "awe"), fc("jn", "awe")],
      props=[P("seed_glow_big", *SEED, name="seed")],
      shots=[sh(0, ["ry", "sh", "jn"], "wide", "high", 180, el=16, fov=66, **W),
             sh("w6", "prop:seed", 0.5, "chest", 0, el=12, fov=40, move="push", amount=0.3, **W)],
      sfx=[["gr_seed_glow", "w6", 0.45]]),
    # 26 그 앞을, 풀로 된 거대한 짐승이 지키고 있었다
    B(HEART, {"ry": [-1.6, 9.0, 180]}, look="gr_heart",
      props=[P("seed_glow_big", *SEED, name="seed"), P("beast_grass", BEAST[0], BEAST[1], 0, name="beast", yaw=0, hide="w3"),
             P("beast_grass_roar", BEAST[0], BEAST[1], 0, name="beast2", yaw=0, show="w3")],
      shots=[sh(0, "prop:beast", 1.0, "chest", 0, el=-14, fov=62, move="push", amount=0.15, **W)],
      sfx=[["gr_beast_roar", "w3", 0.7]]),
    # 27 진: 저 씨앗만 있으면, 우린 자유다
    B(HEART, {"jn": [1.6, 8.0, 180], "ry": [-1.6, 9.0, 180]}, look="gr_heart",
      do=[fc("jn", "grit"), pose("jn", FIST, 0.2), fc("ry", "fear")],
      shots=[sh(0, "jn", "close", "chest", 0, el=0, fov=44, move="push", amount=0.15)]),
    # 28 진이 달려들었다. 짐승이 풀씨 바람을 뿜자, 진은 그 자리에 굳어 버렸다
    B(HEART, {"jn": [1.6, 8.0, 180]}, look="gr_heart",
      do=[run("jn", 1.0, 3.0, 0.1), fc("jn", "scream"), pose("jn", SCARED, "w5", keep=True), fc("jn", "shock", "w5")],
      props=[P("beast_grass_roar", BEAST[0], BEAST[1], 0, name="beast", yaw=0), P("seed_wind", 0.6, 1.0, 3.0, name="wind", yaw=0, show="w3")],
      shots=[sh(0, ["jn", "prop:beast"], "wide", "chest", 160, el=6, fov=62, **W), sh("w5", "jn", "medium", "chest", 0, el=2, fov=48)],
      sfx=[["gr_footstep_grass", 0.3, 0.4], ["gr_beast_roar", "w3", 0.6], ["gr_seed_burst", "w3", 0.6]]),
    # 29 멈춘 순간, 풀이 그의 온몸을 뒤덮었다
    B(HEART, {"jn": [1.0, 3.0, 180], "jg": [1.0, 3.0, 180]}, look="gr_heart",
      do=[pose("jn", SCARED, 0, keep=True), fc("jn", "shock")] + swap("jn", "jg", "w2"),
      props=[grow("grass_tuft", 1.0, 3.0, 0, "w1", name="gw", s1=1.4, dur=0.6)],
      shots=[sh(0, "jn", "close", "chest", 0, el=4, fov=46, move="pull", amount=0.2)],
      sfx=[["gr_grass_creep", "w1", 0.7]]),
    # 30 소하: 진! 안 돼!
    B(HEART, {"sh": [-3.0, 8.0, 160], "jg": [1.0, 3.0, 180]}, look="gr_heart",
      do=[fc("sh", "scream"), pose("sh", STOP, 0.1)],
      shots=[sh(0, "sh", "close", "chest", 0, el=2, fov=44)]),
    # 31 풀씨를 마시면 몸이 굳는다. 일부러 멈추게 해서, 풀로 만드는 거다
    B(HEART, {"ry": [-1.6, 9.0, 160]}, look="gr_heart",
      do=[fc("ry", "grit"), pose("ry", THINK, 0.3, keep=True), fc("ry", "determined", "w4")],
      shots=[sh(0, "ry", "close", "chest", -15, el=2, fov=44, move="push", amount=0.2)],
      sfx=[["gr_heartbeat", 0.3, 0.4]]),
    # 32 류: 숨 참고, 바람을 등져요. 풀씨는 바람을 거슬러 못 날아요 (바람 방향 화살표)
    B(HEART, {"ry": [-1.6, 9.0, 200], "sh": [-4.0, 9.4, 160]}, look="gr_heart",
      do=[fc("ry", "determined"), dict(who="ry", do="point", xy=[12.0, 9.0], at=0.3), fc("sh", "determined", "w3")],
      props=[P("wind_arrow", -2.0, 11.0, 6.0, name="arrow", yaw=0, show="w2")],
      shots=[sh(0, ["ry", "sh"], "medium", "chest", 0, el=4, fov=54)],
      sfx=[["gr_wind", "w2", 0.5]]),
    # 33 바람의 방향을 읽는 것. 정원사가 매일 하던 일이었다
    B(HEART, {"ry": [-1.6, 9.0, 270]}, look="gr_heart",
      do=[pose("ry", HOLD_UP, 0.2, keep=True), fc("ry", "calm_sad"), fc("ry", "determined", "w4")],
      shots=[sh(0, "ry", "close", "chest", 20, el=4, fov=46, move="push", amount=0.15)],
      sfx=[["gr_wind", 0.0, 0.45]]),
    # 34 소하가 짐승의 눈을 끌고, 나는 바람을 타고 나무 밑으로 뛰어들었다
    B(HEART, {"sh": [-4.0, 9.4, 160], "ry": [4.0, 8.0, 200]}, look="gr_heart",
      do=[hold("sh", "sword", 0), run("sh", -10.0, 2.0, 0.1), pose("sh", SLASH, "w2"), fc("sh", "grit"),
          run("ry", 3.0, -7.0, "w4"), fc("ry", "grit")],
      props=[P("beast_grass_roar", BEAST[0], BEAST[1], 0, name="beast", yaw=0, path=[[0.0, 0.0, -3.0, 0], ["w2", 0.0, -3.0, 50]])],
      shots=[sh(0, ["sh", "prop:beast"], "wide", "chest", 200, el=8, fov=62, **W), sh("w4", "ry", "medium", "chest", 30, el=4, fov=56, follow=True)],
      sfx=[["gr_sword_draw", 0.2, 0.6], ["gr_beast_roar", "w2", 0.5], ["gr_footstep_grass", "w4", 0.4]]),
    # 35 씨앗을 뽑아 든 순간, 섬의 모든 풀이 한꺼번에 이쪽으로 누웠다
    B(HEART, {"ry": [0.4, -7.6, 180]}, look="gr_heart",
      do=[pose("ry", KNEEL, 0), hold("ry", "seed_glow", "w2"), pose("ry", HOLD_UP, "w2", keep=True), fc("ry", "awe", "w2")],
      props=[P("seed_glow_big", *SEED, name="seed", hide="w2")],
      fx=[spark("w2", 0.4, -8.4, 4.0, n=6, area=1.4)],
      shots=[sh(0, "ry", "medium", "chest", 0, el=6, fov=50), sh("w3", "ry", "wide", "high", 0, el=30, fov=66, move="pull", amount=0.2)],
      sfx=[["gr_seed_glow", "w2", 0.6], ["gr_wind", "w4", 0.5]]),
    # 36 그리고 풀들이 누렇게 시들기 시작했다. 씨앗이, 이 섬의 심장이었던 거다
    B(HEART, {"ry": [0.4, -7.6, 0]}, look="gr_wither",
      do=[hold("ry", "seed_glow", 0), pose("ry", HOLD_UP, 0, keep=True), fc("ry", "awe")],
      props=[P("beast_wither", BEAST[0], BEAST[1], 0, name="beast", yaw=0)],
      shots=[sh(0, ["ry", "prop:beast"], "wide", "chest", 0, el=10, fov=62, move="push", amount=0.1, **W), sh("w5", "ry", "close", "chest", 0, el=2, fov=44)],
      sfx=[["gr_wither", 0.2, 0.6], ["gr_sting", "w5", 0.4]]),
    # 37 시든 풀 속에서, 사람들이 기침을 하며 깨어났다
    B(GRAVE, {"p%d" % k: [(-5.0, 5.0, -4.6, 4.4, -5.2, 4.8)[k], (2.0, 0.0, -4.0, -6.0, -10.0, -12.0)[k], (30, 330, 40, 320, 20, 340)[k]]
              for k in range(6)}, look="gr_wither",
      do=[pose("p%d" % k, COUGH, "w1+%.1f" % (0.2 * k)) for k in range(6)] + [fc("p%d" % k, "pain") for k in range(6)] +
         [fc("p%d" % k, "shock", "w3") for k in range(6)],
      props=[P("grass_wither", -5.0, 2.6, 0, name="w1"), P("grass_wither", 5.0, 0.6, 0, name="w2"), P("grass_wither", -4.6, -3.4, 0, name="w3")],
      shots=[sh(0, ["p0", "p1", "p2", "p3"], "wide", "chest", 0, el=12, fov=62, move="push", amount=0.15, **W)],
      sfx=[["gr_cough", "w1", 0.5], ["gr_cough", "w2", 0.45], ["gr_wither", 0.0, 0.35]]),
    # 38 진: 콜록. 나, 아직 살아 있냐?
    B(HEART, {"jn": [1.0, 3.0, 20], "sh": [-1.6, 5.0, 160]}, look="gr_wither",
      do=[pose("jn", COUGH, 0), fc("jn", "pain"), fc("jn", "smile", "w2"), fc("sh", "teary")],
      props=[P("grass_wither", 1.0, 3.6, 0, name="w1")],
      shots=[sh(0, "jn", "close", "chest", 10, el=2, fov=44, move="push", amount=0.15)],
      sfx=[["gr_cough", 0.1, 0.6]]),
    # 39 진도, 50년 전의 죄수들도. 풀은 사람을 죽인 게 아니라, 재우고 있었다
    B(GRAVE, {"ry": [0.0, 1.0, 0], "sh": [-1.6, 1.4, 0], "jn": [1.8, 1.4, 0], "p0": [-4.0, -1.0, 0], "p1": [4.0, -1.0, 0],
              "p2": [-2.4, -3.0, 0], "p3": [2.6, -3.0, 0]}, look="gr_wither",
      do=[fc("ry", "smile"), fc("sh", "teary"), fc("jn", "laugh"), pose("jn", CHEER, "w1"), fc("p0", "smile"), fc("p1", "laugh"),
          pose("p1", CHEER, "w2"), fc("p2", "teary"), fc("p3", "smile")],
      shots=[sh(0, ["ry", "sh", "jn", "p0", "p1"], "wide", "chest", 0, el=8, fov=60, move="pull", amount=0.15, **W)]),
    # 40 해안에는, 감독관의 배가 기다리고 있었다
    B(SHORE, {"of": [5.0, 6.4, 180], "ry": [-2.0, -4.0, 0], "sh": [-4.4, -4.6, 0], "jn": [0.4, -4.8, 0]}, look="gr_dawn",
      do=[fc("of", "cold"), fc("ry", "worried"), dict(who="ry", do="hide", at=0), dict(who="sh", do="hide", at=0), dict(who="jn", do="hide", at=0)],
      props=[P("boat", 6.0, 14.0, 0, name="boat", yaw=90)],
      shots=[sh(0, ["of", "prop:boat"], "wide", "chest", 0, el=8, fov=60, move="push", amount=0.15, **W)],
      sfx=[["gr_wave", 0.0, 0.5], ["gr_boat_creak", "w2", 0.4]]),
    # 41 감독관: 씨앗을 가진 자, 한 명만 태운다. 나머지는 섬에 남아라
    B(SHORE, {"of": [5.0, 6.4, 180], "ry": [2.0, -1.0, 20]}, look="gr_dawn",
      do=[fc("of", "cold"), dict(who="of", do="point", xy=[2.0, -1.0], at="w3"), fc("ry", "shock", "w4")],
      props=[P("boat", 6.0, 14.0, 0, name="boat", yaw=90)],
      shots=[sh(0, "of", "close", "chest", 0, el=-4, fov=44, move="push", amount=0.15), sh("w4", "ry", "medium", "chest", 0, el=2, fov=50)]),
    # 42 그때 알았다. 왕은 이 씨앗을, 적국 땅에 심으려는 거였다
    B(SHORE, {"ry": [2.0, -1.0, 20]}, look="gr_dawn",
      do=[hold("ry", "seed_glow", 0), pose("ry", HANDS_LOOK, 0.2, keep=True), fc("ry", "shock"), fc("ry", "grit", "w4")],
      shots=[sh(0, "ry", "close", "chest", 0, el=8, fov=44, move="push", amount=0.2)],
      sfx=[["gr_heartbeat", "w2", 0.45]]),
    # 43 류: 이 씨앗이 자라는 곳엔, 사람이 남지 않아요
    B(SHORE, {"ry": [2.0, -1.0, 20], "of": [5.0, 6.4, 180]}, look="gr_dawn",
      do=[hold("ry", "seed_glow", 0), fc("ry", "determined"), fc("of", "cold")],
      props=[P("boat", 6.0, 14.0, 0, name="boat", yaw=90)],
      shots=[sh(0, ["ry", "of"], "medium", "chest", 150, el=4, fov=56, **W), sh("w3", "ry", "close", "chest", 0, el=2, fov=44)]),
    # 44 나는 씨앗을, 흙 한 줌 없는 바위 틈에 깊이 박아 넣었다
    B(SHORE, {"ry": [-6.0, -0.4, 180]}, look="gr_dawn",
      do=[hold("ry", "seed_glow", 0, "w4"), pose("ry", HAMMER_UP, "w2"), pose("ry", HAMMER_DN, "w4", keep=True), fc("ry", "grit")],
      props=[mk("crack", CRACK[0], CRACK[1], CRACK[2], 1.2, 1.2), P("seed_glow_big", CRACK[0], CRACK[1] - 0.2, CRACK[2] - 0.3, name="sd", show="w4", scale=0.6)],
      shots=[sh(0, "ry", "medium", "chest", 30, el=10, fov=52), sh("w4", "prop:crack", 0.5, "chest", 20, el=30, fov=40, **W)],
      sfx=[["gr_seed_glow", "w4", 0.5], ["gr_chain", "w4+0.1", 0.25]]),
    # 45 빈 손을 본 감독관은, 혼자 배를 돌렸다
    B(SHORE, {"of": [5.0, 6.4, 180]}, look="gr_dawn",
      do=[fc("of", "grit"), dict(who="of", do="turn", yaw=0, at="w2"), walk("of", 6.0, 10.5, "w2+0.4"), dict(who="of", do="hide", at="w3+0.4")],
      props=[P("boat", 6.0, 14.0, 0, name="boat", yaw=90, path=[["w3+0.4", 6.0, 14.0, 90], [6.0, 12.0, 17.0, 60]])],
      shots=[sh(0, "of", "medium", "chest", 0, el=4, fov=52), sh("w3", "prop:boat", 1.2, "chest", 180, el=6, fov=60, **W)],
      sfx=[["gr_boat_creak", "w3", 0.4], ["gr_wave", 0.0, 0.4]]),
    # 46 그날 기록엔 이렇게 적혔다. 풀섬에서 돌아온 자, 단 1명. 감독관.
    B(SHORE, {}, look="gr_fog",
      props=[P("boat", 6.0, 14.0, 0, name="boat", yaw=90, path=[[0.0, 6.0, 12.0, 90], ["w6", -2.0, 12.0, 90]]),
             P("scroll_decree", 0.0, 4.0, 6.0, name="rec", yaw=0, show="w2", scale=3.0)],
      shots=[sh(0, "prop:boat", 1.4, "chest", 0, el=6, fov=58, move="pull", amount=0.15, **W)],
      sfx=[["gr_wave", 0.0, 0.45], ["gr_sting", "w7", 0.35]]),
    # 47 우리는 돌아가지 않았다. 이제 이 섬엔, 풀 대신 사람이 산다 (새벽 해, 모두 함께)
    B(ISLAND, {"ry": [0.0, 4.0, 0], "sh": [-2.2, 3.6, 10], "jn": [2.4, 3.4, 350], "p0": [-5.0, 1.0, 10], "p1": [5.0, 1.0, 350],
               "p2": [-3.0, -1.0, 0], "p3": [3.2, -1.4, 0], "p4": [-7.0, -2.0, 15], "p5": [7.0, -2.0, 345]}, look="gr_dawn",
      do=[fc("ry", "smile"), fc("sh", "smile"), fc("jn", "laugh"), pose("jn", CHEER, "w3"), fc("p1", "laugh"), pose("p1", CHEER, "w4"),
          fc("p0", "smile"), fc("p2", "smile"), fc("p3", "laugh"), fc("p4", "smile"), fc("p5", "smile"), fc("ry", "proud", "w4")],
      shots=[sh(0, "ry", "medium", "chest", 0, el=4, fov=50), sh("w4", ["ry", "sh", "jn", "p0", "p1"], "wide", "high", 0, el=24, fov=66,
                                                                   move="pull", amount=0.3, **W)],
      sfx=[["gr_wind", 0.0, 0.35]]),
]
assert len(BEATS) == 48, len(BEATS)

# ------------------------------------------------------------------ 음악·목소리
MUSIC_DIR = "/mnt/project-files/18편_사형수_100명이_풀섬에_보내졌다/music/"
MUSIC = [(0, "1_처형장_epic_ethnic_drums.wav", 0.0, 0.0),
         (6, "2_섬_hypnotic_harp.wav", 0.0, 0.0),
         (14, "3_풀무덤_eerie_night_orchestra.wav", 0.0, 0.0),
         (26, "4_짐승_epic_danger.wav", 0.0, 0.0),
         (36, "5_반전_mystical_wonder.wav", 0.0, 0.0),
         (41, "6_엔딩_proud_orchestra.wav", 0.0, 0.0)]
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



# ------------------------------------------------------------------ 표정: 일반 이름 -> 18편 표정 (gr_<인물>_<표정>)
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
WHO = {"ry": "ryu", "jn": "jin", "ja": "jin", "jg": "jin", "sh": "soha", "of": "officer"}


def _have(n):
    return os.path.exists(os.path.join(FACE_DIR, n + ".png")) or any(f.startswith(n + ".") for f in os.listdir(FACE_DIR))


def sp_face(who, f):
    if not f or f.startswith("gr_"):
        return f
    base = WHO.get(who, "extra")
    e = GEN.get(f, f)
    for c in [e] + FALLBACK.get(e, []) + ["neutral"]:
        if _have("gr_%s_%s" % (base, c)):
            return "gr_%s_%s" % (base, c)
    return f


def map_faces(beats):
    for b in beats:
        for d in b["do"]:
            if "face" in d:
                d["face"] = sp_face(d["who"], d["face"])


def main():
    eng, vdir = sys.argv[1], sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else "grass_isle"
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
