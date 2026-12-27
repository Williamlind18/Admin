# Underlag ny batch 15 (iterationer på de svenska vinnarna och video45, december 2026)

Verktyg, röstinspelningar, klipplistor och skyltar bakom `leverans/batch15/`. Research och manus:
`leverans/batch15/research_b15.md` och `manus_b15_c*.txt`. Kedjan är batch 14:s (`../batch14/README.md`) med ändringarna
nedan. Sökvägar som börjar med `<b15>/` pekade på arbetsmappen i sessionen; källfilerna finns i `../textfri/`,
`../textfri_vinnare/` och GitHub-releaserna.

## Röster
- **ElevenLabs-flödet** `qzdbNiIeeOeRz6P4IHTM` ("Norrtvätt ny batch 15 (C1–C5)"), eleven_v4, `sv`, inga regi-taggar, en
  tagning per stycke. Noderna heter `B15C<n> T<nn>`; texten per tagning står i `prompts.txt`. 52 tagningar, cirka 9 500
  krediter.
- C1, C2, C4, C5 `OvO33bxTqNfwQfoR6mVh`, C3 `PLzKW5f9DmyCn5Vot26M` (Danny). Tagningarna ligger i `c<n>/takes/` med ordtider.
- Rösterna mättes med `voice_stats.py`/`f0_windows.py` mot b14 C2 (tid över 230 Hz: C1 53,5 s, C2 48,0, C4 69,5, C5 53,5
  mot b14 C2:s 69,2), så inga tagningar gjordes om.

## Källor
- `c<n>/sources.json`: bokstav → fil. A video45 (textfri_10), B b3 C3, D video52 (textfri_30), E b3.1 C8, F/G b4 C2,
  K video33 (textfri_27), L video59 (textfri_44), M video37 (textfri_08), N video70 (textfri_31), P video64 (textfri_17),
  Q video53 (textfri_23), R video30 (textfri_35), T video40 (textfri_11), U video29 (textfri_04), V b6 C1 H2 (textfri_14),
  W panelen (textfri_02), X vsl tvättomat (textfri_03), Y b1 C3, Z video12 (release), C28/C72/C60/C27 LaMa-rensade bitar
  av video28/72/60/27 (`tools/segmask15.py`), J1–J7 Higgsfield-klippen från batch 12 C4.
- **textfri_27_video33 har inte video33:s tidslinje.** Den svenska versionen är omklippt (scener borttagna och kortade),
  så b-rollbibliotekets tider för video33 stämmer inte. K har därför egna klippunkter (`cuts/textfri_27_video33.txt`,
  scendetektering på filen) och ingen koppling till biblioteket.
- **Gränser i `autoedl2.py` (`MAXT`):** K 385 s, Q 90 s, V 186 s, L 249 s. Efter dem har de textfria filerna kvar svenska
  erbjudandekort och etiketter.
- **Svarta dippar:** `tools/darkcuts.py` hittar tonade övergångar via svart (under 1,5 s) och lägger klippunkter runt dem;
  listan står i `dark_runs.json`. b3 C3 har dessutom svarta bildrutor vid 234,43–234,63 s.

## Klipplistor
- `c<n>/plan.txt` → `autoedl2.py` → `edl_src.txt` → `edl_make.py` → `edl/edl_H*.txt`. Nytt i `autoedl2.py`:
  - `NOSIM=A` stänger av likhetsspärren för video45 (C1), där talking head-scenerna liknar varandra.
  - En kandidat som ligger högst 0,12 s före en scengräns flyttas till gränsen.
  - `!avoid` används för klipp som visar fel sak (hundar i kattfilmen C5, astronauten i video33, Uproots box i en hook).
- **Kontroller före rendering:**
  - `edl_dry.py`: 0 upprepade och 0 loopade klipp i alla 15.
  - `xdup.py` (ny): jämför bildrutor mellan alla klipp i en film, också mellan olika källfiler. Flera källor delar
    material (video52 och b3 C3 delar enzymanimationerna, b6 C1 H2 är b4 C2:s teknikerfilm). 0 dubbletter kvar.
  - `tailchk.py` (ny): ark med alla klipp från de sista 32 s av en källa, där de svenska korten ligger.
  - `edl_sheet.py`: hela filmerna granskade bild för bild.
- C3: enzymraderna fortsätter samma animation från video52 in i b3 C3 (`B 175.38` = `D 212.6`), så den inte börjar om.

## Grafik
- `tools/gfx15.py` gör skyltarna per koncept i `c<n>/gfx/`; C4 får 4:5-varianter. Erbjudandebilden är batch 14:s köp 2 få 2.
- `c<n>/finish.json`: musik, nivå och skyltar med tider från meningarna (`"Mening|start|offset"`).
- `c<n>/capfix.json`: captions i 1–3 ord, från `capsplit.py` + `capfix15.py`.

## Rendering
`run_all.sh DIR H1 H2 H3` (`build_picture.py`, `finish.py`, `qa_final.py`) med `NO_ENDCARD=1 END_STILL=1.6`. C4 med
`OUT_W=1080 OUT_H=1368`.
