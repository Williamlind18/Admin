# Research inför ny batch 15 (Maskinrent, Sverige)

Gjord 2026-12-26. Metod: Spencer (Evolve): märk → lärdomar → iterera (skills `ad-iterations` + `norrtvatt-iterations`).
Data: Meta, kontot Norrtvatt 1, kampanjen "CBO - Maskinrent", 26 nov – 25 dec, plus NO- och DK-kampanjerna som kontroll och
Trackpanda för gamla kontot (30 okt – 28 nov). Kronor och antal köp står inte här eftersom repot är publikt; de finns i
chatten. **Inget är producerat. Det här är underlaget och förslaget.**

KPI-mål: inget uttalat mål finns sparat, så en annons "når KPI" här när den är minst lika bra som kampanjens snitt.

## 1. Märkning (30 dagar)

| Annons | Film | Andel av spenden | Ruta |
|---|---|---|---|
| b8.1 C2 | video52, Danny teknikern | 36 % | **Genombrott** (bäst ROAS av de stora) |
| b4 C2 | video22, teknikern plockar isär maskinen | 30 % | **Genombrott** |
| b5 C6 | video39, "Det här kom ut" | 10 % | Spendvinnare: får spend, säljer under snittet, och sämre för varje vecka |
| b4 C1 | video23, tre enzymprogram | 4 % | Förlorare med spend (pausad) |
| b7 C4 H1 | kortversion av b4 C2 | 2 % | Förlorare med spend |
| b12.2 C1 | video78, den tecknade bakterien | 2 % | Förlorare med spend |
| b3 C3 | video11, reparatören och gummilisten | 2 % | **På väg upp:** nästan all spend kom de sista fem dagarna, över kampanjens snitt den veckan |
| b12 C1 | video68, enskilt avlopp | 1 % | Förlorare med spend |
| b11 C1 H1 | 30-gradersfällan | 1 % | Förlorare med spend |
| b12.1 C5, b12.1 C1, b5 C4, b9 C3 | Bobby, lagerrensningen, Dannys tre misstag, tre medel | under 0,5 % var | Når KPI, men på under tio köp var: inte bevisat |

Tre annonser tar tre fjärdedelar av spenden. Resten delas av över 150 annonser.

## 2. Tre fynd som väger tyngre än enskilda annonser

1. **video45 är genombrottet i Norge och Danmark och har aldrig körts i Sverige.** Den tar drygt 60 % av spenden i båda
   länderna och säljer över kampanjens snitt i Norge och på snittet i Danmark. Den svenska filmen finns färdig:
   `leverans/norrtvatt_video45_sv.mp4` (+ .srt, manus) @ `claude/quirky-mayer-tsglxb`. Identifierad på videolängden
   (243,35 s). Den har samma komponenter som de svenska genombrotten (se avsnitt 4).
2. **Nya annonser hinner inte testas.** Av 69 annonser som lades upp 6–20 december fick hälften mindre spend än ett
   enda köp kostar, och bara fyra fick tillräckligt för en bedömning. Batch 10, 11, 12.x, 13 och 14 är alltså till största
   delen otestade, inte förlorare. Spencers metod kräver att varje test får spend nog att märkas efter sju dagar.
3. **Vinnarna bär hela uppskalningen ensamma.** Veckospenden har ungefär tredubblats sedan första veckan och kampanjens
   ROAS har ungefär halverats. Frekvensen är låg, så det är inte vanlig annonströtthet: de två genombrotten har använt upp
   sina billigaste köpare och Meta har ingen tredje vinnare att lägga pengarna på.

Trackpanda är fortfarande kopplat till det gamla annonskontot. Sedan 29 november finns därför ingen vinst per annons; den här
märkningen bygger på Metas egna siffror.

## 3. Vem köper av vilken annons

| Annons | Tyngdpunkt | Bäst ROAS |
|---|---|---|
| video52, Danny | Kvinnor, ungefär tre fjärdedelar av spenden; mest 45–65+ | Kvinnor 35–44 |
| video22, teknikern | Jämnt mellan män och kvinnor; män 45–65+ köper lika bra som kvinnor | Kvinnor 25–34 (liten spend), män 65+ |
| video45 (Norge) | 55+ står för ungefär fyra femtedelar | Kvinnor 55–64, män 65+ |

Genombrotten äger var sin del av publiken. Därför kan de växa samtidigt. Hos Danny är kvinnor 35–44 den grupp som köper
bäst, men den får bara en tiondel av annonsens spend: ingen annons är byggd för yngre kvinnor.

## 4. Lärdomar per komponent

**Det alla genombrott har gemensamt** (video22, video52 och video45, och tidigare video16 och video11; två konton och tre
länder):

| Komponent | Hos vinnarna |
|---|---|
| Auktoritet | En reparatör i jagform med år i yrket (19 eller 25), och beviset i bild: panelen av, gummilisten undan, det svarta vattnet |
| Medvetenhet | Hos de tre största en lösningsmedveten första rad: kunden rengjorde redan maskinen regelbundet, eller köpte butikens tabletter, och det hjälpte inte |
| Berättelse | Ett konkret kundfall med repliker ("Har du djur?" – "Ja, en hund.") |
| Positionering | Fienden är butikens tabletter: samma syreblekmedel, rår inte på protein och fett |
| Mekanism | Tre enzymer med var sitt jobb, kopplade till nyttan |
| Format | Långt (3–4,5 min), snabba klipp, ett klipp per replik |
| Hook | Lovar en snabb lösning ("på trettio sekunder", "på en körning") och visar beviset direkt |

**Det annonserna som fick spend men inte sålde saknar:** reparatören som berättar ett fall. video39 och video23 är
demonstrationer utan person, b7 C4 är en kortversion, video78 är tecknad, video68 är en fråga om avlopp, b11 C1 har en ny
vinkel utan husdjur. Meta visar dem billigt, men ett köp kostar minst en fjärdedel mer än hos genombrotten, oftast över
hälften mer.

**Vilka iterationer som har fått spend:**

| Typ av ändring | Exempel | Utfall |
|---|---|---|
| Hela manuset omskrivet och omklippt på en annan vinnares material, hook med kundfall | b6 C3 H3, b6 C4 H1 (november) | Fick 6–7 gånger mer spend än sina föräldrar. Meta rapporterade bra ROAS, men Trackpanda kopplade få köp till dem: spendvinnare, inte bevisade vinnare |
| Bara ny hook, även med ny bildkrok | batch 7, batch 10, BF våg 1 | Nästan ingen spend |
| Kortversion | b7 C4, b7 C5 | Lite spend, säljer dåligt |
| Omedvetet anslag ("Visste du att") | b6 C2 | Ingen spend |
| Ny berättare på samma material | b6 C1 | Ingen spend |
| Nya koncept utan reparatör | batch 11, batch 13 | För lite spend för att bedömas; det enda som fick spend (b11 C1) sålde dåligt |
| Omskrivna manus på vinnarna | batch 14 | Lanserad 24 december, för tidigt |

Slutsats: det som har gett nya vinnare är **en ny reparatörsberättelse med ett nytt kundfall, i samma format**. Varje
genombrott hittills är just det (video22, video52, video45). Ingen av våra egna iterationer har ännu blivit en bevisad
vinnare. De som bara bytte öppning fick ingen spend, och de som skrevs om helt fick spend.

## 5. Förslag: ny batch 15

Princip: de sju komponenterna i avsnitt 4 ligger fast. Varje koncept är ett helt nytt manus och en ny klippning, med ett
nytt kundfall, en ny drivkraft och material som de svenska genombrotten inte redan använder. Koncepten riktas mot delar av
publiken där en vinnare saknas. Inga koncept upprepar batch 14.

**Steg 0 (ingen produktion): lägg upp video45 i Sverige.**

| Koncept | Förälder | Ärvs | Nytt | Riktas mot | Auktoritet |
|---|---|---|---|---|---|
| C1 Den rena maskinen | video45 (genombrott i NO/DK), I1 | Reparatören, sörjan bakom trumman, "syreblekmedel tar en femtedel", huskurerna, familjen med schäfrar | Berättelsen börjar med upptäckten: den enda rena maskinen han öppnat i ett hundhem. Nyfikenhet i stället för äckel; förälderns starkaste scen först | 55+, båda könen | Reparatör, 25 år, panelen av i bild |
| C2 Kollegan | b3 C3, video11 (på väg upp), I2 | Reparatören, gummilisten som dras undan, "du långkokar kläderna i mögel", kunden med hund | Drivkraften blir skam: andra känner lukten före dig. Problemmedveten öppning (Spencers bevisade iteration 1 hos Uproot) | Yrkesarbetande kvinnor 30–50 | Reparatör, 19 år, gummilisten i bild |
| C3 Barnens filt | b8.1 C2, video52 (genombrott hos kvinnor), I3 | Danny, skandalen med samma blekmedel, enzymerna, det svarta vattnet | Nytt kundfall: småbarnsfamilj med hund. Drivkraften blir familjen (barnens sängkläder och filtar) | Kvinnor 25–44, som köper bäst men får minst visningar | Danny, 19 år, vattnet i hinken |
| C4 Åtta tusen | b4 C2 / b3.1 C8, I6 | Reparatören, isärplockningen, "skrota inte maskinen" (b3.1 C8 var ett genombrott i oktober) | Drivkraften blir pengar från första raden: paret som redan beställt en ny maskin. Vinkeln saknas helt i dagens leverans | Män och kvinnor 55+ | Reparatör, 19 år, över tusen maskiner, isärplockning i bild |
| C5 Kattägaren (valfri) | b4 C2, I7 | Reparatören, beviset bakom panelen, enzymerna | Nytt kundfall utan hund: två innekatter. Alla filmer hittills visar hundar | Kattägare | Reparatör, isärplockning i bild |

C5 är en hypotes utan stöd i data och kräver några nya klipp på katter (Higgsfield). C1–C4 går att klippa ur befintligt
material: video45, video11 med kontorsklippen i video31 och video55, barn och hund under filtar i video27, video28 och
video70, isärplockningen på uppfarten i video16.

### Hooks (utkast)

| Koncept | H1 | H2 | H3 |
|---|---|---|---|
| C1 | "På tjugofem år har jag öppnat en enda tvättmaskin i ett hundhem som var ren bakom trumman. Jag frågade ägaren vad hon hade kört i den." | "Kör du ättika eller butikens tabletter i tvättmaskinen? En kund med tre hundar gjorde ingetdera, och hennes maskin var renast jag sett på tjugofem år." | "Det här kom ut ur en maskin som rengjordes varannan vecka. Och så här såg det ut hos kunden som bara la i en tablett i månaden." |
| C2 | "Hon hade börjat sätta sig längst bort på mötena. Felet satt under gummilisten i hennes tvättmaskin." | "Har du hund och aldrig rengjort tvättmaskinen på riktigt? Då känner dina kollegor något som du själv har slutat känna." | "Efter nitton år som reparatör vet jag vad som får folk att ringa mig. Det är inte lukten. Det är att någon annan har känt den." |
| C3 | "Hon tvättade barnens sängkläder två gånger och de luktade ändå hund. Jag hittade orsaken på fem minuter." | "Småbarn och hund i samma hus? Då vet jag redan vad som sitter bakom trumman i din tvättmaskin." | "Extra sköljning, ättika och en maskinrengörare i månaden. Hon hade testat allt innan jag drog undan gummilisten." |
| C4 | "De hade redan beställt en ny tvättmaskin för åtta tusen kronor. Jag bad dem vänta en dag." | "Jag har hämtat tvättmaskiner till skroten som inte hade ett enda fel. De luktade bara." | "Innan du byter tvättmaskin för att tvätten luktar: se vad som satt bakom panelen på den här." |

Varje koncept får också en egen primärtext och rubrik. I dag har alla annonser samma text och rubriken "50% RABATT".

## 6. Att bestämma före manus

- **video45 i Sverige:** läggs den upp nu?
- **Testupplägg:** ska batch 15 (och batch 13 och 14) få en egen testkampanj eller en fast budget per koncept, så att varje
  koncept får spend nog att märkas efter sju dagar? Det är ett beslut i Ads Manager; härifrån ändras inga kampanjer.
- **Koncept:** C1–C4, och C5 eller inte.
- **Röster** per koncept, som vanligt.
- **Erbjudande:** kontrolleras mot butiken innan manusen skrivs.
- **Påståenden som följer med:** berättarna är påhittade personer som Danny redan är; NASA-enzymerna; "skonsam mot maskinen".
  I C3 sägs inget om barns hälsa.
