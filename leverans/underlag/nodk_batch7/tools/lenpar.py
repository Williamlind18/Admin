#!/usr/bin/python3
"""Per-sentence length of the existing NO/DA parent voice vs the Swedish (from caption spans), with syllable counts."""
import sys, re, numpy as np
sys.path.insert(0, '/tmp/claude-0/s/088234394265/scratchpad/nodk7/tools'); sys.path.insert(0, '/tmp/claude-0/s/088234394265/scratchpad/nodk7')
import srtalign, manus
from cfg10 import timing
W = '/tmp/claude-0/s/088234394265/scratchpad/nodk7'
C = {'C1': 'C1H1', 'C2': 'C2H1', 'C3': 'C3H1', 'C4': 'C4H1', 'C5': 'C5H1'}
SVF = {'C1': 'nb10_C1_H1_I1-b8.1C2_sv', 'C2': 'nb10_C2_H1_I4-b4C2_sv', 'C3': 'nb10_C3_H1_I1-b6C4H1_sv', 'C4': 'nb10_C4_H1_I1-b5C6_sv', 'C5': 'nb10_C5_H1_I2-b5C5_sv'}
def syl(s): return len(re.findall(r'[aeiouyæøåäöé]+', s.lower()))
c = sys.argv[1]
sh = timing(C[c])['shift']
svc = srtalign.parse_srt(f'{W}/sv/{SVF[c]}.srt')
for lang in sys.argv[2:] or ['no', 'da']:
    m = manus.read(f'{W}/par/{lang}_{c}.manus')
    bt = [t for t, s in m][1:]; bs = [s for t, s in m][1:]
    sv = srtalign.starts(svc, bs); tg = srtalign.starts(srtalign.parse_srt(f'{W}/par/{lang}_{c}.srt'), bt)
    print(f'== {lang} {c}  (i: sv_start sv_dur | tgt_dur ratio | syl sv/tgt | drift)')
    for i in range(len(bt)):
        if not sv[i] or not tg[i]: print(i, 'miss'); continue
        sd = sv[i][1] - sv[i][0]; td = tg[i][1] - tg[i][0]
        print(f'{i+1:2d} {sv[i][0]-sh:6.1f} {sd:5.2f} | {td:5.2f} {td/sd:4.2f} | {syl(bs[i]):3d}/{syl(bt[i]):3d} | {tg[i][0]-(sv[i][0]-sh):+5.2f} | {bt[i][:60]}')
