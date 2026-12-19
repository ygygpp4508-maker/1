# -*- coding: utf-8 -*-
"""엔진 클립 만들기 (11편): "매일 밤 12시, 지도가 다시 그려지는 성".

usage: python build_clip.py <engine_root> <voice_dir> [clip_name]
writes <engine>/bounce/clips/<clip>/{plan.json, timings.json, captions.json, subs.json, audio/vo.wav, audio/music.wav}

- 내레이션: tts.py 줄별 wav 를 감정 태그(쉼/음량)로 이어 붙여 TOTAL 초(2분 45초)로 맞춤
- 보스 노크투른(noc): 낮추고 메아리. 놀리는 아이(kid): 살짝 높임
- 자막: 엔진 자막은 끄고 subs.json 으로 overlay.py 에서 아래 자막 하나 (3편 스타일 테두리)
- 인물: 직접 만든 cs_ 캐릭터 (머릿결 헤어 + 만화 표정), 그림자(성지기)는 소품 keeper*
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


def PD(who, p, at, dur):
    """천천히 이어지는 포즈 (dur 초 동안 부드럽게)."""
    return dict(who=who, do="pose", pose=p, at=at, keep=True, dur=dur)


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


def _space(place, close=()):
    """겹침 방지 (11편 4차): 서 있는 몸을 타원(팔 포함 좌우 2.1, 앞뒤 0.8)으로 보고 서로 파고들지 않게 밀어 벌린다.
    close 에 든 (a, b) 짝은 손을 맞잡는 장면 등이라 건드리지 않는다."""
    import math
    P = {k: list(v) for k, v in place.items()}
    keys = [k for k, v in P.items() if len(v) >= 3 and (len(v) < 4 or abs(v[3]) < 0.05)]
    skip = {frozenset(c) for c in close}

    def h(k, ux, uy):
        f = math.radians(P[k][2])
        lx, ly = ux * math.cos(f) + uy * math.sin(f), -ux * math.sin(f) + uy * math.cos(f)
        return math.hypot(2.1 * lx, 0.8 * ly)
    for _ in range(60):
        moved = False
        for i, a in enumerate(keys):
            for b in keys[i + 1:]:
                if frozenset((a, b)) in skip:
                    continue
                dx, dy = P[b][0] - P[a][0], P[b][1] - P[a][1]
                d = math.hypot(dx, dy)
                ux, uy = (dx / d, dy / d) if d > 1e-6 else (1.0, 0.0)
                need = h(a, ux, uy) + h(b, ux, uy) + 0.2
                if d < need - 1e-3:
                    s = (need - d) / 2 + 0.01
                    P[a][0] -= ux * s; P[a][1] -= uy * s
                    P[b][0] += ux * s; P[b][1] += uy * s
                    moved = True
        if not moved:
            break
    return {k: [round(x, 3) if isinstance(x, float) else x for x in v] for k, v in P.items()}


def B(set_, place, do=(), shots=(), sfx=(), props=(), look=None, fx=(), turkeys=(), close=()):
    sp = _space(place, close)
    for d in do:                       # 자리를 벌린 만큼 걷기 목적지도 같이 옮긴다 (나란히 걷다 부딪히지 않게)
        if isinstance(d, dict) and d.get("do") == "walk" and d.get("who") in sp and d["who"] in place:
            o, n = place[d["who"]], sp[d["who"]]
            d["to"] = [round(d["to"][0] + n[0] - o[0], 3), round(d["to"][1] + n[1] - o[1], 3)]
    b = dict(set=set_, place=sp, do=list(do), shots=list(shots), sfx=[list(s) for s in sfx],
             fx=[list(f) for f in fx], life=[0, 0], props=list(props))
    if look:
        b["look"] = look
    if turkeys:
        b["turkeys"] = list(turkeys)
    return b




def spark(t, x, y, z, n=6, area=1.5, **kw):
    d = dict(pos=[x, y, z], n=n, area=area)
    d.update(kw)
    return ["sparkle", t, d]




# ------------------------------------------------------------------ 동작
POINT = {"rarm.swing": 100, "rarm.raise": -8, "head.nod": -8}
POINT_UP = {"rarm.swing": 150, "rarm.raise": -10, "head.nod": -20}
LOOK_UP = {"head.nod": -28}
LOOK_UP2 = {"head.nod": -32, "torso.pitch": -6}
PUSH = {"arms.swing": (95, 95), "arms.raise": (-12, -12), "torso.pitch": 22, "head.nod": 8}
HUDDLE = {"arms.swing": (60, 60), "arms.raise": (-35, -35), "torso.pitch": 14, "head.nod": 12}
SCARED = {"arms.swing": (70, 70), "arms.raise": (-40, -40), "torso.pitch": 6, "head.nod": -6}
REACH_DOWN = {"torso.pitch": 50, "head.nod": 20, "rarm.swing": 110, "larm.swing": 90, "rarm.raise": 4}
HANG = {"arms.swing": (175, 175), "arms.raise": (8, 8), "head.nod": -18}
CHEER = {"arms.swing": (165, 165), "arms.raise": (20, 20), "head.nod": -10}
WAVE_HI = {"rarm.swing": 165, "rarm.raise": 25, "head.nod": -4}
DRAW_UP = {"rarm.swing": 160, "rarm.raise": -6, "head.nod": -22, "torso.pitch": -4}
OFFER = {"rarm.swing": 75, "rarm.raise": -10, "head.nod": 4}
CLING = {"larm.swing": 60, "larm.raise": -30, "rarm.swing": 30, "torso.pitch": 8, "head.nod": -8}
RUN_CANDLE = {"rarm.swing": 120, "rarm.raise": -4}
HAND_SLEEVE = {"rarm.swing": 55, "rarm.raise": -25, "head.nod": -10}
KIDS5 = ("harin", "dogyeom", "junho", "somi", "taeo")
CAST_MAP = {"harin": "cs_harin", "dogyeom": "cs_dogyeom", "junho": "cs_junho", "somi": "cs_somi", "taeo": "cs_taeo",
            "boy": "cs_keeperboy"}

HALL, COR, TRAP, STAIRS, CLOCK, FOREST = "cs_hall", "cs_corridor", "cs_trap", "cs_stairs", "cs_clock", "cs_forest"
MAP = (0.0, -12.25, 7.5)                                   # 지도 가운데 (뒤 벽)
MAPW, MAPH = 14.0, 9.4


def cell(c, r):
    """지도 칸 (c 0..5, r 0..3) 의 세계 좌표 (x, z)."""
    px, py = 270 + 252 * c, 300 + 216 * r
    return -(px / 1800 - 0.5) * MAPW, MAP[2] + (0.5 - py / 1200) * MAPH


def fc(who, f, at="w0"):
    return face(who, f, at)


def themap(v="a", show=None, hide=None, glow=False):
    d = P(("castle_map_glow_" if glow else "castle_map_") + v, MAP[0], MAP[1], MAP[2], name="map" + v + ("g" if glow else ""))
    if show is not None:
        d["show"] = show
    if hide is not None:
        d["hide"] = hide
    return d


def mapcell(name, c, r, w=3.2):
    x, z = cell(c, r)
    return mk(name, x, MAP[1] + 0.4, z - w * 0.5, w, w)


def ink(t0, t1, seed=0):
    return P("ink_spark", -9.0, MAP[1] + 0.5, MAP[2], name="ink%d" % seed, show=t0, hide=t1,
             path=[[t0, -9.0, MAP[1] + 0.5, 0, MAP[2]], [t1, 9.0, MAP[1] + 0.5, 0, MAP[2]]])


def slab(x0, y0, x1, y1, t0, t1, yaw=0, name="slab"):
    return P("cs_slab", x0, y0, 0.0, name=name, yaw=yaw, path=[[t0, x0, y0, yaw, 0.0], [t1, x1, y1, yaw, 0.0]])


TILES = [(-6 + 2 * i, -11 + 2 * j) for j in range(6) for i in range(7)]


def tiles(t0, fall=True):
    """함정 바닥 돌판 42장: 뒤(-y)부터 앞으로 차례로 무너져 떨어짐."""
    out = []
    import random
    rnd = random.Random(4)
    for k, (x, y) in enumerate(TILES):
        d = P("floor_tile", x, y, 0.0, name="tile%d" % k)
        if fall:
            s = t0 + (y + 11) / 10.0 * 0.5 + rnd.uniform(0, 0.12) if isinstance(t0, float) else t0
            if isinstance(t0, str):
                d["path"] = [[t0, x, y, 0, 0.0, 0], ["%s+%.2f" % (t0, 0.05 + (y + 11) * 0.05 + rnd.uniform(0, 0.1)), x, y, 0, 0.0, 0],
                             ["%s+%.2f" % (t0, 0.85 + (y + 11) * 0.05 + rnd.uniform(0, 0.1)), x + rnd.uniform(-0.5, 0.5), y,
                              rnd.uniform(-40, 40), -16.0, rnd.uniform(-50, 50)]]
        out.append(d)
    return out


def portraits(look_at=None, xs=(-12.0, -6.0, 0.0, 6.0, 12.0)):
    names = ["keeper", "old0", "old1", "old2", "old3"]
    out = []
    for x, n in zip(xs, names):
        if look_at is None:
            out.append(P("portrait_" + n, x, -5.55, 6.6, name="portrait" + n))
        else:
            out.append(P("portrait_" + n, x, -5.55, 6.6, name="portrait" + n, hide=look_at))
            out.append(P("portrait_" + n + "_look", x, -5.55, 6.6, name="portraitL" + n, show=look_at))
    return out


def pf(n, x, z=6.6):
    return mk("pf" + n, x, -5.2, z - 1.2, 3.0, 1.5)


PFS = dict(face_y=0.5)


def keeper(x, y, yaw, arm="draw", **kw):
    d = P({"down": "keeper", "draw": "keeper_draw", "reach": "keeper_reach"}[arm], x, y, 0.0, name="shadow" + arm, yaw=yaw)
    d.update(kw)
    return d


def kids_line(y=4.0, x0=-6.0, dx=3.0, yaw=0, order=KIDS5):
    return {k: [x0 + dx * i, y + (0.6 if i % 2 else 0.0), yaw] for i, k in enumerate(order)}


SNOW = lambda t1=12.0: P("snowfall", 0.0, 2.0, 0.0, name="snowfall", path=[[0, 0.0, 2.0, 0, 14.0], [t1, 3.0, 2.0, 0, -6.0]])  # noqa


BEATS = [
    # 0 이 성의 지도는 밤 12시마다 다시 그려진다: 자정 홀, 빛나는 지도 위로 금빛 잉크가 훑고 지나가며 새 지도로 바뀜 (훅)
    B(HALL, {}, look="cs_midnight",
      props=[themap("b", hide="w3", glow=True), themap("a", show="w3", glow=True), ink(0.0, "w3", 0), mk("mapf", 0, -11.8, 2.6, 15, 10)],
      shots=[sh(0, "prop:mapf", 0.95, "chest", 0, world_az=True, el=4, move="push", amount=0.25),
             sh("w3", "prop:mapf", 0.7, "chest", -25, world_az=True, el=10, move="push", amount=0.2)],
      sfx=[["s_bell", 0.0, 0.55], ["s_quill", 0.1, 0.5], ["s_magicdoor", "w3", 0.45]],
      fx=[spark("w3", 0, -11.6, 7.5, n=12, area=6.0)]),
    # 1 종이 울리면 복도가 통째로 움직이고, 계단이 뒤집히고, 어제의 길은 사라진다: 복도 벽판이 밀려 들어와 길을 막음
    B(COR, {}, look="cs_midnight",
      props=[slab(-8.0, -13.0, -8.0, 0.0, 0.0, "w2", 90, "wall1"), slab(9.0, 13.0, 9.0, 0.0, "w3", "w5", 90, "wall2"),
             dict(name="corf", pos=[0, 0, 0], size=[30, 10, 6], color="none")],
      shots=[sh(0, "prop:corf", 0.7, "chest", 0, world_az=True, el=8, move="push", amount=0.2),
             sh("w3", "prop:corf", 0.7, "chest", -20, world_az=True, el=8, move="pull", amount=0.2)],
      sfx=[["s_rumble", 0.0, 0.7], ["s_rumble", "w3", 0.7], ["metal_heavy", "w5", 0.5]]),
    # 2 우리 다섯은 눈을 떠 보니 이 성 안에 있었다: 카펫 위 쓰러져 있던 다섯이 하나씩 일어남
    B(HALL, {"harin": [0, 2, 0], "dogyeom": [-5.5, -0.5, 0], "junho": [5.5, 0.5, 0], "somi": [-3.5, 7.0, 0], "taeo": [4.0, 7.0, 0]},
      look="cs_hall",
      do=[lie("harin", 0, 2, 20, 0, None), lie("dogyeom", -5.5, -0.5, -30, 0, None, z=0.15), lie("junho", 5.5, 0.5, 50, 0, None, z=0.15),
          lie("somi", -3.5, 7.0, 160, 0, None, z=0.15), lie("taeo", 4.0, 7.0, -120, 0, None),
          dict(who="harin", do="get_up", at="w1"), fc("harin", "kg_stunned", "w1"),
          dict(who="dogyeom", do="get_up", at="w2"), fc("dogyeom", "worried", "w2"),
          dict(who="junho", do="get_up", at="w3"), fc("junho", "shock", "w3")],
      shots=[sh(0, ["harin", "dogyeom", "junho", "somi", "taeo"], "wide", "top", 0, el=80, move="pull", amount=0.15),
             sh("w2", "harin", "medium", "chest", 15, el=4)]),
    # 3 마지막 기억은 눈보라 치던 숲에서 길을 잃은 것뿐: 눈보라 숲을 헤매는 다섯
    B(FOREST, {"harin": [0, 3, 10], "dogyeom": [-2.4, 1.5, 0], "junho": [2.4, 1.8, -10], "somi": [-1.2, 5, 15],
               "taeo": [1.4, 5.4, -15]}, look="cs_blizzard",
      do=[walk("harin", 0, 8, 0), walk("dogyeom", -2.4, 6.5, 0), walk("junho", 2.4, 6.8, 0), walk("somi", -1.2, 9.5, 0),
          walk("taeo", 1.4, 9.9, 0), fc("harin", "worried"), fc("somi", "cry"), fc("taeo", "kg_fear"),
          pose("taeo", HUDDLE, "w2", keep=True), pose("somi", HUDDLE, "w2", keep=True)],
      props=[P("castle_far", 0, -90, 0.0, name="castle"), SNOW(12.0)],
      shots=[sh(0, ["harin", "dogyeom", "junho"], "wide", "chest", 0, el=6, follow=True),
             sh("w3", "somi", "medium", "chest", 10, el=4, follow=True)],
      sfx=[["whoosh", 0.0, 0.3]]),
    # 4 여기 어디야? 문은 어디 있어?: 도겸이 거대한 성문을 두드리며
    B(HALL, {"dogyeom": [-14.6, -1.0, 90], "junho": [-10.0, 4.5, 60]},
      do=[fc("dogyeom", "angry"), pose("dogyeom", PUSH, 0, keep=True), fc("junho", "worried")],
      shots=[sh(0, "dogyeom", "medium", "chest", -120, el=4, move="push", amount=0.2)],
      sfx=[["wood_knock", 0.1, 0.6], ["wood_knock", 0.5, 0.6], ["wood_knock", "w2", 0.6]]),
    # 5 성문은 아무리 밀어도 꿈쩍도 하지 않았다: 둘이 같이 밀어도 그대로
    B(HALL, {"dogyeom": [-14.6, -3.4, 90], "junho": [-14.6, 1.2, 90], "harin": [-10.5, 3.8, 70]},
      do=[fc("dogyeom", "kg_grit"), fc("junho", "pain"), pose("dogyeom", PUSH, 0, keep=True), pose("junho", PUSH, 0.1, keep=True),
          fc("harin", "worried"), fc("dogyeom", "sad", "w3")],
      props=[mk("gate", -17.4, -1.0, 0, 9, 13)],
      shots=[sh(0, "prop:gate", 0.8, "ground", 70, world_az=True, el=-6), sh("w2", ["dogyeom", "junho"], "medium", "chest", -120, el=4)],
      sfx=[["wood_knock", "w1", 0.5]]),
    # 6 대신 큰 홀 벽에 커다란 지도가 걸려 있었다: 아이들이 돌아서 지도를 올려다봄 (카메라 위로)
    B(HALL, kids_line(3.5, -5.0, 2.5, 0), look="cs_hall",
      do=[pose(k, LOOK_UP, "w1", keep=True) for k in KIDS5] + [fc(k, "shock", "w1") for k in KIDS5],
      props=[themap("a"), mk("mapf", 0, -11.8, 2.6, 15, 10)],
      shots=[sh(0, KIDS5, "wide", "chest", 0, el=6), sh("w2", "prop:mapf", 1.0, "ground", 0, world_az=True, el=-12,
                                                         move="push", amount=0.15)]),
    # 7 지도 위엔 그림 세 개. 열쇠, 시계, 그리고 촛불: 그림 클로즈업 차례로
    B(HALL, {}, props=[themap("a"), mk("mapf", 0, -11.8, 2.6, 15, 10), mapcell("keyc", 1, 0), mapcell("clockc", 4, 1),
                       mapcell("candlec", 2, 3)],
      shots=[sh(0, "prop:mapf", 0.9, "chest", 0, world_az=True, el=2), sh("w4", "prop:keyc", 0.8, "chest", 0, world_az=True, el=2),
             sh("w5", "prop:clockc", 0.8, "chest", 0, world_az=True, el=2), sh("w7", "prop:candlec", 0.8, "chest", 0, world_az=True, el=2)],
      sfx=[["ui_pop", "w4", 0.3], ["ui_pop", "w5", 0.3], ["ui_pop", "w7", 0.3]]),
    # 8 이 그림들, 가야 할 방 표시 같은데?: 준호가 지도를 가리킴
    B(HALL, {"junho": [1.5, -6.5, 150], "harin": [-1.5, -4.5, 20], "somi": [-3.6, -3.4, 30]},
      do=[fc("junho", "kg_determined"), pose("junho", POINT_UP, "w0", keep=True), fc("harin", "sus"),
          fc("somi", "shock")],
      props=[themap("a")],
      shots=[sh(0, "junho", "medium", "chest", -45, world_az=True, el=4, move="push", amount=0.15)]),
    # 9 그날 밤 열쇠 그림이 있는 방을 찾아갔다: 촛대를 들고 복도를 걷는 다섯
    B(COR, {"dogyeom": [-14, 1.6, -90], "harin": [-17, -1.6, -90], "junho": [-20, 1.6, -90], "somi": [-23, -1.6, -90],
            "taeo": [-26, 1.6, -90]}, look="cs_hall",
      do=[hold("dogyeom", "candle_h"), hold("harin", "candle_h"), walk("dogyeom", -2.5, 1.6, 0), walk("harin", -5.5, -1.6, 0),
          walk("junho", -8.5, 1.6, 0), walk("somi", -11.5, -1.6, 0), walk("taeo", -14.5, 1.6, 0), fc("taeo", "kg_fear"),
          fc("somi", "worried"), fc("dogyeom", "kg_determined")],
      shots=[sh(0, ["dogyeom", "harin"], "medium", "chest", -55, follow=True, el=4),
             sh("w4", ["dogyeom", "harin", "junho", "somi", "taeo"], "wide", "chest", 30, follow=True)],
      sfx=[["door_open_0", "w5", 0.4]]),
    # 10 문을 열자 바닥이 통째로 꺼졌다: 함정 방 바닥 돌판이 우르르 떨어짐
    B(TRAP, {"dogyeom": [-1.5, 2.2, 180], "harin": [1.6, 2.6, 180], "junho": [-4.0, 4.0, 180], "somi": [3.6, 4.6, 180],
             "taeo": [0.2, 1.0, 180]}, look="cs_hall",
      do=[fc(k, "shock", "w2") for k in KIDS5] + [pose(k, SCARED, "w2", keep=True) for k in ("harin", "junho", "somi")] +
         [hold("dogyeom", "candle_h")],
      props=tiles("w2") + [mk("pit", 0, -6, -1, 14, 4)],
      shots=[sh(0, "prop:pit", 1.0, "high", 0, world_az=True, el=38, fov=70), sh("w3", "prop:pit", 0.9, "high", 160, world_az=True,
                                                                                 el=35, fov=70)],
      sfx=[["s_collapse", "w2", 0.9], ["s_boom", "w2", 0.4]], fx=[["dust", "w2", {"pos": [0, -5, 0.3], "n": 12, "spread": 6.0}]]),
    # 11 으아악! 살려 줘!: 태오가 구덩이 가장자리에 매달림
    B(TRAP, {"taeo": [0.0, -0.7, 0], "dogyeom": [-2.5, 3.4, 160]},
      do=[pose("taeo", dict(HANG, **{"root.z": -4.0}), 0, keep=True), fc("taeo", "scream"), fc("dogyeom", "shock")],
      props=[mk("taeoh", 0.0, -0.7, -1.2, 2.4, 2.6)],
      shots=[sh(0, "prop:taeoh", 0.7, "chest", 0, world_az=True, el=20)],
      sfx=[["s_collapse", 0.2, 0.3]]),
    # 12 도겸이가 간신히 태오 손을 잡아 끌어올렸다
    B(TRAP, {"taeo": [0.0, -0.9, 0], "dogyeom": [0.0, 0.9, 180], "harin": [4.4, 4.4, 210]}, close=[("taeo", "dogyeom")],
      do=[PD("taeo", dict(HANG, **{"root.z": -3.4}), -0.3, 0.02), PD("dogyeom", REACH_DOWN, -0.3, 0.02),
          fc("dogyeom", "kg_grit"), fc("taeo", "terror"),
          # 끌어올리기 (11편 4차 수정): 두 몸은 따로 움직이고 손끝만 맞닿는다. 겹침 검사(overlap_check)로 프레임마다 확인
          # 1) 도겸이 상체를 세우며 뒤로 물러남 → 태오가 그만큼 올라옴 2) 태오 발이 바닥 턱보다 높아짐
          # 3) 태오가 바닥 위로 한 걸음 옮겨 내려섬, 도겸은 손을 놓고 한 발 더 물러남
          PD("taeo", {"root.z": -2.2, "head.nod": -12}, "w3", 0.7),
          PD("dogyeom", {"torso.pitch": 30, "head.nod": 12, "root.y": 1.6}, "w3", 0.7),
          PD("taeo", {"arms.swing": (140, 140), "root.z": 0.6, "head.nod": -4}, "w3+0.75", 0.6),
          PD("dogyeom", {"torso.pitch": 6, "rarm.swing": 80, "larm.swing": 80, "head.nod": 0, "root.y": 2.6}, "w3+0.75", 0.6),
          PD("taeo", {"arms.swing": (30, 30), "root.z": 0.0, "root.y": 0.8, "head.nod": 0}, "w3+1.4", 0.5),
          PD("dogyeom", {"rarm.swing": 10, "larm.swing": 10, "rarm.raise": 0, "root.y": 3.6}, "w3+1.4", 0.5),
          PD("taeo", {"arms.swing": (12, 12), "arms.raise": (0, 0), "torso.pitch": 12, "head.nod": 14}, "w3+2.0", 0.4),   # 안도: 팔 내리고 숨 고르기
          fc("taeo", "cry", "w3"), fc("dogyeom", "kg_tearsmile", "w4"), fc("harin", "worried")],
      shots=[sh(0, ["dogyeom", "taeo"], "medium", "chest", 70, el=26), sh("w3", ["dogyeom", "taeo"], "medium", "chest", 75, el=12)],
      sfx=[["cloth_1", "w3", 0.5], ["cloth_1", "w3+0.75", 0.4], ["bodyfall_1", "w3+1.5", 0.3]]),
    # 13 그리고 자정. 종이 울렸다: 시계탑 큰 종이 흔들림, 바늘이 12시
    B(CLOCK, {}, look="cs_clock",
      props=[P("clock_hands_1200", 0, -13.2, 16.0, name="hands"),
             P("bell", 0, -2.0, 31.0, name="bell", path=[[0, 0, -2.0, 0, 31.0, 0], ["w2", 0, -2.0, 0, 31.0, 0],
                                                       ["w2+0.4", 0, -2.0, 0, 31.0, 18], ["w2+1.0", 0, -2.0, 0, 31.0, -14],
                                                       ["w2+1.6", 0, -2.0, 0, 31.0, 8]]),
             mk("dial", 0, -13.0, 6.5, 19, 19), mk("bellf", 0, -2, 25.0, 8, 8)],
      shots=[sh(0, "prop:dial", 0.9, "ground", 0, world_az=True, el=-8, move="push", amount=0.2),
             sh("w2", "prop:bellf", 0.55, "ground", 160, world_az=True, el=-15, move="push", amount=0.2)],
      sfx=[["s_bell", "w2", 0.9], ["s_bell", "w2+1.6", 0.5]]),
    # 14 벽이 움직이는 소리가 밤새 성 전체를 울렸다: 홀 구석에 웅크린 아이들, 뒤로 벽판이 지나감
    B(HALL, {"harin": [6.2, 2.2, -15], "somi": [9.2, 2.6, -25], "taeo": [5.4, 5.6, -10], "junho": [8.6, 6.0, -30],
             "dogyeom": [12.0, 2.2, -40]}, look="cs_midnight",
      do=[dict(who=k, do="sit", on="floor", at=0) for k in ("junho", "taeo")] +
         [pose(k, HUDDLE, 0, keep=True) for k in ("harin", "somi", "dogyeom")] +
         [fc("somi", "cry"), fc("taeo", "kg_fear"), fc("harin", "worried"), fc("junho", "worried"), fc("dogyeom", "kg_worry")],
      props=[slab(-14.0, -4.0, 2.0, -4.0, 0.0, "w4", 90, "wall3")],
      shots=[sh(0, ["harin", "somi", "taeo", "junho", "dogyeom"], "wide", "chest", -30, el=8),
             sh("w3", "somi", "close", "chest", 5, el=10)],
      sfx=[["s_rumble", 0.0, 0.6], ["s_rumble", "w3", 0.5]]),
    # 15 아침이 되자 지도가 바뀌어 있었다
    B(HALL, kids_line(3.0, -5.0, 2.5, 0), look="cs_morning",
      do=[pose(k, LOOK_UP, 0, keep=True) for k in KIDS5] + [fc(k, "kg_stunned") for k in KIDS5],
      props=[themap("b"), mk("mapf", 0, -11.8, 2.6, 15, 10)],
      shots=[sh(0, "prop:mapf", 1.0, "chest", 15, world_az=True, el=0, move="push", amount=0.2)],
      sfx=[["ui_question_0", "w2", 0.3]]),
    # 16 봐! 열쇠 그림이 다른 칸으로 옮겨 갔어!
    B(HALL, {"junho": [1.0, -5.5, -15], "harin": [-1.5, -3.8, 15]}, look="cs_morning",
      do=[fc("junho", "joy"), dict(who="junho", do="point", xy=[-1.0, -12], at="w0"), fc("harin", "shock")],
      props=[themap("b"), mapcell("keyb", 3, 2), mapcell("keyold", 1, 0)],
      shots=[sh(0, "junho", "medium", "chest", 20, el=4), sh("w2", "prop:keyold", 0.8, "chest", 0, world_az=True),
             sh("w4", "prop:keyb", 0.8, "chest", 0, world_az=True, move="push", amount=0.2)],
      sfx=[["ui_pop", "w4", 0.4]]),
    # 17 규칙은 이거였다. 지도에 그림이 나타난 방으로 다음 날 길이 열린다: 복도 벽판이 열리며 새 길
    B(COR, {"harin": [-6, 1.6, -90], "junho": [-9, -1.6, -90], "somi": [-12, 1.6, -90]}, look="cs_morning",
      do=[fc("harin", "shock", "w4"), fc("junho", "joy", "w4"), fc("somi", "joy", "w4"), walk("harin", 2.0, 1.6, "w5"),
          walk("junho", -1.0, -1.6, "w5"), walk("somi", -4.0, 1.6, "w5")],
      props=[slab(0.0, 0.0, 0.0, -13.0, "w3", "w5", 90, "wall4")],
      shots=[sh(0, ["harin", "junho", "somi"], "wide", "chest", 160, el=8), sh("w5", "harin", "medium", "chest", -35, el=4, follow=True)],
      sfx=[["s_rumble", "w3", 0.6], ["s_chime", "w5", 0.4]]),
    # 18 둘째 날 시계 그림을 따라가자 거꾸로 뒤집힌 계단이 나왔다
    B(STAIRS, {"harin": [-1.5, 6.0, 180], "somi": [1.2, 6.6, 180], "junho": [3.0, 7.6, 180]}, look="cs_hall",
      do=[pose(k, LOOK_UP2, "w3", keep=True) for k in ("harin", "somi", "junho")] +
         [fc("harin", "shock", "w3"), fc("somi", "shock", "w3"), fc("junho", "kg_stunned", "w3")],
      props=[mk("room", 0, -6, 0, 18, 22)],
      shots=[sh(0, "prop:room", 0.9, "ground", 0, world_az=True, el=-20, fov=70, move="push", amount=0.15),
             sh("w4", ["harin", "somi"], "medium", "chest", 20, el=-4)]),
    # 19 언니! 우리 천장에 서 있어!: 화면이 뒤집혀 아이들이 천장에 선 것처럼
    B(STAIRS, {"somi": [0.0, 3.0, 0], "harin": [2.2, 2.0, -10]},
      do=[fc("somi", "joy"), pose("somi", CHEER, "w0", keep=True), dict(who="somi", do="hop", at="w1"), fc("harin", "shock")],
      shots=[sh(0, ["somi", "harin"], "medium", "chest", 0, el=8, roll=180)],
      sfx=[["s_chime", 0.1, 0.3]]),
    # 20 계단 끝 시계탑의 바늘은 12시 1분 전에 멈춰 있었다
    B(CLOCK, {"harin": [-2.0, 2.0, 180], "junho": [1.0, 3.0, 180], "somi": [-0.4, 4.0, 180]}, look="cs_clock",
      do=[pose(k, LOOK_UP2, 0, keep=True) for k in ("harin", "junho", "somi")],
      props=[P("clock_hands_1159", 0, -13.2, 16.0, name="hands"), mk("dial", 0, -13.0, 6.5, 19, 19),
             P("gear", -11.5, -6.0, 12.0, name="gear1"), P("gear_s", 11.0, -7.0, 20.0, name="gear2"),
             P("bell", 0, -2.0, 31.0, name="bell")],
      shots=[sh(0, "prop:dial", 1.0, "ground", 0, world_az=True, el=-10, fov=65), sh("w4", "prop:dial", 0.6, "chest", 0,
                                                                                     world_az=True, move="push", amount=0.2)],
      sfx=[["wood_knock", "w4", 0.3]]),
    # 21 셋째 날 촛불 그림을 따라간 복도엔 움직이는 초상화들
    B(COR, {"harin": [-10, 1.5, -90], "taeo": [-13, -1.5, -90]}, look="cs_hall",
      do=[hold("harin", "candle_h"), walk("harin", 3.0, 1.5, 0), walk("taeo", 0.0, -1.5, 0), fc("taeo", "kg_fear"),
          fc("harin", "sus"), fc("harin", "shock", "w6"), fc("taeo", "terror", "w6")],
      props=portraits("w5") + [pf("old1", -6.0)],
      shots=[sh(0, ["harin", "taeo"], "medium", "chest", -40, follow=True), sh("w5", "prop:pfold1", 0.32, "chest", 0,
                                                                                  world_az=True, el=0, move="push", amount=0.3, **PFS)],
      sfx=[["s_drone", 0.0, 0.3], ["ui_glitch_0", "w5", 0.3]]),
    # 22 그림 속 아이들은 모두 우리처럼 낡은 겨울 외투를 입고 있었다
    B(COR, {"harin": [2.0, 1.6, 170]}, look="cs_hall",
      do=[hold("harin", "candle_h"), fc("harin", "worried")],
      props=portraits() + [pf("old2", 6.0), pf("old3", 12.0)],
      shots=[sh(0, "prop:pfold2", 0.32, "chest", 15, world_az=True, el=0, **PFS), sh("w2", "prop:pfold3", 0.32, "chest", -15, world_az=True, el=0, **PFS),
             sh("w4", "harin", "close", "chest", 20)]),
    # 23 저 애들도... 여기 갇혔던 거야?
    B(COR, {"taeo": [0.6, 1.8, 10], "harin": [2.4, 1.2, -20]}, look="cs_hall",
      do=[pose("taeo", CLING, 0, keep=True), fc("taeo", "teary"), hold("harin", "candle_h"), fc("harin", "worried")],
      props=portraits(),
      shots=[sh(0, ["taeo", "harin"], "medium", "chest", 15, el=2, move="push", amount=0.15)]),
    # 24 그날 밤 처음으로 그것을 봤다: 기둥 뒤에서 몰래 보는 아이들
    B(HALL, {"harin": [10.2, 0.2, 110], "junho": [10.6, 2.9, 115], "dogyeom": [10.6, 5.4, 120]}, look="cs_midnight",
      do=[fc("harin", "terror"), fc("junho", "shock"), fc("dogyeom", "kg_stunned"), pose("harin", {"head.nod": -10, "torso.roll": -8}, 0, keep=True)],
      props=[themap("b", glow=True)],
      shots=[sh(0, ["harin", "junho"], "medium", "chest", 20, world_az=True, el=2, move="push", amount=0.2)],
      sfx=[["s_dark", 0.2, 0.5]]),
    # 25 자정마다 홀에 나타나 커다란 깃펜으로 지도를 고쳐 그리는 그림자
    B(HALL, {}, look="cs_midnight",
      props=[themap("b", glow=True), keeper(-6.0, -7.8, 200, "draw"), ink(0.4, "w6", 1), mk("kf", -5.0, -8.5, 0, 8, 12)],
      shots=[sh(0, "prop:kf", 1.5, "ground", -15, world_az=True, el=-6, fov=60), sh("w4", "prop:kf", 1.1, "chest", 30,
                                                                                    world_az=True, move="push", amount=0.2)],
      sfx=[["s_quill", 0.3, 0.6], ["s_quill", "w4", 0.6], ["s_drone", 0.0, 0.4]]),
    # 26 저게 우릴 가둔 놈이야!: 도겸이 촛대를 쥠
    B(HALL, {"dogyeom": [6.0, 0.5, 120], "harin": [8.0, 2.2, 110]}, look="cs_midnight",
      do=[hold("dogyeom", "candle_h"), fc("dogyeom", "kg_rage"), fc("harin", "shock")],
      props=[themap("b", glow=True), keeper(-6.0, -7.8, 200, "draw")],
      shots=[sh(0, "dogyeom", "close", "chest", -10, el=-4, move="push", amount=0.3)]),
    # 27 도겸이가 촛대를 들고 그림자에게 달려들었다
    B(HALL, {"dogyeom": [6.0, 0.5, 120]}, look="cs_midnight",
      do=[hold("dogyeom", "candle_h"), fc("dogyeom", "kg_battlecry"), dict(who="dogyeom", do="run", to=[-2.5, -5.5], at="w1")],
      props=[themap("b", glow=True), keeper(-6.0, -7.8, 200, "draw")],
      shots=[sh(0, "dogyeom", "medium", "chest", 20, world_az=True, follow=True, el=4), sh("w3", "dogyeom", "medium", "chest", 70, world_az=True, follow=True, el=4)],
      sfx=[["whoosh", "w1", 0.5]]),
    # 28 그런데 그림자는 피하지도 싸우지도 않았다
    B(HALL, {"dogyeom": [-2.5, -5.0, 130]}, look="cs_midnight",
      do=[hold("dogyeom", "candle_h"), fc("dogyeom", "kg_stunned"), pose("dogyeom", {"torso.pitch": -6, "head.nod": -20}, 0, keep=True)],
      props=[themap("b", glow=True), keeper(-6.0, -7.8, 200, "draw"), mk("kf", -5.0, -8.5, 0, 8, 12)],
      shots=[sh(0, ["dogyeom", "prop:kf"], "wide", "chest", -60, world_az=True, el=4), sh("w3", "dogyeom", "close", "chest", 60, el=2)],
      sfx=[["s_quill", 0.2, 0.5]]),
    # 29 그저 지도 한 칸에 작은 집 하나를 그렸다
    B(HALL, {}, look="cs_midnight",
      props=[themap("b", glow=True, hide="w3"), themap("c", glow=True, show="w3"), mapcell("housec", 5, 3, 3.6)],
      shots=[sh(0, "prop:housec", 0.8, "chest", 0, world_az=True, move="push", amount=0.25)],
      sfx=[["s_quill", 0.0, 0.6], ["s_chime", "w3", 0.45]], fx=[spark("w3", cell(5, 3)[0], -11.6, cell(5, 3)[1], n=8, area=1.5)]),
    # 30 다음 날 아침 그 칸에 문 하나가 생겨 있었다
    B(HALL, {"taeo": [6.0, 0.0, -150], "harin": [3.5, 1.0, -170], "somi": [1.5, 2.0, 170]}, look="cs_morning",
      do=[fc("taeo", "shock"), fc("harin", "shock"), fc("somi", "shock"), walk("taeo", 9.0, -7.0, "w3")],
      props=[themap("c"), P("home_door_closed", 10.5, -12.4, 0.0, name="door")],
      shots=[sh(0, ["prop:door", "taeo"], "wide", "chest", 10, world_az=True, el=6), sh("w4", ["taeo", "prop:door"], "wide", "chest", -25, world_az=True, el=6)],
      sfx=[["s_magicdoor", 0.1, 0.5]]),
    # 31 문 너머로 눈 쌓인 골목과 불 켜진 창문이 보였다
    B(HALL, {"taeo": [9.2, -7.5, 180]}, look="cs_morning",
      do=[fc("taeo", "shock")],
      props=[themap("c"), P("home_door_closed", 10.5, -12.4, 0.0, name="doorc", hide="w1"),
             P("home_door", 10.5, -12.4, 0.0, name="door", show="w1"), mk("doorf", 10.5, -12.0, 0.2, 5, 7)],
      shots=[sh(0, "prop:doorf", 1.0, "chest", 0, world_az=True, el=2, move="push", amount=0.3)],
      sfx=[["door_open_1", "w1", 0.5], ["s_chime", "w2", 0.35]]),
    # 32 우리 집이야! 저거 우리 집 대문이야!
    B(HALL, {"taeo": [8.6, -7.2, -20], "harin": [4.0, -4.4, -40]}, look="cs_morning",
      do=[fc("taeo", "joy"), dict(who="taeo", do="jump", dx=0, dy=0, height=1.6, at="w0"), dict(who="taeo", do="point", xy=[10.5, -12.4], at="w2"),
          fc("harin", "happy")],
      props=[themap("c"), P("home_door", 10.5, -12.4, 0.0, name="door")],
      shots=[sh(0, "taeo", "medium", "chest", 25, el=2, move="push", amount=0.3)],
      sfx=[["boing", "w0", 0.4]]),
    # 33 태오가 문을 지나자 문은 조용히 닫히고 사라졌다
    B(HALL, {"taeo": [9.0, -6.0, 0], "harin": [5.0, -3.0, -60], "somi": [3.4, -1.4, -50]}, look="cs_morning",
      do=[dict(who="taeo", do="wave", at=0), fc("taeo", "kg_tearsmile"), walk("taeo", 10.5, -10.8, "w1"),
          dict(who="taeo", do="hide", at="w3"), fc("harin", "teary"), fc("somi", "cry")],
      props=[themap("c"), P("home_door", 10.5, -12.4, 0.0, name="door", hide="w3"),
             P("home_door_closed", 10.5, -12.4, 0.0, name="doorc", show="w3", hide="w5")],
      shots=[sh(0, "taeo", "medium", "chest", 0, el=2), sh("w1", ["taeo", "harin"], "wide", "chest", 30, follow=True)],
      sfx=[["door_close_1", "w3", 0.5], ["s_magicdoor", "w5", 0.4]],
      fx=[spark("w5", 10.5, -12.0, 3.0, n=10, area=2.5)]),
    # 34 그제야 알았다. 성은 우리를 가두고 있던 게 아니었다
    B(HALL, {"harin": [3.0, -3.0, -20], "junho": [0.6, -1.4, 10], "somi": [5.0, -1.0, -40]}, look="cs_morning",
      do=[fc("harin", "kg_stunned"), fc("junho", "shock"), fc("somi", "teary"), pose("harin", {"head.nod": -6}, 0)],
      props=[themap("c")],
      shots=[sh(0, "harin", "close", "chest", 10, el=2, move="push", amount=0.15)]),
    # 35 길 잃은 아이를 한 명씩 집에 데려다주려고 매일 밤 길을 바꾸고 있었던 거다: 집으로 이어지는 지도
    B(HALL, {}, look="cs_hall",
      props=[themap("d", glow=True), ink(0.4, 3.0, 2), mk("mapf", 0, -11.8, 2.6, 15, 10), mk("hallf", 0, -3, 0, 30, 20)],
      shots=[sh(0, "prop:mapf", 0.8, "chest", 0, world_az=True, move="pull", amount=0.25),
             sh("w4", "prop:hallf", 1.0, "high", 15, world_az=True, el=30, move="pull", amount=0.2)],
      sfx=[["s_chime", 0.3, 0.35]]),
    # 36 소미, 준호, 도겸이. 하룻밤에 한 명씩 문이 생겼다
    B(HALL, {"somi": [9.0, -8.6, 0], "junho": [-9.6, -9.0, 0], "dogyeom": [9.0, -8.6, 0], "harin": [0.0, -2.0, 180]},
      look="cs_morning", close=[("somi", "dogyeom")],
      do=[fc("somi", "joy"), dict(who="somi", do="wave", at=0), fc("junho", "happy"), dict(who="junho", do="wave", at="w1"),
          fc("dogyeom", "kg_tearsmile"), dict(who="dogyeom", do="wave", at="w2"),
          dict(who="dogyeom", do="hide", at=0), dict(who="dogyeom", do="show", at="w2"), dict(who="somi", do="hide", at="w2")],
      props=[themap("d"), P("home_door_b", 10.5, -12.4, 0.0, name="door"), P("home_door", -10.5, -12.4, 0.0, name="door2")],
      shots=[sh(0, "somi", "medium", "chest", 0, el=2), sh("w1", "junho", "medium", "chest", 0, el=2),
             sh("w2", "dogyeom", "medium", "chest", 0, el=2), sh("w4", ["prop:door", "prop:door2"], "wide", "chest", 0, el=4)],
      sfx=[["s_magicdoor", "w4", 0.4]]),
    # 37 마지막 날 밤 나는 그림자에게 물었다
    B(HALL, {"harin": [2.0, 1.0, 140]}, look="cs_midnight",
      do=[fc("harin", "sad")],
      props=[themap("d", glow=True), keeper(-2.5, -4.5, -30, "down"), mk("kf", -2.5, -4.5, 0, 6, 12)],
      shots=[sh(0, ["harin", "prop:kf"], "wide", "chest", 20, world_az=True, el=4, move="push", amount=0.15)],
      sfx=[["s_drone", 0.0, 0.3]]),
    # 38 너는... 왜 집에 안 가?
    B(HALL, {"harin": [2.0, 1.0, 140]}, look="cs_midnight",
      do=[fc("harin", "teary"), pose("harin", LOOK_UP, 0, keep=True)],
      props=[themap("d", glow=True), keeper(-2.5, -4.5, -30, "down")],
      shots=[sh(0, "harin", "close", "chest", 30, el=-6)]),
    # 39 내 집은... 지도에 그려 줄 사람이 없었거든: 그림자 얼굴 (어둠 속 두 눈)
    B(HALL, {}, look="cs_midnight",
      props=[themap("d", glow=True), keeper(-2.5, -4.5, -30, "down"), mk("kface", -2.5, -4.5, 8.8, 3.0, 1.6)],
      shots=[sh(0, "prop:kface", 0.4, "chest", -30, world_az=True, el=-4, move="push", amount=0.2, face_y=0.45)]),
    # 40 그림자의 정체는 맨 첫 번째 초상화 속 아이였다: 그림자가 걷히고 낡은 외투의 아이
    B(HALL, {"boy": [-2.5, -4.5, -30], "harin": [2.0, 1.0, 140]}, look="cs_midnight",
      do=[dict(who="boy", do="hide", at=0), dict(who="boy", do="show", at="w1"), fc("boy", "sad"), fc("harin", "shock", "w1")],
      props=[themap("d", glow=True), keeper(-2.5, -4.5, -30, "down", hide="w1"), P("portrait_keeper", -10.5, -12.5, 6.0, name="portrait"), mk("pfk", -10.5, -12.0, 4.8, 3.0, 1.5), mk("kb", -2.5, -4.5, 0, 6, 12)],
      shots=[sh(0, "prop:kb", 0.85, "chest", 0, world_az=True, el=4), sh("w1+0.3", "boy", "medium", "chest", 35, el=2), sh("w3", "prop:pfk", 0.32, "chest", 0, world_az=True, el=0,
                                                         move="push", amount=0.2, **PFS)],
      sfx=[["s_magicdoor", "w1", 0.45]], fx=[spark("w1", -2.5, -4.5, 4.0, n=14, area=3.0)]),
    # 41 나는 깃펜을 들고 지도 맨 끝 칸에 작은 집 하나를 그려 줬다
    B(HALL, {"harin": [cell(1, 3)[0], -10.0, 180], "boy": [cell(1, 3)[0] + 3.0, -8.4, 150]}, look="cs_midnight",
      do=[hold("harin", "quill"), pose("harin", DRAW_UP, "w1", keep=True), fc("boy", "teary"), fc("harin", "kg_determined")],
      props=[themap("d", glow=True, hide="w5"), themap("e", glow=True, show="w5"), mapcell("house1", 1, 3, 3.6)],
      shots=[sh(0, ["harin", "boy"], "medium", "high", 35, world_az=True, el=18), sh("w5", "prop:house1", 0.8, "chest", 40, world_az=True, el=15)],
      sfx=[["s_quill", "w2", 0.6], ["s_chime", "w5", 0.45]], fx=[spark("w5", cell(1, 3)[0], -11.6, cell(1, 3)[1], n=8)]),
    # 42 그날 밤 문이 두 개 생겼다
    B(HALL, {"harin": [0.0, 0.0, 180], "boy": [1.8, 0.6, 170]}, look="cs_midnight",
      do=[fc("boy", "shock", "w2"), fc("harin", "happy", "w2")],
      props=[themap("e", glow=True), P("home_door", -10.5, -12.4, 0.0, name="door1", show="w2"),
             P("home_door_b", 10.5, -12.4, 0.0, name="door2", show="w2"), mk("wall", 0, -10, 0, 26, 10)],
      shots=[sh(0, ["harin", "boy", "prop:door1", "prop:door2"], "wide", "chest", 0, world_az=True, el=8, move="push", amount=0.1)],
      sfx=[["s_magicdoor", "w2", 0.6]], fx=[spark("w2", -10.5, -12.0, 3.0, n=8, area=2.0), spark("w2", 10.5, -12.0, 3.0, n=8, area=2.0)]),
    # 43 같이 가자. 이번엔 네 차례야
    B(HALL, {"harin": [0.0, 0.0, -60], "boy": [4.0, -0.9, 70]}, look="cs_midnight",
      do=[fc("harin", "happy"), pose("harin", OFFER, 0, keep=True), fc("boy", "kg_tearsmile", "w2"),
          pose("boy", {"larm.swing": 70, "larm.raise": 10}, "w3", keep=True)],
      props=[themap("e", glow=True), P("home_door", -10.5, -12.4, 0.0, name="door1"), P("home_door_b", 10.5, -12.4, 0.0, name="door2")],
      shots=[sh(0, ["harin", "boy"], "medium", "chest", 10, world_az=True, el=4, move="push", amount=0.15), sh("w2", "boy", "close", "chest", -50)]),
    # 44 다음 날 아침 성은 사라졌고 눈 위엔 집으로 가는 발자국 두 줄만
    B(FOREST, {}, look="cs_snowdawn",
      props=[P("footprints", 0.0, 6.0, 0.02, name="footprints"), mk("fp", 0, -4, 0, 6, 1.5), mk("sky", 0, -40, 0, 40, 30)],
      shots=[sh(0, "prop:fp", 0.3, "chest", 0, world_az=True, el=18, move="push", amount=0.15),
             sh("w6", "prop:fp", 0.12, "chest", 0, world_az=True, el=12, move="pull", amount=0.2)],
      sfx=[["s_chime", "w6", 0.25]]),
]
assert len(BEATS) == 45, len(BEATS)


# ------------------------------------------------------------------ 음악·목소리
MUSIC_DIR = "/mnt/project-files/11편_매일_밤_지도가_바뀌는_성/music/"
# 10편부터: 장면마다 곡을 바꿈 (모두 CC0). (시작 줄, 파일, 곡 안 시작 초, 음량 dB)
MUSIC = [(0, "1_성_mystery_glockenspiel.wav", 0.0, 0.0),
         (10, "2_함정_tense_orchestra.wav", 0.0, 0.0),
         (15, "3_규칙_whimsical_clarinet.wav", 0.0, 0.0),
         (21, "4_그림자_eerie_night.wav", 0.0, 2.0),
         (29, "5_문_emotional_strings.wav", 0.0, 0.0),
         (37, "6_엔딩_bittersweet_piano.wav", 0.0, 0.0)]


def fx_voice(x, spk):
    """그림자(성지기): 살짝 낮추고 짧은 메아리. 소미·태오: 살짝 높임 (아이 목소리)."""
    def rate(y, r):
        n = int(len(y) / r)
        return np.interp(np.linspace(0, len(y) - 1, n), np.arange(len(y)), y).astype(np.float32)
    if spk == "somi":
        return rate(x, 1.1)
    if spk == "taeo":
        return rate(x, 1.06)
    if spk != "keeper":
        return x
    y = rate(x, 0.94)
    out = np.zeros(len(y) + int(0.5 * SR), np.float32)
    out[:len(y)] += y
    for d, g in ((0.16, 0.25),):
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
    name = sys.argv[3] if len(sys.argv) > 3 else "map_castle"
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
        if L["spk"] == "keeper":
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
