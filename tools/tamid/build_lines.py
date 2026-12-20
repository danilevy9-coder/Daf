import re,sys,json,statistics
from chain import chain
def clean(ws):
    t=' '.join(ws)
    t=re.sub(r'\([^()]*\d[^()]*\)','',t)               # (במדבר ג, לח)
    t=re.sub(r'\((?:[^()]*[א-ת]+ [א-ת]{1,3}(?:, ?[א-ת]{1,3})?)\)','',t) if False else t
    t=re.sub(r'\([^()]*,[^()]*\)','',t)
    out=[w for w in t.split() if not re.fullmatch(r'[א-ת]',w)]
    return out
def page(p):
    S,C,L,m=chain(p)
    dys=[C[i+1]['y']-C[i]['y'] for i in range(len(C)-1) if 0<C[i+1]['y']-C[i]['y']<45]
    sp=statistics.median(dys) if dys else 27
    out=[]
    for i,(c,l) in enumerate(zip(C,L)):
        nxt=C[i+1]['y'] if i+1<len(C) else None
        k=round((nxt-c['y'])/sp)-1 if nxt else 0
        own=c['b1']-(c['b0'] if c['b0']>=0 else 0)
        # words of l beyond what this OCR line itself held are the missed lines' words
        held=c['n']
        if nxt and k>=1 and len(l)>held+3 and (nxt-c['y'])<sp*6:
            head=l[:held]; rest=l[held:]
            tot=sum(len(w)+1 for w in rest); per=tot/k; cur=[]; acc=0; chunks=[]
            for w in rest:
                if acc>=per*(len(chunks)+1) and len(chunks)<k-1: chunks.append(cur); cur=[]
                cur.append(w); acc+=len(w)+1
            chunks.append(cur)
            out.append(head); out+=chunks
        else: out.append(l)
    return [clean(l) for l in out if clean(l)]
if __name__=='__main__':
    for p in sys.argv[1:]:
        L=page(p); print('==',p,len(L))
        for l in L: print(len(' '.join(l)),' '.join(l))
