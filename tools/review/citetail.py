# citetail.py : a Mishnah/baraisa citation coloured tannaic that runs on into the Gemara's short question
# ("...חייב: לאיתויי מאי", "...פטור ואמאי") -> the tail becomes a question.
import lib,os,re,sys,collections,rd,seq
CUE=re.compile(r'(למה לי|למה ליה|מאי|מאן|אמאי|מנלן|מנא לן|מנא הני מילי|מנה"מ|מה"מ|מנהני מילי|היכי דמי|ה"ד|מ"ט|והא|ורמינה|פשיטא|איני)')
n=collections.Counter(); ex=[]
for s in sorted(f[:-5] for f in os.listdir('cache')):
    for p in lib.cache(s):
        d,S=rd.segs(s,p); st=dict((a,c) for a,e,c in S); did=0
        W=d['words']
        for i,(a,e,c) in enumerate(S):
            if c!='tannaic': continue
            idx=[k for k in range(a,e) if not seq.MK.match(W[k])]
            if len(idx)<3: continue
            cut=None
            cols=[k for k in idx[:-1] if W[k].rstrip().endswith(':')]
            if cols:
                k=cols[-1]; tail=[W[x] for x in idx if x>k]
                t=' '.join(tail).rstrip(':')
                if 1<=len(tail)<=7 and CUE.search(t) and not re.match(r"^(מתני'|גמ')",t): cut=next(x for x in idx if x>k)
            if cut is None and re.sub(r'[:.]','',W[idx[-1]]) in('ואמאי','אמאי'): cut=idx[-1]
            if cut is not None:
                st[cut]='question'
                j=idx.index(cut)
                if j+2<len(idx) and W[cut] in('מ"ט','מנלן','מנא לן') and re.match(r'^(אמר|דאמר|דכתיב|דכתי)',W[idx[j+1]]): st[idx[j+1]]='answer'
                did+=1; n[s]+=1; ex.append((s,p,' '.join(W[max(a,cut-4):e])))
        if did and '--write' in sys.argv: lib.write(s,p,sorted(st.items()))
print(sum(n.values()),dict(n))
import random; random.seed(5)
for x in random.sample(ex,min(45,len(ex))): print(*x)
