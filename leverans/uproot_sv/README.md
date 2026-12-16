# Uproot-annonser gjorda 1:1 på svenska (Maskinrent)

Gjorda 2026-11-23 (`video48`, `video49`, `video50`, `video56`), 2026-12-04 (`video59`) och 2026-12-16 (`video68`, `video74`, `video75`). Åtta nya Uproot Clean-annonser
(GitHub-releaser) gjorda om till svenska Maskinrent-annonser. Det är inga iterationer: samma film, klipp, berättelse, ton och längd som Uproots original.
Auktoritet finns bara där originalet har den.

| Fil | Källa | Längd | Röst | Katalog |
|---|---|---|---|---|
| `Maskinrent video48 sv.mp4` | release `video48` | 0:49 | `tY9FLUZCUCQXwZYDwvWw` | B13 |
| `Maskinrent video49 sv.mp4` | release `video49` | 1:48 | `LzJuwbGODHbc1VvzbMrf` | B14 |
| `Maskinrent video50 sv.mp4` | release `video50` | 1:58 | `LzJuwbGODHbc1VvzbMrf` | B15 |
| `Maskinrent video56 sv.mp4` | release `video56` (4:5, 720x900) | 4:45 | `PLzKW5f9DmyCn5Vot26M` | B16 |
| `Maskinrent video59 sv.mp4` | release `video59` (720x1280) | 4:26 | `PLzKW5f9DmyCn5Vot26M` | B17 |
| `Maskinrent video68 sv.mp4` | release `video68` (720x1280) | 1:27 | `PhAdmkknsdMDdo2lTaGt` | B18 |
| `Maskinrent video74 sv.mp4` | release `video74` (720x1280, 30 fps) | 3:45 | `20vOoQhzNneE4yoJdpNP` | B19 |
| `Maskinrent video75 sv.mp4` | release `video75` (720x1280, 30 fps) | 2:11 | `PQvVIWozeyA7r1KLyqAe` | B20 |

Varje film har en .srt med samma namn och ett manus i `manus/`. Manuset har den svenska meningen med starttid och Uproots
engelska original under.

## Vad som är ändrat
- **Manus.** Uproot → Maskinrent från Norrtvätt. Inga konkurrentnamn sägs, men deras kartonger syns kvar i filmen.
  Pro/Ultra är borttaget. Garantin är 30 dagar i stället för 60.
- **Röst.** ElevenLabs `eleven_v4` med `language_code: sv`. Manuset lästes i långa tagningar, en per stycke, som
  sedan delades i meningar. Varje mening ligger där den engelska meningen börjar. Tempot är högst 1,08 med atempo.
- **Text i bild.**
  - Uproots textremsor är borttagna med LaMa och ersatta med svenska vita textremsor i samma stil och på samma höjd,
    1-3 ord i Montserrat ExtraBold.
  - Där originalet har banner eller erbjudandegrafik i stället för textremsor finns inga textremsor hos oss heller.
- **Grafik på svenska.**
  - **video48:** bannern "Köp 2 få 2 GRATIS – REA / ENDAST 21 kr/rengöring / SLUTAR SNART!". Priset är
    999 kr / 48 tabletter.
  - **video49:**
    - märkena "Inget slipande" och "INGET FRÄTANDE / TVÄTTMASKIN";
    - erbjudandegrafiken "KÖP 2 / FÅ 2 / GRATIS", lastbilen "FRI FRAKT" och rutan "30 dagars pengarna tillbaka",
      med samma animation;
    - Uproots slutbild är ersatt med vår slutbild.
  - **video50:**
    - "SYRE- / BLEKMEDEL";
    - "AMYLAS", "PROTEAS" och "LIPAS";
    - de turkosa remsorna "KÖP 2 FÅ 2 GRATIS" och "+ FRI FRAKT";
    - Uproots slutbild är ersatt med vår slutbild. Den sista textremsan ligger i ett fritt band på slutbilden.
- **Slutbild.** NORRTVÄTT-loggan, två paket, "KÖP 2 · FÅ 2 PÅ KÖPET", 4,8/5, 15 000+ nöjda kunder, fri frakt,
  30 dagars pengarna tillbaka och norrtvatt.se.
- **Musik.** Nya ElevenLabs-bäddar (eleven_music_v2_5, instrumental), cirka 17 dB under rösten. Hela mixen är
  normaliserad till −15 LUFS. Musiken finns i flödena "Uproot → SV: video48–50 (Maskinrent)" och "Uproot → SV: video56
  (Maskinrent)".
- **video56:**
  - "Alfa-amylas", "Proteas" och "Lipas" i originalets stil.
  - Uproots recensionsbild (4:14–4:18, recensioner av en annan produkt) är ersatt med sex riktiga recensioner från
    norrtvatt.se, ordagrant (bara emojis borttagna).
  - Meningen om "the same people behind those famous pet hair removal tools" är borttagen; en tablett i månaden i
    stället för varannan vecka.
  - Texten togs bort med Vmake (SKM0002) och tre LaMa-pass för de vita kanter och streck Vmake lämnade (`vmake_remnants.py`, `vmake_lines.py`, `vmake_bars3.py`).
  - Vår slutbild i 4:5.
- **video59 (2026-12-04):**
  - Säljaren i vitvarubutiken heter Johan i stället för James. "Ett litet företag i Florida" är "ett litet svenskt
    företag". En tablett i månaden i stället för varannan vecka. $800/$20 är 8 000 kr och runt 250 kr.
  - Den röda rubriken de första 6 sekunderna: "Det ingen säljare / får berätta för dig", i originalets röda ruta.
  - Erbjudandekortet (4:04–4:09) är byggt om med vår kartong och de turkosa remsorna "Köp 2 få 2 på köpet" och
    "+ Fri frakt", med samma rörelse som originalet.
  - Prisgrafiken (4:11–4:15): "8 000 kr" överkryssat i rött och "250 kr" i en grön ring som ritas och suddas som i
    originalet.
  - Uproots slutbild (deras kartong, sista 3 s) är ersatt med vår slutbild. Den sista textremsan ligger i det fria bandet.
  - POV-rubriken (0:04–0:06) är på svenska: "POV: Proffsets städtips! / 🛡 Säker för husdjur", i originalets stil med
    samma sköld.
  - Texten är borttagen med LaMa direkt på originalet (`v59_masks_src.py`), inte med Vmake. Vmake tog också bort text
    som hör till filmen (trycket "WARRIOR" på en tröja blev en svart fläck, text på en Borax-kartong och en skylt).
    Maskerna för textremsorna kommer från var Vmake ändrade textbandet (`v59_diffmask.py`), utvidgade till pillrets kant.
  - Musiken är samma bädd som i video56.

- **video68 (2026-12-16), enskilt avlopp:**
  - Uproots fråga "Do Uproot enzyme tablets destroy septic systems?" blir "Förstör Maskinrent ett enskilt avlopp?". Septic
    tank heter "avloppet" och "enskilt avlopp" genom hela manuset; "well and septic" är "eget avlopp".
  - "EWG rated" är borttaget (ingen svensk motsvarighet). Erbjudandet är köp två, få två på köpet och 30 dagars pengarna
    tillbaka. Priset per kartong är inte med i version 3.
  - **Rösten `PhAdmkknsdMDdo2lTaGt` är långsam** (cirka 4,9 stavelser/s när den pratar, cirka 4,2 med naturliga pauser).
    Första inläsningen av hela manuset blev 120 s mot videons 85 s. Planera för den här rösten med cirka 4,2 stavelser/s.
  - **Version 3 (2026-12-16) är den som gäller.** Användaren tyckte att version 2 hackade och var svår att hänga med i
    (t.ex. "Så vad händer när dom når avloppet? Men titta vad dom bryter ner."). Två lärdomar:
    - **Rösten hackade** för att version 2 klippte pauserna inne i meningarna till 0,10 s och trimmade meningarnas kanter.
      Version 3 lägger varje stycke (en tagning) helt, med ett atempo per tagning (1,04–1,08) och inga klipp inuti
      (`vo_build3.py`). Mellan tagningarna är det minst 0,25 s.
    - **Manuset hängde inte ihop** när meningar kortades var för sig. Version 3 är omskriven stycke för stycke med
      bindeord ("Svaret ligger i vad de bryter ner.", "Här är det viktiga för avloppet: enzymer dödar ingenting.") och
      har 377 stavelser, så att den ryms utan att pauserna kapas.
    - Tagningarnas starttider är flyttade så att ALFA-AMYLAS, PROTEAS och LIPAS, toppmatare/frontmatare, köp två och
      30 dagar sägs medan skylten syns (`plan_v3.txt`).
  - Röstkostnad: tre inläsningar, cirka 2 270 ElevenLabs-krediter.
  - Skyltar på svenska i originalets stil: NEJ i den turkosa rutan, pratbubblan "”Sätter de igen röret?”", ALFA-AMYLAS,
    PROTEAS och LIPAS, "Toppmatare + Frontmatare", KÖP 2 / FÅ 2 / PÅ KÖPET, FRI / FRAKT och 30 DAGARS / PENGARNA /
    TILLBAKA. Den sista missades i version 2, där "30 DAY MONEY BACK GUARANTEE" stod kvar på engelska (bild 1933–1952);
    den är rensad med LaMa och ersatt i version 3.
  - Uproots slutbild (från 84,6 s) är ersatt med vår slutbild. Den sista textremsan ligger i det fria bandet.
  - Texten är borttagen med LaMa direkt på originalet. Den textfria filmen är sparad som
    `leverans/underlag/textfri/textfri_18_video68.mp4`. Masker, klipplista för rösten och skript i
    `leverans/underlag/uproot_sv/v68/`.
  - Musiken är samma bädd som i video56 och video59.

- **video74 (2026-12-16), teknikern och biofilmen:**
  - Uproots tekniker Danny (19 år) heter Daniel. Uproot → Norrtvätt, 60 → 30 dagars pengarna tillbaka, 9,99 dollar → runt
    250 kr per kartong. NASA, 1904 och "122 år" står kvar som i originalet. "Skonsam i maskinen" och "säker för enskilt
    avlopp" finns med (användaren godkände manuset).
  - **Rösten "Man 35-40 år SE ny röst 3" (`20vOoQhzNneE4yoJdpNP`) pratar cirka 4,6 stavelser/s med sina pauser.** Den
    engelska rösten är snabb: en ordagrann översättning hade krävt cirka 7 stavelser/s. Manuset kortades stycke för
    stycke till cirka 1 080 stavelser och mättes först med en provinläsning av ett stycke (som sedan användes).
  - Tio tagningar, en per stycke, lagda hela med ett atempo per tagning (1,01–1,08, `plan74.py`). Pauserna inne i
    tagningarna är orörda. Inläsningarna blev ändå 243 s mot 225 s, så tre hela meningar togs bort vid sina pauser
    (`drop_sent.py`, minst 0,38 s paus kvar): "Så jag visade henne.", "Så rengör man en tvättmaskin år tjugotjugosex."
    och "Lukten var borta, för källan var borta." Utan dem hamnade orden upp till 5 s efter bilderna.
  - Starttiderna följer originalets klipp (`cuts.txt`): Daniel på teknikern, innertrumman på den genomskinliga maskinen,
    ALFA-AMYLAS, PROTEAS och LIPAS på sina bilder, NASA och sjukhusen på sina, tabletten på tabletten och erbjudandet på
    kartongerna. Rösten slutar 224,75 s.
  - Textningen är originalets vita piller med svart Montserrat ExtraBold (storlek 38, pillret 46 px högt, y 982,
    `pill_captions74.py` med `WSCALE=0.78 PILLH=46`), 1–3 ord per ruta.
  - Uproots egna textpiller (y cirka 960–1005) är borttagna med LaMa (`pills2.py` + `masks_v74.json`). Den textfria
    filmen är `leverans/underlag/textfri/textfri_19_video74.mp4` (bild 0–6610). Uproots slutbild med erbjudandet
    (220,4 s till slutet) är ersatt med vår slutbild, där sista meningarna läses.
  - Musiken är samma bädd som i video56, video59 och video68. Röstkostnad cirka 1 870 ElevenLabs-krediter.

- **video75 (2026-12-16), vattnet från två maskiner (viskad inledning):**
  - **Viskningen.** Originalet viskar de två första meningarna (0–7 s, ingen tonande röst alls, mätt med pyin) och byter till
    vanlig röst vid "We took two identical washers". Användaren ville att vår version viskar exakt lika långt.
    - Röstklonen håller bara en viskning i 1–2 s efter varje start och glider sedan över i halvviskning. Det gäller
      `[whispers]`, `[whispering] [softly]`, taggar mitt i meningen och eleven_v3 (sex tagningar, 46–79 % tonande).
    - Första leveransen gjorde om en sådan tagning tonlös med WORLD-vocodern. Användaren hörde det som skrovligt och
      halvviskande, eftersom de tonande delarna blev hesa. Gör inte så.
    - Nu är viskningen inläst i fyra korta fraser ("Till vänster är vattnet" / "…en vanlig maskinrengöring fick ut." /
      "Till höger är det Maskinrent" / "…drog ut ur samma maskin."), var och en med `[whispers]`. Alla valda fraser mäter
      0 % tonande röst. De är jämnade till samma nivå och ihopfogade med pauser på 0,05 / 0,24 / 0,05 s
      (`join_whisper.py`). Viskning saknar tonhöjd, så skarvarna hörs inte som när vanlig röst klipps.
    - Viskningen är 8,7 s (atempo 1,08 → 8,05 s), alltså cirka 1 s längre än originalets. Resten av rösten börjar
      därför vid 8,4 s. Nivån ligger 1,5 dB under den vanliga rösten, som i originalet.
  - **Konkurrenten nämns inte.** "Afresh" heter "en vanlig maskinrengöring" (varumärkesfilen); Affresh-kartongerna i bilden
    står kvar. "Half the price of Afresh" och $20-skylten är borttagna. Uproot → Maskinrent/Norrtvätt, 9,99 dollar →
    runt 250 kr per kartong, 60 → 30 dagar.
  - **EWG VERIFIED-märket** är ersatt av ett eget grönt märke, "PASSAR ALLA TVÄTTMASKINER", som följer ringens position och
    storlek bild för bild (`ewg_boxes.json`). Vi har ingen EWG-certifiering.
  - **Skyltar på svenska** (`v75_compose.py`): UPPFUNNET 1904, RENGÖR BARA 20 %, KROSSAR DE ANDRA 80 %, ALFA-AMYLAS,
    PROTEAS och LIPAS (förlängda så att de syns när ordet sägs), 2 DAGAR / 2 MÅNADER +, KÖP 2 FÅ 2 PÅ KÖPET,
    CA 250 KR PER KARTONG + FRI FRAKT och 30 DAGARS / PENGARNA / TILLBAKA. Uproots kartong i den delade bilden, i
    80 %-grafiken och i erbjudandet är bytt mot Maskinrent-kartongen (`prodimg/box_cut.png`). Källklippets egen undertext
    ("to make sure that", 1:39) är borttagen.
  - **Rösten "Kvinna 30-35 år SE ny röst 3"** läste 4,0–4,7 stavelser/s beroende på stycke. Stycke 2 blev 32 s mot 26 s och
    lästes in igen stramare ("Det var allt." bort, "lite grått och lite skummigt" → "bara grumligt"). "Därför håller
    resultatet." togs bort ur stycke 5 vid sina pauser. Tempo 1,06–1,08 per tagning, inga klipp i pauserna (`plan75.py`).
  - Uproot har själva suddat ett band bakom sina textrutor (y cirka 795–890); det bandet finns kvar, som i originalet.
  - Den textfria filmen: `leverans/underlag/textfri/textfri_20_video75.mp4` (bild 0–3849). Uproots slutbild (128,3 s →)
    är ersatt med vår slutbild. Röstkostnad cirka 2 000 ElevenLabs-krediter, varav cirka 640 för viskningsförsöken.

## Att tänka på
- Uproots, Affresh, Tide och OxiClean kartonger syns i filmen, som i originalet.
- video48 är 0,25 s längre än originalet: sista bilden står kvar så att sista ordet inte klipps.
- Verktygen finns i `leverans/underlag/uproot_sv/`.
