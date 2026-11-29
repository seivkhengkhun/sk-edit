# SK-EDIT Style DNA — evidence file

Source of truth for *why* SK-EDIT does what it does. Extracted once (Nov 2026) from 20 public
short-form videos (Khmer-language creator: editing tutorials, creator-economy tips, car vlogs).
The videos were analysed and then deleted; only the measurements and the rules derived from them remain here.
Nothing in this skill needs the source profile again.

Legend: **[M]** = measured by script across all 20 videos · **[V]** = verified by eye on contact sheets
(frames every 0.5 s) in ≥3 videos · **[A]** = assumption / inference, not directly verifiable from pixels or audio.

---

## 1. Format facts

| Property | Value | Tag |
|---|---|---|
| Aspect / delivery | 9:16 vertical, 720×1280 (19/20) or 1080×1920, 30 fps, HEVC + AAC 44.1 kHz | [M] |
| Duration | median 16.6 s · p10 10 s · p90 29 s · range 8.5–33.4 s | [M] |
| Language | Khmer captions; English loanwords in Latin script (Hook, Sound effect, Zoom, Telegram, Feedback, Video) | [V] |
| Audio source | 16/20 "original sound" (own voice); 4 use a trending track | [M] (metadata) |

## 2. Editing rhythm (the most important finding)

| Metric | Median | p10–p90 | Tag |
|---|---|---|---|
| Visual events per second (cut, caption swap, overlay pop, zoom jump) | **1.6/s** | 0.83–2.34 | [M] |
| Interval between visual events | **0.42 s** | 0.23–0.65 s | [M] |
| First visual event | **0.38 s** | ≤1.08 s (p90) | [M] |
| Hard cuts per video | 6 | 0–11 | [M] |
| Average shot length (hard cuts only) | 2.65 s | 1.7–8.8 s | [M] |
| First hard cut | 2.4 s | — | [M] |
| Cut lands on an audio onset (±0.1 s) | 87 % (chance ≈ 59 %) | — | [M] |
| Cut lands on a music beat (±0.08 s) | 27 % (≈ chance) | — | [M] |

**Interpretation.** The *pace* comes from the graphics layer, not the cut list. Hard cuts are
moderate (one every ~2.6 s) but something on screen changes every ~0.4 s: a new caption chunk, a
card popping in, a sticker, a zoom jump. Cuts are timed to **speech** (syllable/phrase onsets), not
to music beats. → SK-EDIT rule: *edit to the voice; decorate to the clock.*

**Views vs. edit density:** across these 20 videos, visual-event rate does **not** track views
(the 370k video runs 1.75 ev/s, the 197k video 0.83 ev/s, a 1.9k video 3.88 ev/s). The top performers share
**topic/hook strength** (curiosity question in the first 2 s, relatable stakes) rather than effect density. [M]+[A].
SK-EDIT therefore treats pacing as a floor to stay engaging, not as the growth lever: story and hook come first.

## 3. Framing & camera

- **Talking head, medium close-up, centred**, eyes at ~30–35 % of frame height, chest/hands visible;
  hands gesture constantly (counting on fingers, pointing at overlays). [V]
- **Jump-cut punch-ins:** framing alternates between MCU and a tighter CU on emphasis. Scale change
  ≈ 110–125 %. [V] The creator teaches the "MrBeast zoom" (keyframes 100 % → 105 % every 2–3 s)
  on screen. [V] Sustained scale-up was found in a median 14 % of frames. [M]
- **Backgrounds** are dressed sets: (a) warm vertical wood-slat wall with amber backlight; (b) purple/blue
  RGB studio with shelves; (c) bright office or street (vlog). The subject wears black, which separates against warm walls. [V]
- **Vlog mode** (car videos): handheld selfie, in-car, street; persistent title box on top. [V]
- Lavalier mic visible; no attempt to hide it. [V]

## 4. Layout system (observed layouts A–G; H is a derived extension)

| ID | Layout | Seen in | Tag |
|---|---|---|---|
| A | Full-frame talking head + centre caption at ~60 % height | nearly all | [V] |
| B | **50/50 split**: B-roll on top half, talking head on bottom, caption on the seam (50 %) | car "lowest car", MrBeast-zoom | [V] |
| C | **PiP cards**: 1–2 small rounded B-roll cards pop into the top band, stacking left → right; replaced every 1–2 s | "good video needs?", "camera? no!" | [V] |
| D | **Cutout sticker**: subject cut out with a white outline, composited over B-roll (green-screen look) | car vlogs, invisibility tutorial | [V] |
| E | **Text behind subject**: giant word/number layered behind the head; words swap fast (e.g. "70k", "ខ្ញុំ") | "must remember…" | [V] |
| F | **Dark UI panel top + talking head bottom**: black panel, purple neon UI, progress ring 1→100 %, app tiles, connector arrows | latest video (Nov 2026) | [V] |
| G | **Full-screen B-roll / screen recording + persistent title box** (white rounded box, black text, TikTok-native) | car vlogs, CapCut tutorials | [V] |
| H | Full-screen cinematic B-roll + lower third (documentary/news extension) | not in the source; added for adaptability | [A] |

The layouts rotate within a single video: in the 33 s car video, layouts A → B-roll → A → B-roll alternate every 1.5–4 s. [V]

## 5. Typography

- **Captions:** heavy sans, white fill, thick black outline + soft shadow; **1–4 words** per caption;
  Khmer and Latin mixed in one line. [V] Glyph height ≈ 85–100 px on a 1080-wide frame; one-word captions span 25–60 % of the width. [V]
- **Emphasis colour:** one keyword per caption switches to **yellow** (#FFD400-ish) or **red** (#FF2A2A-ish);
  numbers and list labels ("1.", "2.", "3.") are often yellow. [V]
- **Hook/title:** larger heavy italic or bold in yellow at the top ("VISUAL HOOK") or a white rounded box with
  black text (vlog). The hook stays up for 2–4 s or for the whole video (vlog). [V]
- **Quotes** shown in quotation marks as standalone captions ("ខ្ញុំ", "អ្នក"). [V]
- Caption vertical position: 55–65 % (talking head), 50 % (split seam), 10–15 % (title). Text-edge density
  is lowest in the bottom 20 % of the frame, so that zone is left to the platform UI. [M]
- Exact font family: **unknown** (rendered in CapCut). SK-EDIT substitutes Kantumruy Pro Bold (Khmer) and
  Montserrat Black (Latin), both OFL. [A]

## 6. Graphics & motion

- **Red arrows** pointing at a detail (car spoiler, phone UI, the creator's own head) — pop in, hold 1–2 s. [V]
- **Hand-drawn red circle** around UI or text. [V] **Red X** over the face for "don't". [V]
- **Stickers/memes**: confused-cat sticker with "??", 3D emoji, a microphone icon with pulse lines, brand logos
  (circle badge) popping in near the head. [V]
- **Dark UI motion graphics** (newest style): progress ring with % counter, glowing purple accents, glass cards,
  app icons joined by an arrow, avatar row filling up, view-count tiles. [V]
- **Animation feel:** scale-pop with overshoot (~100–160 ms) for everything that appears; no slow fades on
  graphics. [V] Exact keyframes: [A], derived from frame sampling.
- **Transitions:** mostly hard cuts. Accents: white/light-leak flash, fire/burn wipe, blur-in, shrink-to-window
  (frame scales down to a small card on black), and a whip-style zoom. Fewer than 1–2 accent transitions per video. [V]

## 7. Colour

| Metric | Median | p10–p90 | Tag |
|---|---|---|---|
| CIELAB L* (exposure) | 39.5 | 32.7–54.5 | [M] |
| HSV saturation | 0.315 | 0.20–0.52 | [M] |
| Warmth (mean R − mean B, 8-bit) | +18.6 | +13.8 … +33.4 | [M] |
| Contrast (grey std) | 64.8 | 54–76 | [M] |

The look is low-key and warm: dark-ish, contrasty images with warm (amber) backgrounds, neutral skin, and
black wardrobe holding detail. The one purple-studio video is the outlier (R−B −24), so cool-purple sets are
an occasional variant, not the default. SK-EDIT LUTs: `sk_warm` (signature), `sk_clean` (restrained), `sk_night` (purple/investigative).

## 8. Sound

| Metric | Value | Tag |
|---|---|---|
| Integrated loudness | **−12.5 LUFS** median (−14.5 … −11.0) | [M] |
| True peak | ≈ 0 dBTP (hot, limited) | [M] |
| Loudness range | **≈ 2 LU** (heavily compressed voice) | [M] |
| Silences > 250 ms below −40 dB | **0** in 20/20 videos (no dead air) | [M] |
| RMS spread p90–p10 | ≈ 18 dB (continuous bed under speech pauses) | [M] |
| High-frequency transients (SFX-like) aligned to visual events | at chance (32 % vs 32 %) | [M] |

- The voice is close-miked, compressed and present, and sits on top of everything. [M]+[V]
- A bed or room tone always fills the pauses. A low music bed under the voice is likely [A]; the trending-track videos
  ride the track at full level as music-led montages [M].
- SFX (pops, whooshes) are **not systematically locked to every cut** in this sample; use them as accents
  on reveals and graphics, not on every edit. [M]

## 9. Story patterns (from on-screen text and structure)

1. **Question/statement hook in 0–2 s**, on screen as text: "Scared or happy?", "Mistakes that kill views",
   "The real reason MrBeast zooms", "Lowest car in the world — dare to ride?". [V]
2. **Numbered body:** "1. … 2. … 3. …", each point with a visual proof (B-roll, screen recording, sticker). [V]
3. **Show, don't tell:** every claim gets a cutaway within ~1 s (talk about lighting → light-stand card appears). [V]
4. **Ending:** CTA caption ("Follow!", "Comment 'xx'", "Telegram …"), a meme or punchline insert, or a callback joke. No outro card, no fade to black. [V]
5. Personal stakes and humour (client asked for 14 revisions, car costs too much fuel). [V]

## 10. Provenance (do not re-download)

20 videos from one public TikTok profile, analysed 2026-11-28, IDs: 7597411156596100359, 7600009906749508872,
7621894610196909320, 7625242882533903624, 7635881230050839815, 7636396589224906002, 7637482830762691858,
7639361936227912967, 7641943660543659271, 7642992422368070919, 7643814213948869895, 7647519396998548744,
7657167636698025223, 7657909165691636999, 7667921354624191752, 7675707208692174087, 7676090664274119944,
7676438941213527304, 7677139980665277703, 7713091367769099527.

Per-video measurements (views · dur s · hard cuts · events/s · first event s · LUFS · warmth):

| id (suffix) | views | dur | cuts | ev/s | first | LUFS | R−B |
|---|---|---|---|---|---|---|---|
| …2691858 | 370.9k | 13.7 | 4 | 1.75 | 0.07 | −11.7 | 25 |
| …7912967 | 197.4k | 20.5 | 4 | 0.83 | 0.53 | −11.1 | 14 |
| …8025223 | 154.4k | 26.3 | 6 | 1.63 | 0.17 | −11.9 | 19 |
| …2174087 | 123.5k | 13.3 | 6 | 0.90 | 1.30 | −10.8 | 24 |
| …4906002 | 81.8k | 33.4 | 18 | 1.05 | 0.43 | −12.5 | 17 |
| …3659271 | 61.6k | 30.8 | 11 | 1.20 | 0.53 | −11.0 | 19 |
| …6909320 | 43.7k | 19.6 | 5 | 1.94 | 0.07 | −13.4 | 33 |
| …6100359 | 30.4k | 23.6 | 12 | 2.33 | 0.17 | −11.0 | −24 |
| …5277703 | 22.5k | 13.3 | 5 | 1.35 | 1.00 | −11.1 | 36 |
| …0839815 | 21.0k | 21.6 | 1 | 1.58 | 0.67 | −14.5 | 15 |
| …3903624 | 19.7k | 10.1 | 6 | 2.47 | 0.63 | −12.6 | 32 |
| …9508872 | 15.1k | 12.3 | 6 | 1.38 | 0.13 | −19.9 | 17 |
| …3527304 | 7.6k | 18.7 | 10 | 1.87 | 0.57 | −11.3 | 29 |
| …1636999 | 5.7k | 14.4 | 5 | 2.01 | 0.33 | −12.6 | 33 |
| …9099527 | 5.5k | 24.9 | 6 | 2.29 | 1.23 | −13.8 | 17 |
| …8548744 | 3.5k | 11.9 | 6 | 1.76 | 0.03 | −14.4 | 34 |
| …4191752 | 2.8k | 28.8 | 8 | 0.83 | 0.07 | −14.8 | 9 |
| …8070919 | 2.5k | 8.6 | 0 | 0.81 | 1.07 | −13.9 | 17 |
| …8869895 | 1.9k | 8.5 | 0 | 3.88 | 0.07 | −13.6 | 17 |
| …4119944 | 1.3k | 12.8 | 0 | 1.17 | 0.07 | −11.8 | 18 |

Method: OpenCV histogram + pixel-difference cut detection; 16×16-block local-change detector for visual events;
Lucas-Kanade + partial-affine global motion for zoom; CIELAB/HSV colour means; FFmpeg ebur128/silencedetect;
librosa onset strength + autocorrelation tempo; contact sheets at 2 fps reviewed by eye.
