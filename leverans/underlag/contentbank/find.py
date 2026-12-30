#!/usr/bin/env python3
"""find.py: look up clips in the content bank.
  find.py --motiv slang_smutsvatten,smutsvatten_karl --min 2.5 --ren -k 40 --out /tmp/x.jpg
  find.py --q "hand pulls back the rubber door seal, black mold" --motiv gummilist_smuts --min 1.5 --out /tmp/x.jpg
  find.py --src textfri_30_video52                 (every shot of one film, in order: its storyboard)
Options: --motiv a,b   motif keys (KATALOG.md)      --grupp A          motif group
         --min S       shortest clip in seconds     --ren              only clips that can be cut without text in the
         --src a,b / --ej-src a,b  only / never these sources          picture (clean, or with a clean copy)
         --q "text"    rank by a description in English (CLIP)         --ej-anvanda EDL...  skip clips used in these
         -k N          how many to show (default 40)                   edit lists (edl_src.txt: "<n> <off> <SRC> <t>")
         --out FILE    contact sheet (one tile per clip, numbered like the printed list)
Prints one line per clip: number, source, start-end, length, motif, clean/copy/TEXT. Cut from the clean copy when
one is named. Always look at the sheet before using a clip: the motif is a label, the picture is the truth."""
import json, os, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__)); BR = os.path.abspath(os.path.join(HERE, '..', 'broll'))
a = sys.argv[1:]
def opt(n, d=None): return a[a.index(n) + 1] if n in a else d
B = [json.loads(l) for l in open(f'{HERE}/bank.jsonl')]
mot = set(opt('--motiv', '').split(',')) - {''}; grp = opt('--grupp'); mn = float(opt('--min', '0')); k = int(opt('-k', '40'))
src = set(opt('--src', '').split(',')) - {''}; ej = set(opt('--ej-src', '').split(',')) - {''}; q = opt('--q'); out = opt('--out')
C = [b for b in B if (not mot or b['motiv'] in mot) and (not grp or b['grupp'] == grp) and b['len'] >= mn
     and (not src or b['src'] in src) and b['src'] not in ej and ('--ren' not in a or b['ren'] or b['ren_kopia'])]
if not src: C = [b for b in C if b['bast']]
if q:
    import numpy as np, torch
    from transformers import CLIPModel, CLIPTokenizer
    R = [json.loads(l) for l in open(f'{BR}/index.jsonl')]; row = {(r['source'], r['tile']): i for i, r in enumerate(R)}
    E = np.load(f'{BR}/emb.npy').astype(np.float32); E /= np.linalg.norm(E, axis=1, keepdims=True)
    m = CLIPModel.from_pretrained('openai/clip-vit-base-patch32').eval(); tok = CLIPTokenizer.from_pretrained('openai/clip-vit-base-patch32')
    with torch.no_grad():
        e = m.get_text_features(**tok([q], padding=True, return_tensors='pt')); e = e if torch.is_tensor(e) else e.pooler_output
    t = torch.nn.functional.normalize(e, dim=-1).numpy()[0]
    C.sort(key=lambda b: -float(E[row[(b['src'], b['tile'])]] @ t))
elif src: C.sort(key=lambda b: (b['src'], b['t0']))
else: C.sort(key=lambda b: (not (b['ren'] or bool(b['ren_kopia'])), -min(b['len'], 6.0)))
C = C[:k] if not src else C
for n, b in enumerate(C):
    st = 'ren' if b['ren'] else (f"kopia: {b['ren_kopia']}" if b['ren_kopia'] else 'TEXT')
    print(f"{n:3d}  {b['src']:28s} {b['t0']:7.2f}-{b['t1']:7.2f}  {b['len']:5.2f} s  {b['motiv']:18s} {st}")
if out:
    from PIL import Image, ImageDraw, ImageFont
    fp = glob.glob('/usr/share/fonts/**/*Bold*.ttf', recursive=True); F = ImageFont.truetype(fp[0], 18) if fp else ImageFont.load_default()
    cols = 12; im = Image.new('RGB', (cols * 144, ((len(C) + cols - 1) // cols) * 256), (20, 20, 20)); d = ImageDraw.Draw(im); sh = {}
    for n, b in enumerate(C):
        if b['src'] not in sh: sh[b['src']] = Image.open(f"{BR}/sheets/{b['src']}.jpg")
        t = b['tile']; x, y = (n % cols) * 144, (n // cols) * 256
        im.paste(sh[b['src']].crop(((t % 16) * 144, (t // 16) * 256, (t % 16) * 144 + 144, (t // 16) * 256 + 256)), (x, y))
        ok = b['ren'] or bool(b['ren_kopia'])
        d.rectangle([x, y, x + 143, y + 255], outline=(40, 200, 80) if ok else (220, 60, 60), width=2)
        d.rectangle([x + 2, y + 2, x + 40, y + 24], fill=(0, 0, 0)); d.text((x + 4, y + 3), str(n), fill=(255, 255, 0), font=F)
        d.rectangle([x + 2, y + 232, x + 142, y + 254], fill=(0, 0, 0)); d.text((x + 4, y + 233), f"{b['t0']:.0f}s {b['len']:.1f}s", fill=(255, 255, 255), font=F)
    im.save(out, quality=75); print('sheet:', out)
