# Colour grading & sound design

## Colour

### Targets (measured on the reference)
L* ≈ 33–55 (median 39.5) · saturation ≈ 0.20–0.52 (median 0.31) · warmth R−B ≈ +14…+33 (median +18.6) · contrast high.
The look is low-key and warm: amber backgrounds, neutral skin, deep blacks that still hold wardrobe detail.

### LUTs (`assets/luts/`, Rec.709 → Rec.709, 33³)
| LUT | Character | Use |
|---|---|---|
| `sk_warm` | +contrast S-curve, +10 % sat, warm mids/highlights, neutral shadows | signature, Shorts/Reels, ads, explainers |
| `sk_clean` | gentle contrast, +3 % sat, faint warmth | documentary, news, interview, business, product |
| `sk_night` | violet shadows, cool highlights, +12 % sat | purple-studio sets, investigative, night/tech moods |
`python3 scripts/sk_fx.py grade in.mp4 out.mp4 --lut sk_warm [--mix 0.6]`. Use `--mix` 0.4–0.7 when the source is already warm or log footage has been converted.

### Order of operations
1. Normalise first: fix exposure and white balance per clip so skin looks neutral (`eq=brightness/contrast/gamma`,
   `colortemperature`, or the NLE). Log footage needs its manufacturer's LUT before an SK LUT.
2. Apply the LUT to talking head and B-roll alike, so the cut doesn't jump.
3. Never grade graphics, screen recordings or UI panels. Composite them after the grade.
4. Check skin on the contact sheet: no orange faces. Lower `--mix` if skin goes orange.

### Ready-made ffmpeg fragments
```
exposure/contrast : eq=contrast=1.08:brightness=0.02:saturation=1.05
white balance     : colortemperature=temperature=5200      (lower = warmer)
vignette subtle   : vignette=angle=PI/5
sharpen for 9:16  : unsharp=5:5:0.6:5:5:0.0
denoise phone     : hqdn3d=1.5:1.5:6:6
```

## Sound

### Targets (measured)
Integrated **−12.5 LUFS** (we deliver **−13 LUFS**, true peak **≤ −1 dBTP** — safer than the reference's clipping ~0 dBTP),
LRA ≈ 2 LU, **zero dead air**, voice always on top.

### Mix chain (implemented in `sk_fx.py mix`)
1. Voice: HPF 80 Hz → −2 dB @ 250 Hz (mud) → +2.5 dB @ 4 kHz (presence) → compressor 4:1, −20 dB threshold, +4 dB makeup.
2. Music bed: −18 to −24 dB under the voice, **sidechain-ducked** by the voice (`--duck`), fade out over the last 0.6 s.
3. SFX: placed from a cue list at −8 to −14 dB.
4. Two-pass `loudnorm` to the genre target, then a true-peak limiter.
```bash
python3 scripts/sk_fx.py mix captioned.mp4 final.mp4 --music bed.mp3 --music-db -20 --duck --cues cues.json --lufs -13
```

### SFX map (`assets/sfx/`, synthesised, license-free)
| Event | SFX | Level |
|---|---|---|
| Highlighted caption / sticker / card pops in | `pop` | −10…−14 dB |
| Punch-in on a big claim, number lands | `hit` | −8…−10 dB |
| Accent transition, card slide | `whoosh` | −12 dB |
| White flash transition | `flash` | −12 dB |
| Correct / tip / checkmark | `ding` | −12 dB |
| Wrong / mistake / red X | `buzz` | −14 dB |
| Build-up before a reveal (≤1.5 s) | `riser` | −14 dB, ends on the reveal frame |
| Counter / progress ring increments | `tick` (every 3–5 frames) | −18 dB |
| UI tap / screen-recording click | `click` | −14 dB |
Rules: SFX are accents, not wallpaper. The reference does **not** put a whoosh on every cut. Budget ≈ 1 SFX per 1.5–3 s
in short-form, fewer elsewhere. Never let an SFX mask a stressed syllable; offset it to just before the word.
`captions.py --cues` exports a `pop` for every highlighted caption. Prune that list. Cue format: `[{"t": 2.4, "sfx": "hit", "db": -8}]`.

### Music selection
- Talk-led short-form: light rhythmic bed, 90–125 BPM, no vocals, ducked.
- Montage (no voice): the track leads. Cut on downbeats and phrase changes; `qc.py` dead-air check doesn't apply.
- Documentary/investigative: drones, pulses, sparse piano. Let silence breathe (up to 0.8 s) on reveals.
- Only use music the user has rights to (their library, licensed stock, platform-native sounds added at upload).
  KiriTTS `generate_music` (if connected) can produce an original bed; it spends credits, so ask first.
