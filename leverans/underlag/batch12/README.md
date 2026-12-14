# Underlag batch 12 (nya koncept från kärnköparen, december 2026)

Verktyg, röstinspelningar och klipplistor bakom `leverans/batch12/`. Manus och koncept: `leverans/batch12/README.md` och
`koncept_b12.md`. Kedjan är densamma som i batch 11 (`../batch11/README.md`), med två skillnader: klippen kommer från hela
biblioteket i stället för bara de fyra textfria vinnarna, och `sources.json` pekar ut varje källa.

## C1 Hundfilten, H1 (2026-12-14)

- **Röst:** `UPl4IVQHmNGPUn6Qs7Uf` ("äldre kvinna 60+ - SE"), eleven_v4, `sv`, elva stycketagningar i ElevenLabs-flödet
  `s8psJQbaBdT8RTnJF6kW` (noderna "B12C1 T01–T11"). Inga regi-taggar. Cirka 1 960 krediter.
  - Mätt med `voice_stats.py` och `f0_windows.py`: medeltonhöjd 174–202 Hz per tagning, takt 5,1–6,3 stavelser/s. Ingen
    tagning stack ut, så ingen gjordes om. (`f0_windows.py` har 175 Hz som standardgräns, vilket är gjort för mansröster;
    använd 260 för den här rösten.)
  - `c1/takes/` har tagningarna med ordtider, `c1/takes.json` meningarna. T01 har alla tre hooks: H1 = mening 0–2,
    H2 = 3–5, H3 = 6–8.
- **H1-rösten:** 74 meningar, 4:05. Två korta meningar saktades ner med atempo ("Så jag gjorde det enda …" 0,88 och
  "Så jag ringde en reparatör." 0,94).
- **Huvudkälla `video64`** (Uproots annons med en äldre kvinna och en golden retriever). Engelska captions rensade med LaMa
  i två pass och sparade som `leverans/underlag/textfri/textfri_17_video64.mp4` (se raden där om vad som är kvar).
  - Första passet (`capmasks.py`, outline) missade text på ljus bakgrund. `tools/remnant_text.py` hittar text med svart
    kontur intill vitt i varje bildruta; det andra passet rensade de rutor där första passets mask inte täckte texten.
  - Enzymorden ALPHA AMYLASE / PROTEASE / LIPASE skrivs fram och försvinner med animation. Klipplistan använder därför
    enzymklippen efter att orden försvunnit (45,0, 49,45, 53,3 s) och lägger egna skyltar ALFA-AMYLAS / PROTEAS / LIPAS.
- **Övriga källor:** de textfria vinnarna (A–E, P), sju textfria svenska annonser i `textfri/` och åtta releaser som är
  textfria original (`video6`, `video7`, `video8`, `video9`, `video10`, `video12`, `video15`, `video19`, `maskinrent2`).
  Nyckel och sökväg per källa i `c1/sources.json`; scenklippen kommer ur bibliotekets index (`tools/mkcuts.py`).
- **Klipplistan** `c1/edl_src.txt`: 123 rader, varje rad med en kommentar om vad klippet visar. `edl_dry.py`: 121 klipp i
  bild, snitt 2,0 s, inga upprepade eller loopade klipp, inget utdraget under 0,85. Det enda klippet under 1 s är
  öppningsbilden (händer som skakar hundbädden, 0,85 s).
- **Skyltar** (`tools/gfx12.py`, samma stil som batch 11): hooken "JAG TVÄTTADE HUNDENS / FILTAR VARJE VECKA", "TRE ÅRS
  TVÄTTAR", ALFA-AMYLAS / PROTEAS / LIPAS (y 0,42) och "UR EN MASKIN SOM / TORKADES UR VARJE VECKA". Erbjudandebilden är
  densamma som i batch 11 (2 paket, 40 %, 619 kr, räcker i 2 år). Ingen slutbild: erbjudandet slutar 5 s före filmens
  slut, så videon slutar på film (`NO_ENDCARD=1 END_STILL=1.6`).
- **Captions:** skillens `make_captions.py` gav 23 rader med fyra ord. `c1/capfix12.json` delar de 19 meningarna för hand i
  1–3 ord.
- **Musik:** b1 C3:s bädd (`musik_vinnare/musik_b1-C3.mp3`, 289 s, ingen loop) på −23 dB.

## Bygga om eller göra H2/H3

Arbetsmappen var `<scratchpad>/b12c1`. Kopiera `c1/*` och `tools/` dit, justera sökvägarna i `sources.json` (releaserna
laddas ner med `gh api`, se `sv_annonser_index.md`), kör `mkcuts.py cuts <källor>` och sedan:

```
python3 tools/build_vo.py H2          # röst för hook 2 (samma tagningar)
python3 tools/edl_make.py DIR         # edl_H1/H2/H3 ur edl_src.txt (lägg till H2.x-rader för hookens bilder)
python3 tools/edl_dry.py DIR H2       # LOOP = 0, inga SHORT/BUSY/SLOW
NO_ENDCARD=1 END_STILL=1.6 python3 tools/build_picture.py H2
python3 tools/finish.py DIR H2
```

## C2, C5 och C4: klipplistor ur kandidatlistor (2026-12-14)

Byggordning C2 → C5 → C4. C3 väntar på att användaren väljer röst (kontot har ingen svensk kvinnoröst 45–55 år).

- **Röster** (eleven_v4, `sv`, elva stycketagningar var, inga regi-taggar, cirka 2 000 krediter per koncept):
  C2 och C4 `PLzKW5f9DmyCn5Vot26M` (mannen från batch 11), C5 `LzJuwbGODHbc1VvzbMrf` ("kvinna 30-40 år skånsk - SE").
  Tagningar och ordtider i `c2/`, `c4/`, `c5/` (`takes/`, `takes.json`).
- **Inga nya Higgsfield-klipp.** Allt är bibliotekets film. Torkställning, fläkt, avfuktare, villa och barn saknas nästan
  helt i biblioteket; raderna visar närmaste motiv (tvätt som hänger, tvättstuga, källare).
- **`tools/autoedl2.py DIR`** skriver `edl_src.txt` ur `plan.txt`, där varje rad listar kandidatklipp i prioritetsordning:
  - `=Början på meningen | A 12.3, E 44.1, ~A 12.3` och hookrader `H1.0 | ...`. Verktyget tar kandidater i tur och ordning
    tills raden är täckt, aldrig förbi ett scenklipp, högst `CAP` s per klipp (3,6), kortast 0,95 s, och sträcker högst
    till 0,88.
  - `~SRC t` lägger till de 14 bildmässigt närmaste klippen ur biblioteket (CLIP-embedding) som reserv.
  - `!SRC t` tvingar ett klipp (hoppar över likhetsspärrarna och minsta längd).
  - Kroppen fylls först och delas av alla hooks; hookarna väljer sedan bland det som är kvar.
  - Spärrar mot samma film två gånger: samma scenklipp, `!same A t, B t` (samma film i olika källfiler), CLIP-likhet över
    0,93 och miniatyr-korrelation över 0,88 (`tools/thumbs.py` gör `broll_thumbs.npy` ur bibliotekets kontaktark).
  - `!avoid SRC t, ...` spärrar klipp helt (till exempel aknebilderna i video1 och Uproots kundkollage i video15).
  - `PRIOR=b12c1,b12c2` räknar klipp i tidigare koncept och spärrar de som redan finns i två (skillens regel).
- **Granskning:** `edl_sheet.py` efter varje omgång. Det fångade bland annat: samma kvinna med grå handduk i två källor
  (video1 29.6 = video6 226–227), samma frontmatare i b1 C3 och mr9 tvättstuga, video7 67.8 = b1 C3 44.6
  (genomskärningen), en flaska märkt "Lipase" i video22 137 och engelska "ALPHA AMYLASE" i video37 233.
- **Skyltar:** `tools/gfx_c2.py`, `gfx_c4.py`, `gfx_c5.py` (stil `gfx12lib.py`). C2 och C5 använder de svenska
  enzymskyltarna som redan finns i `textfri_07_video36` (ALFA-AMYLAS 86.3, PROTEAS 91.2, LIPAS 97.0) och
  `textfri_09_vslenzymer` (PROTEAS 41, LIPAS 61); C4 lägger egna skyltar på enzymfilmen ur video4.
- **Musik:** C2 b3 C3 från start, C5 b1 C3 från 40 s, C4 b3 C3 från 25 s (`bed_ss` i `finish.json`, stöd i
  `tools/finish.py`), så att ingen bädd börjar likadant som i ett annat koncept.
- **Captions:** `tools/capsplit.py` föreslår delningar; de rättades för hand till 1–3 ord i `capfix12.json`.
