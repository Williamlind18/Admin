#!/usr/bin/python3
"""mk_readme_final.py: fyller README-mallen (readme_mall.md) med tabellerna ur mk_readme16.py och skriver leverans/batch16/README.md."""
import re, subprocess, sys
B = '/tmp/claude-0/s/088234394265/scratchpad/b16p'
subprocess.run(['/usr/bin/python3', f'{B}/tools16/mk_readme16.py'], capture_output=True)
t = open(f'{B}/readme_tables.md', encoding='utf-8').read()
sec = {m.group(1): m.group(0).rstrip() for m in re.finditer(r'## (Annonserna|De femton hooksen|Varifrån bilden kommer)\n.*?(?=\n## |\Z)', t, re.S)}
qa = {}
for l in open(f'{B}/qa_all16.log', encoding='utf-8'):
    m = re.match(r'(c\d) (H\d): ([\d.]+) s', l)
    if m: qa[(m.group(1), m.group(2))] = float(m.group(3))
def mmss(s): return f'{int(s // 60)}:{int(s % 60):02d}'
s = open(f'{B}/readme_mall.md', encoding='utf-8').read()
s = s.replace('{{ANNONSER}}', sec['Annonserna']).replace('{{HOOKS}}', sec['De femton hooksen']).replace('{{BILDKALLOR}}', sec['Varifrån bilden kommer'])
for i, c in enumerate(('c1', 'c2', 'c3', 'c4', 'c5'), 1):
    d = [qa[(c, h)] for h in ('H1', 'H2', 'H3') if (c, h) in qa]
    s = s.replace('{{L%d}}' % i, (mmss(min(d)) if mmss(min(d)) == mmss(max(d)) else f'{mmss(min(d))}–{mmss(max(d))}') if d else '?')
assert '{{' not in s, re.findall(r'\{\{\w+\}\}', s)
out = sys.argv[1] if len(sys.argv) > 1 else '/home/user/Admin/leverans/batch16/README.md'
open(out, 'w', encoding='utf-8').write(s); print('skrev', out, len(s.splitlines()), 'rader;', t.count('(inte klar)'), 'annonser inte klara')
