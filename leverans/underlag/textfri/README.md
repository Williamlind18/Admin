# Textfria svenska annonser (svenska captions bortrensade)

Spara varje ny rensning här direkt när den är klar (användaren, 2026-12-09), så att ingen video rensas två gånger.
Filerna har samma tidslinje som den svenska leveransen, inget ljud, och är packade till ≤ 95 MB.
Se även `leverans/underlag/textfri_vinnare/` (de sju vinnarna, Vmake) och `leverans/underlag/sv_annonser_index.md`.

| Fil | Svensk leverans (sökväg @ gren) | Metod | Kvar i bild |
|---|---|---|---|
| `textfri_02_panelen.mp4` | `leverans/norrtvatt_panelen_sv.mp4` @ `claude/ecstatic-thompson-it7k4c` | LaMa, halv upplösning, mask = detektor + SRT-band y 0,66–0,76 (2026-12-09) | Uproot-lådans text vid ~211 s blev lite suddig där bandet gick |
| `textfri_03_vsltvattomat.mp4` | `leverans/norrtvatt_vsl_tvattomat.mp4` @ `claude/video-editing-15noqg` | LaMa, halv upplösning, mask = detektor + SRT-band y 0,63–0,73 (2026-12-09) | – |
| `textfri_04_video29.mp4` | `leverans/norrtvatt_video29_sv.mp4` @ `claude/quirky-mayer-tsglxb` | LaMa, bara captions (band y 0,59–0,69, 2026-12-09) | **Svensk whiteboard-text, rubrikruta 0–9 s och KÖP 2-erbjudandet 81–87 s ("tillbaka-garanti") finns kvar**; svaga grå fläckar på den vita tavlan där captions låg. För en ny språkversion: bygg hellre om whiteboarden från release `video29` |
| `textfri_05_mr9tvattstuga.mp4` | `leverans/norrtvatt_maskinrent9_sv.mp4` @ `claude/zealous-dijkstra-nzvyw0` | LaMa, band y 0,72–0,81 + **0,57–0,71 för de första 7,7 s** (captions sitter högre där) (2026-12-09) | Svenska skyltar: ALFA-AMYLAS, PROTEAS, LIPAS, HÖSTREA-kortet, VANLIGA MEDEL/MASKINRENT, 30 DAGARS PENGARNA TILLBAKA |
| `textfri_06_video34.mp4` | `leverans/norrtvatt_video34_manadsresultat_sv.mp4` @ `claude/focused-hamilton-930j6d` | LaMa, band y 0,62–0,72 (2026-12-09) | Svenska REA-slutkortet från 102,567 s finns kvar (byts mot `endcard.py`-kortet) |
| `textfri_07_video36.mp4` | `leverans/norrtvatt_video36_sv.mp4` @ `claude/ecstatic-thompson-it7k4c` | LaMa, band y 0,71–0,80 (2026-12-09) | Svenska skyltar (hook-rutor, MISSTAG 1–3, ALFA-AMYLAS, PROTEAS, LIPAS) och Maskinrent-produktbilden från 129,8 s; release `video36` har samma tidslinje med engelsk text |
| `textfri_08_mr10video37.mp4` | `leverans/norrtvatt_maskinrent10_sv.mp4` @ `claude/zealous-dijkstra-nzvyw0` | LaMa pill-läge (y 0,04–0,96) + omrensning av 2 198 bildrutor där de vita banden fanns kvar (`capbars.py` + `remnants2.py`, 2026-12-10) | Svenska INGET BLEKMEDEL-kort, FRI FRAKT, REA-taggar (lite suddiga efter omrensningen) och slutkortet |
| `textfri_09_vslenzymer.mp4` | `leverans/norrtvatt_vsl_enzymer.mp4` @ `claude/video-editing-15noqg` | LaMa, band y 0,60–0,70 (2026-12-09) | Svenska skyltar: rubrik 0–4,8 s, ALFA-AMYLAS, PROTEAS, LIPAS (två gånger), "och där inne, oj oj", Maskinrent-produktbild från 179,8 s |
| `textfri_10_video45.mp4` | `leverans/norrtvatt_video45_sv.mp4` @ `claude/quirky-mayer-tsglxb` | LaMa, band y 0,58–0,78 (inkl. erbjudandetexten, 2026-12-09) | Svenska skyltar: SYREBLEKMEDEL, PROTEAS, KERATIN, LIPAS, Syreblekmedel = 20 %, kundinlägget 190,5–193,4 s, SÄKER FÖR AVLOPP |
| `textfri_11_video40.mp4` | `leverans/norrtvatt_maskinrent_video40_sv.mp4` @ `claude/inspiring-feynman-uo7z24` | LaMa, band y 0,60–0,70 + omrensning av 128–134 s (y 0,52–0,61) och 217–226 s (y 0,36–0,43), där captions sitter högre (2026-12-10) | Svensk rubrikgrafik SYREBASERAT BLEKMEDEL 128,4–133,4 s (`title11.py`), FÖRE/EFTER 320,1–322,6 s (`fe11.py`); "ENZYMER" 219,1–221,5 s råkade rensas bort (läggs tillbaka som PNG) |
| `textfri_12_mr10teknikern.mp4` | `leverans/norrtvatt_maskinrent10_teknikern_sv.mp4` @ `claude/ecstatic-thompson-it7k4c` | LaMa, band y 0,70–0,80 + hook-ruta [150,340,570,440] bild 0–173 (2026-12-09) | – (release `video44` = `video24` har samma film) |
| `textfri_13_b6c1h1.mp4` | `leverans/batch6_meta/C1_I1-b4C2_agaren/norrtvatt_maskinrent11_agaren_h1_sv.mp4` @ `main` | LaMa, band y 0,70–0,80 (2026-12-10) | Svenska slutkort: Maskinrent-förpackning 184–187 s, 50 % RABATT 190,7–192,9 s, 30 DAGARS PENGARNA TILLBAKA 192,9–196,4 s, 50 % RABATT + BESTÄLL NU 199,6 s–slut (`cards13.py` gör NO/DA-korten) |
| `textfri_14_b6c1h2.mp4` | `…_agaren_h2_sv.mp4` @ `main` | Egen LaMa-rensad hook (bild 0–203) + 13:s rena film från 13-bild 243 (2026-12-10) | Samma slutkort som 13, 1,3 s tidigare |
| `textfri_15_b6c1h3.mp4` | `…_agaren_h3_sv.mp4` @ `main` | Egen LaMa-rensad hook (bild 0–253) + 13:s rena film från 13-bild 243 (2026-12-10) | Samma slutkort som 13, 0,367 s senare |
| `textfri_16_video32_slangar.mp4` | Två klipp ur `leverans/norrtvatt_maskinrent_video32_sv.mp4` @ `claude/inspiring-feynman-uo7z24`: 0–5,9 s och 28,1–33,15 s (de två slangarna bredvid varandra, vänster ljust vatten, höger mörkt slam), ihopsatta till 10,97 s | LaMa på svenska captions och skyltarna VANLIG TABLETT / MASKINRENT, masker per bildruta (`leverans/underlag/batch11/c5/hoses/masks.py`), 2026-12-11 | – (skyltarna sätts om; batch 11 C5 använder UTAN TABLETT / MED TABLETT) |

Inte rensade här eftersom en textfri version redan finns:
- 01 NASA (Maskinrent 3, `leverans/norrtvatt_maskinrent3_sv.mp4` @ `claude/gallant-planck-pw09eg`): release `video7` är textfri med samma tidslinje.
