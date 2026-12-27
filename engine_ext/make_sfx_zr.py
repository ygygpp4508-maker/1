"""37편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

측정기가 고장 난 줄 알았다: zr_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_zr.py <out_root>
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


def flap(f, a=1.0, L=0.12):
    """나무 숫자판이 넘어가는 톡: 통통한 나무 + 작은 놋쇠"""
    q = t_(L)
    return (wood(q, f, 52, 0.6) + thud(q, f * 0.3, 40, 44, 44) * 0.2 + sum(g * np.sin(2 * np.pi * f * r * q) * np.exp(-q * 60) for r, g in ((2.76, 0.12), (4.1, 0.06)))) * att(q, 0.0015) * fade_out(q, L * 0.5) * a


# ---------------------------------------------------------------- 배경 (4초 반복)

def sea(d=4.0):
    """잔잔한 파도: 한 번 밀려왔다 자르르 빠짐"""
    t = t_(d)
    p = 2 * np.pi * t / (d - 0.5)
    e = (0.5 - 0.5 * np.cos(p - 0.6 * np.sin(p))) ** 1.4
    x = sweep(t, 420 * 2 ** (1.6 * e), 1.1) * (0.1 + 0.34 * e) + norm(lp(noise(t), 60)) * 0.06
    e2 = (0.5 - 0.5 * np.cos(p - 1.5)) ** 3
    x += norm(bp(noise(t), 60, 26)) * 0.07 * e2
    return x * swell(t, d)


def night(d=4.0):
    """풀벌레 밤: 옅은 바람 + 귀뚜라미 둘이 번갈아. 3.5초 주기에 맞음"""
    t = t_(d)
    x = wind(t, d, 380, 0.4, 0.6, 1) * 0.12
    for f, r, per, ph, a in ((3300, 22, 0.875, 0.1, 0.11), (2750, 18, 1.75, 0.6, 0.09)):
        for k in range(int(d / per) + 1):
            at = ph + per * k
            L = 0.42 if per < 1 else 0.7
            if at + L > d:
                continue
            q = t_(L)
            place(x, np.sin(2 * np.pi * f * q) * np.clip(np.sin(2 * np.pi * r * q), 0, 1) ** 1.5 * np.clip(np.sin(np.pi * q / L), 0, 1) * a, at)
    return x * swell(t, d)


def birds(d=4.0):
    """맑은 낮 새소리: 산들바람 + 새 세 마리"""
    t = t_(d)
    x = wind(t, d, 900, 0.5, 0.6, 2) * 0.07
    for at, n, a in ((0.6, ((0, 2600, 3300, 0.08), (0.12, 3300, 2700, 0.1), (0.26, 2900, 3600, 0.08)), 0.3), (1.55, tuple((0.075 * k, 4000 + 60 * k, 3500, 0.05) for k in range(5)), 0.2), (2.55, ((0, 3100, 2500, 0.12), (0.18, 3100, 2500, 0.12)), 0.28), (3.05, ((0, 3700, 4300, 0.06), (0.1, 3700, 4300, 0.06)), 0.16)):
        chirp(x, at, n, a)
    return x * swell(t, d)


def pour(d=4.0):
    """반짝이며 흐르는 마력 물결: 찰랑이는 물 + 흘러가는 유리 음. 3.5초 주기"""
    t = t_(d)
    p = 2 * np.pi * t / (d - 0.5)
    x = norm(bp(noise(t), 18, 6)) * 0.08 * (0.8 + 0.2 * np.sin(p * 4)) + norm(bp(noise(t), 44, 16)) * 0.05
    x += sum(a * np.sin(2 * np.pi * cyc(f, d) * t) for f, a in ((293.66, 0.07), (440.0, 0.06), (587.33, 0.04)))
    N = (1174.7, 1480.0, 1760.0, 1975.5, 2349.3, 1760.0, 1480.0)
    for k in range(32):
        at = 0.0625 + 0.125 * k * (3.5 / 3.5)
        if at > d - 0.45:
            break
        q = t_(0.42)
        place(x, bell(q, N[(k * 3) % 7], 11, 0.1 + 0.05 * (k % 4 == 0), ((1, 1), (2.0, 0.2))) * att(q, 0.004) * fade_out(q, 0.2), at)
    return x * swell(t, d)


# ---------------------------------------------------------------- 측정기

def tok(d=0.2):
    """숫자 하나가 칸에 톡 (0.01초)"""
    return place(zeros(d), flap(820, 1.0, 0.17), 0.01)


def ding(d=0.6):
    """측정 끝 딩: 맑은 놋쇠 종 한 번 (0.01초)"""
    q = t_(d - 0.01)
    return place(zeros(d), bell(q, 1568.0, 7.5, 0.5, ((1, 1), (2.0, 0.28), (3.01, 0.12))) * att(q, 0.002) * fade_out(q, 0.3), 0.01)


def roll(d=0.7):
    """숫자판 데구루루: 점점 느려지다 0.6초에 탁"""
    x = zeros(d)
    at, g = 0.02, 0.026
    k = 0
    while at < 0.52:
        place(x, flap(700 + 90 * (k % 3), 0.55, 0.08), at)
        at += g
        g *= 1.13
        k += 1
    return place(x, flap(560, 1.0, 0.1), 0.59)


def spin(d=3.0):
    """빠르게 도는 숫자판: 초당 24칸 타르르르. 2.5초마다 놓으면 이어짐"""
    t = t_(d)
    x = zeros(d)
    for k in range(int(d * 24) - 2):
        place(x, flap(640 + 70 * (k % 4), 0.42 * rs.uniform(0.85, 1.0), 0.07), 0.01 + k / 24)
    x += norm(bp(noise(t), 16, 5)) * 0.05 + np.sin(2 * np.pi * 196 * t) * 0.04 + np.sin(2 * np.pi * 392 * t) * 0.03
    return x * np.clip(t / 0.25, 0, 1) ** 0.6 * np.clip((d - t) / 0.5, 0, 1) ** 0.6


def tokrow(d=2.0):
    """칸이 줄줄이 켜짐: 0.02초부터 점점 빨라지는 톡톡톡, 음이 차츰 올라감"""
    x = zeros(d)
    at, g, k = 0.02, 0.2, 0
    while at < 1.85:
        place(x, flap(560 * 2 ** (min(k, 26) / 20), 0.75, 0.11), at)
        q = t_(0.13)
        place(x, tone(784 * 2 ** (min(k, 26) / 26), q) * np.exp(-q * 34) * 0.1 * att(q, 0.003) * fade_out(q, 0.05), at)
        at += g
        g = max(0.045, g * 0.9)
        k += 1
    return x


def zeros_(d=3.0):
    """통통한 0들이 도르르 굴러감: 고무 같은 통통 + 구르는 웅"""
    t = t_(d)
    x = norm(bp(noise(t), 8, 3)) * 0.05 * (0.7 + 0.3 * np.sin(2 * np.pi * 7 * t))
    at = 0.02
    while at < d - 0.2:
        q = t_(0.15)
        f = rs.uniform(260, 520)
        place(x, (tone(f * (1 + 0.35 * np.exp(-q * 40)), q) * np.exp(-q * 30) * 0.4 + wood(q, f * 1.9, 60, 0.22)) * att(q, 0.003) * fade_out(q, 0.07) * rs.uniform(0.4, 1), at)
        at += rs.uniform(0.03, 0.085)
    return x * np.clip(t / 0.12, 0, 1) * np.clip((d - t) / 0.4, 0, 1)


def crack(d=0.8):
    """쩍: 0.02초에 도자기가 갈라지고 잔금이 번짐"""
    x = zeros(d)
    q = t_(0.3)
    place(x, (norm(bp(noise(q), 26, 6)) * np.exp(-q * 42) * 0.8 + wood(q, 900, 34, 0.55) + thud(q, 180, 100, 16, 36) * 0.45 + wood(q, 520, 18, 0.45)) * att(q, 0.001) * fade_out(q, 0.12), 0.02)
    for at, f, a in ((0.13, 1500, 0.35), (0.22, 1900, 0.28), (0.29, 1250, 0.3), (0.41, 2200, 0.34), (0.5, 1700, 0.26)):
        q = t_(0.1)
        place(x, (wood(q, f, 60, 0.6) + norm(bp(noise(q), 40, 12)) * np.exp(-q * 80) * 0.4) * att(q, 0.001) * fade_out(q, 0.05) * a, at)
    return x * tail(t_(d), 0.15)


def burst(d=1.4):
    """0이 쏟아지는 펑: 0.03초에 펑, 뒤로 통통 와르르 + 반짝"""
    x = zeros(d)
    q = t_(0.5)
    place(x, (drive(thud(q, 150, 140, 11, 26), 2) * 0.5 + norm(bp(noise(q), 22, 5)) * np.exp(-q * 15) * 0.5) * att(q, 0.002) * fade_out(q, 0.25), 0.03)
    for k in range(20):
        q = t_(0.15)
        f = rs.uniform(300, 640)
        place(x, tone(f * (1 + 0.4 * np.exp(-q * 40)), q) * np.exp(-q * 28) * att(q, 0.003) * fade_out(q, 0.07) * 0.34 * (1 - k / 26), 0.12 + 1.05 * (k / 20) ** 0.9)
    return chimes(x, d, ((0.08, 1174.7, 0.18), (0.16, 1480.0, 0.16), (0.24, 1760.0, 0.15), (0.32, 2349.3, 0.13)), 5, 0.003) * tail(t_(d), 0.35)


# ---------------------------------------------------------------- 웃긴 소리

def wow(d=1.0):
    """우와 하는 느낌의 반짝 상승음: 유리 음이 주르륵 올라가 0.45초에 활짝"""
    t = t_(d)
    x = sweep(t, 700 + 3000 * np.clip(t / 0.45, 0, 1), 0.6) * bump(t, 0, 0.7, 1.4) * 0.12
    return chimes(x, d, ((0.02, 880.0, 0.22), (0.1, 1108.7, 0.24), (0.18, 1318.5, 0.26), (0.26, 1661.2, 0.28), (0.34, 1975.5, 0.28), (0.45, 2217.5, 0.4), (0.46, 1318.5, 0.24)), 5.5, 0.003) * tail(t, 0.4)


def fail(d=0.8):
    """실망한 두 음: 뿌 우웅 (0.02, 0.28초), 둘째 음이 처짐"""
    x = zeros(d)
    q = t_(0.22)
    place(x, (synth(311.13, 0.22, 0.6) + tone(311.13, q) * 0.3) * att(q, 0.012) * fade_out(q, 0.08), 0.02)
    q = t_(0.5)
    f = 246.94 * 2 ** (-0.22 * np.clip((q - 0.12) / 0.36, 0, 1)) * (1 + 0.012 * np.sin(2 * np.pi * 7 * q))
    return place(x, (norm(lp(soft_saw(f, q, 12), 9)) * 0.6 + tone(f, q) * 0.35) * att(q, 0.015) * np.clip((0.5 - q) / 0.3, 0, 1), 0.28)


def comic(d=0.5):
    """띠용: 용수철이 튕김"""
    t = t_(d)
    f = 300 * 2 ** (0.9 * np.clip(t / 0.05, 0, 1)) * (1 + 0.16 * np.sin(2 * np.pi * 17 * t) * np.exp(-t * 4))
    return (tone(f, t) + 0.4 * tone(2 * f, t) + 0.2 * tone(3 * f, t)) * att(t, 0.003) * np.exp(-t * 6) * tail(t, 0.16)


def owl(d=0.8):
    """부엉(합성): 둥근 저음 두 번 (0.04, 0.32초)"""
    x = zeros(d)
    for at, L, a in ((0.04, 0.17, 0.75), (0.32, 0.4, 1.0)):
        q = t_(L)
        u = q / L
        f = 360 * (1 + 0.07 * np.sin(np.pi * u)) * (1 + 0.006 * np.sin(2 * np.pi * 11 * q))
        place(x, (tone(f, q) + 0.16 * tone(2 * f, q) + 0.07 * tone(3 * f, q) + norm(bp(noise(q), 9, 4)) * 0.05) * np.clip(np.sin(np.pi * u), 0, 1) ** 0.8 * a * 0.6, at)
    y = x.copy()
    n = int(0.13 * SR)
    y[n:] += lp(x, 7)[:-n] * 0.2
    return y * tail(t_(d), 0.1)


def pup(d=0.5):
    """기분 좋은 뿅뿅: 통통 튀는 두 음 (0.02, 0.2초)"""
    x = zeros(d)
    for at, f in ((0.02, 620), (0.2, 830)):
        q = t_(0.2)
        g = f * 2 ** (0.75 * np.clip(q / 0.07, 0, 1) ** 0.7)
        place(x, (tone(g, q) + 0.22 * tone(2 * g, q)) * att(q, 0.004) * np.exp(-q * 17) * fade_out(q, 0.08) * 0.6, at)
    return x


def burp(d=0.9):
    """괴물 트림(합성): 귀엽고 낮게 부우욱, 끝이 살짝 올라감 (0.03~0.65초)"""
    q = t_(0.66)
    u = q / 0.66
    f = 92 + 26 * np.sin(np.pi * u) + 34 * np.clip((u - 0.8) / 0.2, 0, 1) + 5 * lp(rs.normal(0, 1, len(q)), 1)
    pulse = np.clip(np.sin(2 * np.pi * np.cumsum(f) / SR), 0, 1) ** 2
    x = norm(bp(soft_saw(f, q, 16), 60, 16)) * 0.75 + norm(bp(noise(q), 50, 14)) * 0.2
    s = drive(x * (0.35 + 0.65 * pulse) + tone(f * 1.0, q) * 0.12, 1.6) * np.clip(u / 0.06, 0, 1) * np.clip((1 - u) / 0.18, 0, 1)
    x = place(zeros(d), s, 0.03)
    place(x, drop(700, 0.12) * 0.14, 0.72)
    return x * tail(t_(d), 0.08)


def shrink(d=1.0):
    """뾰로롱 줄어듦: 음이 구불구불 올라가며 작아지고 0.75초에 뽁"""
    x = zeros(d)
    q = t_(0.72)
    u = q / 0.72
    f = 260 * 2 ** (2.3 * u + 0.12 * np.sin(2 * np.pi * 9 * q))
    place(x, (tone(f, q) + 0.25 * tone(2 * f, q)) * att(q, 0.01) * (1 - 0.72 * u) * fade_out(q, 0.05) * 0.5, 0.02)
    q = t_(0.18)
    place(x, tone(1500 * 2 ** (0.7 * np.clip(q / 0.05, 0, 1)), q) * np.exp(-q * 26) * att(q, 0.003) * fade_out(q, 0.08) * 0.42, 0.76)
    return x


def crowd(d=2.0):
    """말소리 없는 웅성임 느낌: 낮고 둥근 나무 음들이 겹쳐 웅얼웅얼. 사람 목소리 아님"""
    t = t_(d)
    x = norm(bp(noise(t), 7, 3)) * 0.09 + norm(lp(noise(t), 30)) * 0.07
    for _ in range(46):
        L = rs.uniform(0.09, 0.2)
        q = t_(L)
        f = rs.uniform(170, 420)
        g = f * (1 + rs.uniform(-0.12, 0.12) * q / L)
        place(x, (tone(g, q) + 0.3 * tone(2 * g, q)) * np.clip(np.sin(np.pi * q / L), 0, 1) ** 1.2 * rs.uniform(0.05, 0.16), rs.uniform(0.0, d - 0.22))
    return x * np.clip(t / 0.25, 0, 1) * np.clip((d - t) / 0.4, 0, 1)


# ---------------------------------------------------------------- 영의 마법

def light(d=0.4):
    """촛불 켜짐: 0.02초에 톡 폭, 작은 반짝"""
    x = zeros(d)
    q = t_(0.26)
    place(x, (norm(bp(noise(q), 18, 5)) * np.clip(q / 0.03, 0, 1) * np.exp(-q * 20) * 0.5 + tone(280 + 260 * np.clip(q / 0.08, 0, 1), q) * np.exp(-q * 24) * 0.2) * fade_out(q, 0.12), 0.02)
    return chimes(x, d, ((0.07, 1975.5, 0.2), (0.12, 2637.0, 0.12)), 13, 0.003) * tail(t_(d), 0.18)


def blaze(d=1.2):
    """화르르: 0.12초에 확 타오르고 타닥임"""
    t = t_(d)
    e = np.where(t < 0.12, (t / 0.12) ** 1.6, np.exp(-(t - 0.12) * 2.6))
    x = (norm(bp(noise(t), 36, 7)) * 0.42 + norm(lp(noise(t), 26)) * 0.3) * e * (0.72 + 0.28 * flutter(t, 900))
    grains(x, 0.12, d - 0.2, 70, 0.17, 12, 3, 0.002, 0.007)
    return x * tail(t, 0.35)


def flash(d=1.6):
    """밤이 낮이 됨: 0.35초까지 차올라 확 열리는 큰 화음 + 반짝"""
    t = t_(d)
    e = np.where(t < 0.35, (t / 0.35) ** 2.2, np.exp(-(t - 0.35) * 2.0))
    x = sweep(t, 500 + 4200 * np.clip(t / 0.35, 0, 1) ** 1.5, 0.8) * e * 0.3
    q = t_(d - 0.33)
    for f, a in ((146.83, 0.26), (293.66, 0.26), (440.0, 0.22), (587.33, 0.18), (739.99, 0.14)):
        place(x, synth(f, d - 0.33, a) * att(q, 0.02) * np.exp(-q * 2.1) * fade_out(q, 0.5), 0.33)
    place(x, drive(thud(t_(0.6), 95, 80, 7, 22), 2) * fade_out(t_(0.6), 0.3) * 0.3, 0.34)
    return chimes(x, d, ((0.35, 1480.0, 0.26), (0.43, 1760.0, 0.2), (0.51, 2349.3, 0.18), (0.6, 2960.0, 0.13)), 3.6, 0.004) * tail(t, 0.5)


def blow(d=0.7):
    """후: 입김 같은 바람 한 줄기 (0.05~0.55초). 목소리 아님"""
    t = t_(d)
    x = sweep(t, 1500 - 700 * np.clip(t / 0.6, 0, 1), 0.7) * bump(t, 0.02, 0.62, 1.0) * 0.5
    return (x + norm(bp(noise(t), 8, 3)) * bump(t, 0.02, 0.6, 1.2) * 0.14) * tail(t, 0.12)


def whoosh(d=1.4):
    """구름이 밀려나는 큰 바람: 0.5초 부근이 가장 크고 멀리 사라짐"""
    t = t_(d)
    e = np.where(t < 0.5, np.clip(t / 0.5, 0, 1) ** 1.8, np.exp(-(t - 0.5) * 3.6))
    k = np.clip(t / 0.5, 0, 1) - 0.8 * np.clip((t - 0.5) / 0.9, 0, 1)
    x = sweep(t, 300 * 2 ** (2.4 * k), 0.9) * e * 0.62 + norm(lp(noise(t), 22)) * e * 0.3
    return x * tail(t, 0.4)


def beam(d=1.2):
    """빛줄기: 0.1초에 쭉 뻗는 맑은 신스, 위에 유리 떨림"""
    t = t_(d)
    v = 1 + 0.004 * np.sin(2 * np.pi * 6 * t)
    e = np.clip(t / 0.1, 0, 1) ** 1.5 * np.exp(-np.clip(t - 0.7, 0, 1) * 6)
    x = sum(a * norm(lp(soft_saw(f * v, t, 10), 20)) for f, a in ((440.0, 0.26), (659.26, 0.2), (880.0 * 1.003, 0.16))) * e
    x += sweep(t, 1200 + 2400 * np.clip(t / 0.2, 0, 1), 0.6) * e * 0.12
    return chimes(x, d, ((0.1, 1760.0, 0.2), (0.16, 2637.0, 0.14)), 3.6, 0.004) * tail(t, 0.35)


def rise(d=3.0):
    """점점 차오름: 화음이 커지고 유리 음이 촘촘해지다 2.8초에 가장 큼"""
    t = t_(d)
    u = np.clip(t / 2.8, 0, 1)
    x = sum(a * norm(lp(soft_saw(f * (1 + b * u ** 2), t, 12), 14)) for f, a, b in ((146.83, 0.2, 0.0), (220.0, 0.18, 0.0), (293.66, 0.16, 0.0), (440.0, 0.12, 0.0)))
    x = (x + sweep(t, 400 * 2 ** (3.2 * u), 0.8) * 0.2) * (0.06 + 0.94 * u ** 1.8)
    at, g, k = 0.4, 0.3, 0
    N = (587.33, 739.99, 880.0, 1108.7, 1174.7, 1480.0, 1760.0, 2217.5)
    while at < 2.75:
        q = t_(0.3)
        place(x, bell(q, N[k % 8] * (1 if k < 12 else 1.5), 10, 0.05 + 0.15 * (at / 2.8) ** 1.5, ((1, 1), (2.0, 0.2))) * att(q, 0.003) * fade_out(q, 0.15), at)
        at += g
        g = max(0.07, g * 0.9)
        k += 1
    return x * np.clip((d - t - 0.02) / 0.17, 0, 1) ** 1.4


# ---------------------------------------------------------------- 허기와 싸움

def cbell(d=1.8):
    """성의 큰 종: 0.01초에 뎅, 길게 울림"""
    q = t_(d - 0.01)
    f = 233.08
    s = sum(g * np.sin(2 * np.pi * f * r * q) * np.exp(-q * k) for r, g, k in ((0.5, 0.22, 1.2), (1, 0.42, 1.7), (1.19, 0.28, 2.1), (1.5, 0.2, 2.6), (2.0, 0.34, 2.4), (2.52, 0.16, 3.6), (3.01, 0.12, 4.5), (4.1, 0.07, 7)))
    s += norm(bp(noise(q), 20, 6)) * np.exp(-q * 60) * 0.25 + wood(q, 620, 40, 0.2)
    return place(zeros(d), s * att(q, 0.002) * fade_out(q, 0.7), 0.01)


def step(d=0.9):
    """괴물 쿵: 0.03초에 묵직하게, 돌가루가 잘게 떨림"""
    x = zeros(d)
    q = t_(0.6)
    place(x, (drive(thud(q, 84, 76, 9, 22), 2.4) * 0.4 + wood(q, 380, 15, 0.55) + norm(bp(noise(q), 44, 11)) * np.exp(-q * 13) * 0.5) * att(q, 0.003) * fade_out(q, 0.3), 0.03)
    grains(x, 0.1, 0.55, 34, 0.18, 9, 3, 0.002, 0.008)
    return x * tail(t_(d), 0.25)


def growl(d=1.4):
    """큰 배에서 나는 꼬르륵: 굵은 물방울이 우르르 구르고 0.95초에 한 번 더"""
    x = zeros(d)
    at = 0.04
    for k in range(13):
        f = 120 + 60 * np.sin(k * 0.62) + rs.uniform(-10, 10)
        q = t_(0.11)
        s = drive(tone(f * (1 + 0.6 * q / q[-1]), q) + 0.7 * tone(2.0 * f * (1 + 0.6 * q / q[-1]), q) + 0.45 * tone(4.0 * f * (1 + 0.6 * q / q[-1]), q), 1.7)
        place(x, s * np.clip(np.sin(np.pi * q / q[-1]), 0, 1) * (0.4 + 0.25 * np.sin(np.pi * k / 12)), at)
        at += 0.058 + 0.001 * k
    for k, f in enumerate((170, 205, 250, 300)):
        q = t_(0.11)
        place(x, drive(tone(f * (1 + 0.6 * q / q[-1]), q), 1.8) * np.clip(np.sin(np.pi * q / q[-1]), 0, 1) * 0.34, 0.98 + 0.075 * k)
    return x * tail(t_(d), 0.08)


def fire(d=0.6):
    """불 쏘기: 0.03초에 푸확 나가 날아감"""
    t = t_(d)
    e = np.clip(t / 0.03, 0, 1) * np.exp(-t * 6)
    x = sweep(t, 1500 * np.exp(-t * 3) + 350, 0.9) * e * 0.55 + norm(bp(noise(t), 8, 2.5)) * e * 0.28
    return (x + drive(thud(t, 170, 130, 14, 30), 1.8) * att(t, 0.004) * 0.3) * tail(t, 0.22)


def bolt(d=0.7):
    """번개: 0.02초에 파직, 지지직 떨리며 사라짐. 귀 아픈 높은 음은 뺌"""
    t = t_(d)
    x = zeros(d)
    q = t_(d - 0.02)
    gate = (np.sin(2 * np.pi * (46 + 24 * np.sin(2 * np.pi * 5 * q)) * q) > -0.1).astype(float)
    s = norm(lp(bp(noise(q), 20, 4), 4)) * lp(gate, 50) * np.exp(-q * 7) * 0.6 + norm(bp(soft_saw(130 + 60 * np.exp(-q * 20), q, 18), 18, 4)) * np.exp(-q * 9) * 0.3
    s += drive(thud(q, 130, 160, 13, 40), 2) * 0.32
    return place(x, s * att(q, 0.001), 0.02) * tail(t, 0.25)


def gulp(d=0.5):
    """꿀꺽(합성): 큰 한입이 넘어감 (0.04초), 0.3초에 뽁"""
    x = zeros(d)
    q = t_(0.26)
    f = 150 * 2 ** (1.5 * np.clip(q / 0.2, 0, 1) ** 2)
    place(x, (drive(tone(f, q) + 0.3 * tone(2 * f, q), 1.8) * np.clip(np.sin(np.pi * q / q[-1]), 0, 1) ** 0.7 * 0.6 + norm(bp(noise(q), 12, 4)) * np.exp(-q * 30) * 0.15) * att(q, 0.005), 0.04)
    return place(x, drop(620, 0.14) * 0.35, 0.3) * tail(t_(d), 0.1)


def run(d=1.4):
    """헐렁한 장화로 뛰는 발: 일곱 걸음 (0.03초부터 0.19초마다)"""
    x = zeros(d)
    for k in range(7):
        q = t_(0.17)
        s = drive(thud(q, 128 if k % 2 else 114, 80, 26, 36), 1.8) * 0.34 + wood(q, 410 if k % 2 else 360, 46, 0.36) + norm(bp(noise(q), 24, 7)) * np.exp(-q * 44) * 0.2
        place(x, s * att(q, 0.002) * fade_out(q, 0.08) * (1 if k % 2 == 0 else 0.85), 0.03 + 0.19 * k)
    return x


def boom(d=1.2):
    """시원한 저음: 0.02초에 두웅, 길게 가라앉음. 휴대폰에서도 들리게 배음을 얹음"""
    q = t_(d - 0.02)
    f = 62 + 70 * np.exp(-q * 9)
    s = drive(tone(f, q) + 0.4 * tone(2 * f, q) + 0.4 * tone(3 * f, q) + 0.3 * tone(5 * f, q), 2.2) * np.exp(-q * 3.4) * 0.5
    s += norm(bp(noise(q), 50, 12)) * np.exp(-q * 6) * 0.42 + wood(q, 330, 9, 0.4)
    return place(zeros(d), s * att(q, 0.004) * fade_out(q, 0.5), 0.02)


# ---------------------------------------------------------------- 마음

def tear(d=0.6):
    """눈물방울 똑: 0.05초에 맑게 떨어져 번짐"""
    q = t_(0.36)
    s = drop(1040, 0.36) + bell(q, 2080.0, 12, 0.14, ((1, 1),)) * att(q, 0.004) * fade_out(q, 0.15)
    return echo(zeros(d), s, 0.05, 4, 0.1, 0.42) * tail(t_(d), 0.2)


def realize(d=1.2):
    """깨달음: 0.02초 물음 같은 두 음, 0.4초에 띵 하고 열림"""
    t = t_(d)
    x = chord(t, d, ((220.0, 0.16), (329.63, 0.13), (440.0, 0.09)))
    return chimes(x, d, ((0.02, 880.0, 0.2), (0.18, 1108.7, 0.24), (0.4, 1661.2, 0.46), (0.41, 1108.7, 0.24)), 4.2, 0.003) * tail(t, 0.5)


def warm(d=1.5):
    """따뜻한 울림: 포근한 화음 위로 세 음"""
    t = t_(d)
    x = chord(t, d, ((246.94, 0.26), (311.13, 0.22), (369.99, 0.22), (554.37, 0.12)))
    return chimes(x, d, ((0.08, 987.77, 0.27), (0.32, 1244.5, 0.25), (0.56, 1108.7, 0.25)), 4) * tail(t, 0.6)


def fanfare(d=1.4):
    """짧은 팡파르(직접 지음): 빰 빠밤 빰 빠암, 0.6초에 활짝"""
    x = zeros(d)
    for at, f, L in ((0.02, 587.33, 0.15), (0.2, 587.33, 0.07), (0.29, 739.99, 0.1), (0.43, 659.26, 0.12)):
        q = t_(L)
        place(x, (synth(f, L, 0.55) + synth(f * 0.75, L, 0.25)) * att(q, 0.006) * fade_out(q, 0.04), at)
    L = d - 0.6
    q = t_(L)
    for f, a in ((880.0, 0.46), (587.33, 0.32), (739.99, 0.28), (293.66, 0.22)):
        place(x, synth(f, L, a) * att(q, 0.008) * np.exp(-q * 2.8) * fade_out(q, 0.35), 0.6)
    return chimes(x, d, ((0.62, 1760.0, 0.14), (0.7, 2349.3, 0.12), (0.78, 2960.0, 0.09)), 6, 0.002) * tail(t_(d), 0.35)


# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
LOOP = "이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"
ITEMS = (
    ("zr_tok", tok, 0.48, 0.2, 0.01, "숫자 하나가 칸에 톡"),
    ("zr_ding", ding, 0.48, 0.6, 0.01, "측정 끝 딩"),
    ("zr_roll", roll, 0.48, 0.7, 0.59, "숫자판 데구루루. 0.02초에 시작해 0.59초에 탁 멈춤"),
    ("zr_spin", spin, 0.45, 3.0, None, "빠르게 도는 숫자판. 2.5초마다 놓으면 이어짐"),
    ("zr_wow", wow, 0.48, 1.0, 0.45, "감탄 같은 반짝 상승음. 0.45초에 활짝"),
    ("zr_fail", fail, 0.5, 0.8, 0.02, "실망한 두 음(0.02·0.28초)"),
    ("zr_light", light, 0.42, 0.4, 0.02, "촛불 켜짐"),
    ("zr_blaze", blaze, 0.5, 1.2, 0.12, "화르르. 0.12초에 확 타오름"),
    ("zr_flash", flash, 0.55, 1.6, 0.35, "밤이 낮이 됨. 0.35초에 확 열림"),
    ("zr_owl", owl, 0.48, 0.8, 0.04, "부엉(0.04·0.32초)"),
    ("zr_blow", blow, 0.45, 0.7, 0.3, "후 바람. 0.3초 부근이 가장 큼"),
    ("zr_whoosh", whoosh, 0.52, 1.4, 0.5, "구름이 밀려나는 큰 바람. 0.5초 부근이 가장 큼"),
    ("zr_sea", sea, 0.4, 4.0, None, "잔잔한 파도. " + LOOP),
    ("zr_night", night, 0.4, 4.0, None, "풀벌레 밤. " + LOOP),
    ("zr_bell", cbell, 0.55, 1.8, 0.01, "성의 큰 종. 0.9~1.2초마다 놓으면 연달아 울림"),
    ("zr_step", step, 0.6, 0.9, 0.03, "괴물 쿵"),
    ("zr_growl", growl, 0.55, 1.4, 0.04, "배에서 나는 꼬르륵(0.98초에 한 번 더)"),
    ("zr_fire", fire, 0.5, 0.6, 0.03, "불 쏘기"),
    ("zr_bolt", bolt, 0.5, 0.7, 0.02, "번개"),
    ("zr_beam", beam, 0.48, 1.2, 0.1, "빛줄기. 0.1초에 쭉 뻗음"),
    ("zr_gulp", gulp, 0.52, 0.5, 0.04, "꿀꺽. 0.3초에 뽁"),
    ("zr_run", run, 0.5, 1.4, 0.03, "뛰는 발(0.19초 간격 일곱 걸음). 1.33초마다 놓으면 이어짐"),
    ("zr_tear", tear, 0.42, 0.6, 0.05, "눈물방울 똑"),
    ("zr_pour", pour, 0.42, 4.0, None, "반짝이며 흐르는 마력 물결. " + LOOP),
    ("zr_rise", rise, 0.55, 3.0, 2.8, "점점 차오름. 2.8초에 가장 큼"),
    ("zr_realize", realize, 0.48, 1.2, 0.4, "깨달음. 0.4초에 띵"),
    ("zr_crack", crack, 0.52, 0.8, 0.02, "측정기가 쩍 갈라짐"),
    ("zr_burst", burst, 0.55, 1.4, 0.03, "0이 쏟아지는 펑"),
    ("zr_zeros", zeros_, 0.45, 3.0, None, "통통한 0들이 도르르. 2.6초마다 놓으면 이어짐"),
    ("zr_boom", boom, 0.6, 1.2, 0.02, "시원한 저음"),
    ("zr_burp", burp, 0.55, 0.9, 0.03, "괴물 트림(합성, 목소리 아님)"),
    ("zr_shrink", shrink, 0.48, 1.0, 0.02, "뾰로롱 줄어듦. 0.76초에 뽁"),
    ("zr_pup", pup, 0.48, 0.5, 0.02, "기분 좋은 뿅뿅(0.02·0.2초)"),
    ("zr_warm", warm, 0.48, 1.5, 0.08, "따뜻한 울림"),
    ("zr_fanfare", fanfare, 0.52, 1.4, 0.6, "짧은 팡파르(직접 지음). 0.6초에 활짝"),
    ("zr_tokrow", tokrow, 0.48, 2.0, 0.02, "칸이 줄줄이 켜짐(0.02~1.85초, 점점 빨라짐)"),
    ("zr_comic", comic, 0.48, 0.5, 0.0, "띠용"),
    ("zr_crowd", crowd, 0.42, 2.0, None, "말소리 없는 웅성임 느낌(전자음). 1.6초마다 놓으면 이어짐"),
    ("zr_birds", birds, 0.4, 4.0, None, "맑은 낮 새소리. " + LOOP),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(3700 + i)
        base.rs.seed(3700 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("zr sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
