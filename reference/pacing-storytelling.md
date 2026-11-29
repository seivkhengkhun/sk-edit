# Pacing & storytelling frameworks

## Core law: edit to the voice, decorate to the clock
1. **Cut on speech.** Hard cuts go at phrase/syllable onsets (87 % of reference cuts sit on an audio onset).
   Remove breaths, "uh", restarts and any pause over ~150 ms. Zero dead air.
2. **Decorate to the clock.** Lay a visual event every **0.35–0.6 s** (genre-adjusted; see `style_tokens.json`):
   a caption swap, card pop, sticker, zoom jump or cut. Never more than **1.2 s** without one in signature/short-form,
   unless the shot itself moves (handheld, action B-roll).
3. **Music beats are optional.** Reference cuts are not beat-locked. Lock to the beat only in music-led montages
   (product reels, car/lifestyle cuts with no voice).

## The event budget (how to fill the clock)
For every ~2.5 s of talking head, spend roughly:
- 4–6 caption swaps (automatic from `captions.py --mode word`)
- 1 framing change (punch-in or punch-out on a cut, ±12–25 %)
- 1 illustrative element (PiP card, sticker, arrow, B-roll cut, motion graphic)
If a stretch has nothing to show, use a punch-in plus a highlighted keyword. Do not invent unrelated B-roll.

## Hook system (0–3 s)
The first frame must already carry the hook: text on screen at t=0, the subject mid-sentence, and the first change
before 0.4–1.0 s. Choose one hook type:

| Hook | Formula | Visual treatment |
|---|---|---|
| Curiosity question | "Scared or happy?" / "Why does X …?" | Hook title (yellow, top) + face CU + punch-in on the keyword |
| Mistake / warning | "Stop doing X" / "3 mistakes that …" | Red X sticker or red keyword, number in yellow |
| Bold claim / number | "70k views from one change" | Counter mograph or giant text behind subject (layout E) |
| Visual pattern-interrupt | prop, odd object, blurred face with "?", extreme low/close angle | Starts on the visual, caption names it |
| Result first | show the finished thing, then "here's how" | Before/after split (layout B), flash into the explanation |
| Relatable stakes | "Client asked for 14 revisions 😥" | Persistent title box (layout G) + reaction CU |

Hook rules: one idea, under 8 words, readable in 1.5 s, and the promise must be paid off in the body.

## Structures by length

### 8–15 s — single-point short
`0–1.5 hook → 1.5–10 one proof/demo → last 1–2 s punch/CTA`
One layout switch at least (A→C or A→B). Loop-friendly ending (last line leads back to the first frame).

### 15–35 s — numbered tips (the reference's main format)
```
0.0–2.5   HOOK (question/mistake) + title
2.5–4     context: "most people …" (1 line)
4–N       POINT 1 / POINT 2 / POINT 3 — each 4–8 s:
            label caption "1. <name>" (yellow) → claim → visual proof within 1 s → micro-payoff
N–end     CTA (Follow / Comment "keyword" / link) or punchline meme insert; no outro card
```

### 30–60 s — story / vlog
`Hook (stakes) → setup → complication → turn → payoff → CTA`. Persistent title box (layout G) if the hook question
should stay visible. B-roll carries the action; return to face for opinions.

### 60–180 s — explainer / mini-doc (Shorts → YouTube)
Chapters of 20–40 s, each with its own mini-hook. Pace relaxes to 0.5–1.0 s per event. Insert a "re-hook" every
~30 s: a question, a counter, or a surprising visual.

### Horizontal long-form (documentary, interview, investigative)
Follow the genre profile in `genre-adaptation.md`. Scene length is driven by information, not by the clock. Keep
the SK identity only in typography, colour, lower thirds and the motion-graphics language.

## Building the timeline from a script/transcript
1. Get word timings (Whisper/faster-whisper word timestamps, CapCut auto-captions export, or an SRT).
2. Cut the transcript: delete fillers and repeats, mark the hook line, number the points.
3. Mark every **noun that can be shown**. That is your B-roll and overlay list.
4. Mark **1 emphasis word per sentence**: highlighted caption plus optional punch-in or pop SFX.
5. Assign layouts per beat (see `layouts-motion.md` → choosing a layout).
6. Fill gaps with the event budget. Run `qc.py`, look at the contact sheet, fix, repeat.

## Endings
- **CTA caption** ("Follow!", "Comment 'GUIDE'", "Part 2?") during the last 1–2 s, still talking.
- **Punchline insert:** a 1–3 s meme/reaction or callback clip (only footage you have rights to).
- **Loop:** the last sentence flows into the first (e.g. ends on "…and that's why" → video restarts on the hook).
- Never: fade to black, logo sting longer than 1 s, "thanks for watching".
