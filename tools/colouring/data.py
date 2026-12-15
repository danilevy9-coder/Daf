import os
"""Clauses of the Gemara of a page, with what is known about each: its words as printed, the
vocalised and punctuated words, the English that introduces it, and (for Kiddushin) the colour
it was given by hand."""
import sys,json,re,os
sys.path.insert(0,'/home/claude/site/build')
import conf,study
SITE='/home/claude/site'
NIK=re.compile('[֑-ׇ]')
def bare(w): return NIK.sub('',w)
END=re.compile(r'[.?!:;]["”״]?$')
INTRO_VERSE={'דכתיב','שנאמר','כתיב','וכתיב','דכתיב','קרא','אומר','ת"ל','לומר','שנא\'','והכתיב','כדכתיב','מדכתיב','וכן','נאמר','ונאמר','ואומר','דכתי\''}
def en_tokens(en):
    """English words in order, each marked bold (translation) or not (the explanation around it)."""
    out=[]; bold=0; cite=False
    for part in re.split(r'(<[^>]+>)',en):
        if not part: continue
        if part.startswith('<'):
            t=part.lower()
            if t.startswith('<b'): bold+=1
            elif t.startswith('</b'): bold=max(0,bold-1)
            continue
        for w in re.findall(r"\([A-Z1-3I ]*[A-Za-z]+ \d+:\d+[^)]*\)|§|[A-Za-z’']+|[?:.!]",part):
            out.append((w,bold>0))
    return out
def page(slug,p,with_gold=False):
    conf.use(slug)
    d=json.load(open(f'{SITE}/public/data/{slug}/{p}.json',encoding='utf8'))
    if not os.path.exists(f'{SITE}/public/data/{slug}/study/{p}.json'): return [],[]      # a page with no Gemara on it (Nazir 33b)
    st=json.load(open(f'{SITE}/public/data/{slug}/study/{p}.json',encoding='utf8'))
    sef=study.sef_load(p)
    # words as printed, with their style and hand colour
    W=[]
    for li,l in enumerate([l for l in d['lines'] if l['k']=='g']):
        for r in l['r']:
            for t in r[1].split(' '):
                if t: W.append({'t':t,'sty':r[0],'gold':(r[2] if len(r)>2 else None),'li':li})
    gw=st['gw']; assert len(gw)==len(W),(p,len(gw),len(W))
    for w,x in zip(W,gw): w['seg']=x[0]; w['v']=x[1] or ''
    # fill segment for unmatched words from neighbours
    last=0
    for w in W:
        if w['seg'] is None: w['seg']=last
        last=w['seg']
    # the quotation marks of the vocalised text (the study layer drops them): find each word again in its passage
    P_=re.compile(r'[.,:;?!–\-—()\[\]]')
    key=lambda x: P_.sub('',bare(x)).replace('״','').replace('"','').replace('׳',"'")
    raws={si:[t for t in re.sub(r'<[^>]+>','',h).split() if key(t)] for si,h in enumerate(sef['he'])}
    ptr={}
    for w in W:
        if not w['v']: continue
        R=raws.get(w['seg'],[]); j=ptr.get(w['seg'],0); k=key(w['v'])
        for jj in range(j,min(len(R),j+6)):
            if key(R[jj])==k or key(R[jj]).startswith(k) or k.startswith(key(R[jj])):
                rt=R[jj]; ptr[w['seg']]=jj+1
                core=rt.lstrip('(')
                if core.startswith('״'): w['qo']=True
                if '״' in core[1:]: w['qc']=True
                break
    # English per segment: tokens with the fraction of the translation that stands before them
    ens={}
    for si,en in enumerate(sef['en']):
        toks=en_tokens(en); nb=sum(1 for t,b in toks if b and t not in '?:.!') or 1; c=0; lst=[]
        for t,b in toks:
            lst.append((t,b,c/nb))
            if b and t not in '?:.!': c+=1
        ens[si]=lst
    # clauses: split after a punctuated word, at a change of passage, around a quoted verse, at מתני' and גמ'
    cl=[]; cur=[]; inq=False
    def flush():
        nonlocal cur
        if cur: cl.append(cur); cur=[]
    for i,w in enumerate(W):
        v=w['v']; t=w['t']
        newseg = i>0 and W[i-1]['seg']!=w['seg']
        if newseg: flush(); inq=False
        if w['sty'] in('gm','cap') and t.strip("'()[]") in ('מתני','גמ'): flush()
        if w['sty']=='had' and (i==0 or W[i-1]['sty']!='had'): flush()
        if w.get('qo') and not inq:
            # a quotation opens: its own clause if a verse-introducing word stands just before
            prev=[bare(x['t']).strip(':.') for x in W[max(0,i-3):i]]
            if any(q in INTRO_VERSE for q in prev): flush(); w['q']='open'
            inq=True
        cur.append(i)
        if inq and w.get('qc'):
            inq=False
            if cur and W[cur[0]].get('q')=='open': flush(); 
            elif END.search(v): flush()
        elif not inq and END.search(v): flush()
    flush()
    # English of each passage cut into sentences; a sentence with translation in it stands for a
    # stretch of the Hebrew, and the plain words before its first bold word are how it is introduced
    def en_sents(si):
        toks=ens.get(si,[]); S=[]; cur=[]
        for t,bd,pos in toks:
            cur.append((t,bd,pos))
            if t in '.?!' and len(cur)>1: S.append(cur); cur=[]
        if cur: S.append(cur)
        out_=[]; lead=[]
        for s_ in S:
            nb_=sum(1 for t,bd,_ in s_ if bd and t not in '?:.!')
            if nb_==0: lead+= [t.lower() for t,bd,_ in s_]; continue
            first=next(i for i,(t,bd,_) in enumerate(s_) if bd)
            out_.append({'lead':lead+[t.lower() for t,bd,_ in s_[:first]],'n':nb_,'q':any(t=='?' for t,_,_ in s_),'pos':s_[first][2],
                         'bold':[t.lower() for t,bd,_ in s_ if bd],'rest':[t.lower() for t,bd,_ in s_[first:] if not bd]})
            lead=[]
        return out_
    ES={si:en_sents(si) for si in ens}
    out=[]
    segstart={}
    for i,w in enumerate(W): segstart.setdefault(w['seg'],i)
    seglen={}
    for w in W: seglen[w['seg']]=seglen.get(w['seg'],0)+1
    for c in cl:
        a,b=c[0],c[-1]; s=W[a]['seg']; n=seglen[s]; fa=(a-segstart[s])/n; fb=(b+1-segstart[s])/n
        toks=ens.get(s,[])
        intro=[t.lower() for t,bd,pos in toks if not bd and fa-0.02<=pos<fa+max(0.03,0.45*(fb-fa))]
        # the English sentence that begins nearest the start of this clause
        es=ES.get(s,[]); near=min(es,key=lambda e:abs(e['pos']-fa)) if es else None
        lead=near['lead'] if near and abs(near['pos']-fa)<max(0.06,0.5*(fb-fa)) else []
        enq=bool(near and near['q'] and abs(near['pos']-fa)<max(0.06,0.5*(fb-fa)))
        cite=any(t.startswith('(') for t,bd,pos in toks if fa<=pos<=fb+0.03)
        inside=[t.lower() for t,bd,pos in toks if not bd and fa+0.45*(fb-fa)<=pos<fb-0.02]
        bold=[t.lower() for t,bd,pos in toks if bd and fa-0.01<=pos<fb]
        gold=None
        if with_gold:
            from collections import Counter
            g=Counter(W[i]['gold'] for i in c); gold=g.most_common(1)[0][0]
        out.append({'a':a,'b':b+1,'words':[W[i]['t'] for i in c],'v':[W[i]['v'] for i in c],'sty':W[a]['sty'],'seg':s,'segfirst':a==segstart[s],
                    'intro':intro,'inside':inside,'bold':bold,'quote':W[a].get('q')=='open','lead':lead,'enq':enq,'cite':cite,'inq':bool(W[a].get('qo')),'gold':gold,'page':p,'li':W[a]['li']})
    return W,out
if __name__=='__main__':
    W,C=page(sys.argv[1],sys.argv[2],with_gold=True)
    for c in C[:60]: print(c['gold'],'|',' '.join(c['words'])[:60],'|',' '.join(c['intro'])[:70],'| q' if c['quote'] else '')
