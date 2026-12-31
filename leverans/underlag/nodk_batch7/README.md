# NO/DK batch 7 – verktyg och lärdomar (2026-12-31)

Leveranser: `leverans/norge_batch7/` och `leverans/danmark_batch7/` (README där mappar varje fil till sin svenska annons).
Batch 7 = b9.1 C5 (video65, morfar Cooper) + b10 C1 H1 – b10 C5 H2. Nästa batch (8) har **egna landningssidor och
primärtexter** (batch 11-koncepten, briefs i `leverans/batch11/` @ `claude/kind-hopper-3latmk`).

## Så byggs en b10-annons på norska/danska

En svensk nb10-annons är en ny öppning (nytt klipp, vit rubrikruta, hook) som går över i en vinnare vid moderannonsens
nästa replik (`cfg10.py`: Tv, Ta, onset per moder; utdatatid = modertid + shift). Den norska/danska versionen har
**exakt den svenska tidslinjen**:

1. **Röst.** Hela annonsen läses om, hooken i samma tagning som kroppens första stycke, en tagning per stycke
   (`voice.py`, batch 6-planeraren: en tempo per stycke, grannar inom 0,025). Referensen är den svenska nb10-annonsens
   meningsstarter (`ref7.py` → `ref/KEY.txt`). Svenskarna pausar ~0,1 s här, så `--gmin 0.10 --tmax 1.08`.
   Längden passas med texten (`mkbody.py` har FIX-tabellen med förkortningar/förlängningar per mening). Alla 30 klarar
   `check_vo_flow.py`; raderna står i `specs/gates.txt`.
2. **Öppning.** Svenska nb10-bildrutor 0..nV (nV = round(Vo·fps), `specs/open_jobs.txt`) med de svenska orden borttagna
   (`capmask7.py` + `srtclip.py` + LaMa `lama_fast.py --scale 0.5`) och rubriken på norska/danska i batch 10:s
   `headline_layer`-stil. **Rutan är minst lika stor som den svenska** (samma funktion räknar ut den svenska rutan), så
   den svenska rubriken täcks helt utan att rensas.
3. **Kropp.** Den norska/danska moderannonsen från bildruta round(Tv·fps), undertexterna borttagna med LaMa i
   textbandet, klippt till SRT-spannen. Moderannonsens egna skyltar/kort/slutkort på språket ligger kvar.
   - **Leta efter undertexter som modern flyttat** (`masks/*.raw.json`: rutor utan träff mitt i en SRT-replik). I NO C1
     (video52) står "Oksygenblekemiddel" uppe på affresh-loggan 149,7–151,0 s. LaMa förstörde loggan (vit text med mörk
     kant hittas som text); i stället lånades området ur den danska modern (samma film, texten låg i bandet där).
     Den nya texten placeras på samma höjd (`caps7.py`, moves). C4 (video39): texten står på 0,365 vid 55,6–58,6 s.
4. **Text** (`caps7.py`): make_captions på moderns höjd och storlek (CAP/W), mycket korta bitar slås ihop.
5. **Musik** (`bedalign6.py` per svensk annons, sedan `fixbed7.py`): där den svenska öppningen spelar en senare
   upprepning av inledningstakterna (bed-tid < 1,0 s) görs samma sak; upprepningar b4C2 +13,29 s, b6 +164,01 s,
   video39 +4,79 s, b5C5 +4,57 s. Batch 6-musiken (b6 C4) finns inte på GitHub eller i ElevenLabs; den är återskapad
   ur 30 batch 6-mixar (`b6bed.py`: 20:e percentilen per STFT-bin efter nivåutjämning).
6. **Mix** (`mix_no.py`): samma röst/musik-förhållande som den svenska, loudness-matchad (−14,6 till −16,4 LUFS).
7. **Render** (`compose7.py`, kö `render7.sh`): bildrutor rakt in i ffmpeg med ASS-filter och mix, ≤ 93 MB.
   `qa7.py`: längd mot svenskan, svarta partier, LUFS, tal utan text, kontaktark.

## Cooper (b9.1 C5)

`textfri_61` (Vmake-rensad video65) + `cooper_render7.py` (batch 16:s `video65_render.py` med norska/danska texter:
OKSYGENBASERT/ILTBASERET-raderna, chattbubblorna, erbjudandeskyltarna, 250 KR, garantimärket, toning till slutbild) +
`cooper_endcard7.py` (Nordvask-slutbild i den svenska stilen; NORDVASK-ordmärket och kartongen är urklippta ur batch 6:s
C15-slutkort, aldrig ritade). Roboto (chattbubblor/skyltar) finns inte lokalt: variabel font från google/fonts.
Inga ordtexter medan chattbubblorna, skyltarna och priset visar orden (som `video65_fix_caps.py`).

## Fel som hittades under produktionen (rättade, allt levererat är kontrollerat)

- **Övergångsrutan.** `open_jobs.txt` håller öppningens längd + 4 rutor (marginal för rensningen). Kompositionen använde först
  det talet som övergång, så 4 svenska modersrutor syntes under den nya rubriken och samma 4 rutor upprepades sedan. Rätt är
  nV = round(Vo·fps), som `b10_build.py` (`compose7.py`, `qa7.py`, `prev7.py` räknar så nu). C3 och C4H1 gjordes om.
- **Blandade tidsbaser i ihopsatta kroppar.** LaMa-bitar (`-r 29.97…`) och inklistringsbitar (`-r 30000/1001`) i samma kropp gav
  tidsstämplar för 87 s eller 547 s i stället för 219 s. Läst med konstant bildfrekvens kastar eller dubblerar ffmpeg då rutor.
  Läs alltid med `-vsync 0` (alla avkodade rutor i ordning). C2 gjordes om.
- **`-ss` hamnar en ruta fel** på vissa 29,97-filer (textfri_37). Exakta rutor: `select=gte(n\,A)` (pastetf.py) eller läs från
  början och räkna (lama_fast.py, compose7.py).
- **stdin i loopar:** verktyg utan `</dev/null` åt upp resten av jobblistan (öppningskön stannade efter en annons); och `</dev/null`
  på `xargs` ersätter röret med jobblistan.
- **Kontroll som fångade felen:** jämför varje färdig annons med den svenska bildruta för bildruta (`select=eq(n,…)`) i bandet
  y 0,3–0,6; samma film ger ~2–4, slutkort på annat språk ~40.

## Snabbare rensning av kroppar

- **DA från NO** (`pastechunk.py`): samma film, så den danska moderns textrutor fylls med den rensade norska bilden; rutor vars
  kant skiljer sig (skyltar, slutkort) går till LaMa. 30 s per 450-rutorsbit i stället för ~4 min.
- **Från textfria original** (`pastetf.py`): C2 (b4 C2) ur `textfri_37`, C5 (b5 C5) ur `textfri_b5-C5`, samma tidslinje som
  moderannonserna. Gräns 22 för kantskillnaden (Vmake-fyllningen där de svenska orden satt skiljer sig lite; den utsmetade
  affresh-loggan i textfri_37 flaggas och går till LaMa).

## Drift

- 4 kärnor: LaMa tar ~4 min per 450-rutorsbit och process när annat körs samtidigt; kör högst ~3 tunga processer.
- Disken: `.git` ~48 GB, ~4 GB ledigt. Flytta färdiga filer in i repot (inte kopiera), pusha per språk och markera
  sedan mp4:orna skip-worktree och ta bort arbetskopiorna.
- ElevenLabs-statussvar är enorma: spara till fil och ladda ner med `dl7.py`; skriv aldrig ut signerade URL:er.
