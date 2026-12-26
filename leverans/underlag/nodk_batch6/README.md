# NO/DK batch 6: verktyg och lärdomar (2026-12-26)

Underlag för `leverans/norge_batch6/` och `leverans/danmark_batch6/`. Arbetskatalogen var `scratchpad/nodk6/`
(sv/ = svenska leveranser, tf/ = textfria original, clean/ = rensade baser, ovl/LANG/ov/KEY/ = skyltsekvenser, ec/out/ = slutkort).
`specs/sources.tsv` mappar C1–C15 till svensk fil och Meta-annons; `specs/voices.json` har rösterna.

## Kedjan per annons

1. Röst: `voice.py` (en tagning per stycke, delad i meningar, lagd på de svenska meningarnas starttider), flödesspärr
   `check_vo_flow.py` måste säga OK.
2. Bild: textfri bas (befintlig `textfri_*`, eller LaMa: `lama_fast.py` / `lama_queue.py` / `sidelama.sh`, sedan `splice6.py`).
3. Skyltar: `relabel.py` (vita rutor), `labelgen.py` (rubriker med gradient/glöd/skugga, se `specs/lab_*.json`),
   `inkdiff6.py` (bubblor), egna skript för specialfall (nedan). `overlay_bake.py` bakar in dem (`bake6.sh`).
4. Text, mix, render: `do6.sh KEY CNUM BASE "OVARGS" "CAPARGS" "RENDERARGS" "MIXARGS"` (captions6.py, mix_no.py,
   render_no.py). Kön `rq.sh` kör en render åt gången.

## Specialfall

- **video62 (C12)** är en textannons: `v62_scan.py`/`v62_lines.py` mäter varje svensk rad ruta för ruta (sv mot textfri),
  `v62_gfx.py` ritar de norska/danska raderna med samma uppenbarelse (ord för ord eller "pop") och ritar om
  klistermärket på locket (följer lockets rörelse, spindeln ligger kvar framför).
- **video58 (C6)** byggdes på `textfri_08_mr10video37` (samma film och tidslinje som video58). `v58_scan.py` visar var
  video58 har egna skyltar; bara de (kartan, SKONSAM-kortet, FRI FRAKT-rutan) togs från den svenska med små LaMa-pass.
  Etiketten "Sverige" på kartan är borttagen. Hook-rutan 0–5,5 s ritas som ruta; ordtexterna är dolda där
  (`captions6.py --zones 0-5.55:hide`).
- **b4.1 C9 (C1, mr7tvatt)**: Facebook-inläggen, kommentarerna och NASA-artikeln.
  - `secmedian.py` gör en mall per kort (median av svenska rutor, ordtexten försvinner).
  - `mr7_cards.py` ritar de norska/danska korten i 3x (text i Liberation Sans, suddiga märkesnamn och emojis kopieras från mallen,
    överstrykningarna med samma färger).
  - `mr7_fb.py` följer varje mall i den svenska bilden med ECC (affin), `mr7_fill.py` fyller luckor med SIFT + ECC,
    `mr7_scroll.py` hanterar den skrollade skärmdumpen och `mr7_fix2.py` räknar kommentarerna som del av den.
  - Överstrykningarnas svep mäts i den svenska och spelas upp i samma takt på de nya fraserna.
  - I inzoomningarna är kommentarskortet helt täckande (döljer det överbländade svenska lagret) och ritat i 6x.
  - `mr7_nasa.py` gör artikelrubriken.
  - Inzoomningen till kommentarerna (131,0–131,5 s) tappade ECC bort skärmdumpen; `mr7_fix3.py` ersätter s- och c-spåren där
    med en jämn zoom (spline genom de säkra rutorna på båda sidor, finjusterad med mallmatchning av knappremsan), och
    `mr7_fb.py` visar skärmdumpens rader bara där den svenska fortfarande visar dem (texten beskärs bort först, sedan klipps den).
- **video51 (C5)**: rubriker och kvarglömda svenska ordtexter på andra höjder rensades med LaMa (`specs/v51g.json`),
  VECKA/MÅNAD-rutorna med `relabel.py` (även de engelska "TWO/THREE"-blixtarna täcks), DA får FRI FRAGT.
  Den svenska har ett glapp i bildrutorna 1200–1202 (50,04 s) där "TVÅ" ligger ovanför "TWO"; där läggs ytan från
  bildruta 1203 över (`mofix` i spec.json, före MÅNED/TO-rutorna).

## Lärdomar

- Leta först efter en befintlig textfri version av samma film (`leverans/underlag/textfri/README.md`); video58 = video37
  sparade tre timmar LaMa.
- `capmap6.py` tar skyltar för ordtexter; sätt höjden med `--zones` där den svenska har stora rubriker eller rutor,
  och dölj ordtexterna där den svenska visar texten som en ruta.
- Flytta ordtexter som hamnar över slutkortets text (`--zones T0-T1:0.88`).
- Disken: `.git` är ca 30 GB. Smalna av sparse checkout (stora mp4-mappar) innan leveransen, och flytta filer i
  stället för att kopiera.
