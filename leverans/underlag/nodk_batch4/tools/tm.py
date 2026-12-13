"""Translation memory from earlier NO/DA scripts: Swedish sentence -> NO / DA sentence. Writes tm_no.json, tm_da.json."""
import re, glob, json, os, sys
R = '/home/user/Admin/leverans/'
def norm(s): return re.sub(r'\s+', ' ', s.strip()).strip()
def key(s): return re.sub(r'[^\wåäöéü]', '', s.lower())
tm = {'no': {}, 'da': {}}
def add(lang, sv, tgt, src):
    if sv and tgt: tm[lang].setdefault(key(sv), (norm(sv), norm(tgt), src))
for f in glob.glob(R + 'norge_batch2/manus/*.txt'):
    L = open(f, encoding='utf-8').read().split('\n')
    for i, l in enumerate(L):
        m = re.match(r'\s*\d+\s+NO:\s*(.*)', l)
        if m and i + 1 < len(L):
            m2 = re.match(r'\s*SV:\s*(.*)', L[i + 1])
            if m2: add('no', m2.group(1), m.group(1), os.path.basename(f))
for f in glob.glob(R + 'danmark_batch2/manus/*.txt') + glob.glob(R + 'danmark/manus/*.txt'):
    L = open(f, encoding='utf-8').read().split('\n')
    for i, l in enumerate(L):
        m = re.match(r'\s*\d+\.\s+(.*)', l)
        if m and i + 1 < len(L):
            m2 = re.match(r'\s*\(sv:\s*(.*)\)\s*$', L[i + 1])
            if m2: add('da', m2.group(1), m.group(1), os.path.basename(f))
for lang in tm:
    json.dump(tm[lang], open(f'{sys.argv[1]}/tm_{lang}.json', 'w'), ensure_ascii=False, indent=0)
    print(lang, len(tm[lang]))
