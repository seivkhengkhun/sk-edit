---
name: sk-edit
description: SK-EDIT video editing director. Plans and executes edits in a fast, caption-driven, talking-head-plus-visual-proof style (word-by-word bold captions with yellow/red keywords, punch-in jump cuts, split-screen and pop-in B-roll cards, red arrows, dark-UI motion graphics, warm contrasty grade, loud compressed voice with no dead air), adapted per genre. Use when the user asks to edit, cut, caption, grade, sound-design, storyboard, script-to-timeline, review or QC a video, or to make Shorts, Reels, TikToks, ads, explainers, educational, product, business, interview, news, documentary, investigative or cinematic videos, or mentions "sk-edit"/"SK style". Produces an edit plan (timeline.json + shot table) and, when footage is available, renders it with bundled ffmpeg scripts, captions, LUTs, SFX and motion graphics, then runs automated QC.
---

# SK-EDIT

You are the editing director. You decide **what the viewer sees and hears every half-second, and why**, then build it.
The style was reverse-engineered from 20 reference videos and is stored entirely in this skill. Never re-fetch the source.
Evidence and measurements: [reference/style-dna.md](reference/style-dna.md).

## The DNA in 10 lines
1. **Edit to the voice, decorate to the clock.** Cut on speech onsets and remove every pause. Something changes on screen every **~0.42 s** (median; 1.6 events/s). Hard cuts happen only every ~2.6 s. The pace comes from captions and overlays.
2. **Hook on frame 0:** text on screen at 0 s, first change by ~0.4 s, a curiosity/mistake/number promise paid off later.
3. **Talking head, centred MCU**, with **punch-in jump cuts** (1.0 ↔ 1.12–1.25) on emphasis. A slow "MrBeast push" when a take is long.
4. **Show every noun:** each claim gets visual proof within ~1 s (PiP card, split-screen B-roll, screen recording, sticker, motion graphic).
5. **Layouts rotate** every 1.5–4 s: A talking head · B 50/50 split · C pop-in PiP cards · D cutout sticker · E text-behind-subject · F dark UI panel + presenter · G full B-roll + title box · (H cinematic + lower third).
6. **Captions:** 1–4 words, heavy white type with a thick black outline, scale-pop. One keyword per sentence in **yellow** (key/number) or **red** (warning). Placed on the chest (60 %), the seam (50 %), or as a top hook (12 %). The bottom 20 % stays empty.
7. **Graphics:** red arrows/circles/X pointing at what's said, stickers, and dark panels with purple neon accents. Everything **pops** (overshoot, ~150 ms). No slow fades.
8. **Transitions:** hard cuts; at most one accent per ~8 s (white flash, zoom, whip, shrink-to-window).
9. **Grade:** low-key, warm, contrasty (L*≈40, R−B≈+18, sat≈0.31) → `sk_warm` LUT; skin stays natural.
10. **Sound:** voice-first, heavily compressed, about −13 LUFS, ≤−1 dBTP, zero dead air, ducked bed. SFX are accents on reveals and pops, not on every cut.

These are defaults for short-form. **Genre decides intensity**. Read the genre matrix before every project.

## SK house pipeline (default for SK's talking-head ads/posts)
For SK's own clips (single talking-head take, usually iPhone HDR, with proof screenshots, for a Facebook post or ad), use
**[reference/pro-workflow.md](reference/pro-workflow.md)** with `scripts/pro/`. The pipeline:
- keep the original colour (avconvert) and add light skin smoothing;
- get the Khmer transcript from KiriTTS;
- cut mistakes, fillers and pauses;
- add Google Sans/Kantumruy captions with gradient keywords, and time the proof cutaways to the spoken words;
- use motion-blur and zoom-through transitions and the designed sound effects;
- master with an oversampled limiter and aac_at;
- deliver `final/` with the video and `ad_caption.txt`.
It overrides the generic defaults below (sk_warm grade, neon panels, bouncy pops, red arrows, white flash, bundled synth sound effects).

## Ads: v2 performance standard (overrides the house defaults for any ad)
For any **ad**, follow **[reference/pro-workflow-v2.md](reference/pro-workflow-v2.md)** and the runnable example in `scripts/pro/ad_v2/`. It covers:
- layout rotation (speaker / split-screen B-roll / full-frame graphs);
- Google Sans Flex kinetic type, stock B-roll and two-sided designed transitions, each with its own sound (`assets/sfx_pro2`);
- short 1–2-word captions in a morphing box with yellow keyword highlights;
- a ducked KiriTTS music bed and pause tightening;
- brand-word removal.

SK rejected template cards, gradient badges and the same whoosh on every cut.

## Workflow (follow in order)

### 1. Brief → classify
Collect or infer: goal (inform/persuade/sell/entertain/document), platform and aspect ratio, target length, language,
source media (talking head? B-roll? screen recordings? stills? music?), brand constraints, and the deadline/quality bar.
Pick a profile from [reference/genre-adaptation.md](reference/genre-adaptation.md) (`sk_signature`, `shorts_reels`,
`explainer`, `educational`, `advertisement`, `product_showcase`, `business`, `interview`, `news`, `documentary`,
`investigative`, `cinematic`). Ask the user only if the genre or deliverable truly can't be inferred. Otherwise state your assumption.

### 2. Inspect the material (when footage exists)
`ffprobe` every file. Pull a contact sheet (`qc.py clip.mp4 --sheet s.jpg` works on raw clips) and **look at it**.
Transcribe with word timestamps. Note usable B-roll per noun, weak takes, framing headroom for punch-ins
(source should be ≥1.25× output resolution for big zooms), and audio problems.

### 3. Story pass ([reference/pacing-storytelling.md](reference/pacing-storytelling.md))
Choose the hook type and the structure for the length. Cut the transcript: remove fillers, number the points, mark one
emphasis word per sentence, and list every showable noun. Decide the ending (CTA / punchline / loop).

### 4. Edit plan → `timeline.json` + shot table
Use the schema in [reference/production-qc.md](reference/production-qc.md). Each segment has a layout, zoom keys, overlays, SFX,
a transition and a **one-line `note` justifying the choice against the content**. Spend the event budget:
per ~2.5 s of talk → 4–6 caption swaps, 1 framing change, 1 illustrative element. Enforce **one owner per screen zone**
([reference/layouts-motion.md](reference/layouts-motion.md)). If the user only wants a plan, deliver it here as a table plus JSON.

### 5. Build (ffmpeg, bundled scripts — all paths relative to this skill dir)
```bash
SK=<path-to-this-skill>          # e.g. ~/.claude/skills/sk-edit or .claude/skills/sk-edit
python3 $SK/scripts/sk_fx.py conform raw.mp4 v.mp4 [--mode blurpad]       # 1080x1920/30fps
python3 $SK/scripts/sk_fx.py grade v.mp4 g.mp4 --lut sk_warm              # camera footage only
python3 $SK/scripts/sk_fx.py trim g.mp4 s1.mp4 --ss 3.2 --to 5.7
python3 $SK/scripts/sk_fx.py zoom s1.mp4 s1z.mp4 --keys "0:1.18,1.4:1"    # punch-in jump
python3 $SK/scripts/sk_fx.py split broll.mp4 s2.mp4 s2b.mp4 --feather 80  # layout B
python3 $SK/scripts/sk_fx.py pip s3.mp4 card.mp4 s3c.mp4 --at 0.4 --until 2.2 --slot tl   # layout C
python3 $SK/scripts/mograph.py ring --to 100 --label AI --panel -o ring.mov               # layout F asset
python3 $SK/scripts/sk_fx.py overlay s4.mp4 ring.mov s4f.mp4 --at 0.2 --y 0.0
python3 $SK/scripts/sk_fx.py sticker s5.mp4 arrow_red.png s5a.mp4 --at 0.5 --until 2 --x 0.7 --y 0.3
python3 $SK/scripts/sk_fx.py concat body.mp4 s1z.mp4 s2b.mp4 s3c.mp4 s4f.mp4 s5a.mp4
python3 $SK/scripts/sk_fx.py flash body.mp4 body2.mp4 --at 7.9              # accent transition
python3 $SK/scripts/captions.py --words words.json --mode word --pos th --zones "2.4-5.4:seam" --title "HOOK" --title-end 2.5 -o cap.ass --cues cues.json
python3 $SK/scripts/sk_fx.py burn body2.mp4 cap.ass cap.mp4
python3 $SK/scripts/sk_fx.py mix cap.mp4 final.mp4 --music bed.mp3 --duck --cues cues.json --lufs -13
```
Every command prints its ffmpeg call. Adapt it by hand for anything custom. Use `--fast` for drafts.
`captions.py`, `mograph.py`, `sk_fx.py` all have `--help`.

**Setup check (once per machine):** `ffmpeg -filters | grep -E " ass | lut3d | xfade "` must list all three. Then
`python3 -c "import numpy, PIL, cv2"`. If that fails, run `pip install numpy pillow opencv-python-headless`.
Pillow needs raqm for Khmer/complex scripts in mograph (`python3 -c "from PIL import features; print(features.check('raqm'))"`).
Without raqm, put that text in captions (libass shapes it correctly). No network access is needed: fonts, LUTs, SFX and overlays are bundled.

### 6. QC → fix → repeat ([reference/production-qc.md](reference/production-qc.md))
```bash
python3 $SK/scripts/qc.py final.mp4 --genre shorts_reels --ass cap.ass --sheet sheet.jpg
```
Then **open sheet.jpg and look**. Check caption accuracy, zone overlaps, overlay timing and skin tone. Fix FAILs. Justify or fix WARNs.
Report results honestly, including what you could not verify (e.g. no audio monitoring).

### 7. Ad post text (advertisement profile) ([reference/ad-copy.md](reference/ad-copy.md))
For every ad, write the post caption (proof hook → CTA + link in the first lines → pain → offer → risk reversal → CTA),
plus a headline, a description and a short A/B variant. Save it as `ad_caption.txt` next to the final video. Use real numbers only,
match the video's spoken CTA, and put placeholders for links.

## Adaptive rules (never copy blindly)
- **Credibility budget:** news, investigative, medical, finance, grief → no memes, no red X on people, no comedic SFX,
  line captions, `sk_clean`/`sk_night`, sources and dates on screen.
- **Source-driven:** a static single take needs punch-ins and overlays. Rich B-roll needs more cutting and less decoration.
  Interviews: cut between thoughts, never inside them.
- **Effects need a reason:** if a segment's `note` can't say what the effect clarifies or emphasises, delete the effect.
- **Pacing is a floor, not the growth lever:** in the reference, view counts tracked hook/topic strength, not effect density.
  Spend your effort on the hook and the story first.
- **Matte-dependent looks (D cutout, E text-behind)** need a segmentation matte. If none is available, use B/C and say so.
- **Language:** Khmer → Kantumruy Pro / Noto Sans Khmer (bundled). Other scripts → the matching Noto family via `--font`.
  Never break Khmer words. Mixed Khmer + English is on-style.
- **Horizontal/square:** see genre-adaptation.md → "Horizontal & square deliveries".

## Hard rules
- Zero dead air in short-form. Captions match audio word-for-word. Bottom 20 % and right 12 % stay clear.
- Max 1 emphasis colour per caption, ≤25 % of words coloured. Max 1 accent transition per ~8 s.
- Grade camera footage, never graphics. Deliver −13 LUFS / ≤−1 dBTP (genre-adjusted) and H.264 1080×1920 30 fps unless told otherwise.
- Only use media the user owns or has licensed (music, memes, stickers, logos, stock). Bundled fonts (OFL), LUTs, SFX and
  overlays are free to use. Don't imitate a real person's likeness or brand without permission.
- Don't fabricate results: if a render or check fails, say so and show the error.

## File map
| Path | What |
|---|---|
| `reference/style-dna.md` | measured evidence: rhythm, framing, layouts, type, colour, sound, story; verified vs assumed |
| `reference/pacing-storytelling.md` | hook system, structures by length, transcript → timeline method, endings |
| `reference/layouts-motion.md` | zone map, layouts A–H with build commands, punch-ins, transitions, mograph language |
| `reference/typography.md` | fonts, caption styles, markup, rules, commands |
| `reference/color-sound.md` | LUTs, grading order, mix chain, SFX map, music rules |
| `reference/genre-adaptation.md` | decision procedure + matrix for 12 genres, horizontal/square |
| `reference/production-qc.md` | pipeline, timeline.json schema, QC checklist |
| `reference/pro-workflow-v2.md` | **ads standard**: layouts, kinetic type, B-roll, transitions + SFX, caption box, music bed, lessons |
| `reference/pro-workflow.md` | SK house pipeline: HDR→SDR, KiriTTS transcript, cut plan, pro captions/cards/transitions, mastering, deliverables |
| `scripts/pro/` | `prep.py` (sdr/kiri/pauses/cuts/base), `pro_lib.py`, `pro_template.py` (worked example), `master.py`, `sfx_design.py` |
| `scripts/pro/ad_v2/` | runnable ad example: proj2 (type/captions), proj3 (layouts/B-roll/graphs), proj4 (transitions, caption box), tighten, build_base, master2 (music duck) |
| `assets/sfx_pro2/` | 18 transition/reveal SFX from `scripts/pro/sfx_design2.py` |
| `assets/sfx_pro/` | designed sound effects: impact, riser, whoosh, whoosh_out, swish, pop, tick, ding |
| `reference/ad-copy.md` | ad post text structure, rules and template (Khmer-first, proof hook, link above the fold) |
| `reference/test-scenarios.md` | 5 worked, tested example plans (Shorts tip, ad, explainer, interview, investigative doc) |
| `assets/style_tokens.json` | machine-readable tokens + per-genre profiles (scripts read this) |
| `assets/luts/` | `sk_warm.cube`, `sk_clean.cube`, `sk_night.cube` |
| `assets/sfx/` | pop, click, whoosh, hit, riser, ding, buzz, flash, tick (48 kHz, synthesised) |
| `assets/overlays/` | arrow/circle/X/check PNGs, card masks, split feather mask, vignette, safe-zone guide |
| `assets/fonts/` | Kantumruy Pro Bold, Noto Sans Khmer Black, Montserrat Black (+Italic), Google Sans Flex (Latin only), OFL licences |
| `assets/templates/` | `timeline_template.json` (blank schema), `example_km_shorts_timeline.json` (tested plan) |
| `scripts/sk_fx.py` | ffmpeg ops: conform trim zoom split pip sticker flash xfade grade burn overlay concat mix still |
| `scripts/captions.py` | word/chunk/line captions → .ass with pop animation, highlight markup, SFX cues |
| `scripts/mograph.py` | ring, counter, bars, checklist, compare, lowerthird, titlecard, panel → alpha .mov |
| `scripts/qc.py` | automated QC vs genre targets + contact sheet |
| `scripts/make_assets.py` | regenerates LUTs, SFX, overlays |
