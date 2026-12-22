"""23편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

세상의 모든 문이 뒤섞인 날: dr_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_dr.py <out_root>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_sfx_cl as cl  # noqa: E402
import make_sfx_hp as base  # noqa: E402
from make_sfx import SR, save  # noqa: E402
from make_sfx_nj import edge, hp, lp, t_  # noqa: E402
from make_sfx_cv import att, bell, bp, place  # noqa: E402
from make_sfx_hp import fade_out, norm, shimmer, soft_saw, thud, tone  # noqa: E402
from make_sfx_cl import bump, drive, drops, noise, sparkle, sweep, tail  # noqa: E402

rs = cl.rs


# ---------------------------------------------------------------- 도구

def metal(q, f, dec=22, bright=1.0):
    """쇠 부품이 맞물리는 소리: 어긋난 배음의 짧은 울림 + 딱 하는 접촉음"""
    x = sum(a * np.sin(2 * np.pi * f * r * q) * np.exp(-q * dec * (1 + 0.35 * k))
            for k, (r, a) in enumerate(((1, 0.6), (1.58, 0.45), (2.41, 0.4 * bright), (3.73, 0.28 * bright), (5.2, 0.15 * bright))))
    x += bp(noise(q), 12, 2.4) * np.exp(-q * 130) * 0.4 * bright
    return x * att(q, 0.0008)


def clack(L=0.34, f=620, low=95):
    """철컥 한 번: 0초에 '철', 0.09초에 묵직한 '컥'"""
    x = np.zeros(int(L * SR))
    q = t_(0.12)
    place(x, metal(q, f * 1.5, 45) * fade_out(q, 0.05) * 0.5, 0.0)
    q = t_(0.05)
    place(x, bp(noise(q), 10, 3) * np.sin(np.pi * q / q[-1]) * 0.12, 0.035)
    q = t_(L - 0.09)
    place(x, (metal(q, f, 20) + drive(thud(q, low, 110, 20, 35), 1.8) * 0.75 * att(q, 0.001)) * fade_out(q, 0.1), 0.09)
    return x


def swell(t, d, L=0.5):
    """양끝을 L 초씩 겹쳐 이으면 크기가 일정한 페이드 (사인·코사인)"""
    return np.sin(np.pi / 2 * np.clip(t / L, 0, 1)) * np.sin(np.pi / 2 * np.clip((d - t) / L, 0, 1))


def wind(t, d, f0, depth, width, k=1):
    """바람: 중심 음높이가 너울거리는 대역 노이즈. 길이 d 안에서 너울이 정확히 돌아와 이어 붙일 수 있음"""
    p = 2 * np.pi * t / d
    w = 0.6 * np.sin(k * p + 0.4) + 0.4 * np.sin((k + 1) * p + 2.0)
    return sweep(t, f0 * 2 ** (depth * w), width) * (0.75 + 0.25 * w)


def foot(L, f, dec, hard):
    """발 딛는 소리 하나: 둥근 퉁 + 바닥 마찰"""
    q = t_(L)
    return (thud(q, f, 90, dec, 45) + bp(noise(q), 14, 3) * np.exp(-q * 60) * hard) * att(q, 0.0015) * fade_out(q, L * 0.4)


# ---------------------------------------------------------------- 문과 자물쇠

def open_(d=0.8):
    """문 열림: 손잡이 찰칵 + 짧은 나무 삐걱 + 문이 밀어내는 바람"""
    t = t_(d)
    x = np.zeros(len(t))
    q = t_(0.12)
    place(x, (metal(q, 980, 50) * 0.24 + thud(q, 170, 80, 35, 40) * 0.34) * att(q, 0.001) * fade_out(q, 0.05), 0.02)
    q = t_(0.42)
    u = q / q[-1]
    f = 190 + 130 * u + 25 * np.sin(2 * np.pi * 5 * q)
    cr = bp(soft_saw(f, q, 14), 40, 9) * (0.55 + 0.45 * np.sin(2 * np.pi * (24 + 16 * u) * q))
    place(x, norm(cr) * np.sin(np.pi * u) ** 1.2 * 0.22, 0.1)
    return (x + sweep(t, 420 + 1100 * bump(t, 0.08, 0.8), 0.7) * bump(t, 0.08, 0.78, 1.4) * 0.45) * tail(t, 0.12)


def open_magic(d=1.4):
    """문 열림 + 맑은 반짝: 0.3초부터 다른 세상의 빛이 새어 나옴"""
    x = np.zeros(int(d * SR))
    place(x, open_() * 0.8, 0.0)
    t = t_(d)
    for f, a in ((523.25, 0.12), (783.99, 0.1), (1174.7, 0.06)):
        x += tone(f, t) * a * bump(t, 0.2, d, 1.2)
    for k, f in enumerate((1568.0, 2093.0, 2349.3, 3136.0)):
        q = t_(d - 0.3 - 0.08 * k)
        place(x, bell(q, f, 5, 0.26, ((1, 1), (2.0, 0.18))) * att(q, 0.002) * fade_out(q, 0.25), 0.3 + 0.08 * k)
    return x * tail(t, 0.35)


def shut(d=0.6):
    """쾅: 두꺼운 문이 문틀에 부딪힘 (0.05초에 충격)"""
    x = np.zeros(int(d * SR))
    q = t_(0.055)
    place(x, sweep(q, 500 + 14000 * q) * (q / 0.055) ** 2 * 0.2 * fade_out(q, 0.008), 0.0)
    q = t_(d - 0.05)
    place(x, drive(thud(q, 78, 170, 13, 28), 3.2) * att(q, 0.001) * 0.6, 0.05)
    place(x, (tone(212, q) * np.exp(-q * 18) * 0.35 + tone(347, q) * np.exp(-q * 20) * 0.4 + tone(561, q) * np.exp(-q * 28) * 0.25) * att(q, 0.001), 0.05)
    place(x, lp(noise(q), 5) * np.exp(-q * 32) * att(q, 0.001) * 0.9, 0.05)
    q = t_(0.14)
    place(x, metal(q, 760, 40) * 0.16 * fade_out(q, 0.06), 0.09)
    return x * tail(t_(d), 0.25)


def lock(d=0.5):
    """철컥: 0.03초 '철', 0.12초 '컥'"""
    x = np.zeros(int(d * SR))
    return place(x, clack(0.46), 0.03) * tail(t_(d), 0.15)


LOCK_RUN = (0.05, 0.42, 0.76, 1.07, 1.35, 1.6, 1.83, 2.04)


def lock_run(d=2.5):
    """철컥이 점점 다가옴: 멀고 흐린 소리에서 가깝고 또렷한 소리로, 간격도 좁아짐"""
    x = np.zeros(int(d * SR))
    for k, at in enumerate(LOCK_RUN):
        u = k / (len(LOCK_RUN) - 1)
        c = clack(0.42, 560 + 40 * (k % 3), 88)
        if u < 1:
            c = lp(c, 2 + 14 * (1 - u) ** 1.5)
        place(x, c * (0.16 + 0.84 * u ** 1.6), at)
        if u < 0.8:  # 먼 소리에는 광장의 메아리
            place(x, lp(c, 16) * 0.25 * (1 - u), at + 0.11)
    return x * tail(t_(d), 0.15)


def key_rise(d=3.0):
    """거대한 열쇠 등장: 차오르는 저음 + 0.9초에 웅장한 금속 울림"""
    t = t_(d)
    up = np.clip(t / 0.9, 0, 1) ** 1.6 * np.clip((1.3 - t) / 0.4, 0, 1)
    x = sweep(t, 220 * 2 ** (2.4 * np.clip(t / 0.95, 0, 1)), 0.8) * up * 0.45
    q = t_(d - 0.9)
    g = np.zeros(len(q))
    for k, (r, a) in enumerate(((1, 0.5), (1.5, 0.35), (2.0, 0.4), (2.76, 0.3), (4.07, 0.2), (5.43, 0.13), (6.8, 0.07))):
        f = 130.8 * r
        g += a * (np.sin(2 * np.pi * f * q) + 0.6 * np.sin(2 * np.pi * (f * 1.004 + 0.6) * q)) * np.exp(-q * (0.9 + 0.28 * k))
    place(x, g * att(q, 0.012) * 0.8, 0.9)
    place(x, drive(thud(q, 52, 90, 3.5, 16), 2.2) * att(q, 0.004) * 0.6, 0.9)
    for f, a in ((261.6, 0.12), (392.0, 0.12), (523.25, 0.08)):
        x += tone(f * (1 + 0.002 * np.sin(2 * np.pi * 4.5 * t)), t) * a * bump(t, 0.4, d, 0.9)
    place(x, shimmer(q, 10, 2500, 6000, 1.2, 2.5) * att(q, 0.15) * 0.25, 0.9)
    return x * tail(t, 0.9)


def key_turn(d=1.2):
    """거대한 철컥: 0.05초부터 쇠가 도는 드르륵, 0.42초에 묵직한 '컥'"""
    x = np.zeros(int(d * SR))
    for k in range(6):
        q = t_(0.09)
        place(x, (metal(q, 330 + 22 * k, 45) + thud(q, 120, 80, 40, 40) * 0.6) * fade_out(q, 0.04) * (0.2 + 0.035 * k), 0.05 + 0.055 * k)
    q = t_(d - 0.42)
    place(x, drive(thud(q, 56, 150, 7.5, 24), 3.0) * att(q, 0.001) * 0.6, 0.42)
    place(x, metal(q, 330, 5.5, 1.0) * 0.95, 0.42)
    place(x, lp(noise(q), 5) * np.exp(-q * 30) * att(q, 0.001) * 0.35, 0.42)
    return x * tail(t_(d), 0.4)


# ---------------------------------------------------------------- 세계의 바람과 물

def wind_ice(d=3.0):
    """남극 찬바람: 가늘게 휘파람 부는 높은 바람 (양끝 0.5초 겹쳐 이으면 이음매 없음)"""
    t = t_(d)
    x = wind(t, d, 620, 0.7, 0.55) + 0.35 * wind(t, d, 1900, 0.5, 0.3, 2) + 0.35 * norm(lp(noise(t), 60))
    return x * swell(t, d)


def storm(d=4.0):
    """눈보라: 두껍게 몰아치는 바람 + 눈알갱이 (양끝 0.5초 겹쳐 이으면 이음매 없음)"""
    t = t_(d)
    x = wind(t, d, 420, 1.0, 0.9, 2) + 0.55 * wind(t, d, 1300, 0.8, 0.5, 3)
    x += norm(lp(noise(t), 70)) * 0.45
    grit = hp(noise(t), 4) * np.clip(norm(lp(noise(t), 900)), 0, 1)
    return (x + norm(grit) * 0.16) * swell(t, d)


def sand(d=2.0):
    """모래바람: 마른 쉬이익 + 자잘한 모래알"""
    t = t_(d)
    env = att(t, 0.18) ** 1.2 * tail(t, 1.3)
    x = sweep(t, 1500 + 1600 * bump(t, 0, 1.4), 0.9) * env * 0.7
    x += sweep(t, 480 + 200 * bump(t, 0, 1.6), 0.6) * env * 0.4
    gr = bp(noise(t), 7, 2.2) * np.clip(norm(lp(noise(t), 260)), 0, 1) ** 1.5
    return x + norm(gr) * env * 0.35


def wave(d=3.0):
    """파도: 밀려와 1.2초에 부서지고 거품이 스르르 빠짐"""
    t = t_(d)
    rise = np.clip(t / 1.2, 0, 1) ** 1.7
    env = rise * np.where(t < 1.2, 1, np.exp(-(t - 1.2) * 1.3))
    x = sweep(t, 330 * 2 ** (1.9 * rise) * np.where(t < 1.2, 1, np.exp(-(t - 1.2) * 0.35)), 0.95) * env
    x += norm(lp(noise(t), 55)) * env * 0.35
    fizz = hp(noise(t), 4.5) * np.clip(t - 1.0, 0, 0.5) * 2 * np.exp(-np.clip(t - 1.5, 0, 9) * 1.4)
    x += norm(fizz) * 0.14
    return drops(x, 1.3, 2.6, 16, 700, 2100, 0.07) * tail(t, 0.9)


def cloud(d=2.0):
    """구름 위: 포근한 산들바람 + 맑은 풍경 소리"""
    t = t_(d)
    x = sweep(t, 900 + 400 * np.sin(2 * np.pi * t / d), 0.5) * bump(t, 0, d, 1.2) * 0.16
    for at, f, a in ((0.08, 2093.0, 0.42), (0.3, 3136.0, 0.3), (0.52, 2637.0, 0.36), (0.86, 3520.0, 0.24), (1.08, 2349.3, 0.28)):
        q = t_(d - at)
        place(x, bell(q, f, 3.2, a, ((1, 1), (2.76, 0.16), (5.4, 0.04))) * att(q, 0.002), at)
    return x * tail(t, 0.7)


def bubble(d=2.0):
    """욕조 거품 보글: 작고 동그란 거품이 톡톡"""
    t = t_(d)
    x = norm(lp(noise(t), 40)) * bump(t, 0, d, 0.6) * 0.06
    drops(x, 0.03, d - 0.3, 24, 320, 780, 0.6, 0.06, 0.13, 0.8, 20)
    drops(x, 0.08, d - 0.25, 22, 800, 1700, 0.25, 0.04, 0.08, 0.6, 32)
    return x * tail(t, 0.25)


# ---------------------------------------------------------------- 펭귄과 발

def peng(d=0.4):
    """펭귄 꽥: 콧소리 나는 장난감 나팔 같은 한마디 (전부 합성)"""
    t = t_(d)
    u = t / d
    f = 330 + 170 * bump(t, 0, 0.3) - 60 * u
    s = soft_saw(f * (1 + 0.02 * np.sin(2 * np.pi * 34 * t)), t, 16)
    x = norm(bp(s, 24, 14)) * 0.8 + norm(bp(s, 9, 7)) * 0.3 + tone(f, t) * 0.25
    return x * att(t, 0.018) * np.clip((0.37 - t) / 0.16, 0, 1) ** 1.3 * (0.85 + 0.15 * np.sin(2 * np.pi * 34 * t))


def peng_step(d=1.5):
    """뒤뚱 발소리: 물갈퀴 발이 찰박찰박, 좌우 음이 번갈아"""
    x = np.zeros(int(d * SR))
    for k in range(6):
        at = 0.03 + 0.23 * k
        place(x, foot(0.13, 190 if k % 2 else 235, 32, 0.35) * 0.8, at)
        q = t_(0.05)
        place(x, tone((620 if k % 2 else 780) * (1 + 3 * q), q) * np.sin(np.pi * q / q[-1]) ** 2 * 0.16, at + 0.01)
    return x


def slide(d=1.2):
    """미끄러짐: 배를 깔고 슈우욱 지나감"""
    t = t_(d)
    env = att(t, 0.07) * np.clip((d - t) / 0.75, 0, 1) ** 1.2
    x = sweep(t, 850 * 2 ** (1.6 * bump(t, 0, 1.1)), 0.6) * env
    x += sweep(t, 3800 - 1300 * t, 0.35) * env * 0.22
    x += thud(t, 120, 90, 16, 30) * att(t, 0.002) * 0.5
    return x


def step_run(d=2.0):
    """달리는 발소리: 돌바닥을 빠르게 (0.18초 간격, 11걸음)"""
    x = np.zeros(int(d * SR))
    for k in range(11):
        place(x, foot(0.15, 125 if k % 2 else 145, 34, 1.5) * rs.uniform(0.82, 1), 0.02 + 0.18 * k + rs.uniform(0, 0.008))
    return x * tail(t_(d), 0.05)


# ---------------------------------------------------------------- 시간·소식·마음

def tick(d=3.0):
    """똑딱: 0.5초마다 똑(높음)·딱(낮음) 여섯 번. 3초 간격으로 이어 붙이면 박자가 맞음"""
    x = np.zeros(int(d * SR))
    for k in range(6):
        f = 1250 if k % 2 == 0 else 930
        q = t_(0.16)
        s = tone(f, q) * np.exp(-q * 55) * 0.6 + tone(f * 2.3, q) * np.exp(-q * 90) * 0.25 + thud(q, 230, 80, 45, 40) * 0.4
        place(x, (s + bp(noise(q), 8, 2.5) * np.exp(-q * 200) * 0.25) * att(q, 0.0008) * fade_out(q, 0.06), 0.02 + 0.5 * k)
    return x


def gong(d=2.5):
    """자정 종: 큰 탑시계 종 한 번"""
    t = t_(d)
    x = np.zeros(len(t))
    for r, a, k in ((0.5, 0.35, 0.8), (1, 0.5, 1.1), (1.19, 0.3, 1.5), (1.5, 0.2, 1.7), (2, 0.4, 1.9), (2.66, 0.15, 2.8), (4.1, 0.1, 4.5)):
        x += a * np.sin(2 * np.pi * 220 * r * t) * np.exp(-t * k) * (1 + 0.12 * np.sin(2 * np.pi * 2.2 * t))
    x += bp(noise(t), 30, 6) * np.exp(-t * 70) * 0.25
    return x * att(t, 0.002) * tail(t, 1.0)


def news(d=1.0):
    """뉴스 시작 신호음: 짧은 네 음 (이 영상용으로 새로 지은 음, 실제 방송 음 아님)"""
    x = np.zeros(int(d * SR))
    for at, f, a in ((0.0, 587.33, 0.5), (0.11, 880.0, 0.5), (0.22, 698.46, 0.5), (0.38, 1046.5, 0.7)):
        L = 0.6 if at > 0.3 else 0.16
        q = t_(L)
        s = lp(soft_saw(f, q, 8), 9) * 0.35 + bell(q, f, 4, 0.5, ((1, 1), (2.0, 0.3), (3.0, 0.1))) + tone(f / 2, q) * 0.2
        place(x, s * att(q, 0.004) * fade_out(q, L * 0.7) * a, at)
    q = t_(0.6)
    place(x, drive(thud(q, 98, 70, 9, 25), 1.6) * att(q, 0.002) * fade_out(q, 0.3) * 0.4, 0.38)
    return x


def idea(d=0.6):
    """번쩍 띵: 두 음이 톡 튀어 오름"""
    x = np.zeros(int(d * SR))
    for at, f, a in ((0.0, 1568.0, 0.35), (0.07, 2349.3, 0.6)):
        q = t_(d - at)
        place(x, bell(q, f, 6.5, a, ((1, 1), (2.0, 0.25), (3.0, 0.08))) * att(q, 0.0015) * fade_out(q, 0.3), at)
    return x


def truth(d=1.5):
    """진실이 풀림: 넓은 화음이 열리며 맑게 울림"""
    t = t_(d)
    x = np.zeros(len(t))
    for k, f in enumerate((392.0, 587.33, 783.99, 987.77, 1174.7)):
        q = t_(d - 0.045 * k)
        place(x, bell(q, f, 1.8, 0.34 - 0.03 * k, ((1, 1), (2.0, 0.25), (3.0, 0.08))) * att(q, 0.006), 0.045 * k)
    return sparkle(x, 0.25, 0.8, 5, (2349.3, 3136.0, 3951.1), 0.12, 5) * tail(t, 0.8)


def warm(d=1.5):
    """따뜻한 반짝: 포근한 화음 위로 작은 종이 흩어짐"""
    t = t_(d)
    x = sum(a * tone(f * (1 + 0.0015 * np.sin(2 * np.pi * 4 * t)), t)
            for f, a in ((349.23, 0.3), (440.0, 0.24), (523.25, 0.2), (698.46, 0.1))) * bump(t, 0, d, 0.9)
    for k, f in enumerate((1396.9, 1760.0, 2093.0, 2793.8)):
        q = t_(d - 0.12 - 0.13 * k)
        place(x, bell(q, f, 4.5, 0.26, ((1, 1), (2.0, 0.15))) * att(q, 0.003), 0.12 + 0.13 * k)
    return x * tail(t, 0.6)


def whoosh(d=0.6):
    """장면 전환 휙: 문 사이를 지나가는 바람"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.5, 0, 1) ** 1.7 * np.clip((1 - u) / 0.5, 0, 1) ** 1.4
    return (sweep(t, 450 * 2 ** (2.7 * bump(t, 0, d)), 0.7) + 0.25 * sweep(t, 260 + 200 * u, 0.5)) * env


def oops(d=0.5):
    """민망한 뿅: 톡 튀어 올랐다가 힘없이 내려옴"""
    t = t_(d)
    f = np.where(t < 0.12, 480 * 2 ** (1.1 * t / 0.12), 480 * 2 ** (1.1 - 1.7 * np.clip((t - 0.12) / 0.34, 0, 1) ** 0.8))
    f = f * (1 + 0.035 * np.sin(2 * np.pi * 13 * t) * np.clip((t - 0.15) / 0.1, 0, 1))
    return (tone(f, t) + 0.25 * tone(2 * f, t) + 0.1 * tone(3 * f, t)) * att(t, 0.005) * np.clip((0.47 - t) / 0.28, 0, 1) ** 1.2


def sting(d=1.8):
    """반전 띵: 단단한 한 음 뒤에 어긋난 음이 겹쳐 멈칫"""
    t = t_(d)
    x = bell(t, 987.77, 2.3, 0.5, ((1, 1), (2.0, 0.28), (3.01, 0.1))) * att(t, 0.001)
    q = t_(d - 0.16)
    place(x, bell(q, 1396.9, 2.4, 0.4, ((1, 1), (2.0, 0.2))) * att(q, 0.001), 0.16)
    x += drive(thud(t, 82.4, 60, 2.8, 20), 1.8) * att(t, 0.004) * 0.35
    return x * tail(t, 0.8)


# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
ITEMS = (
    ("dr_open", open_, 0.5, 0.8, 0.02, "문 열림. 손잡이 찰칵 뒤 문이 밀림"),
    ("dr_open_magic", open_magic, 0.5, 1.4, 0.3, "문 열림 + 맑은 반짝. 다른 세상이 보일 때(0.3초부터 반짝)"),
    ("dr_shut", shut, 0.65, 0.6, 0.05, "문 쾅 닫힘"),
    ("dr_lock", lock, 0.6, 0.5, 0.12, "철컥 한 번(0.03초 '철', 0.12초 '컥')"),
    ("dr_lock_run", lock_run, 0.62, 2.5, 2.13, "철컥이 점점 다가오며 이어짐(8번, 마지막이 가장 큼)"),
    ("dr_key_rise", key_rise, 0.65, 3.0, 0.9, "거대한 열쇠 등장. 0.9초에 웅장한 금속 울림"),
    ("dr_key_turn", key_turn, 0.65, 1.2, 0.42, "거대한 철컥. 드르륵 돌다 0.42초에 컥"),
    ("dr_wind_ice", wind_ice, 0.42, 3.0, None, "남극 찬바람. 이어 쓸 때 2.5초마다 놓기(0.5초 겹침)"),
    ("dr_storm", storm, 0.5, 4.0, None, "눈보라. 이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"),
    ("dr_sand", sand, 0.45, 2.0, None, "모래바람, 모래가 확 쏟아짐"),
    ("dr_wave", wave, 0.48, 3.0, 1.2, "파도. 1.2초에 부서짐"),
    ("dr_cloud", cloud, 0.42, 2.0, 0.08, "구름 위 맑은 바람과 풍경 소리"),
    ("dr_peng", peng, 0.48, 0.4, 0.02, "펭귄 꽥(합성음)"),
    ("dr_peng_step", peng_step, 0.42, 1.5, 0.03, "펭귄 뒤뚱 발소리(0.23초 간격 6걸음)"),
    ("dr_slide", slide, 0.5, 1.2, 0.0, "얼음·돌 위를 배로 미끄러짐"),
    ("dr_step_run", step_run, 0.45, 2.0, 0.02, "달리는 발소리(0.18초 간격 11걸음)"),
    ("dr_tick", tick, 0.42, 3.0, 0.02, "똑딱(0.5초 간격 6번). 이어 쓸 때 3초마다 놓기"),
    ("dr_gong", gong, 0.6, 2.5, 0.0, "자정 종 한 번"),
    ("dr_news", news, 0.5, 1.0, 0.38, "뉴스 시작 신호음(새로 지은 네 음, 마지막 음 0.38초)"),
    ("dr_idea", idea, 0.5, 0.6, 0.07, "번쩍 띵, 전구"),
    ("dr_truth", truth, 0.5, 1.5, 0.0, "진실이 풀리는 맑은 울림"),
    ("dr_warm", warm, 0.48, 1.5, 0.12, "따뜻한 반짝, 재회·결말"),
    ("dr_whoosh", whoosh, 0.45, 0.6, 0.3, "장면 전환 휙(0.3초 부근이 가장 큼)"),
    ("dr_oops", oops, 0.45, 0.5, 0.12, "민망한 뿅(모르는 집 욕실)"),
    ("dr_bubble", bubble, 0.42, 2.0, None, "욕조 거품 보글보글"),
    ("dr_sting", sting, 0.5, 1.8, 0.0, "반전 띵(0.16초에 둘째 음)"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(2300 + i)
        base.rs.seed(2300 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("dr sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
