# citetail2.py : (a) citation coloured tannaic that runs on into "א"ל רב פפא לאביי" etc. -> the tail joins the next segment
#                (b) a Gemara segment that starts with the end of a Mishnah citation ("... כו':") after a tannaic segment -> the citation part is tannaic
import lib,os,re,sys,collections,rd,seq,random
INTRO=re.compile(r'^(א"ל|אמר ליה|אמר |אמרי|בעא |בעי |איבעיא|מתקיף|יתיב|רמי |תהי|אמרוה|בעו )')
n=collections.Counter(); ex=collections.defaultdict(list)
for s in sorted(f[:-5] for f in os.listdir('cache')):
    for p in lib.cache(s):
        d,S=rd.segs(s,p); st=dict((a,c) for a,e,c in S); did=0; W=d['words']
        for i,(a,e,c) in enumerate(S):
            idx=[k for k in range(a,e) if not seq.MK.match(W[k])]
            if len(idx)<2: continue
            if c=='tannaic' and i+1<len(S) and S[i+1][2] in('question','inquiry','statement','answer'):
                cols=[k for k in idx[:-1] if W[k].rstrip().endswith(':')]
                if cols:
                    k=cols[-1]; tail=[W[x] for x in idx if x>k]; t=' '.join(tail)
                    if 1<=len(tail)<=7 and INTRO.match(t+' ') and not t.rstrip().endswith(':'):
                        cut=next(x for x in idx if x>k); st[cut]=S[i+1][2]; did+=1; n['a']+=1; ex['a'].append((s,p,' '.join(W[max(a,cut-3):e]),'->',S[i+1][2]))
            elif c in('question','statement','answer','inquiry') and i>0 and S[i-1][2]=='tannaic':
                js=[j for j,k in enumerate(idx[:8]) if re.search(r"כו':$",W[k]) and j<len(idx)-1]
                if js:
                    j=js[0]; st[a]='tannaic'; st[idx[j+1]]=c; did+=1; n['b']+=1; ex['b'].append((s,p,c[:1],' '.join(W[k] for k in idx[:j+4])))
        if did and '--write' in sys.argv: lib.write(s,p,sorted(st.items()))
print(dict(n)); random.seed(8)
if '--write' not in sys.argv:
    for r in sorted(ex):
        print('##',r)
        for x in random.sample(ex[r],min(22,len(ex[r]))): print(*x)
