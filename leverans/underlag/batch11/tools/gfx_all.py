#!/usr/bin/env python3
"""Labels for C2–C5 (same style as C1), offer/endcard copied from C1."""
import importlib.util, shutil, sys
S = '/tmp/claude-0/s/088234394265/scratchpad/'
spec = importlib.util.spec_from_file_location('g', S + 'c1/tools/gfx.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
L = {
 'c3': {'lab_hook_H1.png': (['MER SKÖLJMEDEL,', 'SÄMRE LUKT'], 76), 'lab_hook_H2.png': (['DRA UT FACKET', 'I KVÄLL'], 80),
        'lab_hook_H3.png': (['HUR MYCKET', 'SKÖLJMEDEL?'], 80), 'lab_x1.png': (['DRA UT FACKET'], 80)},
 'c2': {'lab_hook_H1.png': (['DU HAR INGEN HUND'], 80), 'lab_hook_H2.png': (['INNAN FÖRSTA', 'TVÄTTEN'], 80),
        'lab_hook_H3.png': (['INGEN ÖPPNADE', 'TVÄTTMASKINEN'], 80), 'lab_x1.png': (['TITTA I VECKET'], 80)},
 'c5': {'lab_hook_H1.png': (['JAG SKULLE', 'BEVISA BLUFFEN'], 80), 'lab_hook_H2.png': (['UR EN ”REN” MASKIN'], 80),
        'lab_hook_H3.png': (['TRE AV TRE:', 'SAMMA ÄMNE'], 80), 'lab_x1.png': (['UTAN TABLETT'], 84), 'lab_x2.png': (['MED TABLETT'], 84)},
 'c4': {'lab_hook_H1.png': (['PARFYMFRITT', 'PÅ 40 GRADER'], 80), 'lab_hook_H2.png': (['NYTVÄTTAD', 'MEN SUR'], 80),
        'lab_hook_H3.png': (['NYTVÄTTAT MEN', 'LUKTAR KÄLLARE'], 80), 'lab_x1.png': (['VÄLLING · GRÖT · MJÖLK'], 72),
        'lab_x2.png': (['KÖRS I TOM MASKIN'], 80)},
}
for c, labs in L.items():
    g.OUT = f'{S}{c}/gfx/'
    for n, (lines, size) in labs.items(): g.label(n, lines, size)
    for f in ('offer.png', 'endcard.png'): shutil.copy(f'{S}c1/gfx/{f}', g.OUT + f)
