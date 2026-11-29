#!/usr/bin/env python3
"""SK-EDIT motion-graphics generator -> transparent .mov (PNG codec, alpha) or opaque .mp4.

Visual language = the reference's "dark UI" panels: near-black panel, purple neon accent with glow,
white heavy type, pop/overshoot easing (~120-160 ms), elements build in sequence.

  ring      --from 0 --to 100 --label "AI"                  progress ring counting up
  counter   --from 0 --to 70000 --prefix "" --suffix "+"    big number count-up (k/M formatting)
  bars      --values 3,5,9,4 --labels "Mon,Tue,Wed,Thu"     bar chart grows, highest bar accent
  checklist --items "Hook;Captions;Sound"                   items pop in one by one with checks
  compare   --a "CLAUDE" --b "CAPCUT"                       two tiles + animated connector arrow
  lowerthird --title "Name" --sub "Role"                    slide-in lower third (interview/news/doc)
  titlecard --text "THE REAL REASON" [--accent 2]           word-stagger kinetic title (word idx accent)
  panel     --heading "Motion Graphic"                      static dark panel with heading (layout F bg)

Common: --size 1080x960  --dur 2.5  --panel (draw dark rounded panel bg)  --opaque (mp4, black bg)
        --accent-color "#8B5CF6"  -o out.mov
Usage:  python3 mograph.py ring --to 100 --label AI --dur 2.4 -o ring.mov
Overlay: python3 sk_fx.py overlay base.mp4 ring.mov out.mp4 --at 1.0 --y 0.05
"""
import argparse, math, os, re, subprocess, sys, tempfile, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter, features

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, '..', 'assets', 'fonts')
KHMER = re.compile('[ក-៿]')
FPS = 30
SS = 2  # supersample

def font(text, px):
    if KHMER.search(text or ''):
        if not features.check('raqm'):
            sys.stderr.write('WARNING: Pillow lacks raqm -> Khmer will mis-shape. Put Khmer text in captions.py (libass) instead.\n')
        return ImageFont.truetype(os.path.join(FONTS, 'KantumruyPro-Bold.ttf'), px)
    return ImageFont.truetype(os.path.join(FONTS, 'Montserrat-Black.ttf'), px)

def hexrgb(h, a=255):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

# easing
def clamp(x): return max(0.0, min(1.0, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def back_out(x, s=1.70158):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1
def pop(t, t0, d=0.16): return back_out((t - t0) / d) if t >= t0 else 0.0

class Canvas:
    def __init__(s, W, H, a):
        s.W, s.H, s.a = W, H, a
        s.acc = hexrgb(a.accent_color); s.glow = hexrgb(a.glow_color)
    def new(s):
        im = Image.new('RGBA', (s.W * SS, s.H * SS), (0, 0, 0, 255) if s.a.opaque else (0, 0, 0, 0))
        if s.a.panel:
            d = ImageDraw.Draw(im); m = 24 * SS
            d.rounded_rectangle([m, m, s.W * SS - m, s.H * SS - m], radius=40 * SS, fill=(11, 11, 18, 235), outline=(255, 255, 255, 28), width=2 * SS)
        return im
    def text(s, im, xy, txt, px, fill=(255, 255, 255, 255), anchor='mm', scale=1.0, stroke=0):
        if scale <= 0.01: return
        f = font(txt, max(1, int(px * SS * scale)))
        ImageDraw.Draw(im).text((xy[0] * SS, xy[1] * SS), txt, font=f, fill=fill, anchor=anchor,
                                stroke_width=int(stroke * SS), stroke_fill=(0, 0, 0, 255))
    def glow_layer(s, draw_fn, radius=18):
        g = Image.new('RGBA', (s.W * SS, s.H * SS), (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(g))
        return g.filter(ImageFilter.GaussianBlur(radius * SS))
    def out(s, im):
        return im.resize((s.W, s.H), Image.LANCZOS)

def fmt_num(v, decimals=0):
    if abs(v) >= 1e6: return f'{v / 1e6:.1f}M'.replace('.0M', 'M')
    if abs(v) >= 1e4: return f'{v / 1e3:.0f}k'
    return f'{v:,.{decimals}f}'

# ------------------------------------------------------------------ elements
def el_ring(c, t, a):
    im = c.new(); cx, cy = c.W / 2, c.H / 2 + (24 if a.heading else 0); R = min(c.W, c.H) * 0.28
    p = a.frm + (a.to - a.frm) * ease_out((t - 0.15) / max(0.3, a.dur - 0.7))
    sc = pop(t, 0.0, 0.25)
    if sc <= 0: return c.out(im)
    r = R * sc; w = max(4, R * 0.13) * SS
    box = [(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS]
    d = ImageDraw.Draw(im)
    d.ellipse(box, outline=(255, 255, 255, 40), width=int(w))
    ang = -90 + 360 * p / 100
    im.alpha_composite(c.glow_layer(lambda g: g.arc(box, -90, ang, fill=c.glow, width=int(w * 1.6)), 16))
    d = ImageDraw.Draw(im); d.arc(box, -90, ang, fill=c.acc, width=int(w))
    c.text(im, (cx, cy - R * 0.05), f'{p:.0f}%', R * 0.42, scale=sc)
    if a.label: c.text(im, (cx, cy + R * 0.42), a.label, max(40, R * 0.16), fill=(200, 200, 215, 255), scale=sc)
    if a.heading: c.text(im, (cx, cy - R - 80), a.heading, 66, scale=pop(t, 0.05))
    return c.out(im)

def el_counter(c, t, a):
    im = c.new(); cx, cy = c.W / 2, c.H / 2
    v = a.frm + (a.to - a.frm) * ease_out((t - 0.1) / max(0.3, a.dur - 0.8))
    done = t > a.dur - 0.7
    sc = pop(t, 0.0) * (1 + 0.08 * max(0, 1 - (t - (a.dur - 0.7)) / 0.2) * (1 if done else 0))
    txt = f'{a.prefix}{fmt_num(v)}{a.suffix}'
    if sc <= 0.02: return c.out(im)
    im.alpha_composite(c.glow_layer(lambda g: g.text((cx * SS, cy * SS), txt, font=font(txt, int(c.H * 0.3 * SS * sc)), anchor='mm', fill=c.glow), 22))
    c.text(im, (cx, cy), txt, c.H * 0.3, scale=sc, stroke=3)
    if a.label: c.text(im, (cx, cy + c.H * 0.24), a.label, c.H * 0.07, fill=(210, 210, 225, 255), scale=pop(t, 0.2))
    return c.out(im)

def el_bars(c, t, a):
    im = c.new(); d = ImageDraw.Draw(im)
    vals = [float(x) for x in a.values.split(',')]; labs = (a.labels or '').split(',') if a.labels else [''] * len(vals)
    n = len(vals); mx = max(vals); left, right = c.W * 0.12, c.W * 0.88; base = c.H * 0.80; top = c.H * 0.22
    bw = (right - left) / n * 0.62
    if a.heading: c.text(im, (c.W / 2, c.H * 0.11), a.heading, 66, scale=pop(t, 0))
    for i, v in enumerate(vals):
        g = ease_out((t - 0.15 - i * 0.12) / 0.5)
        x0 = left + (right - left) * (i + 0.5) / n - bw / 2
        h = (base - top) * v / mx * g
        col = c.acc if v == mx else (255, 255, 255, 200)
        if v == mx and g > 0:
            im.alpha_composite(c.glow_layer(lambda gg: gg.rounded_rectangle([x0 * SS, (base - h) * SS, (x0 + bw) * SS, base * SS], radius=12 * SS, fill=c.glow), 16))
            d = ImageDraw.Draw(im)
        if h > 1: d.rounded_rectangle([x0 * SS, (base - h) * SS, (x0 + bw) * SS, base * SS], radius=12 * SS, fill=col)
        if labs[i]: c.text(im, (x0 + bw / 2, base + 46), labs[i], 44, fill=(200, 200, 215, 255), scale=pop(t, 0.1 + i * 0.12))
    d.line([left * SS, base * SS, right * SS, base * SS], fill=(255, 255, 255, 80), width=3 * SS)
    return c.out(im)

def el_checklist(c, t, a):
    im = c.new(); items = [x.strip() for x in a.items.split(';') if x.strip()]
    n = len(items); step = max(0.3, (a.dur - 0.6) / max(1, n))
    gap = min(150, c.H * 0.62 / max(1, n)); y0 = c.H * 0.56 - (n - 1) * gap / 2; x0 = c.W * 0.2
    if a.heading: c.text(im, (c.W / 2, y0 - gap * 0.95), a.heading, 66, scale=pop(t, 0))
    for i, it in enumerate(items):
        t0 = 0.2 + i * step; sc = pop(t, t0)
        if sc <= 0: continue
        y = y0 + i * gap; d = ImageDraw.Draw(im); r = 42 * sc
        d.ellipse([(x0 - r) * SS, (y - r) * SS, (x0 + r) * SS, (y + r) * SS], fill=c.acc)
        ck = pop(t, t0 + 0.1)
        if ck > 0:
            pts = [(x0 - 19, y), (x0 - 5, y + 15), (x0 + 21, y - 16)]
            d.line([(p[0] * SS, p[1] * SS) for p in pts], fill=(255, 255, 255, 255), width=int(7 * SS), joint='curve')
        c.text(im, (x0 + 80, y), it, 74, anchor='lm', scale=sc)
    return c.out(im)

def el_compare(c, t, a):
    im = c.new(); cy = c.H / 2 + 30; S = min(c.W * 0.32, c.H * 0.42)
    for i, (lab, x) in enumerate(((a.a, c.W * 0.25), (a.b, c.W * 0.75))):
        sc = pop(t, 0.05 + i * 0.35)
        if sc <= 0: continue
        s = S * sc; d = ImageDraw.Draw(im)
        d.rounded_rectangle([(x - s / 2) * SS, (cy - s / 2) * SS, (x + s / 2) * SS, (cy + s / 2) * SS], radius=int(s * 0.22 * SS),
                            fill=(245, 245, 250, 255), outline=c.acc, width=int(6 * SS))
        c.text(im, (x, cy), lab, S * 0.17 if len(lab) <= 6 else S * 1.05 / max(1, len(lab)), fill=(15, 15, 25, 255), scale=sc)
    g = ease_out((t - 0.75) / 0.35)
    if g > 0:
        x1, x2 = c.W * 0.25 + S / 2 + 14, c.W * 0.75 - S / 2 - 14; xe = x1 + (x2 - x1) * g
        d = ImageDraw.Draw(im); d.line([x1 * SS, cy * SS, xe * SS, cy * SS], fill=hexrgb('#FF2A2A'), width=int(10 * SS))
        if g > 0.95: d.polygon([((xe + 6) * SS, cy * SS), ((xe - 26) * SS, (cy - 22) * SS), ((xe - 26) * SS, (cy + 22) * SS)], fill=hexrgb('#FF2A2A'))
    if a.heading: c.text(im, (c.W / 2, cy - S * 0.9), a.heading, 66, scale=pop(t, 0))
    return c.out(im)

def el_lowerthird(c, t, a):
    im = c.new(); d = ImageDraw.Draw(im)
    g = ease_out((t - 0.05) / 0.35); out = ease_out((t - (a.dur - 0.4)) / 0.35)
    k = g - out
    if k <= 0: return c.out(im)
    x = c.W * 0.06 - (1 - k) * c.W * 0.5
    y = c.H * (a.y if a.y is not None else (0.58 if c.H > c.W else 0.66))  # clear of line captions (74% vertical, 86% horizontal)
    tf = font(a.title, 64 * SS); w = max(ImageDraw.Draw(im).textlength(a.title, font=tf) / SS + 60, 300)
    d.rectangle([x * SS, (y - 8) * SS, (x + 12) * SS, (y + 130) * SS], fill=c.acc)
    d.rounded_rectangle([(x + 24) * SS, y * SS, (x + 24 + w) * SS, (y + 78) * SS], radius=10 * SS, fill=(11, 11, 18, 230))
    c.text(im, (x + 54, y + 39), a.title, 50, anchor='lm')
    if a.sub:
        sf = font(a.sub, 34 * SS); sw = ImageDraw.Draw(im).textlength(a.sub, font=sf) / SS + 50
        d.rounded_rectangle([(x + 24) * SS, (y + 84) * SS, (x + 24 + sw) * SS, (y + 130) * SS], radius=8 * SS, fill=c.acc)
        c.text(im, (x + 48, y + 107), a.sub, 30, anchor='lm')
    return c.out(im)

def el_titlecard(c, t, a):
    im = c.new(); words = a.text.replace('_', ' ').split()
    fsz = a.font_size or min(120, int(c.W * 0.9 / max(4, max(len(w) for w in words)) * 1.6))
    lines, cur = [], []
    for w in words:
        test = ' '.join(cur + [w]); f = font(test, fsz)
        if cur and ImageDraw.Draw(im).textlength(test, font=f) > c.W * 0.84: lines.append(cur); cur = []
        cur.append(w)
    lines.append(cur)
    lh = fsz * 1.15; y0 = c.H / 2 - (len(lines) - 1) * lh / 2; idx = 0
    for li, ln in enumerate(lines):
        f = font(' '.join(ln), fsz); total = ImageDraw.Draw(im).textlength(' '.join(ln), font=f); x = c.W / 2 - total / 2
        for w in ln:
            ww = ImageDraw.Draw(im).textlength(w + ' ', font=f)
            sc = pop(t, 0.05 + idx * 0.09, 0.18)
            col = hexrgb('#FFD400') if (a.accent and idx + 1 == a.accent) else (255, 255, 255, 255)
            c.text(im, (x + ImageDraw.Draw(im).textlength(w, font=f) / 2, y0 + li * lh), w, fsz, fill=col, scale=sc, stroke=4)
            x += ww; idx += 1
    return c.out(im)

def el_panel(c, t, a):
    a.panel = True; im = c.new()
    if a.heading:
        c.text(im, (c.W / 2, 90), a.heading, 46, scale=pop(t, 0))
        d = ImageDraw.Draw(im); w = 160 * ease_out(t / 0.3)
        d.rounded_rectangle([(c.W / 2 - w) * SS, 124 * SS, (c.W / 2 + w) * SS, 130 * SS], radius=3 * SS, fill=c.acc)
    return c.out(im)

EL = dict(ring=el_ring, counter=el_counter, bars=el_bars, checklist=el_checklist, compare=el_compare,
          lowerthird=el_lowerthird, titlecard=el_titlecard, panel=el_panel)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('kind', choices=EL)
    ap.add_argument('-o', '--out', required=True)
    ap.add_argument('--size', default='1080x960'); ap.add_argument('--dur', type=float, default=2.5)
    ap.add_argument('--panel', action='store_true'); ap.add_argument('--opaque', action='store_true')
    ap.add_argument('--accent-color', default='#8B5CF6'); ap.add_argument('--glow-color', default='#A78BFA')
    ap.add_argument('--heading'); ap.add_argument('--label')
    ap.add_argument('--from', dest='frm', type=float, default=0); ap.add_argument('--to', type=float, default=100)
    ap.add_argument('--prefix', default=''); ap.add_argument('--suffix', default='')
    ap.add_argument('--values', default='3,5,9,4'); ap.add_argument('--labels')
    ap.add_argument('--items', default='Hook;Captions;Sound')
    ap.add_argument('--a', default='A'); ap.add_argument('--b', default='B')
    ap.add_argument('--title', default='Name'); ap.add_argument('--sub'); ap.add_argument('--y', type=float, help='lowerthird top as fraction of height')
    ap.add_argument('--text', default='TITLE', help='use _ or spaces between words'); ap.add_argument('--accent', type=int, default=0); ap.add_argument('--font-size', type=int)
    a = ap.parse_args()
    W, H = map(int, a.size.lower().split('x'))
    c = Canvas(W, H, a)
    tmp = tempfile.mkdtemp(prefix='mograph_')
    n = int(round(a.dur * FPS))
    for i in range(n):
        EL[a.kind](c, i / FPS, a).save(os.path.join(tmp, f'{i:05d}.png'))
    if a.opaque or a.out.endswith('.mp4'):
        enc = ['-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p']
    else:
        enc = ['-c:v', 'png', '-pix_fmt', 'rgba']
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', os.path.join(tmp, '%05d.png')] + enc + [a.out], check=True)
    shutil.rmtree(tmp)
    print(f'{a.out}: {a.kind} {W}x{H} {a.dur}s {"alpha" if enc[1] == "png" else "opaque"}')

if __name__ == '__main__':
    main()
