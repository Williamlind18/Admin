# Lessons learned and troubleshooting

## Environment (Claude Code cloud sandbox)
- **ffmpeg:** comes from the `imageio-ffmpeg` wheel (PyPI works). It has **no `drawtext` filter**, so
  all on-screen text goes through ASS subtitles (the `ass` filter, libass) with `fontsdir`.
  Tempo changes use `atempo`. `rubberband` is also installed, but don't use it for voice (see Voice).
- **Reachable:** PyPI, Ubuntu apt (archive.ubuntu.com), Google Fonts, the session's GitHub repo and its
  releases, storage.googleapis.com (ElevenLabs downloads).
- **Blocked:** Hugging Face, OpenAI model CDN, download.pytorch.org, Dropbox, Google Drive,
  WeTransfer, most shop domains, and api.elevenlabs.io unless the user allows it.
- There is no speech recognition, and you cannot listen to audio. Everything about timing comes from
  signal analysis plus the known text. Say so honestly and ask the user to check the result.

## Voice (learned on Maskinrent video 2)
- **One clip per sentence sounds like different people.** eleven_v3 varies timbre, stress and
  pronunciation between calls, and the user heard the joined clips as robotic and uneven. Generate the
  **whole script in one take** and cut it with `split_take.py` instead.
- **rubberband sounds robotic; atempo does not.** In a render the opening 9 s were unstretched
  (tempo 1.00) and the rest sped up 5-8.5 % with rubberband. The user said: "perfect for 9 seconds,
  then it went back to the robotic sound". The same take sped up with `atempo` sounded "so much
  better". `build_voiceover.py` now uses atempo by default.
- A continuous take reads ~4 % faster than per-sentence clips and has clean 0.4-0.8 s sentence pauses,
  so the planner usually needs only 1.00-1.09.
- A re-generated sentence is not guaranteed to be shorter, even with fewer words: a trimmed line came
  back 0.3 s longer. Settle the wording before the take.
- The user's subscription allows 5 concurrent ElevenLabs requests; more fail with "Too many
  concurrent requests" and must be started again.

## Voice (learned on the "tre misstag" video, voice "Äldre man 1")
- **Speaking rate differs per voice and per take.** The first take of this older male voice ran at
  about 14 characters per second, much slower than `split_script.py` assumed (16.3), and needed x1.28.
  The shorter retake of the same voice ran at about 16 characters per second. Measure the real speech
  length with `align_words.py` straight after the take, before you plan anything.
- If a take is far too long, shorten the script and make a new whole take (ask first, it costs
  credits). Compute per-section characters per second from the first take to size the cuts.
- **Reuse the word reference.** After a script change, cut the old `iso.mp3` into words
  (`segment_isolated` in `align_words.py`) and only generate the new words ("ord. ord.") with
  flash. That cost 36 credits instead of about 1 100.
- **Check the take with Scribe.** `creative_transcribe_audio` costs 0 credits and now returns word
  timestamps. Diff its text against `script.txt` to confirm that eleven_v3 did not skip or change
  words, and use its words for `split_take.py --words` (see the next section).

## A dense English original (video36, Danny variant, voice "Äldre man 50-60 år - SE")
- **No transcript given:** upload the source audio (`creative_create_asset_upload` -> PUT ->
  `creative_finalize_asset_upload` with the flow) and run Scribe on it. Unlike Scribe on our own
  takes, this **costs credits** (726 for 132 s, ~5.5 per second). Say so in the report.
- A 535-word English voiceover in 132 s becomes ~40 % too long as straight Swedish. Starting from an
  approved earlier Swedish version of the same ad and adding only what is new kept it close.
- This voice read ~15.4 characters per second of pure speech; the first take had 136.5 s of speech
  for 132 s of footage. The **re-take with four lines shortened came back 2.6 s longer** (slower
  delivery), so a re-take is a gamble. What worked: keep the first take and **cut the approved
  phrases out of its sentence clips** at word boundaries. Pick the cut from the spectrum, not from
  Scribe's word end (Scribe ended "misstagen" 0.08 s before its final n; the s of the next word
  shows as a jump in >4 kHz energy), add a 30-40 ms fade, update `NN.txt` and `NN.words.json`, and
  rerun `align_words.py`. Result: x1.06 max with 0.15 s pauses, still one take.
- Music: the estimate after setting `duration_seconds` said 4 030 credits for 133 s; the run cost
  1 995. Report the real cost from the run result.
- Burned-in English text other than captions (karaoke hook at the top, red "MISTAKE 1/2/3" flashes,
  enzyme name labels) was covered with white rounded boxes holding black Swedish text, timed to the
  label's lifetime (measure it on 0.1-s gridded crops; entrance/exit splashes count). In the hook the
  box shows the current Swedish sentence, and the bottom captions for those sentences are dropped,
  as in the original.
- The user asked to replace the competitor's final product shot with theirs: their product image came
  from the page screenshots they sent earlier (extracted from the session transcript). Cut the source
  at the shot change (`burned_captions.py remove --end`), render a same-length clip (product on a
  blurred copy of itself, slow 6 % zoom) and concat, so the video length and timings stay the same.
- After inpainting, `box_extent` still flagged a few frames: faded empty boxes (no ink, so the first
  pass missed them) and white packaging next to the smudge. A second inpaint pass on the flagged
  frames +-3 cleaned the empty boxes; the rest is a faint streak under the new captions.

## A take that is too fast for the footage (Norwegian Maskinren video 1, voice "medelålders kvinna - NO")
- The first take had only 87.8 s of speech for 110 s of footage (the Swedish voice had ~105 s): the
  planner needed 0.9 s pauses or a x0.88 slowdown. eleven_v3 has no speed setting, so a second take
  with **`[slowly]` as the first word of the prompt** came out 13 % longer (113.5 s, 92.6 s of
  speech) and still natural. Then `balance_plan.py --min-tempo 0.93 --target-gap 0.4 --max-gap 0.6`
  gave even 0.25-0.61 s pauses, close to the voice's own rhythm. A take costs about 0.29 USD, so a
  slower re-take beats heavy atempo slowdowns.
- Scribe returns the tag as a "word" (`[slowly]`, 0-0.13 s). `split_take.py --words` now drops
  bracketed tags; the text diff against the script should ignore them too.
- The same voice read the 39-line video 2 script at a slower pace (17 characters/s against 19), so
  check the speech total of every take against the footage before planning.

## Burned-in captions and short pauses (learned on the "panel" video, voice "Äldre man 50-60 år")
- The user asked me to **remove the original captions myself** and read the script from them.
  `burned_captions.py read` OCRs every caption with its time (tesseract; read the `caps_N.png`
  mosaics to fix OCR slips), and `remove` inpaints the boxes and the big red/white hook text, and
  cuts off the competitor's end card (`--end`, find the first end-card frame with frame differences).
  The inpainting leaves a soft smudge where the box was; captions placed at the box centre cover
  most of it. Check the result by running the box detector on `clean.mp4` (0 frames should match).
- Storing a crop per frame for 6 700 frames ran the sandbox out of memory. Stream frames instead.
- This voice paused only 0.13-0.46 s between sentences, so the pause-based `split_take.py` put five
  cuts inside sentences (a 47-character sentence came out as 1.9 s). Global DTW against an espeak
  rendering found the right cuts, and Scribe's word timestamps confirmed them exactly; that is now
  built in as `split_take.py --words`. Sanity check after any split: every sentence should run at
  roughly 12-20 characters per second.
- Scribe word *ends* run on into the next pause (sentence gaps looked like 0.03-0.08 s), so cut at
  the quietest stretch between the last word's start and the next word's end, not at the word end.
- The planner's ending was infeasible (offer + CTA needed 17 s after the last anchor, the footage had
  13.7 s). Dropping the offer anchor and letting the product-name line start ~1 s before the box
  appears fixed it at x1.06.
- A 3:40 render at 720x1280 came out at 105.6 MB. GitHub refuses files over 100 MB, so re-encode
  with `-crf 24 -preset slow -c:a copy` (74 MB) before committing.

## Audio
- If the original ad has music under the voice, it cannot be separated here (source-separation models
  are blocked). The output is voice-only unless the user supplies the music file. Mix it with
  `render.py --bed music.mp3 --bed-db -16`.
- **Music from ElevenLabs** (Maskinrent video 3, when the user asked for new music):
  - Add a `music` node with `creative_add_flow_node`, using `eleven_music_v2_5` and model_parameters
    `{"duration_seconds": <video length>, "lyrics_type": "instrumental", "instrumental": true}`.
  - Run it with `creative_run_flow_nodes` and `generations_count: 1`. It cost ≈2 700 credits for 102 s.
  - Describe the sound, not the story: genre, mood, instruments, tempo and how the energy develops.
  - The track came back at about -15 LUFS. Trim it to the video length with a 1-1.5 s fade-out, and mix it
    with `render.py --bed music_bed.wav --bed-db -14`, about 15 dB under the voice.
  - With a bed, render.py's QA line counts the music as speech. Check caption coverage and pauses
    against `vo.wav` instead.
- The loudness target -14 LUFS (`loudnorm`) suits TikTok, Reels and Shorts.
- eleven_v3 speaks about 13 % slower than multilingual_v2, so budget for it.
- With atempo, up to about 1.08× tempo is inaudible. Keep the offer/CTA section at or under about 1.10×.
  Above that, fix the script instead.

## Timing and captions
- The user dislikes long pauses. Use 0.18 s between sentences and cap pauses at 0.45 s. Anchored
  sentences get 0.3 s around them.
- Syncing the ~3 key visual moments matters more than following the original timing everywhere. Anchor
  only those.
- `align_words.py` "spread" column: this is how far the three methods disagree (median, seconds).
  Values ≤ 0.3 s are normal. For sentences with ≥ 0.6 s, look at the chunk timings more carefully in
  the check frames, and mention them to the user as places to double-check.
- Place captions where the old captions were (often blurred bars around 75 % of the height, visible on
  the contact sheets), so the new text covers them. Burned-in original text elsewhere cannot be removed.
  Say so.
- Keep captions to 1-3 words, with no dangling "det / och / ditt" at the end of a chunk. That is already
  handled by make_captions.py. Still read the chunk list: it splits blindly at colons and lists
  ("tre lager: filmen" → "lager filmen"). When several are clumsy, write the chunks by hand, one line
  per sentence with chunks separated by `|`, and build the Dialogue lines from `words_global.json`
  with the same style and timing rule as make_captions.py (Maskinrent video 2 did this).
- **Burned-in foreign text** in the footage (e.g. English labels "FILM / PROTEIN / GREASE" on a close-up):
  the user wanted it covered by **white rounded boxes with black Montserrat ExtraBold text in the
  target language**. Add them as extra ASS events: a `\p1` rounded-rectangle drawing on layer 1 and the
  word on layer 2, with the same start/end. Measure where the text sits over its whole lifetime (it
  may move and flicker). Look at gridded frames every 0.2 s, and size each box to cover the full
  extent plus a margin. End the boxes exactly at the scene cut; find it with frame differences at
  30 fps. Then check a 0.2 s grid of the render to confirm that nothing peeks out.

- **Foreign text on a moving object** (Maskinrent video 3: a "Lipase" label on a bottle that tilts and moves
  while it pours):
  - Track the text in every frame. Mask the white paper, fill its holes, keep the dark ink pixels, and
    take their centroid and PCA angle.
  - Smooth the track over about 5 frames.
  - Write one ASS event per video frame with `\pos`, `\org` and `\frz`. Put the event boundaries
    halfway between frames, floored to centiseconds.
  - End the box once the edge of the frame cuts the word to letters that read the same in Swedish
    ("Lip…").
  - Build ASS lines in a Python file or a quoted heredoc (`<<'EOF'`). An unquoted bash heredoc turns
    `\\an`, `\\frz` and `\\bord` into Python escape characters, and the tags silently stop working.

## Footage and content
- Look for **other brands in the footage** (packaging, websites, logos) and warn the user. Offer to cover
  those shots with the user's product image if they upload one. On Maskinrent video 2 the user chose
  to keep the competitor's box shots.
- When the user sends a re-cut of a video you already did, run `analyze_video.py NEW --reference OLD`.
  Unchanged sections keep their timestamps, so earlier anchors can be reused.
- Rendering 1080×1920 for 110 s takes about 3.5 min on the sandbox. Tell the user it's coming.
- **Long videos (5 min, Maskinrent video 4):**
  - Rendering takes about 10-12 min.
  - At CRF 21 the full-quality mp4 is far over GitHub's 100 MB limit per file. Re-encode it for the
    repo with a two-pass bitrate target of about 95 MB, from the source with the same ASS filter.
  - render.py's chat preview gets only ~0.5 Mb/s at 1080p for 5 min. Make the preview at 720p
    instead.
  - Full-length music costs about 26.5 credits per second (≈8 300 for 313 s). Offer a ~100 s loop as
    the cheaper option.
- **Highlighted lines on a moving label** (an ingredient list with a marker sweep): track the coloured
  highlight. The centroid moves while the highlight sweeps, so compute the line's y at the box centre
  from the centroid and the angle: `y = cy + (cx - x_box) * tan(angle)`. Fit the band of a static,
  tilted highlight with a least-squares line through its pixels. Eyeballed angles were 3° off, and the
  box missed by half a line.

## Removing burned-in captions and translating on-screen text (Maskinrent video 7)
The user asked to remove the original captions themselves, so no script was supplied.
- **Script with timestamps from the captions.** `scripts/ocr_captions.py SRC OUT` finds the white
  caption box in every frame, groups frames into captions and reads each once with tesseract. The
  result is the English script with exact times, and it also writes per-frame mask rectangles.
  Fix obvious OCR slips by hand (`l` / `|` for `I`).
- **Removing text: LaMa, not OpenCV.** OpenCV `inpaint` and xphoto FSR leave smeared bands on
  anything but flat floors. LaMa (`scripts/lama_inpaint.py`, model from the simple-lama-inpainting
  GitHub release) fills them invisibly. The auto-mode classifier blocks loading the downloaded
  TorchScript model until the user allows it, so ask first. On the 4-core sandbox it does
  ~0.7 s per frame (1.8 s with two parallel processes): a 5-minute video took ~2 h, so start it
  early, run it in the background and do the other steps meanwhile.
- **Big coloured headline texts** (enzyme names, offers): measure each text's box and frame range
  from colour masks, remove it with LaMa, and draw the Swedish text in the same place: Montserrat
  Black, vertical colour gradient, dark rim and soft drop shadow, with a short pop-in.
  Time offer texts to the words in the new voice (`words_global.json`), not to the original frames,
  when a cut has shifted the rhythm.
- **Facebook posts and comments in the footage:** rebuild each view in Swedish with Swedish names
  (Inter 400/600 at the measured size, ~16.9 px for post text at 720 px width), copy avatars and
  emoji from the frame, keep blurred product names blurred, animate highlighter sweeps like the
  original. Track every screenshot with SIFT + RANSAC homographies against a reference frame and
  warp the overlay per frame (premultiplied alpha). For fast zooms where SIFT fails, multi-scale
  template matching against the reference finds the crop. Clip overlays to the white card
  during scroll transitions.
- **Cut sections** (the competitor's trade fair, their end card): find the exact frames from
  frame differences, drop them in the frame loop and cut the old captions mask the same way.
- **Voice longer than the footage after cuts:** slowing the footage by 6 % (re-timed to
  30/1.06 fps, no frame blending) was invisible and kept the voice at ≤ 1.07 tempo with all key
  moments within ~1 s.

## Translating a finished ad into another language (Norwegian versions of Maskinrent 3-6)
The user wanted the same ads "exactly the same, only in Norwegian" (same footage, offer in NOK,
brand and product renamed, a male voice where the Swedish one was male and a female voice where it
was female).
- **Reuse the delivered timing.** The Swedish .srt already holds the approved timing. Every SRT
  entry belongs to one sentence, and a sentence ends at an entry ending in `.`, `?` or `!`. Parse the
  sentence starts, translate line by line (1:1 sentences) and anchor the new sentences around those
  starts with `optimize_anchors.py` + `plan_timeline.py` (every 3rd-5th sentence, ±1.5-2.5 s).
- **When the translation is much shorter** (Norwegian was 22 % shorter on video 6), anchors leave
  0.7-2.5 s holes. Use `plan_timeline.py --min-tempo 0.92` or a least-squares plan with even gaps
  and a mild slow-down (video 6: tempo 0.92, pauses ~0.8 s). Always pin the first sentence to
  ~0.15 s: a free optimizer once started the voice 2.1 s in, a silent hook.
- **Voice rates differ a lot between Norwegian voices** (12-18 characters per second). Test a short
  paragraph with each candidate before the full take. Some library voices are blocked ("may violate
  our Terms of Service and requires verification"): pick another one.
- **Labels from the old render.** Diff the delivered render against the source at half resolution
  and keep white, nearly filled boxes. That gives every label's geometry per frame (minAreaRect),
  so the new-language label goes in the same box: one ASS event per frame, `\frz` from the box angle,
  times floored to centiseconds. Drop labels whose original text is already correct in the new
  language (e.g. "Lipase").
- **Music level.** Least-squares fit the original music track against the delivered mix (5 s blocks)
  to get the voice-over-music ratio the user approved, then choose `--bed-db` so the new voice track
  has the same ratio. On Maskinrent 4 the music sat only ~9 dB under the voice, not 15.
- **Captions:** Norwegian function words are in `make_captions.py --lang no`. Show money and counts as
  digits ("999 kroner", "30 dager", "15 000"); keep the number phrase together in the .srt too.

## Danish versions of the seven Swedish winners (Nordvask Maskinren, November 2026)
- **Check the source against Meta first.** Download the live video (`download_hd_url`) and compare it with the
  GitHub source at 2 fps plus the audio envelope. b1 C3 matched in picture but the live one had a music bed that
  our file lacked: extract it as `live − H(f)·ours` per frequency bin in 8 s blocks (STFT), then a Wiener-style
  mask against the leftover voice. That left the old voice ~32 dB under the voice level, masked by the new voice.
- **Burned-in text: Vmake `SKM0002` (remove subtitles)** keeps fps and length and is clean on captions. It also
  wipes text inside white label boxes but can leave the empty box (FÖRE/EFTER on b5 C2). Scan for white boxes whose
  dark text disappeared between source and clean (`find_labels`-style diff) and put the new-language label in the
  same box. Product cards with the Swedish brand are not removed: replace them with the local brand's product image.
- **Paragraph takes on eleven_v4 barely pause between some sentences.** `split_takes.py` (vowel-proportional
  guess) put ~16 of 49 boundaries on comma pauses. `scripts/espeak_cuts.py` (DTW against an espeak-ng reading of
  the same sentences, snapped to real silences) matched the ElevenLabs Scribe word times on every checked boundary;
  feed its cuts to `split_takes.py --cuts`. Scribe (`creative_transcribe_audio`, 0 credits) gives word times, but
  they run ~0.15-0.3 s late and every status call dumps all words into the context, so use it only to verify.
- **Timing:** `scripts/plan_on_reference.py` puts each sentence near the original sentence start (from the .srt),
  with tempo 0.92-1.08 and pauses 0.2-1.2 s. Danish ran 5-23 % shorter than Swedish; c8 needed 0.92 and ~0.8 s
  pauses, and where the Swedish voice itself was slow (one sentence 9 s vs 6 s) let the pauses there grow rather
  than drift 2 s off the footage.
- **Loudness:** Danish v4 voices peak higher than the Swedish deliveries, so scaling to the Swedish RMS clips.
  Mix voice + bed at the Swedish voice/music ratio, then two-pass `loudnorm` to the Swedish ad's integrated loudness
  (≈ −15 LUFS, TP −1.5).
- **Captions:** `make_captions.py --lang da`. Merge "den/det/de her" into one token, don't end a chunk on a bare
  number word, and show money, percentages and counts ≥ 10 as digits ("999 kroner", "50 %", "15.000 kunder").

## Long competitor ads with hooks (Maskinrent videos 8-10, Uproot footage 720x1280)
- **Small or merged caption boxes:** `ocr_captions.py --mode bands --band 0.15-0.75 --box-h 0.018-0.05`.
  Bands mode can find the box a few rows short, and LaMa then leaves its top or bottom edge as a thin
  white line (22 % of the frames on video 10). Pad the masks by about 12 rows (`--vpad 12`). Afterwards,
  scan the cleaned video for bright rows just outside each old mask, and re-inpaint only those frames
  with a taller mask. On video 10 that cut 1 459 frames down to 0 real remnants in about 15 min.
- **Karaoke hooks** (big white uppercase words with a red box behind the word being spoken): remove
  them with a fixed rectangle over the hook frames. Rebuild them in Swedish from the voice's word
  times: Montserrat ExtraBold at ~62 px on 720 px width, a 3 px black rim, a red (#E40001) rounded box
  with ~20 px padding, and 2-word groups. Measure each word's x-range by rendering it with libass in a
  marker colour, not with PIL, so the box lines up with what libass draws.
- **Different voices, very different speeds:** "äldre kvinna 60+ - SE" read one script at ~15 characters
  per second and the next at ~12, a 63 s take for a 53 s video. "Äldre man 50-60 år - SE" reads at
  ~15.2. Run a short rate test (about 220 credits) before a long take. When a take is far too long,
  tighten the wording, keep every point, and take it again.
- **Takes with uneven pauses:** use `split_take_ref.py`. When a cut lands in a dip instead of a pause,
  compare the neighbouring lengths with espeak estimates. Recut by hand at the real pause if both
  sentences get closer to their estimate.
- **Uneven slack:** when the translation is shorter in one half and longer in the other, run
  `optimize_anchors.py` with windows that are wider on the early side (about -3.5 to +1 s). Slack then
  moves forward and the speed-up stays at or under 1.08, at the cost of 2-3 s of drift around the
  middle.

## Lip sync for AI presenters (video46 test, not produced)
The user asked whether an AI presenter talking to camera could speak Swedish. The ElevenLabs connector
offers several video-to-video lip-sync models. Each takes a `video` and an `audio` port; `sync_mode`
defaults to cut_off.
- **Getting files in:** `creative_attach_reference_file` needs a direct https URL. A clip and a voice
  wav pushed to the public repo and fetched via raw.githubusercontent.com worked.
- **Price per 10 s, measured with `estimate_only`:**

  | Model | Credits per 10 s | Result |
  |---|---|---|
  | `veed-lipsync` | ~410 | The user found it "not good at all". |
  | `veed-lipsync-v2` | ~4 250 | Not tested. |
  | `sync-lipsync-v2-pro` | ~5 060 | Not tested. |
  | `sync-lipsync-v3` | ~8 100 | "Pretty good, not perfect but enough". Colours stay closer to the source than Veed's. |

- **The price depends only on duration.** A 360×360 crop of the face cost exactly the same as the
  full 720×1280 frame.
- **Measure the presenter's screen time first.** Count face-visible seconds with a Haar cascade at
  2 fps (download `haarcascade_frontalface_default.xml` from the opencv GitHub repo; the pip wheel
  ships without it). Price it before proposing anything: a 4:37 ad with the presenter on screen for
  238 s would have cost ~190 000 credits with Sync 3, and the user dropped it. Offer a 45-75 s cut
  instead.

## A 1:1 Uproot ad with every sentence kept (video55, B13, voice `OvO33bxTqNfwQfoR6mVh`)
- **Keeping every claim costs tempo.** The original speaks about 23 characters per second, and the
  Swedish lines run longer. Keeping all 81 sentences, as the user asked, needed atempo about 1.14 on
  average (max 1.20) to fit each sentence where its English one sits. Show that figure before the voice
  is made, and let the user choose between cutting words or a faster voice.
- **eleven_v4 with Swedish:** create the node with `creative_generate_speech` (estimate only), set
  `{"language_code":"sv"}` and the voice ID with `creative_update_flow_nodes`, then run it with
  `creative_run_flow_nodes`, at most 5 at a time.
- **Never run `split_takes.py --gaps` without `--cuts`.** It overwrites the sentence clips with its own
  cut points. Get the cut points with `espeak_cuts.py TAKE sent IDs --lang sv` and pass them with
  `--cuts`.
- **Even out the speed-ups:** `plan_on_reference.py` with the default `--mu` put 53 of 81 sentences at
  `--tmax`. `--mu 300 --tmax 1.2` spread them evenly (mean 1.14).
- **Pill-shaped caption boxes:** `ocr_captions.py` found nothing until `--round 0.5` was added: the side
  check now samples inside the rounded corners. Tesseract may need `apt-get install tesseract-ocr`. When
  OCR still misses sentences, use the user's timestamped script and interpolate each word's start with
  difflib.
- **Vmake SKM0002 on a long ad:** one run removed the captions from the whole 4:36 ad. A first run can
  fail with `credit_required` (api_code 60002); tell the user and rerun only after they add credits. A
  few faint lines stay where the boxes were, and the new captions at the same height cover most of them.

## A 7-minute 1:1 Uproot ad with 107 sentences (video57, B14, voice `PLzKW5f9DmyCn5Vot26M`)
- **Contact-sheet times are about 1 s late.** `analyze_video.py` builds its sheets with `fps=1/2`, which
  keeps the last frame of each 2 s slot. Tile k shows the picture at about 2k+1 s, not 2k. Reading
  captions off the sheets as if they were at 2k put "I'm Danny" on the wrong shot. Check a key moment
  with an exact frame (`ffmpeg -ss T -frames:v 1`) before trusting sheet times.
- **Planning 100+ sentences:** `plan_on_reference.py` (SLSQP) stopped with "Positive directional
  derivative", with every gap at either gmin or gmax and sentences up to 1.8 s off. `plan_lsq.py` solves
  the same problem as bounded least squares and converged:
  - command: `--mu 50 --nu 10 --tmin 0.96 --tmax 1.12 --gmax 0.4`
  - result: mean deviation 0.42 s, mean tempo 1.03, gaps averaging 0.21 s
  - `--pin 3:40` holds a key line, such as the name on the speaker's shot.
- **A name on a short shot:** the hook lines left "Jag heter Danny" 1.4 s late. Shortening the two hook
  lines (same claims) and regenerating that one paragraph take (590 credits) fixed it. Starting the first
  line at 0.38 s instead of 0.15 s gave the last 0.2 s.
- **Burned-in UI cards** (a Facebook comment thread, a text-message bubble) that stand still can be
  re-set in Swedish as full-frame PNG overlays:
  - Paint each bubble's text area in the bubble colour, then set the text in Liberation Sans at the
    measured cap-top rows.
  - Keep names, avatars and emoji (copy the emoji pixels).
  - "Like/Reply" becomes "Gilla/Svara". Switch to a highlighted PNG at the frame where the original's
    highlights appear.
- **ffmpeg pitfalls in the composite:**
  - `freezeframes` needs two inputs. Use `[0:v]split[a][b];[a][b]freezeframes=first=F1:last=F2:replace=F0`,
    or it takes the next PNG input and freezes on black.
  - Give looped PNGs `-framerate 30`.
  - Use `enable='between(t,..)'`, not `n`: in overlay, `n` counted the 25 fps image frames.
- **Cutting a clip that contradicts our script** (a map zooming to Florida while the voice says "ett litet
  svenskt företag"): hold the previous static shot over its frames with freezeframes, so the timing and
  length stay the same.
- **Captions on the end card:** when the CTA runs onto our end still, move those captions under the
  still's text (y about 0.96) so they don't cover the offer.
- **Vmake on a 7-minute video** needed more credits than a 4.5-minute one. The first run failed with
  `credit_required` after the upload. It ran once the user had topped up.
- **`tighten_pauses.py`** now finds clips 100.mp3 and up (it only globbed two digits before).

## Re-setting a translucent graphic word without a box (video63, B15)
- The user asked for "HOURS" in a "24 HOURS" clock graphic to become "TIMMAR" in the same style, with no
  white box. Vmake SKM0002 removes captions only, so the word stayed.
- What worked:
  1. Build a glyph mask from edges that stay still while the background moves: average the Sobel
     magnitude over the static frames of the graphic, keep the top ~18 %, close and dilate 5 px, and
     clear the rows that belong to the digits above.
  2. Run `cv2.inpaint` (TELEA, radius 6) on every frame where the word is shown.
  3. Draw the Swedish word on top in the same style: Liberation Sans Bold, light grey fill at ~60 %
     opacity, darker 2 px outline, 0.6 px blur.
- The background stays alive and the new word looks native. Install `opencv-python-headless` with
  `python3 -m pip`.
- **Fresh containers:** `pip` can belong to a different Python than `python3`. Install with
  `python3 -m pip install ...`, and if PIL fails with `_imaging`, run
  `python3 -m pip install --ignore-installed pillow`.
- **Contact sheets with `--every 1`:** tile k shows about k+0.5 s.
- **Shop images:** norrtvatt.se is not Shopify (`/products.json` is a 404). The product shots are on
  `saaycplurnkwgvqk.public.blob.vercel-storage.com/merchant-assets/...`, linked from the homepage HTML.
  The 800x800 Maskinrent box on a splash background works for end cards.

## Same ad, new voice, and keeping the text-free footage (video66 = video57, B16)
- **Save the text-free footage.** The B14 Vmake result lived only in the scratchpad and was gone when the
  user wanted the same ad with a new voice. Vmake keeps no old jobs: `query-task` on an 11-day-old
  task ID returned `api_status=None` indefinitely.
  - Store every text-free video in `leverans/underlag/textfri/`, packed under 95 MB.
  - Without audio, use a two-pass 1650k for 7 minutes.
- **ElevenLabs results can be re-fetched.** `creative_get_flow_run_status` on an old flow and session
  ID hands out fresh signed URLs, so B14's music bed came back without new credits.
- **Local caption removal without Vmake:**
  - Script: `cap_inpaint.py` in the scratchpad.
  - Detect the white caption box: a white top-padding row and a white bottom-padding row with dark text
    between, at the known caption heights. Its width is the text extent plus 16 px.
  - Fill it with `cv2.inpaint` TELEA (radius 9) on a mask 6 px wider, blur the fill (sigma 2) and
    feather the edge (sigma 3).
  - Speed was 0.15 s per frame, about 33 minutes for 7:13. It leaves a soft blurred band that our
    captions cover.
  - It also smudges look-alike UI text, such as commenters' names on a white card. Restore those from
    the source frame in the overlay.
- **A slower voice:** "Man mörk röst - SE" spoke ~6.5 % slower than B14's voice, which needed a tempo
  ceiling of 1.15 (mean 1.09) to keep sentences within 0.46 s of the original.

## A sped-up original, a slow voice and moving phone screens (video72, B17)
- **Measure the original's density before writing.** Uproot's voice in video72 ran at ~28 characters per
  second (B13 ~19). A word-for-word Swedish script needed atempo ~1.65. Tighter wording that kept every
  sentence and claim brought it to ~1.32 at the same length. The user chose atempo ~1.25 plus footage
  played 1.17x slower (4:04 became 4:46).
- **Rate-test the voice on the first paragraph.** "Kvinna 30-35 år SE ny röst 4" read ~16 characters per
  second, 8 % slower than assumed, which moved the trade-off. Generate paragraph 1 alone, measure, then
  give the user the real numbers with two short audio samples (e.g. 1.2x and 1.3x) to pick from.
- **Slowing the footage:** `-itsscale 1.17` on the clean video, trim before the end card, keep the same
  frames at 23.976/1.17 = 20.49 fps (no frame blending, no duplicates), then append our end card at the
  same rate. Multiply the reference sentence starts by the same factor before planning.
- **`plan_lsq.py` tempo flip-flop:** with a high minimum tempo the plan jumped between `--tmin` and
  `--tmax` from sentence to sentence. `--tcenter 1.24 --smooth 2000` (new options) keeps neighbouring
  sentences within ~0.01 of each other (mean 1.25, max 1.32, 0.45 s mean deviation).
- **Plain white captions without a box** (soft drop shadow) for LaMa: per frame, white pixels in the
  caption rows, column clusters within 40 px of each other near the centre, confirmed by tesseract at
  8 fps. Pad 12-16 px for the shadow. Run tesseract with `OMP_THREAD_LIMIT=1`: eight parallel default
  processes oversubscribed four cores (35 s per crop instead of 0.09 s).
- **Cyan-rimmed graphic texts** (enzyme names, offer lines): their animation makes per-frame colour
  bounding boxes unreliable. Use one fixed rectangle per text from the fully shown frame, over its whole
  frame range. Re-set in Roboto Condensed Bold (Google Fonts CSS, not GitHub raw, which the proxy
  refuses), white fill with a cyan stroke ~11 % of the cap height, typed in letter by letter or faded
  in line by line like the original.
- **Phone screens that move** (booking app, text message):
  - Rectify the screen with an affine, measure each line's left baseline and tilt on a 3x zoom with a
    grid, and erase the old text by TELEA-inpainting only the dark text pixels inside each line's
    rotated box.
  - Draw Inter text, warp back with premultiplied alpha (no dark fringes), and track each frame with
    SIFT + RANSAC against the reference frame. Require ≥ 40 inliers and skip the frame otherwise, so
    nothing is drawn after the cut.
  - Per line, match the camera's blur (Gaussian sigma that best fits the old text) and exposure
    (median gain). The AI footage has a pressed-row highlight and focus that differ line by line.
  - Skip skin pixels so the thumb stays on top.
  - A message bubble that pops in: rescale and shift the patch to the bubble's grey bounding box in
    phone coordinates.

## A 30 s offer ad: pills, a branded van and leftover caption boxes (video77, B18)
- **Small white caption boxes with LaMa:** `ocr_captions.py --band 0.25-0.80 --box-h 0.018-0.05 --fill 0.38`
  masked 767 of 914 frames, but many boxes were missed or masked too narrow. Three clean-up passes fixed it,
  ~5 min in all:
  1. Run `boxcap_resid` on the cleaned video: white rows above and below dark text, searched only in the
     caption rows. Make the mask symmetric around the centre (captions are centred), ±40 px wider than the
     text.
  2. Repeat until it finds nothing.
  3. Remove thin white bars (box edges outside the first masks): long white runs that are clearly brighter
     than the rows 5 px above and below.
  Both detector scripts are in the scratchpad tools of that session. The method is the part to reuse.
- **A big branded sticker over people** (Uproot's "FREE SHIPPING" van over the woman's body) cannot be
  removed: LaMa left a grey smear and ghost tyres. Re-brand it instead:
  - Inpaint only the text pixels inside each text box. Bright text on blue needs the red channel
    (> 105), not "white" (the text was light grey).
  - Draw "FRI FRAKT" in Roboto Condensed Bold and the NORRTVÄTT logo, recoloured from the PNG's darkness
    as alpha.
  - Track the sticker with SIFT, falling back to a scale+shift from its blue bounding box.
- **Animated red offer pills:** read each frame's red bounding box and draw our pill with the same centre and
  height. On motion-blurred drop-in frames, put it at the bottom of the streak.
- **`render.py` cuts the video at the audio length:** pad the voice track (`apad=whole_dur=`) to the full
  video length, or the end card is cut short.
