# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (6편): "신용 점수가 0이 되면 지워지는 세상" (사이버 미래 도시).

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- 내레이션: tts.py 줄별 wav 를 감정 태그(쉼/음량)로 이어 붙여 TOTAL 초로 맞춤
- 자막: 엔진 자막은 끄고 subs.json 으로 overlay.py 에서 한국어 자막 (이름 없음)
- 배경 인물: 엔진의 카탈로그 옷 캐릭터(life 엑스트라)는 쓰지 않고, 직접 만든 cy_ 캐릭터만 군중으로 배치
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



# ------------------------------------------------------------------ 6편 동작 / 소품 도우미
RAISE = {"rarm.swing": 150, "rarm.raise": -6, "head.nod": -10}
POINT_UP = {"rarm.swing": 170, "rarm.raise": -4, "head.nod": -20}
HAND_LOOK = {"rarm.swing": 70, "rarm.raise": 20, "head.nod": 30}
CHIP_UP = {"rarm.swing": 95, "rarm.raise": 6, "head.nod": 5}
PLUG = {"rarm.swing": 80, "rarm.raise": 4, "torso.pitch": 20, "head.nod": 18}
SNAP = {"rarm.swing": 100, "rarm.raise": 30, "head.nod": -6}
PALM_DOWN = {"rarm.swing": 60, "rarm.raise": 10}
WIDE = {"arms.raise": (82, 82), "arms.swing": (8, 8), "torso.pitch": -3}
REACH = {"arms.swing": (150, 150), "arms.raise": (-10, -10), "head.nod": -18}
HEAD_HOLD = {"arms.swing": (160, 160), "arms.raise": (40, 40), "head.nod": 10}
SIT_CURL = {"torso.pitch": 18, "head.nod": 25, "arms.swing": (40, 40)}

CAST = {"yuna": "cy_yuna", "yuna1": "cy_yuna_g1", "yuna2": "cy_yuna_g2", "yuna3": "cy_yuna_g3", "dad": "cy_dad",
        "dadholo": "cy_dad_holo", "dadhood": "cy_dad_hood", "boss": "cy_boss", "bossg": "cy_boss_g",
        "minseo": "cy_minseo", "teacher": "cy_teacher", "vanish": "cy_vanish"}
POOL_CITY = ["cy_citizen%d" % i for i in range(8)]
POOL_SCHOOL = ["cy_student%d" % i for i in range(4)]
SCORE_Z = 6.5


def score(name, x, y, z=SCORE_Z, show=None, hide=None, tag=None, path=None):
    d = dict(prop=name, name=tag or ("%s_%d_%d" % (name, int(x * 10), int(y * 10))), pos=[x, y, z])
    if show is not None:
        d["show"] = show
    if hide is not None:
        d["hide"] = hide
    if path:
        d["path"] = path
    return d


def scores_for(pts, names, show=None):
    return [score(names[i % len(names)], x, y, SCORE_Z + 0.25 * (i % 2), show=show, tag="sc%d_%d" % (int(x), int(y)))
            for i, (x, y, _) in enumerate(pts)]


def drone(name, x, y, z, path=None, kind="police_drone", show=None, hide=None, yaw=0):
    d = dict(prop=kind, name=name, pos=[x, y, z], yaw=yaw)
    if path:
        d["path"] = path
    if show is not None:
        d["show"] = show
    if hide is not None:
        d["hide"] = hide
    return d


def beam(name, x, y, z, show, hide):
    """드론 스캔 빔 = 붉은 레이저 선 소품."""
    return dict(prop="cut_line", name=name, pos=[x, y, z], show=show, hide=hide, scale=0.35,
                path=[[0, x, y, 90, z, 60]])


def train(t0, t1, y=-9.0, z=17.6, x0=-120, x1=120):
    return dict(prop="maglev", name="train", pos=[x0, y, z], path=[[t0, x0, y, 0, z], [t1, x1, y, 0, z]])


STREET_EXTRAS = [(-9, -6, 20), (-5, -8, 0), (6, -7, -15), (10, -5, -30), (-13, 4, 60), (13, 3, -60)]

BEATS = [
    # 0 2099년 제타 시티, 머리 위 숫자: 하늘에서 군중으로 내려오는 크레인
    B("neon_street", {"yuna": [0, 4, 0]},
      do=[face("yuna", "neutral")],
      extra=[crowd(STREET_EXTRAS + [(-3, -3, 10), (3, -2, -10)], POOL_CITY,
                   faces=("neutral", "happy", "sus", "talk", "neutral"))],
      props=scores_for(STREET_EXTRAS + [(-3, -3, 10), (3, -2, -10)],
                       ["score_650", "score_910", "score_480", "score_1200", "score_730", "score_560"]) +
            [score("score_820", 0, 4)] + [train(0.0, 7.0)],
      shots=[sh(0, None, "wide", "high", 0, move="push"), sh("w5", ["yuna", "x003", "x004"], "medium", "chest", 10)],
      sfx=[["whoosh", 0.0, 0.5], ["s_riser", 0.3, 0.3]]),
    # 1 신용 점수: 착하게 +5, 실수 -10, 오를수록 권력
    B("neon_street", {"helper": [-5, 2, 30], "granny": [-2.5, 2.5, -20], "litter": [5, 1, -20]},
      do=[pose("helper", {"rarm.swing": 40, "rarm.raise": 10}, "w2", "happy"), face("granny", "joy", "w2"),
          pose("litter", {"rarm.swing": 30, "rarm.raise": -20}, "w4", "smug"), face("litter", "shock", "w5")],
      props=[dict(prop="pizza_box", name="bag", pos=[-3.8, 2.6, 2.2]), dict(prop="soda", name="trash", pos=[5.5, 2.2, 0.1], show="w4"),
             score("score_p5", -5, 2, show="w2+0.2"), score("score_m10", 5, 1, show="w4+0.3"),
             score("score_9999", 0, -6, 9.0, show="w8")],
      shots=[sh(0, ["helper", "granny"], "medium", "chest", 15), sh("w4", "litter", "medium", "chest", -15),
             sh("w8", "prop:score_9999_0_-60", "medium", "chest", 0, move="push")],
      sfx=[["ui_confirm", "w2+0.2", 0.4], ["ui_error", "w4+0.3", 0.35], ["s_riser", "w8", 0.3]]),
    # 2 권력 단계: 1000 VIP 문 / 5000 드론 복종 / 9999 법
    B("neon_plaza", {"vip": [-7, 4, 0], "boss": [7, 4, 0]},
      do=[dict(who="vip", do="walk", to=[-7, -1], at="w1"), pose("boss", SNAP, "w5", "kg_smirk"),
          face("boss", "smug", "w8")],
      props=[dict(prop="vip_gate", name="vipgate", pos=[-7, -1.5, 0]), score("score_1000", -7, 4, path=[[0, -7, 4, 0, SCORE_Z], ["w1", -7, 4, 0, SCORE_Z], ["w1+1.6", -7, -1, 0, SCORE_Z]]),
             score("score_5000", 7, 4), drone("d1", 10, 1, 9, path=[[0, 14, -4, 0, 12], ["w6", 9.5, 2, 0, 8], ["w7", 9.5, 2, 0, 8]]),
             dict(prop="newlaw_board", name="lawboard", pos=[0, -38, 18], show="w9")],
      shots=[sh(0, "vip", "medium", "chest", 15, follow=True), sh("w4", ["boss", "prop:d1"], "medium", "chest", -10),
             sh("w9", "prop:lawboard", "wide", "chest", 0)],
      sfx=[["s_bell", "w2", 0.35], ["ui_toggle", "w6", 0.4], ["metal_heavy", "w10", 0.5]]),
    # 3 점수가 0이 되면 투명해지다 지워진다 (골목 끝 남자 소멸, 신발만)
    B("neon_market", {"vanish": [0, -14, 0]},
      do=[face("vanish", "terror"), dict(who="vanish", do="vanish", at="w6")],
      props=[score("score_0", 0, -14, 6.8, hide="w6"), dict(prop="shoes_left", name="shoes", pos=[0, -14, 0], show="w6")],
      shots=[sh(0, "vanish", "medium", "chest", 0, move="push"), sh("w6", "prop:shoes", "close", "ground", 10)],
      sfx=[["ui_glitch", "w4", 0.4], ["ui_glitch", "w6", 0.5]],
      fx=[["sparkle", "w6", {"pos": [0, -14, 2.5], "n": 10, "area": 2.0}]]),
    # 4 내 이름은 유나, 820점
    B("capsule_room", {"yuna": [-6, -6, 10]},
      do=[dict(who="yuna", do="sit", on="floor", at=0), dict(who="yuna", do="stand", at="w2"), face("yuna", "happy", "w4")],
      props=[score("score_820", -6, -6, show="w4")],
      shots=[sh(0, "yuna", "medium", "chest", 20, move="push"), sh("w4", "yuna", "close", "chest", 10)],
      sfx=[["ui_pop", "w4", 0.4]]),
    # 5 아빠가 사라진 뒤 혼자 산다: 홀로그램 액자, 별 목걸이
    B("capsule_room", {"yuna": [7.5, -7.2, 180]},
      do=[face("yuna", "sad"), pose("yuna", HAND_LOOK, "w3", "teary")],
      props=[dict(prop="photo_holo", name="photo", pos=[9, -10.5, 3.15])],
      shots=[sh(0, ["yuna", "prop:photo"], "medium", "chest", 160), sh("w3", "prop:photo", "close", "chest", 0)],
      sfx=[["s_tick", 0.2, 0.2]]),
    # 6 그날 아침, 거울 앞 이상한 소리
    B("capsule_room", {"yuna": [0, 2, 180]},
      do=[face("yuna", "neutral"), face("yuna", "sus", "w4")],
      props=[dict(prop="mirror_ok", name="mirror", pos=[0, -2.0, 0], show=0, hide="w4"),
             dict(prop="mirror_warn", name="mirror2", pos=[0, -2.0, 0], show="w4")],
      shots=[sh(0, ["yuna", "prop:mirror"], "medium", "chest", 150), sh("w4", "prop:mirror2", "medium", "chest", 0)],
      sfx=[["ui_question", "w4", 0.5]]),
    # 7 시스템: 신용 점수 0점, 남은 시간 24시간 (숫자 롤링 하락)
    B("capsule_room", {"yuna": [0, 3, 0]},
      do=[face("yuna", "kg_stunned"), face("yuna", "shock", "w3")],
      props=[dict(prop="mirror_warn", name="mirror2", pos=[0, -2.0, 0]),
             score("score_820", 0, 3, hide="w2"), score("score_100", 0, 3, show="w2", hide="w2+0.25", tag="roll1"),
             score("score_0", 0, 3, show="w2+0.25"), dict(prop="timer_24", name="t24", pos=[0, -1.6, 8.6], show="w5")],
      shots=[sh(0, "yuna", "medium", "chest", 0), sh("w2", "yuna", "close", "chest", 0)],
      sfx=[["ui_error", "w0", 0.5], ["ui_drop", "w2", 0.6], ["s_tick", "w5", 0.4]]),
    # 8 뭐야 0점? 내가 뭘 했는데!
    B("capsule_room", {"yuna": [0, 3, 0]},
      do=[pose("yuna", HEAD_HOLD, "w0", "kg_fear"), face("yuna", "kg_sobangry", "w2")],
      props=[dict(prop="toothbrush", name="brush", pos=[0.8, 4.0, 0.1]), score("score_0", 0, 3)],
      shots=[sh(0, "yuna", "close", "chest", 15), sh("w2", "yuna", "medium", "high", 0)],
      sfx=[["plate", 0.1, 0.25]]),
    # 9 손끝이 유리처럼 비쳐 보였다
    B("capsule_room", {"yuna1": [0, 3, 0]},
      do=[pose("yuna1", HAND_LOOK, 0, "kg_stunned"), face("yuna1", "terror", "w2")],
      props=[score("score_0", 0, 3)],
      shots=[sh(0, "yuna1", "close", "chest", 25, move="push")],
      sfx=[["ui_glitch", "w2", 0.35], ["s_riser_fear", 0.0, 0.3]]),
    # 10 학교로 뛰어갔지만 정문 스캐너가 막음
    B("neon_school", {"yuna1": [-8, 12, 140]},
      do=[dict(who="yuna1", do="run", to=[0, 2.5], at=0), face("yuna1", "shock", "w2")],
      props=[dict(prop="laser_gate_open", name="gate", pos=[0, -2, 0], hide="w2"),
             dict(prop="laser_gate", name="gate2", pos=[0, -2, 0], show="w2"), score("score_0", -8, 12, show=0, hide=0.01)],
      extra=[crowd([(-3, -6, 180), (2, -8, 180), (5, -5, 170)], POOL_SCHOOL, faces=("neutral",))],
      shots=[sh(0, "yuna1", "medium", "chest", 30, follow=True), sh("w2", ["yuna1", "prop:gate2"], "medium", "chest", 15)],
      sfx=[["metal_heavy", "w2", 0.5], ["ui_error", "w2+0.1", 0.5]], look="neon_day"),
    # 11 민서야! 나야, 유나!
    B("neon_school", {"yuna1": [0, 3, 180], "minseo": [2.5, -6, 0]},
      do=[pose("yuna1", {"rarm.swing": 165, "rarm.raise": -20}, 0, "kg_cheer"), face("minseo", "neutral")],
      props=[dict(prop="laser_gate", name="gate2", pos=[0, -2, 0])],
      shots=[sh(0, ["yuna1", "minseo"], "medium", "chest", 150)],
      sfx=[], look="neon_day"),
    # 12 누구세요? 처음 보는데
    B("neon_school", {"yuna1": [0, 3, 180], "minseo": [2.5, -6, 0]},
      do=[face("minseo", "sus"), dict(who="minseo", do="turn", yaw=180, at="w2"),
          dict(who="minseo", do="walk", to=[3, -14], at="w2+0.3"), face("yuna1", "kg_stunned", "w1")],
      props=[dict(prop="laser_gate", name="gate2", pos=[0, -2, 0])],
      shots=[sh(0, "minseo", "close", "chest", 10), sh("w2", "yuna1", "close", "chest", 0)],
      look="neon_day"),
    # 13 선생님도 친구들도 아무도 기억 못함 (유리 교실 너머)
    B("neon_school", {"yuna1": [0, -12.5, 180], "teacher": [0, -27, 0]},
      do=[face("yuna1", "sad"), face("teacher", "neutral")],
      extra=[crowd([(c * 3.2, -21.2 - r * 3.0, 0) for r in range(2) for c in (-3, -2, -1, 1, 2, 3)], POOL_SCHOOL,
                   faces=("neutral", "sus", "neutral", "talk"))],
      shots=[sh(0, None, "wide", "chest", 180, world_az=True), sh("w4", "yuna1", "close", "chest", 20)],
      sfx=[["s_riser_fear", "w6", 0.2]], look="neon_day"),
    # 14 하늘에서 사이렌
    B("neon_school", {"yuna1": [0, 4, 0]},
      do=[face("yuna1", "shock", "w2"), dict(who="yuna1", do="look", turn=0, nod=-25, at="w2")],
      props=[drone("pd1", -6, -10, 22, path=[[0, -12, -20, 0, 30], ["w3", -4, 0, 0, 11]]),
             drone("pd2", 6, -10, 22, path=[[0, 14, -22, 0, 30], ["w3", 5, 0, 0, 12]]),
             drone("pd3", 0, -14, 26, path=[[0, 0, -30, 0, 34], ["w3", 0, -3, 0, 14]])],
      shots=[sh(0, ["yuna1", "prop:pd1", "prop:pd2"], "wide", "ground", 0)],
      sfx=[["fire_alarm", 0.0, 0.25], ["whoosh", "w2", 0.4]], look="neon"),
    # 15 드론: 점수 0 대상자 발견, 회수
    B("neon_school", {"yuna1": [0, 4, 0]},
      do=[face("yuna1", "terror")],
      props=[drone("pd1", -4, 0, 11), drone("pd2", 5, 0, 12), drone("pd3", 0, -3, 14),
             beam("b1", -4, 2, 6, "w2", "w5"), beam("b2", 4.5, 2, 6, "w2", "w5"), score("score_0", 0, 4)],
      shots=[sh(0, "prop:pd3", "medium", "chest", 0), sh("w2", "yuna1", "medium", "high", 0)],
      sfx=[["ui_glitch", "w2", 0.4], ["s_riser_fear", 0.0, 0.3]], look="neon"),
    # 16 나는 무작정 달렸다
    B("neon_street", {"yuna1": [-14, 6, 90]},
      do=[dict(who="yuna1", do="run", to=[16, 6], at=0), face("yuna1", "kg_fear")],
      props=[drone("pd1", -24, 4, 10, path=[[0, -26, 4, 0, 10], [2.2, 8, 4, 0, 10]])],
      shots=[sh(0, "yuna1", "medium", "chest", 30, follow=True)],
      sfx=[["whoosh", 0.0, 0.5]]),
    # 17 열차 지붕 위로, 네온 간판 사이로, 시장 골목 속으로
    B("neon_street", {"yuna1": [-12, -9, 90]},
      do=[dict(who="yuna1", do="run", to=[14, -9], at=0), face("yuna1", "kg_grit")],
      props=[train(0.0, 6.0, x0=-30, x1=30), drone("pd1", -30, -4, 24, path=[[0, -30, -4, 0, 24], [5, 20, -4, 0, 24]])],
      shots=[sh(0, "yuna1", "medium", "chest", 20, follow=True), sh("w3", "yuna1", "wide", "high", 60, follow=True)],
      sfx=[["whoosh", "w3", 0.5], ["whoosh", "w5", 0.5]]),
    # 18 막다른 골목, 드론 빔
    B("neon_market", {"yuna1": [0, 4, 180]},
      do=[dict(who="yuna1", do="run", to=[0, -26], at=0), dict(who="yuna1", do="turn", yaw=0, at="w2"),
          pose("yuna1", WIDE, "w3", "terror")],
      props=[drone("pd1", 0, 12, 10, path=[[0, 0, 20, 180, 12], ["w4", 0, -14, 180, 9]]),
             dict(prop="cut_line", name="beam", pos=[0, -20, 4.5], show="w5", scale=0.4, path=[[0, 0, -20, 90, 4.5, 70]])],
      shots=[sh(0, "yuna1", "medium", "chest", 160, follow=True), sh("w3", "yuna1", "medium", "chest", 0)],
      sfx=[["s_riser_fear", "w2", 0.4], ["ui_glitch", "w5", 0.4]]),
    # 19 토토: 삐빅, 이쪽이야!
    B("neon_market", {"yuna1": [0, -24, 0]},
      do=[face("yuna1", "shock", "w1")],
      props=[dict(prop="toto", name="toto", pos=[2.5, -20, -4.0], path=[[0, 2.5, -20, 0, -4.0], [0.6, 2.5, -20, -20, 0.0]])],
      shots=[sh(0, ["yuna1", "prop:toto"], "medium", "chest", 15)],
      sfx=[["boing", 0.0, 0.3], ["ui_confirm", 0.3, 0.4]]),
    # 20 낡은 청소 로봇: 시스템에 연결 안 됨 (지하 배수로)
    B("sewer", {"yuna2": [-4, 6, 90]},
      do=[dict(who="yuna2", do="walk", to=[3, 6], at=0), face("yuna2", "sus")],
      props=[dict(prop="toto", name="toto", pos=[0, 6.2, 0], path=[[0, -1, 6.2, -90, 0], [4.0, 6, 6.2, -90, 0]])],
      shots=[sh(0, ["yuna2", "prop:toto"], "medium", "chest", 20, follow=True), sh("w4", "prop:toto", "close", "chest", -20)],
      sfx=[["metal", "w2", 0.25]]),
    # 21 토토: 넌 투명하지 않아, 잘 보여!
    B("sewer", {"yuna2": [-1.5, 6, 30]},
      do=[face("yuna2", "kg_tearsmile", "w3"), dict(who="yuna2", do="sit", on="floor", at=0)],
      props=[dict(prop="toto_heart", name="toto", pos=[1.8, 6.4, 0], yaw=-40)],
      shots=[sh(0, ["yuna2", "prop:toto"], "medium", "chest", 0), sh("w3", "yuna2", "close", "chest", 10)],
      sfx=[["s_bell", "w4", 0.3]]),
    # 22 토토가 시청 서버에 접속해 기록을 찾음
    B("sewer", {"yuna2": [-2, 4, 20]},
      do=[face("yuna2", "sus")],
      props=[dict(prop="toto", name="toto", pos=[-5.5, -8.8, 0], yaw=180),
             dict(prop="holo_files", name="files", pos=[-2, -4, 0], show="w3",
                  path=[["w3", -2, -4, 0, 0.0, 0, 0.2], ["w3+0.6", -2, -4, 0, 0.0, 0, 1.0]])],
      shots=[sh(0, "prop:toto", "medium", "chest", 30), sh("w3", ["yuna2", "prop:files"], "wide", "chest", 0)],
      sfx=[["ui_maximize", "w3", 0.5], ["ui_pop", "w3+0.3", 0.3]]),
    # 23 점수를 깎은 사람: 벨로라 그룹, 강도현 회장
    B("sewer", {"yuna2": [-2, 4, 20]},
      do=[face("yuna2", "shock", "w4")],
      props=[dict(prop="toto", name="toto", pos=[2.5, 5, 0], yaw=-30), dict(prop="holo_stamp", name="stamp", pos=[-1, -3, 0], scale=1.2)],
      shots=[sh(0, "prop:stamp", "medium", "chest", 0, move="push"), sh("w4", "yuna2", "close", "chest", 15)],
      sfx=[["metal_heavy", "w3", 0.4]]),
    # 24 1위 기업 회장, 9999점, 드론도 법도 그의 말만 (펜트하우스)
    B("penthouse", {"boss": [2, -6, 20]},
      do=[face("boss", "kg_smirk"), pose("boss", SNAP, "w7", "smug")],
      props=[score("score_9999", 2, -6, 6.9), drone("sd1", -8, -12, 8, kind="sec_drone", path=[[0, -8, -12, 0, 8], ["w8", -5, -8, 30, 6]]),
             drone("sd2", 10, -12, 9, kind="sec_drone", path=[[0, 10, -12, 0, 9], ["w8", 8, -8, -30, 6]])],
      shots=[sh(0, "boss", "wide", "ground", 20, move="push"), sh("w4", "boss", "close", "chest", -15)],
      sfx=[["s_riser", 0.0, 0.3], ["ui_toggle", "w8", 0.4]]),
    # 25 토토 스캐너가 목걸이에서 멈춤
    B("sewer", {"yuna2": [0, 5, 0]},
      do=[face("yuna2", "sus", "w4")],
      props=[dict(prop="toto", name="toto", pos=[2.8, 6.5, 0], yaw=-60),
             dict(prop="cut_line", name="scan", pos=[1.3, 6.0, 3.9], show="w2", scale=0.15, path=[[0, 1.3, 6.0, -60, 3.9, 0]])],
      shots=[sh(0, ["yuna2", "prop:toto"], "medium", "chest", 15), sh("w4", "yuna2", "close", "chest", 0)],
      sfx=[["s_tick", "w2", 0.4], ["ui_question", "w4", 0.3]]),
    # 26 이 안에 칩이 있어!
    B("sewer", {"yuna2": [0, 5, 0]},
      do=[pose("yuna2", CHIP_UP, 0, "kg_stunned")],
      props=[dict(prop="chip_big", name="chip", pos=[0, 9, 0.5], scale=1.0)],
      shots=[sh(0, "prop:chip", "close", "chest", 0, move="push")],
      sfx=[["ui_maximize", 0.1, 0.5]], fx=[["sparkle", 0.2, {"pos": [0, 9, 2.6], "n": 6, "area": 1.0}]]),
    # 27 아빠 홀로그램: 아빠는 숨어 있는 거야
    B("sewer", {"dadholo": [0, 2, 0], "yuna2": [-3.5, 6, 140]},
      do=[face("dadholo", "kg_worry"), face("yuna2", "kg_tearsmile", "w2")],
      fx=[["sparkle", 0.0, {"pos": [0, 2, 3.0], "n": 8, "area": 2.0}]],
      shots=[sh(0, "dadholo", "medium", "chest", 0), sh("w3", ["dadholo", "yuna2"], "medium", "chest", 25)],
      sfx=[["ui_glitch", 0.0, 0.35]]),
    # 28 아빠: 회장이 점수를 빼돌림, 증거가 여기에
    B("sewer", {"dadholo": [0, 2, 0], "yuna2": [-3.5, 6, 140]},
      do=[face("dadholo", "kg_determined"), pose("dadholo", {"rarm.swing": 90, "rarm.raise": 25}, "w6")],
      props=[dict(prop="ledger_board", name="ledger", pos=[0, -6, 0], scale=0.4, show="w3")],
      shots=[sh(0, "dadholo", "close", "chest", 10), sh("w3", "prop:ledger", "medium", "chest", 0)],
      sfx=[["ui_maximize", "w3", 0.4]]),
    # 29 회장이 지우려던 건 내가 아니라 칩
    B("sewer", {"yuna2": [0, 5, 0]},
      do=[pose("yuna2", CHIP_UP, 0, "kg_determined"), face("yuna2", "kg_grit", "w5")],
      props=[dict(prop="chip_big", name="chip", pos=[0, 8.5, 0.6], scale=0.6)],
      shots=[sh(0, "yuna2", "close", "chest", 0, move="push")],
      sfx=[["s_riser", "w4", 0.3]]),
    # 30 삭제까지 1시간, 몸이 거의 안 보임
    B("neon_street", {"yuna3": [0, 4, 0]},
      do=[face("yuna3", "kg_grit")],
      props=[dict(prop="timer_1h", name="t1h", pos=[0, -2, 9.0]), score("score_0", 0, 4)],
      shots=[sh(0, ["yuna3", "prop:t1h"], "medium", "chest", 0), sh("w4", "yuna3", "medium", "ground", 15)],
      sfx=[["s_tick", 0.0, 0.4], ["s_tick", 1.0, 0.4]]),
    # 31 목표: 벨로라 타워 대형 전광판
    B("neon_plaza", {"yuna3": [0, 10, 180]},
      do=[face("yuna3", "kg_determined")],
      props=[dict(prop="ad_board", name="ad", pos=[0, -89, 105], scale=1.4)],
      shots=[sh(0, "yuna3", "medium", "chest", 160), sh("w3", {"x": 0, "y": -60}, "wide", "ground", 180, world_az=True)],
      sfx=[["s_riser", "w3", 0.35]]),
    # 32 투명한 몸 덕분에 경비 로봇들이 못 봄 (로비)
    B("tower_lobby", {"yuna3": [0, 12, 180]},
      do=[dict(who="yuna3", do="walk", to=[0, -12], at=0), face("yuna3", "kg_smirk", "w3")],
      props=[dict(prop="guard_bot", name="gb%d" % i, pos=[x, y, 0], yaw=yaw)
             for i, (x, y, yaw) in enumerate(((-4, 4, 60), (4, 0, -60), (-4, -6, 80), (4, -10, -80)))],
      shots=[sh(0, "yuna3", "medium", "chest", 20, follow=True), sh("w3", ["yuna3", "prop:gb1"], "wide", "high", 30, follow=True)],
      sfx=[["s_tick", "w2", 0.25]]),
    # 33 꼭대기 서버실 앞 회장이 기다림 (박수)
    B("server_room", {"boss": [0, -16, 0], "yuna3": [0, 10, 180]},
      do=[pose("boss", {"arms.swing": (80, 80), "arms.raise": (-30, -30)}, "w4", "kg_smirk"),
          face("yuna3", "shock", "w3")],
      props=[score("score_9999", 0, -16, 6.9)],
      shots=[sh(0, "yuna3", "medium", "chest", 160), sh("w3", "boss", "medium", "chest", 0, move="push")],
      sfx=[["wood_knock", "w4", 0.3], ["wood_knock", "w4+0.4", 0.3]]),
    # 34 회장: 칩만 두면 돌려주지, 싫다면 드론들아!
    B("server_room", {"boss": [0, -12, 0], "yuna3": [0, 6, 180]},
      do=[face("boss", "smug"), pose("boss", SNAP, "w7", "kg_rage")],
      props=[score("score_9999", 0, -12, 6.9)] +
            [drone("sd%d" % i, x, -18, z, kind="sec_drone", path=[[0, x, -22, 0, z + 4], ["w7", x, -18, 0, z], ["w8", x, -16, 0, z]])
             for i, (x, z) in enumerate(((-6, 9), (-3, 11), (3, 11), (6, 9), (0, 13)))],
      shots=[sh(0, "boss", "close", "chest", 10), sh("w7", ["boss", "prop:sd0", "prop:sd3"], "wide", "chest", 0)],
      sfx=[["ui_toggle", "w7", 0.5], ["s_riser_burst", "w7", 0.3]]),
    # 35 유나: 이번엔 회장님 차례예요
    B("server_room", {"yuna3": [0, 6, 180]},
      do=[pose("yuna3", CHIP_UP, "w1", "kg_determined")],
      props=[dict(prop="chip", name="chip", pos=[0.6, 4.6, 3.4])],
      shots=[sh(0, "yuna3", "medium", "ground", 190)],
      sfx=[["s_riser", 0.0, 0.3]]),
    # 36 드론이 달려든 순간 토토가 몸을 던짐
    B("server_room", {"yuna3": [0, 6, 180]},
      do=[face("yuna3", "shock", "w4")],
      props=[dict(prop="toto", name="toto", pos=[6, 10, 0], hide="w4+0.5",
                  path=[[0, 6, 14, 200, 0], ["w3", 2, -2, 200, 0], ["w4", 0, -8, 200, 3.0]]),
             dict(prop="toto_broken", name="toto2", pos=[0, -8, 0], show="w4+0.5", path=[["w4+0.5", 0, -8, 30, 0, 80]])] +
            [drone("sd%d" % i, x, -10, 7, kind="sec_drone", path=[[0, x, -14, 0, 9], ["w4", x * 0.3, -8, 0, 4]])
             for i, x in enumerate((-5, 5, 0))],
      shots=[sh(0, "prop:toto", "medium", "chest", 30, follow=True), sh("w4", "prop:toto2", "wide", "chest", 10)],
      sfx=[["whoosh", "w3", 0.6], ["metal_heavy", "w4+0.4", 0.7], ["punch", "w4+0.5", 0.6]],
      fx=[["impact", "w4+0.4", {"pos": [0, -8, 3.0], "style": "ground", "radius": 3.0}],
          ["sparkle", "w4+0.5", {"pos": [0, -8, 3.0], "n": 10, "area": 2.0}]]),
    # 37 마지막 힘으로 칩을 메인 단자에 꽂음
    B("server_room", {"yuna3": [0, -14, 180]},
      do=[dict(who="yuna3", do="run", to=[0, -22.5], at=0), pose("yuna3", PLUG, "w4", "kg_grit")],
      props=[dict(prop="chip", name="chip", pos=[0, -24.3, 2.3], show="w5")],
      shots=[sh(0, "yuna3", "medium", "chest", 160, follow=True), sh("w4", "yuna3", "close", "chest", 120)],
      sfx=[["whoosh", 0.0, 0.5], ["metal", "w5", 0.7]],
      fx=[["sparkle", "w5", {"pos": [0, -24.3, 2.4], "n": 8, "area": 1.2}]]),
    # 38 도시 모든 전광판에 장부 (광장 크레인 업)
    B("neon_plaza", {},
      extra=[crowd([(x, y, 180) for x in range(-14, 15, 4) for y in (6, 11)], POOL_CITY,
                   faces=("shock", "kg_stunned", "sus"), poses=(None, "point"), at="w0")],
      props=[dict(prop="ad_board", name="ad", pos=[0, -89, 105], scale=1.4, hide="w2"),
             dict(prop="ledger_board", name="ledger", pos=[0, -89, 105], scale=1.4, show="w2"),
             dict(prop="ledger_board", name="ledgerL", pos=[-39.2, -10, 12], yaw=-90, scale=0.7, show="w3"),
             dict(prop="ledger_board", name="ledgerR", pos=[39.2, -10, 12], yaw=90, scale=0.7, show="w3+0.3")],
      shots=[sh(0, {"x": 0, "y": 8}, "wide", "chest", 0), sh("w2", {"x": 0, "y": -40}, "wide", "high", 0, move="pull")],
      sfx=[["s_riser_burst", "w2", 0.6], ["ui_maximize", "w3", 0.4]]),
    # 39 회장의 숫자 9999 -> 0
    B("server_room", {"boss": [0, -10, 0]},
      do=[face("boss", "kg_stunned"), face("boss", "terror", "w5")],
      props=[score("score_9999", 0, -10, 6.9, hide="w3"), score("score_5000g", 0, -10, 6.9, show="w3", hide="w4", tag="r1"),
             score("score_100", 0, -10, 6.9, show="w4", hide="w5", tag="r2"), score("score_0", 0, -10, 6.9, show="w5", tag="r3")],
      shots=[sh(0, "boss", "close", "chest", 0, move="push")],
      sfx=[["ui_drop", "w3", 0.4], ["ui_drop", "w4", 0.5], ["ui_error", "w5", 0.6]]),
    # 40 드론이 회장 명령을 거부, 회장을 겨눔
    B("server_room", {"bossg": [0, -10, 0]},
      do=[pose("bossg", SNAP, "w1", "kg_rage"), pose("bossg", SNAP, "w4", "kg_fear")],
      props=[score("score_0", 0, -10, 6.9)] +
            [drone("sd%d" % i, x, -16, z, kind="sec_drone", yaw=180 if k else 0,
                   path=[[0, x, -16, 0, z], ["w5", x, -14, 180, z]]) for i, (x, z, k) in enumerate(((-5, 8, 1), (5, 8, 1), (0, 10, 1)))] +
            [beam("bm%d" % i, x * 0.5, -12, 5, "w6", "w8") for i, x in enumerate((-5, 5))],
      shots=[sh(0, ["bossg", "prop:sd0", "prop:sd1"], "wide", "chest", 15), sh("w5", "bossg", "medium", "high", 0)],
      sfx=[["ui_toggle", "w1", 0.4], ["ui_error", "w4", 0.4], ["ui_glitch", "w6", 0.5]]),
    # 41 회장: 안 돼, 내 권력이! (픽셀 분해, 와인잔)
    B("server_room", {"bossg": [0, -10, 0]},
      do=[pose("bossg", HEAD_HOLD, 0, "scream"), dict(who="bossg", do="vanish", at="w3")],
      props=[dict(prop="wine_broken", name="glass", pos=[0, -9, 0], show="w3+0.2")],
      shots=[sh(0, "bossg", "close", "chest", 0), sh("w3", "prop:glass", "medium", "high", 10)],
      sfx=[["ui_glitch", "w1", 0.5], ["plate", "w3+0.2", 0.6]],
      fx=[["sparkle", "w3", {"pos": [0, -10, 3.0], "n": 14, "area": 2.4}]]),
    # 42 내 점수 9999, 삭제 제도 폐지 (새벽 광장)
    B("neon_plaza", {"yuna": [0, 6, 0]},
      do=[pose("yuna", RAISE, "w7", "kg_determined"), face("yuna", "kg_tearsmile", "w12")],
      extra=[crowd([(x, y, 0) for x in range(-14, 15, 4) for y in (12, 16) if abs(x) > 2], POOL_CITY,
                   faces=("joy", "kg_cheer", "happy"), poses=(None, "both_arms_up"), at="w12")],
      props=[score("score_9999", 0, 6, 6.6), dict(prop="law_board", name="law", pos=[0, -89, 105], scale=1.4, show="w8"),
             dict(prop="law_board", name="lawL", pos=[-39.2, -10, 12], yaw=-90, scale=0.7, show="w9")],
      shots=[sh(0, "yuna", "medium", "chest", 0, move="push"), sh("w7", "yuna", "medium", "ground", 10),
             sh("w10", {"x": 0, "y": -40}, "wide", "chest", 0)],
      sfx=[["s_bell", "w8", 0.5], ["s_riser", "w7", 0.3]], look="neon_dawn",
      fx=[["sparkle", 0.1, {"pos": [0, 6, 1.0], "n": 8, "area": 2.0}]]),
    # 43 그리고 광장의 군중 속에서
    B("neon_plaza", {"yuna": [0, 2, 180], "dadhood": [0, 16, 180]},
      do=[dict(who="dadhood", do="walk", to=[0, 6], at=0), face("yuna", "kg_stunned", "w1")],
      extra=[crowd([(x, y, 180) for x in (-6, -3, 3, 6) for y in (10, 14)], POOL_CITY, faces=("happy", "joy"))],
      props=[score("score_9999", 0, 2, 6.6)],
      shots=[sh(0, ["yuna", "dadhood"], "medium", "chest", 160)],
      look="neon_dawn"),
    # 44 아빠: 유나야, 아빠 왔어 (포옹, 수리된 토토, 해돋이 줌아웃)
    B("neon_plaza", {"yuna": [0, 2, 180], "dad": [0, 5, 180]},
      do=[dict(who="yuna", do="hug", to="dad", at="w1"), face("dad", "kg_tearsmile"), face("yuna", "kg_tearsmile", "w1")],
      props=[dict(prop="toto_heart", name="toto", pos=[3, 3.5, 0], yaw=-20)],
      shots=[sh(0, ["yuna", "dad"], "close", "chest", 170), sh("w1", ["yuna", "dad", "prop:toto"], "wide", "high", 200, move="pull")],
      sfx=[["s_bell", "w1", 0.4]], look="neon_dawn"),
]
CAST.update({"helper": "cy_citizen1", "granny": "cy_citizen6", "litter": "cy_citizen3", "vip": "cy_citizen5"})
assert len(BEATS) == len(LINES), (len(BEATS), len(LINES))


MUSIC_DIR = "/mnt/project-files/2편_눈물이_보석이_되는_세상/music/"
# (시작 초, 곡 파일, 곡 안의 시작 초)
# 코르소 2026-12-18: 배경음악은 한 곡만. 6편: 추적·음모극이라 미스터리 곡 (40초 곡을 1.5초 크로스페이드로 이어 반복)
MUSIC = [(None, "5_미스터리_mystery.mp3", 0.0)] * 5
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
    name = sys.argv[3] if len(sys.argv) > 3 else "score_world"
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
