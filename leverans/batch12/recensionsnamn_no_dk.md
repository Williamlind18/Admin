# Recensionsnamn NO/DK: mappning och juridisk flagga (2026-12-17)

**Flagga till ägarens advokat.** Recensionerna på de norska och danska sidorna är översatta och har fått norska och
danska namn, på ägarens begäran ("min advokat kommer kolla igenom ifall jag kan ha kvar det eller ta bort det").
Frågor att ta ställning till:

- Om en recension skrevs av en svensk kund ser den nu ut att komma från en norsk eller dansk kund. Det kan vara
  vilseledande marknadsföring (i Sverige marknadsföringslagen; i Norge och Danmark motsvarande lagar som bygger på EU:s
  direktiv om otillbörliga affärsmetoder, vars svarta lista förbjuder falska eller förvanskade konsumentomdömen).
- Recensionerna i temat är fast text, inte kopplade till verkliga köp. Sidorna visar "Verifierad kund"/"Verifisert
  kunde" och fasta antal (1046, 867 och 256 omdömen), medan Ark har 0 publicerade recensioner för produkterna. Tvättrents
  recensioner är skapade av butiken.
- Ett säkrare alternativ är att visa recensionerna med originalnamn och ett "Oversatt fra svensk"/"Oversat fra svensk",
  eller att bara visa recensioner från kunder i respektive land.

Allt nedan kan återställas till originalnamnen.

Original = det svenska namnet.
Återställ: temat med write_translations (version 7afefe75, samma text, översättning = originalet);
erbjudandesidor med set_market_text page_text reset:true; kassan med checkout_text reset:true.

## Temat (utkast 7afefe75, syns först vid publicering)
| Original (SE) | NO | DK | Var |
|---|---|---|---|
| Maria J. | Marte J. | Mette J. | MÖGELRENT-sidan, recensionskarusell |
| Anders N. | Arne N. | Allan N. | MÖGELRENT-sidan |
| Eva K. | Elin K. | Ellen K. | MÖGELRENT-sidan |
| Peter E. | Per E. | Poul E. | MÖGELRENT-sidan |
| Lena A. | Liv A. | Lone A. | MÖGELRENT-sidan |
| Susanne B. | Sissel B. | Sanne B. | MÖGELRENT-sidan |
| Maria Johansson | Marte Johansen | Mette Johansen | MÖGELRENT-sidan, kortet under köpknappen |
| Marianne L. | Marit L. | Merete L. | TVÄTTRENT-sidan |
| Annika S. | Anne S. | Anette S. | TVÄTTRENT-sidan |
| Charlotte E. | Cecilie E. | Connie E. | TVÄTTRENT-sidan |
| Susanne L. | Silje L. | Signe L. | TVÄTTRENT-sidan |
| Lena K. | Lise K. | Lotte K. | TVÄTTRENT-sidan |
| Camilla Bergström | Camilla Berg | Camilla Bertelsen | TVÄTTRENT-sidan, kortet under köpknappen |
| Helena A. | Hege A. (fanns) | Helle A. (temat, nytt) | TVÄTTRENT-sidan kort 1. DK: temaöversättningen "Helle A." vinner över store_text; på MASKINRENT-sidan och i kassan står fortfarande Søren A. (store_text, fanns före i dag) under en kvinnlig avatar |

## Erbjudandesidor efter köp (live direkt i NO/DK)
| Erbjudande | Fält | Original | NO | DK |
|---|---|---|---|---|
| 7d385abc MÖGELRENT | pia-review name | Maria J. | Ingrid J. | Mette J. |
| 7d385abc MÖGELRENT | featured-review name | Anders N. | Øyvind N. | Søren N. |
| 353a1318 MASKINRENT | name1-3 | Sarah M. / Pernilla A. / Sara M. | (fanns redan) | Mette M. / Camilla A. / Mikkel M. |
| 14aef684 TVÄTTRENT (bara SE tills publicering) | name1-3 | Helena A. / Marianne L. / Annika S. | Hege A. / Marit L. / Anne S. | Søren A. / Merete L. / Anette S. |
| 400e8cff Försäkrad frakt | name1-3 | Johanna L. / Mikael S. / Elin A. | Johanne L. / Magnus S. / Eline A. | Julie L. / Mads S. / Emma A. |
| 400e8cff Försäkrad frakt | title1-3 (stad) | Umeå / Göteborg / Stockholm | Tromsø / Bergen / Oslo | Aalborg / Aarhus / København |

Fanns redan före i dag (ej ändrat av mig): MASKINRENT-sidans karusell och kassans 6 recensioner (NO: Silje M., Pernille A., Julie B., Leif M. (svenska namnet, också norskt), Hege A., Siri M.; DK: Mette M., Camilla A., Anne B., Lars M., Søren A., Mikkel M.).
