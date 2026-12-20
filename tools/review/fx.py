# fx.py <slug> <file> : corrections written against rd.py's view.  one per line:
#   <page> <i>=<C>            relabel segment i
#   <page> <i>/<C> <words>    new start inside segment i at the first place these words occur, coloured C
#   <page> <i>x               remove the start of segment i (it joins the one before)
import lib,sys,rd,re,seq,collections
import colors as CL
FULL={v:k for k,v in rd.AB.items()}
def run(slug,lines):
    by=collections.defaultdict(list)
    for ln in lines:
        ln=ln.strip()
        if ln and not ln.startswith('#'): p,rest=ln.split(None,1); by[p].append(rest)
    n=0
    for p,L in by.items():
        d,S=rd.segs(slug,p); new={a:c for a,e,c in S}; wn=[CL.norm(w) for w in d['words']]
        for r in L:
            m=re.match(r'(\d+)(=|/|x)\s*([A-Z])?\s*(.*)$',r)
            if not m: print('BAD',p,r); continue
            i=int(m.group(1)); a,e,c=S[i]
            if m.group(2)=='=': new[a]=FULL[m.group(3)]
            elif m.group(2)=='x': new.pop(a,None)
            else:
                anc=[CL.norm(w) for w in m.group(4).split()]
                j=next((x for x in range(a+1,e-len(anc)+1) if wn[x:x+len(anc)]==anc),None)
                if j is None: print('NOTFOUND',p,r); continue
                new[j]=FULL[m.group(3)]
            n+=1
        try: lib.write(slug,p,sorted(new.items()))
        except Exception as ex: print('FAIL',p,repr(ex)[:120])
    print('applied',n)
if __name__=='__main__': run(sys.argv[1],open(sys.argv[2],encoding='utf8').read().split('\n'))
