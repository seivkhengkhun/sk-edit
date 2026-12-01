"""content_sale ad v4 — v3 layouts + designed two-sided transitions, varied SFX, morphing caption box.
  python3 proj4.py still 1.3 ...   python3 proj4.py"""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import proj3 as Q
import proj2 as P
from proj2 import *

OUT = P.OUT; L = Q.L; DUR = P.DUR; HALF = Q.HALF

# ---------------- transition per boundary (index of incoming layout) : (kind, pre, post)
TR = {1: ('split_in', 0.10, 0.24), 2: ('glitch', 0.10, 0.16), 3: ('zoom', 0.14, 0.2), 4: ('iris', 0.02, 0.32),
      5: ('light', 0.16, 0.18), 6: ('push_up', 0.06, 0.24), 7: ('whip', 0.11, 0.15), 8: ('flash', 0.03, 0.12),
      9: ('top_whip', 0.0, 0.16), 10: ('split_out', 0.03, 0.26), 11: ('diag', 0.06, 0.26), 12: ('top_push', 0.0, 0.2),
      13: ('top_zoom', 0.0, 0.2), 14: ('card', 0.04, 0.3), 15: ('blinds', 0.04, 0.3), 16: ('card', 0.04, 0.3),
      17: ('zoom', 0.14, 0.2), 18: ('light', 0.16, 0.18), 19: ('iris', 0.02, 0.32), 20: ('top_push', 0.0, 0.2)}
SFX_TR = {'split_in': [('card_slide', -0.06, -14), ('whip_down', -0.02, -17)], 'glitch': [('glitch', -0.1, -13), ('sub_boom', 0.02, -10)],
          'zoom': [('rev_swell', -0.72, -15), ('swoosh_deep', -0.12, -14)], 'iris': [('iris', -0.05, -15)],
          'light': [('light_sweep', -0.3, -15)], 'push_up': [('whip_down', -0.1, -15)], 'whip': [('whip_lr', -0.12, -14)],
          'flash': [('shutter', -0.02, -11)], 'top_whip': [('whip_rl', -0.08, -16), ('blip_up', 0.06, -20)],
          'split_out': [('card_slide', -0.02, -15), ('blip_down', 0.12, -20)], 'diag': [('whip_rl', -0.1, -14)],
          'top_push': [('whip_down', -0.08, -17), ('blip_up', 0.08, -21)], 'top_zoom': [('swoosh_deep', -0.1, -16)],
          'card': [('swoosh_deep', -0.08, -15), ('card_slide', 0.05, -18)], 'blinds': [('glitch', -0.04, -19), ('blip_up', 0.1, -18)]}

def compose(i, t, img, still):
    t0, t1, kind, arg = L[i]; lt = max(t - t0, 0.0)
    if kind == 'A':
        fr = P.camera2(img, t); Q.speaker_type(fr, t)
    elif kind in ('GD', 'GU'):
        fr = Q.graph_frame(lt, kind == 'GU')
    else:
        fr = Image.new('RGBA', (W, H), (0, 0, 0, 255))
        top = Q.dash_panel(lt) if arg == 'DASH' else broll_frame(arg, lt, still).convert('RGBA')
        fr.paste(top, (0, 0)); fr.paste(Q.speaker_panel(img, t, i).convert('RGBA'), (0, HALF))
        Q.seam(fr, t)
    return fr

_rd = {}
def broll_frame(name, lt, still):
    if still: return Q.broll_frame(name, lt, True)
    if name not in _rd: _rd[name] = Q.Reader(f'{OUT}/broll_w/{name}.mp4')
    f = _rd[name].get(max(0, int(lt * 30)))
    f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
    t0, t1 = Q.WIN[name]; u = lt / max(t1 - t0, 0.1); z = 1.0 + 0.10 * ease_io(u)
    cw, ch = 1296 / z, 1152 / z; x0 = (1296 - cw) / 2; y0 = (1152 - ch) / 2
    return Image.fromarray(f).resize((W, HALF), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))

# ---------------- transition library (a, b = numpy RGB float32, p in 0..1)
def shift(a, dx, dy):
    return cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (a.shape[1], a.shape[0]), borderMode=cv2.BORDER_REFLECT)
def hblur(a, n):
    n = int(n); return a if n < 2 else cv2.filter2D(a, -1, np.ones((1, n), np.float32) / n)
def vblur(a, n):
    n = int(n); return a if n < 2 else cv2.filter2D(a, -1, np.ones((n, 1), np.float32) / n)
def scale(a, s, cx=None, cy=None):
    h, w = a.shape[:2]; cx = w / 2 if cx is None else cx; cy = h / 2 if cy is None else cy
    return cv2.warpAffine(a, cv2.getRotationMatrix2D((cx, cy), 0, s), (w, h), borderMode=cv2.BORDER_REFLECT)
def rblur(a, k):
    if k < 0.01: return a
    acc = a.copy(); n = 6
    for j in range(1, n + 1): acc += scale(a, 1 + k * j / n)
    return acc / (n + 1)
def vel(p, d): return 3 * (1 - p) ** 2 / max(d, 0.05) / 30          # ease_out velocity per frame (fraction)
_mask_cache = {}
def soft(mask, r=7): return cv2.GaussianBlur(mask, (0, 0), r)

def transition(kind, a, b, p, d):
    h, w = a.shape[:2]
    if kind in ('whip',):
        if p < 0.45: k = ease_in(p / 0.45); return hblur(shift(a, -w * 0.45 * k, 0), 10 + 140 * k)
        k = 1 - ease_out((p - 0.45) / 0.55); return hblur(shift(b, w * 0.45 * k, 0), 10 + 140 * k)
    if kind in ('push_up', 'top_push'):
        k = ease_io(p); off = h * k; v = 200 * math.sin(math.pi * p)
        out = np.concatenate([a, b], 0)[int(off):int(off) + h]
        return vblur(out, 6 + v * 0.5)
    if kind in ('split_in', 'split_out'):
        hh = h // 2; mb = 4 + 90 * math.sin(math.pi * p)
        if kind == 'split_in':
            k = ease_out(p); out = a.copy(); src = b; yt = int(-hh + hh * k); yb = int(h - hh * k)
        else:
            k = ease_in(p); out = b.copy(); src = a; yt = int(-hh * k); yb = int(hh + hh * k)
        top = vblur(src[:hh], mb); bot = vblur(src[hh:], mb)
        def paste(panel, y):
            y0, y1 = max(0, y), min(h, y + hh)
            if y1 > y0: out[y0:y1] = panel[y0 - y:y1 - y]
        paste(top, yt); paste(bot, yb)
        return out
    if kind in ('zoom', 'top_zoom'):
        if p < 0.4: k = ease_in(p / 0.4); return rblur(scale(a, 1 + 0.6 * k), 0.18 * k)
        k = 1 - ease_out((p - 0.4) / 0.6); return rblur(scale(b, 1 + 0.4 * k), 0.14 * k)
    if kind == 'top_whip':
        k = ease_out(p); return hblur(shift(b, w * 0.5 * (1 - k), 0), 8 + 140 * (1 - k))
    if kind == 'iris':
        k = ease_io(p); R = k * math.hypot(w, h) * 0.62
        mk = np.zeros((h, w), np.float32); cv2.circle(mk, (w // 2, int(h * 0.42)), int(R), 1.0, -1); mk = soft(mk, 5)[..., None]
        out = a * (1 - mk) + b * mk
        ring = np.zeros((h, w), np.float32); cv2.circle(ring, (w // 2, int(h * 0.42)), int(R), 1.0, 6); ring = soft(ring, 2)[..., None]
        return np.clip(out + ring * 255 * (1 - k) * 0.9, 0, 255)
    if kind == 'diag':
        k = ease_io(p); x = -w * 0.6 + (w * 2.2) * k
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); edge = xx + (yy - h / 2) * 0.35
        mk = np.clip((x - edge) / 40, 0, 1)[..., None]
        return a * (1 - mk) + hblur(b, 30 * (1 - k)) * mk
    if kind == 'blinds':
        n = 12; out = a.copy(); bh = h / n
        for j in range(n):
            q = ease_out((p - j * 0.035) / 0.55)
            if q <= 0: continue
            y0 = int(j * bh); y1 = int((j + 1) * bh); hh = int((y1 - y0) * q); yc = (y0 + y1) // 2
            out[yc - hh // 2: yc - hh // 2 + hh] = b[yc - hh // 2: yc - hh // 2 + hh]
        return out
    if kind == 'card':
        s = 1 - 0.42 * ease_in(p); dy = -h * 0.75 * ease_in(max(0, (p - 0.25) / 0.75))
        bb = scale(b, 1.12 - 0.12 * ease_out(p)) * (0.55 + 0.45 * ease_out(p))
        cw_, ch_ = int(w * s), int(h * s)
        if cw_ < 4: return bb
        sm = cv2.resize(a, (cw_, ch_), interpolation=cv2.INTER_AREA)
        mk = np.zeros((ch_, cw_), np.float32); cv2.rectangle(mk, (0, 0), (cw_ - 1, ch_ - 1), 1, -1)
        r = int(60 * (1 - s) / 0.42 + 1); mk = np.zeros((ch_, cw_), np.uint8)
        cv2.rectangle(mk, (r, 0), (cw_ - r, ch_), 255, -1); cv2.rectangle(mk, (0, r), (cw_, ch_ - r), 255, -1)
        for cx_, cy_ in ((r, r), (cw_ - r, r), (r, ch_ - r), (cw_ - r, ch_ - r)): cv2.circle(mk, (cx_, cy_), r, 255, -1)
        mk = (mk.astype(np.float32) / 255)[..., None]
        x0 = (w - cw_) // 2; y0 = int((h - ch_) / 2 + dy)
        out = bb.copy()
        ys, ye = max(0, y0), min(h, y0 + ch_)
        if ye > ys:
            sl = slice(ys - y0, ye - y0)
            sh_ = soft(np.pad(mk[sl, :, 0], 0), 1)
            out[ys:ye, x0:x0 + cw_] = out[ys:ye, x0:x0 + cw_] * (1 - mk[sl]) + vblur(sm[sl], 2 + 60 * ease_in(p)) * mk[sl]
        return out
    if kind == 'light':
        k = ease_io(p); x = -w * 0.5 + w * 2.0 * k
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); edge = xx - (yy - h / 2) * 0.5
        band = np.exp(-((edge - x) / 160) ** 2)[..., None]
        base = a if p < 0.5 else b
        glow = band * np.array([255, 244, 220], np.float32) * 0.95 * math.sin(math.pi * p) ** 0.6
        return np.clip(base * (1 - 0.6 * band * math.sin(math.pi * p)) + glow, 0, 255)
    if kind == 'flash':
        base = a if p < 0.15 else b
        f = max(0, 1 - abs(p - 0.15) / 0.25) * 0.85
        return np.clip(scale(base, 1 + 0.06 * (1 - p)) * (1 - f) + 255 * f, 0, 255)
    if kind == 'glitch':
        base = a if p < 0.5 else b
        r = np.random.default_rng(int(p * 1000)); out = base.copy(); amt = math.sin(math.pi * p)
        for _ in range(int(14 * amt)):
            y0 = r.integers(0, h - 40); hh = r.integers(8, 90); dx = int(r.integers(-120, 120) * amt)
            out[y0:y0 + hh] = np.roll(out[y0:y0 + hh], dx, 1)
        o = int(26 * amt); out[..., 0] = np.roll(out[..., 0], o, 1); out[..., 2] = np.roll(out[..., 2], -o, 1)
        return out
    return b

# ---------------- caption box (morphs between captions; keyword = yellow highlight)
from caps_short import CAPS
def cap_text(text, size=66):
    pieces = []
    for s, hl in runs_of(text):
        s = s.strip()
        if not s: continue
        if hl:
            tx = styled(s, int(size * 1.06), INK, 850, 0)
            bx = Image.new('RGBA', (tx.width + 30, tx.height + 18), (0, 0, 0, 0))
            ImageDraw.Draw(bx).rounded_rectangle([0, 0, bx.width - 1, bx.height - 1], 16, fill=YEL + (255,))
            bx.alpha_composite(tx, (15, 9)); pieces.append(bx)
        else: pieces.append(styled(s, size, WHITE, 760, 0))
    gap = 16; hh = max(p.height for p in pieces)
    out = Image.new('RGBA', (sum(p.width for p in pieces) + gap * (len(pieces) - 1), hh), (0, 0, 0, 0)); x = 0
    for p in pieces: out.alpha_composite(p, (x, (hh - p.height) // 2)); x += p.width + gap
    return out
CI = [(P.m(s, a), P.m(s, b), cap_text(t)) for s, a, b, t in CAPS]
CAPS2 = [(s, (CI[i + 1][0] if i + 1 < len(CI) and CI[i + 1][0] - e < 0.35 else e), im) for i, (s, e, im) in enumerate(CI)]
PADX, PADY, CY = 30, 16, int(H * 0.775)

def draw_caps(fr, t):
    cur = None; prev = None
    for j, (cs, ce, im) in enumerate(CAPS2):
        if cs <= t < ce: cur = j; break
    if cur is None: return
    cs, ce, im = CAPS2[cur]
    tw, th = im.width + 2 * PADX, im.height + 2 * PADY
    lt = t - cs
    if cur > 0 and CAPS2[cur - 1][1] >= cs - 0.01:            # continuous: morph the box size
        pim = CAPS2[cur - 1][2]; pw, ph = pim.width + 2 * PADX, pim.height + 2 * PADY
        k = ease_out(lt / 0.16); bw = pw + (tw - pw) * k; bh = ph + (th - ph) * k; ba = 1.0
    else:
        k = ease_out(lt / 0.18); bw = tw * (0.7 + 0.3 * k); bh = th * (0.7 + 0.3 * k); ba = k
    if ce - t < 0.12 and not (cur + 1 < len(CAPS2) and CAPS2[cur + 1][0] <= ce + 0.01):
        o = ease_in((0.12 - (ce - t)) / 0.12); ba *= 1 - o; bw *= 1 - 0.15 * o
    box = Image.new('RGBA', (int(bw), int(bh)), (0, 0, 0, 0))
    ImageDraw.Draw(box).rounded_rectangle([0, 0, int(bw) - 1, int(bh) - 1], 22, fill=(14, 14, 18, int(190 * ba)))
    put(fr, shadow(box, 16, (0, 8), 0.35 * ba, 30), W / 2, CY, 1.0)
    kt = ease_out(lt / 0.14)
    put(fr, im, W / 2, CY + 10 * (1 - kt), kt * ba, 0.94 + 0.06 * kt)

# ---------------- render
def render(t, raw, still=False):
    img = smooth_skin(Image.frombuffer('RGB', (BW, BH), raw), (int(0.42 * BW), int(0.27 * BH), int(0.33 * BW), int(0.16 * BH)))
    i, kind, arg, lt = Q.layout(t)
    fr = None
    for j in range(1, len(L)):
        if j not in TR: continue
        tk, pre, post = TR[j]; tb = L[j][0]
        if tb - pre <= t < tb + post:
            a = np.asarray(compose(j - 1, t, img, still).convert('RGB')).astype(np.float32)
            b = np.asarray(compose(j, t, img, still).convert('RGB')).astype(np.float32)
            p = (t - (tb - pre)) / (pre + post)
            if tk.startswith('top_'):
                out = b.copy(); out[:HALF] = transition(tk[4:] if tk != 'top_whip' else 'top_whip', a[:HALF], b[:HALF], p, pre + post)
            else:
                out = transition(tk, a, b, p, pre + post)
            fr = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert('RGBA'); break
    if fr is None: fr = compose(i, t, img, still)
    draw_caps(fr, t)
    return fr

def sfx_plan():
    s = [(0.0, 'impact', -8), (0.0, 'sub_boom', -14), (0.75, 'blip_up', -17)]
    for j, (tk, pre, post) in TR.items():
        for name, off, g in SFX_TR[tk]: s.append((L[j][0] + off, name, g))
    s += [(6.25, 'blip_up', -18), (P.T_100, 'cash', -13), (P.T_100, 'stamp', -16), (9.6, 'count', -18), (11.62, 'pop', -15),
          (P.T_3Q, 'stamp', -16), (P.T_3Q + 0.12, 'blip_down', -18), (P.G[6], 'whip_lr', -18),
          (18.67, 'blip_up', -17), (26.42, 'blip_up', -17), (31.41, 'cash', -15), (35.67, 'blip_up', -17),
          (36.0, 'count', -20), (36.3, 'count', -20), (36.6, 'count', -20), (39.2, 'count', -17), (42.0, 'sub_boom', -13),
          (P.T_SPEC, 'light_sweep', -19), (P.T_FREE, 'stamp', -10), (49.0, 'typing', -15), (49.35, 'blip_up', -16), (DUR - 0.5, 'tape_stop', -18)]
    for k in range(10): s.append((P.T_TEN + k * 0.045, 'count', -19 - (k % 2)))
    for tp in (P.G[7], P.G[10], P.G[11]): s += [(tp + 0.06, 'stamp', -17), (tp + 0.3, 'count', -19)]
    for tp in P.PUNCH[1:6]: s.append((tp - 0.02, 'whip_rl', -24))
    return sorted(s)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        run(lambda t, raw: render(t, raw, True), OUT + '/base.mov', None, [float(x) for x in sys.argv[2:]], OUT + '/preview.jpg')
    else:
        n = run(render, OUT + '/base.mov', OUT + '/video_gfx.mp4')
        json.dump({'dur': DUR, 'sfx': sfx_plan(), 'frames': n}, open(OUT + '/plan_sfx.json', 'w'))
        print('frames', n)
