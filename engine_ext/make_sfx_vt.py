"""40편(도둑 100명이 갇힌 금고) 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

vt_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_vt.py <out_root>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_sfx_cl as cl  # noqa: E402
import make_sfx_hp as base  # noqa: E402
import make_sfx_jj as jj  # noqa: E402
import make_sfx_kk as kk  # noqa: E402
from make_sfx import SR, save  # noqa: E402
from make_sfx_nj import edge, hp, lp, t_  # noqa: E402
from make_sfx_cv import bell, bp, place  # noqa: E402
from make_sfx_hp import norm, soft_saw, thud, tone  # noqa: E402
from make_sfx_cl import noise, sweep, tail  # noqa: E402
from make_sfx_mu import flutter, grains, swell, wind, wood, zeros  # noqa: E402
from make_sfx_kw import cave  # noqa: E402
from make_sfx_fk import boom, hum, slow  # noqa: E402
from make_sfx_jj import GLASS, SOFT, put  # noqa: E402
from make_sfx_kk import clack  # noqa: E402

rs = cl.rs
VAULT = (0.11, 0.23, 0.38)         # 쇠로 된 금고방 울림


def steel(q, f, k=1.0):
    """두꺼운 쇠: 배음이 어긋난 판의 울림. k 가 클수록 빨리 멎음"""
    return sum(a * tone(f * r, q) * np.exp(-q * d * k) for r, a, d in ((1, 0.5, 7), (1.58, 0.36, 9), (2.24, 0.3, 11), (2.92, 0.2, 14), (4.17, 0.14, 19), (5.43, 0.08, 26)))


def snap(n, f, k, a):
    """쇠 걸쇠 한 번: 아주 짧고 또렷한 딱"""
    q = t_(n)
    s = tone(f, q) * np.exp(-q * k) + 0.55 * tone(f * 1.71, q) * np.exp(-q * k * 1.3) + 0.3 * tone(f * 2.63, q) * np.exp(-q * k * 1.7)
    return (s * 0.6 + norm(bp(noise(q), 9, 2.4)) * np.exp(-q * 330) * 0.75) * a


# ---------------------------------------------------------------- 금고와 문

def slam(d=1.6):
    """육중한 철문 쾅: 0.03초. 쇠판이 울고 금고방에 메아리"""
    x = zeros(d)
    q = t_(d - 0.03)
    s = boom(q, 52, 5.5, 3.6) * 0.9 + steel(q, 172, 0.55) * 1.25 + norm(bp(noise(q), 34, 5)) * np.exp(-q * 24) * 0.9 + clack(q, 260, 0.7)
    put(x, s, 0.03, 0.0015, 0.6)
    for at, a in ((0.13, 0.3), (0.2, 0.18)):
        put(x, snap(0.2, 760, 38, a), at, 0.001, 0.08)
    return cave(x, VAULT, 0.3, 11) * tail(t_(d), 0.5)


def click(d=0.35):
    """딸깍: 0.02초 '딸', 0.105초 더 낮고 단단한 '깍'. 이야기의 열쇠라 두 소리를 또렷이 나눔"""
    x = zeros(d)
    put(x, snap(0.07, 2450, 95, 0.62), 0.02, 0.0006, 0.03)
    q = t_(d - 0.105)
    s = snap(d - 0.105, 1380, 46, 1.0) + wood(q, 520, 48, 0.5) + thud(q, 210, 90, 34, 60) * 0.3
    put(x, s, 0.105, 0.0006, 0.12)
    return cave(x, (0.09,), 0.12, 9) * tail(t_(d), 0.12)


def wheel(d=0.7):
    """자물쇠 바퀴 드르륵: 0.03초부터 톱니가 빨라졌다 느려짐, 0.6초에 멈춤"""
    x = zeros(d)
    u = np.linspace(0, 1, 15)
    for k, at in enumerate(0.03 + 0.57 * (u + 0.09 * np.sin(2 * np.pi * u))):
        put(x, snap(0.06, 1050 + 90 * (k % 2), 110, 0.55 + 0.35 * np.sin(np.pi * u[k])) + wood(t_(0.06), 430, 70, 0.35), at, 0.0008, 0.025)
    q = t_(0.57)
    place(x, norm(bp(noise(q), 40, 12)) * np.sin(np.pi * q / q[-1]) * 0.12, 0.03)
    return x * tail(t_(d), 0.08)


def hinge(d, r0, r1, modes, a_noise=0.25):
    """경첩의 붙었다 미끄러짐: 낱낱의 '뜩'이 불규칙하게 이어지고(1초에 r0 -> 최고 r1 번), 그때마다 문의 정해진 울림(modes)이 울림"""
    x = zeros(d + 0.15)
    at, m = 0.02, sum(a for _, a, _ in modes)
    while at < d - 0.12:
        u = at / d
        g = np.sin(np.pi * np.clip(u * 0.9 + 0.08, 0, 1)) ** 0.8 * rs.uniform(0.45, 1)
        q = t_(0.09)
        s = sum(a * tone(f * (1 + 0.1 * np.sin(np.pi * u) + rs.uniform(-0.012, 0.012)), q) * np.exp(-q * k) for f, a, k in modes) / m
        s += norm(bp(noise(q), 12, 3)) * np.exp(-q * 260) * a_noise
        put(x, s * g, at, 0.0006, 0.03)
        rate = r0 + (r1 - r0) * np.sin(np.pi * u ** 0.8) ** 1.5
        at += rs.uniform(0.72, 1.3) / rate
    return x[:int(round(d * SR))]


def creak(d=1.6):
    """무거운 철문 끼이익: 드문드문 뜯기다 0.8초쯤 가장 촘촘해지고 다시 느려짐"""
    t = t_(d)
    x = hinge(d, 12, 45, ((700, 0.4, 50), (1630, 1.0, 60), (2710, 0.8, 70), (4150, 0.6, 90)), 0.6)
    x += norm(bp(noise(t), 90, 24)) * np.sin(np.pi * t / d) * 0.06
    return cave(x, VAULT, 0.24, 11) * tail(t, 0.3)


def creak2(d=1.0):
    """친구 집 나무문 끼익: 더 높고 마르고 소박함"""
    return hinge(d, 14, 50, ((900, 0.5, 110), (1750, 1.0, 130), (2900, 0.8, 160), (4300, 0.5, 200)), 0.6) * tail(t_(d), 0.22)


def push(d=0.4):
    """손가락 하나로 톡 밀기: 0.02초 톡, 쇠문이 스윽"""
    x = zeros(d)
    q = t_(0.15)
    put(x, thud(q, 190, 80, 34, 50) * 0.6 + wood(q, 640, 60, 0.55), 0.02, 0.0015, 0.07)
    q = t_(0.34)
    u = q / q[-1]
    place(x, sweep(q, 620 + 380 * u, 0.6) * np.sin(np.pi * u ** 0.8) ** 1.5 * 0.5, 0.05)
    return x * tail(t_(d), 0.1)


# ---------------------------------------------------------------- 백 명의 소동

def steps(d=1.6):
    """여럿 우르르: 0.03초부터 발소리가 쏟아지고 1.3초쯤 멎음"""
    x = zeros(d)
    for at in np.sort(rs.uniform(0.03, 1.32, 46)):
        g = 0.45 + 0.55 * np.sin(np.pi * np.clip(at / 1.4, 0, 1))
        q = t_(0.13)
        f = rs.uniform(95, 160)
        s = thud(q, f, 70, 30, 40) * 0.6 + norm(bp(noise(q), 36, 8)) * np.exp(-q * 55) * 0.6 + wood(q, f * 3.8, 44, 0.6)
        put(x, s * g * rs.uniform(0.45, 1), at, 0.002, 0.06)
    return cave(x, VAULT, 0.14, 14) * tail(t_(d), 0.25)


def brawl(d=2.4):
    """우당탕 소동(반복용): 부딪힘·깡통·휙휙이 고르게. 2.2초마다 놓으면(0.2초 겹침) 이어짐"""
    x = zeros(d)
    L = d - 0.2
    beats = np.arange(12) * L / 12
    for k, at in enumerate(beats):
        at = at + rs.uniform(0.0, 0.045)
        q = t_(0.3)
        kind = k % 4
        if kind == 0:
            s = boom(q, 92, 16, 2.8) * 0.75 + clack(q, 300, 0.6)
        elif kind == 1:
            s = steel(q, 520 + 60 * (k % 3), 2.2) * 0.5 + clack(q, 700, 0.35)
        elif kind == 2:
            s = clack(q, 380 + 30 * (k % 5), 0.85) + thud(q, 140, 90, 26, 40) * 0.4
        else:
            u = q / q[-1]
            s = sweep(q, 700 * 2 ** (1.4 * np.sin(np.pi * u)), 0.6) * np.sin(np.pi * u) ** 1.6 * 0.6
        put(x, s * rs.uniform(0.8, 1), at, 0.002, 0.12)
    for at in rs.uniform(0, L, 26):
        q = t_(0.1)
        put(x, (clack(q, rs.uniform(350, 800), 0.6) + thud(q, 130, 60, 34, 40) * 0.4) * rs.uniform(0.2, 0.45), at, 0.0015, 0.05)
    return x * tail(t_(d), 0.18)


def yank(d=0.5):
    """다리를 휙 당김: 0.18초가 가장 크고, 옷이 쭉 끌림"""
    t = t_(d)
    env = np.clip(t / 0.17, 0, 1) ** 2 * np.exp(-np.clip(t - 0.18, 0, None) * 11)
    x = sweep(t, 420 * 2 ** (1.9 * np.clip(t / 0.2, 0, 1)), 0.6) * env
    q = t_(0.26)
    put(x, tone(300 * 2 ** (1.2 * np.clip(q / 0.16, 0, 1)), q) * np.exp(-q * 11) * 0.3, 0.05, 0.02, 0.12)
    return grains(x, 0.16, 0.36, 12, 0.18, 16, 4) * tail(t, 0.15)


def fall(d=0.7):
    """쿵 넘어짐: 0.03초, 바닥이 울리고 덜그럭"""
    x = zeros(d)
    q = t_(d - 0.03)
    put(x, boom(q, 78, 12) * 0.85 + wood(q, 240, 22, 0.7) + norm(bp(noise(q), 40, 8)) * np.exp(-q * 24) * 0.5, 0.03, 0.002, 0.25)
    for at, a in ((0.2, 0.3), (0.29, 0.16)):
        put(x, clack(t_(0.12), 430, a), at, 0.001, 0.05)
    return cave(x, VAULT, 0.16, 13) * tail(t_(d), 0.22)


def thump(d=0.5):
    """툭: 0.02초, 작고 둥근 충격"""
    q = t_(d - 0.02)
    s = thud(q, 110, 90, 17, 34) * 0.8 + wood(q, 310, 30, 0.55) + norm(bp(noise(q), 40, 9)) * np.exp(-q * 40) * 0.35
    return put(zeros(d), s, 0.02, 0.002, 0.2) * tail(t_(d), 0.15)


# ---------------------------------------------------------------- 세기와 추리

def flip(d=2.5):
    """숫자판 촤르륵: 0.03초부터 빠르게 넘어가다 느려져 2.2초에 착 멈춤"""
    x = zeros(d)
    u = np.linspace(0, 1, 44)
    for k, at in enumerate(0.03 + 2.17 * (0.72 * u + 0.28 * u ** 4)):
        q = t_(0.07)
        last = k == 43
        s = norm(bp(noise(q), 15, 4)) * np.exp(-q * 95) * 0.6 + wood(q, 760 + 50 * (k % 3), 75, 0.5)
        if last:
            q = t_(0.2)
            s = clack(q, 520, 1.1) + snap(0.2, 1380, 50, 0.4)
        put(x, s * (0.5 + 0.35 * u[k] + 0.15 * last), at, 0.0008, 0.03)
    return x * tail(t_(d), 0.15)


def pencil(d=0.3):
    """연필 슥: 0.1초쯤 가장 큼"""
    x = zeros(d)
    q = t_(0.24)
    u = q / q[-1]
    place(x, norm(bp(noise(q), 11, 3.4)) * np.sin(np.pi * u ** 0.75) ** 1.4 * (0.6 + 0.4 * flutter(q, 160)), 0.02)
    put(x, wood(t_(0.06), 980, 90, 0.35), 0.015, 0.001, 0.03)
    return x * tail(t_(d), 0.06)


def ask(d=0.5):
    """물음표: 0.01초부터 갸웃 올라가는 두 음"""
    x = zeros(d)
    for at, f, L, up in ((0.01, 523.25, 0.16, 0.0), (0.17, 659.26, 0.32, 0.42)):
        q = t_(L)
        ff = f * 2 ** (up * np.clip(q / 0.16, 0, 1) ** 1.5)
        put(x, (tone(ff, q) + 0.3 * tone(2 * ff, q) + 0.1 * tone(3 * ff, q)) * np.exp(-q * 8), at, 0.006, L * 0.5)
    return x


def ex(d=0.5):
    """느낌표: 0.01초 팟, 밝고 단단한 두 음"""
    x = zeros(d)
    q = t_(d - 0.01)
    s = bell(q, 1046.5, 9, 0.5, SOFT) + bell(q, 1567.98, 10, 0.4, SOFT) + clack(q, 700, 0.45)
    return put(x, s, 0.01, 0.0012, 0.25)


def tick(d=4.0):
    """시계 째깍: 0.02초부터 0.5초마다 째·깍. 4초마다 놓으면 이어짐"""
    x = zeros(d)
    for k in range(8):
        f = 1750 if k % 2 == 0 else 1320
        q = t_(0.16)
        s = snap(0.16, f, 85, 0.8 if k % 2 == 0 else 0.65) + wood(q, 610 if k % 2 == 0 else 500, 50, 0.4)
        put(x, s, 0.02 + 0.5 * k, 0.0008, 0.07)
        put(x, s * 0.12, 0.02 + 0.5 * k + 0.12, 0.002, 0.07)
    return x


# ---------------------------------------------------------------- 지갑과 자루

def sack(d=0.7):
    """자루 털썩: 0.04초, 천이 푹 꺼지고 안에서 가죽이 뒤섞임"""
    x = zeros(d)
    q = t_(d - 0.04)
    put(x, thud(q, 95, 90, 15, 30) * 0.75 + norm(bp(noise(q), 34, 7)) * np.exp(-q * 17) * 0.75 + wood(q, 250, 30, 0.4), 0.04, 0.004, 0.25)
    for at in np.sort(rs.uniform(0.1, 0.42, 9)):
        q = t_(0.09)
        put(x, (thud(q, 210, 60, 40, 40) * 0.5 + norm(bp(noise(q), 26, 7)) * np.exp(-q * 60)) * rs.uniform(0.12, 0.3), at, 0.002, 0.04)
    return x * tail(t_(d), 0.2)


def wallets(d=1.2):
    """지갑이 우르르: 0.03초부터 가죽이 쏟아지고 동전이 짤랑"""
    x = zeros(d)
    for at in np.sort(0.03 + 0.85 * rs.beta(1.3, 1.9, 34)):
        q = t_(0.12)
        s = thud(q, rs.uniform(150, 240), 60, 32, 40) * 0.5 + norm(bp(noise(q), 28, 6)) * np.exp(-q * 50) * 0.7 + wood(q, rs.uniform(380, 620), 50, 0.3)
        put(x, s * rs.uniform(0.35, 1), at, 0.002, 0.05)
    for at in np.sort(rs.uniform(0.1, 0.9, 9)):
        q = t_(0.2)
        put(x, bell(q, rs.uniform(2300, 3300), 24, rs.uniform(0.1, 0.24), GLASS), at, 0.001, 0.1)
    return x * tail(t_(d), 0.25)


# ---------------------------------------------------------------- 고요와 밤

def silence(d=3.0):
    """빈 금고의 낮은 울림: 뭉근하게 커졌다 사라짐"""
    t = t_(d)
    x = hum(t, ((73.4, 0.2), (110.0, 0.2), (220.0, 0.17), (329.6, 0.13), (440.0, 0.09))) * (0.8 + 0.2 * slow(t, 1))
    x += norm(lp(noise(t), 130)) * 0.1 + wind(t, d, 420, 0.25, 0.5, 1) * 0.12
    return x * np.sin(np.pi * t / d) ** 0.8


def steam(d=0.8):
    """찐빵 김: 0.12초쯤 치익 하고 포근하게 사라짐"""
    t = t_(d)
    env = np.clip(t / 0.1, 0, 1) ** 1.3 * np.exp(-np.clip(t - 0.12, 0, None) * 4.5)
    return (norm(bp(noise(t), 16, 4)) * 0.45 + sweep(t, 1700 - 900 * t, 0.8) * 0.6) * env * (0.8 + 0.2 * flutter(t, 700)) * tail(t, 0.3)


def munch(d=0.7):
    """우물우물: 0.03·0.24·0.45초, 폭신한 빵이 눌리는 소리(목소리 아님)"""
    x = zeros(d)
    for k, at in enumerate((0.03, 0.24, 0.45)):
        q = t_(0.17)
        u = q / q[-1]
        s = norm(bp(noise(q), 44, 14)) * np.sin(np.pi * u ** 0.7) ** 1.5 * 0.7
        s += tone((250 - 14 * k) * 2 ** (0.6 * np.sin(np.pi * u)), q) * np.sin(np.pi * u) ** 2 * 0.35
        put(x, s * (1 - 0.12 * k), at, 0.006, 0.06)
        put(x, wood(t_(0.05), 520, 90, 0.2), at + 0.05, 0.002, 0.03)
    return x * tail(t_(d), 0.08)


def sob(d=0.8):
    """훌쩍 느낌(목소리 없음): 0.03초·0.3초에 짧은 숨 같은 바람이 두 번 빨려 올라가고 0.55초에 물방울 톡"""
    x = zeros(d)
    for at, L, a in ((0.03, 0.17, 0.75), (0.3, 0.2, 1.0)):
        q = t_(L)
        u = q / q[-1]
        s = sweep(q, 1300 * 2 ** (0.9 * u), 0.5) * u ** 0.8 * np.clip((1 - u) / 0.14, 0, 1) * (0.6 + 0.4 * np.sin(2 * np.pi * 27 * q))
        put(x, s * a, at, 0.01, 0.03)
    kk.plop(x, 0.55, 900, 0.6, 0.18)
    return x * tail(t_(d), 0.15)


def light(d=1.4):
    """빛이 퍼짐: 0.03초부터 차올라 0.45초에 활짝, 맑은 음이 위로 번짐"""
    t = t_(d)
    env = np.clip(t / 0.45, 0, 1) ** 1.6 * np.exp(-np.clip(t - 0.45, 0, None) * 2.2)
    x = sum(a * tone(f * (1 + 0.002 * np.sin(2 * np.pi * 4.6 * t + f)), t) for f, a in ((293.66, 0.2), (440.0, 0.2), (587.33, 0.16), (739.99, 0.12))) * env
    x += sweep(t, 900 * 2 ** (1.6 * np.clip(t / 0.6, 0, 1)), 0.6) * env * 0.16
    for k, f in enumerate((880.0, 1174.66, 1479.98, 1760.0, 2349.32)):
        at = 0.2 + 0.085 * k
        put(x, bell(t_(d - at), f, 4.6, 0.24 - 0.025 * k, GLASS), at, 0.005, 0.4)
    return x * tail(t, 0.5)


def clap1(a, near=1.0):
    q = t_(0.14)
    s = norm(bp(noise(q), 20, 5)) * np.exp(-q * 70) + norm(bp(noise(q), 40, 9)) * np.exp(-q * 45) * 0.5 + wood(q, 900, 80, 0.3)
    return s * a * near


def clap(d=1.6):
    """천천히 박수: 0.03·0.5·0.97초 짝, 짝, 짝. 1.32초에 작게 한 번 더"""
    x = zeros(d)
    for at, a in ((0.03, 0.85), (0.5, 1.0), (0.97, 0.9), (1.32, 0.5)):
        put(x, clap1(a), at, 0.001, 0.06)
    return cave(x, VAULT, 0.16, 11) * tail(t_(d), 0.15)


def rock(d=2.0):
    """흔들의자 삐걱: 0.05초 앞으로 삐, 1.05초 뒤로 걱. 2초마다 놓으면 이어짐"""
    x = zeros(d)
    for at, f, bend in ((0.05, 400, 0.3), (1.05, 330, -0.25)):
        s = hinge(0.55, 14, 38, ((f * 2, 0.6, 90), (f * 4.1, 1.0, 110), (f * 7, 0.6, 140)), 0.5)
        place(x, s * tail(t_(0.55), 0.15), at)
        put(x, clack(t_(0.14), 300 if bend > 0 else 260, 0.35), at + 0.42, 0.0015, 0.07)
    return x


def knock(d=0.5):
    """똑똑: 0.02·0.2초"""
    x = zeros(d)
    for at, a in ((0.02, 0.9), (0.2, 1.0)):
        q = t_(0.2)
        put(x, clack(q, 410, a) + thud(q, 170, 80, 30, 50) * 0.35 * a, at, 0.001, 0.1)
    return x * tail(t_(d), 0.12)


LOOP = "이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"
# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
ITEMS = (
    ("vt_slam", slam, 0.65, 1.6, 0.03, "육중한 철문 쾅(4·42번 줄)"),
    ("vt_click", click, 0.6, 0.35, 0.105, "딸깍. 0.02초 '딸', 0.105초 '깍'. 이야기의 열쇠"),
    ("vt_wheel", wheel, 0.48, 0.7, 0.03, "자물쇠 바퀴 드르륵. 0.6초에 멈춤"),
    ("vt_creak", creak, 0.52, 1.6, None, "철문 끼이익. 뜩뜩 뜯기는 소리, 0.8초쯤 가장 촘촘"),
    ("vt_creak2", creak2, 0.48, 1.0, None, "친구 집 나무문 끼익(58번 줄)"),
    ("vt_push", push, 0.45, 0.4, 0.02, "손가락 하나로 밀기"),
    ("vt_steps", steps, 0.55, 1.6, 0.03, "여럿이 우르르. 1.3초쯤 멎음"),
    ("vt_brawl", brawl, 0.55, 2.4, 0.02, "우당탕 소동. 2.2초마다 놓으면(0.2초 겹침) 이어짐"),
    ("vt_yank", yank, 0.5, 0.5, 0.18, "휙 당김"),
    ("vt_fall", fall, 0.6, 0.7, 0.03, "쿵 넘어짐"),
    ("vt_thud", thump, 0.52, 0.5, 0.02, "툭, 둥근 충격"),
    ("vt_whoosh", jj.whoosh, 0.45, 0.6, 0.27, "장면 전환 휙"),
    ("vt_flip", flip, 0.5, 2.5, 2.2, "숫자판 촤르륵. 2.2초에 착 멈춤"),
    ("vt_pencil", pencil, 0.42, 0.3, 0.1, "연필 슥"),
    ("vt_pop", jj.pop, 0.48, 0.2, 0.01, "뽁"),
    ("vt_ding", jj.ding, 0.45, 0.5, 0.01, "띵"),
    ("vt_ask", ask, 0.45, 0.5, 0.17, "물음표. 0.17초에 갸웃 올라감"),
    ("vt_ex", ex, 0.5, 0.5, 0.01, "느낌표 팟"),
    ("vt_paper", jj.page, 0.42, 0.4, 0.15, "초대장 종이 사락"),
    ("vt_sack", sack, 0.55, 0.7, 0.04, "자루 털썩"),
    ("vt_wallets", wallets, 0.5, 1.2, 0.03, "지갑이 우르르, 동전 짤랑"),
    ("vt_tick", tick, 0.42, 4.0, 0.02, "시계 째깍(0.5초 간격). 4초마다 겹치지 않게 놓으면 이어짐"),
    ("vt_silence", silence, 0.42, 3.0, None, "빈 금고의 낮은 울림"),
    ("vt_wind", jj.wind_, 0.42, 4.0, None, "바람. " + LOOP),
    ("vt_night", jj.night, 0.4, 4.0, None, "밤 골목 풀벌레. " + LOOP),
    ("vt_steam", steam, 0.42, 0.8, 0.12, "찐빵 김"),
    ("vt_munch", munch, 0.45, 0.7, 0.03, "우물우물 세 번(목소리 아님)"),
    ("vt_sob", sob, 0.45, 0.8, 0.3, "훌쩍 느낌(바람 소리와 물방울, 목소리 아님)"),
    ("vt_tear", lambda: jj.tear(0.6), 0.45, 0.6, 0.26, "눈물 톡. 0.26초에 닿음"),
    ("vt_warm", jj.warm, 0.48, 1.5, 0.1, "따뜻한 울림"),
    ("vt_comic", jj.comic, 0.45, 0.5, 0.01, "띠용"),
    ("vt_fail", jj.fail, 0.48, 0.8, 0.02, "실망한 두 음(0.02·0.3초)"),
    ("vt_stinger", jj.stinger, 0.55, 1.2, 0.02, "긴장되는 짧은 현"),
    ("vt_truth", jj.truth, 0.5, 1.2, 0.36, "깨달음. 0.36초에 맑은 음"),
    ("vt_rise", jj.rise, 0.55, 2.5, 2.35, "차오르는 긴장. 2.35초에 가장 크고 뚝"),
    ("vt_light", light, 0.48, 1.4, 0.45, "문틈으로 빛이 퍼짐"),
    ("vt_clap", clap, 0.5, 1.6, 0.03, "천천히 박수(0.03·0.5·0.97·1.32초)"),
    ("vt_rock", rock, 0.42, 2.0, 0.05, "흔들의자 삐걱(0.05·1.05초). 2초마다 놓으면 이어짐"),
    ("vt_knock", knock, 0.52, 0.5, 0.02, "똑똑(0.02·0.2초)"),
    ("vt_morn", kk.morn, 0.45, 1.0, 0.02, "아침 종 댕"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        rs.seed(4010 + i)          # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        base.rs.seed(4010 + i)
        x = np.asarray(fn(), dtype=np.float64)
        x = hp(x, 0.443 * SR / 18)
        save(os.path.join(out, name + ".wav"), edge(x), pk)
    print("vt sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
