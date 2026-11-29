#!/usr/bin/env python3
"""SK-EDIT caption engine -> .ass subtitles (burn in with ffmpeg + libass).

Inputs (pick one):
  --words FILE   JSON word timings. Accepts:
                   [{"text": "...", "start": 0.1, "end": 0.4}, ...]
                   or Whisper/faster-whisper JSON {"segments":[{"words":[{"word","start","end"}]}]}
  --srt FILE     SRT; each cue is split into words, timed by character weight.
  --text STR     plain script with --start/--end; timed by character weight.
                 Khmer has no spaces: put a space or U+200B where a caption chunk may break.

Inline markup in any text:  *word* -> yellow highlight   ~word~ -> red alert   ^word^ -> purple accent
(markers may span several words: "*two words*" -- each word keeps the colour in word mode)

Modes (--mode):
  word   1 token per caption, pop-in           (SK signature, Shorts/Reels, ads)
  chunk  2-4 tokens per caption, pop-in        (explainer, educational, product)
  line   full subtitle line(s), soft fade      (news, interview, documentary)

Positions (--pos): th (talking head, 60% height) | seam (split-screen seam, 50%) | low (72%) | top (18%)
Extras: --title "TEXT" --title-end 3.0 [--title-style box|hook]   persistent hook/title
        --cues cues.json   writes SFX cue list (pop on each highlighted caption)
Usage:
  python3 captions.py --words w.json --mode word --pos th -o captions.ass
  ffmpeg -i in.mp4 -vf "subtitles=captions.ass:fontsdir=<skill>/assets/fonts" out.mp4
"""
import argparse, json, re, os, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
TOK = json.load(open(os.path.join(HERE, '..', 'assets', 'style_tokens.json')))

KHMER = re.compile('[ក-៿᧠-᧿]')

def ass_color(hex_rgb, alpha=0):
    h = hex_rgb.lstrip('#'); r, g, b = h[0:2], h[2:4], h[4:6]
    return f'&H{alpha:02X}{b}{g}{r}'.upper()

P = TOK['palette']
WHITE, BLACK = ass_color(P['caption_white']), ass_color(P['caption_stroke'])
YEL, RED, PUR = ass_color(P['highlight_yellow']), ass_color(P['alert_red']), ass_color(P['accent_purple_glow'])

def fmt_t(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'

# ------------------------------------------------------------------ input
def load_words(a):
    words = []
    if a.words:
        d = json.load(open(a.words, encoding='utf-8'))
        if isinstance(d, dict) and 'segments' in d:
            for seg in d['segments']:
                for w in seg.get('words', []):
                    words.append(dict(text=w.get('word', w.get('text', '')).strip(), start=float(w['start']), end=float(w['end'])))
        else:
            for w in d:
                words.append(dict(text=str(w.get('text', w.get('word', ''))).strip(), start=float(w['start']), end=float(w['end'])))
    elif a.srt:
        txt = open(a.srt, encoding='utf-8').read().replace('\r', '')
        for block in re.split(r'\n\s*\n', txt.strip()):
            lines = block.strip().split('\n')
            tl = next((l for l in lines if '-->' in l), None)
            if not tl: continue
            s, e = [_srt_t(x) for x in tl.split('-->')]
            body = ' '.join(lines[lines.index(tl) + 1:])
            words += spread(body, s, e)
    elif a.text is not None:
        if a.end is None: sys.exit('--text needs --end (and optional --start)')
        words = spread(a.text, a.start, a.end)
    else:
        sys.exit('give --words, --srt or --text')
    return propagate([w for w in words if w['text']])

def _srt_t(s):
    h, m, rest = s.strip().replace(',', '.').split(':'); return int(h) * 3600 + int(m) * 60 + float(rest)

def spread(text, s, e):
    toks = [t for t in re.split(r'[ ​]+', text.strip()) if t]
    weights = [max(1, len(re.sub(r'[*~^]', '', t))) for t in toks]
    tot = sum(weights); out = []; cur = s
    for t, w in zip(toks, weights):
        d = (e - s) * w / tot; out.append(dict(text=t, start=cur, end=cur + d)); cur += d
    return out

# ------------------------------------------------------------------ markup
MARK = [(re.compile(r'\*(.+?)\*'), YEL), (re.compile(r'~(.+?)~'), RED), (re.compile(r'\^(.+?)\^'), PUR)]
MARKERS = '*~^'

def propagate(words):
    """make every token self-contained: '*two' 'words*' -> '*two*' '*words*'"""
    open_m = None
    for w in words:
        t = w['text']
        lead = t[0] if t and t[0] in MARKERS and open_m is None else None
        if open_m and not t.startswith(open_m):
            t = open_m + t
        if lead: open_m = lead
        core = t[1:] if open_m and t.startswith(open_m) else t
        if open_m:
            if core.endswith(open_m) or re.search(re.escape(open_m) + r'[.,!?។៕:;"\')]*$', core):
                open_m = None
            else:
                t = t + open_m
        w['text'] = t
    return words

def style_markup(txt):
    """returns (ass_text, emphasized:bool)"""
    emph = False
    for rx, col in MARK:
        if rx.search(txt):
            emph = True
            txt = rx.sub(lambda m: '{\\c' + col + '}' + m.group(1) + '{\\c}', txt)  # bare \\c = back to style colour
    return txt, emph

def strip_markup(txt):
    for rx, _ in MARK: txt = rx.sub(lambda m: m.group(1), txt)
    return txt

# ------------------------------------------------------------------ grouping
BOUNDS = []

def crosses(a, b):
    return any(a['start'] < x <= b['start'] for x in BOUNDS)

def group(words, mode, max_chars):
    if mode == 'word':
        # 1 token per caption, but merge tokens until a caption lives >= 0.32 s (readability floor;
        # reference captions carry 1-3 words). Never merge across a pause or past 14 chars.
        groups, cur = [], []
        for w in words:
            if cur:
                dur = cur[-1]['end'] - cur[0]['start']
                chars = len(strip_markup(' '.join(x['text'] for x in cur + [w])))
                gap = w['start'] - cur[-1]['end']
                emph_change = (strip_markup(cur[-1]['text']) != cur[-1]['text']) != (strip_markup(w['text']) != w['text'])
                if dur >= 0.32 or chars > 14 or gap > 0.25 or emph_change or crosses(cur[-1], w):
                    groups.append(cur); cur = []
            cur.append(w)
        if cur: groups.append(cur)
        return groups
    groups, cur = [], []
    maxw = 4 if mode == 'chunk' else 999
    for w in words:
        plain = strip_markup(w['text'])
        cand = ' '.join(strip_markup(x['text']) for x in cur + [w])
        gap = (w['start'] - cur[-1]['end']) if cur else 0
        if cur and (len(cur) >= maxw or len(cand) > max_chars or gap > 0.35 or crosses(cur[-1], w)):
            groups.append(cur); cur = []
        cur.append(w)
        cur_dur = cur[-1]['end'] - cur[0]['start']
        if (mode == 'chunk' and re.search(r'[.!?,;:។៕]$', plain)) or (mode == 'line' and re.search(r'[.!?។៕]$', plain)) \
                or (mode == 'line' and cur_dur >= 2.0 and re.search(r'[,;:]$', plain)):
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    if mode == 'line':  # no subtitle longer than ~4 s: split at the most balanced word boundary (time midpoint)
        out = []
        stack = list(reversed(groups))
        while stack:
            g = stack.pop()
            if g[-1]['end'] - g[0]['start'] > 4.2 and len(g) >= 4:
                mid = (g[0]['start'] + g[-1]['end']) / 2
                i = min(range(2, len(g) - 1), key=lambda j: abs(g[j]['start'] - mid))
                stack.append(g[i:]); stack.append(g[:i])
            else:
                out.append(g)
        groups = out
    return groups

def wrap_line(text, max_chars):
    """2-line wrap for 'line' mode (balanced)."""
    plain = strip_markup(text)
    if len(plain) <= max_chars: return text
    toks = text.split(' ')
    best, bi = 1e9, 1
    for i in range(1, len(toks)):
        a = len(strip_markup(' '.join(toks[:i]))); b = len(strip_markup(' '.join(toks[i:])))
        if abs(a - b) < best: best, bi = abs(a - b), i
    return ' '.join(toks[:bi]) + '\\N' + ' '.join(toks[bi:])

# ------------------------------------------------------------------ fit-to-width
FONT_FILES = {'Kantumruy Pro': 'KantumruyPro-Bold.ttf', 'Noto Sans Khmer Black': 'NotoSansKhmer-Black.ttf',
              'Montserrat Black': 'Montserrat-Black.ttf', 'Montserrat Black Italic': 'Montserrat-BlackItalic.ttf'}
_fc = {}
def text_w(text, family, px):
    """rendered width in px using the bundled font (None if unknown font / no Pillow)"""
    try:
        from PIL import ImageFont
    except ImportError:
        return None
    fn = FONT_FILES.get(family)
    if not fn: return None
    key = (fn, px)
    if key not in _fc: _fc[key] = ImageFont.truetype(os.path.join(HERE, '..', 'assets', 'fonts', fn), px)
    return _fc[key].getlength(text)

def fit(raw, family, px, max_w, allow_wrap=True):
    """returns (raw_with_optional_\\N, scale<=1) so every line fits max_w"""
    plain = strip_markup(raw).replace('\\N', ' ')
    w = text_w(plain, family, px)
    if w is None or w <= max_w: return raw, 1.0
    if allow_wrap and ' ' in raw.strip():
        toks = raw.split(' '); best = None
        for i in range(1, len(toks)):
            l1, l2 = ' '.join(toks[:i]), ' '.join(toks[i:])
            ww = max(text_w(strip_markup(l1), family, px), text_w(strip_markup(l2), family, px))
            if best is None or ww < best[0]: best = (ww, l1 + '\\N' + l2)
        if best[0] <= max_w: return best[1], 1.0
        return best[1], max_w / best[0]
    return raw, max_w / w

# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--words'); ap.add_argument('--srt'); ap.add_argument('--text')
    ap.add_argument('--start', type=float, default=0.0); ap.add_argument('--end', type=float)
    ap.add_argument('--mode', choices=['word', 'chunk', 'line'], default='word')
    ap.add_argument('--pos', choices=['th', 'seam', 'low', 'top'], default='th')
    ap.add_argument('--res', default='1080x1920')
    ap.add_argument('--font', help='override font family')
    ap.add_argument('--size', type=int, help='override caption px size (at 1080 wide)')
    ap.add_argument('--title'); ap.add_argument('--title-end', type=float, default=None)
    ap.add_argument('--title-style', choices=['box', 'hook'], default='box')
    ap.add_argument('--min-dur', type=float, default=0.25, help='minimum on-screen time per caption')
    ap.add_argument('--hold-gap', type=float, default=0.35, help='extend caption to next one if gap below this (no flicker)')
    ap.add_argument('--cues', help='write SFX cue JSON')
    ap.add_argument('--zones', help='per-time position overrides, e.g. "2.4-5.4:seam;8-11:seam;14.5-17.3:low" '
                    '(use seam for split-screen B and UI-panel F segments)')
    ap.add_argument('-o', '--out', required=True)
    a = ap.parse_args()

    W, H = map(int, a.res.lower().split('x'))
    k = (W / 1080.0) if H >= W else (H / 1080.0) * 0.75 * 1.0  # horizontal: 0.75x of vertical size
    words = load_words(a)
    all_text = ' '.join(w['text'] for w in words) + (a.title or '')
    khmer = bool(KHMER.search(all_text))
    ty = TOK['typography']
    font = a.font or (ty['khmer_font'] if khmer else ty['latin_font'])
    tfont = ty['khmer_font_heavy'] if khmer else ty['latin_font']
    base = a.size or ty['caption_size_px_1080w']
    if not khmer and not a.size: base = int(base * 1.15)  # Latin caps read smaller than Khmer at equal px
    if a.mode == 'line': base = int(base * 0.78)
    size = int(base * k)
    max_chars = {'word': 99, 'chunk': (18 if khmer else 14) if W < H else 30, 'line': 42 if W < H else 64}[a.mode]  # Khmer counts combining marks
    ypct = {'th': ty['caption_y_pct_talking_head'], 'seam': ty['caption_y_pct_split_seam'], 'low': 0.72, 'top': 0.18}[a.pos]
    if a.mode == 'line' and a.pos == 'th': ypct = 0.74 if H >= W else 0.86
    if W > H and a.mode != 'line' and a.pos == 'th': ypct = 0.78  # horizontal: captions sit low, face owns the centre
    ypx, xpx = int(H * ypct), W // 2
    POS = {'th': ty['caption_y_pct_talking_head'], 'seam': ty['caption_y_pct_split_seam'], 'low': 0.72, 'top': 0.18}
    zones = []
    if a.zones:
        for z in a.zones.split(';'):
            rng, pos = z.strip().split(':'); z0, z1 = map(float, rng.split('-')); zones.append((z0, z1, int(H * POS[pos])))
            BOUNDS.extend([z0, z1])
    def y_at(t):
        for z0, z1, y in zones:
            if z0 <= t + 1e-3 < z1: return y
        return ypx
    stroke, shadow = max(2, int(ty['stroke_px'] * k)), max(1, int(ty['shadow_px'] * k))

    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: SK_Cap,{font},{size},{WHITE},{WHITE},{BLACK},&H96000000,-1,0,0,0,100,100,0,0,1,{stroke},{shadow},5,{int(60*k)},{int(130*k)},0,1
Style: SK_Line,{font},{size},{WHITE},{WHITE},{BLACK},&H96000000,-1,0,0,0,100,100,0,0,1,{max(2,int(stroke*0.8))},{shadow},5,{int(70*k)},{int(140*k)},0,1
Style: SK_TitleBox,{tfont},{int(size*0.72)},{ass_color(P['title_box_text'])},{WHITE},{ass_color(P['title_box_bg'])},&H00000000,-1,0,0,0,100,100,0,0,3,{int(14*k)},0,8,{int(70*k)},{int(140*k)},0,1
Style: SK_Hook,{tfont},{int(ty['hook_size_px_1080w']*k)},{YEL},{WHITE},{BLACK},&H96000000,-1,0,0,0,100,100,0,0,1,{stroke+1},{shadow+1},8,{int(60*k)},{int(130*k)},0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev, cues = [], []
    if a.title:
        tend = a.title_end if a.title_end is not None else (words[-1]['end'] if words else 3)
        st = 'SK_TitleBox' if a.title_style == 'box' else 'SK_Hook'
        tpx = int((ty['hook_size_px_1080w'] if a.title_style == 'hook' else size * 0.72) * k)
        twrapped, tsc = fit(a.title, tfont, tpx, W * 0.86 - (2 * 14 * k if a.title_style == 'box' else 0))
        ttxt, _ = style_markup(twrapped)
        if tsc < 1: ttxt = '{\\fs' + str(int(tpx * tsc)) + '}' + ttxt
        anim = '{\\fscx85\\fscy85\\t(0,120,\\fscx100\\fscy100)}' if a.title_style == 'hook' else ''
        ev.append(f"Dialogue: 2,{fmt_t(0)},{fmt_t(tend)},{st},,0,0,0,,{{\\pos({xpx},{int(H*ty['title_y_pct'])})}}{anim}{ttxt}")

    groups = group(words, a.mode, max_chars)
    for i, g in enumerate(groups):
        s = g[0]['start']; e = g[-1]['end']
        if i + 1 < len(groups):
            nxt = groups[i + 1][0]['start']
            if nxt - e < a.hold_gap: e = nxt
        e = max(e, s + a.min_dur)
        if i + 1 < len(groups): e = min(e, groups[i + 1][0]['start'])
        raw = ' '.join(w['text'] for w in g)
        cpx = size if a.mode != 'line' else int(size)
        if a.mode == 'line':
            raw, csc = fit(raw.replace('\\N', ' '), font, cpx, W * 0.88)
        else:
            raw, csc = fit(raw, font, cpx, W * 0.88, allow_wrap=(a.mode == 'chunk'))
        txt, emph = style_markup(raw)
        if csc < 1: txt = '{\\fs' + str(int(cpx * csc)) + '}' + txt
        if a.mode == 'line':
            anim = '{\\fad(80,60)}'
        else:
            big = 112 if emph else 106
            anim = f'{{\\fscx72\\fscy72\\t(0,80,\\fscx{big}\\fscy{big})\\t(80,150,\\fscx100\\fscy100)}}'
        style = 'SK_Line' if a.mode == 'line' else 'SK_Cap'
        yv = y_at(s)
        ev.append(f'Dialogue: 1,{fmt_t(s)},{fmt_t(e)},{style},,0,0,0,,{{\\pos({xpx},{yv})}}{anim}{txt}')
        if emph: cues.append(dict(t=round(s, 3), sfx='pop', text=strip_markup(raw)))

    with open(a.out, 'w', encoding='utf-8') as f:
        f.write(hdr + '\n'.join(ev) + '\n')
    if a.cues:
        json.dump(cues, open(a.cues, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    dur = (words[-1]['end'] - words[0]['start']) if words else 0
    print(f'{a.out}: {len(groups)} captions over {dur:.1f}s ({len(groups)/max(dur,0.01):.2f}/s), font="{font}", mode={a.mode}, y={ypct:.0%}, emphasized={len(cues)}')

if __name__ == '__main__':
    main()
