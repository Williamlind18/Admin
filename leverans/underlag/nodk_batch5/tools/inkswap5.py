#!/usr/bin/env python3
"""Swap dark text on moving cards/labels (batch 5): per frame, find the Swedish text block by multi-scale template
matching (also horizontally squashed, for card flips), inpaint its ink (cv2 TELEA) and write the new text at the
same place and scale.  Output: overlay_bake sequences (full-frame RGBA PNG per frame) + spec.json.
usage: inkswap5.py SRC.mp4 SPEC.json LANG OUTDIR [--only NAME]
SPEC items: {name, t0, t1, ref (sec), box [x0,y0,x1,y1] around the Swedish text in the ref frame, sv "L1|L2",
             no "..", da "..", font (path), roi [x0,y0,x1,y1] (search area, default whole frame), thr (0.55),
             multi (max matches per frame, default 1), sx [1,.8,.6,.45,.3], sc [.85,.92,1,1.08,1.16], inkd (55)}"""
import json, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
src, specp, lang, od = sys.argv[1:5]
only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
dbg = '--debug' in sys.argv
o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                               '-of', 'json', src], capture_output=True, text=True).stdout)['streams'][0]
W, H = o['width'], o['height']; FPS = eval(o['r_frame_rate'])
def grab(t0, n):
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{t0:.4f}', '-i', src, '-frames:v', str(n), '-f', 'rawvideo',
                          '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    out = []
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        out.append(np.frombuffer(b, np.uint8).reshape(H, W, 3).copy())
    return out
def FNT(path, size, wght=None):
    f = ImageFont.truetype(path, size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f
def tracked_w(txt, f, tr):
    return sum(f.getlength(c) for c in txt) + tr * (len(txt) - 1)
def bb(s, f):
    l, t, r, b = f.getbbox(s); return r - l, b - t, l, t
spec = json.load(open(specp))
allitems = []
for it in spec['items']:
    if only and it['name'] != only: continue
    F = it.get('font', '/tmp/claude-0/s/088234394265/scratchpad/fonts/Montserrat-ExtraBold.ttf')
    ref = grab(it['ref'], 1)[0]; g = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY)
    if it.get('light'): g = 255 - g
    x0, y0, x1, y1 = it['box']; crop = g[y0:y1, x0:x1].astype(int)
    bg = np.median(crop); ink = crop < bg - it.get('inkd', 55)
    ys, xs = np.where(ink)
    tx0, ty0, tx1, ty1 = x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1   # tight ink box
    P = 4; tx0, ty0, tx1, ty1 = tx0 - P, ty0 - P, tx1 + P, ty1 + P
    T = g[ty0:ty1, tx0:tx1]; tw, th = tx1 - tx0, ty1 - ty0
    col = np.median(ref[y0:y1, x0:x1][ink], 0).astype(int).tolist()   # ink colour (BGR)
    # line bands in the template
    ink2 = (T.astype(int) < bg - it.get('inkd', 55))
    rows = np.where(ink2.sum(1) > 0)[0]; bands, cur = [], [rows[0]]
    for r in rows[1:]:
        if r - cur[-1] > 2: bands.append(cur); cur = [r]
        else: cur.append(r)
    bands.append(cur)
    merged = []
    for b_ in bands:
        if merged and len(merged[-1]) < 0.5 * len(b_) and b_[0] - merged[-1][-1] < 0.8 * len(b_): merged[-1] = merged[-1] + b_
        else: merged.append(b_)
    bands = merged
    svl, nl = it['sv'].split('|'), it[lang].split('|')
    if len(bands) != len(svl):
        n = len(svl); step = (rows[-1] - rows[0] + 1) / n
        bands = [list(range(int(rows[0] + k * step + 0.12 * step), int(rows[0] + (k + 1) * step - 0.12 * step) + 1)) for k in range(n)]
    f100 = FNT(F, 100, it.get('wght')); lay = []
    for b_, s_, n_ in zip(bands, svl, nl):
        hh = b_[-1] - b_[0] + 1; cols = np.where(ink2[b_[0]:b_[-1] + 1].any(0))[0]
        rh = bb(s_.replace('Ö', 'O').replace('Ä', 'A').replace('Å', 'A'), f100)[1]
        sz = 100 * hh / max(1, rh)
        szw = 100 * (cols[-1] - cols[0] + 1) / bb(s_, f100)[0]
        if it.get('size'): sz = it['size']
        if it.get('track') == 'auto':
            fz = FNT(F, max(6, int(round(sz))), it.get('wght'))
            nat = sum(fz.getlength(c) for c in s_); it['track'] = ((cols[-1] - cols[0] + 1) - nat) / max(1, len(s_) - 1)
            print('  auto track', round(it['track'], 1), 'size', round(sz, 1))
        elif not it.get('track'):
            sz = min(sz, szw) if abs(sz - szw) / szw > 0.15 else (sz + szw) / 2
        lay.append(dict(t=n_, sz=sz, cy=(b_[0] + b_[-1]) / 2, cx=(cols[0] + cols[-1]) / 2))
    maxw = it.get('maxw', tw * 1.12)
    if len(lay) > 1 and max(L['sz'] for L in lay) / min(L['sz'] for L in lay) < 1.25:
        m = float(np.median([L['sz'] for L in lay]))
        for L in lay: L['sz'] = m
    for L in lay:
        while (tracked_w(L['t'], FNT(F, max(6, int(L['sz'] * 2)), it.get('wght')), it.get('track', 0) * 2) if it.get('track') else bb(L['t'], FNT(F, max(6, int(L['sz'] * 2)), it.get('wght')))[0]) / 2 > maxw: L['sz'] *= 0.97
    cxm = float(np.mean([L['cx'] for L in lay])) if it.get('center', True) else None
    print(it['name'], lang, 'tmpl', (tx0, ty0, tw, th), 'col', col, 'layout', [(L['t'], round(L['sz'], 1)) for L in lay])
    dref = float(np.percentile(T.astype(int), 70) - np.percentile(T.astype(int), 3))
    lx = float(np.where(ink2.any(0))[0][0])
    allitems.append(dict(it=it, T=T, tw=tw, th=th, col=col, lay=lay, F=F, bg=bg, cxm=cxm, dref=dref, lx=lx))

def text_patch(A, s, sx):
    """RGBA text at reference scale*s, squashed by sx, canvas (1.6*tw*s*sx, th*s) centred on the template, drawn at 2x."""
    k = 2; E = 1.6; Wp, Hp = int(round(A['tw'] * s * k * E)), int(round(A['th'] * s * k))
    im = Image.new('RGBA', (Wp, Hp), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    b, gg, r = A['col']; ox = (E - 1) / 2 * A['tw'] * s * k
    it = A['it']; tr = it.get('track', 0) * s * k; wg = it.get('wght')
    for L in A['lay']:
        f = FNT(A['F'], max(6, int(round(L['sz'] * s * k))), wg)
        w_, h_, l_, t_ = bb(L['t'], f); hH, _, _, tH = bb('H', f)
        if tr: w_ = tracked_w(L['t'], f, tr); l_ = 0
        if it.get('align') == 'left': x = ox + A['lx'] * s * k - l_
        else:
            cx = ox + (A['cxm'] if A['cxm'] is not None else L['cx']) * s * k; x = cx - w_ / 2 - l_
        y = L['cy'] * s * k - hH / 2 - tH
        if tr:
            for c in L['t']: d.text((x, y), c, font=f, fill=(r, gg, b, 255)); x += f.getlength(c) + tr
        else: d.text((x, y), L['t'], font=f, fill=(r, gg, b, 255))
    im = im.resize((max(1, int(round(A['tw'] * s * sx * E))), max(1, int(round(A['th'] * s)))), Image.LANCZOS)
    return np.asarray(im)

os.makedirs(od, exist_ok=True)
specout = os.path.join(od, 'spec.json'); so = json.load(open(specout)) if os.path.exists(specout) else dict(items=[])
for A in allitems:
    it = A['it']; f0 = int(round(it['t0'] * FPS)); f1 = int(round(it['t1'] * FPS))
    frs = grab(f0 / FPS, f1 - f0)
    d = os.path.join(od, it['name']); os.makedirs(d, exist_ok=True)
    for fn in os.listdir(d): os.remove(os.path.join(d, fn))
    rx0, ry0, rx1, ry1 = it.get('roi', [0, 0, W, H]); thr = it.get('thr', 0.55); hits = 0
    for i, fr in enumerate(frs):
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        if it.get('light'): g = 255 - g
        sub = g[ry0:ry1, rx0:rx1]
        cands = []; bestany = 0.0
        for s in it.get('sc', [0.85, 0.92, 1.0, 1.08, 1.16]):
          for ang in it.get('angles', [0]):
            for sx in it.get('sx', [1.0, 0.8, 0.6, 0.45, 0.3]):
                tw_, th_ = max(4, int(round(A['tw'] * s * sx))), max(4, int(round(A['th'] * s)))
                if tw_ >= sub.shape[1] or th_ >= sub.shape[0]: continue
                Tt = cv2.resize(A['T'], (tw_, th_), interpolation=cv2.INTER_AREA)
                if ang:
                    c_ = np.cos(np.radians(ang)); s_ = np.sin(np.radians(ang)); nw = int(abs(tw_ * c_) + abs(th_ * s_)) + 2; nh = int(abs(tw_ * s_) + abs(th_ * c_)) + 2
                    Mr = cv2.getRotationMatrix2D((tw_ / 2, th_ / 2), ang, 1.0); Mr[0, 2] += (nw - tw_) / 2; Mr[1, 2] += (nh - th_) / 2
                    Tt = cv2.warpAffine(Tt, Mr, (nw, nh), borderValue=int(np.median(A['T']))); tw_, th_ = nw, nh
                    if tw_ >= sub.shape[1] or th_ >= sub.shape[0]: continue
                r = cv2.matchTemplate(sub, Tt, cv2.TM_CCOEFF_NORMED)
                for _ in range(it.get('multi', 1)):
                    _, mv, _, ml = cv2.minMaxLoc(r); bestany = max(bestany, mv)
                    if mv < thr: break
                    cands.append((mv, ml[0] + rx0, ml[1] + ry0, tw_, th_, s, sx, ang))
                    cv2.rectangle(r, (max(0, ml[0] - tw_ // 2), max(0, ml[1] - th_ // 2)), (ml[0] + tw_ // 2, ml[1] + th_ // 2), -1, -1)
        cands.sort(key=lambda c: -c[0]); keep = []
        for c in cands:   # non-max suppression across scales
            if all(abs(c[1] + c[3] / 2 - k[1] - k[3] / 2) > 0.5 * max(c[3], k[3]) or abs(c[2] + c[4] / 2 - k[2] - k[4] / 2) > 0.5 * max(c[4], k[4]) for k in keep):
                keep.append(c)
            if len(keep) >= it.get('multi', 1): break
        out = np.zeros((H, W, 4), np.uint8)
        if not keep and dbg: print('  miss', it['name'], round((f0 + i) / FPS, 3), 'best', round(bestany, 3))
        for (mv, x, y, w_, h_, s, sx, ang) in keep:
            px, py = it.get('inkpad', [3, 3]); ex = int(0.3 * w_) + px
            X0, Y0, X1, Y1 = max(0, x - ex), max(0, y - py), min(W, x + w_ + ex), min(H, y + h_ + py)
            cr = fr[Y0:Y1, X0:X1].copy(); gc = cv2.cvtColor(cr, cv2.COLOR_BGR2GRAY).astype(int)
            if it.get('light'): gc = 255 - gc
            box = np.zeros(gc.shape, np.uint8); box[:, max(0, x - px - X0):min(gc.shape[1], x + w_ + px - X0)] = 1
            sel = gc[box > 0]
            bgl = np.percentile(sel, 70); ink = ((gc < bgl - it.get('inkd', 55) * 0.8) & (box > 0)).astype(np.uint8)
            ink = cv2.dilate(ink, np.ones((3, 3), np.uint8), iterations=2)
            cl = cv2.inpaint(cr, ink * 255, 3, cv2.INPAINT_TELEA)
            tp = text_patch(A, s, sx)
            if ang:
                c_ = np.cos(np.radians(ang)); s_ = np.sin(np.radians(ang)); th0, tw0 = tp.shape[:2]
                nw = int(abs(tw0 * c_) + abs(th0 * s_)) + 2; nh = int(abs(tw0 * s_) + abs(th0 * c_)) + 2
                Mr = cv2.getRotationMatrix2D((tw0 / 2, th0 / 2), ang, 1.0); Mr[0, 2] += (nw - tw0) / 2; Mr[1, 2] += (nh - th0) / 2
                tp = cv2.warpAffine(np.ascontiguousarray(tp), Mr, (nw, nh), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
            tp = tp.astype(np.float32); ph, pw = tp.shape[:2]
            fade = float(np.clip((np.percentile(sel, 70) - np.percentile(sel, 3)) / max(1.0, A['dref']), 0.25, 1.0))
            tp[:, :, 3] *= fade if fade < 0.85 else 1.0
            ox, oy = x - X0 + (w_ - pw) // 2, y - Y0 + (h_ - ph) // 2
            a0x, a0y = max(0, ox), max(0, oy); a1x, a1y = min(cl.shape[1], ox + pw), min(cl.shape[0], oy + ph)
            if a1x > a0x and a1y > a0y:
                t_ = tp[a0y - oy:a1y - oy, a0x - ox:a1x - ox]; al = t_[:, :, 3:4] / 255.0
                cl[a0y:a1y, a0x:a1x] = (cl[a0y:a1y, a0x:a1x] * (1 - al) + t_[:, :, 2::-1] * al).astype(np.uint8)
            # alpha: changed pixels (ink area + new text), feathered
            chg = cv2.dilate(((np.abs(cl.astype(int) - cr.astype(int)).max(2) > 2) | (ink > 0)).astype(np.uint8), np.ones((3, 3), np.uint8))
            al8 = cv2.GaussianBlur(chg.astype(np.float32) * 255, (3, 3), 0).astype(np.uint8)
            sub = out[Y0:Y1, X0:X1]; m_ = al8 > sub[:, :, 3]
            sub[:, :, :3][m_] = cl[m_]; sub[:, :, 3] = np.maximum(sub[:, :, 3], al8)
            hits += 1
        cv2.imwrite(os.path.join(d, f'{i:04d}.png'), out)
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(specout))))
    pat = os.path.relpath(os.path.join(os.path.abspath(d), '%04d.png'), root)
    so['items'] = [x for x in so['items'] if x['pattern'] != pat]
    so['items'].append(dict(kind='seq', pattern=pat, n=len(frs), t0=round(f0 / FPS, 4), t1=round(f1 / FPS, 4)))
    print(it['name'], lang, 'frames', len(frs), 'matches', hits)
json.dump(so, open(specout, 'w'), indent=1)
