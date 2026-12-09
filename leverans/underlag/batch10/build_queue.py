import sys, os, time, subprocess
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, B)
from cfg import *
def ready(ad):
    procs = subprocess.run(['pgrep', '-af', 'lama_inpaint'], capture_output=True, text=True).stdout
    for j in range(len(SHOTS[ad])):
        f = f'{B}/shots/{ad}_{j}.mp4'
        if not os.path.exists(f) or f in procs: return False
    return True
ads = sys.argv[1:] or list(ADS)
built = set()
while len(built) < len(ads):
    for ad in ads:
        if ad in built: continue
        if os.path.exists(f'{B}/out/{ad}.mp4'): built.add(ad); continue
        if not ready(ad): continue
        print('BUILD', ad, flush=True)
        r = subprocess.run(['python3', f'{B}/tools/b10_build.py', ad], capture_output=True, text=True)
        print('\n'.join(l for l in (r.stdout + r.stderr).splitlines() if 'distutils' not in l and 'frozen' not in l and 'Remainder' not in l and l.strip()), flush=True)
        print('DONE' if r.returncode == 0 else 'FAILED', ad, flush=True)
        built.add(ad); break
    else:
        time.sleep(20)
print('QUEUE FINISHED', flush=True)
