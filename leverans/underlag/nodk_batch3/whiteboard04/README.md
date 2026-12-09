# Ad 04 (video29 whiteboard) in Norwegian and Danish

Built 2026-12-09 from the whiteboard scripts in `.claude/skills/ad-video-localizer/scripts/whiteboard/` @
`claude/quirky-mayer-tsglxb` (copied here; `imageio_ffmpeg` swapped for plain `ffmpeg`).

1. Release `video29` → `dl/src_orig.mp4`; font Patrick Hand → `hfonts/Patrick_Hand.ttf`
   (raw.githubusercontent.com works; github.com/raw is blocked). `apt-get install tesseract-ocr`,
   `pip install pytesseract fonttools`.
2. `OMP_THREAD_LIMIT=1 python3 ocr_all.py 214 1773 ocr/all.jsonl`, `python3 motion.py` (zero motions with
   phase-correlation response < 0.05 and the bogus jump at frame 217), `track.py`, `track_manual.py`,
   `WB_LANG=no python3 anim_pass1.py` (show.json is language-independent).
3. `items.py` = `items_video29.py` + a footer that puts `items_tr.py`'s NO/DA text in the `sv` field
   (`WB_LANG=no|da`) and drops items equal to the English (AMYLASE, PROTEASE, LIPASE).
4. `WB_LANG=no python3 wb_render.py ../nodk/clean/04_video29_clean.mp4 wb04_no.mp4`:
   - the Swedish delivery = video29 frame for frame up to SV frame 1660, then +63 frames (a cut);
     whiteboard = SV frames 214–1709;
   - removes the animation's own black captions (rows 806–842 at 720x1280): glyph components fully inside
     those rows are inpainted; where the hand or pen crosses the rows (57 frames), the rows come from the
     LaMa-cleaned Swedish frame;
   - renders the NO/DA lines and upscales to 1080x1920 over the LaMa clean of the Swedish ad.
5. Title box 0–8.967 s: `cards/title04_LANG.png` (colour 156,221,227, box 166,384–909,531, radius 17,
   Montserrat Bold 34, text colour 13,15,19, lines at cap tops 416/468).
6. Offer 78.9–84.4 s: `offer04.py LANG` inpaints the Swedish lines (rendered at their measured size and
   baseline, IoU 0.83–0.91) and writes KJØP 2 / KØB 2, fri fragt (DA), Fire pakker, 30 dagers/dages
   pengene-, tilbake/tilbage-garanti. FÅ 2 GRATIS and NO "fri frakt" stay as they are.
