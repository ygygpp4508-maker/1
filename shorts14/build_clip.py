# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (13편): "운무곡의 유망주 닌자, 각성하다".

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- 내레이션: tts.py 줄별 wav 를 감정 태그(쉼/음량)로 이어 붙여 TOTAL 초(2분 45초)로 맞춤
- 보스 흑무(heukmu): 낮추고 메아리. 흑무 몸은 소품(heukmu*), 그림자 닌자는 인물(nj_shadow*)
- 자막: 엔진 자막은 끄고 subs.json 으로 overlay.py 에서 아래 자막 하나 (3편 스타일 테두리)
- 인물: 직접 만든 nj_ 캐릭터 (머릿결 헤어 + 만화 표정)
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

CAST_MAP = {"hg": "nj_hangyeol", "do": "nj_daon", "tg": "nj_taegang", "ms": "nj_master"}
for _i in range(3):
    CAST_MAP["e%d" % _i] = "nj_exam%d" % _i
for _i in range(6):
    CAST_MAP["k%d" % _i] = "nj_kid%d" % _i
for _i in range(4):
    CAST_MAP["a%d" % _i] = "nj_ad%d" % _i
for _i in range(14):
    CAST_MAP["s%d" % _i] = "nj_shadow%d" % (_i % 8)

VIL, ARN = "nj_village", "nj_arena"
POLES = [(-4.0, -10.0, 6.4), (3.5, -10.5, 4.4), (9.5, -4.0, 6.8)]          # 시험관이 올라서는 대나무 기둥 (x, y, 높이)
BOSS = (0.0, -23.0, -4.0)                                                   # 흑무: 절벽 난간 너머 계곡 위에 떠 있음
PINS = [(-15.5, -11.5, 5.1, 90), (15.5, -11.5, 5.1, 90), (-15.5, 18, 5.1, 90), (15.5, 18, 5.1, 90)]


def spin(name, x, y, z, yaw=90, prop="pinwheel_big", scale=1.0, speed=240.0, dur=14.0, **kw):
    """경사(pitch) 회전으로 빙글 도는 큰 바람개비."""
    keys = [[t * 0.5, x, y, yaw, z, (speed * t * 0.5) % 100000, scale] for t in range(int(dur * 2) + 1)]
    return P(prop, x, y, z, name=name, path=keys, **kw)


def pins(glow=False, speed=240.0):
    out = [spin("pin%d" % i, x, y, z, yaw, "pinwheel_big_glow" if glow else "pinwheel_big", speed=speed)
           for i, (x, y, z, yaw) in enumerate(PINS)]
    out.append(spin("pintower", -26, -6.4, 15.0, 90, "pinwheel_big_glow" if glow else "pinwheel_big", 1.6, speed * 0.7))
    return out


def knot(name, t0, t1, p0, p1, big=False, spin_=720.0):
    """던진 바람 매듭: p0 -> p1 로 날아감 (빙글 돌며)."""
    (x0, y0, z0), (x1, y1, z1) = p0, p1
    import math
    yaw = math.degrees(math.atan2(-(x1 - x0), (y1 - y0)))
    return P("wind_knot_big" if big else "wind_knot", x0, y0, z0, name=name, show=t0, hide=t1,
             path=[[t0, x0, y0, yaw, z0, 0, 1.0], [t1, x1, y1, yaw, z1, spin_, 1.0]])


def boss(pose_="", show=None, hide=None, z=BOSS[2], scale=1.4, x=BOSS[0], y=BOSS[1], path=None, name=None):
    d = P("heukmu" + (("_" + pose_) if pose_ else ""), x, y, z, name=name or ("boss" + pose_), scale=scale)
    if show is not None:
        d["show"] = show
    if hide is not None:
        d["hide"] = hide
    if path:
        d["path"] = path
    return d


def tadd(t, d):
    """시각 + d 초 ("w3+0.2" 같은 단어 기준 시각도 오프셋을 합쳐 한 번만 씀: 엔진은 +가 하나만 됨)."""
    if not isinstance(t, str):
        return round(t + d, 3)
    import re
    m = re.match(r"w(\d+)\s*([+-]\s*[\d.]+)?$", t.strip())
    off = float(m.group(2).replace(" ", "")) if m.group(2) else 0.0
    return "w%s%+.2f" % (m.group(1), off + d)


def puff(t, x, y, name):
    return P("ink_puff", x, y, 0.0, name=name, show=t, path=[[t, x, y, 0, 0.0, 0, 0.4], [tadd(t, 0.6), x, y, 40, 0.4, 0, 1.3]])


def slash(t, x, y, z, yaw, name):
    t1 = tadd(t, 0.35)
    return P("wind_slash", x, y, z, name=name, show=t, hide=t1, yaw=yaw,
             path=[[t, x, y, yaw, z, 0, 0.6], [t1, x, y, yaw, z, 0, 1.3]])


def shadows(ids, xy, yaw=0, f=None):
    return {s: [x, y, yaw] for s, (x, y) in zip(ids, xy)}


SH_XY = [(-8, -8), (-4, -9.5), (0, -10), (4, -9.5), (8, -8), (-11, -5), (11, -5), (-6, -6), (6, -6), (-2, -7.5),
         (2, -7.5), (-9.5, -10.5), (9.5, -10.5), (0, -12)]
SH = ["s%d" % i for i in range(14)]
KIDS = ["k%d" % i for i in range(6)]
KID_PIN = {"k0": "pinwheel", "k1": "pinwheel_b", "k2": "pinwheel_c", "k3": "pinwheel", "k4": "pinwheel_b", "k5": "pinwheel_c"}


BEATS = [
    # 0 구름 위 절벽에 숨은 닌자 마을, 운무곡: 구름 바다 위 봉우리에서 마을로 (높은 와이드, 도는 바람개비)
    B(VIL, {"k0": [-6, 8, 30], "k1": [-3.5, 9, -20], "a0": [8, 10, 200], "a1": [10, 6, 150]}, look="nj_day",
      do=[hold("k0", "pinwheel"), hold("k1", "pinwheel_b"), walk("k0", 6, 12, "w1"), walk("k1", 9, 13, "w1"),
          fc("a0", "happy"), fc("a1", "happy")],
      props=pins() + [mk("town", 0, -2, 0, 30, 14)],
      shots=[sh(0, "prop:town", 1.0, "high", 180, world_az=True, el=12, fov=62, move="push", amount=0.2)],
      sfx=[["nj_wind_throw", 0.3, 0.15]]),
    # 1 이 마을 닌자들은 바람을 매듭으로 묶어 싸운다: 광장에서 대련하는 상급 닌자 둘
    B(VIL, {"e0": [-4, 4, -70], "e1": [4.5, 3, 70]}, look="nj_day",
      do=[fc("e0", "kg_determined"), fc("e1", "kg_determined"), pose("e0", THROW, "w2", keep=True),
          pose("e1", READY, 0, keep=True), dict(who="e1", do="jump", at="w3", dx=1.5, height=2.2)],
      props=pins() + [knot("k1a", "w2", "w3+0.1", (-3.0, 4.0, 3.2), (4.8, 3.0, 2.8))],
      shots=[sh(0, ["e0", "e1"], "medium", "chest", 0, world_az=True, el=8, fov=62, move="push", amount=0.15)],
      sfx=[["nj_wind_throw", "w2", 0.5], ["whoosh", "w3", 0.3]]),
    # 2 나는 한결. 열일곱 살, 마을이 가장 기대하는 유망주다: 광장을 걷는 한결, 손 흔드는 아이들, 감탄하는 어른들
    B(VIL, {"hg": [-6, 10, -90], "k2": [-1, 5, 160], "k3": [1, 5.5, 200], "a2": [5, 3, 210], "a3": [7, 5, 230]},
      look="nj_day",
      do=[fc("hg", "kg_proud"), walk("hg", 4, 9, 0.3), fc("k2", "joy"), fc("k3", "happy"),
          dict(who="k2", do="wave", at="w1"), dict(who="k3", do="wave", at="w2"), fc("a2", "happy"), fc("a3", "grin")],
      props=pins(),
      shots=[sh(0, "hg", "medium", "chest", 20, el=4, follow=True), sh("w3", "hg", "close", "chest", 25, el=2,
                                                                       move="push", amount=0.12)],
      sfx=[["nj_bell", "w4", 0.12]]),
    # 3 오늘은 상급 닌자 승급 시험 날: 폭포 연못 무대 와이드, 한결과 시험관 셋, 정자의 사부
    B(ARN, {"hg": [0, 3, 180], "e0": [-3, -3, 0], "e1": [0, -4, 0], "e2": [3, -3, 0], "ms": [12.5, -7.5, 240]},
      look="nj_day",
      do=[fc("hg", "kg_determined"), fc("e0", "kg_cold"), fc("e1", "kg_cold"), fc("e2", "kg_cold"), fc("ms", "neutral"),
          pose("e0", CROSS, 0, keep=True), pose("e2", CROSS, 0, keep=True)],
      props=[mk("arena", 0, -6, 0, 30, 16)],
      shots=[sh(0, "prop:arena", 1.0, "high", 0, world_az=True, el=22, fov=60, move="push", amount=0.2)],
      sfx=[["s_chime", "w2", 0.2]]),
    # 4 시험관 셋을 상대로, 일 분만 버텨 보거라 (사부)
    B(ARN, {"ms": [6.5, -5.5, 300], "hg": [0, 3, 140]},
      do=[fc("ms", "kg_cold"), pose("ms", {"rarm.swing": 70, "rarm.raise": 25}, "w1", keep=True), fc("hg", "kg_determined", "w3")],
      shots=[sh(0, "ms", "close", "chest", 10, el=2, move="push", amount=0.12), sh("w3", "hg", "close", "chest", -15)]),
    # 5 시험관 셋이 동시에 대나무 기둥 위로 뛰어올랐다
    B(ARN, {"e0": [POLES[0][0], POLES[0][1], 20], "e1": [POLES[1][0], POLES[1][1], 0], "e2": [POLES[2][0], POLES[2][1], -40],
            "hg": [0, 2, 180]},
      flying={"e0": 0.0, "e1": 0.0, "e2": 0.0},
      do=[dict(who="e0", do="fly", h=POLES[0][2], at="w1", dur=0.45), dict(who="e1", do="fly", h=POLES[1][2], at="w1+0.12", dur=0.45),
          dict(who="e2", do="fly", h=POLES[2][2], at="w1+0.24", dur=0.45), fc("e0", "kg_determined"), fc("e1", "smug"),
          fc("e2", "kg_determined"), pose("e0", READY, "w2", keep=True), pose("e1", READY, "w2", keep=True),
          pose("e2", READY, "w2", keep=True), fc("hg", "kg_determined"), pose("hg", READY, "w1", keep=True)],
      props=[mk("poles", 3, -8, 0, 16, 9)],
      shots=[sh(0, "prop:poles", 1.0, "ground", 0, world_az=True, el=-6, fov=60, move="push", amount=0.15)],
      sfx=[["whoosh", "w1", 0.4], ["whoosh", "w1+0.25", 0.35], ["nj_splash", "w1", 0.2]]),
    # 6 나는 바람 매듭 세 개를 한 번에 던졌다: 한결 뒤에서, 기둥 위 시험관 셋에게 날아가는 매듭 셋
    B(ARN, {"hg": [0, 2, 180], "e0": [POLES[0][0], POLES[0][1], 20], "e1": [POLES[1][0], POLES[1][1], 0],
            "e2": [POLES[2][0], POLES[2][1], -40]},
      flying={"e0": POLES[0][2], "e1": POLES[1][2], "e2": POLES[2][2]},
      do=[fc("hg", "kg_battlecry", "w2"), pose("hg", READY, 0, keep=True), pose("hg", FAN, "w2", keep=True),
          fc("e0", "shock", "w3"), fc("e1", "shock", "w3"), fc("e2", "shock", "w3"), pose("e0", READY, 0, keep=True),
          pose("e1", READY, 0, keep=True), pose("e2", READY, 0, keep=True)],
      props=[knot("ka", "w2", "w2+0.55", (-0.8, 1.2, 3.4), (POLES[0][0], POLES[0][1], POLES[0][2] + 3.0)),
             knot("kb", "w2+0.05", "w2+0.5", (0.0, 1.0, 3.6), (POLES[1][0], POLES[1][1], POLES[1][2] + 3.0)),
             knot("kc", "w2+0.1", "w2+0.6", (0.8, 1.2, 3.4), (POLES[2][0], POLES[2][1], POLES[2][2] + 3.0))],
      shots=[sh(0, "hg", "medium", "chest", 160, el=6, fov=62), sh("w2+0.2", ["hg", "e1"], "wide", "chest", 150, el=8, fov=62)],
      sfx=[["nj_wind_throw", "w2", 0.6], ["nj_wind_throw", "w2+0.1", 0.4], ["nj_impact", "w2+0.55", 0.35]],
      fx=[spark("w2+0.55", POLES[1][0], POLES[1][1], POLES[1][2] + 3, n=6, area=1.5)]),
    # 7 십 초. 시험관 셋이 전부 연못에 빠져 있었다: 물 위에 뻗은 셋, 무대 위 한결 (도는 별)
    B(ARN, {"hg": [0, 1, 160]},
      do=[lie("e0", -10, 0, 70, 0, "dizzy"), lie("e1", -2, -10.5, 10, 0, "dizzy"), lie("e2", 10.5, -1, -80, 0, "dizzy"),
          fc("hg", "kg_smirk", "w1"), pose("hg", CROSS, "w1", keep=True)],
      props=[P("splash", -10, 0, 0.0, name="sp1"), P("splash", -2, -10.5, 0.0, name="sp2"), P("splash", 10.5, -1, 0.0, name="sp3"),
             P("stars_dizzy", -10, 0.3, 1.6, name="st1", path=[[0, -10, 0.3, 0, 1.6], [6, -10, 0.3, 720, 1.6]]),
             P("stars_dizzy", -2, -10.2, 1.6, name="st2", path=[[0, -2, -10.2, 0, 1.6], [6, -2, -10.2, 720, 1.6]]),
             P("stars_dizzy", 10.5, -0.7, 1.6, name="st3", path=[[0, 10.5, -0.7, 0, 1.6], [6, 10.5, -0.7, 720, 1.6]]),
             mk("pond", 0, -3, 0, 26, 10)],
      shots=[sh(0, "prop:pond", 1.0, "high", 0, world_az=True, el=30, fov=60), sh("w1", "hg", "medium", "chest", 15, el=4,
                                                                                 move="push", amount=0.15)],
      sfx=[["nj_splash", 0.0, 0.5], ["nj_splash", 0.15, 0.4], ["nj_splash", 0.3, 0.4]]),
    # 8 쳇, 또 한결이야? (태강, 팔짱)
    B(ARN, {"tg": [-5, 5, 140], "do": [-7.2, 5.6, 150], "hg": [2, 0, -40]},
      do=[fc("tg", "kg_sneer"), pose("tg", CROSS, 0, keep=True), fc("do", "happy"), fc("hg", "neutral")],
      shots=[sh(0, "tg", "close", "chest", 20, el=2, move="push", amount=0.12)]),
    # 9 태강아, 인정할 건 인정해 (다온이 팔꿈치로 쿡)
    B(ARN, {"tg": [-5, 5, 140], "do": [-7.2, 5.6, 150]},
      do=[fc("do", "grin"), pose("do", NUDGE, "w1", keep=True), fc("tg", "kg_worry", "w2"), pose("tg", CROSS, 0, keep=True)],
      shots=[sh(0, ["do", "tg"], "medium", "chest", 10, el=3)]),
    # 10 사부님이 은방울을 걸어 주셨다: 은방울을 건네받는 한결
    B(ARN, {"ms": [-1.4, 0, -90], "hg": [1.4, 0, 90]},
      do=[hold("ms", "silver_bell", 0, "w2"), dict(who="ms", do="give", to="hg", item="silver_bell", at="w2"),
          fc("ms", "happy"), fc("hg", "kg_proud", "w3"), pose("hg", BOW, "w4")],
      shots=[sh(0, ["ms", "hg"], "medium", "chest", 0, world_az=True, el=4, move="push", amount=0.15)],
      sfx=[["nj_bell", "w2+0.3", 0.45]], fx=[spark("w2+0.3", 0.6, 0, 3.0, n=4, area=0.8)]),
    # 11 강한 바람일수록, 혼자 불면 쉽게 꺾인다 (사부 클로즈업)
    B(ARN, {"ms": [-1.4, 0, -60], "hg": [1.4, 0, 90]},
      do=[fc("ms", "kg_worry"), pose("ms", {"head.nod": 6}, 0, keep=True), hold("hg", "silver_bell"), fc("hg", "neutral")],
      shots=[sh(0, "ms", "close", "chest", -10, el=1, move="push", amount=0.15)],
      sfx=[["nj_wind_throw", "w3", 0.12]]),
    # 12 그때는 그 말이 무슨 뜻인지 몰랐다: 노을 진 마을 난간, 은방울을 든 한결 뒷모습
    B(VIL, {"hg": [2, -12.2, 160]}, look="nj_dusk",
      do=[hold("hg", "silver_bell"), pose("hg", HOLD_UP, 0, keep=True), fc("hg", "kg_smirk")],
      props=pins(speed=90),
      shots=[sh(0, "hg", "medium", "chest", 200, el=6, fov=55, move="pull", amount=0.2)]),
    # 13 그날 밤은 마을의 등불 축제였다: 축제 와이드 (켜진 등불, 사람들)
    B(VIL, {"a0": [-7, 6, 160], "a1": [-5, 7, 200], "a2": [6, 5, 200], "a3": [8, 7, 150], "do": [1, 9, 180],
            "tg": [3, 10, 200], "k0": [-2, 3, 180], "k1": [2.5, 2.5, 160]}, look="nj_fest",
      do=[fc(k, "happy") for k in ("a0", "a1", "a2", "a3", "do", "k0", "k1")] + [fc("tg", "grin"),
          hold("k0", "pinwheel"), hold("k1", "pinwheel_c"), pose("a1", {"rarm.swing": 90}, "w1", keep=True)],
      props=pins(speed=120) + [mk("fest", 0, 2, 0, 30, 18)],
      shots=[sh(0, "prop:fest", 1.0, "high", 0, world_az=True, el=16, fov=58, move="push", amount=0.2)],
      sfx=[["nj_festival_amb", 0.0, 0.25]]),
    # 14 골목마다 종이 등불이 켜지고, 아이들은 바람개비를 들고 뛰어다녔다
    B(VIL, {"k0": [-9, 6, -90], "k1": [-10.5, 7.5, -90], "k2": [-12, 6.5, -90], "k3": [10, 3, 90],
            "a0": [-4, 11, 180], "a1": [5, 11, 180]}, look="nj_fest",
      do=[hold(k, KID_PIN[k]) for k in ("k0", "k1", "k2", "k3")] +
         [dict(who="k0", do="run", to=[9, 6], at=0.2), dict(who="k1", do="run", to=[8, 8], at=0.35),
          dict(who="k2", do="run", to=[6.5, 6.5], at=0.5), dict(who="k3", do="run", to=[-6, 2], at=0.4)] +
         [fc(k, "joy") for k in ("k0", "k1", "k2", "k3")] + [fc("a0", "happy"), fc("a1", "happy")],
      props=pins(speed=200),
      shots=[sh(0, "k1", "medium", "chest", 180, world_az=True, el=8, follow=True, fov=60)],
      sfx=[["nj_festival_amb", 0.0, 0.25]]),
    # 15 자정이 되자, 등불이 하나씩 꺼지기 시작했다 (가까운 등불 줄)
    B(VIL, {"do": [0, 7, 160], "k0": [-1.5, 7.5, 200], "tg": [1.6, 8.0, 160]}, look="nj_fest",
      do=[fc("do", "worried", "w2"), fc("k0", "kg_fear", "w3"), fc("tg", "sus", "w2"),
          pose("do", LOOK_UP, "w2", keep=True), pose("k0", LOOK_UP, "w3", keep=True), pose("tg", LOOK_UP, "w2", keep=True)] ,
      props=[P("lantern_lit", -4.5 + 1.8 * i, 4.0, 5.2, name="ll%d" % i, hide="w3+%.2f" % (0.35 * i)) for i in range(6)] +
            [P("lantern_off", -4.5 + 1.8 * i, 4.0, 5.2, name="lo%d" % i, show="w3+%.2f" % (0.35 * i)) for i in range(6)] +
            [mk("lrow", 0, 4, 3.6, 10, 3)],
      shots=[sh(0, "prop:lrow", 1.0, "chest", 190, world_az=True, el=-10, fov=55, move="push", amount=0.1),
             sh("w4", ["do", "k0", "tg"], "medium", "chest", 180, world_az=True, el=4)],
      sfx=[["nj_lantern_out", "w3", 0.35], ["nj_lantern_out", "w3+0.7", 0.3], ["nj_lantern_out", "w3+1.4", 0.3],
           ["s_drone", "w3", 0.25]]),
    # 16 계곡 아래에서 검은 연기가 거꾸로 솟아올랐다 (난간 너머 연기 기둥, 사람들 뒷모습)
    B(VIL, {"do": [-2, -9.5, 180], "tg": [1.5, -9.8, 190], "a2": [4.5, -9, 200], "k0": [-4.5, -9.2, 170]}, look="nj_dark",
      do=[fc(k, "kg_fear") for k in ("do", "tg", "a2", "k0")] + [pose(k, LOOK_UP, "w2", keep=True) for k in ("do", "tg", "a2")],
      props=[P("smoke_column", 0, -32, -70, name="smoke", path=[[0, 0, -32, 0, -50, 0, 0.8], [1.2, 0, -32, 20, -30, 0, 1.15], [4.0, 0, -32, 40, -22, 0, 1.3]]),
             mk("cliff", 0, -18, 0, 26, 20)],
      shots=[sh(0, "prop:cliff", 1.0, "chest", 0, world_az=True, el=4, fov=60, move="push", amount=0.15)],
      sfx=[["nj_smoke_rise", 0.2, 0.6], ["nj_boss_drone", 0.6, 0.35]]),
    # 17 오랜만이구나, 운무곡 (연기 속에서 나타난 흑무의 가면)
    B(VIL, {}, look="nj_dark",
      props=[boss(path=[[0, BOSS[0], BOSS[1], 0, -12, 0, 1.4], [1.6, BOSS[0], BOSS[1], 0, BOSS[2], 0, 1.4]]),
             P("smoke_column", 0, -32, -24, name="smoke"), mk("mask", 0, -22.0, 5.4, 8.0, 7.0)],
      shots=[sh(0, "prop:mask", 1.0, "chest", 0, world_az=True, el=-6, fov=45, move="push", amount=0.25)],
      sfx=[["nj_boss_drone", 0.0, 0.5], ["s_dark", 0.1, 0.4]]),
    # 18 백 년 전 마을에서 쫓겨난 배신자, 흑무 (와이드, 겁에 질린 사람들)
    B(VIL, {"do": [-3, -4, 0], "tg": [2, -4.5, 10], "a0": [-7, -3, 20], "a1": [6, -3, -20], "k1": [-1, -2.5, 0],
            "k2": [4, -2, -10], "ms": [0, 2, 0]}, look="nj_dark",
      do=[fc(k, "terror") for k in ("do", "a0", "a1", "k1", "k2")] + [fc("tg", "kg_fear"), fc("ms", "kg_cold"),
          pose("k1", SCARED, 0, keep=True), pose("k2", SCARED, 0, keep=True)],
      props=[boss(), P("smoke_column", 0, -32, -24, name="smoke"), mk("all", 0, -12, 0, 32, 22)],
      shots=[sh(0, "prop:all", 1.0, "chest", 0, world_az=True, el=2, fov=60, move="pull", amount=0.15)],
      sfx=[["nj_boss_drone", 0.0, 0.35]]),
    # 19 연기 속에서 가면을 쓴 그림자 닌자들이 수십 명 걸어 나왔다
    B(VIL, {s: [x, y - 3.5, 0] for s, (x, y) in zip(SH, SH_XY)}, look="nj_dark",
      do=[walk(s, x, y, 0.1 + 0.08 * i) for i, (s, (x, y)) in enumerate(zip(SH, SH_XY))],
      props=[boss(), P("smoke_column", 0, -32, -24, name="smoke")] +
            [puff(0.1 + 0.08 * i, x, y - 3.5, "pf%d" % i) for i, (x, y) in enumerate(SH_XY[:8])] +
            [mk("army", 0, -9, 0, 24, 8)],
      shots=[sh(0, "prop:army", 1.0, "ground", 0, world_az=True, el=-4, fov=60, move="push", amount=0.2)],
      sfx=[["nj_puff", 0.1, 0.4], ["nj_puff", 0.5, 0.3], ["step_concrete", 0.8, 0.3]]),
    # 20 모두 아이들을 데리고 뒤로 물러나라 (사부, 아이들을 등 뒤로)
    B(VIL, {"ms": [0, 0, 180], "k0": [-1.4, 2.4, 180], "k1": [1.2, 2.6, 190], "k2": [0, 3.4, 170], "do": [-3, 3, 150]},
      look="nj_dark",
      do=[fc("ms", "kg_battlecry"), pose("ms", STOP, 0, keep=True), fc("k0", "terror"), fc("k1", "kg_fear"), fc("k2", "terror"),
          fc("do", "kg_determined"), walk("do", -5, 9, "w2"), walk("k0", -3.5, 10, "w2+0.2"), walk("k1", -1, 10.5, "w2+0.3"),
          walk("k2", -2, 11, "w2+0.1")],
      props=[boss()],
      shots=[sh(0, "ms", "medium", "chest", 180, world_az=True, el=2, move="push", amount=0.12)]),
    # 21 사부님, 여긴 제가 맡을게요 (한결이 앞으로, 목도리 휘날림)
    B(VIL, {"hg": [2, 5, 180], "ms": [-1.5, 1, 180]}, look="nj_dark",
      do=[fc("hg", "kg_determined"), walk("hg", 1.4, 3.2, 0.1), pose("hg", READY, "w2", keep=True), fc("ms", "worried")],
      props=[boss()],
      shots=[sh(0, "hg", "medium", "chest", 20, el=4, follow=True)],
      sfx=[["nj_wind_throw", "w2", 0.25]]),
    # 22 등불 골목을 가로지르며 그림자 닌자들을 하나씩 쓰러뜨렸다
    B(VIL, {"hg": [-9, 4, -90], "s0": [-4, 5, 90], "s1": [0, 3.5, 90], "s2": [4, 5, 90], "s3": [8, 3.5, 90]}, look="nj_dark",
      do=[fc("hg", "kg_battlecry"), dict(who="hg", do="run", to=[10, 4], at=0.1),
          pose("hg", SLASH, 0.55), pose("hg", SLASH2, 1.05), pose("hg", SLASH, 1.55), pose("hg", SLASH2, 2.05),
          dict(who="s0", do="fall_back", at=0.6), dict(who="s1", do="fall_back", at=1.1),
          dict(who="s2", do="fall_back", at=1.6), dict(who="s3", do="fall_back", at=2.1)],
      props=[boss(), slash(0.5, -4.6, 4.6, 2.6, -90, "sl0"), slash(1.0, -0.6, 3.8, 2.6, -90, "sl1"),
             slash(1.5, 3.4, 4.6, 2.6, -90, "sl2"), slash(2.0, 7.4, 3.8, 2.6, -90, "sl3")],
      shots=[sh(0, "hg", "medium", "chest", 0, world_az=True, el=4, follow=True, fov=62)],
      sfx=[["nj_wind_slash", 0.5, 0.5], ["nj_wind_slash", 1.0, 0.5], ["nj_wind_slash", 1.5, 0.5], ["nj_wind_slash", 2.0, 0.5]]),
    # 23 다섯, 열, 스물. 그림자들은 바람 매듭에 닿자마자 연기로 흩어졌다
    B(VIL, dict({"hg": [0, 2, 180]}, **{s: [x * 0.8, y * 0.5 + 5, 180] for s, (x, y) in zip(SH[4:12], SH_XY[:8])}),
      look="nj_dark",
      do=[fc("hg", "kg_grit"), pose("hg", FAN, "w0"), pose("hg", THROW, "w1"), pose("hg", FAN, "w2")] +
         [dict(who=s, do="vanish", at="w%d+%.2f" % (i // 3, 0.25 + 0.1 * (i % 3))) for i, s in enumerate(SH[4:12])],
      props=[boss()] + [puff("w%d+%.2f" % (i // 3, 0.25 + 0.1 * (i % 3)), x * 0.8, y * 0.5 + 5, "vp%d" % i)
                        for i, (x, y) in enumerate(SH_XY[:8])] +
            [knot("kn%d" % i, "w%d" % (i // 3), "w%d+%.2f" % (i // 3, 0.25 + 0.1 * (i % 3)), (0, 1.2, 3.2),
                  (x * 0.8, y * 0.5 + 5, 3.0)) for i, (x, y) in enumerate(SH_XY[:8])],
      shots=[sh(0, "hg", "wide", "chest", 160, el=10, fov=62), sh("w2", "hg", "medium", "chest", 30, el=4)],
      sfx=[["nj_wind_throw", "w0", 0.4], ["nj_puff", "w0+0.3", 0.4], ["nj_wind_throw", "w1", 0.4], ["nj_puff", "w1+0.3", 0.4],
           ["nj_wind_throw", "w2", 0.4], ["nj_puff", "w2+0.3", 0.4]]),
    # 24 저 녀석, 진짜 혼자 다 쓸어 버리잖아 (태강)
    B(VIL, {"tg": [-6, 9, 150], "do": [-8, 10, 160]}, look="nj_dark",
      do=[fc("tg", "kg_stunned"), fc("do", "shock"), pose("tg", {"head.nod": -6}, 0, keep=True)],
      shots=[sh(0, "tg", "close", "chest", 15, el=2, move="push", amount=0.15)]),
    # 25 그런데 흑무는, 웃고 있었다 (가면 클로즈업, 기울어진 고개)
    B(VIL, {}, look="nj_dark",
      props=[boss(path=[[0, BOSS[0], BOSS[1], 0, BOSS[2], 0, 1.4], [3.0, BOSS[0], BOSS[1], 8, BOSS[2] + 0.3, 0, 1.4]]),
             P("smoke_column", 0, -32, -24, name="smoke"), mk("mask", 0, -22.0, 5.8, 7.0, 6.0)],
      shots=[sh(0, "prop:mask", 1.0, "chest", 0, world_az=True, el=-8, fov=40, move="push", amount=0.25)],
      sfx=[["s_dark", "w1", 0.45]]),
    # 26 제법이구나, 꼬마야. 그 바람, 나한테 다오 (두 손바닥을 내미는 흑무)
    B(VIL, {"hg": [0, 2, 180]}, look="nj_dark",
      do=[fc("hg", "kg_grit"), pose("hg", READY, 0, keep=True)],
      props=[boss("absorb"), P("smoke_column", 0, -32, -24, name="smoke"), mk("bossall", 0, -20, 0, 14, 16)],
      shots=[sh(0, "prop:bossall", 1.0, "chest", 0, world_az=True, el=6, fov=58, move="push", amount=0.15)],
      sfx=[["nj_boss_drone", 0.0, 0.35]]),
    # 27 흑무가 손을 펴자, 내 바람 매듭이 전부 놈의 연기 속으로 빨려 들어갔다
    B(VIL, {"hg": [0, 2, 180]}, look="nj_dark",
      do=[fc("hg", "kg_battlecry"), pose("hg", FAN, "w0", keep=True), fc("hg", "shock", "w4")],
      props=[boss("absorb"), P("smoke_column", 0, -32, -24, name="smoke")] +
            [knot("ab%d" % i, "w0+%.2f" % (0.1 * i), "w3", (-1 + i, 1.0, 3.2),
                  (BOSS[0] + (-3.4 if i % 2 else 3.4), BOSS[1] + 3.4, BOSS[2] + 9.0)) for i in range(4)] +
            [mk("both", 0, -9, 2, 10, 14)],
      shots=[sh(0, ["hg"], "medium", "chest", 165, el=8, fov=60), sh("w3", "prop:both", 1.0, "chest", -10, world_az=True, el=4)],
      sfx=[["nj_wind_throw", "w0", 0.5], ["s_dark", "w4", 0.5]]),
    # 28 그 바람이 몇 배로 커져서 나에게 돌아왔다 (거대한 검붉은 매듭)
    B(VIL, {"hg": [0, 2, 180]}, look="nj_dark",
      do=[fc("hg", "terror", "w2"), pose("hg", GUARD, "w2", keep=True)],
      props=[boss("absorb"), knot("back", "w1", "w4", (BOSS[0], BOSS[1] + 4, BOSS[2] + 9.0), (0, 1.5, 3.0), big=True)],
      shots=[sh(0, "hg", "medium", "chest", 160, el=4, fov=62, move="push", amount=0.2)],
      sfx=[["nj_awaken_rise", "w1", 0.25], ["nj_impact", "w4", 0.6]]),
    # 29 나는 그대로 튕겨 날아가, 돌바닥에 처박혔다
    B(VIL, {"hg": [0, 2, 180]}, look="nj_dark",
      do=[fc("hg", "pain"), dict(who="hg", do="backwards", at=0.0, dur=0.7, dist=7.0), dict(who="hg", do="fall_back", at=0.55)],
      props=[P("crack_ground", 0, 10.5, 0.0, name="crack", show=0.8), mk("fly", 0, 7.6, 1.6, 3, 4)],
      shots=[sh(0, "prop:fly", 0.3, "chest", 90, world_az=True, el=8, fov=62)],
      sfx=[["whoosh", 0.0, 0.5], ["nj_impact", 0.8, 0.9]],
      fx=[["dust", 0.8, dict(pos=[0, 10, 0], n=10, spread=2.4, size=0.7)], ["impact", 0.8, dict(pos=[0, 10, 0.5], n=8, radius=2.0)]]),
    # 30 마을 최고의 유망주도, 겨우 이 정도구나 (쓰러진 한결 위로 드리운 흑무)
    B(VIL, {}, look="nj_dark",
      do=[lie("hg", 0, 10, 180, 0, "pain")],
      props=[boss("strike"), P("smoke_column", 0, -32, -24, name="smoke"), P("crack_ground", 0, 10.5, 0.0, name="crack"),
             mk("over", 0, -6, 0, 14, 30)],
      shots=[sh(0, "prop:over", 1.0, "chest", 0, world_az=True, el=8, fov=62, move="push", amount=0.15)],
      sfx=[["nj_boss_drone", 0.0, 0.4]]),
    # 31 연기 손이 나를 내리치려던 순간, 사부님이 앞을 막아섰다
    B(VIL, {"ms": [-6, 7, 90]}, look="nj_dark",
      do=[lie("hg", 0, 10, 180, 0, "terror"), dict(who="ms", do="run", to=[1.4, 7.0], at=0.1), fc("ms", "kg_battlecry"),
          pose("ms", GUARD, "w4", keep=True)],
      props=[boss("strike"), P("crack_ground", 0, 10.5, 0.0, name="crack"),
             P("smoke_hand", 0, 0, 22, name="hand", yaw=0, path=[[0, 0, -2, 0, 24, 0, 1.0], ["w5+0.4", 0, 3.5, 0, 7.5, 0, 1.0]]),
             mk("save", 0, 7, 2.5, 3, 5)],
      shots=[sh(0, "prop:save", 0.32, "chest", -90, world_az=True, el=10, fov=60)],
      sfx=[["whoosh", 0.2, 0.4], ["s_dark", "w4", 0.5]]),
    # 32 그리고 사부님은 그대로 쓰러지셨다
    B(VIL, {"ms": [1.4, 7.0, 120]}, look="nj_dark",
      do=[lie("hg", 0, 10, 180, 0, "shock"), fc("ms", "pain"), dict(who="ms", do="fall_back", at="w1")],
      props=[P("crack_ground", 0, 10.5, 0.0, name="crack"), mk("fall", 1.6, 8.2, 1.0, 3, 3)],
      shots=[sh(0, "prop:fall", 0.3, "chest", -90, world_az=True, el=16, fov=60)],
      sfx=[["nj_impact", 0.0, 0.7], ["bodyfall_1", "w1+0.3", 0.5]]),
    # 33 사부님! (한결이 기어 가 사부를 안음)
    B(VIL, {"hg": [1.8, 9.5, -150]}, look="nj_dark",
      do=[lie("ms", 0, 5.4, 0, 0, "pain"), fc("hg", "scream"), pose("hg", KNEEL_UP, 0, keep=True)],
      shots=[sh(0, "hg", "close", "chest", -10, el=4, move="push", amount=0.15)]),
    # 34 한결아... 혼자, 불지 마라 (사부 클로즈업, 희미한 미소)
    B(VIL, {"hg": [1.8, 7.2, -150]}, look="nj_dark",
      do=[lie("ms", 0, 5.4, 0, 0, "kg_tearsmile"), fc("hg", "cry"), pose("hg", KNEEL, 0, keep=True)],
      props=[mk("msface", 0.5, 4.4, 0.6, 3, 2)],
      shots=[sh(0, "prop:msface", 0.5, "chest", 50, world_az=True, el=24, fov=45, move="push", amount=0.12)]),
    # 35 그제야 알았다. 나는 늘, 혼자서만 이기려고 했다는 걸
    B(VIL, {"hg": [1.8, 7.2, -150]}, look="nj_dark",
      do=[lie("ms", 0, 5.4, 0, 0, "sleep"), fc("hg", "kg_regret"), pose("hg", KNEEL_UP, 0, keep=True), hold("hg", "silver_bell")],
      shots=[sh(0, "hg", "close", "chest", 20, el=2, move="pull", amount=0.15)],
      sfx=[["nj_bell", "w4", 0.15]]),
    # 36 한결아! 우리 바람도 가져가! (다온이 바람개비를 들고 외침)
    B(VIL, {"do": [-2, 13, 180], "k0": [-4, 14, 180], "k1": [0, 14.2, 180]}, look="nj_dark",
      do=[hold("do", "pinwheel"), fc("do", "kg_battlecry"), pose("do", RAISE_PIN, "w1", keep=True), hold("k0", "pinwheel_b"),
          hold("k1", "pinwheel_c"), fc("k0", "kg_determined"), fc("k1", "kg_determined")],
      shots=[sh(0, "do", "close", "chest", 0, el=2, move="push", amount=0.15)],
      sfx=[["nj_wind_throw", "w1", 0.2]]),
    # 37 다온이, 태강이, 마을 아이들이 바람개비를 일제히 높이 들었다
    B(VIL, dict({"do": [-2, 13, 180], "tg": [2.4, 13.4, 190]}, **{k: [-5 + 2.0 * i, 15.6 - (i % 2) * 0.9, 180]
                                                                  for i, k in enumerate(KIDS)}), look="nj_dark",
      do=[hold("do", "pinwheel"), hold("tg", "pinwheel_c"), fc("do", "kg_determined"), fc("tg", "kg_determined"),
          pose("do", RAISE_PIN, 0, keep=True), pose("tg", RAISE_PIN, "w1", keep=True)] +
         [hold(k, KID_PIN[k]) for k in KIDS] + [pose(k, RAISE_PIN, "w%d" % (2 + i % 3), keep=True) for i, k in enumerate(KIDS)] +
         [fc(k, "kg_determined") for k in KIDS],
      props=[mk("line", 0, 14.4, 1.5, 4, 4)],
      shots=[sh(0, "prop:line", 0.36, "chest", 180, world_az=True, el=8, fov=60, move="pull", amount=0.12)]),
    # 38 수백 개의 바람개비가 돌며, 마을의 모든 바람이 나에게 모여들었다 (푸른빛, 바람 줄기)
    B(VIL, dict({"hg": [0, 7.5, 0], "do": [-2, 13, 180], "tg": [2.4, 13.4, 190]},
                **{k: [-7 + 2.8 * i, 15.5 - (i % 2) * 0.8, 180] for i, k in enumerate(KIDS)}), look="nj_awake",
      do=[lie("ms", 0, 5.4, 0, 0, "sleep"), fc("hg", "kg_determined"), hold("do", "pinwheel_glow"), hold("tg", "pinwheel_glow"),
          pose("do", RAISE_PIN, 0, keep=True), pose("tg", RAISE_PIN, 0, keep=True)] +
         [hold(k, "pinwheel_glow") for k in KIDS] + [pose(k, RAISE_PIN, 0, keep=True) for k in KIDS],
      props=pins(glow=True, speed=720) +
            [P("wind_stream", x, y, 5.0, name="ws%d" % i, yaw=yaw, show="w1+%.2f" % (0.15 * i))
             for i, (x, y, yaw) in enumerate(((-15, -10, -130), (15, -10, 130), (-15, 18, -40), (15, 18, 40), (-24, -5, -110)))] +
            [P("wind_swirl", 0, 7.5, 0.0, name="swirl", show="w3", path=[["w3", 0, 7.5, 0, 0, 0, 0.3], ["w5+1", 0, 7.5, 300, 0, 0, 1.0]]),
             mk("vil", 0, 4, 0, 34, 22)],
      shots=[sh(0, "prop:vil", 1.0, "high", 0, world_az=True, el=24, fov=62, move="push", amount=0.2)],
      sfx=[["nj_awaken_rise", "w1", 0.5]]),
    # 39 은방울이 울리고, 내 눈이 푸르게 타올랐다 (얼굴 클로즈업, 눈빛)
    B(VIL, {"hg": [0, 7.5, 0]}, look="nj_awake",
      do=[fc("hg", "kg_determined"), hold("hg", "silver_bell_glow"), pose("hg", HOLD_UP, 0, keep=True)],
      props=[P("aura", 0, 7.5, 0.0, name="aura", path=[[0, 0, 7.5, 0, 0, 0, 1.0], [6, 0, 7.5, 360, 0, 0, 1.0]]),
             P("eye_glow", 0, 8.12, 4.6, name="eyes", show="w3")],
      shots=[sh(0, "hg", "close", "chest", 0, el=0, fov=40, move="push", amount=0.2)],
      sfx=[["nj_bell", "w0+0.2", 0.6], ["nj_awaken_rise", "w3", 0.5]], fx=[spark("w0+0.2", 0.6, 8.6, 3.2, n=5, area=1.0)]),
    # 40 각성. 바람이 거대한 푸른 학이 되어, 밤하늘을 뒤덮었다
    B(VIL, {"hg": [0, 7.5, 0]}, look="nj_awake",
      do=[fc("hg", "kg_determined"), pose("hg", AWAKE, 0, keep=True)],
      props=[P("aura", 0, 7.5, 0.0, name="aura"),
             P("crane", 0, 6, 4, name="crane", yaw=180, show="w0+0.3",
               path=[["w0+0.3", 0, 6, 180, 4, 0, 0.15], ["w2", 0, 0, 180, 16, 0, 0.8], ["w5+1", 0, -8, 180, 22, 0, 1.0]]),
             mk("sky", 0, -6, 6, 34, 26)],
      shots=[sh(0, "prop:sky", 1.0, "ground", 0, world_az=True, el=-14, fov=62, move="pull", amount=0.2)],
      sfx=[["nj_crane", "w1", 0.7], ["nj_awaken_rise", "w0", 0.5]], fx=[spark("w0+0.3", 0, 7.5, 3.0, n=10, area=2.5)]),
    # 41 마, 말도 안 돼. 그 바람을 혼자서 어떻게 (흑무, 흔들리는 가면)
    B(VIL, {}, look="nj_awake",
      props=[boss(path=[[0, BOSS[0], BOSS[1], 0, BOSS[2], 0, 1.4], [0.6, BOSS[0], BOSS[1] - 1.0, -6, BOSS[2], 0, 1.4],
                        [1.2, BOSS[0], BOSS[1] - 1.6, 5, BOSS[2], 0, 1.4], [3.0, BOSS[0], BOSS[1] - 2.0, 0, BOSS[2], 0, 1.4]]),
             P("smoke_column", 0, -32, -24, name="smoke"), mk("mask", 0, -23.5, 5.4, 8.0, 7.0)],
      shots=[sh(0, "prop:mask", 1.0, "chest", 0, world_az=True, el=-4, fov=45, move="push", amount=0.2)],
      sfx=[["s_dark", 0.0, 0.3]]),
    # 42 혼자가 아니야. 이건, 운무곡 전체의 바람이다 (한결, 뒤에 바람개비를 든 친구들)
    B(VIL, {"hg": [0, 7.5, 180], "do": [-3, 11.5, 180], "tg": [3, 11.6, 190], "k0": [-1.2, 12.5, 180], "k1": [1.4, 12.6, 180]},
      look="nj_awake",
      do=[fc("hg", "kg_battlecry", "w2"), pose("hg", POINT, "w3", keep=True), hold("do", "pinwheel_glow"), hold("tg", "pinwheel_glow"),
          hold("k0", "pinwheel_glow"), hold("k1", "pinwheel_glow"), pose("do", RAISE_PIN, 0, keep=True),
          pose("tg", RAISE_PIN, 0, keep=True), pose("k0", RAISE_PIN, 0, keep=True), pose("k1", RAISE_PIN, 0, keep=True),
          fc("do", "kg_determined"), fc("tg", "kg_determined"), fc("k0", "kg_determined"), fc("k1", "kg_determined")],
      props=[P("aura", 0, 7.5, 0.0, name="aura", path=[[0, 0, 7.5, 0, 0, 0, 1.0], [6, 0, 7.5, 360, 0, 0, 1.0]])],
      shots=[sh(0, "hg", "medium", "chest", 0, el=2, fov=55, move="push", amount=0.2)]),
    # 43 푸른 학이 내리꽂히자, 흑무의 연기가 한 번에 찢겨 나갔다
    B(VIL, {}, look="nj_awake",
      props=[boss(hide="w2+0.1"), boss("broken", show="w2+0.1", hide="w4"),
             P("crane_down", 0, 10, 30, name="dive", yaw=180, hide="w2+0.3",
               path=[[0, 0, 12, 180, 34, -10, 1.0], ["w2", 0, -18, 180, 6, -25, 1.0], ["w2+0.3", 0, -24, 180, 2, -25, 1.0]]),
             P("smoke_column", 0, -32, -24, name="smoke", hide="w3"), mk("hit", 0, -18, 0, 26, 26)],
      shots=[sh(0, "prop:hit", 1.0, "chest", 0, world_az=True, el=6, fov=62)],
      sfx=[["nj_crane", 0.0, 0.5], ["s_boom", "w2", 0.8], ["nj_wind_slash", "w2", 0.6]],
      fx=[spark("w2+0.1", 0, -22, 6, n=16, area=6.0), spark("w2+0.3", -4, -20, 9, n=10, area=5.0)]),
    # 44 흑무는 깨진 가면만 남긴 채, 바람 속으로 흩어졌다
    B(VIL, {"hg": [0, -8, 0]}, look="nj_awake",
      do=[fc("hg", "kg_cold"), pose("hg", {"head.nod": 14}, "w3", keep=True)],
      props=[P("mask_broken", 2.6, -6.5, 0.05, name="mask", show=0.4,
               path=[[0.4, 2.6, -6.5, 0, 4.0, 0, 1.4], [1.0, 2.6, -6.5, 20, 0.05, 0, 1.4]]),
             P("ink_puff", 0, -16, 0.0, name="fade", scale=3.0, hide="w3", path=[[0, 0, -16, 0, 0, 0, 3.0], ["w3", 0, -16, 90, 4, 0, 0.3]]),
             mk("m", 0, -4, 0, 9, 5)],
      shots=[sh(0, "prop:m", 1.0, "chest", 0, world_az=True, el=18, fov=55, move="push", amount=0.15)],
      sfx=[["nj_impact", 1.0, 0.3], ["nj_puff", 0.2, 0.4]]),
    # 45 아침 해가 뜨자, 사부님이 천천히 눈을 뜨셨다
    B(VIL, {"hg": [1.7, 4.4, 90], "do": [1.7, 2.6, 70]}, look="nj_dawn",
      do=[lie("ms", 0, 5.4, 0, 0, "sleep"), fc("ms", "kg_tearsmile", "w3"), fc("hg", "kg_tearsmile", "w4"), fc("do", "joy", "w4"),
          pose("hg", KNEEL_UP, 0, keep=True), pose("do", KNEEL_UP, 0, keep=True)],
      props=pins(speed=90) + [mk("msface", 0.5, 4.4, 0.6, 3, 2)],
      shots=[sh(0, "prop:msface", 0.32, "chest", 50, world_az=True, el=24, fov=55, move="push", amount=0.12)],
      sfx=[["s_chime", "w3", 0.3]]),
    # 46 그리고 그날 밤, 꺼졌던 등불이 다시 켜졌다. 이번 축제는, 모두가 함께였다 (다시 열린 등불 축제, 다 같이 웃음)
    B(VIL, dict({"hg": [0, 6.0, 180], "ms": [-2.2, 6.4, 195], "do": [2.2, 6.4, 165], "tg": [4.4, 7.0, 160],
                 "a0": [-7.5, 9.5, 200], "a1": [7.5, 9.8, 160], "a2": [-4.6, 9.8, 190], "a3": [5.0, 10.2, 170]},
                **{k: [x, 8.2 + (i % 2) * 0.7, 180] for i, (k, x) in enumerate(zip(KIDS, (-6.4, -4.4, -2.0, 1.4, 3.6, 6.2)))}),
      look="nj_fest",
      do=[fc("hg", "happy"), hold("hg", "silver_bell"), fc("ms", "kg_cheer"), fc("do", "joy"), fc("tg", "kg_smirk"),
          pose("do", CHEER, "w2", keep=True), pose("hg", CHEER, "w4", keep=True), pose("tg", CHEER, "w3", keep=True),
          fc("a0", "happy"), fc("a1", "happy"), fc("a2", "joy"), fc("a3", "joy")] +
         [fc(k, "joy") for k in KIDS] + [hold(k, KID_PIN[k]) for k in KIDS] +
         [pose(k, RAISE_PIN, "w%d" % (2 + i % 3), keep=True) for i, k in enumerate(KIDS)],
      props=pins(speed=200) + [mk("fest", 0, 7.4, 1.6, 4, 4)],
      shots=[sh(0, ["hg", "ms", "do"], "medium", "chest", 180, world_az=True, el=6, fov=55),
             sh("w4", "prop:fest", 0.34, "chest", 180, world_az=True, el=14, fov=62, move="pull", amount=0.25)],
      sfx=[["nj_festival_amb", 0.0, 0.3], ["nj_bell", "w4", 0.3], ["s_chime", "w6", 0.25]]),
]
assert len(BEATS) == 47, len(BEATS)


# ------------------------------------------------------------------ 음악·목소리
MUSIC_DIR = "/mnt/project-files/13편_닌자_마을_유망주_각성/music/"
# 10편부터: 장면마다 곡을 바꿈 (모두 CC0). (시작 줄, 파일, 곡 안 시작 초, 음량 dB)
MUSIC = [(0, "1_마을_mystic_flute.wav", 0.0, 0.0),
         (3, "2_시험_driving_drums.wav", 0.0, -3.0),
         (11, "1_마을_mystic_flute.wav", 10.0, -1.0),
         (13, "3_축제_festive_warm.wav", 0.0, 0.0),
         (15, "4_습격_dark_tension.wav", 10.0, 0.0),
         (31, "5_사부_sad_strings.wav", 40.0, 0.0),
         (37, "6_각성_epic_climax.wav", 30.0, 1.5),
         (45, "6_각성_epic_climax.wav", 75.0, -1.0)]


def fx_voice(x, spk):
    """흑무: 낮추고 짧은 메아리 두 번 (연기 속 목소리)."""
    def rate(y, r):
        n = int(len(y) / r)
        return np.interp(np.linspace(0, len(y) - 1, n), np.arange(len(y)), y).astype(np.float32)
    if spk != "heukmu":
        return x
    y = rate(x, 0.92)
    out = np.zeros(len(y) + int(0.5 * SR), np.float32)
    out[:len(y)] += y
    for d, g in ((0.14, 0.28), (0.3, 0.12)):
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


def main():
    eng, vdir = sys.argv[1], sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else "ninja_wind"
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
        if L["spk"] == "heukmu":
            d -= 0.5                                       # 메아리 꼬리는 자막 길이에서 뺌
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
