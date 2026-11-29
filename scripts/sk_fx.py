#!/usr/bin/env python3
"""SK-EDIT ffmpeg operations. Each subcommand = one tested, composable edit step.
Every command prints the exact ffmpeg call it runs (--dry-run prints without running),
so the recipe can be adapted by hand when a project needs something custom.

  conform   IN OUT [--canvas vertical|horizontal|square] [--mode fill|blurpad] [--focus-y 0.4]
  trim      IN OUT --ss S --to E
  zoom      IN OUT --keys "0:1,2.4:1.18,4.1:1" [--ramp] [--push 0.025] [--focus-y 0.38]
  split     TOP BOTTOM OUT [--ratio 0.5] [--feather 80] [--audio bottom|top]
  pip       BASE CARD OUT --at T --until T2 [--slot tl|tr|tc|tl2] [--w 0.42] [--card-ss 0]
  sticker   BASE PNG OUT --at T --until T2 --x 0.7 --y 0.3 --w 0.22 [--no-pop]
  flash     IN OUT --at T [--dur 0.22] [--color white]
  xfade     A B OUT [--type fade|zoomin|slideup|smoothleft|circleopen|fadewhite] [--dur 0.25]
  grade     IN OUT [--lut sk_warm|sk_clean|sk_night|path.cube] [--mix 1.0]
  burn      IN ASS OUT
  overlay   BASE OVL OUT [--at 0] [--until END] [--x 0] [--y 0] [--w 1.0]   (alpha .mov/.png/.webm)
  concat    OUT IN1 IN2 ...                 (hard cuts; re-encodes, keeps audio)
  mix       VIDEO OUT [--music M] [--music-db -20] [--duck] [--cues cues.json] [--lufs -13] [--tp -1]
  still     IMG OUT --dur 3 [--kenburns in|out|none]   (photo/screenshot -> moving B-roll)

All video outputs: H.264 yuv420p 30 fps, AAC 48 kHz. Use --fast for draft speed.
"""
import argparse, json, os, shlex, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
ASSETS = os.path.join(SKILL, 'assets')
CANVAS = {'vertical': (1080, 1920), 'horizontal': (1920, 1080), 'square': (1080, 1080)}
A = None  # parsed args

def enc():
    return ['-c:v', 'libx264', '-preset', 'veryfast' if A.fast else 'medium', '-crf', '20' if A.fast else '17',
            '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart']

def run(cmd):
    print('$ ' + ' '.join(shlex.quote(c) for c in cmd), flush=True)
    if A.dry_run: return
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:]); sys.exit(r.returncode)

def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height:format=duration', '-of', 'json', path],
                         capture_output=True, text=True).stdout
    d = json.loads(out); v = [s for s in d['streams'] if s['codec_type'] == 'video']
    return dict(dur=float(d['format'].get('duration', 0)), w=v[0]['width'] if v else 0, h=v[0]['height'] if v else 0,
                audio=any(s['codec_type'] == 'audio' for s in d['streams']))

def esc(p):  # path escaping for filter args
    return p.replace('\\', '\\\\').replace(':', '\\:').replace("'", "\\'")

def audio_or_silence(path, idx):
    """returns (extra_input_args, audio_map) giving a guaranteed audio stream"""
    if probe(path)['audio']: return [], f'{idx}:a'
    return ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo'], None

# ------------------------------------------------------------------ ops
def conform(a):
    W, H = CANVAS[a.canvas]
    fy = a.focus_y
    if a.mode == 'fill':
        vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-ow)/2:(ih-oh)*{fy},setsar=1,fps=30"
        fc = f'[0:v]{vf}[v]'
    else:  # blurpad: fit inside, blurred zoomed copy behind (horizontal B-roll in vertical canvas)
        fc = (f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=40,eq=brightness=-0.08[bg];"
              f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1,fps=30[v]")
    extra, amap = audio_or_silence(a.inp, 0)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-i', a.inp] + extra + ['-filter_complex', fc, '-map', '[v]', '-map', amap or '1:a', '-shortest'] + enc() + [a.out]
    run(cmd)

def trim(a):
    run(['ffmpeg', '-y', '-v', 'error', '-ss', str(a.ss), '-to', str(a.to), '-i', a.inp] + enc() + [a.out])

def zoom_expr(keys, ramp):
    ks = sorted((float(t), float(z)) for t, z in (k.split(':') for k in keys.split(',')))
    if not ramp:  # step = punch-in jump: hold value until next key
        e = str(ks[-1][1])
        for (t, z) in reversed(ks[:-1]):
            nxt = ks[ks.index((t, z)) + 1][0]
            e = f'if(lt(t,{nxt}),{z},{e})'
        return e
    e = str(ks[-1][1])
    for i in range(len(ks) - 2, -1, -1):
        (t0, z0), (t1, z1) = ks[i], ks[i + 1]
        seg = f'({z0}+({z1}-{z0})*(t-{t0})/({t1}-{t0}+0.0001))'
        e = f'if(lt(t,{t1}),{seg},{e})'
    return f'if(lt(t,{ks[0][0]}),{ks[0][1]},{e})'

def zoom(a):
    p = probe(a.inp); W, H = p['w'], p['h']
    z = zoom_expr(a.keys, a.ramp)
    if a.push: z = f'({z})*(1+{a.push}*t)'
    vf = (f"scale=w='trunc(iw*({z})/2)*2':h='trunc(ih*({z})/2)*2':eval=frame:flags=bicubic,"
          f"crop={W}:{H}:(iw-ow)/2:(ih-oh)*{a.focus_y},setsar=1")
    run(['ffmpeg', '-y', '-v', 'error', '-i', a.inp, '-vf', vf] + enc() + [a.out])

def split(a):
    pb = probe(a.bottom); W, H = pb['w'], pb['h']
    th = int(H * a.ratio) // 2 * 2; bh = H - th
    fe = a.feather
    fc = (f"[0:v]scale={W}:{th + fe}:force_original_aspect_ratio=increase,crop={W}:{th + fe}:(iw-ow)/2:(ih-oh)/2,setsar=1,fps=30[top];"
          f"[1:v]scale={W}:{bh}:force_original_aspect_ratio=increase,crop={W}:{bh}:(iw-ow)/2:(ih-oh)*{a.focus_y},setsar=1,fps=30[bot];"
          f"[bot]pad={W}:{H}:0:{th}:black[canvas];")
    if fe > 0:
        fc += (f"[top]format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='if(lt(Y,{th - fe // 2}),255,clip(255*({th + fe // 2}-Y)/{fe},0,255))'[topa];"
               f"[canvas][topa]overlay=0:0:shortest=1[v]")
    else:
        fc += f"[canvas][top]overlay=0:0:shortest=1[v]"
    src = 1 if a.audio == 'bottom' else 0
    run(['ffmpeg', '-y', '-v', 'error'] + (['-stream_loop', '-1'] if a.audio == 'bottom' else []) + ['-i', a.top, '-i', a.bottom, '-filter_complex', fc, '-map', '[v]', '-map', f'{src}:a?',
         '-t', str(probe([a.top, a.bottom][src])['dur'])] + enc() + [a.out])

def pip(a):
    pb = probe(a.base); W, H = pb['w'], pb['h']
    cw = int(W * a.w) // 2 * 2
    T, T2 = a.at, a.until
    dur = T2 - T
    m = int(W * 0.04)
    left = {'tl': m, 'tr': W - m - cw, 'tc': (W - cw) // 2, 'tl2': m + cw + int(W * 0.03)}[a.slot]
    x = str(left)
    y = f'{int(H * 0.06)}'
    mask = os.path.join(ASSETS, 'overlays', 'card_mask_16x9.png')
    # pop: 0.6 -> 1.06 -> 1.0 over 140 ms, centred on the card's own centre
    s = f"if(lt(t,0.09),0.6+0.46*t/0.09,if(lt(t,0.14),1.06-0.06*(t-0.09)/0.05,1))"
    fc = (f"[1:v]trim=start={a.card_ss}:duration={dur},setpts=PTS-STARTPTS,scale={cw}:-2:force_original_aspect_ratio=increase,"
          f"crop={cw}:{cw * 9 // 16 // 2 * 2},fps=30,format=rgba[c0];"
          f"[2:v]scale={cw}:{cw * 9 // 16 // 2 * 2},format=gray[m];[c0][m]alphamerge[c1];"
          f"[c1]scale=w='trunc(iw*{s}/2)*2':h='trunc(ih*{s}/2)*2':eval=frame,setpts=PTS+{T}/TB[c];"
          f"[0:v][c]overlay=x='{x}+({cw}-w)/2':y='{y}+({cw * 9 // 16}-h)/2':enable='between(t,{T},{T2})':eof_action=pass[v]")
    run(['ffmpeg', '-y', '-v', 'error', '-i', a.base, '-i', a.card, '-loop', '1', '-i', mask, '-filter_complex', fc,
         '-map', '[v]', '-map', '0:a?', '-t', str(pb['dur'])] + enc() + [a.out])

def sticker(a):
    pb = probe(a.base); W, H = pb['w'], pb['h']
    png = a.png if os.path.exists(a.png) else os.path.join(ASSETS, 'overlays', a.png)
    sw = int(W * a.w) // 2 * 2
    s = '1' if a.no_pop else "if(lt(t,0.08),0.5+0.62*t/0.08,if(lt(t,0.15),1.12-0.12*(t-0.08)/0.07,1))"
    fc = (f"[1:v]scale={sw}:-2,format=rgba,trim=duration={a.until - a.at},setpts=PTS-STARTPTS,fps=30,"
          f"scale=w='trunc(iw*{s}/2)*2':h='trunc(ih*{s}/2)*2':eval=frame,setpts=PTS+{a.at}/TB[s];"
          f"[0:v][s]overlay=x='{W * a.x}-w/2':y='{H * a.y}-h/2':enable='between(t,{a.at},{a.until})':eof_action=pass[v]")
    run(['ffmpeg', '-y', '-v', 'error', '-i', a.base, '-loop', '1', '-i', png, '-filter_complex', fc, '-map', '[v]', '-map', '0:a?',
         '-t', str(pb['dur'])] + enc() + [a.out])

def flash(a):
    pb = probe(a.inp); W, H = pb['w'], pb['h']
    up, down = a.dur * 0.3, a.dur * 0.7
    t0 = max(0, a.at - up)
    fc = (f"color=c={a.color}:s={W}x{H}:r=30:d={a.dur},format=rgba,"
          f"geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*if(lt(T,{up}),T/{up},max(0,1-(T-{up})/{down}))',setpts=PTS+{t0}/TB[f];"
          f"[0:v][f]overlay=enable='between(t,{t0},{t0 + a.dur})':eof_action=pass[v]")
    run(['ffmpeg', '-y', '-v', 'error', '-i', a.inp, '-filter_complex', fc, '-map', '[v]', '-map', '0:a?'] + enc() + [a.out])

def xfade(a):
    pa, pb = probe(a.a), probe(a.b)
    off = max(0, pa['dur'] - a.dur)
    t = 'fadewhite' if a.type == 'fadewhite' else a.type
    fc = f"[0:v]fps=30,settb=AVTB[x];[1:v]fps=30,settb=AVTB[y];[x][y]xfade=transition={t}:duration={a.dur}:offset={off}[v]"
    ins = ['-i', a.a, '-i', a.b]
    if pa['audio'] and pb['audio']:
        fc += f";[0:a][1:a]acrossfade=d={a.dur}[aout]"; maps = ['-map', '[v]', '-map', '[aout]']
    else:
        maps = ['-map', '[v]']
    run(['ffmpeg', '-y', '-v', 'error'] + ins + ['-filter_complex', fc] + maps + enc() + [a.out])

def grade(a):
    lut = a.lut if a.lut.endswith('.cube') else os.path.join(ASSETS, 'luts', a.lut + '.cube')
    if a.mix >= 0.999:
        fc = f"[0:v]lut3d=file='{esc(lut)}':interp=tetrahedral[v]"
    else:
        fc = f"[0:v]split[o][g];[g]lut3d=file='{esc(lut)}':interp=tetrahedral[l];[o][l]blend=all_mode=normal:all_opacity={a.mix}[v]"
    run(['ffmpeg', '-y', '-v', 'error', '-i', a.inp, '-filter_complex', fc, '-map', '[v]', '-map', '0:a?'] + enc() + [a.out])

def burn(a):
    fonts = os.path.join(ASSETS, 'fonts')
    vf = f"subtitles=filename='{esc(os.path.abspath(a.ass))}':fontsdir='{esc(fonts)}'"
    run(['ffmpeg', '-y', '-v', 'error', '-i', a.inp, '-vf', vf, '-map', '0:v', '-map', '0:a?'] + enc() + [a.out])

def overlay(a):
    pb = probe(a.base); W, H = pb['w'], pb['h']
    until = a.until if a.until is not None else pb['dur']
    ow = int(W * a.w) // 2 * 2
    loop = ['-loop', '1'] if a.ovl.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')) else []
    fc = (f"[1:v]scale={ow}:-2,format=rgba,setpts=PTS+{a.at}/TB[o];"
          f"[0:v][o]overlay=x={int(W * a.x)}:y={int(H * a.y)}:enable='between(t,{a.at},{until})':eof_action=pass[v]")
    run(['ffmpeg', '-y', '-v', 'error', '-i', a.base] + loop + ['-i', a.ovl, '-filter_complex', fc, '-map', '[v]', '-map', '0:a?',
         '-t', str(pb['dur'])] + enc() + [a.out])

def concat(a):
    ins, fc, n = [], '', len(a.inputs)
    W = H = None
    for i, p in enumerate(a.inputs):
        pr = probe(p); W, H = W or pr['w'], H or pr['h']
        ins += ['-i', p]
    extra = []
    for i, p in enumerate(a.inputs):
        fc += f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps=30,format=yuv420p[v{i}];"
        if probe(p)['audio']:
            fc += f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}];"
        else:
            fc += f"anullsrc=r=48000:cl=stereo,atrim=duration={probe(p)['dur']}[a{i}];"
    fc += ''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[v][a]'
    run(['ffmpeg', '-y', '-v', 'error'] + ins + ['-filter_complex', fc, '-map', '[v]', '-map', '[a]'] + enc() + [a.out])

def mix(a):
    pv = probe(a.video); dur = pv['dur']
    ins = ['-i', a.video]; fc = []; labels = []
    idx = 1
    if pv['audio']:
        # voice chain: HPF, gentle de-mud, compression (reference LRA ~2 LU => heavy), presence lift
        fc.append("[0:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=80,equalizer=f=250:t=q:w=1.2:g=-2,"
                  "equalizer=f=4000:t=q:w=1.0:g=2.5,acompressor=threshold=-20dB:ratio=4:attack=5:release=80:makeup=4,asplit=2[vo][sc]")
        labels.append('[vo]')
    if a.music:
        ins += ['-stream_loop', '-1', '-i', a.music]
        fc.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={dur},volume={a.music_db}dB,"
                  f"afade=t=out:st={max(0, dur - 0.6)}:d=0.6[m0]")
        if a.duck and pv['audio']:
            fc.append("[m0][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300[m]")
        else:
            fc.append('[m0]anull[m]')
            if pv['audio']: fc.append('[sc]anullsink')
        labels.append('[m]'); idx += 1
    elif pv['audio']:
        fc.append('[sc]anullsink')
    if a.cues:
        cues = json.load(open(a.cues, encoding='utf-8'))
        for k, c in enumerate(cues):
            f = c['sfx'] if os.path.exists(c['sfx']) else os.path.join(ASSETS, 'sfx', c['sfx'].replace('.wav', '') + '.wav')
            ins += ['-i', f]
            gain = c.get('db', -10)
            ms = int(float(c['t']) * 1000)
            fc.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain}dB,adelay={ms}|{ms}[s{k}]")
            labels.append(f'[s{k}]'); idx += 1
    if not labels: sys.exit('nothing to mix')
    fc.append(''.join(labels) + f"amix=inputs={len(labels)}:duration=first:normalize=0,atrim=duration={dur}[pre]")
    graph = ';'.join(fc)
    # two-pass loudnorm
    tmp = tempfile.NamedTemporaryFile(suffix='.wav', delete=False).name
    run(['ffmpeg', '-y', '-v', 'error'] + ins + ['-filter_complex', graph, '-map', '[pre]', '-t', str(dur), tmp])
    if A.dry_run: return
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', f'loudnorm=I={a.lufs}:TP={a.tp}:LRA=7:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    js = json.loads(m[m.rfind('{'):m.rfind('}') + 1])
    ln = (f"loudnorm=I={a.lufs}:TP={a.tp}:LRA=7:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,"
          f"alimiter=limit={10 ** (a.tp / 20):.4f}:attack=1:release=50:level=false,aresample=48000")
    run(['ffmpeg', '-y', '-v', 'error', '-i', a.video, '-i', tmp, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', ln,
         '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', a.out])
    os.unlink(tmp)

def still(a):
    W, H = CANVAS[a.canvas]
    n = int(a.dur * 30)
    if a.kenburns == 'in': z = f'1+0.08*on/{n}'
    elif a.kenburns == 'out': z = f'1.08-0.08*on/{n}'
    else: z = '1'
    vf = (f"scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},"
          f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps=30,setsar=1")
    run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-i', a.img, '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
         '-vf', vf, '-t', str(a.dur), '-shortest'] + enc() + [a.out])

# ------------------------------------------------------------------ cli
def main():
    global A
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--dry-run', action='store_true'); ap.add_argument('--fast', action='store_true')
    sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('conform'); p.add_argument('inp'); p.add_argument('out'); p.add_argument('--canvas', default='vertical', choices=CANVAS)
    p.add_argument('--mode', default='fill', choices=['fill', 'blurpad']); p.add_argument('--focus-y', type=float, default=0.4); p.set_defaults(f=conform)
    p = sp.add_parser('trim'); p.add_argument('inp'); p.add_argument('out'); p.add_argument('--ss', type=float, required=True); p.add_argument('--to', type=float, required=True); p.set_defaults(f=trim)
    p = sp.add_parser('zoom'); p.add_argument('inp'); p.add_argument('out'); p.add_argument('--keys', required=True); p.add_argument('--ramp', action='store_true')
    p.add_argument('--push', type=float, default=0); p.add_argument('--focus-y', type=float, default=0.38); p.set_defaults(f=zoom)
    p = sp.add_parser('split'); p.add_argument('top'); p.add_argument('bottom'); p.add_argument('out'); p.add_argument('--ratio', type=float, default=0.5)
    p.add_argument('--feather', type=int, default=0); p.add_argument('--audio', default='bottom', choices=['bottom', 'top']); p.add_argument('--focus-y', type=float, default=0.3); p.set_defaults(f=split)
    p = sp.add_parser('pip'); p.add_argument('base'); p.add_argument('card'); p.add_argument('out'); p.add_argument('--at', type=float, required=True)
    p.add_argument('--until', type=float, required=True); p.add_argument('--slot', default='tl', choices=['tl', 'tr', 'tc', 'tl2']); p.add_argument('--w', type=float, default=0.42)
    p.add_argument('--card-ss', type=float, default=0); p.set_defaults(f=pip)
    p = sp.add_parser('sticker'); p.add_argument('base'); p.add_argument('png'); p.add_argument('out'); p.add_argument('--at', type=float, required=True)
    p.add_argument('--until', type=float, required=True); p.add_argument('--x', type=float, default=0.7); p.add_argument('--y', type=float, default=0.3)
    p.add_argument('--w', type=float, default=0.22); p.add_argument('--no-pop', action='store_true'); p.set_defaults(f=sticker)
    p = sp.add_parser('flash'); p.add_argument('inp'); p.add_argument('out'); p.add_argument('--at', type=float, required=True)
    p.add_argument('--dur', type=float, default=0.22); p.add_argument('--color', default='white'); p.set_defaults(f=flash)
    p = sp.add_parser('xfade'); p.add_argument('a'); p.add_argument('b'); p.add_argument('out'); p.add_argument('--type', default='fade')
    p.add_argument('--dur', type=float, default=0.25); p.set_defaults(f=xfade)
    p = sp.add_parser('grade'); p.add_argument('inp'); p.add_argument('out'); p.add_argument('--lut', default='sk_warm'); p.add_argument('--mix', type=float, default=1.0); p.set_defaults(f=grade)
    p = sp.add_parser('burn'); p.add_argument('inp'); p.add_argument('ass'); p.add_argument('out'); p.set_defaults(f=burn)
    p = sp.add_parser('overlay'); p.add_argument('base'); p.add_argument('ovl'); p.add_argument('out'); p.add_argument('--at', type=float, default=0)
    p.add_argument('--until', type=float); p.add_argument('--x', type=float, default=0); p.add_argument('--y', type=float, default=0); p.add_argument('--w', type=float, default=1.0); p.set_defaults(f=overlay)
    p = sp.add_parser('concat'); p.add_argument('out'); p.add_argument('inputs', nargs='+'); p.set_defaults(f=concat)
    p = sp.add_parser('mix'); p.add_argument('video'); p.add_argument('out'); p.add_argument('--music'); p.add_argument('--music-db', type=float, default=-20)
    p.add_argument('--duck', action='store_true'); p.add_argument('--cues'); p.add_argument('--lufs', type=float, default=-13); p.add_argument('--tp', type=float, default=-1.0); p.set_defaults(f=mix)
    p = sp.add_parser('still'); p.add_argument('img'); p.add_argument('out'); p.add_argument('--dur', type=float, default=3); p.add_argument('--canvas', default='vertical', choices=CANVAS)
    p.add_argument('--kenburns', default='in', choices=['in', 'out', 'none']); p.set_defaults(f=still)
    A = ap.parse_args()
    A.f(A)

if __name__ == '__main__':
    main()
