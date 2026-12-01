"""Designed SFX for the pro pipeline (48 kHz stereo): impact, riser, whoosh, swish, whoosh_out, pop, tick, ding.
Layered/filtered/enveloped noise + tones built in the STFT domain (no block zipper). Regenerate: python3 sfx_design.py"""
import numpy as np, os
from scipy.signal import butter, sosfilt, sosfiltfilt
from scipy.io import wavfile
SR = 48000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'sfx_pro')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

def pink(n):
    w = rng.standard_normal(n); f = np.fft.rfft(w); k = np.arange(len(f)); k[0] = 1
    return np.fft.irfft(f / np.sqrt(k), n)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, fc, o=2): return sosfilt(butter(o, fc, 'low', fs=SR, output='sos'), x)
def hp(x, fc, o=2): return sosfilt(butter(o, fc, 'high', fs=SR, output='sos'), x)
def norm(x, peak=0.89): return x / (np.max(np.abs(x)) + 1e-9) * peak
def save(name, l, r=None):
    r = l if r is None else r
    st = np.stack([l, r], 1); st = norm(st)
    # tiny fades
    f = int(0.003 * SR); st[:f] *= np.linspace(0, 1, f)[:, None]; st[-f:] *= np.linspace(1, 0, f)[:, None]
    wavfile.write(f'{OUT}/{name}.wav', SR, (st * 32767).astype(np.int16))

def sweep_noise(dur, f0, f1, shape):
    """STFT-domain sweep: log-gaussian band around fc(t), smooth (no block zipper)."""
    from scipy.signal import stft, istft
    n = int(dur * SR); x = rng.standard_normal(n + 4096)
    f, tt, Z = stft(x, SR, nperseg=1024, noverlap=896)
    p = np.clip(tt / dur, 0, 1); fc = f0 * (f1 / f0) ** p
    lf = np.log2(np.maximum(f, 20))[:, None]
    mask = np.exp(-0.5 * ((lf - np.log2(fc)[None, :]) / 0.9) ** 2) / np.sqrt(np.maximum(f, 20))[:, None] * 30
    _, y = istft(Z * mask, SR, nperseg=1024, noverlap=896)
    y = y[:n]; t = np.linspace(0, 1, n)
    return y * shape(t)

# 1) cinematic whoosh (0.55 s): swelling air, stereo pan L->R, slight doppler via sweep
def whoosh(name, dur=0.55, f0=250, f1=4200, pan=(-0.7, 0.7)):
    env = lambda t: (np.sin(np.pi * np.clip(t, 0, 1)) ** 2.2) * (0.35 + 0.65 * t)
    s = sweep_noise(dur, f0, f1, env)
    s += 0.35 * sweep_noise(dur, f0 * 0.5, f1 * 0.4, env)   # body layer
    t = np.linspace(0, 1, len(s)); pn = pan[0] + (pan[1] - pan[0]) * t
    l = s * np.sqrt((1 - pn) / 2); r = s * np.sqrt((1 + pn) / 2)
    save(name, hp(l, 120), hp(r, 120))

# 2) sub impact for the hook (0.9 s): pitch-dropping sine + soft transient + short room tail
def impact():
    n = int(0.9 * SR); t = np.arange(n) / SR
    f = 42 + 48 * np.exp(-t * 9); ph = 2 * np.pi * np.cumsum(f) / SR
    sub = np.sin(ph) * np.exp(-t * 4.2)
    click = hp(pink(n), 2500) * np.exp(-t * 90) * 0.5
    body = lp(pink(n), 900) * np.exp(-t * 14) * 0.6
    tail = bp(pink(n), 300, 3000) * np.exp(-t * 6) * 0.08
    s = sub * 1.0 + click + body + tail
    s = np.tanh(s * 1.1)
    save('impact', s, np.roll(s, 24))

# 3) UI tick (soft, glassy): two short partials + air
def tick(name='tick', f=(2350, 3520), dec=55, air=0.25):
    n = int(0.18 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * fi * t) * np.exp(-t * dec * (1 + k * .6)) for k, fi in enumerate(f))
    s += air * hp(pink(n), 6000) * np.exp(-t * 160)
    save(name, s, s)

# 4) soft pop for cards: low thump + rounded tick
def pop():
    n = int(0.22 * SR); t = np.arange(n) / SR
    f = 180 + 260 * np.exp(-t * 60); thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28)
    tk = np.sin(2 * np.pi * 1650 * t) * np.exp(-t * 80) * 0.35
    s = thump + tk + 0.15 * bp(pink(n), 1500, 7000) * np.exp(-t * 120)
    save('pop', s, s)

# 5) short riser into the cutaway (0.45 s)
def riser():
    env = lambda t: t ** 2.5
    s = sweep_noise(0.45, 400, 7000, env)
    n = len(s); t = np.arange(n) / SR
    tone = np.sin(2 * np.pi * np.cumsum(300 + 900 * (t / t[-1]) ** 2) / SR) * (t / t[-1]) ** 3 * 0.18
    save('riser', hp(s + tone, 200))

# 6) swish (fast, short, for card swap/whip)
whoosh('whoosh', 0.55)
whoosh('swish', 0.28, 600, 7000, (0.6, -0.6))
whoosh('whoosh_out', 0.4, 3500, 300, (0.5, -0.3))
impact(); tick(); pop(); riser()
tick('ding', (1760, 2640, 3520), 18, 0.1)
print(sorted(os.listdir(OUT)))
