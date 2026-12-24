"""24편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

무인도에 라이벌과 단둘이 떨어졌다: mu_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_mu.py <out_root>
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
from make_sfx_cl import bump, drive, drops, noise, sparkle, sweep, tail  # noqa: E402

rs = cl.rs


# ---------------------------------------------------------------- 도구

def zeros(d):
    return np.zeros(int(d * SR))


def swell(t, d, L=0.5):
    """양끝을 L 초씩 겹쳐 이으면 크기가 일정한 페이드 (사인·코사인)"""
    return np.sin(np.pi / 2 * np.clip(t / L, 0, 1)) * np.sin(np.pi / 2 * np.clip((d - t) / L, 0, 1))


def wind(t, d, f0, depth, width, k=1):
    """바람: 중심 음높이가 너울거리는 대역 노이즈. 겹쳐 잇는 주기(d-0.5초)마다 너울이 돌아옴"""
    p = 2 * np.pi * t / (d - 0.5)
    w = 0.6 * np.sin(k * p + 0.4) + 0.4 * np.sin((k + 1) * p + 2.0)
    return sweep(t, f0 * 2 ** (depth * w), width) * (0.75 + 0.25 * w)


def flutter(t, k):
    """0~1 사이로 불규칙하게 일렁이는 크기"""
    return np.clip(0.5 + 0.5 * norm(lp(noise(t), k)), 0, 1)


def grains(x, t0, t1, cnt, amp, klo=8, khi=2.5, dmin=0.006, dmax=0.02):
    """잔모래·나뭇잎 알갱이: 짧고 둥근 노이즈 조각"""
    for _ in range(cnt):
        q = t_(rs.uniform(dmin, dmax))
        g = bp(noise(q), klo, khi) * np.sin(np.pi * q / q[-1]) ** 2
        place(x, norm(g) * amp * rs.uniform(0.25, 1), rs.uniform(t0, t1))
    return x


def wood(q, f, dec=40, a=1.0):
    """나무를 두드리는 소리: 배음이 어긋난 짧은 울림"""
    x = sum(g * np.sin(2 * np.pi * f * r * q) * np.exp(-q * dec * (1 + 0.5 * k)) for k, (r, g) in enumerate(((1, 0.7), (2.57, 0.35), (4.3, 0.16))))
    return (x + bp(noise(q), 14, 4) * np.exp(-q * 160) * 0.3) * att(q, 0.001) * a


def scrape(L, f, amp=1.0, width=0.5):
    """한 번 긁는 소리"""
    q = t_(L)
    u = q / L
    return sweep(q, f * (0.8 + 0.5 * u), width) * np.sin(np.pi * u ** 0.75) ** 1.3 * (0.6 + 0.4 * flutter(q, 160)) * amp


# ---------------------------------------------------------------- 바다와 물

def wave(d=4.0):
    """잔잔한 파도: 한 번 스르르 밀려왔다 빠짐, 바닥 물소리는 끝까지 이어짐"""
    t = t_(d)
    p = np.clip(t / 1.7, 0, 1) ** 1.5 * np.where(t < 1.7, 1, np.exp(-(t - 1.7) * 1.1))
    x = sweep(t, 380 * 2 ** (1.5 * p), 0.9) * (0.2 + 0.8 * p)
    x += norm(lp(noise(t), 60)) * (0.12 + 0.25 * p)
    fizz = norm(hp(noise(t), 5)) * bump(t, 1.4, 3.7, 1.2)
    return (x + fizz * 0.13) * swell(t, d)


def gull(d=1.2):
    """갈매기: 끼룩 끼룩 두 번 (전부 합성)"""
    x = zeros(d)
    for at, L, f0, a in ((0.02, 0.42, 1250, 1.0), (0.5, 0.52, 1180, 0.8)):
        q = t_(L)
        u = q / L
        f = f0 * (0.78 + 0.42 * np.sin(np.pi * np.clip(u * 1.15, 0, 1)) ** 0.8 - 0.18 * u) * (1 + 0.02 * np.sin(2 * np.pi * 27 * q))
        s = soft_saw(f, q, 7)
        s = norm(bp(s, 22, 5)) + 0.35 * tone(f, q)
        place(x, s * np.sin(np.pi * u ** 0.7) ** 1.1 * (0.85 + 0.15 * np.sin(2 * np.pi * 27 * q)) * a, at)
        place(x, lp(s, 9) * np.sin(np.pi * u) ** 1.5 * a * 0.16, at + 0.13)
    return x


def bigwave(d=2.5):
    """큰 파도: 우르르 솟아 0.95초에 덮침"""
    t = t_(d)
    r = np.clip(t / 0.95, 0, 1)
    env = r ** 2.2 * np.where(t < 0.95, 1, np.exp(-(t - 0.95) * 1.9))
    x = sweep(t, 180 * 2 ** (3.0 * r) * np.where(t < 0.95, 1, np.exp(-(t - 0.95) * 0.7)), 1.1) * env
    x += norm(lp(noise(t), 80)) * env * 0.55
    q = t_(d - 0.95)
    place(x, drive(thud(q, 58, 120, 5, 16), 2.4) * att(q, 0.006) * 0.55, 0.95)
    place(x, norm(lp(noise(q), 5)) * att(q, 0.012) * np.exp(-q * 5) * 0.55, 0.95)
    return drops(x, 1.2, 2.2, 22, 600, 1900, 0.09) * tail(t, 0.9)


def plunge(d=1.2):
    """바다에 풍덩: 0.04초에 물을 치고 거품이 보글보글 올라옴"""
    t = t_(d)
    x = zeros(d)
    q = t_(d - 0.04)
    place(x, drive(thud(q, 72, 190, 9, 22), 2.6) * att(q, 0.003) * 0.6, 0.04)
    place(x, sweep(q, 2400 * np.exp(-q * 4) + 260, 0.9) * att(q, 0.006) * np.exp(-q * 6.5) * 0.8, 0.04)
    x += norm(lp(noise(t), 45)) * bump(t, 0.12, d, 1.2) * 0.22
    drops(x, 0.25, 0.95, 24, 260, 760, 0.42, 0.05, 0.13, 0.9, 20)
    return x * tail(t, 0.35)


def splash(d=0.7):
    """첨벙: 발목 물을 튀김"""
    t = t_(d)
    x = sweep(t, 2600 * np.exp(-t * 5) + 700, 0.9) * att(t, 0.006) * np.exp(-t * 9) * 0.8
    x += thud(t, 150, 160, 20, 30) * att(t, 0.003) * 0.5
    q = t_(d - 0.09)
    place(x, sweep(q, 3200 - 1800 * q, 0.8) * att(q, 0.03) * np.exp(-q * 9) * 0.35, 0.09)
    return drops(x, 0.1, 0.5, 16, 700, 2300, 0.26) * tail(t, 0.25)


def fall(d=4.0):
    """폭포: 두껍고 고르게 쏟아지는 물"""
    t = t_(d)
    x = norm(lp(noise(t), 9)) * 0.55 + norm(bp(noise(t), 60, 14)) * 0.5 + norm(bp(noise(t), 7, 2.6)) * 0.22
    x *= 0.86 + 0.14 * flutter(t, 3000)
    return drops(x, 0.3, 3.6, 40, 350, 1100, 0.1) * swell(t, d)


def rain(d=4.0):
    """폭우: 쏴아 + 잎과 땅을 때리는 굵은 방울"""
    t = t_(d)
    x = norm(bp(noise(t), 24, 3)) * 0.42 + norm(lp(noise(t), 28)) * 0.16
    x *= 0.88 + 0.12 * flutter(t, 2500)
    grains(x, 0.0, d - 0.05, 420, 0.3, 14, 3.5, 0.004, 0.012)
    drops(x, 0.0, d - 0.15, 70, 500, 1500, 0.14, 0.03, 0.07, 0.4, 45)
    return x * swell(t, d)


def drip(d=3.0):
    """동굴 물방울: 똑… 똑, 메아리가 멀어짐"""
    x = zeros(d)
    for at, f, a in ((0.05, 1150, 1.0), (1.02, 880, 0.75), (1.72, 1320, 0.85)):
        q = t_(0.16)
        s = (tone(f * (1 + 0.55 * np.clip(q / 0.05, 0, 1)), q) + 0.2 * tone(f * 2.4, q)) * np.exp(-q * 34) * att(q, 0.0025) * fade_out(q, 0.06)
        for k in range(6):
            if at + 0.17 * k < d - 0.17:
                place(x, (s if k == 0 else lp(s, 7 + 4 * k)) * a * 0.46 ** k, at + 0.17 * k + 0.013 * k * k)
    t = t_(d)
    return (x + norm(lp(noise(t), 110)) * 0.02 * bump(t, 0, d, 0.6)) * tail(t, 0.5)


# ---------------------------------------------------------------- 발과 모래, 풀

def step_sand(d=2.0):
    """모래 발소리: 사박사박 4걸음 (0.48초 간격)"""
    x = zeros(d)
    for k in range(4):
        at = 0.03 + 0.48 * k
        q = t_(0.3)
        g = sweep(q, 1500 - 1900 * q + 120 * (k % 2), 0.8) * att(q, 0.02) * np.exp(-q * 14) * 0.6
        g += thud(q, 105, 60, 26, 30) * att(q, 0.004) * 0.45
        place(x, g * fade_out(q, 0.12) * (1 if k % 2 == 0 else 0.85), at)
        grains(x, at + 0.02, at + 0.2, 26, 0.2)
    return x * tail(t_(d), 0.1)


def run_leaf(d=2.0):
    """정글 뛰기: 땅 딛는 퉁퉁 + 잎이 스치는 촥촥 (0.2초 간격 9걸음)"""
    x = zeros(d)
    for k in range(9):
        at = 0.02 + 0.2 * k + rs.uniform(0, 0.008)
        q = t_(0.17)
        place(x, thud(q, 118 if k % 2 else 138, 95, 28, 40) * att(q, 0.002) * fade_out(q, 0.07) * 0.75, at)
        place(x, scrape(0.17, 2600 + 500 * (k % 3), 0.42, 0.7), at + 0.03)
        grains(x, at, at + 0.15, 9, 0.24, 7, 2.2)
    return x * tail(t_(d), 0.12)


def drawline(d=1.2):
    """모래에 선 긋기: 쓰으윽"""
    t = t_(d)
    env = att(t, 0.09) * np.clip((d - 0.06 - t) / 0.22, 0, 1)
    x = sweep(t, 950 + 900 * t / d, 0.75) * env * (0.65 + 0.35 * flutter(t, 260)) * 0.8
    x += norm(lp(noise(t), 50)) * env * 0.16
    return grains(x, 0.06, 1.0, 110, 0.17)


def leaf(d=1.0):
    """풀 헤치기: 바스락 두 번"""
    x = zeros(d)
    place(x, scrape(0.42, 2300, 0.6, 0.85), 0.02)
    place(x, scrape(0.48, 1800, 0.5, 0.85), 0.42)
    grains(x, 0.04, 0.42, 45, 0.42, 7, 2)
    grains(x, 0.44, 0.88, 40, 0.36, 7, 2)
    return x * tail(t_(d), 0.12)


# ---------------------------------------------------------------- 불과 나무

def rub(d=2.0):
    """나무 비비기: 슥삭슥삭, 점점 빨라짐"""
    x = zeros(d)
    at, k = 0.02, 0
    while at < d - 0.16:
        L = 0.2 - 0.07 * at / d
        place(x, scrape(L, 980 if k % 2 else 1350, 0.55 + 0.3 * at / d, 0.45), at)
        q = t_(L)
        place(x, bp(soft_saw(150 + 40 * (k % 2) + 60 * q, q, 12), 45, 10) * np.sin(np.pi * q / L) ** 2 * 0.1, at)
        at += L * 0.93
        k += 1
    return x * tail(t_(d), 0.1)


def ignite(d=0.9):
    """불이 확 붙음: 0.12초에 화르륵"""
    t = t_(d)
    env = np.clip(t / 0.12, 0, 1) ** 1.6 * np.where(t < 0.12, 1, np.exp(-(t - 0.12) * 4.2))
    x = sweep(t, 260 * 2 ** (2.3 * bump(t, 0, 0.5)), 1.0) * env * (0.75 + 0.25 * flutter(t, 700))
    x += norm(lp(noise(t), 55)) * env * 0.5
    x += drive(thud(t, 75, 80, 9, 14), 1.8) * att(t, 0.05) * 0.3
    grains(x, 0.14, 0.75, 16, 0.3, 10, 3, 0.003, 0.009)
    return x * tail(t, 0.35)


def fire(d=4.0):
    """모닥불: 낮은 불길 + 타닥타닥"""
    t = t_(d)
    x = norm(lp(noise(t), 48)) * (0.16 + 0.12 * flutter(t, 2200)) + norm(bp(noise(t), 30, 8)) * 0.07 * flutter(t, 1500)
    for _ in range(26):
        at = rs.uniform(0.1, d - 0.25)
        for j in range(rs.randint(1, 4)):
            q = t_(0.035)
            f = rs.uniform(900, 2600)
            s = (np.sin(2 * np.pi * f * q) * 0.5 + norm(bp(noise(q), 11, 3)) * 0.6) * np.exp(-q * rs.uniform(130, 260)) * att(q, 0.0009) * fade_out(q, 0.012)
            place(x, s * rs.uniform(0.15, 0.7), min(at + 0.045 * j * rs.uniform(0.6, 1.5), d - 0.1))
    for at in (0.7, 2.15, 3.2):
        q = t_(0.1)
        place(x, wood(q, rs.uniform(420, 620), 55, 0.6) * fade_out(q, 0.04), at)
    return x * swell(t, d)


def log(d=0.4):
    """통나무 툭"""
    x = zeros(d)
    q = t_(d - 0.01)
    place(x, (drive(thud(q, 98, 90, 17, 40), 1.8) * 0.38 * att(q, 0.0015) + wood(q, 345, 24, 0.95)), 0.01)
    q = t_(0.2)
    place(x, wood(q, 415, 38, 0.24) * fade_out(q, 0.08), 0.15)
    return x * tail(t_(d), 0.15)


def tie(d=0.7):
    """밧줄 조이기: 끼이익 당겨 0.45초에 꽉"""
    x = zeros(d)
    q = t_(0.46)
    u = q / q[-1]
    pulse = 0.35 + 0.65 * np.clip(np.sin(2 * np.pi * np.cumsum(26 + 40 * u) / SR), 0, 1)
    place(x, sweep(q, 700 + 1100 * u, 0.5) * lp(pulse, 60) * np.sin(np.pi * u ** 1.3) * 0.7, 0.0)
    place(x, norm(bp(soft_saw(180 + 150 * u, q, 14), 36, 8)) * lp(pulse, 60) * np.sin(np.pi * u ** 1.3) * 0.22, 0.0)
    q = t_(0.24)
    place(x, (thud(q, 150, 110, 28, 40) * 0.8 + norm(bp(noise(q), 16, 4)) * np.exp(-q * 50) * 0.35) * att(q, 0.002) * fade_out(q, 0.1), 0.45)
    return x


CARVE = (0.03, 0.36, 0.68, 1.02)


def carve(d=1.5):
    """나무 새기기: 사각, 사각 네 번 (칼끝이 닿는 톡 + 깎이는 결)"""
    x = zeros(d)
    for k, at in enumerate(CARVE):
        q = t_(0.1)
        place(x, wood(q, 520 + 40 * (k % 2), 60, 0.4) * fade_out(q, 0.04), at)
        L = 0.24 + 0.04 * (k % 2)
        q = t_(L)
        rough = 0.45 + 0.55 * np.clip(np.sin(2 * np.pi * 62 * q + 2 * norm(lp(noise(q), 900))), 0, 1)
        place(x, scrape(L, 1900 + 150 * k, 0.75, 0.55) * lp(rough, 30), at + 0.02)
    return x * tail(t_(d), 0.15)


# ---------------------------------------------------------------- 동물과 벌레

def boar(d=0.7):
    """멧돼지 꿀꿀: 콧소리 두 번, 장난감처럼 코믹 (전부 합성)"""
    x = zeros(d)
    for at, L, f0, a in ((0.01, 0.26, 128, 0.85), (0.32, 0.34, 150, 1.0)):
        q = t_(L)
        u = q / L
        f = f0 * (1 + 0.35 * np.sin(np.pi * u) - 0.15 * u)
        s = soft_saw(f, q, 26)
        s = norm(bp(s, 60, 22)) * 0.7 + norm(bp(s, 26, 13)) * 0.6 + norm(bp(noise(q), 40, 14)) * 0.25
        place(x, s * (0.55 + 0.45 * np.sin(2 * np.pi * 31 * q)) * np.sin(np.pi * u ** 0.6) ** 0.9 * a, at)
    return x


def boar_run(d=1.6):
    """멧돼지 두두두: 짧은 발굽이 빠르게, 점점 다가옴"""
    x = zeros(d)
    for k in range(17):
        q = t_(0.13)
        g = (drive(thud(q, 88 if k % 2 else 108, 110, 30, 42), 2.0) * 0.5 + wood(q, 470 if k % 2 else 560, 48, 0.55) + norm(bp(noise(q), 26, 6)) * np.exp(-q * 60) * 0.3)
        place(x, g * att(q, 0.002) * fade_out(q, 0.05) * (0.45 + 0.55 * k / 16) * (1 if k % 4 < 2 else 0.8), 0.02 + 0.086 * k + (0.012 if k % 2 else 0))
    return x * tail(t_(d), 0.1)


def cricket(d=4.0):
    """밤 벌레: 찌르르 두 마리가 번갈아 + 아주 옅은 밤공기"""
    t = t_(d)
    x = norm(lp(noise(t), 40)) * 0.035
    for f, per, off, a in ((4150, 0.7, 0.1, 0.5), (3550, 0.875, 0.42, 0.3)):  # 겹쳐 잇는 3.5초 = 5번, 4번
        k = 0
        while off + per * k < d - 0.36:
            q = t_(0.34)
            tr = np.clip(np.sin(2 * np.pi * 26.5 * q), 0, 1) ** 1.3
            place(x, tone(f * (1 + 0.004 * tr), q) * tr * np.sin(np.pi * q / q[-1]) ** 0.7 * a, off + per * k)
            k += 1
    return x * swell(t, d)


# ---------------------------------------------------------------- 하늘과 배

def gale(d=4.0):
    """강한 바람: 웅웅 몰아치고 틈새로 휘파람"""
    t = t_(d)
    x = wind(t, d, 380, 1.0, 0.9, 1) + 0.4 * wind(t, d, 1150, 0.7, 0.3, 2)
    return (x + norm(lp(noise(t), 70)) * 0.45) * swell(t, d)


def thunder(d=2.5):
    """천둥: 0.05초에 쩍, 우르르 굴러감"""
    t = t_(d)
    x = zeros(d)
    q = t_(d - 0.05)
    place(x, norm(lp(noise(q), 4)) * att(q, 0.002) * (np.exp(-q * 22) + 0.35 * np.exp(-np.abs(q - 0.11) * 40)) * 0.8, 0.05)
    roll = 0.35 + 0.65 * flutter(q, 2600)
    place(x, drive(lp(noise(q), 90), 2.6) * roll * att(q, 0.02) * np.exp(-q * 1.5) * 0.85, 0.05)
    place(x, norm(bp(noise(q), 90, 28)) * roll * att(q, 0.03) * np.exp(-q * 2.2) * 0.4, 0.05)
    return x * tail(t, 1.0)


def horn(d=2.5):
    """뱃고동: 부우우웅"""
    t = t_(d)
    env = np.clip(t / 0.18, 0, 1) ** 1.3 * np.clip((2.05 - t) / 0.35, 0, 1) ** 1.2
    x = zeros(d)
    for f, a in ((146.8, 0.6), (220.0, 0.4), (147.5, 0.35)):
        g = f * (0.985 + 0.015 * np.clip(t / 0.2, 0, 1))
        x += lp(soft_saw(g, t, 16), 17) * a
    x = drive(x, 1.5) * env + norm(bp(noise(t), 50, 14)) * env * 0.04
    y = x.copy()
    for k, dl in enumerate((0.19, 0.37, 0.52)):  # 바다 위로 퍼지는 메아리
        place(y, lp(x, 24 + 12 * k) * 0.22 * 0.6 ** k, dl)
    return y * tail(t, 0.4)


# ---------------------------------------------------------------- 학교와 놀이

def locker(d=0.6):
    """사물함: 0.02초 걸쇠 찰칵, 0.14초 얇은 철문 텅"""
    x = zeros(d)
    for at, f, dec, a in ((0.02, 1350, 60, 0.35), (0.14, 236, 11, 0.8)):
        q = t_(d - at)
        s = sum(g * np.sin(2 * np.pi * f * r * q) * np.exp(-q * dec * (1 + 0.4 * k))
                for k, (r, g) in enumerate(((1, 0.6), (1.71, 0.45), (2.63, 0.35), (3.9, 0.25), (5.7, 0.12))))
        place(x, (s + bp(noise(q), 14, 3) * np.exp(-q * 90) * 0.3) * att(q, 0.001) * a, at)
    q = t_(d - 0.14)
    place(x, thud(q, 110, 90, 22, 35) * att(q, 0.002) * 0.4, 0.14)
    return x * tail(t_(d), 0.25)


def chalk(d=0.8):
    """분필: 톡 찍고 쓱 긋기"""
    x = zeros(d)
    q = t_(0.07)
    place(x, wood(q, 1250, 85, 0.7) * fade_out(q, 0.03), 0.02)
    q = t_(0.6)
    u = q / q[-1]
    place(x, sweep(q, 2600 + 700 * u, 0.55) * np.sin(np.pi * u ** 0.8) ** 0.8 * (0.55 + 0.45 * flutter(q, 200)) * 0.5, 0.08)
    q = t_(0.06)
    place(x, wood(q, 1100, 90, 0.35) * fade_out(q, 0.03), 0.69)
    return x


RPS = (0.02, 0.37, 0.72)


def rps(d=1.2):
    """가위·바위·보: 둥, 둥, 둥! 짧은 북 세 번 (0.35초 간격, 마지막이 큼)"""
    x = zeros(d)
    for at, f, a in zip(RPS, (128, 128, 158), (0.6, 0.6, 1.0)):
        q = t_(min(0.42, d - at))
        s = drive(thud(q, f, 80, 11, 32), 1.7) * 0.55 + tone(f * 2.6, q) * np.exp(-q * 16) * 0.42 + tone(f * 4.1, q) * np.exp(-q * 26) * 0.16 + norm(bp(noise(q), 16, 5)) * np.exp(-q * 110) * 0.22
        place(x, s * att(q, 0.0015) * fade_out(q, 0.16) * a, at)
    return x


def tie_ding(d=0.4):
    """비김 뿅: 같은 음이 나란히 두 번"""
    x = zeros(d)
    for at in (0.0, 0.12):
        q = t_(min(0.26, d - at))
        s = tone(880 * (1 + 0.35 * np.clip(q / 0.05, 0, 1)), q)
        place(x, (s + bell(q, 2376.0, 9, 0.2, ((1, 1),))) * att(q, 0.004) * np.exp(-q * 13) * fade_out(q, 0.12), at)
    return x


def count(d=1.0):
    """계산기 두두둑: 숫자가 빠르게 올라가다 0.82초에 딱"""
    x = zeros(d)
    for k in range(13):
        q = t_(0.045)
        f = 900 * 2 ** (k / 13)
        place(x, (tone(f, q) * 0.5 + norm(bp(noise(q), 9, 3)) * np.exp(-q * 220) * 0.25) * np.exp(-q * 60) * att(q, 0.0015) * fade_out(q, 0.02) * (0.6 + 0.02 * k), 0.01 + 0.06 * k)
    q = t_(0.18)
    place(x, (bell(q, 1975.5, 14, 0.75, ((1, 1), (2.0, 0.25))) + thud(q, 200, 80, 40, 40) * 0.35) * att(q, 0.0015) * fade_out(q, 0.1), 0.82)
    return x


# ---------------------------------------------------------------- 마음과 전환

def truth(d=1.5):
    """진실: 낮은 데서 열리는 맑은 유리 울림"""
    t = t_(d)
    x = zeros(d)
    for k, f in enumerate((329.63, 493.88, 659.26, 830.61, 1318.5)):
        q = t_(d - 0.06 * k)
        place(x, (bell(q, f, 1.9, 0.32 - 0.03 * k, ((1, 1), (2.0, 0.22), (3.0, 0.07))) + 0.1 * tone(f * 1.003, q) * np.exp(-q * 2)) * att(q, 0.008), 0.06 * k)
    return sparkle(x, 0.35, 0.95, 4, (1975.5, 2637.0, 3322.4), 0.1, 5) * tail(t, 0.8)


def warm(d=1.5):
    """따뜻한 반짝: 포근한 화음 위로 작은 종이 차례로 올라감"""
    t = t_(d)
    x = sum(a * tone(f * (1 + 0.0015 * np.sin(2 * np.pi * 4 * t)), t)
            for f, a in ((293.66, 0.3), (369.99, 0.22), (440.0, 0.22), (587.33, 0.12))) * bump(t, 0, d, 0.9)
    for k, f in enumerate((1174.7, 1480.0, 1760.0, 2349.3)):
        q = t_(d - 0.1 - 0.12 * k)
        place(x, bell(q, f, 4.5, 0.27, ((1, 1), (2.0, 0.15))) * att(q, 0.003), 0.1 + 0.12 * k)
    return x * tail(t, 0.6)


def sting(d=1.8):
    """반전 띵: 한 음 뒤에 반음 어긋난 음이 겹쳐 멈칫"""
    t = t_(d)
    x = bell(t, 880.0, 2.3, 0.5, ((1, 1), (2.0, 0.28), (3.01, 0.1))) * att(t, 0.001)
    q = t_(d - 0.18)
    place(x, bell(q, 1244.5, 2.4, 0.42, ((1, 1), (2.0, 0.2))) * att(q, 0.001), 0.18)
    x += drive(thud(t, 73.4, 60, 2.8, 20), 1.8) * att(t, 0.004) * 0.35
    return x * tail(t, 0.8)


def pop(d=0.3):
    """판 뿅"""
    t = t_(d)
    f = 420 * 2 ** (1.5 * np.clip(t / 0.07, 0, 1) ** 0.7)
    return (tone(f, t) + 0.2 * tone(2 * f, t)) * att(t, 0.004) * np.exp(-np.clip(t - 0.05, 0, 1) * 19) * tail(t, 0.12)


def whoosh(d=0.6):
    """장면 전환 휙"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.48, 0, 1) ** 1.8 * np.clip((1 - u) / 0.52, 0, 1) ** 1.4
    return (sweep(t, 380 * 2 ** (2.8 * bump(t, 0, d)), 0.75) + 0.25 * sweep(t, 230 + 220 * u, 0.5)) * env


# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
ITEMS = (
    ("mu_wave", wave, 0.42, 4.0, 1.7, "잔잔한 파도. 이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"),
    ("mu_gull", gull, 0.42, 1.2, 0.02, "갈매기 느낌 끼룩 두 번(합성음, 둘째 0.5초)"),
    ("mu_bigwave", bigwave, 0.65, 2.5, 0.95, "큰 파도. 0.95초에 덮침"),
    ("mu_plunge", plunge, 0.62, 1.2, 0.04, "바다에 풍덩, 거품"),
    ("mu_splash", splash, 0.5, 0.7, 0.01, "첨벙, 물고기 잡기·얕은 물"),
    ("mu_step_sand", step_sand, 0.42, 2.0, 0.03, "모래 발소리(0.48초 간격 4걸음)"),
    ("mu_run_leaf", run_leaf, 0.48, 2.0, 0.02, "정글 뛰는 소리(0.2초 간격 9걸음)"),
    ("mu_drawline", drawline, 0.45, 1.2, 0.09, "모래에 선 긋기 쓰으윽"),
    ("mu_rub", rub, 0.45, 2.0, 0.02, "나무 비비기 슥삭슥삭(점점 빨라짐)"),
    ("mu_ignite", ignite, 0.6, 0.9, 0.12, "불이 확 붙음"),
    ("mu_fire", fire, 0.45, 4.0, None, "모닥불 타닥. 이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"),
    ("mu_leaf", leaf, 0.45, 1.0, 0.1, "풀 헤치기 바스락(둘째 0.45초)"),
    ("mu_fall", fall, 0.45, 4.0, None, "폭포. 이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"),
    ("mu_boar", boar, 0.5, 0.7, 0.01, "멧돼지 꿀꿀, 코믹(합성음, 둘째 0.32초)"),
    ("mu_boar_run", boar_run, 0.6, 1.6, 0.02, "멧돼지 두두두(점점 커짐)"),
    ("mu_gale", gale, 0.5, 4.0, None, "강한 바람. 이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"),
    ("mu_rain", rain, 0.45, 4.0, None, "폭우. 이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"),
    ("mu_thunder", thunder, 0.65, 2.5, 0.05, "천둥. 0.05초에 쩍 뒤 우르르"),
    ("mu_log", log, 0.55, 0.4, 0.01, "통나무 툭"),
    ("mu_tie", tie, 0.48, 0.7, 0.45, "밧줄 조이기. 0.45초에 꽉"),
    ("mu_rps", rps, 0.6, 1.2, 0.72, "가위바위보 북소리(0.02·0.37·0.72초, 마지막에 손 내밀기)"),
    ("mu_tie_ding", tie_ding, 0.45, 0.4, 0.0, "비김 뿅(같은 음 두 번)"),
    ("mu_cricket", cricket, 0.4, 4.0, None, "밤 벌레. 이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"),
    ("mu_carve", carve, 0.48, 1.5, 0.03, "나무 새기기 사각사각(0.03·0.36·0.68·1.02초)"),
    ("mu_drip", drip, 0.42, 3.0, 0.05, "동굴 물방울(0.05·1.02·1.72초, 메아리)"),
    ("mu_horn", horn, 0.58, 2.5, 0.18, "뱃고동 부우웅"),
    ("mu_locker", locker, 0.52, 0.6, 0.14, "사물함. 0.02초 찰칵, 0.14초 텅"),
    ("mu_chalk", chalk, 0.45, 0.8, 0.02, "분필 톡 쓱"),
    ("mu_truth", truth, 0.5, 1.5, 0.0, "진실 맑은 울림"),
    ("mu_warm", warm, 0.48, 1.5, 0.1, "따뜻한 반짝"),
    ("mu_sting", sting, 0.5, 1.8, 0.0, "반전 띵(0.18초에 둘째 음)"),
    ("mu_pop", pop, 0.45, 0.3, 0.05, "판 뿅"),
    ("mu_whoosh", whoosh, 0.45, 0.6, 0.29, "장면 전환 휙(0.29초 부근이 가장 큼)"),
    ("mu_count", count, 0.45, 1.0, 0.82, "계산기 두두둑. 0.82초에 결과 딱"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(2400 + i)
        base.rs.seed(2400 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("mu sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
