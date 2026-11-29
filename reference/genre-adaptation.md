# Genre adaptation — choose techniques by content, not by habit

SK-EDIT has one identity (heavy clean type, warm/contrasty colour, pop-style motion, voice-first sound, "show every
noun"). The **intensity** of each technique is set per genre. Machine-readable values: `assets/style_tokens.json → genre_profiles`.

## Decision procedure
1. **Classify** the piece by its purpose: inform, persuade, sell, entertain, or document. Note the platform and aspect ratio.
2. **Pick the genre profile** (table below). If a piece spans two, take the *calmer* profile for pacing and the *louder* one for the hook.
3. **Check the credibility budget.** The more the content depends on trust (news, investigative, medical, finance, grief), the fewer
   effects you use: no memes, no red X on people, no comedic SFX, no fake urgency.
4. **Check the source material.** Single static take → you need punch-ins and overlays. Rich B-roll → cut more, decorate less.
   Interviews → protect the speaker's pauses.
5. Run `qc.py --genre <profile>` and look at the sheet.

## Matrix

| Genre (profile) | Event interval | Captions | Punch-ins | Layouts | Graphics | SFX | Grade | LUFS | Hook style | Hard NOs |
|---|---|---|---|---|---|---|---|---|---|---|
| **SK signature / Shorts / Reels** (`sk_signature`, `shorts_reels`) | 0.35–0.6 s | word, keyword colour | high (every 2–4 s) | A B C D E F G | arrows, stickers, cards, UI | pop/hit/whoosh | sk_warm | −13 | question/mistake/number on screen at 0 s | dead air, slow intro, logo opener |
| **Explainer** (`explainer`) | 0.45–0.8 s | chunk | medium | A B C F H | UI panels, compare, checklist, ring | pop, ding, whoosh | sk_warm | −14 | "Why does X…?" + visual | jargon without a visual |
| **Educational** (`educational`) | 0.5–1.0 s | chunk | medium | A B C F H | diagrams, bars, numbered steps | light | sk_clean | −14 | learning promise "In 60 s you'll…" | meme overload, unexplained numbers |
| **Advertisement** (`advertisement`) | 0.3–0.55 s | word | high | A B D E G | product cards, price/counter, CTA | hit, riser, whoosh | sk_warm | −12 | problem → product in ≤2 s | unverifiable claims, fake UI/reviews |
| **Product showcase** (`product_showcase`) | 0.4–0.8 s | chunk | medium (macro push-ins) | B C D G H | spec callouts, arrows, compare | whoosh, click | sk_clean | −13 | result/hero shot first | cluttered frame over the product |
| **Business / corporate** (`business`) | 0.6–1.2 s | chunk/line | low | A C F H | bars, counters, lower thirds | minimal | sk_clean | −14 | outcome/number | stickers, memes, red X |
| **Interview** (`interview`) | 0.8–1.6 s | line | low (cut-in only between answers) | A C F H | lower third, pull-quote titlecard | none–minimal | sk_clean | −14 | strongest quote cold open | cutting mid-thought, comic SFX |
| **News** (`news`) | 0.8–1.5 s | line | minimal | A B C H | lower thirds, maps, source labels, dates | none | sk_clean | −14 | the fact + why it matters | colour emphasis that editorialises, music under facts |
| **Documentary** (`documentary`) | 1–3 s (scene-driven) | line | minimal (slow push only) | A B H | titlecards, archival labels, slow Ken Burns | designed ambience | sk_clean | −16 | cold open on the strongest image | flashes, pops, word captions |
| **Investigative** (`investigative`) | 0.8–2 s | line | low | A B C F H | document zooms, circles, timelines, redaction bars | low drones, ticks | sk_night | −15 | the question + evidence frame | dramatising unproven claims |
| **Cinematic storytelling** (`cinematic`) | 1.5–4 s | none or line | none | H | titlecards only | designed, music-led | sk_clean | −16 | image + sound, no text | captions over faces, UI graphics |

## Per-genre specifics

**Shorts/Reels (incl. Facebook Reels, YouTube Shorts, TikTok):** 9:16, 1080×1920, ≤60 s (sweet spot 15–35 s). Make it loop-friendly.
Facebook Reels viewers watch more with sound off, so captions are mandatory. YouTube Shorts tolerates 0.5–0.8 s pacing
for educational topics.

**Explainers:** one concept per chapter. Use layout F (UI panel) for processes, compare (A→B), checklist for steps, and a ring/counter
for percentages. Re-hook every 30 s.

**Educational:** pace for comprehension. Hold diagrams ≥2 s, and longer if they have more than 3 labels. Use one colour code consistently
(yellow = key term, red = misconception).

**Ads:** structure is Hook (problem) 0–2 s → product reveal 2–5 s → 3 proof beats → offer + CTA (last 3 s, logo ≤1 s).
Put the brand in the first 3 s. Legal/claims text stays on screen ≥ reading time. Follow platform ad specs.

**Product showcase:** hero shot first with a macro slow push (`--push 0.03`). Spec callouts use an arrow plus a 2-word label.
Prefer B/C layouts so the product stays clear of captions.

**Business:** credibility over hype. Use counters/bars for KPIs and lower thirds for speakers. Punch-ins only on cuts.
`sk_clean` grade, brand colours may replace the purple accent (`--accent-color`).

**Interviews:** cut between answers, not inside them. Keep natural pauses ≤0.6 s and remove only fillers. Use J-/L-cuts for B-roll.
Use a lower third on first appearance (name + role). Use a pull quote (titlecard) for the strongest line.

**News:** source on screen (lower third "Source: …"), date on screen for time-sensitive claims. Neutral colour on captions:
only yellow, for numbers. No reaction stickers, no comedic SFX, no music under facts.

**Documentary:** scene-driven rhythm. Let shots play, with slow pushes (≤1.5 %/s) on stills/archive. Titlecards between acts.
Ambient sound design (room tone, location sound) carries continuity. Line captions/subtitles only.

**Investigative:** an evidence-first visual language. Document zooms with a red circle, timelines (bars/checklist style),
and redaction for private info. Use the `sk_night` mood. Label every allegation as an allegation and every source as a source.

**Cinematic:** drop the SK short-form toolkit except grade, type and sound discipline. Use 2.39:1 letterbox (pad) only for horizontal
deliveries. Let music and sound design lead. No captions burnt in (deliver an SRT) unless the user asks.

## Horizontal & square deliveries
- 16:9 (1920×1080): captions 0.75× size at 80 % height, PiP cards in the top-right, split screen becomes left/right
  (hand-build with `hstack`), and the bottom 10 % is safe.
- 1:1 (1080×1080): captions at 70 %, cards in the top band.
- One master, several cuts: edit the 16:9 master with "centre-safe" framing, then reframe with `conform --mode fill --focus-y`.
