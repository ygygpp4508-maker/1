"""32편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

1분 뒤가 보이는 안경: mg_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_mg.py <out_root>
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
from make_sfx_kw import cave, clink, metal  # noqa: E402

rs = cl.rs
# 안경의 소리: 유리잔을 튕긴 듯한 맑은 한 음(높은 미). 켜질 때, 보이는 동안, 벗을 때가 모두 같은 음
GLASS = 1318.5
GPART = ((1, 1.0, 1.0), (2.32, 0.3, 2.0), (4.25, 0.1, 3.6))


def glass(q, f, dec, a=1.0):
    """유리 울림: 어긋난 배음 + 아주 느린 맥놀이"""
    s = sum(g * (np.sin(2 * np.pi * f * r * q) + 0.45 * np.sin(2 * np.pi * (f * r + 2.6) * q)) * np.exp(-q * dec * k) for r, g, k in GPART)
    return s * att(q, 0.002) * a / 1.45


def boom(q, f=52, dec=7, g=2.8):
    """휴대폰에서도 들리는 묵직한 쿵"""
    k = 1 + 0.6 * np.exp(-q * 30)
    mid = (tone(f * 5 * k, q) * 0.34 + tone(f * 7.6 * k, q) * 0.24 + tone(f * 11.3 * k, q) * 0.1) * np.exp(-q * dec * 1.7)
    return drive(thud(q, f, 130, dec, 24), g) * 0.55 + mid + norm(bp(noise(q), 34, 9)) * np.exp(-q * dec * 2.4) * 0.3


def shards(x, t0, t1, cnt, amp, flo=1900, fhi=4200):
    """유리 조각이 짤그랑"""
    for _ in range(cnt):
        at = t0 + (t1 - t0) * rs.uniform() ** 1.5
        L = min(0.22, len(x) / SR - at)
        q = t_(L)
        s = bell(q, rs.uniform(flo, fhi), 24, rs.uniform(0.35, 1), ((1, 1), (1.53, 0.4)))
        place(x, s * att(q, 0.0015) * fade_out(q, L * 0.5) * amp, at)
    return x


# ---------------------------------------------------------------- 안경 (핵심 소리)

def glasson(d=0.9):
    """안경 쓸 때 띵: 0.03초에 맑은 한 음, 앞에 아주 작은 톡"""
    x = zeros(d)
    q = t_(0.05)
    place(x, wood(q, 1500, 110, 0.12) * fade_out(q, 0.02), 0.0)
    q = t_(d - 0.03)
    place(x, glass(q, GLASS, 3.0, 0.8) + 0.1 * tone(GLASS / 2, q) * att(q, 0.02) * np.exp(-q * 4), 0.03)
    return x * tail(t_(d), 0.45)


def future(d=3.0):
    """1분 뒤가 보이는 동안: 같은 유리 음이 은은히 감도는 울림. 2.5초마다 놓으면 이어짐"""
    t = t_(d)
    x = np.zeros(len(t))
    for f, a in ((GLASS, 0.3), (GLASS / 2, 0.26), (GLASS * 0.75, 0.2), (GLASS * 0.375, 0.16), (GLASS * 1.5, 0.07)):
        fr = (np.round(f * 2.5) + 0.25) / 2.5  # 겹치는 곳의 크기가 변하지 않게 1/4 바퀴 어긋나게
        w = 0.72 + 0.28 * np.sin(2 * np.pi * t * 2 / 2.5 + f)
        x += a * w * np.sin(2 * np.pi * fr * t + f)
    x += wind(t, d, 1900, 0.4, 0.4, 1) * 0.1
    return x * swell(t, d)


def glassoff(d=0.5):
    """안경 벗을 때: 0.02초에 같은 음이 짧게 울리다 툭 잦아듦"""
    x = zeros(d)
    q = t_(d - 0.02)
    f = GLASS * 2 ** (-0.5 * np.clip(q / 0.22, 0, 1))
    place(x, (tone(f, q) + 0.22 * tone(2.32 * f, q) * np.exp(-q * 14)) * np.exp(-q * 11) * att(q, 0.004) * 0.7, 0.02)
    q = t_(0.1)
    place(x, wood(q, 620, 60, 0.35) * fade_out(q, 0.05), 0.2)
    return x * tail(t_(d), 0.2)


def glassbreak(d=0.8):
    """안경 깨짐: 0.03초 쨍, 조각이 짤그랑"""
    x = zeros(d)
    q = t_(d - 0.03)
    s = glass(q, 1760, 13, 0.8) + norm(bp(noise(q), 8, 2.8)) * np.exp(-q * 55) * 1.0 + wood(q, 640, 50, 0.6)
    place(x, s * att(q, 0.001), 0.03)
    shards(x, 0.08, 0.5, 14, 0.2)
    return x * tail(t_(d), 0.25)


# ---------------------------------------------------------------- 교실과 하루

def ball(d=0.6):
    """공 휙: 0.3초에 얼굴 앞을 스침, 가까울수록 높고 크게"""
    t = t_(d)
    g = np.exp(-((t - 0.3) / 0.1) ** 2)
    env = np.clip(t / 0.3, 0, 1) ** 2.2 * np.where(t < 0.3, 1, np.exp(-np.clip(t - 0.3, 0, 9) * 12))
    f = np.where(t < 0.3, 480 + 900 * g, 330 + 1050 * g)
    return (sweep(t, f, 0.6) * 0.9 + norm(lp(noise(t), 60)) * 0.3) * env * (0.8 + 0.2 * np.sin(2 * np.pi * 19 * t)) * tail(t, 0.15)


def bonk(d=0.4):
    """공이 머리에 콩: 0.02초, 속 빈 공 울림"""
    x = zeros(d)
    q = t_(d - 0.02)
    s = tone(330 * (1 + 0.35 * np.exp(-q * 45)), q) * np.exp(-q * 15) * 0.6 + thud(q, 135, 150, 22, 36) * 0.55 + wood(q, 520, 40, 0.4)
    return place(x, s * att(q, 0.0015), 0.02) * tail(t_(d), 0.15)


def duck(d=0.3):
    """고개 숙여 피함 슉: 0.1초"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.33, 0, 1) ** 1.6 * np.clip((1 - u) / 0.67, 0, 1) ** 1.8
    return sweep(t, 1500 * 2 ** (-1.6 * u), 0.55) * env


def catch(d=0.3):
    """탁 잡음: 0.02초"""
    x = zeros(d)
    q = t_(d - 0.02)
    s = norm(bp(noise(q), 16, 4)) * np.exp(-q * 70) * 0.8 + wood(q, 460, 45, 0.5) + thud(q, 150, 120, 28, 42) * 0.5
    return place(x, s * att(q, 0.0012), 0.02) * tail(t_(d), 0.12)


def clatter(d=0.6):
    """급식판 달그락: 0.03초에 탕, 숟가락이 잘그락"""
    x = zeros(d)
    q = t_(d - 0.03)
    place(x, metal(q, 540, 16, 0.75) + (thud(q, 150, 90, 26, 40) * 0.4 + wood(q, 330, 40, 0.3)) * att(q, 0.0015), 0.03)
    for at, f, a in ((0.14, 1350, 0.4), (0.21, 1620, 0.28), (0.3, 1280, 0.24), (0.36, 1700, 0.14)):
        q = t_(min(0.2, d - at))
        place(x, metal(q, f, 28, a) * fade_out(q, 0.08), at)
    return x * tail(t_(d), 0.2)


def chalk(d=0.8):
    """분필 사각사각: 0.03초부터 다섯 획, 획마다 톡"""
    x = zeros(d)
    for at, L, f in ((0.03, 0.1, 2300), (0.17, 0.13, 2000), (0.33, 0.09, 2500), (0.45, 0.14, 1900), (0.63, 0.11, 2200)):
        q = t_(0.05)
        place(x, wood(q, 1250, 95, 0.55) * fade_out(q, 0.02), at)
        place(x, scrape(L, f, 0.5, 0.6), at + 0.008)
    return x * tail(t_(d), 0.06)


def school_bell(d=2.0):
    """학교 종: 직접 지은 네 음 솔-라-미-도 (0.02, 0.32, 0.62, 0.98초), 둥근 종 음색"""
    x = zeros(d)
    for at, f, a in zip((0.02, 0.32, 0.62, 0.98), (783.99, 880.0, 659.26, 523.25), (0.8, 0.85, 0.85, 1.0)):
        q = t_(min(1.02, d - at))
        s = bell(q, f, 3.4, a * 0.6, ((1, 1), (2.0, 0.35), (2.76, 0.14), (4.1, 0.05))) * att(q, 0.003) * fade_out(q, 0.35)
        place(x, s, at)
    return cave(x, (0.08, 0.17), 0.16, 10) * tail(t_(d), 0.5)


def paper(d=0.4):
    """시험지 팔랑: 0.03초"""
    x = zeros(d)
    grains(x, 0.02, 0.26, 26, 0.45, 14, 3.4, 0.006, 0.024)
    for at, f, a in ((0.02, 1700, 0.6), (0.15, 2300, 0.45)):
        place(x, scrape(0.14, f, a, 0.8), at)
    q = t_(0.12)
    place(x, norm(bp(noise(q), 26, 8)) * np.exp(-q * 50) * att(q, 0.003) * 0.4, 0.03)
    return x * tail(t_(d), 0.12)


def step(d=2.0):
    """교실 바닥 걸음: 0.5초 간격 4걸음. 2초마다 놓으면 이어짐"""
    x = zeros(d)
    for k in range(4):
        q = t_(0.15)
        s = thud(q, 158 if k % 2 else 142, 90, 36, 52) * 0.36 + wood(q, 720 if k % 2 else 660, 58, 0.6) + norm(bp(noise(q), 14, 4)) * np.exp(-q * 95) * 0.28
        place(x, s * att(q, 0.002) * fade_out(q, 0.06) * (1 if k % 2 == 0 else 0.86), 0.03 + 0.5 * k)
    return x * tail(t_(d), 0.1)


# ---------------------------------------------------------------- 60초 긴장

def freeze(d=1.0):
    """얼어붙는 순간: 소리가 빨려 들어가 0.3초에 딱 멈추고 유리 음이 차갑게 남음"""
    t = t_(d)
    r = np.clip(t / 0.3, 0, 1)
    x = sweep(t, 2600 * 2 ** (-2.2 * r), 0.7) * r ** 2 * (t < 0.3) * np.clip((0.3 - t) / 0.006, 0, 1) * 0.6
    q = t_(d - 0.3)
    s = glass(q, 1244.5, 4, 0.42) + glass(q, 1318.5, 4.5, 0.3) + boom(q, 62, 11) * att(q, 0.003) * 0.6
    place(x, s, 0.3)
    return x * tail(t, 0.4)


def ticks(d, gap):
    x = zeros(d)
    for k in range(int(round(d / gap))):
        q = t_(0.12)
        hi = k % 2 == 0
        s = wood(q, 1420 if hi else 1130, 70, 0.8) + metal(q, 2500 if hi else 2150, 75, 0.2) + thud(q, 260, 90, 50, 66) * 0.2
        place(x, s * fade_out(q, 0.06) * (1 if hi else 0.85), 0.02 + gap * k)
    return x


def sec(d=0.5):
    """초 숫자 바뀌는 텅: 0.02초"""
    x = zeros(d)
    q = t_(d - 0.02)
    s = boom(q, 74, 11) * 0.8 + wood(q, 370, 22, 0.55) + metal(q, 740, 24, 0.14)
    return place(x, s * att(q, 0.0015), 0.02) * tail(t_(d), 0.25)


def heart(d=2.0):
    """심장: 쿵쿵, 쿵쿵 (1초 간격). 2초마다 놓으면 이어짐"""
    x = zeros(d)
    for at, f, a in ((0.03, 72, 1.0), (0.28, 84, 0.7), (1.03, 72, 1.0), (1.28, 84, 0.7)):
        q = t_(0.36)
        s = drive(thud(q, f, 75, 12, 26), 3.2) * 0.42 + tone(f * 4.6 * (1 + 0.4 * np.exp(-q * 40)), q) * np.exp(-q * 20) * 0.46 + norm(bp(noise(q), 50, 18)) * np.exp(-q * 45) * 0.2
        place(x, s * att(q, 0.005) * fade_out(q, 0.16) * a, at)
    return x * tail(t_(d), 0.2)


def grip(d=0.4):
    """책상 꽉: 0.02초 턱, 나무가 뿌드득"""
    x = zeros(d)
    q = t_(0.2)
    place(x, (wood(q, 300, 34, 0.7) + thud(q, 125, 100, 26, 40) * 0.6) * att(q, 0.0015) * fade_out(q, 0.08), 0.02)
    place(x, groan(0.3, 120, 165, 0.5), 0.07)
    return x * tail(t_(d), 0.1)


def creak(d=1.2):
    """밧줄 삐걱: 0.05초 끼이익, 0.65초에 한 번 더 높게, 실이 투둑"""
    x = zeros(d)
    place(x, groan(0.52, 96, 150, 0.85), 0.04)
    place(x, groan(0.42, 165, 120, 0.7), 0.62)
    for at in (0.3, 0.52, 0.86, 0.95, 1.03):
        q = t_(0.05)
        place(x, (wood(q, rs.uniform(900, 1500), 100, 0.35) + norm(bp(noise(q), 10, 4)) * np.exp(-q * 160) * 0.3) * fade_out(q, 0.02), at)
    return x * tail(t_(d), 0.1)


def snap(d=0.6):
    """밧줄 뚝: 0.03초, 끊어진 끝이 휘릭"""
    x = zeros(d)
    q = t_(0.3)
    s = norm(bp(noise(q), 14, 3)) * np.exp(-q * 60) * 0.8 + wood(q, 520, 34, 0.7) + drive(thud(q, 110, 220, 20, 40), 2.2) * 0.6
    place(x, s * att(q, 0.001) * fade_out(q, 0.12), 0.03)
    q = t_(0.42)
    u = q / 0.42
    place(x, sweep(q, 600 * 2 ** (1.7 * u), 0.5) * np.sin(np.pi * u ** 0.7) ** 1.5 * (0.7 + 0.3 * np.sin(2 * np.pi * 16 * q)) * 0.35, 0.1)
    return x * tail(t_(d), 0.12)


def starfall(d=0.8):
    """별이 휙 떨어짐: 점점 빨라지며 커짐, 끝(0.76초)에 쿵을 이어 붙이면 됨"""
    t = t_(d)
    u = t / d
    env = u ** 1.6 * np.clip((d - t) / 0.05, 0, 1)
    f = 1500 * 2 ** (-1.7 * u ** 1.3)
    x = sweep(t, f, 0.6) * 0.8 + norm(lp(noise(t), 50)) * 0.45 * u + tone(f * 0.8, t) * 0.22 + tone(f * 1.2, t) * 0.08
    return x * env


def big_thud(d=1.8):
    """강당 쿵: 0.03초에 커다란 별이 바닥에. 나무 바닥이 울리고 큰 강당에 퍼짐"""
    x = zeros(d)
    q = t_(1.0)
    s = boom(q, 50, 6, 3.4) * 0.85 + wood(q, 250, 13, 0.7) + wood(q, 390, 16, 0.35) + norm(bp(noise(q), 40, 6)) * np.exp(-q * 15) * 0.75 + metal(q, 430, 12, 0.2)
    place(x, s * att(q, 0.002) * fade_out(q, 0.4), 0.03)
    for at, f, a in ((0.2, 300, 0.3), (0.31, 420, 0.22), (0.4, 340, 0.14)):
        q = t_(0.2)
        place(x, (wood(q, f, 28, a) + thud(q, 120, 60, 24, 38) * a * 0.6) * fade_out(q, 0.08), at)
    return cave(x, (0.13, 0.27, 0.43, 0.62), 0.3, 12) * tail(t_(d), 0.6)


def chair(d=0.7):
    """의자 쾅 넘어짐: 0.03초 드륵, 0.16초 쾅, 한 번 튐"""
    x = zeros(d)
    place(x, scrape(0.14, 900, 0.5, 0.7), 0.02)
    for at, a in ((0.16, 1.0), (0.3, 0.42), (0.38, 0.2)):
        q = t_(0.3)
        s = wood(q, 270, 22, 0.75) + metal(q, 620, 24, 0.3) + thud(q, 115, 130, 20, 36) * 0.6 + norm(bp(noise(q), 24, 5)) * np.exp(-q * 55) * 0.5
        place(x, s * att(q, 0.0015) * fade_out(q, 0.12) * a, at)
    return x * tail(t_(d), 0.2)


def books(d=0.8):
    """책 우르르: 0.04초부터 툭툭툭, 종이가 팔락"""
    x = zeros(d)
    for at, f, a in ((0.04, 210, 1.0), (0.13, 260, 0.75), (0.2, 190, 0.9), (0.31, 240, 0.6), (0.42, 280, 0.42)):
        q = t_(0.2)
        s = thud(q, f * 0.62, 90, 26, 40) * 0.6 + wood(q, f * 1.7, 48, 0.5) + norm(bp(noise(q), 26, 6)) * np.exp(-q * 50) * 0.7
        place(x, s * att(q, 0.002) * fade_out(q, 0.08) * a, at)
    grains(x, 0.1, 0.62, 34, 0.24, 13, 3.2, 0.008, 0.03)
    place(x, scrape(0.2, 1900, 0.25, 0.8), 0.4)
    return x * tail(t_(d), 0.2)


# ---------------------------------------------------------------- 달리기

def run(d=1.5):
    """복도 달리기: 0.25초 간격 6걸음, 복도에 살짝 울림. 1.5초마다 놓으면 이어짐"""
    x = zeros(d)
    for k in range(6):
        q = t_(0.16)
        s = thud(q, 128 if k % 2 else 114, 110, 28, 44) * 0.5 + wood(q, 560 if k % 2 else 500, 48, 0.6) + norm(bp(noise(q), 18, 4)) * np.exp(-q * 70) * 0.5
        s = s * att(q, 0.0018) * fade_out(q, 0.07) * (1 if k % 2 == 0 else 0.87)
        place(x, s, 0.02 + 0.25 * k)
        place(x, lp(s, 12) * 0.22, 0.09 + 0.25 * k)
        if k in (1, 4):  # 운동화 밑창 삑
            q = t_(0.05)
            place(x, tone(1500 + 4200 * q, q) * np.sin(np.pi * q / q[-1]) ** 2 * 0.08, 0.05 + 0.25 * k)
    return x * tail(t_(d), 0.05)


def runyard(d=1.5):
    """운동장 흙 달리기: 0.25초 간격 6걸음. 1.5초마다 놓으면 이어짐"""
    x = zeros(d)
    for k in range(6):
        at = 0.02 + 0.25 * k
        q = t_(0.17)
        s = thud(q, 104 if k % 2 else 94, 100, 28, 44) * 0.55 + norm(bp(noise(q), 30, 7)) * np.exp(-q * 42) * 0.7 + wood(q, 340, 52, 0.25)
        place(x, s * att(q, 0.003) * fade_out(q, 0.07) * (1 if k % 2 == 0 else 0.87), at)
        grains(x, at + 0.02, at + 0.12, 12, 0.24, 10, 3, 0.004, 0.014)
    return x * tail(t_(d), 0.06)


def jump(d=0.4):
    """폴짝: 0.02초에 박차고 오름"""
    x = zeros(d)
    q = t_(0.1)
    place(x, (thud(q, 150, 90, 38, 54) * 0.5 + norm(bp(noise(q), 20, 6)) * np.exp(-q * 70) * 0.35) * att(q, 0.002) * fade_out(q, 0.04), 0.02)
    q = t_(d - 0.04)
    u = q / q[-1]
    place(x, (sweep(q, 420 * 2 ** (1.7 * u), 0.6) * 0.7 + tone(260 * 2 ** (1.2 * u), q) * 0.25) * np.sin(np.pi * u ** 0.6) ** 1.4, 0.04)
    return x * tail(t_(d), 0.1)


def land(d=0.4):
    """착지 탁: 0.02초"""
    x = zeros(d)
    q = t_(d - 0.02)
    s = drive(thud(q, 92, 130, 18, 32), 2.2) * 0.55 + wood(q, 400, 36, 0.5) + norm(bp(noise(q), 26, 6)) * np.exp(-q * 45) * 0.6
    place(x, s * att(q, 0.002), 0.02)
    grains(x, 0.05, 0.2, 9, 0.16, 10, 3, 0.004, 0.014)
    return x * tail(t_(d), 0.15)


def slide(d=0.8):
    """몸을 던져 밀쳐 냄: 0.05초 덥석, 마룻바닥을 주르륵"""
    x = zeros(d)
    q = t_(0.25)
    place(x, (thud(q, 112, 130, 20, 34) * 0.65 + norm(bp(noise(q), 28, 8)) * np.exp(-q * 34) * 0.6 + wood(q, 330, 36, 0.35)) * att(q, 0.003) * fade_out(q, 0.1), 0.05)
    q = t_(d - 0.12)
    u = q / q[-1]
    s = sweep(q, 1500 * 2 ** (-1.1 * u), 0.7) * 0.6 + norm(bp(noise(q), 40, 14)) * 0.35 + (tone(980 * 2 ** (-0.5 * u), q) * flutter(q, 300)) * 0.1
    place(x, s * np.clip(u / 0.1, 0, 1) * (1 - u) ** 1.4 * (0.65 + 0.35 * flutter(q, 420)), 0.12)
    return x * tail(t_(d), 0.2)


def dust(d=0.8):
    """먼지 풀썩: 0.04초, 부스러기가 사르르"""
    x = zeros(d)
    q = t_(d - 0.04)
    s = sweep(q, 900 * np.exp(-q * 4) + 260, 0.9) * att(q, 0.02) * np.exp(-q * 6.5) * 0.8 + norm(lp(noise(q), 42)) * att(q, 0.012) * np.exp(-q * 9) * 0.45
    place(x, s, 0.04)
    grains(x, 0.12, 0.66, 30, 0.13, 9, 2.8, 0.003, 0.01)
    return x * tail(t_(d), 0.3)


def doors(d=1.2):
    """강당 문 활짝: 0.03초 철컥, 0.42초에 양쪽 문이 벽에 쾅, 강당에 울림"""
    x = zeros(d)
    q = t_(0.2)
    place(x, (metal(q, 620, 30, 0.4) + wood(q, 420, 40, 0.5)) * fade_out(q, 0.08), 0.03)
    q = t_(0.36)
    u = q / 0.36
    place(x, sweep(q, 280 + 500 * u, 0.8) * u ** 1.4 * np.clip((1 - u) / 0.1, 0, 1) * 0.5, 0.07)
    for at, a in ((0.42, 1.0), (0.455, 0.7)):
        q = t_(0.5)
        place(x, (boom(q, 70, 11) * 0.8 + wood(q, 230, 20, 0.55) + metal(q, 480, 20, 0.16)) * att(q, 0.002) * fade_out(q, 0.2) * a, at)
    return cave(x, (0.12, 0.25, 0.4), 0.26, 12) * tail(t_(d), 0.35)


def crowdrun(d=3.0):
    """반 친구들이 달려오는 발소리: 멀리서 다가와 2.4초쯤 가장 가까움 (말소리 없음)"""
    x = zeros(d)
    for _ in range(15):
        gap, at, f, a = rs.uniform(0.22, 0.31), rs.uniform(0, 0.28), rs.uniform(105, 165), rs.uniform(0.4, 1)
        while at < d - 0.18:
            q = t_(0.15)
            s = thud(q, f * rs.uniform(0.95, 1.05), 100, 30, 46) * 0.4 + wood(q, f * 4.4, 52, 0.5) + norm(bp(noise(q), 18, 4.5)) * np.exp(-q * 70) * 0.45
            place(x, s * att(q, 0.002) * fade_out(q, 0.07) * a * rs.uniform(0.75, 1), at)
            at += gap * rs.uniform(0.95, 1.05)
    t = t_(d)
    near = np.clip(t / 2.4, 0, 1)
    x = norm(lp(x, 16) * (1 - near) + x * near)
    return x * (0.13 + 0.87 * near ** 1.4) * tail(t, 0.45)


def clap(d=3.0):
    """박수와 발 구름 (목소리 없음)"""
    x = zeros(d)
    for _ in range(16):
        gap, at, k, a = rs.uniform(0.19, 0.3), rs.uniform(0, 0.25), rs.uniform(8, 15), rs.uniform(0.3, 0.8)
        while at < d - 0.12:
            q = t_(0.09)
            c = norm(bp(noise(q), k * 2.2, k * 0.45)) * (np.exp(-q * 85) + 0.35 * np.exp(-np.abs(q - 0.011) * 260)) * att(q, 0.0012) * fade_out(q, 0.04)
            place(x, c * a * rs.uniform(0.7, 1), at)
            at += gap * rs.uniform(0.92, 1.08)
    x = norm(x) * 0.8
    for i in range(9):
        for _ in range(3):
            q = t_(0.15)
            place(x, (thud(q, rs.uniform(95, 125), 90, 30, 46) * 0.35 + wood(q, rs.uniform(360, 480), 52, 0.2)) * att(q, 0.002) * fade_out(q, 0.07), 0.04 + 0.32 * i + rs.uniform(0, 0.05))
    t = t_(d)
    return cave(x, (0.1, 0.22), 0.16, 12) * att(t, 0.1) * tail(t, 0.5)


# ---------------------------------------------------------------- 배경 소리 (3.5초마다 이어 놓기)

def class_room(d=4.0):
    """교실: 의자 끄는 소리, 책장, 연필 톡 (말소리 없음)"""
    t = t_(d)
    x = norm(lp(noise(t), 70)) * 0.15 + norm(bp(noise(t), 40, 14)) * 0.08
    for at, f, a in ((0.5, 420, 0.24), (2.3, 520, 0.2)):
        place(x, groan(0.24, f * 0.3, f * 0.36, a), at)
        place(x, scrape(0.22, f * 2, a, 0.7), at)
    for at in (0.95, 1.7, 2.85):
        place(x, scrape(0.2, rs.uniform(1700, 2300), 0.26, 0.8), at)
        grains(x, at, at + 0.2, 9, 0.16, 13, 3.4)
    for at, f, a in ((0.22, 640, 0.4), (3.68, 900, 0.42), (3.84, 760, 0.4), (0.72, 880, 0.32), (1.35, 1020, 0.26), (1.47, 960, 0.2), (2.05, 420, 0.4), (2.65, 1100, 0.24), (3.1, 380, 0.34)):
        q = t_(0.12)
        place(x, (wood(q, f, 60, a) + thud(q, f * 0.32, 60, 42, 60) * a * 0.5) * fade_out(q, 0.05), at)
    return x * swell(t, d)


def birds(d=4.0):
    """운동장 새소리: 여린 바람 위에 새 두세 마리"""
    t = t_(d)
    x = wind(t, d, 420, 0.4, 0.7, 1) * 0.15 + norm(bp(noise(t), 14, 5)) * 0.02
    for at, f, n, up, a in ((0.4, 2700, 4, -0.22, 0.7), (1.25, 2350, 2, 0.35, 0.8), (1.9, 3050, 3, 0.2, 0.42), (2.7, 2600, 4, -0.25, 0.65)):
        for k in range(n):
            q = t_(0.075)
            u = q / q[-1]
            s = tone(f * 2 ** (up * u + 0.07 * np.sin(3 * np.pi * u) - 0.04 * k), q) * np.sin(np.pi * u) ** 1.4 * a
            place(x, s, at + 0.105 * k)
            place(x, lp(s, 9) * 0.2, at + 0.105 * k + 0.14)
    return x * swell(t, d)


def gym(d=4.0):
    """큰 강당 울림: 넓고 빈 공기, 천장 환풍기가 낮게 웅"""
    t = t_(d)
    x = wind(t, d, 260, 0.25, 0.5, 1) * 0.5 + norm(lp(noise(t), 85)) * 0.28 + 0.1 * wind(t, d, 950, 0.3, 0.4, 2)
    for f, a in ((116.5, 0.12), (233, 0.12), (349, 0.06), (466, 0.03)):
        fr = (np.round(f * 3.5) + 0.25) / 3.5  # 3.5초 뒤 겹칠 때 크기가 변하지 않게 1/4 바퀴 어긋나게
        x += a * np.sin(2 * np.pi * fr * t + f)
    return x * swell(t, d)


def cafe(d=4.0):
    """급식실: 그릇과 숟가락 소리 (말소리 없음)"""
    t = t_(d)
    x = norm(lp(noise(t), 60)) * 0.17 + norm(bp(noise(t), 30, 9)) * 0.07
    for at in np.linspace(0.05, 3.74, 23) + rs.uniform(-0.05, 0.05, 23):
        f, a = rs.uniform(1250, 2300), rs.uniform(0.12, 0.42)
        q = t_(0.24)
        s = clink(0.24, f, a, 22) if rs.uniform() < 0.6 else metal(q, f * 0.7, 30, a * 0.8) * fade_out(q, 0.1)
        place(x, s, max(at, 0))
    for at in (0.8, 2.1, 3.0):
        q = t_(0.16)
        place(x, (wood(q, 300, 40, 0.3) + thud(q, 140, 70, 34, 50) * 0.2) * fade_out(q, 0.07), at)
    return x * swell(t, d)


# ---------------------------------------------------------------- 마음과 전환

def warm(d=1.5):
    """따뜻한 울림: 포근한 화음 위로 유리 음이 부드럽게 0.1·0.4·0.7초"""
    t = t_(d)
    x = sum(a * tone(f * (1 + 0.0015 * np.sin(2 * np.pi * 4 * t)), t) for f, a in ((164.81, 0.14), (329.63, 0.24), (415.3, 0.2), (493.88, 0.18))) * bump(t, 0, d, 0.9)
    for at, f in ((0.1, 659.26), (0.4, 987.77), (0.7, GLASS)):
        q = t_(d - at)
        place(x, glass(q, f, 3.4, 0.26) * att(q, 0.008), at)
    return x * tail(t, 0.6)


def truth(d=1.5):
    """깨달음: 현이 열리고 0.4초에 안경과 같은 맑은 유리 음, 0.7초에 한 음 더"""
    t = t_(d)
    v = 1 + 0.003 * np.sin(2 * np.pi * 5 * t) * np.clip(t / 0.5, 0, 1)
    x = sum(a * lp(soft_saw(f * v, t, 8), 26) for f, a in ((220.0, 0.2), (329.63, 0.16), (493.88 * 1.002, 0.12))) * bump(t, 0, d, 0.9)
    for at, f, a in ((0.4, GLASS, 0.5), (0.7, 1661.2, 0.3)):
        q = t_(d - at)
        place(x, glass(q, f, 3.0, a), at)
    return x * tail(t, 0.6)


def comic(d=0.4):
    """익살 띠용: 0.01초, 자처럼 튕겨 떨림"""
    x = zeros(d)
    q = t_(d - 0.01)
    f = 240 * (1 + 0.55 * np.exp(-q * 9)) * (1 + 0.1 * np.sin(2 * np.pi * 21 * q))
    return place(x, (tone(f, q) + 0.4 * tone(2 * f, q) + 0.2 * tone(3 * f, q) + 0.08 * tone(5 * f, q)) * att(q, 0.003) * np.exp(-q * 7.5), 0.01) * tail(t_(d), 0.16)


def sting(d=0.8):
    """놀람 띵: 0초, 아래에 낮은 쿵"""
    t = t_(d)
    x = (bell(t, 987.77, 4.8, 0.42, ((1, 1), (2.0, 0.26), (3.01, 0.1))) + bell(t, 1396.9, 5.2, 0.28, ((1, 1), (2.0, 0.2)))) * att(t, 0.0015)
    x += drive(thud(t, 104, 80, 7, 20), 1.9) * att(t, 0.004) * 0.34
    return x * tail(t, 0.4)


def whoosh(d=0.5):
    """장면 전환 휙: 0.22초 부근이 가장 큼"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.44, 0, 1) ** 1.8 * np.clip((1 - u) / 0.56, 0, 1) ** 1.4
    return (sweep(t, 540 * 2 ** (2.2 * bump(t, 0, d)), 0.65) + 0.25 * sweep(t, 300 + 260 * u, 0.5)) * env


def lights(d=1.6):
    """전구가 차례로 켜짐: 0.05초부터 여섯 개가 톡톡톡, 음이 한 칸씩 올라 1.0초에 활짝"""
    x = zeros(d)
    for k, f in enumerate((659.26, 739.99, 830.61, 987.77, 1108.7, GLASS)):
        at = 0.05 + 0.19 * k
        q = t_(0.05)
        place(x, wood(q, 1300, 100, 0.25) * fade_out(q, 0.02), at)
        q = t_(min(0.9, d - at))
        place(x, bell(q, f, 5 if k < 5 else 3.2, 0.34 if k < 5 else 0.55, ((1, 1), (2.0, 0.2))) * att(q, 0.005) * fade_out(q, 0.3), at)
    t = t_(d)
    q = t_(d - 1.0)
    place(x, sum(a * tone(f, q) for f, a in ((329.63, 0.16), (493.88, 0.16), (659.26, 0.14))) * att(q, 0.03) * np.exp(-q * 3), 1.0)
    return x * tail(t, 0.45)


# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
LOOP = "이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"
ITEMS = (
    ("mg_glasson", glasson, 0.55, 0.9, 0.03, "안경 쓸 때 맑은 띵. 이 영상의 핵심 소리(높은 미 한 음)"),
    ("mg_future", future, 0.4, 3.0, None, "1분 뒤가 보이는 동안 은은한 울림. 이어 쓸 때 2.5초마다 놓기(0.5초 겹침)"),
    ("mg_glassoff", glassoff, 0.45, 0.5, 0.02, "안경 벗을 때. 같은 음이 짧게 내려앉음"),
    ("mg_glassbreak", glassbreak, 0.6, 0.8, 0.03, "안경 깨짐 쨍"),
    ("mg_ball", ball, 0.52, 0.6, 0.3, "공 휙. 0.3초에 얼굴 앞을 스침"),
    ("mg_bonk", bonk, 0.55, 0.4, 0.02, "공이 머리에 콩"),
    ("mg_duck", duck, 0.45, 0.3, 0.1, "고개 숙여 피함 슉"),
    ("mg_catch", catch, 0.52, 0.3, 0.02, "탁 잡음"),
    ("mg_clatter", clatter, 0.5, 0.6, 0.03, "급식판 달그락"),
    ("mg_chalk", chalk, 0.45, 0.8, 0.03, "분필 사각사각 다섯 획"),
    ("mg_bell", school_bell, 0.52, 2.0, 0.02, "학교 종. 직접 지은 네 음 솔-라-미-도(0.02·0.32·0.62·0.98초)"),
    ("mg_paper", paper, 0.42, 0.4, 0.03, "시험지 팔랑"),
    ("mg_freeze", freeze, 0.55, 1.0, 0.3, "얼어붙는 순간. 0.3초에 딱 멈춤"),
    ("mg_tick", lambda: ticks(4.0, 1.0), 0.45, 4.0, 0.02, "초시계 똑딱(1초 간격 네 번). 4초마다 놓으면 이어짐"),
    ("mg_tickfast", lambda: ticks(4.0, 0.5), 0.45, 4.0, 0.02, "빠른 초시계(0.5초 간격 여덟 번). 4초마다 놓으면 이어짐"),
    ("mg_sec", sec, 0.6, 0.5, 0.02, "초 숫자 바뀌는 텅"),
    ("mg_heart", heart, 0.55, 2.0, 0.03, "심장 쿵쿵(1초 간격 두 번). 2초마다 놓으면 이어짐"),
    ("mg_grip", grip, 0.5, 0.4, 0.02, "책상 꽉"),
    ("mg_creak", creak, 0.52, 1.2, 0.05, "밧줄 삐걱(0.05·0.65초 두 번)"),
    ("mg_snap", snap, 0.62, 0.6, 0.03, "밧줄 뚝"),
    ("mg_starfall", starfall, 0.55, 0.8, 0.76, "별이 휙 떨어짐. 시작 0.76초 뒤에 mg_thud 의 쿵이 오게 놓기"),
    ("mg_thud", big_thud, 0.65, 1.8, 0.03, "강당 쿵"),
    ("mg_chair", chair, 0.6, 0.7, 0.16, "의자 쾅 넘어짐. 0.16초에 쾅"),
    ("mg_books", books, 0.55, 0.8, 0.04, "책 우르르"),
    ("mg_run", run, 0.52, 1.5, 0.02, "복도 달리기(0.25초 간격 6걸음). 1.5초마다 놓으면 이어짐"),
    ("mg_runyard", runyard, 0.5, 1.5, 0.02, "흙 달리기(0.25초 간격 6걸음). 1.5초마다 놓으면 이어짐"),
    ("mg_jump", jump, 0.45, 0.4, 0.02, "폴짝 뛰어오름"),
    ("mg_land", land, 0.52, 0.4, 0.02, "착지 탁"),
    ("mg_slide", slide, 0.55, 0.8, 0.05, "몸을 던져 밀쳐 내고 주르륵"),
    ("mg_dust", dust, 0.45, 0.8, 0.04, "먼지 풀썩"),
    ("mg_doors", doors, 0.6, 1.2, 0.42, "강당 문 활짝. 0.42초에 쾅"),
    ("mg_crowdrun", crowdrun, 0.55, 3.0, None, "여럿이 달려오는 발소리. 2.4초쯤 가장 가까움(말소리 없음)"),
    ("mg_clap", clap, 0.52, 3.0, None, "박수와 발 구름(목소리 없음)"),
    ("mg_class", class_room, 0.42, 4.0, None, "교실 의자·책 소리. " + LOOP),
    ("mg_birds", birds, 0.4, 4.0, None, "운동장 새소리. " + LOOP),
    ("mg_gym", gym, 0.42, 4.0, None, "큰 강당 울림. " + LOOP),
    ("mg_cafe", cafe, 0.42, 4.0, None, "급식실 그릇 소리. " + LOOP),
    ("mg_warm", warm, 0.48, 1.5, 0.1, "따뜻한 울림. 끝 음이 안경 소리와 같음"),
    ("mg_truth", truth, 0.48, 1.5, 0.4, "깨달음. 0.4초에 안경과 같은 맑은 음"),
    ("mg_comic", comic, 0.45, 0.4, 0.01, "익살 띠용"),
    ("mg_sting", sting, 0.52, 0.8, 0.0, "놀람 띵"),
    ("mg_whoosh", whoosh, 0.45, 0.5, 0.22, "장면 전환 휙"),
    ("mg_step", step, 0.45, 2.0, 0.03, "교실 바닥 걸음(0.5초 간격 4걸음). 2초마다 놓으면 이어짐"),
    ("mg_lights", lights, 0.5, 1.6, 1.0, "전구가 차례로 켜짐. 0.05초부터 0.19초 간격 여섯 개, 1.0초에 활짝"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(3260 + i)
        base.rs.seed(3260 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("mg sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
