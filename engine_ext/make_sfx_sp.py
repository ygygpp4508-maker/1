"""14편 효과음 (numpy 로 직접 합성, 녹음 샘플 없음 -> 상업용 OK, 출처: 전부 이 스크립트에서 직접 합성) -> <engine>/assets/sfx

sp_reactor_boom(원자로 폭발 쾅 + 금속 울림), sp_alarm(경보 사이렌, 이음매 없는 루프), sp_air_hiss(공기 새는 쉭),
sp_power_down(전원 꺼짐 위잉-툭), sp_score_flip(점수판 숫자 넘김 촤라락), sp_door_deny(문 거부 삐빅 버저),
sp_ui_beep(화면 알림 삑), sp_engine_ignite(엔진 점화 우르릉-쿠오오), sp_meteor_whoosh(운석 지나감 휘이익),
sp_meteor_impact(운석 충돌 콰광), sp_rumble(선체 낮은 진동, 이음매 없는 루프), sp_crowd_cheer(사람들 환호 + 박수)
    python make_sfx_sp.py <engine_root>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_sfx import SR, save  # noqa: E402
from make_sfx_nj import edge, hp, lp, t_  # noqa: E402

rs = np.random.RandomState(14)


def loopify(x, d):
    """앞쪽 d 초를 남기고, 남는 꼬리를 앞부분과 크로스페이드 -> 이음매 없는 루프"""
    L = int(d * SR)
    P = len(x) - L
    out = x[:L].copy()
    w = np.linspace(0, 1, P)
    out[:P] = x[:P] * w + x[L:L + P] * (1 - w)
    return out


def metal_ring(t, f0, dec, amp=1.0):
    """금속 선체가 울리는 비조화 배음"""
    return amp * sum(a * np.sin(2 * np.pi * f0 * r * t + rs.uniform(0, 6)) * np.exp(-t * dec * k)
                     for r, a, k in ((1.0, 1.0, 1.0), (2.32, 0.6, 1.3), (3.87, 0.4, 1.7), (5.13, 0.25, 2.2), (1.41, 0.5, 1.1)))


def reactor_boom(d=3.5):
    t = t_(d)
    n = rs.randn(len(t))
    f = 32 + 70 * np.exp(-t * 9)
    thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2) * 1.6
    blast = lp(n, 7) * np.minimum(1, t / 0.006) * np.exp(-t * 3.0) * 2.2
    crack = hp(n, 3) * np.exp(-t * 35) * 0.9
    roll = lp(rs.randn(len(t)), 60) * np.exp(-t * 0.9) * 2.5 * np.minimum(1, t / 0.2)
    ring = metal_ring(t, 186, 1.6, 0.22) * np.minimum(1, t / 0.02)
    x = thump + blast + crack + roll + ring
    for _ in range(14):  # 튀는 파편
        s = int(rs.uniform(0.15, 1.8) * SR)
        e = min(int(0.03 * SR), len(t) - s)
        q = np.arange(e) / SR
        x[s:s + e] += np.sin(2 * np.pi * rs.uniform(900, 2400) * q) * np.exp(-q * 160) * rs.uniform(0.1, 0.3) * np.exp(-s / SR)
    return x


def alarm(d=3.2):
    """우주 정거장 경보: 두 음 오르내리는 클랙슨(0.8초 주기), 4주기 + 꼬리 크로스페이드로 루프 이음매 없음"""
    pad = 0.8
    t = t_(d + pad)
    per = 0.8
    m = (t % per) / per
    f = np.where(m < 0.5, 620 + 260 * (m / 0.5), 880 - 260 * ((m - 0.5) / 0.5))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.tanh(2.2 * (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)))
    x = lp(x, 6)
    # 작은 방 메아리
    for dl, g in ((0.043, 0.3), (0.091, 0.18)):
        k = int(dl * SR)
        x[k:] += x[:-k] * g
    return loopify(x, d)


def air_hiss(d=2.4):
    t = t_(d)
    n = rs.randn(len(t))
    x = lp(hp(n, 6), 2) * 1.0 + lp(hp(n, 14), 4) * 0.7
    flutter = 1 + 0.15 * lp(rs.randn(len(t)), 600) * 30
    env = np.minimum(1, t / 0.04) * (0.75 + 0.25 * np.exp(-t * 3)) * np.minimum(1, (d - t) / 0.6)
    return x * flutter * env


def power_down(d=2.4):
    t = t_(d)
    f = 70 + 900 * np.exp(-t * 2.2)
    ph = 2 * np.pi * np.cumsum(f) / SR
    whine = (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)) * np.exp(-t * 0.9) * 0.8
    hum = np.sin(2 * np.pi * 60 * t) * np.exp(-t * 1.4) * 0.5 + np.sin(2 * np.pi * 120 * t) * np.exp(-t * 2) * 0.3
    x = whine + hum
    s = int(1.55 * SR)  # 마지막 릴레이 '툭'
    q = t[:len(t) - s]
    x[s:] += (np.sin(2 * np.pi * (90 + 120 * np.exp(-q * 40)) * q) * np.exp(-q * 25) * 1.0
              + hp(rs.randn(len(q)), 3) * np.exp(-q * 120) * 0.5)
    return x * np.minimum(1, (d - t) / 0.3)


def score_flip(d=1.3):
    """전광판 숫자 넘김: 촤라라락 하고 점점 느려지다 딸깍 멈춤"""
    t = t_(d)
    x = np.zeros_like(t)
    tm, gap = 0.0, 0.028
    while tm < d - 0.25:
        s = int(tm * SR)
        e = int(0.018 * SR)
        q = np.arange(e) / SR
        clk = lp(hp(rs.randn(e), 4), 2) * np.exp(-q * 300) + np.sin(2 * np.pi * rs.uniform(2200, 2900) * q) * np.exp(-q * 400) * 0.4
        x[s:s + e] += clk * rs.uniform(0.5, 0.8)
        tm += gap
        gap *= 1.07
    s = int((d - 0.22) * SR)  # 마지막 딸깍 + 짧은 삑
    e = int(0.15 * SR)
    q = np.arange(e) / SR
    x[s:s + e] += lp(hp(rs.randn(e), 4), 2) * np.exp(-q * 200) * 1.2 + np.sin(2 * np.pi * 1760 * q) * np.exp(-q * 30) * 0.35
    return x


def door_deny(d=0.75):
    """거부 버저: 낮은 삐-빅 두 번"""
    t = t_(d)
    x = np.zeros_like(t)
    for s0, f0 in ((0.0, 330), (0.32, 262)):
        s = int(s0 * SR)
        e = int(0.26 * SR)
        q = np.arange(e) / SR
        sq = np.tanh(4 * np.sin(2 * np.pi * f0 * q)) + 0.3 * np.sin(2 * np.pi * f0 * 1.5 * q)
        x[s:s + e] += sq * np.minimum(1, q / 0.005) * np.minimum(1, (0.26 - q) / 0.02)
    return lp(x, 4)


def ui_beep(d=0.3):
    t = t_(d)
    x = np.zeros_like(t)
    for s0, f0 in ((0.0, 1318.5), (0.09, 1975.5)):
        s = int(s0 * SR)
        q = t[:len(t) - s]
        x[s:] += (np.sin(2 * np.pi * f0 * q) + 0.2 * np.sin(4 * np.pi * f0 * q)) * np.minimum(1, q / 0.003) * np.exp(-q * 18)
    return x


def engine_ignite(d=4.5):
    t = t_(d)
    n = rs.randn(len(t))
    u = t / d
    # 점화 '치익-펑'
    spark = hp(n, 3) * np.exp(-t * 25) * 0.6
    pop = np.sin(2 * np.pi * (60 + 120 * np.exp(-t * 30)) * t) * np.exp(-t * 7) * 1.2
    # 커지는 엔진 굉음: 저역에서 점점 밝아짐
    roar = (lp(n, 40) * 3.0 * (1 - u) + lp(n, 9) * 1.6 * u) * np.minimum(1, t / 0.6) ** 1.5
    whine_f = 120 * 2 ** (2.2 * u ** 1.3)
    whine = np.sin(2 * np.pi * np.cumsum(whine_f) / SR) * 0.25 * u
    rumble = np.sin(2 * np.pi * 38 * t) * 0.6 * np.minimum(1, t / 0.5)
    shake = 1 + 0.15 * np.sin(2 * np.pi * 9 * t)
    return (spark + pop + (roar + whine + rumble) * shake) * np.minimum(1, (d - t) / 0.5)


def meteor_whoosh(d=1.9):
    """운석이 다가와 지나감: 피크 지점에서 음높이가 떨어지는 바람 + 타닥 불꽃"""
    t = t_(d)
    n = rs.randn(len(t))
    pk = 0.95
    g = np.exp(-((t - pk) / 0.35) ** 2)
    bright = lp(hp(n, 10), 3)
    dark = lp(n, 12) * 2.2
    m = np.clip((t - pk) / 0.4 + 0.5, 0, 1)  # 지나간 뒤 어두워짐 (도플러 느낌)
    x = (bright * (1 - m) + dark * m) * g * 1.4
    f = 260 * np.where(t < pk, 1.0, 0.7) * (1 + 0.05 * np.sin(2 * np.pi * 7 * t))
    x += np.sin(2 * np.pi * np.cumsum(f) / SR) * g * 0.3
    for _ in range(40):  # 타닥 불꽃
        s = int(np.clip(rs.normal(pk, 0.3), 0.05, d - 0.02) * SR)
        e = int(0.006 * SR)
        x[s:s + e] += hp(rs.randn(e), 2) * np.exp(-np.arange(e) / (0.0012 * SR)) * rs.uniform(0.2, 0.6) * g[s]
    return x


def meteor_impact(d=2.8):
    t = t_(d)
    n = rs.randn(len(t))
    f = 36 + 110 * np.exp(-t * 14)
    thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) * 1.5
    crunch = lp(hp(n, 4), 2) * np.exp(-t * 18) * 1.3
    body = lp(n, 6) * np.minimum(1, t / 0.004) * np.exp(-t * 4.5) * 1.6
    ring = metal_ring(t, 143, 2.5, 0.3)
    x = thump + crunch + body + ring
    for _ in range(30):  # 쏟아지는 잔해
        s = int(rs.uniform(0.1, 1.6) * SR)
        e = min(int(0.02 * SR), len(t) - s)
        q = np.arange(e) / SR
        x[s:s + e] += (lp(rs.randn(e), 2) * np.exp(-q * 250)
                       + np.sin(2 * np.pi * rs.uniform(1200, 3000) * q) * np.exp(-q * 200) * 0.4) * rs.uniform(0.15, 0.5) * np.exp(-s / SR * 1.5)
    return x


def rumble(d=8.0):
    """선체 낮은 진동 배경: 이음매 없는 루프"""
    pad = 1.0
    t = t_(d + pad)
    x = sum(a * np.sin(2 * np.pi * f * t + rs.uniform(0, 6)) for f, a in ((31, 1.0), (46.5, 0.6), (62, 0.35), (93, 0.15)))
    x *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.375 * t)
    air = lp(rs.randn(len(t)), 90) * 3.0 + lp(rs.randn(len(t)), 30) * 0.35
    creak = np.zeros_like(t)
    for _ in range(4):  # 가끔 금속 삐걱
        s = int(rs.uniform(0.5, d + pad - 1.5) * SR)
        e = int(1.0 * SR)
        q = np.arange(e) / SR
        fr = rs.uniform(180, 320) * (1 + 0.08 * np.sin(2 * np.pi * 1.5 * q))
        creak[s:s + e] += np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * q) ** 2 * 0.08
    return loopify(x + air + lp(creak, 4), d)


def crowd_cheer(d=4.5):
    """사람들 환호: 모음 포먼트 목소리 여러 겹이 '와아' 하고 솟았다 잦아듦 + 박수"""
    t = t_(d)
    N = len(t)
    x = np.zeros(N)
    vowels = ((750, 1150), (700, 1250), (600, 1000), (450, 1900))
    for _ in range(26):
        f0 = rs.uniform(140, 380)
        st = rs.uniform(0.0, 0.35)
        rise = 1 + 0.25 * np.clip((t - st) / 0.4, 0, 1) - 0.12 * np.clip((t - st - 1.2) / 2.0, 0, 1)
        vib = 1 + 0.03 * np.sin(2 * np.pi * rs.uniform(4, 7) * t + rs.uniform(0, 6))
        ph = 2 * np.pi * np.cumsum(f0 * rise * vib) / SR
        v = vowels[rs.randint(len(vowels))]
        voice = sum((1 / k) * np.sin(k * ph) * sum(np.exp(-((k * f0 * 1.15 - fm) / 220) ** 2) for fm in v)
                    for k in range(1, 14))
        env = np.clip((t - st) / 0.25, 0, 1) * np.exp(-np.maximum(0, t - st - 0.9) * rs.uniform(0.5, 1.0))
        x += voice * env * rs.uniform(0.3, 1.0) * 0.35
    x = lp(x, 4)
    breath = lp(hp(rs.randn(N), 8), 3) * 0.5 * np.clip(t / 0.3, 0, 1) * np.exp(-np.maximum(0, t - 1.0) * 0.6)
    x += breath
    for _ in range(int(55 * d)):  # 박수
        s = int(rs.uniform(0.3, d - 0.05) * SR)
        e = int(0.014 * SR)
        a = np.exp(-max(0, s / SR - 1.5) * 0.5)
        x[s:s + e] += lp(hp(rs.randn(e), 6), 2) * np.exp(-np.arange(e) / (0.0025 * SR)) * rs.uniform(0.15, 0.45) * a
    return x * np.minimum(1, (d - t) / 0.8)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    loops = {"sp_alarm", "sp_rumble"}
    items = (("sp_reactor_boom", reactor_boom, 0.9), ("sp_alarm", alarm, 0.45), ("sp_air_hiss", air_hiss, 0.45),
             ("sp_power_down", power_down, 0.6), ("sp_score_flip", score_flip, 0.55), ("sp_door_deny", door_deny, 0.45),
             ("sp_ui_beep", ui_beep, 0.4), ("sp_engine_ignite", engine_ignite, 0.8), ("sp_meteor_whoosh", meteor_whoosh, 0.65),
             ("sp_meteor_impact", meteor_impact, 0.85), ("sp_rumble", rumble, 0.5), ("sp_crowd_cheer", crowd_cheer, 0.6))
    for name, fn, pk in items:
        x = fn()
        x = x if name in loops else edge(x)
        save(os.path.join(out, name + ".wav"), x, pk)
    print("sp sfx ok")


if __name__ == "__main__":
    main()
