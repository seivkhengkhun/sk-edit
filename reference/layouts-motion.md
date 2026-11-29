# Layouts, transitions & motion graphics

Canvas 1080×1920 unless stated. Percentages are of frame height (y) or width (x).

## Zone map (vertical)
```
 0–8 %    platform status bar / top UI      → keep empty
 8–30 %   TOP BAND: hook title, PiP cards, UI panel heading, logo badges
30–50 %   FACE ZONE: eyes ~32 %; arrows/stickers may point into it, never cover the eyes
50 %      SPLIT SEAM caption line (layout B)
55–65 %   CAPTION LINE for talking head (60 % default) — on the chest, below the chin
56–66 %   lower third in VERTICAL (mograph default y=58 %); captions then use --mode line (74 %)
65–80 %   line captions (74 %) / secondary caption / sticker zone; horizontal lower third 66 % (captions 86 %)
80–100 %  platform caption + buttons                → keep empty (measured: lowest text density in refs)
right 12% like/comment rail                         → no text
```
**One owner per zone at any moment.** If PiP cards occupy the top band, the hook title must be gone (end it
≥0.1 s before the cards pop) or move into the caption line. QC cannot see overlaps, so check the contact sheet.

## Layouts

| ID | Name | Build | Use when |
|---|---|---|---|
| A | Talking head | `conform` → `zoom` (punch-ins) → captions `--pos th` | default; opinions, transitions between points |
| B | 50/50 split | `split TOP BOTTOM --ratio 0.5 [--feather 80]` → captions `--zones "t0-t1:seam"` | the subject talks *about* footage: reactions, before/after, product + presenter |
| C | PiP cards | `pip BASE CARD --slot tl/tl2/tr --w 0.40` (cards 16:9, rounded, pop) | quick visual proof of a noun ("lighting", "camera", "phone app"); 1–2 cards, hold 1–3 s |
| D | Cutout sticker | needs a matte (CapCut "Remove background", rembg, RVM, Runway). Composite the subject over B-roll with an 8–12 px white outline | presenter "inside" the location/footage; meme energy |
| E | Text behind subject | needs a matte: bg → giant text (ASS/mograph) → subject matte on top | hook numbers, single power words; ≤1.5 s per word |
| F | UI panel + presenter | `mograph.py <kind> --panel --opaque --size 1080x960 -o top.mp4` → `split top.mp4 talk.mp4 --feather 60` (presenter keeps the bottom half) → captions on the seam | tutorials, AI/tech, stats, processes |
| G | Full B-roll + title box | B-roll/screen recording full frame; `captions.py --title "…" --title-style box` for the whole video | vlogs, screen tutorials, on-location |
| H | Cinematic full frame + lower third | full-frame B-roll, `mograph.py lowerthird`, line captions | documentary, news, interview, investigative |

Rotation guidance (signature/short-form): switch layout every 1.5–4 s. Do not hold layout A for more than ~4 s
without a punch-in or overlay. Never stay in B, C or F longer than the subject needs to talk about what's shown.

## Punch-ins (framing rhythm)
- On a jump cut, alternate between **1.00** (MCU) and **1.12–1.25** (CU). Use the bigger scale on emphasis words and jokes.
- Focus point: `--focus-y 0.35–0.40` keeps the eyes in the upper third after scaling.
- Continuous "MrBeast push": `--push 0.025` (≈ +2.5 %/s) or keys cycling 1.00→1.05 every 2–3 s. Use it in long
  single takes with no other events available.
- Never punch in on source below 1.25× the output resolution. If the footage is 1080p for a 1080-wide canvas, cap the zoom at 1.18.

## Transitions (accent budget: ≤ 1 per 8 s)
| Transition | Command | Meaning |
|---|---|---|
| Hard cut | `concat` | default — 95 % of edits |
| White flash (0.22 s) | `flash --at T` | section change, reveal, "1 → 2" point switch |
| Fade-through-white | `xfade --type fadewhite --dur 0.2` | softer version of the flash |
| Zoom-in | `xfade --type zoomin --dur 0.25` | pushing "into" the next idea |
| Slide-up / whip | `xfade --type slideup`/`smoothleft --dur 0.2` | list item to list item, B-roll montage |
| Shrink-to-window | `still`/mograph scale-down to a card on black (manual) | "but wait…" step-back moment |
| Burn / light leak | licensed overlay clip + `overlay` (screen-like) | big reveal; at most once per video |
Pair accent transitions with `whoosh`/`flash` SFX at −12 dB.

## Motion-graphics language
- **Appear:** scale pop 0.6→1.06→1.0 in 140–160 ms (back-out easing). **Disappear:** cut, or 80 ms scale-down. No slow fades.
- **Build:** elements stagger 80–120 ms apart; counters ease out and land with a tiny bounce.
- **Colour:** white type, dark panels #0B0B12 at 90 % opacity, purple accent #8B5CF6 with glow #A78BFA,
  red #FF2A2A for arrows/circles/X, yellow #FFD400 for emphasis text.
- **Shapes:** rounded corners (8 % of the short side), thin 1 px white 10 % strokes on panels, soft glows (blur 16–22 px).
- Library (`scripts/mograph.py`): ring, counter, bars, checklist, compare (A→B tiles), lowerthird, titlecard, panel.
- Annotations (`assets/overlays`): arrow_red, circle_red, x_red, check_green. Hold 1–2 s and point at the thing being said.
- Stickers/emoji/memes: only assets you own or have licensed. Pop in with `sticker`, sized 18–30 % of width.

## Matte-dependent effects (D, E)
SK-EDIT has no built-in segmentation model. Options, best first: CapCut "Remove background" export (ProRes 4444 / PNG
sequence) → `rembg` (pip, needs model download) → Robust Video Matting → green screen + `chromakey`. Then:
- **White sticker outline:** dilate the alpha 10 px (`alphaextract,dilation` or in PIL) and fill white under the subject.
- **Text behind:** composite order = background → text → subject (matte).
If no matte is possible, substitute layout B or C and say so in the edit plan.
