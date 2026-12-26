# Nordvask NO batch 6

De 15 nästa svenska Norrtvätt-annonserna i Meta-ordning som saknade norsk version, gjorda på norska (2026-12-26):
b4.1 C9 och b5 C1 (missades i batch 3), b8.1 C1–C5 (video50, 52, 51, 58, 57), b9 C1–C5 (video60, 63, 61, 64, 62) och
b9.1 C1–C3 (video59, 67, 65). Samma film, innehåll, erbjudande och struktur som de svenska; bara språk, varumärke
(Maskinren fra Nordvask), valuta och skyltar är bytta. Nästa batch är NO/DK batch 7 (b9.1 C5, b10 C1 H1 …).

Röster (ElevenLabs `eleven_v4`, språkkod `no`): man "Norsk äldre man 55-60 år" `iWsqLB1KXhKYZqry79ma`, kvinna "medelålders kvinna - NO" `wmWNq8zv8Au6slnVf0MZ`.

Varje annons har en `.mp4`, en `.srt` med samma namn och ett manus i `manus/` (varje mening med den svenska under, och
annonsens rad från flödesspärren).

| Fil | Svensk annons (Meta) | Film | Svensk fil | Längd | Röst | Flödesspärr (`check_vo_flow.py`) |
|---|---|---|---|---|---|---|
| `Nordvask NO batch 6 - C1.mp4` | b4.1 C9 | Maskinrent 7, tvättomaten (video27) | `leverans/norrtvatt_maskinrent7_tvattomat_sv.mp4` @ `claude/ecstatic-thompson-it7k4c` | 5:09.2 | kvinna | OK, max avvikelse 0.43 s |
| `Nordvask NO batch 6 - C2.mp4` | b5 C1 | Maskinrent 8, tvättknep (video35) | `leverans/norrtvatt_maskinrent8_tvattknep_sv.mp4` @ `claude/ecstatic-thompson-it7k4c` | 1:43.8 | kvinna | OK, max avvikelse 0.19 s |
| `Nordvask NO batch 6 - C3.mp4` | b8.1 C1 | video50 (Uproot 1:1) | `leverans/uproot_sv/Maskinrent video50 sv.mp4` @ `claude/funny-rubin-truuco` | 1:58.4 | kvinna | OK, max avvikelse 0.48 s |
| `Nordvask NO batch 6 - C4.mp4` | b8.1 C2 | video52, teknikern Danny | `leverans/norrtvatt_video52_danny_tekniker_sv.mp4` @ `claude/focused-hamilton-930j6d` | 4:43.1 | man | OK, max avvikelse 0.45 s |
| `Nordvask NO batch 6 - C5.mp4` | b8.1 C3 | video51 (biofilmen) | `leverans/norrtvatt_video51_sv.mp4` @ `claude/quirky-mayer-tsglxb` | 4:05.7 | man | OK, max avvikelse 0.37 s |
| `Nordvask NO batch 6 - C6.mp4` | b8.1 C4 | video58 (mannen som lagade maskiner) | `leverans/norrtvatt_maskinrent_video58_sv.mp4` @ `claude/inspiring-feynman-uo7z24` | 6:51.1 | kvinna | OK, max avvikelse 0.44 s |
| `Nordvask NO batch 6 - C7.mp4` | b8.1 C5 | video57, Danny slutade | `leverans/norrtvatt_video57_danny_slutade_sv.mp4` @ `claude/ecstatic-thompson-it7k4c` | 7:12.6 | man | OK, max avvikelse 0.49 s |
| `Nordvask NO batch 6 - C8.mp4` | b9 C1 | video60 | `leverans/norrtvatt_maskinrent_video60_sv.mp4` @ `claude/inspiring-feynman-uo7z24` | 4:56.7 | man | OK, max avvikelse 0.44 s |
| `Nordvask NO batch 6 - C9.mp4` | b9 C2 | video63, tre knep | `leverans/norrtvatt_video63_tre_knep_sv.mp4` @ `claude/ecstatic-thompson-it7k4c` | 1:00.8 | kvinna | OK, max avvikelse 0.32 s |
| `Nordvask NO batch 6 - C10.mp4` | b9 C3 | video61, tre medel | `leverans/norrtvatt_video61_tre_medel_sv.mp4` @ `claude/focused-hamilton-930j6d` | 0:51.2 | man | OK, max avvikelse 0.25 s |
| `Nordvask NO batch 6 - C11.mp4` | b9 C4 | video64 | `leverans/norrtvatt_video64_sv.mp4` @ `claude/quirky-mayer-tsglxb` | 1:28.8 | kvinna | OK, max avvikelse 0.36 s |
| `Nordvask NO batch 6 - C12.mp4` | b9 C5 | video62, teknikern skrapar (text i bild) | `leverans/norrtvatt_video62_tekniker_sv.mp4` @ `claude/zealous-dijkstra-nzvyw0` | 1:03.5 | kvinna | OK, max avvikelse 0.00 s |
| `Nordvask NO batch 6 - C13.mp4` | b9.1 C1 | video59 (Uproot 1:1) | `leverans/uproot_sv/Maskinrent video59 sv.mp4` @ `claude/funny-rubin-truuco` | 4:26.4 | man | OK, max avvikelse 0.45 s |
| `Nordvask NO batch 6 - C14.mp4` | b9.1 C2 | video67 | `leverans/norrtvatt_video67_sv.mp4` @ `claude/quirky-mayer-tsglxb` | 0:29.6 | kvinna | OK, max avvikelse 0.34 s |
| `Nordvask NO batch 6 - C15.mp4` | b9.1 C3 | video65 (Maskinrent video65) | `leverans/norrtvatt_maskinrent_video65_sv.mp4` @ `claude/inspiring-feynman-uo7z24` | 3:45.2 | man | OK, max avvikelse 0.49 s |

## Så gjordes de

- **Rösten flyter och är tajmad mot den svenska videon** (regeln från 2026-12-20): varje översatt stycke skrevs till
  samma längd som det svenska, lästes i en tagning per stycke och lades på de svenska meningarnas starttider med
  pauser som i den svenska. Alla 30 versioner klarar `check_vo_flow.py` (överlapp 0, utanför bild 0, långa pauser 0,
  temposprång 0); raden för varje annons står i tabellen och i manuset.
- **Bild.** De svenska leveranserna eller de textfria originalen, rensade från svensk text med LaMa. Varje svensk skylt
  är ersatt på plats med samma stil och rörelse: rubriker och etiketter (ALFA-AMYLASE, PROTEASE, LIPASE …),
  vita rutor, klistermärket i video62, Facebook-inläggen och kommentarerna i b4.1 C9 (följda i bilden med ECC,
  överstrykningarna i samma takt som i den svenska), NASA-artikelns rubrik, erbjudandekorten och alla slutkort
  (Nordvask-kartong, NORDVASK-ordmärke). Sverigekartan i video58 är kvar utan etiketten "Sverige" (manuset säger
  "et lite selskap"/"et lille firma").
- **Kort och skyltar.** Nordvask-kort och skyltar på norska (KJØP 2 FÅ 2 PÅ KJØPET, FRI FRAKT, 30 DAGERS PENGENE TILBAKE, KJØP NÅ). Ingen domän på de norska slutkorten (ingen norsk domän är känd).
- **Musik.** Samma musik som de svenska, synkad mot det svenska ljudet, samma röst/musik-förhållande och ljudnivå.
- **Text.** 1–3 ord i Montserrat ExtraBold på de svenska annonsernas höjd (vita piller i Uproot-annonserna video50 och
  video59). Där den svenska annonsen visar texten som en ruta (hooken i video58 och video64) visas inga ordtexter.

Verktyg och lärdomar: `leverans/underlag/nodk_batch6/`. Textfria kopior: `leverans/underlag/textfri/` (se README där).
