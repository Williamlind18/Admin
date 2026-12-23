# Ny batch 14 – leverans (Maskinrent, Sverige)

15 nya iterationer (5 koncept × H1–H3) på de svenska vinnarna, levererade 2026-12-22. Plan, märkning och lärdomar:
`batchplan_b14.md`. Manus: `manus_b14_c*.txt`. Röster, klipplistor, grafik och verktyg: `leverans/underlag/batch14/`
(läs dess README).

Varje annons ligger som full kvalitet (1080x1920, under 100 MB) med en .srt bredvid.

## Filer

| Koncept | Förälder | Mapp | H1 | H2 | H3 |
|---|---|---|---|---|---|
| C1 Tvättdagen | b8.1 C2 (video52, Danny) | `C1_tvattdagen/` | 4:53 | 4:54 | 4:54 |
| C2 Tre frågor | b4 C2 (video22, teknikern) | `C2_tre-fragor/` | 3:50 | 3:47 | 3:49 |
| C3 Såg ren ut | b5 C6 (video39, "det här kom ut") | `C3_sag-ren-ut/` | 1:56 | 1:55 | 1:55 |
| C4 Tre tecken | b12.1 C5 (video70, Bobby) | `C4_tre-tecken/` | 4:44 | 4:43 | 4:42 |
| C5 Tre medel | b9 C3 (video61, tre medel) | `C5_tre-medel/` | 0:58 | 0:58 | 0:56 |

Filnamn: `nb14_C<n>_H<m>_I<k>-<förälder>_sv.mp4`, t.ex. `nb14_C4_H2_I1-b12.1C5_sv.mp4`.

## Ads Manager

- **Annonsgrupper:** `ny batch 14 – C1 (I2 av b8.1 C2)`, `ny batch 14 – C2 (I5 av b4 C2)`, `ny batch 14 – C3 (I2 av b5 C6)`,
  `ny batch 14 – C4 (I1 av b12.1 C5)`, `ny batch 14 – C5 (I1 av b9 C3)`.
- **Annonser:** filnamnet utan `.mp4`.
- **Primärtext och sida:** samma som föräldern (iterationer, inga egna landningssidor). Erbjudandet i videon är förälderns:
  - C1, C2, C3, C5: köp 2 få 2, fyra paket 999 kr, runt 250 kr/paket, fri frakt, 30 dagars pengarna tillbaka.
  - C4: köp 2, 40 % rabatt, två paket 619 kr, runt 300 kr/paket, 30 dagars pengarna tillbaka.

## Röster och ljud

- eleven_v4, `sv`, en tagning per stycke, alla tre hooks i första tagningen, inga regi-taggar.
- C1: berättaren `UPl4IVQHmNGPUn6Qs7Uf` (kvinna 60+), Dannys repliker `PLzKW5f9DmyCn5Vot26M` i en egen tagning.
- C2, C3, C5: teknikern `OvO33bxTqNfwQfoR6mVh`. C4: Bobby `20vOoQhzNneE4yoJdpNP`.
- Musik från `leverans/underlag/musik_vinnare/`: C1 `musik_b1-C3`, C2 `musik_b3-C3`, C3 `musik_b5-C2`, C4 `musik_b4-C2` (loopad),
  C5 `musik_b5.1-C3`; −23 dB under rösten, mixen −15,3 till −15,7 LUFS.

## Bild

- Förälderns material, klippt om efter det nya manuset med `broll-selection`. Öppningarna har nya klipp.
- Textfria källor: C1 `textfri_30_video52`, C3 `textfri_29_video39`, C5 `textfri_28_video61` (rensade med LaMa i den här
  batchen), C4 `textfri_31_video70`, C2 `textfri_b4-C2`; plus klipp ur b-rollbiblioteket.
- Skyltar (hook, auktoritet, enzymerna, tecken/frågor) och EN erbjudandebild medan rösten talar om erbjudandet.
- Slutbild (2,5 s, erbjudandet och norrtvatt.se) i C1, C3 och C4, där det går 7–10 s riktigt material mellan
  erbjudandebilden och slutbilden. C2 och C5 slutar på materialet: där finns bara 5 s efter erbjudandebilden.
- Captions 1–3 ord i Montserrat ExtraBold. Siffror är utskrivna som i rösten, som i batch 11 och 12.

## Kontroll (`edl_dry.py` och slutkontroll)

| Annons | Klipp | Upprepade | Loopar | Kortare än 1 s | Ord utan caption |
|---|---|---|---|---|---|
| C1 H1–H3 | 149–151 | 0 | 0 | 1–2 | 0 |
| C2 H1–H3 | 114–116 | 0 | 0 | 2–3 | 0 |
| C3 H1–H3 | 52–53 | 0 | 0 | 1–2 | 0 |
| C4 H1–H3 | 167–171 | 0 | 0 | 12–15 | 0 |
| C5 H1–H3 | 30–31 | 0 | 0 | 1–2 | 0 |

C4 har många korta klipp eftersom förälderns Bobby-film är snabbklippt (de flesta av dess klipp är under en sekund).

**Textrester borttagna 2026-12-23:** kvarglömda engelska textpiller (C1, C3), Vmakes suddiga fläckar på captionhöjden (mest C2) och tre gamla svenska skyltar (C1, C4, C5) är borta och alla 15 är omrenderade. Se `leverans/underlag/batch14/README.md`.

**Kvar i bilden med flit:** text på förpackningar och maskiner, och en liten "Veo"-märkning i hörnet på ett AI-klipp ur video39 (C3, under alfa-amylas), samma som i föräldern.
