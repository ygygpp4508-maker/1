# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (10편): "F급 쓰레기 지팡이를 받았는데, 알고 보니 태초의 지팡이였다" (판타지).

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- 내레이션: tts.py 줄별 wav 를 감정 태그(쉼/음량)로 이어 붙여 TOTAL 초(2분 45초)로 맞춤
- 보스 노크투른(noc): 낮추고 메아리. 놀리는 아이(kid): 살짝 높임
- 자막: 엔진 자막은 끄고 subs.json 으로 overlay.py 에서 아래 자막 하나 (3편 스타일 테두리)
- 인물: 직접 만든 wz_ 캐릭터 (머릿결 헤어 + 현실감 있는 표정 wz_<사람>_<표정>)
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
        d["face"] = F(who, f)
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
        d["face"] = F(who, f)
    return d


def mk(name, x, y, z, w, h):
    """보이지 않는 틀잡이 상자 (prop:<name> 샷)."""
    return dict(name=name, pos=[x, y, z], size=[w, w, h], color="none")


def P(prop, x, y, z=0.0, **kw):
    d = dict(prop=prop, name=kw.pop("name", prop), pos=[x, y, z])
    d.update(kw)
    return d


def B(set_, place, do=(), shots=(), sfx=(), props=(), look=None, fx=(), turkeys=()):
    b = dict(set=set_, place=dict(place), do=list(do), shots=list(shots), sfx=[list(s) for s in sfx],
             fx=[list(f) for f in fx], life=[0, 0], props=list(props))
    if look:
        b["look"] = look
    if turkeys:
        b["turkeys"] = list(turkeys)
    return b


def noc(x, y, pose_="float", scale=1.6, z=2.0, yaw=0, **kw):
    d = dict(id="noc", at=[x, y, yaw], style="nocturn:" + pose_, scale=scale, z=z, hover=0.25)
    d.update(kw)
    return d


def spark(t, x, y, z, n=6, area=1.5, **kw):
    d = dict(pos=[x, y, z], n=n, area=area)
    d.update(kw)
    return ["sparkle", t, d]


# ------------------------------------------------------------------ 동작
REACH = {"rarm.swing": 120, "rarm.raise": -5, "head.nod": -12}
CAST_UP = {"rarm.swing": 150, "rarm.raise": -10, "head.nod": -15, "torso.pitch": -4}
CAST = {"rarm.swing": 100, "rarm.raise": -4, "head.nod": -6}
SWING = {"rarm.swing": 150, "rarm.raise": 25, "torso.pitch": -6}
SWING2 = {"rarm.swing": 60, "rarm.raise": -20, "torso.pitch": 8}
POINT_LAUGH = {"rarm.swing": 90, "rarm.raise": 0, "larm.swing": 40, "larm.raise": -30, "torso.pitch": 10}
LAUGH = {"arms.swing": (40, 40), "arms.raise": (-25, -25), "torso.pitch": 14, "head.nod": 10}
WHISPER = {"rarm.swing": 70, "rarm.raise": -30, "head.nod": 8, "torso.pitch": 6}
LOOK_UP = {"head.nod": -28}
LOOK_DOWN = {"head.nod": 25}
SHAME = {"head.nod": 30, "torso.pitch": 8, "arms.swing": (10, 10)}
GUARD = {"arms.swing": (80, 80), "arms.raise": (-30, -30), "torso.pitch": 10, "head.nod": 10}
CHEER = {"arms.swing": (165, 165), "arms.raise": (20, 20), "head.nod": -10}
KNEEL = {"torso.pitch": 35, "head.nod": 20, "arms.swing": (30, 30)}

CAST_MAP = {"lian5": "wz_lian5", "sera5": "wz_sera5", "lian": "wz_lian", "sera": "wz_sera", "elder": "wz_elder"}
for _i in range(8):
    CAST_MAP["k%d" % _i] = "wz_kid%d" % _i
    CAST_MAP["s%d" % _i] = "wz_st%d" % _i
for _i in range(6):
    CAST_MAP["a%d" % _i] = "wz_ad%d" % _i


def F(who, k):
    base = {"lian5": "lian", "lian": "lian", "sera5": "sera", "sera": "sera", "elder": "elder"}.get(who)
    if base is None:
        base = "kid" if who.startswith("k") else "adult"
    return "wz_%s_%s" % (base, k)


def fc(who, k, at="w0"):
    return face(who, F(who, k), at)


TOWER, PLAZA, YARD = "wz_tower", "wz_plaza", "wz_yard"
ORB = (0.0, -6.0, 2.7)                     # 받침 위 수정 구슬 (바닥 z)
KIDS = {"k0": (-3.6, 3.6), "k1": (-1.2, 3.9), "k2": (1.2, 3.9), "k3": (3.6, 3.6), "k4": (-2.4, 6.0), "k5": (2.4, 6.0)}
GRADES = {"k0": "wand_B", "k1": "wand_C", "k2": "wand_A", "k3": "wand_D", "k4": "wand_B", "k5": "wand_C"}


def kids(skip=(), faces=None, at=0):
    out = {}
    do = []
    for k, (x, y) in KIDS.items():
        if k in skip:
            continue
        out[k] = [x, y, 180 + x * 3]
        do.append(fc(k, (faces or {}).get(k, "neutral"), at))
    return out, do


def kplace(skip=(), extra=None):
    p, _ = kids(skip)
    p.update(extra or {})
    return p


def kfaces(f, skip=(), at="w0"):
    return [fc(k, f, at) for k in KIDS if k not in skip]


# 광장 사람들 (보스전): 학생 8명 + 어른 6명이 분수 앞에 반원
CROWD = {"s0": (-9, 6), "s1": (-6, 8), "s2": (-3, 9), "s3": (3, 9), "s4": (6, 8), "s5": (9, 6), "s6": (-12, 3),
         "s7": (12, 3), "a0": (-10, 11), "a1": (-5, 12), "a2": (5, 12), "a3": (10, 11), "a4": (-14, 8), "a5": (14, 8)}
CROWD_WAND = {"s0": "wand_A", "s1": "wand_B", "s2": "wand_C", "s3": "wand_B", "s4": "wand_A", "s5": "wand_D",
              "s6": "wand_C", "s7": "wand_B", "a0": "wand_A", "a1": "wand_S", "a2": "wand_B", "a3": "wand_A",
              "a4": "wand_C", "a5": "wand_D"}
BOSS = (0.0, -16.0)


def crowd(who=None, yaw=180):
    return {k: [x, y, yaw] for k, (x, y) in CROWD.items() if who is None or k in who}


def fallen(who=None, f="fear"):
    """쓰러진 사람들 (보스전 뒤): 제자리에 눕고, 옆에 지팡이."""
    do, props = [], []
    for k, (x, y) in CROWD.items():
        if who is not None and k not in who:
            continue
        yaw = 90 if x < 0 else -90
        do.append(lie(k, x, y, yaw, 0, f))
        props.append(P("fallen_" + CROWD_WAND[k][-1], x + (1.6 if x < 0 else -1.6), y - 1.2, 0.0, yaw=30 if x < 0 else -30))
    return do, props


def bolts(color, t0, t1, who, target=(0.0, -16.0, 11.0), n=None):
    """주문 빛줄기: 사람 손에서 보스 쪽으로 (자라났다가 사라짐)."""
    import math
    out = []
    for j, k in enumerate(who[:n]):
        x, y = CROWD[k]
        tx, ty, tz = target
        dx, dy, dz = tx - x, ty - (y - 1), tz - 3.2
        yaw = math.degrees(math.atan2(-dx, dy))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        L = math.sqrt(dx * dx + dy * dy + dz * dz) / 14.0
        s0 = t0 + 0.12 * j
        out.append(P(color, x, y - 1, 3.2, name="bolt%d" % j, show=s0, hide=t1,
                     path=[[s0, x, y - 1, yaw, 3.2, pitch, 0.05], [s0 + 0.35, x, y - 1, yaw, 3.2, pitch, L]]))
    return out


BEATS = [
    # 0 다섯 살이 되는 해 누구나 마법을: 해 질 녘 마을 부감, 떠 있는 등불, 탑과 학원
    B(PLAZA, {}, look="wz_dusk", props=[mk("town", 0, -20, 0, 70, 30)],
      shots=[sh(0, "prop:town", 1.0, "high", 0, world_az=True, el=22, move="push", amount=0.35)],
      sfx=[["s_chime", 0.4, 0.3]]),
    # 1 불, 얼음, 번개 그리고 지팡이: 광장의 어른 셋이 차례로 주문
    B(PLAZA, {"a0": [-5, 3, 0], "a1": [0, 2, 0], "a2": [5, 3, 0]}, look="wz_dusk",
      do=[hold("a0", "wand_A"), hold("a1", "wand_S"), hold("a2", "wand_B"), fc("a0", "determined"), fc("a1", "smile"),
          fc("a2", "determined"), pose("a0", CAST_UP, "w0", keep=True), pose("a1", CAST_UP, "w1", keep=True),
          pose("a2", CAST_UP, "w2", keep=True)],
      props=[P("bolt_fire", -5.2, 4.6, 4.0, show="w0", path=[["w0", -5.2, 4.6, 0, 4.0, 70, 0.05], [0.9, -5.2, 4.6, 0, 4.0, 70, 0.8]]),
             P("ice_burst", 0.0, 3.6, 6.2, show="w1", path=[["w1", 0, 3.6, 0, 6.2, 0, 0.2], [2.4, 0, 3.6, 30, 6.4, 0, 0.9]]),
             P("bolt_zap", 5.2, 4.6, 4.0, show="w2", path=[["w2", 5.2, 4.6, 0, 4.0, 70, 0.05], [2.6, 5.2, 4.6, 0, 4.0, 70, 0.8]])],
      shots=[sh(0, ["a0", "a1", "a2"], "wide", "chest", 0, el=6, move="push", amount=0.15)],
      sfx=[["s_spell", "w0", 0.5], ["s_ice", "w1", 0.45], ["s_spell", "w2", 0.5]]),
    # 2 다섯 살 아이들이 각인의 탑에 모였다: 지팡이 벽 아래 줄 선 아이들, 돌단 앞 원로
    B(TOWER, kplace(extra={"lian5": [5.4, 5.0, 200], "sera5": [-5.4, 5.0, 160], "elder": [3.0, -3.2, 0]}),
      do=kfaces("awe") + [fc("lian5", "awe"), fc("sera5", "smile"), fc("elder", "neutral"), pose("lian5", LOOK_UP, "w2")],
      props=[P("orb", *ORB), mk("hall", 0, -1, 0, 11, 8)],
      shots=[sh(0, "prop:hall", 1.0, "high", 30, world_az=True, el=22, fov=65, move="push", amount=0.15)],
      sfx=[["s_chime", "w5", 0.25]]),
    # 3 수정 구슬이 마법과 등급을 정해 준다: 구슬 클로즈업 (은은한 푸른빛)
    B(TOWER, {}, props=[P("orb", *ORB), mk("orbf", 0, -6, 2.4, 2.4, 2.4)],
      shots=[sh(0, "prop:orbf", 0.55, "chest", 0, world_az=True, el=8, move="push", amount=0.2)],
      fx=[spark(0.3, 0, -6, 3.5, n=3, area=1.0)]),
    # 4 등급에 맞는 지팡이가 벽에서 날아와 손에: 첫 아이(k2) 손으로 지팡이가 날아옴
    B(TOWER, {"k2": [0, -1.4, 180], "elder": [3.0, -3.2, 330]},
      do=[fc("k2", "awe"), pose("k2", REACH, 0, keep=True), hold("k2", "wand_A", "w4"), fc("k2", "smile", "w4"),
          fc("elder", "smile")],
      props=[P("orb", *ORB),
             P("wand_A", -9.8, -9.8, 6.0, name="flywand", hide="w4",
               path=[[0, -9.8, -9.8, 40, 6.0, 0, 1.0], ["w2", -6.0, -6.0, 200, 5.0, 0, 1.0], ["w4", -0.3, -2.4, 180, 2.4, 0, 1.0]])],
      shots=[sh(0, "k2", "medium", "chest", -40, el=8, move="push", amount=0.2)],
      sfx=[["whoosh", "w1", 0.45], ["s_chime", "w4", 0.35]]),
    # 5 다음, 세라핀: 원로가 부름
    B(TOWER, {"elder": [3.0, -3.2, 20], "sera5": [-4.0, 5.0, 160]},
      do=[fc("elder", "neutral"), walk("sera5", -0.6, -1.2, "w1"), fc("sera5", "smile")],
      props=[P("orb", *ORB)],
      shots=[sh(0, "elder", "close", "chest", 10, el=2), sh("w1", "sera5", "medium", "chest", 0, el=4, follow=True)]),
    # 6 태어날 때부터 천재라고 불린 아이: 세라핀 얼굴
    B(TOWER, {"sera5": [0, -1.4, 0]},
      do=[fc("sera5", "smug"), pose("sera5", {"head.nod": -8}, 0, keep=True)],
      shots=[sh(0, "sera5", "close", "chest", 0, el=2, move="push", amount=0.15)]),
    # 7 구슬이 하얗게 타올랐다. S등급: 흰 불꽃, 위에 S
    B(TOWER, kplace(extra={"sera5": [0, -1.4, 180]}),
      do=[pose("sera5", REACH, 0, keep=True), fc("sera5", "awe", "w2")] + kfaces("shock", at="w2"),
      props=[P("orb", *ORB, hide="w1"), P("orb_white", *ORB, show="w1"),
             P("glyph_S", 0, -6.2, 6.2, show="w3", path=[["w3", 0, -6.2, 0, 5.0, 0, 0.4], [3.4, 0, -6.2, 0, 6.2, 0, 1.5]])],
      shots=[sh(0, ["sera5", "prop:orb"], "medium", "chest", 160, world_az=True, el=6, fov=65)],
      sfx=[["s_chime", "w1", 0.5], ["s_riser", 0.0, 0.3]],
      fx=[spark("w1", 0, -6, 3.5, n=10, area=2.5)]),
    # 8 탑 꼭대기에서 얼음 왕관 지팡이가 내려왔다
    B(TOWER, kplace(extra={"sera5": [0, -1.4, 180]}),
      do=[fc("sera5", "awe"), pose("sera5", REACH, 0, keep=True), hold("sera5", "frost_crown", "w4"),
          fc("sera5", "smile", "w4")] + kfaces("awe"),
      props=[P("orb_white", *ORB),
             P("frost_crown", 0, -1.6, 30, name="crownfall", hide="w4",
               path=[[0, 0.2, -2.0, 180, 30.0, 0, 1.0], ["w3", 0.2, -2.0, 180, 6.0, 0, 1.0], ["w4", 0.2, -2.0, 180, 2.6, 0, 1.0]]), mk("crownf", 0, -1.6, 0, 4, 9)],
      shots=[sh(0, "prop:crownf", 1.0, "chest", 135, world_az=True, el=-10, fov=65)],
      fx=[spark("w2", 0, -2, 7, n=8, area=2.0)],
      sfx=[["s_chime", "w0", 0.4], ["s_chime", "w4", 0.4]]),
    # 9 다음, 리안: 리안이 줄에서 나옴
    B(TOWER, kplace(extra={"lian5": [5.5, 4.0, 200], "elder": [-3.5, -3.2, 340]}),
      do=[fc("elder", "neutral"), walk("lian5", 0.4, -1.2, "w1"), fc("lian5", "worried")] + kfaces("smug", at="w1"),
      props=[P("orb", *ORB)],
      shots=[sh(0, "lian5", "medium", "chest", 0, el=4, follow=True)],
      sfx=[["step_concrete", "w1", 0.2], ["step_concrete", "w2", 0.2]]),
    # 10 손을 올리자 구슬이 흐려졌다
    B(TOWER, {"lian5": [0, -1.4, 180]},
      do=[fc("lian5", "worried"), pose("lian5", REACH, "w1", keep=True), fc("lian5", "fear", "w3")],
      props=[P("orb", *ORB, hide="w3"), P("orb_grey", *ORB, show="w3")],
      shots=[sh(0, ["lian5", "prop:orb"], "medium", "chest", 160, world_az=True, el=6, fov=65, move="push", amount=0.15)],
      sfx=[["s_drone", "w3", 0.3]]),
    # 11 등급, F: 회색 구슬 위에 F
    B(TOWER, {"lian5": [0, -1.4, 180]},
      do=[fc("lian5", "shock"), pose("lian5", LOOK_UP, 0, keep=True)],
      props=[P("orb_grey", *ORB, name="orb"), P("glyph_F", 0, -6.2, 5.2, show=0.1,
                                     path=[[0.1, 0, -6.2, 0, 4.6, 0, 0.4], [1.0, 0, -6.2, 0, 5.4, 0, 1.4]])],
      shots=[sh(0, ["lian5", "prop:orb"], "medium", "chest", 160, world_az=True, el=8, fov=65)],
      sfx=[["ui_error", 0.1, 0.25]]),
    # 12 벽 맨 아래 먼지 구덩이에서 굴러 나온 건: 바닥을 굴러오는 나뭇가지
    B(TOWER, {"lian5": [0, -1.4, 160]},
      do=[fc("lian5", "worried"), pose("lian5", LOOK_DOWN, "w4", keep=True)],
      props=[P("orb_grey", *ORB),
             P("twig_wand", 10.0, -9.0, 0.1, name="rolltwig",
               path=[[0, 6.0, -6.5, 130, 0.1, 0, 1.0], ["w4", 1.2, -1.8, 100, 0.1, 0, 1.0]]),
             mk("floor", 2.6, -3.4, 0, 5, 2)],
      shots=[sh(0, "prop:floor", 1.0, "ground", 80, world_az=True, el=25, fov=60)],
      fx=[["dust", "w1", dict(pos=[9.0, -8.0, 0.2], n=6)]],
      sfx=[["wood_knock", "w1", 0.3], ["wood_knock", "w3", 0.25]]),
    # 13 지팡이도 아닌 마른 나뭇가지였다: 리안이 집어 든 나뭇가지, 실망
    B(TOWER, {"lian5": [0, -1.4, 0]},
      do=[hold("lian5", "twig_wand"), fc("lian5", "calm_sad"), pose("lian5", LOOK_DOWN, "w2", keep=True)],
      shots=[sh(0, "lian5", "close", "chest", 20, el=4, move="push", amount=0.15)]),
    # 14 저거 땔감 아니야? (놀리는 아이)
    B(TOWER, kplace(),
      do=[fc("k1", "smug"), pose("k1", POINT_LAUGH, 0, keep=True)] + kfaces("smug", skip=("k1",)),
      shots=[sh(0, "k1", "medium", "chest", 35, el=4, fov=60)]),
    # 15 탑 안이 웃음소리로 가득: 웃는 아이들, 고개 숙인 리안
    B(TOWER, kplace(extra={"lian5": [0, -1.4, 0], "elder": [3.0, -3.2, 20]}),
      do=[hold("lian5", "twig_wand"), fc("lian5", "ashamed"), pose("lian5", SHAME, 0, keep=True)] + kfaces("laugh") +
         [pose(k, LAUGH, 0, keep=True) for k in ("k0", "k1", "k4")] + [fc("elder", "worried")],
      shots=[sh(0, "lian5", "medium", "chest", -50, el=8, fov=60, move="push", amount=0.1)],
      sfx=[["s_drone", 0.0, 0.2]]),
    # 16 땔감 리안이라고 불렀다: 해 질 녘 광장, 수군거리는 어른들 사이를 걷는 리안
    B(PLAZA, {"lian5": [-9, 6, -90], "a0": [-4, 2, 0], "a1": [-6, 2.5, 0], "a2": [4, 10, 180], "a3": [7, 9.5, 180]}, look="wz_dusk",
      do=[walk("lian5", 9, 6, "w0"), hold("lian5", "twig_wand", 0), fc("lian5", "ashamed"), pose("a0", WHISPER, 0, keep=True),
          fc("a0", "smug"), fc("a1", "laugh"), fc("a2", "smug"), pose("a3", POINT_LAUGH, "w2", keep=True), fc("a3", "laugh")],
      shots=[sh(0, "lian5", "medium", "chest", 0, el=6, follow=True)],
      sfx=[["step_concrete", 0.4, 0.2], ["step_concrete", 1.0, 0.2], ["step_concrete", 1.6, 0.2]]),
    # 17 몇 년이 지나도 불꽃 마법을 쓰면 연기가 났다: 버려진 연습장, 허수아비 앞
    B(YARD, {"lian5": [-3, 0, 180]}, look="wz_dusk",
      do=[hold("lian5", "twig_wand"), fc("lian5", "determined"), pose("lian5", CAST, "w5", keep=True), fc("lian5", "ashamed", "w7")],
      props=[P("smoke_puff", -3.3, -2.2, 3.0, show="w6", path=[["w6", -3.3, -2.2, 0, 3.0, 0, 0.4], [9, -3.3, -2.6, 0, 3.8, 0, 1.6]])],
      shots=[sh(0, "lian5", "medium", "chest", 30, el=6)],
      sfx=[["s_spell", "w5", 0.3], ["s_dark", "w6", 0.15]]),
    # 18 물 마법을 쓰면 낙엽이 떨어졌다 (열다섯 살 리안)
    B(YARD, {"lian": [-3, 0, 180]},
      do=[hold("lian", "twig_wand"), fc("lian", "grit"), pose("lian", CAST, "w1", keep=True), fc("lian", "wry", "w3")],
      props=[P("leaves_fall", -3.2, -2.4, 4.5, show="w2", path=[["w2", -3.2, -2.4, 0, 4.5, 0, 1.0], [9, -3.2, -2.4, 40, 0.5, 0, 1.0]])],
      shots=[sh(0, "lian", "medium", "chest", -25, el=6)],
      sfx=[["s_spell", "w1", 0.3]]),
    # 19 십 년 동안 매일 밤 버려진 연습장에서 혼자 휘둘렀다 (달밤, 와이드)
    B(YARD, {"lian": [-2, 1, 200]},
      do=[hold("lian", "twig_wand"), fc("lian", "determined"), pose("lian", SWING, "w2"), pose("lian", SWING2, "w4"),
          pose("lian", SWING, "w6"), pose("lian", SWING2, "w8")],
      shots=[sh(0, "lian", "wide", "chest", 150, el=10, move="pull", amount=0.3)],
      sfx=[["whoosh", "w2", 0.25], ["whoosh", "w4", 0.25], ["whoosh", "w6", 0.25]]),
    # 20 그걸로는 아무것도 못 지켜 (세라핀이 무너진 담 위에서)
    B(YARD, {"lian": [-2, 1, 20], "sera": [3, 6, 210]},
      do=[hold("sera", "frost_crown"), fc("sera", "cold"), hold("lian", "twig_wand"), fc("lian", "worried")],
      shots=[sh(0, "sera", "medium", "chest", 0, el=4), sh("w2", ["sera", "lian"], "wide", "chest", -70, el=4)]),
    # 21 알아. 그래도 놓기 싫어 (리안이 지팡이를 꽉)
    B(YARD, {"lian": [-2, 1, 20], "sera": [3, 6, 210]},
      do=[hold("lian", "twig_wand"), fc("lian", "determined"), hold("sera", "frost_crown"), fc("sera", "cold", "w2")],
      shots=[sh(0, "lian", "close", "chest", 0, el=2, move="push", amount=0.1)]),
    # 22 십 년 동안 그 잎이 한 번도 떨어진 적이 없다: 돌기둥 위 나뭇가지, 주위로 떨어지는 낙엽
    B(YARD, {}, props=[P("twig_wand", 13.4, 0.6, 1.47, yaw=-150),
                       P("leaves_fall", 12.0, 1.0, 5.0, path=[[0, 12.0, 1.0, 0, 6.0, 0, 1.2], [9, 12.0, 1.0, 50, 1.5, 0, 1.2]]),
                       P("leaves_fall", 14.0, 3.0, 6.0, path=[[0, 14.0, 3.0, 0, 7.0, 0, 1.0], [9, 14.2, 3.2, -40, 1.6, 0, 1.0]]),
                       mk("twig", 13.7, 0.1, 1.45, 2.6, 1.0)],
      shots=[sh(0, "prop:twig", 0.8, "chest", 30, world_az=True, el=35, move="push", amount=0.2)],
      sfx=[["s_chime", "w7", 0.2]]),
    # 23 열다섯 살이 된 해의 어느 밤, 달에 금이 갔다
    B(PLAZA, {"lian": [0, 8, 0]}, look="wz_doom_nm",
      do=[fc("lian", "shock", "w6"), pose("lian", LOOK_UP, "w5", keep=True)],
      props=[P("moon_full", -60, -300, 150, scale=2.2, hide="w8"),
             P("moon_crackline", -60, -277.6, 150, show="w6", hide="w8",
               path=[["w6", -60, -277.6, 0, 150, 0, 0.3], ["w8", -60, -277.6, 0, 150, 0, 2.2]]),
             P("moon_half_L", -60, -300, 150, show="w8", path=[["w8", -60, -300, 0, 150, 0, 2.2], ["w9+0.6", -69, -300, 0, 148, 0, 2.2]]),
             P("moon_half_R", -60, -300, 150, show="w8", path=[["w8", -60, -300, 0, 150, 0, 2.2], ["w9+0.6", -51, -300, 0, 152, 0, 2.2]]),
             P("moon_rift", -60, -301, 150, show="w8",
               path=[["w8", -60, -301, 0, 150, 0, 0.5], ["w9+0.6", -60, -301, 0, 150, 0, 2.2]]),
             mk("moon", -60, -300, 128, 50, 44)],
      shots=[sh(0, "prop:moon", 0.45, "chest", 0, world_az=True, el=0, move="push", amount=0.25)],
      sfx=[["s_crack", "w6", 0.6], ["s_dark", "w8", 0.7], ["s_drone", "w5", 0.4]]),
    # 24 그 틈으로 밤하늘 같은 망토가 흘러내렸다: 갈라진 달 틈에서 나와 광장으로 내려오는 노크투른
    B(PLAZA, {"lian": [2, 8, 180], "s0": [-6, 9, 180], "s1": [-3, 10, 180], "a1": [5, 11, 180]}, look="wz_doom_nm",
      do=[fc("lian", "fear"), fc("s0", "terror"), fc("s1", "fear"), fc("a1", "terror")] +
         [pose(k, LOOK_UP, 0, keep=True) for k in ("lian", "s0", "s1", "a1")],
      turkeys=[dict(id="noc", at=[0, -126, 0], style="nocturn:float", scale=1.6, speed=60, hover=0.25,
                    walk=[[0.3, BOSS[0], BOSS[1]]], z_keys=[[0, 58], [0.3, 58], ["w4", 3]], scale_keys=[[0, 0.1], ["w4", 1.0]])],
      props=[P("moon_half_L", -9, -130, 62, scale=2.0), P("moon_half_R", 9, -130, 62, scale=2.0),
             P("moon_rift", 0, -131, 62, scale=2.0), mk("sky", 0, -60, 36, 30, 50), mk("land", 0, -16, 2, 22, 22)],
      shots=[sh(0, "prop:sky", 1.0, "chest", 0, world_az=True, el=-4), sh("w3", "prop:land", 1.0, "chest", 0, world_az=True, el=8)],
      sfx=[["s_dark", 0.0, 0.7], ["s_drone", 1.0, 0.5]]),
    # 25 마법의 냄새가 나는구나 (가면 클로즈업)
    B(PLAZA, {}, look="wz_doom", turkeys=[noc(BOSS[0], BOSS[1], "float", z=3)],
      props=[mk("mask", 0, -15.1, 13.6, 6, 5)],
      shots=[sh(0, "prop:mask", 1.0, "chest", 0, world_az=True, el=-4, move="push", amount=0.2)]),
    # 26 망각의 군주 노크투른: 광장 위 보스 와이드, 흩어지는 사람들
    B(PLAZA, crowd(), look="wz_doom", turkeys=[noc(BOSS[0], BOSS[1], "float", z=3)],
      do=[fc(k, "terror") for k in CROWD] + [walk(k, x * 1.4, y + 6, "w2") for k, (x, y) in list(CROWD.items())[8:]],
      props=[mk("all", 0, -8, 0, 40, 26)],
      shots=[sh(0, "prop:all", 1.0, "chest", 0, world_az=True, el=8, move="pull", amount=0.2)],
      sfx=[["s_drone", 0.0, 0.5]]),
    # 27 전원, 공격! (열다섯 살 세라핀)
    B(PLAZA, dict(crowd(["s0", "s1", "s2", "s3", "s4", "s5"]), sera=[0, 5, 180]), look="wz_doom",
      do=[hold("sera", "frost_crown"), fc("sera", "scream"), pose("sera", CAST_UP, "w0", keep=True)] +
         [hold(k, CROWD_WAND[k]) for k in ("s0", "s1", "s2", "s3", "s4", "s5")] + [fc(k, "determined") for k in ("s0", "s1", "s2", "s3", "s4", "s5")],
      turkeys=[noc(BOSS[0], BOSS[1], "float", z=3)],
      shots=[sh(0, "sera", "medium", "chest", 0, el=2, move="push", amount=0.15)]),
    # 28 수백 개의 주문이 한꺼번에: 빛줄기가 보스에게
    B(PLAZA, dict(crowd(), sera=[0, 5, 180]), look="wz_doom",
      do=[hold("sera", "frost_crown"), pose("sera", CAST_UP, 0, keep=True), fc("sera", "grit")] +
         [hold(k, CROWD_WAND[k]) for k in CROWD] + [pose(k, CAST_UP, 0.2, keep=True) for k in CROWD] +
         [fc(k, "determined") for k in CROWD],
      turkeys=[noc(BOSS[0], BOSS[1], "float", z=3)],
      props=bolts("bolt_fire", 0.1, 99, ["s0", "s3", "a1", "s6"]) + bolts("bolt_ice", 0.3, 99, ["s1", "s4", "a2", "s7"]) +
            bolts("bolt_zap", 0.5, 99, ["s2", "s5", "a0", "a3"]) +
            [P("bolt_ice", 0, 4, 3.4, name="serabolt", show=0.2,
               path=[[0.2, 0, 4, 180, 3.4, 30, 0.05], [0.6, 0, 4, 180, 3.4, 30, 1.95]]), mk("all", 0, -8, 4, 14, 18)],
      shots=[sh(0, "prop:all", 1.0, "chest", 35, world_az=True, el=8)],
      sfx=[["s_spell", 0.1, 0.5], ["s_spell", 0.4, 0.5], ["s_spell", 0.7, 0.5], ["s_boom", "w3", 0.5]]),
    # 29 그 빛들이 전부 놈의 손바닥으로 빨려 들어갔다
    B(PLAZA, {}, look="wz_doom", turkeys=[noc(BOSS[0], BOSS[1], "absorb", z=3)],
      props=[mk("boss", 0, -16, 4, 12, 18),
             P("bolt_purple", 0, -4, 6, name="in1", path=[[0, 0, -4, 180, 6, 20, 1.2], ["w5", 0, -14, 180, 10, 20, 0.1]], hide="w5"),
             P("bolt_purple", -6, -6, 5, name="in2", path=[[0, -6, -6, 200, 5, 25, 1.0], ["w5", -2, -15, 200, 10, 25, 0.1]], hide="w5"),
             P("bolt_purple", 6, -6, 5, name="in3", path=[[0, 6, -6, 160, 5, 25, 1.0], ["w5", 2, -15, 160, 10, 25, 0.1]], hide="w5")],
      shots=[sh(0, "prop:boss", 1.0, "chest", 0, world_az=True, el=4, move="push", amount=0.2)],
      sfx=[["s_dark", "w2", 0.6]]),
    # 30 돌려주마
    B(PLAZA, {}, look="wz_doom", turkeys=[noc(BOSS[0], BOSS[1], "grip", z=3)],
      props=[mk("mask", 0, -15.1, 12.5, 10, 8)],
      shots=[sh(0, "prop:mask", 1.0, "chest", 0, world_az=True, el=-6, move="push", amount=0.3)],
      sfx=[["s_dark", 0.0, 0.4]]),
    # 31 세라핀이 자기 얼음에 맞아 날아갔다
    B(PLAZA, {"sera": [0, 5, 180]}, look="wz_doom",
      do=[hold("sera", "frost_crown", 0, "w2"), fc("sera", "shock"), fc("sera", "terror", "w1"),
          dict(who="sera", do="fall_back", at="w1")],
      turkeys=[noc(BOSS[0], BOSS[1], "grip", z=3)],
      props=[P("bolt_ice", 0, -14, 10, name="back", show=0.0, hide="w1",
               path=[[0, 0, -14, 0, 10, -22, 0.1], ["w1", 0, -14, 0, 10, -22, 1.3]]),
             P("ice_burst", 0, 4.5, 2.5, show="w1", path=[["w1", 0, 4.5, 0, 2.5, 0, 0.3], [9, 0, 6, 40, 2.5, 0, 1.0]]),
             mk("hit", 0, 8, 0, 10, 6)],
      shots=[sh(0, "prop:hit", 1.0, "chest", 70, world_az=True, el=10)],
      sfx=[["s_ice", "w1", 0.7], ["bodyfall", "w3", 0.5]]),
    # 32 서리왕관이 두 동강 났다
    B(PLAZA, {}, look="wz_doom",
      props=[P("frost_crown_broken", 0.5, 9.0, 0.15, yaw=70), P("frost_crown_broken", -0.8, 10.0, 0.15, yaw=-140),
             mk("crown", 0, 9.5, 0, 3.5, 1.2)],
      shots=[sh(0, "prop:crown", 0.8, "high", 20, world_az=True, el=45, move="push", amount=0.2)],
      sfx=[["s_shatter", 0.2, 0.4]]),
    # 33 모두가 쓰러졌다. 서 있는 건 꼴찌인 나 하나: 쓰러진 사람들 사이에 홀로 선 리안
    B(PLAZA, dict(crowd(), lian=[0, 7, 180], sera=[1.5, 12, 0]), look="wz_doom",
      do=fallen()[0] + [lie("sera", 1.5, 12, 0, 0, "fear"), hold("lian", "twig_wand"), fc("lian", "fear"),
                        fc("lian", "grit", "w9")],
      turkeys=[noc(BOSS[0], BOSS[1], "float", z=3)],
      props=fallen()[1],
      shots=[sh(0, "lian", "wide", "high", 180, el=30, move="pull", amount=0.35)],
      sfx=[["s_drone", 0.0, 0.4]]),
    # 34 그건, 뭐지? (보스가 고개를 기울임)
    B(PLAZA, {"lian": [0, 7, 180]}, look="wz_doom", turkeys=[noc(BOSS[0], BOSS[1], "float", z=3, yaw=8)],
      do=[hold("lian", "twig_wand"), fc("lian", "fear")],
      props=[mk("mask", 0, -15.1, 13.4, 7, 6)],
      shots=[sh(0, "prop:mask", 1.0, "chest", 0, world_az=True, el=-8)]),
    # 35 왜 그게 아직 남아 있는 거냐 (리안 어깨 너머 보스)
    B(PLAZA, {"lian": [0, 7, 180]}, look="wz_doom", turkeys=[noc(BOSS[0], BOSS[1], "grip", z=3)],
      do=[hold("lian", "twig_wand"), pose("lian", GUARD, 0, keep=True), fc("lian", "grit")],
      props=[mk("ots", 0, -6, 2, 14, 16)],
      shots=[sh(0, "lian", "medium", "ground", 180, el=-12, fov=65, move="push", amount=0.15)]),
    # 36 나뭇가지의 껍질이 갈라졌다
    B(PLAZA, {"lian": [0, 7, 180]}, look="wz_doom", turkeys=[noc(BOSS[0], BOSS[1], "float", z=3)],
      do=[hold("lian", "twig_wand", 0, "w3"), hold("lian", "origin_wand", "w3"), pose("lian", CAST, 0, keep=True),
          fc("lian", "awe")],
      props=[P("bark_chips", 0.6, 4.6, 3.0, show="w2", path=[["w2", 0.6, 4.6, 0, 3.0, 0, 1.0], [9, 0.6, 4.6, 30, 0.2, 0, 1.0]])],
      shots=[sh(0, "lian", "close", "chest", 30, el=0, move="push", amount=0.2)],
      fx=[spark("w2", 0.6, 4.2, 3.2, n=6, area=0.8, color="#ffd56a")],
      sfx=[["s_crack", "w2", 0.6]]),
    # 37 시든 잎이 금빛으로 피어났다
    B(PLAZA, {"lian": [0, 7, 180]}, look="wz_doom", turkeys=[noc(BOSS[0], BOSS[1], "float", z=3)],
      do=[hold("lian", "origin_wand"), pose("lian", CAST_UP, 0, keep=True), fc("lian", "awe")],
      props=[P("gold_burst", 0, 4.0, 7.0, show="w1", path=[["w1", 0, 4.0, 0, 7.0, 0, 0.1], [9, 0, 4.0, 60, 7.0, 0, 0.8]])],
      shots=[sh(0, "lian", "medium", "ground", 20, el=-20, move="push", amount=0.15)],
      fx=[spark("w1", 0, 4.6, 7.0, n=12, area=2.0, color="#ffd56a")],
      sfx=[["s_bloom", "w1", 0.6]]),
    # 38 탑의 수정 구슬이 깨지고 하늘에 처음 보는 등급, 태초: (코르소) 탑 안 구슬이 스스로 깨지고, 그 위로 태초 글자가 떠오름
    B(TOWER, {},
      props=[P("orb_white", *ORB, hide="w5"),
             P("orb_shards", *ORB, show="w5", path=[["w5", ORB[0], ORB[1], 0, ORB[2], 0, 1.0], ["w7", ORB[0], ORB[1], 40, ORB[2], 0, 2.6]], hide="w8"),
             P("glyph_taecho", 0, -6.2, 5.0, show="w7", path=[["w7", 0, -6.2, 180, 4.6, 0, 0.08], [9, 0, -6.2, 180, 6.4, 0, 0.3]]),
             mk("orbup", 0, -6, 2.6, 6.0, 6.5)],
      shots=[sh(0, "prop:orbup", 1.0, "chest", 0, world_az=True, el=6, fov=60, move="pull", amount=0.15)],
      fx=[spark("w5", 0, -6, 3.4, n=14, area=2.0, color="#ffd56a"), spark("w7", 0, -6.2, 5.6, n=10, area=3.0, color="#ffd56a")],
      sfx=[["s_shatter", "w5", 0.6], ["s_riser", "w6", 0.5], ["s_boom", "w9", 0.4]]),
    # 39 쓰러진 사람들의 지팡이가 일제히 내 쪽으로 고개를 숙였다
    B(PLAZA, dict(crowd(), lian=[0, 7, 180]), look="wz_doom",
      do=fallen()[0] + [hold("lian", "origin_wand"), fc("lian", "awe")],
      props=[P("fallen_" + CROWD_WAND[k][-1], x + (1.6 if x < 0 else -1.6), y - 1.2, 0.0,
               path=[[0, x + (1.6 if x < 0 else -1.6), y - 1.2, 30 if x < 0 else -30, 0.0, 0, 1.0],
                     ["w3", x + (1.6 if x < 0 else -1.6), y - 1.2, 30 if x < 0 else -30, 1.2, 50, 1.0],
                     ["w6", x + (1.6 if x < 0 else -1.6), y - 1.2,
                      __import__("math").degrees(__import__("math").atan2(-(0 - x), 7 - y)), 1.2, -25, 1.0]])
             for k, (x, y) in CROWD.items()] + [mk("all", 0, 7, 0, 30, 14)],
      shots=[sh(0, "prop:all", 1.0, "high", 0, world_az=True, el=35, move="push", amount=0.2)],
      sfx=[["s_chime", "w3", 0.4]]),
    # 40 모든 지팡이의 뿌리, 태초의 지팡이: 리안 주위를 도는 금빛 기호 고리
    B(PLAZA, {"lian": [0, 7, 180]}, look="wz_doom",
      do=[hold("lian", "origin_wand"), pose("lian", CAST, 0, keep=True), fc("lian", "determined")],
      props=[P("rune_circle", 0, 7, 0.3, path=[[0, 0, 7, 0, 0.3, 0, 1.0], [9, 0, 7, 400, 0.3, 0, 1.3]]),
             P("rune_circle", 0, 7, 3.0, name="ring2", path=[[0, 0, 7, 0, 3.0, 0, 0.6], [9, 0, 7, -400, 3.0, 0, 0.7]])],
      shots=[sh(0, "lian", "medium", "chest", -30, el=10, move="pull", amount=0.2)],
      fx=[spark(0.4, 0, 7, 2.0, n=8, area=3.0, color="#ffd56a")],
      sfx=[["s_riser", 0.0, 0.3]]),
    # 41 다 돌려줘: 금빛 빛줄기가 보스를 꿰뚫고 흩어짐
    B(PLAZA, {"lian": [0, 7, 180]}, look="wz_doom",
      do=[hold("lian", "origin_wand"), pose("lian", CAST, 0, keep=True), fc("lian", "grit")],
      turkeys=[noc(BOSS[0], BOSS[1], "break", z=3, scale_keys=[[0.5, 1.0], [1.35, 0.05]])],
      props=[P("bolt_gold", 0, 5.5, 3.6, show=0.05, path=[[0.05, 0, 5.5, 180, 3.6, 27, 0.1], [0.4, 0, 5.5, 180, 3.6, 27, 1.1]]),
             P("gold_burst", 0, -16, 11, show=0.45, path=[[0.45, 0, -16, 0, 11, 0, 0.6], [1.4, 0, -16, 60, 12, 0, 2.8]])],
      shots=[sh(0, "lian", "medium", "ground", 180, el=-10, fov=70)],
      sfx=[["s_spell", 0.05, 0.6], ["s_boom", 0.45, 0.8], ["s_bloom", 0.5, 0.5]]),
    # 42 하늘의 금이 닫히고 꺼졌던 등불이 다시 켜졌다
    B(PLAZA, dict(crowd(["s0", "s1", "a1", "a2"]), lian=[0, 7, 0]), look="wz_night",
      do=[hold("lian", "origin_wand"), fc("lian", "calm_sad")] + [fc(k, "awe") for k in ("s0", "s1", "a1", "a2")] +
         [pose(k, LOOK_UP, 0, keep=True) for k in ("lian", "s0", "s1", "a1", "a2")],
      props=[mk("town", 0, -20, 4, 60, 30)],
      shots=[sh(0, "prop:town", 1.0, "chest", 0, world_az=True, el=10, move="push", amount=0.2)],
      fx=[spark(0.5, -8, -10, 10, n=4, area=8, color="#ffd56a"), spark(1.5, 8, -14, 12, n=4, area=8, color="#ffd56a")],
      sfx=[["s_chime", 0.3, 0.3], ["s_chime", 1.6, 0.3]]),
    # 43 두 동강 났던 서리왕관도 원래대로 붙었다 (세라핀이 일어나 앉음)
    B(PLAZA, {"sera": [1.5, 11, 160]}, look="wz_night",
      do=[dict(who="sera", do="sit", on="floor", at=0), fc("sera", "awe"), hold("sera", "frost_crown", "w2")],
      props=[P("frost_crown_broken", 2.0, 9.6, 0.15, yaw=70, hide="w2"), P("frost_crown_broken", 0.8, 10.0, 0.15, yaw=-140, hide="w2")],
      shots=[sh(0, "sera", "medium", "chest", 0, el=8, move="push", amount=0.15)],
      fx=[spark("w2", 1.8, 9.8, 2.0, n=8, area=1.2, color="#bfeaff")],
      sfx=[["s_chime", "w2", 0.4]]),
    # 44 ...꼴찌라며. (세라핀 미소, 리안 멋쩍게)
    B(PLAZA, {"sera": [1.5, 10, 160], "lian": [-1.0, 5.5, 340]}, look="wz_night",
      do=[hold("sera", "frost_crown"), fc("sera", "wry"), hold("lian", "origin_wand"), fc("lian", "wry", "w1")],
      shots=[sh(0, "sera", "close", "chest", 0, el=2), sh("w1", ["sera", "lian"], "medium", "chest", 80, el=4)]),
    # 45 다음 날부터 태초의 마법사: 새벽 광장, 리안을 둘러싼 사람들
    B(PLAZA, dict(crowd(yaw=180), lian=[0, 0, 0], sera=[3, 2, 340]), look="wz_dawn",
      do=[hold("lian", "origin_wand"), fc("lian", "smile"), hold("sera", "frost_crown"), fc("sera", "smile")] +
         [dict(who=k, do="turn", yaw=180 + (-25 if x > 0 else 25), at=0) for k, (x, y) in CROWD.items()] +
         [fc(k, "smile") for k in CROWD] + [pose(k, CHEER, "w4", keep=True) for k in ("s1", "s4", "a0", "a3")],
      props=[mk("all", 0, 4, 0, 34, 16)],
      shots=[sh(0, "lian", "medium", "chest", 0, el=4), sh("w5", "prop:all", 1.0, "high", 0, world_az=True, el=30,
                                                            move="pull", amount=0.3)],
      sfx=[["bird", 0.5, 0.25], ["s_chime", "w9", 0.3]]),
]
assert len(BEATS) == len(LINES), (len(BEATS), len(LINES))

MUSIC_DIR = "/mnt/project-files/10편_F급_지팡이가_태초의_지팡이였다/music/"
# 10편부터: 장면마다 곡을 바꿈 (모두 CC0). (시작 줄, 파일, 곡 안 시작 초, 음량 dB)
MUSIC = [(0, "1_수여식_epic_mystical.wav", 0.0, 0.0),
         (11, "2_땔감_pizzicato.wav", 0.0, -2.0),
         (19, "3_연습장_harp_strings.wav", 0.0, 0.0),
         (23, "4_보스_epic_tension.wav", 0.0, 0.0),
         (36, "5_각성_epic_brass.wav", 0.0, 4.0),
         (42, "6_엔딩_hopeful_strings.wav", 0.0, 0.0)]


def fx_voice(x, spk):
    """노크투른: 0.86배로 낮추고 메아리 2번. 놀리는 아이: 1.08배 높임."""
    def rate(y, r):
        n = int(len(y) / r)
        return np.interp(np.linspace(0, len(y) - 1, n), np.arange(len(y)), y).astype(np.float32)
    if spk == "kid":
        return rate(x, 1.08)
    if spk != "noc":
        return x
    y = rate(x, 0.86)
    out = np.zeros(len(y) + int(0.9 * SR), np.float32)
    out[:len(y)] += y
    for d, g in ((0.18, 0.35), (0.4, 0.18)):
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
    name = sys.argv[3] if len(sys.argv) > 3 else "origin_wand"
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
    # 말끝 꼬리(0.35초)는 쉬는 틈으로 넘기고, 타이밍은 원래 줄 길이(slots.json)로 고정 -> 이미 렌더한 화면과 그대로 맞음
    sp = os.path.join(vdir, "slots.json")
    slots = json.load(open(sp)) if os.path.exists(sp) else None
    tl = [len(fx_voice(np.zeros(int(slots[i] * 44100 * SR / 44100), np.float32), L["spk"])) if slots else len(wavs[i])
                        for i, L in enumerate(LINES)]
    speech = sum(tl) / SR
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
        d = tl[i] / SR
        if L["spk"] == "noc":
            d -= 0.9                                       # 메아리 꼬리는 자막 길이에서 뺌
        ws = L["tts"].split()
        lens = np.array([len(x) + 1.0 for x in ws])
        edges = np.concatenate([[0], np.cumsum(lens)]) / lens.sum() * d
        for k, x in enumerate(ws):
            words.append(x)
            times.append([round(t + edges[k], 3), round(t + edges[k + 1], 3)])
        subs.append(dict(i=i, t0=round(t, 3), t1=round(t + d, 3), text=L.get("cap", L["tts"]), spk=L["spk"]))
        t += tl[i] / SR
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
