# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (14편): "지구행 마지막 우주선, 좌석은 하나".

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- 내레이션: tts.py 줄별 wav 를 감정 태그(쉼/음량)로 이어 붙여 TOTAL 초(2분 45초)로 맞춤
- AI 모아(moa): 살짝 겹친 금속 울림. 모아 얼굴은 홀로그램 소품(holo_moa)
- 자막: 엔진 자막은 끄고 subs.json 으로 overlay.py 에서 아래 자막 하나 (3편 스타일 테두리)
- 인물: 직접 만든 sp_ 캐릭터 (머릿결 헤어 + 현실감 표정)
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

CAST_MAP = {"no": "sp_noah", "by": "sp_byeol", "ma": "sp_ma", "pn": "sp_pan"}
for _i in range(6):
    CAST_MAP["k%d" % _i] = "sp_kid%d" % _i
    CAST_MAP["a%d" % _i] = "sp_ad%d" % _i
HALL, DOCK, CPT, SPC, EARTH = "sp_hall", "sp_dock", "sp_cockpit", "sp_space", "park"
BOARD = (0.0, -14.0, 3.5)          # 포인트 전광판 (홀 뒤 벽)
STATION = (0.0, -60.0, -10.0)      # 우주 바깥 정거장
EARTHP = (30.0, -260.0, -120.0)


def bots(xys, show=None):
    out = []
    for k, (x, y, yaw) in enumerate(xys):
        d = P("guard_bot", x, y, 0.0, name="bot%d" % k, yaw=yaw)
        if show is not None:
            d["show"] = show
        out.append(d)
    return out


def moa(x=0.0, y=-8.0, z=5.0, show=None, name="moa", scale=1.0):
    d = P("holo_moa", x, y, z, name=name, scale=scale)
    if show is not None:
        d["show"] = show
    return d


def meteor(name, t0, t1, p0, p1, kind="meteor_m", spin=360.0, scale=1.0):
    return P(kind, p0[0], p0[1], p0[2], name=name, show=t0, hide=t1, scale=scale,
             path=[[t0, p0[0], p0[1], 0, p0[2], 0, scale], [t1, p1[0], p1[1], 0, p1[2], spin, scale]])


def rain(t0, n=8, seed=3, x=0.0, y=-40.0, z=0.0, spread=30.0, dur=1.4, kind="meteor_s"):
    import random
    r = random.Random(seed)
    out = []
    for i in range(n):
        dx, dz = r.uniform(-spread, spread), r.uniform(-spread * 0.6, spread * 0.6)
        st = "%s+%.2f" % (t0, i * dur / n) if isinstance(t0, str) else t0 + i * dur / n
        en = "%s+%.2f" % (t0, i * dur / n + dur) if isinstance(t0, str) else t0 + i * dur / n + dur
        out.append(meteor("r%d_%d" % (seed, i), st, en, (x + dx, y - 40, z + dz + 20), (x + dx * 0.6, y + 60, z + dz - 10),
                          kind=kind if i % 3 else "meteor_m", spin=r.choice((-540, 540))))
    return out


def crowd_hall(n=6, y=5.0, f=None):
    ids = ["a%d" % i for i in range(min(n, 6))]
    xs = [-9, -6, -3, 3, 6, 9][:len(ids)]
    pl = {a: [x, y + (i % 2) * 2.0, 180 + (12 if x < 0 else -12)] for i, (a, x) in enumerate(zip(ids, xs))}
    do = [fc(a, f) for a in ids] if f else []
    return pl, do


BEATS = [
    # 0 쾅! 원자로가 멈췄다: 폭발 섬광 + 사람들이 넘어짐 (훅)
    B(HALL, {"no": [0, 3, 160], "a0": [-4, 1, 200], "a1": [4, 0, 150], "k0": [2.5, 8.5, 180], "a2": [6, 5, 200]},
      look="sp_dark",
      do=[dict(who="a0", do="fall", at=0.05, direction=-1), dict(who="a1", do="fall", at=0.12),
          dict(who="k0", do="fall", at=0.2), fc("no", "shock", 0), pose("no", SCARED, 0.05, keep=True), fc("a2", "terror", 0)],
      props=[P("reactor_core", 0, -11, 0, name="reactor", scale=1.2), P("alarm_light", -8, -12, 7, name="al0"),
             P("alarm_light", 8, -12, 7, name="al1"), mk("boom", 0, -10, 4, 10, 10)],
      shots=[sh(0, "prop:boom", 1.0, "chest", 0, world_az=True, el=6, fov=62, move="push", amount=0.25),
             sh("w2", ["no"], "medium", "chest", 20, el=4, fov=58)],
      sfx=[["sp_reactor_boom", 0.0, 0.9], ["sp_alarm", 0.4, 0.35]],
      fx=[["impact", 0.0, dict(pos=[0, -10, 4], n=12, radius=3.0)], spark(0.0, 0, -10, 5, n=10, area=3.0)]),
    # 1 경고. 남은 산소는 스물네 시간입니다 (모아 홀로그램)
    B(HALL, {"no": [-2, 4, 200], "a2": [3, 5, 160], "k1": [0, 7, 180]}, look="sp_dark",
      do=[pose(a, LOOK_UP, 0, keep=True) for a in ("no", "a2", "k1")] + [fc("no", "worried"), fc("k1", "kg_fear")],
      props=[moa(0, -6, 6), P("alarm_light", -8, -12, 7, name="al0"), P("alarm_light", 8, -12, 7, name="al1")],
      shots=[sh(0, "prop:moa", 0.6, "chest", 0, world_az=True, el=-10, fov=50, move="push", amount=0.15),
             sh("w2", ["no", "k1"], "medium", "chest", -20, el=-6)],
      sfx=[["sp_ui_beep", 0.0, 0.4], ["sp_alarm", 0.0, 0.2]]),
    # 2 지구로 가는 셔틀은 단 한 대. 좌석은 하나였다 (우주 바깥: 정거장 뒤에 붙은 셔틀)
    B(SPC, {}, look="sp_space_off",
      props=[mk("sh", 0, 52, 0, 26, 16)],
      shots=[sh(0, "prop:sh", 1.0, "chest", 60, world_az=True, el=12, fov=50, move="push", amount=0.25)],
      sfx=[["sp_rumble", 0.0, 0.3]]),
    # 3 좌석은 포인트가 가장 높은 주민에게 (전광판 + 모아)
    B(HALL, {}, look="sp_day",
      do=[],
      props=[P("score_board_ma", *BOARD, name="board"), moa(-7, -9, 5.5), mk("bd", 0, -13, 11, 26, 16)],
      shots=[sh(0, "prop:bd", 1.0, "chest", 0, world_az=True, el=4, fov=58, move="push", amount=0.2)],
      sfx=[["sp_ui_beep", 0.0, 0.35], ["sp_score_flip", "w2", 0.3]]),
    # 4 일을 하면 포인트, 그 포인트로 산소와 밥 (노아가 산소통을 나름, 주민들 일함)
    B(HALL, {"no": [-6, 2, 90], "a3": [4, -2, 200], "a4": [8, 1, 160]}, look="sp_day",
      do=[dict(who="no", do="carry", item="oxygen_tank", to=[4, 3], at=0), pose("a3", WORK, 0, keep=True),
          fc("a4", "happy"), dict(who="a4", do="hold", item="oxygen_can", at="w6")],
      props=[P("score_board_ma", *BOARD, name="board")],
      shots=[sh(0, "no", "medium", "chest", 40, el=6, follow=True), sh("w6", ["a4"], "medium", "chest", -20, el=4)],
      sfx=[["sp_score_flip", "w2", 0.3], ["sp_ui_beep", "w6", 0.3]]),
    # 5 서로의 포인트를 빼앗기 시작했다 (밀치고 넘어짐)
    B(HALL, {"a0": [-3, 3, 270], "a1": [0, 3, 90], "a3": [4, 8.5, 200], "a5": [-6.5, 8, 160]}, look="sp_day",
      do=[fc("a0", "angry"), pose("a0", SHOVE, "w1", keep=True), dict(who="a1", do="backwards", at="w1+0.1", dur=0.5, dist=3.0),
          dict(who="a1", do="fall_back", at="w2"), fc("a3", "kg_rage"), pose("a3", SHOVE, "w2", keep=True), fc("a5", "shock")],
      props=[P("score_board_ma", *BOARD, name="board")],
      shots=[sh(0, ["a0", "a1"], "medium", "chest", 30, el=4), sh("w2", ["a1"], "medium", "ground", -40, el=-4)],
      sfx=[["whoosh", "w1", 0.35], ["bodyfall_1", "w2+0.2", 0.5]]),
    # 6 내 포인트가 백만이다. 그 좌석은 내 거야 (마 회장 + 경비 로봇)
    B(HALL, {"ma": [0, 0, 0]}, look="sp_day",
      do=[fc("ma", "smug"), pose("ma", ARMS_X, 0, keep=True)],
      props=bots([(-4, -2, 0), (4, -2, 0)]) + [P("score_board_ma", *BOARD, name="board")],
      shots=[sh(0, "ma", "medium", "low", 10, el=-12, fov=56, move="push", amount=0.15), sh("w3", "ma", "close", "chest", -15, el=-4)]),
    # 7 정거장 최고 부자, 마 회장이었다
    B(HALL, {"ma": [0, 0, 20], "a2": [-6, 4, 200], "a3": [6, 4, 160]}, look="sp_day",
      do=[fc("ma", "kg_smirk"), fc("a2", "worried"), fc("a3", "sus")],
      props=bots([(-4, -2, 0), (4, -2, 0)]),
      shots=[sh(0, ["ma"], "wide", "chest", 0, el=6, fov=58, move="push", amount=0.2)]),
    # 8 나는 노아. 내 포인트는 0점이었다
    B(HALL, {"no": [0, 2, 0]}, look="sp_day",
      do=[fc("no", "neutral"), fc("no", "kg_wink", "w3"), pose("no", SHRUG, "w3")],
      shots=[sh(0, "no", "close", "chest", 15, el=2), sh("w2", "no", "medium", "chest", -20, el=2, move="push", amount=0.12)],
      sfx=[["sp_ui_beep", "w3", 0.3]]),
    # 9 아이들 산소값으로 다 내줬으니까 (노아가 아이에게 산소 캔을 줌)
    B(HALL, {"no": [-1.5, 3, 270], "k2": [1.8, 3, 90], "k3": [4.8, 5.6, 110]}, look="sp_day",
      do=[dict(who="no", do="give", to="k2", item="oxygen_can", at="w0"), fc("k2", "joy", "w2"), fc("k3", "happy", "w2"),
          fc("no", "happy", "w2")],
      shots=[sh(0, ["no", "k2"], "medium", "chest", 180, world_az=True, el=4, move="push", amount=0.15)],
      sfx=[["sp_air_hiss", "w2", 0.25]]),
    # 10 노아야, 이번엔 너도 포인트 좀 모아 (별이)
    B(HALL, {"no": [1.8, 2, 110], "by": [-1.8, 2, 250]}, look="sp_day",
      do=[fc("by", "worried"), pose("by", {"rarm.swing": 40, "rarm.raise": -20}, "w2")],
      shots=[sh(0, "by", "close", "chest", -30, el=2), sh("w4", ["by", "no"], "medium", "chest", 180, world_az=True, el=4)]),
    # 11 괜찮아. 너희가 숨 쉬면, 그걸로 됐어 (노아 미소)
    B(HALL, {"no": [1.8, 2, 110], "by": [-1.8, 2, 250]}, look="sp_day",
      do=[fc("no", "happy"), fc("by", "teary", "w2")],
      shots=[sh(0, "no", "close", "chest", 30, el=2, move="push", amount=0.12)]),
    # 12 셔틀 비행 연습은 계속하고 있냐 (판 할아버지, 정비고)
    B(DOCK, {"pn": [-1.5, 2, 240], "no": [2, 2, 120]}, look="sp_dark",
      do=[fc("pn", "wz_elder_smile"), pose("pn", {"rarm.swing": 30, "rarm.raise": 20}, "w2")],
      props=[P("flight_sim", 6, -3, 0, name="sim", yaw=200)],
      shots=[sh(0, "pn", "medium", "chest", -25, el=4), sh("w3", ["pn", "no"], "medium", "chest", 15, el=6)]),
    # 13 매일 밤 몰래 한 비행 연습, 오천 번 (시뮬레이터 화면이 번쩍)
    B(DOCK, {"no": [0, 1.6, 180], "pn": [3.5, 3.5, 200]}, look="sp_dark",
      do=[pose("no", STEER, 0, keep=True), fc("no", "kg_determined"), pose("no", STEER_L, "w3"), pose("no", STEER_R, "w5"),
          fc("pn", "wz_elder_smile")],
      props=[P("flight_sim", 0, -3.5, 0, name="sim", yaw=0), mk("simv", 0, -1, 3.5, 9, 8)],
      shots=[sh(0, "prop:simv", 1.0, "chest", 0, world_az=True, el=12, fov=58), sh("w4", "no", "medium", "chest", 140, world_az=True, el=4)],
      sfx=[["sp_ui_beep", "w2", 0.3], ["sp_meteor_whoosh", "w4", 0.2]]),
    # 14 남은 시간 여섯 시간, 불빛이 하나씩 꺼짐
    B(HALL, {"a1": [-5, 6, 200], "a4": [5, 7, 160]}, look="sp_dark",
      do=[fc("a1", "worried"), fc("a4", "kg_fear")],
      props=[P("alarm_light", -8, -12, 7, name="al0"), P("alarm_light", 8, -12, 7, name="al1"), mk("hall", 0, -6, 4, 26, 12)],
      shots=[sh(0, "prop:hall", 1.0, "high", 0, world_az=True, el=18, fov=62, move="push", amount=0.2)],
      sfx=[["sp_power_down", "w3", 0.5], ["sp_power_down", "w4+0.4", 0.35]]),
    # 15 마 회장이 남은 산소 탱크를 전부 사들임 (로봇들이 탱크를 날라 쌓음)
    B(HALL, {"ma": [0, -2, 0]}, look="sp_dark",
      do=[fc("ma", "kg_sneer"), pose("ma", ARMS_X, 0, keep=True)],
      props=[P("oxygen_tank", -2.5 + 1.2 * k, -5.5 - (k % 2) * 1.3, 0, name="tank%d" % k) for k in range(5)] +
            [P("guard_bot", -9, 2, 0, name="botc", yaw=90, path=[[0, -9, 2, 90, 0, 0, 1], ["w5", -3, -2, 90, 0, 0, 1]])],
      shots=[sh(0, ["ma"], "medium", "chest", 25, el=6), sh("w5", ["ma"], "wide", "chest", -30, el=10)],
      sfx=[["sp_score_flip", "w3", 0.3]]),
    # 16 아이들이 숨이 막혀 쓰러짐 (별이도)
    B(HALL, {"k0": [-3, 4, 10], "k1": [0, 5, -10], "by": [4.6, 3.5, 20]}, look="sp_dark",
      do=[pose(k, COUGH, 0, keep=True) for k in ("k0", "k1", "by")] + [fc("k0", "pain"), fc("k1", "pain"), fc("by", "pain"),
          dict(who="k0", do="fall", at="w3"), dict(who="by", do="fall", at="w4", direction=1)],
      props=[mk("kids", 0, 4.5, 2, 10, 6)],
      shots=[sh(0, "prop:kids", 1.0, "chest", 10, world_az=True, el=6), sh("w4", "prop:kids", 0.6, "ground", -20, world_az=True, el=2)],
      sfx=[["bodyfall_1", "w3+0.2", 0.45], ["bodyfall_1", "w4+0.2", 0.45]]),
    # 17 회장님, 산소 좀 나눠 주세요 (노아가 달려가 외침)
    B(HALL, {"no": [6, 8, 200], "ma": [0, -2, 20]}, look="sp_dark",
      do=[dict(who="no", do="run", to=[1.8, 2.5], at=0), fc("no", "kg_sobangry"), pose("no", SHOUT, "w2", keep=True), fc("ma", "smug")],
      props=[P("oxygen_tank", -2.5 + 1.2 * k, -5.5 - (k % 2) * 1.3, 0, name="tank%d" % k) for k in range(5)],
      shots=[sh(0, "no", "medium", "chest", 30, el=4, follow=True), sh("w3", "no", "medium", "chest", 75, el=3)],
      sfx=[["step_concrete", 0.1, 0.3]]),
    # 18 0점짜리가 어디서 명령이야 (마 회장 내려다봄)
    B(HALL, {"no": [1.8, 2.5, 200], "ma": [0, -2, 20]}, look="sp_dark",
      do=[fc("ma", "kg_sneer"), pose("ma", POINT, "w3"), fc("no", "kg_sobangry")],
      shots=[sh(0, "ma", "close", "low", 10, el=-14, fov=50, move="push", amount=0.15)]),
    # 19 경비 로봇이 나를 바닥에 내던졌다
    B(HALL, {"no": [1.8, 2.5, 200]}, look="sp_dark",
      do=[fc("no", "pain", "w1"), dict(who="no", do="backwards", at="w1", dur=0.6, dist=5.0), dict(who="no", do="fall_back", at="w1+0.45")],
      props=[P("guard_bot", 0.5, -1.0, 0, name="botp", yaw=-20), mk("throw", 2.5, 5, 1.5, 4, 4)],
      shots=[sh(0, "prop:throw", 0.4, "chest", 80, world_az=True, el=8, fov=62)],
      sfx=[["whoosh", "w1", 0.45], ["bodyfall_1", "w1+0.75", 0.7]]),
    # 20 마지막 산소 캔을 쓰러진 별이에게 씌워 줌
    B(HALL, {"no": [0.2, 6.3, 180]}, look="sp_dark",
      do=[lie("by", 1.2, 3.0, 90, 0, "pain"), pose("no", KNEEL, 0, keep=True), fc("no", "teary"),
          dict(who="no", do="hold", item="oxygen_can", at=0, until="w5"), fc("by", "sleep", "w5")],
      shots=[sh(0, ["no", "by"], "medium", "high", 30, el=30, fov=52, move="push", amount=0.12)],
      sfx=[["sp_air_hiss", "w5", 0.4]]),
    # 21 그리고, 탑승 시간이 되었다 (전광판 아래 모인 사람들)
    B(HALL, dict({"ma": [0, -6, 0], "no": [6, 7, 200], "pn": [8.8, 8.2, 200], "by": [3.6, 8.6, 200]}, **crowd_hall(4, 3)[0]),
      look="sp_day", do=crowd_hall(4, 3, "worried")[1] + [pose(a, LOOK_UP, 0, keep=True) for a in ("a0", "a1", "a2", "a3")],
      props=[mk("hallw", 0, -4, 6, 26, 16)],
      shots=[sh(0, "prop:hallw", 1.0, "high", 0, world_az=True, el=14, fov=62, move="push", amount=0.2)],
      sfx=[["sp_ui_beep", 0.2, 0.3]]),
    # 22 최종 포인트 발표, 1위 마 회장 120만 점
    B(HALL, {"ma": [0, -6, 0]}, look="sp_day",
      do=[fc("ma", "joy", "w4"), pose("ma", CHEER, "w4")],
      props=[P("score_board_ma", *BOARD, name="board"), moa(-9, -10, 5)],
      shots=[sh(0, "prop:board", 1.15, "chest", 0, world_az=True, el=2, fov=55), sh("w4", "ma", "medium", "chest", 15, el=4)],
      sfx=[["sp_score_flip", "w3", 0.4], ["sp_crowd_cheer", "w5", 0.15]]),
    # 23 비켜라, 가난뱅이들. 지구는 내가 간다 (탑승구로 걸어감)
    B(DOCK, {"ma": [3, 6, 180], "a0": [-2.5, 2, 270], "a1": [5.2, 2.5, 90]}, look="sp_day",
      do=[fc("ma", "smug"), dict(who="ma", do="walk", to=[-5.5, -9.8], at="w1"), dict(who="a0", do="backwards", at="w0", dur=0.5, dist=1.5),
          fc("a0", "shock"), fc("a1", "angry")],
      shots=[sh(0, "ma", "medium", "chest", 20, el=4), sh("w4", "ma", "medium", "chest", 160, el=8)],
      sfx=[["step_concrete", "w1", 0.3]]),
    # 24 회장이 문(손바닥 인식기)에 손을 대자, 경고음
    B(DOCK, {"ma": [-6.6, -10.4, 200]}, look="sp_day",
      do=[pose("ma", TOUCH, "w2", keep=True), fc("ma", "shock", "w4")],
      props=[P("alarm_light", -3.5, -13.8, 9, name="al0", show="w4"), P("alarm_light", 3.5, -13.8, 9, name="al1", show="w4"),
             mk("scan", -7.2, -12.0, 2.4, 3, 3), mk("touch", -6.8, -11.2, 3.0, 6, 7)],
      shots=[sh(0, "prop:touch", 1.0, "chest", 35, world_az=True, el=6), sh("w4", "prop:scan", 0.5, "chest", 20, world_az=True, el=2)],
      sfx=[["sp_door_deny", "w4", 0.6], ["sp_alarm", "w4+0.2", 0.3]]),
    # 25 탑승 거부.
    B(DOCK, {}, look="sp_dock_red",
      props=[P("holo_moa_red", 0, -10, 2.5, name="moa"), mk("dd", 0, -12, 5, 10, 10)],
      shots=[sh(0, "prop:dd", 0.8, "chest", 0, world_az=True, el=-2, fov=50, move="push", amount=0.2)],
      sfx=[["sp_door_deny", 0.1, 0.4]]),
    # 26 뭐?! 내가 1등인데, 왜!
    B(DOCK, {"ma": [-4, -9, 20]}, look="sp_dock_red",
      do=[fc("ma", "kg_rage"), pose("ma", SHOUT, 0, keep=True)],
      shots=[sh(0, "ma", "close", "chest", 10, el=-6, fov=48, move="push", amount=0.35)]),
    # 27 방금 발표한 건, 가짜 포인트입니다 (모아, 사람들 술렁)
    B(DOCK, dict({"ma": [-4, -9, 20]}, **crowd_hall(5, 2)[0]), look="sp_dock_red",
      do=crowd_hall(5, 2, "shock")[1] + [fc("ma", "shock")],
      props=[moa(0, -11, 6.5)],
      shots=[sh(0, "prop:moa", 1.0, "chest", 180, world_az=True, el=10, fov=60), sh("w3", ["a1", "a2"], "medium", "chest", 0, el=4)]),
    # 28 진짜 포인트는 남에게 나눠 준 숨의 양 (회상: 노아가 캔을 건네던 모습 위로 모아 얼굴)
    B(HALL, {"no": [-1.5, 3, 270], "k2": [1.8, 3, 90]}, look="sp_day",
      do=[dict(who="no", do="give", to="k2", item="oxygen_can", at="w1"), fc("k2", "joy", "w3"), fc("no", "happy", "w3")],
      props=[moa(0, -6, 7, scale=1.4)],
      shots=[sh(0, ["no", "k2"], "medium", "chest", 180, world_az=True, el=6, fov=55, move="push", amount=0.15)],
      sfx=[["sp_air_hiss", "w3", 0.25]]),
    # 29 전광판의 숫자가 뒤집혔다. 마 회장, 0점
    B(HALL, {"ma": [0, -6, 0]}, look="sp_day",
      do=[fc("ma", "terror", "w3")],
      props=[P("score_board_ma", *BOARD, name="board", hide="w1+0.3"), P("score_board_noah", *BOARD, name="board2", show="w1+0.3")],
      shots=[sh(0, "prop:board", 0.8, "chest", 0, world_az=True, el=2, fov=55), sh("w3", "ma", "close", "chest", 10, el=-2)],
      sfx=[["sp_score_flip", "w1+0.2", 0.6]], fx=[spark("w1+0.3", 0, -13, 10, n=10, area=6.0)]),
    # 30 그리고 1위는... 나였다 (모두가 노아를 돌아봄)
    B(HALL, {"no": [0, 6, 0], "by": [-2.8, 7.4, 30], "pn": [3.2, 7.8, -20], "a0": [-5, 2, -40], "a1": [5, 2, 40], "a2": [-3, 0, -20]},
      look="sp_day",
      do=[fc("no", "kg_stunned"), fc("by", "joy", "w2"), fc("pn", "wz_elder_smile", "w2")] +
         [fc(a, "shock") for a in ("a0", "a1", "a2")],
      props=[P("score_board_noah", *BOARD, name="board2")],
      shots=[sh(0, "prop:board2", 0.8, "chest", 0, world_az=True, el=2, fov=55), sh("w2", "no", "medium", "chest", 0, el=4, move="push", amount=0.15)]),
    # 31 제가요?
    B(HALL, {"no": [0, 6, 0]}, look="sp_day",
      do=[fc("no", "shock"), pose("no", {"rarm.swing": 60, "rarm.raise": -50, "head.tilt": -8}, 0)],
      shots=[sh(0, "no", "close", "chest", 0, el=0, fov=46, move="push", amount=0.35)]),
    # 32 그 좌석은 조종석입니다 (빈 조종석)
    B(CPT, {}, look="sp_space",
      props=[moa(0, -3.2, 4.2, scale=0.7), mk("seat", 0, 0.3, 2.0, 4, 4)],
      shots=[sh(0, "prop:seat", 0.6, "chest", 20, world_az=True, el=10, fov=55, move="push", amount=0.25)],
      sfx=[["sp_ui_beep", 0.2, 0.35]]),
    # 33 셔틀은 정거장 전체를 끌고 갈 수 있었다 (정거장 전체 + 뒤에 붙은 셔틀)
    B(SPC, {}, look="sp_space_off",
      props=[mk("all", 0, 14, 0, 140, 60)],
      shots=[sh(0, "prop:all", 1.0, "chest", 70, world_az=True, el=22, fov=55, move="push", amount=0.15)],
      sfx=[["sp_rumble", "w3", 0.4]]),
    # 34 오천 번 연습한 녀석이, 바로 여기 있지 (판 할아버지가 노아 어깨를 짚음)
    B(DOCK, {"pn": [-1.2, 4, 270], "no": [1.2, 4, 90]}, look="sp_day",
      do=[fc("pn", "wz_elder_smile"), pose("pn", {"rarm.swing": 70, "rarm.raise": 40}, "w2", keep=True), fc("no", "kg_determined", "w3")],
      props=[mk("pair", 0, 4, 2.5, 6, 6)],
      shots=[sh(0, "prop:pair", 1.0, "chest", 0, world_az=True, el=4, move="push", amount=0.15)]),
    # 35 조종석에 앉았다. 손이 떨렸다
    B(CPT, {}, look="sp_space",
      do=[dict(who="no", do="sit", on="pilot", at=0), fc("no", "worried"), pose("no", STEER, "w1", keep=True)],
      shots=[sh(0, "no", "medium", "chest", 150, world_az=True, el=8), sh("w3", "no", "close", "chest", 165, world_az=True, el=0)],
      sfx=[["sp_ui_beep", "w1", 0.25]]),
    # 36 노아야, 너라면 할 수 있어 (산소 마스크를 벗은 별이)
    B(CPT, {"by": [2.8, 3.2, 200]}, look="sp_space",
      do=[dict(who="no", do="sit", on="pilot", at=0), pose("no", STEER, 0, keep=True), fc("by", "happy"),
          pose("by", {"larm.swing": 60, "larm.raise": -20}, "w1")],
      shots=[sh(0, "by", "close", "chest", 200, world_az=True, el=2), sh("w3", ["by", "no"], "medium", "chest", 170, world_az=True, el=6)]),
    # 37 엔진 점화. 정거장 전체가 지구를 향해 움직임 (셔틀 뒤에서, 엔진 너머 지구 쪽)
    B(SPC, {}, look="sp_space",
      props=[mk("eng", 0, 52, 0, 16, 12)],
      shots=[sh(0, "prop:eng", 1.0, "chest", 20, world_az=True, el=10, fov=58, move="push", amount=0.3)],
      sfx=[["sp_engine_ignite", "w1", 0.7], ["sp_rumble", "w1+0.5", 0.4]]),
    # 38 경고. 정면에 운석 떼가 접근합니다
    B(CPT, {}, look="sp_cp_rocks",
      do=[dict(who="no", do="sit", on="pilot", at=0), pose("no", STEER, 0, keep=True), fc("no", "shock")],
      props=[moa(-3, -3.2, 4.2, scale=0.7)] + rain(0.6, n=5, seed=5, y=-60, spread=20, dur=2.0, kind="meteor_s"),
      shots=[sh(0, "no", "medium", "chest", 0, world_az=True, el=6, fov=62), sh("w2", "no", "close", "chest", 165, world_az=True, el=0)],
      sfx=[["sp_alarm", 0.0, 0.45]]),
    # 39 수백 개의 운석이 비처럼 쏟아졌다
    B(SPC, {}, look="sp_space_rocks",
      props=rain(0.0, n=14, seed=9, x=0, y=-50, spread=26, dur=2.4, kind="meteor_m") + [mk("rain", 0, -30, 0, 60, 26)],
      shots=[sh(0, "prop:rain", 1.0, "chest", 170, world_az=True, el=8, fov=64, move="push", amount=0.2)],
      sfx=[["sp_meteor_whoosh", 0.1, 0.5], ["sp_meteor_whoosh", 0.8, 0.45], ["sp_meteor_impact", 1.4, 0.3]]),
    # 40 연습 때처럼 운석 사이를 빠져나감 (조종간 좌우)
    B(CPT, {}, look="sp_cp_rocks",
      do=[dict(who="no", do="sit", on="pilot", at=0), pose("no", STEER, 0, keep=True), fc("no", "kg_determined"),
          pose("no", STEER_L, "w1"), pose("no", STEER_R, "w3"), pose("no", STEER_L, "w5")],
      props=rain(0.2, n=6, seed=11, y=-60, spread=14, dur=2.4, kind="meteor_m"),
      shots=[sh(0, "no", "medium", "chest", 0, world_az=True, el=8, fov=62), sh("w3", "no", "close", "chest", 160, world_az=True, el=0)],
      sfx=[["sp_meteor_whoosh", "w1", 0.45], ["sp_meteor_whoosh", "w3", 0.45], ["sp_meteor_whoosh", "w5", 0.4]]),
    # 41 마지막 큰 놈이다! 지금 꺾어라, 노아!
    B(CPT, {"pn": [2.8, 3.4, 200]}, look="sp_cp_rocks",
      do=[dict(who="no", do="sit", on="pilot", at=0), pose("no", STEER, 0, keep=True), fc("pn", "wz_elder_shock"),
          pose("pn", POINT, 0, keep=True), pose("no", STEER_R, "w4", keep=True), fc("no", "kg_battlecry", "w4")],
      props=[meteor("big", 0.0, "w5+0.8", (0, -160, -6), (30, -45, -6), kind="meteor_big", spin=120)],
      shots=[sh(0, "pn", "medium", "chest", 200, world_az=True, el=4), sh("w4", "no", "medium", "chest", 0, world_az=True, el=4, move="push", amount=0.35)],
      sfx=[["sp_rumble", 0.0, 0.5]]),
    # 42 종이 한 장 차이로 스쳐 지나감
    B(SPC, {}, look="sp_space",
      props=[meteor("big2", 0.0, 3.0, (140, -20, -6), (-120, -10, 40), kind="meteor_big", spin=90, scale=1.6),
             mk("pass", 0, 0, 0, 170, 60)],
      shots=[sh(0, "prop:pass", 1.0, "chest", 100, world_az=True, el=6, fov=60, move="push", amount=0.15)],
      sfx=[["sp_meteor_whoosh", 0.3, 0.8], ["sp_rumble", 0.6, 0.5]]),
    # 43 창밖으로 파란 지구가 떠올랐다
    B(CPT, {"by": [2.8, 3.2, 200], "pn": [-2.8, 3.4, 160]}, look="sp_earth",
      do=[dict(who="no", do="sit", on="pilot", at=0), pose("no", STEER, 0, keep=True), fc("no", "wz_kid_awe", "w2"),
          fc("by", "joy", "w2"), fc("pn", "wz_elder_awe", "w2")],
      shots=[sh(0, ["no", "by", "pn"], "wide", "chest", 0, world_az=True, el=8, fov=62, move="push", amount=0.2)],
      sfx=[["sparkle", "w2", 0.3]]),
    # 44 꼬마야, 미안하다. 그리고 고맙다 (마 회장이 고개 숙임)
    B(DOCK, {"ma": [-2.2, 3, 260], "no": [2.2, 3, 100]}, look="sp_day",
      do=[fc("ma", "kg_regret"), pose("ma", BOW, "w2"), fc("no", "happy", "w3")],
      shots=[sh(0, "ma", "medium", "chest", -30, el=4), sh("w3", ["ma", "no"], "medium", "chest", 180, world_az=True, el=6)]),
    # 45 한 명도 빠짐없이 지구에 내렸다 (지구 공원, 사람들 환호)
    B(EARTH, dict({"no": [0, 2, 0], "by": [-3, 3.2, 20], "pn": [3.2, 3.4, -20]}, **{"k0": [-6.2, 4.6, 10], "k1": [6.2, 4.6, -10], "a0": [-9.6, 1.6, 20], "a1": [9.6, 1.6, -20]}),
      do=[pose(w, CHEER, "w2") for w in ("by", "k0", "k1", "a0", "a1")] + [fc(w, "joy") for w in ("by", "k0", "k1", "a0", "a1")] +
         [fc("no", "happy"), fc("pn", "wz_elder_smile")],
      props=[P("shuttle", 0, -26, 0, name="shuttle", yaw=90)],
      shots=[sh(0, ["no", "by", "pn"], "wide", "chest", 0, el=10, fov=60, move="push", amount=0.15)],
      sfx=[["sp_crowd_cheer", 0.2, 0.35]]),
    # 46 많이 가진 사람이 아니라, 많이 나눈 사람 (노아가 아이에게 마지막 캔을 건네고, 하늘로 빠짐)
    B(EARTH, {"no": [-1.2, 2, 270], "k2": [1.4, 2, 90], "by": [-5.6, 3.6, 300]},
      do=[dict(who="no", do="give", to="k2", item="oxygen_can", at="w4"), fc("k2", "joy", "w6"), fc("no", "happy"), fc("by", "happy")],
      shots=[sh(0, ["no", "k2"], "medium", "chest", 180, world_az=True, el=6), sh("w8", ["no", "k2", "by"], "wide", "high", 0, el=30, fov=62, move="push", amount=-0.3)],
      sfx=[["sparkle", "w6", 0.25]]),
]
assert len(BEATS) == 47, len(BEATS)


# ------------------------------------------------------------------ 음악·목소리
MUSIC_DIR = "/mnt/project-files/14편_지구행_마지막_우주선/music/"
# 10편부터: 장면마다 곡을 바꿈 (모두 CC0). (시작 줄, 파일, 곡 안 시작 초, 음량 dB)
MUSIC = [(0, "1_사고_space_alarm_tension.wav", 0.0, 0.0),
         (4, "2_경쟁_pulsing_synth.wav", 0.0, -2.0),
         (14, "3_산소_sad_piano.wav", 0.0, 0.0),
         (21, "4_반전_mysterious_reveal.wav", 0.0, 0.0),
         (37, "5_운석_epic_action.wav", 0.0, 0.0),
         (43, "6_지구_hopeful_strings.wav", 0.0, 0.0)]


def fx_voice(x, spk):
    """모아(AI): 아주 짧은 겹침 두 번 (금속 울림)."""
    def rate(y, r):
        n = int(len(y) / r)
        return np.interp(np.linspace(0, len(y) - 1, n), np.arange(len(y)), y).astype(np.float32)
    if spk != "moa":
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



# ------------------------------------------------------------------ 표정: 일반 이름 -> 14편 현실감 표정 (sp_<인물>_<표정>)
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
WHO = {"no": "noah", "by": "byeol", "ma": "ma", "pn": "pan"}


def _have(n):
    return os.path.exists(os.path.join(FACE_DIR, n + ".png")) or any(f.startswith(n + ".") for f in os.listdir(FACE_DIR))


def sp_face(who, f):
    if not f or f.startswith("sp_"):
        return f
    base = WHO.get(who, "kid" if who.startswith("k") else "adult")
    e = GEN.get(f, f)
    for c in [e] + FALLBACK.get(e, []) + ["neutral"]:
        if _have("sp_%s_%s" % (base, c)):
            return "sp_%s_%s" % (base, c)
    return f


def map_faces(beats):
    for b in beats:
        for d in b["do"]:
            if "face" in d:
                d["face"] = sp_face(d["who"], d["face"])


def main():
    eng, vdir = sys.argv[1], sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else "last_seat"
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
        if L["spk"] == "moa":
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
