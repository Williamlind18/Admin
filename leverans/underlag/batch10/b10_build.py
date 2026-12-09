"""Build one batch 10 ad: a new opening (new voice line over new footage, Swedish headline, captions in the
parent's style) spliced into the parent winner at its next line; the parent's body, ending and music run on unchanged.
usage: b10_build.py AD [--png T1,T2,...]  -> out/<AD>.mp4, out/<AD>.srt"""
import sys, os, json, subprocess, re, math, argparse
import numpy as np, soundfile as sf, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, B)
from cfg import *
SP = os.environ['SP']
FONT = f'{SP}/fonts/Montserrat-ExtraBold.ttf'
SR = 44100
CAP = {'video52': 38, 'video22': 59, 'b6c4': 38, 'video39': 56, 'mr9': 39}   # caption font px (measured)
RMBAND = {'video22': [0.255, 0.71], 'video39': [0.71], 'mr9': [0.75], 'b6c4': [0.75]}  # where the parent's hook text sits
PARRECT = {'video22': [[370, 445, 710, 535], [385, 1320, 700, 1415]]}          # fixed boxes where white text sits on white footage
WORDS = json.load(open(f'{B}/words.json'))                                     # take -> Scribe words


def probe(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                        '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().split(',')
    a, b = r[2].split('/'); return int(r[0]), int(r[1]), float(a) / float(b)


def load_audio(p, a=None, d=None):
    cmd = ['ffmpeg', '-v', 'error']
    if a is not None: cmd += ['-ss', f'{a:.4f}']
    cmd += ['-i', p]
    if d is not None: cmd += ['-t', f'{d:.4f}']
    cmd += ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    r = subprocess.run(cmd, capture_output=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)


def active_rms(x):
    blk = SR // 20; k = len(x) // blk
    e = np.sqrt((x[:k * blk].reshape(k, blk, 2) ** 2).mean(axis=(1, 2)) + 1e-12)
    thr = np.percentile(e, 90) * 0.25
    return float(np.sqrt((e[e > thr] ** 2).mean()))


# ---------------------------------------------------------------- audio
def find_repeat(bedname, need, mono):
    """a later spot where the music repeats its opening bars: chroma + onset similarity of bed 0.6-3.0 s against
    every later offset (coarse), then waveform correlation within +-40 ms (fine). Cached per bed."""
    import librosa
    cache = f'{B}/music/repeats.json'
    db = json.load(open(cache)) if os.path.exists(cache) else {}
    key = f'{bedname}|{need:.2f}'
    if key in db: return db[key]
    sr2 = 22050; y = librosa.resample(mono.astype(np.float32), orig_sr=SR, target_sr=sr2); hop = 512
    ch = librosa.feature.chroma_cqt(y=y, sr=sr2, hop_length=hop); on = librosa.onset.onset_strength(y=y, sr=sr2, hop_length=hop)
    fr = lambda t: int(round(t * sr2 / hop)); a0, a1 = fr(0.6), fr(3.0); A = ch[:, a0:a1]
    best = (-9, None)
    for P in np.arange(need, len(y) / sr2 - 6, hop / sr2):
        b0 = fr(0.6 + P); Bm = ch[:, b0:b0 + (a1 - a0)]
        if Bm.shape[1] < a1 - a0: break
        cc = np.mean(np.sum(A * Bm, 0) / (np.linalg.norm(A, axis=0) * np.linalg.norm(Bm, axis=0) + 1e-9))
        oc = np.corrcoef(on[a0:a1], on[b0:b0 + (a1 - a0)])[0, 1]
        if cc + oc > best[0]: best = (cc + oc, P)
    seg = mono[int(0.6 * SR):int(3.0 * SR)]; fine = (-2, best[1])
    for d in np.arange(-0.04, 0.04, 1 / SR * 4):
        j = int((0.6 + best[1] + d) * SR); x = mono[j:j + len(seg)]
        c = np.dot(seg, x) / (np.linalg.norm(seg) * np.linalg.norm(x) + 1e-9)
        if c > fine[0]: fine = (c, best[1] + d)
    db[key] = [float(fine[1]), float(best[0] / 2)]; json.dump(db, open(cache, 'w'), indent=1)
    return db[key]



def build_audio(ad):
    a = ADS[ad]; p = PAR[a['par']]; t = timing(ad)
    take = f'{B}/takes/{a["take"]}.mp3'
    v = load_audio(take, max(0, a['s'] - 0.03), a['e'] - a['s'] + 0.11)
    fade = int(0.03 * SR); v[:fade] *= np.linspace(0, 1, fade)[:, None]; v[-fade:] *= np.linspace(1, 0, fade)[:, None]
    par = load_audio(p['file'])
    # voice level: match the parent's own hook voice (0 .. onset)
    gv = active_rms(par[:int(p['onset'] * SR)]) / active_rms(v)
    v *= gv
    Ao = t['Ao']; n_open = int(round(Ao * SR)); xf = int(0.03 * SR)
    # music under the opening: bed time tau = out_t - shift (parent time); before 1.0 s use a later repeat of the phrase
    bed = load_audio(f'{B}/{p["bed"]}') * p['gm']
    taus = (np.arange(n_open + xf) / SR) - t['shift']
    mus = np.zeros((n_open + xf, 2))
    tx, xw = 1.0, 0.4
    loop = taus[0] < 0
    if loop:
        P, best = find_repeat(p['bed'], max(0.0, 0.6 - taus[0]), bed.mean(1))
    idx_main = (taus * SR).astype(int)
    ok = (idx_main >= 0) & (idx_main < len(bed))
    main = np.zeros_like(mus); main[ok] = bed[idx_main[ok]]
    if loop:
        idx_alt = ((taus + P) * SR).astype(int); ok2 = (idx_alt >= 0) & (idx_alt < len(bed))
        alt = np.zeros_like(mus); alt[ok2] = bed[idx_alt[ok2]]
        w = np.clip((taus - (tx - xw)) / xw, 0, 1)[:, None]   # 0 -> alt, 1 -> main
        w = 0.5 - 0.5 * np.cos(np.pi * w)
        mus = alt * (1 - w) + main * w
        print(f'  music: repeat of the opening bars at +{P:.3f}s (chroma/onset match {best:.2f}) cross-faded back at bed {tx}s')
    else:
        mus = main
    op = mus.copy()
    s0 = int(LEAD * SR); op[s0:s0 + len(v)] += v[:max(0, min(len(v), len(op) - s0))]
    rest = par[int(p['Ta'] * SR) - xf:]
    w = np.linspace(0, 1, xf)[:, None]
    out = np.concatenate([op[:n_open - xf], op[n_open - xf:n_open] * (1 - w) + rest[:xf] * w, rest[xf:]])
    print(f'  voice gain {20*np.log10(gv):+.1f} dB, opening {Ao:.2f}s, parent audio from {p["Ta"]:.2f}s')
    return out


# ---------------------------------------------------------------- text
def cap_chunks(ad):
    a = ADS[ad]; t = timing(ad)
    ws = [w for w in WORDS[a['take']] if w['text'] != '[confident]' and a['s'] - 0.05 <= w['start'] < a['e'] - 0.02]
    off = LEAD - a['s']
    words = [(w['text'], w['start'] + off, w['end'] + off) for w in ws]
    chunks, cur = [], []
    if ad in CHUNKS:
        sizes = [len(c.split()) for c in CHUNKS[ad].split('|')]
        assert sum(sizes) == len(words), (ad, sum(sizes), len(words))
        k = 0
        for n in sizes:
            chunks.append(words[k:k + n]); k += n
            got = ' '.join(x[0] for x in chunks[-1]).rstrip(',.:!'); want = CHUNKS[ad].split('|')[len(chunks) - 1].rstrip(',.:!')
            assert got.rstrip('?') == want.rstrip('?'), (ad, got, want)
        words = []
    for k, (tx, s, e) in enumerate(words):
        cur.append((tx, s, e))
        txt = ' '.join(x[0] for x in cur)
        nxt = words[k + 1][0] if k + 1 < len(words) else None
        brk = (tx[-1] in ',.?:!' or len(cur) == 3 or (nxt and len(txt) + 1 + len(nxt) > 18)
               or (nxt and len(cur) == 2 and len(nxt) > 9))
        if brk or nxt is None:
            chunks.append(cur); cur = []
    out = []
    for i, c in enumerate(chunks):
        s = c[0][1]; e = chunks[i + 1][0][1] if i + 1 < len(chunks) else c[-1][2] + 0.25
        txt = ' '.join(x[0] for x in c).rstrip(',.:')
        if txt.endswith('?') is False: txt = txt.rstrip('?')
        out.append((s, e, txt))
    return out


def draw_caption(img, txt, par, W, H):
    p = PAR[par]; size = CAP[par]
    f = ImageFont.truetype(FONT, int(round(size)))
    d = ImageDraw.Draw(img)
    st = max(2, int(round(size * 0.1)))
    b = d.textbbox((0, 0), txt, font=f, stroke_width=st)
    x = (W - (b[2] - b[0])) / 2 - b[0]
    hb = f.getbbox('Hg'); cy = p['cap_y'] * H
    y = cy - (hb[1] + hb[3]) / 2
    d.text((x, y), txt, font=f, fill=(255, 255, 255), stroke_width=st, stroke_fill=(0, 0, 0))


def headline_layer(txt, W, H):
    Z = 2; size = 0.040 * H * Z
    f = ImageFont.truetype(FONT, int(size))
    maxw = 0.86 * W * Z
    d0 = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    words = txt.split(); lines = [txt]
    if d0.textlength(txt, font=f) > maxw - size:
        best = None
        for k in range(1, len(words)):
            l1, l2 = ' '.join(words[:k]), ' '.join(words[k:])
            m = max(d0.textlength(l1, font=f), d0.textlength(l2, font=f))
            if best is None or m < best[0]: best = (m, [l1, l2])
        lines = best[1]
        while max(d0.textlength(l, font=f) for l in lines) > maxw - size:
            size *= 0.95; f = ImageFont.truetype(FONT, int(size))
    hb = f.getbbox('HÅ'); capH = hb[3] - f.getbbox('H')[1]
    lh = size * 1.18; padx, pady = size * 0.55, size * 0.42
    tw = max(d0.textlength(l, font=f) for l in lines)
    bw = tw + 2 * padx; bh = capH + (len(lines) - 1) * lh + 2 * pady
    lay = Image.new('RGBA', (W * Z, H * Z), (0, 0, 0, 0))
    cy = 0.175 * H * Z; x0 = (W * Z - bw) / 2; y0 = cy - bh / 2
    sh = Image.new('RGBA', lay.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + size * 0.08, x0 + bw, y0 + bh + size * 0.08], radius=size * 0.32, fill=(0, 0, 0, 70))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(size * 0.18)))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=size * 0.32, fill=(255, 255, 255, 255))
    top = f.getbbox('H')[1]
    for i, l in enumerate(lines):
        lw = d.textlength(l, font=f)
        d.text(((W * Z - lw) / 2, y0 + pady + i * lh - top), l, font=f, fill=(0, 0, 0, 255))
    return np.asarray(lay.resize((W, H), Image.LANCZOS)).astype(np.float32)


def comp(frame, layer):
    a = layer[:, :, 3:4] / 255.0
    return (layer[:, :, :3] * a + frame.astype(np.float32) * (1 - a)).round().clip(0, 255).astype(np.uint8)


# ---------------------------------------------------------------- video
def read_all(p, W, H):
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = W * H * 3; out = []
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        out.append(np.frombuffer(b, np.uint8).reshape(H, W, 3))
    return out


def fit_frame(img, W, H, crop=None):
    if crop:
        h, w = img.shape[:2]
        img = np.ascontiguousarray(img[int(crop[1] * h):int(crop[3] * h), int(crop[0] * w):int(crop[2] * w)])
    h, w = img.shape[:2]
    if abs(w / h - W / H) < 0.02:
        return cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA if w > W else cv2.INTER_CUBIC)
    if w / h > W / H + 0.02 and w / h < 1.0:   # 4:5 and similar: fit width on a blurred copy of itself
        bg = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)
        bg = cv2.GaussianBlur(bg, (0, 0), 25) * 0.55
        nh = int(round(h * W / w)); fg = cv2.resize(img, (W, nh), interpolation=cv2.INTER_CUBIC)
        y = (H - nh) // 2; bg = bg.astype(np.uint8); bg[y:y + nh] = fg; return bg
    s = max(W / w, H / h); nw, nh = int(round(w * s)), int(round(h * s))
    r = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_CUBIC)
    x, y = (nw - W) // 2, (nh - H) // 2
    return r[y:y + H, x:x + W]


def build(ad, pngs=None):
    a = ADS[ad]; p = PAR[a['par']]; t = timing(ad)
    W, H, fps = probe(p['file'])
    print(ad, a['par'], f'{W}x{H}@{fps:.3f}', {k: round(v, 2) for k, v in t.items()})
    Vo = t['Vo']; nV = int(round(Vo * fps))
    # opening shots
    shots = []; acc = 0.0
    for j, (src, s0, s1, sp) in enumerate(fit(ad)):
        f = f'{B}/shots/{ad}_{j}.mp4'; w, h, sf_ = probe(f)
        shots.append((acc, acc + (s1 - s0) / sp, read_all(f, w, h), sf_, sp, CROP.get((src, round(s0, 2))))); acc += (s1 - s0) / sp
    head = headline_layer(a['head'], W, H)
    caps = cap_chunks(ad)
    # parent frames from Tv
    rm_end = p['rm'][1] if p['rm'] else None
    out_dir = f'{B}/out'; os.makedirs(out_dir, exist_ok=True)
    tmpv = f'{out_dir}/{ad}_v.mp4'
    enc = None
    if not pngs:
        rate = {'1080': ['-crf', '19', '-maxrate', '2800k', '-bufsize', '5600k'], '720': ['-crf', '18', '-maxrate', '2400k', '-bufsize', '4800k']}
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', f'{fps}', '-i', '-',
                                '-c:v', 'libx264', *rate[str(W)], '-preset', 'medium', '-pix_fmt', 'yuv420p', tmpv], stdin=subprocess.PIPE)
    want = set(int(round(x * fps)) for x in pngs) if pngs else None

    def emit(i, fr):
        if enc: enc.stdin.write(np.ascontiguousarray(fr).tobytes())
        elif i in want: Image.fromarray(fr).save(f'{out_dir}/{ad}_f{i / fps:.2f}.png')

    for i in range(nV):
        tt = i / fps
        for st, en, frs, sfps, sp, crop in shots:
            if st <= tt < en or (tt >= en and (st, en) == shots[-1][:2]):
                k = min(len(frs) - 1, int((tt - st) * sp * sfps)); fr = fit_frame(frs[k], W, H, crop); break
        fr = comp(fr, head)
        img = Image.fromarray(fr)
        for s, e, txt in caps:
            if s <= tt < e: draw_caption(img, txt, a['par'], W, H)
        emit(i, np.asarray(img))
        if want is not None and i > max(want) + 2: return
    # parent part
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', p['file'], '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                          stdout=subprocess.PIPE)
    n = W * H * 3; skip = int(round(p['Tv'] * fps)); fi = 0; i = nV
    lama = None
    if rm_end:
        lama = clean_parent_window(ad, W, H, fps)
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        if fi < skip: fi += 1; continue
        fr = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        tp = p['Tv'] + (fi - skip) / fps; fi += 1
        tt = i / fps
        if lama is not None:
            k = fi - 1 - skip
            if k < len(lama): fr = lama[k]
        if tt < t['O'] + 0.2:
            img = Image.fromarray(np.array(fr))
            for s, e, txt in caps:
                if s <= tt < e: draw_caption(img, txt, a['par'], W, H)
            fr = np.asarray(img)
        emit(i, fr); i += 1
        if want is not None and i > max(want) + 2: break
    if enc:
        enc.stdin.close(); enc.wait()
        aud = build_audio(ad)
        sf.write(f'{out_dir}/{ad}_a.wav', aud, SR, subtype='FLOAT')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmpv, '-i', f'{out_dir}/{ad}_a.wav', '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{out_dir}/{ad}.mp4'], check=True)
        os.remove(tmpv)
        write_srt(ad, caps)
        print('  ->', f'{out_dir}/{ad}.mp4', f'{os.path.getsize(f"{out_dir}/{ad}.mp4")/1e6:.1f} MB')


def clean_parent_window(ad, W, H, fps):
    """the parent's own hook caption on the frames between Tv and the end of its hook line: LaMa away"""
    a = ADS[ad]; p = PAR[a['par']]
    cache = f'{B}/shots/rm_{a["par"]}.mp4'
    f0 = int(round(p['Tv'] * fps)); f1 = int(round(p['rm'][1] * fps)) + 1
    if not os.path.exists(cache):
        tmp = f'{B}/shots/rmtmp_{a["par"]}.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p['file'], '-vf', f'select=between(n\\,{f0}\\,{f1}),setpts=N/FRAME_RATE/TB', '-an',
                        '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', tmp], check=True)
        frs = read_all(tmp, W, H); masks = {}
        for f, img in enumerate(frs):
            r = []
            for yc in RMBAND[a['par']]:
                y0, y1 = int((yc - 0.05) * H), int((yc + 0.05) * H)
                band = img[y0:y1]; wh = (band.min(2) > 225).astype(np.uint8)
                wh = cv2.dilate(wh, np.ones((max(9, H // 140), max(25, W // 28)), np.uint8))
                nn, lab, st, _ = cv2.connectedComponentsWithStats(wh)
                for k in range(1, nn):
                    x, y, w, h, ar = st[k]
                    if w > 0.05 * W and h < 0.09 * H:
                        pad = W // 70
                        r.append([int(max(0, x - pad)), int(max(0, y0 + y - pad)), int(min(W, x + w + pad)), int(min(H, y0 + y + h + pad))])
            r += PARRECT.get(a['par'], [])
            if r: masks[str(f)] = r
        # hold each mask one frame either side
        held = {}
        for f in range(len(frs)):
            rr = []
            for g in (f - 1, f, f + 1):
                rr += masks.get(str(g), [])
            if rr: held[str(f)] = rr
        masks = held
        print(f'  parent {a["par"]}: frames {f0}-{f1} ({len(frs)}), masked {len(masks)}')
        json.dump(masks, open(cache + '.json', 'w'))
        subprocess.run(['python3', f'{os.environ["SK"]}/lama_inpaint.py', tmp, cache + '.json', cache, '--model',
                        f'{SP}/lama_model/big-lama.pt', '--crf', '12'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return read_all(cache, W, H)


def fmt(x):
    h = int(x // 3600); m = int(x % 3600 // 60); s = x - h * 3600 - m * 60
    return f'{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)) % 1000:03d}'


def write_srt(ad, caps):
    a = ADS[ad]; p = PAR[a['par']]; t = timing(ad)
    src = p['file'].replace('p_', 's_').replace('.mp4', '.srt')
    ws = [w for w in WORDS[a['take']] if w['text'] != '[confident]' and a['s'] - 0.05 <= w['start'] < a['e'] - 0.02]
    off = LEAD - a['s']; ev = []; cur = []
    for k, w in enumerate(ws):
        cur.append(w); line = ' '.join(x['text'] for x in cur)
        nxt = ws[k + 1]['text'] if k + 1 < len(ws) else None
        if nxt is None or w['text'][-1] in ',.?:!' or len(line) + 1 + len(nxt) > 42:
            ev.append((cur[0]['start'] + off, cur[-1]['end'] + off + 0.25, line)); cur = []
    for b in open(src, encoding='utf-8').read().strip().split('\n\n'):
        ln = b.split('\n')
        if len(ln) < 3: continue
        x, y = ln[1].split(' --> ')
        def pt(z):
            h, m, r = z.split(':'); s, ms = r.split(','); return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000
        s, e = pt(x), pt(y)
        if s < p['onset'] - 0.15: continue
        ev.append((s + t['shift'], e + t['shift'], ' '.join(ln[2:])))
    ev.sort()
    for i in range(len(ev) - 1):
        if ev[i][1] > ev[i + 1][0] - 0.001: ev[i] = (ev[i][0], ev[i + 1][0] - 0.001, ev[i][2])
    with open(f'{B}/out/{ad}.srt', 'w', encoding='utf-8') as f:
        for i, (s, e, txt) in enumerate(ev, 1): f.write(f'{i}\n{fmt(s)} --> {fmt(e)}\n{txt}\n\n')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('ad'); ap.add_argument('--png')
    x = ap.parse_args()
    build(x.ad, [float(v) for v in x.png.split(',')] if x.png else None)
