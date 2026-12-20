# dump.py <slug>: clauses of every coloured page with their English lead and the current segment starts -> cache/<slug>.json
import sys,os,json,re
sys.path.insert(0,'/home/claude/col'); sys.path.insert(0,'/home/claude/site/build')
import data,conf,colors as CL
slug=sys.argv[1]; conf.use(slug); out={}
for p in conf.pages():
    if not os.path.exists(conf.colors(p)): continue
    try: W,C=data.page(slug,p,with_gold=True)
    except Exception as e: print(slug,p,'ERR',repr(e)[:100]); continue
    if not W: continue
    wn=[CL.norm(w['t']) for w in W]; pos=0; starts=[]; S_=CL.read(conf.colors(p)); bad=False
    for cat,anc in S_:
        for j in range(pos,len(wn)-len(anc)+1):
            if wn[j:j+len(anc)]==anc: break
        else: bad=True; break
        if cat=='back':
            prev=[c for _,c in starts[:-1]] if starts else []
            cat=next((c for c in reversed(prev) if c!='verse'),None)
        elif cat=='none': cat=None
        starts.append((j,cat)); pos=j+1
    if bad: print(slug,p,'ANCHOR'); continue
    out[p]={'words':[w['t'] for w in W],'sty':[w['sty'] for w in W],'li':[w['li'] for w in W],'v':[w['v'] for w in W],'starts':starts,
            'cl':[{k:c[k] for k in ('a','b','lead','intro','enq','quote','seg','segfirst','cite','inq')} for c in C]}
os.makedirs('cache',exist_ok=True); json.dump(out,open(f'cache/{slug}.json','w'),ensure_ascii=False)
print(slug,len(out))
