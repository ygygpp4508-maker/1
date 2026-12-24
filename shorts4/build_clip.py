# -*- coding: utf-8 -*-
"""엔진 클립 만들기: "검이 주인을 고르는 세상, 내 검은 적국 왕자를 골랐다".

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- 내레이션: tts.py 줄별 wav 를 감정 태그(쉼/음량)로 이어 붙여 TOTAL 초로 맞춤
- 자막: 엔진 자막은 끄고 subs.json 으로 overlay.py 에서 한국어 자막 (이름 없음)
- 배경 인물: 엔진의 카탈로그 옷 캐릭터(life 엑스트라)는 쓰지 않고, 직접 만든 kg_ 캐릭터만 군중으로 배치
- 음악: shorts2/music 의 오리지널 곡(직접 만든 라이브러리)을 장면 분위기에 맞춰 이어 붙임
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

from story import LINES, TITLE

TOTAL = 88.0
SR = 48000
PAUSE = {"pause": 0.8, "whispers": 0.5, "slowly": 0.4, "crying": 0.4, "shocked": 0.45, "dark": 0.4,
         "emotional": 0.35, "softly": 0.25, "tense": 0.2, "amazed": 0.3, "ominous": 0.3, "warmly": 0.3}
GAIN = {"whispers": -3.0, "softly": -1.5, "shouting": 2.0, "intense": 1.0}

CAST = {"me": "kg_hero", "dad": "kg_dad", "twinh": "kg_twin_helm", "twin": "kg_twin", "king": "kg_king"}
POOL_TOWN = ["kg_villager", "kg_merchant", "kg_noble", "kg_villager2", "kg_baker", "kg_girl", "kg_kid", "kg_archer"]
POOL_ALLY = ["kg_soldier", "kg_soldier", "kg_archer", "kg_guard"]
POOL_ENEMY = ["kg_enemy", "kg_enemy", "kg_enemy_archer", "kg_enemy_captain"]

# 칼 동작 (오른팔)
SW_UP = {"rarm.swing": 172, "rarm.raise": -8, "head.nod": -8}
SW_SLASH = {"rarm.swing": 25, "rarm.raise": 10, "torso.twist": -22, "torso.pitch": 8}
SW_DOWN = {"rarm.swing": 20, "rarm.raise": 4, "head.nod": 12}
THROW = {"rarm.swing": 178, "rarm.raise": -12, "head.nod": -22, "torso.pitch": -6}
REACH = {"arms.swing": (150, 150), "arms.raise": (-10, -10), "head.nod": -18}
WIDE = {"arms.raise": (82, 82), "arms.swing": (8, 8), "torso.pitch": -3}
KNEEL = {"torso.pitch": 30, "head.nod": 25, "arms.swing": (30, 30), "lleg.swing": 70, "rleg.swing": -10}


def sh(at, on, size="medium", height="chest", az=0, **kw):
    d = dict(at=at, on=on, size=size, height=height, az=az)
    d.update(kw)
    return d


def face(who, f, at="w0"):
    return dict(who=who, do="face", face=f, at=at)


def pose(who, p, at="w0", f=None):
    d = dict(who=who, do="pose", pose=p, at=at)
    if f:
        d["face"] = f
    return d


def hold(who, item, at="w0", until=None):
    d = dict(who=who, do="hold", item=item, at=at)
    if until:
        d["until"] = until
    return d


_ncrowd = [0]


def crowd(pts, pool, faces=("kg_cheer",), poses=(None,), at="w0", seed=0):
    """pts: [(x, y, yaw)] -> (place, do). 군중 한 명마다 새 역할 이름 + 아바타 등록."""
    place, do = {}, []
    for i, (x, y, yaw) in enumerate(pts):
        _ncrowd[0] += 1
        r = "x%03d" % _ncrowd[0]
        CAST[r] = pool[(i + seed) % len(pool)]
        place[r] = [x, y, yaw]
        f = faces[(i + seed) % len(faces)]
        if f:
            do.append(face(r, f, at))
        p = poses[(i + seed) % len(poses)]
        if p:
            do.append(pose(r, p, at))
    return place, do


def arc(x0, y0, x1, y1, r=1.0, yaw=0):
    """군중 배치: (x0,y0)~(x1,y1) 사이 줄, 카메라 쪽(+y)이나 중앙을 바라봄."""
    out = []
    n = int(max(abs(x1 - x0), abs(y1 - y0)) / 2.6) + 1
    for k in range(n):
        u = k / max(1, n - 1)
        out.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + (0.7 if k % 2 else 0) * r, yaw))
    return out


def B(set_, place, do=(), shots=(), sfx=(), fx=(), props=(), look=None, turkeys=(), extra=None):
    pl, dd = dict(place), list(do)
    if extra:
        for (p_, d_) in extra:
            pl.update(p_)
            dd += d_
    b = dict(set=set_, place=pl, do=dd, shots=list(shots), sfx=[list(s) for s in sfx], fx=[list(f) for f in fx],
             life=[0, 0], props=list(props))
    if look:
        b["look"] = look
    if turkeys:
        b["turkeys"] = list(turkeys)
    return b


def flying_swords(t1="w8", n=7, z=11.0):
    """하늘에 떠서 빙글빙글 도는 검들."""
    out = []
    for i in range(n):
        x = -12 + i * 4.0
        y = -6 + (i % 2) * 3
        zz = z + (i % 3) * 1.5
        out.append(dict(prop="sword_stand", name="swords%d" % i, pos=[x, y, zz],
                        path=[[0, x, y, i * 40, zz], [t1, x, y, i * 40 + 300, zz + 1.0]]))
    return out


def golem(gid, x, y, walk_to=None, at="w0", scale=2.6):
    g = dict(id=gid, at=[x, y, 0], style="golem:roar" if gid == "g1" else "golem", scale=scale, speed=3.0)
    if walk_to:
        g["walk"] = [[at, walk_to[0], walk_to[1]]]
    return g


ALLY_WALL = [(x, -14.0, 0) for x in (-20, -16, 16, 20)]
ENEMY_ROWS = [(x, 26 + (i % 2) * 3.0, 180) for i, x in enumerate(range(-20, 22, 4))]

BEATS = [
    # 0 성인식 날, 검이 주인을 고른다: 하늘에 떠 도는 검들, 줄 선 스무 살들
    B("kingdom_plaza", {"me": [0, 2, 0], "dad": [6, 6, -30], "king": [0, -12, 0]},
      do=[face("me", "kg_determined"), face("dad", "kg_proud"), face("king", "happy")],
      extra=[crowd([(-4, 2, 0), (-8, 2.5, 5), (4, 2, 0), (8, 2.5, -5)], ["kg_villager2", "kg_villager", "kg_archer", "kg_girl"],
                   faces=("kg_worry", "kg_determined", "happy", "kg_fear")),
             crowd(arc(-22, 10, -12, 16, yaw=-120) + arc(12, 16, 22, 10, yaw=120), POOL_TOWN,
                   faces=("kg_cheer", "happy", "kg_wink", "grin"), poses=(None, "both_arms_up", None)),
             crowd([(-6, -11, 0), (6, -11, 0)], ["kg_guard"], faces=("kg_cold",))],
      props=flying_swords("w8"),
      shots=[sh(0, "prop:swords3", "wide", "high", 10, move="push"), sh("w4", ["me", "x002", "x003"], "medium", "chest", 15)],
      sfx=[["whoosh", 0.0, 0.5], ["metal", "w6", 0.3]]),
    # 1 검이 날아와 손에 꽂히면 주인이 된다
    B("kingdom_plaza", {"me": [4, 2, -10], "youth": [0, 1, 0]},
      do=[face("me", "kg_determined"), face("youth", "kg_stunned"), hold("youth", "sword", "w3"),
          pose("youth", SW_UP, "w5", "kg_proud")],
      extra=[
             crowd(arc(-16, 9, -6, 13, yaw=-150) + arc(8, 12, 16, 8, yaw=150), POOL_TOWN,
                   faces=("kg_cheer", "joy", "happy"), poses=(None, "both_arms_up"), at="w4")],
      props=[dict(prop="sword_stand", name="flysword", pos=[-3, -1, 10],
                  path=[[0, -6, -4, 0, 16, 0], ["w3-0.1", 0.6, 1.8, 0, 3.0, 0]], hide="w3"),
             dict(prop="cut_line", name="flash", pos=[0.8, 2.0, 3.0], show="w3", hide="w3+0.4", scale=0.3)],
      shots=[sh(0, "prop:flysword", "wide", "chest", 20), sh("w3", "youth", "medium", "ground", 10, punch="w3+0.05")],
      sfx=[["whoosh", "w1", 0.6], ["metal_heavy", "w3", 0.6]],
      fx=[["sparkle", "w3", {"pos": [0.8, 2.0, 4.0], "n": 6, "area": 1.5}]]),
    # 2 아빠의 검 = 흑염
    B("kingdom_plaza", {"dad": [0, 0, 0], "me": [-3.5, 1.5, 30]},
      do=[hold("dad", "heukyeom"), pose("dad", SW_UP, "w5", "kg_proud"), face("me", "kg_cheer", "w5")],
      extra=[crowd(arc(-14, 8, -6, 12, yaw=-150) + arc(6, 12, 14, 8, yaw=150), POOL_TOWN,
                   faces=("kg_stunned", "shock", "kg_cheer"), at="w6")],
      shots=[sh(0, "dad", "medium", "ground", 15), sh("w5", "dad", "close", "ground", -20, punch="w6")],
      sfx=[["metal_heavy", "w5", 0.5], ["s_riser", "w4-1.0", 0.4]]),
    # 3 흑염이 나를 고를 거라 믿었다
    B("kingdom_plaza", {"me": [0, 1, 0], "dad": [4, -0.5, -40]},
      do=[pose("me", "hips", "w0", "smug"), face("me", "kg_proud", "w4"), hold("dad", "heukyeom", 0)],
      shots=[sh(0, "me", "close", "chest", 15, move="push")]),
    # 4 아빠가 흑염을 하늘 높이 던짐
    B("kingdom_plaza", {"dad": [3, 0, -20], "me": [-2, 3, 20], "king": [0, -12, 0]},
      do=[hold("dad", "heukyeom", 0, "w6"), pose("dad", THROW, "w6", "kg_battlecry"), pose("me", REACH, "w6", "kg_cheer"),
          face("king", "kg_proud")],
      extra=[crowd(arc(-18, 10, -8, 15, yaw=-150) + arc(8, 15, 18, 10, yaw=150), POOL_TOWN,
                   faces=("kg_cheer", "joy"), poses=("both_arms_up", None), at="w6"),
             crowd([(-6, -11, 0), (6, -11, 0)], ["kg_guard"], faces=("kg_cold",))],
      props=[dict(prop="heukyeom_stand", name="heuk", pos=[3.6, 0.6, 5.0], show="w6",
                  path=[["w6", 3.6, 0.6, 0, 5.0], ["w6+1.6", 2.0, 2.0, 720, 34.0]])],
      shots=[sh(0, "dad", "medium", "chest", 30), sh("w6", "dad", "wide", "ground", -15)],
      sfx=[["whoosh", "w6", 0.8], ["s_riser", "w6", 0.4]]),
    # 5 그런데 검은 나를 지나쳤다
    B("kingdom_plaza", {"me": [0, 3, 0], "dad": [4, 1, -20]},
      do=[pose("me", REACH, 0, "kg_cheer"), face("me", "kg_stunned", "w3"),
          face("dad", "shock", "w4")],
      props=[dict(prop="heukyeom_stand", name="heuk", pos=[0, 20, 18],
                  path=[[0, 0, 24, 0, 20.0, -70], ["w4", 0, -6, 0, 9.0, -80], ["w4+1.2", 0, -45, 0, 22.0, -60]])],
      shots=[sh(0, "me", "close", "ground", 0), sh("w3+0.3", "me", "close", "high", 0)],
      sfx=[["whoosh", "w2", 0.9], ["ui_error", "w4", 0.3]]),
    # 6 성벽 너머, 포로 적국 왕자의 손으로
    B("battlefield", {"twinh": [0, 0, 0]},
      do=[face("twinh", "neutral"), hold("twinh", "heukyeom", "w7")],
      extra=[crowd([(-5, 3, 30), (5, 3, -30), (-5, -3, 0), (5, -3, 0)], ["kg_soldier", "kg_soldier", "kg_archer", "kg_guard"],
                   faces=("kg_stunned", "shock", "kg_fear"), poses=(None, "hands_on_head"), at="w7")],
      props=[dict(prop="cage_cart", name="cage", pos=[0, 0, 0]),
             dict(prop="heukyeom_stand", name="heuk", pos=[0, 0, 30],
                  path=[[0, 0, -30, 0, 30.0, 60], ["w7", 0.6, 1.2, 0, 4.0, 0]], hide="w7")],
      shots=[sh(0, None, "wide", "high", 20), sh("w6", "twinh", "medium", "chest", 10, punch="w7")],
      sfx=[["whoosh", "w5", 0.8], ["metal_heavy", "w7", 0.8]],
      fx=[["impact", "w7", {"pos": [0.6, 1.2, 0.1], "style": "ground", "radius": 2.5}]]),
    # 7 군중: 검이 적을 골랐다! 배신자다!
    B("kingdom_plaza", {"me": [0, 0, 0], "dad": [3, -0.5, -10]},
      do=[face("me", "kg_fear"), face("dad", "kg_regret", "w3")],
      extra=[crowd(arc(-14, 4, -6, 10, yaw=-120) + arc(6, 10, 14, 4, yaw=120) + arc(-6, 12, 6, 12, yaw=180),
                   POOL_TOWN, faces=("kg_sneer", "angry", "kg_rage", "kg_sneer"), poses=("point", None, "point"))],
      shots=[sh(0, ["me", "dad"], "wide", "high", 0), sh("w3", ["me", "dad"], "close", "chest", 0, punch="w5")],
      sfx=[["ui_error", "w2", 0.4]]),
    # 8 그날 밤 감옥을 베고 사라짐
    B("battlefield", {"twinh": [0, 0, 0]},
      do=[hold("twinh", "heukyeom", 0), pose("twinh", SW_UP, "w4"), pose("twinh", SW_SLASH, "w6"),
          dict(who="twinh", do="run", to=[30, 60], at="w7")],
      props=[dict(prop="cage_cart", name="cage", pos=[0, 0, 0], hide="w6"),
             dict(prop="cage_cut", name="cage", pos=[0, 0, 0], show="w6"),
             dict(prop="cut_diag", name="slash", pos=[0, 2.2, 3.0], show="w6", hide="w7", scale=0.5)],
      extra=[crowd([(-6, -5, 0)], ["kg_soldier"], faces=("sleep",))],
      shots=[sh(0, "twinh", "medium", "high", 30), sh("w6", None, "wide", "chest", -15)],
      sfx=[["metal_heavy", "w6", 0.9], ["whoosh", "w6-0.1", 0.7]],
      fx=[["sparkle", "w6", {"pos": [0, 2.0, 3.0], "n": 6, "area": 2.0}]], look="night"),
    # 9 일주일 뒤 전쟁 시작: 언덕 위 적군 진영
    B("battlefield", {},
      extra=[crowd([(x, 50 + (i % 3) * 3, 180) for i, x in enumerate(range(-28, 30, 4))], POOL_ENEMY,
                   faces=("kg_battlecry", "kg_rage", "angry")),
             crowd([(x, 0 + (i % 2) * 2, 0) for i, x in enumerate(range(-14, 16, 4))], POOL_ALLY,
                   faces=("kg_determined", "kg_fear"), seed=1)],
      props=[dict(prop="banner_red", name="rb%d" % i, pos=[x, 56, 0]) for i, x in enumerate((-24, -8, 8, 24))],
      shots=[sh(0, {"x": 0, "y": 52}, "wide", "high", 180, world_az=True)],
      sfx=[["s_riser", 0.0, 0.5]], look="dusk"),
    # 10 적군 맨 앞, 흑염을 든 왕자 + 골렘
    B("battlefield", {"twinh": [0, 14, 180]},
      do=[hold("twinh", "heukyeom", 0), pose("twinh", SW_UP, "w3")],
      extra=[crowd([(x, 20 + (i % 2) * 3, 180) for i, x in enumerate(range(-16, 18, 4)) if abs(x) > 2], POOL_ENEMY,
                   faces=("kg_battlecry", "kg_rage", "kg_smirk"))],
      turkeys=[golem("g1", -9, 24, at="w0"), golem("g2", 9, 24, at="w0")],
      shots=[sh(0, "twinh", "wide", "ground", 0), sh("w3", "twinh", "close", "ground", -20, punch="w4")],
      sfx=[["metal_heavy", "w3", 0.6], ["bodyfall", "w1", 0.6]], look="dusk"),
    # 11 휘두를 때마다 성벽이 무너짐
    B("battlefield", {"twinh": [0, -6, 180]},
      do=[hold("twinh", "heukyeom", 0), pose("twinh", SW_UP, "w2"), pose("twinh", SW_SLASH, "w3"),
          pose("twinh", SW_UP, "w5"), pose("twinh", SW_SLASH, "w6")],
      extra=[crowd([(x, -19.0, 0) for x in (-30, -24, 24, 30)], POOL_ALLY, faces=("kg_fear", "scream"))],
      props=[dict(prop="cut_diag", name="cut1", pos=[-10, -19.6, 9], show="w3", hide="w8"),
             dict(prop="cut_diag2", name="cut2", pos=[12, -19.6, 10], show="w6", hide="w8")] +
            [dict(prop="wall_chunk", name="chunk%d" % i, pos=[x, -18.5, z],
                  path=[[t0, x, -18.5, 0, z, 0], [t0 + "+0.9", x + dx, -10.0 - i, 25 * dx, 0.0, 70]])
             for i, (x, z, dx, t0) in enumerate(((-12, 12, -2, "w4"), (-6, 8, 1, "w4"), (10, 12, 2, "w7"),
                                                 (15, 6, 3, "w7"), (5, 13, -1, "w7")))] +
            [dict(prop="rubble", name="rubble", pos=[0, -13.5, 0], show="w8")],
      shots=[sh(0, "twinh", "wide", "chest", 160), sh("w6", {"x": 0, "y": -17}, "wide", "ground", 10)],
      sfx=[["metal_heavy", "w3", 0.7], ["bodyfall", "w4+0.8", 0.9], ["metal_heavy", "w6", 0.7], ["bodyfall", "w7+0.8", 0.9]],
      fx=[["dust", "w4+0.9", {"pos": [-9, -12, 0], "n": 14, "spread": 6}],
          ["dust", "w7+0.9", {"pos": [10, -12, 0], "n": 14, "spread": 6}]], look="dusk"),
    # 12 아빠가 맨손으로 막아섬
    B("battlefield", {"dad": [-6, -6, 90], "twinh": [0, 12, 180], "me": [-6, -10, 20]},
      do=[dict(who="dad", do="run", to=[0, 1], at="w0"), dict(who="dad", do="turn", yaw=0, at="w3"),
          pose("dad", WIDE, "w4", "kg_determined"),
          hold("twinh", "heukyeom", 0), face("me", "kg_fear", "w4")],
      props=[dict(prop="rubble", name="rubble", pos=[0, -13.5, 0])],
      shots=[sh(0, "dad", "medium", "chest", 30, follow=True), sh("w4", "dad", "medium", "chest", 0)],
      sfx=[["whoosh", "w0", 0.5]], look="dusk"),
    # 13 아빠: 그 검, 돌려받으러 왔다
    B("battlefield", {"dad": [0, 1, 0], "twinh": [0, 12, 180]},
      do=[pose("dad", WIDE, 0, "kg_determined"), face("dad", "kg_battlecry", "w2"), hold("twinh", "heukyeom", 0)],
      shots=[sh(0, "dad", "close", "chest", 10)], look="dusk"),
    # 14 왕자가 검을 내리고 투구를 벗음
    B("battlefield", {"twinh": [0, 4, 0], "twin": [0, 4, 0], "dad": [3, 11, 160]},
      do=[hold("twinh", "heukyeom", 0), pose("twinh", SW_DOWN, "w5"),
          dict(who="twinh", do="hide", at="w9"), dict(who="twin", do="show", at="w9"), face("twin", "kg_cold", "w9"),
          hold("twin", "heukyeom", "w9")],
      props=[dict(prop="helmet_drop", name="helmet", pos=[1.2, 5.0, 0], show="w9",
                  path=[["w9", 1.2, 5.0, 0, 3.6, 0], ["w9+0.5", 2.0, 6.0, 40, 0.0, 30], ["w9+1.2", 3.4, 7.4, 120, 0.0, 90]])],
      shots=[sh(0, "twinh", "medium", "chest", 10), sh("w8", "twinh", "close", "chest", 0, move="hold")],
      sfx=[["metal", "w6", 0.5], ["metal_heavy", "w9+0.5", 0.5]], look="dusk"),
    # 15 그 얼굴은 나와 똑같았다
    B("battlefield", {"twin": [0, 4, 0], "me": [-4, 12, 200], "dad": [3, 11, 160]},
      do=[face("twin", "kg_cold"), hold("twin", "heukyeom", 0), face("me", "kg_stunned", "w2")],
      props=[dict(prop="helmet_drop", name="helmet", pos=[3.4, 7.4, 0], yaw=120)],
      shots=[sh(0, "twin", "close", "chest", 0, move="hold"), sh("w2", "me", "close", "chest", 20, punch="w3")],
      sfx=[["s_riser_burst", "w2", 0.5]], look="dusk"),
    # 16 아빠: 미안하다, 쌍둥이 형
    B("battlefield", {"dad": [3, 11, 160], "me": [-4, 12, 200], "twin": [0, 4, 0]},
      do=[pose("dad", "cover", "w0", "kg_regret"), face("me", "kg_stunned"), face("me", "kg_sobangry", "w3"),
          hold("twin", "heukyeom", 0, ), face("twin", "kg_cold")],
      shots=[sh(0, "dad", "close", "chest", 40), sh("w2", "me", "close", "chest", 0)], look="dusk"),
    # 17 회상: 20년 전 아기를 적국에 보냄
    B("kingdom_plaza", {"dad": [-2, 0, 60], "x900": [3, 0, -60], "x901": [7, -3, -60], "x902": [7, 3, -60]},
      do=[hold("dad", "baby", 0, "w8"), face("dad", "kg_regret"), dict(who="dad", do="give", to="x900", item="baby", at="w8"),
          face("x900", "kg_cold"), face("x901", "kg_smirk"), face("x902", "kg_cold")],
      shots=[sh(0, ["dad", "x900"], "medium", "chest", 0), sh("w7", "dad", "close", "chest", 0)],
      sfx=[["whoosh", 0.0, 0.5]], look="night"),
    # 18 흑염은 첫째 아이를 고른 것뿐
    B("battlefield", {"twin": [0, 4, 0], "dad": [3, 11, 160]},
      do=[hold("twin", "heukyeom", 0), face("twin", "kg_cold"), face("twin", "teary", "w8")],
      props=[dict(prop="heukyeom_big", name="bigsword", pos=[-7, 2, 0], yaw=20)],
      shots=[sh(0, "prop:bigsword", "medium", "ground", 15, move="push"), sh("w5", "twin", "close", "chest", 10)],
      sfx=[["s_bell", "w5", 0.4]], look="dusk"),
    # 19 형: 이 전쟁을 끝내러 왔지
    B("battlefield", {"twin": [0, 4, 0], "dad": [3, 11, 160], "me": [-4, 12, 200]},
      do=[hold("twin", "heukyeom", 0, "w9"), face("twin", "kg_tearsmile"), face("twin", "kg_determined", "w6"),
          pose("twin", THROW, "w9"), face("me", "kg_stunned"), face("dad", "teary", "w3")],
      props=[dict(prop="heukyeom_stand", name="heuk", pos=[0.6, 4.6, 5], show="w9",
                  path=[["w9", 0.6, 4.6, 0, 5.0], ["w9+1.0", 0.0, 2.0, 540, 30.0]])],
      shots=[sh(0, "twin", "close", "chest", 0), sh("w6", "twin", "medium", "chest", 20)],
      sfx=[["whoosh", "w9", 0.8]], look="dusk"),
    # 20 하늘에서 흑염이 두 조각으로
    B("battlefield", {"x910": [0, 0, 0]},
      do=[dict(who="x910", do="hide", at=0)],
      props=[dict(prop="heukyeom_stand", name="heuk", pos=[0, 0, 26], hide="w4",
                  path=[[0, 0, 0, 0, 24.0], ["w4", 0, 0, 360, 26.0]]),
             dict(prop="heukyeom_half_stand", name="halfa", pos=[0, 0, 26], show="w4",
                  path=[["w4", 0, 0, 0, 26.0, 0], ["w4+0.8", -2.5, 0, 0, 27.0, 0]]),
             dict(prop="heukyeom_half_stand", name="halfb", pos=[0, 0, 26], show="w4",
                  path=[["w4", 0, 0, 180, 26.0, 0], ["w4+0.8", 2.5, 0, 180, 27.0, 0]])],
      shots=[sh(0, "prop:heuk", "wide", "ground", 0, move="push")],
      sfx=[["metal_heavy", "w4", 0.9], ["s_riser_burst", "w4", 0.4]],
      fx=[["sparkle", "w4", {"pos": [0, 0, 27], "n": 10, "area": 3.0}]], look="dusk"),
    # 21 한 조각은 처음으로 내 손에
    B("battlefield", {"me": [-2, 0, 20], "twin": [2, 0, -20]},
      do=[pose("me", REACH, "w3", "kg_stunned"), hold("me", "heukyeom_half", "w6"), face("me", "kg_tearsmile", "w6"),
          hold("twin", "heukyeom_half", "w6"), face("twin", "kg_tearsmile", "w6")],
      props=[dict(prop="heukyeom_half_stand", name="falla", pos=[-2, 0, 24], hide="w6",
                  path=[[0, -4, 0, 0, 24.0, 0], ["w6", -1.6, 1.2, 0, 3.0, 0]]),
             dict(prop="heukyeom_half_stand", name="fallb", pos=[2, 0, 24], hide="w6",
                  path=[[0, 4, 0, 180, 24.0, 0], ["w6", 2.4, 1.2, 180, 3.0, 0]])],
      shots=[sh(0, "me", "medium", "ground", 15), sh("w5", "me", "close", "chest", 10, punch="w6")],
      sfx=[["metal_heavy", "w6", 0.8]],
      fx=[["sparkle", "w6", {"pos": [-1.6, 1.2, 3.0], "n": 6, "area": 1.5}]], look="dusk"),
    # 22 전쟁이 끝남: 형제가 반쪽 검을 들어 올림, 양쪽 군대가 무기를 내림
    B("battlefield", {"me": [-2, 0, 0], "twin": [2, 0, 0], "dad": [0, -4, 0]},
      do=[hold("me", "heukyeom_half", 0), hold("twin", "heukyeom_half", 0), pose("me", SW_UP, "w5", "kg_proud"),
          pose("twin", SW_UP, "w5", "kg_proud"), face("dad", "kg_tearsmile")],
      extra=[crowd([(-8 - (i % 3) * 3.5, -6 + (i // 3) * 3.5, -70) for i in range(9)], POOL_ALLY,
                   faces=("kg_cheer", "joy", "kg_tearsmile"), poses=(None, "both_arms_up"), at="w4"),
             crowd([(8 + (i % 3) * 3.5, -6 + (i // 3) * 3.5, 70) for i in range(9)], POOL_ENEMY,
                   faces=("kg_cheer", "happy", "kg_tearsmile"), poses=(None, "both_arms_up"), at="w4")],
      props=[dict(prop="banner_blue", name="bb", pos=[-16, -9, 0]), dict(prop="banner_red", name="rb", pos=[16, -9, 0]),
             dict(prop="rubble", name="rubble", pos=[0, -13.5, 0])],
      shots=[sh(0, ["me", "twin"], "medium", "chest", 0), sh("w5", ["me", "twin"], "wide", "high", 15, move="pull")],
      sfx=[["s_bell", "w5", 0.5]], look="dusk"),
]
CAST.update({"youth": "kg_villager2", "x900": "kg_enemy_captain", "x901": "kg_enemy", "x902": "kg_enemy", "x910": "kg_kid"})
assert len(BEATS) == len(LINES), (len(BEATS), len(LINES))

MUSIC_DIR = "/mnt/project-files/2편_눈물이_보석이_되는_세상/music/"
# (시작 초, 곡 파일, 곡 안의 시작 초)
# 코르소 2026-12-18: 배경음악은 한 곡만 (액션 곡 40초를 1.5초 크로스페이드로 이어 반복)
MUSIC = [(None, "4_액션_action.mp3", 0.0)] * 3
MUSIC_AT_LINE = None


def music_bed(subs, total, out):
    """오리지널 라이브러리 곡을 줄 시작에 맞춰 1.5초 크로스페이드로 이어 붙임."""
    xs = []
    if MUSIC_AT_LINE:
        starts = [0.0] + [max(0.0, subs[i]["t0"] - 0.8) for i in MUSIC_AT_LINE[1:]] + [total]
    else:                                   # 한 곡 반복: 38.5초마다 처음부터 다시
        starts = [k * 38.5 for k in range(len(MUSIC))] + [total]
    for k, (_, f, off) in enumerate(MUSIC):
        seg = starts[k + 1] - starts[k] + 1.5
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(off), "-t", str(seg), "-i", MUSIC_DIR + f, "-f", "f32le",
                              "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).copy()
        n = int(seg * SR)
        if len(x) < n:
            x = np.concatenate([x, np.zeros(n - len(x), np.float32)])
        xs.append((int(starts[k] * SR), x))
    bed = np.zeros(int(total * SR) + SR * 2, np.float32)
    fade = int(1.5 * SR)
    for k, (s0, x) in enumerate(xs):
        x = x.copy()
        if k:
            x[:fade] *= np.linspace(0, 1, fade)
        if k < len(xs) - 1:
            x[-fade:] *= np.linspace(1, 0, fade)
        bed[s0:s0 + len(x)] += x[: len(bed) - s0]
    bed = bed[: int(total * SR)]
    bed[-int(2 * SR):] *= np.linspace(1, 0, int(2 * SR))
    bed = bed / (np.abs(bed).max() + 1e-6) * 0.5
    sf.write(out, bed, SR, subtype="PCM_16")


def main():
    eng, vdir = sys.argv[1], sys.argv[2]
    name = sys.argv[3] if len(sys.argv) > 3 else "sword_world"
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
        g = sum(GAIN.get(t, 0.0) for t in L["tag"].split())
        wavs.append(x * 10 ** (g / 20))
    speech = sum(len(w) for w in wavs) / SR
    lead, tail = 0.5, 2.0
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
        ws = L["tts"].split()
        lens = np.array([len(x) + 1.0 for x in ws])
        edges = np.concatenate([[0], np.cumsum(lens)]) / lens.sum() * d
        for k, x in enumerate(ws):
            words.append(x)
            times.append([round(t + edges[k], 3), round(t + edges[k + 1], 3)])
        subs.append(dict(i=i, t0=round(t, 3), t1=round(t + d, 3), text=L.get("cap", L["tts"]), spk=L["spk"]))
        t += d
    sf.write(os.path.join(clip, "audio", "vo.wav"), vo, SR, subtype="PCM_16")
    json.dump(dict(words=words, times=times, duration=TOTAL), open(os.path.join(clip, "timings.json"), "w"),
              ensure_ascii=False)
    json.dump(dict(words=[], times=[]), open(os.path.join(clip, "captions.json"), "w"))
    json.dump(dict(title=list(TITLE), subs=subs), open(os.path.join(clip, "subs.json"), "w"), ensure_ascii=False, indent=1)
    beats = [dict(b, text=L["tts"]) for L, b in zip(LINES, BEATS)]
    json.dump(dict(cast=CAST, beats=beats), open(os.path.join(clip, "plan.json"), "w"), ensure_ascii=False, indent=1)
    story = os.path.join(clip, "story.py")
    open(story, "w").write("import os, sys\nsys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "
                           "\"..\", \"..\", \"tools\"))\nimport plan_story\nFPS, SEGMENTS, frames_of, build = "
                           "plan_story.load(os.path.dirname(os.path.abspath(__file__)))\n")
    music_bed(subs, TOTAL, os.path.join(clip, "audio", "music.wav"))
    print(json.dumps(dict(clip=clip, speech=round(speech, 1), gaps=round(sum(gaps), 1), beats=len(beats),
                          cast=len(CAST))))


if __name__ == "__main__":
    main()
