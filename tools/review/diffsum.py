# diffsum.py : words whose colour differs from the committed files, by (old -> new)
import lib,subprocess,collections,sys
ch=subprocess.run(['git','-C',lib.SITE,'status','--short'],capture_output=True,text=True).stdout.split('\n')
T=collections.Counter(); pages=0; bym=collections.Counter()
for ln in ch:
    if not ln.strip() or 'colors/' not in ln: continue
    f=ln.split()[-1]; _,s,pg=f.split('/'); p=pg[:-4]
    if p not in lib.cache(s): continue
    old=lib.parse_head(s,p); now=lib.parse(s,p); n=len(lib.cache(s)[p]['words']); d=0
    io=jn=0; co=cn=None
    for w in range(n):
        while io<len(old) and old[io][0]<=w: co=old[io][1]; io+=1
        while jn<len(now) and now[jn][0]<=w: cn=now[jn][1]; jn+=1
        if co!=cn: T[(co,cn)]+=1; d+=1
    if d: pages+=1; bym[s]+=d
print('pages with a real change',pages,'words',sum(T.values()))
for k,v in T.most_common(40): print(v,k)
if '-m' in sys.argv: print(dict(bym))
