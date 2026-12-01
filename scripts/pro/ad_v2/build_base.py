import subprocess, json
S = {'A': ('c1220/sdr_apple.mov', '../IMG_1220.MOV'), 'B': ('c1218/sdr_apple.mov', '../IMG_1218.MOV')}
SEGS = [tuple(x) for x in json.load(open('segs2.json'))]
ins = ['-i', S['A'][0], '-i', S['A'][1], '-i', S['B'][0], '-i', S['B'][1]]
fc = ''; cat = ''
for i, (s, a, b) in enumerate(SEGS):
    v, au = (0, 1) if s == 'A' else (2, 3)
    fc += (f'[{v}:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=30,scale=1350:2400:flags=lanczos,setsar=1[v{i}];'
           f'[{au}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=mono,'
           f'afade=t=in:d=0.012,afade=t=out:st={b-a-0.02:.3f}:d=0.02[a{i}];')
    cat += f'[v{i}][a{i}]'
fc += f'{cat}concat=n={len(SEGS)}:v=1:a=1[ov][ca]'
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[ov]','-map','[ca]','-c:v','libx264','-crf','14',
                '-preset','fast','-c:a','pcm_s16le','-ar','48000','base.mov'], check=True)
pass
print('dur', round(sum(b-a for _,a,b in SEGS),2))
