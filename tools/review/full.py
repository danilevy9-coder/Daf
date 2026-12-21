import sys,rd,seq
s,p=sys.argv[1:3]; d,S=rd.segs(s,p)
for i in sys.argv[3:]:
    a,e,c=S[int(i)]; print(i,c,' '.join(w for w in d['words'][a:e] if not seq.MK.match(w)))
