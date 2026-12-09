# Textfria svenska annonser (svenska captions bortrensade)

Spara varje ny rensning här direkt när den är klar (användaren, 2026-12-09), så att ingen video rensas två gånger.
Filerna har samma tidslinje som den svenska leveransen, inget ljud, och är packade till ≤ 95 MB.
Se även `leverans/underlag/textfri_vinnare/` (de sju vinnarna, Vmake) och `leverans/underlag/sv_annonser_index.md`.

| Fil | Svensk leverans (sökväg @ gren) | Metod | Kvar i bild |
|---|---|---|---|
| `textfri_02_panelen.mp4` | `leverans/norrtvatt_panelen_sv.mp4` @ `claude/ecstatic-thompson-it7k4c` | LaMa, halv upplösning, mask = detektor + SRT-band y 0,66–0,76 (2026-12-09) | Uproot-lådans text vid ~211 s blev lite suddig där bandet gick |
| `textfri_03_vsltvattomat.mp4` | `leverans/norrtvatt_vsl_tvattomat.mp4` @ `claude/video-editing-15noqg` | LaMa, halv upplösning, mask = detektor + SRT-band y 0,63–0,73 (2026-12-09) | – |

Inte rensade här eftersom en textfri version redan finns:
- 01 NASA (Maskinrent 3, `leverans/norrtvatt_maskinrent3_sv.mp4` @ `claude/gallant-planck-pw09eg`): release `video7` är textfri med samma tidslinje.
