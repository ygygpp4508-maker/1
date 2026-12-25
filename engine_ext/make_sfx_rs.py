"""35편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

인간은 나 하나뿐인 로봇 학교: rs_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_rs.py <out_root>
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
from make_sfx_cl import bump, drive, noise, sweep, tail  # noqa: E402
from make_sfx_mu import flutter, grains, scrape, swell, wind, wood, zeros  # noqa: E402
from make_sfx_pk import groan  # noqa: E402

rs = cl.rs


# ---------------------------------------------------------------- 도우미

def drop(f, L=0.2):
    q = t_(L)
    return (tone(f * (1 + 0.6 * np.clip(q / 0.05, 0, 1)), q) + 0.2 * tone(f * 2.4, q)) * np.exp(-q * 28) * att(q, 0.0025) * fade_out(q, L * 0.4)


def echo(x, s, at, n, dl, g):
    """점점 먹먹해지는 메아리"""
    for k in range(n):
        place(x, (s if k == 0 else lp(s, 7 + 4 * k)) * g ** k, at + dl * k)
    return x


def chord(t, d, notes):
    return sum(a * tone(f * (1 + 0.0015 * np.sin(2 * np.pi * 4 * t + f)), t) for f, a in notes) * bump(t, 0, d, 0.9)


def chimes(x, d, notes, dec, dl=0.006):
    for at, f, a in notes:
        q = t_(d - at)
        place(x, bell(q, f, dec, a, ((1, 1), (2.0, 0.15), (3.0, 0.04))) * att(q, dl) * fade_out(q, 0.15), at)
    return x


def chirp(x, at, notes, a):
    for dt, f0, f1, L in notes:
        q = t_(L)
        u = q / L
        s = tone(f0 * (f1 / f0) ** u * (1 + 0.012 * np.sin(2 * np.pi * 34 * q)), q) * np.sin(np.pi * u ** 0.7) ** 1.4
        place(x, s * a, at + dt)
        place(x, lp(s, 9) * a * 0.25, at + dt + 0.11)


def cyc(f, d):
    """겹쳐 잇는 주기(d-0.5초)에 딱 맞아떨어지는 주파수"""
    return round(f * (d - 0.5)) / (d - 0.5)


def beep(f, L, a=1.0, k=5):
    """둥근 전자음 한 알"""
    q = t_(L)
    x = sum(np.sin(2 * np.pi * f * h * q) / h ** 1.7 for h in range(1, k + 1, 2)) + 0.18 * np.sin(2 * np.pi * f * 2 * q)
    return x * att(q, 0.004) * fade_out(q, min(0.06, L * 0.4)) * a


def synth(f, L, a=1.0, det=0.004):
    """살짝 어긋난 톱니파 두 줄을 부드럽게 거른 신스 음"""
    q = t_(L)
    return (norm(lp(soft_saw(f, q, 14) + soft_saw(f * (1 + det), q, 14), 9)) * 0.6 + tone(f, q) * 0.3) * a


def clank(f, L=0.16, a=1.0, k=26):
    """얇은 철판이 통 울리는 소리(귀여운 로봇 몸)"""
    q = t_(L)
    x = sum(g * np.sin(2 * np.pi * f * r * q) * np.exp(-q * (k + 7 * r)) for r, g in ((1, 0.5), (1.51, 0.3), (2.27, 0.2), (3.4, 0.1)))
    return x * att(q, 0.002) * fade_out(q, L * 0.5) * a


# ---------------------------------------------------------------- 배경 (4초 반복)

def city(d=4.0):
    """먼 미래 도시: 부드러운 전기 웅 + 멀리 떠가는 탈것 바람"""
    t = t_(d)
    p = 2 * np.pi * t / (d - 0.5)
    x = sum(a * np.sin(2 * np.pi * cyc(f, d) * t) for f, a in ((131, 0.18), (196.5, 0.13), (262.4, 0.1), (393, 0.06))) * (0.85 + 0.15 * np.sin(p))
    x += wind(t, d, 540, 0.8, 0.6, 1) * 0.22 + wind(t, d, 1700, 0.5, 0.7, 2) * 0.05
    return x * swell(t, d)


def room(d=4.0):
    """교실 공기: 환기 바람과 아주 옅은 형광등 웅. 사람 소리 없음"""
    t = t_(d)
    p = 2 * np.pi * t / (d - 0.5)
    x = norm(lp(noise(t), 46)) * 0.2 + norm(bp(noise(t), 40, 10)) * 0.09 * (0.85 + 0.15 * np.sin(p))
    x += np.sin(2 * np.pi * cyc(240, d) * t) * 0.05 + np.sin(2 * np.pi * cyc(360, d) * t) * 0.02
    return x * swell(t, d)


def morning(d=4.0):
    """아침: 옅은 바람 + 작은 새들"""
    t = t_(d)
    p = 2 * np.pi * t / (d - 0.5)
    e = (0.5 - 0.5 * np.cos(p - 0.5 * np.sin(p))) ** 1.5
    x = sweep(t, 700 * 2 ** (0.6 * e), 1.1) * (0.06 + 0.05 * e) + norm(lp(noise(t), 70)) * 0.05
    for at, n, a in ((0.45, ((0, 3000, 3700, 0.09), (0.13, 3500, 2900, 0.11)), 0.3), (1.35, tuple((0.09 * k, 4200, 3700, 0.055) for k in range(4)), 0.18), (2.65, ((0, 2800, 3400, 0.1), (0.15, 3400, 3000, 0.09), (0.29, 3000, 3800, 0.12)), 0.27)):
        chirp(x, at, n, a)
    return x * swell(t, d)


# ---------------------------------------------------------------- 로봇인 척

def beep2(d=0.5):
    """삐빅: 장난감 로봇 같은 두 음 (0.02, 0.15초)"""
    x = place(zeros(d), beep(1174.7, 0.1, 0.6), 0.02)
    return place(x, beep(1568.0, 0.22, 0.6) * np.exp(-t_(0.22) * 9), 0.15)


def ok(d=0.7):
    """통과: 딩 동 올라가고 0.2초에 환하게"""
    x = place(zeros(d), beep(783.99, 0.14, 0.45) * np.exp(-t_(0.14) * 6), 0.02)
    return chimes(x, d, ((0.2, 1174.7, 0.44), (0.21, 1568.0, 0.24), (0.3, 2349.3, 0.12)), 6.5, 0.003) * tail(t_(d), 0.3)


def glare(d=0.9):
    """노려봄: 낮은 신스가 스윽 가까이 오고 0.3초에 둥"""
    t = t_(d)
    f = 98 * (1 + 0.06 * np.clip(t / 0.3, 0, 1))
    x = norm(lp(soft_saw(f, t, 16) + soft_saw(f * 1.008, t, 16), 11)) * 0.4 * np.where(t < 0.3, (t / 0.3) ** 1.4, np.exp(-(t - 0.3) * 3.2))
    q = t_(d - 0.3)
    x += norm(lp(soft_saw(f * 4, t, 6), 22)) * 0.2 * np.where(t < 0.3, (t / 0.3) ** 1.4, np.exp(-(t - 0.3) * 3.6))
    return place(x, (drive(thud(q, 104, 60, 9, 24), 2) * 0.34 + clank(370, d - 0.3, 0.4, 5)) * att(q, 0.004) * fade_out(q, 0.25), 0.3) * tail(t, 0.3)


def growl(d=1.2):
    """꼬르륵: 물방울 같은 낮은 음이 빠르게 굴러감 (0.05초부터, 0.7초에 작게 한 번 더)"""
    x = zeros(d)
    at = 0.05
    for k in range(11):
        f = 190 + 95 * np.sin(k * 0.75) + rs.uniform(-15, 15)
        q = t_(0.085)
        e = np.clip(np.sin(np.pi * q / q[-1]), 0, 1) ** 1.1
        place(x, drive(tone(f * (1 + 0.55 * q / q[-1]), q), 1.8) * e * (0.4 + 0.25 * np.sin(np.pi * k / 10)), at)
        at += 0.052 + 0.002 * k
    for k, f in enumerate((260, 310, 380)):
        q = t_(0.09)
        place(x, tone(f * (1 + 0.7 * q / q[-1]), q) * np.clip(np.sin(np.pi * q / q[-1]), 0, 1) * 0.3, 0.8 + 0.08 * k)
    return x * tail(t_(d), 0.1)


def oil(d=0.6):
    """꿀꺽(합성): 병 속 액체가 두 번 넘어감 (0.04, 0.27초)"""
    x = zeros(d)
    for at, f, a in ((0.04, 250, 0.6), (0.27, 215, 0.55)):
        q = t_(0.2)
        g = f * 2 ** (1.1 * np.clip(q / 0.13, 0, 1) ** 2 - 0.3)
        place(x, (drive(tone(g, q), 1.6) * np.clip(np.sin(np.pi * q / q[-1]), 0, 1) ** 0.8 * a + norm(bp(noise(q), 14, 5)) * np.exp(-q * 40) * 0.12) * att(q, 0.004), at)
        place(x, drop(f * 3.4, 0.1) * 0.16, at + 0.14)
    return x * tail(t_(d), 0.1)


def tape(d=0.7):
    """테이프 찍: 0.02~0.42초에 쫙 뜯기고 0.5초에 톡 붙임"""
    x = zeros(d)
    q = t_(0.42)
    u = q / 0.42
    gate = 0.45 + 0.55 * np.abs(np.sin(2 * np.pi * np.cumsum(60 + 70 * u) / SR))
    place(x, sweep(q, 1500 + 1500 * u, 0.8) * gate * np.clip(u / 0.1, 0, 1) * np.clip((1 - u) / 0.08, 0, 1) * 0.6, 0.02)
    q = t_(0.16)
    return place(x, (wood(q, 520, 50, 0.4) + norm(bp(noise(q), 20, 6)) * np.exp(-q * 50) * 0.3) * att(q, 0.002) * fade_out(q, 0.08), 0.5)


def step(d=1.6):
    """로봇 발소리: 쿵 쿵 쿵 쿵 (0.03초부터 0.4초마다), 얇은 철판 울림"""
    x = zeros(d)
    for k in range(4):
        q = t_(0.3)
        place(x, drive(thud(q, 112 if k % 2 else 100, 80, 15, 32), 2) * 0.45 * att(q, 0.003) * fade_out(q, 0.14), 0.03 + 0.4 * k)
        place(x, clank(330 if k % 2 else 294, 0.24, 0.42, 14), 0.035 + 0.4 * k)
        q = t_(0.14)
        place(x, tone(300 + 900 * q, q) * np.clip(np.sin(np.pi * q / q[-1]), 0, 1) * 0.07, 0.22 + 0.4 * k)
    return x * tail(t_(d), 0.03)


def run(d=1.6):
    """뛰는 발: 젖은 바닥에 찰박찰박 여덟 걸음 (0.03초부터 0.19초마다)"""
    x = zeros(d)
    for k in range(8):
        q = t_(0.17)
        s = drive(thud(q, 125 if k % 2 else 110, 80, 28, 38), 1.8) * 0.32 + wood(q, 340 if k % 2 else 300, 50, 0.35) + norm(bp(noise(q), 12, 3.5)) * np.exp(-q * 38) * 0.28
        place(x, s * att(q, 0.002) * fade_out(q, 0.08) * (1 if k % 2 == 0 else 0.85), 0.03 + 0.19 * k)
    return x


def ball(d=1.0):
    """공 통통: 다섯 번, 점점 빨라지고 작아짐 (0.03, 0.33, 0.57, 0.75, 0.88초)"""
    x = zeros(d)
    for at, a in ((0.03, 1), (0.33, 0.75), (0.57, 0.55), (0.75, 0.38), (0.88, 0.25)):
        q = t_(min(0.2, d - at))
        f = 210 * np.exp(-q * 7) + 110
        place(x, (tone(f, q) * np.exp(-q * 22) * 0.55 + tone(f * 2.7, q) * np.exp(-q * 38) * 0.18 + norm(bp(noise(q), 24, 7)) * np.exp(-q * 70) * 0.25) * att(q, 0.002) * fade_out(q, 0.06) * a, at)
    return x


def drip(d=0.5):
    """땀 뚝: 0.05초에 한 방울, 작은 울림"""
    x = place(zeros(d), drop(900, 0.16) * 0.7, 0.05)
    place(x, drop(1250, 0.1) * 0.2, 0.15)
    return x * tail(t_(d), 0.15)


def towel(d=0.5):
    """수건 휙: 0.2초 부근에 지나가고 0.34초에 폭 잡힘"""
    t = t_(d)
    x = sweep(t, 600 + 1300 * bump(t, 0, 0.36, 1.2), 0.8) * bump(t, 0.0, 0.36, 1.5) * 0.7
    x *= 0.8 + 0.2 * np.sin(2 * np.pi * 26 * t)
    q = t_(0.16)
    return place(x, (thud(q, 170, 60, 34, 40) * 0.3 + norm(bp(noise(q), 30, 8)) * np.exp(-q * 42) * 0.35) * att(q, 0.004) * fade_out(q, 0.08), 0.34)


# ---------------------------------------------------------------- 수상해, 검사

def sus(d=1.0):
    """수상한 두 음: 뜯는 듯한 낮은 음 둥 둥? (0.02, 0.34초), 둘째 음이 살짝 올라감"""
    x = zeros(d)
    for at, f, b in ((0.02, 146.83, 0.0), (0.34, 155.56, 0.05)):
        q = t_(d - at)
        g = f * (1 + b * np.clip((q - 0.1) / 0.3, 0, 1))
        place(x, (sum(tone(g * h, q) * np.exp(-q * (4 + 2.4 * h)) / h for h in range(1, 7)) * 0.5 + wood(q, 420, 60, 0.15)) * att(q, 0.003) * fade_out(q, 0.3), at)
    return x * tail(t_(d), 0.2)


def crumb(d=0.6):
    """빵 부스러기 바스락: 0.03~0.45초"""
    x = zeros(d)
    for at in (0.03, 0.17, 0.33):
        place(x, scrape(0.14, 1900, 0.35, 0.8), at)
    grains(x, 0.03, 0.48, 60, 0.4, 8, 2.4, 0.002, 0.007)
    return x * tail(t_(d), 0.1)


def alarm(d=2.0):
    """부드러운 경보: 뿌 우 두 음이 1초마다. 2초마다 놓으면 이어짐"""
    x = zeros(d)
    for k in range(2):
        for off, f, L in ((0.02, 392.0, 0.44), (0.48, 523.25, 0.46)):
            q = t_(L)
            place(x, (synth(f, L, 0.55) + tone(f / 2, q) * 0.25) * att(q, 0.04) * fade_out(q, 0.16), k * 1.0 + off)
    return lp(x, 6)


def mic(d=1.2):
    """방송 딩동: 직접 지은 세 음 (0.02, 0.26, 0.5초)"""
    x = zeros(d)
    for at, f in ((0.02, 880.0), (0.26, 659.26), (0.5, 739.99)):
        q = t_(d - at)
        place(x, bell(q, f, 4.6, 0.42, ((1, 1), (2.0, 0.25), (3.0, 0.08))) * att(q, 0.004) * fade_out(q, 0.35), at)
    return x * tail(t_(d), 0.4)


def scan(d=3.0):
    """검사 기계 웅: 위아래로 훑는 전자음, 0.5초마다 작은 삑"""
    t = t_(d)
    g = 220 * (1 + 0.16 * np.sin(2 * np.pi * t / 1.5 - np.pi / 2))
    x = norm(lp(soft_saw(g, t, 10), 10)) * 0.34 + tone(g * 2.0, t) * 0.12 + norm(bp(noise(t), 24, 9)) * 0.05
    x += np.sin(2 * np.pi * 110 * t) * 0.14
    for k in range(6):
        place(x, beep(1318.5, 0.07, 0.13), 0.12 + 0.5 * k)
    return x * np.clip(t / 0.2, 0, 1) * np.clip((d - t) / 0.3, 0, 1)


def heart(d=2.0):
    """두근두근: 0.03·0.27초, 1.03·1.27초. 2초마다 놓으면 이어짐"""
    x = zeros(d)
    for at, f, a in ((0.03, 84, 1.0), (0.27, 97, 0.7), (1.03, 84, 1.0), (1.27, 97, 0.7)):
        q = t_(0.34)
        s = drive(thud(q, f, 70, 13, 26), 3.0) * 0.45 + tone(f * 4.4 * (1 + 0.4 * np.exp(-q * 40)), q) * np.exp(-q * 20) * 0.42 + norm(bp(noise(q), 50, 18)) * np.exp(-q * 45) * 0.16
        place(x, s * att(q, 0.006) * fade_out(q, 0.15) * a, at)
    return x * tail(t_(d), 0.2)


def heart_fast(d=2.0):
    """빠른 심장: 0.5초마다 두근 (0.03, 0.53, 1.03, 1.53초). 2초마다 놓으면 이어짐"""
    x = zeros(d)
    for k in range(4):
        for off, f, a in ((0.0, 106, 1.0), (0.17, 88, 0.75)):
            q = t_(0.22)
            place(x, (drive(thud(q, f, 62, 21, 30), 2.4) * 0.42 + wood(q, f * 4.2, 30, 0.6) + norm(bp(noise(q), 16, 5)) * np.exp(-q * 40) * 0.26) * a * att(q, 0.005) * fade_out(q, 0.1), 0.03 + 0.5 * k + off)
    return x


def hand(d=0.5):
    """손 잡기: 0.06초에 포근한 톡, 작은 온기"""
    x = zeros(d)
    q = t_(0.2)
    place(x, (thud(q, 190, 70, 26, 34) * 0.4 + norm(bp(noise(q), 34, 9)) * np.exp(-q * 36) * 0.3) * att(q, 0.007) * fade_out(q, 0.1), 0.06)
    return chimes(x, d, ((0.1, 659.26, 0.16), (0.11, 987.77, 0.1)), 8, 0.02) * tail(t_(d), 0.2)


# ---------------------------------------------------------------- 로봇 머리를 벗다

def truth(d=1.5):
    """진실: 신스가 열리고 0.45초에 맑은 한 음"""
    t = t_(d)
    v = 1 + 0.003 * np.sin(2 * np.pi * 5 * t) * np.clip(t / 0.5, 0, 1)
    x = sum(a * lp(soft_saw(f * v, t, 8), 24) for f, a in ((207.65, 0.2), (311.13, 0.15), (415.3 * 1.003, 0.1))) * bump(t, 0, d, 0.9)
    return chimes(x, d, ((0.45, 1244.5, 0.48), (0.72, 1661.2, 0.26)), 3.4, 0.003) * tail(t, 0.6)


def puff(a=1.0, f=400.0):
    """로봇 머리가 폭 빠지는 한 번"""
    q = t_(0.24)
    g = f * 2 ** (0.9 * np.clip(q / 0.06, 0, 1))
    return (tone(g, q) * np.exp(-q * 24) * 0.55 + norm(bp(noise(q), 26, 7)) * np.exp(-q * 30) * 0.4 + clank(f * 1.6, 0.24, 0.2)) * att(q, 0.003) * fade_out(q, 0.12) * a


def off(d=0.6):
    """로봇 머리 벗기: 스윽 돌리고 0.18초에 폭"""
    x = place(zeros(d), scrape(0.18, 900, 0.5, 0.8), 0.0)
    return place(x, puff(1.0, 380), 0.18) * tail(t_(d), 0.12)


def offs(d=2.4):
    """여러 개가 연달아 벗겨짐: 열 번, 점점 잦아짐 (0.05초부터)"""
    x = zeros(d)
    for k, at in enumerate((0.05, 0.45, 0.8, 1.05, 1.24, 1.42, 1.56, 1.7, 1.86, 2.04)):
        place(x, puff(rs.uniform(0.65, 1.0), (380, 450, 330, 510, 410, 560, 350, 480, 620, 430)[k]), at)
    return x * tail(t_(d), 0.12)


def hush(d=1.2):
    """강당이 조용해짐: 웅 하던 공기가 스르르 가라앉고 0.75초에 멀리 톡"""
    t = t_(d)
    e = np.clip(t / 0.06, 0, 1) * np.exp(-t * 3.4)
    x = (norm(lp(noise(t), 50)) * 0.4 + norm(bp(noise(t), 22, 7)) * 0.2 + norm(lp(soft_saw(196 * 2 ** (-0.7 * t), t, 8), 14)) * 0.3) * e
    return place(x, drop(1100, 0.14) * 0.16, 0.75) * tail(t, 0.3)


def sting(d=0.8):
    """놀람 띵: 전자음과 종이 겹쳐 멈칫"""
    t = t_(d)
    x = bell(t, 987.77, 5, 0.45, ((1, 1), (2.0, 0.26), (3.01, 0.1))) * att(t, 0.0015)
    q = t_(d - 0.1)
    place(x, bell(q, 1396.9, 5.5, 0.4, ((1, 1), (2.0, 0.2))) * att(q, 0.0015) * fade_out(q, 0.2), 0.1)
    x += synth(246.94, d, 0.28) * np.exp(-t * 6) * att(t, 0.004)
    return (x + drive(thud(t, 110, 70, 8, 22), 1.9) * att(t, 0.004) * 0.28) * tail(t, 0.4)


def comic(d=0.4):
    """익살 뾰잉: 스프링처럼 튕김"""
    t = t_(d)
    f = 520 * 2 ** (0.5 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 7) + 0.4 * t / d)
    return (tone(f, t) + 0.3 * tone(2 * f, t) + 0.12 * tone(3 * f, t)) * att(t, 0.004) * np.exp(-t * 7) * tail(t, 0.14)


def pop(d=0.4):
    """뿅: 0.04초에 튀어나와 살짝 통통"""
    t = t_(d)
    f = 420 * 2 ** (1.6 * np.clip(t / 0.09, 0, 1) ** 0.7 + 0.1 * np.sin(2 * np.pi * 15 * t) * np.exp(-t * 12))
    x = (tone(f, t) + 0.2 * tone(2 * f, t)) * att(t, 0.004) * np.exp(-np.clip(t - 0.06, 0, 1) * 13)
    return (x + sweep(t, 1700, 0.6) * bump(t, 0, 0.12) * 0.16) * tail(t, 0.15)


def whoosh(d=0.5):
    """장면 전환 휙"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.48, 0, 1) ** 1.8 * np.clip((1 - u) / 0.52, 0, 1) ** 1.4
    return (sweep(t, 520 * 2 ** (2.4 * bump(t, 0, d)), 0.7) + 0.25 * sweep(t, 300 + 230 * u, 0.5)) * env


def ting(d=0.6):
    """반짝: 0.02초에 높고 맑은 두 음"""
    return chimes(zeros(d), d, ((0.02, 2217.5, 0.42), (0.08, 3322.4, 0.26)), 8, 0.002) * tail(t_(d), 0.3)


def warm(d=1.5):
    """따뜻한 울림: 포근한 화음 위로 세 음"""
    t = t_(d)
    x = chord(t, d, ((246.94, 0.26), (311.13, 0.22), (369.99, 0.22), (554.37, 0.12)))
    return chimes(x, d, ((0.08, 987.77, 0.27), (0.32, 1244.5, 0.25), (0.56, 1108.7, 0.25)), 4) * tail(t, 0.6)


def win(d=1.4):
    """짧은 팡파르(직접 지음): 다섯 음, 0.56초에 활짝"""
    x = zeros(d)
    for at, f, L in ((0.02, 523.25, 0.1), (0.14, 587.33, 0.1), (0.26, 698.46, 0.12), (0.42, 587.33, 0.1)):
        place(x, synth(f, L, 0.55) * att(t_(L), 0.005) * fade_out(t_(L), 0.04) + beep(f * 2, L, 0.16), at)
    q = t_(d - 0.56)
    for f, a in ((880.0, 0.48), (698.46, 0.3), (440.0, 0.25), (1396.9, 0.18)):
        place(x, synth(f, d - 0.56, a) * att(q, 0.006) * np.exp(-q * 3.2) * fade_out(q, 0.35), 0.56)
    return chimes(x, d, ((0.62, 2793.8, 0.14), (0.72, 3520.0, 0.1), (0.82, 4186.0, 0.07)), 7, 0.002) * tail(t_(d), 0.35)


# ---------------------------------------------------------------- 학교 생활

def clean(d=3.0):
    """청소 솔: 쓱싹쓱싹 0.5초에 한 번 왕복 + 작은 모터. 2.95초쯤 끝남"""
    t = t_(d)
    x = norm(lp(soft_saw(165, t, 8), 12)) * 0.07 * np.clip(t / 0.1, 0, 1) * np.clip((d - t) / 0.15, 0, 1)
    for k in range(11):
        q = t_(0.25)
        u = q / 0.25
        f = (1100 + 700 * u) if k % 2 == 0 else (1800 - 700 * u)
        place(x, sweep(q, f, 0.8) * np.clip(np.sin(np.pi * u), 0, 1) ** 1.2 * (0.7 + 0.3 * flutter(q, 240)) * (0.6 if k % 2 == 0 else 0.48), 0.05 + 0.26 * k)
    return x


def lunch(d=0.8):
    """밥그릇 달그락: 0.03, 0.16, 0.3, 0.5초"""
    x = zeros(d)
    for at, f, a in ((0.03, 1450, 0.6), (0.16, 1820, 0.4), (0.3, 1560, 0.5), (0.5, 2050, 0.3)):
        q = t_(min(0.28, d - at))
        s = sum(g * np.sin(2 * np.pi * f * r * q) * np.exp(-q * (20 + 9 * r)) for r, g in ((1, 0.5), (1.83, 0.25), (2.71, 0.12)))
        place(x, (s + wood(q, f * 0.4, 60, 0.3)) * att(q, 0.002) * fade_out(q, 0.1) * a, at)
    return x * tail(t_(d), 0.12)


def school(d=1.5):
    """학교 종: 직접 지은 네 음 (0.02, 0.24, 0.46, 0.68초)"""
    x = zeros(d)
    for at, f in ((0.02, 587.33), (0.24, 880.0), (0.46, 783.99), (0.68, 1174.7)):
        q = t_(d - at)
        place(x, bell(q, f, 4.2, 0.36, ((1, 1), (2.0, 0.3), (3.01, 0.12), (4.2, 0.05))) * att(q, 0.003) * fade_out(q, 0.4), at)
    return x * tail(t_(d), 0.45)


def achoo(d=0.7):
    """기계 재채기(합성, 목소리 아님): 삐이 숨 모으고 0.32초에 푸슉, 나사 하나 달랑"""
    x = zeros(d)
    q = t_(0.28)
    u = q / 0.28
    place(x, (tone(500 * 2 ** (0.9 * u ** 1.6), q) * 0.32 + sweep(q, 900 + 1400 * u, 0.7) * 0.12) * np.clip(np.sin(np.pi * u ** 1.3), 0, 1), 0.02)
    q = t_(0.26)
    place(x, (norm(bp(noise(q), 14, 3.5)) * np.exp(-q * 20) * 0.6 + drive(thud(q, 200, 100, 24, 34), 1.8) * 0.3) * att(q, 0.003) * fade_out(q, 0.12), 0.32)
    return place(x, clank(1100, 0.16, 0.3, 20), 0.5) * tail(t_(d), 0.08)


# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
LOOP = "이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"
ITEMS = (
    ("rs_city", city, 0.4, 4.0, None, "먼 도시 웅. " + LOOP),
    ("rs_room", room, 0.4, 4.0, None, "교실의 잔잔한 공기(사람 소리 없음). " + LOOP),
    ("rs_beep", beep2, 0.45, 0.5, 0.02, "삐빅(0.02·0.15초)"),
    ("rs_ok", ok, 0.48, 0.7, 0.2, "통과. 0.2초에 환하게"),
    ("rs_glare", glare, 0.52, 0.9, 0.3, "노려봄. 0.3초에 낮게 둥"),
    ("rs_growl", growl, 0.52, 1.2, 0.05, "꼬르륵(0.05~0.7초, 0.8초에 작게 한 번 더)"),
    ("rs_oil", oil, 0.48, 0.6, 0.04, "꿀꺽꿀꺽(0.04·0.27초)"),
    ("rs_tape", tape, 0.45, 0.7, 0.02, "테이프 찍. 0.5초에 톡 붙임"),
    ("rs_step", step, 0.55, 1.6, 0.03, "로봇 발소리 쿵쿵(0.4초 간격 네 걸음). 1.6초마다 놓으면 이어짐"),
    ("rs_run", run, 0.5, 1.6, 0.03, "뛰는 발(0.19초 간격 여덟 걸음). 1.52초마다 놓으면 이어짐"),
    ("rs_ball", ball, 0.5, 1.0, 0.03, "공 통통(0.03·0.33·0.57·0.75·0.88초)"),
    ("rs_drip", drip, 0.45, 0.5, 0.05, "땀 뚝"),
    ("rs_towel", towel, 0.48, 0.5, 0.2, "수건 휙. 0.34초에 폭 잡힘"),
    ("rs_sus", sus, 0.5, 1.0, 0.02, "수상한 두 음(0.02·0.34초)"),
    ("rs_crumb", crumb, 0.42, 0.6, 0.03, "빵 부스러기 바스락"),
    ("rs_alarm", alarm, 0.42, 2.0, 0.02, "부드러운 경보. 2초마다 놓으면 이어짐"),
    ("rs_mic", mic, 0.48, 1.2, 0.02, "방송 딩동(직접 지은 세 음)"),
    ("rs_scan", scan, 0.42, 3.0, None, "검사 기계 웅. 2.75초마다 놓으면 이어짐"),
    ("rs_heart", heart, 0.55, 2.0, 0.03, "심장 쿵쿵. 2초마다 놓으면 이어짐"),
    ("rs_heart_fast", heart_fast, 0.55, 2.0, 0.03, "빠른 심장(0.5초마다). 2초마다 놓으면 이어짐"),
    ("rs_hand", hand, 0.42, 0.5, 0.06, "손 잡기 부드러운 톡"),
    ("rs_truth", truth, 0.48, 1.5, 0.45, "깨달음. 0.45초에 맑은 음"),
    ("rs_off", off, 0.5, 0.6, 0.18, "로봇 머리 벗기. 0.18초에 폭"),
    ("rs_offs", offs, 0.52, 2.4, 0.05, "여러 개가 연달아 벗겨짐(0.05·0.45·0.8·1.05·1.24·1.42·1.56·1.7·1.86·2.04초)"),
    ("rs_hush", hush, 0.42, 1.2, 0.0, "강당이 조용해짐"),
    ("rs_sting", sting, 0.52, 0.8, 0.0, "놀람 띵(0.1초에 둘째 음)"),
    ("rs_comic", comic, 0.45, 0.4, 0.0, "익살 뾰잉"),
    ("rs_pop", pop, 0.48, 0.4, 0.04, "뿅 나타남"),
    ("rs_whoosh", whoosh, 0.45, 0.5, 0.24, "장면 전환 휙(0.24초 부근이 가장 큼)"),
    ("rs_ting", ting, 0.45, 0.6, 0.02, "반짝"),
    ("rs_warm", warm, 0.48, 1.5, 0.08, "따뜻한 울림"),
    ("rs_win", win, 0.52, 1.4, 0.56, "짧은 팡파르(직접 지음). 0.56초에 활짝"),
    ("rs_clean", clean, 0.42, 3.0, 0.05, "청소 솔 쓱싹(0.26초 간격). 2.86초마다 놓으면 이어짐"),
    ("rs_lunch", lunch, 0.45, 0.8, 0.03, "밥그릇 달그락(0.03·0.16·0.3·0.5초)"),
    ("rs_bell", school, 0.48, 1.5, 0.02, "학교 종(직접 지은 네 음)"),
    ("rs_achoo", achoo, 0.5, 0.7, 0.32, "기계 재채기(합성). 0.32초에 푸슉"),
    ("rs_morning", morning, 0.4, 4.0, None, "아침 새. " + LOOP),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(3550 + i)
        base.rs.seed(3550 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("rs sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
