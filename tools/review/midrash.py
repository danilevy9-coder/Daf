# midrash.py : the questions a baraisa asks itself ("יכול…", "…מנין", "מה ת"ל", "אין לי אלא…") are baraisa text, not the Gemara's question.
# A question/answer segment of that form that sits between tannaic or verse segments -> tannaic.
import lib,os,re,sys,collections,rd,seq
OPEN=re.compile(r'^(יכול|אין לי אלא|מה ת"ל|מה תלמוד לומר|או אינו אלא|ומנין|מנין|שיכול) ')
BAD=re.compile(r"^(גמ'|אי הכי|א\"ה|איני|היכי|אלא|א\"ל|אמר|ורמינה|האי|תריץ|אלמא|והא|ואימא|מאי)")
END=re.compile(r'(מנין|מה ת"ל|מה תלמוד לומר)$')
n=collections.Counter(); ex=[]
for s in sorted(f[:-5] for f in os.listdir('cache')):
    for p in lib.cache(s):
        d,S=rd.segs(s,p); new={a:c for a,e,c in S}; did=0
        for i,(a,e,c) in enumerate(S):
            if c not in('question','answer') or i==0 or i+1>=len(S): continue
            ws=[w for w in d['words'][a:e] if not seq.MK.match(w)]
            if len(ws)>22 or BAD.match(' '.join(ws[:3])): continue
            op=' '.join(ws[:5]); last=' '.join(ws[-3:]).rstrip(':')
            prev=new[S[i-1][0]]; nxt=S[i+1][2]
            if prev in('tannaic','verse') and nxt in('verse','tannaic') and (OPEN.match(op+' ') or (END.search(last) and len(ws)<=10)):
                # the verse before must itself follow tannaic text (we are inside a baraisa)
                k=i-1
                while k>=0 and new[S[k][0]]=='verse': k-=1
                if k>=0 and new[S[k][0]]=='tannaic':
                    new[a]='tannaic'; did+=1; n[s]+=1; ex.append((s,p,c[:1],' '.join(ws[:9])))
        if did and '--write' in sys.argv: lib.write(s,p,sorted(new.items()))
print(sum(n.values()),dict(n))
import random; random.seed(4)
for x in random.sample(ex,min(40,len(ex))): print(*x)
