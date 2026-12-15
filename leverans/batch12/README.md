# Batch 12: fem nya koncept utifrån kärnköparen

**Status 2026-12-14:** användaren har godkänt alla fem manus och C1 H1 ("storytelling är mitt vinnande format").
**Alla 15 annonser är levererade**, C1–C5 med H1–H3, var och en med .srt i sin mapp: `C#_<namn>/nb12_C#_H#_<namn>_sv.mp4`.
- **Röster** (eleven_v4, `sv`): C1 och C3 `UPl4IVQHmNGPUn6Qs7Uf` ("äldre kvinna 60+ - SE"; användaren valde den för C3
  också). C2 och C4 `PLzKW5f9DmyCn5Vot26M`. C5 `LzJuwbGODHbc1VvzbMrf`.
- **Bild:** inga nya Higgsfield-klipp. Allt är bibliotekets film.
- **Verktyg, röst och klipplistor:** `leverans/underlag/batch12/README.md`.

Frågorna nedan besvarades när manusen godkändes (2026-12-14). Röster enligt ovan, och inga nya klipp genererades.

Batch 12 utgår från den som köper mest: en kvinna 55–64 med hund, i villa i en småort eller på landet. Batch 11 sökte
nya målgrupper utan husdjur och är inte testad ännu.

## Filer

| Fil | Innehåll |
|---|---|
| `koncept_b12.md` | Vem som köper mest, hennes vardag just nu (med källor), de fem koncepten med hooks, idéer som väntar, risker |
| `annonstexter_b12.md` | Primärtext, rubriker, beskrivning och länk per koncept, och hur annonserna läggs upp (2026-12-15) |
| `landningssidor_b12_brief.md` | Byggbrief för en egen landningssida per koncept, med all sidtext. Ges till sessionen som bygger i butiken (2026-12-15) |
| `landningssidor/bilder/` | Tolv kvadratiska stillbilder ur annonserna till landningssidorna, utan text och ansikten |
| `C1_hundfilten/manus_b12_c1.txt` | "Jag tvättade hundens filtar varje vecka." Kvinna 60+ berättar. 645 ord med H1 |
| `C2_torkstallningen/manus_b12_c2.txt` | Sur tvätt på torkställningen i vinter. Reparatören berättar. 683 ord |
| `C3_lakanen/manus_b12_c3.txt` | Nattsvett och lakan. Kvinna runt 50 berättar, systern på tvätteri är auktoriteten. 610 ord |
| `C4_fjorton-mil/manus_b12_c4.txt` | Långt till reparatören: tre saker att kolla själv. Reparatören berättar. 632 ord |
| `C5_nasblind/manus_b12_c5.txt` | Dottern om mammans handdukar. Kvinna 35–45 berättar. 626 ord |

Varje manus har samma uppställning som batch 11: huvud (målgrupp, format, röst, erbjudande, annonsnamn,
landningssida), TAGNING 1 med tre hooks, TAGNING 2–11 med en mening per rad, BILD per tagning, SKYLTAR, PÅSTÅENDEN
ATT KÄNNA TILL och RÖSTREGI.

## Innan något produceras: det här ska användaren svara på

1. **Manusen.** Godkänn eller ändra. Bestäm särskilt om C3 (nattsvett) ska göras.
2. **Röster.** Förslag står i varje manus. C1: `UPl4IVQHmNGPUn6Qs7Uf` (äldre kvinna 60+). C2 och C4:
   `PLzKW5f9DmyCn5Vot26M` (reparatören i batch 11). C5: `LzJuwbGODHbc1VvzbMrf` (kvinna 30–40). C3 behöver en ny
   svensk kvinnoröst 45–55 år. Fråga efter röst-ID för varje annons, som alltid.
3. **Erbjudandet.** Två paket, "fyrtio procents rabatt", 619 kr, två år, trettio dagars pengarna tillbaka. Gäller
   det fortfarande när annonserna går ut?
4. **Nya klipp.** C2, C3, C4 och C5 behöver nya bilder (listorna N1–N7 står i varje manus). Higgsfield kostar
   krediter: fråga först, som för b11 C4. C1 klarar sig på biblioteket.
5. **Påståenden.** Systern på tvätteriet (ny persona), "nittonhundra kronor" i C4, "kommer hem i brevlådan" i C4 och
   reparatörens rad om ren tvätt i C2. Alternativ står under PÅSTÅENDEN i respektive manus.
6. **Landningssidor.** Varje koncept får en egen sida, även C1 (2026-12-15). Adresser och all text står i
   `landningssidor_b12_brief.md`. Tills en sida är publicerad går konceptets annonser till
   `/pages/darfor-luktar-tvatten`. Sidorna byggs i en annan session. Bygg eller ändra inga butikssidor härifrån.

## Byggordning

C1 → C2 → C5 → C4 → C3. Gör först en video (C1 H1) och låt användaren se den innan resten byggs. C2 är säsongsbunden
(december–mars) och bör inte vänta.

## Så byggs de (samma regler som batch 11)

- **Röst:** eleven_v4, `language_code: "sv"`, en tagning per stycke, alla tre hooks i första tagningen. Inga
  regi-taggar. Mät varje röst med `voice_stats.py` och `f0_windows.py` i `../underlag/batch11/tools/` innan bilden
  byggs.
- **Bild:** följ skillen `broll-selection`. Varje mening visar det den säger, inget klipp två gånger, och
  `edl_dry.py` körs före rendering. Bildförslagen i manusen anger källa och sekunder i `../underlag/broll/`. Tiderna
  kommer ur sökningar i biblioteket 2026-12-14 och ska kontrolleras mot kontaktarken.
- **`video64`** är huvudkälla i C1 och har inbrända engelska textrader. Titta i `../underlag/textfri/` innan något
  rensas, och spara den rensade filen där.
- **Tal:** tal skrivs som ord i manusen ("sexhundranitton kronor"). Captions är 1–3 ord i Montserrat ExtraBold.
- **Erbjudandebild:** EN bild medan rösten talar om erbjudandet. Slutbild bara om det blir minst 6 s film emellan.
- **Musik:** en bädd ur `../underlag/musik_vinnare/`, mixad till cirka −15 LUFS.
- **Namn:** videor `nb12_C<n>_H<m>_<slug>_sv.mp4` med .srt bredvid, i respektive konceptmapp. Ads Manager: `ny batch
  12 – C1 H1` och så vidare.
- **Leverans:** förhandsvisning i chatten, full kvalitet här, .srt.

## Var datan kommer ifrån

Butiken ligger i Ark, inte i Shopify. Köpardatan kommer från Ark (ordrar, besök, försäljning per källa) och från
Metas köp per ålder och kön i de svenska kampanjerna. Kunduppgifter ur orderexporten får aldrig hamna i repot: bara
andelar och riktning står i `koncept_b12.md`, och siffrorna i kronor står bara i chatten.
