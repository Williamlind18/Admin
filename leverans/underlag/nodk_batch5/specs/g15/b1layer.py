"""'Inget slipande' badge text in NO/DA, same style as the Swedish v49_badges2.py (gradient words, white stroke, shadow)."""
import sys, os
sys.path.insert(0, '/tmp/claude-0/s/088234394265/scratchpad/nodk5/tools')
from gfx5 import *
import numpy as np
from PIL import Image
def grad_word(txt, f, top, bot, stroke=3):
    m = text_layer(txt, f, fill=(255, 255, 255, 255), pad=10)
    a = np.asarray(m)[:, :, 3].astype(np.float32) / 255
    h = a.shape[0]; t = np.linspace(0, 1, h)[:, None, None]
    col = np.array(top)[None, None, :] * (1 - t) + np.array(bot)[None, None, :] * t
    fill = np.dstack([np.broadcast_to(col, a.shape + (3,)), a * 255]).astype(np.uint8)
    st = text_layer(txt, f, fill=(255, 255, 255, 255), stroke=stroke, stroke_fill=(255, 255, 255, 255), pad=10)
    out = Image.new('RGBA', st.size, (0, 0, 0, 0)); out.alpha_composite(st)
    out.alpha_composite(Image.fromarray(fill), ((st.width - m.width) // 2, (st.height - m.height) // 2)); return out
for L, (w1t, w2t) in dict(no=('Ikke', 'slipende'), da=('Ikke', 'slibende')).items():
    f = font('mont_i', 40, 800); cap = cap_height(f); f = font('mont_i', 40 * 33 / cap, 800)
    w1 = grad_word(w1t, f, (98, 190, 55), (40, 130, 30)); w2 = grad_word(w2t, f, (40, 140, 225), (20, 80, 170))
    sp = 8; lay = Image.new('RGBA', (w1.width + w2.width + sp, max(w1.height, w2.height)), (0, 0, 0, 0))
    lay.alpha_composite(w1, (0, 0)); lay.alpha_composite(w2, (w1.width + sp - 6, 0))
    x0, y0, x1, y1 = ink_bbox(lay); lay = lay.crop((x0 - 4, y0 - 4, x1 + 4, y1 + 4))
    if lay.width > 330: s = 330 / lay.width; lay = lay.resize((330, int(lay.height * s)), Image.LANCZOS)
    sh, m = shadow(lay, radius=3, offset=(1, 2), opacity=0.35)
    sh.save(f'g15/b1_{L}.png'); print(L, sh.size)
