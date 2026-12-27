import importlib.util, shutil
S = '/tmp/claude-0/s/088234394265/scratchpad/'
spec = importlib.util.spec_from_file_location('g12', S + 'b12c2/tools/gfx12lib.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
g.OUT = S + 'b12c2/gfx/'
SRC = 'Källa: Applied and Environmental Microbiology, 2012'
g.label_at('lab_hook_H1.png', ['SUR INNAN DEN', 'HUNNIT TORKA?'], 70)
g.label_at('lab_hook_H2.png', ['HON SLUTADE', 'TORKTUMLA'], 70)
g.label_src('lab_hook_H3.png', ['BAKTERIEN BAKOM', 'SUR TVÄTT'], 66, SRC, src_size=28)
g.label_src('lab_forskare.png', ['EN BAKTERIE', 'PEKAS UT SOM BOVEN'], 60, SRC, src_size=28)
g.label_at('lab_test.png', ['TESTA I KVÄLL:', 'BLÖT ETT HÖRN', 'I VARMT VATTEN'], 56)
g.label_at('lab_hink.png', ['UR EN FEM ÅR', 'GAMMAL MASKIN'], 60)
shutil.copy(S + 'c1/gfx/offer.png', g.OUT + 'offer.png')
