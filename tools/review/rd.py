# rd.py <slug> <page>... : compact reading view.   fx.py applies corrections written against it.
import lib,sys,seq
AB={'tannaic':'T','verse':'V','statement':'S','question':'Q','answer':'A','proof':'P','rejection':'R','inquiry':'I','story':'M','ruling':'H',None:'N'}
def segs(s,p):
    d=lib.cache(s)[p]; st=lib.parse(s,p)
    return d,[(a,(st[i+1][0] if i+1<len(st) else len(d['words'])),c) for i,(a,c) in enumerate(st)]
def view(s,p):
    d,S=segs(s,p); out=[f'== {p}']; firsts={c['a'] for c in d['cl'] if c['segfirst']}
    for i,(a,e,c) in enumerate(S):
        ws=[(k,w) for k,w in enumerate(d['words'][a:e],a) if not seq.MK.match(w)]
        n=len(ws)
        if c=="verse" and n<=14: continue
        h=3 if c=='tannaic' else 5
        t=' '.join(w for _,w in ws[:h]) if n>h+3 else ' '.join(w for _,w in ws)
        if n>h+3: t+=' … '+' '.join(w for _,w in ws[-2:])
        if n>16:
            inner=[k for k,_ in ws[5:-2] if k in firsts]
            for k in inner[:5]: t+=' ·'+' '.join(w for w in d['words'][k:k+3] if not seq.MK.match(w)).strip()[:26]
        out.append(f"{i} {AB[c]}{n} {t}")
    return '\n'.join(out)
if __name__=='__main__':
    ps=list(lib.cache(sys.argv[1])); A=[]
    for p in sys.argv[2:]:
        if '..' in p:
            x,y=p.split('..'); A+=ps[ps.index(x):ps.index(y)+1]
        else: A.append(p)
    for p in A: print(view(sys.argv[1],p))
