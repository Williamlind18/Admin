R = '/home/user/Admin/leverans'
ROWS = [
 ('b7 C2 H3', 'ny batch 7 – C2 (I1 av b5 C5), problemet först', 'leverans/batch7/C2_I1-b5C5_problemet-forst/nb7_C2_H3_I1-b5C5_sv.mp4', '0:52.4', 'w'),
 ('b7 C3 H1', 'ny batch 7 – C3 (I1 av b5.1 C3), nya hooks', 'leverans/batch7/C3_I1-b5.1C3_nya-hooks/nb7_C3_H1_I1-b5.1C3_sv.mp4', '3:51.7', 'w3'),
 ('b7 C3 H2', 'ny batch 7 – C3 (I1 av b5.1 C3)', 'leverans/batch7/C3_I1-b5.1C3_nya-hooks/nb7_C3_H2_I1-b5.1C3_sv.mp4', '3:50.2', 'w3'),
 ('b7 C3 H3', 'ny batch 7 – C3 (I1 av b5.1 C3)', 'leverans/batch7/C3_I1-b5.1C3_nya-hooks/nb7_C3_H3_I1-b5.1C3_sv.mp4', '3:50.4', 'w3'),
 ('b7 C4 H1', 'ny batch 7 – C4 (I3 av b4 C2), kort version', 'leverans/batch7/C4_I3-b4C2_kort/nb7_C4_H1_I3-b4C2_sv.mp4', '1:14.4', 'm'),
 ('b7 C4 H2', 'ny batch 7 – C4 (I3 av b4 C2)', 'leverans/batch7/C4_I3-b4C2_kort/nb7_C4_H2_I3-b4C2_sv.mp4', '1:12.2', 'm'),
 ('b7 C4 H3', 'ny batch 7 – C4 (I3 av b4 C2)', 'leverans/batch7/C4_I3-b4C2_kort/nb7_C4_H3_I3-b4C2_sv.mp4', '1:10.5', 'm'),
 ('b7 C5 H1', 'ny batch 7 – C5 (I2 av b5 C2), kort version', 'leverans/batch7/C5_I2-b5C2_kort/nb7_C5_H1_I2-b5C2_sv.mp4', '1:13.3', 'm'),
 ('b7 C5 H2', 'ny batch 7 – C5 (I2 av b5 C2)', 'leverans/batch7/C5_I2-b5C2_kort/nb7_C5_H2_I2-b5C2_sv.mp4', '1:15.4', 'm'),
 ('b7 C5 H3', 'ny batch 7 – C5 (I2 av b5 C2)', 'leverans/batch7/C5_I2-b5C2_kort/nb7_C5_H3_I2-b5C2_sv.mp4', '1:15.7', 'm'),
 ('b8 C1', 'ny batch 8 – C1, video55 (teknikern Sarah)', 'leverans/norrtvatt_video55_tekniker_sarah_sv.mp4` @ `claude/ecstatic-thompson-it7k4c', '4:35.9', 'm'),
 ('b8 C2', 'ny batch 8 – C2, video48 (Uproot 1:1)', 'leverans/uproot_sv/Maskinrent video48 sv.mp4', '0:49.1', 'w3'),
 ('b8 C3', 'ny batch 8 – C3, video53 (tre skäl)', 'leverans/norrtvatt_maskinrent_video53_sv.mp4` @ `claude/inspiring-feynman-uo7z24', '1:39.2', 'w3'),
 ('b8 C4', 'ny batch 8 – C4, video54 (jämförelsen)', 'leverans/norrtvatt_video54_jamforelse_sv.mp4` @ `claude/zealous-dijkstra-nzvyw0', '1:24.1', 'w3'),
 ('b8 C5', 'ny batch 8 – C5, video49 (Uproot 1:1)', 'leverans/uproot_sv/Maskinrent video49 sv.mp4', '1:47.8', 'w3'),
]
TXT = dict(
 no=dict(title='Nordvask NO batch 5', lang='norska', code='no', dir='norge_batch5',
         voices='man "Norsk äldre man 55-60 år" `iWsqLB1KXhKYZqry79ma`, kvinna "medelålders kvinna - NO" `wmWNq8zv8Au6slnVf0MZ`',
         vo=dict(m='man', w='kvinna', w3='kvinna'),
         cards='Nordvask-kort och skyltar på norska (KJØP 2 FÅ 2, FRI FRAKT, 30 DAGERS PENGENE TILBAKE, KJØP NÅ). Ingen domän på de norska slutkorten (ingen norsk domän är känd); där den svenska annonsen visar norrtvatt.se är raden borttagen.'),
 da=dict(title='Nordvask DK batch 5', lang='danska', code='da', dir='danmark_batch5',
         voices='man "dansk man 40-50 år" `Fc1E2eP0cRA7NC70Jdgt`, kvinna 40-50 år "dansk kvinna 40-50 år" `B1bvPObPV34zuzdnfbgb` (b7 C2), kvinna 30-40 år `V0yHo4Uc035mmE6kOCLc` (b7 C3 och b8 C2-C5)',
         vo=dict(m='man', w='kvinna 40-50', w3='kvinna 30-40'),
         cards='Nordvask-kort och skyltar på danska (KØB 2 FÅ 2, FRI FRAGT, 30 DAGES PENGENE TILBAGE, KØB NU) och shopnordvask.dk där den svenska annonsen visar norrtvatt.se. Den danska förpackningen är den norska (Nordvask Maskinren), som i tidigare danska batcher.'))
for L, t in TXT.items():
    o = [f'# {t["title"]}', '',
         f'De 15 nästa svenska Norrtvätt-annonserna i uppladdningsordning (Meta) som saknade norsk och dansk version, gjorda på {t["lang"]}',
         '(2026-12-18): b7 C2 H3, b7 C3 H1–H3, b7 C4 H1–H3, b7 C5 H1–H3 och ny batch 8 C1–C5 (video55, video48, video53, video54, video49).',
         'Samma film, innehåll, erbjudande och struktur som de svenska; bara språk, varumärke (Nordvask Maskinren), valuta och kort är bytta.',
         'Nästa batch börjar med ny batch 8.1 (video50, 52, 51, 58, 57).', '',
         f'Röster (ElevenLabs `eleven_v4`, språkkod `{t["code"]}`): {t["voices"]}.', '',
         'Varje annons har en `.mp4`, en `.srt` med samma namn och ett manus i `manus/` (varje mening med den svenska under).', '',
         '| Fil | Svensk annons (Meta) | Koncept | Svensk fil (@ `claude/funny-rubin-truuco` om inget annat står) | Längd | Röst |', '|---|---|---|---|---|---|']
    for i, (meta, kon, src, ln, v) in enumerate(ROWS, 1):
        o.append(f'| `{t["title"]} - C{i}.mp4` | {meta} | {kon} | `{src}` | {ln} | {t["vo"][v]} |')
    o += ['', '## Så gjordes de', '',
          '- **Manus.** 1:1 med de svenska meningarna i .srt-filen; kropparna i b7 C3–C5 följer de godkända NO/DK-versionerna av',
          '  b5.1 C3, b4 C2 och b5 C2, bara hookarna och de nya raderna är nya. Inga ElevenLabs-taggar.',
          '- **Röst.** En tagning per stycke om 6–8 meningar, alla hooks för ett koncept i första tagningen; tagningarna delades i',
          '  meningar med ElevenLabs egna ordtider och lades på de svenska meningarnas starttider.',
          '- **Bild, b7 (C1–C10).** Byggd bildruta för bildruta ur rena källor mot den svenska annonsen: b7 C2 ur `textfri_b5-C5`,',
          '  b7 C3 ur `textfri_b5.1-C3` (slutkortet utbytt), b7 C4 ur `textfri_b4-C2` plus 22 LaMa-rensade rutor ur `video22` (där',
          '  den textfria versionen har en utsmetad logga), b7 C5 ur `textfri_b5-C2`. I b7 C5 är Maskinrent-kartongerna i',
          '  produktbilderna utbytta mot Nordvask-kartongen ruta för ruta (mallmatchning, den bakre kartongen i tvåpacket med',
          '  SIFT-homografi), och FÖRE/EFTER-skyltarna är ersatta.',
          '- **Bild, b8 (C11–C15).** De svenska leveranserna rensade från svensk text med LaMa (textmaskerna följer de svenska',
          '  textremsorna, pillren och märkena ruta för ruta); därefter är varje svensk skylt ersatt på plats med samma stil och',
          '  rörelse: enzymkorten och skälkorten i video53, de turkosa raderna och etiketterna i video54, märkena och',
          '  erbjudandeanimationen i video49, bannern i video48 och alla slutkort (Nordvask-kartong, NORDVASK-ordmärke). Textfria',
          '  kopior: `leverans/underlag/textfri/textfri_21_video55` … `textfri_25_video49`.',
          f'- **Kort och skyltar.** {t["cards"]}',
          '- **Musik.** Samma musik som de svenska, synkad mot det svenska ljudet, samma röst/musik-förhållande och ljudnivå (cirka −15 LUFS).',
          '- **Text.** 1–3 ord i Montserrat ExtraBold på de svenska annonsernas höjd; i video48 och video49 vita piller som i de',
          '  svenska (på samma höjd som de svenska pillren vid varje tidpunkt).', '',
          'Verktyg och lärdomar: `leverans/underlag/nodk_batch5/`.']
    open(f'{R}/{t["dir"]}/README.md', 'w', encoding='utf-8').write('\n'.join(o) + '\n')
print('ok')
