# De sju vinnarna utan svenska captions

De svenska vinnarleveranserna med captionsen borttagna (Vmake `SKM0002`), ingen ljudspår, samma tidslinje och bildfrekvens
som den svenska leveransen. Källorna och leveranserna står i CLAUDE.md ("The seven Swedish winners").

## Omrensning i batch 14 (2026-12-23)

Vmake lämnade suddiga fläckar där de svenska captionsen låg, och i b4 C2 fanns dessutom ett suddigt band där de
engelska Uproot-captionsen hade suddats bort redan i den svenska annonsen. De bildrutor som ny batch 14 använder
(`leverans/underlag/batch14/`, plus en halv sekund på var sida) är omrensade med LaMa:

| Fil | Mask | Omrensade bildrutor |
|---|---|---|
| `textfri_b4-C2.mp4` | skillnaden mot Uproots original (release `video22`, bildruta för bildruta via `align_frames.py`) i bandet y 0,58–0,86 (`diff_masks.py`), och i hookbandet y 0,04–0,50 under de första 6,6 s | 5 797 + 206 |
| `textfri_b1-C3.mp4` | där Vmake ändrade den svenska leveransen, y 0,66–0,84 (`remnant_masks.py --anytext`) | 2 611 |
| `textfri_b3-C3.mp4` | samma, y 0,66–0,84 | 2 012 |
| `textfri_b5-C2.mp4` | samma, y 0,57–0,74 | 1 219 |
| `textfri_b5.1-C3.mp4` | samma, y 0,56–0,73 | 1 512 |
| `textfri_b5-C5.mp4` | samma, y 0,66–0,84 | 403 |

Verktygen ligger i `leverans/underlag/batch14/tools/`. Övriga bildrutor är oförändrade (omkodade till samma bithastighet).
`textfri_b3.1-C8.mp4` är inte omrensad. Den suddiga rutan på Uproot-kartongen i b1 C3 (~278 s) fanns redan i den
svenska annonsen och är kvar.

**För nästa användning:** bildrutor utanför batch 14:s klipp kan fortfarande ha fläckarna. Kör samma två steg på de
klipp du väljer (`remnant_masks.py` mot den svenska leveransen, eller `align_frames.py` + `diff_masks.py` mot
originalreleasen när den svenska annonsen redan var suddad) och sedan `lama_fast_l.py`.
