"""Keep only mask frames inside the parent's SRT sentence spans (+-0.25 s). usage: srtclip.py IN.json SRT FPS OUT.json"""
import sys, json, re
d = json.load(open(sys.argv[1])); fps = float(sys.argv[3])
def ts(s): h, m, x = s.split(':'); return int(h) * 3600 + int(m) * 60 + float(x.replace(',', '.'))
spans = [(ts(a) - 0.25, ts(b) + 0.25) for a, b in re.findall(r'(\d+:\d+:\d+,\d+) --> (\d+:\d+:\d+,\d+)', open(sys.argv[2]).read())]
out = {k: v for k, v in d.items() if any(a <= int(k) / fps <= b for a, b in spans)}
json.dump(out, open(sys.argv[4], 'w')); print(sys.argv[4], len(out), 'of', len(d))
