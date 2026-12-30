#!/usr/bin/python3
"""finish16.py CONCEPT_DIR H : undertexter -> musik + ljudnivå i två steg -> GitHub-fil (ca 90 MiB, tvåpass) -> förhandsvisning (ca 24 MiB) + .srt
Läser CONCEPT_DIR/finish.json: {"bed": fil, "bed_db": -23, "loop": false, "bed_ss": 0, "overlays": []}. Inga skyltar i batch 16."""
import json, os, sys, subprocess, re, shutil
W, H = sys.argv[1].rstrip('/'), sys.argv[2]
SK = '/home/user/Admin/.claude/skills/ad-video-localizer/scripts'; FONTS = '/tmp/claude-0/s/088234394265/scratchpad/fonts'
cfg = json.load(open(f'{W}/finish.json', encoding='utf-8')); B = f'{W}/build'
def run(cmd, **k): return subprocess.run(cmd, check=True, **k)
def dur(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
w = json.load(open(f'{B}/words_{H}.json', encoding='utf-8'))
json.dump([{'w': x['text'], 'start': x['start'], 'end': x['end'], 'sent': x['sent']} for x in w], open(f'{B}/words_global_{H}.json', 'w'), ensure_ascii=False)
os.makedirs(f'{B}/cap_{H}', exist_ok=True); PIC = f'{B}/pic_{H}.mp4'; D = dur(PIC)
r = run(['/usr/bin/python3', f'{SK}/make_captions.py', f'{B}/words_global_{H}.json', '--video', PIC, '--out-dir', f'{B}/cap_{H}', '--lang', 'sv'], capture_output=True, text=True)
print([l for l in r.stdout.splitlines() if 'caption chunks' in l][0])
r = run(['/usr/bin/python3', f'{W}/tools/fix_caps.py', H], capture_output=True, text=True); print(r.stdout.strip().splitlines()[-1])
bed = cfg['bed']; bdb = cfg.get('bed_db', -23); FO = round(D - 2.2, 2)
bed_in = (['-stream_loop', '-1'] if cfg.get('loop') else []) + (['-ss', str(cfg['bed_ss'])] if cfg.get('bed_ss') else []) + ['-i', bed]
amix = (f"[vo_in]aresample=48000,apad,atrim=0:{D}[vo];[bed_in]aresample=48000,atrim=0:{D},afade=t=out:st={FO}:d=2.2,volume={bdb}dB[bed];[vo][bed]amix=inputs=2:duration=first:normalize=0")
m = subprocess.run(['ffmpeg', '-v', 'info', '-i', f'{B}/vo_{H}.wav'] + bed_in + ['-filter_complex', amix.replace('[vo_in]', '[0:a]').replace('[bed_in]', '[1:a]') + ',loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
LN = (f"loudnorm=I=-15:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
AUD = f'{B}/mix_{H}.m4a'
run(['ffmpeg', '-v', 'error', '-y', '-i', f'{B}/vo_{H}.wav'] + bed_in + ['-filter_complex', amix.replace('[vo_in]', '[0:a]').replace('[bed_in]', '[1:a]') + f',{LN},aresample=48000[a]', '-map', '[a]', '-c:a', 'aac', '-b:a', '160k', '-t', f'{D}', AUD])
ass = f'{B}/cap_{H}/captions.ass'; vf = f"ass={ass}:fontsdir={FONTS},format=yuv420p"
vb = min(int(90 * 8388.608 / D - 170), 9000); pb = int(23.5 * 8388.608 / D - 100)
GH = f'{B}/gh_{H}.mp4'; PV = f'{B}/preview_{H}.mp4'; pl = f'{B}/p2_{H}'
run(['ffmpeg', '-v', 'error', '-y', '-i', PIC, '-vf', vf, '-c:v', 'libx264', '-preset', 'fast', '-b:v', f'{vb}k', '-pass', '1', '-passlogfile', pl, '-an', '-f', 'null', '/dev/null'])
run(['ffmpeg', '-v', 'error', '-y', '-i', PIC, '-i', AUD, '-vf', vf, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'fast', '-b:v', f'{vb}k', '-pass', '2', '-passlogfile', pl,
     '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'copy', '-movflags', '+faststart', '-t', f'{D}', GH])
run(['ffmpeg', '-v', 'error', '-y', '-i', GH, '-vf', 'scale=720:-2', '-c:v', 'libx264', '-preset', 'veryfast', '-b:v', f'{pb}k', '-maxrate', f'{int(pb * 1.3)}k', '-bufsize', f'{int(pb * 2.6)}k',
     '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', PV])
for f in os.listdir(B):
    if f.startswith(f'p2_{H}'): os.remove(f'{B}/{f}')
lo = subprocess.run(['ffmpeg', '-v', 'info', '-i', GH, '-vn', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=11:print_format=summary', '-f', 'null', '-'], capture_output=True, text=True).stderr
print('ljudnivå', ' '.join(re.findall(r'Input (?:Integrated|True Peak):\s+(\S+ \S+)', lo)), '| längd', round(dur(GH), 2), '| GitHub-fil MB', round(os.path.getsize(GH) / 1e6, 1), '| förhandsvisning MB', round(os.path.getsize(PV) / 1e6, 1))
