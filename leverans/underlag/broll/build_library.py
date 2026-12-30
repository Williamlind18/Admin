#!/usr/bin/env python3
"""build_library.py [--only NAME ...] -> b-roll library: one row per shot (long shots get a row every ~3 s) from every
video source in sources.tsv, with a CLIP image embedding, so search.py can find footage by a text description.

Writes (next to this file): index.jsonl (one JSON row per indexed frame), emb.npy (float16, N x 512, same order),
sheets/<name>.jpg (one tile per row, used for result sheets). Resumable: sources already in index.jsonl are skipped.
sources.tsv columns: name, kind (release | file | git), ref (release tag or asset:<id> | repo path | branch:path), note.
Releases are downloaded with `gh api` (REST) into a scratch dir and deleted after indexing."""
import json, os, subprocess, sys, tempfile, numpy as np
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SCRATCH = os.environ.get('BROLL_SCRATCH', tempfile.gettempdir())
TILE_H, TILE_W, COLS = 256, 144, 16
FONT = os.environ.get('BROLL_FONT', '')

def sh(cmd, **kw): return subprocess.run(cmd, capture_output=True, **kw)

def fetch(kind, ref, dst):
    if kind == 'file': return os.path.join(REPO, ref)
    if kind == 'git':
        br, path = ref.split(':', 1)
        with open(dst, 'wb') as f: subprocess.run(['git', '-C', REPO, 'show', f'origin/{br}:{path}'], stdout=f, stdin=subprocess.DEVNULL, check=True)
        return dst
    if ref.startswith('asset:'): aid = ref[6:]            # one named asset (draft releases, or a tag with several files)
    else: aid = sh(['gh', 'api', f'repos/williamlind18/Admin/releases/tags/{ref}', '-q', '.assets[0].id'], text=True).stdout.strip()
    with open(dst, 'wb') as f:
        subprocess.run(['gh', 'api', '-H', 'Accept: application/octet-stream', f'repos/williamlind18/Admin/releases/assets/{aid}'], stdout=f, stdin=subprocess.DEVNULL, check=True)
    return dst

def probe(p):
    r = json.loads(sh(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,avg_frame_rate:format=duration', '-of', 'json', p], text=True).stdout)
    s = r['streams'][0]; n, d = s['avg_frame_rate'].split('/')
    return s['width'], s['height'], float(n) / float(d or 1), float(r['format']['duration'])

def cuts_of(p, fps):
    """Hard cuts from the mean absolute difference of small grey frames; cuts closer than 0.35 s are merged."""
    r = sh(['ffmpeg', '-nostdin', '-v', 'error', '-i', p, '-vf', 'scale=64:112,format=gray', '-f', 'rawvideo', '-'])
    a = np.frombuffer(r.stdout, np.uint8).reshape(-1, 112, 64).astype(np.float32)
    if len(a) < 2: return [], len(a) / fps
    d = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2))
    med = np.median(d) + 1e-6
    out = []
    for i in np.where((d > 18) & (d > 4 * med))[0]:
        t = (i + 1) / fps
        if not out or t - out[-1] > 0.35: out.append(round(t, 3))
    return out, len(a) / fps

def frame(p, t, w, h):
    r = sh(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{t:.3f}', '-i', p, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'])
    return Image.open(BytesIO(r.stdout)).convert('RGB') if r.stdout else None

def tile(im):
    im = im.copy(); im.thumbnail((TILE_W, TILE_H))
    t = Image.new('RGB', (TILE_W, TILE_H), (20, 20, 20)); t.paste(im, ((TILE_W - im.width) // 2, (TILE_H - im.height) // 2)); return t

def main():
    only = sys.argv[sys.argv.index('--only') + 1:] if '--only' in sys.argv else None
    src = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'sources.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    idx_p, emb_p = os.path.join(HERE, 'index.jsonl'), os.path.join(HERE, 'emb.npy')
    done = {json.loads(l)['source'] for l in open(idx_p, encoding='utf-8')} if os.path.exists(idx_p) else set()
    embs = [np.load(emb_p)] if os.path.exists(emb_p) else []
    import torch
    from transformers import CLIPModel, CLIPProcessor
    torch.set_num_threads(int(os.environ.get('BROLL_THREADS', '3')))
    model = CLIPModel.from_pretrained('openai/clip-vit-base-patch32').eval()
    proc = CLIPProcessor.from_pretrained('openai/clip-vit-base-patch32')
    for name, kind, ref, note in src:
        if name in done or (only and name not in only): continue
        dst = os.path.join(SCRATCH, f'broll_{name}.mp4')
        try:
            p = fetch(kind, ref, dst)
            w, h, fps, dur = probe(p)
            cuts, dur2 = cuts_of(p, fps)
            dur = min(dur, dur2) if dur2 > 1 else dur
            bounds = [0.0] + cuts + [dur]
            rows, tiles = [], []
            for a, b in zip(bounds, bounds[1:]):
                if b - a < 0.4: continue
                n = max(1, int((b - a) // 3.0))
                for k in range(n):
                    t = a + (b - a) * (k + 0.5) / n
                    im = frame(p, t, w, h)
                    if im is None: continue
                    rows.append({'source': name, 'kind': kind, 'ref': ref, 'note': note, 'shot_t0': round(a, 2), 'shot_t1': round(b, 2),
                                 't': round(t, 2), 'w': w, 'h': h, 'tile': len(tiles)})
                    tiles.append(tile(im))
            if not rows: print('no shots', name); continue
            with torch.no_grad():
                vecs = []
                for i in range(0, len(tiles), 32):
                    x = proc(images=tiles[i:i + 32], return_tensors='pt')
                    e = model.get_image_features(**x)
                    e = e if torch.is_tensor(e) else e.pooler_output
                    vecs.append(torch.nn.functional.normalize(e, dim=-1).numpy())
            E = np.concatenate(vecs).astype(np.float16)
            rws = (len(tiles) + COLS - 1) // COLS
            sheet = Image.new('RGB', (COLS * TILE_W, rws * TILE_H), (40, 40, 40))
            for i, t in enumerate(tiles): sheet.paste(t, ((i % COLS) * TILE_W, (i // COLS) * TILE_H))
            sheet.save(os.path.join(HERE, 'sheets', f'{name}.jpg'), quality=70)
            embs.append(E); np.save(emb_p, np.concatenate(embs))
            with open(idx_p, 'a', encoding='utf-8') as f:
                for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
            print(f'{name}: {dur:.0f} s, {len(cuts)} cuts, {len(rows)} rows', flush=True)
        except Exception as ex:
            print('FAILED', name, ex, flush=True)
        finally:
            if kind != 'file' and os.path.exists(dst): os.remove(dst)

if __name__ == '__main__':
    main()
