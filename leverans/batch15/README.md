# Ny batch 15 – leverans (Maskinrent, Sverige)

15 nya iterationer (5 koncept × H1–H3) på de svenska vinnarna och på video45, levererade 2026-12-27. Research och
märkning: `research_b15.md`. Manus: `manus_b15_c*.txt`. Röster, klipplistor, grafik och verktyg: `leverans/underlag/batch15/`
(läs dess README).

Varje annons ligger i full kvalitet (under 100 MB) med en .srt bredvid. C4 är 1080x1368 (4:5, som föräldern b3.1 C8:s
film), de andra fyra är 1080x1920.

## Filer

| Koncept | Förälder | Mapp | H1 | H2 | H3 |
|---|---|---|---|---|---|
| C1 Den rena maskinen | video45 (reparatören, 25 år) | `C1_den-rena-maskinen/` | 3:48 | 3:48 | 3:49 |
| C2 Kollegan | b3 C3 (video11, reparatören och gummilisten) | `C2_kollegan/` | 3:45 | 3:46 | 3:43 |
| C3 Barnens filt | b8.1 C2 (video52, Danny) | `C3_barnens-filt/` | 3:58 | 3:57 | 3:58 |
| C4 Åtta tusen | b4 C2 (video22, teknikern) | `C4_atta-tusen/` | 3:40 | 3:40 | 3:41 |
| C5 Kattägaren | b4 C2 (video22, teknikern) | `C5_kattagaren/` | 3:45 | 3:47 | 3:45 |

Filnamn: `nb15_C<n>_H<m>_I<k>-<förälder>_sv.mp4`, t.ex. `nb15_C3_H2_I3-b8.1C2_sv.mp4`.

## Ads Manager

- **Annonsgrupper:** `ny batch 15 – C1 (I1 av video45)`, `ny batch 15 – C2 (I2 av b3 C3)`, `ny batch 15 – C3 (I3 av b8.1 C2)`,
  `ny batch 15 – C4 (I6 av b4 C2)`, `ny batch 15 – C5 (I7 av b4 C2)`.
- **Annonser:** filnamnet utan `.mp4`.
- **Primärtext och sida:** samma som föräldern (iterationer, inga egna landningssidor). Erbjudandet i alla fem: köp 2 få 2,
  fyra paket 999 kr, runt 250 kr/paket, fri frakt, 30 dagars pengarna tillbaka.

## Röster och ljud

- eleven_v4, `sv`, en tagning per stycke, alla tre hooks i första tagningen, inga regi-taggar. 52 tagningar, cirka
  9 500 krediter.
- C1, C2, C4, C5: teknikern/reparatören `OvO33bxTqNfwQfoR6mVh` (äldre man 50–60). C3: Danny `PLzKW5f9DmyCn5Vot26M`.
- Musik från `leverans/underlag/musik_vinnare/`: C1 `musik_b1-C3` (från 40 s), C2 `musik_b3-C3`, C3 `musik_b5-C2` (loopad),
  C4 `musik_b3.1-C8` (loopad), C5 `musik_b4-C2`; −23 dB under rösten, mixen −15,3 till −15,5 LUFS (C3 −16,3, Dannys röst har höga toppar).

## Bild

- Förälderns material och b-rollbiblioteket, klippt efter det nya manuset med `broll-selection`. Mötesrummet genom dörren
  (video52) öppnar C2 H1.
- Skyltar: hooken, auktoriteten (REPARATÖR I 25/19 ÅR, DANNY, TEKNIKER I 19 ÅR), de tre enzymerna, och i C1 FÖRSTA
  TVÄTTEN, i C2 NÄSAN VÄNJER SIG, i C3–C5 hinken med vattnet. EN erbjudandebild medan rösten talar om erbjudandet.
- Ingen slutbild: i alla fem går det mindre än 6 s riktigt material efter erbjudandebilden, så filmerna slutar på
  materialet.
- Captions 1–3 ord i Montserrat ExtraBold. Siffror är utskrivna som i rösten.
- C5 (katter): det finns få kattklipp i biblioteket. Kattklippen som finns är använda där manuset säger katt; övriga rader
  har neutrala bilder (filtar, kvinnan, tvätten), inga hundar.

## Kontroll

| Annons | Klipp | Upprepade | Loopar | Dubbletter mellan källor | Ord utan caption |
|---|---|---|---|---|---|
| C1 H1–H3 | 114 | 0 | 0 | 0 | 0 |
| C2 H1–H3 | 103–107 | 0 | 0 | 0 | 0 |
| C3 H1–H3 | 112–113 | 0 | 0 | 0 | 0 |
| C4 H1–H3 | 117–119 | 0 | 0 | 0 | 0 |
| C5 H1–H3 | 126–127 | 0 | 0 | 0 | 0 |

- **Dubbletter mellan källor:** flera källfiler innehåller samma bilder (video52 och b3 C3 delar enzymanimationerna,
  b6 C1 H2 och b4 C2 delar teknikerfilmen). `xdup.py` jämför varje klipp i en film med alla andra och hittade åtta sådana
  dubbletter, som är bytta.
- **Textkontroll:** varje använt klipp är OCR-läst bild för bild (`scan15.py`). Den text som syns i bild är förpackningar,
  skyltar och maskiner, plus video45:s egna svenska inlägg i C1 (PROTEAS, KERATIN, LIPAS, "Syreblekmedel = 20 %",
  SÄKER FÖR AVLOPP och kundens sms "första gången den inte luktar hundgård") på de repliker de hör till.
- **C4 i 4:5:** undertexternas storlek räknas från bredden, så långa undertexter blir lika stora som i 9:16-filmerna.
- **Gamla svenska skyltar i textfria filer:** slutet av flera textfria filer har kvar svenska erbjudandekort och etiketter
  ("50 % RABATT", "30 DAGARS PENGARNA TILLBAKA", "8 000 kr", "REA 4 PAKET −50 %"). Alla klipp från de sista 32 sekunderna
  av en källa är kontrollerade bild för bild, och gränser är satta så att de inte kan väljas.
- **Svarta bildrutor:** tonade övergångar via svart i tolv källor har fått klippunkter runt sig, så inget klipp visar dem.
