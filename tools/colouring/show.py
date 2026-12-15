import sys,re,json,pickle,os
sys.path.insert(0,'/home/claude/col'); sys.path.insert(0,'/home/claude/site/build')
import data,units,conf
DROP=set('the gemara a an of to that this is it in and with was'.split())
def gist(lead):
    w=[t for t in lead if t not in '?:.!§' and not t.startswith('(')]
    w=[t for t in w if t not in DROP][:6]
    return ' '.join(w)
def show(slug,p):
    W,C=data.page(slug,p); U=units.cut(C); out=[]; n=0; idx=[]
    for u in U:
        c0=C[u['cl'][0]]; words=[w for ci in u['cl'] for w in C[ci]['words']]
        if u['kind']=='U':
            q='?' if any('?' in (C[ci]['v'][-1] if C[ci]['v'] else '') for ci in u['cl']) else ''
            g=gist(c0['lead']); par='§' if '§' in c0['intro'] or '§' in c0['lead'] else ''
            out.append(f"{n} {' '.join(words[:5])}{' …'+words[-1] if len(words)>7 else ''}{q}{' ‹'+par+g+'›' if (g or par) else ''}"); idx.append(u); n+=1
        elif u['kind']=='MISHNA': out.append(f"  [משנה {len(words)}]")
        elif u['kind']=='N': out.append("  [הדרן]")
    return W,C,U,out
if __name__=='__main__':
    slug=sys.argv[1]; conf.use(slug); units.walk(slug)
    pages=sys.argv[2:]
    if len(pages)==2 and pages[0][:-1].isdigit() and pages[1][:-1].isdigit():      # a range: first last
        allp=conf.pages(); pages=allp[allp.index(pages[0]):allp.index(pages[1])+1]
    for p in pages:
        W,C,U,out=show(slug,p); print('##',p); print('\n'.join(out))
