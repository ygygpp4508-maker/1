"""26편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

졸업 사진 속 모르는 아이: gp_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_gp.py <out_root>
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
from make_sfx_cl import bump, drive, noise, sparkle, sweep, tail  # noqa: E402
from make_sfx_mu import flutter, grains, scrape, swell, wind, wood, zeros  # noqa: E402

rs = cl.rs


# ---------------------------------------------------------------- 교실과 사진

def class_amb(d=4.0):
    """교실의 부드러운 잡음: 옅은 방 울림 + 옷깃·공책 스치는 소리 + 멀리 의자 톡 (말소리 아님)"""
    t = t_(d)
    x = norm(bp(noise(t), 48, 14)) * (0.2 + 0.1 * flutter(t, 4000)) + norm(lp(noise(t), 70)) * 0.12
    for _ in range(15):
        L = rs.uniform(0.18, 0.42)
        place(x, lp(scrape(L, rs.uniform(1100, 2300), rs.uniform(0.08, 0.24), 0.6), 6), rs.uniform(0.05, d - 0.5))
    for at, f in ((0.8, 330), (1.75, 420), (2.9, 290)):
        q = t_(0.14)
        place(x, lp(wood(q, f, 40, 0.34), 7) * fade_out(q, 0.06), at)
    return x * swell(t, d)


def paper(d=0.5):
    """사진 종이: 빳빳한 종이를 탁 집어 드는 소리"""
    x = zeros(d)
    place(x, scrape(0.26, 2900, 0.55, 0.8), 0.01)
    q = t_(0.2)
    place(x, (norm(bp(noise(q), 10, 3)) * np.exp(-q * 55) * 0.6 + tone(520 - 700 * q, q) * np.exp(-q * 38) * 0.35) * att(q, 0.002) * fade_out(q, 0.08), 0.2)
    grains(x, 0.03, 0.4, 24, 0.32, 6, 2)
    return x * tail(t_(d), 0.1)


COUNT = tuple(0.02 + 0.19 * k for k in range(8))


def count(d=1.6):
    """하나씩 세는 톡톡: 0.19초 간격 여덟 번, 끝으로 갈수록 살짝 높아짐"""
    x = zeros(d)
    for k, at in enumerate(COUNT):
        q = t_(0.15)
        f = 620 * 2 ** (k * 0.6 / 7)
        place(x, (wood(q, f, 42, 0.6) + tone(f * 2, q) * np.exp(-q * 40) * 0.25 * att(q, 0.002)) * fade_out(q, 0.06) * (0.8 + 0.03 * k), at)
    return x


def shutter(d=0.5):
    """옛 카메라 찰칵: 0.02초 '찰', 0.13초 '칵' + 태엽이 풀리는 짧은 여운"""
    x = zeros(d)
    for at, f, a in ((0.02, 2100, 0.6), (0.13, 1350, 0.9)):
        q = t_(0.13)
        s = sum(g * np.sin(2 * np.pi * f * r * q) * np.exp(-q * 62 * (1 + 0.4 * k)) for k, (r, g) in enumerate(((1, 0.5), (1.63, 0.35), (2.7, 0.2))))
        s += norm(bp(noise(q), 12, 2.6)) * np.exp(-q * 95) * 0.6 + thud(q, 190, 120, 45, 45) * 0.4
        place(x, s * att(q, 0.001) * fade_out(q, 0.05) * a, at)
    for k in range(6):
        q = t_(0.03)
        place(x, norm(bp(noise(q), 9, 3)) * np.exp(-q * 190) * att(q, 0.001) * fade_out(q, 0.01) * (0.13 - 0.017 * k), 0.24 + 0.034 * k)
    return x


# ---------------------------------------------------------------- 으스스함

def eerie(d=2.0):
    """유리 울림: 젖은 잔을 문지르듯 서서히 차올라 떨리는 두 음"""
    t = t_(d)
    x = zeros(d)
    for f, a, r in ((739.99, 0.5, 4.3), (783.99, 0.34, 5.1), (1479.98, 0.16, 6.2), (2217.5, 0.07, 3.7)):
        g = f * (1 + 0.0025 * np.sin(2 * np.pi * r * t))
        x += tone(g, t) * a * (0.72 + 0.28 * np.sin(2 * np.pi * r * 0.7 * t + r))
    x += sweep(t, 2600 + 500 * np.sin(2 * np.pi * t / d), 0.3) * 0.1
    return x * bump(t, 0, d, 1.1)


def slide(d=0.8):
    """한 줄 앞으로 스르륵: 종이 안에서 미끄러져 다가와 0.6초에 멈춤"""
    t = t_(d)
    env = np.clip(t / 0.5, 0, 1) ** 1.3 * np.clip((0.68 - t) / 0.12, 0, 1)
    x = sweep(t, 700 * 2 ** (1.3 * np.clip(t / 0.6, 0, 1)), 0.55) * env * 0.7
    x += tone(196 * 2 ** (0.5 * np.clip(t / 0.6, 0, 1)), t) * env * 0.2
    q = t_(0.2)
    place(x, (thud(q, 130, 80, 24, 35) * 0.5 + wood(q, 480, 45, 0.3)) * att(q, 0.003) * fade_out(q, 0.08), 0.6)
    return x


HEART = (0.03, 0.27, 0.98, 1.22)


def heart(d=2.0):
    """두근두근: 쿵-쿵, 쿵-쿵 (휴대폰에서도 들리게 배음을 얹음)"""
    x = zeros(d)
    for k, at in enumerate(HEART):
        q = t_(0.36)
        f = 66 if k % 2 == 0 else 56
        s = drive(thud(q, f, 70, 13, 26), 4.2) * 0.45 + (tone(f * 5.6, q) * 0.6 + tone(f * 8.3, q) * 0.3) * np.exp(-q * 17)
        s += norm(bp(noise(q), 60, 26)) * np.exp(-q * 34) * 0.14
        place(x, s * att(q, 0.006) * fade_out(q, 0.14) * (1 if k % 2 == 0 else 0.72), at)
    return x


def sting(d=1.8):
    """반전 띵: 맑은 한 음 뒤에 낮게 어긋난 음이 겹쳐 멈칫"""
    t = t_(d)
    x = bell(t, 1046.5, 2.3, 0.5, ((1, 1), (2.0, 0.26), (3.01, 0.1))) * att(t, 0.001)
    q = t_(d - 0.17)
    place(x, bell(q, 739.99, 2.4, 0.44, ((1, 1), (2.0, 0.24))) * att(q, 0.001), 0.17)
    x += drive(thud(t, 77.8, 60, 2.8, 20), 1.8) * att(t, 0.004) * 0.35
    return x * tail(t, 0.8)


# ---------------------------------------------------------------- 밤 학교와 종탑

def board(L, f, a=1.0, squeak=0.0):
    """나무 계단을 딛는 소리 하나: 속이 빈 퉁 + 판자 울림"""
    q = t_(L)
    x = drive(thud(q, 92, 80, 19, 34), 1.7) * 0.42 + wood(q, f, 30, 0.6) + norm(lp(noise(q), 9)) * np.exp(-q * 48) * 0.16
    if squeak:
        u = q / L
        x += norm(bp(soft_saw(260 + 120 * u, q, 12), 34, 8)) * np.sin(np.pi * u) ** 2 * squeak
    return x * att(q, 0.0025) * fade_out(q, L * 0.45) * a


def step_wood(d=2.0):
    """나무 계단 발소리: 0.48초 간격 네 걸음, 셋째에서 살짝 삐걱"""
    x = zeros(d)
    for k in range(4):
        place(x, board(0.34, 300 if k % 2 else 262, 1 if k % 2 == 0 else 0.86, 0.12 if k == 2 else 0), 0.03 + 0.48 * k)
    return x


STEP3 = (0.03, 0.2, 0.44, 0.68, 0.86, 1.1, 1.34, 1.51, 1.75)


def step3(d=2.0):
    """발소리 셋: 가벼운 두 사람 사이에 묵직하고 먼 셋째 발소리가 엇갈림"""
    x = zeros(d)
    for k, at in enumerate(STEP3):
        who = k % 3
        s = board(0.24, (330, 288, 205)[who], (0.8, 0.7, 0.9)[who])
        if who == 2:
            s = lp(s, 11) * 1.25
            place(x, lp(s, 20) * 0.35, at + 0.1)
        place(x, s, at)
    return x * tail(t_(d), 0.1)


def creak(d=1.0):
    """삐걱: 낡은 나무가 눌렸다 돌아옴"""
    x = zeros(d)
    for at, L, f0, f1, a in ((0.02, 0.5, 210, 370, 1.0), (0.58, 0.36, 330, 235, 0.7)):
        q = t_(L)
        u = q / L
        f = f0 + (f1 - f0) * u ** 1.4 + 12 * np.sin(2 * np.pi * 7 * q)
        s = norm(bp(soft_saw(f, q, 18), 36, 6))
        stick = lp(0.4 + 0.6 * np.clip(np.sin(2 * np.pi * np.cumsum(30 + 34 * u) / SR), 0, 1), 40)
        place(x, (s * 0.75 + sweep(q, 1500 + 700 * u, 0.4) * 0.22) * stick * np.sin(np.pi * u ** 0.8) ** 1.2 * a, at)
    return x


def run_wood(d=2.0):
    """나무 계단 뛰기: 우당탕탕 0.17초 간격 열한 걸음"""
    x = zeros(d)
    for k in range(11):
        place(x, board(0.2, (285, 335, 250)[k % 3], rs.uniform(0.82, 1.0)), 0.02 + 0.17 * k + rs.uniform(0, 0.012))
    return x * tail(t_(d), 0.1)


def wind_(d=4.0):
    """밤바람: 창틈으로 새는 낮고 부드러운 바람"""
    t = t_(d)
    return (wind(t, d, 460, 0.8, 0.6, 1) + 0.28 * wind(t, d, 980, 0.4, 0.22, 2) + norm(lp(noise(t), 75)) * 0.3) * swell(t, d)


def cricket(d=4.0):
    """밤 벌레: 또르르 맑은 귀뚜라미 한 마리 + 멀리 한 마리"""
    t = t_(d)
    x = norm(lp(noise(t), 40)) * 0.035
    for f, n, off, a in ((3900, 4, 0.12, 0.5), (3350, 5, 0.5, 0.22)):  # 겹쳐 잇는 3.5초를 4번·5번으로 나눔
        per, k = 3.5 / n, 0
        while off + per * k < d - 0.42:
            q = t_(0.4)
            tr = np.clip(np.sin(2 * np.pi * 20 * q), 0, 1) ** 1.2
            place(x, tone(f * (1 + 0.005 * tr), q) * tr * np.sin(np.pi * q / q[-1]) ** 0.8 * a, off + per * k)
            k += 1
    return x * swell(t, d)


def dust(d=0.7):
    """먼지 후: 바람을 훅 불고 먼지가 가라앉음 (바람 소리만, 목소리 아님)"""
    t = t_(d)
    env = np.clip(t / 0.06, 0, 1) * np.where(t < 0.2, 1, np.exp(-np.clip(t - 0.2, 0, 9) * 9))
    x = sweep(t, 1500 * np.exp(-t * 1.6) + 350, 0.85) * env * 0.7 + norm(lp(noise(t), 22)) * env * 0.3
    return grains(x, 0.15, 0.58, 26, 0.12, 6, 2) * tail(t, 0.2)


def box(d=0.9):
    """상자 뚜껑: 끼익 들어 올려 0.52초에 달칵 젖혀짐"""
    x = zeros(d)
    q = t_(0.46)
    u = q / q[-1]
    place(x, (norm(bp(soft_saw(170 + 130 * u, q, 18), 40, 8)) * 0.35 + sweep(q, 1100 + 600 * u, 0.5) * 0.25)
          * lp(0.4 + 0.6 * np.clip(np.sin(2 * np.pi * 34 * q), 0, 1), 40) * np.sin(np.pi * u ** 0.9) ** 1.1, 0.03)
    q = t_(0.36)
    place(x, (drive(thud(q, 105, 90, 18, 36), 1.7) * 0.45 + wood(q, 370, 26, 0.75)) * att(q, 0.0015) * fade_out(q, 0.16), 0.52)
    q = t_(0.18)
    place(x, wood(q, 440, 42, 0.22) * fade_out(q, 0.08), 0.64)
    return x


def star(d=0.8):
    """배지 반짝: 작은 종 셋이 톡톡 올라감"""
    x = zeros(d)
    for k, (f, a) in enumerate(((1760.0, 0.4), (2217.5, 0.36), (3322.4, 0.42))):
        q = t_(d - 0.03 - 0.07 * k)
        place(x, bell(q, f, 6, a, ((1, 1), (2.0, 0.2), (2.76, 0.08))) * att(q, 0.002) * fade_out(q, 0.35), 0.03 + 0.07 * k)
    return x


def slam(d=0.8):
    """문 벌컥: 0.03초 손잡이 덜컥, 0.12초에 문이 벽에 쾅"""
    x = zeros(d)
    q = t_(0.1)
    place(x, (wood(q, 900, 60, 0.4) + thud(q, 180, 90, 40, 40) * 0.3) * fade_out(q, 0.04), 0.03)
    q = t_(0.09)
    place(x, sweep(q, 500 + 9000 * q, 0.7) * (q / 0.09) ** 2 * fade_out(q, 0.01) * 0.25, 0.03)
    q = t_(d - 0.12)
    place(x, drive(thud(q, 76, 160, 12, 28), 2.8) * att(q, 0.001) * 0.55, 0.12)
    place(x, wood(q, 248, 16, 0.6) + wood(q, 415, 22, 0.35), 0.12)
    place(x, norm(lp(noise(q), 5)) * np.exp(-q * 32) * att(q, 0.001) * 0.45, 0.12)
    q = t_(0.2)
    place(x, wood(q, 275, 36, 0.2) * fade_out(q, 0.08), 0.33)
    return x * tail(t_(d), 0.25)


# ---------------------------------------------------------------- 눈 오는 날

def snow_step(d=2.0):
    """눈길 뛰기: 뽀드득 뽀드득 0.26초 간격 일곱 걸음"""
    x = zeros(d)
    for k in range(7):
        at = 0.02 + 0.26 * k + rs.uniform(0, 0.01)
        q = t_(0.2)
        u = q / q[-1]
        s = norm(bp(noise(q), 15, 5)) * lp(np.clip(np.sin(2 * np.pi * np.cumsum(58 + 40 * u) / SR), 0, 1), 60) * np.sin(np.pi * u ** 0.6) ** 1.2 * 0.6
        s += thud(q, 112, 60, 26, 30) * att(q, 0.004) * 0.4 + sweep(q, 900 + 500 * u, 0.5) * np.sin(np.pi * u) * 0.22
        place(x, s * fade_out(q, 0.06) * (1 if k % 2 == 0 else 0.84), at)
        grains(x, at + 0.02, at + 0.16, 12, 0.22, 7, 2.5)
    return x * tail(t_(d), 0.1)


def snow_wind(d=4.0):
    """눈바람: 부드럽게 몰아치는 바람 + 사락사락 눈송이"""
    t = t_(d)
    x = wind(t, d, 540, 0.8, 0.8, 1) + 0.35 * wind(t, d, 1500, 0.5, 0.35, 2) + norm(lp(noise(t), 70)) * 0.3
    return x * swell(t, d) + grains(zeros(d), 0.0, d - 0.05, 240, 0.12, 6, 2) * swell(t, d)


# ---------------------------------------------------------------- 졸업식

def clap(d=3.0):
    """박수: 여러 사람이 짝짝짝, 0.4초에 차올라 끝에서 잦아듦"""
    t = t_(d)
    x = zeros(d)
    for _ in range(24):  # 사람마다 빠르기와 손 크기가 다름
        at, per, f, a = rs.uniform(0.0, 0.35), rs.uniform(0.2, 0.29), rs.uniform(850, 1900), rs.uniform(0.35, 1)
        while at < d - 0.12:
            q = t_(0.07)
            s = norm(bp(noise(q), 24, 4)) * 0.6 + np.sin(2 * np.pi * f * q) * 0.4
            place(x, s * np.exp(-q * 85) * att(q, 0.0012) * fade_out(q, 0.025) * a * rs.uniform(0.7, 1), at)
            at += per * rs.uniform(0.92, 1.08)
    x += lp(x, 14) * 0.4
    return np.tanh(norm(x) * 1.6) * np.clip(t / 0.4, 0, 1) ** 0.7 * np.clip((d - t) / 1.0, 0, 1) ** 1.2


def bell_(d=3.0):
    """큰 종: 종탑의 낡고 따뜻한 종 한 번"""
    t = t_(d)
    x = zeros(d)
    for r, a, k in ((0.5, 0.35, 0.7), (1, 0.5, 0.95), (1.2, 0.28, 1.3), (1.5, 0.2, 1.6), (2, 0.38, 1.8), (2.67, 0.14, 2.6), (4.05, 0.08, 4.2)):
        x += a * np.sin(2 * np.pi * 261.6 * r * t) * np.exp(-t * k) * (1 + 0.1 * np.sin(2 * np.pi * 1.8 * t))
    x += norm(bp(noise(t), 30, 7)) * np.exp(-t * 75) * 0.2
    return x * att(t, 0.002) * tail(t, 1.2)


def popper(d=0.5):
    """폭죽: 0.01초에 펑, 색종이가 사르르"""
    x = zeros(d)
    q = t_(d - 0.01)
    place(x, (drive(thud(q, 170, 330, 26, 45), 2.0) * 0.55 + norm(lp(noise(q), 4)) * np.exp(-q * 48) * 0.55) * att(q, 0.0012), 0.01)
    place(x, sweep(q, 4200 - 2600 * q, 0.6) * np.exp(-q * 9) * att(q, 0.03) * 0.16, 0.01)
    grains(x, 0.08, 0.42, 26, 0.14, 5, 2)
    return x * tail(t_(d), 0.15)


# ---------------------------------------------------------------- 마음과 전환

def warm(d=1.5):
    """따뜻한 반짝: 포근한 화음 위로 작은 종이 차례로 올라감"""
    t = t_(d)
    x = sum(a * tone(f * (1 + 0.0015 * np.sin(2 * np.pi * 4 * t)), t)
            for f, a in ((329.63, 0.28), (415.3, 0.22), (493.88, 0.22), (659.26, 0.12))) * bump(t, 0, d, 0.9)
    for k, f in enumerate((1318.5, 1661.2, 1975.5, 2637.0)):
        q = t_(d - 0.1 - 0.12 * k)
        place(x, bell(q, f, 4.5, 0.27, ((1, 1), (2.0, 0.15))) * att(q, 0.003), 0.1 + 0.12 * k)
    return x * tail(t, 0.6)


def truth(d=1.5):
    """진실: 눈 녹듯 열리는 맑은 울림"""
    t = t_(d)
    x = zeros(d)
    for k, f in enumerate((349.23, 523.25, 698.46, 880.0, 1318.5)):
        q = t_(d - 0.055 * k)
        place(x, (bell(q, f, 1.9, 0.32 - 0.03 * k, ((1, 1), (2.0, 0.22), (3.0, 0.07))) + 0.1 * tone(f * 1.003, q) * np.exp(-q * 2)) * att(q, 0.008), 0.055 * k)
    return sparkle(x, 0.35, 0.95, 4, (2093.0, 2637.0, 3520.0), 0.1, 5) * tail(t, 0.8)


def pop(d=0.3):
    """판 뿅"""
    t = t_(d)
    f = 460 * 2 ** (1.4 * np.clip(t / 0.065, 0, 1) ** 0.7)
    return (tone(f, t) + 0.2 * tone(2 * f, t)) * att(t, 0.004) * np.exp(-np.clip(t - 0.05, 0, 1) * 19) * tail(t, 0.12)


def whoosh(d=0.6):
    """장면 전환 휙"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.48, 0, 1) ** 1.8 * np.clip((1 - u) / 0.52, 0, 1) ** 1.4
    return (sweep(t, 420 * 2 ** (2.6 * bump(t, 0, d)), 0.7) + 0.25 * sweep(t, 250 + 220 * u, 0.5)) * env


def comic(d=0.4):
    """뿅: 톡 튀었다가 통통 떨림"""
    t = t_(d)
    f = 390 * 2 ** (1.25 * np.clip(t / 0.1, 0, 1) ** 0.8) * (1 + 0.05 * np.sin(2 * np.pi * 17 * t) * np.clip((t - 0.1) / 0.05, 0, 1))
    return (tone(f, t) + 0.22 * tone(2 * f, t) + 0.08 * tone(3 * f, t)) * att(t, 0.005) * np.clip((0.38 - t) / 0.27, 0, 1) ** 1.2


def vanish(d=1.2):
    """사르르 사라짐: 고운 가루가 위로 흩어지며 멀어짐"""
    t = t_(d)
    env = np.clip(t / 0.12, 0, 1) * np.clip((d - t) / 0.95, 0, 1) ** 1.6
    x = sweep(t, 1700 * 2 ** (1.4 * t / d), 0.5) * env * 0.4
    for k in range(9):
        at = 0.04 + 0.09 * k
        q = t_(min(0.5, d - at))
        f = (1174.7, 1396.9, 1760.0, 2093.0, 2349.3, 2793.8, 3520.0, 4186.0, 4698.6)[k]
        place(x, bell(q, f, 8, 0.26 * 0.86 ** k, ((1, 1), (2.0, 0.12))) * att(q, 0.004) * fade_out(q, 0.25), at)
    return x


# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
ITEMS = (
    ("gp_class_amb", class_amb, 0.4, 4.0, None, "교실 부드러운 잡음(말소리 아님). 이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"),
    ("gp_paper", paper, 0.45, 0.5, 0.2, "사진 종이를 탁 집음(0.2초에 탁)"),
    ("gp_count", count, 0.45, 1.6, 0.02, "하나씩 세는 톡톡(0.19초 간격 8번)"),
    ("gp_sting", sting, 0.5, 1.8, 0.0, "반전 띵(0.17초에 둘째 음)"),
    ("gp_eerie", eerie, 0.42, 2.0, None, "으스스한 유리 울림(1초 부근이 가장 큼)"),
    ("gp_slide", slide, 0.48, 0.8, 0.6, "한 줄 앞으로 스르륵. 0.6초에 멈춤"),
    ("gp_heart", heart, 0.6, 2.0, 0.03, "두근두근(0.03·0.27, 0.98·1.22초). 이어 쓸 때 1.9초마다 놓기"),
    ("gp_step_wood", step_wood, 0.5, 2.0, 0.03, "나무 계단 발소리(0.48초 간격 4걸음)"),
    ("gp_step3", step3, 0.5, 2.0, 0.44, "발소리 셋이 엇갈림(셋째 발은 0.44·1.10·1.75초)"),
    ("gp_creak", creak, 0.48, 1.0, 0.25, "삐걱(0.58초에 되돌아오는 소리)"),
    ("gp_run_wood", run_wood, 0.55, 2.0, 0.02, "나무 계단 뛰기(0.17초 간격 11걸음)"),
    ("gp_wind", wind_, 0.42, 4.0, None, "밤바람. 이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"),
    ("gp_cricket", cricket, 0.4, 4.0, None, "밤 벌레. 이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"),
    ("gp_dust", dust, 0.42, 0.7, 0.06, "먼지 후(바람 소리)"),
    ("gp_box", box, 0.52, 0.9, 0.52, "상자 뚜껑. 0.52초에 달칵 젖혀짐"),
    ("gp_star", star, 0.45, 0.8, 0.17, "배지 반짝(셋째 음 0.17초)"),
    ("gp_slam", slam, 0.65, 0.8, 0.12, "문 벌컥. 0.12초에 쾅"),
    ("gp_snow_step", snow_step, 0.48, 2.0, 0.02, "눈길 뛰기 뽀드득(0.26초 간격 7걸음)"),
    ("gp_snow_wind", snow_wind, 0.45, 4.0, None, "눈바람. 이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"),
    ("gp_warm", warm, 0.48, 1.5, 0.1, "따뜻한 반짝"),
    ("gp_truth", truth, 0.5, 1.5, 0.0, "진실 맑은 울림"),
    ("gp_clap", clap, 0.5, 3.0, 0.4, "박수(0.4초에 다 차오름, 끝 1초 잦아듦)"),
    ("gp_shutter", shutter, 0.55, 0.5, 0.13, "옛 카메라 찰칵(0.02초 찰, 0.13초 칵)"),
    ("gp_bell", bell_, 0.6, 3.0, 0.0, "종탑 큰 종 한 번"),
    ("gp_popper", popper, 0.6, 0.5, 0.01, "폭죽 펑"),
    ("gp_pop", pop, 0.45, 0.3, 0.05, "판 뿅"),
    ("gp_whoosh", whoosh, 0.45, 0.6, 0.29, "장면 전환 휙(0.29초 부근이 가장 큼)"),
    ("gp_comic", comic, 0.45, 0.4, 0.1, "익살 뿅"),
    ("gp_vanish", vanish, 0.45, 1.2, 0.12, "사르르 사라짐"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(2600 + i)
        base.rs.seed(2600 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("gp sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
