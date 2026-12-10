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
