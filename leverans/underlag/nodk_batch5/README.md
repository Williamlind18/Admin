# NO/DK batch 5: verktyg och lärdomar (2026-12-18)

Leveransen: `leverans/norge_batch5/` och `leverans/danmark_batch5/` (README där mappar varje fil mot sin svenska källa).
De 15 annonserna: b7 C2 H3, b7 C3 H1–H3, b7 C4 H1–H3, b7 C5 H1–H3 och ny batch 8 C1–C5 (video55, video48, video53,
video54, video49). Ordningen kommer från Ad account 3:s export (`meta/annonsstruktur/raw/cbo_maskinrent/` på
`claude/kind-hopper-3latmk`) och videotitlarna "Norrtvätt ny batch 8 - C1..C10". Nästa batch står i
`leverans/underlag/sv_annonser_nodk_kontroll.md` (NO/DK batch 6, som börjar med två annonser som missades i batch 3).

## Arbetsgång

1. **Manus.** `tm5.py` (översättningsminne från NO/DK batch 2 och 4 och `danmark/manus`), nya rader i en tsv,
   `make_scripts5.py` (hooks först, kroppen är det gemensamma suffixet; tagningar per koncept).
2. **Röst.** ElevenLabs-flödet från batch 4 (`Hi8akQQvFwQUVL7O9SMo`), 96 noder "b5 {lang} {key} G##", eleven_v4, en
   generation var (cirka 17 500 krediter). `voice4.py LANG KEY` delar tagningarna på ordtider och lägger meningarna på
   de svenska starttiderna.
3. **Bild, b7.** `render5.py KEY both` bygger bilden bildruta för bildruta ur textfria källor mot den svenska annonsen
   (bildrutekarta), med kortspann ur `specs/cards5.json` (PNG eller en sekvens per språk). Kontroll: `verify4.py`
   (mål 0 rutor över 6).
4. **Bild, b8.** De svenska leveranserna rensas med LaMa (`lama_fast5.py` via `lama_run5.sh`), och varje svensk
   skylt ersätts sedan på plats (`specs/gNN/`), bakas in med `overlay_bake.py` och renderas med `render_no.py`.
   `process_b8.sh` gör bakning, rendering, textfri kopia och flytt till repot per annons.
5. **Text och ljud.** `caps_mix5.sh` (höjd per annons, `capzone5.py` för tidsintervall högst upp eller borttagna,
   piller i video48/49 med `pill_captions.py`), musiken synkad med `bedalign5.py`, ljudnivå som den svenska.

## Verktyg för skyltar (nya i batch 5)

- `inkswap5.py SRC SPEC LANG OUTDIR`: mörk (eller ljus, `light`) text på kort som rör sig. Per bildruta: mallmatchning
  i flera skalor, ihoptryckt (kortvändningar, `sx`) och roterad (`angles`); bläcket målas bort med cv2 TELEA och den nya
  texten skrivs i samma storlek, färg och läge. Val: `font`, `wght` (variabel font), `size`, `track` ("auto" mäter den
  svenska spärrningen), `align: left`, `maxw`, `inkpad`. Används för enzymkorten i video53, etiketterna i video54,
  erbjudandeanimationen i video49 och alla slutkort.
- `trackpaste5.py`: text på foto (märkena i video49). Spårar den svenska texten (även på mättnadskanalen, `chan: sat`,
  och när den glider in från kanten, `prefix`), lägger rutan i LaMa-masken och klistrar in ett färdigt NO/DA-lager.
- `wipe_label5.py` och `fadeout_label5.py`: vita skyltar som torkas in eller tonar ut till ett spöke.
- `static_label.py` (från batch 3): vit skylt med svart text, ny skylt över den gamla.
- `pillmask5.py`: vita textpiller på valfri höjd. Den gamla `pilldetect`-filen för video49 missade en tredjedel av
  pillren; när pillret smälter ihop med vit bakgrund söker verktyget den mörka texten nära förra pillrets höjd.
- `boxswap5.py --pair`: tvåpacket med Nordvask-kartonger (den bakre kartongen med SIFT-homografi).

## Lärdomar

- **Rösten flyter inte och är inte tajmad (hittat 2026-12-20, användarens feedback).** Alla 30 rösterna faller i
  `check_vo_flow.py` (i `.claude/skills/ad-video-localizer/scripts/`). `plan_on_reference.py` lade varje mening på sin
  svenska start och fyllde ut med pauser och tempo:
  - **Långa pauser.** Danskan läste snabbare och fick pauser på 0,7–1,2 s i 35–37 av 56 meningsbyten i DK C2–C4,
    mot cirka 0,2 s på svenska. Rösten stannar och startar igen. NO C2–C4 har 13–14 sådana.
  - **För lång text.** Norskan i video55 (NO C11) var för lång: tempo 1,08 och ändå åtta meningar ovanpå varandra
    (två röster samtidigt från 4:19), upp till 25 s fel mot bilden. DK C11 ligger upp till 7,5 s fel och NO C14
    upp till 3,3 s, med tre små överlapp.

  Användaren valde att behålla batch 5 som den är (2026-12-20). Regeln gäller från nästa batch och står i CLAUDE.md:
  anpassa längden med texten, ha svenska pauser och kör kontrollen före rendering.

- **Disken.** `.git` är cirka 30 GB och tar det mesta av sessionens diskutrymme. Flytta färdiga filmer till repot (inte
  kopiera), committa i omgångar och radera mellanfiler (renderade b7-källor, PNG-sekvenser) när de är använda. När disken
  tog slut dog LaMa-kodarna och lämnade mp4-filer utan `moov`.
- **Rädda en avbruten LaMa-del.** H.264-datan i `mdat` går att läsa: koda tio rutor med exakt samma inställningar
  (libx264 crf 14 medium yuv420p) för att få SPS/PPS, skriv `mdat`-NAL-enheterna som Annex-B efter dem och avkoda. Kontrollera
  sedan att rutorna ligger rätt mot källan (`lama_run5.sh` delar på paketantalet, inte maskantalet). Så räddades 4 800 rutor ur video55.
- **LaMa-tid.** Cirka 2 rutor/s per process när datorn är ledig, 3–4 s per ruta när renderingar körs samtidigt. Kör inte
  renderingar parallellt med LaMa. Vanlig inpaint (TELEA) på hela textrutan ger tydliga rektanglar på suddig film; bara
  helt släta bakgrunder (Laplace < 2,5) tas utan LaMa.
- **Seek.** I dessa filer var `ffmpeg -ss` bildruteexakt (kontrollerat mot avkodning från start), så överlagren kan
  räknas fram med seek.
- **Rester vid textbyten.** Svenska textremsor tonar in (`\fad(40,0)`), så första rutan i varje ny remsa fick en för smal
  mask och kanter av den svenska texten blev kvar en ruta ("i e…rtong"). Lösning: `dilate5.py` (masken i varje ruta =
  unionen av masker inom ±2 rutor på samma höjd) och ett extra LaMa-pass på de rutor där masken växte (`repair5.sh`).
  `residue5.py` letar efter kvarvarande text bredvid maskerna.
- **Fel i de svenska källorna.** video53 har en kvarglömd engelsk textruta ("Oxy… …ean") kring 30,1–30,6 s; den rensades
  med en fast ruta.
- **Piller i video49.** Pillren står på fyra höjder (240, 470, 640, 850 px) och smälter ofta ihop med vit bakgrund.
  `pillrow5.py` söker bara på de höjderna efter en centrerad vit rad med svart text och hittar dem; de äldre detektorerna
  valde ibland fel ställe.
- **LaMa på band med text.** En LaMa-ruta över bandet under märket i video49 tog bort hela bandet, inte bara texten. Text
  på släta band byts med `inkswap5.py` (bläcket målas bort, bandet blir kvar); LaMa bara för text på foto.
- **Pillrens höjd.** LaMa-rutorna för pillren i video49 måste täcka hela pillret (±8/+12 px utöver textraden); annars
  blir pillrets vita underkant kvar och LaMa fyller rutan med vitt. Klippta rubriker som sveper in (KÖP 2 i video49)
  ersätts med den nya rubriken klippt vid samma kant ruta för ruta.
- **Danska.** "FRI FRAGT" överallt; DA-slutkorten har shopnordvask.dk. NO-slutkorten har ingen domän (raden är tom).
- **video55:s röst** är `OvO33bxTqNfwQfoR6mVh`, en man (F0 cirka 158 Hz), som i batch 4 (b6 C2) → NO `iWsq…`, DA `Fc1E…`.
- **Kvar i bilden.** Korta övergångar (1–5 rutor) där ett svenskt kort tonar över i nästa, den mycket svaga raden
  "— TVÄTTMASKIN —" under märket i video49 och den lilla "30 dagars"-rutan i video49 medan den snurrar in (cirka
  0,2 s) har kvar svensk text. "Natriumperkarbonat" i säkerhetsdatabladet i video53 är oförändrad (rätt stavning på
  norska; danska skriver "natriumpercarbonat").
