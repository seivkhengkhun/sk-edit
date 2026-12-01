"""content_sale ad v2 — editorial kinetic typography (Google Sans Flex variable axes), no template cards.
  python3 proj2.py still 0.1 3.5 ...  -> preview.jpg      python3 proj2.py -> video_gfx.mp4 + plan_sfx.json"""
import os, sys, json, math
sys.path.insert(0, os.path.expanduser('~/.claude/skills/sk-edit/scripts/pro'))
from pro_lib import *

OUT = os.path.dirname(os.path.abspath(__file__))
SEGS = [tuple(s) for s in json.load(open(OUT + '/segs2.json'))]
GRP = json.load(open(OUT + '/groups.json'))
STARTS, acc = [], 0.0
for s, a, b in SEGS: STARTS.append(acc); acc += b - a
DUR = acc
GSTART = {}
for i, g in enumerate(GRP): GSTART.setdefault(g, STARTS[i])

def m(src, t):
    best = None
    for (s, a, b), st in zip(SEGS, STARTS):
        if s != src: continue
        if a <= t <= b: return st + t - a
        d = a - t if t < a else t - b
        if best is None or d < best[0]: best = (d, st + (0 if t < a else b - a))
    if best and best[0] < 0.6: return best[1]
    raise ValueError(f'{src} {t} is cut')

def piece_at(t):
    for i in range(len(STARTS) - 1, -1, -1):
        if t >= STARTS[i]: return i, t - STARTS[i]
    return 0, t

A, B = 'A', 'B'
YEL = (255, 212, 0); RED = (226, 38, 38); GREEN = (22, 170, 90); TGB = (42, 171, 238)

# ---------------- captions (Khmer: Kantumruy · Latin/numbers: Google Sans Flex) ; *kw* = yellow, bigger
CAPS = [
    (A, 0.90, 1.46, 'ចំណាយលុយ'), (A, 1.54, 2.28, 'លើការជួលគេ'), (A, 2.42, 3.18, 'ផ្សព្វផ្សាយ'), (A, 3.20, 3.62, 'ប្រចាំខែ'),
    (A, 3.70, 4.24, 'អស់*ច្រើនណាស់*'), (A, 4.52, 5.22, 'ប៉ុន្តែការលក់'), (A, 5.24, 5.80, 'នៅតែ*ធ្លាក់ចុះ*'),
    (A, 30.28, 30.94, 'អញ្ចឹងកុំទុក'), (A, 30.96, 31.74, 'បញ្ហាហ្នឹងទៀត'),
    (A, 32.08, 32.84, 'យើងមាន*ដំណោះស្រាយ*'), (A, 32.86, 34.24, 'ជូនអ្នកទាំងអស់គ្នា'),
    (B, 1.141, 1.761, 'ត្រឹម *$100*'), (B, 1.781, 2.201, 'ក្នុងមួយខែ'), (B, 2.281, 2.782, 'អ្នកទាំងអស់គ្នា'),
    (B, 2.802, 3.362, 'ទទួលបាន'), (B, 3.402, 4.242, 'ក្រុមការងារជំនាញ'), (B, 4.242, 4.903, 'រហូតដល់ទៅ*បី*'),
    (B, 4.963, 5.503, 'ស្ថាប័ន'), (B, 5.503, 6.263, 'ដើម្បីជួយជំរុញ'), (B, 6.283, 6.804, '*ការលក់*'), (B, 6.804, 7.324, 'អ្នកទាំងអស់គ្នា'),
    (A, 42.943, 43.483, 'ចង់ដឹងថា'), (A, 43.543, 44.123, '*បីផ្នែក*'), (A, 44.143, 44.503, 'ដែលយើងនិយាយ'),
    (A, 44.523, 45.083, 'ខាងលើហ្នឹង'), (A, 45.103, 45.623, 'ជាអ្វីអត់?'), (A, 47.983, 48.243, 'តោះ!'),
    (A, 49.803, 50.143, '*ទីមួយ*'), (A, 50.583, 51.263, 'បងប្អូនទទួលបាន'), (A, 51.263, 52.163, 'ក្រុមការងារប្រឹក្សា'),
    (A, 52.243, 52.763, 'ផ្នែក *Content*'), (A, 53.083, 53.723, 'ដើម្បីធានាថា'), (A, 53.743, 54.603, 'Content ដែលអ្នក'),
    (A, 54.643, 55.483, 'ចេញទៅពេលក្រោយ'), (A, 55.703, 56.183, 'គឺបង្កើន'), (A, 56.183, 56.643, '*ទំនុកចិត្ត*'),
    (A, 56.883, 57.463, 'របស់អតិថិជន'), (A, 57.523, 58.303, 'កាន់តែច្រើនជាងមុន'),
    (A, 76.705, 77.045, '*ទីពីរ*'), (A, 77.425, 78.405, 'ក្រុមការងារជំនាញ'), (A, 78.425, 79.005, '*Facebook Ads*'),
    (A, 79.105, 79.885, 'នឹងព្យាយាមរក'), (A, 79.885, 80.625, 'វីដេអូណាមួយ'), (A, 80.645, 81.625, 'របស់អ្នកទាំងអស់គ្នា'),
    (A, 81.625, 82.265, 'ដើម្បីធានាថា'), (A, 82.305, 83.185, 'វីដេអូដែលអ្នក'), (A, 83.185, 83.625, '*Boost* ទៅ'),
    (A, 83.665, 84.385, 'ទទួលបាន*ការលក់*'), (A, 84.405, 84.945, 'ច្រើនមែនទែន'),
    (A, 87.685, 88.525, 'ចំណែក*ទីបី*វិញ'), (A, 88.565, 89.745, 'គឺទាក់ទងជាមួយនឹង'), (A, 89.745, 90.645, '*ការវិភាគទិន្នន័យ*'),
    (A, 90.925, 91.845, 'ពួកយើងមានក្រុមការងារ'), (A, 91.845, 92.665, 'វិភាគទិន្នន័យ'), (A, 92.925, 93.426, 'ពី *Ads* របស់'),
    (A, 93.426, 93.926, 'អ្នកទាំងអស់គ្នា'), (A, 104.466, 105.166, 'ដើម្បីធានាថា'), (A, 105.246, 105.926, 'រាល់ការចំណាយ'),
    (A, 105.946, 106.926, 'របស់អ្នកទាំងអស់គ្នា'), (A, 107.066, 107.646, 'គឺជួយបង្កើន'), (A, 107.666, 108.006, '*ការលក់*'),
    (A, 121.307, 122.387, 'អញ្ចឹងកញ្ចប់មួយនេះ'), (A, 122.427, 123.147, 'គឺ*ពិសេស*មែនទែន'), (A, 123.427, 124.607, 'សម្រាប់ *10* នាក់ដំបូង'),
    (A, 124.607, 125.467, 'ដែលឆាតមកយើង'), (A, 125.487, 126.347, 'តាមរយៈវីដេអូនេះ'),
    (A, 126.687, 127.288, 'នឹងទទួលបាន'), (A, 127.288, 128.028, 'ការប្រឹក្សាយោបល់'), (A, 128.028, 128.628, '*អត់គិតថ្លៃ*'),
    (A, 129.248, 129.668, 'ឆាតចូល'), (A, 131.548, 131.908, '*Telegram*'), (A, 131.968, 132.448, 'ដែលមានលីង'),
    (A, 132.468, 133.088, 'នៅខាងលើ Caption'),
]

def cap_img(text, size=82):
    pieces = []
    for s, hl in runs_of(text):
        s = s.strip()
        if s: pieces.append(styled(s, int(size * 1.12) if hl else size, YEL if hl else WHITE, 850 if hl else 760, 5))
    gap = 18; hh = max(p.height for p in pieces)
    out = Image.new('RGBA', (sum(p.width for p in pieces) + gap * (len(pieces) - 1), hh), (0, 0, 0, 0)); x = 0
    for p in pieces: out.alpha_composite(p, (x, hh - p.height)); x += p.width + gap
    return shadow(out, blur=12, off=(0, 6), alpha=0.6, pad=34)
CI = [(m(s, a), m(s, b), cap_img(t)) for s, a, b, t in CAPS]
CAPIMG = [(s, (CI[i + 1][0] if i + 1 < len(CI) and CI[i + 1][0] - e < 0.35 else e), im) for i, (s, e, im) in enumerate(CI)]

def draw_caps(fr, t):
    for cs, ce, im in CAPIMG:
        if cs <= t < ce:
            k = 1.0 if cs == 0 else ease_out((t - cs) / 0.12)
            put(fr, im, W / 2, int(H * 0.775) + 16 * (1 - k), k, 0.9 + 0.1 * k); break

# ---------------- Google Sans Flex variable kinetic type
_gc = {}
def gs(s, size, wght=800, wdth=100, slnt=0, col=INK, sh=False):
    key = (s, size, int(wght // 25 * 25), int(wdth // 4 * 4), int(slnt), col, sh)
    if key in _gc: return _gc[key]
    f = ImageFont.truetype(GS, size); f.set_variation_by_axes([min(144, size), key[3], key[2], 0, key[4]])
    w = int(f.getlength(s)) + int(size * 0.3); h = int(size * 1.35)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).text((int(size * 0.15), int(size * 1.05)), s, font=f, fill=col + (255,), anchor='ls')
    if sh: im = shadow(im, 14, (0, 6), 0.55, 30)
    if len(_gc) > 4000: _gc.clear()
    _gc[key] = im; return im

def adv(s, size, wght, wdth):
    f = ImageFont.truetype(GS, size); f.set_variation_by_axes([min(144, size), wdth, wght, 0, 0]); return f.getlength(s)

def kin(fr, text, t, t0, cx, cy, size, col=INK, w0=150, w1=900, wd0=151, wd1=100, stag=0.035, dur=0.34,
        t_out=None, sh=False, slnt=0, track=0, align='c'):
    """letter-staggered rise + weight/width morph; out = letters lift away while thinning."""
    if t < t0 - 0.01: return
    fa = ImageFont.truetype(GS, size); fa.set_variation_by_axes([min(144, size), wd1, w1, 0, 0])
    adv_ = [fa.getlength(ch) + track for ch in text]; tw = sum(adv_) - track
    x = cx - tw / 2 if align == 'c' else cx
    for i, ch in enumerate(text):
        p = ease_out((t - t0 - i * stag) / dur)
        q = ease_in((t - t_out - i * stag * 0.6) / 0.22) if t_out is not None and t >= t_out else 0
        if p > 0 and ch != ' ' and q < 1:
            im = gs(ch, size, w0 + (w1 - w0) * p - 500 * q, wd0 + (wd1 - wd0) * p, slnt, col, sh)
            off = (im.width - (im.width - (0 if not sh else 60))) / 2
            put(fr, im, x + adv_[i] / 2 - (0 if not sh else 0) + (size * 0.15 - (im.width - (60 if sh else 0) - fa.getlength(ch)) / 2) * 0,
                cy + size * 0.32 * (1 - p) - size * 0.4 * q, p * (1 - q))
        x += adv_[i]
    return tw

def km(text, size, col=INK, sh=False):
    im = styled(text, size, col, 700, 0)
    return shadow(im, 12, (0, 5), 0.55, 30) if sh else im

def rise(fr, im, t, t0, cx, cy, t_out=None, dist=30):
    if t < t0: return
    k = ease_out((t - t0) / 0.3); o = ease_in((t - t_out) / 0.2) if t_out is not None and t >= t_out else 0
    put(fr, im, cx, cy + dist * (1 - k) - dist * o, k * (1 - o))

def tri(fr, cx, cy, s, col, up, a=1.0):
    ov = Image.new('RGBA', (int(s * 2), int(s * 2)), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    pts = [(s * 0.2, s * 1.45), (s * 1.8, s * 1.45), (s, s * 0.35)] if up else [(s * 0.2, s * 0.55), (s * 1.8, s * 0.55), (s, s * 1.65)]
    d.polygon(pts, fill=col + (255,)); put(fr, ov, cx, cy, a)

def line_chart(fr, p, up, y0, y1, col, a=1.0):
    vals = [0.2, 0.35, 0.3, 0.55, 0.5, 0.75, 0.95] if up else [0.9, 0.78, 0.84, 0.6, 0.66, 0.38, 0.12]
    xs = [70 + (W - 140) * k / 6 for k in range(7)]; pts = [(x, y1 - (y1 - y0) * v) for x, v in zip(xs, vals)]
    n = 6 * min(max(p, 0), 1); k = int(n); dr = pts[:k + 1]
    if k < 6: f = n - k; dr.append((pts[k][0] + (pts[k + 1][0] - pts[k][0]) * f, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * f))
    if len(dr) < 2: return
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.line(dr, fill=col + (int(255 * a),), width=9, joint='curve')
    ex, ey = dr[-1]; d.ellipse([ex - 13, ey - 13, ex + 13, ey + 13], fill=col + (int(255 * a),))
    fr.alpha_composite(ov)

# ---------------- timing (output seconds)
G = GSTART
T_DROP = m(A, 5.42); T_SOL = m(A, 32.382); T_OFFER = G[4]; T_100 = m(B, 1.381); T_THREE = m(B, 4.803)
T_Q = G[5]; T_3Q = m(A, 43.543); T_GO = G[6]
T_P1, T_P2, T_P3 = G[7], G[10], G[11]
T_UPW = m(A, 107.066); T_UP = m(A, 107.666); T_TEN = m(A, 123.847); T_SPEC = m(A, 122.587); T_FREE = m(A, 128.148)
T_CTA = G[16]; T_TG = m(A, 131.548)
WHIPS = [G[2], G[5], G[7], G[10], G[11], G[14], G[16]]
THROUGH = [G[4], G[13]]
SHAKES = [(0.0, 16), (T_DROP, 12), (T_100, 14), (T_FREE, 14)]

# per group: (z_start, z_end, focus_y)   focus 0.0 = top-anchored (keeps head clear of wall type)
ZG = {0: (1.10, 1.03, 0.0), 1: (1.10, 1.15, 0.0), 2: (1.0, 1.04, 0.4), 3: (1.12, 1.17, 0.4), 4: (1.20, 1.28, 0.38),
      5: (1.0, 1.06, 0.4), 6: (1.18, 1.22, 0.4), 7: (1.0, 1.04, 0.0), 8: (1.08, 1.11, 0.0), 9: (1.0, 1.05, 0.0),
      10: (1.0, 1.07, 0.0), 11: (1.0, 1.04, 0.0), 12: (1.08, 1.12, 0.0), 13: (1.02, 1.07, 0.0), 14: (1.0, 1.06, 0.4),
      15: (1.12, 1.17, 0.4), 16: (1.0, 1.03, 0.4), 17: (1.08, 1.13, 0.4)}
PUNCH = [m(A, 3.70), m(A, 56.183), m(A, 78.425), m(A, 83.665), m(A, 89.745), m(A, 122.587), T_FREE]

def cam_params(t):
    i, lt = piece_at(t); g = GRP[i]
    gs_, ge = G[g], (G[g + 1] if g + 1 in G else DUR)
    z0, z1, fy = ZG[g]
    u = (t - gs_) / max(ge - gs_, 0.01)
    z = z0 + (z1 - z0) * ease_io(u)                                  # slow push across the group
    if i > 0 and GRP[i - 1] == g: z += 0.035 * (1 if (i % 2) else -0.5) * 1.0   # hide micro jump cuts inside a group
    if g == 0 and t < 0.45: z += 0.12 * (1 - ease_out(t / 0.45))      # opening snap
    if t - gs_ < 0.25 and g not in (0,): z += 0.05 * (1 - ease_out((t - gs_) / 0.25))   # every cut lands with a settle
    for tp in PUNCH:
        if gs_ <= tp < ge and t >= tp: z += 0.06 * ease_out((t - tp) / 0.14) * (1 - 0.5 * ease_io((t - tp - 0.8) / 0.6))
    blur = 0.0
    for tb in THROUGH:                                                  # zoom-through
        if tb - 0.2 <= t < tb: k = ease_in((t - (tb - 0.2)) / 0.2); z *= 1 + 0.5 * k; blur = 0.11 * k
        if tb <= t < tb + 0.3: k = 1 - ease_out((t - tb) / 0.3); z *= 1 + 0.3 * k; blur = max(blur, 0.09 * k)
    dx = 0.0; vx = 0.0
    for tw in WHIPS:                                                    # whip pan
        if tw - 0.11 <= t < tw: k = ease_in((t - (tw - 0.11)) / 0.11); dx = -W * 0.42 * k; vx = W * 0.42 * 3 * k ** (2 / 3) / 0.11 / FPS
        if tw <= t < tw + 0.14: k = 1 - ease_out((t - tw) / 0.14); dx = W * 0.42 * k; vx = W * 0.42 * 3 * k ** (2 / 3) / 0.14 / FPS
    sx = sy = 0.0
    for ts, amp in SHAKES:
        if ts <= t < ts + 0.3:
            d = (1 - (t - ts) / 0.3) ** 2; sx += amp * d * math.sin((t - ts) * 95); sy += amp * d * math.cos((t - ts) * 71)
    return z, fy, blur, dx + sx, sy, vx

def camera2(img, t):
    z, fy, blur, dx, dy, vx = cam_params(t)
    z = max(z, 1.0)
    cw, ch = BW / z, BH / z
    x0 = min(max(0.5 * BW - cw / 2, 0), BW - cw); y0 = min(max(fy * BH - ch / 2, 0), BH - ch)
    fr = img.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
    a = np.asarray(fr)
    if abs(dx) > 0.5 or abs(dy) > 0.5:
        a = cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    if vx > 3:
        L = int(min(vx, 160)); k = np.ones((1, L), np.float32) / L; a = cv2.filter2D(a, -1, k)
    fr = Image.fromarray(a).convert('RGBA')
    return zoom_blur(fr, blur)

# ---------------- graphics
TOPY = 175          # wall headline baseline zone
CHY = 1135          # chest zone (white type on the navy shirt)
K_BOOST = km('ជួលគេ Boost រាល់ខែ', 54, (70, 70, 78))
K_3TEAM = km('ក្រុមការងារជំនាញ', 50, WHITE, True)
K_MONTH = km('/ ខែ', 70, WHITE, True)
K_FIRST = km('នាក់ដំបូង', 64, WHITE, True)
K_FREE_KM = km('ប្រឹក្សាឥតគិតថ្លៃ', 52, WHITE, True)
K_LINK = km('Link នៅខាងលើ Caption', 50, WHITE, True)
P_TITLE = {1: ('Content', 'ប្រឹក្សាផ្នែក Content'), 2: ('Facebook Ads', 'ក្រុមជំនាញ Ads'), 3: ('Data', 'វិភាគទិន្នន័យ Ads')}
P_KM = {k: km(v[1], 54, (60, 60, 68)) for k, v in P_TITLE.items()}

def tg_icon(sz=118):
    c = Image.new('RGBA', (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(c); d.ellipse([0, 0, sz - 1, sz - 1], fill=TGB + (255,))
    cx = cy = sz / 2; d.polygon([(cx - 31, cy + 2), (cx + 33, cy - 25), (cx + 19, cy + 31), (cx + 2, cy + 13)], fill=WHITE)
    return shadow(c, 12, (0, 6), 0.5, 30)
TGI = tg_icon()

def point_block(fr, t, n, t0, t1):
    if not (t0 - 0.01 <= t < t1 + 0.25): return
    to = t1
    kin(fr, f'0{n}', t, t0 + 0.06, 175, TOPY - 10, 190, INK, 100, 950, 151, 92, 0.06, 0.34, to)
    title, _ = P_TITLE[n]
    sz = 92 if len(title) < 9 else 74
    kin(fr, title, t, t0 + 0.18, 345, TOPY - 52, sz, INK, 200, 850, 140, 100, 0.022, 0.3, to, align='l')
    rise(fr, P_KM[n], t, t0 + 0.35, 345 + P_KM[n].width / 2, TOPY + 34, to, 18)
    # thin accent rule that draws across
    p = ease_io((t - t0 - 0.25) / 0.45); o = ease_in((t - to) / 0.2) if t >= to else 0
    if p > 0:
        ov = Image.new('RGBA', (W, 12), (0, 0, 0, 0)); ImageDraw.Draw(ov).rectangle([70, 3, 70 + int((W - 140) * p), 8], fill=YEL + (int(255 * (1 - o)),))
        fr.alpha_composite(ov, (0, TOPY + 78))

def frame_graphics(fr, t):
    # HOOK — on screen at frame 0: "SALES" on the wall, falls red on "ធ្លាក់ចុះ"
    if t < G[2] + 0.05:
        out = G[2] - 0.2
        rise(fr, K_BOOST, t, -0.2, W / 2, 78, out, 16)
        drop = ease_out((t - T_DROP) / 0.25) if t >= T_DROP else 0
        col = RED if t >= T_DROP else INK
        kin(fr, 'SALES', t, -0.3, W / 2 - 40, 205 + 26 * drop, 176, col, 120, 1000, 151, 125, 0.05, 0.36, out, slnt=-10 * drop, track=6)
        if t >= T_DROP:
            tri(fr, W / 2 + 330, 205 + 26 * drop, 44, RED, False, drop * (1 - (ease_in((t - out) / 0.2) if t > out else 0)))
            line_chart(fr, (t - T_DROP) / 0.8, False, 300, 420, RED, 1 - (ease_in((t - out) / 0.2) if t > out else 0))
    # SOLUTION (chest)
    kin(fr, 'SOLUTION', t, T_SOL, W / 2, CHY, 120, WHITE, 100, 900, 151, 110, 0.03, 0.3, G[4] - 0.25, sh=True, track=8)
    # $100 / ខែ  ->  3 TEAMS
    if T_OFFER <= t < G[5]:
        t_out1 = T_THREE - 0.05
        kin(fr, '$100', t, T_100 - 0.08, W / 2 - 60, CHY - 20, 230, WHITE, 60, 1000, 25, 100, 0.05, 0.4, t_out1, sh=True)
        rise(fr, K_MONTH, t, T_100 + 0.3, W / 2 + 290, CHY - 20, t_out1, 20)
        kin(fr, '3', t, T_THREE, W / 2 - 270, CHY - 10, 250, YEL, 100, 1000, 25, 100, 0, 0.35, G[5] - 0.25, sh=True)
        kin(fr, 'TEAMS', t, T_THREE + 0.12, W / 2 + 90, CHY - 50, 120, WHITE, 100, 900, 151, 100, 0.03, 0.3, G[5] - 0.25, sh=True)
        rise(fr, K_3TEAM, t, T_THREE + 0.3, W / 2 + 90, CHY + 45, G[5] - 0.25, 16)
    # 3 parts ? -> 01 02 03 row
    if T_Q <= t < T_P1:
        kin(fr, '3', t, T_3Q - 0.05, W / 2 - 60, CHY - 10, 260, YEL, 60, 1000, 25, 100, 0, 0.35, T_P1 - 0.25, sh=True)
        kin(fr, '?', t, T_3Q + 0.12, W / 2 + 80, CHY - 10, 260, WHITE, 60, 1000, 25, 100, 0, 0.35, T_GO, sh=True)
        kin(fr, '01  02  03', t, T_GO, W / 2 + 110, CHY + 120, 64, WHITE, 100, 800, 151, 100, 0.03, 0.25, T_P1 - 0.2, sh=True)
    # chapter blocks on the wall
    point_block(fr, t, 1, T_P1, G[10] - 0.25)
    point_block(fr, t, 2, T_P2, G[11] - 0.25)
    point_block(fr, t, 3, T_P3, G[13] - 0.25)
    # SALES up — callback to the hook, green
    if G[13] <= t < G[14] + 0.05:
        out = G[14] - 0.2
        kin(fr, 'SALES', t, T_UPW, W / 2 - 40, 190, 176, GREEN, 120, 1000, 151, 125, 0.05, 0.36, out, track=6)
        if t >= T_UP:
            a = ease_out((t - T_UP) / 0.25) * (1 - (ease_in((t - out) / 0.2) if t > out else 0))
            tri(fr, W / 2 + 330, 190 - 30 * (1 - a), 44, GREEN, True, a)
            line_chart(fr, (t - T_UP) / 0.7, True, 300, 430, GREEN, a)
    # special -> 10 first people -> FREE
    if G[14] <= t < T_CTA:
        kin(fr, 'SPECIAL', t, T_SPEC, W / 2, 175, 110, INK, 100, 950, 151, 100, 0.03, 0.3, T_CTA - 0.2, track=10)
        if t >= T_TEN:
            n = min(10, 1 + int((t - T_TEN) / 0.045))
            kin(fr, str(n), t, T_TEN - 0.3, W / 2 - 150, CHY - 10, 240, YEL, 1000, 1000, 100, 100, 0, 0.01, T_FREE - 0.1, sh=True)
            rise(fr, K_FIRST, t, T_TEN + 0.2, W / 2 + 130, CHY - 30, T_FREE - 0.05, 16)
        if t >= T_FREE:
            k = ease_out((t - T_FREE) / 0.2)
            st = gs('FREE', 150, 1000, 125, 0, YEL, True)
            st = st.rotate(6 * k, resample=Image.BICUBIC, expand=True)
            put(fr, st, W / 2, CHY - 20, k * (1 - (ease_in((t - (T_CTA - 0.2)) / 0.2) if t > T_CTA - 0.2 else 0)), 1.5 - 0.5 * k)
            rise(fr, K_FREE_KM, t, T_FREE + 0.15, W / 2, CHY + 95, T_CTA - 0.2, 14)
    # CTA — Telegram
    if t >= T_CTA:
        kin(fr, 'CHAT', t, T_CTA, W / 2, 180, 130, INK, 100, 950, 151, 110, 0.04, 0.3, track=12)
    if t >= T_TG - 0.15:
        k = ease_out((t - T_TG + 0.15) / 0.3)
        put(fr, TGI, W / 2 - 340, CHY - 15, k, 0.6 + 0.4 * k)
        kin(fr, 'Telegram', t, T_TG - 0.05, W / 2 + 80, CHY - 15, 110, WHITE, 150, 900, 151, 100, 0.025, 0.3, sh=True)
        rise(fr, K_LINK, t, T_TG + 0.35, W / 2 + 10, CHY + 80, None, 16)
    draw_caps(fr, t)

def sfx_plan():
    s = [(0.0, 'impact', -8), (0.05, 'riser', -24), (T_DROP - 0.03, 'whoosh_out', -15), (T_DROP + 0.02, 'impact', -15),
         (T_SOL, 'swish', -16), (T_SOL + 0.25, 'ding', -18),
         (T_OFFER - 0.5, 'riser', -18), (T_OFFER - 0.06, 'whoosh', -13), (T_100, 'impact', -12), (T_THREE, 'pop', -14),
         (T_3Q, 'pop', -15), (T_3Q + 0.12, 'tick', -16), (T_GO, 'swish', -16),
         (T_UPW, 'swish', -16), (T_UP, 'ding', -16), (G[13] - 0.4, 'riser', -20),
         (T_SPEC, 'swish', -17), (T_TEN, 'tick', -17), (T_TEN + 0.15, 'tick', -18), (T_TEN + 0.3, 'tick', -18), (T_TEN + 0.42, 'pop', -14),
         (T_FREE, 'impact', -12), (T_TG - 0.1, 'whoosh', -15), (T_TG + 0.05, 'pop', -13), (DUR - 0.6, 'ding', -20)]
    for tw in WHIPS: s.append((tw - 0.13, 'whoosh', -16))
    for n, tp in ((1, T_P1), (2, T_P2), (3, T_P3)): s += [(tp + 0.06, 'pop', -14), (tp + 0.3, 'tick', -18)]
    for tp in PUNCH[1:6]: s.append((tp - 0.02, 'swish', -22))
    return sorted(s)

def render(t, raw):
    img = smooth_skin(Image.frombuffer('RGB', (BW, BH), raw), (int(0.42 * BW), int(0.27 * BH), int(0.33 * BW), int(0.16 * BH)))
    fr = camera2(img, t)
    frame_graphics(fr, t)
    return fr

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        run(render, OUT + '/base.mov', None, [float(x) for x in sys.argv[2:]], OUT + '/preview.jpg')
    else:
        n = run(render, OUT + '/base.mov', OUT + '/video_gfx.mp4')
        json.dump({'dur': DUR, 'sfx': sfx_plan(), 'frames': n}, open(OUT + '/plan_sfx.json', 'w'))
        print('frames', n)
