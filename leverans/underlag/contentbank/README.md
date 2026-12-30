# Content-banken: alla klipp på GitHub, sorterade efter motiv

Byggd 2026-12-30 inför ny batch 16, efter användarens önskemål: gå igenom varje klipp i alla videor på GitHub och sortera
dem, så att b-rollen alltid visar det manuset säger.

Banken bygger på b-rollbiblioteket i `leverans/underlag/broll/` (alla releaser och alla textfria filer, en rad per
klipp). Här har varje klipp dessutom fått ett motiv, en längd, besked om text i bilden och en pekare till en ren kopia.

## Innehåll

| | |
|---|---|
| Källfilmer | 133 (releaserna video1–video81, `maskinrent2`, 50 textfria filer, 7 Higgsfield-klipp) |
| Klipp | 13 282 |
| Unika klipp | 8 396 (samma film finns ofta i flera filer) |
| Går att klippa utan text i bilden | 6 628 direkt, 2 295 till via en textfri kopia |
| Motiv | 91, i tio grupper |

## Filer

| Fil | Vad |
|---|---|
| `KATALOG.md` | Katalogen: varje motiv med antal klipp, hur många som är rena och långa nog, och länkar till bilderna. Sist en lista över **luckor**, motiv där äkta klipp saknas |
| `motiv/<motiv>_N.jpg` | Ett klipp per ruta, rena klipp först, sedan längst först. Grön ram = rent, röd ram = text i bilden. Under rutan: källa, starttid, längd |
| `STORYBOARD.md` | Varje källfilm i klippordning (tid och motiv). Används för att hitta sammanhängande demonstrationer att skriva manus mot |
| `kallor.tsv` | En rad per källfilm: bildformat, längd, antal klipp, medianklipp, om filmen har inbrända textremsor |
| `bank.jsonl` | Hela banken, en rad per klipp (fälten står överst i `tools/build_bank.py`) |
| `find.py` | Sök i banken (se nedan) |
| `tools/` | Verktygen som bygger banken |
| `work/` | Märkningen: `labels_pass1.txt` och `labels_pass2.txt`, plus `leaders.json` |

## Så hittar man ett klipp

```
python3 find.py --motiv slang_smutsvatten,smutsvatten_karl --min 2.5 --ren -k 40 --out /tmp/x.jpg
python3 find.py --q "hand pulls back the rubber door seal, black mold" --motiv gummilist_smuts --min 1.5 --out /tmp/x.jpg
python3 find.py --src textfri_30_video52          # en hel film i klippordning
```

- `--motiv` tar motivnycklar ur `KATALOG.md`, `--grupp` en hel grupp (A–J).
- `--min` är kortaste klipplängd i sekunder. `--ren` visar bara klipp som går att klippa utan text i bilden.
- `--q` rangordnar träffarna efter en beskrivning på engelska.
- Listan visar källa, tid, längd och om klippet är rent. Står det `kopia: fil@tid` ska klippet tas ur den filen.
- **Titta alltid på bilden innan ett klipp används.** Motivet är en etikett. Bilden avgör.

## Regler när klipp väljs (användaren, 2026-12-30)

1. Klippet ska visa det repliken säger. Finns inget sådant klipp i banken görs ett nytt (Higgsfield), men äkta
   material går först.
2. Inget klipp kortare än 1,5 s i bild. Kortare bara inne i en sammanhängande rörelse ur samma scen.
3. Öppningsklippet i en annons är 2,5–4 s.
4. Reglerna i skillen `broll-selection` gäller som förut (inget klipp två gånger, sök i hela materialet).

## Motivgrupperna

| Grupp | Innehåll |
|---|---|
| A | Smutsen ut ur maskinen: filter som spolas, slangar med smutsvatten, hinkar, hårtussar. Öppningsbilderna hämtas här |
| B | Inuti och bakom maskinen: panelen av, yttertrumman, trumkors, gummilisten, facket |
| C | Maskinen utifrån och i drift: tabletten läggs i, skum, vred, luckan, tvättomater |
| D | Tvätten: någon luktar på tvätten (nöjd eller grimas), tvätt i och ur, handdukar, filtar, hud |
| E | Husdjur |
| F | Människor: reparatören, kunder, telefon, socialt, barn |
| G | Butik, medel och huskurer |
| H | Mekanism, animation och vetenskap |
| I | Produkt och erbjudande |
| J | Hem och övrigt |

## Så gjordes märkningen

1. Bilder som liknar varandra slogs ihop till 5 080 grupper med en ledarbild var (`tools/review_sheets.py`).
2. Alla 5 080 ledarbilder granskades med egna ögon på 21 kontrollblad och fick ett motiv
   (`work/labels_pass1.txt`). `+t` efter motivet betyder text eller grafik inbränd i bilden.
3. Tre motiv som manusen ofta nämner granskades en gång till i större format (`work/labels_pass2.txt`): rent bakom
   trumman, skåp fulla av medel, och om den som luktar på tvätten är nöjd eller grimaserar.
4. `tools/build_bank.py` för över motivet till alla klipp, mäter textremsor per film, hittar samma film i flera filer
   och pekar ut den rena kopian.

Märkningen är grov i vardagsmotiven (människor vid maskiner, trummor) och noggrann i det som bär annonserna:
smutsen, isärplockningen, gummilisten, medlen och reaktionerna.

## Nya filmer

1. Lägg filmen i `../broll/sources.tsv` och kör `python3 ../broll/build_library.py --only NAMN`.
2. Kör `python3 tools/review_sheets.py`. Nya bilder som liknar en gammal ledare ärver dess motiv. Resten ritas på nya
   kontrollblad i `work/review/` med löpnummer.
3. Skriv motiven sist i `work/labels_pass1.txt` (`första-sista motiv` eller `nummer motiv`).
4. Kör `python3 tools/build_bank.py`.

Kräver `transformers`, `torch`, `scikit-learn`, `scipy` och `Pillow`. Kör med `/usr/bin/python3` i molnsessionerna.

## Kända begränsningar

- En film med inbrända textremsor räknas som text i varje klipp. Klipp därifrån behöver en textfri kopia, en rensning
  eller en beskärning.
- Dubbletter hittas på bildlikhet. Samma klipp med och utan textremsa kan ibland stå som två unika klipp.
- `video47` (keynoten) är inte med.
- Kontrollen av text och dubbletter vid rendering (`scan15.py`, `xdup.py` i `leverans/underlag/batch15/tools/`) behövs
  fortfarande. Banken ersätter den inte.
