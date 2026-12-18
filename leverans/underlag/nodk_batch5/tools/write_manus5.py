"""Write NO/DA scripts for batch 5 into the repo: each sentence with the Swedish sentence under it."""
import os
R = '/home/user/Admin/leverans'
META = {
 '01_b7c2h3': ('b7 C2 H3', 'leverans/batch7/C2_I1-b5C5_problemet-forst/nb7_C2_H3_I1-b5C5_sv.mp4 @ claude/funny-rubin-truuco', 'b7c2'),
 '02_b7c3h1': ('b7 C3 H1', 'leverans/batch7/C3_I1-b5.1C3_nya-hooks/nb7_C3_H1_I1-b5.1C3_sv.mp4 @ claude/funny-rubin-truuco', 'b7c3'),
 '03_b7c3h2': ('b7 C3 H2', 'leverans/batch7/C3_I1-b5.1C3_nya-hooks/nb7_C3_H2_I1-b5.1C3_sv.mp4 @ claude/funny-rubin-truuco', 'b7c3'),
 '04_b7c3h3': ('b7 C3 H3', 'leverans/batch7/C3_I1-b5.1C3_nya-hooks/nb7_C3_H3_I1-b5.1C3_sv.mp4 @ claude/funny-rubin-truuco', 'b7c3'),
 '05_b7c4h1': ('b7 C4 H1', 'leverans/batch7/C4_I3-b4C2_kort/nb7_C4_H1_I3-b4C2_sv.mp4 @ claude/funny-rubin-truuco', 'b7c4'),
 '06_b7c4h2': ('b7 C4 H2', 'leverans/batch7/C4_I3-b4C2_kort/nb7_C4_H2_I3-b4C2_sv.mp4 @ claude/funny-rubin-truuco', 'b7c4'),
 '07_b7c4h3': ('b7 C4 H3', 'leverans/batch7/C4_I3-b4C2_kort/nb7_C4_H3_I3-b4C2_sv.mp4 @ claude/funny-rubin-truuco', 'b7c4'),
 '08_b7c5h1': ('b7 C5 H1', 'leverans/batch7/C5_I2-b5C2_kort/nb7_C5_H1_I2-b5C2_sv.mp4 @ claude/funny-rubin-truuco', 'b7c5'),
 '09_b7c5h2': ('b7 C5 H2', 'leverans/batch7/C5_I2-b5C2_kort/nb7_C5_H2_I2-b5C2_sv.mp4 @ claude/funny-rubin-truuco', 'b7c5'),
 '10_b7c5h3': ('b7 C5 H3', 'leverans/batch7/C5_I2-b5C2_kort/nb7_C5_H3_I2-b5C2_sv.mp4 @ claude/funny-rubin-truuco', 'b7c5'),
 '11_b8c1': ('b8 C1 (video55, teknikern Sarah)', 'leverans/norrtvatt_video55_tekniker_sarah_sv.mp4 @ claude/ecstatic-thompson-it7k4c', 'b8c1'),
 '12_b8c2': ('b8 C2 (video48)', 'leverans/uproot_sv/Maskinrent video48 sv.mp4 @ claude/funny-rubin-truuco', 'b8c2'),
 '13_b8c3': ('b8 C3 (video53)', 'leverans/norrtvatt_maskinrent_video53_sv.mp4 @ claude/inspiring-feynman-uo7z24', 'b8c3'),
 '14_b8c4': ('b8 C4 (video54, jämförelse)', 'leverans/norrtvatt_video54_jamforelse_sv.mp4 @ claude/zealous-dijkstra-nzvyw0', 'b8c4'),
 '15_b8c5': ('b8 C5 (video49)', 'leverans/uproot_sv/Maskinrent video49 sv.mp4 @ claude/funny-rubin-truuco', 'b8c5'),
}
VO = {'no': {'w': '"medelålders kvinna - NO" (wmWNq8zv8Au6slnVf0MZ)', 'm': '"Norsk äldre man 55-60 år" (iWsqLB1KXhKYZqry79ma)'},
      'da': {'w40': '"dansk kvinna 40-50 år" (B1bvPObPV34zuzdnfbgb)', 'w30': 'dansk kvinna 30-40 år (V0yHo4Uc035mmE6kOCLc)', 'm': '"dansk man 40-50 år" (Fc1E2eP0cRA7NC70Jdgt)'}}
def voice(lang, c):
    if c in ('b7c4', 'b7c5', 'b8c1'): return VO[lang]['m']
    if lang == 'no': return VO['no']['w']
    return VO['da']['w40'] if c == 'b7c2' else VO['da']['w30']
for lang, dirn, brand in (('no', 'norge_batch5', 'Nordvask NO'), ('da', 'danmark_batch5', 'Nordvask DK')):
    os.makedirs(f'{R}/{dirn}/manus', exist_ok=True)
    for k, (meta, src, c) in META.items():
        n = int(k[:2]); sv = [l.rstrip('\n').split('\t')[3] for l in open(f'sv/{k}.txt', encoding='utf-8') if l.strip()]
        tr = [open(f'work/{lang}/{k}/sent/{i:02d}.txt', encoding='utf-8').read().strip() for i in range(len(sv))]
        lng = 'norsk' if lang == 'no' else 'dansk'
        out = [f'{brand} batch 5 - C{n}: {meta}, {lng} version', f'Svensk källa: {src}',
               f'Röst: {voice(lang, c)}, ElevenLabs eleven_v4, språkkod {lang}, en tagning per stycke (alla hooks i första tagningen).',
               'Varje mening: översättningen, och under den den svenska meningen den ersätter.', '']
        for i, (a, b) in enumerate(zip(tr, sv), 1): out += [f'{i:2d}. {a}', f'    (sv: {b})']
        open(f'{R}/{dirn}/manus/C{n:02d}_{k}.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print(lang, 'ok')
