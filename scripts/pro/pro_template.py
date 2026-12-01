"""SK-EDIT pro project template — copy next to a project, edit the CONFIG block and the SCENES, then:
    python3 pro_template.py still 0.2 3.0 6.5 ...   # preview sheet -> OUT/preview.jpg
    python3 pro_template.py                          # full render -> OUT/video_gfx.mp4 + OUT/plan_sfx.json
then master with:  python3 master.py OUT ../final/<name>.mp4
Worked example below = IMG_7202 "page AI" ad (2026-11-29). See reference/pro-workflow.md for every rule.
Run with DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib on macOS (Pillow needs libraqm for Khmer)."""
import os, sys, glob, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pro_lib import *

# ===================== CONFIG =====================
SRC = '/path/to/project'                 # folder with the clip + proof screenshots
OUT = SRC + '/edit'                      # work folder (base.mov lives here)
# kept source ranges (seconds) — from cutplan.py (mistakes, fillers and pauses removed)
SEGS = [(0.42, 0.80), (1.78, 3.25), (3.42, 5.42), (5.74, 7.29), (8.12, 10.60), (11.17, 13.77),
        (14.31, 19.21), (19.53, 22.80), (23.01, 24.06), (24.15, 25.15)]
# captions in SOURCE time; 1–3 words; one *keyword* (gradient) per sentence at most
CAPS = [
    (0.42, 0.80, 'បងប្អូន'), (1.78, 2.68, 'គេលែងបង្កើត*ផេក*'), (2.68, 3.25, 'ពីសូន្យហើយ'),
    (3.42, 4.00, 'ឥឡូវគេ'), (4.24, 4.92, 'ទិញ*ផេកស្រាប់ៗ*'), (4.92, 5.42, 'អញ្ចឹងបង'),
    (5.74, 6.20, 'ហើយឥឡូវ'), (6.26, 6.64, 'ភាគច្រើន'), (6.64, 7.29, 'ផេកដែលគេ'),
    (8.12, 8.75, 'ទិញ'), (8.76, 9.50, 'គឺទាក់ទងជាមួយ'), (9.50, 10.02, 'ផេកប្រភេទ'), (10.02, 10.60, '*រឿង AI*'),
    (11.17, 11.75, 'ទាក់ទងជាមួយ'), (11.75, 12.48, 'ផេកប្រភេទហ្នឹង'), (12.50, 13.40, 'វា *Organic* ល្អ'), (13.45, 13.77, 'ហើយ'),
    (14.31, 14.88, 'វា*ឆាប់ផ្ទុះ*'), (14.90, 15.70, 'ហើយយើងយកទៅប្រើ'), (15.72, 16.27, 'ក៏ល្អដែរ'),
    (16.27, 17.33, 'អញ្ចឹងក្នុងករណីថា'), (17.36, 17.86, 'បងប្អូនមាន'), (17.86, 18.36, 'ចំណាប់អារម្មណ៍'), (18.36, 19.21, 'ក្នុងការ*ទិញផេក*'),
    (19.53, 20.00, 'សម្រាប់យកទៅ'), (20.00, 20.76, 'ប្រកបអាជីវកម្ម'), (20.76, 21.45, 'ផ្សេងៗ'),
    (21.51, 21.98, 'បងប្អូនអាច'), (21.98, 22.80, 'ទាក់ទងមក'),
    (23.01, 23.50, '*Telegram*'), (23.50, 24.06, 'ដែលមាន Link'), (24.15, 25.10, 'នៅខាងលើ Caption'),
]
# alternating framing per segment hides jump cuts (wide 1.0 <-> punched 1.08–1.14)
BASEZ = [1.0, 1.13, 1.0, 1.14, 1.0, 1.0, 1.08, 1.0, 1.13, 1.04]
CUTAWAY_SEG = 4                          # segment shown as a full-screen proof cutaway (zoom-through in/out)
FACE = (int(0.33 * BW), int(0.40 * BH), int(0.40 * BW), int(0.25 * BH))   # skin-smoothing region (base px)
# ==================================================

STARTS, DUR, m = make_timeline(SEGS)
CUT0, CUT1 = STARTS[CUTAWAY_SEG], STARTS[CUTAWAY_SEG + 1]

def zoom_at(t):
    i, lt = seg_of(STARTS, t)
    z = BASEZ[i]
    if i == 0:
        z = 1.0 + 0.14 * (1 - ease_out(lt / 0.4))                          # opening snap-settle (with impact SFX)
    elif z > 1.0:
        z += 0.05 * (1 - ease_out(lt / 0.25)) + 0.02 * min(lt / 2, 1)      # punch lands + slow drift
    if i == CUTAWAY_SEG + 1:
        z = BASEZ[i] + 0.22 * (1 - ease_out(lt / 0.3))                     # arrive zoomed from the cutaway, settle
    # eased in-segment punches on emphasis words (source times)
    for src_t, amt in PUNCHES:
        tt = m(src_t)
        if seg_of(STARTS, tt)[0] == i and t >= tt: z += amt * ease_out((t - tt) / 0.16)
    if i == CUTAWAY_SEG - 1 and t > CUT0 - 0.2:                            # zoom-through into the cutaway
        z *= 1 + 0.45 * ease_in((t - (CUT0 - 0.2)) / 0.2)
    return z
PUNCHES = [(14.45, 0.10), (19.99, 0.11)]

def blur_at(t):
    i, lt = seg_of(STARTS, t)
    if i == CUTAWAY_SEG - 1 and t > CUT0 - 0.12: return 0.10 * ease_in((t - (CUT0 - 0.12)) / 0.12)
    if i == CUTAWAY_SEG + 1 and lt < 0.12: return 0.08 * (1 - lt / 0.12)
    return 0.0

# ---------- proof assets (screenshots -> 2x masters + boxes in master px)
shots = sorted(glob.glob(SRC + '/Screenshot*.png'))
if len(shots) >= 3:
    I, isc = master_card(Image.open(shots[0]), 1900)                         # Insights
    I_VIEWS = tuple(int(v * isc) for v in (90, 222, 395, 305)); I_ENG = tuple(int(v * isc) for v in (1025, 222, 1290, 305))
    I_SPIKE = tuple(int(v * isc) for v in (425, 380, 490, 440))
    G, gs = master_card(Image.open(shots[1]), 2000, crop=(0, 300, 2372, 1784))   # video grid
    G_TILE = tuple(int(v) for v in (1355 * gs, 45 * gs, 1672 * gs, 606 * gs))
    R, rsc = master_card(Image.open(shots[2]), 1800, crop=(60, 40, 1240, 560))   # Page recommendation
    R_BOX = tuple(int(v * rsc) for v in (66, 185, 340, 222))

HK_KICK = label('ផេករឿង AI ស្រាប់', 64)
HK_UNIT = label('Views', 80, WHITE, 800)
HK_SUB = label('ក្នុងរយៈពេល ៩០ ថ្ងៃ', 48, (235, 235, 235), 600)
TAG_VIRAL = tag('ផ្ទុះ Views', 52)
LBL = tag('514K Views · វីដេអូតែមួយ', 50)
CTA = cta_card('Telegram', 'Link នៅខាងលើ Caption')
CAPIMG = build_captions(CAPS, m)

T_INS, T_ORG, T_VIRAL = STARTS[CUTAWAY_SEG + 1], m(12.50), m(14.31)
T_REC, T_REC_OUT, T_CTA = m(15.50), m(18.36), m(21.98)

def scene_cutaway(fr, t):
    full_cutaway_bg(fr)
    lt = t - CUT0
    p = ease_io((lt - 0.55) / 0.9) if lt > 0.55 else 0
    out = ease_in((t - (CUT1 - 0.16)) / 0.16) if t > CUT1 - 0.16 else 0
    z = (1.0 + 1.25 * p) * (1 + 0.7 * out)
    c = shadow(ring(G, G_TILE, ease_out((lt - 1.35) / 0.22) if lt > 1.35 else 0, pad=8, width=14, r=40), 40, (0, 28), 0.45, 90)
    fx = ((G_TILE[0] + G_TILE[2]) / 2 - G.width / 2) * 0.5; fy = ((G_TILE[1] + G_TILE[3]) / 2 - G.height / 2) * 0.5
    dy = 900 * (1 - ease_out(lt / 0.28)); vy = 900 * 3 * (1 - min(lt / 0.28, 1)) ** 2 / 0.28 / FPS
    img = mblur(c.resize((round(c.width * z * 0.5), round(c.height * z * 0.5)), Image.BICUBIC), 0, vy * 0.7)
    put(fr, img, W / 2 - fx * (z - 1), 820 - fy * (z - 1) + dy, 1 - out)
    if lt > 1.45: put(fr, LBL, W / 2, 1265 + 14 * (1 - ease_out((lt - 1.45) / 0.2)), ease_out((lt - 1.45) / 0.2) * (1 - out))

def frame_graphics(fr, t):
    if CUT0 <= t < CUT1: scene_cutaway(fr, t)
    # hook — visible on frame 0; count-up starts from a big number (never "0")
    if t < STARTS[3]:
        hv = 1.0 if t < STARTS[3] - 0.15 else ease_out((STARTS[3] - t) / 0.15)
        v = 1500000 + 685866 * ease_out(t / 0.8)
        draw_hook(fr, t, HK_KICK, hook_number(2185866 if v > 2180000 else int(v // 1111) * 1111), HK_UNIT, HK_SUB, hv)
    # Insights card: drop in -> push to numbers at "Organic" -> pan to spike at "ឆាប់ផ្ទុះ" -> whip out
    if T_INS + 0.05 <= t < T_REC + 0.16:
        p1 = ease_io((t - T_ORG + 0.1) / 0.4) if t >= T_ORG - 0.1 else 0
        p2 = ease_io((t - T_VIRAL) / 0.4) if t >= T_VIRAL else 0
        cxm, cym = I.width / 2, I.height / 2
        vx_, vy_ = (I_VIEWS[0] + I_ENG[2]) / 2, (I_VIEWS[1] + I_VIEWS[3]) / 2
        sx_, sy_ = (I_SPIKE[0] + I_SPIKE[2]) / 2 + 120, (I_SPIKE[1] + I_SPIKE[3]) / 2 + 60
        fxp = cxm + (vx_ - cxm) * p1 + (sx_ - vx_) * p2; fyp = cym + (vy_ - cym) * p1 + (sy_ - vy_) * p2
        img, x, y, a = card_frame(I, t, T_INS + 0.05, (fxp - 1, fyp - 1, fxp + 1, fyp + 1), 1.0 + 0.35 * p1 + 0.55 * p2, cy=400,
                                  rings=((I_VIEWS, T_ORG), (I_ENG, T_ORG + 0.35), (I_SPIKE, T_VIRAL + 0.3)))
        if t >= T_REC:
            k = ease_in((t - T_REC) / 0.16); x -= 1300 * k; img = mblur(img, 1300 * 3 * k * k / 0.16 / FPS * 0.6, 0)
        put(fr, img, x, y, a)
        if T_VIRAL + 0.35 <= t < T_REC:
            put(fr, TAG_VIRAL, W / 2, 700 + 12 * (1 - ease_out((t - T_VIRAL - 0.35) / 0.2)), ease_out((t - T_VIRAL - 0.35) / 0.2))
    # second proof card whips in from the right, pushes to the key word
    if T_REC + 0.04 <= t < T_REC_OUT + 0.2:
        pr = ease_io((t - T_REC - 0.5) / 0.6) if t > T_REC + 0.5 else 0
        img, x, y, a = card_frame(R, t, T_REC + 0.04, R_BOX, 1.0 + 0.55 * pr, cy=400, enter='right', rings=((R_BOX, T_REC + 0.4),))
        o = ease_in((t - T_REC_OUT) / 0.2) if t >= T_REC_OUT else 0
        put(fr, img, x, y - 160 * o, a * (1 - o))
    if t >= T_CTA: drop_in(fr, CTA, t, T_CTA, 300)
    draw_captions(fr, CAPIMG, t)

def sfx_plan():
    """(out_time, name in assets/sfx_pro, gain dB). Accents only on hook/cuts/reveals — never on every caption."""
    return [(0.0, 'impact', -9), (STARTS[1] - 0.02, 'swish', -21), (STARTS[3] - 0.02, 'swish', -21),
            (CUT0 - 0.42, 'riser', -19), (CUT0 - 0.05, 'whoosh', -13), (CUT0 + 1.35, 'tick', -16), (CUT0 + 1.45, 'pop', -17),
            (CUT1 - 0.2, 'whoosh_out', -14), (T_INS + 0.05, 'pop', -15), (T_ORG, 'tick', -17),
            (T_VIRAL - 0.03, 'swish', -17), (T_VIRAL + 0.35, 'ding', -18),
            (T_REC - 0.06, 'swish', -15), (T_REC + 0.4, 'tick', -17), (T_CTA, 'pop', -14)]

def render(t, raw):
    img = smooth_skin(Image.frombuffer('RGB', (BW, BH), raw), FACE)
    fr = camera(img, zoom_at(t), (0.5, 0.52), blur_at(t))
    frame_graphics(fr, t)
    return fr

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        run(render, OUT + '/base.mov', None, [float(x) for x in sys.argv[2:]], OUT + '/preview.jpg')
    else:
        n = run(render, OUT + '/base.mov', OUT + '/video_gfx.mp4')
        json.dump({'dur': DUR, 'sfx': sfx_plan(), 'frames': n}, open(OUT + '/plan_sfx.json', 'w'))
        print('frames', n)
