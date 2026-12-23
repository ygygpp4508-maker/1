"""30편 효과음 (numpy 로 직접 합성, 녹음 샘플·사람 목소리 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <out>/assets/sfx

드래곤을 중고로 샀어요: ud_*.wav (이름·길이·충격 시점·용도는 아래 ITEMS)
    python make_sfx_ud.py <out_root>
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


# ---------------------------------------------------------------- 배경 (4초 반복)

def wind_sky(d=4.0):
    """하늘 언덕 바람: 높고 트인 바람 + 풀잎"""
    t = t_(d)
    x = wind(t, d, 620, 0.6, 0.7, 1) + 0.18 * wind(t, d, 2700, 0.4, 0.5, 2) + norm(lp(noise(t), 70)) * 0.2
    return x * swell(t, d)


def market(d=4.0):
    """저녁 골목: 낮은 골목 바람 + 등불이 흔들리는 삐걱과 고리 딸랑"""
    t = t_(d)
    x = wind(t, d, 360, 0.5, 0.6, 1) * 0.55 + norm(bp(noise(t), 60, 20)) * 0.12
    for at, a in ((0.55, 0.2), (2.15, 0.17)):
        place(x, lp(groan(0.5, 180, 235, a), 5), at)
    for at, f, a in ((0.95, 1720, 0.16), (1.12, 1910, 0.1), (2.6, 1720, 0.13), (2.78, 1830, 0.08)):
        q = t_(0.5)
        place(x, sum(g * np.sin(2 * np.pi * f * r * q) * np.exp(-q * dc) for r, g, dc in ((1, 0.6, 9), (1.51, 0.3, 13), (2.4, 0.15, 19))) * att(q, 0.002) * fade_out(q, 0.2) * a, at)
    return x * swell(t, d)


def barn(d=4.0):
    """헛간의 밤: 풀벌레 두 마리가 멀리서 번갈아 + 틈새 바람"""
    t = t_(d)
    x = wind(t, d, 420, 0.4, 0.6, 1) * 0.13 + norm(lp(noise(t), 60)) * 0.04
    for f, per, off, a in ((3900, 0.875, 0.12, 0.3), (3250, 1.1667, 0.55, 0.2)):  # 겹쳐 잇는 3.5초 = 4번, 3번
        k = 0
        while off + per * k < d - 0.42:
            q = t_(0.4)
            tr = np.clip(np.sin(2 * np.pi * 22 * q), 0, 1) ** 1.4
            place(x, tone(f * (1 + 0.004 * tr), q) * tr * np.sin(np.pi * q / q[-1]) ** 0.8 * a, off + per * k)
            k += 1
    return x * swell(t, d)


def crowd(d=4.0):
    """대회장: 여러 손뼉이 흩어진 박수 + 깃발 펄럭 (말소리·함성 없음)"""
    t = t_(d)
    x = zeros(d)
    for _ in range(330):
        q = t_(0.05)
        s = norm(bp(noise(q), rs.uniform(12, 24), rs.uniform(4, 7))) * np.exp(-q * rs.uniform(85, 140)) * att(q, 0.0015) * fade_out(q, 0.02)
        place(x, s * rs.uniform(0.08, 0.42) ** 1.2, rs.uniform(0, d - 0.06))
    beat = np.clip(np.sin(2 * np.pi * (18 / 3.5) * t), 0, 1) ** 1.5  # 깃발: 3.5초에 18번
    x += norm(bp(noise(t), 60, 15)) * beat * 0.26 + norm(bp(noise(t), 40, 12)) * 0.05
    return x * swell(t, d)


def rocket(d=4.0):
    """날아가는 불길: 두껍게 뿜는 불 + 장난스럽게 부르르 떠는 낮은 음"""
    t = t_(d)
    p = 2 * np.pi * t / (d - 0.5)
    x = norm(lp(noise(t), 38)) * 0.42 + norm(bp(noise(t), 40, 9)) * 0.3 * (0.75 + 0.25 * flutter(t, 900)) + norm(bp(noise(t), 9, 3)) * 0.06
    s = soft_saw(98 * (1 + 0.04 * np.sin(2 * p) + 0.02 * np.sin(7 * p)), t, 22)
    x += norm(bp(s, 55, 16)) * 0.2 * (0.6 + 0.4 * np.sin(2 * np.pi * (91 / 3.5) * t))
    grains(x, 0.05, d - 0.1, 60, 0.13, 10, 3, 0.003, 0.009)
    return x * swell(t, d)


# ---------------------------------------------------------------- 붕붕이

def run(d=1.5):
    """뒤뚱뒤뚱: 말랑한 발이 좌우로 번갈아 통통 (0.18초 간격 8걸음)"""
    x = zeros(d)
    for k in range(8):
        q = t_(0.16)
        f = 330 if k % 2 else 250
        s = tone(f * 2 ** (0.5 * np.clip(q / 0.05, 0, 1)), q) * np.exp(-q * 30) * 0.42 + thud(q, 135, 90, 28, 40) * 0.42 + norm(bp(noise(q), 20, 5)) * np.exp(-q * 60) * 0.22
        place(x, s * att(q, 0.003) * fade_out(q, 0.07) * (1 if k % 2 == 0 else 0.86), 0.02 + 0.18 * k)
    return x


def pop(d=0.3):
    """고개 쏙: 0.04초에 뽁"""
    t = t_(d)
    f = 380 * 2 ** (1.5 * np.clip(t / 0.07, 0, 1) ** 0.7)
    x = (tone(f, t) + 0.22 * tone(2 * f, t)) * att(t, 0.004) * np.exp(-np.clip(t - 0.05, 0, 1) * 20)
    return (x + sweep(t, 1500, 0.6) * bump(t, 0, 0.12) * 0.18) * tail(t, 0.12)


def puff(d=0.6):
    """푸슉: 힘없이 새는 연기, 끝에 작게 픽"""
    t = t_(d)
    env = np.clip(t / 0.03, 0, 1) * np.exp(-t * 7.5)
    x = sweep(t, 2300 * np.exp(-t * 4) + 480, 0.7) * env * 0.8
    x += tone(300 * np.exp(-t * 3) + 90, t) * env * 0.2
    q = t_(0.16)
    return place(x, sweep(q, 1700 - 5000 * q, 0.5) * bump(q, 0, 0.13, 1.3) * 0.2, 0.4) * tail(t, 0.2)


def toot(t, d, f0, wob, bright=1.0):
    """장난감 나팔 같은 뿌우웅: 입술 떨림처럼 부르르 떠는 톱니파 + 울림통. 전부 합성"""
    u = np.clip(t / d, 0, 1)
    f = f0 * (1 + 0.28 * np.exp(-t * 16) - 0.16 * u + 0.05 * np.sin(2 * np.pi * wob * t) + 0.03 * norm(lp(noise(t), 2600)))
    s = soft_saw(f, t, 30)
    am = 0.62 + 0.38 * np.clip(np.sin(2 * np.pi * np.cumsum(wob * 2.4 * (1 - 0.35 * u)) / SR), -1, 1)
    return (norm(bp(s, 60, 24)) * 0.7 + norm(bp(s, 28, 11)) * 0.55 * bright + tone(f, t) * 0.3) * am


def flame(q, dec, hi=1.0):
    """화르륵 번지는 불길"""
    x = sweep(q, (300 * 2 ** (2.3 * bump(q, 0, 0.5))) * hi, 1.0) * (0.72 + 0.28 * flutter(q, 650)) + norm(lp(noise(q), 45)) * 0.4
    return x * att(q, 0.05) * np.exp(-q * dec)


def fart(d=0.9):
    """뿡 + 화르륵: 0.02초에 짧게 뿡, 0.24초에 불꽃"""
    x = zeros(d)
    q = t_(0.3)
    place(x, toot(q, 0.3, 150, 13) * att(q, 0.008) * np.clip((0.28 - q) / 0.08, 0, 1) * 0.75, 0.02)
    q = t_(d - 0.24)
    place(x, flame(q, 5.2) * 0.75, 0.24)
    return grains(x, 0.34, 0.75, 12, 0.22, 10, 3, 0.003, 0.009) * tail(t_(d), 0.25)


def burn(d=1.5):
    """빨래가 탐: 확 붙어 지글지글, 끝에 재가 사르르"""
    t = t_(d)
    env = np.clip(t / 0.12, 0, 1) ** 1.4 * np.clip((d - t) / 0.9, 0, 1) ** 1.2
    x = sweep(t, 420 * 2 ** (1.2 * bump(t, 0, 0.9)), 1.0) * env * (0.65 + 0.35 * flutter(t, 600)) * 0.6 + norm(lp(noise(t), 48)) * env * 0.35
    x += norm(bp(noise(t), 9, 3)) * env * 0.08
    grains(x, 0.1, 1.2, 48, 0.36, 10, 3, 0.003, 0.009)
    return x * tail(t, 0.35)


def flap(d=1.5):
    """작은 날개 파닥파닥: 0.1초마다 가볍게 (14번)"""
    x = zeros(d)
    for k in range(14):
        q = t_(0.1)
        s = sweep(q, 900 + 260 * (k % 2) + 1500 * q, 0.7) * np.sin(np.pi * (q / 0.1) ** 0.6) ** 1.5 * 0.6 + thud(q, 170, 60, 45, 45) * att(q, 0.004) * fade_out(q, 0.05) * 0.25
        place(x, s * (0.75 + 0.25 * np.sin(np.pi * k / 13)), 0.01 + 0.1 * k)
    return x * tail(t_(d), 0.08)


def push(d=1.5):
    """힘주기: 부르르 떨며 음이 점점 올라가 팽팽해지다 1.42초에 딱 멈춤"""
    t = t_(d)
    u = np.clip(t / 1.42, 0, 1)
    f = 130 * 2 ** (1.15 * u ** 1.6)
    s = soft_saw(f * (1 + 0.012 * np.sin(2 * np.pi * 31 * t)), t, 18)
    trem = 0.55 + 0.45 * np.sin(2 * np.pi * np.cumsum(16 + 16 * u) / SR)
    env = (0.25 + 0.75 * u ** 1.3) * att(t, 0.05) * np.clip((1.46 - t) / 0.05, 0, 1)
    x = (norm(bp(s, 46, 13)) * 0.6 + tone(f * 2, t) * 0.25) * trem * env
    return x + sweep(t, f * 6, 0.5) * env * trem * 0.16


def blast(d=2.5):
    """뿌우웅 + 불기둥: 0.04초에 우렁찬 뿌우웅, 0.5초에 불기둥이 콰아 솟고 길게 뿜음"""
    x = zeros(d)
    q = t_(1.1)
    place(x, toot(q, 1.1, 116, 10, 1.2) * att(q, 0.012) * np.clip((1.06 - q) / 0.5, 0, 1) * 0.62, 0.04)
    q = t_(d - 0.5)
    env = att(q, 0.03) * np.clip((q[-1] - q) / 1.6, 0, 1) ** 1.3
    s = drive(thud(q, 82, 170, 6, 22), 2.6) * 0.42 * att(q, 0.003)
    s += sweep(q, 380 * 2 ** (1.9 * bump(q, 0, 1.3)), 1.1) * env * (0.78 + 0.22 * flutter(q, 700)) * 0.75
    s += norm(lp(noise(q), 40)) * env * 0.42 + norm(bp(noise(q), 11, 3)) * env * 0.09
    place(x, s, 0.5)
    return grains(x, 0.6, 2.1, 40, 0.2, 10, 3, 0.003, 0.009) * tail(t_(d), 0.7)


def snore(d=2.0):
    """새근새근: 들숨 0~0.8초, 날숨 0.95~1.8초. 숨소리와 아주 작은 코 울림 (목소리 아님)"""
    t = t_(d)
    a, b = bump(t, 0.02, 0.82, 1.3), bump(t, 0.95, 1.85, 1.2)
    x = sweep(t, 950 + 500 * t, 0.5) * a * 0.42 + sweep(t, 900 - 220 * (t - 0.95), 0.6) * b * 0.5
    s = soft_saw(185 + 40 * bump(t, 0.02, 0.82), t, 9)
    x += norm(bp(s, 40, 15)) * a * (0.5 + 0.5 * np.sin(2 * np.pi * 24 * t)) * 0.2
    return x + tone(880 - 260 * np.clip((t - 0.95) / 0.8, 0, 1), t) * b ** 1.5 * 0.09


# ---------------------------------------------------------------- 상자와 종이

def box(d=0.6):
    """나무 상자 쿵: 0.03초, 안에서 살짝 덜그럭"""
    x = zeros(d)
    q = t_(d - 0.03)
    place(x, (drive(thud(q, 96, 110, 15, 34), 2.2) * 0.38 + wood(q, 285, 20, 0.8) + norm(bp(noise(q), 18, 5)) * np.exp(-q * 70) * 0.25) * att(q, 0.0015), 0.03)
    for at, f, a in ((0.17, 410, 0.26), (0.27, 370, 0.15)):
        q = t_(0.16)
        place(x, wood(q, f, 40, a) * fade_out(q, 0.07), at)
    return x * tail(t_(d), 0.2)


def open_(d=0.8):
    """뚜껑 삐걱: 끼이익 들려 0.66초에 톡"""
    x = zeros(d)
    place(x, groan(0.6, 150, 330, 0.7, 1.2), 0.03)
    q = t_(0.14)
    return place(x, (wood(q, 310, 40, 0.6) + thud(q, 130, 70, 34, 40) * 0.25) * att(q, 0.002) * fade_out(q, 0.07), 0.66)


def tag(d=0.4):
    """딱지 팔락: 작은 종이가 두 번 팔락"""
    x = zeros(d)
    for at, f, a in ((0.02, 2500, 0.55), (0.17, 2100, 0.4)):
        place(x, scrape(0.14, f, a, 0.7), at)
        q = t_(0.05)
        place(x, norm(bp(noise(q), 11, 3)) * np.exp(-q * 120) * att(q, 0.001) * fade_out(q, 0.02) * a * 0.8, at + 0.05)
    return x


def paper(d=0.4):
    """종이 집기: 사락, 0.22초에 탁 펴짐"""
    x = zeros(d)
    place(x, scrape(0.23, 2000, 0.42, 0.8), 0.0)
    grains(x, 0.02, 0.2, 14, 0.24, 8, 2.4)
    q = t_(0.16)
    return place(x, (norm(bp(noise(q), 15, 3)) * np.exp(-q * 65) * 0.6 + thud(q, 230, 90, 45, 45) * 0.22) * att(q, 0.002) * fade_out(q, 0.07), 0.22)


def write(d=0.8):
    """붓 슥슥: 세 번 긋고 톡 찍음"""
    x = zeros(d)
    for at, L, f, a in ((0.02, 0.2, 1500, 0.55), (0.25, 0.16, 1800, 0.5), (0.43, 0.24, 1350, 0.6)):
        place(x, scrape(L, f, a, 0.6), at)
    q = t_(0.1)
    return place(x, (wood(q, 480, 60, 0.35) + norm(bp(noise(q), 20, 5)) * np.exp(-q * 80) * 0.2) * att(q, 0.002) * fade_out(q, 0.05), 0.69)


def ringing(d):
    """옛날 전화벨: 두 종을 번갈아 때리는 따르르릉 (0~0.85초, 1.05~1.9초)"""
    x = zeros(d)
    for s0 in (0.02, 1.05):
        for k in range(20):
            at = s0 + 0.042 * k
            q = t_(min(0.32, d - at))
            f = 1480 if k % 2 else 1760
            s = sum(g * np.sin(2 * np.pi * f * r * q) * np.exp(-q * dc) for r, g, dc in ((1, 0.5, 15), (2.03, 0.26, 22), (2.98, 0.12, 30)))
            place(x, s * att(q, 0.0015) * fade_out(q, 0.12), at)
    return x


def ring(d=2.0):
    """따르릉: 또렷한 벨"""
    return ringing(d) * tail(t_(d), 0.12)


def ring_box(d=2.0):
    """상자 안의 따르릉: 같은 벨이 나무 상자에 막혀 먹먹하고, 상자가 드르르 떪"""
    t = t_(d)
    r = norm(ringing(d))
    x = lp(r, 26) * 1.0 + lp(r, 11) * 0.22
    s0 = np.where((t > 0.02) & (t < 0.86), 1.0, 0.0) + np.where((t > 1.05) & (t < 1.89), 1.0, 0.0)
    gate = lp(s0, 900)
    buzz = np.clip(np.sin(2 * np.pi * 23.8 * t), 0, 1) ** 3
    x = norm(x) * 0.6 + norm(bp(soft_saw(210.0, t, 10), 60, 20)) * buzz * gate * 0.3 + norm(bp(noise(t), 44, 14)) * buzz * gate * 0.14
    return x * tail(t, 0.12)


def freeze(d=0.6):
    """띵: 딱 굳는 순간"""
    t = t_(d)
    x = bell(t, 1567.98, 7, 0.5, ((1, 1), (2.0, 0.22), (3.01, 0.1))) + tone(1661.2, t) * np.exp(-t * 9) * 0.22
    return (x + wood(t, 620, 60, 0.3)) * att(t, 0.0015) * tail(t, 0.25)


# ---------------------------------------------------------------- 대회와 비행

def take(d=1.5):
    """큰 드래곤 이륙: 0.1초와 0.55초에 큰 날갯짓, 0.95초부터 바람이 멀어짐"""
    t = t_(d)
    x = zeros(d)
    for at, a in ((0.02, 0.9), (0.47, 1.0)):
        q = t_(0.5)
        s = sweep(q, 260 + 700 * bump(q, 0, 0.36), 0.9) * bump(q, 0, 0.42, 1.2) * 0.8 + drive(thud(q, 84, 60, 9, 16), 1.8) * att(q, 0.04) * fade_out(q, 0.2) * 0.32
        place(x, s * a, at)
    return x + sweep(t, 700 * 2 ** (1.1 * np.clip((t - 0.7) / 0.8, 0, 1)), 0.8) * bump(t, 0.65, d, 1.1) * 0.45


def brass(L, f, a=1.0):
    """작은 나팔 한 음"""
    q = t_(L)
    g = f * (1 - 0.05 * np.exp(-q * 40)) * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * q) * np.clip(q / 0.2, 0, 1))
    s = soft_saw(g, q, 12)
    br = np.clip(q / 0.05, 0, 1)
    return (lp(s, 14) * (1 - 0.5 * br) + lp(s, 6) * 0.6 * br) * att(q, 0.018) * np.clip((L - q) / min(0.12, L * 0.5), 0, 1) ** 1.2 * a


def horn(d=1.0):
    """출발 나팔: 빠, 빠아 (둘째 0.26초)"""
    x = zeros(d)
    place(x, brass(0.2, 523.25, 0.8), 0.01)
    for f, a in ((783.99, 0.8), (523.25, 0.35)):
        place(x, brass(0.68, f, a), 0.26)
    return x * tail(t_(d), 0.15)


def goal(d=1.5):
    """결승 팡파르: 빠바밤 빠아, 0.45초에 활짝 + 반짝"""
    x = zeros(d)
    for at, f in ((0.01, 587.33), (0.16, 739.99), (0.3, 880.0)):
        place(x, brass(0.15, f, 0.7), at)
    for f, a in ((1174.7, 0.55), (880.0, 0.4), (587.33, 0.35)):
        place(x, brass(0.9, f, a), 0.45)
    for k, f in enumerate((2349.3, 2960.0, 3520.0)):
        q = t_(0.7)
        place(x, bell(q, f, 7, 0.13, ((1, 1),)) * att(q, 0.003) * fade_out(q, 0.25), 0.47 + 0.09 * k)
    return x * tail(t_(d), 0.35)


def whoosh(d=0.5):
    """장면 전환 휙"""
    t = t_(d)
    u = t / d
    env = np.clip(u / 0.48, 0, 1) ** 1.8 * np.clip((1 - u) / 0.52, 0, 1) ** 1.4
    return (sweep(t, 480 * 2 ** (2.4 * bump(t, 0, d)), 0.7) + 0.25 * sweep(t, 280 + 230 * u, 0.5)) * env


def pass_(d=0.6):
    """스쳐 제침: 0.24초에 슝 지나가며 음이 뚝 내려감"""
    t = t_(d)
    k = 1 / (1 + np.exp((t - 0.24) * 38))
    env = np.where(t < 0.24, np.clip(t / 0.24, 0, 1) ** 2.2, np.exp(-(t - 0.24) * 8.5))
    x = sweep(t, 700 + 1700 * k, 0.65) * env * 0.8
    s = soft_saw(170 + 130 * k, t, 14)
    return (x + norm(bp(s, 40, 12)) * env * 0.3) * tail(t, 0.2)


def crash(d=1.0):
    """건초에 푹: 0.05초에 폭신하게 박히고 지푸라기가 후두둑"""
    x = zeros(d)
    q = t_(d - 0.05)
    place(x, (drive(thud(q, 90, 110, 12, 26), 2.2) * 0.42 + sweep(q, 1700 * np.exp(-q * 6) + 420, 0.95) * np.exp(-q * 9) * 0.75) * att(q, 0.006), 0.05)
    grains(x, 0.08, 0.35, 40, 0.34, 9, 2.6)
    grains(x, 0.35, 0.85, 30, 0.2, 9, 2.6)
    return x * tail(t_(d), 0.25)


def coin(d=0.8):
    """금화: 짤그랑, 여러 닢이 겹침"""
    x = zeros(d)
    for at, f, a in ((0.02, 2350, 0.9), (0.07, 2790, 0.7), (0.15, 2480, 0.6), (0.22, 3060, 0.5), (0.34, 2620, 0.42), (0.47, 2900, 0.28)):
        q = t_(min(0.4, d - at))
        s = sum(g * np.sin(2 * np.pi * f * r * q) * np.exp(-q * dc) for r, g, dc in ((1, 0.55, 15), (1.47, 0.34, 18), (2.09, 0.2, 24)))
        place(x, (s + norm(bp(noise(q), 8, 2.5)) * np.exp(-q * 230) * 0.2) * att(q, 0.001) * fade_out(q, 0.2) * a, at)
    return x * tail(t_(d), 0.2)


# ---------------------------------------------------------------- 물과 마음

def drop(f, L=0.2):
    q = t_(L)
    return (tone(f * (1 + 0.6 * np.clip(q / 0.05, 0, 1)), q) + 0.2 * tone(f * 2.4, q)) * np.exp(-q * 28) * att(q, 0.0025) * fade_out(q, L * 0.4)


def drip(d=1.5):
    """물 똑똑: 0.03, 0.5, 0.95초에 세 방울"""
    x = zeros(d)
    for at, f, a in ((0.03, 1000, 1.0), (0.5, 860, 0.8), (0.95, 1120, 0.9)):
        s = drop(f)
        for k in range(3):
            place(x, (s if k == 0 else lp(s, 8 + 4 * k)) * a * 0.35 ** k, at + 0.09 * k)
    return x * tail(t_(d), 0.25)


def tear(d=0.6):
    """눈물방울 똑: 0.05초에 맑게 떨어져 번짐"""
    x = zeros(d)
    q = t_(0.36)
    s = drop(1080, 0.36) + bell(q, 2160.0, 12, 0.14, ((1, 1),)) * att(q, 0.004) * fade_out(q, 0.15)
    for k in range(4):
        place(x, (s if k == 0 else lp(s, 7 + 4 * k)) * 0.42 ** k, 0.05 + 0.1 * k)
    return x * tail(t_(d), 0.2)


def chord(t, d, notes):
    return sum(a * tone(f * (1 + 0.0015 * np.sin(2 * np.pi * 4 * t + f)), t) for f, a in notes) * bump(t, 0, d, 0.9)


def chimes(x, d, notes, dec, dl=0.006):
    for at, f, a in notes:
        q = t_(d - at)
        place(x, bell(q, f, dec, a, ((1, 1), (2.0, 0.15), (3.0, 0.04))) * att(q, dl), at)
    return x


def sad(d=1.5):
    """쓸쓸함: 낮은 단조 화음 위로 세 음이 천천히 내려감"""
    t = t_(d)
    x = chord(t, d, ((220.0, 0.22), (261.63, 0.2), (329.63, 0.18)))
    return chimes(x, d, ((0.06, 987.77, 0.34), (0.4, 880.0, 0.3), (0.78, 659.26, 0.3)), 3.6) * tail(t, 0.6)


def warm(d=1.5):
    """따뜻한 울림: 포근한 화음 위로 부드럽게 올라가는 세 음"""
    t = t_(d)
    x = chord(t, d, ((277.18, 0.26), (349.23, 0.22), (415.3, 0.22), (554.37, 0.13)))
    return chimes(x, d, ((0.08, 1108.7, 0.27), (0.3, 1396.9, 0.27), (0.52, 1661.2, 0.27)), 4) * tail(t, 0.6)


def truth(d=1.5):
    """진실: 부드러운 현이 열리고 0.45초에 맑은 한 음, 이어 높은 답"""
    t = t_(d)
    v = 1 + 0.003 * np.sin(2 * np.pi * 5 * t) * np.clip(t / 0.5, 0, 1)
    x = sum(a * lp(soft_saw(f * v, t, 8), 26) for f, a in ((233.08, 0.2), (349.23, 0.15), (466.16 * 1.002, 0.1))) * bump(t, 0, d, 0.9)
    return chimes(x, d, ((0.45, 1046.5, 0.5), (0.68, 1396.9, 0.28)), 3.4, 0.003) * tail(t, 0.6)


def comic(d=0.4):
    """익살 삐용: 통 내려갔다 올라옴"""
    t = t_(d)
    f = 620 * 2 ** (-0.8 * np.sin(np.pi * np.clip(t / 0.26, 0, 1)) + 0.35 * np.clip((t - 0.2) / 0.1, 0, 1))
    return (tone(f, t) + 0.24 * tone(2 * f, t) + 0.07 * tone(3 * f, t)) * att(t, 0.004) * np.exp(-t * 6) * tail(t, 0.14)


def sting(d=1.0):
    """반전 띵: 맑은 두 음이 겹쳐 멈칫, 아래에 낮은 쿵"""
    t = t_(d)
    x = bell(t, 830.61, 4, 0.5, ((1, 1), (2.0, 0.26), (3.01, 0.1))) * att(t, 0.0015)
    q = t_(d - 0.12)
    place(x, bell(q, 1244.5, 4.2, 0.42, ((1, 1), (2.0, 0.2))) * att(q, 0.0015), 0.12)
    return (x + drive(thud(t, 104, 70, 6, 20), 1.9) * att(t, 0.004) * 0.32) * tail(t, 0.45)


def heart(d=2.0):
    """두근두근: 쿵쿵, 쿵쿵 (1초 간격)"""
    x = zeros(d)
    for at, f, a in ((0.03, 82, 1.0), (0.27, 95, 0.7), (1.03, 82, 1.0), (1.27, 95, 0.7)):
        q = t_(0.34)
        s = drive(thud(q, f, 70, 13, 26), 3.2) * 0.45 + tone(f * 4.4 * (1 + 0.4 * np.exp(-q * 40)), q) * np.exp(-q * 21) * 0.42 + norm(bp(noise(q), 50, 18)) * np.exp(-q * 45) * 0.2
        place(x, s * att(q, 0.005) * fade_out(q, 0.15) * a, at)
    return x * tail(t_(d), 0.2)


# 이름, 함수, 피크, 길이(초), 충격 시점(초, 없으면 None), 용도
LOOP = "이어 쓸 때 3.5초마다 놓기(0.5초 겹침)"
ITEMS = (
    ("ud_wind", wind_sky, 0.42, 4.0, None, "하늘 언덕 바람. " + LOOP),
    ("ud_market", market, 0.42, 4.0, None, "저녁 장터 골목 바람과 등불. " + LOOP),
    ("ud_barn", barn, 0.4, 4.0, None, "헛간의 밤 벌레와 바람. " + LOOP),
    ("ud_crowd", crowd, 0.45, 4.0, None, "대회장 박수와 깃발(말소리·함성 없음). " + LOOP),
    ("ud_run", run, 0.48, 1.5, 0.02, "뒤뚱뒤뚱 발소리(0.18초 간격 8걸음)"),
    ("ud_box", box, 0.55, 0.6, 0.03, "상자 쿵"),
    ("ud_open", open_, 0.45, 0.8, 0.66, "뚜껑 삐걱. 0.03초부터 끼익, 0.66초에 톡"),
    ("ud_pop", pop, 0.45, 0.3, 0.04, "고개 쏙"),
    ("ud_puff", puff, 0.45, 0.6, 0.03, "입에서 푸슉, 연기만"),
    ("ud_fart", fart, 0.55, 0.9, 0.02, "짧은 뿡(0.02초) + 불꽃 화르륵(0.24초)"),
    ("ud_burn", burn, 0.5, 1.5, 0.12, "빨래 타는 소리"),
    ("ud_tag", tag, 0.42, 0.4, 0.07, "딱지 팔락"),
    ("ud_ring", ring, 0.5, 2.0, 0.02, "옛날 전화벨 따르릉(0.02초, 1.05초 두 번)"),
    ("ud_ring_box", ring_box, 0.45, 2.0, 0.02, "상자 안에서 먹먹한 같은 벨. ud_ring 과 박자가 같음"),
    ("ud_freeze", freeze, 0.5, 0.6, 0.0, "딱 굳음 띵"),
    ("ud_paper", paper, 0.45, 0.4, 0.22, "종이 집어 펴기. 0.22초에 탁"),
    ("ud_flap", flap, 0.42, 1.5, 0.03, "작은 날개 파닥(0.1초 간격 14번)"),
    ("ud_take", take, 0.55, 1.5, 0.2, "큰 드래곤 이륙. 날갯짓 0.2초·0.65초, 이후 멀어짐"),
    ("ud_horn", horn, 0.5, 1.0, 0.26, "출발 나팔 빠(0.01초) 빠아(0.26초)"),
    ("ud_push", push, 0.48, 1.5, 1.42, "부르르 힘주기. 1.42초에 딱 멈춤, 바로 뒤에 ud_blast"),
    ("ud_blast", blast, 0.65, 2.5, 0.5, "뿌우웅(0.04초) + 불기둥(0.5초)"),
    ("ud_rocket", rocket, 0.5, 4.0, None, "날아가는 불길. " + LOOP),
    ("ud_whoosh", whoosh, 0.45, 0.5, 0.24, "장면 전환 휙(0.24초 부근이 가장 큼)"),
    ("ud_pass", pass_, 0.52, 0.6, 0.24, "옆을 스쳐 제침. 0.24초"),
    ("ud_goal", goal, 0.55, 1.5, 0.45, "결승 팡파르. 0.45초에 활짝"),
    ("ud_crash", crash, 0.58, 1.0, 0.05, "건초에 푹"),
    ("ud_coin", coin, 0.45, 0.8, 0.02, "금화 짤그랑"),
    ("ud_write", write, 0.42, 0.8, 0.02, "붓 슥슥(0.02·0.25·0.43초), 0.69초에 톡"),
    ("ud_drip", drip, 0.42, 1.5, 0.03, "물 똑똑(0.03·0.5·0.95초)"),
    ("ud_sad", sad, 0.45, 1.5, 0.06, "쓸쓸한 울림"),
    ("ud_warm", warm, 0.48, 1.5, 0.08, "따뜻한 울림"),
    ("ud_truth", truth, 0.48, 1.5, 0.45, "진실이 드러남. 0.45초에 맑은 음"),
    ("ud_comic", comic, 0.45, 0.4, 0.0, "익살 삐용"),
    ("ud_sting", sting, 0.52, 1.0, 0.0, "반전 띵(0.12초에 둘째 음)"),
    ("ud_heart", heart, 0.55, 2.0, 0.03, "두근두근(1초 간격 두 번). 2초마다 놓으면 이어짐"),
    ("ud_tear", tear, 0.42, 0.6, 0.05, "눈물방울 똑"),
    ("ud_snore", snore, 0.4, 2.0, None, "새근새근 숨소리. 2초마다 놓으면 이어짐"),
)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for i, (name, fn, pk, *_) in enumerate(ITEMS):
        # 소리마다 시드를 따로 잡아, 하나를 고쳐도 나머지는 그대로
        rs.seed(3000 + i)
        base.rs.seed(3000 + i)
        x = np.asarray(fn(), dtype=np.float64)
        save(os.path.join(out, name + ".wav"), edge(hp(x, 0.443 * SR / 18)), pk)
    print("ud sfx ok", len(ITEMS))


if __name__ == "__main__":
    main()
