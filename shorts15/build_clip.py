# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (15편): "NPC가 몰래 플레이어를 키우는 게임".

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

CAST_MAP = {"hr": "gm_haru", "hh": "gm_haru_hero", "rk": "gm_roko", "br": "gm_bera", "ka": "gm_kai", "qs": "gm_quest",
            "nb": "gm_newbie"}
for _i in range(6):
    CAST_MAP["p%d" % _i] = "gm_pl%d" % _i
for _i in range(4):
    CAST_MAP["n%d" % _i] = "gm_npc%d" % _i
PLAZA, FIELD, DUNG, ARENA = "gm_plaza", "gm_field", "gm_dungeon", "gm_arena"
SPAWN = (0.0, 6.0)
STALL = (-7.0, -4.0)            # 로코 노점 카운터
ROKO = (-7.0, -5.8, 0)          # 로코 서는 자리 (카메라 쪽을 봄)
GUEST = (-7.0, -1.5, 180)       # 손님 자리
ANVIL = (7.0, -3.0)
BERA = (8.6, -4.2, 300)
BOARD = (0.0, -13.6, 9.0)       # 광장 순위표
ABOARD = (0.0, -17.6, 10.0)     # 경기장 순위 화면
CHEST = (0.0, -9.0, 0.5)
HIDDEN = (10.0, -4.0)           # 들판 숨겨진 길


def marker(who_xy, name="mk_npc", z=6.6, show=None):
    d = P("npc_marker", who_xy[0], who_xy[1], z, name=name)
    if show is not None:
        d["show"] = show
    return d


def beam(x, y, show=None, hide=None, name="beam"):
    d = P("spawn_beam", x, y, 0.0, name=name)
    if show is not None:
        d["show"] = show
    if hide is not None:
        d["hide"] = hide
    return d


def slime(name, x, y, t0=0.0, hops=(), yaw=0.0, show=None, hide=None, scale=1.0):
    """통통 튀는 슬라임. hops: [(t, x, y), ...] 다음 자리로 뛰어감 (z 0 -> 1.6 -> 0)."""
    d = P("slime", x, y, 0.0, name=name, yaw=yaw, scale=scale)
    if hops:
        path = [[t0, x, y, yaw, 0.0, 0, scale]]
        px, py = x, y
        for (t, nx, ny) in hops:
            tm = "%s-0.18" % t if isinstance(t, str) else t - 0.18
            path.append([tm, (px + nx) / 2, (py + ny) / 2, yaw, 1.6, 0, scale])
            path.append([t, nx, ny, yaw, 0.0, 0, scale])
            px, py = nx, ny
        d["path"] = path
    if show is not None:
        d["show"] = show
    if hide is not None:
        d["hide"] = hide
    return d


def shards(x, y, z=2.5, show=None, name="shards"):
    d = P("glitch_shards", x, y, z, name=name)
    if show is not None:
        d["show"] = show
    return d


def crowd_arena(ids, r=10.5, f=None):
    import math
    pl = {}
    for k, a in enumerate(ids):
        ang = math.radians(200 + 140 * k / max(1, len(ids) - 1))
        pl[a] = [round(r * math.cos(ang), 2), round(r * math.sin(ang) + 2, 2), 0]
    do = [fc(a, f) for a in ids] if f else []
    return pl, do


BEATS = [
    # 0 이 게임의 NPC들은, 사실 살아 있었다 (플레이어가 빛기둥 속으로 로그아웃 -> 상인 NPC 로코가 고개를 돌려 씩 웃음)
    B(PLAZA, {"rk": list(ROKO), "p0": [-5.5, 0.5, 120]}, look="gm_sunset",
      do=[fc("rk", "neutral"), dict(who="p0", do="hide", at=0.55), fc("rk", "smug", "w3"),
          dict(who="rk", do="look", turn=0, nod=-6, at="w2")],
      props=[beam(-5.5, 0.5, 0.0, 0.9), marker(ROKO), mk("stall", STALL[0], STALL[1] - 1.0, 2.4, 6, 5)],
      shots=[sh(0, "prop:stall", 1.0, "chest", 25, world_az=True, el=6, fov=56), sh("w2", "rk", "close", "chest", 0, el=0, fov=44, move="push", amount=0.25)],
      sfx=[["gm_logout_blip", 0.35, 0.6], ["sparkle", 0.4, 0.3]]),
    # 1 로그아웃하면 그들은 몰래 수다를 떨었다 (밤, 분수 앞 NPC 셋)
    B(PLAZA, {"rk": [-1.6, -4.6, 60], "br": [1.6, -4.6, 300], "n0": [0, -3.2, 180]}, look="gm_night",
      do=[pose("rk", CHAT, "w1"), pose("br", LAUGH, "w3"), fc("br", "laugh", "w3"), fc("rk", "laugh", "w4"), pose("n0", LAUGH, "w4")],
      props=[mk("chat", 0, -4.2, 3.2, 6, 4)],
      shots=[sh(0, ["rk", "br", "n0"], "medium", "chest", 100, world_az=True, el=6, fov=54, move="push", amount=0.15)]),
    # 2 오늘도 그 초보 왔어? 또 졌다며?
    B(PLAZA, {"rk": [-1.6, -4.6, 60], "br": [1.6, -4.6, 300], "n0": [0, -3.2, 180]}, look="gm_night",
      do=[fc("rk", "smug"), pose("rk", CHAT, 0), fc("br", "laugh", "w2"), pose("br", LAUGH, "w2")],
      shots=[sh(0, "rk", "close", "chest", 30, el=2), sh("w2", "br", "medium", "chest", -30, el=4)]),
    # 3 그 초보가 바로 나였다. 닉네임 하루. 레벨 1. (시작 지점 빛기둥에서 등장)
    B(PLAZA, {"hr": [SPAWN[0], SPAWN[1], 0]}, look="gm_day",
      do=[dict(who="hr", do="hide", at=0), dict(who="hr", do="show", at=0.35), fc("hr", "neutral", 0.35),
          fc("hr", "smile", "w4"), pose("hr", WAVE_SMALL, "w4")],
      props=[beam(SPAWN[0], SPAWN[1], 0.0, 1.2), P("name_tag_haru", SPAWN[0], SPAWN[1], 5.6, name="tag", show=0.4)],
      shots=[sh(0, "hr", "medium", "chest", 10, el=6, fov=56), sh("w4", "hr", "close", "chest", -10, el=2, move="push", amount=0.15)],
      sfx=[["gm_respawn", 0.1, 0.55]]),
    # 4 슬라임한테도 졌다. 하루에 열 번씩 (슬라임이 튀어 와 부딪치자 뒤로 넘어짐)
    B(FIELD, {"hr": [-1.5, 3, 90]}, look="gm_day",
      do=[pose("hr", READY, 0, keep=True), fc("hr", "determined"), hold("hr", "sword_wood", 0),
          dict(who="hr", do="backwards", at="w1+0.1", dur=0.45, dist=2.5), dict(who="hr", do="fall_back", at="w1+0.4"),
          fc("hr", "pain", "w1+0.2")],
      props=[slime("sl0", 4.5, 3, 0.0, hops=[(0.6, 2.6, 3), ("w1+0.1", 1.0, 3), ("w1+0.6", 3.2, 3), ("w3", 4.6, 3)], yaw=270)],
      shots=[sh(0, ["hr"], "medium", "chest", 20, el=4), sh("w2", ["hr"], "wide", "chest", 30, el=10, fov=56)],
      sfx=[["gm_slime_squish", 0.6, 0.45], ["gm_slime_squish", "w1+0.1", 0.6], ["bodyfall_1", "w1+0.6", 0.45]]),
    # 5 야, 초보. 이 서버에서 나가. 눈에 거슬려. (카이, 뒤에서 비웃는 플레이어들)
    B(PLAZA, {"ka": [0, 1, 0], "p1": [-3, -1.5, 20], "p2": [3, -1.5, 340], "hr": [0, 5.5, 180]}, look="gm_day",
      do=[fc("ka", "smug"), hold("ka", "sword_fire", 0), pose("ka", POINT, "w1"), fc("p1", "laugh"), fc("p2", "laugh", "w2"),
          pose("p1", LAUGH, "w2"), fc("hr", "worried")],
      props=[P("leaderboard_kai", *BOARD, name="board")],
      shots=[sh(0, "ka", "medium", "low", 10, el=-10, fov=54, move="push", amount=0.15), sh("w4", "ka", "close", "chest", -40, el=-4)]),
    # 6 서버 1위 카이. 날 볼 때마다 시작 지점으로 날려 보냈다 (휘두르기 -> 하루가 날아가 시작 지점에 떨어짐)
    B(PLAZA, {"ka": [0, -2, 0], "hr": [0, 1.5, 180]}, look="gm_day",
      do=[hold("ka", "sword_fire", 0), fc("ka", "smug"), pose("ka", SLASH, "w4"), fc("hr", "shock", "w4"),
          dict(who="hr", do="backwards", at="w4+0.15", dur=0.7, dist=4.5), dict(who="hr", do="fall_back", at="w4+0.75")],
      props=[P("leaderboard_kai", *BOARD, name="board"), beam(SPAWN[0], SPAWN[1], "w4+0.75", "w4+1.6", name="beam2")],
      shots=[sh(0, "prop:board", 0.9, "chest", 0, world_az=True, el=2, fov=56), sh("w3", ["ka", "hr"], "medium", "chest", 70, el=6, fov=60)],
      sfx=[["gm_fire_slash", "w4", 0.55], ["gm_fly_away", "w4+0.15", 0.55], ["bodyfall_1", "w4+0.95", 0.45]],
      fx=[["impact", "w4+0.1", dict(pos=[0, 0.5, 2.5], n=8, radius=1.6)]]),
    # 7 그런데 그날부터, 이상한 일이 생겼다 (풀 죽은 하루를 노점 뒤 로코가 가만히 지켜봄)
    B(PLAZA, {"hr": [-2.5, 3.5, 200], "rk": list(ROKO)}, look="gm_sunset",
      do=[pose("hr", SAD, 0, keep=True), fc("hr", "calm_sad"), fc("rk", "neutral"), dict(who="rk", do="look", turn=-25, at=0),
          fc("rk", "smile", "w2")],
      props=[marker(ROKO)],
      shots=[sh(0, "hr", "medium", "chest", -20, el=6), sh("w2", "rk", "close", "chest", 10, el=0, move="push", amount=0.2)]),
    # 8 어이 손님. 이 칼, 오늘만 1코인이야.
    B(PLAZA, {"rk": list(ROKO), "hr": list(GUEST)}, look="gm_day",
      do=[fc("rk", "smile"), hold("rk", "sword_legend", 0), pose("rk", HOLD_UP, "w2", keep=True), fc("hr", "shock", "w4")],
      props=[marker(ROKO), P("price_tag", STALL[0] + 1.0, STALL[1] + 0.4, 2.42, name="price"),
             mk("pricev", STALL[0] + 0.3, STALL[1] - 0.6, 0.6, 4.5, 3.2)],
      shots=[sh(0, "rk", "medium", "chest", 15, el=4), sh("w3", "rk", "medium", "high", -25, el=16, fov=52)],
      sfx=[["gm_ui_click", "w3", 0.3]]),
    # 9 상점의 전설 칼이, 1코인이었다 (하루 손 안에서 빛나는 칼)
    B(PLAZA, {"hr": [-4, 1.0, 20]}, look="gm_day",
      do=[hold("hr", "sword_legend", 0), pose("hr", HOLD_UP, 0, keep=True), fc("hr", "awe")],
      shots=[sh(0, "hr", "medium", "chest", 20, el=-6, fov=50, move="push", amount=0.25)],
      sfx=[["gm_coin", 0.15, 0.55], ["sparkle", "w2", 0.35]], fx=[spark("w2", -3.4, 1.0, 4.5, n=8, area=1.2)]),
    # 10 퀘스트 NPC는 정답을 흘렸고, 대장장이 할머니는 칼을 공짜로 강화
    B(PLAZA, {"qs": [-10.2, 3.2, 70], "hr": [-8.0, 3.6, 250], "br": list(BERA)}, look="gm_day",
      do=[fc("qs", "smile"), pose("qs", NUDGE, "w1"), fc("hr", "awe", "w2"),
          fc("br", "determined", "w4"), pose("br", HAMMER_UP, "w5"), pose("br", HAMMER_DN, "w6"), pose("br", HAMMER_UP, "w7"),
          hold("br", "hammer", 0)],
      props=[marker((-10.2, 3.2), "mk_q"), P("quest_scroll", -10.0, 3.5, 0, name="scroll")],
      shots=[sh(0, ["qs", "hr"], "medium", "chest", 0, world_az=True, el=4), sh("w4", "br", "medium", "chest", -20, el=6)],
      sfx=[["gm_ui_click", "w1", 0.3], ["gm_sword_clash", "w6", 0.35], ["gm_sword_clash", "w7+0.3", 0.3]],
      fx=[spark("w6", ANVIL[0], ANVIL[1], 2.4, n=8, area=0.8)]),
    # 11 어머, 손이 미끄러졌네. +10 강화야.
    B(PLAZA, {"br": list(BERA), "hh": [5.4, -1.4, 200]}, look="gm_day",
      do=[hold("br", "hammer", 0), pose("br", HAMMER_DN, 0), fc("br", "smile", "w1"), pose("br", SHRUG, "w2"),
          fc("hh", "shock", "w3"), fc("hh", "cheer", "w3+0.6")],
      props=[P("sword_legend_up", ANVIL[0], ANVIL[1], 2.05, name="upsword", yaw=90)],
      shots=[sh(0, "br", "close", "chest", -15, el=2), sh("w3", "prop:upsword", 0.6, "chest", 0, world_az=True, el=20, fov=46)],
      sfx=[["gm_upgrade_ding", "w3", 0.6]], fx=[spark("w3", ANVIL[0], ANVIL[1], 2.6, n=14, area=1.2)]),
    # 12 길을 잃으면, 늘 누군가 숨겨진 길 앞에 서 있었다
    B(FIELD, {"n1": [HIDDEN[0] - 1.4, HIDDEN[1] + 1.0, 250], "hh": [-4, 4, 90]}, look="gm_day",
      do=[fc("hh", "worried"), dict(who="hh", do="walk", to=[HIDDEN[0] - 3.6, HIDDEN[1] + 2.0], at="w1"),
          fc("n1", "neutral"), pose("n1", THUMB, "w3", keep=True), dict(who="n1", do="look", turn=50, at="w3")],
      props=[marker((HIDDEN[0] - 1.4, HIDDEN[1] + 1.0), "mk_n1")],
      shots=[sh(0, "hh", "medium", "chest", 30, el=6, follow=True), sh("w3", ["n1", "hh"], "medium", "chest", 0, world_az=True, el=6)],
      sfx=[["step_grass", "w1", 0.25]]),
    # 13 매일 밤, 숨겨진 던전에서 레벨을 올렸다 (슬라임 베기, 레벨 업)
    B(DUNG, {"hh": [0, 2, 0]}, look="gm_dungeon",
      do=[hold("hh", "sword_legend", 0), fc("hh", "determined"), pose("hh", SLASH, "w1"), pose("hh", SLASH2, "w3"),
          fc("hh", "proud", "w4")],
      props=[slime("d0", -2.5, -1.5, show=0, hide="w1+0.15"), slime("d1", 2.5, -1.2, show=0, hide="w3+0.15", scale=1.2)],
      shots=[sh(0, "hh", "medium", "chest", 20, el=6, fov=58), sh("w3", "hh", "medium", "low", -20, el=-8, move="push", amount=0.2)],
      sfx=[["gm_sword_clash", "w1", 0.35], ["gm_slime_squish", "w1+0.1", 0.45], ["gm_slime_squish", "w3+0.1", 0.45], ["gm_level_up", "w4", 0.5]],
      fx=[spark("w1+0.15", -2.5, -1.5, 1.0, n=10, area=1.0), spark("w3+0.15", 2.5, -1.2, 1.0, n=10, area=1.0)]),
    # 14 한 달 뒤. 레벨 1이던 내 이름이, 서버 순위표 2위에 올라갔다
    B(PLAZA, {"hh": [0, 4.5, 180], "p3": [-5, 3, 170], "p4": [5, 3, 190]}, look="gm_day",
      do=[pose(a, LOOK_UP, 0, keep=True) for a in ("hh", "p3", "p4")] + [fc("p3", "shock", "w7"), fc("p4", "awe", "w7"),
          fc("hh", "proud", "w7")],
      props=[P("leaderboard_kai", *BOARD, name="board")],
      shots=[sh(0, "prop:board", 0.9, "chest", 0, world_az=True, el=2, fov=56, move="push", amount=0.15),
             sh("w7", ["hh"], "medium", "chest", 180, el=10)],
      sfx=[["gm_level_up", "w7", 0.45]], fx=[spark("w7", 0, -13.4, 8.2, n=10, area=6.0)]),
    # 15 뭐야?! 초보가 어떻게 여기까지 왔어?
    B(ARENA, {"ka": [0, -2, 0]}, look="gm_day",
      do=[hold("ka", "sword_fire", 0), fc("ka", "shock"), fc("ka", "grit", "w2"), pose("ka", SHOUT, "w1")],
      shots=[sh(0, "ka", "close", "chest", 10, el=-4, fov=46, move="push", amount=0.3)]),
    # 16 서버 결승전. 상대는, 카이였다 (경기장 와이드, 둘이 마주 섬)
    B(ARENA, dict({"hh": [-3.5, 2, 90], "ka": [3.5, 2, 270]}, **crowd_arena(["p0", "p1", "p2", "p3", "p4", "p5"])[0]), look="gm_day",
      do=crowd_arena(["p0", "p1", "p2", "p3", "p4", "p5"], f="cheer")[1] + [hold("hh", "sword_legend", 0), hold("ka", "sword_fire", 0),
          pose("hh", READY, 0, keep=True), pose("ka", READY, 0, keep=True), fc("hh", "determined"), fc("ka", "cold")],
      props=[P("banner", -9, -12, 0, name="ban0"), P("banner", 9, -12, 0, name="ban1"), mk("ar", 0, 2, 2.5, 14, 6)],
      shots=[sh(0, "prop:ar", 1.0, "high", 0, world_az=True, el=20, fov=62, move="push", amount=0.2), sh("w2", ["hh", "ka"], "medium", "chest", 0, world_az=True, el=4)],
      sfx=[["gm_crowd_cheer", 0.0, 0.35]]),
    # 17 불꽃 검이 쏟아졌지만, 강화한 칼이 전부 막아 냄
    B(ARENA, {"hh": [-1.4, 2, 90], "ka": [1.4, 2, 270]}, look="gm_day",
      do=[hold("hh", "sword_legend", 0), hold("ka", "sword_fire", 0), fc("ka", "grit"), fc("hh", "determined"),
          pose("ka", SLASH, "w1"), pose("hh", GUARD, "w1+0.1"), pose("ka", SLASH2, "w3"), pose("hh", GUARD, "w3+0.1"),
          pose("ka", SLASH, "w6"), pose("hh", GUARD, "w6+0.1", keep=True)],
      shots=[sh(0, ["hh", "ka"], "medium", "chest", 0, world_az=True, el=4, fov=56), sh("w5", "hh", "close", "chest", 25, el=2)],
      sfx=[["gm_fire_slash", "w1", 0.45], ["gm_sword_clash", "w1+0.15", 0.55], ["gm_fire_slash", "w3", 0.45],
           ["gm_sword_clash", "w3+0.15", 0.55], ["gm_sword_clash", "w6+0.15", 0.6]],
      fx=[spark("w1+0.15", 0, 2, 3.0, n=8, area=0.8), spark("w3+0.15", 0, 2, 3.0, n=8, area=0.8), spark("w6+0.15", 0, 2, 3.0, n=12, area=1.0)]),
    # 18 마지막 한 방. 카이가 시작 지점으로 날아감
    B(ARENA, {"hh": [-1.4, 2, 90], "ka": [1.4, 2, 270]}, look="gm_day",
      do=[hold("hh", "sword_legend", 0), hold("ka", "sword_fire", 0), fc("hh", "scream", "w1"), pose("hh", THROW, "w2"),
          fc("ka", "shock", "w2"), dict(who="ka", do="backwards", at="w2+0.15", dur=0.7, dist=7.0), dict(who="ka", do="fall_back", at="w2+0.75")],
      shots=[sh(0, "hh", "medium", "chest", 40, el=4, move="push", amount=0.2), sh("w3", ["ka"], "wide", "chest", -60, el=6, fov=62)],
      sfx=[["gm_sword_clash", "w2", 0.7], ["gm_fly_away", "w2+0.15", 0.6], ["bodyfall_1", "w2+0.95", 0.45]],
      fx=[["impact", "w2+0.1", dict(pos=[1.2, 2, 2.5], n=12, radius=2.0)]]),
    # 19 새로운 서버 1위, 하루! (경기장 화면이 하루로 바뀜, 환호)
    B(ARENA, dict({"hh": [0, 1, 0]}, **crowd_arena(["p0", "p1", "p2", "p3", "p4", "p5"])[0]), look="gm_day",
      do=crowd_arena(["p0", "p1", "p2", "p3", "p4", "p5"], f="cheer")[1] + [hold("hh", "sword_legend", 0), fc("hh", "cheer", "w2"),
          pose("hh", RAISE_PIN, "w2", keep=True)] + [pose(a, CHEER, "w2") for a in ("p0", "p2", "p4")],
      props=[P("leaderboard_haru", *ABOARD, name="aboard")],
      shots=[sh(0, "prop:aboard", 0.9, "chest", 0, world_az=True, el=2, fov=56), sh("w2", "hh", "medium", "low", 0, el=-10, move="push", amount=0.2)],
      sfx=[["gm_notice_chime", 0.0, 0.4], ["gm_level_up", "w2", 0.5], ["gm_crowd_cheer", "w2", 0.4]],
      fx=[spark("w2", 0, 1, 6.0, n=16, area=3.0)]),
    # 20 광장의 NPC들이, 아무도 몰래 주먹을 꽉 쥠
    B(PLAZA, {"rk": list(ROKO), "br": list(BERA), "qs": [-12.5, -1.0, 60], "n0": [3.5, -2.0, 330]}, look="gm_sunset",
      do=[fc("rk", "proud", "w3"), pose("rk", FIST, "w3"), fc("br", "laugh", "w4"), pose("br", FIST, "w4"), fc("qs", "cheer", "w4"),
          pose("qs", FIST, "w5"), pose("n0", FIST, "w5"), fc("n0", "smile", "w5")],
      props=[marker(ROKO), marker(BERA[:2], "mk_b"), mk("npcs", -1, -3, 2.4, 22, 10)],
      shots=[sh(0, ["rk", "br", "n0"], "wide", "chest", 30, world_az=True, el=10, fov=60), sh("w3", "rk", "medium", "chest", 15, el=2)]),
    # 21 해냈구나, 꼬마.
    B(PLAZA, {"rk": list(ROKO)}, look="gm_sunset",
      do=[fc("rk", "teary"), fc("rk", "smile", "w1")],
      props=[marker(ROKO)],
      shots=[sh(0, "rk", "close", "chest", -10, el=0, fov=44, move="push", amount=0.15)]),
    # 22 그날 밤, 로그아웃한 척 숨어 있다가 들어 버렸다 (상자 더미 뒤에서 엿봄)
    B(PLAZA, {"hh": [5.2, 9.6, 200]}, look="gm_night",
      do=[pose("hh", HIDE, 0, keep=True), fc("hh", "worried"), dict(who="hh", do="look", turn=-20, at="w3")],
      props=[mk("peek", 5, 8.5, 1.4, 6, 4)],
      shots=[sh(0, "prop:peek", 1.0, "chest", 200, world_az=True, el=8, fov=56), sh("w3", "hh", "close", "chest", 160, world_az=True, el=2)],
      sfx=[["gm_logout_blip", 0.2, 0.4]]),
    # 23 우리가 키운 녀석 중에, 저 녀석이 제일 빨리 컸어
    B(PLAZA, {"rk": [-1.6, -4.6, 60], "br": [1.6, -4.6, 300], "qs": [0, -2.8, 180]}, look="gm_night",
      do=[fc("rk", "proud"), pose("rk", CHAT, "w1"), fc("br", "smile"), fc("qs", "smile", "w3")],
      shots=[sh(0, "rk", "medium", "chest", -30, el=4), sh("w4", ["rk", "br"], "medium", "chest", 40, world_az=True, el=8)]),
    # 24 원래 우린, 매번 지기만 하는 아이를 하나씩 키운다우
    B(PLAZA, {"rk": [-1.6, -4.6, 60], "br": [1.6, -4.6, 300], "qs": [0, -2.8, 180]}, look="gm_night",
      do=[fc("br", "smile"), pose("br", CHAT, "w1"), dict(who="rk", do="nod", at="w3"), dict(who="qs", do="nod", at="w4")],
      shots=[sh(0, "br", "close", "chest", -20, el=2), sh("w3", ["br", "qs", "rk"], "medium", "chest", 40, world_az=True, el=10)]),
    # 25 NPC들은 몰래, 사람을 키우고 있었던 거다 (상자 뒤 하루, 눈물)
    B(PLAZA, {"hh": [5.2, 9.6, 200]}, look="gm_night",
      do=[pose("hh", HIDE, 0, keep=True), fc("hh", "awe"), fc("hh", "teary", "w2")],
      shots=[sh(0, "hh", "close", "chest", 160, world_az=True, el=2, fov=46, move="push", amount=0.25)]),
    # 26 공지. 내일 업데이트에서, 오래된 NPC를 삭제합니다 (하늘에 시스템 공지 창, 붉은 조명)
    B(PLAZA, {"rk": [-1.6, 0.4, 160], "br": [1.6, 0.4, 200], "qs": [0, 2.2, 180], "n0": [-4, 3, 170]}, look="gm_glitch",
      do=[pose(a, LOOK_UP, 0, keep=True) for a in ("rk", "br", "qs", "n0")] + [fc("rk", "shock", "w3"), fc("br", "fear", "w3"),
          fc("qs", "shock", "w3"), fc("n0", "fear", "w3")],
      props=[P("notice_delete", 0, -12.5, 9.0, name="notice")],
      shots=[sh(0, "prop:notice", 1.0, "chest", 0, world_az=True, el=-6, fov=56), sh("w3", ["rk", "br", "qs"], "medium", "chest", 0, el=-4)],
      sfx=[["gm_notice_chime", 0.0, 0.6], ["gm_glitch", "w3", 0.3]]),
    # 27 삭제 목록 맨 위에, 로코 아저씨의 이름 (목록 확대 -> 로코)
    B(PLAZA, {"rk": [-1.6, 0.4, 160]}, look="gm_glitch",
      do=[pose("rk", LOOK_UP, 0, keep=True), fc("rk", "shock")],
      props=[P("notice_delete", 0, -12.5, 9.0, name="notice"), mk("ntop", 0, -12.4, 9.6, 8, 3)],
      shots=[sh(0, "prop:notice", 1.0, "chest", 0, world_az=True, el=-6, fov=56, move="push", amount=0.3), sh("w4", "rk", "close", "chest", 10, el=-6)],
      sfx=[["gm_glitch", "w4", 0.35]]),
    # 28 아저씨의 몸이, 지지직 깨지기 시작했다 (디지털 조각이 떠오름)
    B(PLAZA, {"rk": [-1.6, 0.4, 0]}, look="gm_glitch",
      do=[pose("rk", HANDS_LOOK, "w1", keep=True), fc("rk", "fear", "w1")],
      props=[shards(-1.6, 0.4, 2.5, show="w1")],
      shots=[sh(0, "rk", "medium", "chest", 10, el=4, move="push", amount=0.2)],
      sfx=[["gm_glitch", "w1", 0.55], ["gm_glitch", "w2+0.2", 0.4]]),
    # 29 괜찮아. 우리 같은 NPC는, 원래 언젠가 지워져
    B(PLAZA, {"rk": [-1.6, 0.4, 30], "hh": [1.2, 2.4, 220]}, look="gm_glitch",
      do=[fc("rk", "calm_sad"), fc("rk", "smile", "w2"), fc("hh", "teary")],
      props=[shards(-1.6, 0.4, 2.5)],
      shots=[sh(0, "rk", "close", "chest", -15, el=0, fov=46), sh("w3", ["rk", "hh"], "medium", "chest", 0, world_az=True, el=4)],
      sfx=[["gm_glitch", 0.4, 0.2]]),
    # 30 안 돼요! 아저씨가 없었으면, 저는 아직 레벨 1이에요!
    B(PLAZA, {"rk": [-1.6, 0.4, 30], "hh": [1.2, 2.4, 220]}, look="gm_glitch",
      do=[fc("hh", "cry"), pose("hh", SHOUT, 0, keep=True)],
      props=[shards(-1.6, 0.4, 2.5)],
      shots=[sh(0, "hh", "close", "chest", 20, el=0, fov=46, move="push", amount=0.2)]),
    # 31 방법은 하나뿐. 서버 1위 보상, 소원 상자
    B(ARENA, {}, look="gm_night",
      props=[P("wish_chest", *CHEST, name="chest"), mk("chestv", CHEST[0], CHEST[1] + 1.5, -0.6, 7, 5)],
      shots=[sh(0, "prop:chestv", 1.0, "chest", 0, world_az=True, el=12, fov=52, move="push", amount=0.2)],
      sfx=[["sparkle", "w4", 0.35]], fx=[spark("w4", CHEST[0], CHEST[1], 2.0, n=10, area=1.6)]),
    # 32 업데이트 직전까지 1위를 지켜야만 열림 (상자 앞을 지키는 하루)
    B(ARENA, {"hh": [0, -5, 0]}, look="gm_night",
      do=[hold("hh", "sword_legend", 0), pose("hh", READY, 0, keep=True), fc("hh", "determined")],
      props=[P("wish_chest", *CHEST, name="chest")],
      shots=[sh(0, "hh", "medium", "low", 0, el=-8, fov=56, move="push", amount=0.15)]),
    # 33 서버의 고수들이 밤새 몰려옴
    B(ARENA, {"hh": [0, -5, 0], "p0": [-12, 6, 120], "p1": [12, 6, 240], "p2": [-9, 12, 150], "p3": [9, 12, 210]}, look="gm_night",
      do=[hold("hh", "sword_legend", 0), pose("hh", GUARD, "w3", keep=True), fc("hh", "grit")] +
         [dict(who=a, do="run", to=to, at=0) for a, to in (("p0", [-5.0, -2.0]), ("p1", [5.0, -2.0]), ("p2", [-2.6, 3.0]), ("p3", [2.6, 3.0]))] +
         [fc(a, "grit") for a in ("p0", "p1", "p2", "p3")],
      props=[P("wish_chest", *CHEST, name="chest")],
      shots=[sh(0, ["p0", "p1", "hh"], "wide", "high", 0, world_az=True, el=22, fov=64), sh("w3", "hh", "wide", "high", 20, el=16, fov=58)],
      sfx=[["step_concrete", 0.1, 0.3], ["gm_sword_clash", "w3+0.2", 0.45]]),
    # 34 새벽, 마지막 도전자 카이 (빛기둥에서 등장, 지친 하루)
    B(ARENA, {"hh": [0, -5, 0], "ka": [0, 4, 180]}, look="gm_sunset",
      do=[hold("hh", "sword_legend", 0), pose("hh", KNEEL_UP, 0, keep=True), fc("hh", "pain"), fc("hh", "grit", "w4"),
          dict(who="ka", do="hide", at=0), dict(who="ka", do="show", at="w3"), hold("ka", "sword_fire", 0), fc("ka", "cold", "w3")],
      props=[beam(0, 4, "w3-0.3", "w3+0.9")],
      shots=[sh(0, "hh", "medium", "chest", 20, el=4), sh("w3", "ka", "medium", "chest", 35, el=4)],
      sfx=[["gm_respawn", "w3-0.3", 0.5]]),
    # 35 걱정 마. 이번엔 싸우러 온 거 아니야.
    B(ARENA, {"hh": [0, -5, 0], "ka": [0, -1.5, 180]}, look="gm_sunset",
      do=[hold("ka", "sword_fire", 0), fc("ka", "neutral"), pose("ka", SHRUG, "w1"), fc("ka", "smile", "w3"), fc("hh", "shock")],
      shots=[sh(0, "ka", "close", "chest", 35, el=2, fov=46), sh("w3", ["ka", "hh"], "medium", "chest", 90, el=4)]),
    # 36 카이가 옆에 서서, 남은 도전자들을 함께 막아 냄
    B(ARENA, {"hh": [-1.3, -4, 0], "ka": [1.3, -4, 0], "p4": [-2.5, 0.5, 180], "p5": [2.5, 0.5, 180]}, look="gm_sunset",
      do=[hold("hh", "sword_legend", 0), hold("ka", "sword_fire", 0), fc("hh", "determined"), fc("ka", "grit"),
          pose("hh", SLASH, "w4"), pose("ka", SLASH, "w4+0.1"),
          dict(who="p4", do="backwards", at="w4+0.2", dur=0.5, dist=3.5), dict(who="p4", do="fall_back", at="w4+0.6"),
          dict(who="p5", do="backwards", at="w4+0.3", dur=0.5, dist=3.5), dict(who="p5", do="fall_back", at="w4+0.7"), fc("p4", "shock", "w4")],
      shots=[sh(0, ["hh", "ka"], "medium", "chest", 0, el=6, fov=56), sh("w4", ["p4", "p5"], "wide", "chest", 180, world_az=True, el=8)],
      sfx=[["gm_sword_clash", "w4+0.1", 0.55], ["gm_fire_slash", "w4+0.15", 0.45], ["bodyfall_1", "w4+0.8", 0.4]],
      fx=[spark("w4+0.15", 0, -1.5, 3.0, n=12, area=2.0)]),
    # 37 사실 나도, 초보 때 그 아저씨 1코인 칼로 컸거든
    B(ARENA, {"hh": [-1.3, -4, 60], "ka": [1.3, -4, 300]}, look="gm_sunset",
      do=[fc("ka", "smile"), fc("ka", "laugh", "w4"), fc("hh", "awe", "w5"), fc("hh", "smile", "w6")],
      shots=[sh(0, "ka", "close", "chest", 300, world_az=True, el=2, fov=46), sh("w4", ["hh", "ka"], "medium", "chest", 0, world_az=True, el=4)]),
    # 38 업데이트 1분 전. 소원 상자가 열립니다 (상자 열림)
    B(ARENA, {"hh": [3.6, -4.0, 205]}, look="gm_sunset",
      do=[fc("hh", "awe", "w6")],
      props=[P("wish_chest", *CHEST, name="chest", hide="w6"), P("wish_chest_open", *CHEST, name="chesto", show="w6"),
             mk("cv", CHEST[0], CHEST[1] + 1.5, -0.6, 7, 5)],
      shots=[sh(0, "prop:cv", 1.0, "chest", 30, world_az=True, el=12, fov=52, move="push", amount=0.2)],
      sfx=[["gm_notice_chime", 0.0, 0.45], ["gm_chest_open", "w6", 0.7]], fx=[spark("w6", CHEST[0], CHEST[1], 2.2, n=18, area=1.8)]),
    # 39 전설 무기. 코인 1억 개. 맨 아래 작은 글씨 한 줄 (선택 창)
    B(ARENA, {"hh": [3.6, -4.0, 205]}, look="gm_sunset",
      props=[P("wish_chest_open", *CHEST, name="chesto"), P("choice_panel", 0, -7.2, 4.4, name="panel"), mk("pv", 0, -7.0, 4.4, 6, 5),
             mk("pvb", 0, -7.0, 3.2, 7.6, 1.5)],
      shots=[sh(0, "prop:pv", 0.6, "chest", 0, world_az=True, el=0, fov=56), sh("w5", "prop:panel", 0.6, "chest", 0, world_az=True, el=0, fov=56, move="push", amount=0.08)],
      sfx=[["gm_ui_click", "w2", 0.3], ["gm_ui_click", "w5", 0.3]]),
    # 40 이 NPC를, 지워지지 않게 해 주세요 (하루가 마지막 줄을 누름)
    B(ARENA, {"hh": [3.6, -4.0, 205]}, look="gm_sunset",
      do=[fc("hh", "teary"), pose("hh", TOUCH, "w2", keep=True)],
      props=[P("wish_chest_open", *CHEST, name="chesto"), P("choice_panel", 0, -7.2, 4.4, name="panel")],
      shots=[sh(0, "hh", "close", "chest", 200, world_az=True, el=2, fov=46), sh("w2", "hh", "medium", "chest", 150, world_az=True, el=6)],
      sfx=[["gm_ui_click", "w2+0.3", 0.4], ["sparkle", "w2+0.4", 0.4]], fx=[spark("w2+0.4", 0, -7.0, 3.4, n=16, area=2.0)]),
    # 41 업데이트가 끝나고, 떨리는 손으로 다시 접속 (빛기둥, 노점 쪽으로 감)
    B(PLAZA, {"hh": [SPAWN[0], SPAWN[1], 200]}, look="gm_day",
      do=[dict(who="hh", do="hide", at=0), dict(who="hh", do="show", at="w4"), fc("hh", "worried", "w4"),
          dict(who="hh", do="walk", to=[GUEST[0] + 2.5, GUEST[1] + 2.0], at="w5+0.4")],
      props=[beam(SPAWN[0], SPAWN[1], "w4-0.3", "w4+0.9"), mk("spawnv", SPAWN[0], SPAWN[1], 2.4, 6, 5)],
      shots=[sh(0, "prop:spawnv", 1.0, "chest", 20, world_az=True, el=6, fov=58), sh("w5", "hh", "medium", "chest", 200, world_az=True, el=6, follow=True)],
      sfx=[["gm_respawn", "w4-0.3", 0.5]]),
    # 42 어이 손님. 이 칼, 오늘만 1코인이야 (그대로 있는 로코)
    B(PLAZA, {"rk": list(ROKO), "hh": list(GUEST)}, look="gm_day",
      do=[fc("rk", "smile"), hold("rk", "sword_legend", 0), pose("rk", HOLD_UP, "w2", keep=True), fc("hh", "shock"), fc("hh", "teary", "w4")],
      props=[marker(ROKO), P("price_tag", STALL[0] + 1.0, STALL[1] + 0.4, 2.42, name="price")],
      shots=[sh(0, "rk", "medium", "chest", 15, el=4, move="push", amount=0.15), sh("w4", ["rk", "hh"], "medium", "chest", 90, world_az=True, el=4)]),
    # 43 로코 아저씨는, 그대로 거기 있었다 (웃음, 뒤에서 손 흔드는 베라·퀘스트 언니)
    B(PLAZA, {"rk": list(ROKO), "hh": list(GUEST), "br": [-3.2, -4.6, 300], "qs": [-3.6, -0.6, 300]}, look="gm_day",
      do=[fc("rk", "laugh"), fc("hh", "cheer", "w1"), fc("br", "smile"), pose("br", WAVE_SMALL, "w2"), fc("qs", "smile"),
          pose("qs", WAVE_SMALL, "w2")],
      props=[marker(ROKO)],
      shots=[sh(0, ["rk", "hh", "br"], "medium", "chest", 30, el=6, fov=58, move="push", amount=0.12)],
      sfx=[["sparkle", "w1", 0.25]]),
    # 44 오늘, 서버에 새 초보. 슬라임한테 지고 있었다
    B(FIELD, {"nb": [-1.5, 3, 90]}, look="gm_day",
      do=[hold("nb", "sword_wood", 0), pose("nb", READY, 0, keep=True), fc("nb", "determined"), fc("nb", "pain", "w4+0.2"),
          dict(who="nb", do="backwards", at="w4+0.1", dur=0.45, dist=2.5), dict(who="nb", do="fall_back", at="w4+0.4")],
      props=[slime("sl1", 4.5, 3, 0.0, hops=[(0.8, 2.6, 3), ("w4+0.1", 1.0, 3), ("w4+0.6", 3.2, 3), ("w6", 4.6, 3)], yaw=270),
             P("name_tag_newbie", -1.5, 3, 5.2, name="tag2")],
      shots=[sh(0, "nb", "medium", "chest", 20, el=4), sh("w4", "nb", "medium", "ground", -30, el=-2)],
      sfx=[["gm_respawn", 0.0, 0.3], ["gm_slime_squish", 0.8, 0.45], ["gm_slime_squish", "w4+0.1", 0.6], ["bodyfall_1", "w4+0.6", 0.45]]),
    # 45 숨겨진 길 앞에 슬쩍 서 있었다. 이번엔, 내가 키울 차례 (하루가 엄지로 길을 가리킴, 멀리 새 초보)
    B(FIELD, {"hh": [HIDDEN[0] - 1.4, HIDDEN[1] + 1.0, 250], "nb": [-1.0, 4.5, 90]}, look="gm_sunset",
      do=[fc("hh", "smile"), pose("hh", THUMB, "w2", keep=True), dict(who="hh", do="look", turn=50, at="w2"), fc("nb", "awe", "w4"),
          dict(who="nb", do="walk", to=[HIDDEN[0] - 4.0, HIDDEN[1] + 2.2], at="w5")],
      shots=[sh(0, "hh", "medium", "chest", -20, el=4), sh("w4", ["hh", "nb"], "wide", "high", 0, world_az=True, el=24, fov=62, move="push", amount=-0.25)],
      sfx=[["sparkle", "w2", 0.25]]),
]
assert len(BEATS) == 46, len(BEATS)
DECO = {   # 15편 2차: 이야기 소품·꾸밈 더 넣기 (세트마다 늘 놓임, 인물 자리와 안 겹치게)
    PLAZA: [("coin_pile", 12.4, 1.6, 0.0, 200), ("crystal", -12.6, -11.0, 0.0, 30), ("crystal", 12.8, -10.6, 0.0, 300)],
    FIELD: [("slime", -8.5, -2.5, 0.0, 60), ("slime", 2.4, -6.6, 0.0, 300), ("crystal", 16.0, -6.0, 0.0, 20)],
    DUNG: [("coin_pile", 6.8, -7.2, 0.0, 330), ("crystal", -7.2, -6.4, 0.0, 40), ("crystal", 8.6, 4.8, 0.0, 200),
           ("torch", -4.0, -9.0, 0.0, 0)],
    ARENA: [("banner", -9.0, -12.0, 0.0, 0), ("banner", 9.0, -12.0, 0.0, 0)],
}
for _i, _b in enumerate(BEATS):
    _have = {p.get("name") for p in _b.get("props", [])}
    _pos = [tuple(v[:2]) for v in _b.get("place", {}).values()]
    for _k, (_pr, _x, _y, _z, _yaw) in enumerate(DECO.get(_b["set"], [])):
        if _pr == "banner" and ("ban0" in _have or "ban1" in _have):
            continue
        if any((_x - px) ** 2 + (_y - py) ** 2 < 2.5 ** 2 for px, py in _pos):
            continue
        _b.setdefault("props", []).append(P(_pr, _x, _y, _z, name="deco%d" % _k, yaw=_yaw))
for _i, _b in enumerate(BEATS):          # 빈 순위표 틀이 화면을 가리지 않게: 광장·경기장 장면에는 늘 순위표를 띄움
    _names = [p.get("prop") for p in _b.get("props", [])]
    if any(n and n.startswith("leaderboard") for n in _names):
        continue
    if _b["set"] == PLAZA:
        _b.setdefault("props", []).append(P("leaderboard_haru" if _i >= 19 else "leaderboard_kai", *BOARD, name="board"))
    elif _b["set"] == ARENA:
        _b.setdefault("props", []).append(P("leaderboard_haru" if _i >= 19 else "leaderboard_kai", *ABOARD, name="aboard"))


# ------------------------------------------------------------------ 음악·목소리
MUSIC_DIR = "/mnt/project-files/15편_NPC가_플레이어를_키우는_게임/music/"
# 10편부터: 장면마다 곡을 바꿈 (모두 CC0). (시작 줄, 파일, 곡 안 시작 초, 음량 dB)
MUSIC = [(0, "1_마을_playful_adventure.wav", 0.0, 0.0),
         (7, "2_비밀_mysterious_whimsical.wav", 0.0, 0.0),
         (14, "3_결승_epic_battle.wav", 9.0, 0.0),
         (22, "4_삭제_sad_piano.wav", 0.0, 0.0),
         (32, "5_지키기_heroic_drive.wav", 0.0, 0.0),
         (41, "6_엔딩_warm_hopeful.wav", 0.0, 0.0)]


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



# ------------------------------------------------------------------ 표정: 일반 이름 -> 15편 현실감 표정 (gm_<인물>_<표정>)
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
WHO = {"hr": "haru", "hh": "haru", "rk": "roko", "br": "bera", "ka": "kai", "qs": "quest", "nb": "newbie"}


def _have(n):
    return os.path.exists(os.path.join(FACE_DIR, n + ".png")) or any(f.startswith(n + ".") for f in os.listdir(FACE_DIR))


def sp_face(who, f):
    if not f or f.startswith("gm_"):
        return f
    base = WHO.get(who, "player" if who.startswith("p") else "npc")
    e = GEN.get(f, f)
    for c in [e] + FALLBACK.get(e, []) + ["neutral"]:
        if _have("gm_%s_%s" % (base, c)):
            return "gm_%s_%s" % (base, c)
    return f


def map_faces(beats):
    for b in beats:
        for d in b["do"]:
            if "face" in d:
                d["face"] = sp_face(d["who"], d["face"])


def main():
    eng, vdir = sys.argv[1], sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else "npc_raise"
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
