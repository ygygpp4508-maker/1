"""35편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

접속을 끊을 수 없는 게임: lg_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_lg.py <out_root>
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


# ---------------------------------------------------------------- 배경 (4초 반복)

def city(d=4.0):
    """먼 네온 도시: 낮은 전기 웅 + 네온 지직 + 멀리 지나가는 차 바람"""
    t = t_(d)
    p = 2 * np.pi * t / (d - 0.5)
    x = sum(a * np.sin(2 * np.pi * cyc(f, d) * t) for f, a in ((110, 0.2), (165.2, 0.13), (220.6, 0.12), (330.9, 0.07), (441, 0.04))) * (0.85 + 0.15 * np.sin(p))
    x += norm(bp(soft_saw(cyc(120, d), t, 24), 22, 7)) * 0.05 * (0.6 + 0.4 * flutter(t, 1200))
    x += wind(t, d, 460, 0.7, 0.6, 1) * 0.2 + wind(t, d, 1500, 0.4, 0.7, 2) * 0.04
    return x * swell(t, d)


def rain(d=4.0):
    """부드러운 비: 고운 빗소리 + 처마에서 톡톡"""
    t = t_(d)
    x = norm(bp(noise(t), 14, 4)) * 0.2 + norm(bp(noise(t), 40, 12)) * 0.16 + norm(lp(noise(t), 60)) * 0.06
    grains(x, 0.0, d - 0.03, 420, 0.12, 9, 2.6, 0.003, 0.01)
    for _ in range(16):
        place(x, drop(rs.uniform(700, 1500), 0.12) * rs.uniform(0.06, 0.2), rs.uniform(0.1, d - 0.3))
    return x * swell(t, d)


def train(d=4.0):
    """달리는 열차 지붕: 세찬 바람 + 매끈한 모터 웅 + 이음매 두둑(0.875초마다)"""
    t = t_(d)
    x = wind(t, d, 780, 0.35, 0.9, 1) * 0.3 + norm(lp(noise(t), 40)) * 0.2
    x += norm(bp(soft_saw(cyc(174, d), t, 14), 46, 14)) * 0.14 + np.sin(2 * np.pi * cyc(523, d) * t) * 0.03
    for k in range(4):
        for off, a in ((0.0, 1.0), (0.13, 0.75)):
            at = 0.55 + 0.875 * k + off
            q = t_(0.18)
            place(x, (drive(thud(q, 112, 70, 24, 36), 2) * 0.32 + wood(q, 310, 40, 0.24)) * att(q, 0.003) * fade_out(q, 0.08) * a, at)
    return x * swell(t, d)


def morning(d=4.0):
    """아침: 잔잔한 파도 한 번 + 작은 새 두 마리"""
    t = t_(d)
    p = 2 * np.pi * t / (d - 0.5)
    e = (0.5 - 0.5 * np.cos(p - 0.5 * np.sin(p))) ** 1.5
    x = sweep(t, 460 * 2 ** (1.4 * e), 1.1) * (0.1 + 0.3 * e) + norm(lp(noise(t), 70)) * 0.05
    for at, n, a in ((0.45, ((0, 3000, 3700, 0.09), (0.13, 3500, 2900, 0.11)), 0.3), (1.35, tuple((0.09 * k, 4200, 3700, 0.055) for k in range(4)), 0.18), (2.65, ((0, 2800, 3400, 0.1), (0.15, 3400, 3000, 0.09), (0.29, 3000, 3800, 0.12)), 0.27)):
        chirp(x, at, n, a)
    return x * swell(t, d)


# ---------------------------------------------------------------- 게임과 버튼

def hum(d=1.5):
    """신비: 유리 같은 신스가 번지고 0.3초부터 두 음"""
    t = t_(d)
    x = chord(t, d, ((207.65, 0.24), (311.13, 0.18), (466.16, 0.12), (698.46, 0.07)))
    return chimes(x, d, ((0.3, 1396.9, 0.24), (0.62, 2077.0, 0.16)), 3.2, 0.02) * tail(t, 0.6)


def off(d=0.6):
    """헤드셋 벗기: 사락 들어 0.2초에 폭 빠지고, 0.4초에 톡 내려놓음"""
    x = zeros(d)
    place(x, scrape(0.2, 1100, 0.4, 0.8), 0.0)
    q = t_(0.2)
    place(x, (tone(420 * np.exp(-q * 9) + 160, q) * np.exp(-q * 26) * 0.6 + norm(bp(noise(q), 26, 8)) * np.exp(-q * 45) * 0.3) * att(q, 0.003) * fade_out(q, 0.1), 0.2)
    q = t_(0.18)
    return place(x, (wood(q, 520, 48, 0.5) + thud(q, 160, 60, 34, 40) * 0.22) * att(q, 0.002) * fade_out(q, 0.08), 0.4)


def menu(d=0.4):
    """메뉴 삑: 둥근 두 음 (0.02, 0.1초)"""
    x = place(zeros(d), beep(1046.5, 0.08, 0.6), 0.02)
    place(x, beep(1396.9, 0.2, 0.6) * np.exp(-t_(0.2) * 14), 0.1)
    return x


def press(d=0.5):
    """버튼 꾹: 0.03초에 말랑하게 눌리고 0.2초에 딸깍 올라옴"""
    x = zeros(d)
    q = t_(0.18)
    place(x, (thud(q, 150, 130, 24, 40) * 0.5 + tone(330 * np.exp(-q * 8) + 120, q) * np.exp(-q * 22) * 0.35 + wood(q, 700, 70, 0.4)) * att(q, 0.002) * fade_out(q, 0.08), 0.03)
    q = t_(0.2)
    return place(x, (wood(q, 1050, 60, 0.45) + bell(q, 1568.0, 22, 0.2, ((1, 1),))) * att(q, 0.002) * fade_out(q, 0.1), 0.2)


def deny(d=0.8):
    """접속 끊기 거절: 낮은 두 음 뚜 뚜우 (0.02, 0.24초)"""
    x = zeros(d)
    for at, f, L in ((0.02, 233.08, 0.17), (0.24, 174.61, 0.46)):
        q = t_(L)
        place(x, (synth(f, L, 0.7) + beep(f * 2, L, 0.22)) * att(q, 0.01) * np.clip((L - q) / (L * 0.45), 0, 1), at)
    return x * tail(t_(d), 0.1)


def quest(d=0.9):
    """퀘스트 뜸: 또로롱 (0.02, 0.12, 0.22초), 0.36초에 맑게 열림"""
    x = zeros(d)
    for at, f in ((0.02, 739.99), (0.12, 987.77), (0.22, 1108.7)):
        place(x, beep(f, 0.12, 0.45) * np.exp(-t_(0.12) * 9), at)
    return chimes(x, d, ((0.36, 1480.0, 0.42), (0.37, 1975.5, 0.26), (0.46, 2960.0, 0.12)), 5.5, 0.003) * tail(t_(d), 0.35)


def win(d=1.2):
    """이겼다: 직접 지은 짧은 전자 팡파르 네 음, 0.44초에 활짝"""
    x = zeros(d)
    for at, f, L in ((0.02, 659.26, 0.11), (0.15, 830.61, 0.11), (0.28, 739.99, 0.12)):
        place(x, synth(f, L, 0.6) * att(t_(L), 0.005) * fade_out(t_(L), 0.04) + beep(f * 2, L, 0.18), at)
    q = t_(0.72)
    for f, a in ((987.77, 0.5), (659.26, 0.35), (1318.5, 0.25)):
        place(x, synth(f, 0.72, a) * att(q, 0.006) * np.exp(-q * 3.6) * fade_out(q, 0.3), 0.44)
    return chimes(x, d, ((0.48, 2637.0, 0.16), (0.56, 3322.4, 0.12), (0.64, 3951.1, 0.08)), 7, 0.002) * tail(t_(d), 0.3)


def dash(d=0.6):
    """달리기 획: 0.22초에 슝 지나감 + 전자 꼬리"""
    t = t_(d)
    env = np.where(t < 0.22, np.clip(t / 0.22, 0, 1) ** 2, np.exp(-(t - 0.22) * 9))
    k = 1 / (1 + np.exp((t - 0.22) * 34))
    x = sweep(t, 650 + 2100 * k, 0.7) * env * 0.8
    return (x + tone(500 + 700 * k, t) * env * 0.16) * tail(t, 0.2)


def claw(d=1.0):
    """인형 와르르: 폭신한 인형들이 쏟아짐 (0.05~0.75초), 작은 방울 하나"""
    x = zeros(d)
    for k in range(13):
        q = t_(0.17)
        f = rs.uniform(150, 260)
        at = 0.05 + 0.7 * (k / 12) ** 1.15 + rs.uniform(-0.015, 0.015)
        s = thud(q, f, 90, 26, 40) * 0.4 + norm(bp(noise(q), 34, 9)) * np.exp(-q * 45) * 0.4 + tone(f * 3.2 * (1 + 0.5 * np.clip(q / 0.05, 0, 1)), q) * np.exp(-q * 32) * 0.2
        place(x, s * att(q, 0.004) * fade_out(q, 0.08) * rs.uniform(0.5, 1), max(0.0, at))
    q = t_(0.3)
    place(x, bell(q, 2489.0, 14, 0.16, ((1, 1), (1.5, 0.4))) * att(q, 0.002) * fade_out(q, 0.15), 0.62)
    return x * tail(t_(d), 0.15)


def ting(d=0.6):
    """반짝: 0.02초에 높고 맑은 두 음"""
    return chimes(zeros(d), d, ((0.02, 2217.5, 0.42), (0.08, 3322.4, 0.26)), 8, 0.002) * tail(t_(d), 0.3)


# ---------------------------------------------------------------- 골목의 단서

def comic(d=0.4):
    """익살 삐요: 전자음이 한 번 꺾임"""
    t = t_(d)
    f = 720 * 2 ** (-0.6 * np.clip(t / 0.12, 0, 1) + 1.0 * np.clip((t - 0.14) / 0.1, 0, 1))
    return (tone(f, t) + 0.25 * tone(2 * f, t) + 0.1 * tone(3 * f, t)) * att(t, 0.004) * np.exp(-t * 5.5) * tail(t, 0.14)


def trip(d=0.7):
    """고양이 꽈당(합성): 미끄덩 삐익, 0.26초에 폭신하게 꽈당, 깡통 하나 달랑"""
    x = zeros(d)
    q = t_(0.24)
    u = q / 0.24
    place(x, (tone(620 * 2 ** (0.9 * u ** 1.4), q) * 0.4 + norm(bp(soft_saw(620 * 2 ** (0.9 * u ** 1.4), q, 6), 14, 4)) * 0.15) * np.sin(np.pi * u ** 0.8), 0.02)
    q = t_(0.3)
    place(x, (drive(thud(q, 120, 110, 20, 34), 2) * 0.45 + norm(bp(noise(q), 26, 7)) * np.exp(-q * 34) * 0.35 + wood(q, 430, 40, 0.3)) * att(q, 0.002) * fade_out(q, 0.14), 0.26)
    q = t_(0.26)
    return place(x, sum(g * np.sin(2 * np.pi * 1180 * r * q) * np.exp(-q * (16 + 6 * r)) for r, g in ((1, 0.26), (1.52, 0.18), (2.4, 0.1))) * att(q, 0.002) * fade_out(q, 0.12), 0.4) * tail(t_(d), 0.1)


def boil(d=3.0):
    """국수 솥 보글보글: 굵은 거품이 잇달아 + 김"""
    t = t_(d)
    x = norm(bp(noise(t), 44, 13)) * 0.09 + norm(bp(noise(t), 10, 4)) * 0.03 + norm(lp(noise(t), 60)) * 0.06
    for _ in range(58):
        f = rs.uniform(260, 620)
        q = t_(rs.uniform(0.06, 0.12))
        place(x, tone(f * (1 + 0.8 * q / q[-1]), q) * np.clip(np.sin(np.pi * q / q[-1]), 0, 1) ** 1.3 * rs.uniform(0.12, 0.42), rs.uniform(0.05, d - 0.2))
    return x * np.clip(t / 0.15, 0, 1) * np.clip((d - t) / 0.25, 0, 1)


def sus(d=1.0):
    """수상해: 낮은 신스 두 음 (0.02, 0.36초)"""
    x = zeros(d)
    for at, f, L in ((0.02, 138.59, 0.32), (0.36, 130.81, 0.62)):
        q = t_(L)
        place(x, (synth(f, L, 0.7, 0.008) + synth(f * 2, L, 0.3, 0.01) + beep(f * 4, L, 0.08)) * att(q, 0.015) * np.clip((L - q) / (L * 0.6), 0, 1), at)
    return x * tail(t_(d), 0.2)


def tug(d=0.4):
    """소매 잡아당김: 천이 스윽, 0.15초에 톡"""
    x = place(zeros(d), scrape(0.2, 1300, 0.6, 0.8), 0.01)
    q = t_(0.16)
    return place(x, (thud(q, 200, 80, 36, 44) * 0.35 + norm(bp(noise(q), 28, 8)) * np.exp(-q * 50) * 0.35) * att(q, 0.003) * fade_out(q, 0.08), 0.15)


def sting(d=0.8):
    """놀람 띵: 전자음과 종이 겹쳐 멈칫"""
    t = t_(d)
    x = bell(t, 987.77, 5, 0.45, ((1, 1), (2.0, 0.26), (3.01, 0.1))) * att(t, 0.0015)
    q = t_(d - 0.1)
    place(x, bell(q, 1396.9, 5.5, 0.4, ((1, 1), (2.0, 0.2))) * att(q, 0.0015) * fade_out(q, 0.2), 0.1)
    x += synth(246.94, d, 0.28) * np.exp(-t * 6) * att(t, 0.004)
    return (x + drive(thud(t, 110, 70, 8, 22), 1.9) * att(t, 0.004) * 0.28) * tail(t, 0.4)


def truth(d=1.5):
    """진실: 신스가 열리고 0.45초에 맑은 한 음"""
    t = t_(d)
    v = 1 + 0.003 * np.sin(2 * np.pi * 5 * t) * np.clip(t / 0.5, 0, 1)
    x = sum(a * lp(soft_saw(f * v, t, 8), 24) for f, a in ((207.65, 0.2), (311.13, 0.15), (415.3 * 1.003, 0.1))) * bump(t, 0, d, 0.9)
    return chimes(x, d, ((0.45, 1244.5, 0.48), (0.72, 1661.2, 0.26)), 3.4, 0.003) * tail(t, 0.6)


def flash(d=1.0):
    """회상: 화면이 지지직 빨려 들었다가 0.45초에 번짐"""
    t = t_(d)
    e = np.where(t < 0.45, (t / 0.45) ** 2.2, np.exp(-(t - 0.45) * 9))
    gate = 0.55 + 0.45 * (np.sin(2 * np.pi * 30 * t) > 0)
    x = sweep(t, 700 + 3800 * np.clip(t / 0.45, 0, 1) ** 2, 0.7) * e * lp(gate, 60) * 0.45
    return chimes(x, d, ((0.43, 1244.5, 0.34), (0.45, 1661.2, 0.26), (0.47, 2077.0, 0.2)), 5, 0.01) * tail(t, 0.35)


# ---------------------------------------------------------------- 추격

def alarm(d=2.0):
    """경보: 둥근 두 음이 번갈아 (0.5초마다). 높은 음을 빼서 귀 아프지 않게. 2초마다 놓으면 이어짐"""
    x = zeros(d)
    for k in range(4):
        f = 587.33 if k % 2 == 0 else 440.0
        q = t_(0.42)
        place(x, (synth(f, 0.42, 0.6) + tone(f / 2, q) * 0.25) * att(q, 0.025) * fade_out(q, 0.14), 0.02 + 0.5 * k)
    return lp(x, 5)


def drones(d=3.0):
    """드론 떼: 여러 날개가 어긋나게 웅웅, 다가왔다 멀어짐"""
    t = t_(d)
    x = zeros(d)
    for f, r, ph, a in ((196, 0.7, 0.0, 0.3), (233, 0.9, 1.3, 0.25), (277, 0.6, 2.6, 0.22), (311, 1.1, 4.0, 0.16)):
        g = f * (1 + 0.03 * np.sin(2 * np.pi * r * t + ph))
        x += norm(bp(soft_saw(g, t, 12), 30, 8)) * a * (0.65 + 0.35 * np.sin(2 * np.pi * r * 1.7 * t + ph)) * (0.8 + 0.2 * np.sin(2 * np.pi * (24 + 5 * r) * t))
    x += norm(bp(noise(t), 20, 6)) * 0.07
    return x * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.7


def run(d=1.6):
    """뛰는 발: 젖은 바닥에 찰박찰박 여덟 걸음 (0.03초부터 0.19초마다)"""
    x = zeros(d)
    for k in range(8):
        q = t_(0.17)
        s = drive(thud(q, 125 if k % 2 else 110, 80, 28, 38), 1.8) * 0.32 + wood(q, 340 if k % 2 else 300, 50, 0.35) + norm(bp(noise(q), 12, 3.5)) * np.exp(-q * 38) * 0.28
        place(x, s * att(q, 0.002) * fade_out(q, 0.08) * (1 if k % 2 == 0 else 0.85), 0.03 + 0.19 * k)
    return x


def jump(d=0.5):
    """폴짝: 0.02초에 통 튀어 올라 휙"""
    t = t_(d)
    f = 260 * 2 ** (1.7 * np.clip(t / 0.26, 0, 1) ** 0.7)
    x = (tone(f, t) + 0.2 * tone(2 * f, t)) * att(t, 0.006) * np.exp(-t * 8) * 0.6
    return (x + sweep(t, 700 + 2200 * t, 0.6) * bump(t, 0.02, 0.36, 1.3) * 0.35) * tail(t, 0.15)


def gift(d=0.5):
    """선물 뿅: 0.04초에 튀어나와 0.14초에 반짝"""
    t = t_(d)
    f = 480 * 2 ** (1.4 * np.clip(t / 0.08, 0, 1) ** 0.7)
    x = (tone(f, t) + 0.2 * tone(2 * f, t)) * att(t, 0.004) * np.exp(-np.clip(t - 0.05, 0, 1) * 18) * 0.6
    return chimes(x, d, ((0.14, 2093.0, 0.3), (0.19, 2637.0, 0.24), (0.24, 3136.0, 0.18)), 11, 0.002) * tail(t, 0.2)


def heart(d=2.0):
    """두근두근: 0.03·0.27초, 1.03·1.27초. 2초마다 놓으면 이어짐"""
    x = zeros(d)
    for at, f, a in ((0.03, 84, 1.0), (0.27, 97, 0.7), (1.03, 84, 1.0), (1.27, 97, 0.7)):
        q = t_(0.34)
        s = drive(thud(q, f, 70, 13, 26), 3.0) * 0.45 + tone(f * 4.4 * (1 + 0.4 * np.exp(-q * 40)), q) * np.exp(-q * 20) * 0.42 + norm(bp(noise(q), 50, 18)) * np.exp(-q * 45) * 0.16
        place(x, s * att(q, 0.006) * fade_out(q, 0.15) * a, at)
    return x * tail(t_(d), 0.2)


# ---------------------------------------------------------------- 비밀과 집

def soft(d=1.5):
    """부드러운 울림: 낮은 숨 같은 화음 위로 0.1초에 한 음"""
    t = t_(d)
    x = chord(t, d, ((246.94, 0.26), (369.99, 0.2), (493.88, 0.13)))
    return chimes(x, d, ((0.1, 987.77, 0.3), (0.6, 1108.7, 0.2)), 3, 0.015) * tail(t, 0.6)


def crayon(d=1.2):
    """크레파스 쓱쓱: 네 번 긋고 꾹 (0.02, 0.27, 0.5, 0.76초)"""
    x = zeros(d)
    for at, L, f, a in ((0.02, 0.22, 1050, 0.6), (0.27, 0.2, 1350, 0.55), (0.5, 0.22, 980, 0.62), (0.76, 0.3, 1250, 0.7)):
        q = t_(L)
        u = q / L
        s = sweep(q, f * (0.8 + 0.5 * u), 0.6) * np.sin(np.pi * u ** 0.75) ** 1.2 * (0.45 + 0.55 * flutter(q, 330)) * a
        place(x, s, at)
        grains(x, at + 0.02, at + L * 0.85, 16, 0.2 * a, 10, 3, 0.002, 0.006)
    q = t_(0.1)
    return place(x, thud(q, 190, 60, 40, 44) * att(q, 0.003) * fade_out(q, 0.05) * 0.3, 1.05) * tail(t_(d), 0.08)


def tear(d=0.6):
    """눈물방울 똑: 0.05초에 맑게 떨어져 번짐"""
    q = t_(0.36)
    s = drop(1040, 0.36) + bell(q, 2080.0, 12, 0.14, ((1, 1),)) * att(q, 0.004) * fade_out(q, 0.15)
    return echo(zeros(d), s, 0.05, 4, 0.1, 0.42) * tail(t_(d), 0.2)


def done(d=1.5):
    """퀘스트 완료: 차분히 오르는 네 음, 0.5초에 넓게 열림"""
    t = t_(d)
    x = zeros(d)
    for at, f in ((0.02, 554.37), (0.18, 739.99), (0.34, 830.61)):
        q = t_(0.4)
        place(x, bell(q, f, 8, 0.32, ((1, 1), (2.0, 0.25), (3.0, 0.08))) * att(q, 0.004) * fade_out(q, 0.2), at)
    q = t_(d - 0.5)
    for f, a in ((369.99, 0.2), (554.37, 0.18), (1108.7, 0.12)):
        place(x, synth(f, d - 0.5, a) * att(q, 0.03) * np.clip((q[-1] - q) / 0.9, 0, 1), 0.5)
    return chimes(x, d, ((0.5, 1108.7, 0.42), (0.52, 1661.2, 0.24), (0.66, 2217.5, 0.14)), 4, 0.004) * tail(t, 0.5)


def shut(d=2.4):
    """도시 불이 꺼짐: 딸깍 여섯 번 (0.03초부터 0.38초마다), 음이 차츰 낮아지고 웅 소리가 하나씩 사라짐"""
    x = zeros(d)
    for k in range(6):
        at = 0.03 + 0.38 * k
        q = t_(0.34)
        f = 520 * 2 ** (-k / 6)
        s = wood(q, 1100 - 110 * k, 62, 0.6) + thud(q, 170 - 10 * k, 60, 34, 42) * 0.25 + tone(f * np.exp(-q * 2.2), q) * np.exp(-q * 12) * 0.3
        place(x, s * att(q, 0.0015) * fade_out(q, 0.16), at)
        L = at + 0.02
        q = t_(L)
        place(x, np.sin(2 * np.pi * f / 2 * q) * att(q, 0.03) * fade_out(q, 0.03) * 0.03, 0.0)
    return x * tail(t_(d), 0.12)


def wake(d=1.5):
    """눈 뜸: 빛이 번지듯 밝은 화음이 열리고 0.4초에 환해짐"""
    t = t_(d)
    x = chord(t, d, ((293.66, 0.2), (440.0, 0.18), (587.33, 0.14), (739.99, 0.1))) + sweep(t, 900 + 3200 * np.clip(t / 0.5, 0, 1), 0.6) * bump(t, 0, 0.8, 1.6) * 0.1
    return chimes(x, d, ((0.4, 1174.7, 0.34), (0.42, 1760.0, 0.24), (0.56, 2217.5, 0.16)), 3.6, 0.012) * tail(t, 0.6)


def warm(d=1.5):
    """따뜻한 울림: 포근한 화음 위로 세 음"""
    t = t_(d)
    x = chord(t, d, ((246.94, 0.26), (311.13, 0.22), (369.99, 0.22), (554.37, 0.12)))
    return chimes(x, d, ((0.08, 987.77, 0.27), (0.32, 1244.5, 0.25), (0.56, 1108.7, 0.25)), 4) * tail(t, 0.6)


def paper(d=0.4):
    """종이 톡: 사락, 0.12초에 톡"""
    x = place(zeros(d), scrape(0.14, 2100, 0.4, 0.8), 0.0)
    q = t_(0.2)
    return place(x, (norm(bp(noise(q), 14, 3)) * np.exp(-q * 60) * 0.5 + wood(q, 640, 55, 0.35) + thud(q, 210, 60, 44, 44) * 0.2) * att(q, 0.0015) * fade_out(q, 0.1), 0.12)


def door(d=0.7):
    """문 열림: 0.03초에 손잡이 달칵, 스르르 열려 0.55초에 톡"""
    x = zeros(d)
    for at, f, a in ((0.03, 880, 0.7), (0.1, 640, 0.5)):
        q = t_(0.13)
        place(x, (wood(q, f, 55, 0.6) + thud(q, 170, 60, 38, 42) * 0.2) * fade_out(q, 0.06) * a, at)
    place(x, groan(0.36, 210, 300, 0.22, 0.9), 0.16)
    q = t_(0.36)
    place(x, sweep(q, 600 + 500 * q, 0.8) * bump(q, 0, 0.36, 1.3) * 0.25, 0.16)
    q = t_(0.15)
    return place(x, (wood(q, 300, 36, 0.4) + thud(q, 130, 50, 30, 38) * 0.2) * att(q, 0.003) * fade_out(q, 0.08), 0.54)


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


# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
LOOP = "이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"
ITEMS = (
    ("lg_city", city, 0.4, 4.0, None, "먼 네온 도시 웅. " + LOOP),
    ("lg_rain", rain, 0.4, 4.0, None, "부드러운 비. " + LOOP),
    ("lg_hum", hum, 0.45, 1.5, 0.3, "신비로운 울림"),
    ("lg_off", off, 0.48, 0.6, 0.2, "헤드셋 벗기. 0.2초에 폭, 0.4초에 톡"),
    ("lg_menu", menu, 0.42, 0.4, 0.02, "메뉴 삑(0.02·0.1초)"),
    ("lg_press", press, 0.52, 0.5, 0.03, "버튼 꾹. 0.2초에 딸깍 올라옴"),
    ("lg_deny", deny, 0.5, 0.8, 0.02, "접속 끊기 거절 두 음(0.02·0.24초)"),
    ("lg_quest", quest, 0.48, 0.9, 0.36, "퀘스트 뜸. 0.36초에 맑게 열림"),
    ("lg_win", win, 0.52, 1.2, 0.44, "이겼다 팡파르(직접 지음). 0.44초에 활짝"),
    ("lg_dash", dash, 0.5, 0.6, 0.22, "달리기 획"),
    ("lg_claw", claw, 0.5, 1.0, 0.05, "인형 와르르(0.05~0.75초)"),
    ("lg_comic", comic, 0.45, 0.4, 0.0, "익살 삐요"),
    ("lg_trip", trip, 0.52, 0.7, 0.26, "고양이 꽈당(합성). 0.26초에 꽈당"),
    ("lg_boil", boil, 0.42, 3.0, None, "국수 솥 보글보글. 2.8초마다 놓으면 이어짐"),
    ("lg_sus", sus, 0.5, 1.0, 0.02, "수상한 낮은 두 음(0.02·0.36초)"),
    ("lg_tug", tug, 0.45, 0.4, 0.15, "소매 잡아당김. 0.15초에 톡"),
    ("lg_sting", sting, 0.52, 0.8, 0.0, "놀람 띵(0.1초에 둘째 음)"),
    ("lg_truth", truth, 0.48, 1.5, 0.45, "진실이 드러남. 0.45초에 맑은 음"),
    ("lg_flash", flash, 0.5, 1.0, 0.45, "회상으로 들어감. 0.45초에 번짐"),
    ("lg_alarm", alarm, 0.42, 2.0, 0.02, "둥근 경보. 2초마다 놓으면 이어짐"),
    ("lg_drones", drones, 0.45, 3.0, None, "드론 떼. 1.5초쯤이 가장 가까움"),
    ("lg_run", run, 0.5, 1.6, 0.03, "뛰는 발(0.19초 간격 여덟 걸음). 1.52초마다 놓으면 이어짐"),
    ("lg_train", train, 0.48, 4.0, None, "달리는 열차 지붕. " + LOOP),
    ("lg_jump", jump, 0.48, 0.5, 0.02, "폴짝"),
    ("lg_gift", gift, 0.48, 0.5, 0.04, "선물 뿅. 0.14초부터 반짝"),
    ("lg_heart", heart, 0.55, 2.0, 0.03, "두근두근. 2초마다 놓으면 이어짐"),
    ("lg_soft", soft, 0.45, 1.5, 0.1, "부드러운 울림"),
    ("lg_crayon", crayon, 0.45, 1.2, 0.02, "크레파스 쓱쓱(0.02·0.27·0.5·0.76초)"),
    ("lg_tear", tear, 0.42, 0.6, 0.05, "눈물방울 똑"),
    ("lg_done", done, 0.5, 1.5, 0.5, "퀘스트 완료. 0.5초에 넓게 열림"),
    ("lg_shut", shut, 0.5, 2.4, 0.03, "도시 불 꺼짐 딸깍 여섯 번(0.03초부터 0.38초 간격)"),
    ("lg_wake", wake, 0.48, 1.5, 0.4, "눈 뜨는 밝은 울림. 0.4초에 환해짐"),
    ("lg_morning", morning, 0.4, 4.0, None, "아침 새와 파도. " + LOOP),
    ("lg_warm", warm, 0.48, 1.5, 0.08, "따뜻한 울림"),
    ("lg_paper", paper, 0.45, 0.4, 0.12, "종이 톡"),
    ("lg_door", door, 0.48, 0.7, 0.03, "문 열림. 달칵(0.03초), 0.54초에 톡"),
    ("lg_pop", pop, 0.48, 0.4, 0.04, "뿅 나타남"),
    ("lg_whoosh", whoosh, 0.45, 0.5, 0.24, "장면 전환 휙(0.24초 부근이 가장 큼)"),
    ("lg_ting", ting, 0.45, 0.6, 0.02, "반짝"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(3500 + i)
        base.rs.seed(3500 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("lg sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
