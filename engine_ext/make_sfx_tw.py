"""19편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 녹음 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

tw_spear(창 솟음 챙), tw_slime_hop(말랑 통통), tw_death(죽을 때 게임식 하강음), tw_respawn(1층 부활 반짝 상승음),
tw_levelup(레벨 업 화음), tw_counter_tick(숫자 째깍), tw_golem_step(쿵 발소리), tw_golem_punch(쇠주먹 내려침 쾅),
tw_fire_burst(불기둥 화르륵), tw_stone_crack(약점 돌 깨짐), tw_crumble(골렘 무너짐 우르르 2초), tw_door_rumble(큰 돌문 열림 3초),
tw_crystal_hum(수정 웅웅 3초 반복용), tw_crystal_shatter(수정 깨짐), tw_light_flow(빛 쏟아짐 쉬익 2초), tw_sword_hit(검 쇠 부딪힘),
tw_wind_top(꼭대기 바람 3초 반복용), tw_sting(반전 띵), tw_door_kick(문 박차고 들어감 쾅)
    python make_sfx_tw.py <out_root>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_sfx import SR, save  # noqa: E402
from make_sfx_nj import edge, hp, lp, t_  # noqa: E402
from make_sfx_cv import att, bell, bp, place  # noqa: E402

rs = np.random.RandomState(19)
LOOPS = ("tw_crystal_hum", "tw_wind_top")


def fade_out(q, L=0.12):
    """조각 끝 부드러운 페이드 (툭 끊김 방지)"""
    return np.clip((q[-1] - q) / L, 0, 1) ** 2


def norm(x):
    return x / max(np.abs(x).max(), 1e-9)


def tone(f, q):
    """f 가 배열이면 위상 누적(미끄러지는 음)"""
    f = np.broadcast_to(f, q.shape)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def soft_square(f, q, k=6):
    """게임기 느낌 네모파, 날카로운 고역은 깎음 (홀수 배음 k 개)"""
    ph = 2 * np.pi * np.cumsum(np.broadcast_to(f, q.shape)) / SR
    return sum(np.sin((2 * i + 1) * ph) / (2 * i + 1) ** 1.3 for i in range(k))


def circ_noise(n, shape):
    """원형 FFT 노이즈 -> 끝과 처음이 이어짐 (반복용)"""
    B = np.fft.rfft(rs.randn(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    B *= shape(f)
    return np.fft.irfft(B, n)


def band(f, lo, hi, o=4):
    return (1 / np.sqrt(1 + (f / hi) ** (2 * o))) * (1 - 1 / np.sqrt(1 + (f / max(lo, 1)) ** (2 * o)))


def circ_env(t, d, k, phase=0.0):
    return 0.5 - 0.5 * np.cos(2 * np.pi * (k * t / d + phase))


def debris(x, t0, t1, cnt, amp=0.4, k=2, dec=3.0):
    """돌·쇠 부스러기 알갱이"""
    for _ in range(cnt):
        s = rs.uniform(t0, t1)
        q = t_(rs.uniform(0.006, 0.02))
        g = lp(rs.randn(len(q)), k) * np.exp(-q * rs.uniform(250, 600)) * rs.uniform(0.3, 1.0)
        place(x, g * amp * np.exp(-(s - t0) * dec), s)
    return x


def thud(q, f0=48, f1=110, dec=7.0, sweep=20):
    return tone(f0 + f1 * np.exp(-q * sweep), q) * np.exp(-q * dec)


# ---------------------------------------------------------------- 함정·몬스터

def spear(d=1.0):
    """창 솟음 챙: 땅 긁는 스윽 상승 + 창 3자루가 차례로 솟으며 쇠 챙 + 흙 튐"""
    x = np.zeros(int(d * SR))
    q = t_(0.16)
    up = bp(rs.randn(len(q)), 6, 2.2) * (q / 0.16) ** 2
    place(x, up * 0.5, 0.0)
    for k, (at, f) in enumerate(((0.14, 2650.0), (0.185, 2980.0), (0.225, 2420.0))):
        q = t_(d - at)
        ring = bell(q, f, 7.5, 1.0, ((1, 1), (1.41, 0.55), (2.23, 0.35), (2.96, 0.2), (4.07, 0.1)))
        clk = hp(rs.randn(len(q)), 2) * np.exp(-q * 380)
        body = tone(520 + 140 * np.exp(-q * 30), q) * np.exp(-q * 30)
        place(x, (ring * 0.32 + clk * 0.55 + body * 0.35) * att(q, 0.0005) * (1.0 - 0.15 * k), at)
    q = t_(0.25)
    place(x, lp(rs.randn(len(q)), 10) * np.exp(-q * 18) * 0.5, 0.14)
    debris(x, 0.16, 0.45, 10, 0.25, 3, 4.0)
    return x


def slime_hop(d=0.6):
    """말랑 통통: 납작 눌리는 뾱 + 튀어오르는 통 (위로 미끄러지는 둥근 음) + 젖은 찰박"""
    x = np.zeros(int(d * SR))
    q = t_(0.09)
    squish = lp(rs.randn(len(q)), 18) * np.sin(np.pi * q / 0.09) * 0.45
    place(x, squish, 0.0)
    q = t_(0.36)
    f = 150 + 260 * (1 - np.exp(-q * 14)) - 60 * q
    wob = 1 + 0.08 * np.sin(2 * np.pi * 18 * q) * np.exp(-q * 6)
    blob = (tone(f * wob, q) + 0.25 * tone(2 * f * wob, q)) * att(q, 0.006) * np.exp(-q * 9) * fade_out(q, 0.1)
    place(x, blob * 0.9, 0.05)
    q = t_(0.12)
    place(x, bp(rs.randn(len(q)), 14, 5) * np.exp(-q * 45) * 0.25, 0.06)
    return x


def fire_burst(d=1.7):
    """불기둥 화르륵: 훅 빨려드는 숨 + 솟는 불 포효(대역 노이즈) + 탁탁 불티"""
    t = t_(d)
    n = rs.randn(len(t))
    ign = np.zeros(len(t))
    q = t_(0.12)
    place(ign, lp(rs.randn(len(q)), 30) * np.exp(-q * 25) * 1.2 + tone(70 + 60 * np.exp(-q * 30), q) * np.exp(-q * 18) * 0.8, 0.0)
    env = att(t, 0.06) * np.clip((d - t) / 0.9, 0, 1) ** 1.5
    roar = lp(n, 12) * (0.8 + 0.2 * np.sin(2 * np.pi * 7 * t)) + bp(n, 5, 2.4) * 0.25 * np.exp(-t * 1.5)
    roar = norm(roar) * env
    cr = np.zeros(len(t))
    for _ in range(40):
        s = rs.uniform(0.05, d - 0.3)
        q = t_(0.006)
        place(cr, hp(rs.randn(len(q)), 3) * np.exp(-q * 700) * rs.uniform(0.2, 1.0) * np.exp(-s * 1.2), s)
    return roar * 0.85 + ign * 0.7 + cr * 0.5


# ---------------------------------------------------------------- 게임 시스템음

def death(d=1.5):
    """죽을 때 게임식 하강음: 네모파 4음 내림 + 끝에 미끄러지며 꺼짐 + 낮은 퐁"""
    x = np.zeros(int(d * SR))
    notes = (659.3, 523.3, 415.3, 329.6)
    for k, f in enumerate(notes):
        q = t_(0.13)
        place(x, soft_square(f, q) * att(q, 0.004) * np.exp(-q * 6) * 0.5, 0.11 * k)
    q = t_(0.85)
    f = 311.1 * np.exp(-q * 2.2)
    vib = 1 + 0.03 * np.sin(2 * np.pi * 9 * q)
    place(x, soft_square(f * vib, q, 4) * att(q, 0.004) * np.exp(-q * 3.2) * fade_out(q, 0.3) * 0.55, 0.45)
    q = t_(0.5)
    place(x, thud(q, 55, 70, 9, 15) * 0.6, 0.45)
    return lp(x, 3)


def respawn(d=1.6):
    """1층 부활 반짝 상승음: 빠른 위로 아르페지오(맑은 종) + 반짝 꼬리 + 슈웅 솟는 바람"""
    x = np.zeros(int(d * SR))
    q = t_(0.5)
    w = bp(rs.randn(len(q)), 8, 2.5) * (q / 0.5) ** 2 * 0.25
    place(x, w, 0.0)
    for k, f in enumerate((523.3, 659.3, 784.0, 1046.5, 1318.5, 1568.0)):
        q = t_(d - 0.06 * k - 0.05)
        place(x, bell(q, f, 3.5, 0.32, ((1, 1), (2.0, 0.25), (3.0, 0.08))) * att(q, 0.003), 0.05 + 0.06 * k)
    q = t_(1.1)
    sh = sum(np.sin(2 * np.pi * rs.uniform(3500, 7500) * q + rs.uniform(0, 6)) * np.exp(-q * rs.uniform(2.5, 5))
             * (0.5 + 0.5 * np.sin(2 * np.pi * rs.uniform(5, 11) * q)) for _ in range(10))
    place(x, sh * 0.025 * att(q, 0.05), 0.35)
    return x


def levelup(d=2.2):
    """레벨 업 화음: 밝은 장조 4음 올림 + 마지막 넓은 화음(종 + 부드러운 네모파) + 반짝 꼬리"""
    x = np.zeros(int(d * SR))
    for k, f in enumerate((392.0, 523.3, 659.3, 784.0)):
        q = t_(0.16)
        place(x, (soft_square(f, q, 3) * 0.35 + bell(q, f * 2, 6, 0.3)) * att(q, 0.003) * np.exp(-q * 4), 0.09 * k)
    at = 0.38
    q = t_(d - at)
    env = att(q, 0.01) * np.exp(-q * 1.6)
    for f in (523.3, 659.3, 784.0, 1046.5):
        place(x, (soft_square(f, q, 3) * 0.16 + tone(f * 1.002, q) * 0.1) * env, at)
        place(x, bell(q, f * 2, 2.2, 0.14) * att(q, 0.002), at)
    q = t_(1.5)
    sh = sum(np.sin(2 * np.pi * rs.uniform(4000, 8000) * q + rs.uniform(0, 6)) * np.exp(-q * rs.uniform(2, 4))
             * (0.5 + 0.5 * np.sin(2 * np.pi * rs.uniform(6, 12) * q)) for _ in range(10))
    place(x, sh * 0.02 * att(q, 0.05), at + 0.05)
    return lp(x, 2.2)


def counter_tick(d=0.14):
    """숫자 째깍 1회 (사망 횟수 올라갈 때): 짧은 나무+쇠 딸깍"""
    t = t_(d)
    clk = bp(rs.randn(len(t)), 3, 1.8) * np.exp(-t * 600)
    pip = tone(1850.0, t) * np.exp(-t * 70) * 0.5 + tone(3700.0, t) * np.exp(-t * 120) * 0.15
    return (clk * 0.6 + pip) * att(t, 0.0004)


def sting(d=2.8):
    """반전 띵: 거꾸로 빨려드는 숨 + 깊은 쿵 + 어긋난 종 셋(단2도 충돌) + 낮게 남는 울림"""
    x = np.zeros(int(d * SR))
    q = t_(0.45)
    place(x, bp(rs.randn(len(q)), 12, 3.2) * (q / 0.45) ** 3 * 0.35, 0.0)
    q = t_(1.8)
    place(x, lp(thud(q, 40, 80, 3.0, 16) * att(q, 0.003), 20), 0.45)
    for k, f in enumerate((740.0, 784.0, 1108.7)):
        q = t_(d - 0.47)
        place(x, bell(q, f, 1.6, 0.28) * att(q, 0.002), 0.45 + 0.015 * k)
    q = t_(d - 0.5)
    place(x, tone(110.0, q) * att(q, 0.1) * np.exp(-q * 1.2) * 0.2, 0.5)
    return x


# ---------------------------------------------------------------- 골렘·보스

def golem_step(d=1.3):
    """강철 골렘 쿵 발소리: 땅 울리는 깊은 쿵 + 쇠 몸통 덜컹 + 바닥 돌 부스러기"""
    t = t_(d)
    x = thud(t, 34, 90, 4.5, 14) * 1.3 * att(t, 0.003)
    x = x + lp(rs.randn(len(t)), 25) * np.exp(-t * 9) * 0.9
    q = t_(0.8)
    clank = bell(q, 410, 7, 1.0, ((1, 1), (1.37, 0.6), (2.11, 0.35), (2.85, 0.2))) * att(q, 0.001)
    place(x, clank * 0.22, 0.02)
    debris(x, 0.03, 0.6, 16, 0.25, 4, 3.5)
    return x


def golem_punch(d=2.0):
    """쇠주먹 내려침 쾅: 무거운 휘익 + 거대한 충격 + 쇠 울림 + 돌 튐"""
    x = np.zeros(int(d * SR))
    q = t_(0.35)
    sw = lp(rs.randn(len(q)), 14) * (q / 0.35) ** 2.5
    place(x, norm(sw) * 0.45, 0.0)
    at = 0.33
    q = t_(d - at)
    hit = thud(q, 30, 120, 3.5, 22) * 1.4 + lp(rs.randn(len(q)), 6) * np.exp(-q * 14) * 1.0 + hp(rs.randn(len(q)), 3) * np.exp(-q * 60) * 0.5
    ring = bell(q, 280, 3.5, 1.0, ((1, 1), (1.43, 0.7), (2.27, 0.45), (3.1, 0.25), (4.3, 0.12)))
    place(x, (hit + ring * 0.2) * att(q, 0.001), at)
    debris(x, at + 0.02, at + 0.9, 30, 0.35, 3, 2.5)
    return x


def stone_crack(d=1.2):
    """약점 돌 깨짐: 쩍 갈라지는 날카로운 금 + 푸른 돌의 유리 같은 울림 + 부스러기"""
    x = np.zeros(int(d * SR))
    for k, at in enumerate((0.0, 0.05, 0.085, 0.11)):
        q = t_(0.05)
        place(x, hp(rs.randn(len(q)), 2.5) * np.exp(-q * 160) * (1.0 - 0.15 * k), at)
    q = t_(0.3)
    place(x, lp(rs.randn(len(q)), 8) * np.exp(-q * 22) * 0.8 + thud(q, 80, 120, 18, 30) * 0.5, 0.1)
    q = t_(d - 0.1)
    place(x, bell(q, 1760, 4.5, 0.22, ((1, 1), (1.51, 0.5), (2.39, 0.3))) * att(q, 0.002), 0.1)
    debris(x, 0.12, 0.8, 18, 0.3, 2, 3.0)
    return x


def crumble(d=2.0):
    """골렘 무너짐 우르르 2초: 쇠판이 차례로 떨어지는 쿵·덜컹 + 굴러가는 돌 + 낮은 우르릉"""
    t = t_(d)
    rumble = lp(rs.randn(len(t)), 40) * att(t, 0.08) * np.clip((d - t) / 0.7, 0, 1)
    x = norm(rumble) * 0.55
    for k, at in enumerate((0.0, 0.22, 0.4, 0.55, 0.78, 0.95, 1.18)):
        q = t_(d - at)
        a = rs.uniform(0.5, 1.0) * (1 - 0.06 * k)
        hit = thud(q, rs.uniform(38, 60), 90, 8, 22) * 0.9 + lp(rs.randn(len(q)), 6) * np.exp(-q * 20) * 0.5
        clank = bell(q, rs.uniform(260, 520), 9, 1.0, ((1, 1), (1.39, 0.6), (2.2, 0.35))) * 0.18
        place(x, (hit + clank) * a * att(q, 0.001), at)
    debris(x, 0.0, 1.6, 70, 0.3, 3, 0.9)
    return x


def door_rumble(d=3.0):
    """큰 돌문 열림 3초: 돌이 갈리는 낮은 그르릉 + 끽끽 마찰 + 먼지 쏴 + 끝에 쿵 멈춤"""
    t = t_(d)
    n = rs.randn(len(t))
    env = att(t, 0.4) * np.clip((2.55 - t) / 0.25, 0, 1)
    grind = lp(n, 30) * (0.7 + 0.3 * np.sin(2 * np.pi * 3.3 * t) * lp(rs.randn(len(t)), 2000) * 40)
    grind = norm(grind) * env
    f0 = 26 + 6 * np.sin(2 * np.pi * 0.7 * t)
    pulses = (np.mod(np.cumsum(f0) / SR, 1.0) < 0.12).astype(float)
    scrape = bp(pulses * rs.uniform(0.5, 1, len(t)), 12, 4)
    scrape = norm(scrape) * env * 0.35
    dust = bp(n, 6, 2.5) * env * 0.08
    sub = tone(32.0, t) * env * 0.35
    x = grind * 0.8 + scrape + norm(dust) * 0.12 + sub
    q = t_(d - 2.5)
    place(x, thud(q, 36, 70, 6, 15) * att(q, 0.003) * 0.9 + lp(rs.randn(len(q)), 12) * np.exp(-q * 14) * 0.5, 2.5)
    debris(x, 2.5, 2.85, 8, 0.2, 3, 4)
    return x


def door_kick(d=1.0):
    """문 박차고 들어감 쾅: 발 차기 퍽 + 문짝이 벽에 부딪는 큰 쾅 + 쇠 경첩 덜컹"""
    x = np.zeros(int(d * SR))
    q = t_(0.1)
    place(x, lp(rs.randn(len(q)), 6) * np.exp(-q * 60) * 0.6, 0.0)
    at = 0.07
    q = t_(d - at)
    bang = thud(q, 60, 110, 9, 28) * 1.1 + bp(rs.randn(len(q)), 4, 1.8) * np.exp(-q * 35) * 0.8
    wood = sum(tone(fr, q) * np.exp(-q * dc) * a for fr, dc, a in ((180, 18, 0.4), (330, 25, 0.25), (520, 35, 0.15)))
    place(x, (bang + wood) * att(q, 0.0008), at)
    q = t_(0.4)
    place(x, bell(q, 1250, 14, 0.25, ((1, 1), (1.6, 0.5))) * att(q, 0.001), 0.16)
    debris(x, 0.1, 0.5, 8, 0.2, 2, 5)
    return x


def sword_hit(d=1.0):
    """검 쇠 부딪힘: 날카로운 챙 (비조화 쇠 배음) + 짧은 긁힘"""
    t = t_(d)
    ring = bell(t, 2210, 4.2, 1.0, ((1, 1), (1.33, 0.7), (1.87, 0.5), (2.71, 0.35), (3.62, 0.2), (4.9, 0.1)))
    ring2 = bell(t, 2210 * 1.006, 4.2, 0.35, ((1, 1), (1.87, 0.4)))
    clk = hp(rs.randn(len(t)), 2) * np.exp(-t * 300)
    body = tone(700 + 300 * np.exp(-t * 40), t) * np.exp(-t * 25) * 0.3
    x = (ring * 0.4 + ring2 * 0.4 + clk * 0.8 + body) * att(t, 0.0004)
    q = t_(0.16)
    place(x, bp(rs.randn(len(q)), 3, 1.6) * np.sin(np.pi * q / 0.16) * 0.12, 0.03)
    return x


# ---------------------------------------------------------------- 수정·빛

def crystal_hum(d=3.0):
    """수정 웅웅 3초 반복용: 낮은 화음(주기가 3초에 딱 맞는 주파수) + 원형 맥놀이 + 은은한 고역 숨"""
    n = int(d * SR)
    t = t_(d)
    x = np.zeros(n)
    # 모든 주파수와 흔들림을 1/3 Hz 의 정수배로 -> 끝과 처음이 이어짐
    for f, a in ((110.0, 1.0), (165.0, 0.55), (220.0 + 1 / 3, 0.4), (330.0, 0.22), (440.0 - 1 / 3, 0.12)):
        x += a * np.sin(2 * np.pi * f * t + rs.uniform(0, 6))
    swell = 0.75 + 0.25 * circ_env(t, d, 1, 0.2)
    shimmer = circ_noise(n, lambda f: np.exp(-((f - 2600) / 500) ** 2) + 0.5 * np.exp(-((f - 3900) / 600) ** 2))
    x = norm(x) * swell + norm(shimmer) * 0.06 * (0.6 + 0.4 * circ_env(t, d, 2, 0.6))
    return x


def crystal_shatter(d=1.8):
    """수정 깨짐: 쨍 하는 큰 금 + 쏟아지는 유리 조각 딸랑 + 낮은 쿵"""
    x = np.zeros(int(d * SR))
    q = t_(0.4)
    place(x, hp(rs.randn(len(q)), 2) * np.exp(-q * 45) * 0.9 + thud(q, 70, 90, 12, 25) * 0.6, 0.0)
    q = t_(d)
    place(x, bell(q, 1975.5, 3.0, 0.3, ((1, 1), (1.48, 0.6), (2.29, 0.4), (3.3, 0.2))) * att(q, 0.001), 0.0)
    for _ in range(55):
        s = rs.uniform(0.03, 1.1) ** 1.3
        q = t_(rs.uniform(0.15, 0.5))
        f = rs.uniform(2400, 7200)
        a = rs.uniform(0.08, 0.3) * np.exp(-s * 1.8)
        place(x, bell(q, f, rs.uniform(12, 25), a, ((1, 1), (1.7, 0.4))) * att(q, 0.0005), s)
    return x


def light_flow(d=2.0):
    """빛 쏟아짐 쉬익 2초: 밝게 열리는 쉬이 노이즈(대역이 위로 열림) + 맑은 화음 번짐 + 반짝임"""
    t = t_(d)
    n = rs.randn(len(t))
    u = t / d
    lo, hi = bp(n, 20, 5), bp(n, 5, 1.8)
    m = np.clip(u * 1.4, 0, 1)
    env = att(t, 0.25) * np.clip((d - t) / 0.6, 0, 1)
    w = (norm(lo) * (1 - m) + norm(hi) * m * 0.6) * env * 0.5
    pad = sum(tone(f * (1 + 0.003 * np.sin(2 * np.pi * 0.7 * t + k)), t) for k, f in enumerate((587.3, 880.0, 1174.7, 1760.0)))
    pad = pad / 4 * env * 0.3
    sh = sum(np.sin(2 * np.pi * rs.uniform(3500, 8000) * t + rs.uniform(0, 6)) * (0.5 + 0.5 * np.sin(2 * np.pi * rs.uniform(5, 12) * t))
             for _ in range(12)) / 12 * env * 0.18
    return w + pad + sh


def wind_top(d=3.0):
    """구름 위 꼭대기 바람 3초 반복용: 높고 넓은 쉬이 + 원형 세기 변화 + 옅은 휘파람 (풀 소리 없음)"""
    n = int(d * SR)
    t = t_(d)
    base = circ_noise(n, lambda f: band(f, 90, 1300, 2))
    air = circ_noise(n, lambda f: band(f, 1200, 4500, 2))
    whistle = circ_noise(n, lambda f: np.exp(-((f - 760) / 60) ** 2) + 0.5 * np.exp(-((f - 1140) / 60) ** 2))
    gust = 0.5 + 0.5 * circ_env(t, d, 1, 0.3) * (0.75 + 0.25 * circ_env(t, d, 2, 0.1))
    x = norm(base) * gust + norm(air) * gust ** 2 * 0.25 + norm(whistle) * gust ** 3 * 0.12
    return x


ITEMS = (
    ("tw_spear", spear, 0.5, "바닥에서 창 3자루 솟음 챙"),
    ("tw_slime_hop", slime_hop, 0.45, "슬라임 말랑 통통 1번"),
    ("tw_death", death, 0.45, "시우가 죽을 때 게임식 하강음(네모파 4음 내림 + 꺼짐)"),
    ("tw_respawn", respawn, 0.45, "1층 부활 반짝 상승음"),
    ("tw_levelup", levelup, 0.5, "레벨 업 화음(장조 올림 + 넓은 화음)"),
    ("tw_counter_tick", counter_tick, 0.4, "사망 숫자 올라갈 때 째깍 1회(여러 번 겹쳐 써도 됨)"),
    ("tw_golem_step", golem_step, 0.6, "강철 골렘 쿵 발소리 1회"),
    ("tw_golem_punch", golem_punch, 0.65, "골렘 쇠주먹 내려침 쾅(앞 0.33초 휘익 후 충격)"),
    ("tw_fire_burst", fire_burst, 0.55, "불기둥 화르륵 솟음"),
    ("tw_stone_crack", stone_crack, 0.55, "푸른 약점 돌 깨짐"),
    ("tw_crumble", crumble, 0.6, "골렘 무너짐 우르르 2초"),
    ("tw_door_rumble", door_rumble, 0.6, "100층 큰 돌문 열림 3초(2.5초에 쿵 멈춤)"),
    ("tw_crystal_hum", crystal_hum, 0.35, "심장 수정 웅웅, 3초 이어 붙여 반복 가능"),
    ("tw_crystal_shatter", crystal_shatter, 0.55, "심장 수정 깨짐 + 조각 쏟아짐"),
    ("tw_light_flow", light_flow, 0.45, "빛 쏟아짐 쉬익 2초"),
    ("tw_sword_hit", sword_hit, 0.5, "검 쇠 부딪힘 챙"),
    ("tw_wind_top", wind_top, 0.3, "구름 위 꼭대기 바람, 3초 이어 붙여 반복 가능"),
    ("tw_sting", sting, 0.55, "반전 띵(빨려듦 + 쿵 + 어긋난 종)"),
    ("tw_door_kick", door_kick, 0.6, "문 박차고 들어감 쾅"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for name, fn, pk, _ in ITEMS:
        x = np.asarray(fn(), dtype=np.float64)
        x = x - x.mean()
        x = edge(x) if name not in LOOPS else x  # 반복용은 페이드 없이 원형 이음
        save(os.path.join(out, name + ".wav"), x, pk)
    print("tw sfx ok")


if __name__ == "__main__":
    main()
