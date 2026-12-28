"""38편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

죽은 척만 하는 최강 헌터: jj_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_jj.py <out_root>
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
from make_sfx_hp import fade_out, norm, soft_saw, thud, tone  # noqa: E402
from make_sfx_cl import bump, noise, sweep, tail  # noqa: E402
from make_sfx_mu import flutter, grains, scrape, swell, wind, wood, zeros  # noqa: E402
from make_sfx_kw import cave, clink, metal  # noqa: E402
from make_sfx_fk import boom, hum, slow  # noqa: E402

rs = cl.rs
SOFT = ((1, 1), (2.0, 0.28), (3.01, 0.1))
GLASS = ((1, 1), (2.0, 0.2), (2.92, 0.08))
HALL = (0.13, 0.27, 0.43)          # 추모관 돌방 울림
# 구두 소리: 왼발(빨강, 불)은 낮고, 오른발(파랑, 번개)은 높다. 35번 줄의 열쇠
LEFT, RIGHT = 470.0, 640.0


def put(x, s, at, a=0.0015, out=0.1):
    """앞뒤를 다듬어 놓기"""
    q = np.arange(len(s)) / SR
    return place(x, s * att(q, a) * fade_out(q, min(out, q[-1] * 0.6)), at)


def heel(x, at, f, a=1.0):
    """구두 한 걸음 또각: 뒤꿈치가 딱, 0.075초 뒤 앞코가 톡"""
    q = t_(0.2)
    s = wood(q, f, 40, 0.9) + thud(q, 150, 120, 36, 60) * 0.5 + norm(bp(noise(q), 14, 4)) * np.exp(-q * 150) * 0.4
    put(x, s * a, at, 0.001)
    q = t_(0.12)
    put(x, (wood(q, f * 1.32, 62, 0.5) + norm(bp(noise(q), 20, 6)) * np.exp(-q * 120) * 0.2) * a * 0.62, at + 0.075, 0.001, 0.05)
    return x


# ---------------------------------------------------------------- 발소리

def step_l(d=0.35):
    """왼발(빨간 구두, 불) 또각: 낮은 음"""
    return cave(heel(zeros(d), 0.02, LEFT), (0.12,), 0.2, 12) * tail(t_(d), 0.12)


def step_r(d=0.35):
    """오른발(파란 구두, 번개) 또각: 높은 음"""
    return cave(heel(zeros(d), 0.02, RIGHT), (0.12,), 0.2, 12) * tail(t_(d), 0.12)


def step(d=0.35):
    """구두 또각 (왼발도 오른발도 아닌 가운데 음)"""
    return cave(heel(zeros(d), 0.02, 545), (0.12,), 0.2, 12) * tail(t_(d), 0.12)


def step2(d=2.0):
    """돌방에서 다가오는 네 걸음: 0.05·0.52·0.99·1.46초, 왼·오른·왼·오른. 갈수록 크고 또렷"""
    x = zeros(d)
    for k in range(4):
        s = heel(zeros(0.4), 0.0, RIGHT if k % 2 else LEFT)
        near = 0.35 + 0.65 * k / 3
        place(x, (s * near + lp(s, 16) * (1 - near)) * near ** 0.5, 0.05 + 0.47 * k)
    return cave(x, HALL, 0.36, 9) * tail(t_(d), 0.25)


# ---------------------------------------------------------------- 심장

def beat1(L, f, a, up=5.0):
    q = t_(L)
    s = thud(q, f, 70, 13, 28) * 0.8 + tone(f * up * (1 + 0.35 * np.exp(-q * 42)), q) * np.exp(-q * 22) * 0.42 + norm(bp(noise(q), 52, 18)) * np.exp(-q * 50) * 0.16
    return s * a


def heart(d=2.0):
    """콩닥콩닥: 귀여운 작은 심장, 0.03초부터 1초 간격 두 번. 2초마다 놓으면 이어짐"""
    x = zeros(d)
    for at, f, a in ((0.03, 92, 1.0), (0.25, 108, 0.72), (1.03, 92, 1.0), (1.25, 108, 0.72)):
        put(x, beat1(0.3, f, a), at, 0.004, 0.14)
    return x * tail(t_(d), 0.2)


def stop(d=0.6):
    """심장이 멈추는 툭: 0.03초 콩, 0.24초에 힘없이 툭, 음이 내려가며 꺼짐"""
    x = zeros(d)
    put(x, beat1(0.2, 92, 0.6), 0.03, 0.004, 0.1)
    q = t_(d - 0.24)
    s = tone(300 * 2 ** (-1.5 * np.clip(q / 0.2, 0, 1)), q) * np.exp(-q * 12) * 0.5 + thud(q, 66, 80, 16, 30) * 0.8 + wood(q, 420, 34, 0.7)
    put(x, s, 0.24, 0.003, 0.16)
    return x * tail(t_(d), 0.15)


def beat(d=0.9):
    """크게 쿵: 0.03초, 멎었던 심장이 되살아남. 뒤에 따뜻한 울림"""
    x = zeros(d)
    q = t_(d - 0.03)
    s = boom(q, 58, 6, 3.4) + tone(330 * (1 + 0.5 * np.exp(-q * 34)), q) * np.exp(-q * 11) * 0.36
    s += (bell(q, 293.66, 4.5, 0.12, SOFT) + bell(q, 440, 5, 0.09, SOFT)) * np.clip(q / 0.06, 0, 1)
    put(x, s, 0.03, 0.003, 0.35)
    return cave(x, HALL, 0.22, 14) * tail(t_(d), 0.3)


# ---------------------------------------------------------------- 추모관

def bell_(d=1.6):
    """장례식의 맑은 종: 0.02초, 높고 고운 청동 종"""
    x = zeros(d)
    q = t_(d - 0.02)
    s = sum(a * np.sin(2 * np.pi * 587.33 * r * q + 0.3 * r) * np.exp(-q * k) for r, a, k in ((0.5, 0.26, 1.6), (1, 0.6, 2.0), (1.003, 0.25, 2.0), (1.19, 0.16, 3.2), (1.5, 0.14, 3.4), (2.0, 0.28, 4.0), (2.67, 0.1, 7), (4.02, 0.05, 11)))
    s += wood(q, 900, 90, 0.16)
    put(x, s, 0.02, 0.0015, 0.7)
    return cave(x, HALL, 0.2, 10) * tail(t_(d), 0.6)


def hush(d=4.0):
    """고요한 큰 방의 울림: 낮은 공기와 먼 유리의 여린 떨림"""
    t = t_(d)
    x = norm(lp(noise(t), 120)) * 0.24 + wind(t, d, 290, 0.25, 0.6, 1) * 0.3 + wind(t, d, 900, 0.2, 0.4, 2) * 0.07
    x += hum(t, ((146.8, 0.13), (220.0, 0.12), (293.7, 0.09))) * (0.8 + 0.2 * slow(t, 1))
    x += hum(t, ((587.3, 0.03), (880.0, 0.022))) * (0.5 + 0.5 * slow(t, 1, 2.0))
    return x * swell(t, d)


def lid(d=1.6):
    """나무 뚜껑: 0.04초부터 스르르, 1.0초에 쿵 닫힘"""
    x = zeros(d)
    q = t_(0.98)
    u = q / q[-1]
    s = sweep(q, 520 + 420 * u, 0.6) * (0.55 + 0.45 * flutter(q, 300)) * 0.55 + norm(bp(noise(q), 100, 26)) * 0.3
    s += lp(soft_saw(150 * (1 + 0.25 * u), q, 8), 24) * np.clip(np.sin(2 * np.pi * 21 * q), 0, 1) ** 2 * 0.14
    place(x, s * np.sin(np.pi * u ** 0.85) ** 0.8, 0.04)
    q = t_(d - 1.0)
    s = boom(q, 78, 11) * 0.8 + wood(q, 215, 22, 0.75) + wood(q, 348, 32, 0.4)
    put(x, s, 1.0, 0.0018, 0.3)
    return cave(x, HALL, 0.22, 14) * tail(t_(d), 0.3)


def flop(d=0.6):
    """털썩: 0.03초 무릎, 0.15초에 몸이 푹. 옷자락"""
    x = zeros(d)
    q = t_(0.2)
    put(x, (thud(q, 130, 80, 26, 40) * 0.6 + wood(q, 300, 46, 0.25)) * 0.6, 0.03)
    q = t_(d - 0.15)
    s = boom(q, 74, 13) * 0.8 + norm(bp(noise(q), 46, 9)) * np.exp(-q * 20) * 0.45
    put(x, s, 0.15, 0.004, 0.25)
    q = t_(0.3)
    place(x, sweep(q, 1500 - 2200 * q, 0.6) * np.sin(np.pi * q / q[-1]) ** 1.5 * 0.16, 0.16)
    return x * tail(t_(d), 0.2)


def tear(d=0.7):
    """눈물 톡: 0.04초부터 미끄러져 0.26초에 톡, 옥빛 물결이 번짐"""
    x = zeros(d)
    q = t_(0.22)
    u = q / q[-1]
    place(x, tone(1760 * 2 ** (-0.5 * u), q) * np.sin(np.pi * u ** 0.7) ** 1.3 * 0.2, 0.04)
    q = t_(d - 0.26)
    s = tone(820 * (1 + 0.9 * np.clip(q / 0.05, 0, 1)), q) * np.exp(-q * 28) * 0.55 + bell(q, 1174.66, 7, 0.45, GLASS)
    put(x, s, 0.26, 0.002, 0.2)
    q = t_(d - 0.4)
    put(x, bell(q, 1760, 8, 0.2, GLASS), 0.4, 0.01, 0.2)
    return x * tail(t_(d), 0.25)


# ---------------------------------------------------------------- 능력

def crackle(x, t0, t1, cnt, amp):
    for at in np.sort(rs.uniform(t0, t1, cnt)):
        q = t_(0.05)
        s = norm(bp(noise(q), 14, 3)) * np.exp(-q * rs.uniform(140, 300)) + wood(q, rs.uniform(800, 1800), 120, 0.5)
        put(x, s * amp * rs.uniform(0.3, 1), at, 0.0008, 0.02)
    return x


def fire(d=1.0):
    """불 화르르: 0.12초쯤 확 붙어 일렁이다 잦아듦"""
    t = t_(d)
    env = np.clip(t / 0.12, 0, 1) ** 1.4 * np.exp(-np.clip(t - 0.16, 0, None) * 2.0)
    fl = 0.5 + 0.5 * flutter(t, 1400)
    x = (sweep(t, 460 + 520 * env, 0.8) * 0.7 + norm(lp(noise(t), 70)) * 0.45 + norm(bp(noise(t), 24, 7)) * 0.16) * env * fl
    return crackle(x, 0.12, 0.85, 14, 0.42) * tail(t, 0.35)


def firewave(d=1.2):
    """불 파도: 0.02초에 터져 다가오며 0.55초쯤 가장 크고 지나감"""
    t = t_(d)
    u = np.clip(t / 0.55, 0, 1)
    env = (0.35 + 0.65 * u ** 1.5) * np.exp(-np.clip(t - 0.58, 0, None) * 4.2) * np.clip(t / 0.03, 0, 1)
    x = (sweep(t, 360 * 2 ** (1.5 * np.sin(np.pi * np.clip(t / 1.1, 0, 1))), 0.85) * 0.8 + norm(lp(noise(t), 60)) * 0.6) * env * (0.7 + 0.3 * flutter(t, 900))
    q = t_(0.5)
    put(x, boom(q, 70, 12) * 0.42, 0.02, 0.003, 0.25)
    return crackle(x, 0.1, 1.0, 16, 0.32) * tail(t, 0.4)


def zap(q, f):
    """전기가 지직: 불규칙하게 끊기는 톱니 음"""
    g = np.clip(norm(lp(noise(q), 110)) * 2.2, 0, 1)
    j = 1 + 0.16 * norm(lp(noise(q), 260))
    return lp(soft_saw(f * j, q, 16), 7) * g


def bolt(d=0.8):
    """번개: 0.02초 쩍 갈라지고 지직, 낮게 우르릉"""
    x = zeros(d)
    for at, a in ((0.02, 1.0), (0.05, 0.6), (0.1, 0.5), (0.17, 0.3)):
        q = t_(0.2)
        put(x, (norm(bp(noise(q), 18, 2.6)) * np.exp(-q * 46) + wood(q, rs.uniform(600, 1100), 46, 0.4)) * a, at, 0.0008)
    q = t_(0.5)
    put(x, zap(q, 170) * np.exp(-q * 7) * 0.5, 0.03, 0.002, 0.2)
    q = t_(d - 0.03)
    put(x, boom(q, 54, 8, 3.4) * 0.4 + norm(bp(noise(q), 80, 22)) * np.exp(-q * 5) * flutter(q, 1500) * 0.6, 0.03, 0.003, 0.35)
    return x * tail(t_(d), 0.35)


def hit(d=0.6):
    """맞는 소리: 0.02초 퍽, 만화처럼 통통하게"""
    x = zeros(d)
    q = t_(d - 0.02)
    s = boom(q, 84, 14, 3.2) + norm(bp(noise(q), 30, 5)) * np.exp(-q * 34) * 0.7 + tone(420 * 2 ** (-1.6 * np.clip(q / 0.12, 0, 1)), q) * np.exp(-q * 20) * 0.35
    put(x, s, 0.02, 0.0015, 0.3)
    return grains(x, 0.08, 0.3, 14, 0.16, 16, 4) * tail(t_(d), 0.25)


def dodge(d=0.4):
    """휙 피함: 0.14초가 가장 큼"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.35, 0, 1) ** 1.6 * np.clip((1 - u) / 0.65, 0, 1) ** 1.7
    return (sweep(t, 620 * 2 ** (1.9 * np.sin(np.pi * np.clip(u * 1.15, 0, 1))), 0.5) + 0.3 * sweep(t, 420 + 200 * u, 0.5)) * env


def steal(d=1.6):
    """능력이 빠져나감: 0.05초부터 스르륵 빨려 올라가 1.2초에 쏙. 뒤집힌 듯 커지는 소리"""
    x = zeros(d)
    q = t_(1.2)
    u = q / q[-1]
    s = sweep(q, 300 * 2 ** (2.6 * u ** 1.4), 0.6) * u ** 1.6 * 0.6
    for f, a in ((293.66, 0.26), (440.0, 0.2), (587.33, 0.14)):
        s += tone(f * 2 ** (0.5 * u ** 2) * (1 + 0.012 * np.sin(2 * np.pi * (5 + 7 * u) * q)), q) * u ** 1.3 * a
    place(x, s * np.clip((1 - u) / 0.03, 0, 1), 0.02)
    for k in range(9):
        qq = t_(0.3)
        put(x, bell(qq, 880 * 2 ** (k * 2 / 12), 14, 0.1 + 0.015 * k, GLASS), 0.25 + 0.95 * (k / 9) ** 0.7, 0.003)
    q = t_(d - 1.22)
    put(x, tone(520 * 2 ** (-1.4 * np.clip(q / 0.09, 0, 1)), q) * np.exp(-q * 16) * 0.6 + thud(q, 90, 90, 18, 40) * 0.5, 1.22, 0.002, 0.2)
    return cave(x, (0.14, 0.29), 0.2, 12) * tail(t_(d), 0.25)


def orb(d=0.7):
    """구슬 반짝: 0.02초부터 둥근 유리 두 음과 여린 떨림"""
    x = zeros(d)
    for at, f, a in ((0.02, 1318.51, 0.5), (0.12, 1975.53, 0.36)):
        q = t_(d - at)
        put(x, bell(q, f, 5.5, a, GLASS) * (1 + 0.25 * np.sin(2 * np.pi * 9 * q)), at, 0.004, 0.3)
    return x * tail(t_(d), 0.35)


def stars(d=3.0):
    """별이 되어 오름: 맑은 종이 5음계로 천천히 올라가고 따뜻한 화음이 받침"""
    t = t_(d)
    x = sum(a * tone(f * (1 + 0.0018 * np.sin(2 * np.pi * 4.3 * t + f)), t) for f, a in ((220.0, 0.12), (277.18, 0.1), (329.63, 0.11), (440.0, 0.08))) * bump(t, 0, d, 0.8)
    scale = (0, 2, 4, 7, 9)
    for k in range(20):
        at = 0.05 + 2.2 * k / 20 + rs.uniform(0, 0.05)
        f = 554.37 * 2 ** ((scale[k % 5] + (0, 5, 12, 17)[k // 5]) / 12)
        q = t_(min(1.1, d - at))
        put(x, bell(q, min(f, 3000), 4.6, 0.24 * (1 - 0.4 * k / 20), GLASS), at, 0.004, 0.4)
    x += sweep(t, 1500 * 2 ** (1.2 * t / d), 0.5) * bump(t, 0, d, 1.2) * 0.035
    return x * tail(t, 1.0)


# ---------------------------------------------------------------- 푸딩과 웃긴 소리

def pud(d=0.4):
    """푸딩 탱글: 0.01초 톡 하고 말랑하게 두 번 출렁"""
    x = zeros(d)
    q = t_(d - 0.01)
    f = 300 * (1 + 0.22 * np.sin(2 * np.pi * 11 * q) * np.exp(-q * 5))
    s = (tone(f, q) + 0.35 * tone(2 * f, q) + 0.1 * tone(3 * f, q)) * np.exp(-q * 9) + norm(bp(noise(q), 40, 14)) * np.exp(-q * 60) * 0.2
    return put(x, s, 0.01, 0.006, 0.2)


def eat(d=0.4):
    """냠: 0.02초 숟가락 톡, 0.13초에 말랑하게 쏙 (목소리 아님)"""
    x = zeros(d)
    place(x, clink(0.14, 1750, 0.35, 30), 0.02)
    q = t_(0.24)
    f = 240 * 2 ** (1.0 * np.clip(q / 0.07, 0, 1))
    s = tone(f, q) * np.exp(-q * 20) * 0.8 + tone(2 * f, q) * np.exp(-q * 26) * 0.25 + norm(bp(noise(q), 36, 10)) * np.exp(-q * 44) * 0.3
    return put(x, s, 0.13, 0.005, 0.12) * tail(t_(d), 0.1)


def comic(d=0.5):
    """띠용: 0.01초, 늘어난 용수철"""
    x = zeros(d)
    q = t_(d - 0.01)
    f = 220 * (1 + 0.8 * np.clip(q / 0.09, 0, 1)) * (1 + 0.13 * np.sin(2 * np.pi * 15 * q) * np.exp(-q * 3))
    s = (tone(f, q) + 0.42 * tone(2 * f, q) + 0.2 * tone(3.01 * f, q) + 0.08 * tone(4.8 * f, q)) * np.exp(-q * 6.2)
    return put(x, s, 0.01, 0.003, 0.2)


def fail(d=0.8):
    """실망한 두 음: 0.02초 뚜, 0.3초 반음 아래로 처지는 뚜우 (먹먹한 금관 느낌)"""
    x = zeros(d)
    for at, f, L, drop in ((0.02, 311.13, 0.25, 0.0), (0.3, 293.66, 0.48, 0.14)):
        q = t_(L)
        ff = f * 2 ** (-drop * (q / L) ** 2) * (1 + 0.012 * np.sin(2 * np.pi * 6 * q) * (q / L))
        s = lp(soft_saw(ff, q, 9), 16) * (0.8 + 0.2 * np.sin(2 * np.pi * 6 * q)) + tone(ff, q) * 0.3
        put(x, s * np.exp(-q * 2.2), at, 0.018, L * 0.4)
    return x


def ding(d=0.5):
    """띵: 0.01초"""
    x = zeros(d)
    q = t_(d - 0.01)
    return put(x, bell(q, 1396.91, 7, 0.7, SOFT) + wood(q, 1100, 90, 0.12), 0.01, 0.0015, 0.25)


def stamp1(q, k=1.0):
    return thud(q, 120 * k, 130, 30, 50) * 0.7 + wood(q, 330 * k, 46, 0.7) + norm(bp(noise(q), 24, 6)) * np.exp(-q * 70) * 0.5


def stamp(d=0.25):
    """도장 쾅: 0.015초"""
    q = t_(d - 0.015)
    return put(zeros(d), stamp1(q), 0.015, 0.0012, 0.12)


def stamps(d=1.6):
    """도장 줄줄이: 0.03초부터 점점 빨라져 열네 번, 1.38초 마지막이 가장 큼"""
    x = zeros(d)
    ts = 0.03 + 1.35 * (np.arange(14) / 13) ** 0.8
    for k, at in enumerate(ts):
        q = t_(0.17)
        put(x, stamp1(q, 1 + 0.02 * k) * (0.6 if k < 13 else 1.0) * rs.uniform(0.9, 1.05), at, 0.0012, 0.08)
    return x * tail(t_(d), 0.1)


def page(d=0.4):
    """종이 사락: 0.15초쯤 가장 큼"""
    x = zeros(d)
    q = t_(0.3)
    u = q / q[-1]
    place(x, sweep(q, 1500 * 2 ** (0.9 * np.sin(np.pi * u)), 0.7) * np.sin(np.pi * u ** 0.85) ** 1.4 * (0.5 + 0.5 * flutter(q, 260)) * 0.7, 0.02)
    return grains(x, 0.04, 0.31, 18, 0.26, 14, 3.4, 0.005, 0.018) * tail(t_(d), 0.1)


def chop(d=1.0):
    """도마 탁탁탁탁: 0.03초부터 0.225초 간격 네 번, 양파가 사각"""
    x = zeros(d)
    for k in range(4):
        at = 0.03 + 0.225 * k
        q = t_(0.06)
        place(x, norm(bp(noise(q), 13, 4)) * np.sin(np.pi * q / q[-1]) ** 2 * 0.2, max(at - 0.03, 0))
        q = t_(0.18)
        put(x, (wood(q, 390 + 14 * (k % 2), 40, 0.9) + thud(q, 170, 90, 34, 50) * 0.5) * (1 if k % 2 == 0 else 0.86), at, 0.001, 0.08)
    return x * tail(t_(d), 0.08)


def pop(d=0.2):
    """뽁: 0.01초"""
    q = t_(d - 0.01)
    f = 480 * 2 ** (1.0 * np.clip(q / 0.04, 0, 1))
    return put(zeros(d), tone(f, q) * np.exp(-q * 30) + 0.2 * tone(2 * f, q) * np.exp(-q * 40), 0.01, 0.0015, 0.1)


# ---------------------------------------------------------------- 분위기

def strings(t, fs, k=20, vib=5.2):
    return sum(a * lp(soft_saw(f * (1 + 0.003 * np.sin(2 * np.pi * vib * t + f)), t, 12), k) for f, a in fs)


def stinger(d=1.2):
    """오싹한 짧은 현: 0.02초, 떨리는 반음 두 줄과 낮은 쿵"""
    x = zeros(d)
    q = t_(d - 0.02)
    trem = 0.6 + 0.4 * np.sin(2 * np.pi * 13 * q)
    s = strings(q, ((440.0, 0.3), (466.16, 0.28), (659.26, 0.12)), 11) * trem * np.exp(-q * 2.4) + boom(q, 62, 8) * 0.55
    put(x, s, 0.02, 0.006, 0.5)
    return cave(x, HALL, 0.2, 12) * tail(t_(d), 0.45)


def low(d=1.0):
    """낮은 울림: 0.02초 두웅"""
    x = zeros(d)
    q = t_(d - 0.02)
    s = boom(q, 58, 4.5, 3.0) * 0.8 + lp(soft_saw(116.5, q, 10), 26) * np.exp(-q * 3.4) * 0.4 + tone(233.08, q) * np.exp(-q * 4) * 0.16
    return put(x, s, 0.02, 0.012, 0.5) * tail(t_(d), 0.4)


def drone(d=4.0):
    """이어지는 낮은 긴장: 어긋난 낮은 음들이 천천히 일렁임"""
    t = t_(d)
    x = hum(t, ((82.4, 0.24), (123.5, 0.2), (164.8, 0.22))) * (0.85 + 0.15 * slow(t, 1))
    x += hum(t, ((246.9, 0.17), (261.6, 0.13), (392.0, 0.13))) * (0.7 + 0.3 * slow(t, 1, 1.4)) + hum(t, ((523.3, 0.08), (698.5, 0.06))) * (0.6 + 0.4 * slow(t, 2, 0.8))
    return (x + wind(t, d, 360, 0.3, 0.35, 1) * 0.13) * swell(t, d)


def rise(d=2.5):
    """차오르는 긴장: 끝(2.35초)으로 갈수록 크고 높아지다 뚝"""
    t = t_(d)
    u = np.clip(t / 2.35, 0, 1)
    trem = 0.7 + 0.3 * np.sin(2 * np.pi * np.cumsum(5 + 9 * u) / SR)
    x = sweep(t, 260 * 2 ** (3.0 * u), 0.55) * u ** 1.8 * 0.55
    x += sum(a * lp(soft_saw(f * 2 ** (1.0 * u ** 1.3), t, 10), 14) for f, a in ((146.83, 0.3), (220.0, 0.22), (311.13, 0.14))) * u ** 1.5 * trem
    return x * np.clip((2.4 - t) / 0.05, 0, 1) ** 1.5


def boom_(d=1.0):
    """쿵: 0.02초, 큰 충격"""
    x = zeros(d)
    q = t_(d - 0.02)
    s = boom(q, 48, 5.5, 3.6) + norm(bp(noise(q), 60, 9)) * np.exp(-q * 14) * 0.8 + wood(q, 340, 16, 0.55)
    put(x, s, 0.02, 0.002, 0.45)
    return cave(x, HALL, 0.22, 16) * tail(t_(d), 0.4)


def truth(d=1.2):
    """깨달음: 0.04초 콩닥 같은 두 번 뒤 0.36초에 맑은 두 음이 열림"""
    t = t_(d)
    x = strings(t, ((293.66, 0.12), (440.0, 0.1)), 26) * bump(t, 0.2, d, 0.9)
    for at in (0.04, 0.19):
        put(x, beat1(0.2, 100, 0.45), at, 0.003)
    for at, f, a in ((0.36, 1174.66, 0.5), (0.52, 1760.0, 0.36)):
        put(x, bell(t_(d - at), f, 4.2, a, SOFT), at, 0.003, 0.4)
    return x * tail(t, 0.45)


def warm(d=1.5):
    """따뜻한 울림: 포근한 화음 위에 0.1·0.38·0.66초 종 세 음"""
    t = t_(d)
    x = sum(a * tone(f * (1 + 0.0015 * np.sin(2 * np.pi * 4.2 * t + f)), t) for f, a in ((146.83, 0.14), (220.0, 0.17), (293.66, 0.17), (369.99, 0.15))) * bump(t, 0, d, 0.9)
    for at, f in ((0.1, 587.33), (0.38, 739.99), (0.66, 880.0)):
        put(x, bell(t_(d - at), f, 3.6, 0.27, SOFT), at, 0.008, 0.5)
    return x * tail(t, 0.6)


def wind_(d=4.0):
    """들판 바람: 넓고 포근한 바람, 풀잎이 스치는 소리"""
    t = t_(d)
    x = wind(t, d, 420, 0.5, 0.8, 1) * 0.6 + wind(t, d, 1700, 0.4, 0.6, 2) * 0.13 + norm(lp(noise(t), 80)) * 0.14
    grains(x, 0.0, d - 0.05, 90, 0.07, 12, 3.4, 0.01, 0.04)
    return x * swell(t, d)


def night(d=4.0):
    """밤 풀벌레: 귀뚜라미 둘이 번갈아 귀뚤, 먼 바람"""
    t = t_(d)
    x = wind(t, d, 320, 0.3, 0.6, 1) * 0.11 + norm(bp(noise(t), 12, 5)) * 0.012
    for f, first, gap, n, a in ((3650, 0.15, 0.875, 3, 0.34), (3120, 0.55, 1.1667, 4, 0.2)):
        at = first
        while at < d - 0.3:
            for k in range(n):
                q = t_(0.042)
                place(x, tone(f * (1 + 0.012 * q / q[-1]), q) * np.sin(np.pi * q / q[-1]) ** 1.5 * a * (0.75 + 0.25 * k / n), at + 0.056 * k)
            at += gap
    return x * swell(t, d)


def birds(d=4.0):
    """새소리: 여린 바람 위에 작은 새 세 마리"""
    t = t_(d)
    x = wind(t, d, 520, 0.3, 0.7, 1) * 0.1
    for at, f, n, up, gap, a in ((0.3, 2700, 4, 0.22, 0.11, 0.6), (1.15, 2150, 2, 0.45, 0.2, 0.75), (1.95, 3200, 6, -0.15, 0.075, 0.4), (2.75, 2450, 3, 0.35, 0.14, 0.7)):
        for k in range(n):
            q = t_(gap * 0.75)
            u = q / q[-1]
            s = tone(f * 2 ** (up * u + 0.05 * np.sin(4 * np.pi * u) - 0.02 * k), q) * np.sin(np.pi * u) ** 1.3 * a
            place(x, s, at + gap * k)
            place(x, lp(s, 9) * 0.2, at + gap * k + 0.14)
    return x * swell(t, d)


def fanfare(d=1.4):
    """짧은 모험 팡파르: 0.02·0.17·0.32초 빠밤빰, 0.5초에 활짝 (직접 지은 네 음)"""
    x = zeros(d)
    for at, L, fs, a in ((0.02, 0.16, (293.66, 440.0), 0.7), (0.17, 0.16, (293.66, 440.0), 0.7), (0.32, 0.2, (329.63, 493.88), 0.8), (0.5, 0.88, (369.99, 440.0, 587.33, 739.99), 1.0)):
        q = t_(L)
        br = 0.55 + 0.45 * np.clip(q / 0.05, 0, 1)
        s = sum(lp(soft_saw(f * (1 + 0.003 * np.sin(2 * np.pi * 5.5 * q) * np.clip(q / 0.3, 0, 1)), q, 12), 9) for f in fs) / len(fs) ** 0.7 * br
        s += thud(q, 110, 60, 14, 30) * 0.3
        put(x, s * np.exp(-q * 1.4) * a, at, 0.012, L * 0.45)
    return cave(x, HALL, 0.18, 12) * tail(t_(d), 0.35)


def whoosh(d=0.6):
    """장면 전환 휙: 0.27초가 가장 큼"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.45, 0, 1) ** 1.8 * np.clip((1 - u) / 0.55, 0, 1) ** 1.5
    return (sweep(t, 420 * 2 ** (2.0 * bump(t, 0, d)), 0.7) + 0.3 * sweep(t, 280 + 240 * u, 0.5)) * env


# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
LOOP = "이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"
ITEMS = (
    ("jj_step", step, 0.52, 0.35, 0.02, "구두 또각(가운데 음)"),
    ("jj_stepl", step_l, 0.55, 0.35, 0.02, "왼발 빨간 구두 또각(낮은 음). 35·37번 불. 안내에 없던 덤"),
    ("jj_stepr", step_r, 0.55, 0.35, 0.02, "오른발 파란 구두 또각(높은 음). 35번 번개. 안내에 없던 덤"),
    ("jj_step2", step2, 0.52, 2.0, 0.05, "다가오는 네 걸음(0.05·0.52·0.99·1.46초, 왼·오른·왼·오른)"),
    ("jj_heart", heart, 0.52, 2.0, 0.03, "심장 콩닥(1초 간격 두 번). 2초마다 놓으면 이어짐"),
    ("jj_stop", stop, 0.52, 0.6, 0.24, "심장이 멈추는 툭. 0.24초에 툭"),
    ("jj_beat", beat, 0.65, 0.9, 0.03, "크게 쿵. 심장이 되살아남"),
    ("jj_bell", bell_, 0.48, 1.6, 0.02, "장례식의 맑은 종"),
    ("jj_hush", hush, 0.4, 4.0, None, "고요한 큰 방의 울림. " + LOOP),
    ("jj_whoosh", whoosh, 0.45, 0.6, 0.27, "장면 전환 휙"),
    ("jj_fire", fire, 0.52, 1.0, 0.12, "불 화르르"),
    ("jj_firewave", firewave, 0.6, 1.2, 0.55, "불 파도. 0.02초에 터지고 0.55초에 지나감"),
    ("jj_bolt", bolt, 0.6, 0.8, 0.02, "번개"),
    ("jj_hit", hit, 0.6, 0.6, 0.02, "맞는 소리 퍽"),
    ("jj_dodge", dodge, 0.45, 0.4, 0.14, "휙 피함"),
    ("jj_steal", steal, 0.52, 1.6, 1.22, "능력이 빠져나감. 1.22초에 쏙"),
    ("jj_orb", orb, 0.45, 0.7, 0.02, "구슬 반짝"),
    ("jj_stars", stars, 0.48, 3.0, 0.05, "능력들이 별이 되어 오름"),
    ("jj_lid", lid, 0.58, 1.6, 1.0, "나무 뚜껑 스르르 쿵. 1.0초(24프레임)에 닫힘"),
    ("jj_flop", flop, 0.58, 0.6, 0.15, "털썩"),
    ("jj_tear", tear, 0.45, 0.7, 0.26, "눈물 톡. 0.26초에 닿음"),
    ("jj_pud", pud, 0.48, 0.4, 0.01, "푸딩 탱글"),
    ("jj_eat", eat, 0.48, 0.4, 0.13, "냠(목소리 아님)"),
    ("jj_comic", comic, 0.45, 0.5, 0.01, "띠용"),
    ("jj_fail", fail, 0.48, 0.8, 0.02, "실망한 두 음(0.02·0.3초)"),
    ("jj_ding", ding, 0.45, 0.5, 0.01, "띵"),
    ("jj_stamp", stamp, 0.52, 0.25, 0.015, "도장 쾅"),
    ("jj_stamps", stamps, 0.52, 1.6, 0.03, "도장 열네 번, 마지막 1.38초가 가장 큼"),
    ("jj_page", page, 0.42, 0.4, 0.15, "종이 사락"),
    ("jj_chop", chop, 0.5, 1.0, 0.03, "도마 네 번(0.225초 간격)"),
    ("jj_stinger", stinger, 0.55, 1.2, 0.02, "오싹한 짧은 현"),
    ("jj_low", low, 0.5, 1.0, 0.02, "낮은 울림"),
    ("jj_drone", drone, 0.42, 4.0, None, "이어지는 낮은 긴장. " + LOOP),
    ("jj_rise", rise, 0.55, 2.5, 2.35, "차오르는 긴장. 2.35초에 가장 크고 뚝"),
    ("jj_boom", boom_, 0.65, 1.0, 0.02, "큰 충격 쿵"),
    ("jj_truth", truth, 0.5, 1.2, 0.36, "깨달음. 콩닥 뒤 0.36초에 맑은 음"),
    ("jj_warm", warm, 0.48, 1.5, 0.1, "따뜻한 울림"),
    ("jj_wind", wind_, 0.42, 4.0, None, "들판 바람. " + LOOP),
    ("jj_night", night, 0.4, 4.0, None, "밤 풀벌레. " + LOOP),
    ("jj_birds", birds, 0.4, 4.0, None, "새소리. " + LOOP),
    ("jj_pop", pop, 0.48, 0.2, 0.01, "뽁"),
    ("jj_fanfare", fanfare, 0.52, 1.4, 0.5, "짧은 모험 팡파르(직접 지음). 0.5초에 활짝"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(3860 + i)
        base.rs.seed(3860 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("jj sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
