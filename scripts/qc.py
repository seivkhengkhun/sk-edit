#!/usr/bin/env python3
"""SK-EDIT quality control. Measures a rendered video against the style targets for a genre profile
(assets/style_tokens.json -> genre_profiles) and writes a contact sheet for visual review.

Usage:  python3 qc.py VIDEO [--genre shorts_reels] [--ass captions.ass] [--sheet sheet.jpg] [--json report.json]
Exit code 0 = no FAIL, 1 = at least one FAIL.  ALWAYS open the contact sheet and look at it.
Needs: ffmpeg/ffprobe, numpy, opencv-python(-headless).
"""
import argparse, json, os, re, subprocess, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
TOK = json.load(open(os.path.join(HERE, '..', 'assets', 'style_tokens.json')))

def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def probe(p):
    d = json.loads(sh(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,pix_fmt:format=duration', '-of', 'json', p]).stdout)
    return d

def visual_events(path, sheet_path=None):
    cap = cv2.VideoCapture(path); fps = cap.get(5) or 30
    prev = None; D = []; thumbs = []; i = 0
    bands = []
    while True:
        ok, fr = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(fr, (144, 256) if fr.shape[0] > fr.shape[1] else (256, 144)), cv2.COLOR_BGR2GRAY).astype(np.int16)
        if prev is not None:
            d = np.abs(g - prev); h, w = d.shape
            D.append(d[:h // 16 * 16, :w // 16 * 16].reshape(h // 16, 16, w // 16, 16).mean(axis=(1, 3)).flatten())
        prev = g
        if i % 3 == 0:
            e = cv2.Canny(cv2.cvtColor(cv2.resize(fr, (270, 480) if fr.shape[0] > fr.shape[1] else (480, 270)), cv2.COLOR_BGR2GRAY), 120, 240)
            bands.append([float(b.mean()) / 255 for b in np.array_split(e, 10, axis=0)])
        if sheet_path and i % int(round(fps / 2)) == 0:
            thumbs.append((i / fps, cv2.resize(fr, (180, 320) if fr.shape[0] > fr.shape[1] else (320, 180))))
        i += 1
    D = np.array(D); n = len(D); dur = i / fps; ev = []
    for k in range(n):
        lo, hi = max(0, k - 10), min(n, k + 11)
        med = np.median(np.r_[D[lo:k], D[k + 1:hi]], axis=0) if hi - lo > 1 else np.zeros(D.shape[1])
        if ((D[k] > 35) & (D[k] > 3 * med + 12)).sum() >= 3:
            t = (k + 1) / fps
            if not ev or t - ev[-1] > 0.15: ev.append(round(t, 3))
    # continuous motion also counts as "alive": fraction of frames with mean diff > 3
    motion_alive = float((D.mean(axis=1) > 3).mean()) if n else 0
    if sheet_path and thumbs:
        tw, th = thumbs[0][1].shape[1], thumbs[0][1].shape[0]
        cols = 8; rows = int(np.ceil(len(thumbs) / cols))
        sheet = np.zeros((rows * (th + 20), cols * tw, 3), np.uint8)
        for k, (t, im) in enumerate(thumbs):
            r, c = divmod(k, cols); sheet[r * (th + 20):r * (th + 20) + th, c * tw:(c + 1) * tw] = im
            cv2.putText(sheet, f'{t:.1f}s', (c * tw + 4, r * (th + 20) + th + 15), 0, 0.45, (255, 255, 255), 1)
        cv2.imwrite(sheet_path, sheet, [cv2.IMWRITE_JPEG_QUALITY, 82])
    return dict(dur=dur, events=ev, motion_alive=motion_alive, bands=np.array(bands).mean(0).tolist() if bands else [])

def color_stats(path):
    cap = cv2.VideoCapture(path); n = int(cap.get(7)); L = []; S = []; W = []
    for f in np.linspace(0, max(0, n - 1), 24).astype(int):
        cap.set(1, f); ok, fr = cap.read()
        if not ok: continue
        sm = cv2.resize(fr, (270, 480))
        L.append(cv2.cvtColor(sm, cv2.COLOR_BGR2LAB)[..., 0].mean() * 100 / 255)
        S.append(cv2.cvtColor(sm, cv2.COLOR_BGR2HSV)[..., 1].mean() / 255)
        W.append(float(sm[..., 2].mean() - sm[..., 0].mean()))
    return dict(L=float(np.mean(L)), sat=float(np.mean(S)), warm=float(np.mean(W)))

def loudness(path):
    e = sh(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr
    s = e[e.rfind('Summary:'):]
    def g(k):
        m = re.search(k + r'\s*(-?[\d.]+|-inf)', s); return float(m.group(1)) if m and m.group(1) != '-inf' else None
    sil = sh(['ffmpeg', '-hide_banner', '-i', path, '-af', 'silencedetect=n=-45dB:d=0.4', '-f', 'null', '-']).stderr
    return dict(I=g('I:'), LRA=g('LRA:'), TP=g('Peak:'), silences=len(re.findall('silence_end', sil)))

def defects(path):
    b = sh(['ffmpeg', '-hide_banner', '-i', path, '-vf', 'blackdetect=d=0.12:pix_th=0.06', '-an', '-f', 'null', '-']).stderr
    f = sh(['ffmpeg', '-hide_banner', '-i', path, '-vf', 'freezedetect=n=0.002:d=2.5', '-an', '-f', 'null', '-']).stderr
    return dict(black=re.findall(r'black_start:([\d.]+)', b), frozen=re.findall(r'freeze_start: ([\d.]+)', f))

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('video'); ap.add_argument('--genre', default='shorts_reels', choices=TOK['genre_profiles'])
    ap.add_argument('--canvas', default=None, choices=['vertical', 'horizontal', 'square'])
    ap.add_argument('--sheet'); ap.add_argument('--json')
    ap.add_argument('--ass', help='burnt-in caption .ass: caption swaps are merged into the event list (the pixel detector, '
                    'calibrated on the reference, under-counts small text changes)')
    a = ap.parse_args()
    G = TOK['genre_profiles'][a.genre]
    res = []
    def add(level, name, msg): res.append((level, name, msg))

    p = probe(a.video)
    v = [s for s in p['streams'] if s['codec_type'] == 'video']; au = [s for s in p['streams'] if s['codec_type'] == 'audio']
    if not v: print('FAIL no video stream'); sys.exit(1)
    v = v[0]; W, H = v['width'], v['height']
    canvas = a.canvas or ('vertical' if H > W else 'horizontal' if W > H else 'square')
    cw, ch = TOK['canvas'][canvas]['w'], TOK['canvas'][canvas]['h']
    add('PASS' if (W, H) == (cw, ch) else 'FAIL', 'resolution', f'{W}x{H} (target {cw}x{ch})')
    num, den = map(int, v['r_frame_rate'].split('/')); fps = num / den
    add('PASS' if abs(fps - 30) < 0.05 else 'WARN', 'fps', f'{fps:.2f}')
    add('PASS' if v['codec_name'] == 'h264' and v.get('pix_fmt') == 'yuv420p' else 'WARN', 'codec', f"{v['codec_name']}/{v.get('pix_fmt')}")
    add('PASS' if au else 'FAIL', 'audio stream', au[0]['codec_name'] + '@' + au[0].get('sample_rate', '?') if au else 'missing')

    ve = visual_events(a.video, a.sheet)
    dur = ve['dur']; ev = ve['events']
    if a.ass:
        cap_t = []
        for line in open(a.ass, encoding='utf-8'):
            if line.startswith('Dialogue:'):
                h, m, sec = line.split(',')[1].split(':'); cap_t.append(int(h) * 3600 + int(m) * 60 + float(sec))
        merged = sorted(set(round(t, 2) for t in ev + cap_t if 0 < t < dur))
        ev = [t for i, t in enumerate(merged) if i == 0 or t - merged[i - 1] > 0.15]
    lo, hi = G['event_interval_s']
    gaps = np.diff([0.0] + ev + [dur]) if dur else np.array([dur])
    med_gap = float(np.median(np.diff([0.0] + ev))) if ev else dur
    first = ev[0] if ev else dur
    first_lim = 1.0 if hi <= 1.0 else (2.0 if hi <= 2.0 else 4.0)
    lvl = 'PASS' if first <= first_lim else ('WARN' if first <= first_lim * 1.5 else 'FAIL')
    add(lvl, 'hook: first visual change', f'{first:.2f}s (target <={first_lim}s; reference median 0.38s, p90 1.08s). Text on screen at frame 0 counts as the hook - verify on the sheet')
    add('PASS' if lo * 0.7 <= med_gap <= hi * 1.3 else 'WARN', 'pacing: median event interval', f'{med_gap:.2f}s (genre {lo}-{hi}s; reference 0.42s)')
    max_static = float(gaps.max()) if len(gaps) else dur
    lim = max(TOK['pacing']['max_static_s'], hi * 2.5)
    lvl = 'PASS' if max_static <= lim else ('WARN' if ve['motion_alive'] > 0.4 else 'FAIL')
    add(lvl, 'pacing: longest static stretch', f'{max_static:.2f}s (limit {lim:.1f}s; motion-alive frames {ve["motion_alive"]:.0%})')

    if ve['bands']:
        bottom = float(np.mean(ve['bands'][8:])); mid = float(np.mean(ve['bands'][3:7]))
        add('PASS' if bottom <= max(0.05, mid * 0.9) else 'WARN', 'safe zone: bottom 20% busy-ness', f'edge density {bottom:.3f} vs mid {mid:.3f} (keep captions/logos out of bottom 20%)')

    L = loudness(a.video)
    if L['I'] is not None:
        add('PASS' if abs(L['I'] - G['lufs']) <= 1.0 else 'FAIL', 'loudness integrated', f"{L['I']:.1f} LUFS (target {G['lufs']})")
    if L['TP'] is not None:
        add('PASS' if L['TP'] <= -0.5 else 'FAIL', 'true peak', f"{L['TP']:.1f} dBTP (max -1.0)")
    if G['captions'] in ('word', 'chunk'):
        add('PASS' if L['silences'] == 0 else 'WARN', 'dead air', f"{L['silences']} gaps >0.4s below -45 dB (reference: 0)")

    C = color_stats(a.video)
    if G['lut'] == 'sk_warm.cube':
        add('PASS' if C['warm'] >= 8 else 'WARN', 'grade warmth (R-B)', f"{C['warm']:.1f} (reference median 18.6)")
    add('PASS' if 25 <= C['L'] <= 65 else 'WARN', 'exposure L*', f"{C['L']:.1f} (reference 33-55)")

    Dft = defects(a.video)
    add('PASS' if not Dft['black'] else 'WARN', 'black frames', ','.join(Dft['black']) or 'none')
    add('PASS' if not Dft['frozen'] else 'WARN', 'frozen >2.5s', ','.join(Dft['frozen']) or 'none')

    print(f'SK-EDIT QC  {os.path.basename(a.video)}  genre={a.genre}  dur={dur:.1f}s  events={len(ev)} ({len(ev)/max(dur,0.01):.2f}/s)')
    for lvl, name, msg in res: print(f'  [{lvl}] {name}: {msg}')
    fails = sum(1 for r in res if r[0] == 'FAIL'); warns = sum(1 for r in res if r[0] == 'WARN')
    print(f'  => {fails} FAIL, {warns} WARN' + (f'   contact sheet: {a.sheet}' if a.sheet else ''))
    if a.json:
        json.dump(dict(video=a.video, genre=a.genre, results=res, events=ev, loudness=L, color=C), open(a.json, 'w'), indent=1)
    sys.exit(1 if fails else 0)

if __name__ == '__main__':
    main()
