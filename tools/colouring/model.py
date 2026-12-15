import sys,json,re,pickle,math,collections
sys.path.insert(0,'/home/claude/col'); sys.path.insert(0,'/home/claude/site/build')
import data,conf
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression
CATS=['tannaic','verse','statement','question','answer','inquiry','proof','rejection','story','ruling','none']
STOPEN=set('the a an of to in is it that this and or with for his her he she as by on be are was were not one who which at from they them their its if'.split())
def nb(w): return re.sub(r'[^א-ת"\']','',data.bare(w))
def feats(c,prev,prev2,nxt,state):
    f={}
    w=[nb(x) for x in c['words']]; w=[x for x in w if x]
    if not w: w=['∅']
    f['w0='+w[0]]=1
    if len(w)>1: f['w01='+w[0]+'_'+w[1]]=1; f['w1='+w[1]]=1
    if len(w)>2: f['w2='+w[2]]=1
    f['wl='+w[-1]]=1
    for x in w[:6]: f['has='+x]=1
    f['len']=min(len(w),30)/30; f['short']=len(w)<=2
    v=c['v'][-1] if c['v'] else ''
    m=re.search(r'[.?!:;]',v[-2:] if v else '')
    f['end='+(m.group(0) if m else '-')]=1
    if any('?' in x for x in c['v']): f['q?']=1
    f['quote']=c['quote']; f['segfirst']=c['segfirst']; f['sty='+c['sty']]=1
    for t in set(c['intro']):
        if t.startswith('('): f['i:cite']=1
        elif t not in STOPEN and t not in '?:.!': f['i:'+t]=1
    it=' '.join(c['intro'])
    for ph in ('gemara asks','gemara answers','gemara explains','gemara rejects','gemara raises','come and hear','gemara relates','gemara comments','gemara suggests','a dilemma','the halakha','gemara challenges','gemara objects','in a baraita','in a mishna','the mishna','the baraita','the verse','gemara refutes','gemara responds','gemara continues','gemara elaborates','gemara clarifies','gemara notes','gemara concludes','gemara cites','gemara analyzes','gemara inquires','is taught','is written','is stated','gemara expresses','said to him','gemara says','gemara infers','difficulty','objection','contradiction','resolution','proof','incident'):
        if ph in it: f['ip:'+ph]=1
    for t in set(c['inside']):
        if t.startswith('('): f['n:cite']=1
    if '§' in c['intro']: f['para']=1
    ld=[t for t in c['lead'] if t not in '?:.!§']
    if ld:
        f['L0='+' '.join(ld[:3])]=1; f['L1='+' '.join(ld[:5])]=1; f['Lend='+' '.join(ld[-2:])]=1
        for t in set(ld):
            if t not in STOPEN and not t.startswith('('): f['l:'+t]=1
        f['p+L='+prev+'|'+' '.join(ld[:3])]=1
    else: f['nolead']=1
    f['enq']=c['enq']; f['cite']=c['cite']; f['inq']=c['inq']
    f['p+enq=%s|%s'%(prev,c['enq'])]=1
    if c['bold']:
        f['b0='+c['bold'][0]]=1
        if len(c['bold'])>1: f['b01='+c['bold'][0]+'_'+c['bold'][1]]=1
        if '?' in c['bold']: f['b?']=1
    f['p='+prev]=1; f['pp='+prev2+'>'+prev]=1
    f['p+w0='+prev+'|'+w[0]]=1
    if 'ip:gemara asks' in f: f['p+asks='+prev]=1
    if nxt:
        n=[nb(x) for x in nxt['words']]; n=[x for x in n if x]
        if n: f['n0='+n[0]]=1
        if nxt['quote']: f['nq']=1
    f['st='+state]=1
    return f
START_STATE={}     # (masechta, page) -> 'm' where the page opens inside a Mishna; filled by units.walk()
def states(C):
    """mishna / gemara / hadran, from the printed markers"""
    out=[]; s=START_STATE.get((conf.M['slug'],C[0]['page']),'g') if C else 'g'
    for c in C:
        w0=c['words'][0].strip("'()[]")
        if c['sty'] in('gm','cap') and w0=='מתני': s='m'
        elif c['sty'] in('gm','cap') and w0=='גמ': s='g'
        elif c['sty']=='cap': s='m'
        if c['sty']=='had': out.append('h')
        else: out.append(s)
    return out
def forced(c,state):
    """What needs no judgment: the Mishna, the הדרן, and a verse quoted after a word that brings one."""
    if state=='h': return 'none'
    if state=='m': return 'tannaic'
    if c['quote']: return 'verse'
    return None
def seq_feats(C,labels=None):
    """Features and labels of the clauses that need judging; the context skips verses."""
    st=states(C); X=[]; Y=[]; p=pp='START'
    for i,c in enumerate(C):
        fr=forced(c,st[i]); g=labels[i] if labels else None
        if not fr:
            X.append(feats(c,p,pp,C[i+1] if i+1<len(C) else None,st[i])); Y.append(g)
        lab=fr or g
        if lab not in ('verse','none'): pp,p=p,lab
    return X,Y
class Model:
    def fit(self,pages):
        X=[];y=[]
        for C in pages:
            gold=[c['gold'] or 'none' for c in C]
            gold=['statement' if g in('verse','none') else g for g in gold]     # a 'verse' not caught by the rule is part of what quotes it
            x_,y_=seq_feats(C,gold); X+=x_; y+=y_
        self.dv=DictVectorizer(); A=self.dv.fit_transform(X)
        self.lr=LogisticRegression(C=3.0,max_iter=400); self.lr.fit(A,y); self.classes=list(self.lr.classes_); return self
    def predict(self,C,beam=5,start=('START','START'),probs=False):
        st=states(C); beams=[(0.0,[],start,[])]
        for i,c in enumerate(C):
            cand=[]
            fr=forced(c,st[i])
            for sc,lab,(pp,p),conf_ in beams:
                if fr:
                    cand.append((sc,lab+[fr],((pp,p) if fr in ('verse','none') else (p,fr)),conf_+[1.0])); continue
                f=feats(c,p,pp,C[i+1] if i+1<len(C) else None,st[i])
                pr=self.lr.predict_log_proba(self.dv.transform([f]))[0]
                for k in sorted(range(len(pr)),key=lambda k:-pr[k])[:3]:
                    if self.classes[k] in ('verse','none'): continue
                    cand.append((sc+pr[k],lab+[self.classes[k]],(p,self.classes[k]),conf_+[math.exp(pr[k])]))
            cand.sort(key=lambda x:-x[0]); beams=cand[:beam]
        return (beams[0][1],beams[0][3]) if probs else beams[0][1]
def load(slug,gold=False):
    conf.use(slug); out={}
    for p in conf.pages():
        try: out[p]=data.page(slug,p,with_gold=gold)
        except Exception as e: print('skip',slug,p,repr(e)[:100])
    return out
def word_acc(W,C,labels):
    ok=n=0
    for c,l in zip(C,labels):
        for i in range(c['a'],c['b']):
            g=W[i]['gold'] or 'none'; n+=1; ok+=(g==l)
    return ok,n
if __name__=='__main__':
    P=load('kiddushin',gold=True); names=list(P); print(len(names),'pages',sum(len(P[p][1]) for p in names),'clauses')
    # how much the clause cutting itself costs
    ok=n=0
    for p in names:
        W,C=P[p]; a,b=word_acc(W,C,[c['gold'] or 'none' for c in C]); ok+=a; n+=b
    print('best possible with these clauses: %.3f'%(ok/n))
    K=6; tot=[0,0]; conf_m=collections.Counter()
    for k in range(K):
        test=[p for i,p in enumerate(names) if i*K//len(names)==k]; train=[p for p in names if p not in test]
        m=Model().fit([P[p][1] for p in train])
        ok=n=0
        for p in test:
            W,C=P[p]; lab=m.predict(C); a,b=word_acc(W,C,lab); ok+=a; n+=b
            for c,l in zip(C,lab):
                for i in range(c['a'],c['b']): conf_m[(W[i]['gold'] or 'none',l)]+=1
        print('fold',k,test[0],'-',test[-1],'%.3f'%(ok/n),flush=True); tot[0]+=ok; tot[1]+=n
    print('agreement with the hand colours, word for word: %.3f'%(tot[0]/tot[1]))
    for g in CATS:
        row=sum(v for (a,b),v in conf_m.items() if a==g)
        if row: print('%-10s %6d  right %.2f  most confused with %s'%(g,row,conf_m[(g,g)]/row,[(b,round(v/row,2)) for (a,b),v in conf_m.most_common() if a==g and b!=g][:3]))
