"""battlefield: 청람 성벽 바깥 들판 (전쟁, 성벽 붕괴, 형제의 대면). 메타데이터 battlefield.json.

배우는 원점 주변 흙길 들판. 뒤(-y)로 청람 성벽(y -24..-20, 높이 18, 총안, 탑), 성벽 위 병사 자리.
앞쪽(+y, 카메라 뒤 / az 180 으로 보면) 언덕 너머 적군 진영: 붉은 천막, 깃발, 바위. 멀리 산맥.
성벽이 무너지는 연출은 소품 wall_chunk / cut_line / rubble 로 한다. 룩: day, dusk(전쟁 끝), night.
"""
import math

import maze_kit as M
import sets as S
from sets import Batch, mat, emit_mat, plane, _noise_mat

import importlib.util as _iu
import os as _os
_sp = _iu.spec_from_file_location("kingdom_plaza", _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "kingdom_plaza.py"))
KP = _iu.module_from_spec(_sp)
_sp.loader.exec_module(KP)

WY0, WY1 = -24.0, -20.0
WH = 18.0


def build(rng, lk):
    m = M.materials(lk)
    night = m["night"]
    plane("bf_grass", -900, -900, 900, 900, 0.0, m["grass"])
    G = Batch("bf_ground")
    G.box((0, 20.0, 0.04), (16, 120, 0.08), m["dirt"])                       # 성문에서 나오는 흙길
    for i in range(40):                                                      # 흙 자국, 풀 덤불
        x, y = rng.uniform(-70, 70), rng.uniform(-16, 70)
        G.box((x, y, 0.05), (rng.uniform(2, 6), rng.uniform(2, 5), 0.1), m["dirt"], yaw=rng.uniform(0, 90))
    G.build(shadows=False)

    stone, cap = m["stone"], m["cap"]
    roof = mat("bf_roof", "#2e5fb8", 0.7)
    blue = mat("bf_blue", "#2e6fd0", 0.7)
    white = mat("bf_white", "#f4f4f4", 0.6)
    B = Batch("bf_wall")
    for (x0, x1) in ((-140.0, -7.0), (7.0, 140.0)):
        B.box(((x0 + x1) / 2, (WY0 + WY1) / 2, WH / 2), (x1 - x0, WY1 - WY0, WH), stone)
        B.box(((x0 + x1) / 2, (WY0 + WY1) / 2, WH + 0.3), (x1 - x0, WY1 - WY0 + 0.6, 0.6), cap)
        KP.crenel(B, x0, x1, WY1 - 0.4, WH, cap, depth=1.2)
        B.box(((x0 + x1) / 2, (WY0 + WY1) / 2, 0.6), (x1 - x0 + 0.5, WY1 - WY0 + 0.5, 1.2), m["moss"])
    B.box((0, (WY0 + WY1) / 2, WH + 2.5), (15.0, WY1 - WY0 + 1.0, 5.0), stone)
    B.box((0, WY0 - 3.0, 5.5), (13.0, 6.0, 11.0), mat("bf_gatein", "#3a3530", 0.9))
    gate = mat("bf_gate", "#6b4428", 0.8)
    B.box((0, WY1 + 0.2, 6.5), (13.6, 0.5, 13.0), gate)                     # 닫힌 성문
    iron = m["iron"]
    for z in (3.0, 7.0, 11.0):
        B.box((0, WY1 + 0.5, z), (13.8, 0.3, 0.6), iron)
    for x in (-30, -18, 18, 30, -55, 55):
        B.box((x, WY1 + 0.15, WH - 4.5), (4.0, 0.2, 7.0), blue)
        B.box((x, WY1 + 0.26, WH - 3.9), (0.5, 0.1, 4.2), white)
        B.box((x, WY1 + 0.26, WH - 2.9), (2.0, 0.1, 0.45), white)
    for x in (-11.0, 11.0, -44.0, 44.0, -90.0, 90.0):
        KP.tower(B, x, (WY0 + WY1) / 2, 4.8, WH + 7.0, stone, roof, cap, blue)
    for (x, z, w, h) in ((-26, 8, 0.5, 6), (31, 12, 0.4, 8), (-60, 6, 0.5, 5)):
        B.box((x, WY1 + 0.1, z), (w, 0.2, h), m["crack"])
    B.box((0, -60, 20), (40, 20, 40), stone)                                 # 성 안 본성 (벽 너머로 보임)
    KP.tower(B, 0, -62, 6.5, 46.0, stone, roof, cap, blue)
    B.build()

    # 적군 진영 (+y 언덕): 언덕, 붉은 천막, 깃발
    E = Batch("bf_enemy")
    hill = _noise_mat("bf_hill", "#4f9a35", "#62ad44", scale=20.0, rough=0.9, bump=0.1)
    for (x, y, sx, sy, h) in ((-60, 120, 160, 70, 10), (70, 130, 180, 80, 14), (0, 170, 260, 80, 22),
                              (-120, 190, 160, 80, 30), (130, 200, 180, 90, 34)):
        for k in range(4):
            E.box((x, y, h * (k + 0.5) / 4), (sx * (1 - k * 0.2), sy * (1 - k * 0.2), h / 4), hill)
    tent = mat("bf_tent", "#8e1b24", 0.8)
    tent2 = mat("bf_tent2", "#3a2a2a", 0.8)
    for i in range(14):
        x, y = rng.uniform(-110, 110), rng.uniform(95, 140)
        s = rng.uniform(0.8, 1.3)
        E.cone((x, y, 0 if y < 110 else 6), 4.0 * s, 0.0, 6.0 * s, tent if i % 3 else tent2, sides=4,
               rot=math.pi / 4)
    pole = mat("bf_pole", "#2a1a12", 0.8)
    flag = mat("bf_rflag", "#8e1b24", 0.7)
    flame = emit_mat("bf_flame", "#f2a33a", 1.5)
    for i in range(18):
        x, y = -102 + i * 12 + rng.uniform(-3, 3), 88 + rng.uniform(-4, 6)
        E.box((x, y, 5.0), (0.3, 0.3, 10.0), pole)
        E.box((x + 1.3, y, 8.2), (2.4, 0.1, 3.2), flag)
        E.box((x + 1.3, y - 0.08, 8.0), (0.9, 0.05, 1.1), flame)
    rock = mat("bf_rock", "#8d8a84", 0.95)
    for i in range(26):
        x, y = rng.uniform(-90, 90), rng.uniform(-14, 80)
        if abs(x) < 14 and y < 40:
            continue
        s = rng.uniform(1.0, 3.2)
        E.box((x, y, s * 0.4), (s, s * 0.8, s * 0.8), rock, yaw=rng.uniform(0, 90))
    E.build()
    R = Batch("bf_far")
    KP.mountains(R, rng, mat("bf_snow", "#f4f7fb", 0.6), mat("bf_mrock", "#7d8aa0" if not night else "#3a4256", 0.95),
                 y=-420)
    KP.mountains(R, rng, mat("bf_snow", "#f4f7fb", 0.6), mat("bf_mrock2", "#8f9bb0" if not night else "#465068", 0.95),
                 y=480, n=8)
    R.build(shadows=False)
    pts = [(x, WY1 + 0.6, 10.0, 0, 1) for x in (-24, -10, 10, 24)]
    M.lanterns(pts, night or lk.get("name") == "dusk", energy=320.0)
    if night:
        M.fill_lights([(-8, 14, 9, 380), (8, 14, 9, 380), (0, 4, 10, 180), (0, -9, 8, 220)])
