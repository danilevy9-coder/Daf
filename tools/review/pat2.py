# pat2.py : further pattern corrections found while reading Horayos (see PROGRESS.md)
import lib,os,re,sys,collections,rd,seq,random
NEW=re.compile(r"^(אמר |א\"ר|אר\"|ו?ר' |ו?רבי |ו?רב |ו?רבא |ו?רבה |ו?אביי |ו?שמואל |ו?עולא |ו?רבינא |ו?מר |ו?ריש לקיש|ו?ר\"ל |ו?ר\"י |תניא|ת\"ר|תנו רבנן|תנא |איתמר|אתמר|גופא|וא\"ר|ואמר |א\"ל|אמר ליה|אמרי |דבי |כי אתא|ההוא|הנהו|דריש|דרש|אמרי|ת\"ש|תא שמע|מתני'|גמ')")
NAME=r'(זוטרא|בר|בריה|עוקבא|קשישא|ינוקא|שמואל|יהודה|ברי)'
OBJ=re.compile(r'^(מיתיבי|והתניא|והא תניא|והתנן|והא תנן|והאמר|והא אמר|איתיביה|מתיב |מותיב |ורמינה|איני והא)')
SHORTA=re.compile(r'^(אלא )?(אמר|א"ר|אמר ליה|א"ל|אמרי)( |$)')
n=collections.Counter(); ex=collections.defaultdict(list)
only=set(a[2:] for a in sys.argv if a.startswith('-r'))
for s in sorted(f[:-5] for f in os.listdir('cache')):
    for p in lib.cache(s):
        d,S=rd.segs(s,p); st=dict((a,c) for a,e,c in S); did=0; W=d['words']
        T=[' '.join(w for w in W[a:e] if not seq.MK.match(w)) for a,e,c in S]
        L=[len(t.split()) for t in T]
        def prevc(i):
            k=i-1
            while k>=0 and st[S[k][0]]=='verse': k-=1
            return (k,st[S[k][0]]) if k>=0 else (None,None)
        def nextc(i):
            k=i+1
            while k<len(S) and S[k][2]=='verse': k+=1
            return (k,S[k][2]) if k<len(S) else (None,None)
        for i,(a,e,c) in enumerate(S):
            t=T[i]; new=None; r=None
            pk,pc=prevc(i); nk,nc=nextc(i)
            if c=='statement':
                t2=re.sub(r"^גמ' ",'',t)
                if t2=='אמר מר' and nc=='tannaic': new,r='tannaic','1'
                elif t2.startswith('אמר מר ') and L[i]<=14 and nc=='question' and not re.match(NAME,t2.split()[2]): new,r='tannaic','1b'
                elif pc=='answer' and L[pk]<=4 and SHORTA.match(T[pk]) and not re.search(r'(דכתיב|שנאמר|קרא|דתניא|דתנן)$',T[pk]) and L[i]<=40 and not NEW.match(t+' '): new,r='answer','3'
                elif pc=='question' and re.match(r'^(דלמא|ודלמא|דילמא|ודילמא) ',t): new,r='question','4'
                elif pc=='answer' and re.match(r'^(סלקא דעתך אמינא|ס"ד אמינא|סד"א|סלקא דעתין אמינא)',t): new,r='answer','4b'
                elif pc=='inquiry' and (nc=='inquiry' or (nk and T[nk].startswith('תיקו'))) and L[i]<=35 and not t.startswith('תיקו') and not NEW.match(t+' '): new,r='inquiry','6'
            elif c=='proof' and OBJ.match(t) and 'לסיוע' not in t and pc in('question','answer','statement','tannaic','rejection'): new,r='question','5'
            if new and (not only or r in only):
                st[a]=new; did+=1; n[r]+=1; ex[r].append((s,p,AB:=c[:1],t[:70],'|',(T[pk][:30] if pk is not None else ''),'|',(T[nk][:25] if nk else '')))
        if did and '--write' in sys.argv: lib.write(s,p,sorted(st.items()))
print(dict(n))
random.seed(7)
if '--write' not in sys.argv:
    for r in sorted(ex):
        print('##',r)
        for x in random.sample(ex[r],min(14,len(ex[r]))): print(*x)
