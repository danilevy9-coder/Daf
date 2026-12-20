import json,re,os,sys
sys.path.insert(0,'/home/claude/site/build')
import colors as CL
SITE='/home/claude/site'
_C={}
def cache(slug):
    if slug not in _C: _C[slug]=json.load(open(f'/home/claude/rev/cache/{slug}.json'))
    return _C[slug]
def cfile(slug,p): return f'{SITE}/colors/{slug}/{p}.txt'
def parse(slug,p):
    """segment starts [(word index, cat or None)] of the colour file as it now stands"""
    d=cache(slug)[p]; wn=[CL.norm(w) for w in d['words']]; pos=0; starts=[]
    for cat,anc in CL.read(cfile(slug,p)):
        for j in range(pos,len(wn)-len(anc)+1):
            if wn[j:j+len(anc)]==anc: break
        else: raise ValueError(f'{slug} {p} anchor {anc}')
        if cat=='back':
            prev=[c for _,c in starts[:-1]] if starts else []
            cat=next((c for c in reversed(prev) if c!='verse'),None)
        elif cat=='none': cat=None
        starts.append((j,cat)); pos=j+1
    return starts
def write(slug,p,starts):
    """write the colour file for these starts; returns the starts as they will be read back"""
    d=cache(slug)[p]; wn=[CL.norm(w) for w in d['words']]; n=len(wn)
    st=[]
    for j,cat in sorted(starts):
        while j<n and wn[j]=='': j+=1
        if j>=n: continue
        if st and st[-1][0]==j: st[-1]=(j,cat); continue
        st.append((j,cat))
    # drop a start that repeats the colour before it
    out=[]
    for j,cat in st:
        if out and out[-1][1]==cat: continue
        out.append((j,cat))
    lines=[]; pos=0
    for j,cat in out:
        for k in range(2,40):
            anc=wn[j:j+k]
            if '' in anc: 
                anc=anc[:anc.index('')]
            if not anc: break
            first=next((x for x in range(pos,n-len(anc)+1) if wn[x:x+len(anc)]==anc),None)
            if first==j or len(anc)<k: break
        if not anc or first!=j: raise ValueError(f'{slug} {p} cannot anchor word {j} {wn[j:j+4]}')
        lines.append(f"{(cat or 'none'):<9} | {' '.join(anc)}"); pos=j+1
    open(cfile(slug,p),'w',encoding='utf8').write('\n'.join(lines)+'\n')
    back=parse(slug,p); assert back==out,(slug,p)
    return out
def catat(starts,i):
    c=None
    for s,cat in starts:
        if s<=i: c=cat
        else: break
    return c
def parse_head(slug,p):
    """segment starts of the colour file as committed (HEAD)"""
    import subprocess,tempfile
    txt=subprocess.run(['git','-C',SITE,'show',f'HEAD:colors/{slug}/{p}.txt'],capture_output=True,text=True).stdout
    d=cache(slug)[p]; wn=[CL.norm(w) for w in d['words']]; pos=0; starts=[]
    f=tempfile.NamedTemporaryFile('w',suffix='.txt',delete=False,encoding='utf8'); f.write(txt); f.close()
    for cat,anc in CL.read(f.name):
        for j in range(pos,len(wn)-len(anc)+1):
            if wn[j:j+len(anc)]==anc: break
        else: raise ValueError(f'{slug} {p} anchor {anc}')
        if cat=='back':
            prev=[c for _,c in starts[:-1]] if starts else []
            cat=next((c for c in reversed(prev) if c!='verse'),None)
        elif cat=='none': cat=None
        starts.append((j,cat)); pos=j+1
    os.unlink(f.name); return starts
