---
name: broll-selection
description: Rules and tools for choosing b-roll when we cut our own videos from existing footage - new concepts, new ads built from the text-free winners, iterations with a new edit, hooks. Covers no repeated or looped clips, every line of the script shown in the picture, pacing that is quick but not jumpy, and searching the whole footage library (all GitHub releases and text-free files) by text with CLIP. Use it whenever an edit list (EDL) is written or changed for a Norrtvätt/Maskinrent video, also in Swedish - 'nya koncept', 'bygg videon', 'välj klipp', 'b-roll', 'klipplista', 'hitta ett klipp där', 'byt klipp'.
---

# B-roll selection for our own videos

The user's rules from 2026-12-11, after batch 11. They apply to every video we cut ourselves from existing footage
(new concepts, iterations with a new edit, new hooks). They do not apply to 1:1 translations of an existing ad, which
keep the original edit.

## The rules

1. **No shot twice in the same video.** Each source shot (the footage between two scene cuts) is used once. The only
   exception is a deliberate callback the script itself makes ("det var det som låg i hinken"), at most one per video
   and at least 60 s apart. Hooks use shots that the body does not use, so the opening is not shown again seconds later.
2. **Never on "repeat".** The same frames must never play twice. A loop usually happens when the next line's in-point
   lies inside footage the previous line already showed, or when a short shot is stretched to fill a long line. If a
   line is longer than its shot, add a second fitting shot. Do not slow it below 0.85 or let it run on into the next
   shot of the source.
3. **The picture shows what the script says.** For every sentence, list the concrete things and actions it names
   (a hose, a bucket, brown water, the detergent drawer, a store shelf, the wife, towels, a tablet going in) and pick a
   shot that shows them. Write the line, the visual and the source shot in the edit list as a comment. A line with no
   matching shot gets a search in the library (below). If nothing exists, propose a Higgsfield clip to the user
   (it costs credits).
4. **Quick, not jumpy.** Cuts between b-rolls are good, but not too many in a short time.
   - Aim for 1.5–3.5 s per shot; the average over a video should be about 2–3 s.
   - Nothing under 1.0 s on screen, except a deliberate quick montage of at most three shots.
   - No more than 2 cuts in any 2-second window.
   - A segment must not run across a source scene cut into an unrelated shot. Choose the in-point so the line stays
     inside one shot, or plan the next shot.
5. **Use the whole library.** There are 65 releases plus the text-free files on GitHub. Search them for every line
   before reusing the few shots we always use. More different b-roll also makes the ads in a batch look different from
   each other: avoid using the same shot in more than two ads of a batch when there is an alternative.
6. **Brands in the footage are fine** (Uproot's box, Tide, OxiClean, Ariel). Never swap or blur a shot for that reason.

## The library: find footage by description

`leverans/underlag/broll/`:
- `sources.tsv` lists every source: all GitHub releases (identical duplicates skipped), the text-free winners
  (`textfri_vinnare/`), the text-free Swedish ads (`textfri/`) and the Higgsfield clips.
- `index.jsonl` + `emb.npy` hold one row per shot (long shots every ~3 s) with a CLIP image embedding. `sheets/` has a
  tile per row.
- Search in English, with a short concrete picture description:

  ```bash
  cd leverans/underlag/broll
  python3 search.py "two drain hoses side by side, dirty brown water" -k 24 --out <scratchpad>/hits.jpg
  ```

  It prints source, shot start-end and score, and writes a result sheet. Look at the sheet; CLIP finds candidates,
  your eyes choose. `--source NAME` limits it to one source.
- **Cut from the text-free version when there is one.** Releases often have burned-in English captions or labels.
  The text-free winners and `textfri/*` share the timeline of their Swedish delivery (see
  `leverans/underlag/sv_annonser_index.md` and `leverans/underlag/textfri/README.md`). For a shot that only exists with
  text in it, remove the text with LaMa (as for the hoses in `textfri_16_video32_slangar.mp4`) and save the clean
  clip to `leverans/underlag/textfri/` right away.
- New footage (a new release, a new Higgsfield clip): add a row to `sources.tsv` and run
  `python3 build_library.py --only NAME`. It downloads releases with `gh api`, finds the scene cuts, embeds each shot
  and appends to the index. It needs `transformers` (CLIP ViT-B/32 from Hugging Face); do not install `open_clip`,
  whose torchvision does not match this torch.

## Before rendering: check the edit list

`leverans/underlag/batch11/tools/edl_dry.py CONCEPT_DIR H1` computes the cut exactly like `build_picture.py`, without
rendering. It reports:
- `LOOP` (the same frames twice): must be 0.
- `REPEAT` (the same shot again later): 0, or the one deliberate callback.
- `JUMP` (two parts of one shot back to back): fine only when it reads as a continuation.
- `SHORT` (under 1.0 s on screen), `BUSY` (3+ cuts in 2 s) and `SLOW` (stretched below 0.85): fix them.

Extra sources (e.g. `F` = the hose clip) go in `CONCEPT_DIR/sources.json` with a cut file in `CONCEPT_DIR/cuts/`.
After the picture is built, `shots_sheet.py` shows one frame per distinct shot. Look at it for wrong content and for
shots that drift into something unrelated.

## Process for a new video

1. Write the sentence → visual table from the script before choosing any footage (rule 3).
2. For each visual, search the library and pick from the result sheets. Prefer shots not yet used in this batch.
3. Write the edit list, then run `edl_dry.py` for every hook until LOOP = 0, REPEAT ≤ 1 and no SHORT, BUSY or SLOW
   rows remain.
4. Build, check the shot sheet, then finish (captions, labels, music) as in `ad-video-localizer`.
