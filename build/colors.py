"""Apply a colour-coding file to the Gemara lines of a page."""
import os,re
CATS={  # key: (Hebrew label, English label)
 'tannaic':('משנה / ברייתא','Tannaic source'),
 'verse':('פסוק','Verse'),
 'statement':('מימרא','Statement'),
 'question':('קושיא','Question'),
 'answer':('תירוץ','Answer'),
 'proof':('ראיה','Proof'),
 'rejection':('דחיה','Rejection'),
 'inquiry':('בעיא','Inquiry'),
 'story':('מעשה','Story'),
 'ruling':('הלכתא','Ruling'),
}
def norm(w): return re.sub(r'[:.,]','',w)
def read(path):
    segs=[]
    for ln in open(path,encoding='utf8'):
        ln=ln.strip()
        if not ln or ln.startswith('#'): continue
        cat,anchor=[x.strip() for x in ln.split('|',1)]
        if cat not in CATS and cat not in ('back','none'): raise SystemExit(f'{path}: unknown category {cat}')
        segs.append((cat,[norm(w) for w in anchor.split()]))
    return segs
def apply(lines,path):
    """lines: layout line dicts (k=='g' are Gemara). Adds a category to every Gemara run. Returns categories used."""
    segs=read(path)
    g=[l for l in lines if l['k']=='g']
    # flat token list: (line idx, run idx, token, is_space)
    toks=[]
    for li,l in enumerate(g):
        for ri,(st,tx) in enumerate(l['r']):
            for t in re.split(r'(\s+)',tx):
                if t: toks.append([li,ri,st,t,t.isspace()])
        toks.append([li,None,None,' ',True])   # line break counts as a space
    words=[i for i,t in enumerate(toks) if not t[4]]
    wn=[norm(toks[i][3]) for i in words]
    cat_at=[None]*len(words); pos=0; starts=[]
    for cat,anc in segs:
        found=None
        for j in range(pos,len(wn)-len(anc)+1):
            if wn[j:j+len(anc)]==anc: found=j; break
        if found is None: raise SystemExit(f'{path}: cannot find "{" ".join(anc)}" after word {pos}')
        if cat=='back':   # resume whatever was running before the verse (or other insert) just ended
            prev=[c for _,c in starts[:-1]] if starts else []
            cat=next((c for c in reversed(prev) if c!='verse'),None)
        elif cat=='none': cat=None   # leave uncoloured (e.g. a Hadran line)
        starts.append((found,cat)); pos=found+1
    for n,(s,cat) in enumerate(starts):
        e=starts[n+1][0] if n+1<len(starts) else len(words)
        for j in range(s,e): cat_at[j]=cat
    tokcat={words[j]:cat_at[j] for j in range(len(words))}
    # spaces take the category of the word before them
    last=None
    for i,t in enumerate(toks):
        if t[4]: tokcat[i]=last
        else: last=tokcat[i]
    # rebuild runs
    for li,l in enumerate(g):
        runs=[]
        for i,t in enumerate(toks):
            if t[0]!=li or t[1] is None: continue
            c=tokcat.get(i)
            if runs and runs[-1][0]==t[2] and runs[-1][2]==c and runs[-1][3]==t[1]: runs[-1][1]+=t[3]
            else: runs.append([t[2],t[3],c,t[1]])
        l['r']=[[st,tx,c] if c else [st,tx] for st,tx,c,_ in runs]
    used=[c for c in CATS if any(c==x for x in cat_at)]
    return used
