# Batch 11 – nya koncept och målgrupper (december 2026)

| Fil | Vad |
|---|---|
| `koncept_b11.md` | Manusanalys, datainsikter och fem koncept med tre hooks var (version 2) |
| `landningssidor_b11_brief.md` | **Byggbrief för landningssidorna, en sida per koncept** (skickas till sessionen som bygger butiken) |
| `landningssida_c1_brief.md` | Granskning av nuvarande landningssida. Byggdelen är ersatt av filen ovan. |
| `C1_30-grader/manus_b11_c1.txt` | C1-manuset (godkänt 2026-12-10) |
| `C1_30-grader/nb11_C1_H1_30-grader_sv.mp4` + `.srt` | C1 H1, 4:18, 1080x1920 (röst utan regi-taggar, 2026-12-10) |
| `C1_30-grader/nb11_C1_H2_30-grader_sv.mp4`, `_H3_` + `.srt` | C1 H2 (4:17) och H3 (4:15), samma kropp, ny hook |
| `C2_maskinen-som-foljde-med/manus_b11_c2.txt` | C2-manuset, 657 ord med H1 (reparatören, samma röst som C1) |
| `C2_maskinen-som-foljde-med/nb11_C2_H1…H3_maskinen-som-foljde-med_sv.mp4` + `.srt` | C2 H1–H3, 4:05–4:06 |
| `C3_skoljmedelsfallan/manus_b11_c3.txt` | C3-manuset, 686 ord med H1 (reparatören, samma röst som C1) |
| `C3_skoljmedelsfallan/nb11_C3_H1…H3_skoljmedelsfallan_sv.mp4` + `.srt` | C3 H1–H3, 4:08–4:09 |
| `C4_barnens-klader/manus_b11_c4.txt` | C4-manuset, 657 ord med H1 (en mamma berättar; kvinnoröst 30–40) |
| `C4_barnens-klader/nb11_C4_H1…H3_barnens-klader_sv.mp4` + `.srt` | C4 H1–H3, 4:09–4:11 (sju Higgsfield-klipp på bebiskläder) |
| `C5_skeptikern/manus_b11_c5.txt` | C5-manuset, 599 ord med H1 (en skeptisk man testar; mansröst) |
| `C5_skeptikern/nb11_C5_H1…H3_skeptikern_sv.mp4` + `.srt` | C5 H1–H3, 3:42–3:44 (slutar på film, ingen slutbild; butikshyllan har oskärpa) |

Alla 15 annonser är 1080x1920, cirka 90 MiB, −15,5 till −16,3 LUFS. Ads Manager: `ny batch 11 – C<n> H<n>`.
Underlag för ombyggnad (tagningar, klipplistor, grafik, verktyg): `leverans/underlag/batch11/`.

**Märken i bilden (kontrollerat 2026-12-10, en bild per scen i alla 15):** inga maskinrengörare från konkurrenter.
Butikshyllorna ur de egna vinnarna finns kvar: b5 C2:s hylla med Ariel m.fl. (C1–C4, cirka 2–5 s per annons) och
b1 C3:s hylla med Bounce, Downy och Snuggle (C3, 2,5 s vid 2:03). I C5 har hyllan oskärpa, eftersom rösten där säger
"maskinrengörare" över den. Samma oskärpa kan läggas på C1–C4 om användaren vill (ny rendering av tolv annonser).

## Inför produktionen av C2–C5

Varje manusfil har tagningarna, tre hooks, bildförslag ur kontaktarken, skyltar, påståenden och röstregi.
C1 är 694 ord och blev 4:18, så C2–C5 hamnar på ungefär 3:45–4:15.

**Ordning:** C1 H2 och H3 (bara ny hook), sedan C3, C2, C5 och sist C4.

**Gör så här, som i C1:**
- Manusen för C2–C5 är godkända av användaren (2026-12-10). Ändras en mening: visa ändringen innan rösten genereras.
- En tagning per stycke, alla tre hooks i den första. Inga regi-taggar. Mät rösten med `voice_stats.py` och
  `f0_windows.py` i `leverans/underlag/batch11/tools/` innan bilden byggs.
- Rösterna i C4 och C5 är inte provade med eleven_v4. Generera tagning 1 först, lyssna av med mätverktygen och gör
  resten när den är jämn.
- Röst först, sedan bild som visar det varje mening säger. Klipp på källans scenklipp.
- EN erbjudandebild medan rösten talar om erbjudandet, samma som i C1. Slutbild bara om det blir minst 6 s film emellan.
- Inga konkurrentförpackningar. Hundbilder bara i C2, där de visar förra ägarnas rester.

**Användarens beslut (2026-12-10):**
1. **Röster:** C1–C3 `PLzKW5f9DmyCn5Vot26M` (manlig röst 40–50 år, skånsk), C4 `LzJuwbGODHbc1VvzbMrf` (kvinna 30–40
   år, skånsk), C5 `OvO33bxTqNfwQfoR6mVh` (äldre man 50–60 år). Alla tre finns i ElevenLabs-kontot.
2. **Nya bilder till C4:** ja, sex till åtta korta klipp på bebiskläder utan barn i bild, genererade med Higgsfield.
3. **Skyltarna "UTAN TABLETT" och "MED TABLETT" i C5:** ja, de ska vara med.

**Gjort under produktionen (2026-12-10):**
- C5: recensionen "Var skeptisk men blev positivt överraskad" (Leif M., verifierad kund) är hämtad ordagrant från
  norrtvatt.se till recensionskortet (`underlag/batch11/c5/gfx/review.png`).
- C4: produktsidan säger fortfarande "Doft: parfymfri" och "Passar: alla tvättmaskiner", och artikeln
  `darfor-luktar-tvatten` säger "Tabletten är parfymfri".
- En annons får budget först när dess landningssida är publicerad. Sidorna byggs i en annan session.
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
