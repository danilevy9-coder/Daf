import csv,json,re,sys,difflib
from collections import defaultdict
FIN=str.maketrans('ךםןףץ','כמנפצ')
def nw(w): return re.sub(r'[^א-ת]','',w.translate(FIN))
def sefw(p):
    t=json.load(open(f'sef/{p}.json'))['versions'][0]['text']
    f=lambda x:[y for z in x for y in (f(z) if isinstance(z,list) else [z])] if isinstance(x,list) else [x]
    s=' '.join(f(t)); s=re.sub(r'<[^>]+>',' ',s)
    return [w for w in s.split() if nw(w)]
def ocrlines(p):
    rows=list(csv.DictReader(open(f'ocr/{p}.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE))
    L=defaultdict(list)
    for r in rows:
        if r['level']=='5' and r['text'].strip(): L[(int(r['block_num']),int(r['par_num']),int(r['line_num']))].append(r)
    out=[]
    for k,ws in L.items():
        ws=sorted(ws,key=lambda w:-int(w['left']))
        out.append(dict(y=min(int(w['top']) for w in ws)/2,x0=min(int(w['left']) for w in ws)/2,x1=max(int(w['left'])+int(w['width']) for w in ws)/2,
            w=[dict(t=w['text'],n=nw(w['text']),x=int(w['left'])/2,h=int(w['height'])/2) for w in ws if nw(w['text'])]))
    return out
def segs(p):
    S=sefw(p); SN=[nw(w) for w in S]
    res=[]
    for l in ocrlines(p):
        on=[w['n'] for w in l['w']]
        if len(on)<1: continue
        sm=difflib.SequenceMatcher(None,on,SN,autojunk=False)
        blocks=[b for b in sm.get_matching_blocks() if b.size]
        # chain of blocks close together in S and in the line
        best=None
        for i,b in enumerate(blocks):
            ch=[b]
            for c in blocks[i+1:]:
                if c.b-(ch[-1].b+ch[-1].size)<=3 and c.a-(ch[-1].a+ch[-1].size)<=3: ch.append(c)
                else: break
            m=sum(c.size for c in ch)
            if not best or m>best[0]: best=(m,ch)
        if not best: continue
        m,ch=best; a0,a1=ch[0].a,ch[-1].a+ch[-1].size; b0,b1=ch[0].b,ch[-1].b+ch[-1].size
        span=a1-a0
        if m>=2 and m/ max(span,1)>=0.6 and (m>=3 or len(''.join(on[a0:a1]))>=7):
            res.append(dict(y=l['y'],x0=l['w'][a1-1]['x'],x1=l['w'][a0]['x'],b0=b0-a0 if False else b0,b1=b1,a0=a0,a1=a1,m=m,n=len(on),t=' '.join(w['t'] for w in l['w'][a0:a1])))
    return S,res
if __name__=='__main__':
    p=sys.argv[1]; S,R=segs(p)
    R.sort(key=lambda r:r['b0'])
    for r in R: print(f"{r['b0']:4d}-{r['b1']:4d} m{r['m']:2d} y{r['y']:5.0f} x{r['x0']:5.0f}-{r['x1']:5.0f} | {' '.join(S[r['b0']:r['b1']])}")
    print(len(S),'words')
