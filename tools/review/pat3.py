# pat3.py : "דאמר רב..." right after a question/answer supports it (same colour); "בשלמא ..." opens a question.
import lib,os,re,sys,collections,rd,seq,random
n=collections.Counter(); ex=collections.defaultdict(list)
for s in sorted(f[:-5] for f in os.listdir('cache')):
    for p in lib.cache(s):
        d,S=rd.segs(s,p); st=dict((a,c) for a,e,c in S); did=0; W=d['words']
        T=[' '.join(w for w in W[a:e] if not seq.MK.match(w)) for a,e,c in S]
        for i,(a,e,c) in enumerate(S):
            if c!='statement': continue
            t=T[i]; pk=i-1
            while pk>=0 and st[S[pk][0]]=='verse': pk-=1
            if pk<0 or T[pk].rstrip().endswith(':'): continue
            pc=st[S[pk][0]]; new=r=None
            if re.match(r'^(דאמר |דא"ר|דאמרי |דאר"|וכדאמר |כדאמר |וכדא"ר|כדא"ר|כדרב |כדר\' |וכדרב |וכדר\' |כדרבא|כדרבה|וכדרבא)',t) and pc in('question','answer') and len(t.split())<=45: new,r=pc,'d'
            elif t.startswith('בשלמא ') and pc in('answer','question','tannaic','statement') and len(t.split())<=30: new,r='question','b'
            if new: st[a]=new; did+=1; n[r]+=1; ex[r].append((s,p,new[:1],t[:60],'|<',T[pk][:28]))
        if did and '--write' in sys.argv:
            try: lib.write(s,p,sorted(st.items()))
            except Exception: print('SKIP',s,p)
print(dict(n)); random.seed(3)
if '--write' not in sys.argv:
    for r in sorted(ex):
        print('##',r)
        for x in random.sample(ex[r],min(14,len(ex[r]))): print(*x)
