# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (19편): "죽으면 레벨 1로 돌아가는 탑, 999번 죽은 소년".

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- 내레이션: tts.py 줄별 wav 를 감정 태그(쉼/음량)로 이어 붙여 TOTAL 초(2분 45초)로 맞춤
- 게임 시스템 음성(sys): 살짝 겹친 맑은 울림
- 자막: 엔진 자막은 끄고 subs.json 으로 overlay.py 에서 아래 자막 하나 (3편 스타일 테두리)
- 인물: 직접 만든 tw_ 캐릭터 (머릿결 헤어 + 현실감 표정), 넘어짐/눕기 바닥 효과 없음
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


def run(who, x, y, at="w0"):
    return dict(who=who, do="run", to=[x, y], at=at)


def swap(a, b, at):
    """a 를 감추고 같은 자리의 b 를 보여 줌."""
    return [dict(who=a, do="hide", at=at), dict(who=b, do="show", at=at)]


def pv(prop, at):
    """소품을 at 에 보이게 (나머지 시간은 숨김)."""
    return dict(show=at)


def panel(prop, x, y, z, name=None, show=None, hide=None, yaw=0):
    """떠 있는 게임 UI 판 (반투명 아님): 살짝 커지며 나타남."""
    d = P(prop, x, y, z, name=name or prop, yaw=yaw)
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

CAST_MAP = {"su": "tw_siu", "sx": "tw_siu_hero", "le": "tw_leon", "mi": "tw_mia", "bo": "tw_bor",
            "g0": "tw_guild0", "g1": "tw_guild1", "g2": "tw_guild2", "g3": "tw_guild3",
            "t0": "tw_town0", "t1": "tw_town1", "t2": "tw_town2", "t3": "tw_town3", "t4": "tw_town4", "t5": "tw_town5"}
PLAZA, HALL, BOSS, TOP, HEART = "tw_plaza", "tw_hall", "tw_boss", "tw_top", "tw_heart"
W = dict(world_az=True)
DOOR = (0.0, -14.0)           # 광장 탑 문 / 100층 돌문
GOLEM = (0.0, -6.0)           # 50층 골렘 (+y 를 봄)
KNIGHT = (0.0, -8.0)          # 100층 수정 기사 받침대
TRAP = (0.0, -2.0)            # 1층 세 번째 돌
CORE = (0.0, -4.0, 2.0)       # 심장 수정 받침 윗면
PIL = [(12.0, 0.0), (6.0, 10.4), (-6.0, 10.4), (-12.0, 0.0), (-6.0, -10.4), (6.0, -10.4)]   # 보스 홀 기둥
FIRE = [(7.0, -1.0), (-7.0, -1.0), (5.0, 6.0), (-5.0, 6.0)]
GUILD = ["le", "mi", "bo", "g0", "g1"]

BEATS = [
    # 0 이 탑에서 죽으면, 레벨 1로 돌아간다 (광장에서 올려다본 끝없는 탑, 작은 시우 뒷모습)
    B(PLAZA, {"su": [0.0, 6.0, 180], "t0": [-8.0, 2.0, 160], "t1": [9.0, 3.0, 200]}, look="tw_plaza",
      do=[fc("su", "determined"), dict(who="su", do="look", nod=-20, at="w1")],
      props=[P("door_plaza", DOOR[0], DOOR[1], 0, name="door"), panel("lv_1", 0.0, 6.0, 6.6, name="lv", show="w3")],
      shots=[sh(0, "su", "wide", "chest", 180, el=-18, fov=70, move="push", amount=0.12, **W)],
      sfx=[["tw_wind_top", 0.0, 0.4], ["tw_levelup", "w3", 0.35]]),
    # 1 그리고 나는, 999번 죽었다 (1층에서 쓰러지는 시우, 사망 999)
    B(HALL, {"su": [0.0, 2.0, 0]}, look="tw_dungeon",
      do=[fc("su", "shock"), dict(who="su", do="fall_back", at="w1"), fc("su", "pain", "w1")],
      props=[P("spear_trap", TRAP[0], TRAP[1] + 4.0, 0, name="spear", show="w1-0.2"),
             panel("death_999", 0.0, 3.0, 4.2, name="d999", show="w2")],
      shots=[sh(0, "su", "medium", "chest", 20, el=6, fov=52), sh("w2", "su", "wide", "high", 10, el=40, fov=60, move="pull", amount=0.15)],
      sfx=[["tw_spear", "w1-0.2", 0.6], ["tw_death", "w1", 0.6], ["tw_counter_tick", "w2", 0.5]]),
    # 2 나는 시우. 레벨 1. 이 탑에서 제일 유명한 바보다 (손가락질하며 웃는 사람들)
    B(PLAZA, {"su": [1.5, 6.0, 0], "t0": [-3.0, 2.0, 40], "t1": [5.0, 2.4, 320], "t2": [-1.0, 0.0, 10]}, look="tw_plaza",
      do=[fc("su", "smile"), pose("su", HEAD_TAP, "w3"), fc("t0", "laugh"), pose("t0", POINT, "w4"), fc("t1", "laugh"),
          pose("t1", LAUGH, "w5"), fc("t2", "smug")],
      props=[panel("lv_1", 1.5, 6.0, 6.0, name="lv", show="w1")],
      shots=[sh(0, "su", "close", "chest", 0, el=2, fov=44), sh("w4", ["su", "t0", "t1"], "medium", "chest", 160, el=6, fov=58, **W)],
      sfx=[["tw_levelup", "w1", 0.3]]),
    # 3 다들 한 번 죽으면 탑을 떠났다. 모은 레벨이 전부 사라지니까 (탑에서 나와 떠나는 모험가들)
    B(PLAZA, {"t3": [-2.0, -9.0, 0], "t4": [1.5, -10.0, 0], "t5": [4.0, -9.4, 0]}, look="tw_plaza",
      do=[walk("t3", -3.0, 6.0, 0), walk("t4", 1.0, 7.0, 0.3), walk("t5", 5.0, 6.5, 0.5), fc("t3", "calm_sad"), fc("t4", "teary"),
          fc("t5", "calm_sad"), pose("t4", SAD, "w3", keep=True)],
      props=[P("door_plaza", DOOR[0], DOOR[1], 0, name="door"), P("notice_board", 9.0, -4.0, 0, name="board", yaw=330)],
      shots=[sh(0, ["t3", "t4", "t5"], "wide", "chest", 0, el=8, fov=60, follow=True)],
      sfx=[["tw_crowd_step", 0.3, 0.3]]),
    # 4 레온: 또 왔냐, 레벨 1? 오늘은 몇 층에서 죽을래?
    B(PLAZA, {"le": [-3.0, 2.0, 40], "g0": [-6.0, 0.5, 40], "g1": [-1.0, -0.4, 30], "su": [3.0, 5.0, 230]}, look="tw_plaza",
      do=[fc("le", "smug"), pose("le", ARMS_X, 0.1, keep=True), fc("g0", "laugh"), fc("g1", "smug"), fc("su", "neutral")],
      props=[panel("lv_87", -3.0, 2.0, 6.8, name="lv", show=0.2)],
      shots=[sh(0, "le", "medium", "chest", 15, el=-6, fov=50, move="push", amount=0.15), sh("w5", ["le", "g0", "g1"], "medium", "chest", 30, el=4, fov=58)]),
    # 5 길드장 레온의 비웃음을 들으며, 나는 오늘도 탑 문을 열었다
    B(PLAZA, {"su": [0.0, 4.0, 180], "le": [-5.0, 3.0, 120]}, look="tw_plaza",
      do=[walk("su", 0.0, -10.5, 0.2), fc("su", "determined"), fc("le", "laugh"), pose("le", LAUGH, "w1")],
      props=[P("door_plaza", DOOR[0], DOOR[1], 0, name="door")],
      shots=[sh(0, "su", "wide", "chest", 180, el=10, fov=62, follow=True, **W)],
      sfx=[["tw_door_rumble", "w6", 0.4]]),
    # 6 아무도 몰랐다. 레벨은 사라져도, 기억은 남는다는 걸
    B(HALL, {"su": [0.0, 4.0, 0]}, look="tw_dungeon",
      do=[fc("su", "calm_sad"), pose("su", HEAD_TAP, "w3", keep=True), fc("su", "smile", "w5")],
      props=[P("torch", -5.6, 2.0, 3.0, name="tl"), P("torch", 5.6, 2.0, 3.0, name="tr", yaw=180)],
      fx=[spark("w5", 0.0, 4.0, 5.6, n=5, area=1.2)],
      shots=[sh(0, "su", "close", "chest", 10, el=2, fov=44, move="push", amount=0.2)],
      sfx=[["tw_sting", "w4", 0.35]]),
    # 7 1층 세 번째 돌을 밟으면 창이 솟는다. 12번 찔리고 외웠다 (함정 돌을 훌쩍 넘음)
    B(HALL, {"su": [0.0, 5.0, 180]}, look="tw_dungeon",
      do=[walk("su", 0.0, 0.2, 0), dict(who="su", do="jump", dy=-4.6, height=1.4, at="w2"), fc("su", "determined"), fc("su", "smug", "w6")],
      props=[panel("floor_1", -3.4, -6.0, 6.0, name="fl"), P("spear_trap", TRAP[0], TRAP[1], 0, name="spear", show="w3+0.2")],
      shots=[sh(0, "su", "wide", "chest", 90, el=12, fov=58, **W)],
      sfx=[["tw_spear", "w3+0.2", 0.55]]),
    # 8 7층 슬라임은 꼭 오른쪽으로만 뛴다. 그건 30번 (슬라임이 오른쪽으로, 시우는 왼쪽으로)
    B(HALL, {"su": [0.0, 4.0, 180]}, look="tw_moss",
      do=[walk("su", -2.6, -6.0, 0.4), pose("su", DODGE, "w2"), fc("su", "smug")],
      props=[panel("floor_7", 3.4, -8.0, 6.0, name="fl"),
             fly("slime", "slime", [(0.0, 0.0, -4.0, 0.0), ("w2", 2.0, -4.0, 1.2), ("w2+0.4", 3.6, -4.0, 0.0), ("w4", 5.2, -4.0, 1.0), ("w4+0.4", 6.6, -4.0, 0.0)])],
      shots=[sh(0, "su", "wide", "chest", 30, el=14, fov=60, **W)],
      sfx=[["tw_slime_hop", "w2", 0.5], ["tw_slime_hop", "w4", 0.5]]),
    # 9 그렇게 999번, 나는 탑 전체를 머릿속에 그렸다 (빛나는 층 표시들 사이의 시우)
    B(HALL, {"su": [0.0, 2.0, 0]}, look="tw_dungeon",
      do=[fc("su", "determined"), pose("su", HEAD_TAP, 0.2, keep=True)],
      props=[panel("floor_1", -3.0, 0.0, 6.4, name="f1", show="w1"), panel("floor_7", 3.0, 0.0, 6.8, name="f7", show="w2"),
             panel("floor_50", -2.6, -1.0, 8.6, name="f50", show="w3"), panel("floor_100", 2.6, -1.0, 9.0, name="f100", show="w4"),
             panel("death_999", 0.0, 2.6, 4.4, name="d999")],
      shots=[sh(0, "su", "medium", "chest", 0, el=-8, fov=56, move="pull", amount=0.25)],
      sfx=[["tw_counter_tick", "w1", 0.4], ["tw_counter_tick", "w2", 0.4], ["tw_counter_tick", "w3", 0.4], ["tw_levelup", "w4", 0.3]]),
    # 10 그날, 50층에서 비명이 터졌다 (보스 홀 전경, 골렘 울음)
    B(BOSS, {"le": [-3.0, 5.0, 0], "mi": [0.0, 6.6, 0], "bo": [3.0, 5.0, 0], "g0": [-6.0, 7.0, 10], "g1": [6.0, 7.0, 350]}, look="tw_boss",
      do=[fc(k, "fear") for k in GUILD] + [pose("mi", SCARED, "w1"), pose("g0", SCARED, "w1+0.2")],
      props=[P("golem_steel", GOLEM[0], GOLEM[1], 0, name="golem"), panel("floor_50", 0.0, 12.0, 9.0, name="fl", yaw=180)],
      shots=[sh(0, ["le", "mi", "bo", "prop:golem"], "wide", "high", 180, el=26, fov=68, move="push", amount=0.12, **W)],
      sfx=[["tw_golem_step", 0.2, 0.6], ["tw_golem_roar", "w1", 0.6]]),
    # 11 레온의 길드가, 강철 골렘에게 갇힌 거다 (골렘 주먹, 몰린 길드)
    B(BOSS, {"le": [-3.0, 5.0, 0], "mi": [0.0, 6.6, 0], "bo": [3.0, 5.0, 0], "g0": [-6.0, 7.0, 10], "g1": [6.0, 7.0, 350]}, look="tw_boss",
      do=[fc(k, "fear") for k in GUILD] + [hold("bo", "shield_bor", 0), pose("bo", BLOCK, 0.2, keep=True), fc("bo", "grit")],
      props=[P("golem_steel", GOLEM[0], GOLEM[1], 0, name="golem", hide="w2"), P("golem_steel_punch", GOLEM[0], GOLEM[1], 0, name="golem2", show="w2")],
      shots=[sh(0, "prop:golem", 1.0, "chest", 160, el=-10, fov=60, **W), sh("w2", ["le", "mi", "bo"], "medium", "chest", 0, el=4, fov=58)],
      sfx=[["tw_golem_punch", "w2", 0.7]]),
    # 12 레온: 공격이 안 먹혀! 레벨 87인데 왜!
    B(BOSS, {"le": [-2.0, 2.0, 190]}, look="tw_boss",
      do=[hold("le", "sword_leon", 0), pose("le", SLASH, 0.1), fc("le", "grit"), pose("le", SLASH2, "w2"), fc("le", "shock", "w3")],
      props=[P("golem_steel", GOLEM[0], GOLEM[1], 0, name="golem"), panel("lv_87", -2.0, 2.0, 6.8, name="lv")],
      shots=[sh(0, "le", "medium", "chest", -30, el=4, fov=52, move="push", amount=0.15)],
      sfx=[["tw_sword_hit", 0.25, 0.6], ["tw_sword_hit", "w2+0.1", 0.6]]),
    # 13 그 문을 박차고 들어간 건, 레벨 1의 나였다
    B(BOSS, {"su": [0.0, 16.0, 180]}, look="tw_boss",
      do=[run("su", 0.0, 10.0, "w1"), fc("su", "determined")],
      props=[panel("lv_1", 0.0, 10.0, 6.0, name="lv", show="w4")],
      shots=[sh(0, "su", "medium", "chest", 0, el=-10, fov=54, move="push", amount=0.15, **W)],
      sfx=[["tw_door_kick", "w1", 0.7], ["tw_levelup", "w4", 0.3]]),
    # 14 미아: 레벨 1이 여길 왜 와? 죽으려고?
    B(BOSS, {"mi": [0.0, 6.6, 160], "su": [0.0, 10.0, 180]}, look="tw_boss",
      do=[hold("mi", "staff_mia", 0), fc("mi", "shock"), fc("mi", "worried", "w3")],
      shots=[sh(0, "mi", "close", "chest", 0, el=2, fov=44, move="push", amount=0.15)]),
    # 15 시우: 다들 기둥 뒤로! 3초 뒤에 바닥이 터져요
    B(BOSS, {"su": [0.0, 10.0, 180], "le": [-3.0, 5.0, 0], "mi": [0.0, 6.6, 0], "bo": [3.0, 5.0, 0], "g0": [-6.0, 7.0, 10], "g1": [6.0, 7.0, 350]},
      look="tw_boss",
      do=[fc("su", "determined"), dict(who="su", do="point", xy=list(PIL[3]), at=0.2), run("le", -9.0, 2.6, "w2"), run("mi", -7.8, 7.4, "w2+0.2"),
          run("bo", 9.0, 2.6, "w2+0.1"), run("g0", -4.0, 12.6, "w2+0.3"), run("g1", 8.2, 7.6, "w2+0.2")] + [fc(k, "worried") for k in GUILD],
      shots=[sh(0, "su", "medium", "chest", 0, el=0, fov=50), sh("w3", ["le", "mi", "bo"], "wide", "high", 0, el=22, fov=66, **W)],
      sfx=[["tw_counter_tick", "w4", 0.5], ["tw_counter_tick", "w4+0.5", 0.5]]),
    # 16 정확히 3초 뒤, 바닥에서 불기둥이 치솟았다
    B(BOSS, {"su": [-1.6, 12.6, 180], "le": [-9.0, 2.6, 300]}, look="tw_boss",
      do=[fc("su", "determined"), fc("le", "shock", "w2")],
      props=[P("golem_steel", GOLEM[0], GOLEM[1], 0, name="golem")] +
            [P("fire_pillar", x, y, 0, name="fire%d" % k, show="w2+%.1f" % (0.12 * k)) for k, (x, y) in enumerate(FIRE)],
      shots=[sh(0, "prop:golem", 1.6, "high", 0, el=30, fov=70, move="pull", amount=0.12, **W)],
      sfx=[["tw_fire_burst", "w2", 0.7], ["tw_fire_burst", "w2+0.3", 0.5]]),
    # 17 레온: 너... 어떻게 알았어?
    B(BOSS, {"le": [-9.0, 2.6, 330]}, look="tw_boss",
      do=[fc("le", "awe"), hold("le", "sword_leon", 0)],
      props=[P("fire_pillar", FIRE[1][0], FIRE[1][1], 0, name="fire1")],
      shots=[sh(0, "le", "close", "chest", 10, el=2, fov=44, move="push", amount=0.15)]),
    # 18 시우: 여기서만, 마흔 번 죽어 봤거든요
    B(BOSS, {"su": [-1.6, 12.6, 160]}, look="tw_boss",
      do=[fc("su", "smile"), pose("su", SHRUG, "w2")],
      shots=[sh(0, "su", "close", "chest", -10, el=2, fov=44)]),
    # 19 골렘의 약점은 등 뒤 푸른 돌. 주먹을 내려친 뒤, 딱 2초만 열린다 (골렘 등 뒤)
    B(BOSS, {}, look="tw_boss",
      props=[P("golem_steel", GOLEM[0], GOLEM[1], 0, name="golem", hide="w3"), P("golem_steel_punch", GOLEM[0], GOLEM[1], 0, name="golem2", show="w3")],
      shots=[sh(0, "prop:golem", 0.7, "high", 180, el=12, fov=50, move="push", amount=0.2, **W)],
      sfx=[["tw_golem_punch", "w3", 0.6], ["tw_counter_tick", "w6", 0.45], ["tw_counter_tick", "w7", 0.45]]),
    # 20 시우: 지금이에요! 등을 쳐요!
    B(BOSS, {"su": [-1.6, 12.6, 180]}, look="tw_boss",
      do=[fc("su", "scream"), dict(who="su", do="point", xy=[0.0, -9.0], at=0.1)],
      shots=[sh(0, "su", "close", "chest", 0, el=0, fov=44, move="push", amount=0.15)]),
    # 21 레온의 검이 푸른 돌을 깨뜨렸다. 골렘이 무너졌다
    B(BOSS, {"le": [-6.0, -12.0, 300]}, look="tw_boss",
      do=[hold("le", "sword_leon", 0), dict(who="le", do="jump", dx=5.0, dy=1.0, height=2.6, at=0.1), pose("le", SLASH, "w1"), fc("le", "scream")],
      props=[P("golem_steel_punch", GOLEM[0], GOLEM[1], 0, name="golem", hide="w4"), P("golem_broken", GOLEM[0], GOLEM[1], 0, name="broken", show="w4")],
      fx=[spark("w2", 0.0, -8.0, 6.0, n=8, area=1.6)],
      shots=[sh(0, "le", "wide", "chest", 220, el=6, fov=62, **W), sh("w4", "prop:golem", 1.4, "chest", 0, el=8, fov=66, **W)],
      sfx=[["tw_sword_hit", "w1+0.1", 0.6], ["tw_stone_crack", "w2", 0.7], ["tw_crumble", "w4", 0.7]]),
    # 22 그날 처음으로, 아무도 나를 비웃지 않았다
    B(BOSS, {"su": [0.0, 4.0, 0], "le": [-2.6, 2.0, 50], "mi": [2.6, 2.2, 310], "bo": [-4.6, 4.6, 70], "g0": [4.6, 4.8, 290], "g1": [0.0, 1.0, 10]},
      look="tw_boss",
      do=[fc("su", "smile"), fc("le", "smile"), fc("mi", "laugh"), fc("bo", "laugh"), pose("bo", CHEER, "w2"), fc("g0", "smile"), fc("g1", "smile")],
      props=[P("golem_broken", GOLEM[0], GOLEM[1], 0, name="broken")],
      shots=[sh(0, ["su", "le", "mi"], "medium", "chest", 0, el=6, fov=56, move="pull", amount=0.15)]),
    # 23 레온: 같이 올라가자. 네가 길을 알려 줘
    B(BOSS, {"le": [-1.4, 4.0, 60], "su": [1.4, 4.0, 300]}, look="tw_boss",
      do=[fc("le", "smile"), pose("le", OFFER, 0.2, keep=True), fc("su", "awe"), fc("su", "smile", "w3")],
      shots=[sh(0, ["le", "su"], "medium", "chest", 0, el=2, fov=50), sh("w3", "su", "close", "chest", -20, el=2, fov=44)]),
    # 24 우리는 함께 탑을 올랐다. 내가 외운 길로, 아무도 죽지 않았다 (복도를 오르는 일행)
    B(HALL, {"su": [0.0, 8.0, 180], "le": [-1.8, 9.6, 180], "mi": [1.8, 10.0, 180], "bo": [0.0, 11.4, 180]}, look="tw_dungeon",
      do=[walk("su", 0.0, -20.0, 0), walk("le", -1.8, -18.4, 0.15), walk("mi", 1.8, -18.0, 0.25), walk("bo", 0.0, -16.6, 0.35),
          dict(who="su", do="point", xy=[0.0, -26.0], at="w4"), fc("su", "smile"), fc("le", "smile"), fc("mi", "smile")],
      props=[panel("floor_50", -3.6, -10.0, 6.0, name="fl", hide="w5"), panel("floor_100", -3.6, -10.0, 6.0, name="fl2", show="w5")],
      shots=[sh(0, ["su", "le", "mi"], "wide", "chest", 0, el=10, fov=60, follow=True)],
      sfx=[["tw_counter_tick", "w5", 0.4]]),
    # 25 그리고 마침내, 100층 꼭대기 문 앞에 섰다 (구름 위 테라스, 거대한 돌문)
    B(TOP, {"su": [0.0, 13.0, 180], "le": [-2.4, 14.0, 180], "mi": [2.4, 14.4, 180], "bo": [-4.6, 15.0, 180]}, look="tw_top",
      do=[walk("su", 0.0, 6.0, 0), walk("le", -2.4, 7.4, 0.2), walk("mi", 2.4, 7.6, 0.3), walk("bo", -4.6, 8.4, 0.3),
          fc("su", "awe", "w3"), fc("le", "awe", "w3")],
      props=[P("door_top", DOOR[0], DOOR[1], 0, name="door"), P("crystal_knight", KNIGHT[0], KNIGHT[1], 0, name="knight"),
             panel("floor_100", 6.0, 4.0, 8.0, name="fl", show="w2")],
      shots=[sh(0, ["su", "le", "mi"], "wide", "high", 180, el=16, fov=70, move="push", amount=0.15, **W)],
      sfx=[["tw_wind_top", 0.0, 0.45], ["tw_levelup", "w2", 0.3]]),
    # 26 문에는 이렇게 새겨져 있었다. '천 번 죽은 자만, 이 문을 연다.'
    B(TOP, {"su": [0.0, 6.0, 180]}, look="tw_top",
      props=[P("door_top", DOOR[0], DOOR[1], 0, name="door"), mk("text", DOOR[0], DOOR[1] + 0.6, 11.0, 10, 4)],
      shots=[sh(0, "prop:text", 0.7, "chest", 0, el=-6, fov=48, move="push", amount=0.15, **W)],
      sfx=[["tw_sting", "w3", 0.35]]),
    # 27 999. 딱 한 번이 모자랐다
    B(TOP, {"su": [0.0, 6.0, 0]}, look="tw_top",
      do=[fc("su", "calm_sad"), pose("su", SAD, "w1", keep=True)],
      props=[panel("death_999", 0.0, 6.0, 6.2, name="d999")],
      shots=[sh(0, "su", "close", "chest", 10, el=4, fov=44, move="push", amount=0.15)],
      sfx=[["tw_counter_tick", 0.1, 0.45]]),
    # 28 그때, 문을 지키던 수정 기사가 눈을 떴다. 탑의 주인이었다
    B(TOP, {"su": [0.0, 6.0, 180], "le": [-2.4, 7.4, 180]}, look="tw_top",
      do=[fc("su", "shock", "w3"), fc("le", "shock", "w3"), dict(who="su", do="look", nod=-25, at="w3")],
      props=[P("door_top", DOOR[0], DOOR[1], 0, name="door"), P("crystal_knight", KNIGHT[0], KNIGHT[1], 0, name="knight")],
      fx=[spark("w3", 0.0, -7.0, 12.4, n=4, area=1.2)],
      shots=[sh(0, "prop:knight", 1.0, "chest", 0, el=-22, fov=60, move="push", amount=0.15, **W)],
      sfx=[["tw_crystal_hum", 0.0, 0.4], ["tw_sting", "w3", 0.5]]),
    # 29 탑의 주인: 죽은 자들이 잃은 레벨은, 모두 내 것이다
    B(TOP, {"su": [0.0, 6.0, 180]}, look="tw_top",
      props=[P("crystal_knight", KNIGHT[0], KNIGHT[1], 0, name="knight", hide="w2"),
             P("crystal_knight_reach", KNIGHT[0], KNIGHT[1], 0, name="knight2", show="w2")],
      shots=[sh(0, "prop:knight", 0.6, "high", 0, el=-10, fov=50, move="push", amount=0.1, **W)],
      sfx=[["tw_crystal_hum", 0.0, 0.45]]),
    # 30 주인의 몸속에서, 수천 개의 레벨 숫자가 빛나고 있었다
    B(TOP, {}, look="tw_top",
      props=[P("crystal_knight", KNIGHT[0], KNIGHT[1], 0, name="knight"), mk("chest", KNIGHT[0], KNIGHT[1], 9.0, 4, 4)],
      fx=[spark(0.4, 0.0, -7.0, 9.0, n=6, area=2.0), spark("w3", 0.0, -7.0, 8.0, n=6, area=2.2)],
      shots=[sh(0, "prop:chest", 0.6, "chest", 20, el=0, fov=44, move="push", amount=0.25, **W)],
      sfx=[["tw_crystal_hum", 0.0, 0.5]]),
    # 31 사라진 레벨은, 이놈이 전부 먹고 있었던 거다
    B(TOP, {"su": [0.0, 6.0, 180], "le": [-2.4, 7.4, 160]}, look="tw_top",
      do=[fc("su", "grit"), fc("le", "shock")],
      props=[P("crystal_knight", KNIGHT[0], KNIGHT[1], 0, name="knight")],
      shots=[sh(0, "su", "close", "chest", 200, el=2, fov=44, move="push", amount=0.15, **W)]),
    # 32 주인의 손짓 한 번에, 레온 일행이 모두 쓰러졌다
    B(TOP, {"su": [0.0, 6.0, 180], "le": [-3.0, 3.6, 180], "mi": [3.0, 3.8, 180], "bo": [-6.0, 4.6, 200]}, look="tw_top",
      do=[hold("le", "sword_leon", 0, "w2"), fc("le", "grit"), fc("mi", "grit"), fc("bo", "grit"),
          dict(who="le", do="fall_back", at="w2"), dict(who="mi", do="fall_back", at="w2+0.15"), dict(who="bo", do="fall_back", at="w2+0.3"),
          fc("le", "pain", "w2"), fc("mi", "pain", "w2"), fc("bo", "pain", "w2"), fc("su", "shock", "w3")],
      props=[P("crystal_knight", KNIGHT[0], KNIGHT[1], 0, name="knight", hide="w1"),
             P("crystal_knight_reach", KNIGHT[0], KNIGHT[1], 0, name="knight2", show="w1")],
      fx=[spark("w2", 0.0, 2.0, 3.0, n=8, area=4.0)],
      shots=[sh(0, ["le", "mi", "bo", "prop:knight"], "wide", "high", 160, el=14, fov=68, **W)],
      sfx=[["tw_light_flow", "w1+0.2", 0.6], ["tw_death", "w2+0.2", 0.4]]),
    # 33 레온: 도망쳐, 시우! 너라도 살아!
    B(TOP, {}, look="tw_top",
      do=[lie("le", -3.0, 2.0, yaw=90, at=0, f="pain"), fc("le", "scream", "w1")],
      shots=[sh(0, "le", "close", "high", 0, el=30, fov=46)]),
    # 34 시우: 아뇨. 죽는 건, 제가 제일 잘하거든요
    B(TOP, {"su": [0.0, 6.0, 180]}, look="tw_top",
      do=[fc("su", "smile"), fc("su", "determined", "w3")],
      shots=[sh(0, "su", "close", "chest", 200, el=0, fov=44, move="push", amount=0.15, **W)]),
    # 35 나는 주인 앞으로 걸어가, 1000번째로 쓰러졌다
    B(TOP, {"su": [0.0, 6.0, 180]}, look="tw_top",
      do=[walk("su", 0.0, -2.0, 0), fc("su", "determined"), dict(who="su", do="fall_back", at="w4"), fc("su", "sleep", "w4+0.3")],
      props=[P("crystal_knight_reach", KNIGHT[0], KNIGHT[1], 0, name="knight")],
      shots=[sh(0, ["su", "prop:knight"], "wide", "chest", 150, el=6, fov=62, **W)],
      sfx=[["tw_death", "w4", 0.6]]),
    # 36 그 순간, 숫자가 1000으로 바뀌며 문이 열렸다
    B(TOP, {}, look="tw_top",
      do=[lie("su", 0.0, -2.0, yaw=0, at=0, f="sleep")],
      props=[P("crystal_knight", KNIGHT[0], KNIGHT[1], 0, name="knight"), panel("death_999", 0.0, -1.0, 4.0, name="d999", hide="w2"),
             panel("death_1000", 0.0, -1.0, 4.0, name="d1000", show="w2"),
             P("door_top", DOOR[0], DOOR[1], 0, name="door", hide="w4"), P("door_top_open", DOOR[0], DOOR[1], 0, name="door2", show="w4")],
      fx=[spark("w2", 0.0, -1.0, 4.0, n=6, area=1.6)],
      shots=[sh(0, "su", "medium", "high", 0, el=30, fov=52), sh("w3", "prop:door", 1.0, "chest", 0, el=4, fov=66, move="push", amount=0.15, **W)],
      sfx=[["tw_counter_tick", "w2", 0.6], ["tw_sting", "w2+0.1", 0.5], ["tw_door_rumble", "w4", 0.7]]),
    # 37 나는 1층이 아니라, 문 안에서 눈을 떴다
    B(HEART, {}, look="tw_heart",
      do=[lie("su", 0.0, 7.0, yaw=0, at=0, f="sleep"), fc("su", "awe", "w2"), dict(who="su", do="get_up", at="w3")],
      shots=[sh(0, "su", "medium", "high", 20, el=34, fov=52)],
      sfx=[["tw_respawn", "w2", 0.5], ["tw_crystal_hum", 0.0, 0.3]]),
    # 38 그곳엔 탑의 심장이 뛰고 있었다. 주인의 힘이 나오는 수정이었다
    B(HEART, {"su": [0.0, 7.0, 180]}, look="tw_heart",
      do=[fc("su", "awe")],
      props=[P("heart_crystal", CORE[0], CORE[1], CORE[2], name="core")],
      shots=[sh(0, ["su", "prop:core"], "wide", "chest", 180, el=-6, fov=64, move="push", amount=0.15, **W)],
      sfx=[["tw_crystal_hum", 0.0, 0.55], ["tw_heartbeat", 0.6, 0.4]]),
    # 39 탑의 주인: 안 된다! 거기서 나와라!
    B(TOP, {}, look="tw_top",
      props=[P("crystal_knight_reach", KNIGHT[0], KNIGHT[1], 0, name="knight", yaw=180), P("door_top_open", DOOR[0], DOOR[1], 0, name="door")],
      shots=[sh(0, "prop:knight", 0.7, "chest", 150, el=-14, fov=54, move="push", amount=0.2, **W)],
      sfx=[["tw_golem_step", 0.2, 0.5]]),
    # 40 나는 수정을 향해, 레벨 1의 주먹을 날렸다
    B(HEART, {"su": [0.0, 7.0, 180]}, look="tw_heart",
      do=[run("su", 0.0, 0.6, 0), fc("su", "scream"), pose("su", PUNCH, "w3", keep=True)],
      props=[P("heart_crystal", CORE[0], CORE[1], CORE[2], name="core"), panel("lv_1", 2.4, 2.0, 5.6, name="lv")],
      shots=[sh(0, "su", "medium", "chest", 120, el=4, fov=54, follow=True, **W)],
      sfx=[["tw_sword_hit", "w3+0.1", 0.6]]),
    # 41 수정이 깨지자, 갇혀 있던 레벨들이 빛이 되어 쏟아졌다
    B(HEART, {"su": [0.0, 0.6, 180]}, look="tw_heart",
      do=[pose("su", BLOCK, "w1", keep=True), fc("su", "awe", "w1")],
      props=[P("heart_crystal", CORE[0], CORE[1], CORE[2], name="core", hide="w1"),
             P("heart_shatter", CORE[0], CORE[1], CORE[2], name="shatter", show="w1")] +
            [fly("level_orb", "orb%d" % k, [("w1", 0.0, -4.0, 5.0), ("w5", (-9.0, -4.0, 4.0, 9.0, 0.0)[k], (2.0, 8.0, 9.0, 3.0, 10.0)[k], 14.0)], show="w1")
             for k in range(5)],
      fx=[spark("w1", 0.0, -4.0, 5.0, n=10, area=2.4), spark("w4", 0.0, -2.0, 8.0, n=8, area=4.0)],
      shots=[sh(0, ["su", "prop:core"], "wide", "chest", 160, el=4, fov=66, move="pull", amount=0.15, **W)],
      sfx=[["tw_crystal_shatter", "w1", 0.8], ["tw_light_flow", "w3", 0.6]]),
    # 42 빛은 저마다 원래 주인에게 돌아갔다. 레온 일행도 눈을 떴다
    B(TOP, {}, look="tw_victory",
      do=[lie("le", -3.0, 2.0, yaw=90, at=0, f="sleep"), lie("mi", 3.0, 2.4, yaw=270, at=0, f="sleep"),
          dict(who="le", do="get_up", at="w5"), dict(who="mi", do="get_up", at="w5+0.3"), fc("le", "awe", "w5"), fc("mi", "awe", "w5")],
      props=[P("door_top_open", DOOR[0], DOOR[1], 0, name="door")] +
            [fly("level_orb", "orb%d" % k, [(0.0, x, y - 4, 14.0), ("w4", x, y, 3.0)], hide="w4+0.1") for k, (x, y) in enumerate([(-3.0, 2.0), (3.0, 2.4)])],
      fx=[spark("w4", -3.0, 2.0, 2.0, n=6, area=1.4), spark("w4", 3.0, 2.4, 2.0, n=6, area=1.4)],
      shots=[sh(0, ["le", "mi"], "wide", "high", 0, el=26, fov=62, move="push", amount=0.15)],
      sfx=[["tw_light_flow", 0.2, 0.5], ["tw_respawn", "w4", 0.5]]),
    # 43 힘을 잃은 주인은, 작은 돌 인형이 되어 굴러떨어졌다
    B(TOP, {"le": [-3.0, 2.0, 160]}, look="tw_victory",
      do=[fc("le", "laugh", "w4")],
      props=[P("crystal_knight", KNIGHT[0], KNIGHT[1], 0, name="knight", hide="w2"),
             fly("stone_doll", "doll", [("w2", 0.0, -8.0, 3.0), ("w3", 0.6, -5.0, 0.0), ("w4", 1.2, -2.0, 0.0)], show="w2"),
             mk("view", 0.0, -6.0, 1.0, 8, 4)],
      fx=[spark("w2", 0.0, -8.0, 6.0, n=8, area=3.0)],
      shots=[sh(0, "prop:view", 1.0, "chest", 0, el=10, fov=60, move="push", amount=0.15, **W)],
      sfx=[["tw_crumble", "w2", 0.5], ["tw_slime_hop", "w3", 0.3], ["tw_slime_hop", "w4", 0.3]]),
    # 44 그리고 탑이, 문을 연 자에게 보상을 내렸다. 죽은 횟수만큼의 레벨 (Lv.1 -> Lv.1000, 영웅 망토)
    B(TOP, {"su": [0.0, 6.0, 0], "sx": [0.0, 6.0, 0]}, look="tw_victory",
      do=[fc("su", "awe"), fc("sx", "proud", "w5")] + swap("su", "sx", "w5"),
      props=[P("door_top_open", DOOR[0], DOOR[1], 0, name="door"), panel("lv_1", 0.0, 6.0, 6.4, name="lv", hide="w6"),
             panel("lv_1000", 0.0, 6.0, 6.4, name="lv2", show="w6")],
      fx=[spark("w4", 0.0, 6.0, 3.0, n=10, area=2.0), spark("w6", 0.0, 6.0, 6.4, n=8, area=1.6)],
      shots=[sh(0, "su", "medium", "chest", 0, el=4, fov=52, move="push", amount=0.2)],
      sfx=[["tw_light_flow", "w3", 0.5], ["tw_levelup", "w6", 0.7], ["tw_counter_tick", "w6+0.1", 0.4]]),
    # 45 미아: 레벨 1000?! 천 번 죽은 값이야?
    B(TOP, {"mi": [3.0, 2.4, 300], "bo": [5.4, 1.0, 300]}, look="tw_victory",
      do=[hold("mi", "staff_mia", 0), fc("mi", "shock"), fc("mi", "laugh", "w2"), fc("bo", "awe")],
      shots=[sh(0, "mi", "close", "chest", 0, el=2, fov=44, move="push", amount=0.15)]),
    # 46 탑의 바보는 그날, 탑의 첫 번째 정복자가 됐다 (광장, 환호하는 사람들)
    B(PLAZA, {"sx": [0.0, 3.0, 0], "le": [-2.6, 2.0, 20], "mi": [2.6, 2.2, 340], "bo": [-5.0, 1.0, 20],
              "t0": [-4.0, 8.0, 180], "t1": [3.0, 9.0, 180], "t2": [-8.0, 6.0, 140], "t3": [7.0, 6.4, 220], "t4": [0.0, 10.0, 180], "t5": [-1.6, 7.0, 170]},
      look="tw_victory",
      do=[fc("sx", "smile"), fc("le", "proud"), fc("mi", "smile"), fc("bo", "laugh")] +
         [fc("t%d" % k, "laugh") for k in range(6)] + [pose("t%d" % k, CHEER, "w%d" % (1 + k % 3)) for k in range(6)],
      props=[P("door_plaza", DOOR[0], DOOR[1], 0, name="door"), P("banner_guild", -9.0, -6.0, 0, name="banner")],
      shots=[sh(0, ["sx", "le", "mi"], "wide", "chest", 0, el=8, fov=62, move="push", amount=0.12)],
      sfx=[["tw_levelup", "w4", 0.4]]),
    # 47 그러니까 죽어도 괜찮다. 포기만 하지 않는다면 (시우와 끝없는 탑)
    B(PLAZA, {"sx": [0.0, 4.0, 0]}, look="tw_victory",
      do=[fc("sx", "smile"), dict(who="sx", do="turn", yaw=180, at="w3"), dict(who="sx", do="look", nod=-20, at="w4")],
      props=[P("door_plaza", DOOR[0], DOOR[1], 0, name="door"), panel("lv_1000", 0.0, 4.0, 6.4, name="lv")],
      shots=[sh(0, "sx", "close", "chest", 0, el=2, fov=44), sh("w3", "sx", "wide", "chest", 180, el=-16, fov=70, move="pull", amount=0.2, **W)],
      sfx=[["tw_wind_top", 0.0, 0.35]]),
]
assert len(BEATS) == 48, len(BEATS)

# ------------------------------------------------------------------ 음악·목소리
MUSIC_DIR = "/mnt/project-files/19편_999번_죽은_소년/music/"
MUSIC = [(0, "1_시작_8bit_adventure.wav", 0.0, 0.0),
         (6, "2_기억_mysterious_harp.wav", 0.0, 0.0),
         (10, "3_보스전_epic_heroism.wav", 0.0, 0.0),
         (23, "4_오르는길_inspirational.wav", 0.0, 0.0),
         (28, "5_탑의주인_suspense_brass.wav", 0.0, 0.0),
         (36, "6_승리_epic_triumph.wav", 0.0, 0.0)]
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



# ------------------------------------------------------------------ 표정: 일반 이름 -> 19편 표정 (tw_<인물>_<표정>)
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
WHO = {"su": "siu", "sx": "siu", "le": "leon", "mi": "mia", "bo": "bor"}


def _have(n):
    return os.path.exists(os.path.join(FACE_DIR, n + ".png")) or any(f.startswith(n + ".") for f in os.listdir(FACE_DIR))


def sp_face(who, f):
    if not f or f.startswith("tw_"):
        return f
    base = WHO.get(who, "extra")
    e = GEN.get(f, f)
    for c in [e] + FALLBACK.get(e, []) + ["neutral"]:
        if _have("tw_%s_%s" % (base, c)):
            return "tw_%s_%s" % (base, c)
    return f


def map_faces(beats):
    for b in beats:
        for d in b["do"]:
            if "face" in d:
                d["face"] = sp_face(d["who"], d["face"])


def main():
    eng, vdir = sys.argv[1], sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else "death_tower"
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
