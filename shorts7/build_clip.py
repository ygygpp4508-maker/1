# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (7편): "우리 마을은 1000년째 모래시계 안에 있다".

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



# ------------------------------------------------------------------ 7편 동작 / 소품 도우미
RAISE = {"rarm.swing": 150, "rarm.raise": -6, "head.nod": -10}
POINT_UP = {"rarm.swing": 170, "rarm.raise": -4, "head.nod": -25}
LOOK_UP = {"head.nod": -28}
WIDE = {"arms.raise": (82, 82), "arms.swing": (8, 8), "torso.pitch": -3}
REACH = {"arms.swing": (150, 150), "arms.raise": (-10, -10), "head.nod": -18}
HEAD_HOLD = {"arms.swing": (160, 160), "arms.raise": (40, 40), "head.nod": 10}
TOUCH = {"rarm.swing": 95, "rarm.raise": 8, "head.nod": 5}
THROW = {"rarm.swing": 70, "rarm.raise": 15, "torso.pitch": 12, "head.nod": 15}
HUG_POT = {"arms.swing": (75, 75), "arms.raise": (-25, -25), "torso.pitch": 10}
SWIM = {"arms.swing": (130, 60), "arms.raise": (30, 10), "torso.pitch": 25}
BELL = {"rarm.swing": 120, "rarm.raise": 20}
STAFF_UP = {"rarm.swing": 165, "rarm.raise": 5, "head.nod": -12}

CAST = {"doyun": "sd_doyun", "seah": "sd_seah", "grandma": "sd_grandma", "keeper": "sd_keeper",
        "guard1": "sd_guard", "guard2": "sd_guard"}
POOL = ["sd_villager%d" % i for i in range(8)]
FALL = [0.0, -30.0]          # 모래 줄기가 떨어지는 곳 (sand_village)


def mk(name, x, y, z, w, h):
    """보이지 않는 틀잡이 상자 (sets.py sand7_marker): 큰 구도를 잡을 때 카메라가 겨누는 곳."""
    return dict(name=name, pos=[x, y, z], size=[w, w, h], color="none")


def P(prop, x, y, z=0.0, **kw):
    d = dict(prop=prop, name=kw.pop("name", prop), pos=[x, y, z])
    d.update(kw)
    return d


VILLAGERS = [(-8, -4, 15), (-4, -6, 5), (4, -6, -5), (8, -4, -15), (-12, 0, 30), (12, 0, -30), (-6, -10, 10),
             (6, -10, -10)]

BEATS = [
    # 0 우리 마을 하늘에서는 매일 모래가 내린다: 극단 앙각, 하늘 목에서 떨어지는 모래 줄기
    B("sand_village", {}, props=[mk("sky", FALL[0], FALL[1], 0, 4, 110)],
      shots=[sh(0, "prop:sky", 0.95, "ground", 0, el=-8, fov=62, move="pull", amount=0.2)],
      sfx=[["s_riser", 0.0, 0.25]], look="sand_night"),
    # 1 천 년 동안: 줄기 따라 내려와 모래 더미에 닿음 (튀는 알갱이)
    B("sand_village", {}, props=[mk("pile", FALL[0], FALL[1], 0, 14, 10)],
      shots=[sh(0, "prop:pile", 0.7, "chest", 0, move="push", amount=0.35)],
      fx=[["dust", "w3", {"pos": [0, -30, 7], "n": 10, "area": 3.0}]], look="sand_night"),
    # 2 모래골, 하늘은 둥근 유리: 수직 부감 (마을 전체)
    B("sand_village", {}, props=[mk("town", 0, -26, 0, 90, 4)],
      shots=[sh(0, "prop:town", 0.55, "top", 0, el=89, fov=85, move="push", amount=0.12, roll=0.15)],
      look="sand_night_top"),
    # 3 모래가 다 떨어지는 날 세상이 뒤집힌다: 기울어지는 마을 (카메라 롤)
    B("sand_village", {}, props=[mk("town", 0, -20, 0, 90, 20)],
      shots=[sh(0, "prop:town", 0.6, "high", 0, roll=1.2, move="pull", amount=0.25)],
      sfx=[["metal_heavy", "w4", 0.4], ["whoosh", "w4", 0.5]], look="sand_night"),
    # 4 뒤집힘날: 기념비 '제 999번째 뒤집힘' 인서트
    B("sand_village", {}, props=[mk("stone", -9, -12, 1.2, 4.4, 4.8)],
      shots=[sh(0, "prop:stone", 0.75, "chest", -12, move="push", amount=0.2)],
      sfx=[["wood_knock", "w1", 0.3]]),
    # 5 기둥에 몸을 묶어야 한다, 튼튼한 기둥은 세금 낸 집에만: 부잣집 돌기둥 vs 가난한 집 나무기둥
    B("adobe_in", {"rich": [-5, -1, 20], "poor": [5, -1, -20]},
      do=[face("rich", "smug"), face("poor", "worried"), pose("poor", HUG_POT, "w6")],
      props=[P("pillar_rich", -5, -2.4), P("pillar_poor", 5, -2.2)],
      shots=[sh(0, "rich", "medium", "chest", 15), sh("w6", "poor", "medium", "chest", -15)],
      sfx=[["metal", "w3", 0.3], ["cloth", "w9", 0.3]]),
    # 6 내 이름은 도윤: 아침, 흙집 지붕 아래 (마을 광장)
    B("sand_village", {"doyun": [0, 6, 0]},
      do=[face("doyun", "happy"), pose("doyun", LOOK_UP, "w6", "sus")],
      extra=[crowd(VILLAGERS[:4], POOL, faces=("neutral", "happy", "talk"))],
      shots=[sh(0, "doyun", "medium", "chest", 15, move="push"), sh("w6", "doyun", "medium", "ground", -10)],
      look="sand_day"),
    # 7 할머니: 하늘 끝 유리는 절대 만지지 마라
    B("adobe_in", {"grandma": [-3, -4, 20], "doyun": [3, 0, -150]},
      do=[pose("grandma", {"rarm.swing": 90, "rarm.raise": 30}, "w1", "angry"), face("doyun", "worried")],
      props=[P("oven", -6, -8)],
      shots=[sh(0, "grandma", "medium", "chest", 20), sh("w6", "grandma", "close", "chest", 10)]),
    # 8 도윤: 유리 너머엔 뭐가 있는데요?
    B("adobe_in", {"doyun": [3, 0, -20], "grandma": [-3, -4, 20]},
      do=[pose("doyun", POINT_UP, "w1", "excited" if False else "happy"), face("grandma", "neutral")],
      shots=[sh(0, "doyun", "close", "chest", -10)]),
    # 9 아무것도 없어
    B("adobe_in", {"grandma": [-3, -4, 20], "doyun": [3, 0, -150]},
      do=[face("grandma", "sad"), dict(who="grandma", do="turn", yaw=160, at="w1")],
      shots=[sh(0, "grandma", "close", "chest", 25, move="push", amount=0.3)]),
    # 10 모래 비가 이상했다: 끊기는 모래 줄기
    B("sand_village", {"doyun": [2, 4, -20]},
      do=[pose("doyun", LOOK_UP, 0, "sus")],
      props=[mk("sky", FALL[0], FALL[1], 0, 4, 110)],
      shots=[sh(0, "prop:sky", 0.9, "ground", 0, el=-6, fov=60), sh("w3", "doyun", "medium", "ground", 0)],
      sfx=[["s_tick", "w2", 0.4]], look="sand_day"),
    # 11 한 달이나 남았는데: 모래 눈금 탑 (30일 -> 3일)
    B("sand_village", {}, props=[P("gauge_30", 10, -6, hide="w3"), P("gauge_3", 10, -6, show="w3", name="g3")],
      shots=[sh(0, "prop:gauge_30", "medium", "chest", -10, move="push", amount=0.3)],
      sfx=[["ui_scratch", "w3", 0.4]], look="sand_day"),
    # 12 시계지기: 하늘의 뜻이다! 천 번째 뒤집힘! 뒤집힘세를 바쳐라!
    B("sand_village", {"keeper": [0, -6, 0], "guard1": [-4, -6, 10], "guard2": [4, -6, -10]},
      do=[pose("keeper", STAFF_UP, "w0", "kg_battlecry"), face("keeper", "evil", "w6"), face("guard1", "kg_grit"),
          face("guard2", "kg_grit")],
      props=[P("bell_post", 0, -11), P("gold_basket", 0, -3.5)],
      extra=[crowd(VILLAGERS[4:], POOL, faces=("terror", "worried", "shock"), seed=3)],
      shots=[sh(0, "keeper", "medium", "ground", 0), sh("w5", "keeper", "close", "ground", 10, move="push"),
             sh("w8", ["keeper", "prop:gold_basket"], "medium", "chest", -15)],
      sfx=[["s_bell", 0.1, 0.6], ["s_bell", 0.9, 0.5], ["s_riser_fear", "w5", 0.4]], look="sand_day"),
    # 13 사람들은 금붙이까지 바쳤다, 시계지기만 웃고 있었다
    B("sand_village", {"keeper": [0, -6, 0], "giver1": [-3, -1, 160], "giver2": [3, -1, -160]},
      do=[pose("giver1", THROW, "w2", "teary"), pose("giver2", THROW, "w3", "sad"), face("keeper", "smug", "w6")],
      props=[P("gold_basket", 0, -3.5)],
      shots=[sh(0, ["giver1", "giver2", "prop:gold_basket"], "medium", "high", 180, world_az=True),
             sh("w6", "keeper", "xclose", "chest", 0, move="push", amount=0.3)],
      sfx=[["metal", "w2", 0.35], ["metal", "w3", 0.35]], look="sand_day"),
    # 14 세아와 함께 금지된 유리 끝으로: 모래 언덕을 넘는 뒷모습
    B("sand_rim", {"doyun": [-2, 14, 180], "seah": [2, 15, 180]},
      do=[dict(who="doyun", do="walk", to=[-2, 2], at=0), dict(who="seah", do="walk", to=[2, 3], at=0.2)],
      shots=[sh(0, ["doyun", "seah"], "wide", "chest", 180, follow=True)],
      sfx=[["whoosh", 0.2, 0.2]], look="sand_dusk"),
    # 15 세아: 유리에 뭐가 새겨져 있어!
    B("sand_rim", {"doyun": [-2, -9, 160], "seah": [2, -10, 200]},
      do=[pose("seah", {"rarm.swing": 100, "rarm.raise": 10}, "w2", "shock"), face("doyun", "sus")],
      props=[P("glass_carving", 0, -13.8)],
      shots=[sh(0, "seah", "medium", "chest", 0), sh("w3", ["seah", "prop:glass_carving"], "medium", "chest", 15, world_az=True)],
      look="sand_dusk"),
    # 16 손톱으로 긁어 쓴 글씨: 인서트 '우리는 장난감이 아니다'
    B("sand_rim", {}, props=[P("glass_carving", 0, -13.8), mk("words", 0, -13.6, 5.4, 9, 1.8)],
      shots=[sh(0, "prop:words", 0.14, "chest", 0, world_az=True, move="push", amount=0.25)],
      sfx=[["ui_scratch", 0.2, 0.4]], look="sand_dusk"),
    # 17 같은 손이 그린 그림
    B("sand_rim", {}, props=[P("glass_carving", 0, -13.8), mk("doodle", -1.0, -13.6, 0.8, 8, 5)],
      shots=[sh(0, "prop:doodle", 0.45, "chest", 0, world_az=True, move="push", amount=0.2)], look="sand_dusk"),
    # 18 세아: 이게 무슨 뜻이야?
    B("sand_rim", {"seah": [1, -9, 200], "doyun": [-2, -9, 160]},
      do=[face("seah", "worried"), face("doyun", "sus")],
      props=[P("glass_carving", 0, -13.8)],
      shots=[sh(0, "seah", "close", "chest", 20)], look="sand_dusk"),
    # 19 유리 밖에서 빛이 들어왔다
    B("sand_rim", {"doyun": [-2, -6, 160], "seah": [2, -6, 200]},
      do=[pose("doyun", LOOK_UP, "w2", "shock"), pose("seah", LOOK_UP, "w2", "shock")],
      props=[P("glass_carving", 0, -13.8)],
      shots=[sh(0, ["doyun", "seah"], "wide", "ground", 0, world_az=True)],
      sfx=[["s_riser", "w1", 0.35]], look="sand_night"),
    # 20 하늘보다 큰 얼굴: 유리 너머 거인 아이 (스케일 반전)
    B("sand_rim", {"doyun": [-2, -2, 0], "seah": [2, -2, 0]},
      do=[face("doyun", "terror"), face("seah", "scream")],
      props=[P("giant_head", 0, -190, -60, scale=4.0, name="giant",
               path=[[0, 0, -230, 0, -120], ["w3", 0, -190, 0, -60]])],
      shots=[sh(0, ["doyun", "seah"], "wide", "ground", 0, world_az=True, move="pull", amount=0.4)],
      sfx=[["s_riser_burst", "w3", 0.6]], look="sand_night"),
    # 21 우리 세상은 거인 아이 책상 위의 모래시계였다: 와이드 더치 앵글
    B("giant_desk", {}, props=[mk("hg", 0, 0, 0, 50, 62)],
      shots=[sh(0, "prop:hg", 0.75, "chest", 25, roll=0.25, move="orbit")],
      sfx=[["s_riser", 0.0, 0.3]]),
    # 22 거인: 숙제 시간 끝! 다시 뒤집자! (책상 너머 거인 아이 전신, 어깨에서 팔을 뻗어 모래시계를 잡음)
    B("giant_desk", {}, props=[mk("hg", 0, 0, 0, 50, 62), mk("all", 0, -110, 0, 400, 250), mk("grab", 20, -30, 20, 120, 90),
                               P("giant_kid", 0, -190, 0, name="kid"),
                               P("giant_arm", 135, -190, 105, name="arm",
                                 path=[[0, 135, -190, 0, 105, 15], ["w2", 135, -190, 30.5, 105, 82.8]])],
      shots=[sh(0, "prop:all", 0.85, "chest", 0), sh("w2", ["prop:hg", "prop:grab"], 0.8, "chest", 20)],
      sfx=[["whoosh", "w2", 0.4], ["metal_heavy", "w3", 0.4]]),
    # 23 천 년 동안 우리를 뒤집은 건 숙제 타이머: 마을에서 본 하늘 지문
    B("sand_village", {"doyun": [0, 6, 180]},
      do=[pose("doyun", LOOK_UP, 0, "kg_stunned")],
      props=[P("fingerprint", 0, -30, 70, name="print"), mk("sky", 0, -30, 60, 40, 40)],
      shots=[sh(0, "prop:sky", 0.8, "ground", 0, el=-4, fov=64), sh("w4", "doyun", "close", "chest", 0)],
      look="sand_night"),
    # 24 세아: 빨리 마을에 알려야 해! (언덕 아래로 달림)
    B("sand_rim", {"seah": [4, -6, 0], "doyun": [0, -6, 0]},
      do=[dict(who="seah", do="run", to=[8, 14], at=0), dict(who="doyun", do="run", to=[4, 14], at=0.2),
          face("seah", "kg_determined")],
      shots=[sh(0, ["seah", "doyun"], "wide", "chest", 90, follow=True)],
      sfx=[["step_grass", 0.3, 0.3]], look="sand_night"),
    # 25 시계지기가 막아섰다
    B("sand_village", {"keeper": [0, 0, 0], "guard1": [-3, 1, 20], "guard2": [3, 1, -20], "doyun": [-8, 8, 150],
                       "seah": [-5, 9, 160]},
      do=[face("keeper", "smug"), face("doyun", "shock"), face("seah", "worried")],
      shots=[sh(0, ["keeper", "guard1", "guard2"], "medium", "chest", 20, world_az=True),
             sh("w3", ["doyun", "seah"], "medium", "chest", 160, world_az=True)], look="sand_night"),
    # 26 시계지기: 그 비밀, 우리 집안은 천 년 전부터 알고 있었다
    B("sand_village", {"keeper": [0, 0, 0], "doyun": [-2, 8, 180]},
      do=[face("keeper", "evil"), pose("keeper", {"rarm.swing": 30, "rarm.raise": 40, "head.nod": 8}, "w0")],
      shots=[sh(0, "keeper", "close", "chest", 10, move="push", amount=0.3)], look="sand_night"),
    # 27 뒤집힘이 하늘의 벌이라고 믿어야 목숨값을 바치지: 금고 문 열림, 금 항아리 산더미
    B("sand_village", {"keeper": [5, -4, 20]},
      do=[pose("keeper", WIDE, "w5", "kg_smirk")],
      props=[P("vault_door", -2, -16, yaw=90), P("gold_pile", -2, -10)],
      shots=[sh(0, "keeper", "medium", "chest", 0), sh("w5", ["keeper", "prop:gold_pile"], "wide", "high", 10, world_az=True)],
      sfx=[["door_open", "w4", 0.5], ["metal", "w6", 0.35]], look="sand_night"),
    # 28 대대로 유리 글씨를 모래 반죽으로 덮었다 (플래시백)
    B("sand_rim", {"oldkeeper": [3.5, -11, 200]},
      do=[pose("oldkeeper", TOUCH, 0, "evil")],
      props=[P("glass_carving", 0, -13.8)],
      shots=[sh(0, ["oldkeeper", "prop:glass_carving"], "medium", "chest", 15, world_az=True)], look="sand_dusk"),
    # 29 이 녀석들을 금고에 가둬라!
    B("sand_village", {"keeper": [0, 0, 0], "guard1": [-3, 4, 180], "guard2": [3, 4, 180], "doyun": [-2, 8, 180],
                       "seah": [2, 8, 180]},
      do=[pose("keeper", POINT_UP, 0, "kg_rage"), dict(who="guard1", do="walk", to=[-2, 7], at="w1"),
          dict(who="guard2", do="walk", to=[2, 7], at="w1"), face("doyun", "terror"), face("seah", "scream")],
      shots=[sh(0, "keeper", "medium", "ground", 0), sh("w1", ["doyun", "seah"], "medium", "chest", 180, world_az=True)],
      look="sand_night"),
    # 30 땅이 기울기 시작했다, 천 번째 뒤집힘 (카메라 롤 + 굴러가는 항아리)
    B("sand_village", {"doyun": [-2, 6, 0], "seah": [2, 6, 0], "keeper": [0, -2, 0]},
      do=[face("doyun", "shock"), face("seah", "terror"), face("keeper", "terror")],
      props=[P("gold_pot", 4, 2, path=[[0, 4, 2, 0, 0], ["w4", 14, 4, 300, 0]], name="pot1")],
      shots=[sh(0, ["doyun", "seah", "keeper"], "wide", "chest", 0, roll=1.5)],
      sfx=[["metal_heavy", "w1", 0.6], ["s_riser_fear", "w2", 0.5]], look="sand_night"),
    # 31 모두가 기둥을 붙잡는 사이 나는 반대로 달렸다
    B("sand_village", {"doyun": [0, 10, 180]},
      do=[dict(who="doyun", do="run", to=[0, -8], at=0), face("doyun", "kg_determined")],
      props=[P("pillar_rich", -6, 0), P("pillar_poor", 6, 2)],
      extra=[crowd([(-5.5, 1.2, 0), (6.6, 3.0, 0)], POOL, faces=("terror",), poses=("hold_forward",))],
      shots=[sh(0, "doyun", "medium", "chest", 180, follow=True, roll=0.6)],
      sfx=[["step_concrete", 0.2, 0.3]], look="sand_night"),
    # 32 모든 게 공중에 떠올랐다 (무중력)
    B("sand_village", {"doyun": [0, 0, 0]},
      do=[dict(who="doyun", do="jump", dx=0, dy=-3, height=9, at=0.2), pose("doyun", SWIM, 0.4, "kg_stunned")],
      props=[P("gold_pot", -4, 0, path=[[0, -4, 0, 0, 0], [3.0, -4.5, 0.5, 90, 7]], name="fp1"),
             P("gold_pot", 4, -2, path=[[0, 4, -2, 0, 0], [3.0, 5, -2.5, -120, 9]], name="fp2"),
             P("gold_basket", 2, 3, path=[[0, 2, 3, 0, 0], [3.0, 2.5, 3.5, 60, 6]], name="fp3")],
      shots=[sh(0, "doyun", "wide", "chest", 20, roll=-0.4, move="pull")],
      fx=[["dust", 0.2, {"pos": [0, 0, 1], "n": 12, "area": 6.0}]],
      sfx=[["whoosh", 0.1, 0.5], ["s_riser", 0.3, 0.3]], look="sand_night"),
    # 33 도윤: 세아야! 마을 등불 전부 광장에 모아!
    B("sand_village", {"doyun": [0, 2, 0]},
      do=[pose("doyun", POINT_UP, 0, "kg_battlecry")],
      shots=[sh(0, "doyun", "medium", "ground", 10)], look="sand_night"),
    # 34 등불 수천 개가 유리 바닥에 글자를 그렸다: 수직 부감 '그만!'
    B("sand_village", {}, props=[P("lantern_word", 0, -10, 0.2, name="word", show="w2"), mk("town", 0, -10, 0, 90, 4)],
      shots=[sh(0, "prop:town", 0.55, "top", 0, el=89, fov=85, move="push", amount=0.15)],
      sfx=[["s_bell", "w2", 0.5]], look="sand_night_top"),
    # 35 거인 아이의 손이 공중에서 멈췄다 (전신 와이드, 손이 모래시계 위에서 멈춤)
    B("giant_desk", {}, props=[mk("hg", 0, 0, 0, 50, 62), mk("all", 0, -110, 0, 400, 250),
                               P("giant_kid", 0, -190, 0, name="kid"),
                               P("giant_arm", 135, -190, 105, name="arm",
                                 path=[[0, 135, -190, 30.5, 105, 60], ["w1", 135, -190, 30.5, 105, 68]])],
      shots=[sh(0, "prop:all", 0.6, "high", -20, move="push", amount=0.2)],
      sfx=[["s_tick", "w2", 0.4]]),
    # 36 거인: 어… 이 안에 사람이 살아? (두 팔을 책상에 올리고 모래시계를 들여다봄)
    B("giant_desk", {}, props=[mk("hg", 0, 0, 0, 50, 62), mk("all", 0, -110, 0, 400, 250),
                               P("giant_kid_wow", 0, -190, 0, name="kid")],
      shots=[sh(0, "prop:all", 0.62, "chest", 0, move="push", amount=0.25)]),
    # 37 조심스럽게 내려놓았다, 옆으로 눕혀서 (손을 거두며)
    B("giant_desk_side", {}, props=[mk("hg", 0, 0, 0, 70, 50), mk("all", 0, -110, 0, 400, 250),
                                    P("giant_kid", 0, -190, 0, name="kid"),
                                    P("giant_arm", 135, -190, 105, name="arm",
                                      path=[[0, 135, -190, 30.5, 105, 80], ["w4", 135, -190, 30.5, 105, 80],
                                            ["w5", 135, -190, 15, 105, 40]])],
      shots=[sh(0, "prop:all", 0.8, "high", 30, move="orbit")],
      sfx=[["wood_knock", "w4", 0.5]]),
    # 38 뒤집힘날은 영원히 사라졌다: 끈 풀고 나와 서로 안음
    B("sand_village", {"doyun": [-2, 4, 20], "seah": [2, 4, -20], "grandma": [0, 0, 0]},
      do=[dict(who="doyun", do="hug", to="seah", at="w1"), face("grandma", "kg_tearsmile")],
      extra=[crowd(VILLAGERS[:6], POOL, faces=("joy", "kg_cheer", "happy"), poses=(None, "both_arms_up"))],
      shots=[sh(0, ["doyun", "seah", "grandma"], "medium", "chest", 0)],
      sfx=[["s_bell", "w2", 0.4]], look="sand_dawn"),
    # 39 딱 한 사람, 금 항아리를 끌어안느라 기둥을 놓친 사람
    B("sand_village", {}, props=[P("vault_door", -2, -16, yaw=90), P("sand_mound", -2, -9), mk("vault", -2, -12, 0, 10, 6)],
      shots=[sh(0, "prop:vault", 0.7, "chest", 0, move="push", amount=0.3)], look="sand_dawn"),
    # 40 시계지기: 살려줘! 내 금! (목까지 파묻힘, 금화가 쏟아짐)
    B("sand_village", {"keeper": [-2, -9, 0]},
      do=[dict(who="keeper", do="sink", by=2.6, at=0), face("keeper", "scream")],
      props=[P("sand_mound", -2, -9), P("coin_rain", -2, -9, 3.0, path=[[0, -2, -9, 0, 8], ["w3", -2, -9, 0, 0.5]])],
      shots=[sh(0, "keeper", "close", "chest", 0, move="push", amount=0.3)],
      sfx=[["metal", "w2", 0.5], ["metal", "w3", 0.5], ["punch_light", "w4", 0.3]], look="sand_dawn"),
    # 41 천 년 동안 걷은 뒤집힘세는 사람들에게 돌아갔다
    B("sand_village", {"v1": [-4, 2, 180], "v2": [0, 3, 180], "v3": [4, 2, 180]},
      do=[dict(who="v1", do="carry", to=[-8, 12], at=0), dict(who="v2", do="carry", to=[0, 14], at=0.3),
          dict(who="v3", do="carry", to=[8, 12], at=0.6), face("v1", "joy"), face("v2", "kg_cheer"), face("v3", "happy")],
      props=[P("gold_pile", -2, -6)],
      shots=[sh(0, ["v1", "v2", "v3"], "wide", "chest", 0, world_az=True)], look="sand_dawn"),
    # 42 다음 날 아침, 처음 보는 게 떠올랐다: 거인이 모래시계를 창가로
    B("giant_desk_side", {}, props=[mk("hg", 0, 0, 0, 70, 50)],
      shots=[sh(0, "prop:hg", 0.42, "high", -30, move="orbit")], look="giant_room"),
    # 43 그건 진짜 해였다: 메인 샷, 크레인 업 와이드 (금빛 마을)
    B("sand_village", {"doyun": [0, 6, 180]},
      do=[pose("doyun", LOOK_UP, 0, "kg_stunned")],
      shots=[sh(0, "doyun", "wide", "ground", 20, world_az=True, move="pull", amount=0.35)],
      sfx=[["s_riser_burst", 0.3, 0.4]], look="sand_dawn"),
    # 44 천 년 만에 우리 마을에 아침이 왔다: 지붕 위 세 사람, 손 흔드는 거인, 줌아웃 엔딩
    B("sand_village", {"doyun": [-1.5, 6, 180], "seah": [1.5, 6, 180], "grandma": [4, 7, 180]},
      do=[face("doyun", "kg_tearsmile"), face("seah", "joy"), face("grandma", "kg_tearsmile"),
          pose("seah", {"rarm.swing": 160, "rarm.raise": 30}, "w3")],
      shots=[sh(0, ["doyun", "seah", "grandma"], "medium", "chest", 160, world_az=True, move="pull", amount=0.5)],
      look="sand_dawn"),
]
CAST.update({"rich": "sd_villager6", "poor": "sd_villager0", "giver1": "sd_villager1", "giver2": "sd_villager4",
             "oldkeeper": "sd_keeper", "v1": "sd_villager2", "v2": "sd_villager3", "v3": "sd_villager5"})
for _b in BEATS:                      # 배경 인물(엔진 카탈로그 옷 엑스트라)은 쓰지 않음
    _b["life"] = [0, 0]
assert len(BEATS) == len(LINES), (len(BEATS), len(LINES))


MUSIC_DIR = "/mnt/project-files/2편_눈물이_보석이_되는_세상/music/"
# (시작 초, 곡 파일, 곡 안의 시작 초)
# 코르소 2026-12-18: 배경음악은 한 곡만. 7편: 금지된 진실을 파헤치는 미스터리라 미스터리 곡 (40초 곡을 1.5초 크로스페이드로 이어 반복)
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
    name = sys.argv[3] if len(sys.argv) > 3 else "hourglass_world"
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
