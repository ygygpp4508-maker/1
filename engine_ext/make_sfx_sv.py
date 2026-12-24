"""33편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

눈사람의 여름휴가: sv_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_sv.py <out_root>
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


def engine(t, d, f0, puls, a):
    """달리는 엔진: 낮은 톱니파 묶음. 3.5초 고리에 맞춰 떨림이 정수 번 돌아옴"""
    L = d - 0.5
    p = 2 * np.pi * t / L
    f0 = round(f0 * L) / L
    s = soft_saw(f0 * (1 + 0.006 * np.sin(2 * p)), t, 24)
    beat = 0.7 + 0.3 * np.sin(2 * np.pi * round(puls * L) / L * t)
    return (norm(bp(s, 90, 30)) * 0.6 + norm(bp(s, 34, 13)) * 0.4) * beat * a


# ---------------------------------------------------------------- 배경 (4초 반복)

def iceroom(d=4.0):
    """얼음 창고: 서늘하고 텅 빈 울림 + 멀리 맺혀 떨어지는 물방울과 얼음의 작은 쨍"""
    t = t_(d)
    x = wind(t, d, 480, 0.3, 0.45, 1) * 0.3 + wind(t, d, 2600, 0.3, 0.35, 2) * 0.05
    for f, a in ((392.0, 0.08), (588.0, 0.06), (881.14, 0.035)):
        x += np.sin(2 * np.pi * round(f * 3.5) / 3.5 * t) * a * (0.7 + 0.3 * np.sin(2 * np.pi * t / 3.5 + f))
    echo(x, drop(1250, 0.25) * 0.3, 0.8, 5, 0.13, 0.55)
    q = t_(0.8)
    echo(x, bell(q, 2637.0, 7, 0.12, ((1, 1), (1.52, 0.4), (2.4, 0.2))) * att(q, 0.002) * fade_out(q, 0.3), 2.1, 3, 0.16, 0.5)
    return x * swell(t, d)


def cicada(d=4.0):
    """여름 매미: 맴맴 높아졌다 잦아드는 떨림. 한 고리(3.5초)에 한 번"""
    t = t_(d)
    p = 2 * np.pi * t / (d - 0.5)
    x = zeros(d)
    for f, r, a, ph in ((4300, 133, 0.5, 0.0), (5150, 152, 0.28, 1.9), (3700, 118, 0.3, 3.6)):
        am = (0.5 + 0.5 * np.sin(2 * np.pi * round(r * 3.5) / 3.5 * t)) ** 2
        env = 0.55 + 0.45 * np.sin(p + ph)
        mm = 0.62 + 0.38 * np.sin(2 * np.pi * (10 / 3.5) * t + ph)
        x += norm(sweep(t, f, 0.16, 40)) * am * env * mm * a
    x += wind(t, d, 900, 0.4, 0.7, 1) * 0.06
    return x * swell(t, d)


def chirp(x, at, notes, a):
    for k, (dt, f0, f1, L) in enumerate(notes):
        q = t_(L)
        u = q / L
        s = tone(f0 * (f1 / f0) ** u * (1 + 0.012 * np.sin(2 * np.pi * 34 * q)), q) * np.sin(np.pi * u ** 0.7) ** 1.4
        place(x, s * a, at + dt)
        place(x, lp(s, 9) * a * 0.25, at + dt + 0.11)


def birds(d=4.0):
    """산 아침: 새 세 마리가 번갈아 지저귐 + 나뭇잎 바람"""
    t = t_(d)
    x = wind(t, d, 1100, 0.5, 0.8, 1) * 0.07 + wind(t, d, 420, 0.4, 0.6, 2) * 0.06
    A = ((0, 2700, 3500, 0.09), (0.13, 3500, 2900, 0.1), (0.27, 3000, 3900, 0.12))
    B = tuple((0.085 * k, 4300, 3700, 0.055) for k in range(5))
    C = ((0, 2100, 2500, 0.16), (0.22, 2500, 1950, 0.2))
    for at, n, a in ((0.55, A, 0.5), (1.3, B, 0.26), (2.0, C, 0.4), (2.7, A, 0.28)):
        chirp(x, at, n, a)
    return x * swell(t, d)


def bus(d=4.0):
    """시골 버스 안: 둥글둥글한 엔진 + 길 구르는 소리 + 창틀이 달달"""
    t = t_(d)
    x = engine(t, d, 74, 12, 0.5) + norm(lp(noise(t), 40)) * 0.14 + norm(bp(noise(t), 40, 14)) * 0.08
    x += np.sin(2 * np.pi * round(440 * 3.5) / 3.5 * t) * 0.015
    for at in (0.7, 0.8, 1.95, 2.03, 2.11, 3.0):
        q = t_(0.09)
        place(x, wood(q, 820, 60, 0.09) * fade_out(q, 0.04), at)
    return x * swell(t, d)


def aircon(d=4.0):
    """에어컨: 고르게 쏟아지는 시원한 바람 + 작은 모터"""
    t = t_(d)
    x = wind(t, d, 1500, 0.12, 0.9, 1) * 0.4 + wind(t, d, 4200, 0.15, 0.6, 2) * 0.12
    f = round(180 * 3.5) / 3.5
    x += norm(bp(soft_saw(f, t, 8), 60, 22)) * 0.09
    return x * swell(t, d)


def truckrun(d=4.0):
    """냉동 트럭 짐칸: 묵직한 엔진 + 냉동기 웅 + 통이 가볍게 달그락"""
    t = t_(d)
    x = engine(t, d, 58, 9, 0.55) + norm(lp(noise(t), 34)) * 0.16
    x += norm(bp(soft_saw(round(232 * 3.5) / 3.5, t, 6), 50, 20)) * 0.12 + wind(t, d, 2400, 0.2, 0.6, 1) * 0.06
    for at, f in ((0.62, 1150), (0.75, 1320), (1.9, 1150), (2.62, 1240), (2.72, 1380)):
        q = t_(0.12)
        place(x, wood(q, f, 45, 0.12) * fade_out(q, 0.06), at)
    return x * swell(t, d)


def waves(d=4.0):
    """파도: 멀리서 밀려와 부서지고 스르르 물러남. 한 고리에 한 번"""
    t = t_(d)
    p = 2 * np.pi * (t / (d - 0.5))
    e = (0.5 - 0.5 * np.cos(p - 0.6 * np.sin(p))) ** 1.6
    x = sweep(t, 420 * 2 ** (1.7 * e), 1.1) * (0.16 + 0.75 * e)
    x += sweep(t, 3600, 0.7) * np.roll(e, int(0.25 * SR)) ** 1.8 * 0.2 * (0.6 + 0.4 * flutter(t, 500))
    x += norm(lp(noise(t), 70)) * 0.13
    return x * swell(t, d)


def snowfall(d=4.0):
    """포근한 눈 내림: 소리를 삼킨 듯 부드러운 공기 + 아주 여린 반짝임"""
    t = t_(d)
    x = wind(t, d, 520, 0.35, 0.6, 1) * 0.3 + wind(t, d, 1900, 0.3, 0.6, 2) * 0.05
    for at, f, a in ((0.6, 1568.0, 0.09), (1.35, 2093.0, 0.07), (2.05, 1760.0, 0.08), (2.7, 2349.3, 0.06)):
        q = t_(0.8)
        place(x, bell(q, f, 5, a, ((1, 1), (2.0, 0.1))) * att(q, 0.02) * fade_out(q, 0.35), at)
    grains(x, 0.1, d - 0.2, 60, 0.05, 7, 2.4, 0.004, 0.012)
    return x * swell(t, d)


# ---------------------------------------------------------------- 산골집과 출발

def creak(d=1.0):
    """두꺼운 나무문: 끼이익, 0.82초에 턱"""
    x = zeros(d)
    place(x, groan(0.72, 120, 250, 0.7, 1.2), 0.04)
    q = t_(0.17)
    return place(x, (wood(q, 240, 32, 0.6) + drive(thud(q, 110, 80, 26, 36), 2) * 0.3) * att(q, 0.002) * fade_out(q, 0.08), 0.82)


def pop(d=0.4):
    """뿅: 0.04초에 튀어나와 살짝 통통"""
    t = t_(d)
    f = 420 * 2 ** (1.6 * np.clip(t / 0.09, 0, 1) ** 0.7 + 0.1 * np.sin(2 * np.pi * 15 * t) * np.exp(-t * 12))
    x = (tone(f, t) + 0.2 * tone(2 * f, t)) * att(t, 0.004) * np.exp(-np.clip(t - 0.06, 0, 1) * 13)
    return (x + sweep(t, 1700, 0.6) * bump(t, 0, 0.12) * 0.16) * tail(t, 0.15)


def comic(d=0.4):
    """익살 뽀용: 두 번 튕기듯 올라감"""
    t = t_(d)
    f = 480 * 2 ** (0.75 * np.abs(np.sin(np.pi * np.clip(t / 0.3, 0, 1) * 2)) + 0.4 * t / d)
    return (tone(f, t) + 0.22 * tone(2 * f, t) + 0.07 * tone(3 * f, t)) * att(t, 0.004) * np.exp(-t * 5.5) * tail(t, 0.14)


def tick(d=2.0):
    """시계 똑딱: 0.5초마다 똑, 딱"""
    x = zeros(d)
    for k in range(4):
        q = t_(0.2)
        f = 1050 if k % 2 == 0 else 800
        place(x, (wood(q, f, 48, 0.8) + thud(q, 210, 60, 50, 40) * 0.2) * fade_out(q, 0.08), 0.02 + 0.5 * k)
    return x


def tickdrop(d=1.6):
    """시계 칸이 꺼짐: 0.03, 0.38, 0.73, 1.08초에 점점 낮아지는 똥"""
    x = zeros(d)
    for k, f in enumerate((880.0, 740.0, 622.25, 466.16)):
        q = t_(0.42)
        s = tone(f * (1 - 0.3 * np.clip(q / 0.3, 0, 1)), q) * np.exp(-q * 11) * 0.55 + bell(q, f * 2, 13, 0.16, ((1, 1), (2.4, 0.3))) + wood(q, f * 0.75, 50, 0.3)
        place(x, s * att(q, 0.002) * fade_out(q, 0.18) * (0.8 + 0.07 * k), 0.03 + 0.35 * k)
    return x * tail(t_(d), 0.2)


def heat(d=1.2):
    """온도가 오름: 물기둥이 주욱 올라가다 1.0초에 땡"""
    t = t_(d)
    u = np.clip(t / 0.98, 0, 1)
    f = 240 * 2 ** (2.1 * u ** 1.3)
    env = att(t, 0.04) * np.clip((1.02 - t) / 0.05, 0, 1)
    x = (tone(f * (1 + 0.012 * np.sin(2 * np.pi * 17 * t)), t) * 0.45 + norm(bp(soft_saw(f, t, 8), 30, 8)) * 0.18) * env * (0.5 + 0.5 * u)
    x += sweep(t, f * 4, 0.5) * env * u * 0.12
    q = t_(d - 1.0)
    return place(x, bell(q, 2217.5, 16, 0.5, ((1, 1), (1.5, 0.3), (2.7, 0.2))) * att(q, 0.0015) * fade_out(q, 0.1), 1.0)


def wheels(d=2.0):
    """얼음 상자 바퀴: 흙길에 달그락달그락 + 안의 얼음이 잘그락"""
    x = zeros(d)
    t = t_(d)
    x += norm(bp(noise(t), 60, 16)) * (0.5 + 0.5 * flutter(t, 1500)) * 0.12
    for k in range(13):
        q = t_(0.13)
        at = 0.02 + 0.15 * k
        place(x, (wood(q, 330 if k % 2 else 270, 46, 0.55) + thud(q, 130, 60, 36, 40) * 0.22) * fade_out(q, 0.06) * rs.uniform(0.75, 1), at)
        if k % 3 == 1:
            q = t_(0.16)
            place(x, bell(q, rs.uniform(2300, 3100), 30, 0.14, ((1, 1), (1.6, 0.5), (2.5, 0.3))) * att(q, 0.001) * fade_out(q, 0.08), at + 0.05)
    return x * tail(t, 0.12) * att(t, 0.01)


# ---------------------------------------------------------------- 여행길

def crunch(d=0.8):
    """당근 아삭: 0.02초에 크게 아삭, 0.33·0.56초에 오물오물"""
    x = zeros(d)
    for at, L, a in ((0.02, 0.16, 1.0), (0.33, 0.1, 0.5), (0.56, 0.1, 0.42)):
        q = t_(L)
        place(x, (wood(q, 760, 55, 0.4) + norm(bp(noise(q), 14, 3)) * np.exp(-q * 45) * 0.55) * att(q, 0.001) * fade_out(q, 0.05) * a, at)
        grains(x, at, at + L * 0.8, 22, 0.55 * a, 9, 2.5, 0.002, 0.007)
    return x * tail(t_(d), 0.1)


def stick(d=0.4):
    """콘 쏙: 사각 밀려 들어가 0.14초에 뽁"""
    x = zeros(d)
    place(x, scrape(0.14, 1500, 0.4, 0.6), 0.0)
    q = t_(0.24)
    f = 700 * 2 ** (-0.9 * np.clip(q / 0.06, 0, 1))
    return place(x, (tone(f, q) * np.exp(-q * 22) * 0.7 + wood(q, 520, 50, 0.3)) * att(q, 0.002) * fade_out(q, 0.1), 0.14)


def breakdown(d=1.6):
    """버스 고장: 덜컹(0.04초) 덜컹(0.3초), 엔진이 꺼지며 0.6초부터 푸슈슈"""
    t = t_(d)
    x = zeros(d)
    for at, a in ((0.04, 1.0), (0.3, 0.75)):
        q = t_(0.26)
        place(x, (drive(thud(q, 98, 100, 15, 30), 2.4) * 0.5 + wood(q, 410, 30, 0.5) + norm(bp(noise(q), 14, 4)) * np.exp(-q * 45) * 0.3) * att(q, 0.0015) * fade_out(q, 0.1) * a, at)
    f = 95 * np.exp(-np.clip(t - 0.3, 0, 2) * 1.6)
    x += norm(bp(soft_saw(f, t, 20), 60, 20)) * np.clip((0.95 - t) / 0.6, 0, 1) * att(t, 0.02) * 0.3
    e = np.clip((t - 0.58) / 0.05, 0, 1) * np.exp(-np.clip(t - 0.62, 0, 2) * 3.2)
    x += sweep(t, 2600 * np.exp(-np.clip(t - 0.6, 0, 2) * 1.3) + 500, 0.8) * e * (0.8 + 0.2 * flutter(t, 700)) * 0.7
    return x * tail(t, 0.35)


def drip(d=0.5):
    """물방울 똑: 0.03초"""
    return echo(zeros(d), drop(980), 0.03, 3, 0.09, 0.32) * tail(t_(d), 0.15)


def drips(d=2.0):
    """뚝뚝: 점점 잦아지는 물방울 여섯. 0.03, 0.45, 0.82, 1.14, 1.4, 1.62초"""
    x = zeros(d)
    for at, f, a in ((0.03, 900, 0.9), (0.45, 1080, 0.75), (0.82, 820, 0.9), (1.14, 1160, 0.75), (1.4, 940, 0.85), (1.62, 1040, 0.8)):
        echo(x, drop(f) * a, at, 3, 0.08, 0.3)
        q = t_(0.05)
        place(x, norm(bp(noise(q), 12, 4)) * np.exp(-q * 110) * att(q, 0.001) * fade_out(q, 0.02) * a * 0.14, at)
    return x * tail(t_(d), 0.15)


def faint(d=0.6):
    """풀썩: 옷자락이 스치고 0.12초에 부드럽게 주저앉음"""
    x = zeros(d)
    place(x, scrape(0.16, 900, 0.3, 0.8), 0.0)
    q = t_(d - 0.12)
    s = drive(thud(q, 100, 70, 13, 26), 2.0) * 0.42 + sweep(q, 1100 * np.exp(-q * 7) + 350, 0.9) * np.exp(-q * 12) * 0.6
    return place(x, s * att(q, 0.006), 0.12) * tail(t_(d), 0.2)


def snowpat(d=0.6):
    """눈 뽀드득: 0.03초와 0.3초에 두 번 눌러 토닥"""
    x = zeros(d)
    place(x, crunch_(0.22, 300, 1.0), 0.03)
    return place(x, crunch_(0.2, 360, 0.75), 0.3) * tail(t_(d), 0.08)


def heal(d=1.4):
    """시원하고 맑은 울림: 서늘한 바람결 위로 0.1초부터 네 음"""
    t = t_(d)
    x = chord(t, d, ((392.0, 0.16), (587.33, 0.14), (880.0, 0.08))) + sweep(t, 2600 + 1500 * t, 0.6) * bump(t, 0, 0.9, 1.4) * 0.12
    return chimes(x, d, ((0.1, 1174.7, 0.32), (0.22, 1760.0, 0.26), (0.34, 2349.3, 0.22), (0.5, 2637.0, 0.16)), 4) * tail(t, 0.5)


def truckhorn(d=0.7):
    """지어낸 트럭 경적: 두 음이 겹친 빵빵 (0.02초, 0.27초)"""
    x = zeros(d)
    for at, L in ((0.02, 0.17), (0.27, 0.36)):
        q = t_(L)
        s = soft_saw(349.23, q, 12) + 0.8 * soft_saw(440.0 * 1.003, q, 10)
        place(x, (norm(lp(s, 7)) * 0.6 + norm(bp(s, 40, 14)) * 0.3) * att(q, 0.012) * fade_out(q, 0.08), at)
    return x * tail(t_(d), 0.06)


def truckbell(d=2.0):
    """직접 지은 트럭 종소리 다섯 음: 레 - 솔 - 미 - 시 - 라 (0.02, 0.22, 0.52, 0.72, 1.02초)"""
    x = zeros(d)
    for at, f, a in ((0.02, 1174.7, 0.8), (0.22, 1568.0, 0.75), (0.52, 1318.5, 0.8), (0.72, 1975.5, 0.65), (1.02, 1760.0, 0.95)):
        q = t_(min(0.95, d - at))
        place(x, bell(q, f, 5.5, a * 0.5, ((1, 1), (2.0, 0.3), (3.0, 0.12), (5.4, 0.08))) * att(q, 0.002) * fade_out(q, 0.35), at)
    return x * tail(t_(d), 0.4)


def truckdoor(d=1.2):
    """트럭 문: 걸쇠 덜컹(0.03초), 끼익 열려 1.0초에 텅"""
    x = zeros(d)
    for at, f, a in ((0.03, 520, 0.8), (0.12, 390, 0.6)):
        q = t_(0.2)
        place(x, (wood(q, f, 34, 0.6) + bell(q, f * 3.1, 26, 0.12, ((1, 1), (1.47, 0.6), (2.3, 0.3))) + thud(q, 120, 70, 28, 38) * 0.3) * att(q, 0.0015) * fade_out(q, 0.09) * a, at)
    place(x, groan(0.7, 260, 420, 0.42, 0.8), 0.26)
    q = t_(0.2)
    return place(x, (drive(thud(q, 105, 80, 20, 34), 2) * 0.4 + wood(q, 300, 28, 0.45)) * att(q, 0.002) * fade_out(q, 0.1), 0.99)


# ---------------------------------------------------------------- 바다

def wavebig(d=3.0):
    """큰 파도: 밀려와 1.0초에 덮치고 1.5초부터 쓸고 물러남"""
    t = t_(d)
    a = np.where(t < 1.0, np.clip(t / 1.0, 0, 1) ** 2, np.exp(-(t - 1.0) * 1.7))
    x = sweep(t, 330 * 2 ** (2.0 * np.clip(t / 1.0, 0, 1) ** 2 - 0.7 * np.clip(t - 1.0, 0, 2)), 1.1) * a * 0.85
    x += norm(lp(noise(t), 55)) * a * 0.32
    b = np.clip((t - 1.0) / 0.5, 0, 1) * np.clip((d - t) / 1.4, 0, 1) ** 1.2
    x += sweep(t, 4300 - 700 * t, 0.6) * b * (0.55 + 0.45 * flutter(t, 450)) * 0.3
    grains(x, 1.2, 2.7, 90, 0.13, 9, 2.5, 0.003, 0.009)
    return x * tail(t, 0.5)


def gull(d=1.2):
    """갈매기: 끼룩, 끼룩, 끼룩 멀어짐. 0.02, 0.4, 0.74초"""
    x = zeros(d)
    for at, L, f, a in ((0.02, 0.32, 1250, 1.0), (0.4, 0.27, 1180, 0.75), (0.74, 0.25, 1120, 0.5)):
        q = t_(L)
        u = q / L
        g = f * (0.72 + 0.5 * np.sin(np.pi * np.clip(u * 1.15, 0, 1)) ** 0.7) * (1 + 0.015 * np.sin(2 * np.pi * 48 * q))
        s = (norm(bp(soft_saw(g, q, 8), 14, 4)) * 0.7 + tone(g, q) * 0.4) * np.sin(np.pi * u ** 0.6) ** 1.1 * a
        echo(x, s, at, 2, 0.12, 0.25)
    return x * tail(t_(d), 0.15)


def shell(d=1.0):
    """조개 맑은 소리: 0.02초에 동그랗고 투명한 두 음"""
    x = zeros(d)
    for at, f, a in ((0.02, 1318.5, 0.6), (0.14, 1975.5, 0.4)):
        q = t_(d - at)
        place(x, bell(q, f, 5, a, ((1, 1), (2.76, 0.18), (5.4, 0.05))) * att(q, 0.002) * fade_out(q, 0.3), at)
    return x * tail(t_(d), 0.4)


def melt(d=1.5):
    """사르르: 눈이 녹아 흘러내림 + 잔물방울"""
    t = t_(d)
    x = sweep(t, 3800 * np.exp(-t * 1.1) + 600, 0.7) * bump(t, 0, d, 0.9) * (0.5 + 0.5 * flutter(t, 500)) * 0.45
    for _ in range(12):
        at = rs.uniform(0.15, 1.2)
        place(x, drop(rs.uniform(1100, 2100), 0.12) * rs.uniform(0.12, 0.3), at)
    return x * tail(t, 0.45)


def heart(d=2.0):
    """두근두근: 0.03·0.27초, 1.03·1.27초. 2초마다 놓으면 이어짐"""
    x = zeros(d)
    for at, f, a in ((0.03, 86, 1.0), (0.27, 100, 0.7), (1.03, 86, 1.0), (1.27, 100, 0.7)):
        q = t_(0.34)
        s = drive(thud(q, f, 70, 13, 26), 3.0) * 0.45 + tone(f * 4.4 * (1 + 0.4 * np.exp(-q * 40)), q) * np.exp(-q * 20) * 0.4 + norm(bp(noise(q), 50, 18)) * np.exp(-q * 45) * 0.16
        place(x, s * att(q, 0.006) * fade_out(q, 0.15) * a, at)
    return x * tail(t_(d), 0.2)


def flash(d=1.0):
    """회상: 거꾸로 빨려 들었다가 0.45초에 환하게 번짐"""
    t = t_(d)
    x = sweep(t, 700 + 5200 * np.clip(t / 0.45, 0, 1) ** 2, 0.7) * np.where(t < 0.45, (t / 0.45) ** 2.5, np.exp(-(t - 0.45) * 9)) * 0.5
    return chimes(x, d, ((0.43, 1396.9, 0.34), (0.45, 1760.0, 0.26), (0.47, 2093.0, 0.2)), 5, 0.01) * tail(t, 0.35)


def ship(d=2.0):
    """먼 뱃고동: 낮고 부드러운 뿌우, 물 위로 번짐"""
    t = t_(d)
    x = zeros(d)
    q = t_(1.35)
    v = 1 - 0.03 * np.exp(-q * 9)
    s = norm(lp(soft_saw(155.56 * v, q, 12) + 0.7 * soft_saw(196.0 * v, q, 10), 22)) * 0.6 + tone(311.13 * v, q) * 0.25 + tone(466.7 * v, q) * 0.1
    s *= np.clip(q / 0.16, 0, 1) ** 1.3 * np.clip((1.35 - q) / 0.45, 0, 1)
    return echo(x, s, 0.02, 4, 0.19, 0.42) * tail(t, 0.6)


# ---------------------------------------------------------------- 마음과 겨울

def tear(d=0.6):
    """눈물방울 똑: 0.05초에 맑게 떨어져 번짐"""
    q = t_(0.36)
    s = drop(1040, 0.36) + bell(q, 2080.0, 12, 0.14, ((1, 1),)) * att(q, 0.004) * fade_out(q, 0.15)
    return echo(zeros(d), s, 0.05, 4, 0.1, 0.42) * tail(t_(d), 0.2)


def warm(d=1.5):
    """따뜻한 울림: 포근한 화음 위로 세 음"""
    t = t_(d)
    x = chord(t, d, ((261.63, 0.26), (329.63, 0.22), (392.0, 0.22), (587.33, 0.12)))
    return chimes(x, d, ((0.08, 1046.5, 0.27), (0.32, 1174.7, 0.25), (0.56, 1568.0, 0.27)), 4) * tail(t, 0.6)


def truth(d=1.5):
    """진실: 부드러운 현이 열리고 0.45초에 조개처럼 맑은 한 음"""
    t = t_(d)
    v = 1 + 0.003 * np.sin(2 * np.pi * 5 * t) * np.clip(t / 0.5, 0, 1)
    x = sum(a * lp(soft_saw(f * v, t, 8), 26) for f, a in ((220.0, 0.2), (329.63, 0.15), (440.0 * 1.002, 0.1))) * bump(t, 0, d, 0.9)
    return chimes(x, d, ((0.45, 1318.5, 0.48), (0.7, 1108.7, 0.26)), 3.4, 0.003) * tail(t, 0.6)


def snowstep(d=2.0):
    """눈 밟기: 0.02초부터 0.5초마다 뽀드득 네 걸음"""
    x = zeros(d)
    for k in range(4):
        q = t_(0.3)
        s = crunch_(0.3, 250 if k % 2 == 0 else 290, 1.0) + thud(q, 105, 50, 20, 30) * att(q, 0.006) * fade_out(q, 0.12) * 0.25
        place(x, s * (1.0 if k % 2 == 0 else 0.86), 0.02 + 0.5 * k)
    return x


def wake(d=1.2):
    """눈사람이 깨어남: 또르르 올라가는 다섯 음, 0.5초에 반짝"""
    t = t_(d)
    x = sweep(t, 1500 + 3500 * t, 0.5) * bump(t, 0, 0.6, 1.5) * 0.12
    for k, f in enumerate((783.99, 987.77, 1174.7, 1568.0)):
        q = t_(0.4)
        place(x, bell(q, f, 10, 0.28, ((1, 1), (2.0, 0.2))) * att(q, 0.003) * fade_out(q, 0.2), 0.02 + 0.11 * k)
    return chimes(x, d, ((0.5, 1975.5, 0.36), (0.52, 2349.3, 0.24), (0.62, 3136.0, 0.14)), 5, 0.003) * tail(t, 0.4)


def whoosh(d=0.5):
    """장면 전환 휙"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.48, 0, 1) ** 1.8 * np.clip((1 - u) / 0.52, 0, 1) ** 1.4
    return (sweep(t, 520 * 2 ** (2.4 * bump(t, 0, d)), 0.7) + 0.25 * sweep(t, 300 + 230 * u, 0.5)) * env


def sting(d=0.8):
    """놀람 띵: 두 음이 바로 겹쳐 멈칫"""
    t = t_(d)
    x = bell(t, 880.0, 5, 0.5, ((1, 1), (2.0, 0.26), (3.01, 0.1))) * att(t, 0.0015)
    q = t_(d - 0.1)
    place(x, bell(q, 1244.5, 5.5, 0.42, ((1, 1), (2.0, 0.2))) * att(q, 0.0015) * fade_out(q, 0.2), 0.1)
    return (x + drive(thud(t, 108, 70, 8, 22), 1.9) * att(t, 0.004) * 0.3) * tail(t, 0.4)


# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
LOOP = "이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"
ITEMS = (
    ("sv_iceroom", iceroom, 0.4, 4.0, None, "얼음 창고 울림. " + LOOP),
    ("sv_creak", creak, 0.5, 1.0, 0.82, "두꺼운 나무문. 0.04초부터 끼익, 0.82초에 턱"),
    ("sv_cicada", cicada, 0.4, 4.0, None, "여름 매미. " + LOOP),
    ("sv_birds", birds, 0.4, 4.0, None, "산 아침 새. " + LOOP),
    ("sv_pop", pop, 0.48, 0.4, 0.04, "뿅 나타남"),
    ("sv_comic", comic, 0.45, 0.4, 0.0, "익살 뽀용"),
    ("sv_tick", tick, 0.45, 2.0, 0.02, "시계 똑딱(0.5초 간격). 2초마다 놓으면 이어짐"),
    ("sv_tickdrop", tickdrop, 0.5, 1.6, 0.03, "시계 칸 꺼짐(0.03·0.38·0.73·1.08초)"),
    ("sv_heat", heat, 0.48, 1.2, 1.0, "온도 오름. 1.0초에 땡"),
    ("sv_wheels", wheels, 0.45, 2.0, 0.02, "얼음 상자 바퀴 달그락"),
    ("sv_bus", bus, 0.45, 4.0, None, "버스 달리는 소리(안에서). " + LOOP),
    ("sv_aircon", aircon, 0.4, 4.0, None, "에어컨 바람. " + LOOP),
    ("sv_crunch", crunch, 0.5, 0.8, 0.02, "당근 아삭(0.02·0.33·0.56초)"),
    ("sv_stick", stick, 0.48, 0.4, 0.14, "콘 쏙. 0.14초에 뽁"),
    ("sv_breakdown", breakdown, 0.6, 1.6, 0.04, "버스 고장. 덜컹(0.04·0.3초), 0.6초부터 푸슈슈"),
    ("sv_drip", drip, 0.42, 0.5, 0.03, "물방울 똑"),
    ("sv_drips", drips, 0.45, 2.0, 0.03, "뚝뚝, 점점 잦아짐"),
    ("sv_faint", faint, 0.5, 0.6, 0.12, "풀썩 주저앉음"),
    ("sv_snowpat", snowpat, 0.48, 0.6, 0.1, "눈 뽀드득 토닥(0.03초, 0.3초)"),
    ("sv_heal", heal, 0.48, 1.4, 0.1, "시원하고 맑은 울림"),
    ("sv_truckhorn", truckhorn, 0.5, 0.7, 0.02, "트럭 경적 빵빵(0.02초, 0.27초)"),
    ("sv_truckbell", truckbell, 0.5, 2.0, 0.02, "직접 지은 트럭 종소리 다섯 음"),
    ("sv_truckrun", truckrun, 0.45, 4.0, None, "냉동 트럭 짐칸에서 듣는 달리는 소리. " + LOOP),
    ("sv_truckdoor", truckdoor, 0.55, 1.2, 0.99, "트럭 문. 덜컹(0.03초) 끼익, 0.99초에 텅"),
    ("sv_waves", waves, 0.45, 4.0, None, "잔잔한 파도. " + LOOP),
    ("sv_wavebig", wavebig, 0.6, 3.0, 1.0, "밀려와 1.0초에 덮치고 쓸고 가는 파도"),
    ("sv_gull", gull, 0.42, 1.2, 0.1, "갈매기 끼룩 세 번"),
    ("sv_shell", shell, 0.48, 1.0, 0.02, "조개 맑은 소리"),
    ("sv_melt", melt, 0.42, 1.5, None, "사르르 녹음"),
    ("sv_heart", heart, 0.55, 2.0, 0.03, "두근두근. 2초마다 놓으면 이어짐"),
    ("sv_flash", flash, 0.5, 1.0, 0.45, "회상으로 들어감. 0.45초에 번짐"),
    ("sv_ship", ship, 0.48, 2.0, 0.15, "먼 뱃고동"),
    ("sv_tear", tear, 0.42, 0.6, 0.05, "눈물방울 똑"),
    ("sv_warm", warm, 0.48, 1.5, 0.08, "따뜻한 울림"),
    ("sv_truth", truth, 0.48, 1.5, 0.45, "진실이 드러남. 0.45초에 맑은 음"),
    ("sv_snowfall", snowfall, 0.4, 4.0, None, "포근한 눈 내림. " + LOOP),
    ("sv_snowstep", snowstep, 0.48, 2.0, 0.02, "눈 밟기(0.5초 간격 네 걸음). 2초마다 놓으면 이어짐"),
    ("sv_wake", wake, 0.5, 1.2, 0.5, "눈사람이 깨어남. 0.5초에 반짝"),
    ("sv_whoosh", whoosh, 0.45, 0.5, 0.24, "장면 전환 휙(0.24초 부근이 가장 큼)"),
    ("sv_sting", sting, 0.52, 0.8, 0.0, "놀람 띵(0.1초에 둘째 음)"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(3300 + i)
        base.rs.seed(3300 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("sv sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
