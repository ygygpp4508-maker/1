# -*- coding: utf-8 -*-
"""24편 "무인도에 떨어진 라이벌 둘" 인물. 완전 오리지널, 전부 자체 디자인·직접 모델링(상업용 OK).
실제 게임·애니·영화의 인물·로고·의상을 따르지 않음.

dr_cast(23편)의 몸·옷 칠하기·메시 부품·검사를 그대로 쓰고, 교복·풀어 입은 셔츠·구명조끼·안경·콧등 밴드만 더함.
머리는 mu_hair (새 스타일 curtain_part, quiff_back), 표정은 make_faces_mu.py (원래 만화 표정).

    python mu_cast.py <engine_root> [name ...]
    python mu_cast.py --check [name ...]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cv_cast as CV  # noqa: E402
import dr_cast as DR  # noqa: E402
import mu_hair  # noqa: E402

MC, P, BTN = DR.MC, DR.P, DR.BTN
hexc, shade, prism = DR.hexc, DR.shade, DR.prism
ARMS, LEGS = DR.ARMS, DR.LEGS
DR.dr_hair = mu_hair


# ------------------------------------------------------------------ 옷 칠하기 (school: 반팔 교복, tank: 풀어 입은 셔츠 속 민소매)
def mu_color(part, p, n, spec):
    g = spec.get("dr") or {}
    if g.get("kind") not in ("school", "tank") or part in LEGS:
        return None
    x, y, z = p
    front = n[2] < -0.5
    skin, M = hexc(spec["skin"]), hexc(g["main"])
    if part == "Torso":
        if y < -0.8:
            return hexc(g.get("belt", g["pants"]))
        if g["kind"] == "tank" and front and abs(x) < (0.62 if y < 0.84 else 0.42):
            return skin if y > 0.5 and abs(x) < 0.1 + (y - 0.5) * 0.5 else hexc(g["tank"])
        if g["kind"] == "school" and not g.get("tee") and front and abs(x) < 0.13:
            return shade(M, 0.94)                               # 앞단
        return M
    if part in ARMS:
        return M if y > g.get("sleeve", 0.05) else skin
    return None


_prev = MC.kingdom_color


def _color(part, p, n, spec):
    c = mu_color(part, p, n, spec)
    return c if c is not None else _prev(part, p, n, spec)


MC.kingdom_color = _color


# ------------------------------------------------------------------ 옷 부품 (앞 -z)
def open_shell(col):
    """앞을 연 윗옷: 좌우 앞판 + 등판. 아랫단은 몸통보다 조금 길게."""
    return [("Torso", [(sx * 0.77, -0.07, 0, 0.6, 1.98, 1.22)], col) for sx in (-1, 1)] + \
           [("Torso", [(0, -0.125, 0.33, 1.94, 1.97, 0.66)], col)]


def sleeves(col, roll, y0, w=1.16, h=0.2):
    """소매 겉판 (어깨 ~ y0) + 접어 올린 단."""
    out = []
    for a in ARMS:
        out += [(a, [(0, (0.94 + y0) / 2, 0, w, 0.94 - y0, w)], col), (a, [(0, y0, 0, w + 0.12, h, w + 0.12)], roll)]
    return out


def flaps(col, z=-0.62, x0=0.07, dy=0.0):
    """셔츠 깃 두 쪽."""
    q = [(x0, 0.95), (x0 + 0.42, 0.95), (x0 + 0.47, 0.66), (x0 + 0.26, 0.52)]
    return [("Torso", (lambda s=s: prism([(s * x, y + dy) for x, y in q], z, z + 0.14)), col, "plain") for s in (-1, 1)]


def tie(col, knot):
    """짧고 도톰한 넥타이."""
    return [("Torso", lambda: prism([(-0.12, 0.66), (0.12, 0.66), (0.2, -0.12), (0, -0.34), (-0.2, -0.12)], -0.575, -0.46), col, "plain"),
            ("Torso", lambda: prism([(-0.16, 0.88), (0.16, 0.88), (0.1, 0.6), (-0.1, 0.6)], -0.68, -0.46), knot, "plain")]


def tube(path, r, closed=False, nv=12):
    """점 목록을 따라가는 둥근 관 (끝은 막음)."""
    C = np.array(path, float)
    n = len(C)
    V, N, F = [], [], []
    for i in range(n):
        a, b = (C[(i - 1) % n], C[(i + 1) % n]) if closed else (C[max(0, i - 1)], C[min(n - 1, i + 1)])
        t = (b - a) / np.linalg.norm(b - a)
        s = np.cross(t, [0, 0, 1.0] if abs(t[2]) < 0.9 else [0, 1.0, 0])
        s /= np.linalg.norm(s)
        u = np.cross(t, s)
        for k in range(nv):
            q = 2 * math.pi * k / nv
            d = s * math.cos(q) + u * math.sin(q)
            V.append(C[i] + d * r)
            N.append(d)
    for i in range(n if closed else n - 1):
        for k in range(nv):
            a, b, c, d = i * nv + k, ((i + 1) % n) * nv + k, ((i + 1) % n) * nv + (k + 1) % nv, i * nv + (k + 1) % nv
            F += [[a, b, c], [a, c, d]]
    f = F[0]
    if np.dot(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]), N[f[0]]) < 0:
        F = [q[::-1] for q in F]
    if not closed:
        for i, sg in ((0, -1), (n - 1, 1)):
            t = sg * (C[i] - C[i - sg])
            t = (C[i] - C[i - sg]) / np.linalg.norm(C[i] - C[i - sg])
            m = len(V)
            V.append(C[i] + t * r * 0.4)
            N.append(t)
            for k in range(nv):
                a, b = i * nv + k, i * nv + (k + 1) % nv
                ok = np.dot(np.cross(V[b] - V[a], V[m] - V[a]), t) > 0
                F.append([a, b, m] if ok else [b, a, m])
    return DR._finish(V, F, N)


GX, GY, GR_, GZ = 0.272, 0.0, 0.243, 0.735                      # 안경알 가운데 x, 높이, 반지름, 얼굴 축에서 거리


def glasses():
    """굵은 테의 둥근 안경 (렌즈 면 없음). 얼굴 곡면을 따라 살짝 휘고, 다리는 옆머리 속으로 들어감."""
    def at(x, y):
        a = x / GZ
        return [GZ * math.sin(a), y, -GZ * math.cos(a)]
    out = []
    for sx in (-1, 1):
        out.append(tube([at(sx * GX + GR_ * math.cos(t), GY + GR_ * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)], 0.032, True))
        e = GX + GR_
        out.append(tube([at(sx * e, GY + 0.04), at(sx * (e + 0.09), GY + 0.05), [sx * 0.69, GY + 0.06, -0.3], [sx * 0.63, GY + 0.05, -0.02]], 0.032))
    g = GX - GR_
    out.append(tube([at(x, GY + 0.05 + 0.025 * (1 - (x / g) ** 2)) for x in np.linspace(-g, g, 7)], 0.032))
    return DR.join(*out)


def nose_band(y=-0.125, w=0.42, h=0.115, r1=0.662, r0=0.61):
    """콧등에 가로로 붙인 밴드: 얼굴 곡면을 따라 휜 도톰한 조각, 양 끝은 둥글게."""
    nu, nv = 25, 9
    V, F = [], []
    for lay, r in ((0, r1), (1, r0)):
        for i in range(nu):
            u = -1 + 2 * i / (nu - 1)
            e = max(0.0, (abs(u) - 0.7) / 0.3)
            hh = h / 2 * max(0.12, math.sqrt(max(0.0, 1 - e * e)))
            for j in range(nv):
                v = -1 + 2 * j / (nv - 1)
                rr = r - (0.004 * max(abs(u), abs(v)) ** 6 if lay == 0 else 0)
                a = u * w / 2 / 0.63
                V.append(np.array([rr * math.sin(a), y + v * hh, -rr * math.cos(a)]))
    idx = lambda l, i, j: l * nu * nv + i * nv + j
    for l in (0, 1):
        for i in range(nu - 1):
            for j in range(nv - 1):
                q = [idx(l, i, j), idx(l, i + 1, j), idx(l, i + 1, j + 1), idx(l, i, j + 1)]
                F += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    ring = [(i, 0) for i in range(nu)] + [(nu - 1, j) for j in range(1, nv)] + [(i, nv - 1) for i in range(nu - 2, -1, -1)] + [(0, j) for j in range(nv - 2, 0, -1)]
    for k in range(len(ring)):
        a, b = ring[k], ring[(k + 1) % len(ring)]
        q = [idx(0, *a), idx(0, *b), idx(1, *b), idx(1, *a)]
        F += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    c = np.array([0, y, -0.6375])
    for k, f in enumerate(F):
        p = [V[i] for i in f]
        if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), sum(p) / 3 - c) < 0:
            F[k] = f[::-1]
    return DR._finish(V, F)


def life_vest(col, strap):
    """주황 구명조끼: 도톰한 앞판 둘 + 등판 + 가로 띠 둘 (글씨·로고 없음)."""
    out = [("Torso", [(sx * 0.545, 0.12, -0.32, 0.95, 1.5, 0.92)], col) for sx in (-1, 1)]
    out += [("Torso", [(0, 0.12, 0.36, 2.1, 1.62, 0.84)], col)]
    out += [("Torso", [(0, y, 0, 2.18, 0.17, 1.68)], strap) for y in (0.28, -0.3)]
    return out


# ------------------------------------------------------------------ 헬멧 (cv_cast 의 헬멧 껍질, 줄도 같은 흰색 계열)
def hair_mesh(spec):
    g = mu_hair.hair(spec["ng_hair"][0], spec["seed"])
    if spec.get("helmet"):
        g = CV.cut_hair(g, CV.rim_line(*CV.HATS["helmet"]["rim"]))
    return g


_macc = DR.mesh_accessories


def mesh_accessories(spec, hair_g=None):
    out = _macc(spec)
    if spec.get("helmet"):
        rim = CV.rim_line(*CV.HATS["helmet"]["rim"])
        off = CV.hat_offset(hair_mesh(spec), rim, base=0.06) + CV.HATS["helmet"]["extra"]
        for g, c in CV.hat_meshes("helmet", off, *spec["helmet"]):
            g = dict(g)
            _, N = DR.GR._vnormals(g)
            g["normals"] = [[float(v) for v in n] for n in N]
            g["uvs"] = [[0.5, 0.5]] * len(g["verts"])
            out.append(("Head", g, c, "grass"))
    return out


DR.hair_mesh, DR.mesh_accessories = hair_mesh, mesh_accessories


# ------------------------------------------------------------------ 인물 정의
WHITE, WHITE_D, NAVY, BLUE = "#F7F8FB", "#DFE5F0", "#2B3A66", "#2F6FD6"
SEO_SKIN, KANG_SKIN = "#F8D9BE", "#E9B78C"
SEO_HAIR, KANG_HAIR = ("curtain_part", "#E6BC78"), ("quiff_back", "#54342E")


def school(skin, hair, seed, height, girl=False, meshes=(), extras=(), shoe="#4A3428", light=0.5):
    """같은 반 교복: 흰 반팔 셔츠 + 파란 넥타이 + 남색 바지(여학생은 남색 치마)."""
    kw = dict(pants=NAVY, shoe=shoe, belt=NAVY, boot_y=-0.76, ankle=-0.16) if girl else dict(pants=NAVY, shoe=shoe, belt="#1E294A", boot_y=-0.74)
    ex = sleeves(WHITE, WHITE_D, 0.12) + list(extras)
    if girl:
        ex += DR.skirt_tail(NAVY, "#3A4C80", -0.1)
    return P(skin, hair, seed, height=height, extras=ex, meshes=flaps(WHITE_D) + tie(BLUE, "#2459B4") + list(meshes),
             light=light, kind="school", main=WHITE, sleeve=0.1, **kw)


def bully(skin, hair, seed, height, coat, dark, tee, pants, light=0.7):
    """거들먹거리는 형: 앞을 연 점퍼 + 단색 티."""
    ex = open_shell(coat) + sleeves(coat, dark, -0.5, 1.16, 0.18) + [("Torso", [(sx * 0.77, -0.98, 0, 0.66, 0.22, 1.34)], dark) for sx in (-1, 1)]
    return P(skin, hair, seed, height=height, extras=ex, meshes=flaps(dark, z=-0.7, x0=0.34), light=light, kind="tank", main=coat,
             tank=tee, sleeve=-0.55, pants=pants, belt=pants, shoe="#2A2B31", sole="#D9DBE0", boot_y=-0.7)


MU_CAST = {
    # 서준 17살 (주인공, 전교 1등): 꿀빛 베이지 가르마 머리, 굵은 남색 둥근 안경, 흰 반팔 셔츠 + 파란 넥타이 + 남색 바지, 갈색 신발
    "mu_seo": school(SEO_SKIN, SEO_HAIR, 241, 0.98, meshes=[("Head", glasses, "#2A3F86", "grass")], shoe="#8A5A36", light=0.4),
    # 강두 17살 (싸움 1등): 위로 넘긴 다크초콜릿 머리, 콧등 밴드, 소매 걷고 단추 푼 흰 셔츠 + 빨간 민소매, 넓은 어깨
    "mu_kang": P(KANG_SKIN, KANG_HAIR, 242, height=1.06, extras=open_shell(WHITE) + sleeves(WHITE, WHITE_D, 0.14, 1.26, 0.24),
                 meshes=flaps(WHITE_D, z=-0.72, x0=0.34) + [("Head", nose_band, "#FFDDB8", "plain"), ("Head", lambda: nose_band(w=0.14, h=0.07, r1=0.7, r0=0.57), "#F4B98A", "plain")], light=0.7, kind="tank", main=WHITE,
                 tank="#D8393A", sleeve=0.1, pants=NAVY, belt="#1E294A", shoe="#25262C", sole="#E9EAEE", boot_y=-0.7),
    # 3년 전 14살
    "mu_seo_kid": P(SEO_SKIN, SEO_HAIR, 241, height=0.82, extras=sleeves("#8CCBF0", "#6FB4DE", 0.12), light=0.4, kind="school", tee=True,
                    meshes=[("Head", glasses, "#2A3F86", "grass")], main="#8CCBF0", sleeve=0.1, pants="#4B5F8C", belt="#8CCBF0", shoe="#F2F2EE", boot_y=-0.74),
    "mu_kang_kid": P(KANG_SKIN, KANG_HAIR, 242, height=0.88, extras=[("Torso", [(0, -0.42, -0.6, 1.1, 0.5, 0.08)], "#B52F33")],
                     meshes=[("Torso", lambda: DR.hood_down(0.84, 0.74, 0.7), "#C93A3C", "plain")], light=0.7, kind="plain", main="#DB4545",
                     trim="#B52F33", cuff="#B52F33", pants="#4A4E5A", shoe="#F2F2EE", sole="#D8D8D2", boot_y=-0.7),
    # 고등학생 형 3명
    "mu_bully0": bully("#E8B88F", ("short_salt", "#5A4038"), 243, 1.10, "#33353D", "#4A4D57", "#E9E6DE", "#5A6478"),
    "mu_bully1": bully("#F0C8A2", ("comma_hair", "#8A5A3A"), 244, 1.05, "#8D929C", "#727782", "#3E4A66", "#34373F"),
    "mu_bully2": bully("#D9A67A", ("curly_crop", "#4A342C"), 245, 1.07, "#8A8256", "#6E6842", "#F0EDE4", "#4A4238"),
    # 구조대원
    "mu_resc": dict(P("#EBBB90", ("short_salt", "#5A3E30"), 246, height=1.04, extras=life_vest("#F47C20", "#F6E3B8"), light=0.7, kind="plain",
                      main="#2C3E70", trim="#22315A", cuff="#22315A", pants="#2C3E70", shoe="#24262D", boot_y=-0.6), helmet=("#F6F7F9", "#DDE2EA")),
    # 같은 반 친구 4명
    "mu_mate0": school("#F3CDA8", ("neat_part", "#4A4F5E"), 247, 1.0, light=0.6),
    "mu_mate1": school("#E2AF84", ("curly_tousle", "#9A5A34"), 248, 0.97, light=0.6),
    "mu_mate2": school("#FADFC8", ("bob_inward", "#6A3B36"), 249, 0.91, girl=True, light=0.6),
    "mu_mate3": school("#F1C7A2", ("bun_fringe", "#D08A4A"), 250, 0.93, girl=True),
}


if __name__ == "__main__":
    eng = sys.argv[1]
    if eng == "--check":
        nbad = 0
        names = sys.argv[2:] or list(MU_CAST)
        for n in names:
            s = MU_CAST[n]
            for b in DR.check_gaps(s) + DR.mesh_check(n, s) + DR.side_check(s) + DR.hair_dig_check(s):
                nbad += 1
                print(n, b)
        print("check:", len(names), "cast,", nbad, "close faces")
        sys.exit(1 if nbad else 0)
    for n in (sys.argv[2:] or list(MU_CAST)):
        DR.build(eng, n, MU_CAST[n])
