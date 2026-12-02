# December-rea och Julrea BOF: 10 bildannonser i två versioner (2026-12-02)

**Ingår INTE i lista 1** (`../lista1_2026-10-27/`, "gör alla annonser på norska").

Erbjudandet är samma som sajten visade 2026-12-02 ("DECEMBER REA! – AVSLUTAS IKVÄLL 23:59"):
- upp till 50 % rabatt
- köp 2 – spara 379 kr (2-pack 619 kr, ord. 998 kr)
- fri frakt
- 30 dagars pengarna-tillbaka
- "avslutas ikväll 23:59"

Annonserna har inga datum, visar aldrig 999 kr och nämner inte Black Friday.

Varje koncept finns i två versioner. Det enda som skiljer är kampanjnamnet:
- `se/december-rea/DR_*`: matchar sajten nu.
- `se/julrea/JR_*`: kör dem när sajten har bytt till Julrea.

Alla annonser är 4:5 (1080×1350). Copy för båda versionerna finns i `copy/copy_december_julrea.md` och påståenden i `copy/pastaenden.md`.
Översikter: `oversikt_DR01-10.jpg` och `oversikt_JR01-10.jpg`.

| Nr | Koncept | Etikett (dec / jul) | Bygger på |
|---|---|---|---|
| 01 | "Från 21 kr/tablett", tabletter och två kartonger på mörkgrönt, "+ fri frakt" | MA_dec50_21kr_v1 / MA_jul50_21kr_v1 | C3-ny och BF_03 (BF_03 var den Black Friday-static som fick mest budget, 3 köp) |
| 02 | Kvittot på julrött, "Du sparar 379 kr" inringat | MA_dec50_kvitto_v1 / MA_jul50_kvitto_v1 | vinnaren Kvittot (C6, B5) |
| 03 | "Ikväll 23:59 säger vi HEJDÅ / JULREAN", kartong och 50 %-märke | MA_dec50_hejda_v1 / MA_jul50_hejda_v1 | vinnaren "Vi säger hejdå" (C8) |
| 04 | Handskriven önskelista på julpapper, "Beställ före 23:59 ikväll" inringat | MA_dec50_onskelista_v1 / MA_jul50_onskelista_v1 | lappformatet (post-it) |
| 05 | "En vanlig dag 998 kr" mot rean 619 kr | MA_dec50_vanligdag_v1 / MA_jul50_vanligdag_v1 | BF_10 |
| 06 | Två kartonger bland julklappar, presentlapp "Till: dig – 2 för 619 kr" | MA_dec50_julklapp_v1 / MA_jul50_julklapp_v1 | nytt |
| 07 | Kartong i köket med adventsljusstake, pepparkakor och glögg | MA_dec50_koket_v1 / MA_jul50_koket_v1 | nytt |
| 08 | Tre riktiga post-it-lappar runt kartongen på ett bord, handskrivna med tusch (pennan ligger bredvid) | MA_dec50_lappar_v1 / MA_jul50_lappar_v1 | post-it-formatet |
| 09 | Kartong under granen bland julklappar, "2 för 619 kr" | MA_dec50_granen_v1 / MA_jul50_granen_v1 | nytt |
| 10 | Mobil i handen, låsskärm 21:47 med två notiser från Norrtvätt | MA_dec50_notis_v1 / MA_jul50_notis_v1 | SE_22 Notisen |

Alla tio klarar BOF-testet: tar man bort erbjudandet finns ingen annons kvar.

## Källor (`kalla/`)
- `bilder/*_ai.jpg`: rå AI-miljöer (Higgsfield nano_banana_2_1, kartongen som referens). `julklapp_alt` och `hylla_tomte_alt` används inte, men kan bli fler annonser.
- `bilder/*_bas.jpg`: miljön efter fix, alltså riktig kartongfront inklistrad, presentlapp och låsskärm satta, före rubrikerna.
- `tools/`: samma verktyg som i `../black_friday_2026-11-09/`.
  - `paste_face.py` har fått `--quad=TLx,TLy,TRx,TRy,BRx,BRy,BLx,BLy`. Den lägger fronten i ett handmätt hörn i stället för SIFT, och används när AI:n har ritat kartongen i fel proportion (granen).
- `specar/`:
  - `spec_graf.py` (01–05) och `spec_foto.py` (06–10). Båda renderar båda versionerna.
  - `warp_tag.json` (presentlappen), `warp_phone_DR/JR.json` (låsskärmen) och `warp_lappar_DR/JR.json` (texten på post-it-lapparna, skriven i lapparnas perspektiv med multiply så att den ser ut som tusch; den klipps där kartongen ligger över lapparna).
  - Specarna läser `../img/` (frilagd kartong, tablett, `box_8.png` från `../lista1_2026-10-27/kalla/bilder/produkt/`) och `../ai/`. Peka om dem innan de körs.
  - Typsnitten hämtas med `tools/getfonts.py`.
