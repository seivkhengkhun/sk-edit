# Typography & captions

## Fonts (bundled, OFL — `assets/fonts/`)
| Role | Khmer / mixed text | Latin-only text |
|---|---|---|
| Captions | **Kantumruy Pro Bold** | **Montserrat Black** |
| Hook / title | Noto Sans Khmer Black | Montserrat Black (Black Italic for sporty hooks) |
| UI / mograph | Kantumruy Pro Bold | Montserrat Black |
Other scripts (Thai, Arabic, CJK, Devanagari…): use the matching Noto Sans *Black/Bold* family and pass `--font`.
Libass shapes complex scripts. Pillow (mograph) needs raqm for Khmer and other complex scripts; the script warns if raqm is missing.
Burn-in always uses `fontsdir=<skill>/assets/fonts` (done by `sk_fx.py burn`).

## Caption styles (from `captions.py`)
| Style | Look | Default size @1080 w | Position |
|---|---|---|---|
| SK_Cap (word/chunk) | white, 7 px black outline, 4 px shadow, scale-pop | 96 px Khmer / 110 px Latin | 60 % (th), 50 % (seam) |
| SK_Line (line) | same palette, 80 ms fade, 2-line balanced wrap | ≈ 75–86 px | 74 % |
| SK_Hook | yellow, heavy, pop | 118 px | 12 % |
| SK_TitleBox | black text in white rounded box (TikTok-native) | ≈ 69 px | 12 % |

## Rules
1. **1–4 words per caption** for short-form (`--mode word` merges tokens until each caption lasts ≥0.32 s, ≤14 chars).
   `--mode chunk` (2–4 words, breaks on punctuation) for explainers. `--mode line` for news/doc/interview.
2. **One emphasis per sentence.** Markup: `*yellow*` = key idea / number / list label, `~red~` = warning, mistake,
   negative, `^purple^` = brand/tech accent. Never colour more than ~25 % of the words.
3. **Position follows the layout:** `--zones "t0-t1:seam;…"` puts captions on the 50 % seam during split (B) and UI-panel (F)
   segments, 60 % (`th`) elsewhere. Captions never straddle a zone boundary (groups break there).
4. Numbered points get their own caption: `*1.* Hook`, `*2.* Sound effect`.
5. Quotes and inner voice in quotation marks as a standalone caption.
6. Hook title lives 0–2.5 s (or the whole video in vlog/layout G). Max 6 words on screen at once.
7. Keep Khmer words intact: break only at spaces or U+200B. Mixed Khmer + English in one caption is fine and on-style.
8. Line captions: one sentence, max 2 lines, ≤ ~4 s on screen (long sentences split at a comma). Captions must match the audio exactly (wording and timing ±80 ms). Fix ASR errors, don't paraphrase.
9. Avoid the bottom 20 % and right 12 %. On B-roll with busy texture, keep the outline: the 7 px outline plus shadow already carries legibility, so no box is needed.
10. Spelling check pass on every caption before export. Khmer: check subscript consonants render (look at the sheet).

## Commands
```bash
# signature word-by-word, Khmer, talking head, with hook title for 2.5 s and SFX cue export
python3 scripts/captions.py --words words.json --mode word --pos th \
  --title "កំហុស ~៣~ ដែលធ្វើឲ្យ Views តិច" --title-style hook --title-end 2.5 \
  -o captions.ass --cues cues.json
# documentary lines from an SRT
python3 scripts/captions.py --srt interview.srt --mode line -o subs.ass
# plain script with no timings (evenly weighted) - only for drafts; real timings beat estimates
python3 scripts/captions.py --text "..." --start 0 --end 12.5 --mode chunk -o draft.ass
python3 scripts/sk_fx.py burn graded.mp4 captions.ass captioned.mp4
```
Word timings: `faster-whisper` with `word_timestamps=True` and the JSON written out, or any `[{text,start,end}]` list.
For Khmer ASR, a Khmer-capable STT (e.g. a KiriTTS-style service if the user has one connected) beats Whisper.
Always proofread the result.
