# Batch 11 – nya koncept och målgrupper (december 2026)

| Fil | Vad |
|---|---|
| `koncept_b11.md` | Manusanalys, datainsikter och fem koncept med tre hooks var (version 2) |
| `landningssidor_b11_brief.md` | **Byggbrief för landningssidorna, en sida per koncept** (skickas till sessionen som bygger butiken) |
| `landningssida_c1_brief.md` | Granskning av nuvarande landningssida. Byggdelen är ersatt av filen ovan. |
| `C1_30-grader/manus_b11_c1.txt` | C1-manuset (godkänt 2026-12-10) |
| `C1_30-grader/nb11_C1_H1_30-grader_sv.mp4` + `.srt` | C1 H1, 4:18, 1080x1920 (röst utan regi-taggar, 2026-12-10) |
| `C2_maskinen-som-foljde-med/manus_b11_c2.txt` | C2-manuset, 657 ord med H1 (reparatören, samma röst som C1) |
| `C3_skoljmedelsfallan/manus_b11_c3.txt` | C3-manuset, 686 ord med H1 (reparatören, samma röst som C1) |
| `C4_barnens-klader/manus_b11_c4.txt` | C4-manuset, 657 ord med H1 (en mamma berättar; kvinnoröst 30–40) |
| `C5_skeptikern/manus_b11_c5.txt` | C5-manuset, 599 ord med H1 (en skeptisk man testar; mansröst) |

Ads Manager: `ny batch 11 – C1 H1`. H2/H3 görs när H1 är godkänd (samma kropp, ingen ny röst).

## Inför produktionen av C2–C5

Varje manusfil har tagningarna, tre hooks, bildförslag ur kontaktarken, skyltar, påståenden och röstregi.
C1 är 694 ord och blev 4:18, så C2–C5 hamnar på ungefär 3:45–4:15.

**Ordning:** C1 H2 och H3 (bara ny hook), sedan C3, C2, C5 och sist C4.

**Gör så här, som i C1:**
- Visa manuset för användaren och få ett ja innan rösten genereras. Manusen för C2–C5 är skrivna men inte godkända.
- En tagning per stycke, alla tre hooks i den första. Inga regi-taggar. Mät rösten med `voice_stats.py` och
  `f0_windows.py` i `leverans/underlag/batch11/tools/` innan bilden byggs.
- Röst först, sedan bild som visar det varje mening säger. Klipp på källans scenklipp.
- EN erbjudandebild medan rösten talar om erbjudandet, samma som i C1. Slutbild bara om det blir minst 6 s film emellan.
- Inga konkurrentförpackningar. Hundbilder bara i C2, där de visar förra ägarnas rester.

**Det här måste användaren svara på först:**
1. **Röst till C4:** en kvinna 30–40 år. Fråga efter röst-ID.
2. **Röst till C5:** en man, gärna en annan än reparatören i C1–C3. Fråga efter röst-ID.
3. **Nya bilder till C4:** sex till åtta korta klipp på bebiskläder utan barn i bild. Fråga om kostnaden är okej.
   Annars bildsätts C4 med det som finns, och öppningen blir svagare.
4. **Skyltarna "UTAN TABLETT" och "MED TABLETT" i C5:** de gör jämförelsen till ett tydligare påstående. Användaren
   avgör.
Erbjudande i videon: två paket med 40 % rabatt för 619 kr, räcker i två år, 30 dagars pengarna tillbaka.
Verktyg och röstinspelningar: `leverans/underlag/batch11/`.

## Vilken landningssida hör till vilket koncept

Annonserna i ett koncept länkar bara till det konceptets sida. Adresserna ändras inte.

| Koncept | Annonser | Landningssida |
|---|---|---|
| C1 30-gradersfällan | ny batch 11 – C1 H1–H3 | `norrtvatt.se/pages/tvatta-pa-30-grader` |
| C2 Maskinen som följde med huset | ny batch 11 – C2 H1–H3 | `norrtvatt.se/pages/maskinen-som-foljde-med-huset` |
| C3 Sköljmedelsfällan | ny batch 11 – C3 H1–H3 | `norrtvatt.se/pages/skoljmedel-och-sur-tvatt` |
| C4 Barnens kläder | ny batch 11 – C4 H1–H3 | `norrtvatt.se/pages/barnens-tvatt` |
| C5 Skeptikern | ny batch 11 – C5 H1–H3 | `norrtvatt.se/pages/fungerar-maskinrent` |

Husdjursannonserna länkar som förut till `norrtvatt.se/pages/darfor-luktar-tvatten`. Sidorna byggs i en annan session
och publiceras först när respektive annons är klar. Sidtexten till C2–C5 stäms av mot manuset när det skrivs.
