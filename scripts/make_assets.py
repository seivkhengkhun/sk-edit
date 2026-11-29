#!/usr/bin/env python3
"""Regenerate SK-EDIT's built-in assets (LUTs, SFX, overlay PNGs, safe-zone guide).

All assets are synthesized from code -> no third-party licensing.
Usage:  python3 make_assets.py [--only luts|sfx|overlays]
Requires: numpy, pillow. Writes into ../assets/.
"""
import os, sys, wave, struct, math, argparse
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'assets')

# ---------------------------------------------------------------- LUTs
def _smooth(x):
    return x * x * (3 - 2 * x)

def _grade(rgb, name):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    L = 0.2126 * r + 0.7152 * g + 0.0722 * b
    if name == 'sk_warm':
        # SK signature: warm mids/highlights, contrasty S-curve, slightly rich saturation,
        # shadows stay neutral-dark so black wardrobe holds detail.
        con, sat = 0.38, 1.10
        warm = np.stack([0.045, 0.012, -0.055])
        shadow_tint = np.stack([0.0, 0.004, 0.012])
    elif name == 'sk_clean':
        # Restrained documentary / business / interview grade: gentle contrast, faint warmth.
        con, sat = 0.18, 1.03
        warm = np.stack([0.018, 0.004, -0.02])
        shadow_tint = np.stack([0.0, 0.0, 0.0])
    elif name == 'sk_night':
        # Purple/blue studio + investigative mood: violet shadows, neutral highlights.
        con, sat = 0.32, 1.12
        warm = np.stack([-0.012, -0.004, 0.022])
        shadow_tint = np.stack([0.025, -0.012, 0.065])
    else:
        raise ValueError(name)
    # saturation around luma
    out = L[..., None] + (rgb - L[..., None]) * sat
    # contrast S-curve
    out = np.clip(out, 0, 1)
    out = out * (1 - con) + _smooth(out) * con
    # split toning: warmth weighted to mids/highlights, tint weighted to shadows
    Lc = np.clip(0.2126 * out[..., 0] + 0.7152 * out[..., 1] + 0.0722 * out[..., 2], 0, 1)[..., None]
    hi_w = np.clip((Lc - 0.15) / 0.6, 0, 1)
    sh_w = np.clip(1 - Lc / 0.35, 0, 1) ** 2
    out = out + warm * hi_w * (1 - Lc * 0.5) + shadow_tint * sh_w
    return np.clip(out, 0, 1)

def make_luts(size=33):
    d = os.path.join(ASSETS, 'luts'); os.makedirs(d, exist_ok=True)
    grid = np.linspace(0, 1, size)
    # .cube order: R fastest, then G, then B
    bb, gg, rr = np.meshgrid(grid, grid, grid, indexing='ij')
    rgb = np.stack([rr, gg, bb], -1).reshape(-1, 3)
    for name in ['sk_warm', 'sk_clean', 'sk_night']:
        out = _grade(rgb, name)
        with open(os.path.join(d, name + '.cube'), 'w') as f:
            f.write(f'TITLE "{name}"\n# SK-EDIT generated LUT (make_assets.py). Rec.709 in -> Rec.709 out.\n')
            f.write(f'LUT_3D_SIZE {size}\nDOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n')
            for px in out:
                f.write(f'{px[0]:.6f} {px[1]:.6f} {px[2]:.6f}\n')
    print('LUTs ->', d)

# ---------------------------------------------------------------- SFX
SR = 48000

def _write_wav(path, x):
    x = np.asarray(x, float)
    peak = np.max(np.abs(x)) + 1e-9
    x = np.nan_to_num(x) / peak * 0.89  # ~ -1 dBFS
    st = np.stack([x, x], 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype('<i2').tobytes())

def _env(n, a, d, curve=3.0):
    t = np.arange(n) / SR
    e = np.minimum(t / max(a, 1e-4), 1.0) * np.exp(-np.maximum(t - a, 0) * curve / max(d, 1e-4))
    return e

def _bandnoise(n, lo, hi, rng):
    X = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, n)

def make_sfx():
    d = os.path.join(ASSETS, 'sfx'); os.makedirs(d, exist_ok=True)
    rng = np.random.default_rng(7)
    # pop: caption / sticker appear (short pitched blip, 70 ms)
    n = int(0.07 * SR); t = np.arange(n) / SR
    f = 900 * np.exp(-t * 25) + 500
    _write_wav(os.path.join(d, 'pop.wav'), np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, 0.05, 4))
    # click: UI tap (15 ms)
    n = int(0.03 * SR)
    _write_wav(os.path.join(d, 'click.wav'), _bandnoise(n, 2000, 9000, rng) * _env(n, 0.0005, 0.01, 6))
    # whoosh: transitions / card slide (350 ms swept band noise)
    n = int(0.35 * SR); t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    out = np.zeros(n); seg = 1024
    for i in range(0, n, seg):
        p = i / n; c = 400 + 5000 * math.sin(math.pi * p) ** 2
        X = np.fft.rfft(noise[i:i + seg], seg); fr = np.fft.rfftfreq(seg, 1 / SR)
        X *= np.exp(-((fr - c) / (c * 0.6)) ** 2)
        out[i:i + seg] = np.fft.irfft(X, seg)[:len(out[i:i + seg])]
    _write_wav(os.path.join(d, 'whoosh.wav'), out * np.abs(np.sin(np.pi * t / t[-1])) ** 1.5)
    # hit: emphasis / punch-in impact (sub thump + click, 400 ms)
    n = int(0.4 * SR); t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * (55 + 90 * np.exp(-t * 30)) * t) * _env(n, 0.002, 0.25, 5)
    snap = _bandnoise(n, 1500, 8000, rng) * _env(n, 0.0005, 0.03, 6) * 0.5
    _write_wav(os.path.join(d, 'hit.wav'), thump + snap)
    # riser: build tension before reveal (1.5 s)
    n = int(1.5 * SR); t = np.arange(n) / SR
    f = 200 * (8 ** (t / t[-1]))
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + _bandnoise(n, 3000, 12000, rng) * 0.3 * (t / t[-1])
    _write_wav(os.path.join(d, 'riser.wav'), tone * (t / t[-1]) ** 2)
    # ding: correct / tip / checkmark (600 ms bell)
    n = int(0.6 * SR); t = np.arange(n) / SR
    bell = sum(a * np.sin(2 * np.pi * fr * t) for fr, a in [(1318, 1), (2637, 0.4), (3950, 0.2)])
    _write_wav(os.path.join(d, 'ding.wav'), bell * _env(n, 0.002, 0.5, 4))
    # buzz: wrong / X mark (300 ms)
    n = int(0.3 * SR); t = np.arange(n) / SR
    sq = np.sign(np.sin(2 * np.pi * 140 * t)) * 0.5 + np.sign(np.sin(2 * np.pi * 147 * t)) * 0.5
    _write_wav(os.path.join(d, 'buzz.wav'), sq * _env(n, 0.003, 0.25, 2))
    # flash: white-flash transition sparkle (250 ms)
    n = int(0.25 * SR)
    _write_wav(os.path.join(d, 'flash.wav'), _bandnoise(n, 5000, 14000, rng) * _env(n, 0.01, 0.2, 4))
    # tick: counter / progress-ring increments (10 ms)
    n = int(0.012 * SR); t = np.arange(n) / SR
    _write_wav(os.path.join(d, 'tick.wav'), np.sin(2 * np.pi * 3000 * t) * _env(n, 0.0003, 0.008, 5))
    print('SFX ->', d)

# ---------------------------------------------------------------- overlays
def make_overlays():
    from PIL import Image, ImageDraw, ImageFilter
    d = os.path.join(ASSETS, 'overlays'); os.makedirs(d, exist_ok=True)
    RED = (255, 42, 42, 255); WHITE = (255, 255, 255, 255)

    def stroke_poly(draw, pts, fill, width):
        draw.line(pts, fill=fill, width=width, joint='curve')
        r = width // 2
        for x, y in (pts[0], pts[-1]):
            draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    # red arrow (points down-left at its tip, bottom-left corner of canvas)
    S = 400; im = Image.new('RGBA', (S, S)); dr = ImageDraw.Draw(im)
    shaft = [(330, 70), (120, 280)]
    head = [(60, 340), (110, 190), (210, 290)]
    for col, w in ((WHITE, 70), (RED, 46)):
        stroke_poly(dr, shaft, col, w)
    dr.polygon([(p[0], p[1]) for p in [(40, 360), (100, 165), (235, 300)]], fill=WHITE)
    dr.polygon(head, fill=RED)
    im = im.filter(ImageFilter.SMOOTH)
    im.save(os.path.join(d, 'arrow_red.png'))
    # hand-drawn red circle (ellipse with overshoot, slightly irregular)
    W, H = 700, 360; im = Image.new('RGBA', (W, H)); dr = ImageDraw.Draw(im)
    pts = []
    for i in range(0, 400):
        a = i / 360 * 2 * math.pi - 0.4
        rx = 320 + 10 * math.sin(a * 3); ry = 150 + 8 * math.cos(a * 2)
        pts.append((W / 2 + rx * math.cos(a), H / 2 + ry * math.sin(a) + i * 0.05))
    stroke_poly(dr, pts, RED, 14)
    im.save(os.path.join(d, 'circle_red.png'))
    # red X
    S = 400; im = Image.new('RGBA', (S, S)); dr = ImageDraw.Draw(im)
    for col, w in ((WHITE, 90), (RED, 64)):
        stroke_poly(dr, [(60, 60), (340, 340)], col, w); stroke_poly(dr, [(340, 60), (60, 340)], col, w)
    im.save(os.path.join(d, 'x_red.png'))
    # check mark (green)
    im = Image.new('RGBA', (S, S)); dr = ImageDraw.Draw(im)
    for col, w in ((WHITE, 90), ((34, 197, 94, 255), 64)):
        stroke_poly(dr, [(60, 210), (160, 320), (345, 80)], col, w)
    im.save(os.path.join(d, 'check_green.png'))
    # rounded-card mask (for PiP B-roll cards), 16:9 and 9:16, radius 8% of short side
    for name, (w, h) in {'card_mask_16x9.png': (960, 540), 'card_mask_9x16.png': (540, 960), 'card_mask_1x1.png': (720, 720)}.items():
        m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=int(min(w, h) * 0.08), fill=255)
        m.save(os.path.join(d, name))
    # split-screen seam gradient (1080x1920 alpha: top half opaque, 120px feather)
    m = np.zeros((1920, 1080), np.uint8)
    seam, fe = 960, 120
    for y in range(1920):
        m[y] = 255 if y < seam - fe // 2 else (0 if y > seam + fe // 2 else int(255 * (1 - (y - (seam - fe // 2)) / fe)))
    Image.fromarray(m, 'L').save(os.path.join(d, 'split_feather_mask_1080x1920.png'))
    # vignette (black, for top-panel UI layout + talking-head separation)
    yy, xx = np.mgrid[0:1920, 0:1080]
    v = np.clip(((xx - 540) / 700) ** 2 + ((yy - 960) / 1150) ** 2, 0, 1) ** 1.6
    Image.fromarray(np.dstack([np.zeros_like(v), np.zeros_like(v), np.zeros_like(v), v * 200]).astype(np.uint8), 'RGBA').save(os.path.join(d, 'vignette_1080x1920.png'))
    # safe-zone guide (for checking compositions, never render into output)
    g = Image.new('RGBA', (1080, 1920)); dr = ImageDraw.Draw(g)
    dr.rectangle([0, 0, 1079, int(1920 * 0.08)], fill=(255, 0, 0, 70))
    dr.rectangle([0, int(1920 * 0.80), 1079, 1919], fill=(255, 0, 0, 70))
    dr.rectangle([int(1080 * 0.88), 0, 1079, 1919], fill=(255, 0, 0, 70))
    for yp, lab in ((0.12, 'TITLE 12%'), (0.50, 'SPLIT SEAM / CAPTION 50%'), (0.60, 'TALKING-HEAD CAPTION 60%')):
        y = int(1920 * yp); dr.line([(0, y), (1079, y)], fill=(255, 212, 0, 255), width=4); dr.text((20, y + 6), lab, fill=(255, 212, 0, 255))
    g.save(os.path.join(d, 'safe_zone_guide_1080x1920.png'))
    print('overlays ->', d)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--only', choices=['luts', 'sfx', 'overlays'])
    a = ap.parse_args()
    if a.only in (None, 'luts'): make_luts()
    if a.only in (None, 'sfx'): make_sfx()
    if a.only in (None, 'overlays'): make_overlays()
