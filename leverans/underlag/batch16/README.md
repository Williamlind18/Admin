# Underlag för ny batch 16

- `manus_src/c1.txt` … `c5.txt`: källfilerna till manusen. En rad per replik, med bildhänvisningen efter `|`:
  `P12` = förälderns mening 12 (bilden som ligger där i den svenska filmen), `S tid längd text` = ett klipp ur
  ryggradsfilmen, `B källa@tid längd text` = ett klipp ur contentbanken, `OFFER` = erbjudandebilden.
- `senttimes.json`: start- och sluttid för varje mening i sex vinnares svenska filmer (b8.1 C2 video52, b4 C2 video22,
  video45, b3.1 C8, b5.1 C3 video43, b3 C3 video11), uträknade ur deras .srt-filer.
- `tools/gen_manus.py`: bygger `leverans/batch16/manus_b16_*.txt` och `bildmanus_b16_*.md` ur källfilerna och varnar när
  ett klipp ligger på flera ställen i samma annons. Kör: `python3 gen_manus.py ../manus_src/c*.txt`.
- `tools/refsheet.py`: ett kontrollark med en ruta för varje klipp som de nya raderna pekar på. Varnar för klipp som är
  för korta eller har text i bilden.
- `tools/sentshots.py`: skriver ut en vinnares manus mening för mening, med tiderna och klippen som ligger under.

Verktygen läser contentbanken (`../contentbank/`) och b-rollbiblioteket (`../broll/`). De behöver Python med PIL
(`/usr/bin/python3` i molnsessionen).
