# -*- coding: utf-8 -*-
"""4편 "산지기" 영상용 오리지널 캐릭터: 한국 산골 마을 한복 (전부 코드로 직접 그린 자체 디자인, 2026-12).

make_cast.py 가 불러 쓴다. 옷 무늬는 hanbok_color() 가 픽셀마다 정하고, 치마/도포/갓/밀짚모자/땋은 머리/댕기 같은
입체 장식은 spec["extras"] = [(부위, 상자 목록, 색), ...] 블록 메시로 붙인다.

부위 좌표: 몸통 x ±1, y ±1, z ±0.5 / 머리 ±0.6 / 팔·다리 x,z ±0.5, y ±1 (다리는 몸통 아래 y -1..-3). 앞쪽은 -z.
"""
import numpy as np


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


def shade(c, k):
    return np.clip(c * k, 0, 255)


WHITE = "#F7F4EC"
STRAW = "#D8B66A"
SAEKDONG = ["#E8413C", "#F5C02E", "#3FA65B", "#2E6FD0", "#E86AA0"]     # 색동 소매 (빨 노 초 파 분홍)


# ------------------------------------------------------------------ 옷 색칠
def hanbok_color(part, p, n, spec):
    h = spec.get("hanbok")
    if not h:
        return None
    x, y, z = p
    front = n[2] < -0.5
    skin = hexc(spec["skin"])
    jeo = hexc(h["jeogori"])                       # 저고리
    git = hexc(h.get("git", h["jeogori"]))         # 깃 (목둘레 띠)
    dong = hexc(h.get("dongjeong", WHITE))         # 동정 (흰 깃 끝)
    goreum = hexc(h.get("goreum", "#C8303A"))      # 고름 (가슴 리본)
    low = hexc(h.get("lower", "#3A4A6B"))          # 치마 / 바지 / 도포
    kind = h.get("kind", "female")                 # female(저고리+치마) | male(바지저고리) | robe(도포)

    if part == "Torso":
        if kind == "female" and y < 0.05:
            c = low.copy()                         # 가슴까지 올라오는 치마
            if abs(y - 0.0) < 0.06:
                c = shade(low, 0.8)                # 치마허리
            if front and int((x + 1) * 7) % 2 == 0 and y < -0.2:
                c = shade(low, 0.92)               # 주름
            return c
        if kind == "robe":
            c = low.copy()
            if front and x < 0 and abs((x + 0.0) - (y - 1.0) * 0.55) < 0.12 and y > -0.6:
                c = dong                           # 도포 깃
            if abs(y + 0.25) < 0.05:
                c = hexc(h.get("belt", "#2E2A6B"))          # 세조대
                if front and abs(x - 0.35) < 0.06:
                    c = shade(c, 1.4)
            if front and x > 0.32 and -0.95 < y < -0.3 and abs(x - 0.35 - (y + 0.3) * 0.1) < 0.05:
                c = hexc(h.get("belt", "#2E2A6B"))          # 늘어진 끈
            return c
        c = jeo.copy()
        # 깃: 왼쪽 어깨 -> 오른쪽 가슴으로 내려오는 띠 (왼섶이 오른섶을 덮음)
        if front:
            t = (1.0 - y) * 0.62 - 0.38            # 깃 중심선 x
            if abs(x - t) < 0.16 and y > 0.15:
                c = git
                if abs(x - t + 0.12) < 0.05:
                    c = dong                       # 흰 동정
            if x < t - 0.16 and y > 0.62:
                c = skin if y > 0.86 else c
            # 고름: 매듭 + 길게 늘어진 두 가닥
            if abs(x - 0.38) < 0.1 and abs(y - 0.25) < 0.08:
                c = goreum
            if abs(x - 0.33 - (0.25 - y) * 0.05) < 0.06 and (y < 0.25 and y > (-0.55 if kind == "female" else -0.7)):
                c = goreum
            if abs(x - 0.47 - (0.25 - y) * 0.12) < 0.06 and (y < 0.25 and y > (-0.3 if kind == "female" else -0.45)):
                c = goreum
        if kind == "male":
            if h.get("vest") and (front and (x < -0.18 or x > 0.18)) and y < 0.75:
                c = hexc(h["vest"])                # 조끼
                if front and abs(abs(x) - 0.45) < 0.05 and abs(y + 0.1) < 0.05:
                    c = hexc("#2A1A12")            # 조끼 단추
            if y < -0.7:
                c = low.copy()                     # 바지 허리
                if abs(y + 0.76) < 0.05:
                    c = hexc(h.get("belt", "#6B4428"))
            if h.get("patch") and front and abs(x + 0.5) < 0.16 and abs(y + 0.35) < 0.13:
                c = hexc(h["patch"])               # 기운 천 조각 (5년 산속 생활)
        if h.get("patch2") and not front and abs(x - 0.3) < 0.18 and abs(y - 0.2) < 0.15:
            c = hexc(h["patch2"])
        return c

    if part in ("Left Arm", "Right Arm"):
        if kind == "robe":
            if y < -0.86:
                c = skin
                if h.get("rings") and part == "Right Arm" and abs(y + 0.93) < 0.04:
                    c = hexc("#FFB52E")            # 호박석 반지
                return c
            c = low.copy()
            if -0.86 <= y < -0.66:
                c = dong                           # 흰 소매 끝
            return c
        if h.get("rolled") and y < 0.0:
            return skin                            # 걷어붙인 소매
        if y < -0.84:
            return skin
        c = jeo.copy()
        if h.get("saekdong") and -0.6 < y < 0.75:
            c = hexc(SAEKDONG[int((y + 0.6) / 0.27) % len(SAEKDONG)])      # 색동 소매
        if -0.84 <= y < -0.66:
            c = hexc(h.get("kkeutdong", h.get("git", h["jeogori"])))       # 끝동
        if h.get("vest") and y > 0.55:
            c = hexc(h["vest"])
        return c

    if part in ("Left Leg", "Right Leg"):
        shoe = hexc(spec["pants"]["shoes"])
        if y < -0.8:
            c = shoe.copy()
            if spec["pants"]["shoes"] == STRAW and int((y + 1) * 30) % 2 == 0:
                c = shade(shoe, 0.85)              # 짚신 결
            return c
        c = low.copy()
        if kind == "male" and -0.8 <= y < -0.62:
            c = hexc(h.get("daenim", WHITE))       # 대님 (발목 끈)
        return c
    return None


# ------------------------------------------------------------------ 입체 장식 (머리 기준 ±0.6, 앞 -z / 몸통 좌표)
def chima(flare=1.0, bottom=-2.7):
    """가슴 높이에서 시작해 아래로 퍼지는 치마 (몸통 좌표)."""
    B = []
    steps = [(0.05, -0.6, 2.06, 1.06), (-0.6, -1.3, 2.18 * flare, 1.18), (-1.3, -2.0, 2.32 * flare, 1.3),
             (-2.0, bottom, 2.46 * flare, 1.42)]
    for (y0, y1, sx, sz) in steps:
        B.append((0, (y0 + y1) / 2, 0.0, sx, y0 - y1, sz))
    return B


def chima_pleats(flare=1.0, bottom=-2.7):
    """치마 앞뒤 주름 선 (살짝 어두운 색으로 따로 붙임)."""
    B = []
    for (y0, y1, sx, sz) in [(-1.3, -2.0, 2.32 * flare, 1.3), (-2.0, bottom, 2.46 * flare, 1.42)]:
        for k in range(-2, 3):
            xx = k * sx / 5.5
            B.append((xx, (y0 + y1) / 2, -sz / 2 - 0.01, 0.06, y0 - y1, 0.02))
            B.append((xx, (y0 + y1) / 2, sz / 2 + 0.01, 0.06, y0 - y1, 0.02))
    return B


def chima_hem(flare=1.0, bottom=-2.7):
    return [(0, bottom + 0.06, 0, 2.48 * flare, 0.12, 1.44)]


def robe_skirt(bottom=-2.4):
    """도포 아랫자락 (몸통 좌표)."""
    return [(0, -1.0, 0.0, 2.12, 0.6, 1.1), (0, -1.7, 0.02, 2.26, 0.9, 1.22), (0, bottom / 2 - 1.05, 0.04, 2.36, 0.5, 1.3),
            (0, -1.7, 0.66, 2.2, 1.6, 0.1)]                  # 뒤 트임 자락


def robe_sleeve():
    """도포의 넓은 소매 (팔 좌표): 아래로 늘어진 소매 자락."""
    return [(0, -0.3, 0.05, 1.12, 1.0, 1.1), (0, -0.62, 0.35, 1.1, 0.5, 0.6)]


def gat():
    """갓: 넓은 챙 + 높은 원통 모자 + 갓끈 (머리 좌표)."""
    B = [(0, 0.66, 0.0, 2.5, 0.05, 2.5), (0, 0.66, 0.0, 2.1, 0.07, 2.1),       # 챙 (두 겹으로 둥글게)
         (0, 1.02, 0.0, 0.86, 0.7, 0.86), (0, 1.38, 0.0, 0.78, 0.06, 0.78)]   # 대우 (모자 통)
    return B


def gat_strings():
    return [(-0.5, 0.05, -0.62, 0.06, 1.2, 0.04), (0.5, 0.05, -0.62, 0.06, 1.2, 0.04),
            (0, -0.58, -0.63, 1.0, 0.06, 0.04)]


def gat_band():
    return [(0, 0.74, 0.0, 0.9, 0.1, 0.9)]


def straw_hat():
    """밀짚모자 (머리 좌표)."""
    return [(0, 0.66, 0.0, 2.2, 0.08, 2.2), (0, 0.9, 0.0, 1.2, 0.46, 1.2), (0, 1.14, 0.0, 1.0, 0.06, 1.0)]


def straw_band():
    return [(0, 0.76, 0.0, 1.24, 0.12, 1.24)]


def headscarf():
    """머릿수건: 정수리를 감싸고 뒤에서 묶음."""
    return [(0, 0.68, 0.02, 1.36, 0.24, 1.36), (-0.67, 0.45, 0.05, 0.1, 0.4, 1.3), (0.67, 0.45, 0.05, 0.1, 0.4, 1.3),
            (0, 0.45, 0.68, 1.36, 0.4, 0.1), (0, 0.52, -0.66, 1.36, 0.2, 0.08),
            (-0.16, 0.38, 0.86, 0.3, 0.22, 0.2), (0.16, 0.38, 0.86, 0.3, 0.22, 0.2), (0.0, 0.18, 0.86, 0.22, 0.35, 0.1)]


def towel_band():
    """머리에 질끈 동여맨 수건 (농부)."""
    return [(0, 0.42, -0.62, 1.32, 0.18, 0.06), (0, 0.42, 0.62, 1.32, 0.18, 0.06), (-0.62, 0.42, 0, 0.06, 0.18, 1.32),
            (0.62, 0.42, 0, 0.06, 0.18, 1.32), (0.62, 0.5, -0.4, 0.16, 0.28, 0.16)]


def paeraengi():
    """패랭이 (대나무 모자)."""
    return [(0, 0.66, 0.0, 1.8, 0.06, 1.8), (0, 0.86, 0.0, 1.0, 0.38, 1.0)]


def mustache_thin():
    """촌장 팔자 콧수염 + 짧은 턱수염."""
    return [(-0.22, -0.14, -0.63, 0.34, 0.06, 0.04), (0.22, -0.14, -0.63, 0.34, 0.06, 0.04),
            (-0.42, -0.2, -0.63, 0.12, 0.1, 0.04), (0.42, -0.2, -0.63, 0.12, 0.1, 0.04),
            (0, -0.52, -0.63, 0.18, 0.2, 0.04)]


def stubble():
    """5년 자란 아빠 수염 (덥수룩하지만 짧게)."""
    return [(0, -0.45, -0.63, 1.1, 0.3, 0.06), (-0.56, -0.2, -0.45, 0.1, 0.55, 0.4), (0.56, -0.2, -0.45, 0.1, 0.55, 0.4),
            (0, -0.16, -0.64, 0.56, 0.08, 0.05)]


def white_beard():
    return [(0, -0.5, -0.63, 0.9, 0.3, 0.06), (0, -0.75, -0.6, 0.5, 0.3, 0.06)]


# ---- 머리 모양
def girl_braids():
    """주인공 소녀: 일자 앞머리 + 양 갈래로 땋아 어깨 앞까지 내린 머리 (이번 영상 전용)."""
    B = [(0, 0.68, 0.04, 1.32, 0.2, 1.3),                       # 정수리
         (0, 0.25, 0.64, 1.32, 0.9, 0.16),                      # 뒷머리
         (-0.65, 0.3, 0.12, 0.12, 0.7, 1.05), (0.65, 0.3, 0.12, 0.12, 0.7, 1.05),   # 옆머리
         (0, 0.5, -0.64, 1.3, 0.26, 0.1),                       # 일자 앞머리
         (0, 0.66, -0.55, 1.2, 0.1, 0.2)]
    for sx in (-1, 1):                                          # 땋은 머리: 마디마다 좌우로 엇갈림
        B.append((sx * 0.72, -0.05, 0.05, 0.28, 0.32, 0.4))     # 묶은 뿌리 (귀 옆)
        zs = [-0.12, -0.42, -0.64, -0.68, -0.68, -0.68, -0.68]  # 어깨를 넘어 가슴 앞으로 내려옴
        for k in range(7):
            off = 0.05 if k % 2 else -0.05
            B.append((sx * 0.7 + off, -0.3 - k * 0.2, zs[k], 0.26, 0.24, 0.26))
    return B


def daenggi():
    """댕기 (땋은 머리 끝 빨간 리본) + 뿌리 리본."""
    B = []
    for sx in (-1, 1):
        B.append((sx * 0.7, -1.74, -0.7, 0.34, 0.12, 0.3))      # 매듭
        B.append((sx * 0.7, -1.95, -0.72, 0.24, 0.34, 0.06))    # 늘어진 리본
        B.append((sx * 0.86, -0.05, 0.05, 0.08, 0.38, 0.44))
    return B


def jjok_hair():
    """엄마: 가르마 탄 쪽진 머리 (낮게 틀어 올린 쪽 + 비녀는 따로)."""
    return [(0, 0.66, 0.04, 1.32, 0.18, 1.3), (0, 0.25, 0.64, 1.32, 0.9, 0.14),
            (-0.65, 0.3, 0.1, 0.12, 0.6, 1.1), (0.65, 0.3, 0.1, 0.12, 0.6, 1.1),
            (-0.32, 0.56, -0.64, 0.6, 0.12, 0.08), (0.32, 0.56, -0.64, 0.6, 0.12, 0.08),
            (0, -0.15, 0.78, 0.6, 0.42, 0.32)]                 # 쪽


def binyeo():
    return [(0, -0.12, 0.98, 1.1, 0.08, 0.08), (-0.58, -0.12, 0.98, 0.1, 0.14, 0.14)]


def sangtu_hair():
    """짧게 자란 뒷머리 (갓/모자 아래)."""
    return [(0, 0.3, 0.62, 1.28, 0.6, 0.12), (-0.64, 0.32, 0.1, 0.1, 0.5, 1.1), (0.64, 0.32, 0.1, 0.1, 0.5, 1.1)]


def messy_hair():
    """아빠: 5년 동안 자른 적 없는 덥수룩한 머리 (모자 밖으로 삐침)."""
    return [(0, 0.25, 0.64, 1.32, 0.9, 0.16), (-0.66, 0.25, 0.1, 0.14, 0.8, 1.1), (0.66, 0.25, 0.1, 0.14, 0.8, 1.1),
            (-0.5, -0.1, 0.55, 0.3, 0.3, 0.3), (0.5, -0.12, 0.55, 0.3, 0.26, 0.3), (0.1, -0.2, 0.7, 0.4, 0.3, 0.2)]


def granny_bun():
    return [(0, 0.66, 0.04, 1.32, 0.18, 1.3), (0, 0.25, 0.64, 1.32, 0.8, 0.14),
            (-0.65, 0.3, 0.1, 0.12, 0.6, 1.1), (0.65, 0.3, 0.1, 0.12, 0.6, 1.1), (0, 0.0, 0.8, 0.5, 0.4, 0.3)]


def boy_buzz():
    return [(0, 0.66, 0.02, 1.28, 0.12, 1.26), (0, 0.32, 0.62, 1.24, 0.55, 0.08),
            (-0.62, 0.35, 0.1, 0.06, 0.45, 1.0), (0.62, 0.35, 0.1, 0.06, 0.45, 1.0),
            (0, 0.58, -0.62, 1.1, 0.1, 0.06)]


def bottari():
    """등에 멘 보따리 (몸통 좌표)."""
    return [(0, 0.1, 0.82, 1.5, 1.2, 0.7), (0, 0.75, 0.6, 0.3, 0.3, 0.3)]


def bottari_knot():
    return [(-0.9, 0.85, -0.52, 0.16, 0.16, 0.06), (0.9, 0.85, -0.52, 0.16, 0.16, 0.06),
            (-0.7, 0.5, -0.52, 0.12, 0.8, 0.04), (0.7, 0.5, -0.52, 0.12, 0.8, 0.04)]


def jige():
    """지게 (나무 등짐 틀, 몸통 좌표)."""
    return [(-0.55, -0.4, 0.75, 0.14, 2.8, 0.14), (0.55, -0.4, 0.75, 0.14, 2.8, 0.14),
            (0, 0.2, 0.75, 1.2, 0.1, 0.1), (0, -0.6, 0.75, 1.2, 0.1, 0.1), (0, -1.3, 1.1, 1.2, 0.1, 0.6)]


# ------------------------------------------------------------------ 캐릭터
SK_GIRL = "#F7D6B6"
SANJIGI_CAST = {
    # 나: 열 살 소녀 '보리'. 노란 저고리 + 색동 소매 + 다홍 치마, 양 갈래 땋은 머리에 빨간 댕기, 짚신
    "sj_girl": dict(skin=SK_GIRL, height=0.84, shirt=dict(style="plain", color="#F6C945", accent="#C8303A"),
                    sleeves="long", pants=dict(color="#D8344F", shoes=STRAW), hair=dict(style="none", color="#2A1A12"),
                    hanbok=dict(kind="female", jeogori="#F6C945", git="#2E6FD0", goreum="#D8344F", lower="#D8344F",
                                saekdong=True, kkeutdong="#2E6FD0"),
                    extras=[("Head", girl_braids(), "#2A1A12"), ("Head", daenggi(), "#E0242E"),
                            ("Torso", chima(0.96, -2.62), "#D8344F"), ("Torso", chima_pleats(0.96, -2.62), "#B4263C"),
                            ("Torso", chima_hem(0.96, -2.62), "#F6C945")]),
    # 엄마: 흰 저고리 + 남색 치마, 흰 머릿수건, 쪽진 머리
    "sj_mom": dict(skin="#F2CDAA", height=1.08, shirt=dict(style="plain", color=WHITE, accent="#2A3A66"),
                   sleeves="long", pants=dict(color="#2A3A66", shoes="#F2F2F2"), hair=dict(style="none", color="#1E1410"),
                   hanbok=dict(kind="female", jeogori=WHITE, git="#2A3A66", goreum="#7A2E5C", lower="#2A3A66",
                               kkeutdong="#2A3A66"),
                   extras=[("Head", jjok_hair(), "#1E1410"), ("Head", headscarf(), "#FAFAF6"),
                           ("Torso", chima(1.0, -2.8), "#2A3A66"), ("Torso", chima_pleats(1.0, -2.8), "#1F2B4D")]),
    # 엄마 (산에 오르는 모습): 보따리를 멤
    "sj_mom_pack": None,
    # 아빠: 5년 산속 생활, 덥수룩한 머리와 수염, 밀짚모자, 소매 걷은 갈색 바지저고리, 기운 천 조각
    "sj_dad": dict(skin="#DDA47A", height=1.14, shirt=dict(style="plain", color="#8A6440", accent="#5A3A22"),
                   sleeves="long", pants=dict(color="#A88A62", shoes=STRAW), hair=dict(style="none", color="#2A1C14"),
                   hanbok=dict(kind="male", jeogori="#8A6440", git="#6B4A2E", goreum="#5A3A22", lower="#A88A62",
                               rolled=True, patch="#C8A878", patch2="#6B8A52", daenim="#5A3A22", belt="#5A3A22"),
                   extras=[("Head", messy_hair(), "#2A1C14"), ("Head", stubble(), "#2A1C14"),
                           ("Head", straw_hat(), STRAW), ("Head", straw_band(), "#8A5A2E")]),
    # 촌장: 붉은 비단 도포, 갓, 팔자 콧수염, 호박석 반지
    "sj_chief": dict(skin="#EBC09A", height=1.12, shirt=dict(style="plain", color="#A8222E", accent="#F2D16B"),
                     sleeves="long", pants=dict(color="#A8222E", shoes="#1A1A1A"), hair=dict(style="none", color="#141414"),
                     hanbok=dict(kind="robe", jeogori="#A8222E", lower="#A8222E", belt="#F2B23A", rings=True),
                     extras=[("Head", sangtu_hair(), "#141414"), ("Head", gat(), "#121212"), ("Head", gat_band(), "#2A2A2A"),
                             ("Head", gat_strings(), "#3A2A20"), ("Head", mustache_thin(), "#141414"),
                             ("Torso", robe_skirt(), "#A8222E"), ("Left Arm", robe_sleeve(), "#A8222E"),
                             ("Right Arm", robe_sleeve(), "#A8222E")]),
    # 도시 상인: 회색 도포 + 검은 갓 + 수염
    "sj_merchant": dict(skin="#D9A57B", height=1.1, shirt=dict(style="plain", color="#5E636E", accent="#222222"),
                        sleeves="long", pants=dict(color="#5E636E", shoes="#1A1A1A"), hair=dict(style="none", color="#1A1A1A"),
                        hanbok=dict(kind="robe", jeogori="#5E636E", lower="#5E636E", belt="#1A1A1A"),
                        extras=[("Head", sangtu_hair(), "#1A1A1A"), ("Head", gat(), "#0E0E0E"),
                                ("Head", gat_strings(), "#0E0E0E"), ("Head", white_beard(), "#2A2A2A"),
                                ("Torso", robe_skirt(), "#5E636E"), ("Left Arm", robe_sleeve(), "#5E636E"),
                                ("Right Arm", robe_sleeve(), "#5E636E")]),
    # ---- 마을 사람들 (군중)
    "sj_farmer": dict(skin="#D9A57B", height=1.12, shirt=dict(style="plain", color=WHITE, accent="#8A8A8A"),
                      sleeves="long", pants=dict(color="#E8E2D2", shoes=STRAW), hair=dict(style="none", color="#1A1A1A"),
                      hanbok=dict(kind="male", jeogori="#EDE8DA", git="#CFC6B0", goreum="#CFC6B0", lower="#E8E2D2",
                                  rolled=True, daenim="#8A7A60"),
                      extras=[("Head", sangtu_hair(), "#1A1A1A"), ("Head", towel_band(), "#F4F1EA"), ("Torso", jige(), "#8A5A35")]),
    "sj_villager_w": dict(skin="#F2CDAA", height=1.06, shirt=dict(style="plain", color="#F2B7C2", accent="#5E7A3A"),
                          sleeves="long", pants=dict(color="#6E8A4A", shoes="#EDE6D6"), hair=dict(style="none", color="#2A1A12"),
                          hanbok=dict(kind="female", jeogori="#F2B7C2", git="#C8506A", goreum="#C8506A", lower="#6E8A4A"),
                          extras=[("Head", jjok_hair(), "#2A1A12"), ("Head", binyeo(), "#D9C070"),
                                  ("Torso", chima(1.0, -2.8), "#6E8A4A"), ("Torso", chima_pleats(1.0, -2.8), "#566E38")]),
    "sj_granny": dict(skin="#EAC2A0", height=0.98, shirt=dict(style="plain", color="#EDE8DA", accent="#7A7A7A"),
                      sleeves="long", pants=dict(color="#8A8A8E", shoes="#EDE6D6"), hair=dict(style="none", color="#D8D8D8"),
                      hanbok=dict(kind="female", jeogori="#EDE8DA", git="#8A8A8E", goreum="#5A4A6B", lower="#8A8A8E"),
                      extras=[("Head", granny_bun(), "#D8D8D8"), ("Head", binyeo(), "#9A8A50"),
                              ("Torso", chima(1.02, -2.7), "#8A8A8E"), ("Torso", chima_pleats(1.02, -2.7), "#6E6E72")]),
    "sj_man": dict(skin="#E2AE84", height=1.14, shirt=dict(style="plain", color="#5E7A9A", accent="#2A2A2A"),
                   sleeves="long", pants=dict(color="#C8BFA8", shoes=STRAW), hair=dict(style="none", color="#1A1A1A"),
                   hanbok=dict(kind="male", jeogori="#E8E2D2", git="#B8AE98", goreum="#B8AE98", lower="#C8BFA8",
                               vest="#5E7A9A", daenim="#5E7A9A"),
                   extras=[("Head", sangtu_hair(), "#1A1A1A"), ("Head", paeraengi(), "#C8A860")]),
    "sj_boy": dict(skin="#F2C8A2", height=0.8, shirt=dict(style="plain", color="#7AB0D8", accent="#2A2A2A"),
                   sleeves="long", pants=dict(color="#E8E2D2", shoes=STRAW), hair=dict(style="none", color="#141414"),
                   hanbok=dict(kind="male", jeogori="#EDE8DA", git="#7AB0D8", goreum="#2E6FD0", lower="#E8E2D2",
                               vest="#2E8A6B", daenim="#2E6FD0"),
                   extras=[("Head", boy_buzz(), "#141414")]),
    "sj_woman2": dict(skin="#E8B88E", height=1.04, shirt=dict(style="plain", color="#B8D88A", accent="#7A2E5C"),
                      sleeves="long", pants=dict(color="#7A2E5C", shoes="#EDE6D6"), hair=dict(style="none", color="#1E1410"),
                      hanbok=dict(kind="female", jeogori="#C8DE9A", git="#7A2E5C", goreum="#7A2E5C", lower="#7A2E5C",
                                  patch2="#D8C8A8"),
                      extras=[("Head", jjok_hair(), "#1E1410"), ("Head", headscarf(), "#E8D8B8"),
                              ("Torso", chima(1.0, -2.8), "#7A2E5C"), ("Torso", chima_pleats(1.0, -2.8), "#5E2246")]),
    "sj_youth": dict(skin="#DDA47A", height=1.1, shirt=dict(style="plain", color="#4A6B4A", accent="#2A2A2A"),
                     sleeves="long", pants=dict(color="#4A5A6B", shoes=STRAW), hair=dict(style="none", color="#1A1A1A"),
                     hanbok=dict(kind="male", jeogori="#4A6B4A", git="#2E4A2E", goreum="#2E4A2E", lower="#4A5A6B",
                                 rolled=True, patch="#8A7A5A", daenim="#2A2A2A"),
                     extras=[("Head", sangtu_hair(), "#1A1A1A"), ("Head", towel_band(), "#3A4A6B")]),
}
SANJIGI_CAST["sj_mom_pack"] = dict(SANJIGI_CAST["sj_mom"], extras=SANJIGI_CAST["sj_mom"]["extras"] + [
    ("Torso", bottari(), "#3F7A8A"), ("Torso", bottari_knot(), "#3F7A8A")])
