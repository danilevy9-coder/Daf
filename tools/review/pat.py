# pat.py : three recurring mislabels.  (1) "<Tanna> אומר" coloured statement -> tannaic
# (2) "לא שנו / לא נצרכה…" coloured rejection right after a short "אמר רב X" -> same colour as that opening
# (3) "אמרו לו / אמר להם…" coloured statement or story right after a tannaic segment -> tannaic
import lib,os,re,sys,collections,rd,seq
OM=re.compile(r"^(רבי|ר'|רבן|ר\"[א-ת]|רשב\"ג|רשב\"א|בן|אבא|סומכוס|חכמים|וחכמים|וחכ\"א|חכ\"א|רבי) ?\S* ?(\S+ ){0,4}(אומר|אומרים)( |$)")
n=collections.Counter()
for s in sorted(f[:-5] for f in os.listdir('cache')):
    for p in lib.cache(s):
        d,S=rd.segs(s,p); new={a:c for a,e,c in S}; did=0
        for i,(a,e,c) in enumerate(S):
            op=seq.opening(d['words'][a:e]); pc=new[S[i-1][0]] if i else None
            if c=='statement' and OM.match(op) and not re.match(r'(רבא|רבה|רבינא|רב) ',op):
                new[a]='question' if pc=='question' and False else 'tannaic'; did+=1; n[(s,1)]+=1
            elif c=='rejection' and re.match(r'(לא שנו|ל"ש|לא נצרכה|לא אמרו|לא תבדוק|לא נצרכא) ?',op) and i and pc in('statement','answer') and S[i-1][1]-S[i-1][0]<=7 and re.match(r'(אמר|א"ר|וא"ר|ואמר)',seq.opening(d['words'][S[i-1][0]:S[i-1][1]])):
                new[a]=pc; did+=1; n[(s,2)]+=1
            elif c in('statement','story') and re.match(r'(אמרו לו|אמר להם|אמר להן|אמר לו|אמרו להם) ',op) and pc=='tannaic':
                new[a]='tannaic'; did+=1; n[(s,3)]+=1
        if did and '--write' in sys.argv: lib.write(s,p,sorted(new.items()))
t=collections.defaultdict(dict)
for (s,k),v in n.items(): t[s][k]=v
print(sum(n.values()),dict(t))
