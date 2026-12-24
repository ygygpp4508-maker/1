# -*- coding: utf-8 -*-
"""20편 "성적이 체력(HP)으로 보이는 학교, 꼴찌가 사실 불사신이었다" 인물. 완전 오리지널 학교·교복, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·애니·웹툰(로블록스 공식 에셋 등)의 인물·문양·교복을 따르지 않음 (학교 배지는 무늬 없는 둥근 방패, 별 배지 아님).

몸은 블록 몸 + 옷 칠하기(hp_color: 남색 블레이저 교복, 베이지 카디건, 담임 갈색 조끼),
머리는 hp_hair(20편 새 스타일 space_buns·neat_part·short_salt, 그 밖엔 tw_hair/wz_hair 스타일 그대로),
치마·리본은 상자 부품(몸에서 0.06+, 부품끼리 같은 방향 면 0.04+), 표정은 make_faces_hp.py (14~19편과 같은 원래 만화 표정).

    python hp_cast.py <engine_root> [name ...]
    python hp_cast.py --check     # 상자 부품 간격 + 메시 부품 검사(gr_cast 그대로)

주인공 다온: space_buns 산호빛 다홍 #C8503C (10~19편 주인공 헤어·색과 다름).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gr_cast as GR  # noqa: E402
import ng_hair  # noqa: E402
import hp_hair  # noqa: E402

MC = GR.MC
hexc, shade = GR.hexc, GR.shade
check_gaps = GR.check_gaps
_blot = GR._blot


def _in_shield(x, y, cx, cy, w=0.3, h=0.34):
    """둥근 방패 꼴 (위는 둥근 모서리 사각, 아래는 둥글게 좁아짐). 폭 0.3."""
    dx, dy = abs(x - cx), y - cy
    if dy > h / 2 or dy < -h / 2:
        return False
    if dy >= 0:
        return dx < w / 2 - max(0.0, dy - h / 2 + 0.05)
    t = -dy / (h / 2)
    return dx < (w / 2) * (1 - t * t) ** 0.5


# ------------------------------------------------------------------ 옷 칠하기 (모든 무늬 폭 0.1 이상, 가는 선·격자 없음)
def hp_color(part, p, n, spec):
    g = spec.get("hp")
    if not g:
        return None
    x, y, z = p
    front, back = n[2] < -0.5, n[2] > 0.5
    skin = hexc(spec["skin"])
    kind = g["kind"]
    C = {k: hexc(v) for k, v in g.items() if isinstance(v, str) and v.startswith("#")}
    if part == "Torso":
        if kind == "blazer":                                    # 남색 블레이저 + 흰 셔츠 V + 금색 단추 2 + 둥근 방패 배지
            B = C["blazer"]
            c = B.copy()
            v_w = 0.1 + (y - 0.1) * 0.55
            if front and y > 0.1 and abs(x) < v_w:
                c = C["shirt"]                                  # V 사이 흰 셔츠
                if g.get("tie") and abs(x) < 0.09 and y < 0.86:
                    c = C["tie"]                                # 남자: 넥타이 (리본 대신)
                if y > 0.86 and abs(x) < 0.3:
                    c = shade(C["shirt"], 0.9)                  # 셔츠 깃
            elif front and y > 0.1 and abs(x) < v_w + 0.12:
                c = shade(B, 0.8)                               # 옷깃(라펠) 띠 0.12
            if front and y <= 0.1 and abs(x) < 0.05:
                c = shade(B, 0.85)                              # 앞 여밈
            if front:
                for by in (-0.12, -0.46):
                    if (x - 0.12) ** 2 + (y - by) ** 2 < 0.085 ** 2:
                        c = C["button"]                         # 금색 단추 2개
                if _in_shield(x, y, -0.58, 0.42):
                    c = C["badge"]                              # 왼 가슴 학교 배지 (둥근 방패)
                if g.get("gold1") and (x - 0.55) ** 2 + (y - 0.42) ** 2 < 0.15 ** 2:
                    c = C["gold1"]                              # 은결: 1등 금색 배지 (오른 가슴)
                if abs(abs(x) - 0.55) < 0.22 and -0.64 < y < -0.52:
                    c = shade(B, 0.78)                          # 주머니 덮개
            if y < -0.88:
                c = shade(B, 0.86)                              # 아랫단
            return c
        if kind == "cardigan":                                  # 소리: 베이지 카디건 + 흰 셔츠, 앞 단추 3
            K = C["cardigan"]
            c = shade(K, _blot(x, y, z, spec["seed"], 0.94))
            if front and y > -0.2 and abs(x) < 0.16 + (y + 0.2) * 0.22:
                c = C["shirt"]
                if y > 0.86 and abs(x) < 0.32:
                    c = shade(C["shirt"], 0.9)
            elif front and abs(x) < 0.06 and y <= -0.2:
                c = shade(K, 0.82)                              # 앞 여밈
            if front and abs(x) < 0.3 and y <= -0.2:
                for by in (-0.36, -0.66):
                    if x ** 2 + (y - by) ** 2 < 0.075 ** 2:
                        c = C["button"]
            if front and _in_shield(x, y, -0.58, 0.42):
                c = C["badge"]
            if y < -0.84:
                c = shade(K, 0.84)                              # 고무단 (굵은 띠 하나)
            return c
        if kind == "vest":                                      # 담임: 흰 셔츠 + 넥타이 + 갈색 조끼 (단추 3)
            V = C["vest"]
            c = V.copy()
            if front and y > 0.0 and abs(x) < 0.12 + y * 0.42:
                c = C["shirt"]
                if abs(x) < 0.1 and y < 0.86:
                    c = C["tie"]
                if y > 0.86 and abs(x) < 0.32:
                    c = shade(C["shirt"], 0.9)
            if front and y <= 0.0:
                for by in (-0.2, -0.5):
                    if x ** 2 + (y - by) ** 2 < 0.07 ** 2:
                        c = shade(V, 0.62)
                if abs(x) < 0.04:
                    c = shade(V, 0.85)
            if y < -0.84:
                c = shade(V, 0.85)
            return c
        return None
    if part in ("Left Arm", "Right Arm"):
        if y < -0.72:
            return skin                                         # 손
        if kind == "blazer":
            return shade(C["blazer"], 0.82) if y < -0.6 else C["blazer"]      # 소맷단
        if kind == "cardigan":
            return shade(C["cardigan"], 0.84) if y < -0.56 else C["cardigan"]
        if kind == "vest":
            return shade(C["shirt"], 0.9) if y < -0.6 else C["shirt"]         # 셔츠 소매
    if part in ("Left Leg", "Right Leg"):
        S = C["shoe"]
        if y < -0.74:
            c = S if n[1] > -0.5 else shade(S, 0.55)
            if front and y > -0.86 and abs(x) < 0.3 and g.get("loafer"):
                c = shade(S, 0.78)                              # 로퍼 앞 덮개 띠
            return c
        if g.get("skirt"):
            if y > 0.45:
                return C["skirt_c"]                             # 치마 안쪽 (걸을 때 치마 밖으로 보여도 같은 색)
            if y < -0.1:
                return C["sock"]                                # 흰 무릎 양말
            if g.get("bandage") and part == g["bandage"] and front and -0.06 < y < 0.14 and abs(x) < 0.22:
                return C["band"]                                # 한쪽 무릎 반창고
            return skin
        return C["pants"] if y < 0.9 else shade(C["pants"], 0.75)
    return None


_prev = MC.kingdom_color


def _color(part, p, n, spec):
    c = hp_color(part, p, n, spec)
    if c is not None:
        return c
    return _prev(part, p, n, spec)


MC.kingdom_color = _color


# ------------------------------------------------------------------ 상자 부품 (몸통 좌표: x ±1, y ±1, z ±0.5, 앞 -z)
def skirt(col, pleat):
    """주름 치마: 몸통 아래로 엉덩이를 덮는 둘레(옆·앞뒤 몸에서 0.12) + 앞뒤·옆 주름 판(치마 면에서 0.07 바깥, 아래 0.04 더 길게).
    색은 단색(무늬 없음), 주름 판만 조금 어둡게."""
    out = [("Torso", [(0, -1.2, 0, 2.24, 0.56, 1.24)], col)]
    slats = []
    for x in (-0.84, -0.42, 0.0, 0.42, 0.84):
        slats.append((x, -1.24, -0.64, 0.2, 0.56, 0.1))            # 앞 (앞면 -0.69, 치마 앞면 -0.62)
        slats.append((x, -1.24, 0.64, 0.2, 0.56, 0.1))             # 뒤
    for zz in (-0.3, 0.3):
        slats.append((-1.16, -1.24, zz, 0.1, 0.56, 0.2))           # 옆 (옆면 1.21, 치마 옆면 1.12)
        slats.append((1.16, -1.24, zz, 0.1, 0.56, 0.2))
    out.append(("Torso", slats, pleat))
    return out


def ribbon(col, knot):
    """노란 리본 넥타이: 목 아래 나비 리본(몸 앞면 -0.5 에서 0.07 띄움) + 가운데 매듭(리본 앞면에서 0.05 앞)."""
    return [("Torso", [(-0.15, 0.72, -0.6, 0.26, 0.22, 0.06), (0.15, 0.72, -0.6, 0.26, 0.22, 0.06)], col),
            ("Torso", [(0, 0.72, -0.63, 0.13, 0.15, 0.08)], knot)]


# ------------------------------------------------------------------ 인물 정의
def P(skin, hair, seed, height=1.0, extras=(), **hp):
    main = hp.get("blazer") or hp.get("cardigan") or hp.get("vest") or "#808080"
    return dict(skin=skin, height=height, shirt=dict(style="plain", color=main, accent=main), sleeves="long",
                pants=dict(color=hp.get("pants", hp.get("skirt_c", "#3a3a44")), shoes=hp.get("shoe", "#2a2a2a")),
                hair=dict(style="none", color=hair[1]), hp=hp, extras=list(extras), ng_hair=hair, seed=seed,
                glasses=False)


NAVY, NAVY_SKIRT, NAVY_PLEAT = "#23315A", "#545C70", "#474E60"
YELLOW, YELLOW_KNOT = "#F0C431", "#D9A91F"
GIRL = dict(kind="blazer", blazer=NAVY, shirt="#F4F4F0", button="#D8AE45", badge="#C9A23E", skirt=True, skirt_c=NAVY_SKIRT,
            sock="#F2F2EE", shoe="#6A4128", loafer=True)
BOY = dict(kind="blazer", blazer=NAVY, shirt="#F4F4F0", button="#D8AE45", badge="#C9A23E", tie="#2E3E6E",
           pants="#262E48", shoe="#1E1E22")


def girl_extras():
    return skirt(NAVY_SKIRT, NAVY_PLEAT) + ribbon(YELLOW, YELLOW_KNOT)


HP_CAST = {
    # 다온 15살 (주인공, 꼴찌 HP 0 -> 불사신): 산호빛 다홍 쪽머리 두 개, 남색 블레이저, 노란 리본, 회남색 주름 치마, 흰 무릎 양말, 갈색 로퍼, 오른 무릎 반창고
    "hp_daon": P("#F4D0AE", ("space_buns", "#C8503C"), 201, height=0.88, extras=girl_extras(),
                 bandage="Right Leg", band="#F6E8CC", **GIRL),
    # 은결 15살 (전교 1등 HP 9999): 단정한 옆 가르마 흑청색, 흰 셔츠 + 남색 블레이저 + 금색 1등 배지, 남색 바지, 검정 구두
    "hp_eun": P("#F1CCA8", ("neat_part", "#1E2A3A"), 202, height=0.92, gold1="#F5CB45", **BOY),
    # 소리 15살 (다온 짝꿍): 몸 앞으로 내린 긴 웨이브 밤색 + 채운 앞머리, 베이지 카디건 + 리본 + 치마
    "hp_sori": P("#F7D6BC", ("wavy_front_v2", "#6A3A22"), 203, height=0.86, extras=girl_extras(),
                 kind="cardigan", cardigan="#D9C49E", shirt="#F4F4F0", button="#8A6A44", badge="#C9A23E",
                 **{k: GIRL[k] for k in ("skirt", "skirt_c", "sock", "shoe", "loafer")}),
    # 담임 40대 남자: 짧은 회색 섞인 흑발, 갈색 조끼 + 흰 셔츠 + 짙은 자주 넥타이, 회색 바지, 검정 구두 (안경 없음)
    "hp_teacher": P("#E6B990", ("short_salt", "#5C5753"), 204, height=1.05,
                    kind="vest", vest="#7A5236", shirt="#EEF0F2", tie="#6E2A34", pants="#4E4E56", shoe="#1E1E22"),
}
# 반 친구 6명 (같은 교복, 남녀 섞음, 헤어·머리색 다양)
_CL = [("#F5D3B2", ("long_front_v2", "#241A16"), 0.87, "g"), ("#E8B48A", ("curly_crop", "#17130F"), 0.93, "b"),
       ("#F7D7B8", ("side_front_v2", "#A2662E"), 0.86, "g"), ("#EEC6A6", ("wavy_sweep", "#6E4A28"), 0.91, "b"),
       ("#C98D62", ("braid_front_v2", "#2A1E1A"), 0.88, "g"), ("#F2C9A0", ("undercut_v2", "#3A2C24"), 0.94, "b")]
for _i, (_sk, _h, _ht, _g) in enumerate(_CL):
    if _g == "g":
        HP_CAST["hp_class%d" % _i] = P(_sk, _h, 205 + _i, height=_ht, extras=girl_extras(), **GIRL)
    else:
        HP_CAST["hp_class%d" % _i] = P(_sk, _h, 205 + _i, height=_ht, **BOY)


# ------------------------------------------------------------------ 조립
def hair_mesh(spec):
    if not spec.get("ng_hair"):
        return None
    style, _col = spec["ng_hair"]
    return hp_hair.hair(style, spec["seed"])


def mesh_accessories(spec, hair_g=None):
    return []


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
    json.dump(av, open(os.path.join(out, "avatar.json"), "w"))
    print("built", name, "hair", (spec.get("ng_hair") or ["-"])[0], "acc", len(av["accessories"]), flush=True)


def mesh_check(name, spec):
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
        names = sys.argv[2:] or list(HP_CAST)
        for n in names:
            s = HP_CAST[n]
            for b in check_gaps(s) + mesh_check(n, s):
                nbad += 1
                print(n, b)
        print("check:", len(names), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in (sys.argv[2:] or list(HP_CAST)):
        build(eng, n, HP_CAST[n])
