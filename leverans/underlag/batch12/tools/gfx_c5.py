import importlib.util, shutil
S = '/tmp/claude-0/s/088234394265/scratchpad/'
spec = importlib.util.spec_from_file_location('g12', S + 'b12c5/tools/gfx12lib.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
g.OUT = S + 'b12c5/gfx/'
g.label_at('lab_hook_H1.png', ['JAG HAR ALDRIG', 'VÅGAT SÄGA DET'], 70)
g.label_at('lab_hook_H2.png', ['DU KÄNNER INTE', 'DITT EGET HEM'], 70)
g.label_at('lab_hook_H3.png', ['TESTET SOM', 'AVSLÖJAR DET'], 70)
g.label_at('lab_nasan.png', ['NÄSAN VÄNJER SIG'], 70)
g.label_at('lab_steg1.png', ['1', 'TA EN REN HANDDUK'], 60)
g.label_at('lab_steg2.png', ['2', 'BLÖT ETT HÖRN', 'I VARMT VATTEN'], 60)
g.label_at('lab_steg3.png', ['3', 'LUKTA'], 70)
g.label_at('lab_mamma.png', ['ETT TILL DIG.', 'ETT TILL MAMMA.'], 66)
g.label_at('lab_amylas.png', ['ALFA-AMYLAS'], 84, cyf=0.42)
shutil.copy(S + 'c1/gfx/offer.png', g.OUT + 'offer.png')
