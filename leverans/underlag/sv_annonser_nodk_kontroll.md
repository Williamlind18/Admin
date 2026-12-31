# Svenska videoannonser och deras NO/DK-versioner (kontroll 2026-12-20, batch 7 klar 2026-12-31)

Alla svenska **videoannonser** i Meta i den ordning de laddades upp (annonsgruppens startdatum, sedan C-nummer), med vilken
svensk film det är och vilken norsk/dansk version som finns. Uppdatera listan efter varje NO/DK-batch och när nya svenska
annonser läggs upp. Statiska annonser (MOF Bilder, BOF-bilder, Natives) är inte med.

## Så togs listan fram

- **Källor:** Meta-kontot "Norrtvatt 1" (1549042227062299), där alla svenska annonser byggdes upp igen 2026-11-29 och där
  batch 9–12 ligger, och exporten av Ad account 3 (`meta/annonsstruktur/` @ `claude/kind-hopper-3latmk`) för de ursprungliga
  startdatumen. Ad account 3 är avstängt för annonsdata, men `ads_get_ad_videos` svarar fortfarande för dess videor.
- **Identifiering:** varje annons video-id → videolängd i Meta (ms-exakt) → svensk fil med samma längd (ffprobe på alla
  svenska mp4 på alla grenar). Alla utom K1–K4 fick en exakt träff. Identifiera aldrig på filnamn: "Maskinrent 3", "7",
  "8" och "video65" är namn på flera olika annonser.

## Resultat

- **Två svenska annonser missades:** b4.1 C9 (Maskinrent 7, tvättomaten, video27, 5:09) och b5 C1 (Maskinrent 8, tvättknep,
  video35, 1:44). NO/DK batch 3 valdes på filernas skapelseordning, och de två togs för de lanseringsannonser som också heter
  Maskinrent 7 (b3.1 C8, teknikern) och Maskinrent 8 (b3.1 C10, 1:02). De ligger först i nästa batch.
- **Allt annat till och med ny batch 8 finns på norska och danska.** NO/DK batch 3 tog också video45, som inte har körts som
  svensk annons, och lanseringssetets A3 C1 (video5) finns inte heller bland de svenska annonserna; det är extra, inte fel.
- **Black Friday** (BF Hero och BF våg 1, 17 videor) hoppas över med flit: de är BF-versioner av vinnare som redan finns, och
  erbjudandet är slut.
- **K1–K4** (2026-09-25, pausade sedan september) har inga filer i repot (68,9 / 54,8 / 99,0 / 52,2 s). De hoppas över
  (användaren, 2026-12-20).
- **Dubbletter:** b2 C2 = b1 C4 (Maskinrent 3, 30 s) och b9.1 C4 = b8.1 C5 (video57) är samma video. b8.1 C4 (video58) är samma
  film som Maskinrent 10 (b5.1 C1) men med nytt svenskt manus och ny röst, så den räknas som egen annons.
- **Kö:** 60 svenska videoannonser saknar NO/DK: de 2 missade och ny batch 8.1, 9, 9.1, 10, 11, 12, 12.1 och 12.2 (58 st,
  dubbletten b9.1 C4 borträknad). Det blir precis fyra batcher om 15.

## Kön, i ordning

När användaren skriver "dags för nästa batch" tas nästa rad här, oavsett marknad. Rader märkta **egna landningssidor** har
koncept med egen landningssida och egna primärtexter: säg till användaren direkt när de står på tur, innan produktionen
börjar, så att sidor och texter hinner göras för marknaden (användaren, 2026-12-20).

| NO/DK-batch | Svenska annonser |
|---|---|
| 6 ✔ klar 2026-12-26 (`leverans/norge_batch6/`, `leverans/danmark_batch6/`) | b4.1 C9 (Maskinrent 7, tvättomaten), b5 C1 (Maskinrent 8, tvättknep), b8.1 C1 video50, b8.1 C2 video52, b8.1 C3 video51, b8.1 C4 video58, b8.1 C5 video57, b9 C1 video60, b9 C2 video63, b9 C3 video61, b9 C4 video64, b9 C5 video62, b9.1 C1 video59, b9.1 C2 video67, b9.1 C3 video65 (Maskinrent video65) |
| 7 ✔ klar 2026-12-31 (`leverans/norge_batch7/`, `leverans/danmark_batch7/`) | b9.1 C5 video65 (morfar Cooper), b10 C1 H1–H3, b10 C2 H1–H3, b10 C3 H1–H3, b10 C4 H1–H3, b10 C5 H1–H2 |
| **8** (nästa; **egna landningssidor**: batch 11-koncepten) | b10 C5 H3, b11 C1 H1–H3, b11 C2 H1–H3, b11 C3 H1–H3, b11 C4 H1–H3, b11 C5 H1–H2 |
| 9 (**egna landningssidor** för b11 C5 H3) | b11 C5 H3, b12 C1–C5 (video68, 74, 56, 72, 71), b12.1 C1–C5 (video77, 75, 73, 76, 70), b12.2 C1–C4 (video78, 80, 79, 81) |

Filerna (svensk leverans @ gren): video50, 56, 59, 68, 74, 75 i `leverans/uproot_sv/` @ `claude/funny-rubin-truuco`; video51,
64, 67, 73 @ `claude/quirky-mayer-tsglxb`; video52, 61, 70, 80 @ `claude/focused-hamilton-930j6d`; video57, 63, 72, 77,
Maskinrent 7 tvättomaten och Maskinrent 8 tvättknep @ `claude/ecstatic-thompson-it7k4c`; video58, 60, 65 (Maskinrent),
76 @ `claude/inspiring-feynman-uo7z24`; video62, 71, 78, 79, 81 @ `claude/zealous-dijkstra-nzvyw0`; video65 morfar Cooper @
`claude/focused-hamilton-930j6d`; nb10/nb11 i `leverans/batch10/` och `leverans/batch11/` @ `claude/funny-rubin-truuco`.
Nästa svenska batch är våra batch 12-koncept (Hundfilten, Torkställningen, Lakanen, Fjorton mil, Näsblind; 15 annonser i
`leverans/batch12/`). De läggs upp som "ny batch 13 – C1 (Hundfilten)" … "ny batch 13 – C5 (Näsblind)" (användaren,
2026-12-20) och har egna landningssidor och texter, så de får märkningen **egna landningssidor** när de kommer i kön.
De 14 videorna "Maskinrent SE Ny batch 13 - C1–C14" i Norrtvatt 1 är inte de, utan samma videor som ny batch 12, 12.1 och
12.2 uppladdade igen (exakt samma längder).

Landningssidor och primärtexter för batch 11: `leverans/batch11/landningssidor_b11_brief.md` och
`leverans/batch11/primartexter_b11.md` @ `claude/kind-hopper-3latmk` (registret över sidorna: `landningssidor_batch11.md` där).

**En ny marknad:** först de 26 i lanseringssetet (CLAUDE.md), sedan samma svenska ordning uppifrån i tabellen nedan, utan de
annonser lanseringssetet redan täcker, Black Friday, K1–K4 och dubbletter. Skriv in marknadens framsteg här.

## Alla svenska videoannonser

| Uppladdad | Annons | Längd (s) | Svensk film | NO/DK |
|---|---|---|---|---|
| 2026-09-25 | K1 | 68.94 | okänd (68,9 s, ingen fil i repot) | hoppas över |
| 2026-09-25 | K2 | 54.78 | okänd (54,8 s) | hoppas över |
| 2026-09-25 | K3 | 98.99 | okänd (99,0 s) | hoppas över |
| 2026-09-25 | K4 | 52.17 | okänd (52,2 s) | hoppas över |
| 2026-09-30 | b1 C1 | 110.43 | Maskinrent 1 | lansering A2 C3 |
| 2026-09-30 | b1 C2 | 135 | Maskinrent 2 | lansering A2 C2 |
| 2026-09-30 | b1 C3 | 289.97 | video2 (b1 C3, med musik) | lansering A1 C1 |
| 2026-09-30 | b1 C4 | 29.93 | Maskinrent 3, 30 s | lansering A2 C4 |
| 2026-09-30 | b2 C1 | 139.6 | Tre misstag | lansering A2 C1 |
| 2026-09-30 | b2 C2 | 29.93 | Maskinrent 3, 30 s (samma som b1 C4) | lansering A2 C4 |
| 2026-09-30 | b2 C3 | 239.58 | Maskinrent 3, 4 min | lansering A3 C3 |
| 2026-09-30 | b2 C4 | 101.57 | Maskinrent 3, UV-test | lansering A4 C3 |
| 2026-09-30 | b2 C5 | 197.8 | Maskinrent 3, NASA | NO/DK batch 3 C1 |
| 2026-10-11 | BOF b2 C6 | 20.44 | video25, rean slutar | lansering A2 C5 |
| 2026-10-17 | b3 C1 | 249.36 | Maskinrent 4 | lansering A3 C2 |
| 2026-10-17 | b3 C2 | 312.53 | Maskinrent 4, biofilm | lansering A1 C4 |
| 2026-10-17 | b3 C3 | 262.67 | video11 | lansering A1 C2 |
| 2026-10-17 | b3 C4 | 56.31 | Maskinrent 5 | lansering A4 C2 |
| 2026-10-17 | b3 C5 | 58.7 | Maskinrent 6 | lansering A4 C1 |
| 2026-10-17 | b3.1 C6 | 84.93 | video14 | lansering A3 C5 |
| 2026-10-17 | b3.1 C7 | 135.53 | Maskinrent 5, tre misstag | lansering A4 C5 |
| 2026-10-17 | b3.1 C8 | 221.85 | Maskinrent 7 (video16, teknikern) | lansering A1 C3 |
| 2026-10-17 | b3.1 C9 | 120.37 | video15 | lansering A3 C4 |
| 2026-10-17 | b3.1 C10 | 61.73 | Maskinrent 8 (1:02) | lansering A4 C4 |
| 2026-10-29 | b4 C1 | 106.3 | video23 | lansering A5 C2 |
| 2026-10-29 | b4 C2 | 227.73 | video22 | NO batch 2 C1, DK batch 2 C1 |
| 2026-10-29 | b4 C3 | 321.13 | VSL tvättomat | NO/DK batch 3 C3 |
| 2026-10-29 | b4 C4 | 97.43 | video29 | NO/DK batch 3 C4 |
| 2026-10-29 | b4 C5 | 269.2 | video31 | lansering A5 C1 |
| 2026-10-29 | b4.1 C6 | 184.74 | Maskinrent 9, tvättstuga | NO/DK batch 3 C5 |
| 2026-10-29 | b4.1 C7 | 247.5 | video30, NASA-enzymer | lansering A5 C4 |
| 2026-10-29 | b4.1 C8 | 220.32 | Panelen | NO/DK batch 3 C2 |
| 2026-10-29 | b4.1 C9 | 309.13 | Maskinrent 7, tvättomaten (video27, 5:09) | NO/DK batch 6 C1 |
| 2026-10-29 | b4.1 C10 | 399.27 | video33, servicetekniker | lansering A5 C5 |
| 2026-10-29 | b4.1 C11 | 119.97 | video32 | lansering A1 C5 |
| 2026-11-05 | b5 C1 | 103.84 | Maskinrent 8, tvättknep (video35, 1:44) | NO/DK batch 6 C2 |
| 2026-11-05 | b5 C2 | 210 | VSL reparatören | NO batch 2 C3, DK batch 2 C3 |
| 2026-11-05 | b5 C3 | 112 | video34 | NO/DK batch 3 C6 |
| 2026-11-05 | b5 C4 | 132.03 | video36 | NO/DK batch 3 C7 |
| 2026-11-05 | b5 C5 | 52.7 | Maskinrent 9, enzymer | NO batch 2 C6, DK batch 2 C6 |
| 2026-11-05 | b5 C6 | 108.56 | video39 | NO batch 2 C7, DK batch 2 C7 |
| 2026-11-05 | b5.1 C1 | 411.06 | Maskinrent 10 (video37) | NO/DK batch 3 C8 |
| 2026-11-05 | b5.1 C2 | 184 | VSL enzymer | NO/DK batch 3 C9 |
| 2026-11-05 | b5.1 C3 | 230.5 | video43, tre enzymer | NO batch 2 C4, DK batch 2 C4 |
| 2026-11-05 | b5.1 C4 | 356.23 | video40 | NO/DK batch 3 C11 |
| 2026-11-05 | b5.1 C5 | 220.35 | Maskinrent 10, teknikern | NO/DK batch 3 C12 |
| 2026-11-13 | b6 C1 H1 | 202.83 | b6 C1 H1 | NO/DK batch 3 C13 |
| 2026-11-13 | b6 C1 H2 | 201.53 | b6 C1 H2 | NO/DK batch 3 C14 |
| 2026-11-13 | b6 C1 H3 | 203.2 | b6 C1 H3 | NO/DK batch 3 C15 |
| 2026-11-13 | b6 C2 H1 | 203.37 | b6 C2 H1 | NO/DK batch 4 C1 |
| 2026-11-13 | b6 C2 H2 | 202.83 | b6 C2 H2 | NO/DK batch 4 C2 |
| 2026-11-13 | b6 C2 H3 | 202.53 | b6 C2 H3 | NO/DK batch 4 C3 |
| 2026-11-13 | b6 C3 H1 | 188.6 | b6 C3 H1 | NO/DK batch 4 C4 |
| 2026-11-13 | b6 C3 H2 | 188.73 | b6 C3 H2 | NO/DK batch 4 C5 |
| 2026-11-13 | b6 C3 H3 | 189.07 | b6 C3 H3 | NO batch 2 C5, DK batch 2 C5 |
| 2026-11-13 | b6 C4 H1 | 185.53 | b6 C4 H1 | NO batch 2 C2, DK batch 2 C2 |
| 2026-11-13 | b6 C4 H2 | 185.07 | b6 C4 H2 | NO/DK batch 4 C6 |
| 2026-11-13 | b6 C4 H3 | 186.03 | b6 C4 H3 | NO/DK batch 4 C7 |
| 2026-11-13 | b6 C5 H1 | 187.87 | b6 C5 H1 | NO/DK batch 4 C8 |
| 2026-11-13 | b6 C5 H2 | 185.97 | b6 C5 H2 | NO/DK batch 4 C9 |
| 2026-11-13 | b6 C5 H3 | 185.27 | b6 C5 H3 | NO/DK batch 4 C10 |
| 2026-11-17 | BF Hero C1 | 213.5 | Black Friday-version av en vinnare | hoppas över (BF, erbjudandet slut) |
| 2026-11-17 | BF Hero C2 | 230.4 | Black Friday-version av en vinnare | hoppas över (BF, erbjudandet slut) |
| 2026-11-17 | BF Hero C3 | 228.23 | Black Friday-version av en vinnare | hoppas över (BF, erbjudandet slut) |
| 2026-11-17 | BF Hero C4 | 268.4 | Black Friday-version av en vinnare | hoppas över (BF, erbjudandet slut) |
| 2026-11-17 | BF Hero C5 | 295.13 | Black Friday-version av en vinnare | hoppas över (BF, erbjudandet slut) |
| 2026-11-17 | BF Hero C6 | 231.53 | Black Friday-version av en vinnare | hoppas över (BF, erbjudandet slut) |
| 2026-11-17 | BF Hero C7 | 53 | Black Friday-version av en vinnare | hoppas över (BF, erbjudandet slut) |
| 2026-11-17 | BF våg 1 C1 | 217.6 | Black Friday-version av en vinnare | hoppas över (BF, erbjudandet slut) |
| 2026-11-17 | BF våg 1 C2 | 217.27 | Black Friday-version av en vinnare | hoppas över (BF, erbjudandet slut) |
| 2026-11-17 | BF våg 1 C3 | 233.73 | Black Friday-version av en vinnare | hoppas över (BF, erbjudandet slut) |
| 2026-11-17 | BF våg 1 C4 | 233.2 | Black Friday-version av en vinnare | hoppas över (BF, erbjudandet slut) |
| 2026-11-17 | BF våg 1 C5 | 235.47 | Black Friday-version av en vinnare | hoppas över (BF, erbjudandet slut) |
| 2026-11-17 | BF våg 1 C6 | 235.47 | Black Friday-version av en vinnare | hoppas över (BF, erbjudandet slut) |
| 2026-11-17 | BF våg 1 C7 | 230.93 | Black Friday-version av en vinnare | hoppas över (BF, erbjudandet slut) |
| 2026-11-17 | BF våg 1 C8 | 230.27 | Black Friday-version av en vinnare | hoppas över (BF, erbjudandet slut) |
| 2026-11-17 | BF våg 1 C9 | 229.8 | Black Friday-version av en vinnare | hoppas över (BF, erbjudandet slut) |
| 2026-11-17 | BF våg 1 C10 | 218.17 | Black Friday-version av en vinnare | hoppas över (BF, erbjudandet slut) |
| 2026-11-20 | b7 C1 H1 | 211.07 | b7 C1 H1 | NO/DK batch 4 C11 |
| 2026-11-20 | b7 C1 H2 | 211.27 | b7 C1 H2 | NO/DK batch 4 C12 |
| 2026-11-20 | b7 C1 H3 | 211.07 | b7 C1 H3 | NO/DK batch 4 C13 |
| 2026-11-20 | b7 C2 H1 | 52.47 | b7 C2 H1 | NO/DK batch 4 C14 |
| 2026-11-20 | b7 C2 H2 | 51.87 | b7 C2 H2 | NO/DK batch 4 C15 |
| 2026-11-20 | b7 C2 H3 | 52.37 | b7 C2 H3 | NO/DK batch 5 C1 |
| 2026-11-20 | b7 C3 H1 | 231.73 | b7 C3 H1 | NO/DK batch 5 C2 |
| 2026-11-20 | b7 C3 H2 | 230.17 | b7 C3 H2 | NO/DK batch 5 C3 |
| 2026-11-20 | b7 C3 H3 | 230.43 | b7 C3 H3 | NO/DK batch 5 C4 |
| 2026-11-20 | b7 C4 H1 | 74.37 | b7 C4 H1 | NO/DK batch 5 C5 |
| 2026-11-20 | b7 C4 H2 | 72.17 | b7 C4 H2 | NO/DK batch 5 C6 |
| 2026-11-20 | b7 C4 H3 | 70.54 | b7 C4 H3 | NO/DK batch 5 C7 |
| 2026-11-20 | b7 C5 H1 | 73.3 | b7 C5 H1 | NO/DK batch 5 C8 |
| 2026-11-20 | b7 C5 H2 | 75.37 | b7 C5 H2 | NO/DK batch 5 C9 |
| 2026-11-20 | b7 C5 H3 | 75.7 | b7 C5 H3 | NO/DK batch 5 C10 |
| 2026-11-27 | b8 C1 | 275.93 | video55 | NO/DK batch 5 C11 |
| 2026-11-27 | b8 C2 | 49.15 | video48 | NO/DK batch 5 C12 |
| 2026-11-27 | b8 C3 | 99.25 | video53 | NO/DK batch 5 C13 |
| 2026-11-27 | b8 C4 | 84.13 | video54 | NO/DK batch 5 C14 |
| 2026-11-27 | b8 C5 | 107.77 | video49 | NO/DK batch 5 C15 |
| 2026-11-27 | b8.1 C1 | 118.41 | video50 | NO/DK batch 6 C3 |
| 2026-11-27 | b8.1 C2 | 283.1 | video52, Danny | NO/DK batch 6 C4 |
| 2026-11-27 | b8.1 C3 | 245.7 | video51 | NO/DK batch 6 C5 |
| 2026-11-27 | b8.1 C4 | 411.07 | video58 (samma film som Maskinrent 10, nytt manus och ny röst) | NO/DK batch 6 C6 |
| 2026-11-27 | b8.1 C5 | 432.61 | video57, Danny slutade | NO/DK batch 6 C7 |
| 2026-12-06 | b9 C1 | 296.68 | video60 | NO/DK batch 6 C8 |
| 2026-12-06 | b9 C2 | 60.77 | video63, tre knep | NO/DK batch 6 C9 |
| 2026-12-06 | b9 C3 | 51.18 | video61, tre medel | NO/DK batch 6 C10 |
| 2026-12-06 | b9 C4 | 88.75 | video64 | NO/DK batch 6 C11 |
| 2026-12-06 | b9 C5 | 63.48 | video62, teknikern | NO/DK batch 6 C12 |
| 2026-12-06 | b9.1 C1 | 266.43 | video59 | NO/DK batch 6 C13 |
| 2026-12-06 | b9.1 C2 | 29.56 | video67 | NO/DK batch 6 C14 |
| 2026-12-06 | b9.1 C3 | 225.16 | video65 (Maskinrent video65) | NO/DK batch 6 C15 |
| 2026-12-06 | b9.1 C4 | 432.61 | video57 (samma som b8.1 C5) | dubblett (= NO/DK batch 6 C7) |
| 2026-12-06 | b9.1 C5 | 363.61 | video65, morfar Cooper | NO/DK batch 7 C1 |
| 2026-12-10 | b10 C1 H1 | 282.97 | nb10_C1_H1 | NO/DK batch 7 C2 |
| 2026-12-10 | b10 C1 H2 | 281.46 | nb10_C1_H2 | NO/DK batch 7 C3 |
| 2026-12-10 | b10 C1 H3 | 283.06 | nb10_C1_H3 | NO/DK batch 7 C4 |
| 2026-12-10 | b10 C2 H1 | 226.44 | nb10_C2_H1 | NO/DK batch 7 C5 |
| 2026-12-10 | b10 C2 H2 | 226.27 | nb10_C2_H2 | NO/DK batch 7 C6 |
| 2026-12-10 | b10 C2 H3 | 228.67 | nb10_C2_H3 | NO/DK batch 7 C7 |
| 2026-12-10 | b10 C3 H1 | 188.92 | nb10_C3_H1 | NO/DK batch 7 C8 |
| 2026-12-10 | b10 C3 H2 | 186.64 | nb10_C3_H2 | NO/DK batch 7 C9 |
| 2026-12-10 | b10 C3 H3 | 184.56 | nb10_C3_H3 | NO/DK batch 7 C10 |
| 2026-12-10 | b10 C4 H1 | 109.7 | nb10_C4_H1 | NO/DK batch 7 C11 |
| 2026-12-10 | b10 C4 H2 | 111.3 | nb10_C4_H2 | NO/DK batch 7 C12 |
| 2026-12-10 | b10 C4 H3 | 110.7 | nb10_C4_H3 | NO/DK batch 7 C13 |
| 2026-12-10 | b10 C5 H1 | 53.07 | nb10_C5_H1 | NO/DK batch 7 C14 |
| 2026-12-10 | b10 C5 H2 | 52.5 | nb10_C5_H2 | NO/DK batch 7 C15 |
| 2026-12-10 | b10 C5 H3 | 54.8 | nb10_C5_H3 | kö |
| 2026-12-14 | b11 C1 H1 | 258.3 | nb11_C1_H1 | kö (**egna landningssidor**) |
| 2026-12-14 | b11 C1 H2 | 256.62 | nb11_C1_H2 | kö (**egna landningssidor**) |
| 2026-12-14 | b11 C1 H3 | 255.21 | nb11_C1_H3 | kö (**egna landningssidor**) |
| 2026-12-14 | b11 C2 H1 | 245.91 | nb11_C2_H1 | kö (**egna landningssidor**) |
| 2026-12-14 | b11 C2 H2 | 245.63 | nb11_C2_H2 | kö (**egna landningssidor**) |
| 2026-12-14 | b11 C2 H3 | 245.01 | nb11_C2_H3 | kö (**egna landningssidor**) |
| 2026-12-14 | b11 C3 H1 | 249.38 | nb11_C3_H1 | kö (**egna landningssidor**) |
| 2026-12-14 | b11 C3 H2 | 248.32 | nb11_C3_H2 | kö (**egna landningssidor**) |
| 2026-12-14 | b11 C3 H3 | 247.67 | nb11_C3_H3 | kö (**egna landningssidor**) |
| 2026-12-14 | b11 C4 H1 | 250.95 | nb11_C4_H1 | kö (**egna landningssidor**) |
| 2026-12-14 | b11 C4 H2 | 248.94 | nb11_C4_H2 | kö (**egna landningssidor**) |
| 2026-12-14 | b11 C4 H3 | 251.08 | nb11_C4_H3 | kö (**egna landningssidor**) |
| 2026-12-14 | b11 C5 H1 | 221.99 | nb11_C5_H1 | kö (**egna landningssidor**) |
| 2026-12-14 | b11 C5 H2 | 222.77 | nb11_C5_H2 | kö (**egna landningssidor**) |
| 2026-12-14 | b11 C5 H3 | 224.27 | nb11_C5_H3 | kö (**egna landningssidor**) |
| 2026-12-17 | b12 C1 | 87.25 | video68 | kö |
| 2026-12-17 | b12 C2 | 225.27 | video74 | kö |
| 2026-12-17 | b12 C3 | 285.17 | video56 | kö |
| 2026-12-17 | b12 C4 | 286 | video72, djurvakt | kö |
| 2026-12-17 | b12 C5 | 290.25 | video71, hundlukt | kö |
| 2026-12-17 | b12.1 C1 | 30.47 | video77, rensar lagret | kö |
| 2026-12-17 | b12.1 C2 | 131.47 | video75 | kö |
| 2026-12-17 | b12.1 C3 | 308.83 | video73 | kö |
| 2026-12-17 | b12.1 C4 | 80.77 | video76 | kö |
| 2026-12-17 | b12.1 C5 | 332.53 | video70, Bobby garanti | kö |
| 2026-12-17 | b12.2 C1 | 214.8 | video78, bakterien | kö |
| 2026-12-17 | b12.2 C2 | 70.29 | video80, tablettfiguren | kö |
| 2026-12-17 | b12.2 C3 | 145.8 | video79, tvätten hem | kö |
| 2026-12-17 | b12.2 C4 | 206.1 | video81, tvättmaskinen | kö |
