# Svenska annonser: index och arbetsminne

Läs det här innan du översätter, rensar eller bygger om en svensk Norrtvätt-annons. Här står allt som annars tar tid
eller krediter att ta reda på igen. Uppdatera filen när du hittar något nytt.

## Snabbregler (spara tid och krediter)

1. **Leta efter textfria versioner först.**
   - `leverans/underlag/textfri/` (README där listar källa och metod).
   - `leverans/underlag/textfri_vinnare/` (de sju vinnarna).
   - GitHub-releaserna (se nedan).
   Rensa aldrig samma video två gånger. Spara varje ny rensning direkt i `leverans/underlag/textfri/` (≤ 95 MB).
2. **Ladda ner releaser via REST.** `gh release download` ger 403 (GraphQL är blockerat). Använd:
   ```
   id=$(gh api repos/williamlind18/Admin/releases/tags/<tag> -q '.assets[0].id')
   gh api -H "Accept: application/octet-stream" repos/williamlind18/Admin/releases/assets/$id > fil.mp4
   ```
3. **Identiska releaser** (samma md5): video24 = video44, video37 = video58, video57 = video66.
4. **Rösternas ordtider kommer gratis.** `creative_get_flow_run_status` returnerar `media[].words` (start/slut per ord).
   - Klipp tagningar i meningar vid mitten av pausen mellan sista ordet i en mening och första ordet i nästa.
     Det är exaktare än espeak-DTW. Verktyg: `tools/voice_r.py` och `tools/fetch_takes.py` i
     `leverans/underlag/nodk_batch3/`.
   - När status-svaret blir för stort sparas det som fil. Kör `fetch_takes.py FIL`, som matchar tagningar via
     prompttexten.
5. **Många röstnoder på en gång.**
   - Duplicera befintliga noder med `creative_duplicate_flow_nodes` (≤ 50 per anrop) och fyll dem med
     `creative_update_flow_nodes` (≤ 50 per anrop).
   - **Skicka alltid hela `model_parameters`** (`voice_id`, `language_code`, `output_format`). Ett ensamt `voice_id`
     raderar `language_code`.
   - Kör sedan `creative_run_flow_nodes` (≤ 20 per anrop, `generations_count: 1`).
6. **LaMa-rensning.**
   - Kör i halv upplösning (`lama_fast.py --scale 0.5`). Det ser likadant ut och går 3 gånger fortare.
   - Kör alltid i bitar om 450 bilder via `lama_queue.py` och `lama_launch.sh`. Containern startas om ibland
     (uptime 0) och då dör alla bakgrundsjobb. Bitarna gör att man bara förlorar den pågående biten.
     Starta om med `lama_launch.sh`.
   - `LAMA_THREADS=2` med två arbetare på 4 kärnor ger cirka 3,5 bilder/s per arbetare. Annan tung CPU-last
     halverar takten.
7. **Python.** Efter en omstart kan `python3` i PATH sakna paketen. Använd `/usr/bin/python3`.
8. **Samma film, olika hooks.** b6 C1 H1–H3 (Ägaren, batch 6) har exakt samma film efter hooken, bara förskjuten:
   - H2 är 1,3 s (39 bilder) kortare än H1.
   - H3 är 0,37 s (11 bilder) längre än H1.
   Rensa H1 helt och bara hook-delen av H2 och H3. Läs alla tre hooks i samma rösttagning och dela kroppen.
9. **Skyltar (vita rutor med svart text).**
   - Rörliga skyltar med textfritt original på samma tidslinje: `relabel.py` (diff mot originalet, en PNG per
     bildruta). Den breddar rutan om den nya texten är längre och lägger raderna jämnt om accentprickar ger fler
     bläckrader.
   - Stillastående skyltar utan original: `static_label.py` (mäter den rent vita rutan och textstorleken i en
     referensbild).
   - Exakta byten mellan skyltar på samma plats: `label_switch.py`.
   - När en skylt syns: `presence.py`.
   - Bränn in allt med `overlay_bake.py` före renderingen.
10. **Musik.**
    - `bed_align.py` loopar bädden och hittar förskjutningen mot det svenska ljudet i pauserna (FFT).
    - Korrelation över 0,6 betyder att bädden är synkad; mixa då med projektion (`mix_no.py`).
    - Under 0,3 matchar bädden inte fas för fas; mixa med `--level sv/KEY.txt`, som ger samma musiknivå som den
      svenska.
11. **Ett stavfel i en prompt** (t.ex. "vaskétøj") gör att `fetch_takes.py` inte hittar tagningen
    ("unknown"). Rätta texten och gör om just den noden.

## De 15 svenska annonserna efter lanseringsset och batch 2 (NO/DK batch 3, december 2026)

Ordning = när de skapades. NO/DK-leveranser: `leverans/norge_batch3/` och `leverans/danmark_batch3/` på
`claude/funny-rubin-truuco` (C1–C15 i den här ordningen).

| C | Nyckel | Svensk leverans (sökväg @ gren) | Release (text-free / orig.) | Röst SV | Röst NO / DA | Musik | Caption y | Svenska skyltar att göra om |
|---|---|---|---|---|---|---|---|---|
| 1 | 01_nasa | `leverans/norrtvatt_maskinrent3_sv.mp4` @ `claude/gallant-planck-pw09eg` | **video7 är textfri, samma tidslinje** | p47LfPZdd7LXERMMfx1R (kvinna 30) | wmWN… / V0yH… | `leverans/musik_maskinrent3.mp3` @ gallant-planck, synkad 1,0 | 0.750 | inga |
| 2 | 02_panelen | `leverans/norrtvatt_panelen_sv.mp4` @ `claude/ecstatic-thompson-it7k4c` | – (LaMa) | OvO33bxTqNfwQfoR6mVh (man) | iWsq… / Fc1E… | ElevenLabs-flöde ad1ub6EWPreQwgww7Zuj, synkad 0,73 | 0.7125 | inga |
| 3 | 03_vsltvattomat | `leverans/norrtvatt_vsl_tvattomat.mp4` @ `claude/video-editing-15noqg` | – (LaMa) | tY9FLUZCUCQXwZYDwvWw (kvinna energisk) | wmWN… / V0yH… | **ingen musik** | 0.6785 | inga |
| 4 | 04_video29 | `leverans/norrtvatt_video29_sv.mp4` @ `claude/quirky-mayer-tsglxb` | video29 (engelsk whiteboard, 109 s) | tY9F… | wmWN… / V0yH… | flöde jt0LfIPrR2NakNP0THLk, synkad 1,0 | 0.639 | **whiteboard-animation med ~110 svenska handskrivna rader** (verktyg: `.claude/skills/ad-video-localizer/scripts/whiteboard/` @ quirky-mayer, `items_video29.py`), turkos rubrikruta 0–9 s, KÖP 2 FÅ 2-erbjudande 81–87 s |
| 5 | 05_mr9tvattstuga | `leverans/norrtvatt_maskinrent9_sv.mp4` @ `claude/zealous-dijkstra-nzvyw0` | – | UPl4IVQHmNGPUn6Qs7Uf (äldre kvinna 60+) | wmWN… / B1bv… | flöde cks4zPRynL16UTuYUGrd (60 s loop, ej fassynkad, `--level`) | 0.766 | konkurrentlåda i bild (behålls); "höstrea" → salg/udsalg |
| 6 | 06_video34 | `leverans/norrtvatt_video34_manadsresultat_sv.mp4` @ `claude/focused-hamilton-930j6d` | video34 (108 s) | tY9F… | wmWN… / V0yH… | okänd; video36-bädden med `--level` | 0.669 | REA-slutkort 102,567 s–slut (`tools/endcard.py`) |
| 7 | 07_video36 | `leverans/norrtvatt_video36_sv.mp4` @ `claude/ecstatic-thompson-it7k4c` | video36, samma tidslinje (engelsk text under de svenska rutorna) | OvO33… | iWsq… / Fc1E… | flöde 58IzX918NU2uMEnnQ1Qt, lag 0 | 0.758 | 9 skyltar (`labels/07_video36.txt`): hook-rutor 0–2,733 / 2,733–3,6 / 3,6–6,24, MISSTAG 1–3 (0,5 s vardera), ALFA-AMYLAS 86,33–89,17, PROTEAS 91,25–93,98, LIPAS 97,12–100,08; produktbild (zoom) 129,83 s–slut |
| 8 | 08_mr10video37 | `leverans/norrtvatt_maskinrent10_sv.mp4` @ `claude/zealous-dijkstra-nzvyw0` | video37 = video58 (720x900) | UPl4… | wmWN… / B1bv… | flöde leqN1z0HLGZphCWSF5Wo (60 s loop, lag 48,6 s) | 0.708 | **captions är vita rutor med svart text** (även högt upp i bild: LaMa-masken täcker y 0,04–0,96); INGET BLEKMEDEL-kort ~342 s; FRI FRAKT/REA ~383 s |
| 9 | 09_vslenzymer | `leverans/norrtvatt_vsl_enzymer.mp4` @ `claude/video-editing-15noqg` | – (23,976 fps) | tY9F… | wmWN… / V0yH… | flöde NXVsfiuNRBxjPCEqIWPc, synkad 0,97 | 0.651 | rubrik 0–4,84; ALFA-AMYLAS 23,77–25,42 och 142,48–143,29; PROTEAS 40,83–43,27 och 144,94–145,96; LIPAS 60,48–63,71 och 147,06–148,21; "och där inne, oj oj" 148,52–150,09; produktbild 179,8 s–slut |
| 10 | 10_video45 | `leverans/norrtvatt_video45_sv.mp4` @ `claude/quirky-mayer-tsglxb` | video45 (277 s, annan klippning) | OvO33… | iWsq… / Fc1E… | flöde vsV2eQMWSPrpqnXA685X (matchar inte fas, `--level`) | 0.6255 | PROTEAS-skylt, KÖP 2 FÅ 2 GRATIS-slut |
| 11 | 11_video40 | `leverans/norrtvatt_maskinrent_video40_sv.mp4` @ `claude/inspiring-feynman-uo7z24` | video40 (372 s) | tY9F… | wmWN… / V0yH… | video31-flödets loop (sxqZ5U9A0nNKfwJhzzx9), lag 0 | 0.651 | – |
| 12 | 12_mr10teknikern | `leverans/norrtvatt_maskinrent10_teknikern_sv.mp4` @ `claude/ecstatic-thompson-it7k4c` | video44 = video24 (223 s) | OvO33… | iWsq… / Fc1E… | flöde LRQxE6PShS2HUPuEMe2r, synkad 1,0 | 0.749 | röd karaoke-hook "UR EN" |
| 13–15 | 13_b6c1h1, 14_b6c1h2, 15_b6c1h3 | `leverans/batch6_meta/C1_I1-b4C2_agaren/norrtvatt_maskinrent11_agaren_h{1,2,3}_sv.mp4` @ `main` | – | OvO33… | iWsq… / Fc1E… | b10 `bed_b6_full.wav` (ombyggd), lag 0 (0,57–0,69) | 0.749 | – |

Röst-ID:n i sin helhet:
- NO: man `iWsqLB1KXhKYZqry79ma`, kvinna `wmWNq8zv8Au6slnVf0MZ`.
- DA: man `Fc1E2eP0cRA7NC70Jdgt`, kvinna 30–40 `V0yHo4Uc035mmE6kOCLc`, kvinna 40–50 `B1bvPObPV34zuzdnfbgb`.

ElevenLabs-flödet med alla NO/DA-tagningar för batch 3: `rkXxlkyuJSvNKXAvevoB`.
- Nodlistor: `nodes_r1.txt` och `nodes_r2.txt` i `leverans/underlag/nodk_batch3/`.
- Kostnad: cirka 23 700 krediter (omgång 1) + 66 000 (omgång 2) + 700 (en omtagning).

## Produktbilder och slutkort

- Nordvask-förpackningen: `leverans/underlag/maskinren_produktbild_no.png` @ `claude/focused-hamilton-930j6d`. Den
  svenska: `maskinrent_produktbild_sv.png` på samma gren.
- Danska annonser använder den norska förpackningen (det finns ingen dansk).
- `tools/endcard.py FONT PRODUKT UT.png no|da` ritar REA/SALG/UDSALG-slutkortet i samma layout som det svenska.
- `tools/prodswap.py` och `tools/prodseq.py` byter den svenska produktbilden mot den norska, även när den zoomar.
