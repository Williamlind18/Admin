# NO/DK batch 4: verktyg och lärdomar (2026-12-13)

De 15 svenska annonserna efter batch 3 (b6 C2 H1–H3, b6 C3 H1–H2, b6 C4 H2–H3, b6 C5 H1–H3, b7 C1 H1–H3, b7 C2 H1–H2)
på norska och danska. Leveranser: `leverans/norge_batch4/` och `leverans/danmark_batch4/`.

## Arbetsgång (allt körs från en arbetsmapp med `sv/`, `rel/`, `map/`, `clean/`, `work/`, `music/`)

1. **Manus.** `tm.py` bygger ett översättningsminne (svensk mening → NO/DA) ur alla tidigare manus (NO batch 2, DK batch 2,
   `leverans/danmark/manus/`). `make_scripts.py` gör ett manus per koncept: alla hooks först, sedan den gemensamma kroppen,
   och `derived.json` (vilka meningar varje annons använder). Nya meningar står i `new_tr.tsv`.
2. **Röst.** `assign.json` = en ElevenLabs-nod per stycke (flöde `Hi8akQQvFwQUVL7O9SMo`, nodlista `nodes.txt`).
   `fetch_takes.py STATUS.json` laddar ner tagningarna och ordtiderna. `voice4.py LANG KEY` klipper i meningar på ordtiderna,
   väljer annonsens meningar och planerar dem på de svenska meningstiderna.
3. **Bild.** `fmap.py SV.mp4 OUT.json SRC1 [SRC2 …]` mappar varje svensk bildruta till närmaste källruta (första källan som
   matchar vinner). `render4.py KEY both` bygger NO- och DA-bilden i ett svep: klipp per scen (rak linje i källan), kort i
   stället för svenska kort, piller där den svenska har dem. `verify4.py KEY LANG` jämför med den svenska utanför textbandet.
4. **Musik och text.** `bedxc.py` (korskorrelation över hela ljudet) hittar musikens läge. `caps_mix4.sh` gör textning och mix,
   `final4.sh` den färdiga filen och förhandsvisningar.

## Lärdomar

- **video22-releasen har engelska textrutor i nästan varje scen** (vit ruta, y ≈ 0,71). Batch 6:s svenska annonser har ren
  bild, så använd `textfri_vinnare/textfri_b4-C2.mp4` (Vmake) som källa för video22-material och video22 bara där den
  rena saknas. De 123 rutor som ändå behövdes rensades med LaMa i ett fast band `[159, 862, 576, 956]` (720x1280).
- **ffmpeg-sökning kan hamna en bildruta fel** (video16, video11, video2) trots jämna tidsstämplar. Ett klipp som börjar en
  ruta för tidigt visar en ruta ur förra scenen. `render4.py` läser därför 8 extra rutor före och efter och väljer den
  förskjutning som matchar kartans miniatyrer. Kontrollera alltid med `verify4.py` (mål: 0 rutor över 6).
- **Linjär anpassning per scen kan missa klippet med en ruta** (29,97 mot 30 fps). Ta kartans egen ruta när den matchar
  den svenska tydligt bättre (`use_raw` i `render4.py`).
- **Batch 6-musiken** (`nodk/music/13_b6c1_rebuilt.wav`, 185 s) börjar vid 0 s i alla batch 6-annonser och fortsätter efter
  185 s från 85,0 s i bädden. `bed_align.py` är opålitlig här: rösten har nästan inga pauser (1,3 s pausljud totalt).
  Använd `bedxc.py`.
- **b7 C1** har samma musik som b5 C2 men 1,07 s senare (H2 1,27 s). Den svenska annonsen visar Maskinrent-produktbilder
  på sex ställen där b5 C2 hade Uproot (155,5, 172,3, 175,1 (asken), 179,5, 185,0, 196,0 s) och ett svenskt slutkort från
  205,7 s; de blir Nordvask-kort (`c1`, `c5`). FÖRE/EFTER 162,6–165,5 s blir FØR/ETTER (NO) och FØR/EFTER (DA) i samma rutor.
- **Asken med 12 tabletter** (`cards/p5.png`) är utskuren ur den svenska b6 C2 vid 187,93 s (ruta 20,150–700,830). Locket
  säger "MÅNADEN", som i de godkända korten från batch 2.
- **Kostnad:** cirka 17 500 ElevenLabs-krediter för 90 tagningar (35 000 tecken, eleven_v4).
