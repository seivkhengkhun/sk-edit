# Tested scenarios (worked examples)

Five productions were planned with this skill and rendered end-to-end with its own scripts
(conform → grade → trim → zoom → layouts/overlays → concat → flash → captions → mix → QC). Sources were synthetic
stand-ins (a silhouette presenter with a syllable-rate voice, generated B-roll, a document still, a product still, a synth bed),
so the **tooling, timing and layout logic** are verified. Real-footage aesthetics still need your eye on the contact sheet.
Use these as templates: copy the closest plan and adapt it.

## Results (final run)
| Scenario | Profile | Canvas | Dur | Captions | Events/s | LUFS | QC |
|---|---|---|---|---|---|---|---|
| 01 Khmer Shorts: 3 mistakes | sk_signature | 1080×1920 | 19.9 s | word, Kantumruy Pro, 2.08/s | 2.27 | −13.1 | 0 FAIL / 0 WARN |
| 02 Phone-case ad | advertisement | 1080×1920 | 15.0 s | word, 1.41/s | 1.80 | −12.1 | 0 / 0 |
| 03 AI-captions explainer | explainer | 1080×1920 | 28.1 s | chunk, 1.00/s | 1.46 | −14.1 | 0 / 0 (after re-plan) |
| 04 Founder interview | interview | 1080×1920 | 20.0 s | line, sentence/comma split | 0.40 | −14.1 | 0 FAIL / 1 WARN* |
| 05 Leaked-memo investigation | investigative | 1920×1080 | 22.1 s | line @86 % | 0.50 | −15.1 | 0 / 0 (after re-plan) |

\* Median event interval 2.8 s vs the 0.8–1.6 s interview target. The synthetic presenter is motionless and the
flat silhouette hides the cut-in from the pixel detector; real interview footage adds gesture motion and B-roll.
Accepted, documented, not hidden.

## Weaknesses found by testing — and fixed in the skill
| Found | Fix now in the skill |
|---|---|
| Captions too small (64 px) vs reference glyphs (~85–100 px) | sizes 96 px Khmer / 110 px Latin, 7 px stroke (`style_tokens.json`) |
| Word mode flashed "in"/"the" for 0.15 s | word mode merges tokens until ≥0.32 s, ≤14 chars |
| `!word!` markup collided with real "!"; multi-word highlights broke per word | markup `*yellow*` `~red~` `^purple^`, auto-propagated per token |
| Caption stayed at 60 % on split/panel layouts (covered the presenter) | `captions.py --zones "t0-t1:seam"`; groups never straddle a zone boundary |
| Long hook titles ran off-frame | measured-width fit: balanced 2-line wrap, then auto-shrink |
| Hook colour reset to white after an emphasis word | bare `\c` reset → returns to the style colour |
| Lower third collided with line captions | lower third defaults: 58 % vertical / 66 % horizontal; line captions 74 % / 86 % |
| Line captions merged sentence ends ("…in three Now we…") and orphaned words | line mode breaks on sentence punctuation; two balanced lines, ≤42 chars vertical |
| Line captions held 4–5 s (static stretch FAIL); a naive time cap orphaned "records." | split at a comma after 2 s; anything >4.2 s splits at the word nearest its time midpoint |
| PiP cards covered the hook title | "one owner per zone" rule (layouts-motion.md) |
| Split layout ended when the top B-roll ran out | top input loops for the talking-head duration |
| Pixel event detector under-counted caption swaps | `qc.py --ass cap.ass` merges exact caption times; pixel detector kept at reference calibration |
| QC too strict vs the creator's own videos (text at frame 0; handheld holds) | graded hook check (PASS/WARN/FAIL), static check tolerant of moving shots |
| Explainer: 6–7 s UI-panel beats went static (FAIL 2.15 s) | plan rule: panel ≤3.5 s, then cut back to the presenter with a punch-in (see 03) |
| Investigative: 6 s static presenter hold (FAIL) | cut-in + evidence callback cutaway (see 05) |
| Mograph labels too small for phones | headings 66 px, list items 74 px, bigger compare tiles |
| Grade was applied after overlays in the first pipeline draft | pipeline grades camera clips right after conform, never graphics |

## The five plans
### 01_km_shorts_tips — profile `sk_signature` (vertical)
**Brief:** Khmer TikTok/Reels: 3 editing mistakes that kill views. Single talking-head take + generic B-roll.  
**Hook:** mistake — "កំហុស ~៣~ ដែលធ្វើឲ្យ Views តិច" (0–2.4 s)  
**Grade:** sk_warm @ 0.6 · **Captions:** word · **Audio:** bed -22 dB ducked, -13 LUFS, 6 manual SFX

| # | time | layout | on-screen / effect | why |
|---|---|---|---|---|
| S1 | 0.0–2.4 | A | x_red 1.3–2.3s; zoom 0:1.2,1.2:1.0 | Hook on frame 0: hook title + punch-in jump at 1.2 s + red X = 'mistake' framing within 1.3 s |
| S2 | 2.4–5.4 | B | split top=br1 | Split: the viewer sees the 'slow intro' footage while the host explains; caption on the seam |
| S3 | 5.4–8.0 | C | PiP tl 0.25–2.5s; PiP tl2 0.9–2.5s; zoom 0:1.0,1.3:1.15 | Two PiP cards stack left->right as 'result' examples; punch-in on the payoff phrase |
| S4 | 8.0–11.0 | F | split top=mograph bars | Dark UI panel: retention bars drop -> visual proof of 'bored viewers' |
| S5 | 11.0–14.5 | A | arrow_red 0.4–2.0s; zoom 0:1.0,1.6:1.22 | Flash marks the new point; arrow points at the caption line itself (meta joke on 'small text'); punch-in |
| S6 | 14.5–17.3 | G | full B-roll (voice continues) | Full B-roll while the fix is described; captions carry the message |
| S7 | 17.3–19.8 | A | zoom 0:1.22,1.0:1.0 | CTA while talking, punch-out; no outro card |

### 02_ad_product — profile `advertisement` (vertical)
**Brief:** 15 s paid social ad for a phone case. Presenter + product stills. CTA at end.  
**Hook:** problem — "DROPPED IT AGAIN?" (0–1.6 s)  
**Grade:** sk_warm @ 0.7 · **Captions:** word · **Audio:** bed -18 dB ducked, -12 LUFS, 5 manual SFX

| # | time | layout | on-screen / effect | why |
|---|---|---|---|---|
| S1 | 0.0–1.8 | A | zoom 0:1.25,0.9:1.0 | Problem in the first 2 s with a punch-out; hook title names the pain |
| S2 | 1.8–5.0 | B | split top=prod | Reveal: product on top half, presenter reacting below; riser lands on reveal |
| S3 | 5.0–8.5 | F | split top=mograph counter | Counter 0->3 m as quantified proof; F layout keeps face visible |
| S4 | 8.5–11.5 | C | PiP tr 0.2–2.9s; check_green 1.2–2.9s; zoom 0:1.0,1.5:1.15 | Feature card + check = benefit confirmation |
| S5 | 11.5–15.0 | A | zoom 0:1.2 | Offer and CTA on screen for >= reading time; tight framing |

### 03_explainer — profile `explainer` (vertical)
**Brief:** 28 s explainer: how AI captioning works in 3 steps. Presenter + UI motion graphics.  
**Hook:** curiosity — "HOW AI WRITES YOUR CAPTIONS" (0–2.5 s)  
**Grade:** sk_warm @ 0.6 · **Captions:** chunk · **Audio:** bed -22 dB ducked, -14 LUFS, 5 manual SFX

| # | time | layout | on-screen / effect | why |
|---|---|---|---|---|
| S1 | 0.0–3.0 | A | zoom 0:1.15,1.5:1.0 | Curiosity + concrete number |
| S2 | 3.0–6.2 | F | split top=mograph ring | Ring = processing; F beat kept to 3.2 s after QC flagged a 2.15 s static stretch |
| S3 | 6.2–9.0 | A | check_green 1.3–2.7s; zoom 0:1.0,1.2:1.15 | Back to face with punch-in: the claim lands on the presenter |
| S4 | 9.0–12.0 | F | split top=mograph compare | A->B tiles: transcript -> editor data flow |
| S5 | 12.0–15.0 | A | zoom 0:1.15,1.5:1.0 | Punch-in on the payoff |
| S6 | 15.0–18.6 | F | split top=mograph checklist | Checklist = human review |
| S7 | 18.6–22.0 | A | x_red 0.4–1.6s; zoom 0:1.0,1.4:1.18 | Red = the warning; punch-in |
| S8 | 22.0–25.5 | C | PiP tc 0.2–3.3s; zoom 0:1.0,1.2:1.15 | Result card centred: the finished output |
| S9 | 25.5–28.0 | A | zoom 0:1.18 | Save-CTA suits educational content |

### 04_interview — profile `interview` (vertical)
**Brief:** Vertical cut-down of a business interview: guest answers one question; keep credibility.  
**Grade:** sk_clean @ 1.0 · **Captions:** line · **Audio:** voice only, -14 LUFS, 0 manual SFX

| # | time | layout | on-screen / effect | why |
|---|---|---|---|---|
| S1 | 0.0–5.0 | A | mograph lowerthird | Strongest line first; lower third on first appearance |
| S2 | 5.0–11.0 | A | zoom 0:1.0,3.2:1.12 | Cut-in (1.0 -> 1.12) placed on the sentence boundary between the two thoughts, never mid-sentence |
| S3 | 11.0–16.0 | H | full B-roll (voice continues) | B-roll covers the line without interrupting the voice (L-cut style) |
| S4 | 16.0–20.0 | A | zoom 0:1.12,2.0:1.0 | Conclusion: punch-out lands on "feature, not a bug"; no comedic SFX |

### 05_investigative — profile `investigative` (horizontal)
**Brief:** 16:9 investigative documentary segment: a leaked memo. Evidence-first visual language.  
**Grade:** sk_night @ 0.8 · **Captions:** line · **Audio:** bed -20 dB ducked, -15 LUFS, 2 manual SFX

| # | time | layout | on-screen / effect | why |
|---|---|---|---|---|
| S1 | 0.0–4.0 | H | full B-roll (voice continues); mograph titlecard | Open on the evidence itself; titlecard names the story |
| S2 | 4.0–10.0 | H | full B-roll (voice continues); circle_red 1.5–5.8s | Ken Burns push on the document (still --kenburns in); red circle isolates the key line; 'allegedly' in narration |
| S3 | 10.0–16.0 | H | full B-roll (voice continues); mograph lowerthird | Right-of-reply documented on screen with date |
| S4 | 16.0–19.0 | A | zoom 0:1.0,1.5:1.1 | Presenter for the forward-looking line; one cut-in instead of a 6 s static hold (QC fix) |
| S5 | 19.0–22.0 | H | full B-roll (voice continues); circle_red 0.3–2.8s | Callback to the evidence on the tease line; replaces the static hold |
