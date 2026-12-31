# Notes for Claude

- The user writes in Swedish, so answer in Swedish.
- For any video work, such as translating an ad video, a new voiceover, synced captions or swapping the
  script to the user's product, use the `ad-video-localizer` skill in `.claude/skills/ad-video-localizer/`
  and follow its SKILL.md step by step.
- Standing preferences for video work:
  - ElevenLabs `eleven_v4` with `language_code: "sv"` (the user confirmed v4 on 2026-11-04). Ask for the
    voice ID in every project.
  - Read the script in a few long takes, one per paragraph of 5-8 sentences (all hooks in the first take),
    and cut them into sentences (`split_takes.py` in the account's ad-video-localizer skill). Never
    generate one clip per sentence: it sounds robotic and like different people.
  - Speed the voice up only with `atempo` (the default in `build_voiceover.py`), never rubberband, which
    sounds robotic. Keep speed-ups at or under about 1.08.
  - Cover burned-in foreign text in the footage with white boxes holding black Swedish text.
  - Short pauses of about 0.2 s. Natural, flowing Swedish.
  - Never remove content the user wants to keep.
  - Captions are 1-3 words in Montserrat ExtraBold.
  - While the voice talks about the offer, show ONE offer image with every offer on it (clean, light, centred:
    the store's own NORRTVÄTT logo, product, black pill, offer, a small trust row), hold it as long as needed, then let the
    original footage continue. Never a quick series of product cards (user, 2026-11-09). Logo file:
    `.claude/skills/norrtvatt-iterations/assets/norrtvatt_logo.png` (from the norrtvatt.se header); never redraw it.
  - End an ad with a closing still in the same style that repeats the offer and norrtvatt.se (rating
    "4,8/5" and "15 000+ nöjda kunder" are confirmed). The voiceover does not need to mention it.
  - Never show images back to back (offer image, the original's own product card, closing still). Keep
    at least ~6 s of real footage between the offer image and the closing still; if there is less, end on the
    footage and skip the still. If the offer image would run into another image, cut it when the script moves
    on from the offer (e.g. at "Bättre pris än så här …") and return to the original clips (user, 2026-11-10).
  - Cut clips on the original's scene cuts: no slivers of another shot at the start or end of a clip.
  - Don't swap or blur footage because a brand shows: Uproot's box, Tide, OxiClean, Ariel or any other packaging in the
    footage is fine (user, 2026-12-11).
  - When we cut our own video from existing footage (new concepts, new edits, new hooks), follow the `broll-selection`
    skill in `.claude/skills/broll-selection/` (user, 2026-12-11): no shot twice and never the same frames twice ("on
    repeat"), show everything the script names, quick cuts but not jumpy, and search the whole footage library
    (`leverans/underlag/broll/`, all GitHub releases) so each ad gets fresh b-roll. Run `edl_dry.py` before rendering.
  - Deliver a preview in chat, full quality on GitHub and an .srt file.
- **The voice in every new-market version (NO, DK and any new language) flows from start to finish and is timed
  to the picture** (user, 2026-12-20, after several NO/DK ads "hackade" and "stammade" and one was not timed at
  all). Always start from this rule:
  - **No stutter:** no stop-start inside a paragraph, no two sentences on top of each other, no clipped words, no
    audible speed change between neighbouring sentences.
  - **Everything is timed. The Swedish video is the template:** each line is said while its picture is on screen,
    at the same moment as in the Swedish ad. Each Swedish sentence's start comes from its .srt.
  - **Pauses as in the Swedish:** about 0.2 s (the Swedish ads' median is 0.1-0.4 s). A longer pause goes only
    where the Swedish has one.
  - **Fit the length with the text, never with pauses or speed.** Before generating the voice, compare each
    translated paragraph's length with the Swedish paragraph. Shorten a translation that runs long and lengthen
    one that runs short, with natural phrasing and the same content. Tempo stays at 1.00-1.08 and the same within a
    paragraph.
  - **Gate:** after planning, run `check_vo_flow.py SENT_DIR SV_TXT` (in `.claude/skills/ad-video-localizer/scripts/`).
    Render only when it prints OK. On FAIL, rewrite the lines and generate a new paragraph take; never deliver a FAIL.
    Put each ad's gate line in the delivery report. `build_voiceover.py` refuses plans with overlapping sentences.
  - What went wrong in NO/DK batch 5 is in the batch 5 section below and in the `ad-video-localizer` lessons.
- For ad iterations (new versions, hooks or concepts from an existing ad, ad breakdowns, labeling
  winners, planning the next batch), use the `ad-iterations` skill for any brand. For Norrtvätt /
  Maskinrent / Uproot Clean, also use `norrtvatt-iterations`, which holds the brand facts, the ad
  catalogue and the iteration backlog.
- **Storytelling is the user's winning format** (user, 2026-12-14, after batch 12 C1): one person tells what happened in
  first person, with a concrete case, the repairman's lines as dialogue, and the mechanism told inside the story. Write
  new scripts that way, and give each line b-roll that shows exactly what it says.
- Authority is a requirement in every ad (Spencer's rule, confirmed by the user on 2026-11-04). Every
  brief names who says it and what proves it. The Uproot grandpa is only an example of authority; don't
  fixate on it.
- **Exception: Uproot ads made into Swedish 1:1** (user, 2026-11-23). These are not iterations. Copy the Uproot video
  exactly: same footage, cuts, structure, story and tone. Add authority only if the original has it.
  - Keep every clip, including clips where Uproot's box shows.
  - Replace the ending only when it is a long still of their box and offer: put our offer image there.
  - Don't add an offer image or closing still that the original lacks.
  - Upload sources as the next free GitHub release tag (`video48`, `video49` …).
- To remove watermarks, logos or burned-in text, or to restore or upscale images and video with Vmake, use the
  `vmake-skill` skill in `.claude/skills/vmake-skill/`. It is a paid API, so ask before uploading. Its keys are
  `MT_AK`/`MT_SK`, in environment variables or the gitignored `scripts/.env`.
- This repo is public. Never commit API keys or other secrets.

## The launch set: the 26 videos every new market gets (plus the four other winners)

These are the Norwegian ads in Ads Manager: "Ad account 3", campaign "CBO - Norrtvätt NO", ad sets A1 - Hero and
A2-A5 with ads C1-C5. That is 25 ads and 26 videos, because A2 C5 runs one ad in two formats. They were matched to
their files by length on 2026-11-19. Don't search Ads Manager or GitHub for them again.

- **Before every launch in a new market or language, make these 26 and the four other Swedish winners first, and
  nothing else,** unless the user names more. "Gör alla annonser på <språk>" and "gör lanseringsannonserna för
  <land>" mean these 30 videos.
  - The launch set holds only three of the seven winners (A1 C1-C3). The other four are b4 C2, b5 C2, b5.1 C3 and
    b5 C5 (next section). Every new market gets all seven winners (user, 2026-12-26).
  - Why: the first Danish launch had all seven in A1 - Hero (C1-C7). DE/NL/ES first got only three, and the user
    caught it.
- **Same ad, new language.** Keep the footage, content, offer and structure. Change only the language, brand
  name, currency and domain. Translate from the Swedish script, and use the Norwegian one as support. Scripts and
  .srt files sit next to the videos (`manus_*.txt`, same name `.srt`).
- **The voice flows and is timed like the Swedish** (user, 2026-12-20): see the voice rule under the standing video
  preferences above. Write each translation to the Swedish paragraph's length, and pass `check_vo_flow.py` before
  rendering.
- **Ask the user first,** before anything costs credits: the voices (gender and age per ad), the brand and
  product names, the price in local currency and the domain.
- **Already in Danish:** all 26 (2026-11-20), in `leverans/danmark/` on `claude/funny-rubin-truuco`: A1 C1-C3 are the
  winners b1 C3, b3 C3 and b3.1 C8, the other 22 are `nordvask_dk_<A?-C?>_da.mp4`. Only A2 C5's 9:16 version is missing.
- **Already in German, Dutch (NL + BE) and Spanish** (ScandiWash, EUR; 2026-12-26):
  - What: the 25 launch-set ads (A2 C5 only in 4:5) and the four other winners, 29 videos per language.
  - Where: `leverans/lansering_{de,nl,es}/scandiwash_<lang>_<A?-C?|b4-C2|b5-C2|b5.1-C3|b5-C5>.mp4` on
    `claude/funny-rubin-truuco`.
  - README: `leverans/lansering_de_nl_es_README.md`.

| Meta | Ad | Norwegian delivery (`leverans/`) @ branch | Swedish source (`leverans/`) @ branch | Length |
|---|---|---|---|---|
| A1 C1 | Maskinrent video 2 (= b1 C3) | `norrtvatt_maskinrent_video2_no.mp4` @ `claude/inspiring-feynman-uo7z24` | `norrtvatt_maskinrent_video2_sv.mp4` @ same | 4:49 |
| A1 C2 | video11 (= b3 C3) | `norrtvatt_video11_no.mp4` @ `claude/quirky-mayer-tsglxb` | `norrtvatt_video11_sv.mp4` @ same | 4:23 |
| A1 C3 | Maskinrent 7 (= b3.1 C8) | `nordvask_maskinren7_no.mp4` @ `claude/zealous-dijkstra-nzvyw0` | `norrtvatt_maskinrent7_sv.mp4` @ same | 3:42 |
| A1 C4 | Maskinrent 4, biofilm | `nordvask_maskinren4_biofilm_no.mp4` @ `main` | `norrtvatt_maskinrent4_biofilm_sv.mp4` @ `main` | 5:13 |
| A1 C5 | video32 | `norrtvatt_maskinrent_video32_no.mp4` @ `claude/inspiring-feynman-uo7z24` | `norrtvatt_maskinrent_video32_sv.mp4` @ same | 2:00 |
| A2 C1 | Three mistakes | `nordvask_tre_feil_no.mp4` @ `claude/ecstatic-thompson-it7k4c` | `norrtvatt_tre_misstag_sv.mp4` @ same | 2:20 |
| A2 C2 | Maskinrent 2 | `nordvask_maskinren2_no.mp4` @ `claude/ecstatic-thompson-it7k4c` | `norrtvatt_maskinrent2_sv.mp4` @ same | 2:15 |
| A2 C3 | Maskinrent 1 | `nordvask_maskinren_no.mp4` @ `claude/ecstatic-thompson-it7k4c` | `norrtvatt_maskinrent_sv.mp4` @ same | 1:50 |
| A2 C4 | Maskinrent 3, 30 s version | `nordvask_maskinren3_no.mp4` @ `claude/focused-hamilton-930j6d` | `norrtvatt_maskinrent3_sv.mp4` @ same | 0:30 |
| A2 C5 | video25, sale ends (4:5 and 9:16) | `nordvask_video25_salget_slutter_no.mp4` (4:5) @ `claude/focused-hamilton-930j6d`; the 9:16 version is only in Meta | `norrtvatt_video25_rean_slutar_idag_sv.mp4` @ same | 0:20 |
| A3 C1 | video5 | `norrtvatt_video5_no.mp4` @ `claude/quirky-mayer-tsglxb` | `norrtvatt_video5_sv.mp4` @ same | 4:05 |
| A3 C2 | Maskinrent 4 | `nordvask_maskinren4_no.mp4` @ `claude/zealous-dijkstra-nzvyw0` | `norrtvatt_maskinrent4_sv.mp4` @ same | 4:09 |
| A3 C3 | Maskinrent 3, 4-minute version | `nordvask_maskinren3_no.mp4` @ `claude/zealous-dijkstra-nzvyw0` | `norrtvatt_maskinrent3_sv.mp4` @ same | 4:00 |
| A3 C4 | video15 | `norrtvatt_video15_no.mp4` @ `claude/quirky-mayer-tsglxb` | `norrtvatt_video15_sv.mp4` @ same | 2:00 |
| A3 C5 | video14 | `norrtvatt_video14_no.mp4` @ `claude/quirky-mayer-tsglxb` | `norrtvatt_video14_sv.mp4` @ same | 1:25 |
| A4 C1 | Maskinrent 6 | `nordvask_maskinren6_no.mp4` @ `claude/zealous-dijkstra-nzvyw0` | `norrtvatt_maskinrent6_sv.mp4` @ same | 0:59 |
| A4 C2 | Maskinrent 5 | `nordvask_maskinren5_no.mp4` @ `claude/zealous-dijkstra-nzvyw0` | `norrtvatt_maskinrent5_sv.mp4` @ same | 0:56 |
| A4 C3 | Maskinrent 3, UV test | `nordvask_maskinren3_uvtest_no.mp4` @ `main` | `norrtvatt_maskinrent3_uvtest_sv.mp4` @ `main` | 1:42 |
| A4 C4 | Maskinrent 8 | `nordvask_maskinren8_no.mp4` @ `claude/zealous-dijkstra-nzvyw0` | `norrtvatt_maskinrent8_sv.mp4` @ same | 1:02 |
| A4 C5 | Maskinrent 5, three mistakes | `nordvask_maskinren5_trefeil_no.mp4` @ `main` | `norrtvatt_maskinrent5_tremisstag_sv.mp4` @ `main` | 2:16 |
| A5 C1 | video31 | `norrtvatt_maskinrent_video31_no.mp4` @ `claude/inspiring-feynman-uo7z24` | `norrtvatt_maskinrent_video31_sv.mp4` @ same | 4:29 |
| A5 C2 | video23 | `norrtvatt_maskinrent_video23_no.mp4` @ `claude/inspiring-feynman-uo7z24` | `norrtvatt_maskinrent_video23_sv.mp4` @ same | 1:46 |
| A5 C3 | Maskinrent 6, mold | `nordvask_maskinren6_mugg_no.mp4` @ `main` | `norrtvatt_maskinrent6_mogel_sv.mp4` @ `main` | 1:40 |
| A5 C4 | video30, NASA enzymes | `nordvask_video30_nasa_enzymer_no.mp4` @ `claude/focused-hamilton-930j6d` | `norrtvatt_video30_nasa_enzymer_sv.mp4` @ same | 4:08 |
| A5 C5 | video33, service technician | `nordvask_video33_servicetekniker_no.mp4` @ `claude/focused-hamilton-930j6d` | `norrtvatt_video33_servicetekniker_sv.mp4` @ same | 6:39 |

**Text-free originals (GitHub releases, checked frame by frame on 2026-11-20).** Most launch-set ads are the original
footage from a release with Swedish captions, labels and cards added on top, on the same timeline. Start from the
release instead of removing the Swedish text with Vmake; only the Swedish overlays (labels, offer cards, end cards)
have to be rebuilt in the new language (diff the Swedish delivery against the release to find them):
A1 C4 `video9`, A2 C1 `video4`, A2 C2 `maskinrent2`, A2 C3 `video1`, A2 C4 `video3`, A3 C2 `video10`, A3 C3 `video6`,
A3 C4 `video15`, A3 C5 `video14` (480x832, the Swedish is upscaled), A4 C1 `video13`, A4 C2 `video12` (480x848),
A4 C3 `video8`, A4 C4 `video18`, A4 C5 `video17`, A5 C2 `video23` (the Swedish ends 2.4 s earlier; it has burned-in
English caption pills), A5 C3 `video19`. A3 C4's Swedish edit replaces 14.4-17.9 s and slows 105.4-108 s of `video15`.
A1 C5 is a re-cut of `video32` (120 of 131 s; later segments shifted by about 3 and 7.6 s), and `video32` has English
captions and labels: start from the Norwegian delivery instead (same edit, Norwegian labels are closest to Danish). A2 C5 does not match
`video25` frame for frame. A5 C4, A5 C5, A3 C1 and A5 C1 were not checked (their Danish versions came from Vmake).

`nordvask_maskinren3_no.mp4` and `norrtvatt_maskinrent3_sv.mp4` exist in two different ads under the same name.
Take the 30 s one from `claude/focused-hamilton-930j6d` (A2 C4) and the 4-minute one from
`claude/zealous-dijkstra-nzvyw0` (A3 C3).

## The seven Swedish winners

When the user asks for "the winners" or "all winning ads", use exactly these seven.

A launch in a new market gets all seven (user, 2026-12-26):
- b1 C3, b3 C3 and b3.1 C8 are already in the launch set as A1 C1-C3.
- Make b4 C2, b5 C2, b5.1 C3 and b5 C5 together with the launch set.

The notes below apply to all seven. The seven
were checked against the live ads in Ads Manager on 2026-11-19, and the length and content match. Don't search
Ads Manager or GitHub for them again. Each source is a finished Swedish delivery: footage, Swedish voice, music
and burned-in captions. Fetch it with `git show <branch>:<path>`. The script and the .srt sit next to the mp4
(`manus_*.txt`, same name `.srt`).

| Meta name | Swedish delivery (path @ branch) | Swedish script | Length, size | Speaker |
|---|---|---|---|---|
| b4 C2 (breakthrough) | `leverans/norrtvatt_video22_sv.mp4` @ `claude/quirky-mayer-tsglxb` | `manus_video22.txt` | 3:48, 1080x1920 | man |
| b1 C3 | `leverans/norrtvatt_maskinrent_video2_sv.mp4` @ `claude/inspiring-feynman-uo7z24` | `manus_norrtvatt_video2.txt` | 4:49, 1080x1908 | man |
| b3.1 C8 | `leverans/norrtvatt_maskinrent7_sv.mp4` @ `claude/zealous-dijkstra-nzvyw0` | `manus_maskinrent7.txt` | 3:42, 1080x1368 | man |
| b3 C3 | `leverans/norrtvatt_video11_sv.mp4` @ `claude/quirky-mayer-tsglxb` | `manus_video11.txt` | 4:23, 1080x1908 | man |
| b5 C2 | `leverans/norrtvatt_vsl_reparator.mp4` @ `claude/video-editing-15noqg` | `manus_vsl_reparator.txt` | 3:30, 720x1280 | man |
| b5.1 C3 | `leverans/norrtvatt_video43_tre_enzymer_sv.mp4` @ `claude/focused-hamilton-930j6d` | `manus_video43_tre_enzymer.txt` | 3:51, 720x1280 | woman 30-40 |
| b5 C5 | `leverans/norrtvatt_maskinrent9_enzymer_sv.mp4` @ `claude/funny-rubin-truuco` | `manus_maskinrent9_enzymer.txt` | 0:53, 720x1280 | woman |

- **Ask the user for the voices.** In Danish, the five men's ads used one man aged 40-50, b5.1 C3 a woman aged
  30-40 and b5 C5 a woman aged 40-50.
- **Translate from the Danish scripts** in `leverans/danmark/manus/`. Each has the Danish line with the Swedish
  line under it, 1:1 with the Swedish .srt sentences. Brand and offer are already swapped there.
- **Music beds** for all seven, cut to start at 0 s of each ad, are in `leverans/underlag/musik_vinnare/`.
  - b3.1 C8 loops every 53.058 s and b5.1 C3 every 136.0 s.
  - b1 C3's file has no music, but the live ad does. `musik_b1-C3.mp3` was extracted from the live ad.
  - Match the Swedish voice/music ratio, then loudness-match the result to the Swedish ad (about −15 LUFS).
- **Text-free footage is ready:** `leverans/underlag/textfri_vinnare/textfri_<ad>.mp4`. These are the seven
  winners with the Swedish captions removed by Vmake. They have no audio and are packed to about 93 MB each. Start
  from these; don't spend Vmake credits again. The notes below say what is still left in them.
- **Text removal:** Vmake `SKM0002` removes the captions.
  - It leaves empty boxes where b5 C2's FÖRE/EFTER labels were (2:41-2:44, boxes at x 177 and 550, y 914 in
    720x1280). Put the new language's labels there.
  - b5 C2 ends on the Swedish Maskinrent product card (3:24.6 to the end). Replace it with the market's product
    image.
  - b5.1 C3 ends on a Swedish closing card (3:47.5 to the end). Replace it with a closing card in the market's
    language.
  - In `textfri_b4-C2`, Vmake smeared the text on the packaging in the footage. Use
    `leverans/underlag/textfri/textfri_37_b4-C2_forpackningar.mp4` instead: it is the Swedish footage, with the
    Vmake version only in the caption bands.
- **Caption height** (`--y`): b4 C2 0.714, b5 C2 0.652, b5.1 C3 0.645, the rest 0.75.
- **Method:** see "Danish versions" in `.claude/skills/ad-video-localizer/references/lessons.md`.
  - The Danish delivery is `leverans/danmark/`.
  - The tools for the DE/NL/ES versions (overlays, the b4 C2 composite, mixing, rendering) are in
    `leverans/underlag/lansering_de_nl_es/vinnare/`.

## Before any work on an existing Swedish ad

Read `leverans/underlag/sv_annonser_index.md` first. It lists:
- each Swedish ad's source, voice, music, caption height and overlays;
- the text-free versions;
- release download via REST, the bulk ElevenLabs node workflow and the resumable LaMa queue;
- the overlay tools (`leverans/underlag/nodk_batch3/`).

Every caption cleaning is saved to `leverans/underlag/textfri/` right away (user, 2026-12-09). Look there before
cleaning anything.

## Norwegian versions

All 26 ads in the launch set exist in Norwegian; their files are in the launch-set table. The old closed list of
four (2026-10-27) is part of the set. The original competitor footage for those four is in the GitHub releases
`video8` (Maskinrent 3, UV test), `video9` (4, biofilm), `video17` (5, three mistakes) and `video19` (6, mold).

## NO batch 2 (2026-11-20)

Seven more Swedish ads exist in Norwegian:
- **Files:** `leverans/norge_batch2/Norrtvätt NO batch 2 - C1.mp4` to `C7.mp4` on `claude/funny-rubin-truuco`, each with an
  .srt and a script.
- **Sources:** the README there maps each file to its Swedish source file and its Meta ad (b4 C2, b6 C4 H1, b5 C2,
  b5.1 C3, b6 C3 H3, b5 C5, b5 C6).
- **Voices:** "Norsk äldre man 55-60 år" `iWsqLB1KXhKYZqry79ma` for men, "medelålders kvinna - NO" `wmWNq8zv8Au6slnVf0MZ`
  for women.

## "Dags för nästa batch": which ads are next, in every market (checked 2026-12-20)

`leverans/underlag/sv_annonser_nodk_kontroll.md` lists every Swedish video ad in Meta upload order, the Swedish film
behind it and its NO/DK version, and holds the queue. When the user writes "dags för nästa batch" (any market), take the
next 15 from that order without asking which ones, and update the file afterwards.
- **NO and DK:** batch 1-7 are done (batch 7 on 2026-12-31). Next, in this order (user, 2026-12-20):
  - **NO/DK batch 8 (next):** b10 C5 H3, b11 C1 H1 to b11 C5 H2. **New concepts with their own landing pages and primary texts.**
  - **NO/DK batch 9:** b11 C5 H3 (**new concept**), b12 C1-C5 (video68, 74, 56, 72, 71), b12.1 C1-C5 (video77, 75, 73, 76,
    70), b12.2 C1-C4 (video78, 80, 79, 81).
  - After that: new Swedish ads in upload order. Next in Sweden is our batch 12 concepts (`leverans/batch12/`, 15 ads), set
    up as "ny batch 13 – C1 (Hundfilten)" … "ny batch 13 – C5 (Näsblind)" (user, 2026-12-20), with their own landing pages.
    The 14 videos titled "Maskinrent SE Ny batch 13 - C1–C14" in Norrtvatt 1 are not those: they are re-uploads of
    ny batch 12, 12.1 and 12.2 (same lengths to the millisecond).
- **A new market:**
  - First, the 26 launch-set ads and the four other winners (b4 C2, b5 C2, b5.1 C3, b5 C5; both sections above).
  - Then the same Swedish order from the top of the file. Skip ads already made, Black Friday, K1-K4 and duplicates.
  - Note each market's progress in the file.
- **Say it straight away when concept ads with their own landing pages and primary texts are up** (user, 2026-12-20,
  "detta är viktigt"). Before starting any batch, check whether it holds such ads, and if it does, tell the user in the
  first reply, before production starts, so they can have the market's landing pages and primary texts made in time.
  Today that is the batch 11 concepts (NO/DK batch 8 and the first ad of batch 9): pages and texts in
  `leverans/batch11/landningssidor_b11_brief.md` and `leverans/batch11/primartexter_b11.md` @ `claude/kind-hopper-3latmk`.
  Later it is the batch 12 concepts (Swedish "ny batch 13": Hundfilten, Torkställningen, Lakanen, Fjorton mil, Näsblind;
  `leverans/batch12/landningssidor_b12_brief.md` and `annonstexter_b12.md`; all five Swedish pages live on 2026-12-20), and
  any later concept batch with its own pages. The other ads use the standard product page and the usual text (batch 10 keeps its parents' text and page).
- **Order = Meta upload order** (ad set start date, then C number) in "Norrtvatt 1", where the Swedish ads were rebuilt on
  2026-11-29; the original dates before that are in the Ad account 3 export (`meta/annonsstruktur/` @
  `claude/kind-hopper-3latmk`). Not the order the files were made.
- **Identify each ad by its Meta video length** (`ads_get_ad_videos`; Ad account 3 still answers for its videos) matched
  to the Swedish file's ffprobe length. Never by file name: "Maskinrent 3/7/8" and "video65" each name several ads. That
  name clash is why b4.1 C9 (Maskinrent 7, tvättomaten) and b5 C1 (Maskinrent 8, tvättknep) were missed in batch 3.
- Black Friday ads and K1-K4 (September tests, no files in the repo) are skipped (user, 2026-12-20).

## DK batch 2 (2026-11-25)

The same seven ads in Danish: `leverans/danmark_batch2/Nordvask DK batch 2 - C1.mp4` to `C7.mp4` on
`claude/funny-rubin-truuco`, each with an .srt and a script. C1, C3, C4 and C6 are the existing Danish b4 C2, b5 C2,
b5.1 C3 and b5 C5 (same files as in `leverans/danmark/`); C2, C5 and C7 are new. The README there maps each file to its
Swedish source. Voices as the other Danish ads: "dansk man 40-50 år" `Fc1E2eP0cRA7NC70Jdgt` (C2, C5), "dansk kvinna
40-50 år" `B1bvPObPV34zuzdnfbgb` (C7).

## NO/DK batch 3 (2026-12-10)

The first 15 Swedish ads (in creation order) that had no Norwegian or Danish version are now in both languages:
- **Files:** `leverans/norge_batch3/Nordvask NO batch 3 - C1.mp4` to `C15.mp4` and `leverans/danmark_batch3/Nordvask DK batch 3 -
  C1.mp4` to `C15.mp4` on `claude/funny-rubin-truuco`, each with an .srt; scripts in `manus/`. The READMEs there map each file to
  its Swedish source.
- **Text-free versions** of all of them are in `leverans/underlag/textfri/`; tools, overlay specs and lessons in
  `leverans/underlag/nodk_batch3/` and `leverans/underlag/sv_annonser_index.md`.
- "Höstrea" became "salg" / "udsalg" (user, 2026-12-09).

## NO/DK batch 4 (2026-12-13)

The next 15 Swedish ads after batch 3 (b6 C2 H1–H3, b6 C3 H1–H2, b6 C4 H2–H3, b6 C5 H1–H3, b7 C1 H1–H3, b7 C2 H1–H2) are
in both languages:
- **Files:** `leverans/norge_batch4/Nordvask NO batch 4 - C1.mp4` to `C15.mp4` and `leverans/danmark_batch4/Nordvask DK batch 4 -
  C1.mp4` to `C15.mp4` on `claude/funny-rubin-truuco`, each with an .srt; scripts in `manus/`. The READMEs map each file to its
  Swedish source.
- **Skipped:** the Black Friday ads (`leverans/blackfriday/`); they are Black Friday versions of winners that already exist in
  NO/DK, and the offer has ended. The next batch starts with b7 C2 H3.
- **Tools and lessons:** `leverans/underlag/nodk_batch4/` (frame-by-frame rebuild from clean sources, the video22 English text,
  ffmpeg seek off by one frame, the batch 6 music loop).

## NO/DK batch 5 (2026-12-18)

The next 15 Swedish ads in Meta upload order (b7 C2 H3, b7 C3 H1–H3, b7 C4 H1–H3, b7 C5 H1–H3, ny batch 8 C1–C5 = video55,
video48, video53, video54, video49) are in both languages:
- **Files:** `leverans/norge_batch5/Nordvask NO batch 5 - C1.mp4` to `C15.mp4` and `leverans/danmark_batch5/Nordvask DK batch 5 -
  C1.mp4` to `C15.mp4` on `claude/funny-rubin-truuco`, each with an .srt; scripts in `manus/`. The READMEs map each file to its
  Swedish source. The next batch is NO/DK batch 6 in `leverans/underlag/sv_annonser_nodk_kontroll.md` (it starts with two missed ads).
- **Text-free copies** of the five batch 8 ads: `leverans/underlag/textfri/textfri_21_video55` to `textfri_25_video49`.
- **Danish** says "FRI FRAGT" and shows shopnordvask.dk; Norwegian end cards have no domain.
- **Tools and lessons:** `leverans/underlag/nodk_batch5/` (swapping text on moving cards and end cards frame by frame,
  tracked badges, pill masks, rescuing a LaMa part after a full disk; `.git` is about 30 GB, so move finals into the repo
  instead of copying them).
- **The voice fails the flow rule (found 2026-12-20; every ad fails `check_vo_flow.py`).** `plan_on_reference.py` put
  every sentence on its Swedish start:
  - **Long pauses.** Where the translation read faster than the Swedish, the planner filled the slack with pauses of
    0.7-1.2 s. In DK C2-C4 that is 35-37 of 56 pauses, where the Swedish has about 0.2 s, so the voice stops and starts.
    NO C2-C4 have 13-14 such pauses.
  - **Too long, not timed.** The Norwegian video55 (NO C11) ran far longer than the Swedish. The planner hit tempo
    1.08 and still put eight sentences on top of each other (two voices at once from 4:19), up to 25 s off the
    picture. DK C11 is up to 7.5 s off. NO C14 has three small overlaps and is up to 3.3 s off.
  - **Not redone:** the user chose to keep batch 5 as it is (2026-12-20). The rule applies from the next batch on.

## NO/DK batch 6 (2026-12-26)

The next 15 Swedish ads in Meta order (b4.1 C9, b5 C1, b8.1 C1–C5 = video50, 52, 51, 58, 57, b9 C1–C5 = video60, 63, 61,
64, 62, b9.1 C1–C3 = video59, 67, 65) are in both languages:
- **Files:** `leverans/norge_batch6/Nordvask NO batch 6 - C1.mp4` to `C15.mp4` and `leverans/danmark_batch6/Nordvask DK batch 6 -
  C1.mp4` to `C15.mp4` on `claude/funny-rubin-truuco`, each with an .srt; scripts with each ad's `check_vo_flow.py` line in
  `manus/`. The READMEs map each file to its Swedish source. Every voice passes the flow gate (overlap 0, off picture 0).
- **Text-free copies:** `leverans/underlag/textfri/textfri_38_mr7tvatt` to `textfri_44_video59`. video58 is built on
  `textfri_08_mr10video37` (same film and timeline).
- **Tools and lessons:** `leverans/underlag/nodk_batch6/` (tracked Facebook cards in b4.1 C9, the text ad video62, styled
  labels with `labelgen.py`, hiding captions where the Swedish shows the text as a box, captions moved off end cards).

## NO/DK batch 7 (2026-12-31)

The next 15 Swedish ads in Meta order (b9.1 C5 = video65 morfar Cooper, b10 C1 H1 to b10 C5 H2) are in both languages:
- **Files:** `leverans/norge_batch7/Nordvask NO batch 7 - C1.mp4` to `C15.mp4` and `leverans/danmark_batch7/Nordvask DK batch 7 -
  C1.mp4` to `C15.mp4` on `claude/funny-rubin-truuco`, each with an .srt; scripts with each ad's `check_vo_flow.py` line in
  `manus/`. The READMEs map each file to its Swedish source. Every voice passes the flow gate (overlap 0, off picture 0).
- **b10 ads:** the Swedish nb10 opening (Swedish words removed, NO/DA headline in a box at least as big as the Swedish one),
  then the NO/DA parent from the same frame, its captions redone; the whole voice is re-read on the Swedish timeline.
  C3 keeps the parent's 50 % offer and C5 its 999 kr line, as the Swedish nb10 ads do.
- **Tools and lessons:** `leverans/underlag/nodk_batch7/` (the b10 build, a parent caption moved onto the affresh logo,
  the rebuilt batch 6 music bed, Cooper's NO/DA graphics and closing still).

## Batch 11: new concepts for audiences without pets (2026-12-10)

Five new concepts (C1–C5), not iterations. Everything is in `leverans/batch11/` on `claude/funny-rubin-truuco`. Read its
README first: file list, build order, the user's decisions and the landing page for each concept.
- **Status:** all 15 ads (C1–C5, H1–H3) are delivered (2026-12-10). C5 was rebuilt on 2026-12-11 with fewer repeated
  b-rolls and the two drain hoses from `video32` side by side for the before/after water (UTAN / MED TABLETT).
- **Voices** (eleven_v4, `sv`): C1–C3 `PLzKW5f9DmyCn5Vot26M`, C4 `LzJuwbGODHbc1VvzbMrf`, C5 `OvO33bxTqNfwQfoR6mVh`.
- **No eleven_v4 audio tags.** They made the voice change tempo and almost shout. Measure every voice with
  `voice_stats.py` and `f0_windows.py` in `leverans/underlag/batch11/tools/` before building the picture.
- **C4** needs 6–8 new clips of baby clothes with no children in frame. The user approved generating them with
  Higgsfield.
- **Landing pages:** each concept has its own page, and an ad links only to its concept's page. They are built in
  another session from `landningssidor_b11_brief.md`. Do not build or change store pages from here.
- **Offer in all five:** two packs, "40 % rabatt", 619 kr, lasts two years (the user's decision; the real discount is
  about 38 %).
- **Other markets:** batch 11 is NO/DK batch 8 (and the first ad of batch 9). Tell the user as soon as it is up, before any
  production, so the market's landing pages and primary texts can be made (see "Dags för nästa batch" above).

## Batch 12: new concepts from the core buyer (2026-12-14)

Five new concepts (C1–C5) built on who buys most and on that buyer's everyday life right now. Everything is in
`leverans/batch12/` on `claude/funny-rubin-truuco`. Read its README first.
- **Status:** all 15 ads (C1–C5, H1–H3) are delivered (2026-12-14), each with an .srt, as
  `leverans/batch12/C#_<name>/nb12_C#_H#_<name>_sv.mp4`. Voices (eleven_v4, `sv`): C1 and C3 `UPl4IVQHmNGPUn6Qs7Uf`, C2 and
  C4 `PLzKW5f9DmyCn5Vot26M`, C5 `LzJuwbGODHbc1VvzbMrf`. No new Higgsfield clips. Voice, edit lists and tools:
  `leverans/underlag/batch12/`. C1's voice is `UPl4IVQHmNGPUn6Qs7Uf` ("äldre kvinna 60+ - SE"); its main footage is `video64`, cleaned as
  `leverans/underlag/textfri/textfri_17_video64.mp4`.
- **Ad copy and landing pages (2026-12-15):** `annonstexter_b12.md` has one primary text and the headlines per concept.
  `landningssidor_b12_brief.md` is the build brief for one landing page per concept (C1 too), with stills in
  `landningssidor/bilder/`. The pages are built in another session, on Ark, like the five live batch 11 pages. Do not
  build or change store pages from here.
- **Other markets:** these concepts have their own landing pages and texts too. When they are live in Sweden and come up
  in another market's queue, tell the user straight away (see "Dags för nästa batch" above).
- **Core buyer:** a woman aged 55–64 with a dog, in a house in a small town or the countryside. Batch 11's concepts
  were untested when batch 12 was written, so batch 12 does not build on their results.
- **Concepts:** C1 Hundfilten, C2 Torkställningen, C3 Lakanen, C4 Fjorton mil, C5 Näsblind. Build order C1, C2, C5,
  C4, C3; make C1 H1 first and let the user see it.
- **Store data comes from Ark, not Shopify** (user, 2026-12-14): the store is hosted on Ark (subdomain `norrtvatt`).
  Use the Ark connector for orders, visitors and sales, and Meta's breakdowns for age and gender. Never put customer
  details from order exports in the repo; write only shares and direction, and keep figures in kronor in the chat.
