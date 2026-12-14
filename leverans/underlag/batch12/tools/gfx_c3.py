import importlib.util, shutil
S = '/tmp/claude-0/s/088234394265/scratchpad/'
spec = importlib.util.spec_from_file_location('g12', S + 'b12c3/tools/gfx12lib.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
g.OUT = S + 'b12c3/gfx/'
g.label_at('lab_hook_H1.png', ['LAKAN TVÅ GÅNGER', 'I VECKAN'], 70)
g.label_at('lab_hook_H2.png', ['DET INGEN BERÄTTAR'], 70)
g.label_at('lab_hook_H3.png', ['DET ÄR INTE DU.', 'DET ÄR MASKINEN.'], 70)
g.label_at('lab_tvatteri.png', ['TVÄTTERI I 22 ÅR'], 72)
g.label_at('lab_aldrig.png', ['DET VAR ALDRIG DIG', 'DET VAR FEL PÅ'], 64)
for n, t in (('lab_amylas.png', 'ALFA-AMYLAS'), ('lab_proteas.png', 'PROTEAS'), ('lab_lipas.png', 'LIPAS')):
    g.label_at(n, [t], 84, cyf=0.42)
shutil.copy(S + 'c1/gfx/offer.png', g.OUT + 'offer.png')
