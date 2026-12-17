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

## Uproot 1:1 with Vmake (video54, November 2026)
- **Vmake `SKM0002` (remove subtitles) leaves the empty white caption pills.** `SKM0005` (Smart Removal Pro) removes
  the pills together with the text, and also big coloured headline texts. Test a 6 s clip first (cheap). Where
  SKM0005 misses something, cut just those frames into one short clip, run `SKM0003` (Smart Removal) on it and splice
  the frames back by frame number (Vmake keeps the frame count). SKM0003 can leave dark streaks where a large
  headline was; OpenCV Telea inpainting on the flat background around them was enough.
- **Keep captions at one height.** Following the original's caption boxes made the Swedish captions jump between
  y 535 and 850, and the user disliked it. Once the old pills are removed, put every caption at one fixed height (the
  original's most common one) and move a redrawn headline a little instead when the two would overlap.

## Text-only Uproot ad (video62, December 2026)
- **libass draws Montserrat ExtraBold smaller than PIL suggests.** At `\fs` N the cap height is about 0.46·N px and
  the width about 0.63 × PIL's `getlength` at size N. To match an original's text, set N = its cap height / 0.46 and cap
  the width at the original line's width.
- **LaMa masks for animated texts:** read each text's extent over its whole life, not one frame. Texts that slide in
  (video62's "But you'll know", "30-Day") or fly in letter by letter (the cost-per-cycle lines) need per-frame boxes:
  detect the coloured letters and their green glow, and bridge missed frames by interpolating boxes of the same line.
- **When the mask covers almost the whole background** (white bars sliding in over a static shot), LaMa fills it with a
  pale band. Copy that band from a clean frame just before the bars, shifted by `cv2.phaseCorrelate` on an untouched
  strip of the same frame. Pick a frame with no faint start of the bars in it.


## Long Uproot 1:1 with a slower voice (video71, December 2026)
- **A short rate test overestimates the speed.** "Man 40-50 år SE ny röst 2 (favorit)" read 16.8 chars/s in a
  5-sentence test but only ~15.1 chars/s in 12 paragraph takes. Budget the script with the paragraph rate (or
  multiply a test rate by ~0.9) before showing it to the user.
- **English 1:1 → Swedish runs long.** A fast English speaker (~20 chars/s) needed three tightening passes, from
  6 500 to 4 635 characters, and the voice still ran ~16 % over the 270 s of original speech. Cutting further would
  have removed content, so the picture was retimed instead: `retime_plan.py` (each paragraph block starts where its
  first original sentence starts, at a scene cut; the block's footage is slowed ≤ 1.2× where the voice needs it,
  tempo ≤ 1.08; offer lines in their own block run on over our end still) and `retime_compose.py` (applies it to
  the text-free footage and appends the end still). Result: 4:57 instead of 4:33, with every clip kept. Tell the user
  the new length and offer a tighter script as the alternative.
- **Hand-chunk the captions** with `chunks2ass.py` when `make_captions.py` splits mid-phrase. Swap spoken numbers for
  digits first (nitton → 19, femtontusen → 15 000, fyrtio procents → 40 %), and move the captions to the top while
  the end still is up.
- **The container can restart while it waits for the user's reply.** Background jobs (LaMa) die with it, and
  `uptime` shows the restart. Check that they still run when the turn resumes, and restart them from the masks.
- **Original end card:** find it in the contact sheets, not from scene cuts alone. In video71 the warehouse shots with
  the pallet of boxes ran to 270.0 s; the card only filled the last 3 s.
- **"Rösten hackar" = sentence cuts inside words.** The first video71 render cut the 12 eleven_v4 paragraph takes
  into 83 sentence clips (`scribe_split.py`, v4 word timestamps). Where the voice ran two sentences together, 8 cuts
  landed mid-word, and the user heard the voice stutter. Check: every sentence clip must start and end at least
  ~20 dB under its own level. The fix that shipped: `place_takes.py` lays each paragraph take in whole (one atempo
  per take, only energy-silent runs over 0.40 s shortened to 0.28 s with crossfades), places it where its first
  sentence starts in the original and retimes the footage per paragraph. Captions come straight from the v4 word
  timestamps (1:1 with the script tokens). Video71 became 4:50.

## AI-animated dialogue with several characters (video78, December 2026)
- **One voice, many characters.** eleven_v4 tags change one voice convincingly enough: [nervous], [high voice],
  [shouting] [excited], [deep voice] [raspy] [mischievously], [angry], [sarcastic]. A chorus = the same line in three
  tag variants, layered 30-55 ms apart. Tags come back as words in the timestamps ("[deep", "voice]"): drop every
  token from "[" to "]" before matching words to the script.
- **A brighter cartoon voice:** the Swedish voice library has almost only narrators. ElevenLabs voice design
  (`creative_design_voice`, eleven_ttv_v4) made three Swedish previews from the user's own words; measure their F0
  against the original characters and let the user pick (the tool requires it), then save it.
- **Dialogue placement:** one take per character turn, laid in whole with `place_takes.py --allow-drift` and
  `--post-filter` for the echo (applied after placement so the tail rings into the pause). v1 used `--smax 1.2`, so
  long turns ran on into the next character's shot and the technician's "Enzymer" came 3.7 s after his mouth moved
  (user: wrong). v2 uses `--smax 2.5 --allow-drift`: every turn starts on its own shot (within 0.03 s), and
  `--smax-blocks 21:1.2` keeps the offer running on over the end still. Then `anchor_blocks.py WORK anchors.json`
  pins key words inside long turns to their picture ("Läs etiketterna" on the peeling labels, "Och det är precis vad
  mitt pansar" on the armour shot), so the slow-down lands on the still shelf shots instead of everywhere.
- **Hit the mouth:** find the original line's onset by pitch (the technician ~120 Hz against the bacteria ~200-300 Hz)
  and use that time, not the caption's, as the block start. "Enzymes" started at 111.38 s, the caption only at 112.
- **Male cartoon voice (v2):** the user wanted a man for the cleaners, like the original. Voice design gave three male
  previews; the plain takes came out darker than the original (124-154 Hz against 180-280 Hz), so cleaners and bacteria
  sounded alike. Adding [high voice] to every cleaner line lifted them to 160-210 Hz; the bacteria keeps [deep voice]
  [menacing] (100-170 Hz) with [angry]/[shouting] and [evil laugh] lines, 3 dB louder.
- **Level the takes:** takes from different voices differ a lot (the technician's came out ~8 dB under the cartoon
  voice). Normalize each take's active-speech RMS before the echo, then add per-character gain on purpose.
- **Echo that sounds like a drum:** ffmpeg `aecho` sounds like a canyon. Convolve with a short synthetic drum IR
  instead (`--post-filter` spec `ir:PATH:WET_DB[:GAIN_DB]`): early reflections 2-23 ms and a NOISE tail, RT60 ~0.4 s,
  matched to the original's decay; a softer room IR (-16 dB) for the technician. Never build the drum IR with tuned
  "metallic" resonances: v2's had modes at 610/1240/1890/2710/3620/4480 Hz, 20-30 dB over the spectrum and ringing
  far longer than the echo (RT60 1.3 s against 0.4), so every syllable struck a bell. The user heard it as an
  irritating "ding ding ding" in a steady tempo through every cartoon line, gone when the technician (room IR) spoke.
  Fix: `demode_ir.py` keeps the first 8 ms and rebuilds the tail from noise with the same colour and decay per band
  (median-smoothed STFT magnitude, random phase): tone over its neighbours in the tail fell from ~50 dB to 3-16 dB.
  Only ~37% of the old IR's energy was echo, so the wet level went from -6 to -9 dB to keep the echo the same.
- **Sound effects and music:** footsteps on the drum and the hand dragged over the drum (ElevenLabs SFX) are placed at
  their original times through `timemap.json` and get the same drum IR. "Mysterious" music must be asked for as slow,
  dark and evil (low drones, no melody); the first track was too happy (spectral centroid 736 Hz, the evil one 206 Hz).
- **Find the right culprit before cutting:** v3 first blamed a slow bell toll in the evil music bed and took it out;
  the user then had no music AND still the "ding". Ask which part of the video it is in and compare stems (voice,
  music, effects): a sound that follows the voice and stops at a change of speaker is in the voice chain.
- **Sound design like an animated film (v3, user's list + own analysis):** footsteps only while they walk (measure it:
  optical flow on the drum surface shows when the camera tracks them, 4.8-9.4 s), short dry steps (down 28 dB in
  0.1 s, so they don't ring); a wet smear while the vinegar rubs the drum; a short strained cry after its line (the
  original has one, 380-465 Hz rising) and the bacteria's evil laugh when the cleaners freeze, both made with the same
  cartoon voice (eleven_v4 tags [straining] / [evil laugh]) and given room with `place_takes.py --post-gap 3:1.05,5:2.5`
  plus `anchor_blocks.py` end anchors ("här." end on the whip pan, "låg." end on the freeze). Also eating, biofilm
  goo, the vinegar wave, steam, a slurp, foam, enzyme fizz, a drain gurgle, a sludge pour and soft whooshes on the
  whip pans (the original has those). Effects 15-25 dB under the voice; in-drum effects get the drum IR, whooshes
  don't. 12 SFX cost ~66 credits.
- **Static shot with on-screen labels under moving overlays:** LaMa one reference frame into a clean plate, draw the
  Swedish labels on it, and per frame fit a colour model (gray/chroma/offset) on an untouched area so desaturation
  follows. Keep the real pixels wherever the frame differs from the reference (peeling rolls), and for a white text
  overlay with a dark shadow ("1904") estimate its white and black alpha per pixel and lay it over the new labels.
- **Narrow caption masks:** take the widest mask of each OCR caption segment (`ocr/segments.json`) for all its
  frames, then scan for pill+text left (white > 45 % and dark > 4 % inside the mask). Captions whose every frame had a
  narrow mask still need a hand-set rectangle.

## Remaking the AI scenes of an Uproot ad with our own AI (video79, December 2026)
The original mixes ~96 s of AI scenes (a mother and her daughter, 39 shots) with real machine footage. The user
wanted the AI scenes "exactly the same, but with our own AI videos in Higgsfield".
- **Characters:** `soul_2` portraits (two options each, ~1 credit), then one keyframe per AI shot with
  `nano_banana_2` (1.5 cr): "Recreate image 1 … replace the woman with the woman in image 2 … remove text", with the
  original frame as image 1, the characters and our Maskinrent box as more references. Redo a keyframe whose framing
  drifts (2 of 35 here).
- **Motion:** `seedance_2_0_mini` from the keyframe as `start_image` (1 cr/s, 5 s, no audio). Use the first d
  seconds of each clip; a 1-frame shot can borrow its neighbour's clip.
- **Talking heads (v2, the user wanted better lip sync):** HeyGen Avatar 6 in the ElevenLabs connector
  (`avatar` node, `heygen-avatar6`): the shot's keyframe as `image` + the Swedish audio cut to the shot (+0.12 s) as
  `audio`, a short motion prompt. It keeps the keyframe's framing and the product box, starts exactly in sync
  (offset 0) and articulates clearly. About 310 credits/s (~14 000 credits for 42 s). Get the files in with
  `creative_attach_reference_file` on the public Higgsfield upload URLs (`d2ol7oe51mr4n9.cloudfront.net/...`).
  v1 used a seedance base clip + `sync_so` (Sync Lipsync 3, `cut_off`, ~4 Higgsfield cr/s): the lips barely moved.
  Higgsfield Intone costs ~7 cr/s; OmniHuman 1.5 ~490 credits/s and moved the mouth less than HeyGen.
  Seedance with the voice as `audio_references` did NOT lip-sync (the mouth closed mid-word). Never retime a
  lip-synced clip in the assembly; hold its last frame if it is a few ms short. Check sync on tracked mouth crops
  against the words' times.
- **Silent shots:** seedance invents talking. In any shot where nobody speaks, prompt "both keep their mouths
  closed the whole time, nobody speaks, only closed-mouth smiles" (v1's basket hand-over had the mother talking).
- **Upload many files:** `media_upload` returns one presigned URL per file; read them back from the session's .jsonl
  transcript with a regex instead of copying them by hand, PUT with curl, then `media_confirm`.
- **Assembly:** cut every segment by exact frame count (`-frames:v round(n1*30)-round(n0*30)`). Cutting by `-t`
  let rounding pile up to 86 ms by the end, enough to put the lips late.
- **Foley:** an ElevenLabs SFX of "hands patting towels" came out as clapping; the user heard "a strange clapping".
  Leave fabric sounds out unless they are checked by ear. A bright room tone (hiss around 1 kHz) alone under
  the first silent shot read as "a long strange sweep"; keep room tone dark (low-pass ~700 Hz) and low (-42 dB
  under the voice). For a hand moving over fabric, shape a smooth swish by the hand's motion frame by frame
  (optical flow minus the camera move, `swipe79.py` in the v79 work folder): sound only while and as much as
  the hand moves (v3, "när det är fixat är vi hemma"). Keep it soft and low: v3 at -13 dB under the voice, band
  250-9000 Hz and level-flattened was "sjukt högt och rispigt"; v4 uses the swish's natural level, 180-2200 Hz
  (0.3 % energy above 3 kHz instead of 20 %), a 150 ms envelope and -25 dB under the voice. The user still found it
  wrong and had it removed (v5). Conclusion: generated fabric/hand foley has failed three times (patting =
  clapping, hiss = long sweep, shaped swish = scratchy); leave hand-on-fabric shots without foley.
- **Non-verbal sounds:** generate sniffs/hums/laughs as separate eleven_v4 tag takes with the same voices
  (`[sniffs] [sniffs again, doubtful] Hm.`), find the real bursts by energy, and keep only the sniffs and the spoken
  "Hm."/"Haha" (a burst where a tag word sits may be the tag read aloud). Keep them at the takes' own level so they
  match the voice; under the voice only where the picture shows it.
- **Burned-in bubble letters** (ALPHA AMYLASE / PROTEASE / LIPASE): find them per frame by colour (blue minus red),
  dilate, LaMa with pixel masks, then lay our Swedish word in a similar bubble style with the same fade.

## A competitor ad that reuses most of an earlier one (video81 = video78 with a new opening, December 2026)
- Match every frame of the new source against the old one (24x32 grey thumbnails, correlation): one long run at
  similarity 1.0 with a constant offset shows exactly where the shared part starts (here 17.9 s -> 25.0 s).
- Make only the new part, then append the finished Swedish version of the old ad from the same moment. Re-burn its
  captions from the caption-free picture (`pt/pic.mp4`) shifted to the cut, dropping lines said before the cut: a
  caption stays up until the next one starts, so cutting the burned-in delivery flashed the previous line.
- Match the new part's loudness to the old ad's dialogue (ebur128 on a voice-only stretch). Single-pass loudnorm
  undershot by 2 dB; use a gentle compressor + fixed gain instead.
