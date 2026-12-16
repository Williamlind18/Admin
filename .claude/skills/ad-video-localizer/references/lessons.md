# Lessons learned and troubleshooting

## Environment (Claude Code cloud sandbox)
- **ffmpeg:** comes from the `imageio-ffmpeg` wheel (PyPI works). It has **no `drawtext` filter**, so
  all on-screen text goes through ASS subtitles (the `ass` filter, libass) with `fontsdir`.
  Tempo changes use `atempo`. `rubberband` is also installed, but don't use it for voice (see Audio).
- **Reachable:** PyPI, Ubuntu apt (archive.ubuntu.com), Google Fonts, the session's GitHub repo and its
  releases, storage.googleapis.com (ElevenLabs downloads).
- **Blocked:** Hugging Face, OpenAI model CDN, download.pytorch.org, Dropbox, Google Drive,
  WeTransfer, most shop domains, and api.elevenlabs.io unless the user allows it.
- There is no speech recognition, and you cannot listen to audio. Everything about timing comes from
  signal analysis plus the known text. Say so honestly and ask the user to check the result.

## Audio
- **rubberband sounds robotic; atempo does not** (another session, Maskinrent video 2 with eleven_v3).
  The opening 9 s were unstretched and the rest sped up 5-8.5 % with rubberband. The user said: "perfect
  for 9 seconds, then it went back to the robotic sound". The same take with `atempo` sounded "so much
  better", so `build_voiceover.py` uses atempo by default. (Video31 used rubberband at only 0.95-1.05 and
  sounded fine, but keep atempo.)
- The connector exposes **no voice settings** (stability, seed, similarity, speed) for eleven_v3 or
  multilingual_v2. The schema only has `voice_id` and `language_code`. Consistency has to come from
  how the audio is generated: paragraph takes (v4) or one whole-script take (v3, `split_take.py`).
- A regenerated sentence is not guaranteed to be shorter, even with fewer words: a trimmed line came back
  0.3 s longer. Settle the wording before generating.
- If the original ad has music under the voice, it cannot be separated here (source-separation models
  are blocked). The output is voice-only unless the user supplies the music file. Mix it with
  `render.py --bed music.mp3 --bed-db -16`.
- The loudness target -14 LUFS (`loudnorm`) suits TikTok, Reels and Shorts.
- eleven_v3 speaks about 13 % slower than multilingual_v2, so budget for it.
- Sentence-by-sentence generation (video 2, first version) made the voice uneven: pitch per clip varied
  95-157 Hz for a ~110 Hz voice, stress and pronunciation changed, and one clip came out as a female
  voice. The user heard it as "two different people" and "a bit robotic". Paragraph takes with
  `language_code: "sv"` fixed it (pitch spread 35 Hz → 12 Hz with v3). See `references/elevenlabs.md`.
- In paragraph takes eleven_v3 reads ~8 % slower than its single sentences, and eleven_v4 ~15 % faster
  than v3. The user preferred v4 ("much more human, natural speed") but heard a slight echo; its word
  tails ring ~20 ms longer than v3's. A gate or expander in ffmpeg does not measurably help. The
  ElevenLabs Voice Isolator is made for this (~1 000 credits per minute), so offer it rather than run it.
- Do not speed a slow take up past ~1.08 to make it fit: the user hears it as robotic. Pick a faster
  model, trim the script with the user's consent, or let `plan_timeline.py --min-tempo` absorb spare
  time when the voice is shorter than the video.
- Up to about 1.08× tempo is inaudible. About 1.11× is fine for an offer or call-to-action section.
  Above about 1.13× it starts to sound rushed, so fix the script instead.

## Timing and captions
- The user dislikes long pauses. Use 0.18 s between sentences and cap pauses at 0.45 s. Anchored
  sentences get 0.3 s around them.
- Syncing the ~3 key visual moments matters more than following the original timing everywhere. Anchor
  only those.
- Long videos (~5 min) with many key visuals: `plan_timeline.py` handles 20+ anchors. Above ~150 000
  window combinations it switches to a chain search that is exact for the maximum tempo, so it no longer
  coarsens the windows. Give each anchor a window of about 1-2 s and drop anchors whose line cannot fit
  (e.g. a line pinned between two anchors only 3 s apart).
- A fast English voiceover (~20-27 characters/s) needs the Swedish script about 25 % shorter to fit the
  same cut. Merge repeated points instead of dropping beats. Speaking rates differ per voice ("Äldre man 1"
  ran at ~15.5 characters/s), so generate a few sentences first, measure them with `align_words.py`, and
  trim the rest before generating everything.
- `align_words.py` "spread" column: this is how far the three methods disagree (median, seconds).
  Values ≤ 0.3 s are normal. For sentences with ≥ 0.6 s, look at the chunk timings more carefully in
  the check frames, and mention them to the user as places to double-check.
- Place captions where the old captions were (often blurred bars around 75 % of the height, visible on
  the contact sheets), so the new text covers them. Burned-in original text elsewhere cannot be removed.
  Say so.
- Keep captions to 1-3 words, with no dangling "och / i / ett" at the end of a chunk. make_captions.py
  splits each phrase with a small search that penalises such endings and lone short words (strict 3-word limit).
  Still read the chunk list. If several chunks are clumsy, write them by hand in `WORK/chunks.txt`, one line
  per sentence with chunks separated by `|` (`12: Det bor noe | i vaskemaskinen din | akkurat nå`), and pass
  `--chunks WORK/chunks.txt`; the other sentences keep the automatic split. A colon also ends a phrase.
  The Norwegian video2 needed 37 of 73 sentences by hand (verb-subject order like "vet jeg", "grand danois").
- The .srt holds one subtitle per sentence on up to two lines of about 42 characters, split evenly (a cut
  after a comma is preferred); sentences over ~84 characters become several subtitles. The old rule
  (start a new subtitle at 42 characters) left orphans like a lone "nå." for 0.3 s.
- **Burned-in foreign text in the picture** (e.g. English labels "FILM / PROTEIN / GREASE" on a close-up):
  the user wanted it covered by **white rounded boxes with black Montserrat ExtraBold text in the target
  language**.
  - Add them as extra ASS events: a `\p1` rounded-rectangle drawing on layer 1 and the word on layer 2,
    with the same start and end.
  - Measure where the text sits over its whole lifetime, because it may move and flicker. Look at gridded
    frames every 0.2 s, and size each box to cover the full extent plus a margin.
  - End the boxes exactly at the scene cut; find it with frame differences at 30 fps.
  - Check a 0.2 s grid of the render to confirm that nothing peeks out.
  - For whole caption tracks, use `burned_captions.py` instead (see SKILL.md step 2).
- Burned-in captions (video23, white rounded boxes with black text): `burned_captions.py detect` read all
  96 captions with their times, and the script was written and timed from them. A plain white-threshold
  box detector missed every box that touched a bright background (white machines, foam). The black-text
  fallback fixed most of them. One 2 s caption still had to be added with `--manual`. Telea inpainting
  plus a feathered blur leaves a soft smudge that the new captions mostly cover.
- Voice speed differs a lot between voices: "äldre kvinna 60+ - SE" read eleven_v4 paragraph takes at
  ~16.5 characters/s (1795 characters → 108.7 s), against ~18 for the video 2 voice. Measure the first
  takes with align_words.py and trim wording before planning. Trimming 80 characters across two
  paragraphs brought the maximum tempo from ~1.14 to 1.02.

- Video31 (720x900, captions in 44 px boxes at y 0.88): `burned_captions.py detect --box-h 44` read all
  606 captions, and the remove step needed one `--manual` box. Cutting parts of the footage (an exhibition,
  the end card) is easiest on the cleaned video with ffmpeg `select='lt(n,A)+between(n,B,C)',setpts=N/30/TB`.
  Map the original line times to the cut timeline before choosing anchors.
- With a music bed the final mix is never quiet, so render.py now measures speech and pauses on the voice
  track (`--audio`) instead of the mix.
- A short exclamation ("Titta här.") came out ~100 Hz above the "Äldre man 50-60 år - SE" voice's median
  in two takes in a row, with a flat contour. A regenerated take fixed the next sentence but not that
  one. Mention such lines to the user rather than regenerating again and again.
- Video32 (Uproot vs Affresh side-by-side test, 131 s → 120 s):
  - Five short competitor-box clips and the end card were cut.
  - Fifteen label cards replaced the English graphics with Norrtvätt's offer: "REA / UPP TILL 50 % / + FRI
    FRAKT", "20 KR PER TABLETT", "30 DAGARS PENGARNA TILLBAKA", and "PASSAR ALLA TVÄTTMASKINER" over an EWG
    logo the user doesn't have.
  - Fly-in icons need a moving card (`path`), and zoom-in titles a shrinking one (`zoom`).
  - Cards back to back must not fade, or the graphic shows through for a few frames.
  - A card may start before its graphic (e.g. in sync with the spoken words), as long as it covers the
    graphic while it is visible.
  - The detector had taken a white "MONEY BACK" badge for the caption box and missed the real caption
    under it. `burned_captions.py` now finds the usual caption row first and prefers candidates on it.
- Cutting a competitor end card (video23, the last 2.4 s): re-run `plan_timeline.py` with
  `--video-duration` at the cut (find it with ffmpeg `select='gt(scene,0.25)',showinfo`), cut the clean
  video with `-frames:v`, then rebuild the voice, captions and render. Drop or widen the late anchors so
  the lost seconds spread over the last ~25 s (x1.07) instead of squeezing the call to action (x1.13).
- After `split_takes.py` replaces sentence clips, `tighten_pauses.py` would restart from the old copies
  in `sent/raw/`. split_takes.py now deletes those stale copies itself.

## Footage and content
- Look for **other brands in the footage** (packaging, websites, logos) and warn the user. Offer to cover
  those shots with the user's product image if they upload one. On Maskinrent video 2 (other session)
  the user chose to keep the competitor's box shots; on video23 and video31 they asked to cut the
  competitor's end card (and on video31 a trade-show clip).
- When the user sends a re-cut of a video you already did, run `analyze_video.py NEW --reference OLD`.
  Unchanged sections keep their timestamps, so earlier anchors can be reused.
- Rendering 1080×1920 for 110 s takes about 3.5 min on the sandbox. Tell the user it's coming.
- GitHub refuses files over 100 MB. render.py's crf 21 gave 182 MB for the 4:49 1080×1908 video2; re-encode
  the final for GitHub with `-b:v 2450k -maxrate 3600k -bufsize 4900k -c:a copy` (94.9 MB) and send the
  chat preview as usual.

## Other languages (Norwegian video2, Nov 2026)
- Norwegian: `language_code: "no"` for eleven_v4, `align_words.py --lang no` (espeak voice nb) and
  `make_captions.py --lang no` (Norwegian small words). The user's own Norwegian voices are in the
  workspace (e.g. "Norsk äldre man 55-60 år"); when the user asks for "the same gender as the Swedish
  version", pick from those with `creative_list_voices(languages=["no"], gender=...)` and name the choice.
- This voice reads story lines livelier than v3 (sentence medians 111-181 Hz around a 132 Hz voice median).
  A regenerated take of the liveliest paragraph came back with the same pitch curve and the same timbre
  (MFCC distance), so it was the delivery, not a second speaker. Compare timbre as well before regenerating
  everything over the ±15 Hz rule.

## Small burned-in captions and long videos (video40, Nov 2026)
- Measure the caption box height before `burned_captions.py detect`: video40's boxes were 34 px high on
  720×1280, and the default `--box-h 55` found only 2 216 of 11 161 frames (150 captions instead of 479).
  With `--box-h 34` every caption was found. Run detect once more on the clean video: it found three
  leftovers (captions raised inside a graphic and a single-frame caption).
- When the planner leaves a long pause before an anchor (2.3 s before the OXYGEN BLEACH title), look at
  the footage there first. A competitor-brand montage (Affresh, OxiClean) could simply be cut (1.9 s),
  which fixed the pause and removed the other brands in one go.
- For a long story (6 min) the voice was ~4 % longer than the picture in the first two minutes and the
  offer at the end. Slowing those stretches of footage by 7-8 % (repeated frames, not blended ones, which
  ghost on moving shots) and the middle by 3 % kept the voice at x0.95-1.05 with every anchor hit.

## 1:1 versions of Uproot ads (video53, B13, Nov 2026)
- Plan on the original's sentence times first (`plan_on_reference.py` on main) to see how far the Swedish is from each
  slot. Where Swedish lines are shorter, pauses grow to 0.5-1.1 s before anchors; fix it with slightly fuller wording
  that is closer to the original ("faktiskt", "samma formel", "i några dagar, och sen"), not with slower speech. Re-read
  only the paragraph takes that changed, add `isoNN.mp3` word references for the changed sentences, then plan with
  `plan_timeline.py` anchors on the key cards and `--max-gap 0.4`.
- Animated text cards (enzyme cards that slide in and flip) can be relabelled by multi-scale template matching of each
  English text block per frame, a median over ±2 frames, and a card-coloured box with black Swedish text. For flips,
  also try horizontally squeezed templates near the last position, and draw the text squeezed to the box width.
- Badges that pop in and fade or wipe out: keep the white box at the badge's fixed spot, cover only the rows the badge
  still has (wipe), or fade the box over a clean plate taken just after the badge is gone (fade).
- A data-sheet highlight is easiest by colour: fill each yellow component and write the Swedish word in a document font.

## Long 1:1 versions with moving captions (video58, B14, Nov 2026)
- `burned_captions.py detect` only searches 35-92 % of the frame height and one-line boxes. Video58's captions sat at five
  heights (y 150, 205, 270, 336, 450 and 638 on 720×900) and some were two-line boxes, so check every "no box" range it
  prints. A second pass over the empty frames on the whole height (`pick()` on 4-95 %), and `by_box` with a taller box
  height (≈1.75 × the one-line height) for two-line captions, found them all; the rest went in as `--manual` boxes.
- Put each new caption on the row where the original caption was at that moment (median box centre over the caption's
  time, nearest box within 1.5 s otherwise) by rewriting `\pos` in the .ass. Keep the main row at one steady y.
- An opening hook that shows both first sentences as one two-line box: replace it with one white box with black Swedish
  text in the same place, and start the 1-3-word captions after it.
- `plan_on_reference.py` with an extra weight on the key-visual sentences, and a slightly higher pause cap only in the stretch
  before them, kept the enzyme words within ~1 s when the Swedish was shorter than the English for 20 sentences in a row.
- Green graphics (an EWG badge, FREE tags and banner) are easy to track by colour on the source: the bbox of the green pixels,
  a median over ±2 frames, and a white box that pops in at full opacity (a half-transparent box over the graphic looks messy).
- A third-party seal we don't have (EWG VERIFIED) goes under a white box with a true claim ("SKONSAM MOT ALLA YTOR").

## Vmake + a very fast original speaker (video60, B15, Dec 2026)
- Vmake `SKM0002` on a 4:57 ad took ~2 minutes, kept fps and length, and removed captions plus most graphic words.
  Animated title words (ALPHA-AMYLASE, PROTEASE, LIPASE, ENZYME, INVENTED 1904) were only partly removed and left
  smears or letters ("P...SE"); a white box with the Swedish word over the word's whole on-screen time covers them.
  Find what Vmake touched with a per-frame diff source vs. clean outside the caption band, then check the clean video
  at 4-10 fps around each hit for leftovers and the word's real start and end.
- Chat bubbles: Vmake blanked one bubble and left the other; redraw both bubbles with Swedish typed text.
- eleven_v4 status results now include word timings. They give good sentence cuts, but can be compressed at a take's
  start (a 0.65 s sentence that really took 1.2 s), so cut with `split_takes.py`'s pause search and use the word times
  only as a check. The status call can exceed the tool output limit; it is then saved to a file you can parse.
- The English speaker read ~25 characters/s; Swedish v4 reads ~16. A 1:1 version keeps every sentence and claim but
  needs ~65 % of a literal translation's length. A 400-credit tempo test before the takes set the target length.
- `plan_on_reference.py` with `--tmax 1.08` put half the sentences at 1.08; capping at 1.05 with key-visual weights
  cost only 0.14 s of mean offset.

## Whispered hook and LaMa without Vmake (video65, B16, Dec 2026)
- A whispered opening: give the whispered sentences their own short take with `[whispers]` at the start (eleven_v4 tag);
  the voiced share of active frames dropped from ~0.45 to ~0.22, so it really whispers. The normal takes follow as usual.
- One `[whispers]` tag does not hold through a second sentence: the user heard only sentence 1 as whispered. Sentence 2 had a
  voiced "Min fix" and was 6-8 dB louder than sentence 1, as loud as the normal voice. What worked: `[whispers] [softly]`
  before each sentence and `[whispers]` again mid-sentence ("... sekunder [whispers] kan ha sparat ..."), two takes (~160
  credits each), then the softer one. Check each whispered phrase: pyin voiced share ~0 and median level within ~2-3 dB of
  sentence 1. Then lower a lone voiced syllable 5 dB (20 ms ramps) and lift the whisper clips +4-5.5 dB so they sit ~3-5 dB
  under the normal voice and stay above the music.
- Vmake can fail with `credit_required`; nothing is charged and the task must not be re-run. LaMa is then the clean option:
  `burned_captions.py detect --box-h 48` (measure the box) found 6 037 of 6 748 frames; the whole-height pass found the top
  hook captions, and four short manual ranges covered the rest (white backgrounds). Pad the boxes 8 px sideways and 10 px
  up/down, fill holes of up to 45 frames with `bridge_masks.py` (see video69 below), then `lama_inpaint.py` with
  4 threads in one process: ~0.6 s per frame (about an hour for 6 500 frames), and the captions vanish without a smudge.
- `ocr_captions.py` (cc mode) found only 490 of 6 748 frames on this footage; `burned_captions.py detect` worked far better.
- A planned gap is not the heard pause: soft tails at a clip's edge add up to ~0.26 s (mean 0.04 s), so planned gaps of
  0.40-0.48 s gave 12 pauses of 0.50-0.66 s in the render QA. Fix: after a first `build_voiceover.py`, measure the silence at
  each boundary in `vo.wav` (render QA method: `db_curve` > -45 dBFS), take extra = measured - planned, and re-plan with a
  per-boundary cap `--gmax-range k-k=(target - extra)` (target ~0.42 s, 0.47 s where the Swedish runs short). Result: one
  0.50 s pause (the reveal before "Det är enzymer"), mean 0.31 s, and the key timings unchanged.


## Fast original, colon pauses and 4:5 footage (video69, B17, Dec 2026)
- `split_takes.py` DP picked a colon or comma pause instead of the sentence end in 4 of 9 takes ("kryptonit:", "glömt:",
  "Maskinrent,"). Check every cut against the v4 word timings (sentence-final word end vs next word start; the audio sits
  ~0.1-0.25 s earlier than the reported times) and use the matching `--gaps` entry in `--cuts`. A `CHECK` line is not
  always printed when a cut is wrong, so compare all takes.
- The aligner sometimes sets a clip's bound at 0.0 although speech starts 0.25 s in, which adds that silence to the heard
  pause (0.57-0.59 s). Fix: compare each clip's bounds with its first/last frame over -45 dBFS, trim the extra edge with
  ffmpeg (keep 0.04 s before, 0.06 s after), rerun `align_words.py` and the plan. Don't rerun `tighten_pauses.py`
  afterwards: it restores the clips from `sent/raw`.
- Glowing title text without a box ("Alpha-amylase") is not found by `burned_captions.py detect`. Find it from the share of
  near-white pixels in the title band per frame, add it as manual LaMa masks (the glow needs ~15 px padding) and put the
  Swedish title back as a white box. `detect` also misses captions on bright frames: all 12 of its "no box" gaps had a
  caption, so mask each gap at the usual caption position.
- A screen of English review screenshots under a line we replace: blur the frame (Gaussian 16 + a light white wash) and
  put a white card with our confirmed proof (★★★★★, 4,8 av 5, 15 000+ nöjda kunder) on top while the voice says it.
- A dense opening (the original reads ~21 characters/s) can need a little more speed only there: `plan_ref_w.py
  --tmax-range 1-12=1.07` kept the rest at ≤1.05 and put the dog lines on the dog shots.
- A session restart kills detached processes too (`setsid nohup` did not survive). Run LaMa as a tracked background task
  and expect to restart it.
- Short holes in the LaMa mask were the bigger miss: 42 holes of 1-15 frames between masked frames (caption changes, and a
  caption over an ingredient label full of small print) all held an English caption, so LaMa left it there. Our caption
  hid most of it, but the text-free copy and the edges ("…ate" beside "De bygger på") showed it. Always run
  `bridge_masks.py masks.json --width W --height H --out masks_bridged.json` before LaMa and inpaint with the bridged file.
  To patch an already cleaned video: `--only-gaps` and run `lama_inpaint.py` on the cleaned file (179 frames, ~10 min).
  Also check 3-4 frames of the text-free file at caption changes before overlay and render.

## Two-line captions at the bottom edge (video76, Dec 2026)
- `burned_captions.py detect` found 1 179 of ~1 950 caption frames (two-line boxes at y 766-850 of 900, bright footage),
  and `--box-h 84` / `--box-h 42` did no better. `caption_glyphs.py src.mp4 out.json --band 735-880` finds the text
  itself (black next to white, closed into lines) and found every caption frame with no false hits. Check it with
  boxes drawn on ~18 frames, then add title masks and run `bridge_masks.py`.
- Coloured offer titles (cyan/yellow glow, "BUY 2 BOXES / WE'LL SEND 4"): find each title's frames from cyan
  (B, G > 200, R < 130) or yellow (R, G > 215, B < 110) pixels in a fixed box per title, dilate by 3 frames, and mask
  the box including the white line above it. Drop hits on footage that only looks cyan (the teal packs). Measure the white
  line's top too: the "FREE" mask started at y 552 while the letters began at 550 with ~10 px of dark glow above, and LaMa grew
  the leftover edge into white blocks. Pad titles ~20 px beyond the letters and check each title at full size after LaMa.
- `lama_inpaint.py` crashed on the first frame: H = 900 is not divisible by 8, and a crop that reaches the bottom edge
  gave LaMa an odd size. The crop now grows the other way (`_fit8`). The script is now in this skill's `scripts/`.
- Number words are swapped for digits in the .ass after `make_captions.py` ("fyrtio procent rabatt" → "40% rabatt"), but
  its `{\fsNN}` shrink was sized for the long words, so the short caption came out small. Drop the override on any line
  whose text is now ≤ 14 characters.
- A new offer can make the Swedish lines shorter than the original's: with tempo at 0.95 and gaps at 0.42 the next line still
  comes ~0.9 s early. Accept it if the title then appears while its key words are spoken, or lengthen the line a little.
