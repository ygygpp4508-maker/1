"""31편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

무덤에서 깨어난 왕의 첫 출근: kw_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_kw.py <out_root>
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
# 가게 문 종, 불 켜짐, 따뜻한 울림이 같은 세 음을 나눠 씀 (파-도-라, 이 영상을 위해 지은 순서와 박자)
LAMP = (698.46, 1046.5, 880.0)


def metal(q, f, dec, a=1.0, parts=((1, 0.6), (1.47, 0.4), (2.09, 0.3), (2.56, 0.18), (3.7, 0.1))):
    """쇠가 부딪는 소리: 어긋난 배음"""
    s = sum(g * np.sin(2 * np.pi * f * r * q) * np.exp(-q * dec * (1 + 0.4 * k)) for k, (r, g) in enumerate(parts))
    return (s + norm(bp(noise(q), 9, 2.6)) * np.exp(-q * 240) * 0.2) * att(q, 0.001) * a


def clink(L, f, a=1.0, dec=17):
    """그릇이 닿는 소리: 사기그릇의 어긋난 배음"""
    q = t_(L)
    s = sum(g * np.sin(2 * np.pi * f * r * q) * np.exp(-q * dec * (1 + 0.6 * k)) for k, (r, g) in enumerate(((1, 0.6), (1.62, 0.34), (2.41, 0.2), (3.3, 0.08))))
    return (s + norm(bp(noise(q), 10, 3)) * np.exp(-q * 210) * 0.18) * att(q, 0.0012) * fade_out(q, L * 0.5) * a


def cave(x, times=(0.11, 0.23, 0.37), g=0.3, k=10):
    """돌방 울림: 점점 어두워지는 되울림을 겹침"""
    y = x.copy()
    for i, dl in enumerate(times):
        place(y, lp(x, k * (1 + i)) * g * 0.62 ** i, dl)
    return y


# ---------------------------------------------------------------- 무덤

def stone(d=1.5):
    """돌뚜껑: 굵게 드르르 밀리다 1.18초에 쿵 떨어짐"""
    t = t_(d)
    env = np.clip(t / 0.08, 0, 1) * np.clip((1.2 - t) / 0.12, 0, 1)
    rub = 0.45 + 0.55 * np.clip(0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(17 + 9 * t / d) / SR + 2 * norm(lp(noise(t), 2600))), 0, 1)
    x = (drive(lp(noise(t), 60), 2.6) * 0.5 + norm(bp(noise(t), 60, 18)) * 0.6 + sweep(t, 900 + 500 * t, 0.8) * 0.22) * rub * env
    place(x, groan(1.05, 48, 66, 0.35), 0.06)
    grains(x, 0.1, 1.15, 50, 0.22, 12, 4)
    q = t_(d - 1.18)
    place(x, (drive(thud(q, 70, 150, 11, 26), 2.8) * 0.75 + wood(q, 300, 26, 0.5) + norm(bp(noise(q), 34, 9)) * np.exp(-q * 26) * 0.5) * att(q, 0.003), 1.18)
    return x * tail(t, 0.2)


def tomb_air(d=4.0):
    """무덤 울림: 낮고 텅 빈 공기, 멀리서 웅"""
    t = t_(d)
    x = wind(t, d, 190, 0.35, 0.5, 1) * 0.6 + norm(lp(noise(t), 95)) * 0.35
    x += norm(bp(noise(t), 66, 58)) * 0.3 + 0.13 * wind(t, d, 760, 0.5, 0.35, 2)
    return x * swell(t, d)


def drip(d=0.6):
    """물방울: 0.04초에 똑, 돌방에 두세 번 되울림"""
    x = zeros(d)
    q = t_(0.16)
    s = (tone(760 * (1 + 0.9 * np.clip(q / 0.045, 0, 1)), q) + 0.25 * tone(1900, q)) * np.exp(-q * 34) * att(q, 0.002) * fade_out(q, 0.06)
    place(x, s, 0.04)
    return cave(x, (0.12, 0.23, 0.35), 0.42, 7) * tail(t_(d), 0.2)


def bats(d=1.0):
    """날갯짓: 가죽 같은 날개 세 쌍이 퍼덕이며 지나감"""
    x = zeros(d)
    for rate, off, f, a in ((15, 0.0, 760, 1.0), (18.5, 0.06, 1050, 0.7), (13, 0.17, 620, 0.75)):
        for k in range(int((d - off - 0.1) * rate)):
            at = off + k / rate + rs.uniform(0, 0.008)
            q = t_(0.062)
            s = sweep(q, f * (1.5 - 9 * q), 0.6) * np.sin(np.pi * q / q[-1]) ** 1.5 + 0.35 * thud(q, 150, 80, 40, 60) * fade_out(q, 0.02) * att(q, 0.004)
            place(x, s * a * rs.uniform(0.75, 1), at)
    t = t_(d)
    return x * (0.25 + 0.75 * bump(t, -0.1, 1.05, 1.1)) * tail(t, 0.25)


def torch(d=4.0):
    """횃불: 펄럭이는 불길 + 가끔 타닥"""
    t = t_(d)
    x = norm(lp(noise(t), 40)) * (0.16 + 0.34 * flutter(t, 3800) ** 1.6) + norm(bp(noise(t), 26, 8)) * 0.13 * (0.3 + 0.7 * flutter(t, 2200))
    crackle(x, d, 11, 0.4)
    return x * swell(t, d)


def crackle(x, d, cnt, amp):
    """불티 타닥"""
    for at in np.linspace(0.12, d - 0.25, cnt) + rs.uniform(-0.09, 0.09, cnt):
        q = t_(0.04)
        s = (tone(rs.uniform(800, 2100), q) * 0.45 + norm(bp(noise(q), 13, 3.5)) * 0.55) * np.exp(-q * rs.uniform(120, 230)) * att(q, 0.001) * fade_out(q, 0.014)
        place(x, s * rs.uniform(0.3, 1) * amp, max(at, 0))
    return x


def echo(d=1.2):
    """메아리 여운: 큰 소리가 돌방에 부딪혀 세 번 되돌아오며 사그라짐 (목소리 없음)"""
    t = t_(d)
    gap = 0.17 * d / 1.2
    x = zeros(d)
    q = t_(0.3)
    hit = sweep(q, 520 - 500 * q, 0.7) * np.exp(-q * 13) * 0.8 + thud(q, 185, 60, 13, 24) * 0.55 + tone(277, q) * np.exp(-q * 14) * 0.25
    hit = hit * att(q, 0.012) * fade_out(q, 0.12)
    for k in range(5):
        place(x, lp(hit, 9 + 9 * k) * 0.66 ** k, 0.02 + gap * k * (1 + 0.04 * k))
    x += norm(bp(noise(t), 70, 26)) * np.exp(-t * 5.2 / d) * att(t, 0.03) * 0.16
    return x * tail(t, 0.45 * d)


# ---------------------------------------------------------------- 걸음

def steps(d=2.0):
    """돌바닥 걸음: 0.5초 간격 4걸음, 돌방에 살짝 울림"""
    x = zeros(d)
    for k in range(4):
        q = t_(0.2)
        s = thud(q, 125 if k % 2 else 112, 110, 30, 46) * 0.42 + wood(q, 640 if k % 2 else 590, 48, 0.7) + norm(bp(noise(q), 18, 5)) * np.exp(-q * 75) * 0.4
        place(x, s * att(q, 0.002) * fade_out(q, 0.08) * (1 if k % 2 == 0 else 0.86), 0.03 + 0.5 * k)
        place(x, scrape(0.1, 1900, 0.1, 0.8), 0.09 + 0.5 * k)
    return cave(x, (0.07, 0.15), 0.22, 14) * tail(t_(d), 0.12)


def steps_store(d=2.0):
    """가게 바닥 걸음: 0.5초 간격 4걸음, 매끈한 바닥에 토박토박"""
    x = zeros(d)
    for k in range(4):
        q = t_(0.15)
        s = thud(q, 165 if k % 2 else 150, 90, 38, 55) * 0.36 + wood(q, 840 if k % 2 else 780, 62, 0.6) + norm(bp(noise(q), 12, 4)) * np.exp(-q * 110) * 0.26
        place(x, s * att(q, 0.002) * fade_out(q, 0.06) * (1 if k % 2 == 0 else 0.86), 0.03 + 0.5 * k)
    for at in (0.6, 1.62):  # 밑창이 아주 작게 뽀득
        q = t_(0.05)
        place(x, tone(1500 + 5200 * q, q) * np.sin(np.pi * q / q[-1]) ** 2 * 0.05, at)
    return x * tail(t_(d), 0.1)


def march(d=1.5):
    """씩씩거리는 빠른 걸음: 0.24초 간격 6걸음 + 옷자락 펄럭"""
    x = zeros(d)
    for k in range(6):
        at = 0.02 + 0.24 * k
        q = t_(0.2)
        s = drive(thud(q, 104 if k % 2 else 94, 130, 24, 40), 2.4) * 0.36 + wood(q, 440, 40, 0.75) + norm(bp(noise(q), 24, 6)) * np.exp(-q * 55) * 0.45
        place(x, s * att(q, 0.002) * fade_out(q, 0.08) * (1 if k % 2 == 0 else 0.88), at)
        place(x, scrape(0.14, 1050 + 180 * (k % 2), 0.2, 0.7), at + 0.08)
    return x * tail(t_(d), 0.1)


# ---------------------------------------------------------------- 가게

def door(d=0.9):
    """자동문: 0.03초 달칵, 스르륵 미끄러져 0.74초에 톡 멈춤"""
    t = t_(d)
    u = np.clip((t - 0.04) / 0.7, 0, 1)
    env = np.sin(np.pi * u ** 0.8) ** 0.7
    x = sweep(t, 900 * 2 ** (0.9 * np.sin(np.pi * u)), 0.8) * env * 0.42 + norm(lp(noise(t), 46)) * env * 0.2
    x += (tone(150 + 95 * np.sin(np.pi * u) ** 0.8, t) + 0.4 * tone(2 * (150 + 95 * np.sin(np.pi * u) ** 0.8), t)) * env * 0.13
    for at, f, a in ((0.03, 760, 0.35), (0.74, 330, 0.6)):
        q = t_(0.14)
        place(x, (wood(q, f, 50, a) + thud(q, 140, 70, 40, 50) * a * 0.4) * att(q, 0.0015) * fade_out(q, 0.06), at)
    return x * tail(t, 0.08)


def chime(d=1.0):
    """가게 문 종: 직접 지은 세 음 파-도-라 (0.02, 0.17, 0.40초, 짧고-길고-여운). 작은 놋종 음색"""
    x = zeros(d)
    for at, f, a in zip((0.02, 0.17, 0.40), LAMP, (0.8, 0.85, 1.0)):
        q = t_(d - at)
        place(x, bell(q, f, 4.6, a * 0.6, ((1, 1), (2.0, 0.22), (2.76, 0.12), (4.1, 0.04))) * att(q, 0.0025), at)
    return x * tail(t_(d), 0.45)


def beep(d=0.2):
    """스캐너 삑: 0.01초, 짧고 부드러운 한 음"""
    x = zeros(d)
    q = t_(0.11)
    return place(x, (tone(1865, q) + 0.18 * tone(3730, q)) * att(q, 0.004) * fade_out(q, 0.03), 0.01)


def hum(d=4.0):
    """냉장고 웅: 낮은 전기 울림. 3.5초마다 놓을 때 겹친 곳의 크기가 변하지 않게 음마다 1/4 바퀴 어긋나게 맞춤"""
    t = t_(d)
    x = norm(lp(noise(t), 70)) * 0.12 + norm(bp(noise(t), 40, 16)) * 0.05
    for f, a in ((120, 0.26), (180, 0.1), (240, 0.26), (360, 0.2), (480, 0.11), (600, 0.06)):
        fr = (np.round(f * 3.5) + 0.25) / 3.5
        x += a * np.sin(2 * np.pi * fr * t + f)
    return x * swell(t, d)


def register(d=0.6):
    """계산대 땡: 0.02초 맑은 종, 0.05초 서랍이 스륵 톡"""
    x = zeros(d)
    q = t_(d - 0.02)
    place(x, bell(q, 1975.5, 7, 0.62, ((1, 1), (2.01, 0.3), (3.02, 0.12))) * att(q, 0.0015), 0.02)
    place(x, scrape(0.16, 1300, 0.16, 0.8), 0.05)
    q = t_(0.16)
    place(x, (wood(q, 290, 40, 0.45) + thud(q, 135, 80, 32, 46) * 0.3) * fade_out(q, 0.07), 0.2)
    return x * tail(t_(d), 0.25)


def coin(d=0.5):
    """동전: 0.02초에 짤랑, 두 번 작게 튐"""
    x = zeros(d)
    for at, f, a in ((0.02, 2650, 0.8), (0.055, 3320, 0.45), (0.17, 2700, 0.42), (0.27, 2780, 0.24)):
        q = t_(min(0.3, d - at))
        place(x, metal(q, f, 17, a, ((1, 0.6), (1.52, 0.35), (2.2, 0.12))) * fade_out(q, 0.12), at)
    return x


def paper(d=0.4):
    """봉투 바스락: 0.03초부터"""
    x = zeros(d)
    grains(x, 0.02, 0.3, 46, 0.6, 14, 3.2, 0.006, 0.026)
    for at, f, a in ((0.02, 2300, 0.45), (0.16, 1800, 0.4)):
        place(x, scrape(0.13, f, a, 0.9), at)
    return x * tail(t_(d), 0.14)


def steam(d=1.0):
    """찜기 김: 0.04초 뚜껑 달각, 0.08초 푸슈우"""
    t = t_(d)
    q = t_(d - 0.08)
    x = zeros(d)
    place(x, sweep(q, 3600 * np.exp(-q * 1.6) + 900, 1.0) * att(q, 0.05) * np.exp(-q * 3.6) * 0.75 + norm(lp(noise(q), 40)) * att(q, 0.06) * np.exp(-q * 5) * 0.25, 0.08)
    q = t_(0.2)
    place(x, metal(q, 880, 26, 0.3) * fade_out(q, 0.09) + wood(q, 420, 50, 0.22) * fade_out(q, 0.09), 0.04)
    return x * tail(t, 0.4)


def bite(d=0.4):
    """찐빵 한 입: 0.04초에 폭신하게 앙"""
    x = zeros(d)
    q = t_(0.2)
    s = sweep(q, 780 - 1900 * q, 0.7) * np.sin(np.pi * (q / q[-1]) ** 0.55) ** 1.5 * (0.6 + 0.4 * flutter(q, 240)) * 0.6
    place(x, (s + tone(250 * 2 ** (0.5 * np.clip(q / 0.07, 0, 1)), q) * np.exp(-q * 24) * 0.42 + thud(q, 160, 70, 28, 40) * 0.35) * att(q, 0.005) * fade_out(q, 0.08), 0.04)
    q = t_(0.12)
    return place(x, sweep(q, 1150 - 2500 * q, 0.6) * np.sin(np.pi * q / q[-1]) ** 1.5 * 0.2, 0.22)


# ---------------------------------------------------------------- 불을 끄고 켜고

def click(f, up):
    x = zeros(0.3)
    for at, g, a in ((0.03, f, 0.5), (0.062, f * (1.35 if up else 0.7), 1.0)):
        q = t_(0.12)
        s = wood(q, g, 95, 0.7) + metal(q, g * 2.3, 90, 0.25) + thud(q, 170, 110, 48, 70) * 0.35
        place(x, s * att(q, 0.0008) * fade_out(q, 0.06) * a, at)
    return x


def click_off():
    """스위치 끔: 0.03초 딸, 0.06초 깍 (아래로 내려가는 낮은 소리)"""
    return click(820, False)


def click_on():
    """스위치 켬: 0.03초 딸, 0.06초 깍 (위로 올라가는 밝은 소리)"""
    return click(900, True)


def powerdown(d=1.6):
    """전등과 냉장고가 스르르 꺼짐: 웅 소리가 느려지며 가라앉고 1.3초에 작게 툭"""
    t = t_(d)
    r = np.clip(t / 1.35, 0, 1)
    k = 2 ** (-2.2 * r ** 1.5)
    env = np.clip((1.4 - t) / 1.4, 0, 1) ** 0.9 * att(t, 0.03)
    x = sum(a * tone(f * k, t) for f, a in ((240, 0.3), (361, 0.24), (480, 0.2), (724, 0.12), (960, 0.07))) * env
    x += sweep(t, 1900 * 2 ** (-3 * r), 0.7) * env * 0.16 + norm(lp(noise(t), 60)) * env * 0.12
    q = t_(0.2)
    place(x, (wood(q, 240, 34, 0.24) + thud(q, 95, 60, 24, 34) * 0.16) * att(q, 0.002) * fade_out(q, 0.1), 1.3)
    return x * tail(t, 0.2)


def powerup(d=1.4):
    """다시 켜짐: 웅 하고 올라와 0.6초에 따뜻한 화음(문 종과 같은 세 음)이 열림"""
    t = t_(d)
    r = np.clip(t / 0.6, 0, 1)
    k = 2 ** (-1.6 * (1 - r) ** 1.5)
    env = r ** 1.2 * np.where(t < 0.6, 1, np.exp(-(t - 0.6) * 2.6))
    x = sum(a * tone(f * k, t) for f, a in ((174.61, 0.3), (261.63, 0.22), (349.23, 0.2), (523.25, 0.1))) * env
    x += sweep(t, 420 * 2 ** (2 * r), 0.7) * env * 0.12
    for i, f in enumerate(LAMP):
        q = t_(d - 0.6 - 0.04 * i)
        place(x, bell(q, f, 3.6, 0.26, ((1, 1), (2.0, 0.14))) * att(q, 0.008), 0.6 + 0.04 * i)
    return x * tail(t, 0.5)


def ignite(d=0.8):
    """등불 켜짐: 0.05초 칙, 0.14초 화르르, 이어 포근하게 남음"""
    t = t_(d)
    x = zeros(d)
    place(x, scrape(0.1, 4200, 0.32, 0.7), 0.04)
    q = t_(d - 0.14)
    s = sweep(q, 620 * np.exp(-q * 3) + 260, 0.9) * att(q, 0.035) * np.exp(-q * 6) * 0.8 + thud(q, 105, 70, 11, 16) * att(q, 0.02) * 0.4
    s += norm(lp(noise(q), 40)) * np.exp(-q * 3.5) * att(q, 0.05) * 0.2 * (0.4 + 0.6 * flutter(q, 1600))
    s += (tone(349.23, q) + 0.6 * tone(523.25, q)) * bump(q, 0, q[-1], 1.2) * 0.12
    return place(x, s, 0.14) * tail(t, 0.3)


# ---------------------------------------------------------------- 바깥과 천 년 전

def night_wind(d=4.0):
    """밤바람: 조용하고 낮은 바람"""
    t = t_(d)
    return (wind(t, d, 360, 0.5, 0.65, 1) + norm(lp(noise(t), 75)) * 0.24 + 0.12 * wind(t, d, 1500, 0.4, 0.4, 2)) * swell(t, d)


def snowwind(d=4.0):
    """흉년 눈바람: 휘이잉 높게 우는 매서운 바람 + 싸락눈"""
    t = t_(d)
    x = wind(t, d, 620, 0.7, 0.55, 1) * 0.8 + wind(t, d, 1250, 0.6, 0.16, 1) * 0.42 + norm(lp(noise(t), 60)) * 0.2
    x += norm(bp(noise(t), 6, 3)) * 0.05 * (0.4 + 0.6 * flutter(t, 3000))
    grains(x, 0.05, d - 0.1, 70, 0.07, 6, 2.4, 0.003, 0.008)
    return x * swell(t, d)


def fire(d=4.0):
    """부뚜막 불: 아궁이 안에서 낮고 포근하게 타는 장작"""
    t = t_(d)
    x = norm(lp(noise(t), 58)) * (0.26 + 0.1 * flutter(t, 3000)) + norm(bp(noise(t), 36, 12)) * 0.12 * (0.6 + 0.4 * flutter(t, 1700))
    crackle(x, d, 22, 0.42)
    for at in (0.7, 1.9, 2.9):
        q = t_(0.13)
        place(x, wood(q, rs.uniform(300, 460), 44, 0.4) * fade_out(q, 0.06), at)
    return x * swell(t, d)


def boil(d=4.0):
    """가마솥 보글보글: 걸쭉한 죽이 끓는 둥근 거품 + 낮은 김"""
    t = t_(d)
    x = norm(lp(noise(t), 60)) * 0.16 + norm(bp(noise(t), 20, 7)) * 0.045
    drops(x, 0.0, d - 0.16, 62, 170, 420, 0.42, 0.06, 0.14, 0.8, 22)
    return drops(x, 0.0, d - 0.1, 34, 480, 900, 0.16, 0.03, 0.07, 0.6, 40) * swell(t, d)


def crowd(d=3.0):
    """북적이는 가게: 여러 사람 발소리, 그릇, 봉투 (말소리 없음)"""
    x = zeros(d)
    for off, gap, f, a in ((0.03, 0.46, 150, 0.6), (0.2, 0.39, 180, 0.42), (0.11, 0.53, 130, 0.5), (0.33, 0.33, 205, 0.32)):
        at, k = off, 0
        while at < d - 0.2:
            q = t_(0.14)
            place(x, (thud(q, f * (1 + 0.08 * (k % 2)), 80, 36, 52) * 0.7 + wood(q, f * 4.6, 80, 0.26) + norm(bp(noise(q), 14, 4)) * np.exp(-q * 100) * 0.2) * att(q, 0.002) * fade_out(q, 0.06) * a * rs.uniform(0.75, 1), at)
            at, k = at + gap * rs.uniform(0.94, 1.06), k + 1
    for at, f, a in ((0.25, 1520, 0.32), (0.7, 1880, 0.22), (1.02, 1440, 0.3), (1.5, 2010, 0.2), (1.86, 1600, 0.3), (2.35, 1790, 0.24)):
        place(x, clink(min(0.32, d - at), f, a, 16), at)
    for at in (0.45, 1.25, 2.1):
        place(x, paper() * 0.42, at)
    t = t_(d)
    return x * att(t, 0.1) * tail(t, 0.4)


def armor(d=0.7):
    """철컥: 0.03초 쇠가 맞물리고 0.13초에 묵직하게, 뒤에 짤그랑"""
    x = zeros(d)
    for at, f, dec, a in ((0.03, 690, 24, 0.6), (0.13, 470, 15, 1.0), (0.27, 1150, 24, 0.24), (0.36, 980, 24, 0.17)):
        q = t_(min(0.42, d - at))
        s = metal(q, f, dec, a) + (thud(q, 105, 110, 20, 34) * 0.55 * a if at < 0.2 else 0)
        place(x, s * fade_out(q, 0.16), at)
    return x * tail(t_(d), 0.2)


# ---------------------------------------------------------------- 시간과 마음

def clock(d=2.0):
    """시계 똑딱: 0.5초 간격 네 번 (똑, 딱, 똑, 딱). 2초마다 놓으면 이어짐"""
    x = zeros(d)
    for k in range(4):
        q = t_(0.13)
        place(x, (wood(q, 1240 if k % 2 == 0 else 930, 62, 0.8) + thud(q, 240, 90, 45, 60) * 0.2) * fade_out(q, 0.07), 0.02 + 0.5 * k)
    return x


def midnight(d=2.5):
    """열두 시 종: 0.03초에 낮고 둥근 종 한 번, 길게 여운"""
    t = t_(d)
    q = t_(d - 0.03)
    s = sum(a * np.sin(2 * np.pi * f * q) * np.exp(-q * k) for f, a, k in (
        (98.0, 0.22, 0.9), (196.0, 0.38, 1.1), (196.7, 0.18, 1.1), (233.1, 0.22, 1.6), (293.7, 0.2, 2.0), (392.0, 0.42, 1.7), (523.3, 0.2, 2.6), (784.0, 0.12, 4.0)))
    x = zeros(d)
    place(x, s * att(q, 0.004) + (wood(q, 310, 34, 0.24) + thud(q, 92, 60, 14, 26) * 0.2) * att(q, 0.002), 0.03)
    return x * tail(t, 1.0)


def flash(d=1.0):
    """기억이 번쩍: 거꾸로 차오르다 0.22초에 환하게 터지고 반짝임이 흩어짐"""
    t = t_(d)
    r = np.clip(t / 0.22, 0, 1)
    env = np.where(t < 0.22, r ** 2.2, np.exp(-np.clip(t - 0.22, 0, 9) * 5.5))
    x = sweep(t, 700 * 2 ** (2.6 * r), 0.8) * env * 0.5
    q = t_(d - 0.22)
    s = sum(a * tone(f, q) * np.exp(-q * k) for f, a, k in ((587.33, 0.3, 3.5), (880.0, 0.3, 3.5), (1318.5, 0.24, 4.5), (1975.5, 0.14, 6), (2637.0, 0.08, 7)))
    place(x, s * att(q, 0.003) + drive(thud(q, 92, 90, 9, 22), 1.9) * att(q, 0.004) * 0.35, 0.22)
    return x * tail(t, 0.4)


def heart(d=2.0):
    """심장: 쿵쿵, 쿵쿵 (1초 간격). 2초마다 놓으면 이어짐"""
    x = zeros(d)
    for at, f, a in ((0.03, 74, 1.0), (0.3, 86, 0.68), (1.03, 74, 1.0), (1.3, 86, 0.68)):
        q = t_(0.36)
        s = drive(thud(q, f, 75, 12, 26), 3.2) * 0.45 + tone(f * 4.2 * (1 + 0.4 * np.exp(-q * 40)), q) * np.exp(-q * 20) * 0.42 + norm(bp(noise(q), 50, 18)) * np.exp(-q * 45) * 0.2
        place(x, s * att(q, 0.005) * fade_out(q, 0.16) * a, at)
    return x * tail(t_(d), 0.2)


def tear(d=0.6):
    """눈물방울 똑: 0.05초에 맑게, 살짝 번짐"""
    x = zeros(d)
    q = t_(0.32)
    s = (tone(880 * (1 + 0.5 * np.clip(q / 0.05, 0, 1)), q) + 0.18 * tone(2093, q)) * np.exp(-q * 20) * att(q, 0.003) * fade_out(q, 0.13)
    for k in range(4):
        place(x, (s if k == 0 else lp(s, 7 + 4 * k)) * 0.38 ** k, 0.05 + 0.12 * k)
    return x * tail(t_(d), 0.2)


def warm(d=1.5):
    """따뜻한 울림: 포근한 화음 위로 문 종과 같은 세 음이 천천히"""
    t = t_(d)
    x = sum(a * tone(f * (1 + 0.0015 * np.sin(2 * np.pi * 4 * t)), t) for f, a in ((174.61, 0.16), (261.63, 0.22), (349.23, 0.24), (440.0, 0.18))) * bump(t, 0, d, 0.9)
    for at, f in zip((0.08, 0.3, 0.55), LAMP):
        q = t_(d - at)
        place(x, bell(q, f, 3.8, 0.3, ((1, 1), (2.0, 0.14))) * att(q, 0.006), at)
    return x * tail(t, 0.6)


def truth(d=1.5):
    """깨달음: 부드러운 현이 열리고 0.45초에 맑은 한 음, 이어 한 음 더 높이"""
    t = t_(d)
    v = 1 + 0.003 * np.sin(2 * np.pi * 5 * t) * np.clip(t / 0.5, 0, 1)
    x = sum(a * lp(soft_saw(f * v, t, 8), 26) for f, a in ((220.0, 0.2), (329.63, 0.15), (440.0 * 1.002, 0.12))) * bump(t, 0, d, 0.9)
    for at, f, a in ((0.45, 987.77, 0.5), (0.72, 1318.5, 0.34)):
        q = t_(d - at)
        place(x, bell(q, f, 3.4, a, ((1, 1), (2.0, 0.2), (3.0, 0.06))) * att(q, 0.003), at)
    return x * tail(t, 0.6)


def comic(d=0.4):
    """익살 뿅: 0초 높은 음에서 0.15초 낮은 음으로 삐끗"""
    x = zeros(d)
    for at, f0, a in ((0.0, 700, 0.9), (0.15, 390, 1.0)):
        q = t_(min(0.24, d - at))
        f = f0 * 2 ** (0.7 * np.clip(q / 0.05, 0, 1) - 0.35 * np.clip((q - 0.05) / 0.12, 0, 1))
        place(x, (tone(f, q) + 0.25 * tone(2 * f, q)) * att(q, 0.004) * np.exp(-q * 13) * fade_out(q, 0.1) * a, at)
    return x


def sting(d=0.8):
    """반전 띵: 0초 맑은 음, 0.1초에 둘째 음, 아래에 낮은 쿵"""
    t = t_(d)
    x = bell(t, 1046.5, 4.6, 0.5, ((1, 1), (2.0, 0.26), (3.01, 0.1))) * att(t, 0.0015)
    q = t_(d - 0.1)
    place(x, bell(q, 1396.9, 4.8, 0.42, ((1, 1), (2.0, 0.2))) * att(q, 0.0015), 0.1)
    x += drive(thud(t, 104, 70, 7, 20), 1.9) * att(t, 0.004) * 0.32
    return x * tail(t, 0.4)


def whoosh(d=0.5):
    """장면 전환 휙: 0.23초 부근이 가장 큼"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.46, 0, 1) ** 1.8 * np.clip((1 - u) / 0.54, 0, 1) ** 1.4
    return (sweep(t, 520 * 2 ** (2.2 * bump(t, 0, d)), 0.7) + 0.25 * sweep(t, 300 + 260 * u, 0.5)) * env


# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
LOOP = "이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"
ITEMS = (
    ("kw_stone", stone, 0.62, 1.5, 1.18, "돌뚜껑이 드르르 밀림(0.05초부터), 1.18초에 쿵"),
    ("kw_tomb_air", tomb_air, 0.42, 4.0, None, "무덤 울림. " + LOOP),
    ("kw_drip", drip, 0.42, 0.6, 0.04, "무덤 물방울 똑"),
    ("kw_bats", bats, 0.48, 1.0, None, "박쥐 날갯짓. 가운데(0.4~0.65초)가 가장 큼"),
    ("kw_torch", torch, 0.42, 4.0, None, "횃불. " + LOOP),
    ("kw_echo", echo, 0.5, 1.2, 0.02, "외침 뒤 메아리 여운. 대사가 끝나는 순간에 놓기"),
    ("kw_echo_long", lambda: echo(3.0), 0.5, 3.0, 0.02, "kw_echo 의 3초짜리 긴 버전"),
    ("kw_steps", steps, 0.5, 2.0, 0.03, "돌바닥 걸음(0.5초 간격 4걸음). 2초마다 놓으면 이어짐"),
    ("kw_steps_store", steps_store, 0.45, 2.0, 0.03, "가게 바닥 걸음(0.5초 간격 4걸음). 2초마다 놓으면 이어짐"),
    ("kw_march", march, 0.58, 1.5, 0.02, "씩씩거리는 빠른 걸음(0.24초 간격 6걸음)"),
    ("kw_door", door, 0.48, 0.9, 0.03, "자동문 스르륵. 0.74초에 톡 멈춤"),
    ("kw_chime", chime, 0.5, 1.0, 0.02, "가게 문 종. 직접 지은 세 음 파-도-라(0.02·0.17·0.40초)"),
    ("kw_beep", beep, 0.42, 0.2, 0.01, "스캐너 삑"),
    ("kw_hum", hum, 0.4, 4.0, None, "냉장고 웅. " + LOOP),
    ("kw_wind", night_wind, 0.42, 4.0, None, "밤바람. " + LOOP),
    ("kw_snowwind", snowwind, 0.48, 4.0, None, "흉년 눈바람. " + LOOP),
    ("kw_fire", fire, 0.42, 4.0, None, "부뚜막 불. " + LOOP),
    ("kw_boil", boil, 0.42, 4.0, None, "가마솥 보글보글. " + LOOP),
    ("kw_coin", coin, 0.45, 0.5, 0.02, "동전 짤랑"),
    ("kw_paper", paper, 0.42, 0.4, 0.03, "봉투 바스락"),
    ("kw_steam", steam, 0.45, 1.0, 0.08, "찜기 김. 0.04초 뚜껑, 0.08초 푸슈우"),
    ("kw_bite", bite, 0.45, 0.4, 0.04, "찐빵 한 입"),
    ("kw_click_off", click_off, 0.55, 0.3, 0.06, "스위치 끔(낮아짐). 0.06초에 깍"),
    ("kw_powerdown", powerdown, 0.5, 1.6, 0.0, "전등과 냉장고가 스르르 꺼짐. 1.3초에 작게 툭"),
    ("kw_click_on", click_on, 0.55, 0.3, 0.06, "스위치 켬(높아짐). 0.06초에 깍"),
    ("kw_powerup", powerup, 0.5, 1.4, 0.6, "다시 켜짐. 0.6초에 가장 환함"),
    ("kw_flash", flash, 0.58, 1.0, 0.22, "기억이 번쩍. 0.22초"),
    ("kw_heart", heart, 0.55, 2.0, 0.03, "심장 쿵쿵(1초 간격 두 번). 2초마다 놓으면 이어짐"),
    ("kw_clock", clock, 0.42, 2.0, 0.02, "시계 똑딱(0.5초 간격 네 번). 2초마다 놓으면 이어짐"),
    ("kw_midnight", midnight, 0.55, 2.5, 0.03, "열두 시 낮은 종 한 번"),
    ("kw_ignite", ignite, 0.5, 0.8, 0.14, "등불 켜짐. 0.05초 칙, 0.14초 화르르"),
    ("kw_crowd", crowd, 0.48, 3.0, None, "북적이는 가게. 발소리·그릇·봉투(말소리 없음)"),
    ("kw_register", register, 0.48, 0.6, 0.02, "계산대 땡. 0.2초에 서랍 톡"),
    ("kw_armor", armor, 0.55, 0.7, 0.13, "갑옷 철컥. 0.13초가 묵직한 소리"),
    ("kw_tear", tear, 0.42, 0.6, 0.05, "눈물방울 똑"),
    ("kw_warm", warm, 0.48, 1.5, 0.08, "따뜻한 울림. 문 종과 같은 세 음"),
    ("kw_truth", truth, 0.48, 1.5, 0.45, "깨달음. 0.45초에 맑은 음"),
    ("kw_comic", comic, 0.45, 0.4, 0.0, "익살 뿅(0·0.15초 두 번)"),
    ("kw_sting", sting, 0.52, 0.8, 0.0, "반전 띵(0.1초에 둘째 음)"),
    ("kw_whoosh", whoosh, 0.45, 0.5, 0.23, "장면 전환 휙(0.23초 부근이 가장 큼)"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(3100 + i)
        base.rs.seed(3100 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("kw sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
