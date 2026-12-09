# Underlag batch 10 (nya visuella krokar på de svenska vinnarna)

Verktygen som byggde `leverans/batch10/`. Metoden står i ad-video-localizer-lärdomarna under
"New visual hooks on a winner".

- `cfg.py`: föräldrarna (skarvpunkter Ta/Tv, nästa repliks start, paus, musikbädd och nivå, captionhöjd), de 15
  öppningarna (tagning, in/ut, rubrik), klipplistorna ur releaserna, textregler per release och handplockade captions.
  Sökvägarna pekar på sessionens scratchpad. Byt dem mot egna kopior av källorna nedan.
- `words.json`: ordtider (Scribe) för de tio rösttagningarna C1_t1 … C5_t2.
- `repeats.json`: var i varje musikbädd öppningstakterna upprepas (används när öppningen är längre än förälderns).
- `b10_shots.py`: klipper varje öppningsklipp ur sin release, hittar engelsk text (vita remsor, vit text med svart kant,
  fasta rutor, luckfyllnad) och tar bort den med LaMa.
- `b10_build.py`: bygger en annons: öppning, rubrik, captions, förälderns resterande bild och ljud, musik och .srt.
- `recheck.py`, `recheck_gaps.py`, `shotqa.py`, `qa_open.py`, `build_queue.py`: kontroller och kö.

Föräldrarna (filerna som `cfg.py` kallar `p_*.mp4`):
- video52: `leverans/norrtvatt_video52_danny_tekniker_sv.mp4` @ `claude/focused-hamilton-930j6d`
- video22: `leverans/norrtvatt_video22_sv.mp4` @ `claude/quirky-mayer-tsglxb`
- b6c4: `leverans/batch6_meta/C4_I1-b3C3_gummilisten/nb6_C4_H1_I1-b3C3_sv.mp4` @ `main`
- video39: `leverans/norrtvatt_video39_sv.mp4` @ `claude/quirky-mayer-tsglxb`
- mr9: `leverans/norrtvatt_maskinrent9_enzymer_sv.mp4` @ `main`

Klippen kommer ur GitHub-releaserna video11, video55, video57, video59–62, video64, video65 och video67.
b6 C4 saknade musikbädd på disk. Den återskapades ur de tolv batch 6-mixarna (minsta STFT-magnitud per bin, i 20 s-bitar).
