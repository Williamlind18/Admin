# Register: batch 11, koncept och landningssida

Facit för vilket koncept som hör till vilken sida (enligt `landningssidor_b11_brief.md`, avsnitt 2). Uppdateras varje
gång en sida skapas eller byter status. Adresserna ändras aldrig.

| Koncept | Annonser (Ads Manager) | Adress | Märkning | Sid-id | Status |
|---|---|---|---|---|---|
| C1 30-gradersfällan | ny batch 11 – C1 H1, H2, H3 | `norrtvatt.se/pages/tvatta-pa-30-grader` | `b11-c1` | Ark-utkasttema 89fffd9e, `pages/pages/tvatta-pa-30-grader.html` | publicerad |
| C2 Maskinen som följde med huset | ny batch 11 – C2 H1, H2, H3 | `norrtvatt.se/pages/maskinen-som-foljde-med-huset` | `b11-c2` | Ark-utkasttema 89fffd9e, `pages/pages/maskinen-som-foljde-med-huset.html` | publicerad |
| C3 Sköljmedelsfällan | ny batch 11 – C3 H1, H2, H3 | `norrtvatt.se/pages/skoljmedel-och-sur-tvatt` | `b11-c3` | Ark-utkasttema 89fffd9e, `pages/pages/skoljmedel-och-sur-tvatt.html` | publicerad |
| C4 Barnens kläder | ny batch 11 – C4 H1, H2, H3 | `norrtvatt.se/pages/barnens-tvatt` | `b11-c4` | Ark-utkasttema 89fffd9e, `pages/pages/barnens-tvatt.html` | publicerad |
| C5 Skeptikern | ny batch 11 – C5 H1, H2, H3 | `norrtvatt.se/pages/fungerar-maskinrent` | `b11-c5` | Ark-utkasttema 89fffd9e, `pages/pages/fungerar-maskinrent.html` | publicerad |

Husdjursannonserna (alla annonser utanför batch 11) länkar som förut till `norrtvatt.se/pages/darfor-luktar-tvatten`.

Status: *inte skapad*, *utkast*, *förhandsvisad*, *godkänd av ägaren*, *publicerad*.

## Så är sidorna byggda

- Norrtvätt är en klonad butik i Ark. En egen sida är en fil i temat: `pages/pages/<adress>.html` plus
  `templates/pages/<adress>.json` (`base` = `/pages/darfor-luktar-tvatten`, `title` = sidtiteln + " – NORRTVÄTT", som på den nuvarande sidan). Det finns inget
  Shopify-sid-id.
- Alla fem sidorna ligger i samma utkasttema (89fffd9e, senaste commit d9f3c640, 2026-12-10). Ägaren beslutade 2026-12-10 att
  alla fem byggs nu och publiceras samtidigt när alla är godkända. Publicering av ett utkasttema ersätter det skarpa
  temat på alla marknader, så kontrollera före publicering att det skarpa temat inte har ändrats sedan utkastet
  skapades (2026-12-10 13:36).
- Varje sida är märkt: en kommentar `<!-- BATCH 11 · Cx … -->` först i sidans innehåll och `data-koncept="b11-cx"` på
  `.ntlp`.
- Sidorna visas bara på den svenska marknaden (ägarens beslut för C1, samma på alla fem): ett skript i `.ntlp` skickar
  besökare med annat språk än svenska till startsidan.
- Inga sidor ligger i menyn och inga omdirigeringar är skapade.

## Historik

- 2026-12-10: C1 byggd efter den första C1-briefen och förhandsvisad (ägaren: "nästan helt bra"; rättat till bara
  svenska och bara svenska marknaden).
- 2026-12-10: Ny brief (`landningssidor_b11_brief.md`). C1 jämförd: texten stämde ordagrant. Märkning tillagd och block
  5b/5c delade i två stycken. C2–C5 byggda i samma utkast.
- 2026-12-10: Efter oberoende granskning (commit f904251c): recension 2 (Pernilla A.) och 4 (Jessica B.) i full text som
  i butiken på alla fem sidor (den nuvarande sidan har dem förkortade), sidtiteln får " – NORRTVÄTT" som den nuvarande
  sidan, rubriken i C5:s citatruta i fetstil.
- 2026-12-10: Ägaren godkände alla fem sidorna. I samma utkast bytte rean namn från "DECEMBER REA" till "JULREA🎅"
  (commit e621acb2): rubrikraden, paketrubrikerna på alla produktsidor (även Mögelrent och Tvättrent), etiketten och
  sticky-raden på landningssidorna. Norska: "JULESALG🎅" / "JULESALGET🎅 AVSLUTTES OM"; danska: "JULEUDSALG🎅" /
  "JULEUDSALGET🎅 SLUTTER OM". Granskningen mot det skarpa temat (filer, HTML, utseende, länkar, annonsadresser,
  Meta-pixel) visade inga andra skillnader än rean och de nya sidorna. Utkastet är schemalagt att publiceras
  2026-12-11 00:10 (Europe/Stockholm).
- 2026-12-10: Ägaren bad om en sista ändring i samma utkast (commit d9f3c640): garantitexten på startsidan slutar nu
  "så får du pengarna tillbaka." (borttaget: "utan att skicka tillbaka något"), på mobil och dator. Norska: "så får du
  pengene tilbake.", danska: "så får du pengene tilbage.". Görs med sektionen `start-guar-text` i `templates/index.json`,
  som garantitexten på Tvättrent-sidan.
- 2026-12-11 00:10: Utkastet publicerades enligt schemat och är nu det skarpa temat. Kontroll 00:20: alla fem sidorna svarar
  200 med rätt titel på norrtvatt.se, JULREA🎅 / JULESALGET🎅 / JULEUDSALGET🎅 visas på alla tre domäner, garantitexten
  är kortad i alla marknader och annonsadresserna (med `ad_id` och `pb=0`) fungerar.
