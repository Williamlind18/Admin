#!/usr/bin/python3
"""manus.py: read the NO/DA scripts (two formats) -> list of (target, swedish) sentences."""
import re
def read(p):
    L = open(p, encoding='utf-8').read().split('\n'); out = []
    i = 0
    while i < len(L):
        l = L[i]
        m = re.match(r'^\s*\d+\s+(NO|DA|DK):\s*(.*)$', l)
        if m:
            t = m.group(2).strip(); sv = ''
            if i + 1 < len(L):
                m2 = re.match(r'^\s*SV:\s*(.*)$', L[i + 1])
                if m2: sv = m2.group(1).strip(); i += 1
            out.append((t, sv)); i += 1; continue
        m = re.match(r'^\s*\d+\.\s+(.*)$', l)
        if m:
            t = m.group(1).strip(); sv = ''
            if i + 1 < len(L):
                m2 = re.match(r'^\s*\(sv:\s*(.*)\)\s*$', L[i + 1])
                if m2: sv = m2.group(1).strip(); i += 1
            out.append((t, sv)); i += 1; continue
        i += 1
    return out
