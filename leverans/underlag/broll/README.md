# B-rollbanken: allt filmmaterial, sökbart med text

Byggd 2026-12-11 efter användarens önskemål: använd hela materialet på GitHub, så att varje egen video får nya
b-rolls och visar det manuset säger. Reglerna står i skillen `.claude/skills/broll-selection/`.

Innehåll (klart 2026-12-11): 94 källor, 9 495 scener, 10 595 sökbara bilder, cirka 5,1 timmar film.
Påfyllt 2026-12-26 med de tolv releaser som saknades (video68 och video71–video81; video69 är samma film som video56):
107 källor och 11 931 sökbara bilder.

Påfyllt 2026-12-30 med de 27 textfria filerna som saknades (`textfri_17`–`textfri_44`): 134 källor och 14 460 sökbara bilder.
**Motiv, klipplängd, textfria kopior och en sorterad katalog finns i `../contentbank/`** (content-banken). Sök där i första hand.

| Fil | Vad |
|---|---|
| `sources.tsv` | Alla källor: GitHub-releaserna (video1–video67, maskinrent2; dubbletterna video44, video58, video66 hoppas över), de textfria vinnarna, de textfria svenska annonserna och Higgsfield-klippen |
| `index.jsonl` | En rad per scen (långa scener var 3:e sekund): källa, scenens start och slut, bildens tid, ruta i kontaktkartan |
| `emb.npy` | CLIP-vektorer (ViT-B/32, float16), samma ordning som `index.jsonl` |
| `sheets/<källa>.jpg` | En ruta per rad, 144x256, 16 per rad i bilden |
| `build_library.py` | Bygger och fyller på banken (`--only NAMN` för nya källor) |
| `search.py` | Sök: `python3 search.py "two drain hoses side by side, dirty brown water" -k 24 --out träffar.jpg` |

- Sök på engelska med en kort, konkret beskrivning av bilden. CLIP hittar kandidater; välj själv på resultatbilden.
- Klipp hellre ur den textfria versionen av en källa än ur releasen, som ofta har engelska textremsor och skyltar.
- Kräver `transformers` (CLIP från Hugging Face). Installera inte `open_clip`: dess torchvision passar inte torch här.
