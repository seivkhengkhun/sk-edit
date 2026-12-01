"""Pro pipeline prep tools.

  python3 prep.py sdr IN.MOV WORKDIR            # iPhone HDR (HLG) -> SDR with Apple tone mapping (matches the phone) + 16k wav
  python3 prep.py kiri WORKDIR                  # tiny Opus voice file + base64 for KiriTTS transcribe_audio(audio_base64=...)
  python3 prep.py cuts WORKDIR kiri.json "0.42-0.76,1.781-3.222,..."   # snap rough word ranges to clean in/out points
  python3 prep.py base WORKDIR IN.MOV "a-b,c-d,..."                    # build base.mov (1350x2400, SDR video + original audio)
  python3 prep.py pauses WORKDIR                # list pauses > 0.3 s and long/odd words from kiri.json (cut candidates)
"""
import sys, os, json, subprocess
import numpy as np
from scipy.io import wavfile

def sh(*a): subprocess.run(list(a), check=True)

def sdr(inp, wd):
    os.makedirs(wd, exist_ok=True)
    tr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=color_transfer', '-of', 'csv=p=0', inp],
                        capture_output=True, text=True).stdout.strip()
    tr = tr.splitlines()[0].strip().strip(',') if tr else ''   # ffprobe csv can print 'arib-std-b67,' -> HDR check silently failed
    if tr in ('arib-std-b67', 'smpte2084'):
        # ffmpeg here has no zscale/libplacebo: its HLG->SDR looks flat/dull. avconvert uses Apple's tone mapping.
        # Preset1920x1080 = H.264 SDR bt709 via Apple tone mapping. (Preset3840x2160/HEVC presets KEEP HLG -> wrong colours.)
        if os.path.exists(f'{wd}/sdr_apple.mov'): os.remove(f'{wd}/sdr_apple.mov')   # avconvert may not overwrite
        sh('avconvert', '-s', inp, '-p', 'Preset1920x1080', '-o', f'{wd}/sdr_apple.mov', '--replace')
    else:
        sh('ffmpeg', '-v', 'error', '-y', '-i', inp, '-c', 'copy', f'{wd}/sdr_apple.mov')
    sh('ffmpeg', '-v', 'error', '-y', '-i', inp, '-vn', '-ac', '1', '-ar', '16000', f'{wd}/a.wav')
    print('transfer:', tr or 'sdr', '->', f'{wd}/sdr_apple.mov')

def kiri(wd):
    # ~20 KB for 25 s of speech: small enough to pass as audio_base64 in one tool call
    sh('ffmpeg', '-v', 'error', '-y', '-i', f'{wd}/a.wav', '-af', 'highpass=f=90,lowpass=f=7000', '-c:a', 'libopus', '-b:a', '6k',
       '-ac', '1', '-ar', '16000', '-application', 'voip', f'{wd}/a.ogg')
    import base64
    b = base64.b64encode(open(f'{wd}/a.ogg', 'rb').read()).decode()
    open(f'{wd}/a.b64', 'w').write(b)
    print(f'{len(b)} base64 chars -> {wd}/a.b64  (KiriTTS: filename=voice.ogg, language=km, format=verbose_json, timestamps=word)')

def _energy(wd):
    sr, x = wavfile.read(f'{wd}/a.wav'); x = x.astype(np.float32) / 32768
    return lambda t: 20 * np.log10(np.sqrt((x[int(t * sr):int((t + 0.01) * sr)] ** 2).mean()) + 1e-9)

def cuts(wd, ranges):
    """for each (first_word_start - last_word_end): in = last quiet 10 ms before (<=150 ms back), out = first quiet after (<=250 ms)."""
    e = _energy(wd); res = []
    for r in ranges.split(','):
        a, b = map(float, r.split('-'))
        i = a - 0.02
        for t in np.arange(a, a - 0.15, -0.01):
            if e(t) < -45: i = t; break
        o = b + 0.04
        for t in np.arange(b, b + 0.25, 0.01):
            if e(t) < -45: o = t + 0.02; break
        res.append((round(float(i), 2), round(float(o), 2)))
    print(json.dumps(res)); print('total', round(sum(o - i for i, o in res), 2), 's')
    print('NOTE: merge contiguous ranges; if an out point is inside a sound you can hear (e.g. "AI" tail), extend it by checking pauses.')

def pauses(wd):
    d = json.load(open(f'{wd}/kiri.json')); w = d['words']
    for a, b in zip(w, w[1:]):
        gap = b['start'] - a['end']
        if gap > 0.3: print(f'PAUSE {a["end"]:6.2f}-{b["start"]:6.2f} ({gap:.2f}s) after "{a["word"]}"')
    for x in w:
        dur = x['end'] - x['start']
        if dur > 0.6: print(f'LONG  {x["start"]:6.2f}-{x["end"]:6.2f} "{x["word"]}" ({dur:.2f}s) — stretched/hesitation or a pause inside a word')

def base(wd, inp, ranges):
    segs = [tuple(map(float, r.split('-'))) for r in ranges.split(',')]
    fc = ''; cat = ''
    for i, (a, b) in enumerate(segs):
        fc += (f'[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=30[v{i}];[1:a]atrim={a}:{b},asetpts=PTS-STARTPTS,'
               f'afade=t=in:d=0.012,afade=t=out:st={b-a-0.015:.3f}:d=0.015[a{i}];')
        cat += f'[v{i}][a{i}]'
    fc += f'{cat}concat=n={len(segs)}:v=1:a=1[cv][ca];[cv]scale=1350:2400:flags=lanczos[ov]'   # 1.25x oversampled for punch-ins
    sh('ffmpeg', '-v', 'error', '-y', '-i', f'{wd}/sdr_apple.mov', '-i', inp, '-filter_complex', fc, '-map', '[ov]', '-map', '[ca]',
       '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-c:a', 'pcm_s16le', '-ar', '48000', f'{wd}/base.mov')
    print('base.mov', round(sum(b - a for a, b in segs), 2), 's')

if __name__ == '__main__':
    c = sys.argv[1]
    {'sdr': lambda: sdr(sys.argv[2], sys.argv[3]), 'kiri': lambda: kiri(sys.argv[2]),
     'cuts': lambda: cuts(sys.argv[2], sys.argv[4]), 'pauses': lambda: pauses(sys.argv[2]),
     'base': lambda: base(sys.argv[2], sys.argv[3], sys.argv[4])}[c]()
