import sys, os, json, importlib.util
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, B)
spec = importlib.util.spec_from_file_location('s', f'{B}/tools/b10_shots.py'); s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
from cfg import *
bad = []
for ad in ADS:
    for j, (src, a, b, sp) in enumerate(fit(ad)):
        mj = f'{B}/shots/{ad}_{j}_masks.json'
        if not os.path.exists(mj): continue
        rules = TEXT.get(src, [])
        if not any(r[0] in ('pill', 'outline') for r in rules): continue
        m = {int(k): v for k, v in json.load(open(mj)).items()}
        W = 1080 if src == 'video11' else 720
        import subprocess
        o = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', f'{B}/shots/{ad}_{j}.mp4'], capture_output=True, text=True).stdout.strip()
        if not o.isdigit(): continue
        n = s.gapfill(m, int(o), W)
        if n >= 2:
            bad.append(f'{ad}_{j}'); print(ad, j, src, 'gap frames', n)
            if '--delete' in sys.argv:
                for x in (f'{B}/shots/{ad}_{j}.mp4', mj): os.remove(x)
                if os.path.exists(f'{B}/out/{ad}.mp4'): os.remove(f'{B}/out/{ad}.mp4')
print('GAPS', ' '.join(bad))
