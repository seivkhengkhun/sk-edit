"""Varied designed SFX for v4 transitions (48 kHz stereo) -> edit/sfx2/*.wav"""
import numpy as np, os
from scipy.signal import butter, sosfilt, stft, istft
from scipy.io import wavfile
SR = 48000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'sfx_pro2'); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)

def pink(n):
    w = rng.standard_normal(n); f = np.fft.rfft(w); k = np.arange(len(f)); k[0] = 1
    return np.fft.irfft(f / np.sqrt(k), n)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, fc, o=2): return sosfilt(butter(o, fc, 'low', fs=SR, output='sos'), x)
def hp(x, fc, o=2): return sosfilt(butter(o, fc, 'high', fs=SR, output='sos'), x)
def save(name, l, r=None):
    r = l if r is None else r
    st = np.stack([l, r], 1); st = st / (np.max(np.abs(st)) + 1e-9) * 0.89
    f = int(0.003 * SR); st[:f] *= np.linspace(0, 1, f)[:, None]; st[-f:] *= np.linspace(1, 0, f)[:, None]
    wavfile.write(f'{OUT}/{name}.wav', SR, (st * 32767).astype(np.int16))
def sweep(dur, f0, f1, env, width=0.9):
    n = int(dur * SR); x = rng.standard_normal(n + 4096)
    f, tt, Z = stft(x, SR, nperseg=1024, noverlap=896)
    p = np.clip(tt / dur, 0, 1); fc = f0 * (f1 / f0) ** p
    lf = np.log2(np.maximum(f, 20))[:, None]
    mask = np.exp(-0.5 * ((lf - np.log2(fc)[None, :]) / width) ** 2) / np.sqrt(np.maximum(f, 20))[:, None] * 30
    _, y = istft(Z * mask, SR, nperseg=1024, noverlap=896); y = y[:n]
    return y * env(np.linspace(0, 1, n))
def panned(s, a, b):
    t = np.linspace(0, 1, len(s)); pn = a + (b - a) * t
    return s * np.sqrt((1 - pn) / 2), s * np.sqrt((1 + pn) / 2)
T = lambda d: np.arange(int(d * SR)) / SR

# whips: fast bright air, different pans/pitches
for name, d, f0, f1, pa in [('whip_lr', 0.24, 900, 9000, (-0.9, 0.9)), ('whip_rl', 0.26, 700, 7500, (0.9, -0.9)),
                            ('whip_down', 0.3, 5000, 500, (0, 0))]:
    s = sweep(d, f0, f1, lambda t: np.sin(np.pi * t) ** 1.6 * (0.4 + 0.6 * t), 0.7)
    save(name, *panned(hp(s, 200), *pa))
# deep swoosh with body
s = sweep(0.6, 120, 1800, lambda t: np.sin(np.pi * t) ** 2) + 0.6 * lp(sweep(0.6, 60, 400, lambda t: np.sin(np.pi * t) ** 2), 500)
save('swoosh_deep', *panned(s, -0.4, 0.4))
# reverse swell: builds to the cut and stops dead
n = int(0.75 * SR); t = T(0.75); s = bp(pink(n), 2000, 12000) * np.exp(-t * 4)[::-1] ** 1.0
s = s * (t / t[-1]) ** 2.2; save('rev_swell', *panned(s, -0.5, 0.5))
# sub boom
n = int(1.3 * SR); t = T(1.3); f = 38 + 30 * np.exp(-t * 6)
s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.6) + 0.25 * lp(pink(n), 300) * np.exp(-t * 8)
save('sub_boom', np.tanh(1.4 * s))
# glitch: stuttered digital bursts
n = int(0.38 * SR); s = np.zeros(n)
for k in range(9):
    a = int(rng.uniform(0, 0.33) * SR); L = int(rng.uniform(0.008, 0.04) * SR); fr = rng.uniform(300, 4000)
    seg = np.sign(np.sin(2 * np.pi * fr * np.arange(L) / SR)) * 0.5 + bp(rng.standard_normal(L), 1500, 9000) * 0.6
    s[a:a + L] += seg[:max(0, min(L, n - a))]
save('glitch', s, np.roll(s, 90))
# camera shutter: two clacks
n = int(0.25 * SR); t = T(0.25); s = np.zeros(n)
for at, g in ((0.0, 1.0), (0.075, 0.7)):
    i = int(at * SR); L = n - i; tt = np.arange(L) / SR
    s[i:] += g * (hp(rng.standard_normal(L), 1800) * np.exp(-tt * 140) + 0.5 * np.sin(2 * np.pi * 950 * tt) * np.exp(-tt * 90))
save('shutter', s)
# iris: shimmering upward tone + air
d = 0.55; t = T(d); f = 500 * (6 ** (t / d))
s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2 * 0.4 + sweep(d, 1500, 9000, lambda u: np.sin(np.pi * u) ** 2, 0.6)
save('iris', *panned(s, -0.3, 0.3))
# card / paper slide: friction noise
d = 0.32; s = bp(pink(int(d * SR)), 1200, 6000) * np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** 0.8
s *= 1 + 0.5 * np.sin(2 * np.pi * 37 * T(d)); save('card_slide', *panned(s, 0.6, -0.2))
# light sweep: airy shimmer chord
d = 0.7; t = T(d); env = np.sin(np.pi * t / d) ** 2
s = sum(np.sin(2 * np.pi * fr * t) for fr in (1318.5, 1975.5, 2637)) * env * 0.18 + sweep(d, 3000, 12000, lambda u: np.sin(np.pi * u) ** 2, 0.5)
save('light_sweep', *panned(s, -0.7, 0.7))
# UI blips
for name, f0, f1 in (('blip_up', 900, 1800), ('blip_down', 1600, 700)):
    d = 0.12; t = T(d); f = f0 + (f1 - f0) * t / d
    save(name, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 30))
# stamp: punchy thud + snap
n = int(0.5 * SR); t = T(0.5); f = 90 + 120 * np.exp(-t * 40)
s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12) + 0.8 * hp(rng.standard_normal(n), 1200) * np.exp(-t * 60)
save('stamp', np.tanh(1.5 * s))
# cash register ding (bell + coin rattle)
n = int(0.9 * SR); t = T(0.9)
bell = sum(np.sin(2 * np.pi * fr * t) * np.exp(-t * (3 + k)) * g for k, (fr, g) in enumerate(((2093, 1), (3136, .5), (4186, .3))))
coins = hp(rng.standard_normal(n), 4000) * (np.exp(-t * 25)) * 0.4
save('cash', bell * 0.6 + coins)
# typing clicks
n = int(0.5 * SR); s = np.zeros(n)
for k in range(5):
    i = int((0.02 + k * 0.085 + rng.uniform(0, 0.02)) * SR); L = int(0.03 * SR)
    s[i:i + L] += hp(rng.standard_normal(L), 2500) * np.exp(-np.arange(L) / SR * 200) * rng.uniform(0.6, 1)
save('typing', s)
# counter tick (soft wood)
d = 0.08; t = T(d); save('count', np.sin(2 * np.pi * 1200 * t) * np.exp(-t * 90) + 0.3 * hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 200))
# tape stop
d = 0.5; t = T(d); f = 220 * (1 - t / d) ** 2 + 30
save('tape_stop', np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * (1 - t / d) * 0.7)
print(sorted(os.listdir(OUT)))
