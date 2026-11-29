# Production workflow, timeline format & quality control

## Deliverables SK-EDIT can produce
1. **Edit plan / timeline** (`timeline.json`, schema below), for a human editor in CapCut/Premiere/Resolve or for automated rendering.
2. **Rendered video**, built with `scripts/sk_fx.py` + `captions.py` + `mograph.py` (ffmpeg) when source media is available.
3. **Asset pack**: captions `.ass`/`.srt`, SFX cue list, mograph `.mov` overlays, graded clips.

Pick (1) when there is no footage yet or the user edits in an NLE. Pick (2) when footage exists and ffmpeg is available.

## Render pipeline (ffmpeg, all steps scripted)
```
0. ingest      ffprobe every file; note fps, resolution, rotation, audio. Transcribe (word timestamps).
1. conform     sk_fx.py conform <clip> clip_v.mp4 [--mode blurpad for 16:9 B-roll]
2. grade       sk_fx.py grade clip_v.mp4 clip_g.mp4 --lut sk_warm     (camera footage ONLY - never graphics/screens)
3. select/cut  sk_fx.py trim … per segment (cuts on speech onsets, fillers removed)
4. framing     sk_fx.py zoom seg.mp4 seg_z.mp4 --keys "0:1,1.8:1.18"
5. layouts     sk_fx.py split / pip / overlay (mograph .mov) / sticker per segment
6. assemble    sk_fx.py concat body.mp4 seg1.mp4 seg2.mp4 …   (+ flash / xfade accents)
7. captions    captions.py … -o cap.ass --cues cues.json ; sk_fx.py burn body.mp4 cap.ass captioned.mp4
8. sound       sk_fx.py mix captioned.mp4 final.mp4 --music bed.mp3 --duck --cues cues.json --lufs -13
9. QC          qc.py final.mp4 --genre <profile> --ass cap.ass --sheet sheet.jpg  → look at sheet.jpg → fix → re-run
```
Mix runs last because concat/xfade re-encode audio; loudness must be set on the final picture-locked file.
Draft with `--fast`, render the final without it. Work in a scratch folder and keep sources untouched.

## timeline.json schema
```json
{
  "project": "string", "genre": "shorts_reels", "canvas": "vertical", "duration_s": 24.0,
  "hook": {"type": "mistake", "text": "3 mistakes that kill your views", "until_s": 2.5},
  "grade": {"lut": "sk_warm", "mix": 0.8},
  "audio": {"music": "bed.mp3|null", "music_db": -20, "duck": true, "lufs": -13},
  "segments": [
    {"id": "S1", "start": 0.0, "end": 2.5, "beat": "hook", "layout": "A",
     "source": "talk.mp4", "in": 3.20, "out": 5.70,
     "zoom": "0:1.18,1.4:1.0", "caption_mode": "word",
     "overlays": [{"type": "sticker", "asset": "x_red.png", "at": 0.4, "until": 1.6, "x": 0.5, "y": 0.33, "w": 0.3}],
     "sfx": [{"t": 0.4, "sfx": "buzz", "db": -14}],
     "transition_out": "cut", "note": "why this choice"}
  ],
  "captions": {"mode": "word", "pos": "th", "zones": "2.4-5.4:seam", "emphasis": ["views", "3"]},
  "cta": {"text": "Follow for part 2", "at": 22.5}
}
```
Times in `segments[].start/end` are on the output timeline. `in/out` refer to the source. Every segment needs a `note`
saying why that layout/effect serves the content. This is what keeps the edit from turning into effects for their own sake.

For NLE handoff, also print a human table: `# | time | layout | picture | on-screen text | audio/SFX | note`.

## Quality-control checklist
Automated (`qc.py`, exit 1 on FAIL):
- [ ] Resolution/fps/codec/audio as delivered (1080×1920, 30 fps, H.264 yuv420p, AAC 48 kHz)
- [ ] Hook: first visual change ≤1.0 s (short-form), text on screen at 0 s
- [ ] Pacing: median event interval inside the genre range; no static stretch beyond the limit unless the shot moves
- [ ] Safe zones: bottom 20 % quiet
- [ ] Loudness ±1 LU of the genre target, true peak ≤ −1 dBTP; no dead air in short-form
- [ ] No black frames / frozen video
- [ ] Grade warmth and exposure in range (signature genres)

Manual (look at the contact sheet and at 3–4 full-size frames):
- [ ] Captions match the audio word-for-word, correctly spelled, Khmer/complex script renders correctly
- [ ] One owner per zone: no title/card/caption overlaps; eyes never covered
- [ ] Every overlay/B-roll matches what is being said at that moment (±0.3 s)
- [ ] Emphasis colours used ≤25 % of words and consistently (yellow = key, red = warning)
- [ ] Skin tones natural after the LUT; no clipped faces
- [ ] SFX don't mask words; music never competes with speech
- [ ] Ending: CTA/punchline present, no fade-out-to-black, loops if short-form
- [ ] Rights: all music, stickers, memes, logos and footage are owned or licensed; no real person's likeness used without consent
- [ ] Credibility genres: sources and dates on screen; no editorialising colour on facts

Report QC results honestly: list each FAIL/WARN and what you changed, or why it is acceptable for this genre.
