# Underlag batch 11 (nya koncept, december 2026)

Verktygen och röstinspelningarna bakom `leverans/batch11/`. C1 "30-gradersfällan" H1 är den första videon (4:18, 9:16).

## Rösten
- **Röst och modell:** `PLzKW5f9DmyCn5Vot26M` ("manlig röst 40-50 år skånsk"), eleven_v4, language_code sv.
- **Flöde:** ElevenLabs `s8psJQbaBdT8RTnJF6kW`, elva stycketagningar.
- **Inga regi-taggar** (2026-12-10). Första versionen hade en engelsk v4-tagg först i varje tagning (`[confident]`,
  `[excited]` …). Användaren hörde att rösten bytte tempo och "nästan skrek", t.ex. på "Alfa-amylas löser upp hinnan …":
  den meningen låg på 224 Hz mot röstens 136 Hz. Alla elva tagningar gjordes om utan taggar; samma mening ligger nu
  på 152 Hz. T11 (erbjudandet) gjordes två gånger och den lugnare behölls.
- **Kostnad:** första omgången cirka 2 200 krediter, omgången utan taggar lika mycket plus en extra T11 (247).
- **Tagningarna:** `takes/T01.mp3` … `T11.mp3`, med ordtider i `Tnn.words.json` (från `creative_get_flow_run_status`).
  - T01 har alla tre hooks: H1 = meningarna 0–2, H2 = 3–4, H3 = 5–6.
  - `takes.json` listar meningarna per tagning och deras hook-etiketter.
- v4 kostar cirka 0,5 krediter per tecken.

## Bygget
1. `tools/build_vo.py H1|H2|H3`
   - Delar tagningarna i meningar vid pausen. Snittet läggs i den längsta tysta biten mellan meningarna.
   - Sätter ihop hookversionen med 0,14–0,32 s pauser.
   - Meningar som går mycket fortare än resten (över median + 1,6 standardavvikelser i stavelser per sekund)
     saktas ner med atempo, aldrig under 0,88. I H1 gällde det fyra korta meningar.
   - Skriver `build/vo_H.wav`, `words_H.json` och `sent_H.json`.
2. `edl_H1.txt`: klipplistan, rad för rad: mening, förskjutning, källa, in-tid.
   - Källorna är de textfria vinnarna i `leverans/underlag/textfri_vinnare/`: A = b4-C2, B = b1-C3, C = b5-C2,
     D = b5.1-C3.
   - `OFFER` är erbjudandebilden.
3. `tools/build_picture.py H1`: klipper och skalar till 1080x1920 i 30 fps.
   - Ett klipp börjar eller slutar aldrig mindre än 0,5 s från ett scenklipp i källan.
   - Tempot ändras bara inom 0,8–1,0 (H1: 0,82–1,0).
   - Scenklippen hittades med `select='gt(scene,0.28)'` på 180 px bredd.
4. `tools/gfx.py`: erbjudandebilden, slutbilden och rubrikrutorna (vit ruta, svart Montserrat ExtraBold vid 0,175 H).
   Captionbandet 1360–1530 px hålls fritt på erbjudandebilden.
5. Captions: `make_captions.py` (skillens), sedan `tools/fix_caps.py`, som delar 14 meningar för hand.
   - **Skicka den byggda bilden som `--video`.** Med en annan video klipps alla sluttider vid den videons längd, och
     captions försvinner i slutet.
6. `tools/final.sh H1`: lägger på rubrikrutor, ASS-captions, röst och musik.
   - Musiken är b3 C3:s bädd (`musik_vinnare/musik_b3-C3.mp3`, 264 s) på −23 dB med 2,2 s fade.
   - Ljudnivån sätts i två pass, `LN=...` med uppmätta värden. Resultatet blev −16,3 LUFS.
   - Etikettiderna följer meningarna: `HOOK_END` = slutet på hookens sista mening + 0,25 s, `MAN0` = start på
     "Slå upp manualen …" − 0,27 s, `MAN1` = slut på "Tvättar du ofta …" + 0,2 s (H1: 6,63 / 119,50 / 129,30).

## Kontroll
- **Rösten:** `tools/voice_stats.py takes` (ljudstyrka, tonhöjd och tempo per mening, med z-värden) och
  `tools/f0_windows.py takes` (sträckor där tonhöjden ligger högt i 1,5 s). Före taggfixen: 82 s över 175 Hz; efter: 32 s,
  mest korta betoningar.
- `tools/segsheet.py H1` ritar första och sista bilden i varje klipp. Kolla särskilt:
  - konkurrentförpackningar (Affresh, OxiClean, Tide och Uproots låda dyker upp mitt i flera källor);
  - hundbilder (de ska bara synas på husdjursraden);
  - att varje klipp visar det meningen säger.
- Under den nya kroppen finns inga konkurrentförpackningar kvar.

## H2 och H3
Kroppen är densamma. Kör `build_vo.py H2`, flytta klipplistan med H2-hookens längd, byt rubrikruta
(`gfx/lab_hook_H2.png` = "DET STÅR I MANUALEN", `lab_hook_H3.png` = "SMUTSIGARE JU KALLARE DU TVÄTTAR") och rendera.
Ingen ny röst behövs.

## C2–C5 och alla hookar (2026-12-10)

Alla 15 annonser byggs med samma kedja. Mapparna `c2/` … `c5/` har per koncept: `takes/` (röstinspelningarna med
ordtider), `takes.json`, `edl_src.txt` (klipplistan), `finish.json` (musik och skyltar) och `gfx/` (skyltarna).

**Röster:** C1–C3 `PLzKW5f9DmyCn5Vot26M`, C4 `LzJuwbGODHbc1VvzbMrf` (kvinna 30–40), C5 `OvO33bxTqNfwQfoR6mVh`
(äldre man). Alla i ElevenLabs-flödet `s8psJQbaBdT8RTnJF6kW`, eleven_v4, inga regi-taggar.
- Varje koncept mättes med `voice_stats.py` och `f0_windows.py`. De tagningar som stack ut gjordes om en gång, och den
  lugnaste behölls (C3 T04, C5 T02 och T10). En ny tagning blev sällan lugnare: tonläget är röstens eget.
- C5-rösten är livligare än de andra (bredare tonomfång, inga oktavfel enligt pyin). Den är samma röst som i b4 C2.

**Kedjan för ett koncept** (verktygen i `tools/`, sökvägarna pekar på sessionens scratchpad):
1. `parse_manus.py MANUS DIR` gör `takes.json` ur manusfilen.
2. Röstnoderna dupliceras i flödet, fylls med `creative_update_flow_nodes` och körs. Statussvaret blir för stort och sparas
   som fil; `fetch_status.py FIL c3 …` matchar på prompttexten och sparar mp3 och ordtider (`--dir=takes_b` för en
   omtagning, `--gens=` för att välja generationer).
3. `build_vo.py H1|H2|H3` sätter ihop röstspåret. Meningar som går mycket fortare än resten saktas ner med atempo
   (aldrig under 0,88).
4. `edl_src.txt` har en rad per bild: hookrader `H2.1 offset källa in`, kroppsrader `=Början på meningen | offset källa in`.
   `edl_make.py DIR` gör `edl_H1/H2/H3.txt`, så samma kropp gäller alla tre hookar.
5. `build_picture.py H` bygger bilden. Klippen sparas i `build/segcache/` efter innehåll, så H2 och H3 återanvänder H1:s
   klipp. `NO_ENDCARD=1 END_STILL=1.6` slutar på film i stället för slutbild (C5, där erbjudandet ligger för nära slutet).
   `fix_segs.py` tar bort enstaka klipp som ska byggas om.
6. `finish.py DIR H` gör captions (skillens `make_captions.py` plus de handplockade delningarna i `capfix.json`),
   skyltar, musik, ljudnivå i två pass, slutfilen, GitHub-kopian (cirka 90 MiB) och förhandsvisningen.
7. `qa_final.py DIR H` tar bilder vid hooken, skyltarna, erbjudandet och slutet, och kontrollerar att varje ord har en caption.

**C4:s nya bilder:** sju klipp från Higgsfield (seedance_2_5, 9:16, 5 s, 35 krediter styck) i `c4/higgsfield/E1–E7.mp4`:
body ur trumman, torkställ, händer som luktar på en body, haklappar, gröt och havredryck, tvättmedel i facket, gästsäng.
De sätts ihop till källa E (35 s) med `c4/build_picture_med_E.py`. Prompten om välling i nappflaska stoppades av
filtret; "a bowl of oatmeal porridge and a glass of oat drink" gick igenom.

**Bildkontroll:** b1-C3 121,5–124 s visar Affresh och OxiClean direkt efter hyllorna (118,9–121,5), och 128,73–130,6
s en stapel kartonger med Tide, OxiClean och Affresh direkt efter kristallerna (126,47–128,73). C5 körde in i den
stapeln vid in-punkt 128,0 och byggdes om (B 130,65 i stället). `tools/shots_sheet.py` visar en bild per scen i alla
annonser, också scener som bara syns mitt i ett klipp; titta på den efter varje ändring av klipplistan.
**Butikshyllorna** b5-C2 144–147,8 (Ariel m.fl.) och b1-C3 118,9–121,5 (Bounce, Downy, Snuggle) kommer från användarens
egna vinnare och finns i C1–C4. I C5 har hyllan oskärpa (`c5/build_picture_med_blur.py`), eftersom rösten där säger
"maskinrengörare" över den. b5-C2 133,0–133,9 är
temperaturvredet, sedan en övertoning. b5.1-C3 0–2,5 s är snurrande smuts, sedan en scen som detektorn missar.
