"""34편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

세상에서 제일 약한 자물쇠: wl_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_wl.py <out_root>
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


def crunch_(L, f, a=1.0):
    """눈이 눌려 뽀드득: 낮아졌다 높아지는 비빔 + 잔알갱이"""
    x = zeros(L)
    q = t_(L)
    u = q / L
    s = soft_saw(f * (1 + 0.5 * u) * (1 + 0.05 * norm(lp(noise(q), 500))), q, 14)
    x += norm(bp(s, 22, 6)) * flutter(q, 260) * np.sin(np.pi * u ** 0.7) * 0.3
    x += sweep(q, 1300 + 1500 * u, 0.8) * (0.35 + 0.65 * flutter(q, 240)) * np.sin(np.pi * u ** 0.6) ** 1.2 * 0.6
    grains(x, 0.0, L * 0.8, int(150 * L), 0.4, 9, 2.6, 0.003, 0.01)
    return x * a * att(q, 0.004) * fade_out(q, L * 0.3)


def chirp(x, at, notes, a):
    for dt, f0, f1, L in notes:
        q = t_(L)
        u = q / L
        s = tone(f0 * (f1 / f0) ** u * (1 + 0.012 * np.sin(2 * np.pi * 34 * q)), q) * np.sin(np.pi * u ** 0.7) ** 1.4
        place(x, s * a, at + dt)
        place(x, lp(s, 9) * a * 0.25, at + dt + 0.11)


def pluck(f, L=0.35, a=1.0):
    """줄을 손끝으로 톡 뜯는 소리: 배음마다 다르게 잦아듦"""
    q = t_(L)
    x = sum(g * np.sin(2 * np.pi * f * k * (1 + 0.0004 * k * k) * q) * np.exp(-q * (9 + 5 * k)) for k, g in ((1, 0.7), (2, 0.42), (3, 0.24), (4, 0.13), (5, 0.07)))
    return (x + wood(q, f * 1.9, 90, 0.16)) * att(q, 0.002) * fade_out(q, L * 0.4) * a


def clang(L, f, dec, a=1.0, r=((1, 0.5), (1.52, 0.34), (2.31, 0.24), (3.17, 0.14), (4.6, 0.07))):
    """쇠나 구리가 울리는 소리: 어긋난 배음"""
    q = t_(L)
    x = sum(g * np.sin(2 * np.pi * f * k * q) * np.exp(-q * dec * (0.7 + 0.35 * k)) for k, g in r)
    return (x + norm(bp(noise(q), 10, 3)) * np.exp(-q * 190) * 0.2) * att(q, 0.0012) * fade_out(q, L * 0.4) * a


# ---------------------------------------------------------------- 배경 (4초 반복)

def night(d=4.0):
    """밤 풀벌레: 두 마리가 번갈아 + 잔잔한 밤바람"""
    t = t_(d)
    x = wind(t, d, 380, 0.4, 0.6, 1) * 0.13
    for f, per, off, a, tr in ((4150, 0.7, 0.1, 0.3, 26), (3400, 1.1667, 0.42, 0.22, 19)):  # 3.5초 = 5번, 3번
        k = 0
        while off + per * k < d - 0.4:
            q = t_(0.36)
            g = np.clip(np.sin(2 * np.pi * tr * q), 0, 1) ** 1.4
            place(x, tone(f * (1 + 0.004 * g), q) * g * np.clip(np.sin(np.pi * q / 0.36), 0, 1) ** 0.8 * a, off + per * k)
            k += 1
    return x * swell(t, d)


def village(d=4.0):
    """낮 마을: 새 두 마리, 산들바람, 멀리서 종 한 번"""
    t = t_(d)
    x = wind(t, d, 700, 0.5, 0.7, 1) * 0.12 + wind(t, d, 2300, 0.4, 0.6, 2) * 0.03
    for at, n, a in ((0.6, ((0, 3100, 2600, 0.08), (0.12, 2700, 3400, 0.11)), 0.3), (1.5, tuple((0.09 * k, 3900, 3500, 0.06) for k in range(4)), 0.2), (2.75, ((0, 2900, 3500, 0.1), (0.16, 3300, 2700, 0.13)), 0.25)):
        chirp(x, at, n, a)
    q = t_(1.7)
    b = bell(q, 523.25, 2.2, 0.2, ((1, 1), (2.0, 0.5), (2.4, 0.3), (3.0, 0.2))) * att(q, 0.012) * fade_out(q, 0.7)
    place(x, lp(b, 12), 1.95)
    return x * swell(t, d)


def hearth(d=4.0):
    """난로: 낮게 일렁이는 불 + 장작 타닥"""
    t = t_(d)
    p = 2 * np.pi * t / (d - 0.5)
    x = norm(lp(noise(t), 45)) * 0.18 + norm(bp(noise(t), 40, 12)) * 0.13 * (0.75 + 0.25 * np.sin(2 * p + 1))
    grains(x, 0.05, d - 0.1, 46, 0.2, 10, 3, 0.003, 0.009)
    for at, f, a in ((0.42, 1500, 0.5), (0.95, 1100, 0.34), (1.4, 1750, 0.42), (2.05, 1250, 0.55), (2.18, 1600, 0.3), (2.85, 1400, 0.45), (3.3, 1150, 0.36)):
        q = t_(0.06)
        place(x, (norm(bp(noise(q), 9, 2.5)) * np.exp(-q * 130) * 0.7 + wood(q, f, 90, 0.4)) * att(q, 0.0012) * fade_out(q, 0.03) * a, at)
    return x * swell(t, d)


def snow(d=4.0):
    """눈 오는 밤: 소리를 삼킨 고요한 공기 + 먼 굴뚝 바람"""
    t = t_(d)
    x = wind(t, d, 460, 0.35, 0.55, 1) * 0.3 + wind(t, d, 1700, 0.3, 0.6, 2) * 0.05
    x += tone(np.full(len(t), round(196 * 3.5) / 3.5), t) * 0.03 * (1 + np.sin(2 * np.pi * t / 3.5))
    for at, f, a in ((0.7, 1318.5, 0.08), (1.7, 1760.0, 0.06), (2.6, 1480.0, 0.07)):
        q = t_(0.9)
        place(x, bell(q, f, 4.5, a, ((1, 1), (2.0, 0.1))) * att(q, 0.03) * fade_out(q, 0.4), at)
    grains(x, 0.1, d - 0.2, 60, 0.045, 7, 2.4, 0.004, 0.012)
    return x * swell(t, d)


# ---------------------------------------------------------------- 제비와 마을 사람들

def sneak(d=1.2):
    """살금살금: 직접 지은 피치카토 네 음 (0.02, 0.27, 0.52, 0.77초)"""
    x = zeros(d)
    for at, f, a in ((0.02, 196.0, 0.95), (0.27, 293.66, 0.75), (0.52, 233.08, 0.9), (0.77, 277.18, 0.85)):
        place(x, pluck(f, 0.4, a) + pluck(f * 2, 0.4, a * 0.25), at)
    return x * tail(t_(d), 0.15)


def cape(d=0.5):
    """망토 휙: 0.16초에 크게 펄럭, 0.32초에 천이 툭"""
    t = t_(d)
    x = sweep(t, 420 * 2 ** (1.9 * bump(t, 0, 0.34)), 0.8) * bump(t, 0, 0.34, 1.4) * 0.8
    q = t_(0.17)
    return place(x, (norm(bp(noise(q), 24, 7)) * np.exp(-q * 45) * 0.45 + thud(q, 140, 60, 35, 40) * 0.25) * att(q, 0.003) * fade_out(q, 0.08), 0.3) * tail(t, 0.1)


def shine(d=0.8):
    """허세 반짝: 차르릉 올라가 0.2초에 번쩍"""
    x = zeros(d)
    for k, f in enumerate((1318.5, 1661.2, 1975.5)):
        q = t_(0.25)
        place(x, bell(q, f, 16, 0.25, ((1, 1), (2.0, 0.2))) * att(q, 0.002) * fade_out(q, 0.1), 0.02 + 0.055 * k)
    return chimes(x, d, ((0.2, 2637.0, 0.42), (0.21, 3322.4, 0.22), (0.3, 3951.1, 0.12)), 6, 0.002) * tail(t_(d), 0.35)


def sweat(d=0.5):
    """삐질: 땀방울이 주르륵 미끄러져 0.3초에 톡"""
    t = t_(d)
    u = np.clip(t / 0.28, 0, 1)
    f = 1250 * 2 ** (-0.8 * u) * (1 + 0.02 * np.sin(2 * np.pi * 23 * t))
    x = (tone(f, t) + 0.15 * tone(2 * f, t)) * att(t, 0.02) * np.clip((0.29 - t) / 0.06, 0, 1) * 0.5
    return place(x, drop(1150, 0.18) * 0.8, 0.3) * tail(t, 0.06)


def comic(d=0.4):
    """익살 또옹: 줄을 튕긴 듯 출렁"""
    t = t_(d)
    f = 370 * (1 + 0.16 * np.sin(2 * np.pi * 13 * t) * np.exp(-t * 6)) * 2 ** (0.5 * t / d)
    return (tone(f, t) + 0.3 * tone(2 * f, t) + 0.12 * tone(3 * f, t)) * att(t, 0.003) * np.exp(-t * 6.5) * tail(t, 0.14)


def hammer(d=1.2):
    """대장간 망치: 땅(0.03초), 땅(0.58초)"""
    x = zeros(d)
    for at, a in ((0.03, 1.0), (0.58, 0.85)):
        q = t_(0.6)
        place(x, (clang(0.6, 1215 + 25 * a, 7, 0.8) + drive(thud(q, 130, 90, 24, 40), 2) * att(q, 0.0015) * fade_out(q, 0.3) * 0.3) * a, at)
    return x * tail(t_(d), 0.2)


def mouth(d=0.3):
    """입 막는 텁: 0.04초에 폭신한 손바닥"""
    x = zeros(d)
    q = t_(d - 0.04)
    s = thud(q, 190, 120, 26, 50) * 0.5 + norm(bp(noise(q), 34, 9)) * np.exp(-q * 42) * 0.5 + tone(420 * np.exp(-q * 12) + 150, q) * np.exp(-q * 30) * 0.3
    return place(x, s * att(q, 0.003) * fade_out(q, 0.12), 0.04)


def sus(d=1.0):
    """수상해: 낮은 두 음 (0.02초, 0.36초)"""
    x = zeros(d)
    for at, f, L in ((0.02, 155.56, 0.32), (0.36, 146.83, 0.62)):
        q = t_(L)
        s = lp(soft_saw(f * (1 + 0.004 * np.sin(2 * np.pi * 5 * q)), q, 14), 12)
        place(x, (norm(s) * 0.45 + norm(bp(soft_saw(f, q, 14), 46, 14)) * 0.25) * att(q, 0.02) * np.clip((L - q) / (L * 0.6), 0, 1), at)
        place(x, pluck(f * 2, min(L, 0.4), 0.45), at)
    return x * tail(t_(d), 0.2)


def pot(d=0.6):
    """구리 냄비 땡: 0.02초, 찌그러진 울림"""
    x = zeros(d)
    q = t_(0.55)
    s = clang(0.55, 690, 7, 0.9, ((1, 0.5), (1.41, 0.36), (2.13, 0.26), (2.92, 0.16), (4.1, 0.08)))
    return place(x, s * (1 + 0.25 * np.sin(2 * np.pi * 21 * q) * np.exp(-q * 5)) + thud(q, 210, 60, 40, 40) * att(q, 0.002) * fade_out(q, 0.2) * 0.25, 0.02) * tail(t_(d), 0.2)


# ---------------------------------------------------------------- 상상 속 함정

def arrows(d=1.4):
    """화살: 휙(0.02초) 탁(0.24초), 휙 탁(0.6초), 휙휙 탁탁(0.96, 1.12초)"""
    x = zeros(d)
    for at, f in ((0.24, 520), (0.6, 460), (0.96, 560), (1.12, 490)):
        q = t_(0.22)
        place(x, sweep(q, 1500 + 3600 * (q / 0.22) ** 2, 0.5) * np.sin(np.pi * (q / 0.22) ** 1.8) ** 1.2 * 0.45, at - 0.215)
        q = t_(0.22)
        bz = tone(118 * (1 + 0.02 * np.sin(2 * np.pi * 27 * q)), q) * np.exp(-q * 16) * 0.2 + tone(590.0, q) * np.sin(2 * np.pi * 27 * q) * np.exp(-q * 18) * 0.14
        place(x, (wood(q, f, 42, 0.75) + thud(q, 170, 80, 36, 42) * 0.3 + bz) * att(q, 0.0012) * fade_out(q, 0.1), at)
    return x * tail(t_(d), 0.12)


def fire(d=1.2):
    """불길 화륵: 0.12초에 확 치솟았다 잦아듦"""
    t = t_(d)
    env = np.clip(t / 0.12, 0, 1) ** 1.3 * np.exp(-np.clip(t - 0.16, 0, 2) * 3.4)
    x = sweep(t, 320 * 2 ** (2.1 * bump(t, 0, 0.6)), 1.0) * env * (0.7 + 0.3 * flutter(t, 650)) * 0.75 + norm(lp(noise(t), 45)) * env * 0.35
    grains(x, 0.15, 0.95, 26, 0.24, 10, 3, 0.003, 0.009)
    return x * tail(t, 0.35)


def nothing(d=1.5):
    """휑: 빈 골목에 바람 한 줄기, 0.85초에 마른 잎이 데구루루"""
    t = t_(d)
    x = sweep(t, 520 * 2 ** (0.6 * np.sin(np.pi * t / d) + 0.12 * np.sin(2 * np.pi * 3 * t)), 0.28) * bump(t, 0, d, 1.2) * 0.6
    for k in range(5):
        q = t_(0.05)
        place(x, norm(bp(noise(q), 11, 3)) * np.exp(-q * 90) * att(q, 0.002) * fade_out(q, 0.02) * 0.2 * (1 - 0.13 * k), 0.85 + 0.075 * k)
    return x * tail(t, 0.4)


def yawn(d=1.0):
    """고양이 하품(합성): 작게 올라갔다 길게 내려오는 콧소리 + 숨"""
    t = t_(d)
    u = np.clip(t / 0.9, 0, 1)
    f = 560 * 2 ** (0.75 * np.sin(np.pi * u ** 0.6) - 0.35 * u) * (1 + 0.012 * np.sin(2 * np.pi * 7 * t))
    env = np.sin(np.pi * u ** 0.75) ** 1.2
    s = soft_saw(f, t, 10)
    x = (tone(f, t) * 0.45 + norm(bp(s, 16, 5)) * 0.25 * (0.4 + 0.6 * np.sin(np.pi * u))) * env
    return (x + sweep(t, 1500 - 600 * u, 0.7) * env * 0.12) * tail(t, 0.12)


def heart(d=2.0):
    """두근두근: 0.03·0.27초, 1.03·1.27초. 2초마다 놓으면 이어짐"""
    x = zeros(d)
    for at, f, a in ((0.03, 84, 1.0), (0.27, 97, 0.7), (1.03, 84, 1.0), (1.27, 97, 0.7)):
        q = t_(0.34)
        s = drive(thud(q, f, 70, 13, 26), 3.0) * 0.45 + tone(f * 4.4 * (1 + 0.4 * np.exp(-q * 40)), q) * np.exp(-q * 20) * 0.42 + norm(bp(noise(q), 50, 18)) * np.exp(-q * 45) * 0.16
        place(x, s * att(q, 0.006) * fade_out(q, 0.15) * a, at)
    return x * tail(t_(d), 0.2)


def sneeze(d=0.5):
    """재채기 바람: 0.06초에 픗 터져 나가는 공기 (목소리 아님)"""
    x = zeros(d)
    q = t_(d - 0.06)
    s = sweep(q, 3400 * np.exp(-q * 9) + 700, 1.0) * np.exp(-q * 11) * 0.85 + thud(q, 230, 160, 28, 40) * 0.3
    place(x, s * att(q, 0.003), 0.06)
    grains(x, 0.08, 0.3, 24, 0.2, 8, 2.4, 0.003, 0.008)
    return x * tail(t_(d), 0.2)


# ---------------------------------------------------------------- 자물쇠와 문

def click(d=0.5):
    """자물쇠 툭: 0.03초에 짤깍, 0.13초에 고리가 툭 떨어져 달랑"""
    x = zeros(d)
    q = t_(0.1)
    place(x, (wood(q, 1250, 70, 0.5) + clang(0.1, 2300, 40, 0.35)) * fade_out(q, 0.05), 0.03)
    q = t_(0.34)
    return place(x, (clang(0.34, 930, 15, 0.6) + wood(q, 340, 34, 0.5) + thud(q, 160, 80, 32, 40) * 0.3) * att(q, 0.0015) * fade_out(q, 0.16), 0.13)


def creak(d=1.4):
    """참나무 문 삐걱: 느리게 끼이익 두 번 꺾여 열림 (0.04초~1.2초)"""
    x = zeros(d)
    place(x, groan(0.62, 95, 175, 0.7, 1.2), 0.04)
    place(x, groan(0.6, 150, 230, 0.55, 1.1), 0.6)
    q = t_(0.2)
    return place(x, (wood(q, 190, 26, 0.35) + thud(q, 100, 60, 24, 34) * 0.2) * att(q, 0.003) * fade_out(q, 0.1), 1.17) * tail(t_(d), 0.1)


def hum(d=1.5):
    """신비: 낮은 울림 위로 0.3초부터 두 음이 천천히 번짐"""
    t = t_(d)
    x = chord(t, d, ((220.0, 0.24), (330.0, 0.18), (466.16, 0.12), (660.0, 0.08)))
    return chimes(x, d, ((0.3, 1244.5, 0.24), (0.66, 1864.7, 0.18)), 3.2, 0.02) * tail(t, 0.6)


def wipe(d=0.5):
    """손으로 쓱: 0.02~0.4초"""
    x = zeros(d)
    q = t_(0.4)
    u = q / 0.4
    s = sweep(q, 900 + 1500 * u, 0.7) * np.sin(np.pi * u ** 0.7) ** 1.2 * (0.7 + 0.3 * flutter(q, 300)) * 0.7
    s += norm(bp(soft_saw(480 + 260 * u, q, 6), 26, 9)) * np.sin(np.pi * u) ** 2 * flutter(q, 200) * 0.12
    return place(x, s, 0.02)


def glint(d=0.7):
    """놋쇠 반짝: 0.03초에 동그랗고 노란 빛 같은 울림"""
    return chimes(zeros(d), d, ((0.03, 1568.0, 0.4), (0.05, 2349.3, 0.28), (0.13, 3136.0, 0.16)), 6.5, 0.003) * tail(t_(d), 0.35)


def tinker(d=1.6):
    """자물쇠 고치기: 톡톡(0.03, 0.2초), 톡톡톡(0.6, 0.77, 0.94초), 1.25초에 짤깍"""
    x = zeros(d)
    for at, f, a in ((0.03, 1900, 0.8), (0.2, 2050, 0.65), (0.6, 1900, 0.75), (0.77, 2120, 0.65), (0.94, 1980, 0.85)):
        q = t_(0.2)
        place(x, (clang(0.2, f, 24, 0.55) + wood(q, 620, 60, 0.4)) * fade_out(q, 0.1) * a, at)
    q = t_(0.12)
    place(x, wood(q, 1100, 60, 0.6) * fade_out(q, 0.06), 1.25)
    return place(x, clang(0.26, 1400, 18, 0.5), 1.32) * tail(t_(d), 0.1)


# ---------------------------------------------------------------- 문 안의 밤

def growl(d=0.9):
    """배 꼬르륵: 물방울이 구르듯 두 번 출렁"""
    t = t_(d)
    f = 150 * 2 ** (0.9 * np.sin(np.pi * np.clip(t / 0.42, 0, 1)) + 0.7 * np.sin(np.pi * np.clip((t - 0.4) / 0.45, 0, 1)) - 0.3 * t)
    am = 0.35 + 0.65 * np.clip(np.sin(2 * np.pi * np.cumsum(15 + 9 * np.sin(2 * np.pi * 1.6 * t)) / SR), 0, 1)
    s = soft_saw(f, t, 14)
    x = (tone(f * 2, t) * 0.35 + norm(bp(s, 44, 13)) * 0.5) * am * att(t, 0.04) * np.clip((d - 0.04 - t) / 0.2, 0, 1)
    for at, g in ((0.18, 520), (0.35, 640), (0.55, 480), (0.7, 420)):
        place(x, drop(g, 0.12) * 0.25, at)
    return x * tail(t, 0.08)


def bite(d=0.5):
    """빵 바삭: 0.02초에 껍질이 바삭, 속은 폭신"""
    x = zeros(d)
    q = t_(0.2)
    place(x, (norm(bp(noise(q), 13, 3)) * np.exp(-q * 32) * 0.4 + sweep(q, 900, 0.7) * np.exp(-q * 24) * 0.25 + wood(q, 430, 50, 0.25)) * att(q, 0.0015) * fade_out(q, 0.08), 0.02)
    grains(x, 0.02, 0.2, 34, 0.62, 9, 2.5, 0.002, 0.007)
    grains(x, 0.2, 0.4, 14, 0.25, 9, 2.5, 0.002, 0.007)
    return x * tail(t_(d), 0.12)


def steps(d=2.4):
    """문밖 돌길 발소리: 여섯 걸음 (0.05초부터 0.38초마다), 벽 너머라 둥글게"""
    x = zeros(d)
    for k in range(6):
        q = t_(0.26)
        s = wood(q, 300 if k % 2 else 255, 38, 0.6) + drive(thud(q, 120, 70, 26, 38), 1.8) * 0.3 + norm(bp(noise(q), 22, 7)) * np.exp(-q * 50) * 0.3
        s = lp(s, 5) * att(q, 0.002) * fade_out(q, 0.12) * (0.8 + 0.2 * np.sin(np.pi * k / 5))
        place(x, s, 0.05 + 0.38 * k)
        place(x, lp(s, 14) * 0.25, 0.14 + 0.38 * k)
    return x * tail(t_(d), 0.1)


def put(d=0.5):
    """바구니 살짝: 0.04초에 폭, 버들이 바스락"""
    x = zeros(d)
    q = t_(0.3)
    place(x, (thud(q, 135, 60, 26, 36) * 0.4 + wood(q, 390, 44, 0.35) + norm(bp(noise(q), 26, 7)) * np.exp(-q * 40) * 0.25) * att(q, 0.004) * fade_out(q, 0.14), 0.04)
    grains(x, 0.03, 0.34, 26, 0.24, 9, 2.6, 0.003, 0.01)
    return x * tail(t_(d), 0.14)


def logs(d=0.7):
    """장작 놓기: 툭(0.03초), 데구르(0.17초), 톡(0.32초)"""
    x = zeros(d)
    for at, f, a in ((0.03, 230, 1.0), (0.17, 300, 0.6), (0.25, 270, 0.35), (0.32, 340, 0.5)):
        q = t_(0.28)
        place(x, (wood(q, f, 28, 0.75) + drive(thud(q, 115, 70, 26, 36), 1.8) * 0.25) * att(q, 0.0015) * fade_out(q, 0.14) * a, at)
    return x * tail(t_(d), 0.12)


def tear(d=0.6):
    """눈물방울 똑: 0.05초에 맑게 떨어져 번짐"""
    q = t_(0.36)
    s = drop(1040, 0.36) + bell(q, 2080.0, 12, 0.14, ((1, 1),)) * att(q, 0.004) * fade_out(q, 0.15)
    return echo(zeros(d), s, 0.05, 4, 0.1, 0.42) * tail(t_(d), 0.2)


def flash(d=1.0):
    """회상: 거꾸로 감기듯 빨려 들었다가 0.45초에 부드럽게 번짐"""
    t = t_(d)
    x = sweep(t, 600 + 4200 * np.clip(t / 0.45, 0, 1) ** 2, 0.7) * np.where(t < 0.45, (t / 0.45) ** 2.5, np.exp(-(t - 0.45) * 8)) * 0.45
    return chimes(x, d, ((0.43, 1174.7, 0.34), (0.45, 1480.0, 0.26), (0.47, 1975.5, 0.2)), 5, 0.01) * tail(t, 0.35)


def warm(d=1.5):
    """따뜻한 울림: 포근한 화음 위로 세 음"""
    t = t_(d)
    x = chord(t, d, ((293.66, 0.26), (369.99, 0.22), (440.0, 0.22), (554.37, 0.12)))
    return chimes(x, d, ((0.08, 1174.7, 0.27), (0.3, 1108.7, 0.24), (0.52, 1480.0, 0.27)), 4) * tail(t, 0.6)


def truth(d=1.5):
    """진실: 부드러운 현이 열리고 0.45초에 놋쇠처럼 둥근 한 음"""
    t = t_(d)
    v = 1 + 0.003 * np.sin(2 * np.pi * 5 * t) * np.clip(t / 0.5, 0, 1)
    x = sum(a * lp(soft_saw(f * v, t, 8), 26) for f, a in ((246.94, 0.2), (369.99, 0.15), (493.88 * 1.002, 0.1))) * bump(t, 0, d, 0.9)
    return chimes(x, d, ((0.45, 1244.5, 0.48), (0.7, 1480.0, 0.26)), 3.4, 0.003) * tail(t, 0.6)


def snowstep(d=2.0):
    """눈 밟기: 0.02초부터 0.5초마다 뽀드득 네 걸음"""
    x = zeros(d)
    for k in range(4):
        q = t_(0.3)
        s = crunch_(0.3, 250 if k % 2 == 0 else 290, 1.0) + thud(q, 105, 50, 20, 30) * att(q, 0.006) * fade_out(q, 0.12) * 0.25
        place(x, s * (1.0 if k % 2 == 0 else 0.86), 0.02 + 0.5 * k)
    return x


def bell_(d=0.8):
    """가게 문 종: 딸랑(0.02초) 딸랑(0.17초)"""
    x = zeros(d)
    for at, f, a in ((0.02, 2093.0, 0.8), (0.09, 2217.5, 0.4), (0.17, 2093.0, 0.65), (0.25, 2217.5, 0.3)):
        q = t_(min(0.55, d - at))
        place(x, bell(q, f, 8, a * 0.5, ((1, 1), (1.5, 0.3), (2.6, 0.25), (4.1, 0.1))) * att(q, 0.0015) * fade_out(q, 0.25), at)
    return x * tail(t_(d), 0.3)


def page(d=1.6):
    """십 년이 흐름: 책장이 점점 빠르게 넘어가다 1.15초에 맑은 한 음"""
    x = zeros(d)
    at, gap = 0.02, 0.2
    while at < 1.02:
        place(x, scrape(0.13, 1900 + 700 * at, 0.4 + 0.2 * at, 0.8), at)
        q = t_(0.04)
        place(x, norm(bp(noise(q), 11, 3)) * np.exp(-q * 120) * att(q, 0.001) * fade_out(q, 0.02) * 0.35, at + 0.07)
        at += gap
        gap = max(0.06, gap * 0.8)
    return chimes(x, d, ((1.15, 1318.5, 0.5), (1.18, 1975.5, 0.28)), 6, 0.003) * tail(t_(d), 0.3)


def whoosh(d=0.5):
    """장면 전환 휙"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.48, 0, 1) ** 1.8 * np.clip((1 - u) / 0.52, 0, 1) ** 1.4
    return (sweep(t, 520 * 2 ** (2.4 * bump(t, 0, d)), 0.7) + 0.25 * sweep(t, 300 + 230 * u, 0.5)) * env


def pop(d=0.4):
    """뿅: 0.04초에 튀어나와 살짝 통통"""
    t = t_(d)
    f = 420 * 2 ** (1.6 * np.clip(t / 0.09, 0, 1) ** 0.7 + 0.1 * np.sin(2 * np.pi * 15 * t) * np.exp(-t * 12))
    x = (tone(f, t) + 0.2 * tone(2 * f, t)) * att(t, 0.004) * np.exp(-np.clip(t - 0.06, 0, 1) * 13)
    return (x + sweep(t, 1700, 0.6) * bump(t, 0, 0.12) * 0.16) * tail(t, 0.15)


def sting(d=0.8):
    """놀람 띵: 두 음이 바로 겹쳐 멈칫"""
    t = t_(d)
    x = bell(t, 932.33, 5, 0.5, ((1, 1), (2.0, 0.26), (3.01, 0.1))) * att(t, 0.0015)
    q = t_(d - 0.1)
    place(x, bell(q, 1318.5, 5.5, 0.42, ((1, 1), (2.0, 0.2))) * att(q, 0.0015) * fade_out(q, 0.2), 0.1)
    return (x + drive(thud(t, 110, 70, 8, 22), 1.9) * att(t, 0.004) * 0.3) * tail(t, 0.4)


# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
LOOP = "이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"
ITEMS = (
    ("wl_night", night, 0.4, 4.0, None, "밤 풀벌레. " + LOOP),
    ("wl_village", village, 0.4, 4.0, None, "낮 마을 새와 먼 종. " + LOOP),
    ("wl_sneak", sneak, 0.5, 1.2, 0.02, "살금살금 피치카토 네 음(0.25초 간격, 직접 지음)"),
    ("wl_cape", cape, 0.48, 0.5, 0.16, "망토 휙. 0.16초가 가장 큼, 0.3초에 툭"),
    ("wl_shine", shine, 0.48, 0.8, 0.2, "허세 반짝. 0.2초에 번쩍"),
    ("wl_sweat", sweat, 0.42, 0.5, 0.3, "땀 삐질. 0.3초에 톡"),
    ("wl_comic", comic, 0.45, 0.4, 0.0, "익살 또옹"),
    ("wl_hammer", hammer, 0.55, 1.2, 0.03, "대장간 망치 두 번(0.03초, 0.58초)"),
    ("wl_mouth", mouth, 0.48, 0.3, 0.04, "입 막는 텁"),
    ("wl_sus", sus, 0.5, 1.0, 0.02, "수상한 낮은 두 음(0.02초, 0.36초)"),
    ("wl_pot", pot, 0.52, 0.6, 0.02, "냄비 땡"),
    ("wl_arrows", arrows, 0.55, 1.4, 0.24, "화살. 박히는 순간 0.24·0.6·0.96·1.12초"),
    ("wl_fire", fire, 0.55, 1.2, 0.12, "불길 화륵"),
    ("wl_nothing", nothing, 0.42, 1.5, None, "휑한 바람. 0.85초에 마른 잎 데구루루"),
    ("wl_yawn", yawn, 0.42, 1.0, None, "고양이 하품(합성). 0.03초부터 0.9초"),
    ("wl_heart", heart, 0.55, 2.0, 0.03, "두근두근. 2초마다 놓으면 이어짐"),
    ("wl_sneeze", sneeze, 0.58, 0.5, 0.06, "재채기 바람 터짐(목소리 아님)"),
    ("wl_click", click, 0.55, 0.5, 0.13, "자물쇠 짤깍(0.03초) 툭(0.13초)"),
    ("wl_creak", creak, 0.5, 1.4, 0.04, "참나무 문 삐걱. 0.04초부터 1.2초"),
    ("wl_hum", hum, 0.45, 1.5, 0.3, "신비로운 울림"),
    ("wl_wipe", wipe, 0.42, 0.5, 0.02, "손으로 쓱"),
    ("wl_glint", glint, 0.48, 0.7, 0.03, "놋쇠 반짝"),
    ("wl_hearth", hearth, 0.42, 4.0, None, "난로 장작 타닥. " + LOOP),
    ("wl_growl", growl, 0.48, 0.9, 0.04, "배 꼬르륵"),
    ("wl_bite", bite, 0.5, 0.5, 0.02, "빵 바삭"),
    ("wl_tear", tear, 0.42, 0.6, 0.05, "눈물방울 똑"),
    ("wl_steps", steps, 0.48, 2.4, 0.05, "문밖 돌길 발소리 여섯 걸음(0.05초부터 0.38초 간격)"),
    ("wl_sting", sting, 0.52, 0.8, 0.0, "놀람 띵(0.1초에 둘째 음)"),
    ("wl_put", put, 0.42, 0.5, 0.04, "바구니 살짝 놓기"),
    ("wl_logs", logs, 0.52, 0.7, 0.03, "장작 놓기(0.03·0.17·0.32초)"),
    ("wl_warm", warm, 0.48, 1.5, 0.08, "따뜻한 울림"),
    ("wl_truth", truth, 0.48, 1.5, 0.45, "진실이 드러남. 0.45초에 둥근 음"),
    ("wl_flash", flash, 0.5, 1.0, 0.45, "회상으로 들어감. 0.45초에 번짐"),
    ("wl_snow", snow, 0.4, 4.0, None, "눈 오는 밤. " + LOOP),
    ("wl_snowstep", snowstep, 0.48, 2.0, 0.02, "눈 밟기(0.5초 간격 네 걸음). 2초마다 놓으면 이어짐"),
    ("wl_tinker", tinker, 0.48, 1.6, 0.03, "자물쇠 고치기 톡톡(0.03·0.2·0.6·0.77·0.94초), 1.25초에 짤깍"),
    ("wl_bell", bell_, 0.48, 0.8, 0.02, "가게 문 종 딸랑딸랑"),
    ("wl_whoosh", whoosh, 0.45, 0.5, 0.24, "장면 전환 휙(0.24초 부근이 가장 큼)"),
    ("wl_pop", pop, 0.48, 0.4, 0.04, "뿅 나타남"),
    ("wl_page", page, 0.5, 1.6, 1.15, "십 년이 흐름. 책장이 넘어가다 1.15초에 맑은 음"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(3400 + i)
        base.rs.seed(3400 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("wl sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
