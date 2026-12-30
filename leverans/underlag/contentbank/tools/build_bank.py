#!/usr/bin/env python3
"""build_bank.py -> ../bank.jsonl, ../kallor.tsv, ../KATALOG.md, ../STORYBOARD.md, ../motiv/<motiv>_N.jpg
Builds the content bank from the b-roll library (../../broll) and the hand-checked labels (../work/labels_*.txt).

One row per shot in bank.jsonl:
  id        source@t0                     src, t0, t1, len   the shot in its source file (seconds)
  motiv     motif key (tools/taxonomy.py) grupp              motif group A-J
  text      True = text or graphics burned into the picture (captions, labels, offer cards)
  ren       True = can be cut as it is (no text in the picture)
  ren_kopia "source@t" of the same footage without text, when this shot has text and a clean copy exists
  dup       id shared by all copies of the same footage (same film in several files)
  bast      True for the copy to cut from in its dup group (clean first, then highest resolution, then longest)
  w, h, tile (tile in ../../broll/sheets/<src>.jpg)
Labels: ../work/labels_pass1.txt gives a motif to each "leader" frame (numbers on the review sheets, order in
work/leaders.json); every other frame takes the motif of its leader. labels_pass2.txt (row-level fixes) wins."""
import json, os, re, sys, collections, glob, statistics
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import minimum_filter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from taxonomy import TAX, KEYS, NAME, GROUP_OF, GROUPS
ROOT = os.path.abspath(os.path.join(HERE, '..')); BR = os.path.abspath(os.path.join(ROOT, '..', 'broll'))
SKIP = {'video47'}
R = [json.loads(l) for l in open(f'{BR}/index.jsonl')]
E = np.load(f'{BR}/emb.npy').astype(np.float32); E /= np.linalg.norm(E, axis=1, keepdims=True); N = len(R)
LD = json.load(open(f'{ROOT}/work/leaders.json')); seq = LD['seq']; leader_of = {int(k): v for k, v in LD['leader_of'].items()}
if len(leader_of) < sum(r['source'] not in SKIP for r in R):
    sys.exit('leaders.json is older than the library: new sources need a review pass (see README)')

# --- labels
lab = {}; txt = {}
for l in open(f'{ROOT}/work/labels_pass1.txt'):
    m = re.fullmatch(r'(\d+)(?:-(\d+))? (\w+)(\+t)?', l.strip())
    if not m: continue
    for n in range(int(m[1]), int(m[2] or m[1]) + 1): lab[seq[n]] = m[3]; txt[seq[n]] = bool(m[4])
miss = sorted({seq.index(v) for v in leader_of.values() if v not in lab})
if miss: sys.exit(f'{len(miss)} leaders have no motif yet (numbers {miss[0]}-{miss[-1]}): label them in work/labels_pass1.txt')
row_motif = {i: lab[leader_of[i]] for i in leader_of}; row_t = {i: txt[leader_of[i]] for i in leader_of}
p2 = f'{ROOT}/work/labels_pass2.txt'; FIX = {}                    # row -> (motif, text): applies to the whole shot of that row
if os.path.exists(p2):
    for l in open(p2):
        m = re.fullmatch(r'r(\d+) (\w+)(\+t)?', l.split('#')[0].strip())
        if m: FIX[int(m[1])] = (m[2], bool(m[3]))
bad = ({v for v in row_motif.values()} | {v[0] for v in FIX.values()}) - set(KEYS)
if bad: sys.exit(f'unknown motifs: {bad}')

# --- caption score per frame (white pixels with a dark pixel close by, strongest image row between 16 % and 90 %)
cp = f'{ROOT}/work/capscore.npy'
if os.path.exists(cp) and len(np.load(cp)) == N: CAP = np.load(cp)
else:
    CAP = np.zeros(N, np.float32); sh = {}
    for i, r in enumerate(R):
        s = r['source']
        if s not in sh: sh[s] = np.asarray(Image.open(f'{BR}/sheets/{s}.jpg').convert('L'))
        k = r['tile']; t = sh[s][(k // 16) * 256:(k // 16) * 256 + 256, (k % 16) * 144:(k % 16) * 144 + 144]
        CAP[i] = ((t > 225) & (minimum_filter(t, 5) < 70)).mean(1)[40:230].max()
    np.save(cp, CAP)
by_src = collections.defaultdict(list)
for i, r in enumerate(R):
    if r['source'] not in SKIP: by_src[r['source']].append(i)
SRC = {}
for s, idx in by_src.items():
    med = float(np.median(CAP[idx])); r0 = R[idx[0]]
    lens = [b - a for a, b in {(R[i]['shot_t0'], R[i]['shot_t1']) for i in idx}]
    SRC[s] = {'kind': 'textfri' if s.startswith('textfri_') else ('eget' if s.startswith('higgsfield') else 'release'),
              'captions': med > 0.06, 'w': r0['w'], 'h': r0['h'], 'dur': max(R[i]['shot_t1'] for i in idx), 'shots': len(lens),
              'med_len': statistics.median(lens)}

# --- strict duplicates: the same footage in several files
T = np.load(f'{ROOT}/work/thumbs.npy') if os.path.exists(f'{ROOT}/work/thumbs.npy') else None
if T is None or len(T) != N:
    T = np.zeros((N, 576), np.float32); sh = {}
    for i, r in enumerate(R):
        s = r['source']
        if s not in sh: sh[s] = Image.open(f'{BR}/sheets/{s}.jpg').convert('L')
        k = r['tile']; t = sh[s].crop(((k % 16) * 144, (k // 16) * 256, (k % 16) * 144 + 144, (k // 16) * 256 + 256)).crop((14, 26, 130, 150)).resize((18, 32))
        a = np.asarray(t, np.float32).ravel(); sd = a.std(); a -= a.mean(); a /= np.linalg.norm(a) + 1e-6; T[i] = a if sd > 6 else 0
    np.save(f'{ROOT}/work/thumbs.npy', T)          # upper 60 % of the picture only, so captions do not break a match
par = list(range(N))
def find(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
keep = np.array([r['source'] not in SKIP for r in R])
for a in range(0, N, 1000):
    S = E[a:a + 1000] @ E.T; TT = T[a:a + 1000] @ T.T
    ii, jj = np.where((S > 0.90) & (TT > 0.88))
    for i, j in zip((ii + a).tolist(), jj.tolist()):
        if i < j and keep[i] and keep[j] and R[i]['source'] != R[j]['source']:
            ri, rj = find(i), find(j)
            if ri != rj: par[rj] = ri

# --- shots
shots = collections.OrderedDict()
for i, r in enumerate(R):
    if r['source'] in SKIP: continue
    shots.setdefault((r['source'], r['shot_t0'], r['shot_t1']), []).append(i)
B = []
for (s, t0, t1), idx in shots.items():
    c = collections.Counter(row_motif[i] for i in idx); m = c.most_common(1)[0][0]; fx = [FIX[i] for i in idx if i in FIX]
    if fx: m = fx[0][0]
    text = (fx[0][1] if fx else any(row_t[i] for i in idx)) or bool(np.median(CAP[idx]) > 0.08) or SRC[s]['captions']   # a film with burned-in captions has them on every shot
    mid = idx[len(idx) // 2]
    B.append({'id': f'{s}@{t0:.2f}', 'src': s, 't0': t0, 't1': t1, 'len': round(t1 - t0, 2), 'motiv': m, 'grupp': GROUP_OF[m], 'text': text,
              'ren': not text, 'dup': min(find(i) for i in idx), 'w': R[mid]['w'], 'h': R[mid]['h'], 'tile': R[mid]['tile'], '_rows': idx})
G = collections.defaultdict(list)
for b in B: G[b['dup']].append(b)
for g in G.values():                                   # a hand fix applies to every copy of the same footage
    fx = [FIX[i] for b in g for i in b['_rows'] if i in FIX]
    if fx:
        for b in g: b['motiv'] = fx[0][0]; b['grupp'] = GROUP_OF[fx[0][0]]
for g in G.values():
    g.sort(key=lambda b: (not b['ren'], SRC[b['src']]['kind'] != 'textfri', -b['w'] * b['h'], -b['len']))
    for k, b in enumerate(g):
        b['bast'] = k == 0
        b['ren_kopia'] = None if b['ren'] or not g[0]['ren'] or g[0] is b else f"{g[0]['src']}@{g[0]['t0']:.2f}"
        b['kopior'] = len(g)
with open(f'{ROOT}/bank.jsonl', 'w', encoding='utf-8') as f:
    for b in B: f.write(json.dumps({k: v for k, v in b.items() if not k.startswith('_')}, ensure_ascii=False) + '\n')

# --- sources
with open(f'{ROOT}/kallor.tsv', 'w', encoding='utf-8') as f:
    f.write('kalla\ttyp\tbild\tlangd_s\tklipp\tmedianklipp_s\ttext_i_bilden\trena_klipp\tklipp_med_ren_kopia\n')
    for s in sorted(SRC):
        m = SRC[s]; bs = [b for b in B if b['src'] == s]
        f.write(f"{s}\t{m['kind']}\t{m['w']}x{m['h']}\t{m['dur']:.0f}\t{m['shots']}\t{m['med_len']:.2f}\t{'textremsor' if m['captions'] else 'nej'}\t{sum(b['ren'] for b in bs)}\t{sum(bool(b['ren_kopia']) for b in bs)}\n")

# --- motif sheets: one tile per piece of footage (best copy), clean first, then longest
os.makedirs(f'{ROOT}/motiv', exist_ok=True)
for f_ in glob.glob(f'{ROOT}/motiv/*.jpg'): os.remove(f_)
fp = glob.glob('/usr/share/fonts/**/*Bold*.ttf', recursive=True); F = ImageFont.truetype(fp[0], 11) if fp else ImageFont.load_default()
sheets = {}
def tile(b):
    if b['src'] not in sheets: sheets[b['src']] = Image.open(f"{BR}/sheets/{b['src']}.jpg")
    k = b['tile']; return sheets[b['src']].crop(((k % 16) * 144, (k // 16) * 256, (k % 16) * 144 + 144, (k // 16) * 256 + 256)).resize((120, 213))
COLS, ROWS = 18, 7; stats = {}
for g_, key, name, _ in TAX:
    best = [b for b in B if b['motiv'] == key and b['bast']]
    allb = [b for b in B if b['motiv'] == key]
    usable = [b for b in best if b['ren'] or b['ren_kopia']]
    stats[key] = {'klipp': len(allb), 'unika': len(best), 'rena': len(usable), 'rena15': sum(b['len'] >= 1.5 for b in usable),
                  'rena25': sum(b['len'] >= 2.5 for b in usable), 'sek': round(sum(b['len'] for b in usable)), 'sidor': 0}
    best.sort(key=lambda b: (not (b['ren'] or bool(b['ren_kopia'])), -min(b['len'], 6.0)))
    for pg in range((len(best) + COLS * ROWS - 1) // (COLS * ROWS)):
        im = Image.new('RGB', (COLS * 120, ROWS * 235), (25, 25, 25)); d = ImageDraw.Draw(im)
        for n, b in enumerate(best[pg * COLS * ROWS:(pg + 1) * COLS * ROWS]):
            x, y = (n % COLS) * 120, (n // COLS) * 235; im.paste(tile(b), (x, y))
            ok = b['ren'] or bool(b['ren_kopia'])
            d.rectangle([x, y, x + 119, y + 212], outline=(40, 200, 80) if ok else (220, 60, 60), width=2)
            s = b['src'].replace('textfri_', 'tf_'); d.text((x + 3, y + 213), s[:19], fill=(255, 255, 255), font=F)
            d.text((x + 3, y + 223), f"{b['t0']:.1f}s  {b['len']:.1f}s" + ('' if b['ren'] else ('  kopia' if b['ren_kopia'] else '  TEXT')), fill=(160, 230, 160) if ok else (255, 150, 150), font=F)
        im.save(f'{ROOT}/motiv/{key}_{pg + 1}.jpg', quality=62); stats[key]['sidor'] = pg + 1
json.dump(stats, open(f'{ROOT}/work/stats.json', 'w'), indent=0)

# --- catalogue
with open(f'{ROOT}/KATALOG.md', 'w', encoding='utf-8') as f:
    tot = len(B); uniq = len(G)
    f.write(f"# Content-banken: katalog per motiv\n\nByggd av `tools/build_bank.py`. {len(SRC)} källfilmer, {tot} klipp, {uniq} unika klipp (samma film i flera filer räknas en gång).\n\n")
    f.write("Kolumner: **klipp** = alla klipp med motivet. **unika** = utan dubbletter. **rena** = unika klipp som går att klippa utan text i bilden (direkt eller via en textfri kopia). **≥1,5 s** och **≥2,5 s** = rena klipp som är minst så långa. **sek** = sammanlagd längd på de rena klippen.\n\n")
    f.write("Bilderna i `motiv/` visar ett klipp per ruta: grön ram = rent, röd ram = text i bilden utan ren kopia. Under rutan står källa, starttid och längd.\n\n")
    for g_ in GROUPS:
        f.write(f"## {g_}. {GROUPS[g_]}\n\n| Motiv | Nyckel | klipp | unika | rena | ≥1,5 s | ≥2,5 s | sek | Bilder |\n|---|---|---|---|---|---|---|---|---|\n")
        for gg, key, name, _ in TAX:
            if gg != g_: continue
            st = stats[key]; links = ' '.join(f"[{p}](motiv/{key}_{p}.jpg)" for p in range(1, st['sidor'] + 1)) or '–'
            f.write(f"| {name} | `{key}` | {st['klipp']} | {st['unika']} | {st['rena']} | {st['rena15']} | {st['rena25']} | {st['sek']} | {links} |\n")
        f.write('\n')
    thin = [(NAME[k], stats[k]['rena15']) for k in KEYS if stats[k]['rena15'] < 6 and k not in ('ovrigt',)]
    f.write("## Luckor: motiv med färre än sex rena klipp på minst 1,5 s\n\nHär saknas äkta material. Det är de här motiven som kan behöva nya klipp (Higgsfield) när ett manus nämner dem.\n\n")
    for n, c in sorted(thin, key=lambda x: x[1]): f.write(f"- {n}: {c}\n")

# --- storyboard per source
def mmss(t): return f"{int(t // 60)}:{int(t % 60):02d}"
with open(f'{ROOT}/STORYBOARD.md', 'w', encoding='utf-8') as f:
    f.write("# Storyboard per källfilm\n\nVarje film i klippordning: tid, motiv och antal klipp i följd. Används för att hitta sammanhängande demonstrationer (ryggrader) att skriva manus mot.\n\n")
    for s in sorted(SRC):
        m = SRC[s]; bs = sorted([b for b in B if b['src'] == s], key=lambda b: b['t0'])
        f.write(f"## {s}\n\n{m['w']}x{m['h']}, {mmss(m['dur'])}, {m['shots']} klipp, medianklipp {m['med_len']:.1f} s, {'engelska textremsor' if m['captions'] else 'ingen text i bilden'}.\n\n")
        runs = []
        for b in bs:
            if runs and runs[-1][2] == b['motiv']: runs[-1][1] = b['t1']; runs[-1][3] += 1
            else: runs.append([b['t0'], b['t1'], b['motiv'], 1])
        f.write(' · '.join(f"{mmss(a)} {k}" + (f" ×{n}" if n > 1 else '') for a, e, k, n in runs) + '\n\n')
print(len(SRC), 'sources', tot, 'shots', uniq, 'unique footage groups', sum(b['ren'] for b in B), 'clean shots', sum(bool(b['ren_kopia']) for b in B), 'with clean copy')
print('pages', sum(s['sidor'] for s in stats.values()))
