# Underlag ny batch 14 (iterationer på de svenska vinnarna, december 2026)

Verktyg, röstinspelningar, klipplistor och skyltar bakom `leverans/batch14/`. Plan och manus: `leverans/batch14/batchplan_b14.md`
och `manus_b14_c*.txt`. Kedjan är batch 12:s (`../batch12/README.md`) med de ändringar som står nedan.

## Röster
- **ElevenLabs-flödet** `rlM1nn3ORTMdJiaHCfOH`, eleven_v4, `sv`, inga regi-taggar, en tagning per stycke. Noderna heter
  `B14C<n> T<nn>`; `nodemap.json` kopplar etikett till nod. Cirka 7 900 krediter för 46 tagningar.
- **ElevenLabs MCP var nere 2026-12-22 kl. 17.47–21.24 svensk tid** ("Query rejected by admin query settings" på varje
  generering; prisuppskattning och läsning fungerade). Det var ElevenLabs fel och de rättade det.
- **Röster:** C1 berättaren `UPl4IVQHmNGPUn6Qs7Uf` (äldre kvinna 60+) och Danny `PLzKW5f9DmyCn5Vot26M`; C2, C3, C5
  `OvO33bxTqNfwQfoR6mVh` (teknikern från b4 C2); C4 `20vOoQhzNneE4yoJdpNP` (Bobby).
- **Två röster i C1.** `tools/parse_manus14.py` lägger rader märkta `DANNY:` i tagning 99 (Dannys röst) och skriver
  `seq.json` med manusets ordning. `tools/build_vo14.py` sätter ihop meningarna i den ordningen, med 0,30 s paus vid
  röstbyte, och jämnar ut takten per röst. Dannys tagning kom utan ordtider; de togs fram med Scribe
  (`c1/takes/scribe99.json` → `T99.words.json`).
- Hookmeningarna räknas nu från `label` i `sent_H*.json` (i C1 H2 är första hookmeningen Dannys), i `autoedl2.py`,
  `edl_make.py`, `finish.py` och `qa_final.py`.

## Textfria källor (sparade i `../textfri/`)
- `textfri_28_video61.mp4` (C5), `textfri_29_video39.mp4` (C3), `textfri_30_video52.mp4` (C1, omkodad under 92 MB;
  produktionen använde LaMa-filen i full kvalitet), `textfri_31_video70.mp4` (C4, samma fil som `textfri_video70` på
  `claude/focused-hamilton-930j6d`). C2 använder `../textfri_vinnare/textfri_b4-C2.mp4`.
- **LaMa i bitar:** `tools/lama_queue.sh` delar en video i bitar om 300 bildrutor och kör fyra arbetare med en tråd var
  (mycket snabbare än två arbetare med två trådar). Varje bit skrivs färdigt innan nästa börjar, så en omstart av
  maskinen tappar högst en bit per arbetare. Första försöket skrev hela filer och förlorade 20 minuters arbete när
  maskinen startades om.
- Masker: `tools/masks14.py` (textpiller, grön glöd runt video61:s textblock, hooktexten i video39). BEFORE/AFTER i
  video61 studsar nedåt; masken går till 512 px. video39:s första scen behövde en fast mask (ljus bakgrund).
- `textfri_31_video70` ligger nu också i b-rollbanken (`../broll/`, 250 rader), så CLIP-grannar fungerar för Bobby-filmen.

## Klipplistor
- `c<n>/plan.txt`: kandidater per mening, främst förälderns klipp där föräldern säger samma sak. Nytt i `autoedl2.py`:
  - `SRC a-b`: alla scener på minst 0,95 s som börjar i intervallet.
  - Scener som en rad listar uttryckligen reserveras för den raden; `~`-grannar får inte ta dem.
  - Räcker kandidaterna inte fylls raden med bibliotekets grannar och sedan oanvända scener inom 25 s i samma källa,
    i stället för att sista klippet förlängs in i nästa scen (det gav upprepningar).
  - Likhetsspärren är strängare inom samma källa (CLIP 0,975, miniatyr 0,97) än mellan källor (0,93 / 0,88).
  - Fel rättat: `row_of`/`rows_of` tog med föregående scen vid scengränsen, så varje kandidat jämfördes med sig själv.
- `edl_dry.py`: C1, C2, C3 och C5 har inga upprepade eller loopade klipp. C4 (Bobby-filmen har snabba klipp, 279
  scener på 5,5 min) har 12–15 klipp under 1 s och 9–10 fönster med tre klipp på 2 s.
- `video61` (C5) är bara 43 s; dess långa scener delades i `c5/cuts/video61.txt` (8,7, 12,7, 20,2, 28,4, 34,4, 39,0 s).
  H3 visar resultatet efter ättikan och butikens tablett (12,7–14,4 och 20,2–21,9 s); kroppen visar hällningen.

## Skyltar, erbjudande, musik
- `tools/gfx14base.py`: erbjudandebilderna `offer_k2f2.png` (fyra förpackningar, KÖP 2 · FÅ 2 PÅ KÖPET, 4 PAKET 999 kr,
  runt 250 kr/paket, fri frakt) och `offer_40.png` (KÖP 2 · 40 % RABATT, 2 PAKET 619 kr, runt 300 kr/paket). Inget
  överstruket jämförpris. Slutbilden (2,5 s, `END_STILL=2.5` utan `NO_ENDCARD`) används i C1, C3 och C4, där det
  går 7–10 s material mellan erbjudandebilden och slutbilden. C2 och C5 slutar på materialet (`NO_ENDCARD=1
  END_STILL=1.6`), eftersom där bara finns 5 s efter erbjudandebilden. Mät avståndet i `build/segments_H*.json` innan
  du väljer: minst ~6 s material mellan bilderna, annars ingen slutbild.
- `tools/gfx14labels.py`: hookrubriker och etiketter per koncept. `finish.py` kortar nu en skylt som annars skulle
  överlappa nästa.
- Musik: C1 b1 C3 från 0 s, C2 b3 C3 från 20 s, C3 b5 C2, C4 b4 C2 (loopad), C5 b5.1 C3.
- Undertexter: `capfix.json` per koncept från `tools/capsplit.py` (1–3 ord, aldrig före en verbpartikel som "ut",
  "ner", "upp").

## Omrensning av textrester (2026-12-23)
Användaren såg rester av gamla texter. Alla 818 källavsnitt som de 15 annonserna använder söktes igenom med OCR
(`tools/scan_text.py`, tesseract med `OMP_THREAD_LIMIT=1`; utan den tog varje bild 40 s) och med kontaktark. Fynd och åtgärd:
- **video52 och video39:** vita Uproot-piller som den första LaMa-omgången missade (piller på ljus botten, och "right
  enzyme" låg på y 0,85, utanför masken). Vmake `SKM0002` kördes på originalen; `tools/remnant_masks.py` tar de ytor där
  Vmake ändrade originalet men vår version inte gjorde det, bara centrerade enradiga piller med mörk text på ljus botten
  (så att förpackningstext som affresh-ingredienserna inte rörs), och LaMa rensar dem. 15 ställen i video52, 2 i video39.
- **De textfria vinnarna:** Vmakes suddiga fläckar där de svenska captionsen låg; i b4 C2 också bandet där de engelska
  captionsen suddades redan i den svenska annonsen (hittades genom att para varje bildruta med Uproots original,
  `tools/align_frames.py` + `tools/diff_masks.py`). Se `leverans/underlag/textfri_vinnare/README.md`.
- **Gamla svenska skyltar i biblioteksklipp:** ALFA-AMYLAS (textfri_07), "Ett litet / svenskt företag" och en vit rand på
  kartan (textfri_08), rubrikrutan på affresh-kartongen (textfri_04); fasta masker och LaMa. Dessutom det grå bandet
  över benen i första klippet av textfri_11 och hookbandet överst i b4 C2:s första 6,6 s (hittades vid kontrollsökningen
  efter första omrenderingen; C1, C2 H2, C3, C4 och C5 H2 renderades om igen).
- **Kvar med flit:** text på förpackningar och maskiner (användaren 2026-12-11), "Veo"-märket i hörnet på ett AI-klipp.
- Alla 15 annonser renderades om med de rensade källorna (`run_clean.sh`; segmentcachen måste tömmas när en källa byts,
  eftersom nyckeln bara är källbokstav, startpunkt, längd och tempo).
