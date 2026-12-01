# Pro workflow v2: performance-ad standard (SK-approved, 2026-12-01)

v2 builds on `pro-workflow.md` and supersedes it for **ads**. It is the result of a full iteration loop with SK on a service ad
(talking head plus an offer clip). Where the two files disagree, follow this one.
Code: `scripts/pro/ad_v2/` (worked example, runnable), `scripts/pro/sfx_design2.py`, `assets/sfx_pro2/`.

## What SK rejected (never ship these)
- **Template "AI" graphics**: dark rounded cards, checklist panels, gold-gradient pills or badges, emoji. They read as AI-made.
- **The same whoosh on every transition**, and the same hard cut or whip every time ("feels like CapCut").
- **Talking head only**: a video with no B-roll, graphs or split-screen isn't an ad.
- **Dead air**: any pause over ~0.15 s inside a sentence, plus silent stretches with no music bed.
- **Long captions**: more than 2 words or about 12 Khmer characters per caption.

## What SK approved
1. **Layout rotation**, about every 2–4 s, following what is said:
   - **A: speaker full-frame.** Kinetic type sits on the wall (dark ink) or the shirt (white).
   - **S: split-screen.** The B-roll is on the top half (1080×960) and the speaker is on the bottom half (face at about 27% of the panel). Big type sits **on the seam**; the Khmer sub-label sits **above** the big word, never on the face.
   - **GD/GU: full-frame graphs.** A light background, with a line chart that draws itself and a giant "SALES" word (red and falling, or green and rising). Callback structure: the problem uses GD and the payoff uses GU.
   - A dashboard panel works as "B-roll" for any data or analytics claim. It's illustrative: **use no invented numbers**.
2. **Kinetic type in Google Sans Flex** (variable font: wght 1–1000, wdth 25–151, slnt −10–0):
   - Letters rise in one after another while morphing from thin and wide to heavy and normal.
   - On exit, letters lift away while thinning.
   - Use it for English hook words: SALES, SPEND, SOLUTION, $100, 3 TEAMS, 01 CONTENT, FREE, Telegram.
   - Khmer uses Kantumruy Pro. Google Sans has no Khmer, and **no arrow glyphs**, so draw the triangles.
3. **B-roll** comes from `search_stock_media` (ChatCut). Pixabay works; Pexels often returns 429.
   - Download the 1080p versions, review them on a contact sheet, and drop cartoon or 3D-render clips.
   - Pre-render each window to a 1.125 panel at 1.2× oversampling (`proj3.py prep`), then give it a slow 1.0 → 1.10 push.
4. **Every transition is different and two-sided.** Render the outgoing **and** the incoming layout at the same t (same speaker frame) and blend them.
   - Library in `proj4.py`: split_in, split_out, glitch, zoom (radial), iris, light-sweep, push_up, whip, flash (thematic: a camera shot), card-shrink, blinds, diagonal wipe.
   - Inside a split, transition only the top half (top_whip, top_push, top_zoom).
   - **Never use `BORDER_REFLECT` shifts for slides**: they produce mirrored ghost copies of the speaker. Paste the panels explicitly.
5. **Each transition gets its own designed sound** (`assets/sfx_pro2`):
   - Transitions: card_slide, whip_lr, whip_rl, whip_down, swoosh_deep, rev_swell, sub_boom, glitch, shutter, iris, light_sweep.
   - Reveals: blip_up, blip_down, stamp, cash (on prices), count (on number counters), typing (on the chat CTA), tape_stop (at the end).
   - About 75 sounds in 51 s, no two consecutive transitions sharing a sound.
6. **Captions**:
   - **1–2 words**, timed to individual word timestamps (`caps_short.py`).
   - Kantumruy, plus Google Sans for Latin, at 66 px, in a **dark rounded box** (alpha about 190, radius 22) that **morphs its size** between captions.
   - The keyword gets a **yellow highlight box with dark text**.
   - Place them at 77.5% height. Check for overlapping word ranges.
7. **Music bed**:
   - KiriTTS `generate_music` (lyria-3.5, instrumental). Use `sections` timed to the edit: a tense intro, then the groove at the offer. It costs about 1,425 credits.
   - Mix it at −13 dB with an EQ dip at 2.5 kHz and sidechain ducking under the voice (`ad_v2/master2.py`).
8. **Pause tightening**: `ad_v2/tighten.py` cuts silent runs over 0.15 s inside kept ranges (50 ms padding). Micro-cuts stay inside one framing group, so they read as natural.

## Process lessons
- **Brand removal**: cut the brand word and its connective ("ពីខាង …", "page … ឬ") at word boundaries, and keep it out of captions and the ad text. Brand words often sit right against the next word, so ask SK to listen to those cuts.
- **Check every kept segment visually** (`segsheet`: 3 frames per segment). The raw take contained a *seated* retake from another set-up that the transcript alone would not reveal.
- **Long Khmer audio** (over ~30 s) is too big for `audio_base64`. Upload the m4a in kiritts.com → Speech to Text through Claude in Chrome (`file_upload`), then `get_transcript(job_id, verbose_json, timestamps=word)`. Set the speakers to 1 and add the brand to custom words so it is found.
- **HDR**: `prep.py sdr` now strips the trailing comma ffprobe prints (`arib-std-b67,`). Before the fix, the HDR check silently failed and the HLG file was copied, not converted. Verify `color_transfer=bt709` after the conversion.
- Clamp zoom at ≥ 1.0: micro-cut offsets could push it below 1.0 and crash the crop.
- QC target: 0 FAIL. A grade-warmth WARN is expected, because the original colour is kept.

## Run order (worked example)
```
prep.py sdr ×2 -> kiri / dashboard transcript -> build_base.py (segs.json) -> tighten.py -> build_base.py (segs2.json)
search_stock_media + curl -> proj3.py prep -> generate_music -> sfx_design2.py
proj4.py still ... (check mid-transition frames!) -> proj4.py -> master2.py final.mp4 -> qc.py --genre advertisement
```
