"""41편(범인이 탐정을 고용했다) 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

yr_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_yr.py <out_root>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_sfx_cl as cl  # noqa: E402
import make_sfx_hp as base  # noqa: E402
import make_sfx_jj as jj  # noqa: E402
import make_sfx_vt as vt  # noqa: E402
from make_sfx import SR, save  # noqa: E402
from make_sfx_nj import edge, hp, lp, t_  # noqa: E402
from make_sfx_cv import bell, bp, place  # noqa: E402
from make_sfx_hp import norm, thud, tone  # noqa: E402
from make_sfx_cl import bump, noise, sweep, tail  # noqa: E402
from make_sfx_mu import flutter, grains, swell, wind, wood, zeros  # noqa: E402
from make_sfx_kw import cave  # noqa: E402
from make_sfx_fk import boom, slow  # noqa: E402
from make_sfx_jj import GLASS, SOFT, put, strings  # noqa: E402
from make_sfx_kk import clack, plop  # noqa: E402

rs = cl.rs
ROOM = (0.09, 0.19, 0.31)          # 작은 돔 전시실 울림
D5, E5, FS5, A5, B5, D6, E6, FS6, A6, B6, D7 = (587.33, 659.26, 739.99, 880.0, 987.77, 1174.66, 1318.51, 1479.98, 1760.0, 1975.53, 2349.32)


# ---------------------------------------------------------------- 유리새

def glassnote(L, f, a, slide=0.0, vib=0.0, k=3.4):
    """유리새의 한 음: 유리잔이 울듯 맑고 둥글게. slide(반음)만큼 아래에서 미끄러져 올라와 새소리처럼 들림"""
    q = t_(L)
    ff = f * 2 ** (-slide / 12 * np.exp(-q * 34)) * (1 + vib * np.sin(2 * np.pi * 6.2 * q) * np.clip(q / 0.18, 0, 1))
    s = tone(ff, q) * np.exp(-q * k) + 0.24 * tone(2.0 * ff, q) * np.exp(-q * k * 1.7) + 0.16 * tone(2.76 * ff, q) * np.exp(-q * k * 2.6)
    s += 0.05 * tone(5.4 * ff, q) * np.exp(-q * 26) + 0.3 * tone(1.003 * ff, q) * np.exp(-q * k * 0.9)
    return s * a


def chirp(x, at, f1, f2, n, gap, a):
    """또르르 지저귐: 아주 짧은 맑은 음이 위로 휙휙 꺾이며 이어짐. f1 에서 f2 로 차츰 올라감(라장조 안의 음)"""
    for k in range(n):
        L = gap * 1.15
        q = t_(L)
        u = q / q[-1]
        f = f1 * (f2 / f1) ** (k / max(n - 1, 1)) * 2 ** (0.34 * (u - 0.6) + 0.1 * np.sin(np.pi * u))
        s = (tone(f, q) + 0.14 * tone(2 * f, q)) * np.sin(np.pi * u ** 0.75) ** 1.5
        put(x, s * a * (0.7 + 0.3 * k / n), at + gap * k, 0.003, 0.012)


# 직접 지은 가락(라장조): (시각, 음, 세기, 미끄럼, 떨림). 짧게 부르고, 더 높이 대답하고, 내려앉음
SONG = ((0.02, A5, 0.62, 3.0, 0.0), (0.20, D6, 0.7, 2.0, 0.0), (0.38, FS6, 0.85, 2.0, 0.003),
        (0.86, E6, 0.62, 1.0, 0.0), (1.02, FS6, 0.7, 1.0, 0.0), (1.20, A6, 0.92, 2.0, 0.004),
        (1.86, FS6, 0.62, 1.0, 0.0), (2.02, E6, 0.56, 1.0, 0.0), (2.20, D6, 0.8, 1.0, 0.004))


CH = 0.42                          # 지저귐 세기


def song(d, last=99.0):
    x = zeros(d)
    for k, (at, f, a, sl, vib) in enumerate(SONG):
        if at > last:
            break
        nxt = SONG[k + 1][0] if k + 1 < len(SONG) else d
        put(x, glassnote(min(1.2, d - at), f, a, sl, vib, 3.0 if nxt - at > 0.3 else 5.5), at, 0.005, 0.4)
    chirp(x, 0.6, A6, B6, 4, 0.055, CH * 0.8)
    if last > 1.6:
        chirp(x, 1.5, B6, D7, 6, 0.055, CH)
        chirp(x, 2.5, D7, FS6 * 2, 5, 0.06, CH * 0.6)
    return x


def birdsong(d=3.0):
    """유리새 노래: 유리 종 같은 아홉 음의 가락. 0.38초와 1.2초가 높은 음, 2.2초에 내려앉음. 여린 화음이 받침"""
    x = song(d)
    t = t_(d)
    pad = sum(a * tone(f * (1 + 0.0016 * np.sin(2 * np.pi * 4.1 * t + f)), t) for f, a in ((D5 / 2, 0.05), (A5 / 2, 0.06), (D5, 0.05), (FS5, 0.035)))
    x += pad * bump(t, 0, d, 0.8)
    q = t_(1.0)
    for f, a in ((A6, 0.1), (D7, 0.08)):
        put(x, bell(q, f, 5, a, GLASS), 2.32, 0.01, 0.5)
    return cave(x, ROOM, 0.24, 6) * tail(t, 0.7)


def birdsong_in(d=2.0):
    """모자 속에서 먹먹하게: 같은 가락의 앞부분을 천으로 막은 듯. 0.02초부터"""
    x = song(d, 1.3)
    x = lp(lp(x, 22), 16) + 0.03 * x
    t = t_(d)
    x += norm(bp(noise(t), 40, 12)) * 0.02 * (0.4 + 0.6 * np.clip(np.sin(2 * np.pi * 2.5 * t), 0, 1)) * bump(t, 0, d)
    return x * tail(t, 0.5)


def shard(x, at, f, a, L=0.5, k=11):
    """유리 조각 하나: 배음이 어긋난 맑은 울림"""
    q = t_(L)
    s = tone(f, q) * np.exp(-q * k) + 0.6 * tone(f * 1.52, q) * np.exp(-q * k * 1.4) + 0.4 * tone(f * 2.33, q) * np.exp(-q * k * 2)
    put(x, s * a, at, 0.0008, L * 0.5)


def brk(d=1.2):
    """유리 쨍그랑: 0.03초에 깨지고 조각이 0.7초까지 흩어져 구름"""
    x = zeros(d)
    q = t_(0.3)
    put(x, norm(bp(noise(q), 9, 2)) * np.exp(-q * 32) * 0.75 + clack(q, 620, 0.5) + thud(q, 170, 90, 26, 40) * 0.35, 0.03, 0.0008, 0.12)
    for f, a in ((1870, 0.4), (2630, 0.36), (3480, 0.26), (4390, 0.16)):
        shard(x, 0.03, f, a, 0.8, 7)
    for at in np.sort(0.07 + 0.62 * rs.beta(1.1, 2.0, 22)):
        shard(x, at, rs.uniform(1700, 4800), rs.uniform(0.07, 0.24) * (1.05 - at), 0.3, 18)
    return cave(x, ROOM, 0.2, 7) * tail(t_(d), 0.35)


def tinkle(d=0.5):
    """조각 맞추는 소리: 0.02초 짤, 0.13초 랑. 두 조각이 닿음"""
    x = zeros(d)
    for at, f, a in ((0.02, 2350, 0.55), (0.13, 3140, 0.4), (0.19, 2790, 0.18)):
        shard(x, at, f, a, 0.3, 17)
    return x * tail(t_(d), 0.2)


def heart(d=1.0):
    """부드러운 두근: 0.03초 두, 0.27초 근"""
    x = zeros(d)
    put(x, jj.beat1(0.32, 88, 1.0), 0.03, 0.006, 0.16)
    put(x, jj.beat1(0.32, 78, 0.72), 0.27, 0.006, 0.16)
    t = t_(d)
    return x * tail(t, 0.3)


# ---------------------------------------------------------------- 문과 발

def door(d=0.6):
    """문 벌컥: 0.03초 걸쇠가 튀고 0.16초에 벽에 텅"""
    x = zeros(d)
    q = t_(0.2)
    put(x, clack(q, 480, 0.6) + norm(bp(noise(q), 16, 4)) * np.exp(-q * 60) * 0.4, 0.03, 0.001, 0.08)
    q = t_(0.16)
    place(x, sweep(q, 700 + 2200 * q, 0.6) * np.sin(np.pi * q / q[-1]) ** 1.5 * 0.3, 0.04)
    q = t_(d - 0.16)
    put(x, boom(q, 92, 14, 3.0) * 0.6 + clack(q, 270, 1.0) + norm(bp(noise(q), 34, 7)) * np.exp(-q * 28) * 0.5, 0.16, 0.0015, 0.22)
    put(x, clack(t_(0.12), 340, 0.28), 0.33, 0.001, 0.06)
    return x * tail(t_(d), 0.2)


def snowstep(L=0.34, a=1.0, f=1.0):
    """눈 밟기 뽀드득: 푹 눌리며 눈 알갱이가 뽀득뽀득 갈림"""
    x = zeros(L)
    q = t_(L)
    u = q / q[-1]
    place(x, norm(bp(noise(q), 26, 9)) * np.sin(np.pi * u ** 0.6) ** 1.6 * 0.3 + thud(q, 105 * f, 60, 22, 30) * 0.3, 0)
    at = 0.03
    while at < L * 0.72:
        p = at / L
        qq = t_(0.03)
        s = tone(620 * f * (1 + 0.5 * p) * rs.uniform(0.94, 1.06), qq) * np.exp(-qq * 120) * 0.5 + norm(bp(noise(qq), 13, 4)) * np.exp(-qq * 160)
        put(x, s * np.sin(np.pi * p / 0.76) * rs.uniform(0.45, 0.8), at, 0.0008, 0.01)
        at += rs.uniform(0.008, 0.017)
    return x * a


def steps_snow(d=2.0):
    """눈길 걷기 뽀드득: 0.05초부터 0.5초마다 네 걸음. 2초마다 놓으면 이어짐"""
    x = zeros(d)
    for k in range(4):
        place(x, snowstep(0.36, (1.0, 0.86)[k % 2], (1.0, 1.1)[k % 2]), 0.05 + 0.5 * k)
    return x


def steps_wood(d=1.2):
    """마룻바닥 발소리: 0.03·0.4·0.77초 또박또박"""
    x = zeros(d)
    for k, at in enumerate((0.03, 0.4, 0.77)):
        q = t_(0.26)
        s = wood(q, 235 + 22 * (k % 2), 26, 0.75) + thud(q, 110, 80, 24, 40) * 0.55 + clack(q, 520, 0.35)
        put(x, s * (0.88 + 0.06 * k), at, 0.0015, 0.12)
        put(x, wood(t_(0.1), 380, 50, 0.24), at + 0.07, 0.002, 0.05)
    return cave(x, ROOM, 0.14, 12) * tail(t_(d), 0.2)


def shiver(d=1.0):
    """덜덜 떠는 얼음: 0.02초부터 1초에 열여덟 번 달달달, 고드름이 부딪혀 여리게 짤랑"""
    x = zeros(d)
    for k in range(16):
        at = 0.02 + k / 18 + rs.uniform(0, 0.005)
        shard(x, at, (2050, 2480)[k % 2] * rs.uniform(0.98, 1.02), 0.3 * np.sin(np.pi * (k + 1.5) / 18.5), 0.12, 34)
        put(x, clack(t_(0.05), (880, 760)[k % 2], 0.42 * np.sin(np.pi * (k + 1.5) / 18.5)), at, 0.0008, 0.025)
    return x * tail(t_(d), 0.12)


# ---------------------------------------------------------------- 분위기

def fire(d=4.0):
    """벽난로 장작: 나직한 불숨과 타닥타닥"""
    t = t_(d)
    x = norm(bp(noise(t), 70, 22)) * 0.2 * (0.7 + 0.3 * flutter(t, 2400)) + norm(lp(noise(t), 60)) * 0.08
    for at in np.sort(rs.uniform(0.05, d - 0.15, 44)):
        q = t_(0.06)
        f = rs.uniform(500, 1500)
        put(x, (clack(q, f, 0.5) + norm(bp(noise(q), 12, 3)) * np.exp(-q * rs.uniform(150, 320)) * 0.7) * rs.choice([0.18, 0.3, 0.45, 0.8], p=[0.4, 0.3, 0.2, 0.1]), at, 0.0008, 0.02)
    return x * swell(t, d)


def night(d=3.0):
    """고요한 겨울밤: 산을 넘는 여린 바람과 먼 눈의 반짝임(풀벌레 없음)"""
    t = t_(d)
    x = wind(t, d, 480, 0.35, 0.7, 1) * 0.55 + wind(t, d, 1100, 0.3, 0.5, 2) * 0.16 + norm(lp(noise(t), 110)) * 0.07
    for at, f, a in ((0.5, D7, 0.05), (1.35, A6, 0.045), (2.05, FS6 * 2, 0.035)):
        put(x, bell(t_(0.9), f, 5, a, GLASS), at, 0.02, 0.5)
    return x * swell(t, d)


# ---------------------------------------------------------------- 증거

def glove(d=0.4):
    """장갑 사락: 0.1초쯤 천이 스치고 유리 가루가 여리게 반짝"""
    x = zeros(d)
    q = t_(0.3)
    u = q / q[-1]
    place(x, norm(bp(noise(q), 24, 8)) * np.sin(np.pi * u ** 0.7) ** 1.6 * 0.6 * (0.7 + 0.3 * flutter(q, 380)), 0.02)
    for at in (0.12, 0.17, 0.23):
        shard(x, at, rs.uniform(3200, 4600), 0.1, 0.12, 40)
    return x * tail(t_(d), 0.12)


def fist(d=1.0):
    """주먹이 천천히 펴짐: 장갑이 뿌득뿌득 조여들고 음이 살며시 올라가 0.85초에 멎음"""
    t = t_(d)
    u = t / d
    x = sum(a * tone(f * 2 ** (0.35 * u ** 1.6), t) for f, a in ((220.0, 0.24), (233.08, 0.18), (440.0, 0.12))) * np.sin(np.pi * np.clip(u / 0.92, 0, 1) ** 1.5) * (0.75 + 0.25 * np.sin(2 * np.pi * 9 * t))
    at = 0.06
    while at < 0.82:
        q = t_(0.05)
        put(x, (norm(bp(noise(q), 26, 6)) * np.exp(-q * 90) * 0.6 + wood(q, rs.uniform(300, 420), 60, 0.4)) * rs.uniform(0.25, 0.6), at, 0.0015, 0.02)
        at += rs.uniform(0.05, 0.1)
    return x * tail(t, 0.12)


def button(d=0.3):
    """단추 톡: 0.015초, 작고 단단하게. 0.1초에 한 번 튐"""
    x = zeros(d)
    for at, a in ((0.015, 1.0), (0.1, 0.35)):
        q = t_(0.15)
        put(x, clack(q, 980, 0.7 * a) + bell(q, 2093.0, 24, 0.35 * a, GLASS), at, 0.0008, 0.07)
    return x * tail(t_(d), 0.1)


def fit(d=0.4):
    """딱 맞음: 0.06초 딸, 0.12초 깍 하고 들어맞으며 맑은 음"""
    x = zeros(d)
    put(x, vt.snap(0.06, 2300, 100, 0.45), 0.06, 0.0006, 0.025)
    q = t_(d - 0.12)
    put(x, vt.snap(d - 0.12, 1300, 48, 0.85) + wood(q, 500, 46, 0.45) + bell(q, D6, 9, 0.32, SOFT), 0.12, 0.0006, 0.14)
    return x * tail(t_(d), 0.14)


def clue(d=0.6):
    """단서 띵: 0.01초, 0.11초에 반짝 두 음"""
    x = zeros(d)
    for at, f, a in ((0.01, B5, 0.6), (0.11, FS6, 0.55)):
        q = t_(d - at)
        put(x, bell(q, f, 6, a, GLASS) + wood(q, 1200, 90, 0.08), at, 0.002, 0.3)
    return x * tail(t_(d), 0.25)


def truth(d=1.4):
    """범인은 나: 0.03초 쿵 하고 숨이 멎은 뒤, 0.42초에 낮은 화음이 아래로 가라앉음"""
    x = zeros(d)
    q = t_(0.6)
    put(x, boom(q, 64, 7, 3.4) * 0.8 + tone(330 * (1 + 0.4 * np.exp(-q * 30)), q) * np.exp(-q * 12) * 0.3 + wood(q, 260, 26, 0.3), 0.03, 0.003, 0.25)
    q = t_(d - 0.42)
    u = q / q[-1]
    s = strings(q, ((293.66, 0.2), (349.23, 0.16), (440.0, 0.12)), 20)
    s = s * np.clip(q / 0.16, 0, 1) * (1 - u) ** 0.8 + tone(293.66 * 2 ** (-u / 6), q) * np.sin(np.pi * u ** 0.6) * 0.22
    put(x, s, 0.42, 0.02, 0.4)
    put(x, bell(t_(0.9), 698.46, 4, 0.2, SOFT), 0.42, 0.006, 0.4)
    return cave(x, ROOM, 0.2, 10) * tail(t_(d), 0.45)


# ---------------------------------------------------------------- 사람들

def stomp(d=0.5):
    """발 구름 쿵: 0.02초, 마루가 울림"""
    x = zeros(d)
    q = t_(d - 0.02)
    put(x, boom(q, 80, 13, 3.0) * 0.8 + wood(q, 230, 24, 0.75) + norm(bp(noise(q), 38, 8)) * np.exp(-q * 30) * 0.45, 0.02, 0.0015, 0.2)
    put(x, clack(t_(0.1), 420, 0.2), 0.14, 0.001, 0.05)
    return x * tail(t_(d), 0.15)


def huff(d=0.5):
    """콧김 흥(목소리 아님): 0.03초와 0.22초에 증기처럼 짧게 두 번 칙, 칙"""
    x = zeros(d)
    for at, L, a in ((0.03, 0.15, 0.75), (0.22, 0.24, 1.0)):
        q = t_(L)
        u = q / q[-1]
        put(x, (norm(bp(noise(q), 13, 4)) * 0.6 + sweep(q, 2600 - 1200 * u, 0.7) * 0.5) * np.clip(u / 0.12, 0, 1) * (1 - u) ** 1.7 * a, at, 0.004, 0.05)
    return x * tail(t_(d), 0.08)


def gasp(d=0.8):
    """무리 술렁(목소리 아님): 0.25초에 바람이 휙 몰려들고 옷자락이 스침"""
    t = t_(d)
    env = np.clip(t / 0.25, 0, 1) ** 1.7 * np.exp(-np.clip(t - 0.25, 0, None) * 5.5)
    x = (sweep(t, 700 * 2 ** (1.5 * np.clip(t / 0.3, 0, 1)), 0.8) * 0.7 + norm(bp(noise(t), 22, 8)) * 0.25) * env
    for at in np.sort(rs.uniform(0.2, 0.62, 14)):
        q = t_(0.07)
        put(x, norm(bp(noise(q), rs.uniform(18, 34), 7)) * np.sin(np.pi * q / q[-1]) ** 1.5 * rs.uniform(0.08, 0.24), at, 0.004, 0.03)
    return x * tail(t, 0.3)


# ---------------------------------------------------------------- 아침과 마무리

def sun(d=1.8):
    """햇살 퍼짐: 0.05초부터 따뜻한 화음이 차올라 0.7초에 활짝, 유리빛이 위로 번짐"""
    t = t_(d)
    env = np.clip(t / 0.7, 0, 1) ** 1.6 * np.exp(-np.clip(t - 0.75, 0, None) * 1.7)
    x = sum(a * tone(f * (1 + 0.0018 * np.sin(2 * np.pi * 4.4 * t + f)), t) for f, a in ((D5 / 2, 0.2), (A5 / 2, 0.2), (D5, 0.18), (FS5, 0.13), (A5, 0.09))) * env
    x += strings(t, ((D5 / 2, 0.05), (FS5 / 2, 0.05)), 26) * env
    x += sweep(t, 700 * 2 ** (1.8 * np.clip(t / 0.9, 0, 1)), 0.6) * env * 0.1
    for k, f in enumerate((D6, E6, FS6, A6, B6, D7)):
        at = 0.4 + 0.09 * k
        put(x, bell(t_(d - at), f, 4.2, 0.2 - 0.018 * k, GLASS), at, 0.006, 0.5)
    return x * tail(t, 0.6)


def hat(d=0.6):
    """모자 들썩: 0.03·0.2·0.36초, 속에서 통통 치받음"""
    x = zeros(d)
    for at, a in ((0.03, 0.8), (0.2, 1.0), (0.36, 0.7)):
        q = t_(0.18)
        put(x, thud(q, 180, 80, 26, 40) * 0.7 * a + wood(q, 420, 40, 0.5 * a) + norm(bp(noise(q), 26, 7)) * np.exp(-q * 34) * 0.4 * a, at, 0.002, 0.08)
    return x * tail(t_(d), 0.12)


def lidpop(d=0.4):
    """뚜껑 통: 0.02초, 속이 빈 통이 열리며 뽕"""
    x = zeros(d)
    q = t_(d - 0.02)
    f = 270 * 2 ** (1.1 * np.clip(q / 0.05, 0, 1))
    put(x, tone(f, q) * np.exp(-q * 17) * 0.8 + 0.3 * tone(2.02 * f, q) * np.exp(-q * 24) + clack(q, 640, 0.4), 0.02, 0.0015, 0.18)
    return x * tail(t_(d), 0.12)


def grab(d=0.5):
    """덥석 잡음: 0.16초에 탁, 옷자락이 구겨짐"""
    x = zeros(d)
    q = t_(0.18)
    place(x, sweep(q, 600 + 4200 * q, 0.6) * (q / q[-1]) ** 1.6 * np.clip((q[-1] - q) / 0.02, 0, 1) * 0.5, 0.0)
    q = t_(d - 0.16)
    put(x, thud(q, 150, 90, 24, 40) * 0.75 + norm(bp(noise(q), 26, 6)) * np.exp(-q * 34) * 0.7 + wood(q, 340, 40, 0.35), 0.16, 0.0015, 0.15)
    return grains(x, 0.2, 0.38, 12, 0.18, 18, 4) * tail(t_(d), 0.12)


def sleep(d=1.5):
    """잠 방울: 0.05초부터 동그란 음이 부풀어 오르고 1.05초에 톡 터짐"""
    x = zeros(d)
    q = t_(1.0)
    u = q / q[-1]
    f = 300 * 2 ** (0.9 * u) * (1 + 0.02 * np.sin(2 * np.pi * 4 * q))
    place(x, (tone(f, q) + 0.2 * tone(2 * f, q)) * np.sin(np.pi * np.clip(u * 0.96, 0, 1)) ** 1.2 * 0.5, 0.05)
    plop(x, 1.05, 760, 0.9, 0.2)
    put(x, bell(t_(0.35), D6, 9, 0.14, GLASS), 1.08, 0.004, 0.2)
    return x * tail(t_(d), 0.2)


def broom(d=0.8):
    """비질 쓱쓱: 0.02초와 0.4초"""
    x = zeros(d)
    for at, L, up in ((0.02, 0.34, 0.5), (0.4, 0.36, -0.35)):
        q = t_(L)
        u = q / q[-1]
        s = norm(bp(noise(q), 13, 5)) * (0.65 + 0.35 * flutter(q, 200)) * 0.6 + sweep(q, 1700 * 2 ** (up * u), 0.8) * 0.4
        place(x, s * np.sin(np.pi * u ** 0.8) ** 1.4, at)
    return x * tail(t_(d), 0.1)


def stove(d=0.8):
    """난로 켜짐: 0.03초 무쇠 문 딸깍, 0.14초에 불이 화르르 포근하게 붙음"""
    x = zeros(d)
    put(x, vt.steel(t_(0.2), 640, 2.4) * 0.45 + clack(t_(0.2), 560, 0.4), 0.03, 0.001, 0.1)
    q = t_(d - 0.14)
    env = np.clip(q / 0.12, 0, 1) ** 1.3 * np.exp(-np.clip(q - 0.14, 0, None) * 3.6)
    place(x, (sweep(q, 420 + 420 * env, 0.8) * 0.75 + norm(lp(noise(q), 60)) * 0.35) * env * (0.6 + 0.4 * flutter(q, 1300)), 0.14)
    return jj.crackle(x, 0.24, 0.68, 7, 0.26) * tail(t_(d), 0.25)


def snowpat(d=0.6):
    """눈 다지기 톡톡: 0.03초와 0.3초, 폭신하게 눌림"""
    x = zeros(d)
    for at, a in ((0.03, 0.85), (0.3, 1.0)):
        place(x, snowstep(0.2, 0.55 * a, 1.2), at)
        q = t_(0.2)
        put(x, thud(q, 170, 70, 28, 40) * 0.7 * a + norm(bp(noise(q), 30, 9)) * np.exp(-q * 40) * 0.5 * a, at, 0.003, 0.08)
    return x * tail(t_(d), 0.12)


def end(d=1.6):
    """마무리 차임: 유리새 가락의 첫 세 음(0.02·0.2·0.38초)이 돌아오고 0.62초에 라장조로 내려앉음"""
    x = zeros(d)
    for at, f, a in ((0.02, A5, 0.5), (0.2, D6, 0.55), (0.38, FS6, 0.62)):
        put(x, glassnote(d - at, f, a, 1.0, 0, 3.6), at, 0.004, 0.5)
    for f, a in ((D5 / 2, 0.22), (A5 / 2, 0.2), (D5, 0.24), (A5, 0.16), (D6, 0.14)):
        put(x, bell(t_(d - 0.62), f, 3.0, a, SOFT), 0.62, 0.008, 0.6)
    return cave(x, ROOM, 0.18, 8) * tail(t_(d), 0.6)


LOOP = "이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"
# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
ITEMS = (
    ("yr_birdsong", birdsong, 0.6, 3.0, 0.02, "유리새 노래. 직접 지은 아홉 음 가락, 높은 음은 0.38초와 1.2초, 2.2초에 내려앉음"),
    ("yr_birdsong_in", birdsong_in, 0.5, 2.0, 0.02, "모자 속에서 먹먹하게. 같은 가락의 앞 여섯 음"),
    ("yr_break", brk, 0.62, 1.2, 0.03, "유리 쨍그랑, 조각이 흩어짐"),
    ("yr_tinkle", tinkle, 0.45, 0.5, 0.02, "조각 맞추는 소리"),
    ("yr_heart", heart, 0.52, 1.0, 0.03, "부드러운 두근(0.03·0.27초)"),
    ("yr_door", door, 0.6, 0.6, 0.16, "문 벌컥. 0.03초 걸쇠, 0.16초에 텅"),
    ("yr_steps_snow", steps_snow, 0.48, 2.0, 0.05, "뽀드득 네 걸음(0.5초 간격). 2초마다 겹치지 않게 놓으면 이어짐"),
    ("yr_steps_wood", steps_wood, 0.52, 1.2, 0.03, "마룻바닥 발소리(0.03·0.4·0.77초)"),
    ("yr_shiver", shiver, 0.42, 1.0, 0.02, "덜덜 떠는 얼음"),
    ("yr_fire", fire, 0.42, 4.0, None, "벽난로 장작. " + LOOP),
    ("yr_wind", jj.wind_, 0.42, 4.0, None, "눈바람. " + LOOP),
    ("yr_night", night, 0.4, 3.0, None, "고요한 겨울밤(풀벌레 없음). 이어 쓸 때 2.5초마다 놓기(0.5초 겹침)"),
    ("yr_glove", glove, 0.42, 0.4, 0.1, "장갑을 펴 보임, 유리 가루 반짝"),
    ("yr_fist", fist, 0.45, 1.0, None, "주먹이 천천히 펴지는 긴장. 0.85초쯤 멎음"),
    ("yr_button", button, 0.48, 0.3, 0.015, "단추 톡"),
    ("yr_fit", fit, 0.55, 0.4, 0.12, "단추가 빈자리에 딱 맞음. 0.12초"),
    ("yr_clue", clue, 0.48, 0.6, 0.01, "단서 띵"),
    ("yr_truth", truth, 0.58, 1.4, 0.03, "반전. 0.03초 쿵, 0.42초에 화음이 가라앉음"),
    ("yr_silence", vt.silence, 0.42, 3.0, None, "숨 멎는 낮은 울림"),
    ("yr_stomp", stomp, 0.6, 0.5, 0.02, "발 구름 쿵"),
    ("yr_huff", huff, 0.42, 0.5, 0.22, "콧김 칙칙(목소리 아님)"),
    ("yr_ask", vt.ask, 0.45, 0.5, 0.17, "물음표. 0.17초에 갸웃 올라감"),
    ("yr_ex", vt.ex, 0.5, 0.5, 0.01, "느낌표 팟"),
    ("yr_comic", jj.comic, 0.45, 0.5, 0.01, "띠용"),
    ("yr_whoosh", jj.whoosh, 0.45, 0.6, 0.27, "장면 전환 휙"),
    ("yr_gasp", gasp, 0.45, 0.8, 0.25, "무리 술렁(바람과 옷자락, 목소리 아님)"),
    ("yr_sun", sun, 0.52, 1.8, 0.7, "첫 햇살이 퍼짐. 0.7초에 활짝"),
    ("yr_hat", hat, 0.48, 0.6, 0.03, "모자 들썩(0.03·0.2·0.36초)"),
    ("yr_pop", lidpop, 0.52, 0.4, 0.02, "모자 뚜껑 통"),
    ("yr_grab", grab, 0.52, 0.5, 0.16, "덥석 잡음"),
    ("yr_warm", jj.warm, 0.48, 1.5, 0.1, "따뜻한 울림"),
    ("yr_sleep", sleep, 0.45, 1.5, 1.05, "잠 방울. 부풀다 1.05초에 톡"),
    ("yr_broom", broom, 0.42, 0.8, 0.02, "비질 쓱쓱(0.02·0.4초)"),
    ("yr_stove", stove, 0.5, 0.8, 0.14, "난로 켜짐. 0.03초 딸깍, 0.14초에 화르르"),
    ("yr_snowpat", snowpat, 0.45, 0.6, 0.03, "눈 다지기 톡톡(0.03·0.3초)"),
    ("yr_end", end, 0.52, 1.6, 0.02, "마무리 차임. 유리새 가락의 첫 세 음이 돌아옴"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        rs.seed(4110 + i)          # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        base.rs.seed(4110 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("yr sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
