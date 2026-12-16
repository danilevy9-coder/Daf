import sys
# usage: merge.py < corrections   (lines "page 3Q 5- 7A"; '-' removes); reads /tmp/sug.txt, prints merged label lines
sug={}; order=[]
for l in open('/tmp/sug.txt'):
    p,*ls=l.split(); order.append(p); sug[p]=dict((x[:-1],x[-1]) for x in ls)
for l in sys.stdin:
    if not l.strip(): continue
    p,*ls=l.split()
    for x in ls:
        if x[-1]=='-': sug[p].pop(x[:-1],None)
        else: sug[p][x[:-1]]=x[-1]
for p in order:
    d=sug[p]
    if not d: continue
    d.setdefault('0','S')
    print(p,' '.join(k+d[k] for k in sorted(d,key=int)))
