"""voice chain + SFX + ducked music bed -> limiter -> aac_at.  python3 master2.py OUT.mp4 [--lufs -7]"""
import json, subprocess, sys, os
OUTF = os.path.abspath(sys.argv[1]); LUFS = float(sys.argv[sys.argv.index('--lufs') + 1]) if '--lufs' in sys.argv else -7.0
SFXD = os.path.expanduser('~/.claude/skills/sk-edit/assets/sfx_pro')
p = json.load(open('plan_sfx.json')); D = p['dur']
ins = ['-i', 'base.mov', '-i', 'music/bed.mp3']
fc = ('[0:a]highpass=f=80,acompressor=threshold=-22dB:ratio=4:attack=5:release=120:makeup=6dB,asplit=2[v][vsc];'
      f'[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{D:.3f},asetpts=PTS-STARTPTS,'
      f'highpass=f=40,equalizer=f=2500:t=q:w=1.2:g=-4,volume=-13dB,afade=t=in:d=0.3,afade=t=out:st={D-1.6:.3f}:d=1.6[mb];'
      '[vsc]aformat=sample_rates=48000:channel_layouts=stereo[sc];'
      '[mb][sc]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=350:makeup=1[mus];')
labs = '[v][mus]'
for k, (t, n, g) in enumerate(p['sfx']):
    ins += ['-i', f'sfx2/{n}.wav' if os.path.exists(f'sfx2/{n}.wav') else f'{SFXD}/{n}.wav']; ms = max(0, int(t * 1000))
    fc += f'[{k+2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}dB,adelay={ms}|{ms}[s{k}];'; labs += f'[s{k}]'
fc += f'{labs}amix=inputs={len(p["sfx"])+2}:normalize=0:duration=first[m]'
def ff(extra, out):
    return subprocess.run(['ffmpeg', '-v', 'info', '-y', *ins, '-filter_complex', fc + extra, '-map', '[o]', '-c:a', 'pcm_s24le', out], capture_output=True, text=True)
r = ff(';[m]loudnorm=I=-12:TP=-2:LRA=7:print_format=json[o]', 'mix_tmp.wav')
d = json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}') + 1]); gain = LUFS - float(d['input_i'])
r = ff(f';[m]volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.79:attack=2:release=60:level=false,aresample=48000[o]', 'master.wav')
if r.returncode: print(r.stderr[-2000:]); sys.exit(1)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'video_gfx.mp4', '-i', 'master.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                '-c:a', 'aac_at', '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', OUTF], check=True)
os.remove('mix_tmp.wav'); print('mastered ->', OUTF)
