# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (16편): "저주로 고양이가 된 전설의 검사".

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- 내레이션: tts.py 줄별 wav 를 감정 태그(쉼/음량)로 이어 붙여 TOTAL 초(2분 45초)로 맞춤
- 게임 시스템 음성(sys): 살짝 겹친 맑은 울림
- 자막: 엔진 자막은 끄고 subs.json 으로 overlay.py 에서 아래 자막 하나 (3편 스타일 테두리)
- 인물: 직접 만든 ct_ 캐릭터 (머릿결 헤어 + 만화 표정, 코르소 지시 "표정 원래꺼"), 넘어짐/눕기 바닥 효과 없음
- 고양이 호떡: 소품(cat_*) 변형을 켜고 끄며 움직임 (말할 때 cat_sit <-> cat_sit_talk 번갈아)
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


def B(set_, place, do=(), shots=(), sfx=(), props=(), look=None, fx=(), turkeys=(), flying=None):
    b = dict(set=set_, place=dict(place), do=list(do), shots=list(shots), sfx=[list(s) for s in sfx],
             fx=[list(f) for f in fx], life=[0, 0], props=list(props))
    if look:
        b["look"] = look
    if turkeys:
        b["turkeys"] = list(turkeys)
    if flying:
        b["flying"] = dict(flying)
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

CAST_MAP = {"db": "ct_danbi", "dc": "ct_ducheol", "ch": "ct_cheonhwi", "gd": "ct_guard", "yh": "ct_yahon"}
for _i in range(4):
    CAST_MAP["s%d" % _i] = "ct_skel%d" % _i
for _i in range(6):
    CAST_MAP["v%d" % _i] = "ct_vil%d" % _i
MARKET, SMITHY, GATE, PEAK, ALLEY = "ct_market", "ct_smithy", "ct_gate", "ct_peak", "ct_alley"
DSHOP = (-7.0, -9.0)            # 두철 대장간 정면
DUCH = (-7.0, -5.0, 0)          # 두철 서는 자리
STALL = (5.0, -2.0)             # 단비 노점 매대 (윗면 2.4)
DANBI_ST = (5.0, -4.0, 0)       # 단비 노점 자리
GUEST = (5.0, 0.0, 180)
ANVIL = (0.0, -3.0)             # 대장간 모루 (윗면 2.0)
FORGE = (-6.0, -7.0)
RACK = (5.0, -8.6)
DOOR = (0.0, 11.0)
COUNTER = (7.0, 4.0)            # 계산대 (윗면 2.4)
SEAT = (-3.0, 2.0)              # 단비 의자 (앉는 면 2.0, +y 를 봄)
LAP_Z = 2.75                    # 의자에 앉은 단비 무릎 위 높이
SEAL = (0.0, -6.0)
GATE_C = (0.0, -8.0)
ALLEY_CAT = (2.5, 2.0)

SWING_UP = {"rarm.swing": 150, "rarm.raise": 20, "larm.swing": 40, "torso.twist": 20, "torso.pitch": -6,
            "lleg.swing": 24, "rleg.swing": -18, "head.nod": -10}            # 아래에서 위로 베어 올림
STANCE = {"rarm.swing": 40, "rarm.raise": -10, "larm.swing": 30, "lleg.swing": 22, "rleg.swing": -16,
          "torso.pitch": 8, "head.nod": -4}                                   # 왼발 반 걸음, 검을 아래로
SHIELD_ARM = {"larm.swing": 80, "larm.raise": 20, "rarm.swing": 40, "torso.pitch": 4}
HUG_CAT = {"arms.swing": (62, 62), "arms.raise": (-30, -30), "torso.pitch": 14, "head.nod": 16}
HAMMER_GUARD = {"rarm.swing": 120, "rarm.raise": 10, "larm.swing": 60, "larm.raise": -30, "torso.pitch": 10}
BLOCK = {"arms.swing": (70, 70), "arms.raise": (30, 30), "torso.pitch": 6, "lleg.swing": 18, "rleg.swing": -14,
         "head.nod": -4}                                                       # 두 팔 벌려 막아섬
CAST_SPELL = {"rarm.swing": 100, "rarm.raise": 30, "larm.swing": 10, "torso.twist": -18, "head.nod": -6}
SELL = {"rarm.swing": 80, "rarm.raise": -6, "head.nod": 4, "larm.swing": 10}
SCOFF = {"arms.swing": (-12, -12), "arms.raise": (34, 34), "torso.pitch": -10, "head.nod": -12, "head.tilt": 8}
HOLD_FRONT = {"arms.swing": (60, 60), "arms.raise": (-24, -24), "head.nod": 14}
SKEL_MARCH = {"larm.swing": 60, "larm.raise": 18, "rarm.swing": 70, "torso.pitch": 8}


def cat(var, x, y, z=0.0, yaw=0.0, show=None, hide=None, name=None, path=None, toggles=None, scale=1.0):
    d = P(var, x, y, z, name=name or var, yaw=yaw, scale=scale)
    if show is not None:
        d["show"] = show
    if hide is not None:
        d["hide"] = hide
    if path:
        d["path"] = path
    if toggles:
        d["toggles"] = toggles
    return d


def cat_talk(x, y, z=0.0, yaw=0.0, t0=0.0, t1="w99", step=0.2, n=24, base="cat_sit", talk="cat_sit_talk", tag="c"):
    """말하는 고양이: base 와 talk 를 step 초마다 번갈아 켬 (t0 부터 n 번, 그 뒤엔 base)."""
    tb, tt = [[0.0, True]], [[0.0, False]]
    for k in range(n):
        t = (t0 if isinstance(t0, (int, float)) else 0.0) + k * step
        on = k % 2 == 0
        tb.append([round(t, 3), not on]); tt.append([round(t, 3), on])
    tb.append([round(t0 + n * step, 3), True]); tt.append([round(t0 + n * step, 3), False])
    return [cat(base, x, y, z, yaw, name=tag + "_b", toggles=tb), cat(talk, x, y, z, yaw, name=tag + "_t", toggles=tt)]


def rack():
    return P("sword_rack", RACK[0], RACK[1], 0.0, name="rack")


def counter():
    return P("counter", COUNTER[0], COUNTER[1], 0.0, name="counter")


def smithy_base():
    return [rack()]                      # 모루·계산대·의자는 세트(ct_smithy)에 있음


def seal(cracked=False, show=None, hide=None, name="seal"):
    d = P("seal_stone_cracked" if cracked else "seal_stone", SEAL[0], SEAL[1], 0.0, name=name)
    if show is not None:
        d["show"] = show
    if hide is not None:
        d["hide"] = hide
    return d


SKELS = ("s0", "s1", "s2", "s3")
VILS = ("v0", "v1", "v2", "v3", "v4", "v5")

BEATS = [
    # 0 나는 고양이, 호떡이다. (계산대 위 뚱뚱한 고양이가 눈을 뜨고 카메라를 봄)
    B(SMITHY, {}, look="ct_forge_night",
      props=smithy_base() + [cat("cat_curl", COUNTER[0], COUNTER[1], 2.4, 200, hide="w1", name="c0"),
                                 cat("cat_sit", COUNTER[0], COUNTER[1], 2.4, 200, show="w1", name="c1"),
                                 mk("catv", COUNTER[0], COUNTER[1], 2.4, 1.6, 1.7)],
      shots=[sh(0, "prop:catv", 0.55, "chest", 200, world_az=True, el=8, fov=50, move="push", amount=0.3)],
      sfx=[["ct_purr", 0.0, 0.35], ["ct_forge_fire", 0.0, 0.25]]),
    # 1 백 년 전엔, 마왕을 봉인한 검사 천휘였다. (봉우리, 사람 천휘가 봉인석에 검을 꽂음)
    B(PEAK, {"ch": [0, -1.0, 0]}, look="ct_night_red",
      do=[fc("ch", "determined"), hold("ch", "flex_sword_silver", 0), pose("ch", RAISE_PIN, 0), pose("ch", HAMMER_DN, "w3", keep=True)],
      props=[seal(False, name="seal"), mk("pk", 0, -3, 4.0, 10, 9)],
      shots=[sh(0, "prop:pk", 1.0, "low", 0, world_az=True, el=-10, fov=58), sh("w3", "ch", "medium", "chest", 30, el=4, move="push", amount=0.2)],
      sfx=[["ct_moon_slash", "w3", 0.5], ["ct_seal_lock", "w3+0.2", 0.55]],
      fx=[spark("w3+0.2", SEAL[0], SEAL[1] + 2.2, 3.0, n=16, area=2.5)]),
    # 2 그날, 마왕의 마지막 저주가 나를 고양이로 만들었다. (검은 띠가 감고 -> 사람이 사라지고 고양이)
    B(PEAK, {"ch": [0, -1.0, 0]}, look="ct_night_red",
      do=[fc("ch", "pain", "w1"), dict(who="ch", do="hide", at="w5")],
      props=[seal(False), P("curse_ribbon", 0, -1.0, 2.0, name="cr", show="w1", hide="w5+0.3"),
             cat("cat_cursed", 0, -1.0, 0.0, 0, show="w5", name="cc"), mk("cv2", 0, -1.0, 0.0, 1.6, 1.7)],
      shots=[sh(0, "ch", "medium", "chest", -20, el=4), sh("w5", "prop:cv2", 0.45, "chest", 0, world_az=True, el=10, fov=50, move="push", amount=0.2)],
      sfx=[["ct_dark_thunder", "w1", 0.45], ["ct_curse_release", "w5", 0.3], ["ct_meow", "w6", 0.4]],
      fx=[["impact", "w5", dict(pos=[0, -1.0, 1.5], n=10, radius=1.6)]]),
    # 3 빗속에 쓰러진 나를, 이 아이가 주웠다. (비 오는 골목, 단비가 우산 없이 다가와 품에 안음)
    B(ALLEY, {"db": [-1.5, 6, 200]}, look="ct_rain",
      do=[fc("db", "worried"), walk("db", ALLEY_CAT[0] - 0.4, ALLEY_CAT[1] + 1.8, 0), fc("db", "teary", "w3"),
          pose("db", HUG_CAT, "w4", keep=True)],
      props=[cat("cat_wet", ALLEY_CAT[0], ALLEY_CAT[1], 0.0, 160, hide="w4", name="cw"),
             cat("cat_curl", ALLEY_CAT[0] - 0.4, ALLEY_CAT[1] + 0.9, 2.2, 90, show="w4", name="ch_in_arms"),
             mk("al", ALLEY_CAT[0], ALLEY_CAT[1], 0.0, 2.0, 1.2)],
      shots=[sh(0, "prop:al", 0.5, "chest", 160, world_az=True, el=10, fov=52), sh("w3", "db", "close", "chest", 180, world_az=True, el=4, move="push", amount=0.15)],
      sfx=[["ct_rain", 0.0, 0.4], ["ct_meow", 0.6, 0.25]]),
    # 4 단비. 낡은 대장간의, 열세 살 대장장이다. (모루 위 망치질, 불꽃)
    B(SMITHY, {"db": [0, -4.8, 0]}, look="ct_forge_night",
      do=[hold("db", "hammer", 0), fc("db", "determined"), pose("db", HAMMER_UP, 0), pose("db", HAMMER_DN, 0.5), pose("db", HAMMER_UP, 1.0),
          pose("db", HAMMER_DN, 1.5), fc("db", "smile", "w3"), pose("db", HAMMER_UP, 2.2), pose("db", HAMMER_DN, 2.7)],
      props=smithy_base() + [P("flex_sword", ANVIL[0], ANVIL[1], 2.05, name="blade", yaw=90),
                             cat("cat_sit", -4.0, -1.0, 0.0, 330, name="c4")],
      shots=[sh(0, "db", "medium", "chest", 20, el=6, fov=54), sh("w3", "db", "close", "chest", -15, el=2, move="push", amount=0.15)],
      sfx=[["ct_hammer_clang", 0.5, 0.5], ["ct_hammer_clang", 1.5, 0.5], ["ct_hammer_clang", 2.7, 0.5], ["ct_forge_fire", 0.0, 0.25]],
      fx=[spark(0.5, ANVIL[0], ANVIL[1], 2.3, n=8, area=0.6), spark(1.5, ANVIL[0], ANVIL[1], 2.3, n=8, area=0.6),
          spark(2.7, ANVIL[0], ANVIL[1], 2.3, n=8, area=0.6)]),
    # 5 호떡아, 오늘은 꼭 검 하나 팔고 올게. (검을 등에 메고 고양이에게 손 흔듦)
    B(SMITHY, {"db": [1.5, 6, 180]}, look="ct_forge_day",
      do=[fc("db", "cheer"), hold("db", "flex_sword", 0), pose("db", WAVE_SMALL, "w1"), walk("db", 1.5, 10.0, "w5")],
      props=smithy_base() + [cat("cat_sit", 0.5, 2.5, 0.0, 10, name="c5")],
      shots=[sh(0, "db", "medium", "chest", 0, el=4, fov=54), sh("w3", "prop:c5", 0.5, "chest", 40, world_az=True, el=6, fov=50)]),
    # 6 또 그 휘어지는 칼이냐? 그건 검이 아니라 부지깽이지. (장터, 두철이 비웃음, 사람들 웃음)
    B(MARKET, {"dc": [2.4, -0.6, 30], "db": [5.0, -4.0, 0], "v0": [7.2, 1.0, 330], "v1": [-0.5, -1.8, 20]}, look="ct_day",
      do=[fc("dc", "smug"), pose("dc", SCOFF, 0), pose("dc", POINT, "w3"), fc("dc", "laugh", "w6"), fc("db", "worried", "w2"),
          fc("v0", "laugh", "w6"), fc("v1", "laugh", "w6"), pose("v0", LAUGH, "w6"), pose("v1", LAUGH, "w6")],
      props=[P("market_stall", STALL[0], STALL[1], 0.0, name="stall"), P("flex_sword", STALL[0], STALL[1], 2.45, name="sb", yaw=90),
             P("price_sign", STALL[0] + 1.6, STALL[1] + 0.6, 2.45, name="sign")],
      shots=[sh(0, "dc", "medium", "chest", 15, el=2, fov=52), sh("w5", ["dc", "db"], "medium", "chest", 0, world_az=True, el=8, fov=58)],
      sfx=[["ct_crowd_chatter", 0.0, 0.3]]),
    # 7 단비의 검은, 한 자루도 팔리지 않았다. (노을, 빈 장터, 혼자 남은 단비)
    B(MARKET, {"db": list(DANBI_ST)}, look="ct_dawn",
      do=[pose("db", SAD, 0, keep=True), fc("db", "calm_sad")],
      props=[P("market_stall", STALL[0], STALL[1], 0.0, name="stall"), P("flex_sword", STALL[0], STALL[1], 2.45, name="sb", yaw=90),
             P("price_sign", STALL[0] + 1.6, STALL[1] + 0.6, 2.45, name="sign")],
      shots=[sh(0, ["db"], "medium", "chest", 10, world_az=True, el=10, fov=56, move="push", amount=-0.2)]),
    # 8 그 검이 휘는 건, 백 번을 접어 두드렸기 때문인데. (밤 대장간, 휘는 검 결 클로즈업 + 고양이 시선)
    B(SMITHY, {}, look="ct_forge_night",
      props=smithy_base() + [P("flex_sword_bent", ANVIL[0], ANVIL[1], 2.05, name="bent", yaw=90),
                             cat("cat_sit", 2.2, -1.2, 0.0, 240, name="c8"), mk("bv", ANVIL[0], ANVIL[1], 2.0, 3.0, 0.6)],
      shots=[sh(0, "prop:bv", 0.4, "chest", 20, world_az=True, el=24, fov=44, move="push", amount=0.2),
             sh("w3", "prop:c8", 0.5, "chest", 240, world_az=True, el=6, fov=48)],
      sfx=[["ct_spring_ping", 0.5, 0.35], ["ct_forge_fire", 0.0, 0.25]]),
    # 9 괜찮아. 언젠간 누가 알아봐 주겠지. (화덕 앞에 앉아 웃는 단비)
    B(SMITHY, {"db": [SEAT[0], SEAT[1], 0]}, look="ct_forge_night",
      do=[dict(who="db", do="sit", on="chair", at=0), fc("db", "calm_sad"), fc("db", "smile", "w2")],
      props=smithy_base() + [cat("cat_sit", SEAT[0] + 1.6, SEAT[1] - 0.6, 0.0, 250, name="c9")],
      shots=[sh(0, "db", "close", "chest", 20, el=2, fov=46, move="push", amount=0.15)],
      sfx=[["ct_forge_fire", 0.0, 0.3]]),
    # 10 그래도 단비 무릎 위의 밤은, 나쁘지 않았다. (무릎 위에 말아 자는 고양이, 쓰다듬음)
    B(SMITHY, {"db": [SEAT[0], SEAT[1], 0]}, look="ct_forge_night",
      do=[dict(who="db", do="sit", on="chair", at=0), fc("db", "smile"), pose("db", HANDS_LOOK, "w2", keep=True)],
      props=smithy_base() + [cat("cat_curl", SEAT[0], SEAT[1] + 0.9, LAP_Z, 0, name="c10")],
      shots=[sh(0, "db", "medium", "chest", 25, el=22, fov=52, move="push", amount=0.2)],
      sfx=[["ct_purr", 0.3, 0.4], ["ct_forge_fire", 0.0, 0.25]]),
    # 11 그런데 자정, 북쪽 산의 봉인석에 금이 갔다.
    B(PEAK, {}, look="ct_night_red",
      props=[seal(False, hide="w4"), seal(True, show="w4", name="sealc"), mk("sv", SEAL[0], SEAL[1], 6, 6, 12)],
      shots=[sh(0, "prop:sv", 1.0, "chest", 0, world_az=True, el=-6, fov=56, move="push", amount=0.25)],
      sfx=[["ct_stone_crack", "w4", 0.7]], fx=[["impact", "w4", dict(pos=[0, -4, 6], n=10, radius=2.0)]]),
    # 12 검은 번개가 내리치고, 하늘이 붉게 물들었다. (마을 위 번개, 와이드)
    B(MARKET, {}, look="ct_night_red",
      props=[P("dark_bolt", -4, -30, 0, name="bolt", show="w1", hide="w2+0.4"), P("dark_bolt", 6, -34, 0, name="bolt2", show="w3", hide="w4+0.4"),
             mk("sky", 0, -12, 8, 26, 14)],
      shots=[sh(0, "prop:sky", 1.0, "chest", 0, world_az=True, el=-4, fov=64, move="push", amount=0.12)],
      sfx=[["ct_dark_thunder", "w1", 0.7], ["ct_dark_thunder", "w3", 0.6]]),
    # 13 백 년 만이구나. 천휘, 네 냄새가 난다. (봉인석 틈에서 걸어 나오는 마왕)
    B(PEAK, {"yh": [0, -2.5, 0]}, look="ct_night_red",
      do=[fc("yh", "smug"), walk("yh", 0, 2.0, 0), dict(who="yh", do="look", nod=-8, at="w3")],
      props=[seal(True, name="sealc")],
      shots=[sh(0, "yh", "medium", "low", 0, el=-12, fov=54), sh("w3", "yh", "close", "chest", 15, el=-4, move="push", amount=0.25)],
      sfx=[["ct_dark_thunder", 0.0, 0.3]]),
    # 14 해골 기사들이, 마을로 쏟아져 내려왔다. (성문 앞 돌길로 달려옴)
    B(GATE, dict({a: [(-3 + 2 * k), -16 - (k % 2) * 2, 0] for k, a in enumerate(SKELS)}), look="ct_night_red",
      do=[dict(who=a, do="run", to=[(-4.5 + 3 * k), 4], at=0.1 * k) for k, a in enumerate(SKELS)] +
         [hold(a, "rusty_blade", 0) for a in SKELS] + [fc(a, "neutral") for a in SKELS],
      props=[mk("gv", 0, -4, 0.0, 14, 5)],
      shots=[sh(0, "prop:gv", 1.0, "high", 0, world_az=True, el=18, fov=62), sh("w2", ["s0", "s1"], "medium", "chest", 0, el=4)],
      sfx=[["ct_bone_rattle", 0.1, 0.5], ["ct_bone_rattle", "w2", 0.45]]),
    # 15 막아라! 마을 입구를 지켜라! (경비대장)
    B(GATE, {"gd": [0, -4, 180], "dc": [-2.5, -5, 180]}, look="ct_night_red",
      do=[fc("gd", "scream"), pose("gd", SHOUT, 0), fc("dc", "grit"), hold("dc", "heavy_sword", 0), pose("dc", READY, "w1", keep=True)],
            shots=[sh(0, "gd", "close", "chest", 0, el=0, fov=46, move="push", amount=0.2)]),
    # 16 두철 장인의 검들은, 해골 방패에 닿자마자 부러졌다.
    B(GATE, {"dc": [-2.6, 3, 90], "s0": [0.6, 3, 270]}, look="ct_night_red",
      do=[fc("dc", "grit"), hold("dc", "heavy_sword", 0, until="w4"), pose("dc", SLASH, "w4"), hold("s0", "skull_shield", 0),
          pose("s0", SHIELD_ARM, 0, keep=True), fc("dc", "shock", "w4+0.3")],
      props=[P("broken_sword", -1.0, 3.6, 0.0, name="bk", show="w4+0.1")],
      shots=[sh(0, ["dc", "s0"], "medium", "chest", 0, world_az=True, el=4, fov=56), sh("w4", "dc", "medium", "chest", 30, el=2)],
      sfx=[["ct_blade_snap", "w4", 0.7]], fx=[spark("w4", -1.0, 3.0, 3.0, n=10, area=0.8)]),
    # 17 내 검이... 내 검이 전부 부러져?
    B(GATE, {"dc": [-1.2, -2, 180]}, look="ct_night_red",
      do=[fc("dc", "shock"), pose("dc", HANDS_LOOK, 0, keep=True), fc("dc", "fear", "w3")],
      props=[P("broken_sword", -1.2, -0.4, 0.0, name="bk")],
      shots=[sh(0, "dc", "close", "chest", 10, el=0, fov=44, move="push", amount=0.25)]),
    # 18 해골 기사들이, 대장간 문을 부수고 들어왔다.
    B(SMITHY, {"s1": [-1.5, 12.5, 180], "s2": [1.5, 13, 180]}, look="ct_forge_night",
      do=[hold("s1", "rusty_blade", 0), hold("s2", "rusty_blade", 0), walk("s1", -1.5, 7.5, "w2"), walk("s2", 1.5, 8.0, "w2+0.2")],
      props=smithy_base() + [P("door_broken", DOOR[0], DOOR[1] - 1.0, 0.0, name="door", show="w2")],
      shots=[sh(0, ["s1", "s2"], "medium", "chest", 180, world_az=True, el=4, fov=56)],
      sfx=[["ct_door_smash", "w2", 0.75], ["ct_bone_rattle", "w3", 0.45]], fx=[["impact", "w2", dict(pos=[0, 10.5, 2.5], n=12, radius=2.0)]]),
    # 19 단비는 망치를 들고, 나를 감싸 안았다.
    B(SMITHY, {"db": [0, 1.0, 180]}, look="ct_forge_night",
      do=[hold("db", "hammer", 0), fc("db", "fear"), pose("db", HAMMER_GUARD, "w2", keep=True), fc("db", "grit", "w3")],
      props=smithy_base() + [cat("cat_curl", 0.3, 0.6, 2.3, 90, name="c19")],
      shots=[sh(0, "db", "medium", "chest", 0, el=2, fov=52, move="push", amount=0.15)]),
    # 20 호떡이는 건드리지 마! (해골 둘이 다가옴)
    B(SMITHY, {"db": [0, 1.0, 180], "s1": [-1.5, 5.5, 0], "s2": [1.5, 6.0, 0]}, look="ct_forge_night",
      do=[hold("db", "hammer", 0), fc("db", "scream"), pose("db", HAMMER_GUARD, 0, keep=True), hold("s1", "rusty_blade", 0),
          hold("s2", "rusty_blade", 0), pose("s1", RAISE_PIN, "w2")],
      props=smithy_base() + [cat("cat_curl", 0.3, 0.6, 2.3, 90, name="c20")],
      shots=[sh(0, "db", "close", "chest", 10, el=0, fov=46), sh("w2", ["db", "s1", "s2"], "medium", "chest", 90, world_az=True, el=6, fov=58)]),
    # 21 그 순간, 나는 백 년 만에 입을 열었다. (고양이 눈이 반짝, 단비 품에서 내려옴)
    B(SMITHY, {"db": [0, 1.0, 180]}, look="ct_forge_night",
      do=[hold("db", "hammer", 0), fc("db", "fear"), pose("db", HAMMER_GUARD, 0, keep=True)],
      props=smithy_base() + [cat("cat_curl", 0.3, 0.6, 2.3, 90, name="c21a", hide="w3"),
                             cat("cat_sit", 0.6, 2.2, 0.0, 0, name="c21b", show="w3"), mk("c21v", 0.6, 2.2, 0.0, 1.6, 1.7)],
      shots=[sh(0, "prop:c21v", 0.5, "chest", 0, world_az=True, el=6, fov=46, move="push", amount=0.3)],
      sfx=[["sparkle", "w3", 0.3]], fx=[spark("w3", 0.6, 2.2, 1.4, n=6, area=0.4)]),
    # 22 단비야. 벽에 걸린 네 검을 들어라.
    B(SMITHY, {"db": [0, 1.0, 180]}, look="ct_forge_night",
      do=[fc("db", "shock")],
      props=smithy_base() + cat_talk(0.6, 2.2, 0.0, 0, t0=0.1, n=12, tag="c22") + [mk("c22v", 0.6, 2.2, 0.0, 1.6, 1.7)],
      shots=[sh(0, "prop:c22v", 0.5, "chest", 0, world_az=True, el=4, fov=44), sh("w4", "prop:rack", 1.0, "chest", 0, world_az=True, el=4, fov=52)]),
    # 23 호떡아... 너, 말을 해?
    B(SMITHY, {"db": [0, 1.0, 180]}, look="ct_forge_night",
      do=[fc("db", "shock"), fc("db", "awe", "w2")],
      props=smithy_base() + [cat("cat_sit", 0.6, 2.2, 0.0, 0, name="c23")],
      shots=[sh(0, "db", "close", "chest", 0, el=-6, fov=44, move="push", amount=0.2)]),
    # 24 설명은 나중에. 왼발 반 걸음, 숨을 내쉬며 아래에서 위로. (단비가 검을 잡고 자세)
    B(SMITHY, {"db": [0, 1.0, 0], "s1": [-1.0, 4.0, 180]}, look="ct_forge_night",
      do=[hold("db", "flex_sword", 0), fc("db", "determined"), pose("db", STANCE, "w2", keep=True), hold("s1", "skull_shield", 0),
          pose("s1", SHIELD_ARM, 0, keep=True)],
      props=smithy_base() + cat_talk(2.2, 0.8, 0.0, 300, t0=0.1, n=20, tag="c24"),
      shots=[sh(0, "prop:c24_b", 0.5, "chest", 300, world_az=True, el=4, fov=46), sh("w2", ["db", "s1"], "medium", "chest", 70, el=4, fov=56)]),
    # 25 단비의 휘는 검이, 해골 방패를 종이처럼 갈랐다.
    B(SMITHY, {"db": [0, 1.0, 0], "s1": [-1.0, 4.0, 180]}, look="ct_forge_night",
      do=[hold("db", "flex_sword", 0), fc("db", "scream", "w2"), pose("db", SWING_UP, "w2"), hold("s1", "skull_shield", 0, until="w2+0.1"),
          pose("s1", SHIELD_ARM, 0, keep=True), dict(who="s1", do="backwards", at="w2+0.15", dur=0.5, dist=2.5), dict(who="s1", do="hide", at="w3+0.2")],
      props=smithy_base(),
      shots=[sh(0, ["db", "s1"], "medium", "chest", 70, el=4, fov=56), sh("w3", "db", "medium", "low", 30, el=-8)],
      sfx=[["ct_flex_slash", "w2", 0.65], ["ct_bone_rattle", "w2+0.2", 0.45]], fx=[spark("w2+0.1", -0.6, 3.0, 2.8, n=14, area=1.2)]),
    # 26 백 번 접은 검은, 휘었다가 다시 튀어 올랐다. (휘는 검 클로즈업 -> 두 번째 해골)
    B(SMITHY, {"db": [0, 3.0, 0], "s2": [1.0, 6.5, 180]}, look="ct_forge_night",
      do=[hold("db", "flex_sword", 0), fc("db", "grit"), pose("db", SLASH, "w1"), pose("db", SLASH2, "w3"),
          dict(who="s2", do="backwards", at="w3+0.1", dur=0.5, dist=3.0), dict(who="s2", do="hide", at="w4+0.2")],
      props=smithy_base(),
      shots=[sh(0, "db", "close", "chest", 30, el=4, fov=46), sh("w3", ["db", "s2"], "medium", "chest", 70, el=4, fov=58)],
      sfx=[["ct_flex_slash", "w1", 0.55], ["ct_spring_ping", "w1+0.25", 0.5], ["ct_flex_slash", "w3", 0.55], ["ct_bone_rattle", "w3+0.2", 0.4]],
      fx=[spark("w3+0.1", 0.6, 5.0, 2.8, n=12, area=1.0)]),
    # 27 저, 저 부지깽이가... 방패를 베었어? (부서진 문 틈으로 본 두철)
    B(SMITHY, {"dc": [-2.0, 10.0, 180], "db": [0, 3.0, 0]}, look="ct_forge_night",
      do=[fc("dc", "shock"), hold("db", "flex_sword", 0), fc("db", "determined")],
      props=smithy_base() + [P("door_broken", DOOR[0], DOOR[1] - 1.0, 0.0, name="door")],
      shots=[sh(0, "dc", "close", "chest", 0, el=0, fov=44, move="push", amount=0.2)]),
    # 28 그때, 그림자 속에서 마왕이 직접 걸어 나왔다.
    B(SMITHY, {"yh": [0, 10.0, 180], "db": [0, 2.0, 180]}, look="ct_forge_night",
      do=[walk("yh", 0, 8.2, "w1"), fc("yh", "smug"), hold("db", "flex_sword", 0), fc("db", "fear", "w3")],
      props=smithy_base() + [P("door_broken", DOOR[0], DOOR[1] - 1.0, 0.0, name="door")],
      shots=[sh(0, "yh", "medium", "low", 0, el=-10, fov=56, move="push", amount=0.2)],
      sfx=[["ct_dark_thunder", 0.2, 0.35]]),
    # 29 역시 너였군, 천휘. 그 작은 몸으로 뭘 하겠다는 거냐.
    B(SMITHY, {"yh": [0, 7.0, 180]}, look="ct_forge_night",
      do=[fc("yh", "smug"), pose("yh", POINT, "w3"), fc("yh", "laugh", "w6")],
      props=smithy_base() + [cat("cat_stand", 0.8, 3.6, 0.0, 0, name="c29")],
      shots=[sh(0, "yh", "close", "chest", 15, el=-6, fov=46), sh("w4", "prop:c29", 0.5, "chest", 0, world_az=True, el=10, fov=50)]),
    # 30 마왕이 손을 휘두르자, 나는 벽까지 날아가 부딪혔다. (고양이 소품이 날아감 -> 벽 앞에 쓰러짐, 바닥 효과 없음)
    B(SMITHY, {"yh": [0, 7.0, 180]}, look="ct_forge_night",
      do=[pose("yh", CAST_SPELL, "w2"), fc("yh", "cold")],
      props=smithy_base() + [cat("cat_leap", 0.8, 3.6, 0.0, 0, name="c30a",
                                 path=[[0.0, 0.8, 3.6, 0, 0.0], ["w2+0.1", 0.8, 3.6, 0, 0.0], ["w3+0.3", 9.5, -1.0, 40, 2.6]], hide="w3+0.3"),
                             cat("cat_down", 8.6, -1.0, 0.0, 40, name="c30b", show="w3+0.3")],
      shots=[sh(0, "yh", "medium", "chest", 30, el=4, fov=56), sh("w3", "prop:c30b", 0.3, "chest", 200, world_az=True, el=20, fov=52)],
      sfx=[["ct_dark_thunder", "w2", 0.4], ["ct_body_thud", "w3+0.3", 0.6], ["ct_meow", "w3+0.4", 0.3]],
      fx=[["impact", "w3+0.3", dict(pos=[9.2, -1.0, 2.4], n=8, radius=1.2)]]),
    # 31 호떡아! (단비가 달려감)
    B(SMITHY, {"db": [-1.0, 0.0, 90]}, look="ct_forge_night",
      do=[hold("db", "flex_sword", 0), fc("db", "scream"), dict(who="db", do="run", to=[6.4, 0.4], at=0.2)],
      props=smithy_base() + [cat("cat_down", 8.6, -1.0, 0.0, 40, name="c31")],
      shots=[sh(0, "db", "medium", "chest", 20, el=4, fov=56, follow=True)]),
    # 32 저주받은 이 몸으로는, 검 한 자루조차 들 수 없었다. (고양이 앞발 옆 떨어진 검)
    B(SMITHY, {}, look="ct_forge_night",
      props=smithy_base() + [cat("cat_down", 8.6, -1.0, 0.0, 40, name="c32"),
                             P("flex_sword", 7.6, -0.2, 0.05, name="fs32", yaw=30), mk("c32v", 8.2, -0.6, 0.0, 3.0, 1.0)],
      shots=[sh(0, "prop:c32v", 0.3, "chest", 200, world_az=True, el=20, fov=44, move="push", amount=0.2)]),
    # 33 그때 단비가, 떨리는 손으로 내 앞을 막아섰다.
    B(SMITHY, {"db": [6.6, 0.2, 306], "yh": [0, 5.0, 126]}, look="ct_forge_night",
      do=[hold("db", "flex_sword", 0), fc("db", "fear"), pose("db", BLOCK, 0, keep=True), fc("db", "grit", "w3"), fc("yh", "smug")],
      props=smithy_base() + [cat("cat_down", 8.6, -1.0, 0.0, 40, name="c33")],
      shots=[sh(0, "db", "medium", "chest", 15, el=4, fov=54), sh("w3", ["db", "yh"], "medium", "chest", 70, el=6, fov=60)]),
    # 34 넌 검술을 줘. 난 검을 줄게. 우리 둘이면 되잖아. (돌아보는 단비, 일어나는 고양이)
    B(SMITHY, {"db": [6.6, 0.2, 120]}, look="ct_forge_night",
      do=[hold("db", "flex_sword", 0), fc("db", "teary"), fc("db", "determined", "w4")],
      props=smithy_base() + [cat("cat_down", 8.6, -1.0, 0.0, 40, name="c34a", hide="w4"), cat("cat_sit", 8.2, -0.6, 0.0, 30, name="c34b", show="w4")],
      shots=[sh(0, "db", "close", "chest", 10, el=2, fov=46), sh("w4", ["db"], "medium", "chest", -40, el=6, fov=56)]),
    # 35 나는 단비 어깨에 올라, 마지막 기술을 속삭였다. (뛰어올라 어깨에)
    B(SMITHY, {"db": [6.6, 0.2, 306]}, look="ct_forge_night",
      do=[hold("db", "flex_sword", 0), fc("db", "determined")],
      props=smithy_base() + [cat("cat_leap", 8.2, -0.6, 0.0, 30, name="c35a",
                                 path=[[0.0, 8.2, -0.6, 30, 0.0], ["w1", 8.2, -0.6, 30, 0.0], ["w2", 6.62, -0.43, 306, 5.0]], hide="w2"),
                             cat("cat_shoulder", 6.62, -0.43, 4.15, 306, name="c35b", show="w2")],
      shots=[sh(0, "db", "medium", "chest", 30, el=6, fov=56), sh("w3", "db", "close", "high", 40, el=4, fov=46)],
      sfx=[["ct_meow", "w2", 0.2]]),
    # 36 달을 가르는 검. 하늘 끝까지, 한 번에 베어 올려라.
    B(SMITHY, {"db": [6.6, 0.2, 306]}, look="ct_forge_night",
      do=[hold("db", "flex_sword", 0), fc("db", "determined"), pose("db", STANCE, "w3", keep=True)],
      props=smithy_base() + [cat("cat_shoulder", 6.62, -0.43, 4.15, 306, name="c36")],
      shots=[sh(0, "db", "close", "high", 40, el=2, fov=44, move="push", amount=0.2)],
      sfx=[["ct_silver_charge", "w3", 0.35]]),
    # 37 단비의 검이 은빛으로 타오르고, 내 털도 함께 빛났다.
    B(SMITHY, {"db": [6.6, 0.2, 306]}, look="ct_forge_night",
      do=[hold("db", "flex_sword", 0, until="w2"), hold("db", "flex_sword_silver", "w2"), fc("db", "grit"), pose("db", STANCE, 0, keep=True)],
      props=smithy_base() + [cat("cat_shoulder", 6.62, -0.43, 4.15, 306, name="c37a", hide="w5"),
                             cat("cat_shoulder_glow", 6.62, -0.43, 4.15, 306, name="c37b", show="w5")],
      shots=[sh(0, "db", "medium", "chest", 30, el=-6, fov=52, move="push", amount=0.25)],
      sfx=[["ct_silver_charge", 0.0, 0.5]], fx=[spark("w2", 6.0, 1.0, 3.0, n=14, area=1.5), spark("w5", 6.62, -0.43, 4.6, n=10, area=1.0)]),
    # 38 말도 안 돼! 대장간 꼬마 따위가!
    B(SMITHY, {"yh": [0, 5.0, 126]}, look="ct_forge_night",
      do=[fc("yh", "shock"), pose("yh", SCARED, 0, keep=True), fc("yh", "scream", "w3")],
      props=smithy_base(),
      shots=[sh(0, "yh", "close", "chest", 35, el=-2, fov=46, move="push", amount=0.2)]),
    # 39 꼬마 아니야. 이 마을의 대장장이야! (베어 올림)
    B(SMITHY, {"db": [6.6, 0.2, 306], "yh": [0, 5.0, 126]}, look="ct_forge_night",
      do=[hold("db", "flex_sword_silver", 0), fc("db", "scream", "w2"), pose("db", STANCE, 0, keep=True), pose("db", SWING_UP, "w4")],
      props=smithy_base() + [cat("cat_shoulder_glow", 6.62, -0.43, 4.15, 306, name="c39")],
      shots=[sh(0, "db", "medium", "low", 40, el=-10, fov=52), sh("w4", "db", "medium", "low", 40, el=-6, fov=56)],
      sfx=[["ct_moon_slash", "w4", 0.75]]),
    # 40 은빛 초승달이 하늘로 솟구쳐, 마왕을 봉인석 속으로 다시 가뒀다. (봉우리: 초승달이 마왕을 밀어 넣고 봉인)
    B(PEAK, {"yh": [0, -2.0, 0]}, look="ct_night_red",
      do=[fc("yh", "scream"), dict(who="yh", do="backwards", at="w2", dur=0.6, dist=2.5), dict(who="yh", do="hide", at="w4")],
      props=[seal(True, hide="w4", name="sealc"), seal(False, show="w4", name="seal"),
             P("moon_slash", 0, 6, 2.0, name="moon", show=0.0, hide="w4+0.3",
               path=[[0.0, 0, 14, 0, 2.0], ["w2", 0, 1.0, 0, 3.0], ["w4", 0, -4.0, 0, 5.0]]), mk("pk2", 0, -2, 5, 12, 12)],
      shots=[sh(0, "yh", "medium", "chest", 0, el=4, fov=60), sh("w3", "prop:pk2", 1.0, "chest", 0, world_az=True, el=-6, fov=62)],
      sfx=[["ct_moon_slash", 0.0, 0.5], ["ct_seal_lock", "w4", 0.8]],
      fx=[["impact", "w4", dict(pos=[0, -4, 4], n=16, radius=3.0)], spark("w4+0.2", 0, -6, 6, n=18, area=3.0)]),
    # 41 해가 뜨자, 내 몸을 감고 있던 검은 저주가 풀려 날아갔다. (새벽 대장간, 고양이 몸에서 검은 띠 조각이 날아감)
    B(SMITHY, {"db": [-2.0, 0.5, 120]}, look="ct_forge_day",
      do=[fc("db", "awe", "w3")],
      props=smithy_base() + [cat("cat_cursed", 0.6, 0.6, 0.0, 300, name="c41a", hide="w4"), cat("cat_sit", 0.6, 0.6, 0.0, 300, name="c41b", show="w4"),
                             P("curse_ribbon", 0.6, 0.6, 1.2, name="cr41", show="w4",
                               path=[["w4", 0.6, 0.6, 0, 1.2], ["w7", 1.5, -3.0, 90, 9.0]], hide="w7"), mk("c41v", 0.6, 0.6, 0.0, 1.6, 1.7)],
      shots=[sh(0, "prop:c41v", 0.5, "chest", 300, world_az=True, el=8, fov=50, move="push", amount=0.2)],
      sfx=[["ct_curse_release", "w4", 0.55]], fx=[spark("w4", 0.6, 0.6, 1.4, n=14, area=1.2)]),
    # 42 이제 나는, 다시 사람으로 돌아갈 수 있었다. (고양이 옆에 겹쳐 비치는 사람 천휘의 모습: 고양이 뒤에 선 천휘)
    B(SMITHY, {"ch": [0.6, -1.6, 300]}, look="ct_forge_day",
      do=[fc("ch", "calm_sad")],
      props=smithy_base() + [cat("cat_sit", 0.6, 0.6, 0.0, 300, name="c42")],
      shots=[sh(0, "prop:c42", 0.5, "chest", 300, world_az=True, el=4, fov=48), sh("w2", "ch", "medium", "chest", -10, el=2, move="push", amount=0.15)],
      sfx=[["sparkle", 0.3, 0.3]]),
    # 43 호떡아... 아니, 천휘 님. 이제 가는 거야?
    B(SMITHY, {"db": [SEAT[0], SEAT[1], 0]}, look="ct_forge_day",
      do=[dict(who="db", do="sit", on="chair", at=0), fc("db", "teary")],
      props=smithy_base() + [cat("cat_sit", SEAT[0] + 1.6, SEAT[1] - 0.6, 0.0, 250, name="c43")],
      shots=[sh(0, "db", "close", "chest", 20, el=2, fov=46, move="push", amount=0.15)]),
    # 44 나는 단비의 무릎 위로 올라가, 동그랗게 몸을 말았다.
    B(SMITHY, {"db": [SEAT[0], SEAT[1], 0]}, look="ct_forge_day",
      do=[dict(who="db", do="sit", on="chair", at=0), fc("db", "teary"), fc("db", "smile", "w4")],
      props=smithy_base() + [cat("cat_leap", SEAT[0] + 1.6, SEAT[1] - 0.6, 0.0, 250, name="c44a",
                                 path=[[0.0, SEAT[0] + 1.6, SEAT[1] - 0.6, 250, 0.0], ["w2", SEAT[0] + 1.6, SEAT[1] - 0.6, 250, 0.0],
                                       ["w3", SEAT[0], SEAT[1] + 0.9, 0, LAP_Z]], hide="w3"),
                             cat("cat_curl", SEAT[0], SEAT[1] + 0.9, LAP_Z, 0, name="c44b", show="w3")],
      shots=[sh(0, "db", "medium", "chest", 30, el=10, fov=54)],
      sfx=[["ct_purr", "w4", 0.4]]),
    # 45 가긴 어딜 가. 나는 호떡이다. 이 대장간의 고양이.
    B(SMITHY, {"db": [SEAT[0], SEAT[1], 0]}, look="ct_forge_day",
      do=[dict(who="db", do="sit", on="chair", at=0), fc("db", "laugh", "w4"), pose("db", HANDS_LOOK, "w5", keep=True)],
      props=smithy_base() + cat_talk(SEAT[0], SEAT[1] + 0.9, LAP_Z, 0, t0=0.1, n=22, tag="c45"),
      shots=[sh(0, "prop:c45_b", 0.5, "chest", 0, world_az=True, el=8, fov=44), sh("w4", "db", "medium", "chest", 30, el=8, fov=52)],
      sfx=[["ct_purr", "w6", 0.35]]),
    # 46 그날부터 대장간 앞엔, 검을 사려는 줄이 이어졌다. (장터, 줄 선 사람들, 두철도 줄에)
    B(MARKET, {"db": list(DANBI_ST), "v0": [5, 0.5, 180], "v1": [5, 2.6, 180], "v2": [5.2, 4.7, 180], "dc": [5, 6.8, 180],
               "v3": [4.8, 8.9, 180], "v4": [5.1, 11.0, 180]}, look="ct_day",
      do=[fc("db", "cheer"), pose("db", SELL, "w2"), fc("v0", "smile"), fc("dc", "ashamed"), fc("v2", "laugh")],
      props=[P("market_stall", STALL[0], STALL[1], 0.0, name="stall"), P("flex_sword", STALL[0], STALL[1], 2.45, name="sb", yaw=90)],
      shots=[sh(0, ["db", "v0", "v1", "v2"], "wide", "high", 40, world_az=True, el=20, fov=60, move="push", amount=0.15)],
      sfx=[["ct_crowd_chatter", 0.0, 0.35], ["ct_hammer_clang", "w3", 0.3]]),
    # 47 그리고 계산대 위엔, 뚱뚱한 고양이 한 마리가 졸고 있다. (계산대 위 cat_curl, 천천히 빠짐)
    B(SMITHY, {"db": [7.0, 6.2, 180]}, look="ct_forge_day",
      do=[fc("db", "smile"), hold("db", "flex_sword", 0)],
      props=smithy_base() + [cat("cat_curl", COUNTER[0], COUNTER[1], 2.4, 200, name="c47"), mk("c47v", COUNTER[0], COUNTER[1], 2.4, 1.6, 1.7)],
      shots=[sh(0, "prop:c47v", 0.45, "chest", 200, world_az=True, el=10, fov=48, move="push", amount=-0.3)],
      sfx=[["ct_purr", 0.3, 0.35]]),
]
assert len(BEATS) == 48, len(BEATS)



# ------------------------------------------------------------------ 음악·목소리
MUSIC_DIR = "/mnt/project-files/16편_고양이가_된_전설의_검사/music/"
# 10편부터: 장면마다 곡을 바꿈 (모두 CC0). (시작 줄, 파일, 곡 안 시작 초, 음량 dB)
MUSIC = [(0, "1_정체_nostalgic_haunting.wav", 0.0, 0.0),
         (5, "2_대장간_folk_guitar.wav", 0.0, -1.0),
         (11, "3_습격_tension_cinematic.wav", 0.0, 0.0),
         (21, "4_반격_brisk_orchestra.wav", 0.0, 0.0),
         (34, "5_각성_epic_choir.wav", 0.0, 0.0),
         (41, "6_엔딩_uplifting_piano_harp.wav", 0.0, 0.0)]


def fx_voice(x, spk):
    """마왕 야혼: 아주 짧은 겹침 두 번 (울림)."""
    def rate(y, r):
        n = int(len(y) / r)
        return np.interp(np.linspace(0, len(y) - 1, n), np.arange(len(y)), y).astype(np.float32)
    if spk != "yahon":                 # 16편: 마왕 목소리만 낮은 울림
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



# ------------------------------------------------------------------ 표정: 일반 이름 -> 16편 만화 표정 (ct_<인물>_<표정>, 코르소 "표정 원래꺼")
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
WHO = {"db": "danbi", "dc": "ducheol", "ch": "cheonhwi", "gd": "guard", "yh": "yahon"}


def _have(n):
    return os.path.exists(os.path.join(FACE_DIR, n + ".png")) or any(f.startswith(n + ".") for f in os.listdir(FACE_DIR))


def sp_face(who, f):
    if not f or f.startswith("ct_"):
        return f
    base = WHO.get(who, "skel" if who.startswith("s") else "vil")
    e = GEN.get(f, f)
    for c in [e] + FALLBACK.get(e, []) + ["neutral"]:
        if _have("ct_%s_%s" % (base, c)):
            return "ct_%s_%s" % (base, c)
    return f


def map_faces(beats):
    for b in beats:
        for d in b["do"]:
            if "face" in d:
                d["face"] = sp_face(d["who"], d["face"])


def main():
    eng, vdir = sys.argv[1], sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else "cat_sword"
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
        if L["spk"] == "yahon":
            d -= 0.05                                       # 메아리 꼬리는 자막 길이에서 뺌
        ws = L["tts"].split()
        lens = np.array([len(x) + 1.0 for x in ws])
        edges = np.concatenate([[0], np.cumsum(lens)]) / lens.sum() * d
        for k, x in enumerate(ws):
            words.append(x)
            times.append([round(t + edges[k], 3), round(t + edges[k + 1], 3)])
        subs.append(dict(i=i, t0=round(t, 3), t1=round(t + d, 3), text=L.get("cap", L["tts"]), spk=L["spk"]))
        t += len(w) / SR
    sf.write(os.path.join(clip, "audio", "vo.wav"), vo, SR, subtype="PCM_16")
    json.dump(dict(words=words, times=times, duration=TOTAL), open(os.path.join(clip, "timings.json"), "w"),
              ensure_ascii=False)
    json.dump(dict(words=[], times=[]), open(os.path.join(clip, "captions.json"), "w"))
    json.dump(dict(title=list(TITLE), subs=subs), open(os.path.join(clip, "subs.json"), "w"), ensure_ascii=False, indent=1)
    beats = [dict(b, text=L["tts"]) for L, b in zip(LINES, BEATS)]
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
