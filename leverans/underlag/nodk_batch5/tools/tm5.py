"""Translation memory from all earlier NO/DA scripts: Swedish sentence -> NO / DA. Writes tm_no.json, tm_da.json.
Sources: NO batch 2 ("NN NO:" + "SV:"), DK batch 2 + leverans/danmark ("N." + "(sv: ...)"), NO/DK batch 4 (" N." + "(sv: ...)")."""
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
def paren(lang, files):
    for f in files:
        L = open(f, encoding='utf-8').read().split('\n')
        for i, l in enumerate(L):
            m = re.match(r'\s*\d+\.\s+(.*)', l)
            if m and i + 1 < len(L):
                m2 = re.match(r'\s*\(sv:\s*(.*)\)\s*$', L[i + 1])
                if m2: add(lang, m2.group(1), m.group(1), os.path.basename(f))
paren('no', glob.glob(R + 'norge_batch4/manus/*.txt'))
paren('da', glob.glob(R + 'danmark_batch2/manus/*.txt') + glob.glob(R + 'danmark/manus/*.txt') + glob.glob(R + 'danmark_batch4/manus/*.txt'))
for lang in tm:
    json.dump(tm[lang], open(f'{sys.argv[1]}/tm_{lang}.json', 'w'), ensure_ascii=False, indent=0)
    print(lang, len(tm[lang]))
