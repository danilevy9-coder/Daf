# alt.py : an un-introduced "statement" between a question and its answer belongs to the question; after an answer and before the next question it belongs to the answer.
import lib,os,re,sys,collections,rd,seq,random
exec(open('pat2.py').read().split('NAME=')[0].split('\n',2)[2]) if False else None
NEW=re.compile(r"^(אמר |א\"ר|אר\"|ו?ר' |ו?רבי |ו?רב |ו?רבא |ו?רבה |ו?אביי |ו?שמואל |ו?עולא |ו?רבינא |ו?מר |ו?ריש לקיש|ו?ר\"ל |ו?ר\"י |ו?לוי |ו?בר |ו?חזקיה|ו?זעירי|ו?רבנן |תניא|ת\"ר|תנו רבנן|תנא |תני |איתמר|אתמר|גופא|וא\"ר|ואמר |א\"ל|אמר ליה|אמרי |דבי |כי אתא|ההוא|הנהו|ההיא|דריש|דרש|ת\"ש|תא שמע|מתני'|גמ'|תיקו|קשיא|ש\"מ|שמע מינה|תיובתא|הדרן|\(?סימן|איכא דאמרי|איכא דאמר |ואיכא דאמר|איכא דמתני|א\"ד|לישנא|ל\"א|פליגי|יתיב|אזל|אתא |והלכתא|הלכתא|והילכתא|מעשה|ופליגא|ואזדא|ואזדו)")
n=collections.Counter(); ex=collections.defaultdict(list)
only=set(a[2:] for a in sys.argv if a.startswith('-r'))
for s in sorted(f[:-5] for f in os.listdir('cache')):
    for p in lib.cache(s):
        d,S=rd.segs(s,p); st=dict((a,c) for a,e,c in S); did=0; W=d['words']
        T=[' '.join(w for w in W[a:e] if not seq.MK.match(w)) for a,e,c in S]
        for i,(a,e,c) in enumerate(S):
            if c!='statement': continue
            t=T[i]; L=len(t.split())
            if L>45 or NEW.match(t+' ') or ':' in t[:-1]: continue
            pk=i-1
            while pk>=0 and st[S[pk][0]]=='verse': pk-=1
            nk=i+1
            while nk<len(S) and S[nk][2]=='verse': nk+=1
            if pk<0 or nk>=len(S): continue
            pc=st[S[pk][0]]; nc=S[nk][2]; new=r=None
            if T[pk].rstrip().endswith(':'): continue
            if pc=='question' and nc in('answer','rejection'): new,r='question','qa'
            elif pc=='answer' and nc=='question' and 'מסייע' not in t: new,r=('question' if t.startswith('בשלמא') else 'answer'),'aq'
            elif pc=='answer' and nc=='answer' and re.match(r'^(אלא|לעולם)',T[nk]): new,r='question','aa'
            elif pc=='answer' and nc in('tannaic','statement','story','ruling','inquiry'): new,r='answer','ax'
            if new and (not only or r in only):
                st[a]=new; did+=1; n[r]+=1; ex[r].append((s,p,t[:60],'|<',T[pk][:28],'|>',T[nk][:22]))
        if did and '--write' in sys.argv:
            try: lib.write(s,p,sorted(st.items()))
            except Exception as x: print('SKIP',s,p)
print(dict(n)); random.seed(9)
if '--write' not in sys.argv:
    for r in sorted(ex):
        print('##',r)
        for x in random.sample(ex[r],min(16,len(ex[r]))): print(*x)
