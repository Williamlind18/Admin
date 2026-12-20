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
- **No eleven_v4 audio tags (`[excited]`, `[confident]`, `[annoyed]`, `[curious]` …).** On batch 11 C1 every
  paragraph take opened with a tag. The user heard the voice "change tempo completely and almost shout", e.g. on
  "Alfa-amylas löser upp hinnan …". Measured: that line sat at 224 Hz median F0 against the voice's 136 Hz
  (+8.6 semitones), and 82 s of the takes held a raised pitch (> 175 Hz over 1.5 s windows). The same text without
  tags: the line at 152 Hz and 32 s raised, mostly short emphasis (2026-12-10). Steer the delivery with the wording
  and punctuation instead. The tag also comes back as its own 0-0.2 s "word" in the word timings.
- **Measure before delivery.** `leverans/underlag/batch11/tools/voice_stats.py` (per sentence: loudness, median
  F0, syllables/s with z-scores) and `f0_windows.py` (stretches where the F0 stays high for 1.5 s) find raised or
  rushed lines. Per-word F0 is too noisy (sentence-final creak gives false octave jumps). When one take is clearly
  hotter than the rest (the offer take at 217 Hz), regenerate that take once and keep the calmer one. Short
  sentences read much faster than the rest (8.7 vs 6.0 syllables/s); `build_vo.py` slows those with atempo
  (never below 0.88), which evens the pace without a new take.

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
- **Timing:** `scripts/plan_on_reference.py` puts each sentence near the original sentence start (from the .srt).
  Danish ran 5-23 % shorter than Swedish. In November we filled that with ~0.8 s pauses and tempo down to 0.92;
  the user later heard that as stop-start. **Superseded (2026-12-20):** fit the length with the text and keep
  pauses Swedish-like. See "Flowing, timed voice in new markets" below and `check_vo_flow.py`.
- **Loudness:** Danish v4 voices peak higher than the Swedish deliveries, so scaling to the Swedish RMS clips.
  Mix voice + bed at the Swedish voice/music ratio, then two-pass `loudnorm` to the Swedish ad's integrated loudness
  (≈ −15 LUFS, TP −1.5).
- **Captions:** `make_captions.py --lang da`. Merge "den/det/de her" into one token, don't end a chunk on a bare
  number word, and show money, percentages and counts ≥ 10 as digits ("999 kroner", "50 %", "15.000 kunder").

## Danish launch set (the 26 Norwegian ads, from the Swedish deliveries, November 2026)
- **Find every leftover Swedish text after Vmake.** Vmake removes captions and the text inside white boxes, but not
  text drawn on graphics, badges or cards. Three passes found everything on five ads:
  1. OCR the cleaned video at 2 fps with tesseract `--psm 11`, one thread per process
     (`OMP_THREAD_LIMIT=1 ... | xargs -P 4`). With the default threading four parallel tesseracts took ~4 min per
     frame; single-threaded it is ~0.25 s.
  2. Diff source against clean outside the caption band: what Vmake removed (box text, and sometimes stylised words
     such as "= PROTEIN" that must be put back).
  3. Contact sheets every 4 s for the full-frame cards.
- **Reuse the Norwegian builders.** The Swedish and Norwegian deliveries of the same ad use identical overlay
  coordinates (`leverans/underlag/video30_*_no.py`, `video33_build_ov33_no.py` on `claude/focused-hamilton-930j6d`),
  so only the text changes. Find each overlay's span in the Swedish source with a per-frame white-box tracker or a
  region MAD scan; voice-anchored switches (offer card → "holder i 4 år" → guarantee bar) go on the Danish sentence
  starts.
- **Restore what Vmake wiped from the source:** overlay a crop of the Swedish source video (e.g. the red "= PROTEIN")
  on the clean video for the same frames.
- **Moving labels** (Syreblekmedel on a tilting ingredient list): diff the Swedish render against the original
  footage release (same timeline) to get each frame's minAreaRect, smooth it over 5 frames, and overlay a PNG
  sequence of the new label with the same size, angle and text size.
- **Match the Swedish text size**, not just the box: measure the dark-pixel extent of the Swedish words (deskew
  first) and pick the font size that gives the same width. The first "SIKKER FOR AFLØB" fitted to the box was 40 %
  too big.
- **Captions moved for a graphic:** where the Swedish captions sat lower to clear an SMS bubble (A5 C5, y 0.78
  instead of 0.67), move the Danish ones for the same seconds.
- **Start from the release, not Vmake.** Most launch-set ads are a GitHub release's original footage on the same
  timeline (CLAUDE.md lists which). Diff the Swedish delivery against the release outside the caption band
  (`leverans/underlag/danmark_lansering/`): what differs is exactly what the Swedish session added. On A4 C5, A4 C4,
  A3 C2 and A3 C3 that was five white labels in total; A3 C3 had nothing but captions.
  - `relabel.py` rebuilds a white label per frame: the label is the white area that differs from the original
    (white ∩ diff, minAreaRect), and each Swedish line's ink box sets the new line's size and position.
  - `retext.py` handles a white label on a white object (the box edge can't be found): copy the label region from
    the Swedish delivery (`src` crop) and paint the new words over the Swedish ones (ink = dark in the Swedish frame,
    light in the original).
  - Where the Swedish version hid an English animation (A4 C4: "SALE ENDS SOON" flying in), do the same: hold the
    original's settled frame for those frames and put the label on top.
  - Find the music beds in the Swedish session's ElevenLabs flow (a music node in the flow named after the release).
    Map 3 s windows of the Swedish audio to music time to read a loop's period: A3 C2 loops every 53.325 s and A3 C3
    every 55.577 s on 60 s beds.
  - **The Swedish edit can differ from the release.** Map every Swedish frame to its best original frame
    (`framemap.py`, tiny grey thumbnails with the caption band masked). A3 C4 replaced 3.5 s with a stock shot
    (14.37–17.90 s) and slowed 1.4 s of the original down to fill 2.8 s, skipping a foreign "60 MOI" card
    (105.2–108.0 s). The clean film then follows the Swedish edit: the stock shot taken from the Swedish delivery
    with its captions removed by LaMa (`textmasks.py`: white strokes next to a black rim; fill the fade frames from
    their neighbours), and the slowed part rebuilt from original frames.
  - Check `clean/*.mp4` before writing to it: a clean file that is a symlink to `orig/` would truncate the original.
  - **Caption pills on bright footage** (A5 C2, video23: white rounded boxes with black text at a fixed height). A
    white-blob search found only 1 798 of 2 992 caption frames, because the pill merges with white foam, towels and
    drums. `pillmasks.py` finds the pill from its padding instead: a column is pill where the white strips just above
    and below the text are white, and the run must hold dark text. Check a contact sheet of the cleaned band
    before using the clean film.
- **When the release isn't text-free, start from the closest sister delivery.** `video32` (A1 C5) has English captions
  and labels. The Swedish and Norwegian deliveries share the edit, the blur patches and the label layout, and Norwegian
  is closest to Danish (MASKINREN, 2 MÅNEDER +, PASSER TIL ALLE VASKEMASKINER need no change). `a1c5_labels.py` finds
  each Norwegian label by colour (red, cyan, light blue, or light text with a dark rim), masks its text for LaMa together
  with the Norwegian captions, and draws the Danish text in the same colour, size, outline and position with the
  Norwegian label's per-frame opacity. Pills are redrawn wider instead of inpainted; a word-by-word reveal is copied word
  by word. Measure pill text from ink components that don't touch the pill edge: the rounded corners show background.
- **Captions (DP splitter, `make_captions_da.py`):** a colon ends a phrase ("to eddike" ran across "Fejl nummer to:
  eddike"), and Danish time phrases stay together: "Dagene efter | ringede hun", not "Dagene | efter ringede hun";
  also "Næste morgen", "En uge senere", "et år siden", "I flere år". Count the words inside merged tokens ("den her",
  "30 dage") against the 1–3 word cap.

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

## Norwegian versions of Swedish ads, batch 2 (Nordvask, November 2026)
- **Breaths eat the budget.** "Norsk äldre man 55-60 år" (eleven_v3, one take) reads ~15.5 characters per second of
  speech but breathes audibly for ~0.4 s before every sentence; with the breaths the takes looked 11-18 % too long.
  `trim_breaths.py` (in `leverans/underlag/norge_batch2/`) cuts each clip from 0.1 s before the onset; run it before
  `align_words.py`.
- **Long takes with list pauses.** `split_take.py` slipped by one sentence for six sentences in a 262 s take (it cut at
  the pauses inside "én enzymtablett, ett varmt program, ingenting annet"). espeak DTW over the whole take at a 20 ms hop
  (`espeak_cuts_hop.py`, HOP=320, ~3 GB RAM) found every boundary; cut with `split_takes.py --cuts`.
- **Voice slower than the Swedish one** (b5 C2 needed tempo 1.13): tighten the wording ~4-5 %, keep every point and the
  offer, and take it again. **Voice faster** ("medelålders kvinna - NO"): keep the sync with ~0.8 s pauses (cap 0.95 s).
  Capping pauses at 0.5-0.6 s drifted 5-16 s from the footage and left 10-20 s of silence at the end.
- **Batch 6 ads** (cut from a release plus CTA cards) are rebuilt frame-exact from the release:
  - Map every frame with `globalmap.py` (24x42 grey thumbnails, L2 via one matrix product).
  - Group the frames into runs of constant offset, then render with `b6_clean.py`.
  - Seek to `(frame - 0.5) / fps`. Seeking to `frame / fps` lands one frame late in every segment.
  - **DK batch 2 (2026-11-25): even the −0.5 frame seek landed one frame late in about half the segments** of
    video11 and video16 (a repeated first frame). Seek up to 30 frames early and drop them with
    `trim=start_frame=K` (`leverans/underlag/danmark_batch2/b6_clean.py`); after that the body matched the Swedish edit
    exactly (thumbnail diff ≤ 0.38). Check with a shift test: compare each rebuilt frame with Swedish frames k−1, k and
    k+1; most frames must match best at k.
  - **The batch-6 music bed** is `music120.mp3` (v22it) played from 0 to 108 s, cross-faded (0.5 s) back to 7.5 s, then a
    0.3 s fade-in and 2.2 s fade-out over the ad. Rebuild it that way when `bed_loop.wav` is gone; it lines up with the
    Swedish audio at lag 0.
- **video39 (b5 C6) text:** the title (frames 0–158) and the offer lines (KÖP 2 fades in from frame ~2814, FÅ 2 GRATIS
  from ~2838, the two small lines pop at 2898, all end at the cut at 2940) are Montserrat Bold (wght 700): title 38 px,
  big offer lines 92–93 px, small lines 48 px, centred on x 540, with a soft dark drop shadow. The captions sit at
  y 0.71, except 55.6–58.6 s where they are at y 0.365 (the shots have the drum rim at the usual height): move the new
  captions there too and mask that band separately. `c7_overlays_da.py` measures each Swedish line's opacity per frame
  as (Swedish − clean) / (255 − clean) on that line's ink and draws the new line with it.
- **Don't render while LaMa runs.** LaMa on 1080x1920 frames with two crops (title and caption) took 34 min for the first
  300 frames while two renders shared the 4 cores.
- **Music beds made with ElevenLabs music** are kept in the Swedish project's flow, e.g. "Video 39 – musikbädd" in
  "Norrtvätt video 39 – svensk voiceover". Check the flows (`creative_list_flows`) before trying to separate the music.

## Uproot ads made 1:1 in Swedish (video48-50, November 2026)
- **`ffmpeg -ss T -i … -f rawvideo` can repeat the first frame.** With video49 (30 fps) the stream started with two
  copies of frame N, so every later frame was labelled one too high; video50 (23.976 fps) did not. Add
  `-fps_mode passthrough` whenever frames read after a seek are matched to frame numbers, and check one frame against a
  full decode. One frame is ~50 px during a slide-in, which left English letters next to the Swedish ones.
- **Caption detectors hit packaging.** The white-box/centred-text detectors also marked "VALUE PACK", "WASHING
  MACHINE" and similar box text, and LaMa smeared it. List every mask run outside the caption band(s), look at one
  frame of each, keep the real ones (a second caption height, editorial labels) and re-inpaint the rest from the
  source with only the caption masks (`redo_ranges.py` in `leverans/underlag/uproot_sv/`).
- **Do the 1:1 copy for the overlays too.** Where the original shows a banner or an offer graphic instead of
  captions, hide our captions there (`hide_caps.py`). Rebuild graphics in Swedish with the same timing and motion:
  - text that slides or bobs: track each part separately (icon, text and ribbon of one badge moved differently);
  - text on a flat ribbon or badge: Telea-inpaint only the letter pixels found by local contrast
    (median-blur background minus pixel), which survives the glare pulse a fixed threshold misses;
  - a motion graphic over blurred footage: inpaint the bright/blue graphic pixels, blur the fill, draw the new
    layers frame by frame; inside a wipe, use the convex hull of the revealed region to splice ours in.
- **End stills:** Uproot's long product/offer still is replaced by our closing card (`endcard_sv.py`), with the caption
  band left free when the voice still talks over it.
- **Vmake SKM0002 on Uproot's white caption pills (video56, 4:5):** the text goes, but in about two thirds of the frames
  it leaves the empty pill, a blurred white bar or its top and bottom edge as thin lines. Treat Vmake as a first pass:
  find the leftovers where the source had a pill (`vmake_remnants.py`, `vmake_bars.py`, `vmake_lines.py` in
  `leverans/underlag/uproot_sv/`) and LaMa them, and check a few frames by eye after each pass. Vmake also blurs
  burned-in titles into a grey smear, so redraw titles over a LaMa'd area, not over Vmake's smear.
  - video56 needed three LaMa passes: the remnants, then the lines (2,490 frames), then `vmake_bars3.py`. After pass 2,
    `vmake_lines.py` still found bars in about 130 frames, because the masks covered only part of each bar. Pass 3 masks
    a box centred on the caption, past the far end of the detected line, on the frames before and after too. What the
    detector still finds after that is packaging text and drum edges.
  - A full LaMa pass over a 4:45 video writes about 160 MB and takes 75 minutes. Check free disk first (`df -h /`):
    the session allowance ran out at the end of a pass, and the mp4 without its index could not be used, so the pass
    was lost. Delete delivered intermediates (`*_p1.mp4`, old renders, `~/.cache/pip`) before starting.
- **Remove the text with LaMa on the source, not on Vmake's output (video59, 2026-12-04, the user's choice).** Vmake
  SKM0002 also removes text that belongs to the footage: a "WARRIOR" print on a hoodie became a black blob, and
  packaging text and a wall sign changed. It also left bars, the emoji of a title and the ring of a price graphic.
  Diff the source against Vmake's output to see everything it touched (`v59_vmdiff_all.py`), then LaMa only Uproot's
  own overlays on the source (`v59_masks_src.py`).
  - The white-pill detector found pills in only 3,655 of 6,388 frames (it misses pills on bright backgrounds), but
    Uproot's captions run through the whole ad. Where Vmake changed the caption band (`|src − vmake| > 45`,
    `v59_diffmask.py`) is the text area; the pill reaches 10-13 px past it (99 %: 26 px), so pad ±22 px, y 752-846, and
    take the neighbour frames' extent too. Without a Vmake output, the same masks can come from dark-text-in-white-box
    detection plus gap filling.
  - A static title over moving footage: its emoji can be cut from the median of the title's frames (low temporal
    spread inside the outline) and reused in the Swedish title.
  - Two LaMa processes with `LAMA_THREADS=2` each (`--start/--end` halves, concat afterwards) run at about 2 frames/s
    on 4 cores; a 6,200-frame pass takes about an hour.
- **Sync the voice to the graphics, not only to the English starts.** `plan_on_reference.py` put "åttatusen kronor"
  2.1 s before the 8 000 kr graphic, because the Swedish lead-in ("Innan du lägger") is shorter than "Before you spend".
  The graphics stay where the original has them; move the voice instead: shift whole sentences into silent gaps (here
  +0.5 s and +1.0 s into the 1.5 s tail), cut `vo.wav` only at points that measure as silence, shift
  `words_global.json` by the same amounts and rebuild the captions.
- **Music beds cost more than voice.** A new 268 s ElevenLabs music bed was quoted at about 8,100 credits, more than
  the whole voice (about 4,250). Reuse a bed from an earlier ad in the same style unless the user wants a new one.
- **`lama_inpaint.py` needs sides that are multiples of 8.** 720x900 crashed at the bottom edge; the script now pads by
  reflection.
- **Caption ASS for a 4:5 video:** set `PlayResY` to the real height (900), or libass scales every caption down.
- **A slow voice: rewrite the script, don't squeeze the pauses (video68, 2026-12-16).** Voice `PhAdmkknsdMDdo2lTaGt`
  speaks about 4.2 syllables/s with its natural pauses. Version 2 fitted the 87 s video by cutting the pauses inside
  sentences to 0.10 s, trimming sentence edges and dropping short connecting lines. The user heard the voice "hacka" and
  could not follow the jumps between sentences. Version 3 was rewritten paragraph by paragraph with connectors and about
  4.3 syllables per second of video, and each paragraph take was placed whole with one atempo (1.04-1.08) and no cuts
  inside (`leverans/underlag/uproot_sv/v68/vo_build3.py`). Check each paragraph's take length against the time to the
  next key visual before you generate, and move a take's start a few tenths of a second when that puts a named graphic
  under its word.
- **Measure a new voice before you size the script (video74, 2026-12-16).** Read one short paragraph you will keep
  (about 120 credits) and take syllables per second including pauses from its word timings; voice
  `20vOoQhzNneE4yoJdpNP` read 4.6. Fast English Uproot ads need about 30 % fewer syllables in Swedish. Budget each
  paragraph at that rate times the time to its next shot, at most about 1.04, because takes still come back about 5 %
  long. When they overrun anyway, drop whole sentences at their pauses (`drop_sent.py` in
  `leverans/underlag/uproot_sv/v74/`, keep at least 0.38 s of pause) instead of shortening the pauses inside the takes.
- **Whispering (video75, 2026-12-16).** A cloned voice may hold a whisper for only 1-2 s after each start and then
  slide into a breathy half-voice. Here that happened with `[whispers]`, `[whispering] [softly]`, mid-sentence tags and
  eleven_v3 alike (pyin: 46-79 % voiced frames against 0 % in the original).
  - Don't resynthesize such a take unvoiced: WORLD with f0 = 0 measured 0 % voiced, but the user heard it as raspy
    half-whispering.
  - Instead generate the whisper as short phrases of at most about 2 s, each with its own `[whispers]` tag. Take 3
    variants, keep only those that measure 0 % voiced (`voicing.py`), level them and join them with short gaps
    (`join_whisper.py` in `leverans/underlag/uproot_sv/v75/`). Whispers have no pitch, so the joins are not audible.
  - Whispered phrases run slower than speech, and "…" in the prompt stretches the last word, so budget extra time.
  - Match the original's whisper-to-voice level (here 1.5 dB below the normal voice).
- **Check every frame for the original's text graphics, not a 1 fps sheet.** video68's "30 DAY MONEY BACK GUARANTEE"
  was on screen for 0.8 s (a short shot between two sampled frames) and stayed in English in version 2. Scan the
  cleaned video at full frame rate around every offer and CTA shot, or with a detector for the original's text colour.

## New visual hooks on a winner (batch 10, December 2026)
Each hook gets a new opening: a new line in the parent's voice over new footage from the GitHub releases, a Swedish
headline and captions in the parent's style. It is spliced into the parent at the pause before the parent's next
line, and the rest of the parent (body, ending, offer, length, music) is untouched. Tools: `b10_build.py`,
`b10_shots.py` and `cfg.py` in `leverans/underlag/batch10/`.
- **Splice.** Audio at Ta (in the pause before the next line, from the parent's level curve); picture at a scene cut
  Tv ≤ Ta. The opening voice starts at 0.10 s and ends with the parent's own pause, so the next line lands where it
  should. Opening length O = 0.10 + V + pause; everything after moves by O − onset. Read parent frames by frame
  number from a full decode (`round(Tv·fps)`), not after an `-ss` seek, or the cut lands one frame off.
- **The parent's last hook caption stays until the next caption starts,** not until its last word ends. Remove it
  with LaMa from Tv to the next line's onset. White text on white footage (house siding, a white machine in video22)
  is not found by brightness: use fixed boxes for those few frames.
- **Headline:** white rounded box, black Montserrat ExtraBold capitals, centred at 0.175 H, about 4 % of H, wrapped
  to two balanced lines when wide. Shown over the whole opening only.
- **Music under a longer opening:** the bed time goes negative. Take a later spot where the music repeats its
  opening bars and cross-fade back to the true bed time at about 1 s. No new music needed. Find the repeat with chroma
  plus onset-strength similarity (0.93-0.98 on all four beds), then fine-tune ±40 ms by waveform correlation. Waveform
  correlation alone scored only 0.2-0.3 on these beds and picked spots that were not real repeats.
- **A missing music bed** (b6 C4 had none on disk): rebuild it from several finished mixes with the same music. Take
  the per-bin minimum STFT magnitude across the mixes (the voices differ, the music is shared). Do it in 20 s chunks
  with 1 s padding: twelve full-length STFTs at once ran the session out of memory.
- **Save Scribe word timings to a file at once.** They only come back in the flow-run status result; after a context
  reset they had to be dug out of the session transcript.
- **Text on borrowed footage:**
  - White pills merge with bright footage at a 215 threshold. Also run a strict 240 pass and take the union.
  - White text with a black edge and no pill (video64) needs an "outline" detector: white pixels next to black ones,
    grouped into lines. Pill detection only covers the letters, and LaMa then leaves the black edges as dark blobs.
  - A box a quarter of the frame high (video61) smears under LaMa. Crop the clean part and zoom instead.
  - Check every cleaned shot on a contact sheet. Before building, re-run the strictest detector on the source and
    redo every shot where it finds text the old masks miss (`recheck.py`).
  - Trim a borrowed shot 1-2 frames before the scene cut: one frame of the next scene slipped in.
  - 4:5 footage in a 9:16 opening: fit the width over a blurred copy of itself.
- **Stopping a LaMa run:** kill the `lama_inpaint.py` child too, and delete its partial output and masks. The runner
  skips files that exist, so a half-written shot would be kept.

## Many new ads from the text-free winners (batch 11, 15 ads, December 2026)
- **One edit list per concept, keyed by sentence text.** Write body rows as `=Start of the sentence | offset src in` and
  hook rows as `H2.1 offset src in`; `edl_make.py` turns them into one EDL per hook, so H2 and H3 reuse H1's body.
  Cache picture segments by content (source, in point, frames, speed) and H2/H3 build in a fraction of the time. Never
  build two hooks of the same concept at once: they write the same cache file and one gets a truncated segment. Check
  every segment's frame count (`verify_segs.py`) before finishing.
- **Shots in the winners that end badly** (seen on the QA sheets, first and last frame per segment):
  - b5-C2 132.97–133.65 is the temperature dial at 40; it then crossfades into a woman on the phone. Keep it ≤ 0.65 s.
  - b5-C2 174+ is a woman holding Uproot's box, 109+ a branded baking-soda jar, 140.0 a printed tablet pouch, 15–16 a
    blue packet in the drum, 115.2+ fades to white.
  - b1-C3 121.5–124 is Affresh, then OxiClean (right after the clean shelf shot 118.9–121.5); 59 is letterboxed.
  - b5.1-C3 141 and 201 show a box of tablet pouches; 0–2.5 s is the swirling grime, then a cut the detector misses.
  - The last clip must have footage to the end: with no closing still, a short final shot got slowed to 0.46.
  - b1-C3 128.73–130.6 is a stack of Tide, OxiClean and Affresh machine-cleaner boxes right after the crystal macro
    (126.47–128.73). An in point of 128.0 runs straight into it, and the first/last-frame QA sheet misses it.
  - Store shelves: b5-C2 143.97–147.77 (Ariel and other detergents) and b1-C3 118.9–121.5 (Target shelf with Bounce,
    Downy, Snuggle).
  - **Brands are fine** (user, 2026-12-11): don't swap or blur a shot because Uproot, Tide, OxiClean or any other brand
    shows. Swap only for picture faults (fades, letterboxing, slivers, a shot that doesn't match the line).
- **Check every shot, not every segment.** A segment can cross a source cut in the middle, so frames at 8 % and 92 %
  miss whole shots. `shots_sheet.py` splits each segment at the source cuts and shows one frame per distinct shot (201
  for all 15 ads); look at that sheet for picture faults. Tesseract OCR on the same frames found panel text and our own card
  but missed both Ariel and Bounce, so it is no substitute for looking.
- **Own edits follow the `broll-selection` skill** (no repeats or loops, script shown in the picture, pacing, the
  searchable library in `leverans/underlag/broll/`).
- **Count repeated shots before rendering.** One edit list per concept reuses the same few shots (narrator, wife,
  tablet) without anyone noticing until the user does. `edl_dry.py` (in `leverans/underlag/batch11/tools/`) computes the
  segments, splits them at the source cuts and lists every shot shown twice or more; keep only deliberate callbacks,
  far apart, and give each hook shots the body doesn't use. Batch 11 C5 went from 25 repeated shots to 3.
- **Before/after drain water:** `video32` (A1 C5) has two drain hoses side by side, light water left and dark sludge
  right, at 0–5.9 s and 28.1–33.15 s. A text-free copy is `leverans/underlag/textfri/textfri_16_video32_slangar.mp4`.
  When the user remembers a clip "in one of the videos", search the finished deliveries on every branch too
  (`git show origin/<branch>:leverans/<file>`); it was in a Norwegian launch-set ad, not in any text-free source.
- **ElevenLabs status for many takes:** ask for 10+ session ids at once so the result is saved to a file, then read
  words and URLs from the file (`fetch_status.py`, matched on the prompt). Asking for a few puts everything in context.
- **Re-takes rarely calm a voice.** One retake per hot take, keep the calmer; the level is mostly the voice's own. The
  older man `OvO33bxTqNfwQfoR6mVh` is much livelier on v4 than the others (wide pitch range, no octave errors).
- **Higgsfield b-roll:** the default video model (seedance_2_5) gives 5 s 9:16 clips for 35 credits, realistic enough
  for hands-and-objects shots. Max 6 jobs at a time. "Baby bottle … creamy" was blocked by the filter; "a bowl of
  oatmeal porridge and a glass of oat drink" passed.

## Flowing, timed voice in new markets (user feedback after NO/DK batch 5, 2026-12-20)
The user heard several NO/DK ads "hacka" and "stamma" (stop-start, stutter-like) and at least one that was not timed at
all. Their rule now applies to every version for a new market: **the voice flows from start to finish, and every
line is timed to what is shown, with the Swedish video as the template.**
- **What went wrong.** `plan_on_reference.py` snapped every sentence to its Swedish start and treated pauses (0.2-1.2 s)
  and tempo (1.00-1.08) as slack. Two failures followed:
  - **Shorter translation:** the slack became pauses. DK C2-C4 had pauses of 0.7-1.2 s at 35-37 of 56 sentence
    breaks, where the Swedish has about 0.2 s. That is the stop-start sound.
  - **Longer translation:** the tempo hit 1.08 and the solver then overlapped sentences. NO video55 had eight
    overlaps of up to 3.8 s (two voices at once from 4:19) and lagged the picture by up to 25 s.

  `build_voiceover.py` summed overlapping clips silently; it now refuses them. Tempo jumps of 0.03-0.08 between
  neighbouring sentences added audible speed changes.
- **Fit with the text, not with pauses or speed.** After translating, estimate each paragraph's spoken length at the
  voice's measured rate. The target is the span of the same Swedish paragraph (first start to last end in the
  reference .txt), within about ±5 %. Shorten long lines and lengthen short ones with natural phrasing and the same
  content before any credits are spent. Danish ran 5-23 % shorter than Swedish; Norwegian video55 ran much longer.
- **Plan with Swedish-like pauses:** `--gmin 0.15 --gmax 0.5 --tmin 1.0 --tmax 1.08`, and keep one tempo per
  paragraph. A pause longer than 0.5 s only where the Swedish has one.
- **Gate:** `check_vo_flow.py SENT_DIR SV_TXT` fails on:
  - an overlap;
  - a start more than 0.5 s from the Swedish start, or a mean deviation over 0.25 s;
  - a pause longer than max(0.5 s, the Swedish pause + 0.25 s);
  - a tempo over 1.08, or a tempo jump over 0.03;
  - a voice that ends after the video.

  Render only on OK. On FAIL, the failing lines show where the text is too long (off picture or overlap) or too
  short (long pauses). Rewrite those lines and generate a new paragraph take. Report each ad's gate line in the
  delivery.
- **Cut sentences only at real silences.** ElevenLabs word timings gave sentence breaks with gaps of only 0.03-0.04 s.
  A cut at their midpoint can clip a word's tail or onset. Snap cuts to the quietest frame near the break
  (`espeak_cuts.py` snaps to real silences), and listen-check boundaries flagged as tight.

## Meta rejection: public figure or brand (video55, 2026-12-20)
The Swedish ny batch 8 C1 (video55) ran well for three weeks; a copy made on 2026-12-19 was rejected: "falsely uses a public
figure or brand's name, likeness or imagery, along with misleading tactics" (Prohibited Commercial Practices). Copies are
reviewed again under the current rules, so an approved ad is no proof. Triggers in the film:
- a real, recognisable astronaut (ISS footage) under "samma NASA-trick", and an AI astronaut holding a bottle;
- "Det kommer från NASA:s forskning …" with space-station footage;
- Uproot's box and packets on screen while the voice says "Tabletten heter Maskinrent" and the offer.

Fix without new voice credits (`leverans/video55_v2/README.md`): cut the word or sentence out of the original mix at a
stop closure or a pause, with the cut length a multiple of the music's beat (autocorrelation of the bed's onset envelope;
6.00 s and 0.33 s here) so the bed stays in time; remove the same number of frames inside the replaced picture segments;
put the offer still where our product is named; re-burn the captions from the original's chunk timings (detected from
white-text pixels in the caption band, OCR'd with tesseract and matched to the script).
