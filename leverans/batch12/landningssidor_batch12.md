# Register: batch 12, koncept och landningssida

Facit för vilket koncept som hör till vilken sida (enligt `landningssidor_b12_brief.md`, avsnitt 2, på grenen
`claude/funny-rubin-truuco`). Uppdateras varje gång en sida skapas eller byter status. Adresserna ändras aldrig.

| Koncept | Annonser (Ads Manager) | Adress | Märkning | Sid-id | Status |
|---|---|---|---|---|---|
| C1 Hundfilten | ny batch 12 – C1 H1, H2, H3 | `norrtvatt.se/pages/hundens-filtar` | `b12-c1` | Ark-utkasttema 7afefe75, `pages/pages/hundens-filtar.html` (commit 0845361a) | förhandsvisad |
| C2 Torkställningen | ny batch 12 – C2 H1, H2, H3 | `norrtvatt.se/pages/sur-tvatt-pa-torkstallningen` | `b12-c2` | Ark-utkasttema 7afefe75, `pages/pages/sur-tvatt-pa-torkstallningen.html` (commit 0845361a) | godkänd av ägaren (därefter nya bilder) |
| C3 Lakanen | ny batch 12 – C3 H1, H2, H3 | `norrtvatt.se/pages/unkna-lakan` | `b12-c3` | Ark-utkasttema 7afefe75, `pages/pages/unkna-lakan.html` (commit 0845361a) | förhandsvisad |
| C4 Fjorton mil | ny batch 12 – C4 H1, H2, H3 | `norrtvatt.se/pages/innan-du-ringer-reparatoren` | `b12-c4` | Ark-utkasttema 7afefe75, `pages/pages/innan-du-ringer-reparatoren.html` (commit 0845361a) | förhandsvisad |
| C5 Näsblind | ny batch 12 – C5 H1, H2, H3 | `norrtvatt.se/pages/kanner-du-lukten-sjalv` | `b12-c5` | Ark-utkasttema 7afefe75, `pages/pages/kanner-du-lukten-sjalv.html` (commit 0845361a) | förhandsvisad |

Tills en sida är publicerad går konceptets annonser till `norrtvatt.se/pages/darfor-luktar-tvatten`.

Status: *inte skapad*, *utkast*, *förhandsvisad*, *godkänd av ägaren*, *publicerad*.

## Så är sidorna byggda

- Samma sätt som batch 11 (se `leverans/batch11/landningssidor_batch11.md`): en sida är en fil i temat,
  `pages/pages/<adress>.html` plus `templates/pages/<adress>.json` (`base` = `/pages/darfor-luktar-tvatten`,
  `title` = sidtiteln + " – NORRTVÄTT"). Det finns inget Shopify-sid-id.
- Utkasttemat är **7afefe75** ("Batch 12: landningssidor (kopia av live 15 dec)"), en färsk kopia av det skarpa temat
  2026-12-15. Kopian jämfördes mot norrtvatt.se samma dag: startsidan, husdjurssidan, de fem batch 11-sidorna, om oss
  och de tre produktsidorna har samma text, bilder och länkar. Inget annat utkast följer med.
- Stommen är batch 11-sidan `skoljmedel-och-sur-tvatt.html` (allt utanför `.ntlp`, stilarna och de gemensamma blocken
  ordagrant). Texten per koncept kommer ordagrant ur briefen.
- Varje sida är märkt: en kommentar `<!-- BATCH 12 · Cx … -->` först i sidans innehåll och `data-koncept="b12-cx"` på
  `.ntlp`. Sidorna visas bara på svenska, som batch 11-sidorna (samma skript i `.ntlp`).
- Bilderna: de elva stillbilderna ur annonserna är återskapade skarpare med Higgsfield Nano Banana Pro (ägarens önskan
  2026-12-15), med originalet som referens och samma motiv och utsnitt, 1080 x 1080 px. De ligger i butikens egen
  bildlagring i Ark, inte på GitHub. Hinkbilden (`b12_c1_hinken.jpg`) används inte: en AI-bild av smutsvatten efter en
  rengöring skulle se ut som ett bevis på effekten, och C1-sidan fungerar utan den.
- Ägaren lät mig välja (2026-12-15): C4 har raden utan siffra ("Ringa någon, och betala för framkörningen innan arbetet
  ens har börjat."), briefens eget alternativ, eftersom summan bara bygger på forumexempel.
- Inga sidor ligger i menyn och inga omdirigeringar är skapade.
- Utkastet har också en ändring utanför sidorna (ägarens beslut 2026-12-16, commit cfa73785): kontaktformulärets
  telefonfält hade formatkravet `pattern="[0-9\-]*"`, som stoppade nummer med + eller mellanslag ("Använd det begärda
  formatet"). Därför kom inga norska ärenden in. Ett block sist i `assets/theme.js` (`NT-TEL-FORMAT`) tar bort kravet på
  alla marknader. E-postfältets kontroll är kvar. Ändringen går live när utkastet publiceras.
- Utkastet har också **NO/DK-bygget** (ägarens beställning 2026-12-17: "varje marknad ska bli en kopia utav hur
  hemsidan ser ut för Sverige"), commits ec3ffd65 och e1063ff7 (`assets/theme.css`, `assets/theme.js`,
  `sections/nt-cart-words.html`, `templates/all.json`):
  - Mögelrent- och Tvättrent-sidorna öppnas för NO (nord-vask.no, nb, NOK) och DK (shopnordvask.dk, da, DKK), som
    kopior av de svenska sidorna. Namn: MASKINRENT = MASKINREN, MÖGELRENT = MUGGREN (NO) / SKIMMELREN (DK),
    TVÄTTRENT = VASKEREN (båda). MUGGREN kostar 399/499/599 kr i NO (ägarens priser).
  - Varukorgens merförsäljningskort, familjesektionen "Ren maskin. Ren tøy/tøj." med "Du er her" och
    bästsäljarna på startsidan gäller nu NO och DK, med marknadens priser (`__ARK_MARKET`, `__arkMoney`).
  - Alla texter är översatta till nb och da med Arks översättningar (version 7afefe75). Recensionerna har fått
    norska och danska namn; mappningen och hur den återställs står i `recensionsnamn_no_dk.md`.
  - Köpknapparna på Mögelrent- och Tvättrent-sidorna tas utanför Sverige emot i capture på window (`NT_ON_ADD` i
    `assets/theme.js`, commit 7b8de17a). Arks äldre korgskript tar annars över varje knapp vars text innehåller
    "handlekurv", "legg i" eller "kjøp" och öppnar sin egen korg med svensk titel och 1 förpackning. Den norska
    knappen "LEGG I HANDLEKURVEN" träffade det; den svenska och den danska gjorde det inte. Sverige är oförändrat.
  - Korgraden "Antal:" visas som "Antall:" i NO (commit 79b189bd, `NT-CART-OPTNAME` och ordet `opt_antal` i
    `sections/nt-cart-words.html`). Alternativnamnet kommer från produktdatan och översätts inte av marknadstexterna.
  - Avatarbokstaven i recensionerna följer namnet som visas (`NT-AVATAR` i `assets/theme.js`, commit 458ec0c6). I DK
    hade MASKINREN-sidan bokstäverna från de svenska namnen (S vid Mette M., P vid Camilla A., J vid Anne B.).
  - Betalikonerna i sidfoten: förhandsvisningen visar butikens gamla fyra (Amex, Maestro, Mastercard, Visa) på alla
    sidor utom startsidan, men den skarpa sajten ritar rätt ikoner per marknad på alla sidor. Felet finns alltså bara
    i förhandsvisningen. Ett tillägg för det (`NT-PAYICONS`) lades in och togs bort igen (commit 2e0fbb6b). Samma sak
    gäller betalraden under köpknappen.
  - Korgens rubrik skrivs utan versal på varje ord i NO och DK (`NT-DRAWER-CASE` i `assets/theme.css`, commit
    2e0fbb6b; klonen har `text-transform: capitalize`). Svenska är oförändrat.
  - Den tomma fotorutan i garantisektionen på mobil (180 px lucka, alla marknader och sidor) döljs (`NT-GUAR-EMPTY` i
    `assets/theme.css`).
  - Erbjudandet efter köp för Tvättrent (14aef684) gäller bara SE i dag. Ägaren vill öppna det för NO/DK när
    utkastet publiceras.
- **Bilder med norsk/dansk förpackning är live redan nu** (2026-12-17), inte bara i utkastet. Ark byter en bild per
  marknad i allt den visar (sidor, varukorg, kassa, erbjudandesidor, e-post), oavsett tema. 46 byten: 27 i NO
  (Mögelrent och Tvättrent, familjebilden, galleriremsorna och småbilderna i 640 och 240 px) och 19 i DK (Tvättrent,
  familjebilden, remsan och småbilderna; Mögelrent hade danska bilder sedan tidigare). Bilderna är gjorda med
  Higgsfield Nano Banana Pro från de svenska fotona med NORDVASK-förpackning, och texten på förpackningen är
  rättad för hand där AI:n stavade fel. De ligger i butikens bildlagring i Ark. Ett byte tas bort med
  `set_market_photo` och `remove: true` på den svenska filens namn.
- Publicering av utkastet ersätter det skarpa temat på alla marknader. Kontrollera före publicering att det skarpa
  temat inte har ändrats sedan kopian gjordes (2026-12-15 15:07). Öppna Tvättrent-erbjudandet 14aef684 för NO/DK i
  samband med publiceringen.

## Historik

- 2026-12-15: Utkast 7afefe75 skapat som kopia av det skarpa temat och kontrollerat mot live. Tolv bilder uppladdade.
- 2026-12-15: C2 byggd, kontrollerad enligt briefens avsnitt 8 och förhandsvisad. Husdjurssidan och batch 11-sidorna är
  oförändrade i utkastet.
- 2026-12-15: Ägaren godkände C2 och bad om skarpare bilder. Elva bilder återskapade med Nano Banana Pro och uppladdade;
  C2 fick de nya bilderna. C5, C4, C3 och C1 byggda i samma utkast (ägaren lät mig välja upplägg), kontrollerade enligt
  avsnitt 8 och förhandsvisade (commit 0845361a). Husdjurssidan, de fem batch 11-sidorna, startsidan och om oss är
  oförändrade i utkastet.
- 2026-12-16: Formatkravet på kontaktformulärets telefonfält borttaget i utkastet (commit cfa73785, bara
  `assets/theme.js`). Kontrollerat i förhandsvisningen för SE, NO och DK: +47 912 34 567, +46…, 12 34 56 78, 0725636184
  och tomt fält godtas, en ogiltig e-post stoppas fortfarande, inga JS-fel. Startsidan, produktsidan och två batch
  12-sidor laddar utan JS-fel. Det skarpa temat är oförändrat tills utkastet publiceras.
- 2026-12-17: NO/DK-bygget i utkastet (commits ec3ffd65 och e1063ff7) och översättningarna nb/da. 46 bildbyten med
  norsk/dansk förpackning satta per marknad och live direkt; kontrollerat i serverns HTML på nord-vask.no,
  shopnordvask.dk och förhandsvisningen (startsidan och de tre produktsidorna): ingen av de 46 svenska bilderna finns
  kvar där bytet gäller. Recensionsnamnen bytta (se `recensionsnamn_no_dk.md`), flaggat för ägarens advokat.
- 2026-12-17: Ägaren bekräftade att erbjudandet två paket för 619 kr och julreamärket gäller även den dag utkastet
  publiceras. Inget i sidorna behöver ändras för det.
- 2026-12-17: Den norska varukorgen på Muggren- och Vaskeren-sidorna rättad i utkastet (commit 7b8de17a, se ovan).
  Kontrollerat i förhandsvisningen: köpknapparna på båda sidorna lägger i rätt paket med marknadens titel och pris i
  temats korg i NO, DK och SE. Med MASKINREN i korgen visas tilläggskorten i NO och DK, och VASKEREN läggs i från
  kortet. 30 länkar per land klickade i förhandsvisningen, både via nord-vask.no/shopnordvask.dk och byark.app: alla
  stannar i rätt marknad och i utkastet.
- 2026-12-17: Språkgranskning av de norska och danska sidorna (två granskare). Rättat i utkastets översättningar:
  nb 13 texter (bl.a. "energisnåle" → "energieffektive", "muffe" → "innestengte", "kladder" → "klisser",
  "hylster" → "vegg", "topplastet" → "toppmatet") och da 17 texter (bl.a. "gummilist" → "gummiliste",
  "husdyrejere" → "kæledyrsejere", "muggne" → "mugne", "kasse" → "æske", "op til 60 vask" → "op til 60 vaske").
  "Vaskemiddelskuffen" fick ett mjukt bindestreck så rubriken bryts rätt på mobil. Kontrollerat i
  förhandsvisningen: de gamla orden finns inte kvar. Stilval, recensionernas ordval och påståenden är inte ändrade.
- 2026-12-17: Ägaren bad om att avatarerna och de kosmetiska felen rättas ("Rätta avatarer, kosmetik"). Rättat i
  utkastet: avatarbokstäverna på danska MASKINREN, betalikonerna i sidfoten, den tomma luckan under garantin (alla
  marknader) och i nb/da stor bokstav på varje ord i rubriker och etiketter ("Gratis Frakt", "Pengene-Tilbake-Garanti",
  "Produktet Dyreeiere Valgte!", "Fri Fragt", "Nem Returnering" m.fl.), norska "+15 000 KUNDER" och "499 kr" utan
  punkt samt öppettiderna i sidfoten. Garantirubriken på produktsidorna heter nu "Pengene-tilbake garanti" /
  "Pengene-tilbage garanti" som på startsidan (med gemener rymdes den på en rad och bindestrecket hamnade mitt i).
  Butikstexter (store_text, live direkt) i NO: "Din handlekurv", "Din handlekurv er tom" och den dolda rubriken
  "Kjøp MASKINREN i dag". Svenska texter är inte ändrade. Kassans DK-recension "Søren A." under en kvinnlig avatar
  ligger utanför utkastet och är inte ändrad.
- 2026-12-17: **Lärdom: temats översättningar är inte bara utkastets.** `write_translations` med version_id sparas per
  text för hela butiken, så en översättning slår igenom direkt på den skarpa sajten där samma svenska text finns.
  Dagens språkrättelser och kosmetiska texträttelser för nb/da syns därför redan på nord-vask.no och
  shopnordvask.dk (kontrollerat 14:27 UTC). Bara temats kod och CSS (NT-AVATAR, NT-GUAR-EMPTY, NT-DRAWER-CASE,
  korgfixarna) väntar på publicering. Vill man att en text bara ska gälla efter publicering måste den ligga i en sektion
  som bara finns i utkastet. Ägaren valde att behålla rättelserna live ("Behåll rättelserna live", 2026-12-17).
- 2026-12-17: En oberoende granskare klickade på förhandsvisningen av norska MASKINREN och hamnade i Arks kassa, och
  lade i varor i korgen på den danska förhandsvisningen. Inga uppgifter fylldes i och inget betalades. Det kan synas
  som en påbörjad kassa utan kontaktuppgifter.
