# Text-free Uproot footage

Competitor source videos (GitHub release tag = file name) with their burned-in captions and texts removed, saved
so later ads can reuse the footage without paying for text removal again. 720x1280, 23.98 fps.

| File | Source | Removed with | Still in the picture | Audio |
|---|---|---|---|---|
| `textfri_video62.mp4` | release `video62` (B14, technician scrapes) | LaMa | Uproot's "Black Friday Sale" lid sticker (42-45 s) and the Uproot end card (from ~58 s) | none |
| `textfri_video71.mp4` | release `video71` (B15, technician and the dog owner, 4:33) | LaMa (per-frame masks from `ocr_captions.py --mode bands`, then a second pass with masks widened to each box's real edges) | Uproot's blue end card with its offer text (270.0 s to the end); Uproot boxes and booth in the footage; slightly smeared box print where captions crossed product boxes (Affresh ~55.9 s, pallet 268.5-270 s) | original English voice + music |
| `textfri_video78.mp4` | release `video78` (AI-animated: cleaners, bacteria, technician; 2:55) | LaMa (caption masks widened to each caption's full width; fixed rectangles for "1 A HOME" 46.6-51.5 s and "2 FOOD" 55.1-60.1 s) | "PROTEASE"/"LIPASE" (bubble letters, ~130-137 s); "oxygen bleach" box labels and "1904" (89.9-94.7 s); OxiClean/Tide/PuraLoop/Affresh boxes; Uproot end card with its text (165.0 s to the end) | original English voices + music |
| `textfri_video79.mp4` | release `video79` (mother and daughter: AI-made scenes around real machine-cleaning footage, 2:24; 30 fps) | LaMa on the real footage 41.2-100.9 s (caption band, per-frame masks) plus pixel masks for the blue bubble-letter enzyme labels ALPHA AMYLASE / PROTEASE / LIPASE (74.9-82.5 s) | All captions on the AI scenes (0-41.2 s, 60.9-64.2 s, 82.9-86.1 s, 91.1-96.3 s, 100.9 s to the end), the red "She took it home to wash" banner (0-16.3 s), the Uproot box in the AI scenes and the Uproot end card (139.6 s to the end) | original English voices + music |
