"""Pro mastering: voice chain + timed SFX from plan_sfx.json -> ~-12.5 LUFS, true peak <= -1.5 dBTP, Apple AAC mux.
Usage:  python3 master.py WORKDIR OUT.mp4 [--lufs -10.9]
WORKDIR must contain base.mov (cut voice), video_gfx.mp4 (rendered picture) and plan_sfx.json.
Why this way: 2-pass measure -> gain stage -> 4x-oversampled brickwall limiter (catches inter-sample peaks) ->
encode with aac_at. ffmpeg's native `aac` at 256k produced a +4 dBTP spike glitch on this material."""
import json, subprocess, sys, os
args = sys.argv[1:]
WD, OUTF = os.path.abspath(args[0]), os.path.abspath(args[1])
LUFS = float(args[args.index('--lufs') + 1]) if '--lufs' in args else -10.9   # pre-limiter target; lands ~-12.5 after limiting
SFXD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'sfx_pro')
os.chdir(WD)
p = json.load(open('plan_sfx.json'))
ins = ['-i', 'base.mov']
fc = '[0:a]highpass=f=80,acompressor=threshold=-22dB:ratio=4:attack=5:release=120:makeup=6dB[v];'; labs = '[v]'
for k, (t, n, g) in enumerate(p['sfx']):
    ins += ['-i', f'{SFXD}/{n}.wav']; ms = max(0, int(t * 1000))
    fc += f'[{k+1}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={ms}|{ms}[s{k}];'; labs += f'[s{k}]'
fc += f'{labs}amix=inputs={len(p["sfx"])+1}:normalize=0:duration=first[m]'
def ff(extra, out):
    return subprocess.run(['ffmpeg', '-v', 'info', '-y', *ins, '-filter_complex', fc + extra, '-map', '[o]', '-c:a', 'pcm_s24le', out],
                          capture_output=True, text=True)
r = ff(';[m]loudnorm=I=-12:TP=-2:LRA=7:print_format=json[o]', 'mix_tmp.wav')
d = json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}') + 1])
gain = LUFS - float(d['input_i'])
ff(f';[m]volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.79:attack=2:release=60:level=false,aresample=48000[o]', 'master.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'video_gfx.mp4', '-i', 'master.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                '-c:a', 'aac_at', '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', OUTF], check=True)
os.remove('mix_tmp.wav')
m = subprocess.run(['ffmpeg', '-hide_banner', '-i', OUTF, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
s = m[m.rfind('Summary'):]
print('mastered ->', OUTF); print('\n'.join(l.strip() for l in s.splitlines() if ' I:' in l or 'Peak:' in l))
