#!/usr/bin/python3
"""deliver16.py [cN ...]: flyttar de färdiga filmerna till leverans/batch16/C#_<namn>/ med .srt (ur de inbrända undertexterna),
lägger förhandsvisningarna i prev/ och kontrollarken i leverans/underlag/batch16/kontrollark/."""
import json, os, re, shutil, sys
B = '/tmp/claude-0/s/088234394265/scratchpad/b16p'; R = '/home/user/Admin/leverans'
C = {'c1': ('C1', 'etiketten', 'I4-b8.1C2'), 'c2': ('C2', 'bortskankes', 'I8-b4C2'), 'c3': ('C3', 'fel-rad', 'I2-video45'),
     'c4': ('C4', 'varje-sondag', 'I3-b3C3'), 'c5': ('C5', 'fragan', 'I1-b5.1C3')}
def t2(x): h, m, s = x.split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
def st(t): ms = round(t * 1000); return f"{ms // 3600000:02d}:{ms % 3600000 // 60000:02d}:{ms % 60000 // 1000:02d},{ms % 1000:03d}"
os.makedirs(f'{B}/prev', exist_ok=True); os.makedirs(f'{R}/underlag/batch16/kontrollark', exist_ok=True)
for c in sys.argv[1:] or list(C):
    num, slug, it = C[c]; d = f'{R}/batch16/{num}_{slug}'; os.makedirs(d, exist_ok=True)
    for H in ('H1', 'H2', 'H3'):
        gh = f'{B}/{c}/build/gh_{H}.mp4'; name = f'nb16_{num}_{H}_{it}_sv'
        if not os.path.exists(f'{B}/{c}/build/done16_{H}'): print(name, 'inte klar (ingen done16), hoppar över'); continue
        if not os.path.exists(gh): print(name, 'redan levererad (ingen ny fil i build/)'); continue
        assert os.path.getsize(gh) < 99.5e6, (gh, os.path.getsize(gh))
        shutil.move(gh, f'{d}/{name}.mp4')
        ev = []
        for l in open(f'{B}/{c}/build/cap_{H}/captions.ass', encoding='utf-8'):
            if l.startswith('Dialogue:'):
                f = l.rstrip('\n').split(',', 9); ev.append((t2(f[1]), t2(f[2]), re.sub(r'\{[^}]*\}', '', f[9]).replace('\\N', ' ').strip()))
        ev.sort()
        with open(f'{d}/{name}.srt', 'w', encoding='utf-8') as f:
            for i, (a, b, t) in enumerate(ev, 1): f.write(f'{i}\n{st(a)} --> {st(b)}\n{t}\n\n')
        shutil.copy(f'{B}/{c}/build/preview_{H}.mp4', f'{B}/prev/{name}_preview.mp4')
        shutil.copy(f'{B}/{c}/final/segs16_{H}.json', f'{R}/underlag/batch16/klipplistor/{name}.json') if os.path.isdir(f'{R}/underlag/batch16/klipplistor') else None
        print(name, round(os.path.getsize(f'{d}/{name}.mp4') / 1e6, 1), 'MB,', len(ev), 'undertexter')
    for f in sorted(os.listdir(f'{B}/{c}/chk')):
        if f.startswith('sheet16_') and ('_body_' in f or '_hook_' in f):
            shutil.copy(f'{B}/{c}/chk/{f}', f"{R}/underlag/batch16/kontrollark/{num}_{f.replace('sheet16_', '').replace('body', 'kropp')}")
