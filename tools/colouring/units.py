"""Cut a page into the stretches that get one colour each: a new stretch begins where the English
introduces something, after a question, at a new passage, at a quoted source, or at a word that
opens a move in the discussion. Verses and the Mishna are settled by rule."""
import sys,re,json,collections
sys.path.insert(0,'/home/claude/col'); sys.path.insert(0,'/home/claude/site/build')
import data,model,conf
CUE=set('''אמר א"ל אמרי אמרו א"ר אלא ת"ש ש"מ דתניא והתניא תניא תנן דתנן והתנן ת"ר תנו מיתיבי איתיביה מתיב מותיב ורמינהו ורמינהי מאי אמאי והא והרי והאמר והאיכא ומי מי היכי
איבעיא בעי בעא והלכתא הלכתא והילכתא ההוא ההיא הכא התם לא דלמא ודלמא תיובתא קשיא תיקו מנלן מנא מנה"מ מה"מ פשיטא ולטעמיך מתקיף אי ואי ואיבעית איבעית כי וכי אטו ממאי מידי
לעולם תני ותני תנא ותנא רבא רב ר' רבי אביי שמואל עולא אדרבה בשלמא ותו ועוד מדקאמר ומדקתני מדקתני סיפא רישא גופא דאמר דא"ר ואמר וא"ר כדאמר מ"ט ומ"ט ה"ד ה"מ ה"נ ולא והכי הכי'''.split())
def nb(w): return re.sub(r'[^א-ת"\']','',data.bare(w))
def cut(C):
    st=model.states(C); U=[]; prev=None
    for i,c in enumerate(C):
        fr=model.forced(c,st[i])
        w0=nb(c['words'][0]) if c['words'] else ''
        if fr in('verse','none') or (fr=='tannaic'):
            kind={'verse':'V','none':'N','tannaic':'MISHNA'}[fr]
            if kind=='V' or not U or U[-1]['kind']!=kind: U.append({'kind':kind,'cl':[i]})
            else: U[-1]['cl'].append(i)
            prev=c; continue
        new = not U or U[-1]['kind'] in('MISHNA','N')
        if not new:
            lead=[t for t in c['lead'] if t not in '?:.!']
            pv=prev['v'][-1] if prev and prev['v'] else ''
            after_verse = U[-1]['kind']=='V'
            if c['segfirst'] or len(lead)>=2 or '?' in pv[-2:] or w0 in CUE or (c['sty'] in('gm','cap')): new=True
            elif after_verse:
                # what follows a verse carries on the stretch before it, unless something above made it new
                new=False
        if new: U.append({'kind':'U','cl':[i]})
        else:
            if U[-1]['kind']=='V':
                # join to the last judged stretch: remember it as a continuation after the verse
                U.append({'kind':'BACK','cl':[i]})
            else: U[-1]['cl'].append(i)
        prev=c
    return U
def walk(slug):
    """Whether each page opens inside a Mishna: carried from the page before (and the masechta opens with one)."""
    import os
    f=f'/home/claude/col/start_{slug}.json'
    if os.path.exists(f):
        for p,v in json.load(open(f)).items(): model.START_STATE[(slug,p)]=v
        return
    conf.use(slug); s='m'; out={}
    for p in conf.pages():
        out[p]=s; model.START_STATE[(slug,p)]=s
        W,C=data.page(slug,p); st=model.states(C)
        if not C: continue      # a page with no Gemara on it: the state carries over
        last=[x for x in st if x!='h']
        s=last[-1] if last else 'm'      # after a הדרן a new perek's Mishna follows
        if st and st[-1]=='h': s='m'
    json.dump(out,open(f,'w'))
if __name__=='__main__':
    walk('kiddushin')
    P=model.load('kiddushin',gold=True); ok=n=0; nu=0; nj=0
    for p,(W,C) in P.items():
        U=cut(C); nu+=len(U); last=None
        for u in U:
            words=[i for ci in u['cl'] for i in range(C[ci]['a'],C[ci]['b'])]
            g=collections.Counter(W[i]['gold'] or 'none' for i in words).most_common(1)[0][0]
            if u['kind']=='U': nj+=1; last=g
            lab={'V':'verse','N':'none','MISHNA':'tannaic'}.get(u['kind']) or (last if u['kind']=='BACK' else g)
            for i in words: n+=1; ok+=((W[i]['gold'] or 'none')==lab)
    print('pages',len(P),'stretches',nu,'to judge',nj,'per page %.1f'%(nj/len(P)),'best possible agreement %.3f'%(ok/n))
