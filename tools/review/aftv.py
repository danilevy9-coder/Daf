# aftv.py : a "statement" that only resumes an answer after the verse it quoted (answer, verse, statement) -> answer.
import lib,os,re,sys,collections,rd,seq
NEW=re.compile(r"^(גמ'|מתני'|אמר |א\"ר|אר\"|אמ' |ו?ר' |ו?רבי |ו?רב |ו?רבא |ו?רבה |ו?אביי |ו?שמואל |ו?עולא |ו?רבינא |ו?מר |ופליגא|דרש |סימן|ואזדא|ומד|אמרה |\(|ו?ריש לקיש|ו?ר\"ל |ו?ר\"י |ו?ריב\"ל|ו?חזקיה|ו?בר |תניא|ת\"ר|תנו רבנן|תנא |איתמר|אתמר|גופא|אמר מר|וא\"ר|ואמר |ואידך|א\"ל|אמר ליה|אמרי |דבי |כי אתא|ואי בעית|ואיבעית|ואב\"א|איבעית|איכא דאמרי|א\"ד|ל\"א|לישנא|ההוא|הנהו|מאי |ומאי |אלא |ורבנן|ות\"ק|ותנא|ואיד)")
n=collections.Counter(); ex=[]
for s in sorted(f[:-5] for f in os.listdir('cache')):
    for p in lib.cache(s):
        d,S=rd.segs(s,p); st=dict((a,c) for a,e,c in S); did=0; W=d['words']
        for i,(a,e,c) in enumerate(S):
            if c!='statement' or i<2: continue
            k=i-1
            while k>=0 and st[S[k][0]]=='verse': k-=1
            if k==i-1 or k<0 or st[S[k][0]]!='answer': continue
            ws=[w for w in W[a:e] if not seq.MK.match(w)]
            if not ws or len(ws)>14 or NEW.match(' '.join(ws[:3])+' '): continue
            st[a]='answer'; did+=1; n[s]+=1; ex.append((s,p,len(ws),' '.join(ws[:8])))
        if did and '--write' in sys.argv: lib.write(s,p,sorted(st.items()))
print(sum(n.values()),dict(n))
import random; random.seed(6)
for x in random.sample(ex,min(60,len(ex))): print(*x)
