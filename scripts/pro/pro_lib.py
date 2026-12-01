"""SK-EDIT pro library: the house look for talking-head ads/posts (see reference/pro-workflow.md).

Frame-by-frame Pillow/OpenCV compositor (no libass needed): Google Sans Flex (Latin) + Kantumruy Pro (Khmer),
gradient-keyword captions, clean white cards with soft shadows, eased motion, motion-blur whips, zoom-through
transitions, natural skin smoothing. Import with `from pro_lib import *` from a project script (pro_template.py)."""
import subprocess, glob, json, math, os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets')
W, H, FPS = 1080, 1920, 30
BW, BH = 1350, 2400
KM = SK + '/fonts/KantumruyPro-Bold.ttf'
GS = SK + '/fonts/GoogleSansFlex.ttf'
GRAD_TOP, GRAD_BOT = (255, 236, 92), (255, 145, 30)   # warm gold -> orange
ACC = (255, 196, 40)
INK = (20, 20, 24)
WHITE = (255, 255, 255)
TG = (42, 171, 238)

# ---------- easing
def ease_out(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ease_in(x): x = min(max(x, 0), 1); return x ** 3
def ease_io(x): x = min(max(x, 0), 1); return 3 * x * x - 2 * x * x * x
def env(t, t0, t1, fin=0.22, fout=0.15):
    if t < t0 or t >= t1: return 0.0
    return min(ease_out((t - t0) / fin), ease_out((t1 - t) / fout) if fout else 1)

# ---------- type
def is_km(s): return any('ក' <= c <= '៿' for c in s)
_fc = {}
def F(txt, size, wght=760):
    km = is_km(txt)
    key = (km, size, wght)
    if key not in _fc:
        if km:
            _fc[key] = ImageFont.truetype(KM, size)
        else:
            f = ImageFont.truetype(GS, int(size * 0.92))
            # axes order: opsz, wdth, wght, ROND, slnt
            f.set_variation_by_axes([min(144, size), 100, wght, 0, 0]); _fc[key] = f
    return _fc[key]

def shadow(im, blur=18, off=(0, 12), alpha=0.35, pad=50):
    out = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    a = im.split()[3].point(lambda v: int(v * alpha))
    b = Image.new('RGBA', im.size, (0, 0, 0, 255)); b.putalpha(a)
    out.alpha_composite(b, (pad + off[0], pad + off[1])); out = out.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(im, (pad, pad)); return out

def split_script(text):
    segs, buf, k = [], '', None
    for ch in text:
        kk = is_km(ch) if ch != ' ' else k
        if k is None or kk == k: buf += ch; k = kk
        else: segs.append(buf); buf, k = ch, kk
    if buf: segs.append(buf)
    return segs

def text_mask(text, size, wght=760, stroke=0):
    """returns L mask of fill and (optional) L mask of stroke, same canvas."""
    ims, sims = [], []
    for s in split_script(text):
        f = F(s, size, wght); asc, _ = f.getmetrics(); hgt = int(size * 2.0)
        w = int(f.getlength(s)) + 2 * stroke + 6
        im = Image.new('L', (w, hgt), 0); ImageDraw.Draw(im).text((stroke + 3, int(size * 1.3) - asc), s, font=f, fill=255)
        sm = Image.new('L', (w, hgt), 0)
        if stroke: ImageDraw.Draw(sm).text((stroke + 3, int(size * 1.3) - asc), s, font=f, fill=255, stroke_width=stroke, stroke_fill=255)
        ims.append(im); sims.append(sm)
    tw = sum(i.width for i in ims)
    fill = Image.new('L', (tw, ims[0].height), 0); st = Image.new('L', (tw, ims[0].height), 0); x = 0
    for i, s in zip(ims, sims): fill.paste(i, (x, 0)); st.paste(s, (x, 0)); x += i.width
    bb = (st if stroke else fill).getbbox()
    return fill.crop(bb), st.crop(bb) if stroke else None

def gradient(size, top, bot):
    w, h = size; g = np.linspace(0, 1, h)[:, None, None]
    arr = (np.array(top)[None, None, :] * (1 - g) + np.array(bot)[None, None, :] * g).repeat(w, 1)
    return Image.fromarray(arr.astype(np.uint8))

def styled(text, size, color='white', wght=760, stroke=4, stroke_col=(12, 12, 16)):
    fill, st = text_mask(text, size, wght, stroke)
    out = Image.new('RGBA', fill.size, (0, 0, 0, 0))
    if st is not None:
        s = Image.new('RGBA', fill.size, stroke_col + (255,)); s.putalpha(st); out.alpha_composite(s)
    if color == 'grad':
        body = gradient(fill.size, GRAD_TOP, GRAD_BOT).convert('RGBA')
    else:
        body = Image.new('RGBA', fill.size, color + (255,))
    body.putalpha(fill); out.alpha_composite(body)
    return out

def runs_of(text):
    parts, cur, hl = [], '', False
    for ch in text:
        if ch == '*':
            if cur: parts.append((cur, hl)); cur = ''
            hl = not hl
        else: cur += ch
    if cur: parts.append((cur, hl))
    return parts

def caption(text, size=84):
    pieces = []
    for s, hl in runs_of(text):
        s = s.strip()
        if s: pieces.append(styled(s, int(size * 1.08) if hl else size, 'grad' if hl else WHITE, 800, 5))
    gap = 20; hh = max(p.height for p in pieces)
    out = Image.new('RGBA', (sum(p.width for p in pieces) + gap * (len(pieces) - 1), hh), (0, 0, 0, 0)); x = 0
    for p in pieces: out.alpha_composite(p, (x, hh - p.height)); x += p.width + gap
    return shadow(out, blur=12, off=(0, 6), alpha=0.6, pad=34)

def rounded_img(im, r):
    im = im.convert('RGBA'); msk = Image.new('L', im.size, 0)
    ImageDraw.Draw(msk).rounded_rectangle([0, 0, im.width - 1, im.height - 1], r, fill=255); im.putalpha(msk); return im

def put(fr, im, cx, cy, alpha=1.0, scale=1.0):
    if alpha <= 0.003: return
    if abs(scale - 1) > 0.002:
        im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.BICUBIC)
    if alpha < 0.999:
        im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * alpha)))
    fr.alpha_composite(im, (int(round(cx - im.width / 2)), int(round(cy - im.height / 2))))

def mblur(im, dx, dy):
    """directional motion blur on an RGBA PIL image (premultiplied to avoid dark fringes)."""
    L = int(max(abs(dx), abs(dy)))
    if L < 2: return im
    a = np.asarray(im).astype(np.float32); al = a[..., 3:4] / 255; pm = np.concatenate([a[..., :3] * al, a[..., 3:4]], 2)
    k = np.zeros((2 * L + 1, 2 * L + 1), np.float32)
    cv2.line(k, (L - int(dx / 2), L - int(dy / 2)), (L + int(dx / 2), L + int(dy / 2)), 1, 1); k /= k.sum()
    pad = L
    pm = cv2.copyMakeBorder(pm, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    b = cv2.filter2D(pm, -1, k)
    al2 = np.maximum(b[..., 3:4], 1e-3) / 255
    rgb = np.where(b[..., 3:4] > 0, b[..., :3] / al2, 0)
    return Image.fromarray(np.clip(np.concatenate([rgb, b[..., 3:4]], 2), 0, 255).astype(np.uint8), 'RGBA')

def zoom_blur(fr, strength):
    """radial zoom blur for zoom-through transitions (frame-level)."""
    if strength < 0.01: return fr
    a = np.asarray(fr.convert('RGB')).astype(np.float32); acc = a.copy(); n = 6
    for i in range(1, n + 1):
        s = 1 + strength * i / n
        M = cv2.getRotationMatrix2D((W / 2, H * 0.5), 0, s)
        acc += cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return Image.fromarray((acc / (n + 1)).astype(np.uint8)).convert('RGBA')

# ---------- skin smoothing
SMOOTH_AMT = 0.8
FACE_BOX = (int(0.33 * BW), int(0.40 * BH), int(0.40 * BW), int(0.25 * BH))   # x,y,w,h in base pixels; set per project
def smooth_skin(img, face_box=None, amount=None):
    a = np.asarray(img).copy(); x, y, w, h = FACE_BOX if face_box is None else face_box
    x0, y0 = max(0, int(x - .25 * w)), max(0, int(y - .3 * h)); x1, y1 = min(BW, int(x + 1.25 * w)), min(BH, int(y + 1.6 * h))
    roi = a[y0:y1, x0:x1]; r32 = roi.astype(np.float32)
    sm = cv2.bilateralFilter(roi, 0, 30, 6).astype(np.float32)
    sm = cv2.GaussianBlur(sm, (0, 0), 1.6)
    sm = sm + 0.45 * (r32 - cv2.GaussianBlur(r32, (0, 0), 1.0))
    skin = cv2.inRange(cv2.cvtColor(roi, cv2.COLOR_RGB2YCrCb), (40, 133, 77), (255, 178, 130)).astype(np.float32) / 255
    ell = np.zeros(roi.shape[:2], np.float32)
    cv2.ellipse(ell, ((x - x0) + w // 2, (y - y0) + int(h * .62)), (int(w * .62), int(h * .95)), 0, 0, 360, 1, -1)
    msk = cv2.GaussianBlur(cv2.erode(skin, np.ones((5, 5))) * ell, (0, 0), 14)[..., None] * (SMOOTH_AMT if amount is None else amount)
    a[y0:y1, x0:x1] = np.clip(r32 * (1 - msk) + sm * msk, 0, 255).astype(np.uint8)
    return Image.fromarray(a)



# ---------- timeline
def make_timeline(segs):
    """segs = [(src_in, src_out), ...] kept parts of the source. Returns (starts, dur, m) where m(src_t)->out_t."""
    starts, acc = [], 0.0
    for a, b in segs:
        starts.append(acc); acc += b - a
    def m(src):
        for (a, b), s in zip(segs, starts):
            if a - 0.05 <= src <= b + 0.05:
                return s + min(max(src, a), b) - a
        raise ValueError(f'{src} is inside a cut')
    return starts, acc, m

def seg_of(starts, t):
    for i, s in reversed(list(enumerate(starts))):
        if t >= s: return i, t - s
    return 0, t

def camera(img, z, focus=(0.5, 0.52), blur=0.0):
    """crop-zoom the oversampled base frame (BW x BH) to W x H around focus, optional radial zoom blur."""
    cw, ch = BW / z, BH / z
    x0 = min(max(focus[0] * BW - cw / 2, 0), BW - cw); y0 = min(max(focus[1] * BH - ch / 2, 0), BH - ch)
    fr = img.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)).convert('RGBA')
    return zoom_blur(fr, blur)

def build_captions(caps, m, size=84):
    """caps = [(src_start, src_end, text)], '*kw*' = gradient keyword. Holds over gaps < 0.35 s (no flicker)."""
    ci = [(m(a), m(b), caption(t, size)) for a, b, t in caps]
    return [(s, (ci[i + 1][0] if i + 1 < len(ci) and ci[i + 1][0] - e < 0.35 else e), im) for i, (s, e, im) in enumerate(ci)]

def draw_captions(fr, capimg, t, y=None):
    y = int(H * 0.775) if y is None else y
    for cs, ce, im in capimg:
        if cs <= t < ce:
            k = 1.0 if cs == 0 else ease_out((t - cs) / 0.14)
            put(fr, im, W / 2, y + 14 * (1 - k), k, 0.94 + 0.06 * k)
            break

# ---------- cards / tags / CTA
def ring(c, box, a, pad=22, width=10, r=26):
    if a <= 0: return c
    c = c.copy(); ov = Image.new('RGBA', c.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle([box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad], r, outline=ACC + (int(255 * a),), width=width)
    c.alpha_composite(ov); return c

def master_card(img, width=1900, radius=50, crop=None):
    """screenshot -> 2x-resolution rounded master (draw at scale 0.5 so push-ins stay sharp). Returns (card, scale)."""
    if crop: img = img.crop(crop)
    sc = width / img.width
    return rounded_img(img.convert('RGB').resize((width, int(img.height * sc)), Image.LANCZOS), radius), sc

def card_frame(card, t, t0, focus_box=None, z=1.0, cy=420, scale=0.5, enter='down', vis=1.0, rings=()):
    """eased drop-in (or whip from right) with motion blur; optional push toward focus_box; timed rings."""
    lt = t - t0
    c = card
    for box, ta in rings:
        c = ring(c, box, ease_out((t - ta) / 0.22) if t >= ta else 0, pad=26, width=14, r=30)
    c = shadow(c, 40, (0, 28), 0.45, 90)
    fx = fy = 0
    if focus_box is not None:
        fx = ((focus_box[0] + focus_box[2]) / 2 - card.width / 2) * scale
        fy = ((focus_box[1] + focus_box[3]) / 2 - card.height / 2) * scale
    k = ease_out(lt / 0.3)
    dy = -220 * (1 - k) if enter == 'down' else 0
    dx = 1300 * (1 - ease_out(lt / 0.24)) if enter == 'right' else 0
    vy = 220 * 3 * (1 - min(lt / 0.3, 1)) ** 2 / 0.3 / FPS if enter == 'down' else 0
    vx = 1300 * 3 * (1 - min(lt / 0.24, 1)) ** 2 / 0.24 / FPS if enter == 'right' else 0
    img = c.resize((round(c.width * z * scale), round(c.height * z * scale)), Image.BICUBIC)
    img = mblur(img, -vx * 0.7, vy * 0.6)
    return img, W / 2 - fx * (z - 1) + dx, cy - fy * (z - 1) + dy, min(vis, ease_out(lt / 0.18))

def full_cutaway_bg(fr):
    """blurred + dimmed copy of the current frame: keeps continuity behind a full-screen proof card."""
    bg = fr.convert('RGB').resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BICUBIC)
    fr.paste(Image.blend(bg, Image.new('RGB', (W, H), (0, 0, 0)), 0.45).convert('RGBA'))

def tag(text, size=50):
    t = styled(text, size, INK, 800, 0)
    b = Image.new('RGBA', (t.width + 52, t.height + 30), (0, 0, 0, 0))
    b.paste(gradient(b.size, GRAD_TOP, GRAD_BOT), (0, 0))
    mm = Image.new('L', b.size, 0); ImageDraw.Draw(mm).rounded_rectangle([0, 0, b.width - 1, b.height - 1], b.height // 2, fill=255)
    b.putalpha(mm); b.alpha_composite(t, (26, 15)); return shadow(b, 14, (0, 8), 0.4, 36)

def cta_card(title_txt='Telegram', sub_txt='Link នៅខាងលើ Caption', icon_col=TG):
    title = styled(title_txt, 82, INK, 800, 0)
    sub = styled(sub_txt, 46, (115, 115, 120), 600, 0)
    icon = 122; pw = 60 + icon + 36 + max(title.width, sub.width) + 70; ph = 206
    c = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, pw - 1, ph - 1], 42, fill=(255, 255, 255, 248))
    cx, cy = 60 + icon // 2, ph // 2
    d.ellipse([cx - icon // 2, cy - icon // 2, cx + icon // 2, cy + icon // 2], fill=icon_col)
    d.polygon([(cx - 32, cy + 2), (cx + 34, cy - 26), (cx + 20, cy + 32), (cx + 2, cy + 13)], fill=WHITE)
    tx = 60 + icon + 36; ty = (ph - title.height - 14 - sub.height) // 2
    c.alpha_composite(title, (tx, ty)); c.alpha_composite(sub, (tx, ty + title.height + 14))
    return shadow(c, 24, (0, 16), 0.35, 60)

def drop_in(fr, img, t, t0, cy, vis=1.0):
    """place a ready card that drops in from above with a soft vertical motion blur."""
    k = ease_out((t - t0) / 0.3); vy = 160 * 3 * (1 - min((t - t0) / 0.3, 1)) ** 2 / 0.3 / FPS
    put(fr, mblur(img, 0, vy * 0.6), W / 2, cy - 160 * (1 - k), vis * ease_out((t - t0) / 0.2))

# ---------- hook headline
TOP_GRAD = Image.fromarray(np.dstack([np.zeros((620, W, 3), np.uint8),
                                      np.repeat(((np.linspace(0.6, 0, 620)[:, None] ** 1.3) * 255).astype(np.uint8), W, 1)]))
_hook_cache = {}
def hook_number(v, fmt='{:,}', size=132):
    s = fmt.format(int(v))
    if s not in _hook_cache: _hook_cache[s] = shadow(styled(s, size, 'grad', 900, 5), 14, (0, 6), 0.75, 30)
    return _hook_cache[s]

def draw_hook(fr, t, kicker_img, number_img, unit_img, sub_img=None, vis=1.0):
    """frame-0-safe headline: kicker / BIG gradient number + unit / sub line, over a soft top gradient."""
    rise = 24 * (1 - ease_out(t / 0.3))
    put(fr, TOP_GRAD, W / 2, 300, vis)
    put(fr, kicker_img, W / 2, 140 + rise, vis)
    nw, uw = number_img.width - 60, unit_img.width - 60; left = W / 2 - (nw + uw + 24) / 2
    put(fr, number_img, left + nw / 2, 285 + rise, vis)
    put(fr, unit_img, left + nw + 24 + uw / 2, 285 + rise + 24, vis)
    if sub_img is not None: put(fr, sub_img, W / 2, 410 + rise, vis * ease_out((t - 0.5) / 0.25))

def label(text, size=64, col=WHITE, wght=700):
    return shadow(styled(text, size, col, wght, 3), 10, (0, 4), 0.6, 30)

# ---------- render loop
def run(render, base, out_mp4, stills=None, still_out=None):
    """render(t, raw_rgb_bytes) -> RGBA frame. Streams base (BWxBH) through render into H.264 (or a still sheet)."""
    if stills:
        sheet = Image.new('RGB', (360 * len(stills), 640))
        for k, t in enumerate(stills):
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', base, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
            sheet.paste(render(t, raw).convert('RGB').resize((360, 640), Image.LANCZOS), (360 * k, 0))
        sheet.save(still_out, quality=90); return
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', base, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', out_mp4], stdin=subprocess.PIPE)
    n = 0; fsz = BW * BH * 3
    while True:
        buf = dec.stdout.read(fsz)
        if len(buf) < fsz: break
        enc.stdin.write(render(n / FPS, buf).convert('RGB').tobytes()); n += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    return n
