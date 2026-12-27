#!/usr/bin/env python3
"""finish.py CONCEPT_DIR H : captions -> overlays -> music + two-pass loudness -> final -> GitHub copy + preview.
Reads CONCEPT_DIR/finish.json: {"bed": path, "bed_db": -23, "loop": false, "overlays": [[png, from, to], ...]}
from/to: seconds, "hookend", or "Sentence prefix|start|offset" / "Sentence prefix|end|offset"."""
import json, os, sys, subprocess, re
W, H = sys.argv[1].rstrip('/'), sys.argv[2]
SK = '/home/user/Admin/.claude/skills/ad-video-localizer/scripts'
FONTS = '/tmp/claude-0/s/088234394265/scratchpad/fonts'
cfg = json.load(open(f'{W}/finish.json', encoding='utf-8'))
B = f'{W}/build'
sent = json.load(open(f'{B}/sent_{H}.json', encoding='utf-8'))
takes = json.load(open(f'{W}/takes.json', encoding='utf-8'))
nh = sum(1 for s in sent if s.get('label') == H) if 'label' in sent[0] else sum(1 for l in takes[0]['labels'] if l == H)
def run(cmd, **k): return subprocess.run(cmd, check=True, **k)
def dur(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
def resolve(tok):
    if isinstance(tok, (int, float)): return float(tok)
    if tok == 'hookend': return sent[nh - 1]['end'] + 0.25
    key, which, off = tok.split('|')
    m = [s for s in sent if s['text'].startswith(key)]
    assert len(m) == 1, (tok, len(m))
    return m[0][which] + float(off)
# 1. captions
w = json.load(open(f'{B}/words_{H}.json', encoding='utf-8'))
json.dump([{'w': x['text'], 'start': x['start'], 'end': x['end'], 'sent': x['sent']} for x in w], open(f'{B}/words_global_{H}.json', 'w'), ensure_ascii=False)
os.makedirs(f'{B}/cap_{H}', exist_ok=True)
PIC = f'{B}/pic_{H}.mp4'; D = dur(PIC)
r = run(['/usr/bin/python3', f'{SK}/make_captions.py', f'{B}/words_global_{H}.json', '--video', PIC, '--out-dir', f'{B}/cap_{H}', '--lang', 'sv'], capture_output=True, text=True)
print([l for l in r.stdout.splitlines() if 'caption chunks' in l][0])
run(['/usr/bin/python3', f'{W}/tools/fix_caps.py', H], capture_output=True)
# 2. overlays
ovs = [(os.path.join(W, p.replace('{H}', H)), resolve(a), resolve(b)) for p, a, b in cfg['overlays']]
ovs.sort(key=lambda o: o[1])
ovs = [(p, a, min(b, ovs[i + 1][1] - 0.04) if i + 1 < len(ovs) else b) for i, (p, a, b) in enumerate(ovs)]
for p, a, b in ovs: print('overlay', os.path.basename(p), round(a, 2), round(b, 2))
# 3. audio graph
bed = cfg['bed']; bdb = cfg.get('bed_db', -23); FO = round(D - 2.2, 2)
bed_in = (['-stream_loop', '-1'] if cfg.get('loop') else []) + (['-ss', str(cfg['bed_ss'])] if cfg.get('bed_ss') else []) + ['-i', bed]
amix = (f"[vo_in]aresample=48000,apad,atrim=0:{D}[vo];[bed_in]aresample=48000,atrim=0:{D},afade=t=out:st={FO}:d=2.2,"
        f"volume={bdb}dB[bed];[vo][bed]amix=inputs=2:duration=first:normalize=0")
m = subprocess.run(['ffmpeg', '-v', 'info', '-i', f'{B}/vo_{H}.wav'] + bed_in + ['-filter_complex',
                    amix.replace('[vo_in]', '[0:a]').replace('[bed_in]', '[1:a]') + ',loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json',
                    '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
LN = (f"loudnorm=I=-15:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
# 4. final render
inputs = ['-i', PIC]
for p, a, b in ovs: inputs += ['-loop', '1', '-i', p]
ia = 1 + len(ovs)
inputs += ['-i', f'{B}/vo_{H}.wav'] + bed_in
fc = []; last = '0:v'
for k, (p, a, b) in enumerate(ovs):
    fc.append(f"[{last}][{k + 1}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})':shortest=1[v{k}]"); last = f'v{k}'
ass = f'{B}/cap_{H}/captions.ass'
fc.append(f"[{last}]ass={ass}:fontsdir={FONTS},format=yuv420p[v]")
fc.append(amix.replace('[vo_in]', f'[{ia}:a]').replace('[bed_in]', f'[{ia + 1}:a]') + f',{LN},aresample=48000[a]')
FIN = f'{B}/final_{H}.mp4'
run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264',
     '-preset', 'fast', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{D}', FIN])
lo = subprocess.run(['ffmpeg', '-v', 'info', '-i', FIN, '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11:print_format=summary', '-f', 'null', '-'], capture_output=True, text=True).stderr
print('loudness', ' '.join(re.findall(r'Input (?:Integrated|True Peak):\s+(\S+ \S+)', lo)), 'duration', round(D, 2))
# 5. GitHub copy (~90 MiB) + 720p preview (~24 MiB)
vb = min(int(90 * 8388.608 / D - 170), 9000); pb = int(23.5 * 8388.608 / D - 100)
GH = f'{B}/gh_{H}.mp4'; PV = f'{B}/preview_{H}.mp4'; pl = f'{B}/p2_{H}'
run(['ffmpeg', '-v', 'error', '-y', '-i', FIN, '-c:v', 'libx264', '-preset', 'fast', '-b:v', f'{vb}k', '-pass', '1', '-passlogfile', pl, '-an', '-f', 'null', '/dev/null'])
run(['ffmpeg', '-v', 'error', '-y', '-i', FIN, '-c:v', 'libx264', '-preset', 'fast', '-b:v', f'{vb}k', '-pass', '2', '-passlogfile', pl,
     '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', GH])
run(['ffmpeg', '-v', 'error', '-y', '-i', FIN, '-vf', 'scale=720:-2', '-c:v', 'libx264', '-preset', 'medium', '-b:v', f'{pb}k',
     '-maxrate', f'{int(pb * 1.3)}k', '-bufsize', f'{int(pb * 2.6)}k', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', PV])
for f in os.listdir(B):
    if f.startswith(f'p2_{H}'): os.remove(f'{B}/{f}')
print('gh MB', round(os.path.getsize(GH) / 1e6, 1), 'preview MB', round(os.path.getsize(PV) / 1e6, 1))
