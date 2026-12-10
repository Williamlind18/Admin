# Landningssidor för batch 11: en egen sida per koncept (byggbrief, 2026-12-10)

Den här filen är allt du behöver för att bygga landningssidorna till Norrtvätts nya annonser. Läs avsnitt 1–5 innan du
gör något i butiken. Sidornas text står i avsnitt 6 (det gemensamma) och avsnitt 7 (ett blad per koncept).

## 1. Vad det här är

- **Butiken:** norrtvatt.se. **Produkten:** Maskinrent, en enzymtablett som rengör tvättmaskinen.
- **I dag** går nästan all annonstrafik till en enda landningssida, `/pages/darfor-luktar-tvatten`. Den är skriven för
  husdjursägare och säljer bra. Den ska ligga kvar orörd.
- **Batch 11** är fem nya annonskoncept, C1–C5, för målgrupper utan husdjur. Varje koncept har tre videoannonser
  (H1–H3) som öppnar olika men säger samma sak.
- **Varje koncept får en egen landningssida.** Sidans första skärm ska upprepa det annonsen just sa. Den som klickar på
  en annons om sköljmedel ska landa på en sida om sköljmedel, inte på en sida om elräkningen eller om hundar.
- **Sidorna byggs var för sig, en i taget.** De har samma uppbyggnad och delar ungefär två tredjedelar av texten, men
  det är fem olika sidor med fem olika adresser. Bygg aldrig en gemensam sida för flera koncept.
- **Kopplingen koncept → sida är det viktigaste att hålla reda på.** Annonserna i ett koncept länkar bara till det
  konceptets sida. Hamnar en annons på fel sida går testet inte att läsa.

Annonserna görs i en annan session. C1 H1 är klar. C1 H2–H3 och C2–C5 görs efter hand, i ordningen C3, C2, C5, C4.

## 2. Registret: vilket koncept som hör till vilken sida

Det här registret är facit. Fyll i sid-id och status när du bygger.

| Koncept | Annonser (namn i Ads Manager) | Målgrupp | Sidans adress | Märkning | Sid-id | Status |
|---|---|---|---|---|---|---|
| **C1** 30-gradersfällan | ny batch 11 – C1 H1, H2, H3 | Tvättar på 30–40 grader för att spara el | `norrtvatt.se/pages/tvatta-pa-30-grader` | `b11-c1` | | |
| **C2** Maskinen som följde med huset | ny batch 11 – C2 H1, H2, H3 | Köpte bostad där tvättmaskinen ingick, eller köpte begagnat | `norrtvatt.se/pages/maskinen-som-foljde-med-huset` | `b11-c2` | | |
| **C3** Sköljmedelsfällan | ny batch 11 – C3 H1, H2, H3 | Vill att tvätten ska dofta: sköljmedel, doftpärlor, extra tvättmedel | `norrtvatt.se/pages/skoljmedel-och-sur-tvatt` | `b11-c3` | | |
| **C4** Barnens kläder | ny batch 11 – C4 H1, H2, H3 | Småbarnsföräldrar och mor- och farföräldrar | `norrtvatt.se/pages/barnens-tvatt` | `b11-c4` | | |
| **C5** Skeptikern | ny batch 11 – C5 H1, H2, H3 | Har sett annonserna men tror inte på tabletten | `norrtvatt.se/pages/fungerar-maskinrent` | `b11-c5` | | |

Husdjursannonserna (alla annonser utanför batch 11) länkar som förut till `/pages/darfor-luktar-tvatten`.

Status är en av: *inte skapad*, *utkast*, *förhandsvisad*, *godkänd av ägaren*, *publicerad*.

**Så håller du reda på kopplingen:**

1. **Spara registret varaktigt.** Skriv in tabellen ovan där du sparar sådant som ska finnas kvar mellan sessioner
   (projektets minnesfil eller en egen fil, till exempel `landningssidor_batch11.md`). Uppdatera den varje gång en sida
   skapas eller byter status. Har du ingen sådan plats: säg det till ägaren.
2. **Märk varje sida i dess eget innehåll.** Märkningen syns inte för besökare, men den följer med sidan:
   - första raden i sidans innehåll är en kommentar, till exempel
     `<!-- BATCH 11 · C3 Sköljmedelsfällan · annonser: ny batch 11 – C3 H1–H3 -->`
   - sidans yttersta element får attributet `data-koncept="b11-c3"`.
3. **Läs innan du ändrar.** Innan du gör något på en batch 11-sida: läs registret och sidans märkning, och skriv i ditt
   svar vilket koncept och vilken adress du arbetar med. Stämmer märkningen inte med registret: stanna och fråga.
4. **Skriv ut hela registret** i chatten efter varje sida du har skapat eller ändrat, med sid-id, status och länk till
   förhandsvisningen.
5. **Adresserna ändras aldrig.** Annonserna länkar till dem. Är en adress upptagen: fråga ägaren, hitta inte på en ny.
6. **Frågar ägaren "vilken sida hör till C4?"** ska svaret komma ur registret, inte ur minnet.

## 3. Det här får inte röras

- Sidan `/pages/darfor-luktar-tvatten` (id `gid://shopify/Page/716210602332`). Den får bara läsas.
- Produktsidan `/products/norrtvatt-maskinvard-for-tvattmaskiner` med paketväljare och priser.
- Temat, mallen `page` och alla delade sektioner (nedräkningen, den fasta raden längst ner, sidhuvud, sidfot). En
  ändring där slår igenom på den nuvarande landningssidan och på andra sidor.
- Menyn, omdirigeringar och alla andra sidor.
- En batch 11-sida som redan finns får bara ändras när ägaren ber om det. När du bygger C3 rör du inte C1.

## 4. Arbetsgång: en sida i taget

1. **Börja med att se vad som finns.** Kontrollera vilka av de fem adresserna som redan har en sida. Finns
   `/pages/tvatta-pa-30-grader` redan (den kan ha byggts efter en tidigare brief): bygg inte om den. Jämför den med
   C1-bladet i avsnitt 7, rapportera skillnaderna, lägg till märkningen och för in den i registret.
2. **Bygg en sida åt gången, i ordningen C1, C3, C2, C5, C4.** Skapa aldrig flera sidor i samma steg.
3. **För varje sida:**
   - skapa den som utkast på sin adress, med stommen (avsnitt 6) och konceptets blad (avsnitt 7);
   - märk den enligt avsnitt 2;
   - kontrollera den enligt avsnitt 8;
   - visa ägaren en förhandsvisning, och vänta på ägarens ja innan du börjar på nästa sida.
4. **Publicera ingenting.** En sida publiceras först när ägaren säger till, och det sker när konceptets annons är klar.
   Sidtexten är avstämd mot annonsmanusen (2026-12-10). Ändras ett manus skickar ägaren ändringen.
5. **Kopiera inte en färdig batch 11-sida till nästa koncept** utan att gå igenom varje block mot det nya bladet.
   30-gradersorden från C1 står på många ställen (avsnitt 8 har en lista).
6. **Texten används ordagrant.** Inga egna tillägg och inga nya påståenden. Saknas en bild eller en uppgift: fråga.
7. **Ingen av sidorna läggs i menyn, och ingen omdirigering skapas.**
8. Ta en skärmbild av den nuvarande landningssidan före och efter varje bygge, och visa att den är oförändrad.

## 5. Så byggs en sida tekniskt

1. **Utgå från den nuvarande sidans kod.**
   - Den är en vanlig Shopify-sida med mallen `page`.
   - Hela utseendet ligger i sidans innehåll: ett block `.ntlp` med egna stilar och klasser som börjar på `nt-`
     (`nt-ad`, `nt-lead`, `nt-list`, `nt-media`, `nt-quote`, `nt-box`, `nt-ba`, `nt-steps`, `nt-reviews`, `nt-offer`,
     `nt-trust`, `nt-guar`, `nt-final`, `nt-sticky`).
   - Läs innehållet, kopiera stommen och stilarna oförändrade till den nya sidan och byt texten.
2. **Delar som ligger utanför sidans innehåll.**
   - Nedräkningen, den fasta raden längst ner och två små rutor kommer från egna temasektioner (`ark__bf-countdown`,
     `ark__bf-lp-sticky`, `ark__bf-lp-pill`, `ark__bf-lp-small`). Ändra dem inte.
   - Den delade fasta raden säger "Upp till 50 % rabatt + fri frakt". På batch 11-sidorna ska texten i block 16 stå.
     Dölj den delade raden bara på den nya sidan, med en stil i den nya sidans eget innehåll, och använd sidans egen
     `nt-sticky`. Går det inte utan att röra delade delar: stanna och fråga.
3. **Köpknapparna.**
   - Länka till `/products/norrtvatt-maskinvard-for-tvattmaskiner`, som den nuvarande sidan gör.
   - Kontrollera att "2 Pack" är förvalt där och kostar 619 kr. Stämmer det inte: rapportera till ägaren.
   - Testa om en direktlänk till varukorgen med två paket ger 619 kr. Använd den bara om rabatten följer med.
4. **Bilder.** Återanvänd bilderna från den nuvarande sidan där texten säger det. Stillbilder ur annonserna läggs in
   senare, när respektive video är klar.
5. **Sidtiteln** hanteras på samma sätt som på den nuvarande sidan.

## 6. Stommen: det som är gemensamt för alla fem sidor

Varje sida har blocken nedan, i den här ordningen. **Står ett block i konceptets blad gäller bladets text. Annars gäller
texten här.**

| Block | Innehåll | Text från |
|---|---|---|
| 1 | Topp: nedräkning, kundrad, meny | stommen |
| 2 | Märke, rad, rubrik, första bild | bladet |
| 3 | Inledning | bladet |
| 3b | Recension och garanti högst upp | bara C5 |
| 4 | Beviset | bladet |
| 5a | Förklaringen, början | bladet |
| 5b | Förklaringen, fortsättning | stommen (C4 har egen) |
| 5c | Förklaringen, slutrad | stommen (C2 och C3 har egen) |
| 6a | Knepen som inte hjälper: rubrik, ingress, lista | stommen (C2 har egen rubrik och ingress) |
| 6b | Raden om hett vatten | stommen (C1 har egen) |
| 6c | Raden om maskinrengörare | stommen (C5 har egen) |
| 7a | Enzymerna: ingress | stommen (C4 har egen) |
| 7b | Enzymerna: listan | stommen |
| 7c | Extra rad efter listan | bara C4 |
| 8a | Maskinrent | stommen |
| 8b | Rutan om husdjur på förpackningen | stommen (C2 har egen) |
| 9 | Före och efter | stommen |
| 10a | De fyra stegen | stommen |
| 10b | Raden efter stegen | stommen (C1, C2 och C3 har egen) |
| 11 | Recensioner | stommen (C5 har egen) |
| 12 | Erbjudandet | stommen |
| 13 | Garantin | stommen |
| 14a | Konceptets egna frågor | bladet |
| 14b | Två gemensamma frågor | stommen |
| 14c | De sex befintliga frågorna | stommen |
| 15 | Slut | rubrik och text från bladet, resten från stommen |
| 16 | Fast rad längst ner | stommen |

**Block 1 – topp.** Nedräkning, "+15.000 kunder · Svensk verksamhet" och meny, som på den nuvarande sidan.

**Block 2 – det gemensamma.** Märke: ANNONS. Rad: FRÅN NORRTVÄTT · SVENSK TVÄTTVÅRD. Under rubriken: "Av Norrtvätt ·
4 min läsning · ★★★★★" med samma betyg och antal recensioner som den nuvarande sidan visar. Rubriken har en mörkblå
och en turkos del, som i dag.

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

**Block 5c – förklaringen, slutrad.**

> Har du hund eller katt går det ännu fortare, eftersom håren fastnar i hinnan.

Bild efter block 5: maskinen med öppen lucka (finns på den nuvarande sidan).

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

**Block 6c – raden om maskinrengörare.**

> Och de flesta maskinrengörare i butiken bygger på en enda sak: syrebaserat blekmedel, som också kallas aktivt syre.
> Det tar kalk och tvålrester. Men ensamt rår det inte på fett och protein.

**Block 7a – "Det som löser upp hinnan är enzymer".**

> Du har dem redan hemma. Det är enzymer som gör att ditt tvättmedel alls fungerar på 30 grader.
>
> Men där är de gjorda för fläckarna i kläderna, inte för det som sitter bakom trumman.

**Block 7b – listan.**

> Så arbetar tre enzymer mot hinnan:
>
> - **Amylas** löser upp resterna av tvätt- och sköljmedel som håller ihop allt.
> - **Proteas** bryter ner protein: hudflagor, svett och hår.
> - **Lipas** bryter ner fettet som bakterierna lever på.
>
> När lagren har släppt lyfter aktivt syre loss det som suttit fast, så att det spolas ut med vattnet.

**Block 8a – "Därför tog vi fram Maskinrent".**

> Norrtvätt är ett litet svenskt företag. Vi byggde in de tre enzymerna i en tablett som du lägger direkt i trumman.

Sedan innehållslistan och stycket om parfymfri tablett, enskilt avlopp och alla maskiner, ordagrant från den nuvarande
sidan. Meningen "Husdjursägare brukar märka störst skillnad …" tas inte med. I stället kommer rutan i block 8b.

**Block 8b – rutan om husdjur på förpackningen.**

> **Det står husdjur på förpackningen. Är den för mig?**
> Ja. Maskinrent togs först fram för hem med hund och katt, där hinnan växer fortast. Men hinnan består av samma saker i
> alla maskiner som tvättar svalt: fett, protein och rester av tvättmedel. Det är dem enzymerna bryter ner.

**Block 9 – före och efter.** Samma bilder och bildtexter som på den nuvarande sidan. "Smuts och beläggningar" visas
först.

**Block 10a – "Så enkelt är det".** De fyra stegen, ordagrant från den nuvarande sidan.

**Block 10b – raden efter stegen.**

> Sedan tvättar du precis som förut. 12 tabletter räcker i ett år.

**Block 11 – "Vad kunderna säger".** Betyget som på den nuvarande sidan. Fyra recensioner, ordagrant från butiken, i den
här ordningen:
1. "Var skeptisk men blev positivt överraskad"
2. "Stor skillnad på vår gamla maskin"
3. "Äntligen luktar tvätten faktiskt rent" (finns på produktsidan)
4. "Önskar att jag hade hittat dessa tidigare" (den enda med hund)

**Block 12 – erbjudandet.**
- Märke: DECEMBER REA
- Rubrik: **2 paket – 40 % rabatt**
- Text: "619 kr i stället för 998 kr. Två paket räcker i två år, ungefär 26 kr i månaden."
- Knapp: **Beställ 2 paket för 619 kr →**
- Förtroenderad som på den nuvarande sidan: Fri frakt · 30 dagars garanti · Betala med Klarna · Svensk kundservice
- "Begränsat antal i lager under rean" tas bara med om det är sant.
- Innan en sida publiceras: fråga ägaren om erbjudandet och märket fortfarande gäller. En sida som publiceras i januari
  ska inte säga DECEMBER REA.

**Block 13 – garantin.** Ordagrant från den nuvarande sidan ("Prova helt riskfritt i 30 dagar …").

**Block 14b – två gemensamma frågor** (efter konceptets egna):

> **Räcker det inte att köra 90 grader ibland?**
> Hett vatten tar en del, men det löser inte upp den feta hinnan. Därför kommer lukten ofta tillbaka efter några dagar.
> Enzymerna bryter ner hinnan så att den spolas ut.
>
> **Varför står det husdjur på förpackningen?**
> Tabletten togs först fram för hem med hund och katt, där hinnan växer fortast. Den fungerar på samma sätt i alla
> maskiner.

**Block 14c.** De sex befintliga frågorna med sina svar, ordagrant från den nuvarande sidan.

**Block 15 – slut, det gemensamma.**
- Knapp: **Beställ Maskinrent →** med raden "2 paket −40 % · fri frakt · 30 dagars garanti"
- Ansvarsrad: "Det här är en annons från Norrtvätt." NASA-meningen från den nuvarande sidan tas inte med, eftersom
  batch 11-sidorna inte nämner NASA.

**Block 16 – fast rad längst ner.** "2 PAKET −40 %" och "619 kr · räcker i 2 år", knapp "Se erbjudandet".

**Det här från den nuvarande sidan tas inte med på någon batch 11-sida:** raden "för hem med husdjur", rubriken om
ekosystem, NASA-avsnitten, rubriken "Vad andra husdjursägare säger" och "Upp till 50 % rabatt".

## 7. Konceptbladen

Varje blad börjar med vad annonsen säger, så att du ser varför sidan ser ut som den gör.

---

### C1 – 30-gradersfällan

- **Adress:** `/pages/tvatta-pa-30-grader` · **Märkning:** `b11-c1`
- **Sidtitel:** Därför luktar tvätten surt när du tvättar på 30 grader
- **Annonserna säger:** hon tvättade allt på 30 grader för att spara el, och efter två år luktade handdukarna surt.
  Tillverkarnas egna manualer säger att man ska köra ett varmt underhållsprogram. Du behöver inte tvätta varmare.

**Block 2 – rubrik.**
- Mörkblå del: **Tvättar du på 30 grader för att spara el?**
- Turkos del: **Då vet vi varför handdukarna luktar surt – och du behöver inte höja temperaturen**
- Bild: hinnan bakom trumman. Använd den bild på den nuvarande sidan som har bildtexten "Så här kan det se ut bakom
  trumman – där du aldrig tittar.", med samma bildtext. Den byts senare mot en stillbild ur C1-annonsen.

**Block 3 – inledning.**

> Du gör allt rätt. Du tvättar på 30 eller 40 grader, kör eco-programmet och håller nere elräkningen.
>
> Och ändå kommer tvätten ut och luktar surt.
>
> - Handdukar som luktar gammal disktrasa innan de ens har torkat.
> - Träningskläder som luktar svett så fort de blir varma.
> - Lakan som luktar källare när du tar fram dem ur skåpet.
>
> Du har bytt tvättmedel. Du har hällt i mer sköljmedel. Kanske har du till och med undrat om maskinen är ett
> måndagsexemplar.
>
> Det är den inte. Och det är inte ditt fel.

**Block 4 – "Det står i manualen, men nästan ingen läser den".**

> Tillverkarna känner till problemet. Slå upp manualen till din tvättmaskin och leta efter avsnittet om skötsel.
>
> *[Markerad ruta]* I många manualer står det ungefär så här: tvättar du ofta på låga temperaturer ska du regelbundet köra
> ett varmt underhållsprogram, så att det inte bildas beläggningar och lukt i maskinen.
>
> En del maskiner har till och med en lampa som tänds när det är dags.
>
> Men ingen säljare säger det i butiken. Så vi fortsätter tvätta svalt, år efter år, och undrar varför tvätten luktar.

Bild, om den finns: ett foto av en sida ur en riktig manual. Inga märkesnamn i texten.

**Block 5a – "Varför 30 grader gör maskinen smutsig".**

> Tänk dig att du diskar en flottig stekpanna i ljummet vatten. Den ser ren ut. Men hinnan sitter kvar.
>
> Samma sak händer i tvättmaskinen. På 30 grader löser sig inte hudfett, svett och sköljmedel helt. Lite blir kvar efter
> varje tvätt. Inte i trumman du ser, utan på baksidan av den.

**Block 6b – raden om hett vatten** (i stället för stommens):

> Hett vatten ensamt är som att skölja stekpannan utan diskmedel. Det blir bättre i några dagar. Sen är lukten tillbaka,
> för hinnan sitter kvar.

**Block 10b – raden efter stegen** (i stället för stommens):

> Sedan tvättar du på 30 grader precis som förut. 12 tabletter räcker i ett år.

**Block 14a – konceptets fråga.**

> **Måste jag börja tvätta varmare?**
> Nej. Fortsätt på 30 eller 40 grader. Du kör bara tabletten i ett varmt program med tom maskin en gång i månaden.

**Block 15 – slut.**
- Rubrik: **Fortsätt tvätta på 30 grader.**
- Text: "Låt en tablett i månaden ta hand om det som sitter bakom trumman."

---

### C2 – Maskinen som följde med huset

- **Adress:** `/pages/maskinen-som-foljde-med-huset` · **Märkning:** `b11-c2`
- **Sidtitel:** Tvättmaskinen som följde med bostaden: det förra ägarna lämnade kvar
- **Annonserna säger:** du har ingen hund, men det hade de som ägde din tvättmaskin före dig. Bostaden gick du
  igenom innan du köpte, men tvättmaskinen var det ingen som öppnade. Titta vad som sitter bakom trumman.

**Block 2 – rubrik.**
- Mörkblå del: **Följde tvättmaskinen med när du köpte bostaden?**
- Turkos del: **Då följde förra ägarnas rester med på köpet – bakom trumman, där ingen tittade**
- Bild: samma som C1 tills vidare. Den byts senare mot en stillbild ur C2-annonsen.

**Block 3 – inledning.**

> Du gick igenom bostaden noga innan du skrev på. Badrummet, köket, varenda list.
>
> Men tvättmaskinen som stod kvar var det ingen som öppnade.
>
> Den har tvättat åt någon annan, kanske i många år:
>
> - Deras handdukar och träningskläder.
> - Deras sköljmedel, i deras dosering.
> - Kanske deras hunds filtar.
>
> Trumman ser blank ut. Det gör den nästan alltid. Det som blir kvar sitter på baksidan, där du inte kommer åt.
>
> Samma sak gäller en maskin du har köpt begagnad, eller en som följde med för flera år sedan och som du aldrig har
> sett insidan av.

**Block 4 – "Bostaden gick du igenom. Tvättmaskinen öppnade ingen."**

> En husbesiktning gäller byggnaden, inte vitvarorna. Och även om någon hade öppnat luckan hade det inte synts något:
> trumman du ser är blank.
>
> Men det finns två ställen där du kan titta själv:
>
> - Vik undan gummilisten runt luckan och titta i vecket.
> - Dra ut tvättmedelsfacket så långt det går och titta in i utrymmet bakom.
>
> *[Markerad ruta]* Ser du en grå eller svart beläggning där, sitter det oftast mer av samma sak bakom trumman. Där är
> det mörkt och fuktigt, och dit når ingen trasa.

**Block 5a – "Det förra ägarna lämnade kvar".**

> Varje tvätt lämnar lite kvar i maskinen: hudfett, svett och rester av tvätt- och sköljmedel. Tvättar man svalt, som de
> flesta gör i dag, löser det sig inte helt. Det sätter sig på baksidan av trumman och bygger på, tvätt efter tvätt.
>
> Det följde med maskinen när du tog över den.

**Block 5c – slutrad** (i stället för stommens):

> Hade förra ägarna hund eller katt har det gått ännu fortare, eftersom håren fastnar i hinnan.

**Block 6a – rubrik och ingress** (i stället för stommens; listan är densamma):
- Rubrik: **Räcker det inte att köra maskinen tom på 90 grader?**
- Ingress: "Det är det första de flesta gör med en maskin de har tagit över. Men de vanliga knepen rengör bara det som
  syns, eller sköljer över hinnan:"

**Block 8b – rutan om husdjur** (i stället för stommens):

> **Det står husdjur på förpackningen. Jag har inga.**
> Maskinrent togs först fram för hem med hund och katt, där hinnan växer fortast. Det är just sådana rester en maskin kan
> ha med sig från förra ägarna. Och hinnan består av samma saker i alla maskiner: fett, protein och rester av
> tvättmedel. Det är dem enzymerna bryter ner.

**Block 10b – raden efter stegen** (i stället för stommens):

> Har du just flyttat in: kör den första tabletten innan du tvättar något eget. Sedan en i månaden. 12 tabletter räcker
> i ett år.

**Block 14a – konceptets fråga.**

> **Jag har aldrig haft husdjur. Behöver jag den?**
> Hinnan bildas i alla maskiner som har tvättat i några år, med eller utan djur. Den består av fett, protein och rester
> av tvätt- och sköljmedel. Har maskinen haft en annan ägare vet du inte heller vad som har tvättats i den.

**Block 15 – slut.**
- Rubrik: **Gör maskinen till din egen.**
- Text: "Låt en tablett i månaden ta hand om det som följde med bakom trumman."

---

### C3 – Sköljmedelsfällan

- **Adress:** `/pages/skoljmedel-och-sur-tvatt` · **Märkning:** `b11-c3`
- **Sidtitel:** Därför luktar tvätten surt fast du använder sköljmedel
- **Annonserna säger:** ju mer sköljmedel du häller i, desto sämre luktar tvätten. Dra ut tvättmedelsfacket och titta
  bakom, så ser du varför. Du behöver inte sluta med sköljmedel.

**Block 2 – rubrik.**
- Mörkblå del: **Ju mer sköljmedel du häller i, desto sämre luktar tvätten.**
- Turkos del: **Det låter bakvänt. Men förklaringen sitter bakom trumman – och du behöver inte sluta med sköljmedlet**
- Bild: samma som C1 tills vidare. Den byts senare mot en stillbild ur C3-annonsen (tvättmedelsfacket).

**Block 3 – inledning.**

> Du tycker om när tvätten doftar nytvättat. Så du häller i sköljmedel. Kanske en skvätt extra.
>
> Ett tag fungerar det. Sen händer något konstigt:
>
> - Handdukarna doftar gott när du viker dem, men surt när du torkar dig.
> - Doften sitter inte kvar lika länge som förut.
> - Du häller i lite mer. Och det blir inte bättre.
>
> Du har bytt sköljmedel. Du har provat doftpärlor. Kanske har du dubblat tvättmedlet också.
>
> Det är inget fel på doften du valde, och inte på dig. Felet sitter i maskinen.

**Block 4 – "Dra ut tvättmedelsfacket och titta".**

> Du kan kontrollera det själv på en halv minut.
>
> Dra ut tvättmedelsfacket så långt det går och titta in i utrymmet bakom. Titta särskilt där sköljmedlet rinner ner.
>
> *[Markerad ruta]* Ser du en grå, kladdig eller svart beläggning där, sitter det oftast mer av samma hinna bakom
> trumman, dit du inte kommer åt.
>
> Det är rester av tvätt- och sköljmedel som aldrig har sköljts ur helt.

Bild, om den finns: ett igenslammat tvättmedelsfack ur C3-annonsen. Tills dess ingen bild här.

**Block 5a – "Varför mer sköljmedel gör det värre".**

> Sköljmedel är gjort för att fastna. Det är så det gör tyget mjukt: det lägger sig som en tunn hinna på fibrerna.
>
> Men det fastnar inte bara på tvätten. Lite sätter sig i maskinen också, tillsammans med hudfett och svett från det du
> tvättar. Tvättar du svalt löser det sig inte helt. Det blir kvar på baksidan av trumman och bygger på, tvätt efter
> tvätt.

**Block 5c – slutrad** (i stället för stommens):

> Och så börjar cirkeln. Ju sämre tvätten luktar, desto mer sköljmedel häller du i. Och ju mer du häller i, desto
> tjockare blir hinnan.
>
> Har du hund eller katt går det ännu fortare, eftersom håren fastnar i hinnan.

**Block 10b – raden efter stegen** (i stället för stommens):

> Sedan tvättar du precis som förut, med ditt sköljmedel om du vill. 12 tabletter räcker i ett år.

**Block 14a – konceptets fråga.**

> **Ska jag sluta med sköljmedel?**
> Nej, det behöver du inte. Använd det om du tycker om doften, och dosera som det står på flaskan. Tabletten tar en gång
> i månaden hand om det som fastnar bakom trumman.

**Block 15 – slut.**
- Rubrik: **Behåll doften. Bli av med hinnan.**
- Text: "Låt en tablett i månaden ta hand om det som sitter bakom trumman."

---

### C4 – Barnens kläder

- **Adress:** `/pages/barnens-tvatt` · **Märkning:** `b11-c4`
- **Sidtitel:** Barnens kläder är nytvättade men luktar surt: därför
- **Annonserna säger:** jag tvättade bebisens kläder milt, parfymfritt och på 40 grader, men tänkte aldrig på vad de
  tvättades i. Bodyn var nytvättad men luktade sur mjölk. Felet satt inte i tvättmedlet.
- **Viktigt på den här sidan:** inga påståenden om barns hälsa. Texten handlar bara om lukt och rester. Lägg inte till
  bilder på barn som inte kommer från ägaren.

**Block 2 – rubrik.**
- Mörkblå del: **Du tvättar barnens kläder milt, parfymfritt och på 40 grader.**
- Turkos del: **Men har du tänkt på vad de tvättas i?**
- Bild: samma som C1 tills vidare. Den byts senare mot en stillbild ur C4-annonsen.

**Block 3 – inledning.**

> Du gör allt rätt. Milt tvättmedel utan parfym. 40 grader. Kanske hoppar du över sköljmedlet också.
>
> Och ändå händer det:
>
> - Bodyn är nytvättad, men luktar sur mjölk.
> - Haklapparna luktar unket redan när du tar dem ur maskinen.
> - Lakanen i gästsängen luktar källare när barnbarnen ska sova över.
>
> Du har tvättat om. Du har bytt tvättmedel. Kanske har du undrat om du gör något fel.
>
> Det gör du inte. Felet sitter inte i tvättmedlet, och inte hos dig.

**Block 4 – "Välling, mjölk och gröt".**

> Tänk på vad som faktiskt sitter i barnens tvätt:
>
> - Välling och gröt är stärkelse.
> - Mjölk är protein och fett.
> - Och så det vanliga: hudfett och svett.
>
> Stärkelse, protein och fett. Det är just de tre sakerna som inte löser sig helt i en sval, skonsam tvätt.
>
> *[Markerad ruta]* Det mesta försvinner ur kläderna. Men lite blir kvar i maskinen efter varje tvätt, på baksidan av
> trumman, där du inte ser det.

**Block 5a – "Varför milt och svalt inte räcker för maskinen".**

> Att tvätta milt och svalt är rätt för kläderna. Men maskinen blir aldrig riktigt ren av det.
>
> På 40 grader löser sig inte fett, protein och stärkelse helt. Lite blir kvar efter varje tvätt. Inte i trumman du ser,
> utan på baksidan av den.

**Block 5b – förklaringen, fortsättning** (i stället för stommens; ordet bakterier används inte på den här sidan):

> Dagens maskiner är dessutom snålare än för 20 år sedan. EU:s krav på energi- och vattenförbrukning har gjort att de
> använder mindre vatten och har täta luckor som stänger inne fukten långt efter att programmet är klart.
>
> Resultatet är en fet hinna i ett mörkt, fuktigt utrymme som aldrig blir riktigt varmt.
>
> I den hinnan växer det som luktar surt, och varje tvätt sköljer rakt igenom den.
>
> Det är den du känner lukten av.

**Block 7a – enzymerna, ingress** (i stället för stommens):

> Enzymer är inget nytt. De finns i de flesta vanliga tvättmedel, och det är de som gör att tvättmedel fungerar på låga
> temperaturer.
>
> Men där är de gjorda för fläckarna i kläderna, inte för det som sitter bakom trumman.

**Block 7c – extra rad efter listan** (bara C4):

> Amylas bryter också ner stärkelse, det som välling och gröt består av. Tre sorters rester, ett enzym för var och en.

**Block 14a – konceptets frågor.**

> **Hamnar det rester av tabletten i barnens kläder?**
> Tabletten körs i tom maskin, och programmet sköljer ur den innan du lägger i någon tvätt. Den är parfymfri, och hela
> innehållet står i listan längre upp på sidan.
>
> **Måste jag byta tvättmedel eller tvätta varmare?**
> Nej. Fortsätt tvätta barnens kläder som du gör i dag. Du kör bara tabletten i ett varmt program med tom maskin en gång
> i månaden.

Kontrollera att ordet "parfymfri" står i stycket du tar från den nuvarande sidan (block 8a). Gör det inte det: stryk
ordet i svaret ovan och säg till ägaren.

**Block 15 – slut.**
- Rubrik: **Fortsätt tvätta milt.**
- Text: "Låt en tablett i månaden ta hand om det som sitter bakom trumman."

---

### C5 – Skeptikern

- **Adress:** `/pages/fungerar-maskinrent` · **Märkning:** `b11-c5`
- **Sidtitel:** Fungerar Maskinrent? Det här kan du kontrollera själv
- **Annonserna säger:** jag skulle bevisa att tabletterna var bluff, och hade fel. Vattnet som kom ur maskinen var
  brunt. Maskinrengörarna i butiken bygger alla på samma ämne.
- **Den här besökaren känner redan till produkten** och vill ha bevis före förklaring. Därför kommer en recension och
  garantin högst upp, och beviset är sådant besökaren kan kontrollera själv.
- **Sidan uppmanar inte besökaren att göra testet med slangen i en hink.** En tvättmaskin tömmer mycket mer vatten än en
  hink rymmer. Lägg inte till en sådan uppmaning.

**Block 2 – rubrik.**
- Mörkblå del: **Låter en tablett som rengör tvättmaskinen som bluff?**
- Turkos del: **Det tyckte flera av våra kunder också. Här är det du kan kontrollera själv**
- Bild: samma som C1 tills vidare. Den byts senare mot en stillbild ur C5-annonsen.

**Block 3 – inledning.**

> Du har sett annonserna. En tablett i tom maskin, och så ska lukten vara borta.
>
> Det låter för enkelt. Och du har hört det förut:
>
> - Maskinrengöraren från butiken, som hjälpte i en vecka.
> - Ättikan och bikarbonaten som alla tipsar om.
> - 90-gradersprogrammet som skulle lösa allt.
>
> Så du utgår från att det här är samma sak i ny förpackning.
>
> Det är en rimlig misstanke. Så här kan du pröva den.

**Block 3b – recension och garanti högst upp** (bara C5).
- En citatruta (`nt-quote`) med recensionen som har rubriken "Var skeptisk men blev positivt överraskad". Hela texten,
  ordagrant från butiken, med namnet som det visas där.
- Under rutan: "Och fungerar den inte för dig får du pengarna tillbaka inom 30 dagar."

**Block 4 – "Tre saker du kan kontrollera själv".**

> **1. Läs innehållet på maskinrengörarna i butiken.**
> De flesta bygger på en enda sak: syrebaserat blekmedel, som också kallas aktivt syre. Det tar kalk och tvålrester. Men
> ensamt rår det inte på fett och protein, och hinnan bakom trumman är till stor del fett och protein.
>
> **2. Läs vårt innehåll.**
> Hela listan står längre ner på sidan. Där finns aktivt syre, men också tre enzymer: ett för fett, ett för protein och
> ett för resterna av tvätt- och sköljmedel.
>
> **3. Titta i din egen maskin.**
> Dra ut tvättmedelsfacket så långt det går och vik undan gummilisten runt luckan. Ser du en grå eller svart beläggning
> där, sitter det oftast mer av samma sak bakom trumman.

**Block 5a – "Det som faktiskt luktar".**

> Lukten kommer inte från trumman du ser. Den kommer från baksidan av den.
>
> Varje tvätt lämnar lite kvar där: hudfett, svett och rester av tvätt- och sköljmedel. Tvättar du på 30 eller 40 grader
> löser det sig inte helt, och det bygger på, tvätt efter tvätt.

**Block 6c – raden om maskinrengörare** (i stället för stommens, eftersom block 4 redan säger det):

> Maskinrengörarna i butiken läste du om här ovanför: de flesta saknar det som löser fett och protein.

**Block 11 – recensioner** (i stället för stommens): bara recension 2, 3 och 4. Recension 1 står redan i block 3b.

**Block 14a – konceptets frågor.**

> **Hur vet jag att den fungerar i min maskin?**
> Kör en tablett i tom maskin på ett varmt program. Lukta sedan på handdukarna efter nästa vanliga tvätt, när de har
> torkat. Märker du ingen skillnad får du pengarna tillbaka inom 30 dagar.
>
> **Vad är skillnaden mot maskinrengöraren jag redan har provat?**
> De flesta bygger på aktivt syre. Maskinrent har aktivt syre och dessutom tre enzymer, som bryter ner fett, protein
> och rester av tvätt- och sköljmedel.

**Block 15 – slut.**
- Rubrik: **Tro oss inte. Testa.**
- Text: "Kör en tablett. Fungerar den inte får du pengarna tillbaka inom 30 dagar."

## 8. Kontroll av varje sida innan du visar den

- **Rätt koncept på rätt adress.** Adressen, märkningen i sidan och registret säger samma sak.
- **Alla block finns, i stommens ordning,** och varje block som bladet har egen text för använder bladets text.
- **Inga C1-ord på C2–C5.** De här fraserna hör bara hemma på C1-sidan: "spara el", "elräkningen", "eco-programmet",
  "manualen", "måndagsexemplar", "stekpannan" (i bestämd form), "Måste jag börja tvätta varmare?" och "Fortsätt tvätta på
  30 grader". Sök efter dem.
- **Inget från husdjurssidan har följt med:** "för hem med husdjur", ekosystem, NASA, "Vad andra husdjursägare säger",
  "Upp till 50 % rabatt".
- **Rubriken ryms på första skärmen** i mobilbredd (390 px). Ta skärmbilder i mobil och på dator.
- **Alla länkar provklickas,** och priset i block 12 jämförs med produktsidan.
- **Den nuvarande landningssidan är oförändrad** (skärmbild före och efter).
- **Rapportera så här:** koncept, adress, sid-id, länk till förhandsvisningen, status, avvikelser från briefen och sist
  hela registret.

## 9. Bra att veta

- **Mätning.** Varje sida har egen adress, så sessioner och konvertering går att läsa per koncept i Shopify. Dra ingen
  slutsats om en sida före cirka 300 sessioner.
- **Nedräkningen.** Sidan säger "December rea avslutas om …". Börjar klockan om varje dag är det ett påstående om
  tidsbegränsning som inte stämmer. Ägaren känner till det och avgör. Ändra inget.
- **Rabatten.** 619 kr mot 998 kr är cirka 38 %. Sidorna och annonserna säger 40 %, enligt ägarens beslut.
- **Aktivt syre.** Tabletten innehåller natriumperkarbonat, som är ett syrebaserat blekmedel. Därför säger sidorna
  "ensamt rår det inte på fett och protein" och aldrig "utan blekmedel".
- **Manualen (C1).** Texten säger "i många manualer" och citerar inte ordagrant. Inga märkesnamn.
