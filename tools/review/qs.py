# qs.py : a "statement" that directly follows a question which ends in a question mark:
#   an Amora's reply -> answer ;  "אילימא / אי ..." carrying the question on -> question
import lib,os,re,sys,collections,rd,seq
def st(op,L): return any(op.startswith(x+' ') or op==x for x in L)
n=collections.Counter(); ex=[]
for s in sorted(f[:-5] for f in os.listdir('cache')):
    for p in lib.cache(s):
        d,S=rd.segs(s,p); cl={c['a']:c for c in d['cl']}; new={a:c for a,e,c in S}; did=0
        for i in range(len(S)-1):
            if S[i][2]!='question' or S[i+1][2]!='statement': continue
            a,e,_=S[i]; b,f,_=S[i+1]
            if not any(x and re.search(r'[?!]',x) for x in d['v'][max(a,e-2):e]): continue
            lead=' '.join(cl[b]['lead']) if b in cl else ''
            if '§' in lead: continue
            op=seq.opening(d['words'][b:f])
            if st(op,('אילימא','אלימא','אי נימא','אי למעוטי','אי')): lab='question'
            elif st(op,('אמר','א"ר','אמר ליה','א"ל','אמרי','אמר להו','אר"י','אריב"ל')) and not re.search(r'הלכה|הלכתא',' '.join(op.split()[:8])): lab='answer'
            else: continue
            new[b]=lab; did+=1; n[(s,lab[:1])]+=1; ex.append((s,p,lab[:1],' '.join(d['words'][max(a,e-3):e]),'║',op))
        if did and '--write' in sys.argv: lib.write(s,p,sorted(new.items()))
print(sum(n.values())); 
t=collections.defaultdict(dict)
for (s,l),v in n.items(): t[s][l]=v
print(dict(t))
import random; random.seed(9)
for x in random.sample(ex,30): print(*x)
