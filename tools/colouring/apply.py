"""Turn my judgments (stretch number + letter, in runs) into colour files, and check them.
usage: apply.py <masechta> < lines of  '<page> 0T 3Q 4A ...'   (also stores them in labels_<masechta>.txt)"""
import sys,re,json,os
sys.path.insert(0,'/home/claude/col'); sys.path.insert(0,'/home/claude/site/build')
import data,units,show,conf,colors as CL
LET={'T':'tannaic','S':'statement','Q':'question','A':'answer','I':'inquiry','P':'proof','R':'rejection','M':'story','H':'ruling','V':'verse','N':'none'}
def build(slug,p,runs,write=True):
    W,C,U,out=show.show(slug,p)
    nU=sum(1 for u in U if u['kind']=='U')
    lab={}; cur=None; starts=dict(runs)
    if nU and 0 not in starts: raise SystemExit(f'{p}: stretch 0 has no colour')
    if starts and max(starts)>=nU: raise SystemExit(f'{p}: stretch {max(starts)} does not exist (last is {nU-1})')
    seq=[]; n=0; force=set(); pk=None
    for u in U:
        a=C[u['cl'][0]]['a']
        if u['kind']=='MISHNA' or pk=='MISHNA': force.add(a)
        pk=u['kind']
        if u['kind']=='U':
            if n in starts: cur=starts[n]
            seq.append((a,LET[cur])); n+=1
        elif u['kind']=='V': seq.append((a,'verse'))
        elif u['kind']=='BACK': seq.append((a,'back'))
        elif u['kind']=='MISHNA': seq.append((a,'tannaic'))
        elif u['kind']=='N': seq.append((a,'none'))
    # drop repeats, then write anchors that the build will find at the right word
    wn=[CL.norm(w['t']) for w in W]; lines=[]; prev=None; pos=0; eff=None; hist=[]
    for a,cat in seq:
        real = (next((c for c in reversed(hist) if c!='verse'),None) if cat=='back' else cat)
        if cat!='back' and cat==prev and cat!='verse' and a not in force: continue
        if cat=='back' and prev!='verse': continue
        if cat!='verse' and cat!='back' and prev not in ('verse',) and real==eff and a not in force: continue
        while a+1<len(wn) and wn[a].endswith(']'): a+=1   # a footnote marker is not on the page: anchor on the next word
        if not wn[a]: continue   # a bare ':' before a mishna has no words to anchor on
        k=2
        while True:
            anc=wn[a:a+k]
            found=next((j for j in range(pos,len(wn)-len(anc)+1) if wn[j:j+len(anc)]==anc),None)
            if found==a or a+k>=len(wn) or k>12: break
            k+=1
        if found!=a:
            if cat=='verse': continue      # a verse whose words repeat nearby cannot be told apart: it keeps the colour around it
            raise SystemExit(f'{p}: cannot anchor at word {a}: {" ".join(wn[a:a+6])}')
        if not all(anc): 
            k+=1; anc=wn[a:a+k]
        lines.append(f"{cat:<9} | {' '.join(w['t'].strip(':.,') if False else CL.norm(w['t']) for w in W[a:a+k])}")
        pos=a+1; prev=cat; hist.append(cat if cat!='back' else real); eff=real if cat!='verse' else eff
    if write:
        os.makedirs(os.path.dirname(conf.colors(p)),exist_ok=True)
        open(conf.colors(p),'w',encoding='utf8').write('\n'.join(lines)+'\n')
    return W,C,U,seq,lines
if __name__=='__main__':
    slug=sys.argv[1]; conf.use(slug); units.walk(slug); done=[]
    store=f'/home/claude/col/labels_{slug}.txt'
    for ln in sys.stdin:
        ln=ln.strip()
        if not ln: continue
        p,*rest=ln.split()
        runs=[(int(re.match(r'(\d+)([A-Z])$',x).group(1)),re.match(r'(\d+)([A-Z])$',x).group(2)) for x in rest]
        build(slug,p,runs); done.append(p)
        old=[l for l in (open(store,encoding='utf8').read().splitlines() if os.path.exists(store) else []) if l.split()[0]!=p]
        open(store,'w',encoding='utf8').write('\n'.join(old+[ln])+'\n')
    print('wrote',len(done),'pages:',done[0],'-',done[-1])
