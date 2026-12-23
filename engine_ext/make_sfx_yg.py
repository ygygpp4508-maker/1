"""29편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

으르렁산의 전설의 열매: yg_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_yg.py <out_root>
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
from make_sfx_cl import bump, drive, drops, noise, sweep, tail  # noqa: E402
from make_sfx_mu import flutter, grains, scrape, swell, wind, wood, zeros  # noqa: E402
from make_sfx_pk import groan  # noqa: E402

rs = cl.rs


# ---------------------------------------------------------------- 맛의 땅 (4초 반복)

def broth(d=4.0):
    """국물 폭포: 걸쭉하고 둥글게 쏟아지는 물 + 보글보글 거품"""
    t = t_(d)
    x = norm(lp(noise(t), 26)) * 0.42 + norm(bp(noise(t), 60, 16)) * 0.34 + norm(bp(noise(t), 12, 4)) * 0.07
    x *= 0.85 + 0.15 * flutter(t, 3000)
    drops(x, 0.0, d - 0.14, 85, 230, 680, 0.36, 0.05, 0.12, 0.7, 26)
    return drops(x, 0.0, d - 0.1, 30, 750, 1300, 0.1, 0.03, 0.06, 0.5, 45) * swell(t, d)


def lava(d=4.0):
    """용암: 낮게 우글거리는 불길 + 느리고 굵은 거품이 퍽퍽"""
    t = t_(d)
    p = 0.5 - 0.5 * np.cos(2 * np.pi * t / (d - 0.5) + 0.8)
    x = drive(lp(noise(t), 75), 1.8) * (0.3 + 0.12 * p) + norm(bp(noise(t), 45, 14)) * (0.14 + 0.08 * p) * (0.7 + 0.3 * flutter(t, 1800))
    for at in np.linspace(0.12, d - 0.45, 15) + rs.uniform(-0.08, 0.08, 15):
        L = rs.uniform(0.16, 0.28)
        q = t_(L)
        f = rs.uniform(130, 260)
        s = tone(f * (1 + 0.9 * (q / L) ** 2), q) * np.sin(np.pi * q / L) ** 1.4 + 0.4 * tone(2 * f * (1 + 0.9 * (q / L) ** 2), q) * np.sin(np.pi * q / L) ** 2
        place(x, s * rs.uniform(0.25, 0.5), max(at, 0))
    grains(x, 0.1, d - 0.1, 26, 0.16, 10, 3, 0.003, 0.009)
    return x * swell(t, d)


def wind_field(d=4.0):
    """들판 바람: 낮고 넓은 바람 + 풀잎이 사락"""
    t = t_(d)
    x = wind(t, d, 480, 0.55, 0.75, 1) + 0.2 * wind(t, d, 2500, 0.4, 0.5, 2) + norm(lp(noise(t), 70)) * 0.26
    return x * swell(t, d)


def fire(d=4.0):
    """화덕: 포근한 불길 + 드문드문 타닥"""
    t = t_(d)
    x = norm(lp(noise(t), 45)) * (0.2 + 0.1 * flutter(t, 2400)) + norm(bp(noise(t), 32, 9)) * 0.1 * (0.6 + 0.4 * flutter(t, 1500))
    for at in np.linspace(0.1, d - 0.25, 20) + rs.uniform(-0.07, 0.07, 20):
        q = t_(0.04)
        s = (tone(rs.uniform(800, 2100), q) * 0.45 + norm(bp(noise(q), 13, 3.5)) * 0.55) * np.exp(-q * rs.uniform(120, 230)) * att(q, 0.001) * fade_out(q, 0.014)
        place(x, s * rs.uniform(0.15, 0.6), max(at, 0))
    for at in (0.9, 2.5):
        q = t_(0.12)
        place(x, wood(q, rs.uniform(360, 520), 50, 0.42) * fade_out(q, 0.05), at)
    return x * swell(t, d)


# ---------------------------------------------------------------- 으르렁과 꼬르륵 (한 뿌리)

def belly_pitch(u):
    """으르렁·꼬르륵이 함께 쓰는 높낮이(Hz): 낮게 시작해 솟았다 구르며 내려감. u = 0..1"""
    return 118 * 2 ** (0.75 * np.sin(np.pi * np.clip(u * 1.25, 0, 1)) ** 1.2 - 0.35 * u + 0.28 * np.clip((u - 0.8) / 0.2, 0, 1))


def belly_roll(u):
    """으르렁·꼬르륵이 함께 쓰는 '르르르' 떨림 빠르기(Hz)"""
    return 15 - 5 * u


def rolls(t, d, depth, sharp):
    """르르르: 떨림 하나하나가 물방울처럼 부풀었다 꺼지는 크기(0~1)"""
    ph = np.cumsum(belly_roll(t / d)) / SR
    return 1 - depth + depth * (0.5 - 0.5 * np.cos(2 * np.pi * ph)) ** sharp, ph % 1


def growl(d=2.5):
    """크르르르: 땅을 울리는 소리. 높낮이 곡선과 떨림은 yg_tummy 와 같은 식을 쓰고, 낮은 울림과 거친 숨을 겹침"""
    t = t_(d)
    u = t / d
    am, fr = rolls(t, d, 0.62, 1.2)
    f = belly_pitch(u) * (0.94 + 0.12 * fr)
    s = soft_saw(f, t, 26)
    x = drive(norm(bp(s, 90, 28)) * 0.8 + norm(bp(s, 34, 14)) * 0.45, 2.2) * 0.55
    x += norm(soft_saw(f / 2, t, 12)) * 0.4 + tone(f / 2, t) * 0.25
    x += norm(bp(noise(t), 46, 13)) * 0.32 + drive(lp(noise(t), 100), 2.2) * 0.22
    env = np.clip(t / 0.16, 0, 1) ** 1.2 * np.clip((d - t) / 0.6, 0, 1) ** 1.1
    x = x * am * env
    y = x.copy()
    for k, dl in enumerate((0.13, 0.27)):  # 들판에 번지는 울림
        place(y, lp(x, 40 + 30 * k) * 0.3 * 0.6 ** k, dl)
    return y * tail(t, 0.3)


def tummy(d=2.0):
    """꼬르르륵: yg_growl 과 같은 높낮이·떨림인데 울림을 빼고 물컹한 거품 소리로 바꿈. 끝이 살짝 올라감"""
    t = t_(d)
    u = np.clip(t / (d - 0.12), 0, 1)
    am, fr = rolls(t, d - 0.12, 0.88, 1.5)
    f = belly_pitch(u) * (0.8 + 0.5 * fr)  # 거품마다 음이 톡톡 올라감
    x = tone(f, t) * 0.4 + tone(2 * f, t) * 0.6 + tone(3 * f, t) * 0.32 + tone(4 * f, t) * 0.14
    x += norm(bp(soft_saw(f, t, 14), 50, 22)) * 0.22 + sweep(t, f * 5, 0.4) * 0.12
    env = np.clip(t / 0.05, 0, 1) * (0.55 + 0.45 * np.sin(np.pi * u ** 0.8)) * np.clip((d - 0.1 - t) / 0.1, 0, 1)
    return drops(x * am * env, 0.15, 1.7, 14, 300, 650, 0.22, 0.05, 0.1, 0.9, 28) * tail(t, 0.12)


def tummy_s(d=1.2):
    """작은 꼬르륵: 무진의 배. 같은 모양을 한 옥타브 가까이 높이고 짧게"""
    t = t_(d)
    u = np.clip(t / (d - 0.1), 0, 1)
    am, fr = rolls(t, d - 0.1, 0.9, 1.5)
    f = 1.75 * belly_pitch(u) * (0.82 + 0.45 * fr)
    x = tone(f, t) * 0.7 + tone(2 * f, t) * 0.4 + tone(3 * f, t) * 0.12 + sweep(t, f * 4, 0.4) * 0.08
    env = np.clip(t / 0.04, 0, 1) * np.sin(np.pi * np.clip(u, 0.08, 1) ** 0.7) ** 0.7
    return drops(x * am * env, 0.1, 0.95, 7, 420, 850, 0.16, 0.04, 0.08, 0.9, 32) * tail(t, 0.12)


# ---------------------------------------------------------------- 괴물

def quake(d=2.0):
    """땅 흔들림: 우르르 + 돌멩이가 달그락"""
    t = t_(d)
    env = np.clip(t / 0.15, 0, 1) ** 1.3 * np.clip((d - t) / 1.1, 0, 1) ** 1.1
    x = drive(lp(noise(t), 80), 2.6) * env * (0.5 + 0.5 * np.clip(np.sin(2 * np.pi * 9 * t + 1.5 * norm(lp(noise(t), 3000))), 0, 1)) * 0.7
    x += norm(bp(noise(t), 80, 24)) * env * 0.4
    for _ in range(26):
        q = t_(0.13)
        at = rs.uniform(0.1, 1.65)
        place(x, (wood(q, rs.uniform(260, 620), 46, 0.5) + norm(bp(noise(q), 18, 5)) * np.exp(-q * 70) * 0.25) * fade_out(q, 0.05) * rs.uniform(0.2, 0.8) * (1 - 0.4 * at), at)
    return x * tail(t, 0.4)


def wake(d=2.0):
    """산이 깨어남: 낮은 화음이 솟으며 돌과 나무가 비벼지고 1.1초에 쿠웅"""
    t = t_(d)
    r = np.clip(t / 1.1, 0, 1)
    env = r ** 1.6 * np.where(t < 1.1, 1, np.exp(-(t - 1.1) * 2.2))
    f = 73.4 * 2 ** (0.5 * r)
    x = sum(a * lp(soft_saw(f * k, t, 10), 32) for k, a in ((1, 0.35), (1.498, 0.24), (2.003, 0.2))) * env
    x += drive(lp(noise(t), 80), 2.2) * env * 0.3 + sweep(t, 260 * 2 ** (1.3 * r), 0.8) * env * 0.3
    place(x, groan(0.8, 60, 105, 0.3), 0.2)
    q = t_(d - 1.1)
    place(x, (drive(thud(q, 68, 130, 6, 18), 3.0) * 0.38 + wood(q, 320, 13, 0.42) + norm(bp(noise(q), 40, 9)) * np.exp(-q * 11) * 0.5) * att(q, 0.004), 1.1)
    return grains(x, 1.12, 1.7, 26, 0.16, 12, 4) * tail(t, 0.6)


def eye(d=0.6):
    """눈 번쩍: 짧은 숨 뒤 0.1초에 날카롭게 번쩍"""
    t = t_(d)
    x = sweep(t, 700 * 2 ** (2.2 * np.clip(t / 0.1, 0, 1)), 0.6) * np.where(t < 0.1, (t / 0.1) ** 2, np.exp(-np.clip(t - 0.1, 0, 9) * 22)) * 0.4
    q = t_(d - 0.1)
    s = sum(a * tone(f, q) * np.exp(-q * k) for f, a, k in ((1174.7, 0.4, 8), (1661.2, 0.34, 8), (2349.3, 0.2, 11), (3322.4, 0.1, 15)))
    place(x, (s + drive(thud(q, 110, 120, 12, 28), 1.8) * 0.4) * att(q, 0.002), 0.1)
    return x * tail(t, 0.25)


def snort(d=1.5):
    """콧김: 0~0.5초 들이켜고 0.55초에 푸흥 뿜음"""
    t = t_(d)
    inh = np.clip(t / 0.45, 0, 1) ** 1.3 * np.clip((0.52 - t) / 0.07, 0, 1)
    x = sweep(t, 420 * 2 ** (1.5 * np.clip(t / 0.5, 0, 1)), 0.6) * inh * 0.3
    q = t_(d - 0.55)
    env = att(q, 0.02) * np.exp(-q * 4.2)
    s = sweep(q, 1500 * np.exp(-q * 2.4) + 260, 1.0) * env * 0.85 + norm(lp(noise(q), 42)) * env * 0.45
    s += norm(bp(soft_saw(92 - 22 * q, q, 20), 70, 22)) * env * (0.5 + 0.5 * np.sin(2 * np.pi * 27 * q)) * np.exp(-q * 3) * 0.35
    return place(x, s, 0.55) * tail(t, 0.45)


def mon_run(d=2.0):
    """괴물이 통통 달림: 0.25초 간격 8걸음(12프레임에 두 걸음), 묵직하지만 가볍게 튐"""
    x = zeros(d)
    for k in range(8):
        q = t_(0.32)
        s = drive(thud(q, 82 if k % 2 else 96, 120, 17, 28), 2.8) * 0.34 + wood(q, 330 if k % 2 else 375, 24, 0.6) + norm(bp(noise(q), 30, 7)) * np.exp(-q * 30) * 0.45
        place(x, s * att(q, 0.003) * fade_out(q, 0.14) * (1 if k % 2 == 0 else 0.82), 0.02 + 0.25 * k)
        place(x, scrape(0.14, 1500, 0.1, 0.8), 0.09 + 0.25 * k)
    return x * tail(t_(d), 0.12)


# ---------------------------------------------------------------- 냄비단과 사냥

def cannon(d=0.8):
    """대포: 0.03초에 뻥, 냄비 같은 쇠 울림"""
    x = zeros(d)
    q = t_(d - 0.03)
    s = drive(thud(q, 78, 210, 9, 28), 2.6) * 0.42 + sweep(q, 1900 * np.exp(-q * 9) + 240, 1.0) * np.exp(-q * 8) * 0.75
    s += sum(a * tone(f, q) * np.exp(-q * k) for f, a, k in ((622, 0.16, 8), (953, 0.11, 10), (1481, 0.07, 14)))
    place(x, s * att(q, 0.0015), 0.03)
    return x * tail(t_(d), 0.35)


def blow(d=1.2):
    """날아감: 휘이익 솟았다가 멀리 사라지고 1.02초에 작게 반짝"""
    t = t_(d)
    f = 520 * 2 ** (1.35 * np.sin(np.pi * np.clip(t / 0.95, 0, 1) ** 0.75))
    env = np.clip(t / 0.08, 0, 1) * np.clip((0.98 - t) / 0.8, 0, 1) ** 1.3
    x = sweep(t, f * 1.6, 0.6) * env * 0.65 + tone(f * (1 + 0.015 * np.sin(2 * np.pi * 9 * t)), t) * env * 0.32
    q = t_(d - 1.02)
    return place(x, bell(q, 2637.0, 22, 0.2, ((1, 1), (2.0, 0.15))) * att(q, 0.003) * fade_out(q, 0.08), 1.02)


def chop(d=0.4):
    """버섯 밑동 싹둑: 휙 스치고 0.09초에 통통한 속이 썩"""
    x = zeros(d)
    q = t_(0.1)
    place(x, sweep(q, 1800 + 14000 * q, 0.5) * (q / 0.1) ** 1.6 * fade_out(q, 0.015) * 0.3, 0.0)
    q = t_(d - 0.09)
    s = norm(bp(noise(q), 11, 3)) * np.exp(-q * 60) * 0.55 + wood(q, 400, 36, 0.55) + thud(q, 140, 110, 26, 40) * 0.4
    return place(x, s * att(q, 0.0015), 0.09) * tail(t_(d), 0.14)


def pick(d=0.3):
    """따기: 줄기가 0.05초에 톡"""
    x = zeros(d)
    place(x, scrape(0.05, 2400, 0.22, 0.6), 0.0)
    q = t_(d - 0.05)
    s = tone(720 * 2 ** (0.6 * np.clip(q / 0.04, 0, 1)), q) * np.exp(-q * 36) * 0.75 + norm(bp(noise(q), 11, 3)) * np.exp(-q * 110) * 0.4
    place(x, s * att(q, 0.0015), 0.05)
    return grains(x, 0.08, 0.2, 8, 0.16, 7, 2.2) * tail(t_(d), 0.1)


# ---------------------------------------------------------------- 발걸음

def step_grass(d=2.0):
    """풀밭 발소리: 사박 4걸음 (0.48초 간격)"""
    x = zeros(d)
    for k in range(4):
        at = 0.03 + 0.48 * k
        q = t_(0.26)
        s = thud(q, 118, 70, 26, 34) * 0.5 + sweep(q, 1900 - 2400 * q + 200 * (k % 2), 0.8) * att(q, 0.02) * np.exp(-q * 15) * 0.55
        place(x, s * att(q, 0.003) * fade_out(q, 0.1) * (1 if k % 2 == 0 else 0.86), at)
        grains(x, at + 0.02, at + 0.2, 16, 0.2, 7, 2.2)
    return x * tail(t_(d), 0.1)


def run_grass(d=2.0):
    """풀밭 뛰기: 0.2초 간격 9걸음"""
    x = zeros(d)
    for k in range(9):
        at = 0.02 + 0.2 * k + rs.uniform(0, 0.008)
        q = t_(0.17)
        place(x, thud(q, 122 if k % 2 else 142, 95, 28, 40) * att(q, 0.002) * fade_out(q, 0.07) * 0.62, at)
        place(x, scrape(0.16, 2200 + 300 * (k % 3), 0.42, 0.7), at + 0.015)
        grains(x, at, at + 0.14, 7, 0.2, 7, 2.2)
    return x * tail(t_(d), 0.12)


# ---------------------------------------------------------------- 먹기

def split(d=0.4):
    """반으로 쪼갬: 바삭한 겉이 갈라지고 0.1초에 톡"""
    x = zeros(d)
    grains(x, 0.01, 0.11, 16, 0.4, 9, 2.6, 0.004, 0.012)
    q = t_(d - 0.1)
    s = norm(bp(noise(q), 13, 3)) * np.exp(-q * 62) * 0.55 + wood(q, 540, 42, 0.5) + tone(330 * 2 ** (0.5 * np.clip(q / 0.06, 0, 1)), q) * np.exp(-q * 30) * 0.3
    place(x, s * att(q, 0.002), 0.1)
    return grains(x, 0.12, 0.27, 12, 0.18, 9, 2.6) * tail(t_(d), 0.13)


def munch(L, f, a):
    """씹기 한 번: 사각하고 촉촉하게"""
    q = t_(L)
    s = sweep(q, f * (1 - 0.4 * q / L), 0.7) * np.sin(np.pi * (q / L) ** 0.6) ** 1.6 * (0.5 + 0.5 * flutter(q, 130)) * 0.6
    return (s + thud(q, 180, 80, 34, 40) * att(q, 0.004) * fade_out(q, L * 0.4) * 0.4) * a


def bite(d=0.4):
    """한 입 아삭: 0.04초"""
    x = zeros(d)
    q = t_(d - 0.04)
    place(x, (norm(bp(noise(q), 12, 2.8)) * np.exp(-q * 34) * (0.45 + 0.55 * flutter(q, 110)) * 0.8 + wood(q, 460, 44, 0.35) + thud(q, 165, 100, 30, 40) * 0.35) * att(q, 0.002), 0.04)
    return grains(x, 0.06, 0.24, 16, 0.3, 8, 2.5) * tail(t_(d), 0.14)


def chew(d=1.0):
    """오물오물: 0.24초 간격 네 번"""
    x = zeros(d)
    for k in range(4):
        place(x, munch(0.19, (1250, 980, 1150, 900)[k], (1, 0.82, 0.9, 0.7)[k]), 0.02 + 0.24 * k)
    return x


# ---------------------------------------------------------------- 마음과 빛

def tear(d=0.6):
    """물방울 똑: 0.05초에 맑게 떨어져 살짝 번짐"""
    x = zeros(d)
    q = t_(0.3)
    s = (tone(980 * (1 + 0.6 * np.clip(q / 0.05, 0, 1)), q) + 0.2 * tone(2350, q)) * np.exp(-q * 24) * att(q, 0.0025) * fade_out(q, 0.12)
    for k in range(4):
        place(x, (s if k == 0 else lp(s, 7 + 4 * k)) * 0.4 ** k, 0.05 + 0.11 * k)
    return x * tail(t_(d), 0.2)


BLOOM = tuple(0.05 + 0.19 * k for k in range(9))


def bloom(d=2.5):
    """꽃이 차례로 핌: 뽀용 하고 피는 맑은 음 아홉 개가 0.19초마다 올라가고 1.8초에 활짝"""
    t = t_(d)
    x = sum(a * tone(f * (1 + 0.0015 * np.sin(2 * np.pi * 4 * t + f)), t) for f, a in ((349.23, 0.17), (440.0, 0.13), (523.25, 0.13))) * np.clip(t / 1.8, 0, 1) ** 1.2 * np.where(t < 1.8, 1, np.exp(-(t - 1.8) * 2))
    notes = (698.46, 880.0, 1046.5, 1174.7, 1396.9, 1568.0, 1760.0, 2093.0, 2349.3)
    for k, (at, f) in enumerate(zip(BLOOM, notes)):
        q = t_(min(0.9, d - at))
        s = bell(q, f, 6, 0.3, ((1, 1), (2.0, 0.18), (3.0, 0.05))) + tone(f / 2 * 2 ** (np.clip(q / 0.05, 0, 1) - 1), q) * np.exp(-q * 22) * 0.2
        place(x, s * att(q, 0.004) * fade_out(q, 0.35), at)
    for f, a in ((1396.9, 0.24), (1760.0, 0.2), (2793.8, 0.14)):
        q = t_(d - 1.8)
        place(x, bell(q, f, 3.6, a, ((1, 1), (2.0, 0.14))) * att(q, 0.004), 1.8)
    return x * tail(t, 0.55)


def gold(d=1.5):
    """열매 빛남: 차오르다 0.4초에 환하게, 잔반짝"""
    t = t_(d)
    x = sum(a * tone(f * (1 + 0.002 * np.sin(2 * np.pi * 5 * t + f)), t) for f, a in ((392.0, 0.2), (587.33, 0.18), (783.99, 0.14)))
    x *= np.clip(t / 0.4, 0, 1) ** 1.5 * np.where(t < 0.4, 1, np.exp(-(t - 0.4) * 1.9))
    for at, f, a in ((0.16, 1174.7, 0.18), (0.28, 1568.0, 0.22), (0.4, 1975.5, 0.32), (0.4, 2349.3, 0.18)):
        q = t_(d - at)
        place(x, bell(q, f, 3.8, a, ((1, 1), (2.0, 0.15))) * att(q, 0.003), at)
    for k in range(7):
        q = t_(0.28)
        place(x, tone((3136.0, 3951.1, 4698.6)[k % 3], q) * np.exp(-q * 18) * att(q, 0.003) * fade_out(q, 0.1) * 0.07, 0.5 + 0.09 * k)
    return x * tail(t, 0.6)


def warm(d=1.5):
    """따뜻한 울림: 포근한 화음 위로 부드러운 세 음"""
    t = t_(d)
    x = sum(a * tone(f * (1 + 0.0015 * np.sin(2 * np.pi * 4 * t)), t) for f, a in ((293.66, 0.26), (369.99, 0.22), (440.0, 0.22), (587.33, 0.13))) * bump(t, 0, d, 0.9)
    for at, f in ((0.08, 1174.7), (0.28, 1480.0), (0.5, 1318.5)):
        q = t_(d - at)
        place(x, bell(q, f, 4, 0.27, ((1, 1), (2.0, 0.14))) * att(q, 0.006), at)
    return x * tail(t, 0.6)


def truth(d=1.5):
    """깨달음: 부드러운 현이 열리고 0.45초에 맑은 한 음, 이어 낮은 답"""
    t = t_(d)
    v = 1 + 0.003 * np.sin(2 * np.pi * 5 * t) * np.clip(t / 0.5, 0, 1)
    x = sum(a * lp(soft_saw(f * v, t, 8), 26) for f, a in ((246.94, 0.2), (369.99, 0.15), (493.88 * 1.002, 0.1))) * bump(t, 0, d, 0.9)
    for at, f, a in ((0.45, 1108.7, 0.5), (0.7, 739.99, 0.3)):
        q = t_(d - at)
        place(x, bell(q, f, 3.4, a, ((1, 1), (2.0, 0.2), (3.0, 0.06))) * att(q, 0.003), at)
    return x * tail(t, 0.6)


def heart(d=2.0):
    """심장: 쿵쿵, 쿵쿵 (1초 간격)"""
    x = zeros(d)
    for at, f, a in ((0.03, 78, 1.0), (0.29, 90, 0.7), (1.03, 78, 1.0), (1.29, 90, 0.7)):
        q = t_(0.36)
        s = drive(thud(q, f, 70, 12, 26), 3.2) * 0.45 + tone(f * 4.4 * (1 + 0.4 * np.exp(-q * 40)), q) * np.exp(-q * 20) * 0.42 + norm(bp(noise(q), 50, 18)) * np.exp(-q * 45) * 0.2
        place(x, s * att(q, 0.005) * fade_out(q, 0.16) * a, at)
    return x * tail(t_(d), 0.2)


# ---------------------------------------------------------------- 집과 식탁

def door(d=0.8):
    """문 열림: 0.03초 손잡이 달칵, 짧은 끼익, 0.55초에 벽에 톡"""
    x = zeros(d)
    q = t_(0.12)
    place(x, (sum(g * np.sin(2 * np.pi * f * q) for f, g in ((870, 0.35), (1490, 0.24), (2230, 0.12))) * np.exp(-q * 58) + wood(q, 420, 60, 0.4)) * att(q, 0.001) * fade_out(q, 0.05), 0.03)
    place(x, groan(0.38, 170, 250, 0.42), 0.14)
    place(x, scrape(0.4, 700, 0.12, 0.8), 0.13)
    q = t_(0.24)
    return place(x, (wood(q, 255, 28, 0.75) + thud(q, 120, 80, 24, 36) * 0.35) * att(q, 0.002) * fade_out(q, 0.12), 0.55)


def clink(L, f, a=1.0, dec=17):
    """그릇이 닿는 소리: 사기그릇의 어긋난 배음"""
    q = t_(L)
    s = sum(g * np.sin(2 * np.pi * f * r * q) * np.exp(-q * dec * (1 + 0.6 * k)) for k, (r, g) in enumerate(((1, 0.6), (1.62, 0.34), (2.41, 0.2), (3.3, 0.08))))
    return (s + norm(bp(noise(q), 10, 3)) * np.exp(-q * 210) * 0.18) * att(q, 0.0012) * fade_out(q, L * 0.5) * a


def plate(d=0.5):
    """그릇 달그락: 0.02초에 놓이고 두 번 더 흔들림"""
    x = zeros(d)
    q = t_(0.16)
    place(x, (wood(q, 330, 40, 0.45) + thud(q, 150, 70, 32, 40) * 0.2) * att(q, 0.0015) * fade_out(q, 0.07), 0.02)
    for at, f, a in ((0.02, 1480, 0.8), (0.12, 1720, 0.5), (0.2, 1510, 0.34)):
        place(x, clink(min(0.28, d - at), f, a), at)
    return x


def party(d=3.0):
    """식탁이 북적: 그릇과 숟가락 소리가 흩어지고 작은 종 네 음이 흥겹게 (말소리 없음)"""
    x = zeros(d)
    for at, f, a in ((0.04, 1450, 0.4), (0.33, 1820, 0.26), (0.62, 1390, 0.34), (0.8, 2050, 0.2), (1.08, 1620, 0.36), (1.42, 1900, 0.24), (1.6, 1480, 0.3), (1.95, 1740, 0.32), (2.2, 2100, 0.18), (2.42, 1560, 0.26)):
        place(x, clink(min(0.35, d - at), f, a, 15), at)
    for at in (0.2, 0.95, 1.75, 2.3):
        q = t_(0.18)
        place(x, wood(q, rs.uniform(300, 420), 36, 0.3) * fade_out(q, 0.08), at)
    for at, f in ((0.1, 1046.5), (0.5, 1318.5), (0.9, 1568.0), (1.3, 1318.5), (1.7, 1760.0), (2.1, 2093.0)):
        q = t_(min(0.9, d - at))
        place(x, bell(q, f, 5, 0.32, ((1, 1), (2.0, 0.2), (3.0, 0.06))) * att(q, 0.003) * fade_out(q, 0.3), at)
    t = t_(d)
    return x * tail(t, 0.4)


# ---------------------------------------------------------------- 전환

def whoosh(d=0.6):
    """장면 전환 휙"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.48, 0, 1) ** 1.8 * np.clip((1 - u) / 0.52, 0, 1) ** 1.4
    return (sweep(t, 480 * 2 ** (2.3 * bump(t, 0, d)), 0.7) + 0.25 * sweep(t, 280 + 230 * u, 0.5)) * env


def comic(d=0.4):
    """익살 뽁뾰: 낮은 음 하나, 높은 음 하나"""
    x = zeros(d)
    for at, f0, a in ((0.0, 340, 0.85), (0.14, 620, 1.0)):
        q = t_(min(0.25, d - at))
        f = f0 * 2 ** (0.9 * np.clip(q / 0.06, 0, 1) ** 0.8)
        place(x, (tone(f, q) + 0.22 * tone(2 * f, q)) * att(q, 0.004) * np.exp(-q * 14) * fade_out(q, 0.1) * a, at)
    return x


def sting(d=1.0):
    """반전 띵: 맑은 두 음이 겹쳐 멈칫, 아래에 낮은 쿵"""
    t = t_(d)
    x = bell(t, 987.77, 4, 0.5, ((1, 1), (2.0, 0.26), (3.01, 0.1))) * att(t, 0.0015)
    q = t_(d - 0.12)
    place(x, bell(q, 1480.0, 4.2, 0.4, ((1, 1), (2.0, 0.2))) * att(q, 0.0015), 0.12)
    x += drive(thud(t, 98, 70, 6, 20), 1.9) * att(t, 0.004) * 0.32
    return x * tail(t, 0.45)


# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
LOOP = "이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"
ITEMS = (
    ("yg_broth", broth, 0.42, 4.0, None, "국물 폭포 보글보글. " + LOOP),
    ("yg_lava", lava, 0.45, 4.0, None, "고추 화산 용암. " + LOOP),
    ("yg_wind", wind_field, 0.42, 4.0, None, "들판 바람. " + LOOP),
    ("yg_fire", fire, 0.42, 4.0, None, "화덕 불. " + LOOP),
    ("yg_growl", growl, 0.65, 2.5, 0.16, "크르르르. yg_tummy 와 높낮이·떨림이 같음"),
    ("yg_tummy", tummy, 0.55, 2.0, 0.05, "괴물 배 꼬르르륵. yg_growl 의 정체"),
    ("yg_tummy_s", tummy_s, 0.48, 1.2, 0.04, "무진의 작은 꼬르륵"),
    ("yg_quake", quake, 0.6, 2.0, 0.15, "땅이 흔들리고 돌이 구름"),
    ("yg_wake", wake, 0.62, 2.0, 1.1, "산이 깨어남. 1.1초에 쿠웅"),
    ("yg_eye", eye, 0.55, 0.6, 0.1, "눈 번쩍. 0.1초"),
    ("yg_cannon", cannon, 0.62, 0.8, 0.03, "황금 국자 대포 뻥"),
    ("yg_snort", snort, 0.58, 1.5, 0.55, "콧김. 0초부터 들이켜고 0.55초에 뿜음"),
    ("yg_blow", blow, 0.5, 1.2, 0.08, "멀리 날아감 휘익. 1.02초에 작은 반짝"),
    ("yg_chop", chop, 0.52, 0.4, 0.09, "버섯 밑동 싹둑"),
    ("yg_pick", pick, 0.48, 0.3, 0.05, "고추·열매 따기 톡"),
    ("yg_step_grass", step_grass, 0.42, 2.0, 0.03, "풀밭 발소리(0.48초 간격 4걸음)"),
    ("yg_run_grass", run_grass, 0.48, 2.0, 0.02, "풀밭 뛰기(0.2초 간격 9걸음)"),
    ("yg_mon_run", mon_run, 0.6, 2.0, 0.02, "괴물 통통 달리기(0.25초 간격 8걸음). 2초마다 놓으면 이어짐"),
    ("yg_split", split, 0.48, 0.4, 0.1, "반으로 쪼갬. 0.1초에 톡"),
    ("yg_bite", bite, 0.48, 0.4, 0.04, "한 입 아삭"),
    ("yg_chew", chew, 0.42, 1.0, 0.05, "오물오물(0.24초 간격 네 번)"),
    ("yg_tear", tear, 0.42, 0.6, 0.05, "눈물방울 똑"),
    ("yg_bloom", bloom, 0.52, 2.5, 0.05, "꽃이 차례로 핌(0.05초부터 0.19초마다 아홉 번), 1.8초에 활짝"),
    ("yg_gold", gold, 0.5, 1.5, 0.4, "열매 빛남. 0.4초에 가장 환함"),
    ("yg_door", door, 0.48, 0.8, 0.03, "문 열림. 0.03초 달칵, 0.55초에 벽에 톡"),
    ("yg_plate", plate, 0.42, 0.5, 0.02, "그릇 달그락"),
    ("yg_party", party, 0.48, 3.0, 0.04, "북적이는 식탁, 그릇과 종소리(말소리 없음)"),
    ("yg_warm", warm, 0.48, 1.5, 0.08, "따뜻한 울림"),
    ("yg_truth", truth, 0.48, 1.5, 0.45, "깨달음. 0.45초에 맑은 음"),
    ("yg_heart", heart, 0.55, 2.0, 0.03, "심장 쿵쿵(1초 간격 두 번). 2초마다 놓으면 이어짐"),
    ("yg_whoosh", whoosh, 0.45, 0.6, 0.29, "장면 전환 휙(0.29초 부근이 가장 큼)"),
    ("yg_comic", comic, 0.45, 0.4, 0.0, "익살 뽁뾰(0·0.14초 두 번)"),
    ("yg_sting", sting, 0.52, 1.0, 0.0, "반전 띵(0.12초에 둘째 음)"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(2900 + i)
        base.rs.seed(2900 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("yg sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
