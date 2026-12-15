# Landningssidor för batch 12: en egen sida per koncept (byggbrief, 2026-12-15)

Den här filen är allt du behöver för att bygga landningssidorna till Norrtvätts batch 12-annonser. Läs avsnitt 1–5
innan du gör något i butiken. Sidornas text står i avsnitt 6 (det gemensamma) och avsnitt 7 (ett blad per koncept).

Batch 12 byggs på samma sätt som batch 11. De fem batch 11-sidorna ligger live och är mallen.

## 1. Vad det här är

- **Butiken:** norrtvatt.se, som ligger på Ark (klonat tema). **Produkten:** Maskinrent, en enzymtablett som rengör
  tvättmaskinen.
- **Sidor som finns i dag:**
  - `/pages/darfor-luktar-tvatten` är husdjurssidan som de flesta annonser går till. Den säljer bra och ska ligga
    kvar orörd.
  - Fem batch 11-sidor ligger live: `/pages/tvatta-pa-30-grader`, `/pages/maskinen-som-foljde-med-huset`,
    `/pages/skoljmedel-och-sur-tvatt`, `/pages/barnens-tvatt` och `/pages/fungerar-maskinrent`. De ska också ligga
    kvar orörda.
- **Batch 12** är fem nya annonskoncept, C1–C5. Varje koncept har tre videoannonser (H1–H3) som öppnar olika men
  säger samma sak. Alla 15 videor är klara.
- **Vem annonserna talar till:** den som köper mest. En kvinna 55–64 år med hund, i villa i en småort eller på landet,
  som är noga med hemmet och tvättar mycket. Batch 11 gick till målgrupper utan husdjur. Batch 12 gör tvärtom, så
  husdjur får nämnas på de här sidorna.
- **Varje koncept får en egen landningssida.** Sidans första skärm ska upprepa det annonsen just sa. Den som klickar på
  en annons om sur tvätt på torkställningen ska landa på en sida om torkställningen, inte på en sida om NASA.
- **Annonserna är berättelser i jag-form** (en kvinna med hund, en reparatör, en dotter). **Sidorna är det inte.** De
  talar till besökaren i du-form, som batch 11-sidorna, och säger samma sak som berättelsen. Personerna ur annonserna
  (Sigge, reparatören, systern på tvätteriet, mamman) nämns inte på sidorna.
- **Sidorna byggs var för sig, en i taget.** De delar ungefär två tredjedelar av texten, men det är fem olika sidor med
  fem olika adresser. Bygg aldrig en gemensam sida för flera koncept.
- **Kopplingen koncept → sida är det viktigaste att hålla reda på.** Annonserna i ett koncept länkar bara till det
  konceptets sida. Hamnar en annons på fel sida går testet inte att läsa.

## 2. Registret: vilket koncept som hör till vilken sida

Det här registret är facit. Fyll i status när du bygger.

| Koncept | Annonser (namn i Ads Manager) | Annonsen handlar om | Sidans adress | Märkning | Status |
|---|---|---|---|---|---|
| **C1** Hundfilten | ny batch 12 – C1 H1, H2, H3 | Hon tvättade hundens filtar varje vecka, och det fick de egna lakanen att lukta hund | `norrtvatt.se/pages/hundens-filtar` | `b12-c1` | |
| **C2** Torkställningen | ny batch 12 – C2 H1, H2, H3 | Tvätten luktar surt när den torkar inne, fast det inte är torkställningens fel | `norrtvatt.se/pages/sur-tvatt-pa-torkstallningen` | `b12-c2` | |
| **C3** Lakanen | ny batch 12 – C3 H1, H2, H3 | Lakan som tvättas ofta och ändå luktar unket första natten | `norrtvatt.se/pages/unkna-lakan` | `b12-c3` | |
| **C4** Fjorton mil | ny batch 12 – C4 H1, H2, H3 | Långt till reparatören: tre saker att kolla själv innan man ringer | `norrtvatt.se/pages/innan-du-ringer-reparatoren` | `b12-c4` | |
| **C5** Näsblind | ny batch 12 – C5 H1, H2, H3 | Man känner inte lukten i sitt eget hem: dottern och mammans handdukar | `norrtvatt.se/pages/kanner-du-lukten-sjalv` | `b12-c5` | |

Status är en av: *inte skapad*, *utkast*, *förhandsvisad*, *godkänd av ägaren*, *publicerad*.

**De fem adresserna var lediga 2026-12-15.** Sajten svarar med kod 200 även för adresser som inte finns. En ledig
adress känns igen på att sidan saknar blocket `.ntlp`.

**Tills en sida är publicerad** går konceptets annonser till `/pages/darfor-luktar-tvatten`.

**Så håller du reda på kopplingen** (samma regler som för batch 11):

1. **Spara registret varaktigt,** på samma plats som batch 11-registret. Uppdatera det varje gång en sida skapas eller
   byter status.
2. **Märk varje sida i dess eget innehåll.** Märkningen syns inte för besökare, men den följer med sidan:
   - första raden i sidans innehåll är en kommentar, till exempel
     `<!-- BATCH 12 · C2 Torkställningen · annonser: ny batch 12 – C2 H1–H3 -->`
   - sidans yttersta element får attributet `data-koncept="b12-c2"`.
3. **Läs innan du ändrar.** Innan du gör något på en batch 12-sida: läs registret och sidans märkning, och skriv i ditt
   svar vilket koncept och vilken adress du arbetar med. Stämmer märkningen inte med registret: stanna och fråga.
4. **Skriv ut hela registret** i chatten efter varje sida du har skapat eller ändrat, med status och länk till
   förhandsvisningen.
5. **Adresserna ändras aldrig.** Annonserna länkar till dem. Är en adress upptagen: fråga ägaren, hitta inte på en ny.

## 3. Det här får inte röras

- Sidan `/pages/darfor-luktar-tvatten`. Den får bara läsas.
- De fem batch 11-sidorna (`data-koncept="b11-c1"` till `b11-c5`). De får bara läsas.
- Produktsidan `/products/norrtvatt-maskinvard-for-tvattmaskiner` med paketväljare och priser.
- Delade delar av temat: nedräkningen, kundraden, sidhuvud, sidfot och den delade fasta raden längst ner. En ändring
  där slår igenom på alla sidor.
- Andra utkast i butiken (till exempel TVÄTTRENT-utkastet och Danmark-utkasten). Inget av dem får följa med när en
  batch 12-sida publiceras.
- Menyn, omdirigeringar och alla andra sidor.
- En batch 12-sida som redan finns får bara ändras när ägaren ber om det. När du bygger C5 rör du inte C2.

## 4. Arbetsgång: en sida i taget

1. **Börja med att se vad som finns.** Kontrollera att de fem adresserna fortfarande är lediga och att batch 11-sidorna
   ser ut som när de byggdes.
2. **Bygg en sida åt gången, i ordningen C2, C5, C4, C3, C1.** C2 först, eftersom den är säsongsbunden (december till
   mars). C1 sist, eftersom husdjurssidan fungerar som reserv för den. Skapa aldrig flera sidor i samma steg.
3. **För varje sida:**
   - skapa den som utkast på sin adress, med stommen (avsnitt 6) och konceptets blad (avsnitt 7);
   - märk den enligt avsnitt 2;
   - kontrollera den enligt avsnitt 8;
   - visa ägaren en förhandsvisning, och vänta på ägarens ja innan du börjar på nästa sida.
4. **Publicera ingenting utan ägarens ja.** Utgå från en färsk kopia av det som ligger live, så att inget annat utkast
   följer med vid publiceringen.
5. **Kopiera inte en färdig sida till nästa koncept** utan att gå igenom varje block mot det nya bladet. Avsnitt 8 har
   en lista över ord som inte får följa med.
6. **Texten används ordagrant.** Inga egna tillägg och inga nya påståenden. Saknas en bild eller en uppgift: fråga.
7. **Ingen av sidorna läggs i menyn, och ingen omdirigering skapas.**
8. Ta en skärmbild av husdjurssidan och en batch 11-sida före och efter varje bygge, och visa att de är oförändrade.

## 5. Så byggs en sida tekniskt

1. **Utgå från koden i en batch 11-sida,** till exempel `/pages/skoljmedel-och-sur-tvatt`.
   - Hela utseendet ligger i sidans eget innehåll: ett block `.ntlp` med klasser som börjar på `nt-` (`nt-ad`,
     `nt-meta`, `nt-lead`, `nt-cap`, `nt-quote`, `nt-media`, `nt-box`, `nt-ba`, `nt-reviews`, `nt-offer`, `nt-btn`,
     `nt-trust`, `nt-small`).
   - Kopiera stommen och stilarna oförändrade och byt texten enligt avsnitt 6 och 7.
2. **Delade delar** (nedräkning, kundrad, erbjudandets märke och den delade fasta raden) hanteras exakt som på
   batch 11-sidorna. Batch 11-sidorna visar sin egen fasta rad med "2 PAKET −40 %". Gör likadant här.
3. **Köpknapparna** länkar till `/products/norrtvatt-maskinvard-for-tvattmaskiner`, som på batch 11-sidorna.
   Kontrollera att "2 Pack" kostar 619 kr där. Stämmer det inte: rapportera till ägaren.
4. **Bilder.** Tolv stillbilder ur annonserna ligger färdiga, kvadratiska och utan text:
   - mapp: `leverans/batch12/landningssidor/bilder/` på grenen `claude/funny-rubin-truuco` i `williamlind18/Admin`;
   - direktlänk per fil:
     `https://raw.githubusercontent.com/williamlind18/Admin/claude/funny-rubin-truuco/leverans/batch12/landningssidor/bilder/<filnamn>`;
   - ladda upp dem till butikens egen bildlagring. Länka inte till GitHub från sidan;
   - varje blad säger vilken fil som hör till vilket block. Övriga bilder är samma som på batch 11-sidorna.
5. **Sidtiteln** sätts som på batch 11-sidorna ("<sidtitel> – NORRTVÄTT").

## 6. Stommen: det som är gemensamt för alla fem sidor

Stommen är densamma som på batch 11-sidorna. Varje sida har blocken nedan, i den här ordningen. **Står ett block i
konceptets blad gäller bladets text. Annars gäller texten här.**

| Block | Innehåll | Text från |
|---|---|---|
| 1 | Topp: nedräkning, kundrad, meny | stommen |
| 2 | Märke, rad, rubrik, första bild | bladet |
| 3 | Inledning | bladet |
| 4 | Beviset | bladet |
| 5a | Förklaringen, början | bladet |
| 5b | Förklaringen, fortsättning | stommen |
| 5c | Förklaringen, slutrad | stommen (alla utom C4 har egen) |
| 6a | Knepen som inte hjälper: rubrik, ingress, lista | stommen (C2 har egen rubrik och ingress) |
| 6b | Raden om hett vatten | stommen (C3 har egen) |
| 6c | Raden om maskinrengörare | stommen (C1 har egen) |
| 7 | Enzymerna | stommen |
| 8a | Maskinrent | stommen |
| 8b | Rutan om husdjur på förpackningen | stommen (C1 har en mening i stället) |
| 9 | Före och efter | stommen (C1 har egen ordning) |
| 10a | De fyra stegen | stommen |
| 10b | Raden efter stegen | stommen (C1, C2, C3 och C4 har egen) |
| 11 | Recensioner | ordningen står i bladet |
| 12 | Erbjudandet | stommen (C2 och C5 har en extra rad) |
| 13 | Garantin | stommen |
| 14a | Konceptets egna frågor | bladet |
| 14b | Två gemensamma frågor | stommen (C1 har bara den första) |
| 14c | De sex befintliga frågorna | stommen |
| 15 | Slut | rubrik och text från bladet, resten från stommen |
| 16 | Fast rad längst ner | stommen |

**Block 1 – topp.** Nedräkning, kundrad och meny, som på batch 11-sidorna.

**Block 2 – det gemensamma.** Märke: ANNONS. Rad: FRÅN NORRTVÄTT · SVENSK TVÄTTVÅRD. Under rubriken: "Av Norrtvätt ·
4 min läsning · ★★★★★" med samma betyg och antal recensioner som batch 11-sidorna visar. Rubriken har en mörkblå och
en turkos del.

**Block 5b – förklaringen, fortsättning.**

> Dagens maskiner är dessutom snålare än för 20 år sedan. EU:s krav på energi- och vattenförbrukning har gjort att de
> använder mindre vatten och har täta luckor som stänger inne fukten långt efter att programmet är klart.
>
> Resultatet är en fet hinna i ett mörkt, fuktigt utrymme som aldrig blir riktigt varmt.
>
> Sen flyttar bakterierna in. För dem är hinnan mat. De bygger ett segt, slemmigt lager över sig, så kallad biofilm, och
> varje tvätt sköljer rakt igenom det och ut i dina handdukar.
>
> Det är den du känner lukten av.

Bild i block 5b: maskinen med tät lucka, som på batch 11-sidorna.

**Block 5c – förklaringen, slutrad.**

> Har du hund eller katt går det ännu fortare, eftersom håren fastnar i hinnan.

**Block 6a – "Men jag har ju redan testat allt?"**

> De flesta knep rengör bara det som syns, eller sköljer över hinnan:
>
> - ✕ Köra ett 90-gradersprogram med tom maskin
> - ✕ Maskinens eget rengöringsprogram
> - ✕ Mer tvättmedel
> - ✕ Mer sköljmedel
> - ✕ Ättika i facket
> - ✕ Bikarbonat i trumman

**Block 6b – raden om hett vatten.**

> Hett vatten ensamt är som att skölja en flottig stekpanna utan diskmedel. Det blir bättre i några dagar. Sen är
> lukten tillbaka, för hinnan sitter kvar.

Bild efter block 6b: beläggningen som skrapas ur gummilisten, som på batch 11-sidorna.

**Block 6c – raden om maskinrengörare.**

> Och de flesta maskinrengörare i butiken bygger på en enda sak: syrebaserat blekmedel, som också kallas aktivt syre.
> Det tar kalk och tvålrester. Men ensamt rår det inte på fett och protein.

**Block 7 – "Det som löser upp hinnan är enzymer".**

> Du har dem redan hemma. Det är enzymer som gör att ditt tvättmedel alls fungerar på 30 grader.
>
> Men där är de gjorda för fläckarna i kläderna, inte för det som sitter bakom trumman.
>
> Så arbetar tre enzymer mot hinnan:
>
> - **Amylas** löser upp resterna av tvätt- och sköljmedel som håller ihop allt.
> - **Proteas** bryter ner protein: hudflagor, svett och hår.
> - **Lipas** bryter ner fettet som bakterierna lever på.
>
> När lagren har släppt lyfter aktivt syre loss det som suttit fast, så att det spolas ut med vattnet.

**Block 8a – "Därför tog vi fram Maskinrent".**

> Norrtvätt är ett litet svenskt företag. Vi byggde in de tre enzymerna i en tablett som du lägger direkt i trumman.

Sedan produktbilden, innehållslistan ("Varje tablett innehåller: …") och stycket om parfymfri tablett, enskilda avlopp
och alla maskiner, ordagrant som på batch 11-sidorna.

**Block 8b – rutan om husdjur på förpackningen.**

> **Det står husdjur på förpackningen. Är den för mig?**
> Ja. Maskinrent togs först fram för hem med hund och katt, där hinnan växer fortast. Men hinnan består av samma saker i
> alla maskiner som tvättar svalt: fett, protein och rester av tvättmedel. Det är dem enzymerna bryter ner.

**Block 9 – före och efter.** Samma tre bildpar och bildtexter som på batch 11-sidorna, med "Smuts och beläggningar"
först.

**Block 10a – "Så enkelt är det".** De fyra stegen och bilden, ordagrant som på batch 11-sidorna.

**Block 10b – raden efter stegen.**

> Sedan tvättar du precis som förut. 12 tabletter räcker i ett år.

**Block 11 – "Vad kunderna säger".** Betygsraden som på batch 11-sidorna. Fyra recensioner, ordagrant från butiken, i
den ordning bladet anger. De fem som finns att välja på:

| Kort namn | Rubrik | Finns på |
|---|---|---|
| Helena | "Perfekt när man har hund" | husdjurssidan |
| Leif | "Var skeptisk men blev positivt överraskad" | batch 11-sidorna |
| Pernilla | "Stor skillnad på vår gamla maskin" | batch 11-sidorna |
| Sara | "Äntligen luktar tvätten faktiskt rent" | batch 11-sidorna |
| Jessica | "Önskar att jag hade hittat dessa tidigare" | batch 11-sidorna |

**Block 12 – erbjudandet.**
- Märke: samma som batch 11-sidorna visar den dag sidan publiceras (i dag "JULREA🎅").
- Rubrik: **2 paket – 40 % rabatt**
- Text: "619 kr i stället för 998 kr. Två paket räcker i två år, ungefär 26 kr i månaden."
- Knapp: **Beställ 2 paket för 619 kr →**
- Raden under knappen och förtroenderaden som på batch 11-sidorna: Fri frakt · 30 dagars garanti · Betala med
  Klarna · Svensk kundservice.
- Innan en sida publiceras: fråga ägaren om erbjudandet och märket fortfarande gäller.

**Block 13 – garantin.** Ordagrant som på batch 11-sidorna ("Prova helt riskfritt i 30 dagar …").

**Block 14b – två gemensamma frågor** (efter konceptets egna):

> **Räcker det inte att köra 90 grader ibland?**
> Hett vatten tar en del, men det löser inte upp den feta hinnan. Därför kommer lukten ofta tillbaka efter några dagar.
> Enzymerna bryter ner hinnan så att den spolas ut.
>
> **Varför står det husdjur på förpackningen?**
> Tabletten togs först fram för hem med hund och katt, där hinnan växer fortast. Den fungerar på samma sätt i alla
> maskiner.

**Block 14c.** De sex befintliga frågorna med sina svar, ordagrant som på batch 11-sidorna.

**Block 15 – slut, det gemensamma.**
- Knapp: **Beställ Maskinrent →** med raden "2 paket −40 % · fri frakt · 30 dagars garanti"
- Ansvarsrad: "Det här är en annons från Norrtvätt."

**Block 16 – fast rad längst ner.** "2 PAKET −40 %" och "619 kr · räcker i 2 år", knapp "Se erbjudandet".

**Det här från husdjurssidan tas inte med på någon batch 12-sida:** rubriken om ekosystem, NASA-avsnitten och
NASA-meningen i ansvarsraden, "Upp till 50 % rabatt" och "Se priser och lagerstatus".

## 7. Konceptbladen

Varje blad börjar med vad annonsen säger, så att du ser varför sidan ser ut som den gör.

---

### C1 – Hundfilten

- **Adress:** `/pages/hundens-filtar` · **Märkning:** `b12-c1`
- **Sidtitel:** Därför luktar lakanen hund fast du tvättar hundens filtar varje vecka
- **Annonserna säger:** hon tvättade hundens filtar varje vecka för att det inte skulle lukta hund hemma. Det var just
  det som fick de egna lakanen att lukta. Bakom trumman satt en hinna full av hår. Lösningen var inte att sluta
  tvätta hundens saker.
- **Den här sidan är till för hundägare.** Därför kommer hundbilderna och hundrecensionen först, och rutan "Är den för
  mig?" behövs inte.

**Block 2 – rubrik.**
- Mörkblå del: **Tvättar du hundens filtar varje vecka?**
- Turkos del: **Då kan det vara därför era egna lakan luktar hund – och du behöver inte sluta tvätta dem**
- Bild: `b12_c1_hero_hundfilten.jpg`. Bildtext: "Det som sitter löst skakar du av. Resten lossnar först i vattnet."

**Block 3 – inledning.**

> Du är noga. Hundens bädd, filten i soffan och handdukarna i hallen tvättas varje vecka. Du skakar dem ute först och
> torkar ur trumman efteråt.
>
> Hemma hos er ska det inte lukta hund.
>
> Och ändå händer det:
>
> - Ett rent lakan ur linneskåpet luktar blöt hund, fast hunden aldrig har legat på det.
> - Handdukarna i badrummet luktar likadant så fort de blir fuktiga.
> - Du tvättar ännu oftare. Och det blir värre.
>
> Du har inte slarvat. Det är tvärtom: du har tvättat hundens saker så ofta att maskinen aldrig hann bli ren emellan.

**Block 4 – "Vart tar håren vägen?"**

> Det som sitter löst skakar du av ute. Resten lossnar först i vattnet. Och allt åker inte ut med avloppet.
>
> En del blir kvar i maskinen. Inte i trumman du torkar ur, utan på baksidan av den.
>
> *[Markerad ruta]* Du kan se kanten av det själv. Vik undan gummilisten runt luckan och titta i vecket. Sitter det hår
> och en grå beläggning där, sitter det oftast mer av samma sak bakom trumman.

Bild: `b12_c1_har_i_gummilisten.jpg`. Bildtext: "Hår i gummilistens veck. Bakom trumman syns det inte."

**Block 5a – "Du tvättar inte bort hunden. Du flyttar in honom i maskinen."**

> Bakom trumman du ser finns en yttertrumma. Utrymmet mellan dem är slutet, och dit når ingen trasa.
>
> Där lägger sig rester av tvätt- och sköljmedel som en kladdig hinna. I den fastnar håren och fettet från pälsen. Ju
> oftare hundens saker tvättas, desto mer finns det som kan fastna.

**Block 5c – slutrad** (i stället för stommens):

> Det är därför ett lakan kan lukta hund, fast hunden aldrig har legat på det.

**Block 6c – raden om maskinrengörare** (i stället för stommens):

> Och de flesta maskinrengörare i butiken bygger på en enda sak: syrebaserat blekmedel, som också kallas aktivt syre.
> Det tar kalk och tvålrester. Men ensamt rår det inte på fett och protein. Och hundhår är protein.

**Block 8b – en mening i stället för rutan** (samma mening som på husdjurssidan):

> Husdjursägare brukar märka störst skillnad. Päls och hudfett är precis den blandning som enzymerna är gjorda för att
> bryta ner.

**Block 9 – före och efter** (egen ordning): "Djurhår i trumman" först, sedan "Smuts och beläggningar", sedan "Djurlukt
och missfärgningar". Efter bildparen, om ägaren godkänner bilden: `b12_c1_hinken.jpg` med bildtexten "Det som har
lossnat spolas ut med vattnet."

**Block 10b – raden efter stegen** (i stället för stommens):

> Sedan tvättar du hundens filtar precis som förut. 12 tabletter räcker i ett år.

**Block 11 – recensioner:** Helena, Jessica, Sara, Pernilla.

**Block 14a – konceptets frågor.**

> **Ska jag sluta tvätta hundens saker i maskinen?**
> Nej. Fortsätt precis som förut. Tabletten tar en gång i månaden hand om det som fastnar bakom trumman.
>
> **Jag skakar filtarna och torkar ur trumman. Räcker inte det?**
> Det tar det som sitter löst och det du ser. Håren som lossnar i vattnet hamnar bakom trumman, och dit når ingen
> trasa.

**Block 14b:** bara frågan "Räcker det inte att köra 90 grader ibland?". Frågan om husdjur på förpackningen tas inte
med.

**Block 15 – slut.**
- Rubrik: **Fortsätt tvätta hundens filtar.**
- Text: "Låt en tablett i månaden ta hand om det som fastnar bakom trumman."

---

### C2 – Torkställningen

- **Adress:** `/pages/sur-tvatt-pa-torkstallningen` · **Märkning:** `b12-c2`
- **Sidtitel:** Därför luktar tvätten surt på torkställningen
- **Annonserna säger:** torktumlaren får stå för elens skull, tvätten torkar inne i två dygn och börjar lukta surt. Det
  är inte torkställningens fel. Forskare har pekat ut en bakterie som huvudorsak, och den har hittats i
  tvättmaskiner. Du kan testa själv med en handduk. Du behöver inte börja torktumla igen.
- **Viktigt på den här sidan:** inga kronor eller procent om el, och inget löfte om besparing. Forskningen beskrivs
  med de ord som står här, med källraden.

**Block 2 – rubrik.**
- Mörkblå del: **Luktar tvätten surt innan den ens har hunnit torka?**
- Turkos del: **Det är inte torkställningens fel – och du behöver inte börja torktumla igen**
- Bild: `b12_c2_hero_torkstallning.jpg`. Bildtext: "Torkställningen ger lukten tid. Men den kommer någon annanstans
  ifrån."

**Block 3 – inledning.**

> Elen är dyr, så torktumlaren får stå. Tvätten hänger på torkställning i tvättstugan eller i källaren, och där tar den
> två dygn på sig att torka.
>
> Någon gång under de två dygnen börjar den lukta surt. Värst är handdukarna.
>
> Du har gjort allt som alla tipsar om:
>
> - Hängt glesare.
> - Ställt dit en fläkt.
> - Kanske köpt en avfuktare.
>
> Tvätten torkar fortare. Men den luktar fortfarande.
>
> Det är inte ditt fel, och det är inte torkställningens.

**Block 4 – "Lukten finns redan i tyget när du hänger upp det".**

> Det är inte torkningen i sig som luktar. Lukten kommer från bakterier som redan sitter i tyget när du hänger upp det.
>
> Forskare har pekat ut en av dem som huvudorsaken till lukten av sur tvätt. Den tål att torka, och den vaknar när
> tyget blir fuktigt igen.
>
> *[Markerad ruta]* Samma bakterie har hittats inne i tvättmaskiner. Torkställningen ger den bara tid.
>
> *[Liten källrad]* Källa: Kubota m.fl., Applied and Environmental Microbiology, 2012.
>
> **Testa själv i kväll.** Ta en ren, torr handduk och blöt ett hörn i varmt vatten. Luktar den disktrasa är det inte
> torkningen som är felet. Då följde lukten med ur maskinen.

Bild vid testet: `b12_handdukstestet.jpg`. Ingen bildtext.

**Block 5a – "Så får tvätten med sig lukten ur maskinen".**

> Varje tvätt lämnar lite kvar i maskinen: hudfett, svett och rester av tvätt- och sköljmedel. Det sätter sig på
> baksidan av trumman, där du inte ser det, och bygger på tvätt efter tvätt.

**Block 5c – slutrad** (i stället för stommens):

> Så när du hänger upp tvätten har den redan fått med sig det som luktar. Sen får det två dygn på sig i fuktig luft.
>
> Har du hund eller katt går det ännu fortare, eftersom håren fastnar i hinnan.

**Block 6a – rubrik och ingress** (i stället för stommens; listan är densamma):
- Rubrik: **Fläkt, avfuktare och glesare hängning?**
- Ingress: "De får tvätten att torka fortare. Men de tar inte bort det som följde med ur maskinen. Torktumlaren
  fungerar på samma sätt: värmen hinner före lukten, men den kommer tillbaka när tyget blir fuktigt. Och de vanliga
  knepen för maskinen rengör bara det som syns, eller sköljer över hinnan:"

**Block 10b – raden efter stegen** (i stället för stommens):

> Sedan hänger du tvätten precis som förut. 12 tabletter räcker i ett år.

**Block 11 – recensioner:** Sara, Pernilla, Leif, Jessica.

**Block 12 – extra rad** efter stommens text: "Och torktumlaren kan få stå."

**Block 14a – konceptets frågor.**

> **Måste jag börja torktumla igen?**
> Nej. Fortsätt torka på torkställning. Du kör bara tabletten i ett varmt program med tom maskin en gång i månaden.
>
> **Behöver jag en avfuktare?**
> En avfuktare får tvätten att torka fortare, och det är bra. Men den tar inte bort det som följde med ur maskinen.
> Gör handdukstestet, så ser du var lukten kommer ifrån.

**Block 15 – slut.**
- Rubrik: **Låt torktumlaren stå.**
- Text: "Låt en tablett i månaden ta hand om det som sitter bakom trumman."

---

### C3 – Lakanen

- **Adress:** `/pages/unkna-lakan` · **Märkning:** `b12-c3`
- **Sidtitel:** Därför luktar lakanen unket fast de är nytvättade
- **Annonserna säger:** hon byter lakan två gånger i veckan, och ändå luktade de unket redan första natten. Hon var
  säker på att felet satt hos henne. Det gjorde det inte: svett är protein och fett, och ju oftare lakanen tvättas,
  desto mer hamnar bakom trumman.
- **Viktigt på den här sidan:**
  - Sidan påstår ingenting om besökarens kropp eller hälsa. Den frågar aldrig om besökaren svettas, och orden
    klimakteriet, vallningar och sömn används inte.
  - Texten handlar om lakanen och maskinen. Lägg inte till något om kroppen.
  - Systern på tvätteriet är annonsens berättelse. Hon nämns inte på sidan, och sidan påstår ingenting om hur
    tvätterier arbetar.

**Block 2 – rubrik.**
- Mörkblå del: **Luktar lakanen unket, fast du tvättar dem oftare än någonsin?**
- Turkos del: **Det är inte dig det är fel på. Det är maskinen**
- Bild: `b12_c3_hero_sangen.jpg`. Bildtext: "Nybäddat ska inte lukta någonting."

**Block 3 – inledning.**

> Du bäddar rent på kvällen. När du lägger huvudet på kudden luktar örngottet unket. Inte smutsigt, utan instängt, som
> en fuktig källare.
>
> Lakanen är nytvättade. Du byter dem oftare än förr.
>
> Och du har redan försökt:
>
> - Tvättat oftare, och varmare.
> - Bytt tvättmedel och hällt i mer sköljmedel.
> - Kanske köpt nya kuddar och ett nytt täcke.
>
> Lukten försvinner i några dagar och kommer sen tillbaka.
>
> Det är lätt att tro att felet sitter hos en själv. Det gör det inte.

**Block 4 – "Ju oftare du tvättar lakan, desto mer hamnar i maskinen".**

> Lakan är det vi ligger närmast, natt efter natt. Det som fastnar i dem är svett, och svett är inte bara vatten. Det är
> protein och fett från huden.
>
> Det mesta försvinner ur lakanen när du tvättar. Men lite blir kvar i maskinen efter varje tvätt.
>
> *[Markerad ruta]* Den som tvättar lakan två gånger i veckan i stället för varannan vecka fyller på fyra gånger så
> fort. Du har inte tvättat fel. Du har tvättat mer än maskinen hinner med.

Bild: `b12_c3_lakan_i_maskinen.jpg`. Ingen bildtext.

**Block 5a – "Det som luktar sitter bakom trumman".**

> Bakom trumman du ser finns en yttertrumma, och utrymmet mellan dem är slutet. Där lägger sig rester av tvätt- och
> sköljmedel som en kladdig hinna. I den fastnar fettet och proteinet.

**Block 5c – slutrad** (i stället för stommens):

> Det är därför det luktar redan när du bäddar. Och mer sköljmedel gör det inte bättre. Det blir bara mer hinna.
>
> Har du hund eller katt går det ännu fortare, eftersom håren fastnar i hinnan.

**Block 6b – raden om hett vatten** (i stället för stommens):

> Att tvätta lakanen på 60 grader är bra för lakanen. Men det tar inte det som sitter bakom trumman. Hett vatten ensamt
> är som att skölja en flottig stekpanna utan diskmedel. Det blir bättre i några dagar. Sen är lukten tillbaka, för
> hinnan sitter kvar.

**Block 10b – raden efter stegen** (i stället för stommens):

> Sedan tvättar du lakanen precis som förut. 12 tabletter räcker i ett år.

**Block 11 – recensioner:** Sara, Leif, Pernilla, Jessica.

**Block 14a – konceptets frågor.**

> **Måste jag tvätta lakanen varmare eller oftare?**
> Nej. Tvätta dem som du gör i dag. Du kör bara tabletten i ett varmt program med tom maskin en gång i månaden.
>
> **Hamnar det rester av tabletten i lakanen?**
> Tabletten körs i tom maskin, och programmet sköljer ur den innan du lägger i någon tvätt. Den är parfymfri.

**Block 15 – slut.**
- Rubrik: **Lakan som faktiskt är rena.**
- Text: "Låt en tablett i månaden ta hand om det som sitter bakom trumman."

---

### C4 – Fjorton mil

- **Adress:** `/pages/innan-du-ringer-reparatoren` · **Märkning:** `b12-c4`
- **Sidtitel:** Luktar tvättmaskinen? Kolla tre saker innan du ringer en reparatör
- **Annonserna säger:** reparatören körde fjorton mil till en maskin som inte var trasig, och bara framkörningen
  kostade nittonhundra kronor. Det finns tre saker man kan kolla själv innan man ringer någon eller köper en ny
  maskin. Luktar maskinen är den oftast inte trasig, bara smutsig där man inte kommer åt.
- **Viktigt på den här sidan:**
  - Raden om läckage, oljud och felkod ska stå kvar. Ingen ska låta bli att ringa när något faktiskt är trasigt.
  - Sidan lovar inte att tabletten lagar en maskin. Den säger "oftast inte trasig", aldrig "inte trasig".

**Block 2 – rubrik.**
- Mörkblå del: **Luktar tvättmaskinen? Kolla tre saker innan du ringer en reparatör**
- Turkos del: **Oftast är den inte trasig. Den är smutsig på ett ställe du inte kommer åt**
- Bild: `b12_c4_hero_gummilisten.jpg`. Bildtext: "Det svarta i gummilistens veck är bara kanten av det."

**Block 3 – inledning.**

> Bor du långt från närmaste stad vet du vad det kostar att få ut en reparatör. Framkörningen kostar lika mycket om han
> är där i fem minuter eller i två timmar.
>
> Så när maskinen börjar lukta står du inför ett val:
>
> - Ringa någon, och betala närmare två tusen kronor innan arbetet ens har börjat.
> - Köpa en ny maskin, fast den gamla tvättar som den ska.
> - Eller fortsätta som förut, med handdukar som luktar unket.
>
> Du har redan kört den tom på 90 grader. Du har testat ättika, bikarbonat och maskinrengöring från butiken. Lukten
> försvann i några dagar och kom sen tillbaka.
>
> Innan du ringer någon: kolla tre saker själv.

**Block 4 – "Tre saker att kolla innan du ringer".** Tre numrerade steg med var sin bild.

> **1. Gummilisten.** Dra undan gummilisten i luckan och titta i vecket.

Bild: `b12_c4_koll1_gummilisten.jpg`

> **2. Tvättmedelsfacket.** Dra ut facket helt och lys in i hålet bakom.

Bild: `b12_c4_koll2_facket.jpg`

> **3. Handduken.** Blöt ett hörn på en ren, torr handduk i varmt vatten och lukta på den.

Bild: `b12_c4_koll3_handduken.jpg`

> *[Markerad ruta]* Är det svart i vecket, slemmigt bakom facket eller luktar handduken disktrasa? Då är maskinen
> oftast inte trasig. Den är smutsig, på ett ställe du inte kommer åt.
>
> Läcker maskinen, låter den illa eller visar den en felkod ska du förstås ringa en reparatör. Men luktar den bara: gör
> de tre kollarna först.

**Block 5a – "Det du ser i gummilisten är bara kanten".**

> Bakom trumman du ser finns en yttertrumma. Utrymmet mellan dem är slutet från fabriken, och dit når ingen trasa.
>
> Där lägger sig rester av tvätt- och sköljmedel som en hinna. I den fastnar hår, hudfett och allt annat som tvätten
> släpper ifrån sig. År efter år bygger det på.

**Block 10b – raden efter stegen** (i stället för stommens):

> Sedan tvättar du precis som förut. 12 tabletter räcker i ett år, och de skickas hem till dig med fri frakt.

**Block 11 – recensioner:** Pernilla, Leif, Sara, Jessica.

**Block 14a – konceptets frågor.**

> **Hur vet jag att maskinen inte är trasig?**
> Tvättar, centrifugerar och tömmer den som vanligt, och visar den ingen felkod, är lukten sällan ett tecken på att
> något är sönder. Gör de tre kollarna. Läcker den, låter den illa eller visar den en felkod ska du ringa en
> reparatör.
>
> **Jag har enskilt avlopp. Går det bra?**
> Ja. Tabletten är säker för enskilda avlopp.
>
> **Hur får jag hem den?**
> Den skickas hem till dig med spårbar frakt, och frakten är fri.

**Block 15 – slut.**
- Rubrik: **Ring inte någon än.**
- Text: "Gör de tre kollarna och kör en tablett. Märker du ingen skillnad får du pengarna tillbaka inom 30 dagar."

---

### C5 – Näsblind

- **Adress:** `/pages/kanner-du-lukten-sjalv` · **Märkning:** `b12-c5`
- **Sidtitel:** Därför känner du inte hur din egen tvätt luktar
- **Annonserna säger:** dottern har aldrig vågat säga till sin mamma att handdukarna luktar. Mamman känner det inte
  själv, eftersom näsan stänger av lukter som den känner varje dag. Ett test med en ren handduk visar det. Felet sitter
  i maskinen och är ingens fel. Två paket: ett till dig och ett till mamma.
- **Viktigt på den här sidan:**
  - Sidan påstår aldrig att det luktar hemma hos besökaren. Den säger att ingen känner lukten i sitt eget hem, och ger
    ett test.
  - Tonen är varm. Ingen hånas, och ingen har slarvat.

**Block 2 – rubrik.**
- Mörkblå del: **Du känner inte hur ditt eget hem luktar.**
- Turkos del: **Näsan stänger av lukter den känner varje dag. Så här testar du dina egna handdukar**
- Bild: `b12_c5_hero_handduken.jpg`. Bildtext: "En nytvättad handduk kan lukta, utan att den som bor där känner det."

**Block 3 – inledning.**

> Du känner lukten hemma hos andra. Men aldrig hemma hos dig själv.
>
> Det beror inte på att det är renare hos dig. Näsan vänjer sig vid lukter som den känner hela tiden, och efter en stund
> slutar hjärnan att rapportera dem.
>
> Därför kan det vara så här:
>
> - Den renligaste människa du vet har handdukar som luktar instängt, och hon märker det inte.
> - Gästerna känner det, men säger ingenting.
> - Och du kan inte veta hur det är hemma hos dig.
>
> Ingen har slarvat. Man blir hemmablind, fast med näsan.
>
> Men det finns ett enkelt sätt att ta reda på det.

**Block 4 – "Testet: en ren handduk och varmt vatten".**

> 1. Ta en ren, torr handduk ur skåpet.
> 2. Ta med den någon annanstans: till jobbet, hem till en vän eller ut i friska luften en stund.
> 3. Blöt ett hörn i varmt vatten och lukta.
>
> *[Markerad ruta]* Luktar hörnet disktrasa? Då sitter lukten kvar i tyget, fast handduken är nytvättad. Och då kommer
> den oftast från maskinen den tvättades i.

Bild: `b12_handdukstestet.jpg`. Ingen bildtext.

**Block 5a – "Det sitter inte i handdukarna. Det sitter i maskinen."**

> Bakom trumman du ser finns en yttertrumma, och utrymmet mellan dem är slutet. Där lägger sig rester av tvätt- och
> sköljmedel som en kladdig hinna. I den fastnar hår, hudfett och svett.

**Block 5c – slutrad** (i stället för stommens):

> Det bygger på så långsamt att ingen märker när det börjar. Därför hjälper det inte att tvätta oftare.
>
> Har du hund eller katt går det ännu fortare, eftersom håren fastnar i hinnan.

**Block 11 – recensioner:** Sara, Pernilla, Jessica, Leif.

**Block 12 – extra rad** efter stommens text: "Behåll båda, eller ge det ena till någon du tycker om."

**Block 14a – konceptets frågor.**

> **Hur vet jag om min egen tvätt luktar?**
> Gör testet: ta med en ren, torr handduk hemifrån, blöt ett hörn i varmt vatten och lukta. Eller be någon som inte bor
> hos dig att lukta på den.
>
> **Hur tar jag upp det med någon annan?**
> Du behöver inte säga hur det luktar. Säg att tvättmaskiner får en beläggning bakom trumman med åren, och kör en
> tablett tillsammans. Det är ingens fel.
>
> **Kan jag ge bort det ena paketet?**
> Ja. Erbjudandet gäller två paket, och du gör vad du vill med dem.

**Block 15 – slut.**
- Rubrik: **Ett till dig. Ett till någon du tycker om.**
- Text: "Låt en tablett i månaden ta hand om det som sitter bakom trumman, hemma hos er båda."

## 8. Kontroll av varje sida innan du visar den

- **Rätt koncept på rätt adress.** Adressen, märkningen i sidan och registret säger samma sak.
- **Alla block finns, i stommens ordning,** och varje block som bladet har egen text för använder bladets text.
- **Inget från batch 11-sidan du utgick från har följt med.** Sök efter de här orden och fraserna. Ingen av dem hör
  hemma på en batch 12-sida:
  - "eco-programmet", "manualen", "måndagsexemplar", "Fortsätt tvätta på 30 grader";
  - "följde med när du köpte", "förra ägarna", "Gör maskinen till din egen";
  - "Behåll doften", "doftpärlor", "Ska jag sluta med sköljmedel?";
  - "barnens", "välling", "bodyn", "Fortsätt tvätta milt";
  - "bluff", "Tro oss inte", "Tre saker du kan kontrollera själv";
  - `data-koncept="b11-` och `BATCH 11`.
- **Inget har följt med mellan batch 12-sidorna.** De här orden hör bara hemma på en sida:

  | Ord | Bara på |
  |---|---|
  | "torkställning", "torktumla", "avfuktare", "Kubota" | C2 |
  | "örngott", "bäddar", "Lakan som faktiskt är rena" | C3 |
  | "reparatör", "framkörning", "felkod", frågan "Jag har enskilt avlopp" | C4 |
  | "hemmablind", "någon du tycker om" | C5 |
  | "hundens filtar", "linneskåpet", "Husdjursägare brukar märka störst skillnad" | C1 |

- **C1:** rutan "Det står husdjur på förpackningen. Är den för mig?" finns inte på sidan.

- **Inget från husdjurssidan har följt med:** ekosystem, NASA, "Upp till 50 % rabatt".
- **C3:** inga ord om kroppen eller hälsan har lagts till (se bladet).
- **C4:** raden om läckage, oljud och felkod står kvar i block 4 och i frågan i block 14a.
- **Rubriken ryms på första skärmen** i mobilbredd (390 px). Ta skärmbilder i mobil och på dator. Nästan alla besökare
  kommer från Facebook på mobilen.
- **Alla länkar provklickas,** och priset i block 12 jämförs med produktsidan.
- **Husdjurssidan och batch 11-sidorna är oförändrade** (skärmbild före och efter).
- **Rapportera så här:** koncept, adress, länk till förhandsvisningen, status, avvikelser från briefen och sist hela
  registret.

## 9. Bra att veta

- **Mätning.** Varje sida har egen adress, så besök och konvertering går att läsa per koncept i Ark. Dra ingen slutsats
  om en sida före cirka 300 besök.
- **Rabatten.** 619 kr mot 998 kr är cirka 38 %. Sidorna och annonserna säger 40 %, enligt ägarens beslut.
- **Aktivt syre.** Tabletten innehåller ett syrebaserat blekmedel. Därför säger sidorna "ensamt rår det inte på fett
  och protein" och aldrig "utan blekmedel".
- **Forskningen på C2-sidan.** Studien pekar ut en bakterie (Moraxella osloensis) som huvudorsak till lukten av sur
  tvätt och visar att den tål uttorkning. Senare studier har hittat den i hushållens tvättmaskiner. Sidan säger "en
  av dem" och "har hittats", inte att all lukt kommer ur maskinen. Ändra inte de orden.
- **Kronorna på C4-sidan.** "Närmare två tusen kronor" bygger på exempel från svenska forum 2026 (cirka 1 800–1 900 kr
  i framkörning). Vill ägaren slippa siffran: "Ringa någon, och betala för framkörningen innan arbetet ens har
  börjat."
- **Bilderna.** Stillbilderna kommer ur samma filmmaterial som annonserna, inte ur egna foton. Inga ansikten och inga
  andra varumärken syns. Hinken på C1-sidan visar vatten ur en maskin efter rengöring och bör godkännas av ägaren
  särskilt.
- **Recensionerna.** Bara de fem recensioner som redan står på butikens sidor används, ordagrant.

## 10. Frågor till ägaren innan något publiceras

1. **Erbjudandet och märket.** Gäller två paket för 619 kr och julreamärket den dag sidan publiceras?
2. **C4:** är "närmare två tusen kronor" i block 3 i sin ordning, eller ska raden utan siffra användas?
3. **C1:** får bilden på hinken vara med i block 9?
4. **Bilderna i övrigt:** är det i sin ordning att stillbilder ur annonserna används på sidorna?
