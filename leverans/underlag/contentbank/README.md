# Content-banken: alla klipp på GitHub, sorterade efter motiv

Byggd 2026-12-30 inför ny batch 16, efter användarens önskemål: gå igenom varje klipp i alla videor på GitHub och sortera
dem, så att b-rollen alltid visar det manuset säger.

Banken bygger på b-rollbiblioteket i `leverans/underlag/broll/` (alla releaser och alla textfria filer, en rad per
klipp). Här har varje klipp dessutom fått ett motiv, en längd, besked om text i bilden och en pekare till en ren kopia.

## Innehåll

| | |
|---|---|
| Källfilmer | 155 (releaserna video1–video81 och `maskinrent2`, 70 textfria filer, 7 Higgsfield-klipp, WhatsApp-videon i repots rot) |
| Klipp | 15 863 |
| Unika klipp | 8 707 (samma film finns ofta i flera filer) |
| Går att klippa utan text i bilden | 8 759 direkt, 3 158 till via en textfri kopia |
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

1. Bilder som liknar varandra slogs ihop till 5 158 grupper med en ledarbild var (`tools/review_sheets.py`).
2. Alla 5 158 ledarbilder granskades med egna ögon på 22 kontrollblad och fick ett motiv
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

## Kontroll mot allt som finns på GitHub (2026-12-30)

Användaren bad om en kontroll av att allt material som någonsin laddats upp för Maskinrent finns i banken. Jämfört:
alla 85 releaser (även utkast) och alla videofiler i repots 17 grenar (562 unika filer).

**Saknades och är nu inlagt (17 källor, 1 753 klipp):**

- Fjorton textfria filer som gjorts i andra grenar (`textfri_45`–`textfri_58`: video57, 60, 62, 65-teknikern, 69, 71, 72,
  73, 76, 77, 78, 79, 80, 81). Filmerna fanns i banken, men bara med inbränd text. Filerna ligger nu också i
  `../textfri/`.
- `video65_kor_denna`: under taggen video65 ligger två olika filmer. Den publicerade (6:04) fanns i banken. Den andra,
  `kor.denna.mp4` i ett utkast (3:45, teknikern på uppfarten), fanns inte.
- `whatsapp_2026-09-28`: en video i repots rot (1:57, underlag till Maskinrent 1).
- `textfri_59_video28_142s`: en rensad bit ur video28 från batch 15 som bara låg i arbetsytan.

**Finns i banken under ett annat namn:** video44 = video24, video58 = video37, video66 = video57, video69 = video56 (samma
fil i två releaser), och video70, som är samma film som `textfri_31_video70`.

**Med flit inte i banken:**

- De färdiga annonserna (svenska, norska, danska, tyska, nederländska, spanska; cirka 500 filer). De är klippta ur
  samma film som redan finns här och har undertexter i bild.
- Releasen `slingshot` och `leverans/slingshot/` (en annan produkt), `video47` (keynoten) och `lipsync_test/` (två
  testklipp ur video46).
- Bilder (produktbilder, erbjudandebilder, loggan). Banken är till för rörlig bild.

**Finns i banken men bara med inbränd engelsk text** (ingen textfri version finns ännu): video65 (den publicerade,
6:04), video26 (5:29), video24 (3:43), video38 (3:28) och video42 (3:03). En del av deras klipp finns rena i andra filmer;
resten går att använda först när filmen har rensats.

## Kända begränsningar

- En film med inbrända textremsor räknas som text i varje klipp. Klipp därifrån behöver en textfri kopia, en rensning
  eller en beskärning.
- Dubbletter hittas på bildlikhet. Samma klipp med och utan textremsa kan ibland stå som två unika klipp.
- `video47` (keynoten) är inte med.
- Kontrollen av text och dubbletter vid rendering (`scan15.py`, `xdup.py` i `leverans/underlag/batch15/tools/`) behövs
  fortfarande. Banken ersätter den inte.
- **Klippens starttid kan ligga upp till 0,3 s före det verkliga klippet i källan** (hittat i ny batch 16, 2026-12-30).
  Ett klipp som börjar på bankens starttid kan därför börja med 1–8 bildrutor ur klippet före, eller på en svart eller
  vit ton. Kör `leverans/underlag/batch16/tools16/edgescan4.py` på klipplistan före rendering och flytta startpunkten
  där det behövs (`fixedge.py`). Sluttiderna har inte visat samma fel.

## Tillagt 2026-12-30 (ny batch 16)

Fem filmer som bara fanns med inbränd text har fått textfria kopior: `textfri_60_video38`, `textfri_61_video65_cooper`,
`textfri_62_video26`, `textfri_63_video24` och `textfri_64_video42` (828 klipp, 735 av dem rena). Metoden står i
`../textfri/README.md`. Åtta klipp som visade sig ha text, vattenstämpel eller klistermärken i bilden vid granskningen av
batch 16 är märkta som text i `work/labels_pass2.txt` och väljs inte längre som rena.

