# apply1.py : applies the approved proposals (by index in prop2.json, plus objection starts coloured tannaic) to the colour files
import json,sys,collections
import lib,seq
P=json.load(open('prop2.json'))
def rng(s):
    out=set()
    for part in s.split(','):
        if '-' in part: a,b=part.split('-'); out|=set(range(int(a),int(b)+1))
        else: out.add(int(part))
    return out
OK=rng('0-3,5,8-13,15-18,20-22,25,26,28-30,32-38,41-44,46-48')            # answers
OK|=rng('49-59,62-68,71,72,74,75,77,78,80-97,100,103-105,107,109,110,113,117-120')   # asks
OK|=rng('123,124,126,151,162,166,173,181,187,200')                         # relates
OK|=rng('211,212,218-220,237-239,248-257,259-262')                         # rulings
OK|=rng('263-271,273,274,281-285,287-344,347,348,349-356')                 # inquiries, answers, why
OK|=rng('357-372,374-399,401-447')                                         # objections
OK|=rng('449,450,453-459,463-465,483,484,486-489,492,493,495,496,504-506,511,512,518')  # sources
OK|=rng('553-573')                                                         # come and hear
APP=collections.defaultdict(dict)
for i in OK: c=P[i]; APP[(c['slug'],c['p'])][c['a']]=c['new']
for c in json.load(open('prop.json')):
    if c['rule']=='obj' and c['old']=='tannaic' and not c['ins']: APP[(c['slug'],c['p'])][c['a']]='question'
NAME=seq.NAME
def qend(d,cl,ci,sset,app,short):
    """where does a question put in at clause ci end?  returns ('start',None) if an existing start closes it,
    ('rev',clause index) if the answer can be seen, or (None,None) if it cannot be told"""
    c=cl[ci]
    for j in range(ci+1,min(ci+9,len(cl))):
        n=cl[j]; na=n['a']
        if na in sset or na in app: return 'start',None
        nt=seq.opening(d['words'][na:n['b']]); ncue,_=seq.heb_cue(nt)
        if ncue=='A': return 'rev',j
        if ncue: return None,None
        if short:
            endq=any('?' in (v or '') for v in d['v'][cl[j-1]['a']:cl[j-1]['b']][-2:])
            w=nt.split()[0] if nt else ''
            if j==ci+1 and endq and (w[:1]=='ד' or w in('אמר','א"ר','משום','אמרי')): return 'rev',j
            return None,None
        if n['segfirst']:
            e=seq.en_cue(n['lead'])
            if e[0]=='A': return 'rev',j
            if e[0]=='Q' or any(nt.startswith(x) for x in seq.COUNTER): continue
            return None,None
    return None,None
def run(slug,p,app,log):
    d=lib.cache(slug)[p]; old=lib.parse(slug,p); sset=dict(old); new=dict(old); over=None; cl=d['cl']; rev={}
    for ci,c in enumerate(cl):
        a=c['a']
        if a in sset: over=None
        if a in rev: new[a]=rev[a]; over=[rev[a]]; continue
        t=seq.opening(d['words'][a:c['b']]); cue,rule=seq.heb_cue(t)
        if a in app:
            lab=app[a]; base=lib.catat(old,a)
            if lab=='question' and a not in sset:
                k,j=qend(d,cl,ci,sset,app,len(t.split())<=3)
                if k is None: log.append((slug,p,'skip',lab,' '.join(d['words'][a:c['b']][:8]))); continue
                if k=='rev':
                    na=cl[j]['a']; rev[na]=base if base in('answer','statement') else 'answer'
                    log.append((slug,p,'rev',rev[na],' '.join(d['words'][max(0,na-4):na])+' ║ '+' '.join(d['words'][na:cl[j]['b']][:7])))
            new[a]=lab; over=[lab]
        elif over and a not in sset and cue and rule in('obj','ibaya','tr','tsh','lk') and NAME[cue]!=over[0]:
            new[a]=NAME[cue]; log.append((slug,p,'2nd',NAME[cue],' '.join(d['words'][a:c['b']][:8]))); over=[NAME[cue]]
    return sorted(new.items())
if __name__=='__main__':
    log=[]; n=0; fail=[]
    for (slug,p),app in sorted(APP.items()):
        st=run(slug,p,app,log)
        if '--write' in sys.argv:
            try: lib.write(slug,p,st); n+=1
            except Exception as e: fail.append((slug,p,repr(e)[:100]))
    print('pages',len(APP),'changes',sum(len(v) for v in APP.values()),'written',n,'fail',fail)
    json.dump(log,open('log1.json','w'),ensure_ascii=False)
    print(collections.Counter(l[2] for l in log))
    import random; random.seed(3)
    for l in random.sample(log,min(45,len(log))): print(*l)
