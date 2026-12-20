# rulings.py : "ruling" is kept for an explicit halachic decision; an Amora's statement of law is "statement" (as in Nashim and Nezikin)
import lib,os,re,sys,collections
H=re.compile(r'הלכ|הילכ|פסק|אורי|הורה|עבד עובדא|נהוג|מנהג')
n=collections.Counter()
for s in sorted(f[:-5] for f in os.listdir('cache')):
    for p,d in lib.cache(s).items():
        st=lib.parse(s,p); new=[]; did=0
        for i,(a,c) in enumerate(st):
            if c=='ruling':
                e=st[i+1][0] if i+1<len(st) else len(d['words'])
                if not H.search(' '.join(d['words'][a:min(e,a+14)])): c='statement'; did+=1
            new.append((a,c))
        if did:
            n[s]+=did
            if '--write' in sys.argv: lib.write(s,p,new)
print(sum(n.values()),dict(n))
