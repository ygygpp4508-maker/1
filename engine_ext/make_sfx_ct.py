"""16편 효과음 (numpy 로 직접 합성, 녹음 샘플 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <engine>/assets/sfx

ct_hammer_clang(모루 망치 깡), ct_forge_fire(화덕 불 루프 6초), ct_rain(빗소리 루프 6초), ct_meow(짧은 야옹, 합성),
ct_purr(골골 4초 루프), ct_stone_crack(봉인석 쩌적), ct_dark_thunder(검은 번개 콰르릉), ct_bone_rattle(해골 달그락),
ct_blade_snap(검 부러짐 챙-깡), ct_door_smash(문 부서짐 콰직), ct_flex_slash(휘는 검 휘익+챙), ct_spring_ping(휘었다 튀는 띠잉),
ct_body_thud(벽에 부딪힘 쿵), ct_silver_charge(은빛 모이는 소리), ct_moon_slash(거대한 초승달 베기), ct_seal_lock(봉인 쾅+울림),
ct_curse_release(저주 풀림 반짝), ct_crowd_chatter(장터 웅성 루프 8초)
    python make_sfx_ct.py <engine_root>
루프(ct_forge_fire, ct_rain, ct_purr, ct_crowd_chatter)는 끝과 처음이 이어지도록 만들고 앞뒤 페이드를 넣지 않음.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_sfx import SR, save  # noqa: E402
from make_sfx_nj import edge, hp, lp, t_  # noqa: E402
import make_sfx_sp as SP  # noqa: E402

rs = np.random.RandomState(16)


def place(x, y, at):
    s = int(at * SR)
    e = min(len(x), s + len(y))
    if e > s:
        x[s:e] += y[:e - s]
    return x


def bp(x, k_lo, k_hi):
    """대역통과: k_hi(높은 차단) ~ k_lo(낮은 차단) 사이"""
    return lp(hp(x, k_lo), k_hi)


def att(t, a):
    return np.minimum(1, t / a)


def reverb(x, dec=2.5, mix=0.3, k=3):
    """짧은 방 울림: 지수 감쇠 노이즈와 FFT 합성곱"""
    L = int(min(2.5, 6.0 / dec) * SR)
    q = np.arange(L) / SR
    ir = lp(rs.randn(L), k) * np.exp(-q * dec)
    ir[: int(0.012 * SR)] = 0
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    n = len(x) + L
    m = 1 << int(np.ceil(np.log2(n)))
    y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[:len(x)]
    return x + y * mix * (np.abs(x).max() / (np.abs(y).max() + 1e-9))


def ring(t, f0, dec, partials=((1.0, 1.0), (2.76, 0.5), (5.40, 0.28), (8.93, 0.14), (1.51, 0.3)), amp=1.0):
    """금속 막대/모루 비조화 배음"""
    return amp * sum(a * np.sin(2 * np.pi * f0 * r * t + rs.uniform(0, 6)) * np.exp(-t * dec * (0.8 + 0.5 * k))
                     for k, (r, a) in enumerate(partials))


# ---------------------------------------------------------------- 대장간

def hammer_clang(d=1.5):
    """망치가 모루를 때림: 짧은 딱 + 높은 모루 울림 + 작은 되튐(두 번째 가벼운 땅)"""
    x = np.zeros(int(d * SR))
    for at, a in ((0.0, 1.0), (0.16, 0.22)):
        q = t_(d - at)
        hit = hp(rs.randn(len(q)), 3) * np.exp(-q * 110) * 1.3
        body = np.sin(2 * np.pi * 180 * q) * np.exp(-q * 30) * 0.5
        tone = ring(q, 1630, 2.6, ((1.0, 1.0), (1.47, 0.55), (2.63, 0.4), (3.91, 0.22), (5.2, 0.1))) * att(q, 0.0015)
        place(x, (hit + body + tone * 0.7) * a, at)
    return reverb(x, 4.5, 0.18)


def forge_fire(d=6.0):
    """화덕 불: 낮은 화르르 + 바람 숨결 + 탁탁 튀는 불티 (루프)"""
    pad = 1.0
    t = t_(d + pad)
    N = len(t)
    n = rs.randn(N)
    breath = 0.75 + 0.25 * np.sin(2 * np.pi * 0.35 * t) + 0.12 * np.sin(2 * np.pi * 0.9 * t + 1.3)
    roar = lp(n, 60) * 6.0 * breath
    hiss = bp(rs.randn(N), 6, 2) * 0.05 * breath
    flutter = bp(rs.randn(N), 40, 10) * 0.5 * (0.6 + 0.4 * np.abs(lp(rs.randn(N), 3000) * 60))  # 일렁이는 불꽃 결
    x = roar + flutter + hiss
    for _ in range(int(9 * (d + pad))):  # 불티 탁탁
        s = int(rs.uniform(0, d + pad - 0.02) * SR)
        e = int(rs.uniform(0.002, 0.007) * SR)
        q = np.arange(e) / SR
        x[s:s + e] += hp(rs.randn(e), 4) * np.exp(-q * 900) * rs.uniform(0.15, 0.6)
    return SP.loopify(x, d)


def rain(d=6.0):
    """빗소리: 넓은 쏴아 + 가까운 빗방울 톡톡 + 처마 물방울 (루프)"""
    pad = 1.0
    t = t_(d + pad)
    N = len(t)
    wash = bp(rs.randn(N), 12, 2) * 0.9 + lp(rs.randn(N), 25) * 1.2
    wash *= 1 + 0.08 * np.sin(2 * np.pi * 0.23 * t)
    x = wash
    for _ in range(int(140 * (d + pad))):  # 작은 빗방울
        s = int(rs.uniform(0, d + pad - 0.02) * SR)
        e = int(0.012 * SR)
        q = np.arange(e) / SR
        f = rs.uniform(1800, 5000)
        x[s:s + e] += np.sin(2 * np.pi * f * q) * np.exp(-q * rs.uniform(400, 900)) * rs.uniform(0.05, 0.3)
    for _ in range(int(2.5 * (d + pad))):  # 처마 물방울 (똑)
        s = int(rs.uniform(0, d + pad - 0.1) * SR)
        e = int(0.08 * SR)
        q = np.arange(e) / SR
        f = rs.uniform(700, 1300) * (1 + 0.6 * np.exp(-q * 60))
        x[s:s + e] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-q * 45) * rs.uniform(0.2, 0.45)
    return SP.loopify(x, d)


# ---------------------------------------------------------------- 고양이

def meow(d=0.8):
    """합성 야옹: 성대 톱니파 + '이-아-오' 로 움직이는 포먼트"""
    t = t_(d)
    L = 0.62
    u = np.clip(t / L, 0, 1)
    f0 = 520 + 260 * np.sin(np.pi * np.clip(u * 1.25, 0, 1)) - 140 * u ** 2
    f0 *= 1 + 0.012 * np.sin(2 * np.pi * 6 * t)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    # 포먼트 (Hz): 처음 '미' -> '아' -> '우'
    F1 = np.interp(u, (0, 0.25, 0.6, 1), (450, 1000, 900, 550))
    F2 = np.interp(u, (0, 0.25, 0.6, 1), (2400, 1700, 1400, 1000))
    F3 = 3000
    v = np.zeros(len(t))
    for k in range(1, 22):
        fk = k * f0
        g = (np.exp(-((fk - F1) / 260) ** 2) + 0.7 * np.exp(-((fk - F2) / 330) ** 2) + 0.25 * np.exp(-((fk - F3) / 400) ** 2))
        v += g * np.sin(k * ph) / k ** 0.6
    env = np.clip(t / 0.05, 0, 1) ** 1.5 * np.clip((L - t) / 0.18, 0, 1) ** 1.2
    breath = bp(rs.randn(len(t)), 8, 2) * 0.03 * env
    return reverb((v + breath) * env, 9, 0.08)


def purr(d=4.0):
    """골골: 약 26Hz 로 떨리는 낮은 숨결, 들숨/날숨 번갈아 (루프)"""
    pad = 0.8
    t = t_(d + pad)
    N = len(t)
    rate = 26 + 1.5 * np.sin(2 * np.pi * 0.5 * t)
    pulse = (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(rate) / SR)) ** 3
    breath_cyc = 1.0  # 들숨+날숨 한 쌍 = 1초 -> d 안에 정수번 들어감
    cyc = (t % breath_cyc) / breath_cyc
    inhale = cyc < 0.45
    benv = np.where(inhale, np.sin(np.pi * cyc / 0.45) * 0.65, np.sin(np.pi * (cyc - 0.45) / 0.55))
    benv = 0.12 + 0.88 * np.clip(benv, 0, 1)
    n = rs.randn(N)
    body = lp(n, 120) * 9 + np.sin(2 * np.pi * np.cumsum(rate) / SR) * 0.25
    air = bp(rs.randn(N), 40, 8) * 1.2
    x = (body + air * 0.4) * pulse * benv
    x = lp(x, 10)
    return SP.loopify(x - lp(x, 1000), d)


# ---------------------------------------------------------------- 봉인·마왕

def stone_crack(d=1.8):
    """봉인석에 금: 빨라지는 쩍쩍 균열 + 큰 쩌적 + 낮은 바위 울림"""
    x = np.zeros(int(d * SR))
    times = [0.0, 0.22, 0.38, 0.5, 0.58, 0.64, 0.69, 0.73]
    for k, at in enumerate(times):
        e = int(rs.uniform(0.02, 0.05) * SR)
        q = np.arange(e) / SR
        sn = bp(rs.randn(e), 30, 2) * np.exp(-q * rs.uniform(60, 140))
        place(x, sn * (0.35 + 0.08 * k), at)
    q = t_(0.6)
    big = (bp(rs.randn(len(q)), 40, 2) * 1.4 + hp(rs.randn(len(q)), 3) * 0.6) * np.exp(-q * 12) * att(q, 0.001)
    place(x, big, 0.78)
    q = t_(d - 0.78)
    rumble = lp(rs.randn(len(q)), 150) * 14 * np.exp(-q * 2.5) * att(q, 0.01)
    place(x, rumble, 0.78)
    q = t_(0.3)
    for _ in range(18):  # 돌가루 부스스
        place(x, hp(rs.randn(int(0.004 * SR)), 4) * rs.uniform(0.05, 0.2), 0.85 + rs.uniform(0, 0.7))
    return reverb(x, 2.2, 0.35)


def dark_thunder(d=3.4):
    """검은 번개: 지직 전기 + 날카로운 꽝 + 길게 구르는 우르릉 + 낮고 어두운 웅"""
    t = t_(d)
    x = np.zeros(len(t))
    q = t_(0.25)  # 지직 전기 (번개 내려오기)
    flick = np.repeat(rs.uniform(0.2, 1.0, int(0.25 * 120) + 1), SR // 120)[:len(q)]
    zap = lp(np.sign(np.sin(2 * np.pi * 120 * q)), 3) * 0.15 * flick
    zap += hp(rs.randn(len(q)), 2) * flick * 0.45
    place(x, zap * np.clip(q / 0.25, 0, 1) ** 2, 0.0)
    q = t_(0.5)  # 꽝
    crack = hp(rs.randn(len(q)), 2) * np.exp(-q * 18) * 1.6 + bp(rs.randn(len(q)), 30, 3) * np.exp(-q * 8) * 1.2
    place(x, crack * att(q, 0.0008), 0.25)
    q = t_(d - 0.25)  # 우르릉 (진폭이 출렁이며 구름)
    roll = lp(rs.randn(len(q)), 200) * 22
    wob = 0.6 + 0.4 * lp(rs.randn(len(q)), 4000) * 40
    roll *= np.clip(wob, 0.2, 1.3) * np.exp(-q * 1.1) * att(q, 0.03)
    place(x, roll, 0.25)
    dark = sum(np.sin(2 * np.pi * f * t) for f in (41.2, 43.65, 61.7)) * 0.18
    dark *= np.clip((t - 0.25) / 0.2, 0, 1) * np.exp(-np.maximum(0, t - 0.25) * 0.9)
    return reverb(x + dark, 1.4, 0.3, 6)


def bone_rattle(d=1.3):
    """해골 달그락: 마른 뼈 딱딱 부딪는 짧은 나무소리가 무더기로"""
    x = np.zeros(int(d * SR))
    pos = 0.0
    while pos < d - 0.15:
        n = rs.randint(2, 5)
        for j in range(n):
            e = int(0.03 * SR)
            q = np.arange(e) / SR
            f = rs.uniform(1100, 2600)
            click = (np.sin(2 * np.pi * f * q) * 0.8 + np.sin(2 * np.pi * f * 1.73 * q) * 0.4) * np.exp(-q * rs.uniform(180, 320))
            click += hp(rs.randn(e), 3) * np.exp(-q * 500) * 0.5
            place(x, click * rs.uniform(0.4, 1.0), pos + j * rs.uniform(0.012, 0.03))
        pos += rs.uniform(0.06, 0.13)
    t = t_(d)
    return reverb(x * np.minimum(1, (d - t) / 0.3), 8, 0.12)


def blade_snap(d=1.8):
    """검 부러짐: 날카로운 챙(비명 같은 금속) + 딱 끊김 + 두 조각이 다른 높이로 울림 + 바닥에 떨어지는 쨍그랑"""
    x = np.zeros(int(d * SR))
    q = t_(0.2)
    strain = np.sin(2 * np.pi * np.cumsum(2400 + 900 * q / 0.2) / SR) * np.clip(q / 0.2, 0, 1) ** 2 * 0.25
    place(x, strain, 0.0)
    q = t_(d - 0.2)
    snap = hp(rs.randn(len(q)), 2) * np.exp(-q * 90) * 1.6
    r1 = ring(q, 2150, 3.5) * 0.6
    r2 = ring(q, 3320, 5.0) * 0.35
    place(x, (snap + r1 + r2) * att(q, 0.0008), 0.2)
    for at, f, a in ((0.95, 2900, 0.35), (1.07, 2500, 0.2), (1.15, 3100, 0.12)):  # 조각이 떨어져 튐
        q = t_(0.5)
        place(x, (ring(q, f, 9) + hp(rs.randn(len(q)), 3) * np.exp(-q * 120)) * a * att(q, 0.001), at)
    return reverb(x, 3.5, 0.2)


def door_smash(d=2.0):
    """문 부서짐: 쿵 + 나무 콰직(쪼개지는 찢김) + 판자 조각들 우당탕"""
    x = np.zeros(int(d * SR))
    q = t_(0.7)
    boom = np.sin(2 * np.pi * np.cumsum(110 * np.exp(-q * 4) + 45) / SR) * np.exp(-q * 7) * 1.4
    place(x, boom * att(q, 0.002), 0.0)
    q = t_(0.45)
    sn = np.zeros(len(q))
    for _ in range(70):  # 나무 쪼개지는 뚝뚝 찢김
        s = int(rs.uniform(0, 0.38) * SR)
        e = int(rs.uniform(0.003, 0.012) * SR)
        sn[s:s + e] += bp(rs.randn(e), 12, 2) * rs.uniform(0.3, 1.0) * np.exp(-np.arange(e) / (0.003 * SR))
    sn += bp(rs.randn(len(q)), 20, 3) * np.exp(-q * 9) * 0.8
    place(x, sn, 0.01)
    for k in range(9):  # 판자 떨어지는 소리 (나무 공명)
        at = 0.45 + k * rs.uniform(0.07, 0.15)
        if at > d - 0.3:
            break
        q = t_(0.25)
        f = rs.uniform(180, 420)
        plank = (np.sin(2 * np.pi * f * q) + 0.5 * np.sin(2 * np.pi * f * 2.3 * q)) * np.exp(-q * 30)
        plank += bp(rs.randn(len(q)), 15, 3) * np.exp(-q * 60) * 0.8
        place(x, plank * rs.uniform(0.25, 0.6) * np.exp(-k * 0.15), at)
    return reverb(x, 4.0, 0.25)


# ---------------------------------------------------------------- 휘는 검

def flex_slash(d=1.0):
    """휘는 검 베기: 휘익(바람) + 끝에서 짧게 챙(살짝 휘청이는 음높이)"""
    t = t_(d)
    n = rs.randn(len(t))
    sw = np.clip(t / 0.32, 0, 1)
    env = np.sin(np.pi * sw) ** 1.6 * (t < 0.32)
    whoosh = (lp(hp(n, 10), 3) * (1 - sw) + lp(hp(n, 4), 2) * sw) * env * 1.3
    x = whoosh
    q = t_(d - 0.24)
    wob = 1 + 0.015 * np.sin(2 * np.pi * 11 * q) * np.exp(-q * 5)
    tone = sum(a * np.sin(2 * np.pi * np.cumsum(f * wob) / SR) * np.exp(-q * dc)
               for f, a, dc in ((2480, 1.0, 5), (3720, 0.45, 7), (5150, 0.25, 9), (1760, 0.3, 6)))
    hit = hp(rs.randn(len(q)), 2) * np.exp(-q * 150) * 0.8
    place(x, (tone * 0.55 + hit) * att(q, 0.001), 0.24)
    return x


def spring_ping(d=1.4):
    """휘었다 튀어 오르는 띠잉: 금속 판이 튕기며 출렁이는 음높이 (끝으로 갈수록 흔들림이 잦아듦)"""
    t = t_(d)
    wob = 1 + 0.07 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 3.2)
    f = 880 * (1 + 0.25 * np.exp(-t * 25)) * wob
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = (np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.2 * np.sin(3.02 * ph) + 0.12 * np.sin(4.1 * ph)) * np.exp(-t * 2.8)
    pluck = hp(rs.randn(len(t)), 3) * np.exp(-t * 200) * 0.6
    return (x * 0.7 + pluck) * att(t, 0.002)


def body_thud(d=0.9):
    """벽에 부딪힘: 둔한 쿵(낮은 음) + 퍽 + 벽 판자 흔들림"""
    t = t_(d)
    f = 95 * np.exp(-t * 6) + 45
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * 1.4
    puff = bp(rs.randn(len(t)), 25, 4) * np.exp(-t * 35) * 0.9
    x = (boom + puff) * att(t, 0.0015)
    for at in (0.07, 0.14, 0.2):
        q = t_(0.12)
        place(x, bp(rs.randn(len(q)), 10, 3) * np.exp(-q * 50) * 0.12, at)
    return reverb(x, 7, 0.12, 10)


def silver_charge(d=2.2):
    """은빛이 모임: 아래에서 위로 오르는 맑은 화음 + 반짝 가루가 촘촘해짐 + 끝에 작은 딩"""
    t = t_(d)
    u = np.clip(t / (d - 0.35), 0, 1)
    x = np.zeros(len(t))
    for f0 in (440.0, 554.37, 659.25, 880.0):
        f = f0 * 2 ** (u ** 2 * 1.0)
        x += np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.18
    x *= u ** 1.6
    sh = np.zeros(len(t))
    k = 0
    while True:  # 반짝 가루 (점점 촘촘)
        at = d * 0.95 * (1 - (1 - k / 70) ** 0.5) if k < 70 else None
        if at is None:
            break
        q = t_(0.35)
        fr = rs.uniform(2500, 7000)
        place(sh, np.sin(2 * np.pi * fr * q) * np.exp(-q * 18) * att(q, 0.004) * rs.uniform(0.05, 0.15) * (0.3 + 0.7 * at / d), at)
        k += 1
    air = lp(hp(rs.randn(len(t)), 6), 2) * u ** 2 * 0.25
    x = x + sh + air
    x *= np.exp(-np.maximum(0, t - (d - 0.35)) * 10)
    q = t_(0.5)
    place(x, ring(q, 1760, 4, ((1, 1.0), (2.0, 0.3), (3.0, 0.12))) * 0.35 * att(q, 0.002), d - 0.4)
    return reverb(x, 2.5, 0.25)


def moon_slash(d=2.4):
    """거대한 초승달 베기: 커다란 휘이익 + 밝은 은빛 화음 '쩡' + 낮은 쿵 울림"""
    t = t_(d)
    n = rs.randn(len(t))
    sw = np.clip(t / 0.55, 0, 1)
    env = np.sin(np.pi * sw) ** 1.4 * (t < 0.55)
    whoosh = (lp(hp(n, 30), 6) * (1 - sw) + lp(hp(n, 5), 2) * sw) * env * 2.0
    x = whoosh
    q = t_(d - 0.42)
    chord = sum(a * np.sin(2 * np.pi * f * q + rs.uniform(0, 6)) * np.exp(-q * dc)
                for f, a, dc in ((1318.5, 1.0, 1.8), (1975.5, 0.7, 2.2), (2637.0, 0.5, 2.6), (3951.0, 0.25, 3.5), (659.25, 0.5, 1.6)))
    hit = hp(rs.randn(len(q)), 2) * np.exp(-q * 70) * 1.3
    boom = np.sin(2 * np.pi * np.cumsum(70 * np.exp(-q * 3) + 38) / SR) * np.exp(-q * 3.5) * 1.3
    place(x, (chord * 0.45 + hit + boom) * att(q, 0.001), 0.42)
    return reverb(x, 1.6, 0.35)


def seal_lock(d=3.4):
    """봉인 닫힘: 묵직한 쾅 + 낮은 종처럼 길게 웅웅 울림 + 사슬/자물쇠 철컥"""
    t = t_(d)
    x = np.zeros(len(t))
    q = t_(0.18)
    click = (ring(q, 1400, 25) * 0.6 + hp(rs.randn(len(q)), 3) * np.exp(-q * 200)) * att(q, 0.001)
    place(x, click * 0.5, 0.0)
    place(x, click * 0.4, 0.08)
    q = t_(d - 0.2)
    boom = np.sin(2 * np.pi * np.cumsum(80 * np.exp(-q * 5) + 42) / SR) * np.exp(-q * 4) * 1.6
    thud = bp(rs.randn(len(q)), 40, 5) * np.exp(-q * 20) * 1.0
    bellf = 98.0
    gong = sum(a * np.sin(2 * np.pi * bellf * r * q + rs.uniform(0, 6)) * np.exp(-q * dc)
               for r, a, dc in ((1.0, 1.0, 0.9), (2.0, 0.5, 1.3), (2.76, 0.35, 1.6), (4.07, 0.2, 2.2), (5.43, 0.1, 3.0)))
    gong *= 1 + 0.08 * np.sin(2 * np.pi * 3.2 * q)  # 웅웅 맥놀이
    place(x, (boom + thud + gong * 0.55) * att(q, 0.002), 0.2)
    x *= np.minimum(1, (d - t) / 0.6)
    return reverb(x, 1.2, 0.3, 5)


def curse_release(d=2.4):
    """저주 풀림: 어두운 숨 빠지는 슈욱 + 올라가는 반짝 종소리 + 맑은 마지막 딩"""
    t = t_(d)
    x = np.zeros(len(t))
    q = t_(0.7)
    f = 160 * np.exp(-q * 2.5) + 60
    dark = (lp(rs.randn(len(q)), 30) * 3 + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3) * np.sin(np.pi * q / 0.7) ** 2
    place(x, dark * 0.7, 0.0)
    q = t_(0.9)
    air = lp(hp(rs.randn(len(q)), 5), 2) * np.sin(np.pi * q / 0.9) ** 2 * 0.5
    place(x, air, 0.35)
    notes = (1046.5, 1318.5, 1568.0, 2093.0, 2637.0, 3136.0)
    for k, fn in enumerate(notes):
        q = t_(1.2)
        place(x, ring(q, fn, 3.5, ((1, 1.0), (2.0, 0.25), (3.0, 0.1))) * 0.28 * att(q, 0.002), 0.45 + 0.09 * k)
    for _ in range(30):
        q = t_(0.3)
        place(x, np.sin(2 * np.pi * rs.uniform(3000, 7500) * q) * np.exp(-q * 20) * att(q, 0.004) * rs.uniform(0.03, 0.1), rs.uniform(0.5, 1.6))
    q = t_(1.0)
    place(x, ring(q, 2093.0, 2.5, ((1, 1.0), (2.0, 0.3), (3.0, 0.12))) * 0.35 * att(q, 0.002), 1.15)
    x *= np.minimum(1, (d - t) / 0.4)
    return reverb(x, 2.0, 0.25)


# ---------------------------------------------------------------- 장터

def crowd_chatter(d=8.0):
    """장터 웅성: 알아들을 수 없는 모음 웅얼거림 여러 겹(남녀 섞임) + 쇠붙이 땡그랑 + 발소리 (루프)"""
    pad = 1.0
    tt = t_(d + pad)
    N = len(tt)
    x = np.zeros(N)
    vowels = ((700, 1200), (400, 2000), (300, 800), (500, 1700), (600, 1000), (350, 2300))
    for k in range(26):
        f0 = rs.uniform(100, 150) if k % 2 == 0 else rs.uniform(190, 280)
        vib = 1 + 0.06 * np.sin(2 * np.pi * rs.uniform(2, 5) * tt + rs.uniform(0, 6))
        ph = 2 * np.pi * np.cumsum(f0 * vib) / SR
        v = vowels[rs.randint(len(vowels))]
        voice = sum((1 / h) * np.sin(h * ph) * sum(np.exp(-((h * f0 - fm) / 180) ** 2) for fm in v) for h in range(1, 18))
        syll = np.clip(np.sin(2 * np.pi * rs.uniform(3, 5.5) * tt + rs.uniform(0, 6)), 0, 1) ** 1.5
        phrase = np.clip(np.sin(2 * np.pi * rs.uniform(0.1, 0.3) * tt + rs.uniform(0, 6)) + 0.2, 0, 1)
        x += voice * syll * phrase * rs.uniform(0.3, 1.0) * 0.4
    x = lp(x, 5)
    x += lp(rs.randn(N), 18) * 1.4
    for _ in range(int(1.2 * (d + pad))):  # 멀리 쇠붙이 땡그랑 / 망치 똑
        s = rs.uniform(0, d + pad - 0.5)
        q = t_(0.45)
        place(x, ring(q, rs.uniform(1200, 2400), 8) * 0.25 * att(q, 0.001), s)
    for _ in range(int(4 * (d + pad))):  # 돌길 발소리
        s = int(rs.uniform(0, d + pad - 0.03) * SR)
        e = int(0.02 * SR)
        x[s:s + e] += bp(rs.randn(e), 15, 4) * np.exp(-np.arange(e) / (0.004 * SR)) * rs.uniform(0.1, 0.3)
    return SP.loopify(x, d)


LOOPS = ("ct_forge_fire", "ct_rain", "ct_purr", "ct_crowd_chatter")
ITEMS = (("ct_hammer_clang", hammer_clang, 0.6), ("ct_forge_fire", forge_fire, 0.4), ("ct_rain", rain, 0.4),
         ("ct_meow", meow, 0.5), ("ct_purr", purr, 0.5), ("ct_stone_crack", stone_crack, 0.7),
         ("ct_dark_thunder", dark_thunder, 0.8), ("ct_bone_rattle", bone_rattle, 0.5), ("ct_blade_snap", blade_snap, 0.6),
         ("ct_door_smash", door_smash, 0.75), ("ct_flex_slash", flex_slash, 0.55), ("ct_spring_ping", spring_ping, 0.45),
         ("ct_body_thud", body_thud, 0.75), ("ct_silver_charge", silver_charge, 0.5), ("ct_moon_slash", moon_slash, 0.75),
         ("ct_seal_lock", seal_lock, 0.75), ("ct_curse_release", curse_release, 0.5), ("ct_crowd_chatter", crowd_chatter, 0.4))


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for name, fn, pk in ITEMS:
        x = np.asarray(fn(), dtype=np.float64)
        x = x if name in LOOPS else edge(x - lp(x, 1000))  # 20Hz 아래(DC) 제거 후 앞뒤 페이드
        save(os.path.join(out, name + ".wav"), x, pk)
    print("ct sfx ok")


if __name__ == "__main__":
    main()
