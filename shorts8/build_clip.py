# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (8편): "키가 친구 수만큼 자라는 학교에서, 나는 무릎 높이였다".

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- 내레이션: tts.py 줄별 wav 를 감정 태그(쉼/음량)로 이어 붙여 TOTAL 초로 맞춤
- 자막: 엔진 자막은 끄고 subs.json 으로 overlay.py 에서 한국어 자막 (이름 없음)
- 배경 인물: 엔진 카탈로그 옷 캐릭터는 쓰지 않고, 직접 만든 hb_ 캐릭터만 군중으로 배치
- 음악: shorts2/music 의 오리지널 곡(직접 만든 라이브러리)을 장면 분위기에 맞춰 이어 붙임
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
PAUSE = {"pause": 0.8, "whispers": 0.5, "slowly": 0.4, "crying": 0.4, "shocked": 0.45, "dark": 0.4,
         "emotional": 0.35, "softly": 0.25, "tense": 0.2, "amazed": 0.3, "ominous": 0.3, "warmly": 0.3}
GAIN = {"whispers": -3.0, "softly": -1.5, "shouting": 2.0, "intense": 1.0}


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


def crowd(pts, pool, faces=("kg_cheer",), poses=(None,), at="w0", seed=0, fr=None):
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
        if fr is not None:                       # 머리 위 친구 숫자 + 그 숫자만큼의 키
            n = fr[(i + seed) % len(fr)]
            CROWD_FR[r] = n
    return place, do


def arc(x0, y0, x1, y1, r=1.0, yaw=0):
    """군중 배치: (x0,y0)~(x1,y1) 사이 줄, 카메라 쪽(+y)이나 중앙을 바라봄."""
    out = []
    n = int(max(abs(x1 - x0), abs(y1 - y0)) / 2.6) + 1
    for k in range(n):
        u = k / max(1, n - 1)
        out.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + (0.7 if k % 2 else 0) * r, yaw))
    return out


CROWD_FR = {}


def B(set_, place, do=(), shots=(), sfx=(), fx=(), props=(), look=None, turkeys=(), extra=None, fr=None, tall=None):
    """fr: {"minho": [0, "g"]} 처음 친구 숫자, tall: {"minho": 0.5} 처음 키 배율 (없으면 친구 수로 계산)."""
    pl, dd = dict(place), list(do)
    if extra:
        for (p_, d_) in extra:
            pl.update(p_)
            dd += d_
    fr = dict(fr or {})
    for r, n in CROWD_FR.items():
        fr[r] = [n, "g"]
    CROWD_FR.clear()
    tl = {k: TF(v[0]) for k, v in fr.items()}
    tl.update(tall or {})
    b = dict(set=set_, place=pl, do=dd, shots=list(shots), sfx=[list(s) for s in sfx], fx=[list(f) for f in fx],
             life=[0, 0], props=list(props))
    if fr:
        b["friends"] = {k: v for k, v in fr.items() if k in pl}
    if tl:
        b["talls"] = {k: v for k, v in tl.items() if k in pl}
    if look:
        b["look"] = look
    if turkeys:
        b["turkeys"] = list(turkeys)
    return b



# ------------------------------------------------------------------ 8편 동작 / 소품 도우미
def TF(n):
    """친구 수 -> 키 배율 (친구 한 명당 10cm ~ 0.05 배)."""
    return round(0.7 + 0.045 * n, 3)


def grow(who, to_n, at, state=None, dur=0.5, sfx=None, tall=None, down=False):
    """친구 숫자를 to_n 으로 굴리고 키도 같이 (톡 튀며) 바꿈."""
    d = [dict(who=who, do="friends", to=to_n, at=at, dur=min(0.6, dur))]
    if state:
        d[0]["state"] = state
    d.append(dict(who=who, do="tall", to=tall if tall is not None else TF(to_n), at=at, dur=dur,
                  sfx=sfx or ("ui_drop" if down else "boing")))
    return d


LOOK_UP = {"head.nod": -28}
LOOK_DOWN = {"head.nod": 28}
POKE = {"rarm.swing": 75, "rarm.raise": 5, "torso.pitch": 18, "head.nod": 20}
LEAN_DOWN = {"torso.pitch": 30, "head.nod": 25, "arms.swing": (10, 10)}
ARM_ON = {"rarm.swing": 120, "rarm.raise": 20}
SHOULDER = {"rarm.swing": 85, "rarm.raise": 30, "torso.pitch": 8}
THUMB = {"rarm.swing": 80, "rarm.raise": 10, "head.nod": 5}
KICK = {"rleg.swing": 60, "torso.pitch": -8, "arms.swing": (-30, 30)}
TUG = {"arms.swing": (70, 70), "arms.raise": (-12, -12), "torso.pitch": -18, "head.nod": -6}
TUG_HARD = {"arms.swing": (60, 60), "arms.raise": (-12, -12), "torso.pitch": -32, "head.nod": -10}
LET_GO = {"arms.swing": (5, 5), "arms.raise": (0, 0), "torso.pitch": 0, "head.nod": 0}
ONE_HAND = {"rarm.swing": 70, "rarm.raise": -10, "torso.pitch": -5}
WHISTLE = {"rarm.swing": 140, "rarm.raise": -25, "head.nod": -5}
SHOUT = {"arms.swing": (40, 40), "arms.raise": (30, 30), "torso.pitch": 12, "head.nod": -10}
CROUCH = {"torso.pitch": 25, "head.nod": 15, "arms.swing": (40, 40)}
ARM_AROUND = {"arms.raise": (75, 75), "arms.swing": (15, 15)}
HANDSHAKE = {"rarm.swing": 70, "rarm.raise": 0}
CHEER = {"arms.swing": (160, 160), "arms.raise": (20, 20)}
LAUGH = {"torso.pitch": -8, "head.nod": -15, "arms.swing": (20, 20)}

CAST = {"minho": "hb_minho", "kt": "hb_kangtae", "jiwoo": "hb_jiwoo", "seojun": "hb_seojun", "haneul": "hb_haneul",
        "teacher": "hb_teacher", "lk": "hb_st2"}
POOL = ["hb_st%d" % i for i in range(8)]
GANG = ["hb_st0", "hb_st2", "hb_st4", "hb_st7", "hb_st1", "hb_st5"]


def mk(name, x, y, z, w, h):
    """보이지 않는 틀잡이 상자."""
    return dict(name=name, pos=[x, y, z], size=[w, w, h], color="none")


def P(prop, x, y, z=0.0, **kw):
    d = dict(prop=prop, name=kw.pop("name", prop), pos=[x, y, z])
    d.update(kw)
    return d


def gang_behind(x0, y0, n=6, yaw=0, faces=("sad", "worried", "kg_worry"), dx=2.6, dy=2.4, at="w0"):
    pts = []
    for k in range(n):
        pts.append((x0 + (k % 3 - 1) * dx, y0 - (k // 3) * dy, yaw))
    return crowd(pts, GANG, faces=faces, at=at, seed=0)


KT_TEAM = [(-4.0 - 2.4 * k, -1.0, -90) for k in range(8)]       # 줄다리기: 강태네 (-x, +x 를 봄)
MY_TEAM = [(4.0 + 2.4 * k, -1.0, 90) for k in range(8)]
YARD = [(-12, -4, 10), (-8, -9, -20), (9, -5, -10), (13, -10, 20), (-15, -14, 0), (15, -2, -30), (4, -14, 5),
        (-4, -16, 0)]

BEATS = [
    # 0 친구 한 명 생길 때마다 10cm: 교문, 두 아이 악수 -> 둘 다 뿅
    B("hb_gate", {"s1": [-1.6, -2, 60], "s2": [1.6, -2, -60]},
      do=[pose("s1", HANDSHAKE, "w4", "happy"), pose("s2", HANDSHAKE, "w4", "joy")] + grow("s1", 5, "w6") + grow("s2", 5, "w6"),
      fr={"s1": [4, "g"], "s2": [4, "g"]},
      extra=[crowd(YARD[:6], POOL, faces=("happy", "neutral", "talk"), fr=(5, 9, 3, 12, 6, 8), seed=2)],
      shots=[sh(0, ["s1", "s2"], "wide", "high", 0, world_az=True, move="push", amount=0.3),
             sh("w5", ["s1", "s2"], "medium", "chest", 0, world_az=True)],
      sfx=[["s_riser", 0.0, 0.2]]),
    # 1 많으면 크고 혼자면 작다: 운동장 아침 조회 줄, 키 제각각, 맨 끝 작은 아이
    B("hb_field", {}, look="hb_morning",
      extra=[crowd([(-14 + 3.2 * k, -6, 0) for k in range(10)], POOL, faces=("neutral", "happy", "smug", "sad"),
                   fr=(22, 15, 18, 9, 12, 6, 10, 4, 2, 0), seed=1)],
      props=[mk("line", 0, -6, 0, 34, 10)],
      shots=[sh(0, "prop:line", 0.4, "chest", 30, world_az=True, move="push", amount=0.2)]),
    # 2 제일 큰 놈은 일진 강태: 교문 위로 그림자, 발 -> 머리 틸트 업
    B("hb_gate", {"kt": [0, -12, 0]}, fr={"kt": [30, "f"]},
      do=[dict(who="kt", do="walk", to=[0, -6], at="w3"), face("kt", "smug", "w3")],
      props=[mk("feet", 0, -12, 0, 4, 2)],
      shots=[sh(0, "kt", "wide", "ground", 0, world_az=True, move="push", amount=0.2), sh("w3", "kt", "medium", "ground", 0, world_az=True, move="pull", amount=0.25)],
      sfx=[["s_riser_fear", 0.0, 0.4], ["bodyfall", 0.5, 0.45], ["bodyfall", 1.3, 0.45]]),
    # 3 강태: 야, 길 막지 마. 밟힌다? (허리 숙여 내려다봄, 학생들 양쪽으로 갈라짐)
    B("hb_gate", {"kt": [0, -6, 0], "s3": [-1.5, -1, 180], "s4": [1.5, -1.5, 180]},
      fr={"kt": [30, "f"], "s3": [6, "g"], "s4": [8, "g"]},
      do=[pose("kt", LEAN_DOWN, "w1", "kg_sneer"), face("s3", "terror"), face("s4", "shock"),
          dict(who="s3", do="run", to=[-8, 1], at="w4"), dict(who="s4", do="run", to=[8, 0.5], at="w4")],
      shots=[sh(0, "kt", "medium", "ground", 15, world_az=True), sh("w4", ["s3", "s4", "kt"], "wide", "high", 20, world_az=True)]),
    # 4 따까리 서른 명이 붙어 다녔다
    B("hb_gate", {"kt": [0, 6, 180]}, fr={"kt": [30, "f"]},
      do=[dict(who="kt", do="walk", to=[0, -10], at=0), face("kt", "smug")],
      extra=[gang_behind(0, 11, 6, 180, at=0)],
      shots=[sh(0, "kt", "wide", "high", 15, world_az=True, follow=True)]),
    # 5 내 이름은 민호, 친구 0명
    B("hb_gate", {"minho": [0, 2, 180]}, fr={"minho": [0, "g"]},
      do=[pose("minho", LOOK_UP, 0, "worried"), dict(who="minho", do="turn", yaw=0, at="w5"), face("minho", "neutral", "w5")],
      extra=[crowd(YARD[:4], POOL, faces=("talk", "happy"), fr=(9, 12, 7, 14), seed=4)],
      shots=[sh(0, "minho", "wide", "high", 180), sh("w5", "minho", "medium", "chest", 0, move="push")]),
    # 6 강태: 뭐야 이 꼬맹이는? (이마를 툭, 민호 뒤로 데굴)
    B("hb_gate", {"kt": [0, -3.5, 0], "minho": [0, 2, 180]}, fr={"kt": [30, "f"], "minho": [0, "g"]},
      do=[pose("kt", POKE, "w4", "kg_smirk"), dict(who="minho", do="fall_back", at="w6"), face("minho", "pain", "w6")],
      shots=[sh(0, ["kt", "minho"], "wide", "chest", 25, world_az=True), sh("w6", ["kt", "minho"], "wide", "ground", 15, world_az=True)],
      sfx=[["punch_light", "w6", 0.4]]),
    # 7 따까리들: 하하하 (웃는 입, 안 웃는 눈)
    B("hb_gate", {"kt": [0, -3.5, 0]}, fr={"kt": [30, "f"]},
      do=[pose("kt", LAUGH, 0, "evil")],
      extra=[gang_behind(0, -8, 6, 0, faces=("kg_smirk", "grin", "smug"))],
      shots=[sh(0, "kt", "wide", "chest", 15, move="push", amount=0.2)]),
    # 8 지옥이 시작됐다: 차가운 복도, 혼자 걷는 민호
    B("hb_hall", {"minho": [24, 3, 90]}, fr={"minho": [0, "g"]}, look="hb_in_gloom",
      do=[dict(who="minho", do="walk", to=[6, 3], at=0), face("minho", "sad")],
      shots=[sh(0, "minho", "wide", "chest", 15, world_az=True, follow=True)]),
    # 9 매점 줄에선 발에 밟혔고: 로우 앵글, 거대한 운동화 쿵
    B("hb_hall", {"minho": [-33, 1.5, 180], "kt": [-26, 2, 90], "q1": [-36, -2.5, 180]},
      fr={"minho": [0, "g"], "kt": [30, "f"], "q1": [8, "g"]}, look="hb_in_gloom",
      do=[dict(who="kt", do="walk", to=[-31.5, 1.8], at=0.2), face("minho", "terror", "w4")],
      shots=[sh(0, ["minho", "kt"], "wide", "ground", 15, world_az=True)],
      sfx=[["bodyfall", "w4", 0.6]]),
    # 10 쉬는 시간엔 사물함 꼭대기에
    B("hb_hall", {"minho": [-14, -4.4, 0]}, fr={"minho": [0, "g"]}, look="hb_in_gloom",
      do=[dict(who="minho", do="sit", on="locker", at=0), face("minho", "sad")],
      extra=[crowd([(-20, 2, 90), (-17, 3, 90), (-23, 2.5, 90)], GANG, faces=("smug", "kg_smirk"), fr=(4, 6, 5))],
      props=[mk("lock", -14, -4.4, 5.6, 3, 3.5)],
      shots=[sh(0, "prop:lock", 0.55, "chest", 10, world_az=True, move="pull", amount=0.3)]),
    # 11 강태: 내 친구 안 할 거면 거기서 살아라 (사물함에 팔 걸침)
    B("hb_hall", {"minho": [-14, -4.4, 0], "kt": [-11, -1.5, 20]}, fr={"minho": [0, "g"], "kt": [30, "f"]}, look="hb_in_gloom",
      do=[dict(who="minho", do="sit", on="locker", at=0), face("minho", "worried"), pose("kt", ARM_ON, "w1", "kg_smirk")],
      props=[mk("lock", -14, -4.4, 5.6, 3, 3.5)],
      shots=[sh(0, "kt", "wide", "chest", -25, world_az=True), sh("w5", ["kt", "prop:lock"], "wide", "chest", 10, world_az=True)]),
    # 12 겁을 줘서 친구를 늘렸다 (어깨동무 -> 강태 +10cm)
    B("hb_hall", {"kt": [4, 1, 0], "v1": [7, 1, 0]}, fr={"kt": [29, "f"], "v1": [3, "g"]},
      do=[face("v1", "terror"), pose("kt", ARM_AROUND, "w2", "kg_sneer"), pose("v1", LOOK_UP, "w1")] + grow("kt", 30, "w5", "f") + grow("v1", 2, "w5", "x", down=True),
      shots=[sh(0, ["kt", "v1"], "wide", "chest", 0, world_az=True)]),
    # 13 그런데 이상한 게 있었다
    B("hb_hall", {"minho": [-14, -4.4, 0]}, fr={"minho": [0, "g"]},
      do=[dict(who="minho", do="sit", on="locker", at=0), face("minho", "sus", "w1"), dict(who="minho", do="look", turn=20, nod=8, at="w2")],
      props=[mk("lock", -14, -4.4, 5.6, 3, 3.5)],
      shots=[sh(0, "prop:lock", 0.35, "chest", 15, world_az=True, move="push", amount=0.3)],
      sfx=[["s_tick", "w2", 0.3]]),
    # 14 강태 머리 위 숫자는 가끔 회색으로 깜빡였다
    B("hb_hall", {"kt": [4, 1, 0]}, fr={"kt": [30, "f"]},
      do=[face("kt", "smug")],
      shots=[sh(0, "kt", "medium", "chest", 0, world_az=True, move="push", amount=0.15)],
      sfx=[["ui_scratch", "w3", 0.3]]),
    # 15 급식실 구석, 나 말고도 혼자인 애 (민호: 구석 테이블, 지우: 큰 테이블 끝)
    B("hb_cafe", {"minho": [11.0, 5.2, 0], "jiwoo": [5.7, 1.0, 0]}, fr={"minho": [0, "g"], "jiwoo": [0, "g"]},
      do=[dict(who="minho", do="sit", on="c1", at=0), dict(who="jiwoo", do="sit", on="c5", at=0), face("minho", "sad"),
          face("jiwoo", "sad")],
      props=[P("lunch_tray", 11.0, 6.6, 2.7, name="t1", scale=0.75), P("lunch_tray", 5.7, 2.1, 2.7, name="t2", scale=0.75)],
      extra=[crowd([(-9, -1.0, 0), (-6, -1.0, 0), (-12, -1.0, 0), (-9, 1.0, 0), (-6.5, 1.0, 0), (-3, -1.0, 0)], POOL,
                   faces=("happy", "talk", "joy"), fr=(10, 12, 8, 15, 9, 11), seed=3)],
      shots=[sh(0, ["minho", "jiwoo"], "wide", "high", -12, world_az=True)]),
    # 16 민호: 너도 혼자 먹어? 같이 먹을래? (식판 들고 다가감)
    B("hb_cafe", {"minho": [14.0, -0.6, 90], "jiwoo": [5.7, 1.0, 0]}, fr={"minho": [0, "g"], "jiwoo": [0, "g"]},
      do=[hold("minho", "lunch_tray", 0), dict(who="minho", do="walk", to=[8.8, 0.4], at=0), face("minho", "happy", "w3"),
          dict(who="jiwoo", do="sit", on="c5", at=0), face("jiwoo", "shock", "w4")],
      props=[P("lunch_tray", 5.7, 2.1, 2.7, name="t2", scale=0.75)],
      shots=[sh(0, "minho", "medium", "high", 25, world_az=True, follow=True), sh("w4", ["minho", "jiwoo"], "medium", "chest", 30, world_az=True, el=18)]),
    # 17 지우: …응.
    B("hb_cafe", {"jiwoo": [5.7, 1.0, 0], "minho": [8.8, 0.4, 70]}, fr={"minho": [0, "g"], "jiwoo": [0, "g"]},
      do=[dict(who="jiwoo", do="sit", on="c5", at=0), face("jiwoo", "blushing", "w1"), dict(who="jiwoo", do="nod", at="w1")],
      props=[P("lunch_tray", 5.7, 2.1, 2.7, name="t2", scale=0.75)],
      shots=[sh(0, ["jiwoo", "minho"], "medium", "chest", 15, world_az=True, el=16, move="push", amount=0.1)]),
    # 18 뿅! 친구 1명
    B("hb_cafe", {"minho": [7.5, 1.0, 0], "jiwoo": [5.7, 1.0, 0]}, fr={"minho": [0, "g"], "jiwoo": [0, "g"]},
      do=[dict(who="minho", do="sit", on="c6", at=0), dict(who="jiwoo", do="sit", on="c5", at=0), face("minho", "joy", "w4"),
          face("jiwoo", "joy", "w4")] + grow("minho", 1, "w4") + grow("jiwoo", 1, "w4"),
      props=[P("lunch_tray", 7.5, 2.1, 2.7, name="t1", scale=0.75), P("lunch_tray", 5.7, 2.1, 2.7, name="t2", scale=0.75), P("milk", 6.6, 3.2, 2.7)],
      shots=[sh(0, ["minho", "jiwoo"], "medium", "chest", 0, world_az=True, el=20)],
      sfx=[["s_riser_burst", "w4", 0.3]]),
    # 19 도서실에서 만화 그리던 준서 (엄지척 -> 2명)
    B("hb_library", {"seojun": [-5.0, -3.3, 0], "minho": [-8.8, -3.4, -90]}, fr={"minho": [1, "g"], "seojun": [0, "g"]},
      do=[dict(who="seojun", do="sit", on="l1", at=0), face("seojun", "sus"), pose("minho", THUMB, "w2", "grin"),
          face("seojun", "joy", "w4")] + grow("minho", 2, "w4") + grow("seojun", 1, "w4"),
      props=[P("sketchbook", -5.0, -2.0, 2.82)],
      shots=[sh(0, ["seojun", "prop:sketchbook"], "medium", "high", 20, world_az=True), sh("w4", ["seojun", "minho"], "wide", "chest", 0, world_az=True, el=22)]),
    # 20 옥상에서 혼자 공 차던 하늘이 (공 굴러옴 -> 차서 돌려줌 -> 3명)
    B("hb_roof", {"haneul": [-5, -6, 20], "minho": [5, 3, 200]}, fr={"minho": [2, "g"], "haneul": [0, "g"]},
      do=[pose("minho", KICK, "w3", "grin"), face("haneul", "shock", "w4"), face("haneul", "joy", "w6")]
         + grow("minho", 3, "w6") + grow("haneul", 1, "w6"),
      props=[P("soccer", 4.5, 2.0, path=[[0, -4, -4.5, 0, 0], ["w3", 4.5, 2.0, 0, 0], ["w5", -4.4, -5.2, 0, 0]], name="ball")],
      shots=[sh(0, ["haneul", "minho"], "wide", "high", -25, world_az=True, fov=55)],
      sfx=[["punch_light", "w3", 0.3]], look="hb_morning"),
    # 21 하나씩 진짜 친구가 됐다 (노을 등굣길, 넷이 함께 걸으며 숫자 3 -> 7)
    B("hb_gate", {"minho": [-1.5, -12, 0], "jiwoo": [1.0, -12.6, 0], "seojun": [-4, -13, 0], "haneul": [3.5, -13.2, 0]},
      fr={"minho": [3, "g"], "jiwoo": [2, "g"], "seojun": [2, "g"], "haneul": [2, "g"]}, look="hb_dusk",
      do=[dict(who=w, do="walk", to=[x, 5], at=0.1 * k) for k, (w, x) in enumerate((("minho", -1.5), ("jiwoo", 1.0),
                                                                                        ("seojun", -4), ("haneul", 3.5)))]
         + grow("minho", 5, "w3") + grow("minho", 7, "w7") + grow("jiwoo", 4, "w5") + grow("seojun", 4, "w6") + grow("haneul", 5, "w7"),
      shots=[sh(0, ["minho", "jiwoo", "seojun", "haneul"], "wide", "chest", 15, world_az=True, follow=True)]),
    # 22 내 숫자는 작았지만 한 번도 깜빡이지 않았다 (초록 7 vs 회색 깜빡 30)
    B("hb_gate", {"minho": [-3, -2, 20], "kt": [5, -10, -20]}, fr={"minho": [7, "g"], "kt": [30, "f"]},
      do=[face("minho", "kg_proud"), face("kt", "smug")],
      shots=[sh(0, ["minho", "kt"], "wide", "chest", 0, world_az=True), sh("w4", "minho", "medium", "chest", 10)]),
    # 23 강태: 야 꼬맹이, 요즘 좀 컸다? (역광 복도, 따까리 벽)
    B("hb_hall", {"kt": [10, 0, 90], "minho": [2, 1, -90]}, fr={"kt": [30, "f"], "minho": [7, "g"]}, look="hb_in_back",
      do=[pose("kt", LEAN_DOWN, "w1", "kg_sneer"), face("minho", "worried")],
      extra=[crowd([(14, -2, 90), (14, 2.5, 90), (16.5, 0.2, 90)], GANG, faces=("smug", "kg_smirk"), fr=(5, 6, 4))],
      shots=[sh(0, ["kt", "minho"], "wide", "chest", 0, world_az=True), sh("w4", "kt", "medium", "ground", 25, world_az=True)]),
    # 24 강태: 네 친구들 다 내 쪽으로 데려와 (지우 어깨를 꾹)
    B("hb_hall", {"kt": [10, 0, 90], "jiwoo": [4, -1.5, -60], "minho": [2, 1.5, -90]},
      fr={"kt": [30, "f"], "jiwoo": [4, "g"], "minho": [7, "g"]}, look="hb_in_back",
      do=[pose("kt", SHOULDER, "w2", "kg_rage"), face("jiwoo", "terror", "w3"), dict(who="jiwoo", do="shock", at="w3")],
      shots=[sh(0, "kt", "medium", "chest", 35, world_az=True), sh("w3", "jiwoo", "close", "chest", -10, world_az=True)],
      sfx=[["punch_light", "w3", 0.25]]),
    # 25 민호: 친구는 겁줘서 만드는 게 아니야 (정면 클로즈업)
    B("hb_hall", {"minho": [2, 1.5, -90]}, fr={"minho": [7, "g"]}, look="hb_in_back",
      do=[face("minho", "kg_determined")],
      shots=[sh(0, "minho", "close", "chest", -35, world_az=True, move="push", amount=0.3)]),
    # 26 체육대회 날 전교생 앞에서 보자고 (돌아서는 강태, 포스터)
    B("hb_hall", {"kt": [24, 1, 90]}, fr={"kt": [30, "f"]}, look="hb_in_back",
      do=[face("kt", "evil"), dict(who="kt", do="turn", yaw=-90, at="w2"), dict(who="kt", do="walk", to=[36, 2], at="w3")],
      props=[mk("poster", 30, -5.9, 3.2, 3.4, 4.4)],
      shots=[sh(0, "kt", "medium", "chest", 0), sh("w5", "prop:poster", 0.6, "chest", 0, world_az=True, move="push", amount=0.3)]),
    # 27 체육대회 날, 운동장 꽉 참 (드론샷)
    B("hb_field", {}, look="hb_noon",
      extra=[crowd([(-48 + (k % 4) * 2.4 - 3.6, -20 + (k // 4) * 3.5, 90) for k in range(8)], POOL, faces=("joy", "kg_cheer"),
                   poses=(None, CHEER), seed=1),
             crowd([(48 + (k % 4) * 2.4 - 3.6, -20 + (k // 4) * 3.5, -90) for k in range(8)], POOL, faces=("joy", "kg_cheer"),
                   poses=(CHEER, None), seed=5)],
      props=[mk("field", 0, -10, 0, 110, 20)],
      shots=[sh(0, "prop:field", 0.75, "high", 15, world_az=True, el=38, move="pull", amount=0.2)],
      sfx=[["s_riser", 0.0, 0.25]]),
    # 28 반 대항 줄다리기: 밧줄 양쪽 (거인 강태 + 30명 vs 민호 + 7명)
    B("hb_field", {"kt": [-4.5, -2.1, -90], "minho": [4.5, -1.05, 90]}, fr={"kt": [30, "f"], "minho": [7, "g"]}, look="hb_noon",
      do=[face("kt", "smug"), face("minho", "kg_determined")],
      extra=[crowd(KT_TEAM[1:7], GANG, faces=("worried", "sad")), crowd(MY_TEAM[1:5], ["hb_jiwoo", "hb_seojun", "hb_haneul", "hb_st3"],
                                                                        faces=("kg_determined",))],
      props=[P("tug_rope_kt", 0, 0)],
      shots=[sh(0, ["kt", "minho"], "medium", "high", 15, world_az=True, move="push", amount=0.2)]),
    # 29 강태: 꼬맹이들이 뭘 하겠다고. 그냥 끌고 와! (한 손으로 밧줄, 앙각)
    B("hb_field", {"kt": [-4.5, -2.1, -90]}, fr={"kt": [30, "f"]}, look="hb_noon",
      do=[pose("kt", ONE_HAND, 0, "kg_battlecry")], props=[P("tug_rope_kt", 0, 0)],
      extra=[crowd(KT_TEAM[1:4], GANG, faces=("worried",))],
      shots=[sh(0, "kt", "medium", "ground", -30)]),
    # 30 호루라기 (인서트 + 선생님)
    B("hb_field", {"teacher": [0, -8, 0]}, look="hb_noon",
      do=[pose("teacher", WHISTLE, 0.2, "kg_determined")],
      props=[P("whistle_big", 0, 6, 1.0, name="wh"), P("tug_rope", 0, 0)],
      shots=[sh(0, "prop:wh", 0.35, "chest", 0, world_az=True, move="push", amount=0.3), sh("w2", "teacher", "medium", "chest", 0)],
      sfx=[["s_whistle", 0.25, 0.5]]),
    # 31 밧줄 팽팽, 따까리 한 명이 손을 놓음
    B("hb_field", {"kt": [-4.5, -2.1, -90], "lk": [-6.9, -1.0, -90]}, fr={"kt": [30, "f"]}, look="hb_noon",
      do=[pose("kt", TUG, 0, "kg_grit"), pose("lk", TUG, 0, "worried"), pose("lk", LET_GO, "w5", "neutral")],
      extra=[crowd(KT_TEAM[2:6], GANG, faces=("kg_grit", "worried"), poses=(TUG,))],
      props=[P("tug_rope_kt", 0, 0, path=[[0, 0, 0, 0, 0], [0.6, 0.4, 0, 0, 0], [1.2, -0.3, 0, 0, 0], [1.8, 0.2, 0, 0, 0]])],
      shots=[sh(0, ["kt", "lk"], "wide", "chest", 20, world_az=True), sh("w5", "lk", "medium", "chest", 25, world_az=True)]),
    # 32 따까리: 나… 이제 너 친구 안 할래.
    B("hb_field", {"lk": [-6.9, 0, 0]}, look="hb_noon",
      do=[face("lk", "kg_determined"), face("lk", "happy", "w4")],
      shots=[sh(0, "lk", "close", "chest", 0, move="push", amount=0.2)]),
    # 33 강태가 10cm 줄었다
    B("hb_field", {"kt": [-4.5, -2.1, -90]}, fr={"kt": [30, "f"]}, look="hb_noon",
      do=[pose("kt", TUG, 0, "kg_grit"), face("kt", "shock", "w3")] + grow("kt", 29, "w2", "f", down=True),
      props=[P("tug_rope_kt", 0, 0)],
      shots=[sh(0, "kt", "medium", "chest", -20)]),
    # 34 그다음은 도미노였다: 따까리들이 줄줄이 손을 놓음
    B("hb_field", {"g%d" % k: [KT_TEAM[k + 2][0], -1.0, -90] for k in range(6)}, look="hb_noon",
      do=[pose("g%d" % k, TUG, 0, "worried") for k in range(6)]
         + [pose("g%d" % k, LET_GO, 0.35 + 0.3 * k, "neutral") for k in range(6)],
      props=[P("tug_rope", 0, 0), mk("row", -12, -1.0, 0, 16, 6)],
      shots=[sh(0, "prop:row", 0.6, "chest", 30, world_az=True, move="push", amount=0.25)],
      sfx=[["cloth", 0.35 + 0.3 * k, 0.3] for k in range(6)]),
    # 35 25명, 15명, 5명: 운동장 한가운데서 쭉쭉 줄어드는 강태 (와이드)
    B("hb_field", {"kt": [-4.5, -2.1, -90]}, fr={"kt": [29, "f"]}, look="hb_noon",
      do=[pose("kt", TUG, 0, "shock")] + grow("kt", 25, "w0", "f", down=True) + grow("kt", 15, "w2", "f", down=True) + grow("kt", 5, "w4", "x", down=True),
      props=[P("tug_rope", 0, 0)],
      shots=[sh(0, "kt", "medium", "chest", 25, world_az=True, move="pull", amount=0.15)]),
    # 36 강태: 야! 너네 다 돌아와! (점점 작아짐)
    B("hb_field", {"kt": [-4.5, 0, 0]}, fr={"kt": [5, "x"]}, look="hb_noon",
      do=[pose("kt", SHOUT, 0, "kg_rage")] + grow("kt", 3, "w4", "x", down=True),
      shots=[sh(0, "kt", "medium", "chest", 0)]),
    # 37 마지막 한 명까지 손을 놓자 (민호 쪽으로 걸어감)
    B("hb_field", {"kt": [-4.5, 0, 0], "lk": [-7, 2, 90]}, fr={"kt": [1, "x"]}, look="hb_noon",
      do=[dict(who="lk", do="walk", to=[6, 3], at=0.3), face("kt", "terror", "w3")] + grow("kt", 0, "w3", "x", tall=0.3, down=True),
      shots=[sh(0, ["kt", "lk"], "medium", "chest", 15, world_az=True)]),
    # 38 강태는 내 무릎보다도 작아져 있었다 (거꾸로 된 구도)
    B("hb_field", {"kt": [-1.5, 0, 90], "minho": [1.5, 0, -90]}, fr={"kt": [0, "x"], "minho": [7, "g"]},
      tall={"kt": 0.3}, look="hb_noon",
      do=[pose("minho", LOOK_DOWN, 0, "neutral"), pose("kt", LOOK_UP, 0, "terror")],
      shots=[sh(0, "kt", "medium", "high", 30, move="pull", amount=0.3)]),
    # 39 손을 놓은 아이들이 우리 쪽 밧줄을 잡았다 (7 -> 20)
    B("hb_field", {"minho": [4.5, -1.3, 90]}, fr={"minho": [7, "g"]}, look="hb_noon",
      do=[pose("minho", TUG, 0, "kg_determined")] + grow("minho", 12, "w2") + grow("minho", 20, "w5"),
      extra=[crowd(MY_TEAM[1:8], ["hb_jiwoo", "hb_seojun", "hb_haneul"] + GANG, faces=("kg_cheer", "joy"), poses=(TUG,))],
      props=[P("tug_rope", 0, 0)],
      shots=[sh(0, "minho", "wide", "chest", 40, world_az=True)]),
    # 40 영차 한 번. 끝 (밧줄 끝 작은 강태가 모래밭으로 데굴)
    B("hb_field", {"kt": [-4.5, -0.5, -90], "minho": [4.5, -1.6, 90]}, fr={"kt": [0, "x"], "minho": [20, "g"]},
      tall={"kt": 0.3}, look="hb_noon",
      do=[pose("minho", TUG_HARD, "w1", "kg_battlecry"), dict(who="kt", do="slide", to=[2, -0.5], at="w1"),
          dict(who="kt", do="fall", at="w3"), face("kt", "dizzy", "w3")],
      props=[P("tug_rope", 0, 0, path=[[0, 0, 0, 0, 0], ["w1", 0, 0, 0, 0], ["w3", 6, 0, 0, 0]])],
      shots=[sh(0, ["kt", "minho"], "wide", "chest", 0, world_az=True)],
      sfx=[["whoosh", "w1", 0.5], ["bodyfall", "w3", 0.5]]),
    # 41 강태: 이럴 리가 없어 (모래밭에 주저앉음, 0명)
    B("hb_field", {"kt": [21, 0, 0]}, fr={"kt": [0, "x"]}, tall={"kt": 0.3}, look="hb_noon",
      do=[pose("kt", {"torso.pitch": 18, "head.nod": 32, "arms.swing": (12, 12), "arms.raise": (8, 8)}, 0, "sob")],
      shots=[sh(0, "kt", "medium", "high", 10, move="push", amount=0.2)]),
    # 42 민호: 다 네가 무서웠던 거야 (쪼그려 앉아 눈높이)
    B("hb_field", {"minho": [21, 3.5, 180], "kt": [21, 0, 0]}, fr={"minho": [20, "g"], "kt": [0, "x"]}, tall={"kt": 0.3},
      look="hb_noon",
      do=[pose("minho", CROUCH, 0, "neutral"), pose("kt", {"torso.pitch": 18, "head.nod": 32, "arms.swing": (12, 12), "arms.raise": (8, 8)}, 0, "cry")],
      shots=[sh(0, "minho", "close", "chest", 10), sh("w5", ["kt", "minho"], "medium", "chest", 90, world_az=True)]),
    # 43 강태는 혼자 점심을 (15번과 같은 구도)
    B("hb_cafe", {"kt": [11.0, 10.8, 0]}, fr={"kt": [0, "x"]}, tall={"kt": 0.3},
      do=[face("kt", "sad"), dict(who="kt", do="nod", at="w2")],
      props=[P("lunch_tray", 11.0, 6.3, 2.7, name="t1", scale=0.75)],
      extra=[crowd([(-9, -1.0, 0), (-6, -1.0, 0), (-12, -1.0, 0), (-9, 1.0, 0), (-6.5, 1.0, 0), (-3, -1.0, 0)], POOL,
                   faces=("happy", "talk", "joy"), fr=(10, 12, 8, 15, 9, 11), seed=3)],
      shots=[sh(0, "kt", "medium", "chest", 0, world_az=True, el=24, move="push", amount=0.2)]),
    # 44 진짜 큰 사람은 숫자가 깜빡이지 않는 사람 (노을 운동장, 어깨동무)
    B("hb_field", {"minho": [0, 4, 180], "jiwoo": [2.6, 4, 180], "seojun": [-2.6, 4, 180], "haneul": [5.2, 4, 180]},
      fr={"minho": [20, "g"], "jiwoo": [12, "g"], "seojun": [10, "g"], "haneul": [14, "g"]}, look="hb_dusk",
      do=[dict(who=w, do="walk", to=[x, -14], at=0.1) for w, x in (("minho", 0), ("jiwoo", 2.6), ("seojun", -2.6), ("haneul", 5.2))]
         + [pose(w, ARM_AROUND, 0.2) for w in ("minho", "jiwoo", "seojun", "haneul")],
      extra=[crowd([(-6, 6, 180), (8, 6, 180), (-8.5, 5, 180)], POOL, faces=("joy",), fr=(9, 11, 8), seed=6)],
      shots=[sh(0, ["minho", "jiwoo", "seojun", "haneul"], "wide", "chest", 180, world_az=True, move="pull", amount=0.4)]),
]
CAST.update({"g%d" % k: GANG[k % 6] for k in range(6)})
CAST.update({"s1": "hb_st5", "s2": "hb_st1", "s3": "hb_st3", "s4": "hb_st6", "q1": "hb_st0", "v1": "hb_st4"})
for _b in BEATS:
    _b["life"] = [0, 0]
assert len(BEATS) == len(LINES), (len(BEATS), len(LINES))


MUSIC_DIR = "/mnt/project-files/2편_눈물이_보석이_되는_세상/music/"
# (시작 초, 곡 파일, 곡 안의 시작 초)
# 코르소 2026-12-18: 배경음악은 한 곡만. 8편: 학교 코미디 + 참교육 사이다라 신나는 곡 (40초 곡을 1.5초 크로스페이드로 이어 반복)
MUSIC = [(None, "6_코믹_comic.mp3", 0.0)] * 5   # 코르소: 3번이 우울하게 들림 -> 밝은 코믹 곡. 잔잔·슬픔 곡은 쓰지 않음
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
    name = sys.argv[3] if len(sys.argv) > 3 else "friend_school"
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
