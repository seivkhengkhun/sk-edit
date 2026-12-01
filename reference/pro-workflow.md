# Pro workflow: talking-head ads and posts (SK house style)

This is the **default pipeline for SK's own videos**: a single talking-head take, often an iPhone HDR clip, plus proof
screenshots in the same folder, delivered as a vertical Facebook post and ad (with TikTok/Reels as a bonus).
It replaces the template-looking defaults (neon panels, bouncy pops, cartoon arrows, white flashes, the warm LUT)
that SK rejected. The goal is output that looks like a professional editor made it, not an AI template.

Code: `scripts/pro/` (`prep.py`, `pro_lib.py`, `pro_template.py`, `master.py`, `sfx_design.py`). Sound effects: `assets/sfx_pro/`.
Fonts: `assets/fonts/GoogleSansFlex.ttf` (OFL) and `KantumruyPro-Bold.ttf`.
On macOS, run the Python steps with `DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib` (Pillow needs `brew install libraqm` for Khmer).
This pipeline does not need libass.

## 0. Folder contract
```
<project>/IMG_xxxx.MOV, Screenshot*.png        <- input (screenshots = proof / "feedback")
<project>/edit/                                 <- work files (sdr_apple.mov, a.wav, kiri.json, base.mov, video_gfx.mp4 ...)
<project>/final/<name>_final.mp4 + ad_caption.txt   <- ONLY deliverables
```

## 1. Colour: keep the original. Never grade.
`python3 prep.py sdr IN.MOV <project>/edit`
- iPhone footage is usually **HLG HDR**. ffmpeg without zscale/libplacebo turns it flat and dull, so use **`avconvert`**
  (Apple's tone mapping, which matches what SK sees on the phone). Apply **no LUT and no eq**.
- The only look change is **light skin smoothing** (`smooth_skin`, about 0.8): an edge-preserving bilateral filter inside a
  skin mask and face ellipse, plus 45% of the fine pore texture added back. Check it with a before/after crop at 100%.

## 2. Transcript (Khmer), in this order
1. **KiriTTS** (Khmer-first, the best option): `python3 prep.py kiri <edit>` makes a 6 kbps Opus file (about 20 KB per 25 s), then
   call `transcribe_audio(audio_base64=<a.b64>, filename='voice.ogg', language='km', format='verbose_json', timestamps='word')`.
   Save the result as `edit/kiri.json`. It costs about 3 credits per second; if it returns 429 (out of credits), tell SK plainly.
2. ChatCut cloud transcription (AssemblyAI) **fails on Khmer**: it returns garbled Vietnamese-like text. Don't rely on it.
3. Otherwise **ask SK to paste the script**. That is faster and more accurate than any local model.
   **Never** download Meta MMS or other multi-GB models. SK rejected that because it's slow and the result is only fair.
Local Whisper (small/base) cannot do Khmer.

## 3. Cut plan: remove mistakes, fillers and every dead pause
- `python3 prep.py pauses <edit>` lists pauses over 0.3 s and stretched words. Read the transcript for:
  - **stumbles or false starts**: non-words such as "មហាឡូវ" or "អាសា", or a word repeated right away;
  - **hesitations**: a long stretched word, then silence or a lip click, then a restart;
  - **filler phrases**: "និយាយទៅ", "អ៊ឺ", and "អញ្ចឹង" when it's used as a filler.
  The user may only say "some parts are wrong, cut them". Decide yourself and explain the cuts in one line each.
  If you can't hear the audio, use spectrograms and energy maps to confirm a hesitation before cutting it.
- `python3 prep.py cuts <edit> x "start-end,..."` snaps each kept range to the quiet 10 ms around it. Merge ranges that touch.
  If speech continues past a snapped out point (for example the "AI" tail), extend it.
- `python3 prep.py base <edit> IN.MOV "a-b,..."` builds `base.mov` at 1350x2400 (1.25x oversampled so punch-ins stay sharp).
- **Hide jump cuts by alternating framing** between segments: wide 1.0, then punched 1.08–1.14, with an eased settle on each cut.

## 4. Build: copy `pro_template.py` and edit the CONFIG block and scenes
Design rules (SK-approved):
- **Hook on frame 0**: the strongest *real* number from the proof (exact, e.g. `2,185,866 Views`) in a big gold-to-orange
  gradient, with a white kicker and sub line over a soft top gradient. Start the count-up at about 70% of the final value,
  **never "0"**. A 0.4 s snap-settle zoom with an `impact` sound effect opens the video.
- **Captions**: 1–3 words per caption at about 77% height. Khmer is set in Kantumruy Pro Bold and Latin in Google Sans Flex.
  Text is white with a thin dark outline and a soft shadow. One keyword per sentence gets the **gold-to-orange gradient** and is drawn 8% larger.
  Captions appear with a 0.14 s fade and a small rise (no bounce). Hold captions across gaps under 0.35 s.
  Never invent words: if the transcript word is unclear, write a shorter caption that is surely right and flag it.
- **Proof = cutaways timed to the exact spoken noun**:
  - Use a full-screen cutaway (blurred, dimmed copy of the frame behind it) for the biggest proof. Push in on the key
    tile or number, add a thin gold ring, then pop a gradient tag (e.g. "514K Views · វីដេអូតែមួយ").
  - Use a top card above the presenter for supporting numbers. Push in and pan between focus points
    (views → engagement → spike) as the words land, and put a ring on each.
  - Build screenshots as **2x masters** drawn at 0.5 scale (`master_card`) so push-ins stay crisp.
- **Transitions**:
  - Zoom-through with radial zoom blur into and out of full cutaways.
  - Cards drop in with a soft vertical motion blur.
  - Card-to-card changes use a horizontal whip with motion blur.
  - No white flashes, no neon, no overshoot bounce, no cartoon arrows.
- **CTA**: a clean white Telegram card ("Link នៅខាងលើ Caption") that drops in on "ទាក់ទងមក" and stays to the end.
- **Sound effects** (`assets/sfx_pro`):
  - impact on the hook;
  - riser into the cutaway, then a whoosh on the cut;
  - tick or pop on rings and cards;
  - swish on whips and punches;
  - ding on the viral moment.
  Levels sit between −13 and −21 dB. Use them only on cuts and reveals, never on every caption.

Preview with `python3 proj.py still 0.0 ...`. Check frame 0, every cutaway, ring alignment and caption overlap, then render.

## 5. Master and QC
- `python3 master.py <edit> <project>/final/<name>_final.mp4` lands at about −12.5 LUFS and ≤ −1.5 dBTP with Apple AAC.
- `python3 scripts/qc.py <final> --genre advertisement --sheet <edit>/qc_final.jpg` must report 0 FAIL. **Open the sheet and look.**
- Report honestly: you can't listen to the audio, so say that the sound-effect balance and the Khmer spelling need SK's ears and eyes.

## 6. Deliverables (Facebook post and ad)
- `final/` holds **only** `<name>_final.mp4` (1080x1920, 30 fps, H.264, AAC) and `ad_caption.txt` (see `ad-copy.md`):
  primary text with the proof hook and the link in the first lines, a headline of 40 characters or fewer, a description,
  a CTA button and an A/B variant. Use only real numbers from the screenshots, and leave `[TELEGRAM LINK]` as a placeholder.
- Clean up any caches you created (for example Hugging Face) and delete stray files in `final/`.

## Worked examples
- IMG_7199 (Live-ads service, 16 s): proof = a client's Live with 1.1K comments; offer = 3 free test Lives; CTA = Telegram.
- IMG_7202 (selling AI-drama pages, 25.6 → 20.7 s): cut the opening stumble, a 1 s hesitation and two "និយាយទៅ" fillers.
  The hook is 2,185,866 Views; the proof is the video grid (514K), the Insights numbers and spike, and the Recommendable status.
  `pro_template.py` contains this edit.
