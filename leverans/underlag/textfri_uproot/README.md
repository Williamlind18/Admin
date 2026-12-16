# Text-free Uproot footage

Competitor source videos (GitHub release tag = file name) with their burned-in captions and texts removed, saved
so later ads can reuse the footage without paying for text removal again. 720x1280, 23.98 fps.

| File | Source | Removed with | Still in the picture | Audio |
|---|---|---|---|---|
| `textfri_video62.mp4` | release `video62` (B14, technician scrapes) | LaMa | Uproot's "Black Friday Sale" lid sticker (42-45 s) and the Uproot end card (from ~58 s) | none |
| `textfri_video71.mp4` | release `video71` (B15, technician and the dog owner, 4:33) | LaMa (per-frame masks from `ocr_captions.py --mode bands`, then a second pass with masks widened to each box's real edges) | Uproot's blue end card with its offer text (270.0 s to the end); Uproot boxes and booth in the footage; slightly smeared box print where captions crossed product boxes (Affresh ~55.9 s, pallet 268.5-270 s) | original English voice + music |
