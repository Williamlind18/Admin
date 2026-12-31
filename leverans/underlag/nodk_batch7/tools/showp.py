import sys,json,re
sys.path.insert(0,'tools'); import manus
c,l=sys.argv[1],sys.argv[2]; gs=[int(x) for x in sys.argv[3:]]
B0={'C1':1,'C2':2,'C3':2,'C4':1,'C5':1}
T=[t for t,s in manus.read(f'par/{l}_{c}.manus')][B0[c]:]
ref=[r.rstrip('\n').split('\t') for r in open(f'ref/{c}H1.txt')][1:]
P=json.load(open(f'scripts/paras_{c}_{l}.json'))
R={('no','m'):4.81,('da','m'):5.46,('no','w'):4.46,('da','w'):4.63}[(l,'w' if c in('C4','C5') else 'm')]
def syl(s): s=s.lower().replace('-',' '); s=re.sub(r'\d+',lambda m:'xa'*len(m.group()),s); return len(re.findall(r'[aeiouyæøåäöé]+',s))
for g in gs:
    print('-- %s %s G%02d'%(c,l,g))
    for i in P[g-2]:
        sd=float(ref[i][2])-float(ref[i][1]); pd=syl(T[i])/R
        print(f' {i+1:2d} sv{sd:5.1f} p{pd:5.1f} {pd/sd:4.2f} | {T[i]}\n          SV: {ref[i][3]}')
