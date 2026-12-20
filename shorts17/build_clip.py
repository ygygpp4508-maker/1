# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (17편): "들어온 손님은 7명, 나간 손님은 6명".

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

CAST_MAP = {"dh": "cv_doha", "sr": "cv_serin", "ms": "cv_mask", "tx": "cv_taxi", "rd": "cv_rider", "u0": "cv_uni0", "u1": "cv_uni1",
            "gp": "cv_grandpa", "c0": "cv_cop0", "c1": "cv_cop1", "mm": "cv_mom"}
STORE, COOL, STREET = "cv_store", "cv_cooler", "cv_street"
CLERK = (-11.0, -2.0, 90)       # 알바 자리 (+x 를 봄)
GUEST = (-6.6, -2.0, 270)       # 손님 자리
RAMEN = (11.0, -1.0, 2.62)      # 창가 테이블 위 컵라면
SEAT = (9.6, -1.0, 90)          # 창가 의자 (유리 쪽을 봄)
INDOOR = (11.0, 7.0)            # 유리문 안쪽
CDOOR = (10.5, -11.0)           # 냉장 창고 문 앞
BELL = (-8.2, -1.2, 1.6)        # 계산대 밑 비상벨
MONI = (-9.6, 0.6)              # CCTV 모니터
CCTV = dict(cctv=True)          # overlay.py 가 이 줄을 CCTV 화면(흑백 + 시간 + REC)으로 그림


def cam_top(at, on, **kw):
    """천장 CCTV 카메라 시점 (왼쪽 뒤 위에서 내려다봄)."""
    d = dict(at=at, on=on, size="wide", height="high", az=45, world_az=True, el=38, fov=70)
    d.update(kw)
    return d


def ramen(name="ramen", show=None, hide=None, open_=True, x=None, y=None, z=None):
    d = P("cup_ramen" if open_ else "cup_ramen_closed", RAMEN[0] if x is None else x, RAMEN[1] if y is None else y,
          RAMEN[2] if z is None else z, name=name)
    if show is not None:
        d["show"] = show
    if hide is not None:
        d["hide"] = hide
    return d


def enter(who, at, to, start=None):
    """유리문으로 들어와 걸어감."""
    s = start or (INDOOR[0] + 1.2, INDOOR[1])
    return [dict(who=who, do="show", at=at), walk(who, to[0], to[1], at)], [s[0], s[1], 270]


BEATS = [
    # 0 새벽 3시. CCTV에 손님 7명이 들어왔다 (CCTV 시점: 손님들이 줄줄이 들어오고 위에 IN 숫자가 올라감)
    B(STORE, {"tx": [8.5, 5.5, 270], "rd": [10.0, 7.5, 250], "u0": [6.0, 3.0, 230], "u1": [7.0, 1.8, 230],
              "gp": [11.8, 7.0, 270], "sr": [12.6, 7.4, 270], "ms": [12.8, 9.0, 270], "dh": list(CLERK)}, look="cv_store",
      do=[walk("tx", 2.0, 4.0, 0), walk("rd", 4.0, 6.5, 0.1), walk("u0", 0.5, 0.5, 0), walk("u1", 1.5, -0.5, 0.05),
          walk("gp", 7.0, 6.0, 0.3), walk("sr", 9.0, 2.0, 0.5), walk("ms", 10.6, 6.0, "w4"), fc("dh", "neutral"),
          hold("dh", "barcode_scanner", 0), pose("dh", SCAN, 0, keep=True)],
      props=[P("dog_small", 11.0, 7.6, 0, name="dog", path=[[0.3, 11.0, 7.6, 270], [2.0, 7.6, 6.6, 270]]),
             P("counter_7_6", 2.0, 2.0, 8.0, name="count", show="w4")],
      shots=[cam_top(0, ["tx", "rd", "u0", "u1", "gp", "sr"], move="push", amount=0.1)],
      sfx=[["cv_door_chime", 0.05, 0.5], ["cv_footstep_tile", 0.3, 0.3], ["cv_door_chime", "w4", 0.5]], **CCTV),
    # 1 그런데 나간 건, 6명이었다 (모니터 숫자판 OUT 6 클로즈업, 줌)
    B(STORE, {"dh": list(CLERK)}, look="cv_store_dim",
      do=[fc("dh", "shock", "w1")],
      props=[P("counter_7_6", 0.0, 2.0, 5.0, name="count", yaw=0)],
      shots=[sh(0, "prop:count", 0.7, "chest", 0, world_az=True, el=0, fov=44, move="push", amount=0.3),
             sh("w2", "dh", "close", "chest", 20, el=0, fov=42)],
      sfx=[["cv_reveal_sting", 0.1, 0.55], ["cv_heartbeat", "w2", 0.45]]),
    # 2 나는 도하. 이 편의점의 야간 알바생이다 (계산대에서 바코드 찍기, 이름표)
    B(STORE, {"dh": list(CLERK), "tx": list(GUEST)}, look="cv_store",
      do=[hold("dh", "barcode_scanner", 0), pose("dh", SCAN, 0), fc("dh", "smile", "w1"), fc("tx", "neutral"),
          pose("dh", WAVE_SMALL, "w3")],
      shots=[sh(0, "dh", "medium", "chest", 40, el=4, fov=52, move="push", amount=0.15), sh("w3", "dh", "close", "chest", 10, el=2)],
      sfx=[["cv_beep_scan", 0.4, 0.5], ["cv_register", 1.3, 0.4]]),
    # 3 비 오는 밤엔 손님이 거의 없다. 그래서 창고에서 물건을 채우고 있었다 (밖: 빗속 가게 / 안: 진열대 채우기)
    B(STREET, {"dh": [0.0, -12.0, 0]}, look="cv_rain",
      do=[dict(who="dh", do="hide", at=0)],
      props=[mk("shop", 0, -9, 4, 14, 8)],
      shots=[sh(0, "prop:shop", 1.0, "chest", 0, world_az=True, el=10, fov=58, move="push", amount=0.2)],
      sfx=[["cv_rain_tap", 0.0, 0.4], ["cv_rain_tap", 2.0, 0.35]]),
    # 4 계산대로 돌아오니, 가게 안엔 아무도 없었다 (상자 들고 돌아와 텅 빈 가게를 둘러봄)
    B(STORE, {"dh": [-4.5, -9.5, 0]}, look="cv_store",
      do=[hold("dh", "drink_box", 0, "w2"), walk("dh", -9.5, -4.5, 0.1), fc("dh", "neutral"),
          dict(who="dh", do="look", turn=40, at="w3"), fc("dh", "worried", "w3")],
      shots=[sh(0, "dh", "medium", "chest", 30, el=6, fov=56), sh("w3", "dh", "wide", "high", 20, world_az=True, el=24, fov=66)],
      sfx=[["cv_footstep_tile", 0.3, 0.3], ["cv_footstep_tile", 0.8, 0.3], ["cv_fridge_hum_short", "w3", 0.3]]),
    # 5 창가 테이블 위에, 컵라면 하나만 김을 내고 있었다
    B(STORE, {"dh": [4.5, -1.0, 90]}, look="cv_store",
      do=[fc("dh", "worried")],
      props=[ramen(), P("chopsticks_wrapped", RAMEN[0] - 0.2, RAMEN[1] + 0.9, RAMEN[2], name="chop")],
      shots=[sh(0, "prop:ramen", 0.5, "chest", 150, world_az=True, el=18, fov=42, move="push", amount=0.3)],
      sfx=[["cv_rain_tap", 0.0, 0.3]]),
    # 6 손님? 라면 다 불어요.
    B(STORE, {"dh": [7.0, 0.5, 60]}, look="cv_store",
      do=[fc("dh", "neutral"), pose("dh", CHAT, 0.2), dict(who="dh", do="look", turn=-30, at="w2")],
      props=[ramen()],
      shots=[sh(0, "dh", "medium", "chest", 30, el=4, fov=50)]),
    # 7 대답은 없었다. 나는 CCTV를 돌려 보았다 (모니터 앞, 되감기)
    B(STORE, {"dh": list(CLERK)}, look="cv_store_dim",
      do=[fc("dh", "determined", "w2"), pose("dh", PRESS, "w3")],
      props=[mk("moni", MONI[0], MONI[1], 2.5, 1.6, 1.4)],
      shots=[sh(0, "dh", "medium", "chest", 60, el=2, fov=50), sh("w3", "prop:moni", 0.6, "chest", 80, world_az=True, el=6, fov=44,
                                                                    move="push", amount=0.25)],
      sfx=[["cv_cctv_rewind", "w3", 0.5]]),
    # 8 2시 40분. 택시 기사, 배달 기사, 대학생 둘 (CCTV: 셋이 차례로 들어옴)
    B(STORE, {"tx": [11.8, 7.0, 270], "rd": [12.4, 8.4, 270], "u0": [12.6, 9.6, 270], "u1": [13.4, 9.6, 270]}, look="cv_store",
      do=[walk("tx", 3.0, 3.0, "w1"), walk("rd", 6.0, 5.0, "w4"), walk("u0", 2.0, 0.0, "w6"), walk("u1", 3.0, -1.0, "w6+0.2"),
          fc("tx", "neutral"), fc("u0", "laugh"), fc("u1", "smile")],
      shots=[cam_top(0, ["tx", "rd"]), cam_top("w6", ["u0", "u1"], az=35)],
      sfx=[["cv_door_chime", "w1", 0.4], ["cv_door_chime", "w4", 0.4], ["cv_door_chime", "w6", 0.4]], **CCTV),
    # 9 강아지와 할아버지, 노란 비니의 여학생, 그리고 검은 마스크 남자
    B(STORE, {"gp": [11.8, 7.0, 270], "sr": [12.6, 8.0, 270], "ms": [13.2, 9.4, 270]}, look="cv_store",
      do=[walk("gp", 6.0, 5.0, 0), walk("sr", 9.0, 2.0, "w2"), walk("ms", 10.0, 5.0, "w5"), fc("gp", "smile"), fc("sr", "worried"),
          fc("ms", "cold")],
      props=[P("dog_small", 11.0, 7.8, 0, name="dog", path=[[0.0, 11.0, 7.8, 270], [1.6, 7.0, 5.8, 270]])],
      shots=[cam_top(0, ["gp"]), cam_top("w2", ["sr"], size="medium", az=50), cam_top("w5", ["ms"], size="medium", az=40)],
      sfx=[["cv_door_chime", 0.05, 0.4], ["cv_door_chime", "w2", 0.4], ["cv_door_chime", "w5", 0.4]], **CCTV),
    # 10 하나, 둘, 셋... 나가는 사람을 세어 보니, 여섯 (나가는 사람마다 번호)
    B(STORE, {"tx": [9.0, 6.0, 90], "rd": [7.5, 5.0, 90], "u0": [6.0, 4.0, 90], "u1": [5.0, 3.0, 90], "gp": [4.0, 6.0, 90],
              "ms": [3.0, 5.0, 90]}, look="cv_store",
      do=[walk("tx", 13.6, 8.0, 0), walk("rd", 13.6, 8.6, "w1"), walk("u0", 13.6, 9.0, "w2"), walk("u1", 13.8, 9.4, "w2+0.2"),
          walk("gp", 13.6, 8.2, "w4"), walk("ms", 13.6, 8.4, "w5")],
      props=[P("dog_small", 4.8, 6.4, 0, name="dog", path=[["w4", 4.8, 6.4, 90], ["w5", 12.0, 8.0, 90]])],
      shots=[cam_top(0, ["tx", "rd", "u0"], az=20), cam_top("w4", ["gp", "ms"], az=30)],
      sfx=[["cv_tick", 0.1, 0.4], ["cv_tick", "w1", 0.4], ["cv_tick", "w2", 0.4], ["cv_tick", "w5", 0.45]], **CCTV),
    # 11 노란 비니의 여학생이, 나간 화면이 없었다 (빈 유리문 CCTV 정지, 도하 얼굴)
    B(STORE, {"dh": list(CLERK)}, look="cv_store_dim",
      do=[fc("dh", "shock", "w2"), pose("dh", PEER, 0)],
      props=[mk("moni", MONI[0], MONI[1], 2.5, 1.6, 1.4)],
      shots=[sh(0, "prop:moni", 0.5, "chest", 80, world_az=True, el=4, fov=42, move="push", amount=0.3),
             sh("w2", "dh", "close", "chest", 70, el=0, fov=40, move="push", amount=0.2)],
      sfx=[["cv_heartbeat", "w2", 0.5]]),
    # 12 뒷문은 잠겨 있고, 화장실도 비어 있었다
    B(STORE, {"dh": [-11.0, -9.0, 180]}, look="cv_store",
      do=[pose("dh", TOUCH, 0.2), fc("dh", "worried"), walk("dh", -6.0, -9.5, "w3"), dict(who="dh", do="look", turn=-50, at="w4")],
      props=[mk("backdoor", -12.4, -9.0, 3.0, 3, 6)],
      shots=[sh(0, "dh", "medium", "chest", -30, el=4), sh("w3", "dh", "medium", "chest", 40, el=6)],
      sfx=[["cv_glass_tap", 0.4, 0.35], ["cv_footstep_tile", "w3", 0.3]]),
    # 13 그럼 그 애는, 대체 어디로 간 거지?
    B(STORE, {"dh": [0.5, 2.5, 20]}, look="cv_store",
      do=[fc("dh", "worried"), pose("dh", THINK, "w1", keep=True), dict(who="dh", do="look", turn=-35, at="w3")],
      shots=[sh(0, "dh", "medium", "high", 0, el=30, fov=60, move="push", amount=0.25)],
      sfx=[["cv_tick", "w3", 0.35]]),
    # 14 첫 번째 단서는, 컵라면이었다
    B(STORE, {"dh": [9.2, 1.8, 135]}, look="cv_store",
      do=[fc("dh", "determined"), pose("dh", PEER, 0.1)],
      props=[ramen()],
      shots=[sh(0, "prop:ramen", 0.45, "chest", 160, world_az=True, el=14, fov=40, move="push", amount=0.3)],
      sfx=[["cv_reveal_sting", "w2", 0.45]]),
    # 15 물은 부어져 있는데, 젓가락은 포장도 안 뜯겨 있었다
    B(STORE, {"dh": [9.2, 1.8, 135]}, look="cv_store",
      do=[fc("dh", "neutral"), pose("dh", TOUCH, "w3")],
      props=[ramen(), P("chopsticks_wrapped", RAMEN[0] - 0.2, RAMEN[1] + 0.9, RAMEN[2], name="chop")],
      shots=[sh(0, "prop:ramen", 0.35, "chest", 150, world_az=True, el=40, fov=38), sh("w3", "prop:chop", 0.35, "chest", 170, world_az=True, el=28, fov=38)],
      sfx=[["cv_kettle_pour", 0.0, 0.35]]),
    # 16 면은 아직 덜 불어 있었다. 물 부은 지 3분도 안 됐다 (뚜껑 열어 보기 + 3분 타이머)
    B(STORE, {"dh": [9.2, 1.8, 135]}, look="cv_store",
      do=[fc("dh", "determined"), pose("dh", TOUCH, 0)],
      props=[ramen(), P("timer_3min", RAMEN[0] - 0.6, RAMEN[1] + 1.5, 5.0, name="timer", show="w4", yaw=300)],
      shots=[sh(0, "prop:ramen", 0.35, "chest", 140, world_az=True, el=45, fov=38), sh("w4", "prop:timer", 0.8, "chest", 160, world_az=True, el=6, fov=46)],
      sfx=[["cv_tick", "w4", 0.4], ["cv_tick", "w5", 0.4]]),
    # 17 먹으려던 라면을 두고, 갑자기 숨어야 할 일이 생긴 거다
    B(STORE, {"dh": [8.0, 1.0, 60]}, look="cv_store_dim",
      do=[fc("dh", "worried", "w3"), dict(who="dh", do="look", turn=-60, at="w3")],
      props=[ramen()],
      shots=[sh(0, "dh", "close", "chest", 20, el=2, fov=44, move="push", amount=0.25)],
      sfx=[["cv_heartbeat", "w4", 0.4]]),
    # 18 두 번째 단서는, 컵라면 밑에 깔린 영수증이었다
    B(STORE, {"dh": [9.2, 1.8, 135]}, look="cv_store",
      do=[fc("dh", "determined"), hold("dh", "receipt_hand", "w3"), pose("dh", HOLD_UP, "w3", keep=True)],
      props=[ramen(), P("receipt_flat", RAMEN[0] + 0.3, RAMEN[1] - 0.6, RAMEN[2], name="rc", hide="w3")],
      shots=[sh(0, "prop:rc", 0.5, "chest", 150, world_az=True, el=36, fov=38), sh("w3", "dh", "medium", "chest", 30, el=0, fov=46)],
      sfx=[["cv_reveal_sting", "w3", 0.4]]),
    # 19 컵라면 1개, 그리고 핫팩 3개 (영수증 확대, 형광펜)
    B(STORE, {"dh": [0.0, 0.0, 0]}, look="cv_store",
      do=[dict(who="dh", do="hide", at=0)],
      props=[P("receipt", 0.0, 2.0, 4.0, name="rc", yaw=0, hide="w2"), P("receipt_hl", 0.0, 2.0, 4.0, name="rc2", yaw=0, show="w2")],
      shots=[sh(0, "prop:rc", 0.35, "chest", 0, world_az=True, el=0, fov=36, move="push", amount=0.2)],
      sfx=[["cv_highlight", "w2", 0.55]]),
    # 20 실내에서 핫팩을 3개나? 추운 데 오래 있을 생각이었어
    B(STORE, {"dh": [9.2, 1.8, 135]}, look="cv_store",
      do=[hold("dh", "receipt_hand", 0), fc("dh", "awe"), pose("dh", THINK, "w4", keep=True), fc("dh", "determined", "w4")],
      shots=[sh(0, "dh", "close", "chest", 10, el=2, fov=44), sh("w4", "dh", "medium", "chest", -30, el=4)]),
    # 21 이 가게에서 제일 추운 곳은, 딱 한 군데다 (냉장 창고 문으로 천천히 밀어 들어가는 카메라)
    B(STORE, {"dh": [6.0, -6.5, 140]}, look="cv_store_dim",
      do=[fc("dh", "determined"), dict(who="dh", do="look", turn=-10, at="w2")],
      props=[P("store_cooler_door", 10.5, -11.6, 0, name="cdoor"), mk("cd", 10.5, -11.4, 3.2, 3, 6)],
      shots=[sh(0, "prop:cd", 1.0, "chest", 10, world_az=True, el=4, fov=50, move="push", amount=0.35)],
      sfx=[["cv_fridge_hum_short", 0.2, 0.4]]),
    # 22 나는 음료 냉장 창고의 문을, 조용히 열었다
    B(STORE, {"dh": [10.0, -8.6, 180]}, look="cv_store_dim",
      do=[pose("dh", TOUCH, 0.2), walk("dh", 10.3, -10.6, "w4"), fc("dh", "worried")],
      props=[P("store_cooler_door", 10.5, -11.6, 0, name="cdoor", hide="w3"), P("store_cooler_door_open", 10.5, -11.6, 0, name="cdoor2", show="w3")],
      shots=[sh(0, "dh", "medium", "chest", 160, el=6, fov=54)],
      sfx=[["cv_door_creak", "w3", 0.5]]),
    # 23 음료 상자 뒤에, 그 애가 핫팩을 꼭 쥐고 웅크리고 있었다
    B(COOL, {"sr": [2.2, -5.0, 0], "dh": [0.0, 6.0, 180]}, look="cv_cold",
      do=[pose("sr", CROUCH, 0, keep=True), fc("sr", "fear"), hold("sr", "hot_pack", 0), dict(who="sr", do="look", turn=-20, nod=-10, at="w3"),
          walk("dh", -1.8, 0.5, 0)],
      props=[P("drink_box_stack", 3.0, -3.0, 0, name="boxes")],
      shots=[sh(0, "dh", "medium", "chest", 150, el=6, fov=56), sh("w3", "sr", "close", "chest", 35, el=10, fov=44, move="push", amount=0.25)],
      sfx=[["cv_fridge_hum_short", 0.0, 0.3], ["cv_heartbeat", "w3", 0.4]]),
    # 24 쉿. 그 아저씨... 아직 밖에 있어요?
    B(COOL, {"sr": [2.2, -5.0, 20], "dh": [1.0, -2.6, 200]}, look="cv_cold",
      do=[pose("sr", HUSH, 0), fc("sr", "fear"), fc("dh", "shock")],
      props=[P("drink_box_stack", 3.0, -3.0, 0, name="boxes")],
      shots=[sh(0, "sr", "close", "chest", 10, el=4, fov=44), sh("w3", "dh", "close", "chest", -20, el=2, fov=44)]),
    # 25 창밖을 보니, 검은 마스크 남자가 빗속에 서서 가게 안을 보고 있었다 (밖에서 본 유리창 + 남자 등)
    B(STREET, {"ms": [-2.0, -5.0, 180]}, look="cv_rain",
      do=[fc("ms", "cold"), pose("ms", PEER, 0, keep=True), dict(who="ms", do="look", turn=15, at="w4")],
      props=[mk("shop", 0, -9, 4, 14, 8)],
      shots=[sh(0, "ms", "medium", "chest", 20, el=4, fov=52), sh("w4", "ms", "close", "chest", 190, el=0, fov=44, move="push", amount=0.25)],
      sfx=[["cv_rain_tap", 0.0, 0.45], ["cv_rain_tap", 2.0, 0.45]]),
    # 26 저 사람이 차 유리 깨는 걸 봤어요. 그래서 계속 따라와요 (깨진 차 유리 + 세린)
    B(STREET, {"ms": [-3.0, 3.2, 90]}, look="cv_rain",
      do=[fc("ms", "cold"), pose("ms", PEER, 0)],
      props=[P("car_broken", -5.0, 1.0, 0, name="car", yaw=0)],
      shots=[sh(0, "prop:car", 1.0, "chest", 20, world_az=True, el=8, fov=52, move="push", amount=0.2)],
      sfx=[["cv_glass_tap", 0.3, 0.45], ["cv_rain_tap", 0.0, 0.35]]),
    # 27 CCTV 속 그 남자는, 그 애가 들어오고 딱 1분 뒤에 들어왔다
    B(STORE, {"sr": [9.0, 2.0, 200], "ms": [12.6, 8.0, 270]}, look="cv_store",
      do=[walk("sr", 5.5, -6.0, 0), walk("ms", 8.0, 4.0, "w5"), fc("ms", "cold"), fc("sr", "worried")],
      shots=[cam_top(0, ["sr", "ms"], az=35)],
      sfx=[["cv_door_chime", "w5", 0.45]], **CCTV),
    # 28 그리고 물건은 하나도 안 사고, 진열대만 훑고 나갔다
    B(STORE, {"ms": [5.0, 3.0, 180]}, look="cv_store",
      do=[walk("ms", 5.0, -6.0, 0), dict(who="ms", do="look", turn=40, at="w2"), dict(who="ms", do="look", turn=-40, at="w3"),
          walk("ms", 13.6, 8.0, "w5")],
      shots=[cam_top(0, ["ms"], size="medium", az=25)],
      sfx=[["cv_footstep_tile", 0.4, 0.3], ["cv_door_chime", "w5+0.4", 0.4]], **CCTV),
    # 29 여기 꼼짝 말고 있어. 내가 지킬게.
    B(COOL, {"sr": [2.2, -5.0, 20], "dh": [1.2, -2.8, 200]}, look="cv_cold",
      do=[fc("dh", "determined"), pose("dh", HAND_ON, 0.2), fc("sr", "teary", "w3"), pose("sr", CROUCH, 0, keep=True)],
      props=[P("drink_box_stack", 3.0, -3.0, 0, name="boxes")],
      shots=[sh(0, "dh", "close", "chest", -20, el=-4, fov=46), sh("w3", ["sr", "dh"], "medium", "chest", 60, el=8, fov=52)]),
    # 30 계산대로 돌아오자마자, 문 종소리가 울렸다
    B(STORE, {"dh": [-9.5, -6.0, 0], "ms": [12.6, 7.0, 270]}, look="cv_store_dim",
      do=[walk("dh", CLERK[0], CLERK[1], 0), walk("ms", 9.0, 5.0, "w3"), fc("dh", "shock", "w3"), dict(who="dh", do="look", turn=-20, at="w3")],
      props=[P("door_bell", 12.6, 7.0, 6.4, name="dbell")],
      shots=[sh(0, "dh", "medium", "chest", 40, el=6), sh("w3", "prop:dbell", 0.4, "chest", 110, world_az=True, el=-10, fov=40)],
      sfx=[["cv_footstep_tile", 0.3, 0.3], ["cv_door_chime", "w3", 0.6]]),
    # 31 아까 노란 모자 쓴 여자애, 여기 들어왔지?
    B(STORE, {"dh": list(CLERK), "ms": list(GUEST)}, look="cv_store_dim",
      do=[fc("ms", "cold"), pose("ms", PEER, 0), fc("dh", "worried")],
      shots=[sh(0, "ms", "close", "low", 0, el=-10, fov=46, move="push", amount=0.2), sh("w4", "dh", "close", "chest", 30, el=0)]),
    # 32 아뇨. 오늘은 손님이 거의 없었는데요.
    B(STORE, {"dh": list(CLERK), "ms": list(GUEST)}, look="cv_store_dim",
      do=[fc("dh", "neutral"), hold("dh", "barcode_scanner", 0), pose("dh", SHRUG, "w1")],
      shots=[sh(0, "dh", "medium", "chest", 20, el=2)]),
    # 33 거짓말하지 마. 저 라면, 누가 먹던 거야?
    B(STORE, {"dh": list(CLERK), "ms": list(GUEST)}, look="cv_store_dim",
      do=[fc("ms", "scream"), pose("ms", POINT, "w2"), dict(who="ms", do="look", turn=-80, at="w2")],
      props=[ramen()],
      shots=[sh(0, "ms", "close", "chest", -20, el=0, fov=44), sh("w3", "prop:ramen", 0.5, "chest", 150, world_az=True, el=10, fov=40, move="push", amount=0.3)],
      sfx=[["cv_heartbeat", "w3", 0.4]]),
    # 34 나는 계산대 밑, 소리 없는 비상벨을 눌렀다
    B(STORE, {"dh": list(CLERK)}, look="cv_store_dim",
      do=[pose("dh", PRESS, "w2"), fc("dh", "grit")],
      props=[mk("bell", BELL[0] - 0.3, BELL[1], BELL[2], 1.2, 1.0)],
      shots=[sh(0, "prop:bell", 0.35, "chest", 90, world_az=True, el=10, fov=36, move="push", amount=0.25)],
      sfx=[["cv_silent_alarm", "w3", 0.55]]),
    # 35 경찰이 오는 데 걸리는 시간은, 약 3분
    B(STORE, {"dh": list(CLERK), "ms": list(GUEST)}, look="cv_store_dim",
      do=[fc("dh", "determined"), fc("ms", "cold")],
      props=[P("timer_3min", -8.6, 1.2, 6.2, name="timer", yaw=0, show="w3")],
      shots=[sh(0, ["dh", "ms"], "medium", "chest", 0, world_az=True, el=6, fov=56), sh("w3", "prop:timer", 0.7, "chest", 0, world_az=True, el=0, fov=44)],
      sfx=[["cv_tick", "w3", 0.45], ["cv_tick", "w4", 0.45]]),
    # 36 아, 그거 제 거예요. 손님도 하나 드실래요? 딱 3분이면 돼요.
    B(STORE, {"dh": list(CLERK), "ms": list(GUEST)}, look="cv_store_dim",
      do=[fc("dh", "smile"), hold("dh", "cup_ramen_hand", "w3"), pose("dh", OFFER, "w3", keep=True), fc("ms", "cold", "w5")],
      shots=[sh(0, "dh", "close", "chest", 20, el=2), sh("w5", "ms", "close", "chest", -10, el=0)]),
    # 37 비켜. 창고 좀 봐야겠어.
    B(STORE, {"dh": list(CLERK), "ms": list(GUEST)}, look="cv_store_dim",
      do=[fc("ms", "scream"), pose("ms", SHOVE, 0.1), dict(who="ms", do="look", turn=-120, at="w1")],
      shots=[sh(0, "ms", "medium", "low", 10, el=-12, fov=50, move="push", amount=0.2)],
      sfx=[["cv_footstep_tile", "w1", 0.4]]),
    # 38 남자가 냉장 창고 쪽으로 성큼 걸어갔다. 나는 문 앞을 막아섰다
    B(STORE, {"ms": [2.0, -2.0, 140], "dh": [6.0, -4.0, 160]}, look="cv_store_dim",
      do=[walk("ms", 8.0, -7.0, 0), walk("dh", 10.3, -10.0, 0.3), dict(who="dh", do="look", turn=0, at="w5"), pose("dh", BLOCK, "w5", keep=True),
          fc("dh", "grit", "w5"), fc("ms", "scream", "w5")],
      props=[P("store_cooler_door", 10.5, -11.6, 0, name="cdoor")],
      shots=[sh(0, ["ms", "dh"], "wide", "chest", 60, el=8, fov=60), sh("w5", ["dh", "ms"], "medium", "chest", 10, el=4, fov=52)],
      sfx=[["cv_footstep_tile", 0.2, 0.4], ["cv_footstep_tile", 0.6, 0.4], ["cv_footstep_tile", 1.0, 0.4], ["cv_heartbeat", "w5", 0.45]]),
    # 39 거긴 직원만 들어갈 수 있어요!
    B(STORE, {"dh": [10.3, -10.0, 0], "ms": [8.4, -6.8, 160]}, look="cv_store_dim",
      do=[pose("dh", BLOCK, 0, keep=True), fc("dh", "scream"), fc("ms", "scream", "w2"), pose("ms", SHOVE, "w3")],
      shots=[sh(0, "dh", "close", "chest", -10, el=-6, fov=46, move="push", amount=0.15)],
      sfx=[["cv_heartbeat", 0.2, 0.4]]),
    # 40 그 순간, 유리문 밖으로 빨갛고 파란 불빛이 번쩍였다
    B(STREET, {"c0": [2.0, 4.0, 180]}, look="cv_police",
      do=[dict(who="c0", do="hide", at=0)],
      props=[P("police_car", -12.0, 4.0, 0, name="pcar", yaw=90, path=[[0.0, -12.0, 4.0, 90], ["w3", 1.0, 4.0, 90]]),
             P("police_light_on", -12.0, 4.0, 0, name="plight", yaw=90, path=[[0.0, -12.0, 4.0, 90], ["w3", 1.0, 4.0, 90]])],
      shots=[sh(0, "prop:pcar", 1.0, "chest", 20, world_az=True, el=6, fov=56)],
      sfx=[["cv_siren_far", 0.0, 0.6]]),
    # 41 꼼짝 마! 차량 털이 신고 들어온 그 사람 맞지? (경찰 둘이 들어와 남자 팔을 잡음)
    B(STORE, {"c0": [11.0, 6.5, 230], "c1": [12.0, 7.6, 230], "ms": [8.4, -6.8, 30], "dh": [10.3, -10.0, 20]}, look="cv_police",
      do=[walk("c0", 9.0, -5.0, 0), walk("c1", 10.0, -4.6, 0.2), pose("c0", STOP, 0.1), fc("c0", "grit"), fc("ms", "shock", "w1"),
          pose("ms", SCARED, "w2", keep=True), fc("dh", "awe", "w3")],
      shots=[sh(0, ["c0", "c1"], "medium", "chest", 30, el=4, fov=56), sh("w3", ["ms", "c0"], "medium", "chest", 60, el=6, fov=54)],
      sfx=[["cv_door_chime", 0.0, 0.5], ["cv_footstep_tile", 0.3, 0.4]]),
    # 42 라면이 익는 3분. 경찰이 오기엔, 충분한 시간이었다 (경찰차로 가는 남자, 도하 숨 돌림)
    B(STREET, {"ms": [0.0, -4.0, 180], "c0": [1.0, -4.0, 180], "dh": [4.0, -7.0, 0]}, look="cv_police",
      do=[walk("ms", 0.6, 3.0, 0), walk("c0", 1.6, 3.0, 0), pose("ms", SAD, 0, keep=True), fc("ms", "calm_sad"), fc("dh", "smile", "w4")],
      props=[P("police_car", 1.0, 4.0, 0, name="pcar", yaw=90), P("police_light_on", 1.0, 4.0, 0, name="plight", yaw=90)],
      shots=[sh(0, ["ms", "c0"], "medium", "chest", 20, el=6, fov=56), sh("w4", "dh", "close", "chest", 10, el=2)],
      sfx=[["cv_rain_tap", 0.0, 0.3]]),
    # 43 그날 CCTV엔, 7명이 들어오고 7명이 나갔다. 경찰차까지 포함해서 (CCTV: 세린이 경찰과 나감)
    B(STORE, {"sr": [9.0, -6.0, 60], "c1": [10.0, -4.6, 60]}, look="cv_store",
      do=[walk("sr", 13.6, 8.2, 0), walk("c1", 13.6, 9.0, 0.3), fc("sr", "smile"), hold("sr", "hot_pack", 0)],
      props=[P("counter_7_7", 2.0, 2.0, 8.0, name="count", show="w6")],
      shots=[cam_top(0, ["sr", "c1"], az=30)],
      sfx=[["cv_door_chime", "w6", 0.45], ["cv_reveal_sting", "w6", 0.4]], **CCTV),
    # 44 다음 날 밤. 그 애가 엄마 손을 잡고 다시 왔다 (비 갠 밤, 유리문 앞)
    B(STREET, {"sr": [3.0, 2.0, 180], "mm": [4.6, 2.4, 180]}, look="cv_clear",
      do=[walk("sr", 4.0, -6.8, 0), walk("mm", 5.4, -6.6, 0), fc("sr", "smile"), fc("mm", "smile")],
      props=[mk("shop", 0, -9, 4, 14, 8)],
      shots=[sh(0, ["sr", "mm"], "medium", "chest", 200, el=6, fov=56), sh("w4", ["sr", "mm"], "wide", "chest", 20, world_az=True, el=8, fov=58)],
      sfx=[["cv_door_chime", "w5", 0.45]]),
    # 45 어제 라면은 다 불었죠? 오늘은 제가 살게요.
    B(STORE, {"dh": list(CLERK), "sr": list(GUEST), "mm": [-5.2, -0.4, 250]}, look="cv_store",
      do=[fc("sr", "laugh"), pose("sr", OFFER, "w4"), fc("dh", "laugh", "w4"), fc("mm", "smile")],
      shots=[sh(0, "sr", "close", "chest", -20, el=2), sh("w4", "dh", "close", "chest", 30, el=2)]),
    # 46 계산대 위엔, 컵라면 두 개와 핫팩 하나가 놓여 있었다
    B(STORE, {"dh": list(CLERK)}, look="cv_store",
      do=[fc("dh", "smile")],
      props=[ramen("r1", x=-9.0, y=-2.6, z=2.42, open_=False), ramen("r2", x=-9.0, y=-1.4, z=2.42, open_=False),
             P("hot_pack", -8.6, -0.6, 2.42, name="hp")],
      shots=[sh(0, "prop:r1", 0.5, "chest", 0, world_az=True, el=35, fov=40, move="push", amount=0.25)],
      sfx=[["sparkle", "w2", 0.3]]),
    # 47 그날 이후 나는, 손님이 들어오면 꼭 세어 본다. 들어온 만큼, 무사히 나가는지.
    B(STORE, {"dh": list(CLERK), "tx": [12.6, 7.0, 270]}, look="cv_store",
      do=[walk("tx", 6.0, 3.0, "w3"), fc("dh", "smile"), pose("dh", WAVE_SMALL, "w4"), fc("tx", "smile")],
      shots=[sh(0, "dh", "medium", "chest", 30, el=4, move="push", amount=0.15), sh("w7", ["dh"], "wide", "high", 60, el=20, fov=60, move="pull", amount=0.2)],
      sfx=[["cv_door_chime", "w3", 0.45]]),
]


# ------------------------------------------------------------------ 1차 미리보기 뒤 카메라 고침 (벽·기둥·진열대 가림 없애기: 열린 +y 쪽에서 world_az)
W = dict(world_az=True)
SHOT_FIX = {
    1: [sh(0, "prop:count", 0.4, "chest", 0, el=0, fov=48, move="push", amount=0.2, **W), sh("w2", "dh", "close", "chest", -50, el=2, fov=44, **W)],
    3: [sh(0, "prop:shop", 0.8, "chest", -10, el=8, fov=60, move="push", amount=0.15, **W)],
    6: [sh(0, "dh", "medium", "chest", 210, el=6, fov=52, **W)],
    7: [sh(0, "dh", "medium", "chest", -50, el=4, fov=52, **W), sh("w3", "prop:moni", 0.9, "chest", -60, el=8, fov=46, move="push", amount=0.2, **W)],
    11: [sh(0, "prop:moni", 0.8, "chest", -60, el=6, fov=44, move="push", amount=0.25, **W), sh("w2", "dh", "close", "chest", -50, el=0, fov=42, **W)],
    12: [sh(0, "dh", "medium", "chest", -40, el=6, fov=54, **W), sh("w3", "dh", "medium", "chest", -20, el=8, fov=54, **W)],
    14: [sh(0, "prop:ramen", 0.5, "chest", 20, el=24, fov=40, move="push", amount=0.3, **W)],
    15: [sh(0, "prop:ramen", 0.4, "chest", 20, el=45, fov=38, **W), sh("w3", "prop:chop", 0.45, "chest", 10, el=40, fov=38, **W)],
    16: [sh(0, "prop:ramen", 0.4, "chest", 15, el=50, fov=38, **W), sh("w4", "prop:timer", 0.9, "chest", 0, el=4, fov=46, **W)],
    17: [sh(0, "dh", "close", "chest", 10, el=2, fov=44, move="push", amount=0.2, **W)],
    18: [sh(0, "prop:rc", 0.6, "chest", 20, el=50, fov=38, **W), sh("w3", "dh", "medium", "chest", 0, el=2, fov=48, **W)],
    20: [sh(0, "dh", "close", "chest", 0, el=2, fov=44, **W), sh("w4", "dh", "medium", "chest", 15, el=4, fov=50, **W)],
    21: [sh(0, ["dh", "prop:cd"], "wide", "chest", 10, el=8, fov=56, move="push", amount=0.25, **W)],
    22: [sh(0, "dh", "medium", "chest", 25, el=8, fov=54, **W)],
    23: [sh(0, "dh", "medium", "chest", 10, el=8, fov=56, **W), sh("w3", "sr", "close", "chest", -35, el=12, fov=44, move="push", amount=0.2, **W)],
    24: [sh(0, "sr", "close", "chest", -30, el=6, fov=44, **W), sh("w3", "dh", "close", "chest", 15, el=2, fov=44, **W)],
    26: [sh(0, "prop:car", 0.9, "chest", 180, el=22, fov=56, move="push", amount=0.15, **W)],
    29: [sh(0, "dh", "close", "chest", -25, el=0, fov=46, **W), sh("w3", ["sr", "dh"], "medium", "chest", -15, el=10, fov=52, **W)],
    30: [sh(0, "dh", "wide", "chest", -40, el=8, fov=58, **W), sh("w3", ["ms"], "medium", "chest", -30, el=6, fov=54, **W)],
    31: [sh(0, "ms", "close", "chest", 60, el=2, fov=46, move="push", amount=0.2, **W), sh("w4", "dh", "close", "chest", -50, el=0, fov=44, **W)],
    32: [sh(0, "dh", "medium", "chest", -50, el=2, fov=50, **W)],
    33: [sh(0, "ms", "close", "chest", 60, el=0, fov=44, **W), sh("w3", "prop:ramen", 0.5, "chest", 20, el=24, fov=40, move="push", amount=0.3, **W)],
    34: [sh(0, "prop:bell", 0.3, "chest", 78, el=6, fov=40, move="push", amount=0.2, **W)],
    35: [sh(0, ["dh", "ms"], "medium", "chest", 0, el=6, fov=56, **W), sh("w3", "prop:timer", 0.9, "chest", 0, el=0, fov=46, **W)],
    36: [sh(0, "dh", "close", "chest", -50, el=2, fov=44, **W), sh("w5", "ms", "close", "chest", 60, el=0, fov=44, **W)],
    37: [sh(0, "ms", "medium", "low", 60, el=-8, fov=50, move="push", amount=0.2, **W)],
    38: [sh(0, ["ms", "dh"], "wide", "chest", -10, el=10, fov=60, **W), sh("w5", ["dh", "ms"], "medium", "chest", -10, el=4, fov=52, **W)],
    39: [sh(0, "dh", "close", "chest", 0, el=-4, fov=46, move="push", amount=0.15, **W)],
    40: [sh(0, "prop:pfin", 0.8, "chest", 15, el=8, fov=58, **W)],
    41: [sh(0, ["c0", "c1"], "wide", "chest", -20, el=8, fov=58, **W), sh("w3", ["ms", "c0"], "medium", "chest", -15, el=6, fov=54, **W)],
    42: [sh(0, ["ms", "c0"], "medium", "chest", 0, el=8, fov=56, **W), sh("w4", "dh", "close", "chest", 0, el=2, **W)],
    47: [sh(0, "dh", "medium", "chest", -50, el=4, fov=52, move="push", amount=0.15, **W), sh("w7", ["dh", "tx"], "wide", "high", -30, el=18, fov=60, **W)],
}
for _i, _s in SHOT_FIX.items():
    BEATS[_i]["shots"] = _s
# 엔진 yaw: 90 = -x 를 봄, 270 = +x 를 봄 (처음 연출은 반대로 적었음) -> 사람·움직이는 소품 yaw 를 좌우 뒤집어 맞춤
for _b in BEATS:
    for _k, _v in _b["place"].items():
        _v[2] = (360 - _v[2]) % 360
    for _p in _b.get("props", []):
        if "path" in _p:
            for _q in _p["path"]:
                _q[3] = (360 - _q[3]) % 360
            _p["yaw"] = _p["path"][0][3]
        elif _p.get("yaw") in (90, 270):
            _p["yaw"] = (360 - _p["yaw"]) % 360
# 소품 고침
BEATS[1]["props"] = [P("counter_7_6", 0.0, 2.0, 5.0, name="count", yaw=0, hide="w2")]
BEATS[16]["props"] = [ramen(), P("timer_3min", RAMEN[0] - 1.6, RAMEN[1] + 2.0, 4.6, name="timer", show="w4", yaw=0)]
BEATS[18]["props"][1]["yaw"] = 0
BEATS[35]["props"] = [P("timer_3min", -8.6, 3.0, 4.6, name="timer", yaw=0, show="w3")]
BEATS[40]["props"].append(mk("pfin", 1.0, 4.0, 2.0, 10, 4))
BEATS[43]["props"] = [P("counter_7_7", 4.0, 0.0, 7.0, name="count", show="w6")]
BEATS[24]["place"]["dh"] = [-0.5, -3.2, 235]
BEATS[29]["place"]["dh"] = [-0.3, -3.0, 230]
BEATS[6]["place"]["dh"] = [8.0, 4.5, 210]
BEATS[12]["place"]["dh"] = [-10.5, -8.5, 90]
SHOT_FIX2 = {
    2: [sh(0, "dh", "medium", "chest", -50, el=4, fov=52, move="push", amount=0.15, **W), sh("w3", "dh", "close", "chest", -55, el=2, fov=44, **W)],
    21: [sh(0, ["dh", "prop:cd"], "medium", "chest", 15, el=6, fov=54, move="push", amount=0.25, **W)],
    23: [sh(0, "dh", "medium", "chest", 10, el=8, fov=56, **W), sh("w3", "sr", "close", "chest", 0, el=12, fov=44, move="push", amount=0.2, **W)],
    24: [sh(0, "sr", "close", "chest", 20, el=6, fov=44, **W), sh("w3", ["sr", "dh"], "medium", "chest", 20, el=8, fov=50, **W)],
    29: [sh(0, ["sr", "dh"], "medium", "chest", 20, el=6, fov=50, **W), sh("w3", "sr", "close", "chest", 15, el=8, fov=44, **W)],
    9: [cam_top(0, ["gp"]), cam_top("w2", ["sr", "gp"]), cam_top("w5", ["ms", "sr"])],
    12: [sh(0, "dh", "medium", "chest", -40, el=6, fov=54, **W), sh("w3", "dh", "wide", "chest", -30, el=12, fov=58, **W)],
    3: [sh(0, "prop:shop", 0.45, "chest", -10, el=4, fov=60, move="push", amount=0.15, **W)],
}
for _i, _s in SHOT_FIX2.items():
    BEATS[_i]["shots"] = _s
for _i in (14, 15, 16, 18, 20):                      # 도하가 컵라면 앞을 가리지 않게 테이블 옆(-y 쪽)에 섬
    BEATS[_i]["place"]["dh"] = [9.2, -3.6, 315]
BEATS[26]["props"][0]["yaw"] = 180
# ---- 3차 고침 (미리보기 2차 점검 결과)
# 타이머: 가운데 원점 소품 -> 화면 틀은 aim_z (상자 바닥) 기준, face_y 로 화면 가운데에
for _i, _at in ((16, "w4"), (35, "w3")):
    for _p in BEATS[_i]["props"]:
        if _p["prop"] == "timer_3min":
            _p["aim_z"] = _p["pos"][2] - 1.35
            _p["yaw"] = 0
    BEATS[_i]["shots"][-1] = sh(_at, "prop:timer", 0.5, "chest", 0, el=4, fov=46, face_y=0.3, amount=0.08, **W)
# 26: 깨진 쪽(-y, 보도 쪽)을 보도에서 봄, 마스크 남자는 오른쪽 보도에서 차를 봄
BEATS[26]["place"]["ms"] = [4.5, -4.5, 90]
BEATS[26]["shots"] = [sh(0, "prop:car", 0.45, "chest", 165, el=14, fov=56, move="push", amount=0.15, **W)]
# 40: 경찰차는 police_light_on 하나만 (겹침 금지), 차도 y=4 를 +x 방향으로 들어와 멈춤, 보도 쪽에서 봄
BEATS[40]["props"] = [P("police_light_on", 1.0, 4.0, 0, name="pcar", yaw=0, path=[[0.0, -14.0, 4.0, 0], ["w3", 1.0, 4.0, 0]])]
BEATS[40]["shots"] = [sh(0, "prop:pcar", 0.5, "chest", 160, el=12, fov=58, move="push", amount=0.1, **W)]
# 41: 경찰이 다가오는 얼굴 쪽(-y)에서, 남자 팔 잡을 때는 사람 안 가리는 쪽에서
BEATS[41]["shots"] = [sh(0, ["c0", "c1"], "medium", "chest", 185, el=8, fov=56, **W),
                      sh("w3", ["ms", "c0"], "medium", "chest", 120, el=6, fov=54, **W)]
# 42: 경찰차 하나만, 사람은 차 옆(보도 쪽)에서 멈춤
BEATS[42]["props"] = [P("police_light_on", 1.0, 4.0, 0, name="pcar", yaw=0)]
for _d in BEATS[42]["do"]:
    if _d.get("do") == "walk":
        _d["to"] = [_d["to"][0], 0.6]
BEATS[42]["shots"] = [sh(0, ["ms", "c0"], "medium", "chest", 200, el=10, fov=56, **W), sh("w4", "dh", "close", "chest", 10, el=2, **W)]
# 34: 종 클로즈업에 모니터 받침이 걸림 -> 도하
BEATS[34]["shots"] = [sh(0, "dh", "medium", "chest", -50, el=4, fov=50, move="push", amount=0.2, **W)]
BEATS[37]["shots"] = [sh(0, "ms", "medium", "chest", 120, el=-6, fov=50, move="push", amount=0.2, **W)]
BEATS[39]["shots"] = [sh(0, "dh", "close", "chest", -30, el=-4, fov=46, move="push", amount=0.15, **W)]
# 46: 모니터가 앞을 가리지 않게 손님 쪽(+x)에서
BEATS[46]["shots"] = [sh(0, "prop:r1", 0.5, "chest", -70, el=32, fov=40, move="push", amount=0.25, **W)]
# ---- 4차 고침
BEATS[26]["shots"][0]["az"] = 190                     # 가로등 기둥이 앞을 가리지 않게
BEATS[37]["shots"] = [sh(0, "ms", "medium", "chest", 140, el=-4, fov=50, move="push", amount=0.2, **W)]
BEATS[41]["shots"] = [cam_top(0, ["c0", "c1", "ms"], az=30), cam_top("w3", ["ms", "c0"], az=60, el=30, size="medium")]
BEATS[42]["shots"][0] = sh(0, ["ms", "c0"], "medium", "chest", 300, el=10, fov=56, **W)
# ---- 5차 고침: 기둥·벽 밖 카메라, 빈 모니터 화면 클로즈업 없앰
BEATS[6]["shots"] = [sh(0, "dh", "medium", "chest", 330, el=6, fov=52, **W)]
BEATS[7]["shots"] = [sh(0, "dh", "medium", "chest", -50, el=4, fov=52, **W),
                     sh("w3", "dh", "close", "chest", -35, el=2, fov=44, move="push", amount=0.2, **W)]
BEATS[11]["shots"] = [sh(0, "dh", "medium", "chest", -60, el=4, fov=50, move="push", amount=0.2, **W),
                      sh("w2", "dh", "close", "chest", -50, el=0, fov=42, **W)]
# ---- 6차 고침: 마스크 남자 얼굴 앞을 모니터 뒷면이 가림 -> 보도 쪽(-y)에서 비스듬히
BEATS[6]["shots"] = [sh(0, "dh", "medium", "chest", 150, el=6, fov=52, **W)]
BEATS[26]["shots"] = [sh(0, "prop:car", 0.6, "chest", 190, el=18, fov=56, move="push", amount=0.12, **W)]
BEATS[31]["shots"][0] = sh(0, "ms", "close", "chest", 165, el=10, fov=44, move="push", amount=0.2, **W)
BEATS[36]["shots"][1] = sh("w5", "ms", "close", "chest", 165, el=10, fov=44, **W)
BEATS[33]["shots"][0] = sh(0, "ms", "close", "chest", 165, el=10, fov=44, **W)
BEATS[42]["shots"][0] = sh(0, "prop:pcar", 0.5, "chest", 160, el=12, fov=58, **W)
# 0·2: 스캐너를 총처럼 들어 올리지 않게 (계산대 아래 높이로만)
BEATS[2]["do"] = [d for d in BEATS[2]["do"] if not (d.get("do") == "pose" and d.get("pose") is WAVE_SMALL)] + [fc("dh", "smile", "w3")]

# ------------------------------------------------------------------ 음악·목소리
MUSIC_DIR = "/mnt/project-files/17편_편의점_알바의_밤샘_추리/music/"
MUSIC = [(0, "1_새벽_lofi_chillhop.wav", 0.0, 0.0),
         (7, "2_추리_noir_mystery.wav", 0.0, 0.0),
         (22, "3_발견_tense_suspense.wav", 0.0, 0.0),
         (34, "4_버티기_driving_tension.wav", 0.0, 0.0),
         (42, "5_엔딩_warm_acoustic.wav", 0.0, 0.0)]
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



# ------------------------------------------------------------------ 표정: 일반 이름 -> 17편 표정 (cv_<인물>_<표정>)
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
WHO = {"dh": "doha", "sr": "serin", "ms": "mask", "c0": "cop", "c1": "cop", "mm": "mom"}


def _have(n):
    return os.path.exists(os.path.join(FACE_DIR, n + ".png")) or any(f.startswith(n + ".") for f in os.listdir(FACE_DIR))


def sp_face(who, f):
    if not f or f.startswith("cv_"):
        return f
    base = WHO.get(who, "extra")
    e = GEN.get(f, f)
    for c in [e] + FALLBACK.get(e, []) + ["neutral"]:
        if _have("cv_%s_%s" % (base, c)):
            return "cv_%s_%s" % (base, c)
    return f


def map_faces(beats):
    for b in beats:
        for d in b["do"]:
            if "face" in d:
                d["face"] = sp_face(d["who"], d["face"])


def main():
    eng, vdir = sys.argv[1], sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else "conv_night"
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
