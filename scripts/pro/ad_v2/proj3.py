"""content_sale ad v3 — speaker / split-screen B-roll / full-frame graphs, Google Sans Flex kinetic type.
  python3 proj3.py prep            -> pre-render B-roll windows (broll_w/)
  python3 proj3.py still 0.1 2 ... -> preview.jpg
  python3 proj3.py                 -> video_gfx.mp4 + plan_sfx.json"""
import os, sys, json, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import proj2 as P
from proj2 import *

OUT = P.OUT
A, B = 'A', 'B'
m, G, DUR = P.m, P.G, P.DUR
P.WHIPS = []; P.THROUGH = []          # transitions are handled here, per layout change
HALF = H // 2

# ---------------- layout timeline: (t0, t1, kind, arg)
L = [
    (0.00, 1.30, 'A', None),
    (1.30, 3.36, 'S', 'money1'),
    (3.36, 4.67, 'GD', None),            # sales falling graph
    (4.67, 6.15, 'A', None),
    (6.15, 8.40, 'S', 'team2'),
    (8.40, 11.54, 'A', None),
    (11.54, 14.40, 'S', 'office1'),
    (14.40, 18.59, 'A', None),
    (18.59, 20.81, 'S', 'cam1'), (20.81, 22.58, 'S', 'cam2'),
    (22.58, 26.34, 'A', None),
    (26.34, 29.29, 'S', 'social1'), (29.29, 31.33, 'S', 'phone1'), (31.33, 32.62, 'S', 'pack1'),
    (32.62, 35.59, 'A', None),
    (35.59, 38.51, 'S', 'DASH'),
    (38.51, 41.12, 'A', None),
    (41.12, 42.70, 'GU', None),          # sales rising graph
    (42.70, 46.91, 'A', None),
    (46.91, 48.90, 'S', 'team1'),
    (48.90, DUR + 0.1, 'S', 'chat1'),
]
SRC_IN = {'money1': 3.0, 'team2': 0.5, 'office1': 8.0, 'cam1': 2.0, 'cam2': 3.0, 'social1': 1.5, 'phone1': 3.0,
          'pack1': 0.8, 'team1': 4.0, 'chat1': 0.5}
WIN = {}
for t0, t1, k, a in L:
    if k == 'S' and a != 'DASH': WIN[a] = (t0, t1)

def layout(t):
    for i, (t0, t1, k, a) in enumerate(L):
        if t0 <= t < t1: return i, k, a, t - t0
    return len(L) - 1, L[-1][2], L[-1][3], t - L[-1][0]

def prep():
    os.makedirs(OUT + '/broll_w', exist_ok=True)
    for name, (t0, t1) in WIN.items():
        d = t1 - t0 + 0.4; ss = SRC_IN[name]
        # 16:9 -> 1.125 panel, 1.2x oversampled for the slow push
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', f'{OUT}/broll/{name}.mp4', '-t', f'{d:.2f}', '-an',
                        '-vf', 'crop=ih*1.125:ih,scale=1296:1152:flags=lanczos,fps=30,eq=contrast=1.04:saturation=0.95',
                        '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', f'{OUT}/broll_w/{name}.mp4'], check=True)
        print('ok', name)

class Reader:
    def __init__(self, path): self.cap = cv2.VideoCapture(path); self.i = -1; self.fr = None
    def get(self, idx):
        while self.i < idx:
            ok, f = self.cap.read()
            if not ok: break
            self.fr = f; self.i += 1
        return self.fr
_rd = {}
def broll_frame(name, lt, still=False):
    if still:
        cap = cv2.VideoCapture(f'{OUT}/broll_w/{name}.mp4'); cap.set(cv2.CAP_PROP_POS_FRAMES, int(lt * 30)); ok, f = cap.read()
    else:
        if name not in _rd: _rd[name] = Reader(f'{OUT}/broll_w/{name}.mp4')
        f = _rd[name].get(int(lt * 30))
    f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
    t0, t1 = WIN[name]; u = lt / max(t1 - t0, 0.1)
    z = 1.0 + 0.10 * ease_io(u)                                 # slow push on every B-roll shot
    cw, ch = 1296 / 1.2 / z * 1.2 / 1.0, 1152 / z
    cw = 1296 / z; x0 = (1296 - cw) / 2; y0 = (1152 - ch) / 2
    im = Image.fromarray(f).resize((W, HALF), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
    return im

# ---------------- speaker bottom panel (split)
def speaker_panel(raw_img, t, i):
    t0, t1 = L[i][0], L[i][1]
    u = (t - t0) / max(t1 - t0, 0.1)
    isB = P.SEGS[P.piece_at(t)[0]][0] == 'B'
    zz = (1.22 if isB else 1.0) + 0.06 * ease_io(u)
    cw = BW / zz; ch = cw * HALF / W
    fy = 0.30 * BH if isB else 0.355 * BH
    y0 = min(max(fy - 0.27 * ch, 0), BH - ch); x0 = (BW - cw) / 2
    return raw_img.resize((W, HALF), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))

# ---------------- dashboard panel (Data point) — illustrative, no invented figures
BG = (245, 245, 242)
def dash_panel(lt):
    im = Image.new('RGBA', (W, HALF), BG + (255,)); d = ImageDraw.Draw(im)
    im.alpha_composite(gs('ADS DATA', 54, 850, 120, 0, INK), (60, 40))
    im.alpha_composite(gs('Reach · Clicks · Sales', 34, 450, 100, 0, (120, 120, 126)), (64, 118))
    x0, y0, x1, y1 = 70, 230, W - 70, 860
    for k in range(5):
        yy = y0 + (y1 - y0) * k / 4; d.line([(x0, yy), (x1, yy)], fill=(222, 222, 222, 255), width=2)
    hs = [0.32, 0.45, 0.4, 0.58, 0.55, 0.72, 0.86]; n = len(hs); bw = (x1 - x0) / n * 0.55
    for k, h in enumerate(hs):
        p = ease_out((lt - 0.15 - k * 0.07) / 0.45)
        if p <= 0: continue
        cx = x0 + (x1 - x0) * (k + 0.5) / n; top = y1 - (y1 - y0) * h * p
        d.rounded_rectangle([cx - bw / 2, top, cx + bw / 2, y1], 14, fill=(INK if k < n - 1 else YEL) + (255,))
    p = (lt - 0.9) / 1.2
    if p > 0:
        vals = [0.42, 0.5, 0.48, 0.66, 0.62, 0.8, 0.95]
        pts = [(x0 + (x1 - x0) * (k + 0.5) / n, y1 - (y1 - y0) * (v + 0.02)) for k, v in enumerate(vals)]
        nn = (n - 1) * min(p, 1); k = int(nn); dr = pts[:k + 1]
        if k < n - 1: f = nn - k; dr.append((pts[k][0] + (pts[k + 1][0] - pts[k][0]) * f, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * f))
        if len(dr) > 1:
            d.line(dr, fill=GREEN + (255,), width=9, joint='curve'); ex, ey = dr[-1]
            d.ellipse([ex - 14, ey - 14, ex + 14, ey + 14], fill=GREEN + (255,), outline=WHITE, width=5)
    return im

# ---------------- full-frame graphs
MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL']
def graph_frame(lt, up):
    fr = Image.new('RGBA', (W, H), BG + (255,)); d = ImageDraw.Draw(fr)
    col = GREEN if up else RED
    x0, y0, x1, y1 = 90, 640, W - 90, 1240
    for k in range(5):
        yy = y0 + (y1 - y0) * k / 4; d.line([(x0, yy), (x1, yy)], fill=(222, 222, 222, 255), width=3)
    for k, mo in enumerate(MONTHS):
        lab = gs(mo, 30, 500, 100, 0, (140, 140, 146)); fr.alpha_composite(lab, (int(x0 + (x1 - x0) * k / 6 - lab.width / 2), y1 + 18))
    vals = [0.25, 0.38, 0.33, 0.55, 0.5, 0.74, 0.93] if up else [0.9, 0.8, 0.85, 0.62, 0.68, 0.4, 0.12]
    pts = [(x0 + (x1 - x0) * k / 6, y1 - (y1 - y0) * v) for k, v in enumerate(vals)]
    p = ease_io((lt - 0.1) / 0.85); nn = 6 * p; k = int(nn); dr = pts[:k + 1]
    if k < 6: f = nn - k; dr.append((pts[k][0] + (pts[k + 1][0] - pts[k][0]) * f, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * f))
    if len(dr) > 1:
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).polygon(dr + [(dr[-1][0], y1), (dr[0][0], y1)], fill=col + (40,))
        fr.alpha_composite(ov); d = ImageDraw.Draw(fr)
        d.line(dr, fill=col + (255,), width=14, joint='curve'); ex, ey = dr[-1]
        r = 20 + 6 * math.sin(lt * 12) * (p >= 1)
        d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=col + (255,), outline=WHITE, width=6)
    kin(fr, 'SALES', lt, 0.0, W / 2 - 50, 400, 210, col, 100, 1000, 151, 125, 0.045, 0.34, track=8, slnt=0 if up else -10 * ease_out((lt - 0.5) / 0.3))
    a = ease_out((lt - 0.5) / 0.25)
    if a > 0: tri(fr, W / 2 + 395, 400 + (-30 if up else 30) * (1 - a), 58, col, up, a)
    return fr

# ---------------- seam type (centred on the split line)
SEAM = H // 2
K_SPEND = km('ចំណាយលើ Ads រាល់ខែ', 50, WHITE, True)
K_FB = km('ក្រុមជំនាញ Facebook Ads', 46, WHITE, True)
K_CONTENT = km('ក្រុមប្រឹក្សាផ្នែក Content', 46, WHITE, True)
K_DATA = km('ក្រុមវិភាគទិន្នន័យ Ads', 46, WHITE, True)
K_SALES = km('ទទួលបានការលក់ច្រើន', 46, WHITE, True)
K_CONS = km('ការប្រឹក្សាយោបល់', 50, WHITE, True)
def seam(fr, t):
    def blk(word, t0, t1, sub=None, size=128, col=WHITE, w0=100, wd0=151, wd1=110, num=None):
        if not (t0 - 0.01 <= t < t1 + 0.25): return
        out = t1
        if num:
            kin(fr, num, t, t0, 150, SEAM - 30, 150, YEL, 100, 1000, 40, 100, 0, 0.3, out, sh=True)
        kin(fr, word, t, t0 + (0.08 if num else 0), W / 2 + (60 if num else 0), SEAM - 30, size, col, w0, 950, wd0, wd1, 0.028, 0.3, out, sh=True, track=4)
        if sub is not None: rise(fr, sub, t, t0 + 0.3, W / 2 + (60 if num else 0), SEAM - 150, out, 16)
    blk('SPEND', 1.38, 3.25, K_SPEND, col=WHITE)
    blk('SOLUTION', 6.25, 8.28, None, 118)
    blk('TEAMS', 11.62, 14.28, km('ក្រុមការងារជំនាញ', 48, WHITE, True), 128, num='3')
    blk('CONTENT', 18.67, 22.46, K_CONTENT, 120, num='01')
    blk('FB ADS', 26.42, 31.21, K_FB, 124, num='02')
    blk('SALES', 31.41, 32.5, K_SALES, 140, col=YEL)
    blk('DATA', 35.67, 38.4, K_DATA, 140, num='03')
    blk('CONSULT', 46.99, P.T_FREE - 0.05, K_CONS, 118)
    if t >= P.T_FREE:
        k = ease_out((t - P.T_FREE) / 0.2); o = ease_in((t - 48.78) / 0.12) if t > 48.78 else 0
        st = gs('FREE', 190, 1000, 125, 0, YEL, True).rotate(5 * k, resample=Image.BICUBIC, expand=True)
        put(fr, st, W / 2, SEAM - 20, k * (1 - o), 1.6 - 0.6 * k)
    if t >= 48.98:
        k = ease_out((t - 48.98) / 0.3)
        put(fr, P.TGI, W / 2 - 340, SEAM - 30, k, 0.6 + 0.4 * k)
        kin(fr, 'Telegram', t, 49.0, W / 2 + 80, SEAM - 30, 120, WHITE, 150, 900, 151, 100, 0.025, 0.3, sh=True)
        rise(fr, P.K_LINK, t, 49.4, W / 2 + 20, SEAM - 150, None, 16)

# ---------------- wall / chest type that stays on speaker-only layouts (from v2, retimed)
def speaker_type(fr, t):
    if t < 1.30:   # hook — on screen at frame 0
        rise(fr, P.K_BOOST, t, -0.2, W / 2, 78, None, 16)
        kin(fr, 'SALES', t, -0.3, W / 2 - 60, 205, 176, INK, 120, 1000, 151, 125, 0.05, 0.36, track=6)
        a = ease_out((t - 0.75) / 0.25)
        if a > 0: kin(fr, '?', t, 0.75, W / 2 + 385, 205, 176, RED, 100, 1000, 40, 100, 0, 0.3)
    if 8.40 <= t < 11.54:
        kin(fr, '$100', t, P.T_100 - 0.08, W / 2 - 60, P.CHY - 20, 230, WHITE, 60, 1000, 25, 100, 0.05, 0.4, 11.4, sh=True)
        rise(fr, P.K_MONTH, t, P.T_100 + 0.3, W / 2 + 290, P.CHY - 20, 11.4, 20)
        if t >= 9.6: kin(fr, 'ONLY', t, 9.6, W / 2, 175, 120, INK, 100, 950, 151, 100, 0.03, 0.3, 11.4, track=10)
    if 14.40 <= t < 18.59:
        kin(fr, '3', t, P.T_3Q - 0.05, W / 2 - 60, P.CHY - 10, 260, YEL, 60, 1000, 25, 100, 0, 0.35, 17.3, sh=True)
        kin(fr, '?', t, P.T_3Q + 0.12, W / 2 + 80, P.CHY - 10, 260, WHITE, 60, 1000, 25, 100, 0, 0.35, 17.3, sh=True)
        if t >= G[6]: kin(fr, "LET'S GO", t, G[6], W / 2, 175, 120, INK, 100, 950, 151, 100, 0.03, 0.3, 17.3, track=8)
        point_block(fr, t, 1, G[7], 18.45)
    if 22.58 <= t < 26.34: point_block(fr, t, 2, G[10], 26.2)
    if 32.62 <= t < 35.59: point_block(fr, t, 3, G[11], 35.45)
    if 38.51 <= t < 41.12:
        if t >= 39.2: kin(fr, 'EVERY $', t, 39.2, W / 2, 175, 120, INK, 100, 950, 151, 100, 0.03, 0.3, 41.0, track=8)
    if 42.70 <= t < 46.91:
        kin(fr, 'SPECIAL', t, P.T_SPEC, W / 2, 175, 110, INK, 100, 950, 151, 100, 0.03, 0.3, 46.75, track=10)
        if t >= P.T_TEN:
            n = min(10, 1 + int((t - P.T_TEN) / 0.045))
            kin(fr, str(n), t, P.T_TEN - 0.3, W / 2 - 150, P.CHY - 10, 240, YEL, 1000, 1000, 100, 100, 0, 0.01, 46.75, sh=True)
            rise(fr, P.K_FIRST, t, P.T_TEN + 0.2, W / 2 + 130, P.CHY - 30, 46.75, 16)

def point_block(fr, t, n, t0, t1): P.point_block(fr, t, n, t0, t1)

# ---------------- transitions between layouts
BOUND = [L[i][0] for i in range(1, len(L))]
GRAPHS_IN = [3.36, 41.12]; GRAPHS_OUT = [4.67, 42.70]
SWAP = [20.81, 29.29, 31.33, 48.90]         # B-roll -> B-roll inside a split: top panel whip only

def post(fr, t):
    a = None
    for tb in BOUND:
        if tb in SWAP: continue
        zoomy = tb in GRAPHS_IN or tb in GRAPHS_OUT
        if tb - 0.12 <= t < tb:
            k = ease_in((t - (tb - 0.12)) / 0.12)
            return zoom_blur(fr, 0.16 * k) if zoomy else whip(fr, -W * 0.4 * k, k)
        if tb <= t < tb + 0.16:
            k = 1 - ease_out((t - tb) / 0.16)
            return zoom_blur(fr, 0.14 * k) if zoomy else whip(fr, W * 0.4 * k, k)
    return fr

def whip(fr, dx, k):
    a = np.asarray(fr.convert('RGB'))
    a = cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    L_ = int(10 + 120 * k); a = cv2.filter2D(a, -1, np.ones((1, L_), np.float32) / L_)
    return Image.fromarray(a).convert('RGBA')

def swap_top(top, t):
    for tb in SWAP:
        if tb <= t < tb + 0.16:
            k = 1 - ease_out((t - tb) / 0.16)
            a = np.asarray(top.convert('RGB')); a = cv2.warpAffine(a, np.float32([[1, 0, W * 0.45 * k], [0, 1, 0]]), (W, HALF), borderMode=cv2.BORDER_REFLECT)
            L_ = int(10 + 120 * k); a = cv2.filter2D(a, -1, np.ones((1, L_), np.float32) / L_); return Image.fromarray(a).convert('RGBA')
    return top

def render(t, raw, still=False):
    i, kind, arg, lt = layout(t)
    img = smooth_skin(Image.frombuffer('RGB', (BW, BH), raw), (int(0.42 * BW), int(0.27 * BH), int(0.33 * BW), int(0.16 * BH)))
    if kind == 'A':
        fr = P.camera2(img, t); speaker_type(fr, t)
    elif kind in ('GD', 'GU'):
        fr = graph_frame(lt, kind == 'GU')
    else:
        fr = Image.new('RGBA', (W, H), (0, 0, 0, 255))
        top = dash_panel(lt) if arg == 'DASH' else broll_frame(arg, lt, still).convert('RGBA')
        if i > 0 and L[i - 1][2] == 'S' and t - L[i][0] < 0.16: top = swap_top(top, t)
        elif t - L[i][0] < 0.3:                                                   # panel drops in
            k = ease_out((t - L[i][0]) / 0.3); top = top.copy()
        fr.paste(top, (0, 0)); fr.paste(speaker_panel(img, t, i).convert('RGBA'), (0, HALF))
        seam(fr, t)
    fr = post(fr, t)
    P.draw_caps(fr, t)
    return fr

def sfx_plan():
    s = [(0.0, 'impact', -8), (0.05, 'riser', -24), (0.75, 'pop', -16)]
    for tb in BOUND:
        if tb in GRAPHS_IN: s += [(tb - 0.45, 'riser', -19), (tb - 0.04, 'whoosh', -13), (tb + 0.55, 'impact', -14)]
        elif tb in SWAP: s.append((tb - 0.04, 'swish', -17))
        else: s.append((tb - 0.13, 'whoosh', -16))
    s += [(6.25, 'pop', -16), (P.T_100, 'impact', -12), (9.6, 'tick', -18), (11.62, 'pop', -15),
          (P.T_3Q, 'pop', -15), (P.T_3Q + 0.12, 'tick', -16), (G[6], 'swish', -17),
          (18.67, 'pop', -15), (26.42, 'pop', -15), (31.41, 'ding', -16), (35.67, 'pop', -15), (36.2, 'tick', -19), (36.5, 'tick', -19),
          (39.2, 'tick', -17), (P.T_SPEC, 'swish', -17), (P.T_TEN, 'tick', -17), (P.T_TEN + 0.15, 'tick', -18), (P.T_TEN + 0.3, 'tick', -18),
          (P.T_TEN + 0.42, 'pop', -14), (46.99, 'pop', -16), (P.T_FREE, 'impact', -12), (49.0, 'pop', -13), (DUR - 0.6, 'ding', -20)]
    for n, tp in ((1, G[7]), (2, G[10]), (3, G[11])): s += [(tp + 0.06, 'pop', -15), (tp + 0.3, 'tick', -18)]
    return sorted(s)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'prep': prep()
    elif len(sys.argv) > 1 and sys.argv[1] == 'still':
        run(lambda t, raw: render(t, raw, True), OUT + '/base.mov', None, [float(x) for x in sys.argv[2:]], OUT + '/preview.jpg')
    else:
        n = run(render, OUT + '/base.mov', OUT + '/video_gfx.mp4')
        json.dump({'dur': DUR, 'sfx': sfx_plan(), 'frames': n}, open(OUT + '/plan_sfx.json', 'w'))
        print('frames', n)
