#!/usr/bin/env python3
"""Labels for batch 14 (white rounded box, black Montserrat ExtraBold), same style as batch 11/12."""
import importlib.util, shutil, os
S = '/tmp/claude-0/s/088234394265/scratchpad/'
spec = importlib.util.spec_from_file_location('g12', S + 'b14/tools/gfx12lib.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
B = S + 'b14/'
def L(c, name, lines, size, cyf=0.175):
    g.OUT = f'{B}{c}/gfx/'; os.makedirs(g.OUT, exist_ok=True); g.label_at(name, lines, size, cyf=cyf)
ENZ = [('lab_amylas.png', ['ALFA-AMYLAS']), ('lab_proteas.png', ['PROTEAS']), ('lab_lipas.png', ['LIPAS'])]
# C1 Tvättdagen
L('c1', 'lab_hook_H1.png', ['JAG FASADE FÖR', 'TVÄTTDAGEN'], 74)
L('c1', 'lab_hook_H2.png', ['”DU LÅNGKOKAR', 'KLÄDERNA I MÖGEL”'], 70)
L('c1', 'lab_hook_H3.png', ['TVÄTTAR DU HANDDUKARNA', 'TVÅ GÅNGER?'], 55)
L('c1', 'lab_danny.png', ['DANNY, TEKNIKER', 'I 19 ÅR'], 64)
for n, t in ENZ: L('c1', n, t, 78, cyf=0.42)
L('c1', 'lab_hink.png', ['UR EN MASKIN SOM', 'RENGJORDES VARJE MÅNAD'], 54)
# C2 Tre frågor
L('c2', 'lab_hook_H1.png', ['”FÖRSTÖR INTE DET', 'DÄR MASKINEN?”'], 70)
L('c2', 'lab_hook_H2.png', ['”RÄCKER INTE 90 GRADER', 'OCH ÄTTIKA?”'], 60)
L('c2', 'lab_hook_H3.png', ['”JAG HAR REDAN TESTAT', 'MASKINRENGÖRING”'], 64)
L('c2', 'lab_tekniker.png', ['TEKNIKER I 19 ÅR'], 70)
L('c2', 'lab_q1.png', ['FRÅGA 1'], 84); L('c2', 'lab_q2.png', ['FRÅGA 2'], 84); L('c2', 'lab_q3.png', ['FRÅGA 3'], 84)
L('c2', 'lab_hink.png', ['TRE ÅRS BELÄGGNING'], 66)
# C3 Såg ren ut
L('c3', 'lab_hook_H1.png', ['DEN SÅG REN UT'], 78)
L('c3', 'lab_hook_H2.png', ['REN MASKIN,', 'UNKNA HANDDUKAR?'], 70)
L('c3', 'lab_hook_H3.png', ['EN TABLETT,', 'ETT PROGRAM'], 74)
L('c3', 'lab_reparator.png', ['REPARATÖR I 19 ÅR'], 70)
for n, t in ENZ: L('c3', n, t, 78, cyf=0.42)
L('c3', 'lab_svart.png', ['UR EN MASKIN SOM', 'SÅG REN UT'], 64)
# C4 Tre tecken
L('c4', 'lab_hook_H1.png', ['3 TECKEN PÅ ATT', 'MASKINEN INTE ÄR TRASIG'], 60)
L('c4', 'lab_hook_H2.png', ['”MASKINEN ÄR', 'ALDRIG TRASIG”'], 72)
L('c4', 'lab_hook_H3.png', ['KOLLA DETTA INNAN', 'DU REKLAMERAR'], 70)
L('c4', 'lab_bobby.png', ['GARANTIINSPEKTÖR', 'I 10 ÅR'], 66)
L('c4', 'lab_t1.png', ['TECKEN 1', 'LUKTEN KOMMER TILLBAKA'], 56)
L('c4', 'lab_t2.png', ['TECKEN 2', 'HINNA I GUMMILISTEN'], 62)
L('c4', 'lab_t3.png', ['TECKEN 3', 'UNKNA HANDDUKAR'], 64)
for n, t in ENZ: L('c4', n, t, 78, cyf=0.42)
# C5 Tre medel
L('c5', 'lab_hook_H1.png', ['3 MEDEL,', 'SAMMA BELÄGGNING'], 70)
L('c5', 'lab_hook_H2.png', ['3 SÄTT ATT FÅ', 'BORT BELÄGGNING'], 68)
L('c5', 'lab_hook_H3.png', ['SÅ LÅNGT KOMMER DU'], 76)
L('c5', 'lab_hook_H3b.png', ['SÅ LÅNGT KOMMER DU', 'MED BUTIKENS TABLETT'], 60)
L('c5', 'lab_m1.png', ['1. ÄTTIKA'], 84); L('c5', 'lab_m2.png', ['2. BUTIKENS TABLETT'], 70); L('c5', 'lab_m3.png', ['3. ENZYMTABLETT'], 74)
L('c5', 'lab_reparator.png', ['REPARATÖR I 19 ÅR'], 70)
