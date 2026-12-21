# -*- coding: utf-8 -*-
"""19편 "죽으면 레벨 1로 돌아가는 탑 (999번 죽은 소년)" 인물. 완전 오리지널 판타지 탑 모험가들, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임(로블록스 공식 에셋, 다른 게임·애니)의 인물·문양·의상을 따르지 않음.

몸은 블록 몸 + 옷 칠하기(tw_color: 낡은 초보 튜닉, 판금 갑옷, 마법사 로브, 가죽 방패병, 길드 경갑, 마을 옷),
머리는 tw_hair(19편 새 머릿결: curly_tousle, *_v2 여자 헤어 등, 옛 wz_hair 스타일도 그대로 부를 수 있음),
목도리·칼집·턱수염은 매끈한 메시(이 파일), 망토·어깨갑은 상자 부품(15편 방식),
표정은 make_faces_tw.py (14~18편과 같은 원래 만화 표정, tw_<사람>_<표정>).

    python tw_cast.py <engine_root> [name ...]
    python tw_cast.py --check     # 상자 부품 간격(몸 0.06, 부품끼리 0.04) + 메시 부품 검사(gr_cast.mesh_check 그대로)

주인공 시우: straight_fringe 은빛 일자 머리 (코르소 요청으로 곱슬에서 바꿈) 흰머리 #D9DCE2 (999번 죽어서 하얗게 셈). 10~18편 주인공 헤어·색과 다름.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gr_cast as GR  # noqa: E402  (Mesh, 메시 검사, 옷 칠하기 체인)
import game_cast as GM  # noqa: E402  (망토·어깨갑 상자 부품)
import ng_hair  # noqa: E402
import tw_hair  # noqa: E402
from ng_hair import Hair  # noqa: E402

CV, MC = GR.CV, GR.MC
hexc, shade, Mesh = GR.hexc, GR.shade, GR.Mesh
sdf_head, on_surface = GR.sdf_head, GR.on_surface
check_gaps = GR.check_gaps
_ss, _blot = GR._ss, GR._blot


# ------------------------------------------------------------------ 옷 칠하기 (모든 무늬 폭 0.1 이상, 가는 선 없음)
def tw_color(part, p, n, spec):
    g = spec.get("tw")
    if not g:
        return None
    x, y, z = p
    front, back = n[2] < -0.5, n[2] > 0.5
    skin = hexc(spec["skin"])
    kind = g["kind"]
    C = {k: hexc(v) for k, v in g.items() if isinstance(v, str) and v.startswith("#")}
    seed = spec["seed"]
    if part == "Torso":
        if kind == "starter":                                   # 시우: 빛바랜 회갈색 튜닉 + 가죽 띠(허리, 어깨 사선)
            T = C["tunic"]
            c = shade(T, _blot(x, y, z, seed, 0.88))
            if front and y > 0.62 and abs(x) < 0.3 - (1.0 - y) * 0.3:
                c = skin                                        # 좁은 V 목
            if front and 0.62 >= y > 0.0 and abs(x) < 0.06 + 0.0 * y:
                c = shade(T, 0.8)                               # 앞 여밈
            if front and abs(x - 0.55) < 0.17 and -0.3 < y < 0.05:
                c = C["patch"]                                  # 덧댄 천 조각
            if y < -0.86:
                c = shade(T, 0.8)                               # 아랫단
            if abs((x - y * 0.9) - 0.05) < 0.14 and (front or back):
                c = C["strap"]                                  # 어깨 사선 가죽 띠 (오른 어깨 -> 왼 허리)
            if -0.66 < y < -0.44:
                c = C["strap"]                                  # 허리 띠
                if front and abs(x) < 0.15:
                    c = C["buckle"]
            return c
        if kind == "plate":                                     # 레온·길드원: 판금 갑옷 (가슴판, 배 띠, 금색 테)
            S = C["plate"]
            c = S.copy()
            if front or back:
                if y > 0.15:
                    c = shade(S, 1.08 if abs(x) > 0.12 else 0.92)   # 가슴판 + 가운데 등줄
                else:
                    band = int(math.floor((y + 1.0) / 0.24)) % 2
                    c = shade(S, 0.94 if band else 1.02)        # 배 겹판 (한 줄 0.24)
            if y > 0.84:
                c = C["trim"]                                   # 목 테
            if -0.68 < y < -0.48:
                c = C["belt"]
                if front and abs(x) < 0.16:
                    c = C["trim"]
            if front and abs(x) < 0.1 and 0.25 < y < 0.84 and g.get("emblem"):
                c = C["trim"]                                   # 가슴 금색 세로 띠
            if y < -0.84:
                c = C["trim"]
            return c
        if kind == "mage":                                      # 미아: 청록 로브 + 금색 테
            R = C["robe"]
            c = R.copy()
            if front and y > 0.4 and abs(x) < 0.12 + (y - 0.4) * 0.5:
                c = shade(R, 0.72)                              # V 목선 안쪽
                if y > 0.62 and abs(x) < 0.08 + (y - 0.62) * 0.4:
                    c = skin
            if front and abs(x) < 0.1 and y <= 0.4:
                c = C["trim"]                                   # 앞 금색 띠
            if -0.6 < y < -0.4:
                c = C["sash"]
            if y < -0.86:
                c = C["trim"]
            return c
        if kind == "leather":                                   # 보르: 두꺼운 가죽 상의 (큰 덧판), 굵은 허리띠
            L = C["leather"]
            c = shade(L, _blot(x, y, z, seed, 0.9))
            if (front or back) and abs(x) < 0.55 and 0.05 < y < 0.8:
                c = shade(L, 1.15)                              # 가슴 덧판
            if (front or back) and abs(abs(x) - 0.55) < 0.06 and 0.05 < y < 0.8:
                c = shade(L, 0.75)                              # 덧판 테두리
            if -0.74 < y < -0.44:
                c = C["belt"]
                if front and abs(x) < 0.2:
                    c = C["buckle"]
            if y > 0.86:
                c = shade(L, 0.8)
            return c
        if kind == "town":                                      # 광장 사람들: 튜닉 (+ 앞 열린 조끼) + 허리띠
            T = C["tunic"]
            c = T.copy()
            if "vest" in C and not (front and abs(x) < 0.36):
                c = C["vest"].copy()
                if front and abs(abs(x) - 0.36) < 0.06:
                    c = shade(C["vest"], 0.78)
            if y > 0.84:
                c = shade(T, 0.82)
            if -0.64 < y < -0.46:
                c = C["belt"]
            return c
        return None
    if part in ("Left Arm", "Right Arm"):
        if y < -0.72 and not g.get("gloves"):
            return skin
        if kind == "starter":
            if y < -0.5:
                return C["wrap"]                                # 손목 감은 천
            return shade(C["tunic"], _blot(x + 3, y, z, seed + 1, 0.9))
        if kind == "plate":
            if y < -0.56:
                return C.get("glove", shade(C["plate"], 0.7))
            if -0.1 < y < 0.12:
                return shade(C["plate"], 0.8)                   # 팔꿈치 이음
            return C["plate"] if y > 0.12 else shade(C["plate"], 0.95)
        if kind == "mage":
            return C["trim"] if y < -0.56 else C["robe"]
        if kind == "leather":
            return C["leather"] if y > -0.1 else (C["wrap"] if y > -0.56 else skin)
        if kind == "town":
            if g.get("short_sleeve"):
                return C["tunic"] if y > 0.3 else skin
            return C["tunic"] if y > -0.5 else shade(C["tunic"], 0.85)
    if part in ("Left Leg", "Right Leg"):
        Pn = C["pants"]
        B = C["boots"]
        if kind == "starter":
            if y < -0.56:
                c = shade(B, _blot(x, y + 5, z, seed + 3, 0.86))
                if -0.66 < y < -0.56:
                    c = shade(B, 1.2)                           # 접힌 장화 목
                if n[1] < -0.5:
                    c = shade(B, 0.6)
                return c
            if front and -0.4 < y < -0.08 and abs(x) < 0.34:
                return C["knee"]                                # 무릎 덧댐
            return shade(Pn, _blot(x, y + 2, z, seed + 2, 0.9))
        if y < -0.56:
            return B if n[1] > -0.5 else shade(B, 0.6)
        if kind == "plate" and front and y < 0.0:
            return C.get("greave", shade(C["plate"], 0.9))       # 정강이 받이
        return Pn
    return None


_prev = MC.kingdom_color


def _color(part, p, n, spec):
    c = tw_color(part, p, n, spec)
    if c is not None:
        return c
    return _prev(part, p, n, spec)


MC.kingdom_color = _color


# ------------------------------------------------------------------ 메시 부품
def scarf(col_tail_split=True):
    """시우: 낡은 붉은 목도리. 목 둘레 고리(머리에서 0.05+, 몸통 윗면으로 살짝 파고듦) + 앞 오른쪽에 늘어진 두 끝(갈라짐).
    끝은 몸통 앞면 -0.5 에서 0.12 이상 앞."""
    out = []
    for k, (yc, rx, rz, w) in enumerate(((1.0, 0.86, 0.78, 0.26),)):   # 목에 감은 두툼한 천 띠 (주름 굴곡)
        H = Hair(31 + k)
        c = []
        for i in range(59):
            a = math.pi - 0.2 + (2 * math.pi + 0.4) * i / 58            # 이음매는 목 뒤 (머리에 가려짐), 끝을 조금 겹쳐 틈 없게
            fold = 1.0 + 0.025 * math.sin(a * 5 + k)
            c.append(np.array([math.sin(a) * rx * fold, yc + 0.04 * math.cos(a + k), -math.cos(a) * rz * fold]))
        H.add(c, w, 0.14, lambda c_: np.array([c_[0], 0.0, c_[2]]) / max(1e-6, math.hypot(c_[0], c_[2])), taper=0.0)
        out.append((H.mesh(), "ring"))
    for dx, L, dz in ((0.26, 0.62, 0.0), (0.56, 0.5, -0.05)):           # 길이 다른 두 끝 (갈라진 끝, 사이 0.05+)
        H = Hair(7 + int(dx * 100))
        c = []
        for s in np.linspace(0, 1, 14):
            c.append(np.array([dx + 0.06 * s, 0.96 - L * s - 0.05 * s * s, -0.94 + 0.2 * s + dz * s]))
        H.add(c, 0.25, 0.05, lambda c_: np.array([0, 0, -1.0]), taper=0.1)
        out.append((H.mesh(), "tail"))
    return out


def back_sword(z=0.7, blade="#8E6A44", grip="#4E3424", guard="#6A4A2E", band="#3A2A1E", left=-1.0, right=0.82):
    """허리 뒤에 가로로 찬 검 (gr_cast.scabbard 꼴, 색·깊이만 바꿈). 망토가 있으면 z 를 망토 바깥으로."""
    out = []
    a = np.array([left, -0.82, z])
    b = np.array([right, -0.62, z])
    m = Mesh()
    m.tube([a + (b - a) * s for s in np.linspace(0, 1, 16)], lambda s: 0.085 if s > 0.06 else 0.06 + 0.025 * s / 0.06,
           seg=12)
    out.append((m.mesh(), blade))
    d = (b - a) / np.linalg.norm(b - a)
    for s in (0.25, 0.75):
        r = Mesh()
        c = a + (b - a) * s
        r.tube([c - d * 0.06, c + d * 0.06], 0.125, seg=12)
        out.append((r.mesh(), band))
    g = Mesh()
    g.tube([b - d * 0.02, b + d * 0.05], 0.16, seg=16)
    out.append((g.mesh(), guard))
    h = Mesh()
    h.tube([b + d * 0.035, b + d * 0.5], 0.07, seg=10)
    out.append((h.mesh(), grip))
    p = Mesh()
    p.tube([b + d * 0.46, b + d * 0.56], 0.088, seg=10)
    out.append((p.mesh(), guard))
    return out


def short_beard(seed=9):
    """보르: 짧은 턱수염. 턱선(귀 아래 -> 턱 -> 반대쪽)을 따라 짧은 가닥, 층마다 얼굴 면에서 0.05/0.065/0.08 띄움.
    입(|x|<0.15, y -0.395..-0.23) 앞은 지나지 않고, 몸통 윗면(y -0.5) 아래로 많이 내려가지 않음."""
    H = Hair(seed)
    rng = H.rng
    n = 34
    for layer in range(3):
        gap = 0.05 + 0.015 * layer
        for k in range(n):
            t = min(1.0, (k + 0.5 * (layer % 2)) / (n - 1) * 2 - 1)    # -1..1 (왼 귀 -> 턱 -> 오른 귀)
            az = t * math.radians(88)
            y0 = -0.1 - 0.3 * (1 - abs(t)) ** 0.8                     # 옆(구레나룻)은 높게, 턱 앞은 낮게
            if abs(math.sin(az) * 0.6) < 0.17:
                y0 = min(y0, -0.41)
            L = rng.uniform(0.18, 0.24) * (1.0 if layer < 2 else 0.8)
            pts = []
            for s in np.linspace(0, 1, 10):
                y = max(-0.57, y0 - L * s)
                q = on_surface(np.array([math.sin(az) * 0.6, y, -math.cos(az) * 0.6]), gap + 0.01 * s)
                pts.append(q)
            H.add(pts, rng.uniform(0.07, 0.09), 0.035, lambda c: ng_hair.grad(c), taper=0.6)
    return H.mesh()


# ------------------------------------------------------------------ 인물 정의
def T(skin, hair, seed, height=1.0, extras=(), scarf=False, sword=None, beard=False, cape=None, **tw):
    main = tw.get("tunic") or tw.get("plate") or tw.get("robe") or tw.get("leather") or "#808080"
    return dict(skin=skin, height=height, shirt=dict(style="plain", color=main, accent=main), sleeves="long",
                pants=dict(color=tw.get("pants", "#3a3a44"), shoes=tw.get("boots", "#3a2e26")),
                hair=dict(style="none", color=hair[1]), tw=tw, extras=list(extras), ng_hair=hair, seed=seed,
                glasses=False, scarf=scarf, sword=sword, beard=beard)


def cape_parts(col, clasp, L=1.7, front_bar=True):
    """망토. front_bar=False 면 어깨 걸이가 몸 앞으로 나오지 않음(어깨 위 뒤쪽만, 망토 뒷면에서 0.06 밖)."""
    out = [("Torso", [GM.cape(L)[0], (0, 1.05, 0.36, 1.9, 0.1, 0.72)], col)]
    if front_bar:
        out.append(("Torso", GM.cape_clasp(), clasp))           # 가슴 앞 금색 걸쇠 두 개
    return out


def pads(col, arms=("Left Arm", "Right Arm")):
    return [(a, GM.shoulder_pad(1), col) for a in arms]


def bulk_arms(col):
    """보르: 굵은 팔(가죽 소매색) + 그 위 쇠 어깨갑 2단 (팔 덧판 면에서 0.06+, 단끼리 0.04+)."""
    out = []
    for part, sx in (("Left Arm", -1), ("Right Arm", 1)):
        xc = sx * 0.04
        out.append((part, [(xc, 0.23, 0.0, 1.16, 1.7, 1.14)], col))
    return out


def bor_pads(col):
    out = []
    for part, sx in (("Left Arm", -1), ("Right Arm", 1)):
        xc = sx * 0.06
        out.append((part, [(xc, 0.93, 0.0, 1.42, 0.42, 1.32), (xc, 1.24, 0.0, 1.52, 0.12, 1.42)], col))
    return out


STARTER = dict(kind="starter", tunic="#8C7E6C", patch="#A08E74", strap="#6A4A30", buckle="#B8A070", wrap="#C8BCA4",
               pants="#5A5048", knee="#78685A", boots="#4E3A2A")
GUILD_BLUE, GUILD_GOLD = "#1F3B7A", "#D4AE4C"

TW_CAST = {
    # 시우 14살 (주인공, 999번 죽음): 은빛 곱슬 curly_tousle, 낡은 초보 튜닉 + 가죽 띠, 붉은 목도리, 무릎 덧댄 바지, 낡은 장화, 허리 뒤 나무 검
    "tw_siu": T("#F2CDA8", ("straight_fringe", "#D9DCE2"), 191, height=0.86, scarf=True, sword="wood", **STARTER),
    # 시우 (레벨 1000 보상): 같은 몸 + 흰 망토 금색 테 + 금색 어깨 장식
    "tw_siu_hero": T("#F2CDA8", ("straight_fringe", "#D9DCE2"), 191, height=0.86, scarf=True, sword="wood",
                     extras=[("Torso", [GM.cape(1.55)[0], (0, 1.05, 0.36, 1.9, 0.1, 0.72)], "#F4F1E8"), ("Torso", [(0, 0.2, 0.73, 2.2, 0.16, 0.06)], "#E8BE48"),
                             ("Torso", [(0, -0.62, 0.73, 2.2, 0.16, 0.06)], "#E8BE48"),
                             ("Torso", GM.cape_clasp(), "#E2B443")] + pads("#E2B443"), **STARTER),
    # 레온 20대 길드장 (Lv 87): 은빛 판금 + 짙은 파란 망토 금색 테, swept_back 짙은 금갈색, 허리 뒤 긴 검(망토 바깥)
    "tw_leon": T("#EDC4A0", ("swept_back", "#6E5426"), 192, height=1.08, sword="leon",
                 extras=cape_parts(GUILD_BLUE, GUILD_GOLD, 1.9) + pads("#C8CED8")
                 + [(l, GM.boot_cuff(), "#C8CED8") for l in ("Left Leg", "Right Leg")],
                 kind="plate", plate="#B8BFCA", trim=GUILD_GOLD, belt="#2A3048", glove="#3A4058", emblem=True,
                 pants="#2A3048", boots="#3A3A48", greave="#A8B0BC"),
    # 미아 20대 마법사: long_front_v2 자두빛 보라, 청록 로브 + 금색 테, 짧은 망토
    "tw_mia": T("#F6D4BA", ("long_front_v2", "#4A2448"), 193, height=0.96,
                extras=cape_parts("#14504F", "#D4AE4C", 1.15, front_bar=False) + [(l, GM.robe_skirt(), "#1C7472") for l in ("Left Leg", "Right Leg")],
                kind="mage", robe="#1E7C7A", trim="#D4AE4C", sash="#D4AE4C", pants="#1E7C7A", boots="#3A2A24"),
    # 보르 30대 방패병: undercut 적갈색 + 짧은 턱수염, 갈색 가죽 + 쇠 어깨갑, 굵은 팔
    "tw_bor": T("#D9A47A", ("undercut_v2", "#7A3A22"), 194, height=1.15, beard=True,
                extras=bulk_arms("#6A4630") + bor_pads("#7C828C"),
                kind="leather", leather="#6E4A2E", belt="#3A2A1E", buckle="#9AA0A8", wrap="#C8B898", pants="#4A3A2E",
                boots="#2E2620"),
}
# 레온 길드원 4명 (파란 망토 통일, 은빛 경갑): 남녀 섞음
_GU = [("#F4D2B4", ("high_pony", "#2A1A14"), 0.95, "#A8B0BC"), ("#E2AE84", ("side_part", "#1A1A1E"), 1.03, "#B0B6C0"),
       ("#F6D6BE", ("side_front_v2", "#C07A3A"), 0.94, "#A8B0BC"), ("#C98D62", ("wavy_short", "#3A2418"), 1.05, "#B0B6C0")]
for _i, (_sk, _h, _ht, _pl) in enumerate(_GU):
    TW_CAST["tw_guild%d" % _i] = T(_sk, _h, 195 + _i, height=_ht,
                                   extras=cape_parts(GUILD_BLUE, GUILD_GOLD, 1.6),
                                   kind="plate", plate=_pl, trim=GUILD_GOLD, belt="#2A3048", glove="#3A4058",
                                   pants="#2E3448", boots="#3A3A48")
# 탑 앞 광장 모험가·구경꾼 6명 (옷·헤어 다양, 남녀 섞음, 하나는 15편 curly_short 그대로)
_TO = [("#EEC6A6", ("curly_short", "#3A2A1E"), 0.98, dict(tunic="#5E7A4A", vest="#6A4A30", belt="#3A2E26", pants="#4A4038")),
       ("#F7D7B8", ("wavy_front_v2", "#8A5A2E"), 0.93, dict(tunic="#B86A4A", belt="#5A3A28", pants="#4A3A36", short_sleeve=True)),
       ("#C98D62", ("curly_crop", "#141210"), 1.02, dict(tunic="#3E5E7E", belt="#2E2A26", pants="#3A3A40")),
       ("#F2C9A0", ("braid_front_v2", "#1E1A18"), 0.95, dict(tunic="#8A6AA0", vest="#4A3A5A", belt="#3A2E3A", pants="#3E3446")),
       ("#E8B48A", ("wavy_sweep", "#6A4A1E"), 1.0, dict(tunic="#A89060", belt="#4A3A26", pants="#5A4A3A", short_sleeve=True)),
       ("#F5D3B2", ("bob_bangs", "#B8B4B0"), 0.92, dict(tunic="#C8B48A", vest="#6E3A3A", belt="#3E2E26", pants="#4A403A"))]
for _i, (_sk, _h, _ht, _c) in enumerate(_TO):
    TW_CAST["tw_town%d" % _i] = T(_sk, _h, 199 + _i, height=_ht, kind="town", boots="#3A2E26", **_c)


# ------------------------------------------------------------------ 조립
def hair_mesh(spec):
    if not spec.get("ng_hair"):
        return None
    style, _col = spec["ng_hair"]
    return tw_hair.hair(style, spec["seed"])


def mesh_accessories(spec, hair_g=None):
    """(부위, 메시, 색, 종류). 종류: dive(일부러 몸속으로 들어가는 끝) / stache(얼굴 털) / plain."""
    out = []
    if spec.get("scarf"):
        for g, k in scarf():
            out.append(("Torso", g, "#A8352E" if k == "ring" else "#962E28", "dive" if k == "ring" else "plain"))
    if spec.get("sword") == "wood":
        out += [("Torso", g, c, "plain") for g, c in back_sword(0.7)]
    elif spec.get("sword") == "leon":                          # 망토(0.58..0.66) 바깥으로
        out += [("Torso", g, c, "plain") for g, c in back_sword(0.84, blade="#24304E", grip="#2A2A34", guard="#D4AE4C",
                                                                band="#D4AE4C", left=-1.05, right=0.86)]
    if spec.get("beard"):
        out.append(("Head", short_beard(spec["seed"]), spec["ng_hair"][1], "stache"))
    return out


def build(eng, name, spec):
    MC.build(eng, name, spec)
    out = os.path.join(eng, "assets", "avatars_classic", name)
    av = json.load(open(os.path.join(out, "avatar.json")))
    g = hair_mesh(spec)
    if g is not None:
        ng_hair.strand_texture(os.path.join(out, "hair.png"), seed=spec["seed"],
                               contrast=0.6 if hexc(spec["ng_hair"][1]).mean() < 120 else 0.25)
        av["accessories"].insert(0, dict(id=name + "_ghair", name="Hair", part="Head", texture="hair.png",
                                         tint=[float(v) for v in hexc(spec["ng_hair"][1]) / 255.0], **g))
    for i, (part, mg, col, kind) in enumerate(mesh_accessories(spec, g)):
        av["accessories"].append(dict(id="%s_m%d" % (name, i), name="Gear%d" % i, part=part, texture=None,
                                      tint=[float(v) for v in hexc(col) / 255.0],
                                      **{k: mg[k] for k in ("verts", "normals", "uvs", "faces")}))
    json.dump(av, open(os.path.join(out, "avatar.json"), "w"))
    print("built", name, "hair", (spec.get("ng_hair") or ["-"])[0], "acc", len(av["accessories"]), flush=True)


def mesh_check(name, spec):
    """gr_cast.mesh_check 를 이 파일의 머리·부품으로 돌림."""
    ph, pa = GR.hair_mesh, GR.mesh_accessories
    GR.hair_mesh, GR.mesh_accessories = hair_mesh, mesh_accessories
    try:
        return GR.mesh_check(name, spec)
    finally:
        GR.hair_mesh, GR.mesh_accessories = ph, pa


if __name__ == "__main__":
    eng = sys.argv[1]
    if eng == "--check":
        nbad = 0
        names = sys.argv[2:] or list(TW_CAST)
        for n in names:
            s = TW_CAST[n]
            for b in check_gaps(s) + mesh_check(n, s):
                nbad += 1
                print(n, b)
        print("check:", len(names), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in (sys.argv[2:] or list(TW_CAST)):
        build(eng, n, TW_CAST[n])
