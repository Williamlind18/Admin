import importlib.util, shutil
S = '/tmp/claude-0/s/088234394265/scratchpad/'
spec = importlib.util.spec_from_file_location('g12', S + 'b12c4/tools/gfx12lib.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
g.OUT = S + 'b12c4/gfx/'
g.label_at('lab_hook_H1.png', ['14 MIL.', 'INGET VAR TRASIGT.'], 70)
g.label_at('lab_hook_H2.png', ['3 SAKER ATT KOLLA', 'INNAN DU RINGER'], 64)
g.label_at('lab_hook_H3.png', ['KÖP INTE', 'NY MASKIN ÄN'], 70)
g.label_at('lab_k1.png', ['1', 'GUMMILISTEN'], 66)
g.label_at('lab_k2.png', ['2', 'TVÄTTMEDELSFACKET'], 62)
g.label_at('lab_k3.png', ['3', 'HANDDUKEN'], 66)
g.label_at('lab_atta.png', ['ÅTTA ÅR.', 'ETT PROGRAM.'], 70)
for n, t in (('lab_amylas.png', 'ALFA-AMYLAS'), ('lab_proteas.png', 'PROTEAS'), ('lab_lipas.png', 'LIPAS')):
    g.label_at(n, [t], 84, cyf=0.42)
shutil.copy(S + 'c1/gfx/offer.png', g.OUT + 'offer.png')
