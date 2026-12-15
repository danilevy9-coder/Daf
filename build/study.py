# Study layer for chosen amudim, built from Sefaria (see scripts/fetch_sefaria.py).
# usage: study.py <public dir> 12a 12b ...
# Writes <public>/data/study/<page>.json and marks those pages in data/index.json.
#
# What it works out for each page:
#   gw     every Gemara word matched to Sefaria's vocalised, punctuated text:
#          [segment, word as shown with nikud, expansion if the print abbreviates]
#   segs   Sefaria's passages: vocalised Aramaic and English
#   com    every Rashi and Tosafos comment: its words, and the Gemara words it explains
#   refs   references in brackets that can be followed
#   notes  the margin: Ein Mishpat, Mesoras HaShas, Torah Or, Tosafos Ri HaZaken
#   back   Ran (Nedarim, where it is printed on the page but is not in the page source), Rif, Rosh, Maharsha, Maharshal
import json,os,re,sys,difflib,functools
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..')
sys.path.insert(0,HERE)
import conf
from abbr import ABBR, MASECHTOS, BOOKS, expand

# Comments whose opening words differ too much from the Gemara's for the matcher: page, text, opening words -> Gemara words
FIX={"kiddushin 13a r חמסן":"ובחמס","kiddushin 13b r ור' אסי אמר כו'":"ורב אסי אמר"}
# Words whose one fitting Jastrow entry is still the wrong word here (read through the list when adding pages)
LEX_SKIP=set('למימר דמר אננ דתננ וקא אנא באידית אחא יתר היא סבר אתא'.split())
NIK=re.compile('[֑-ֽֿ-ׇ]')
LET=re.compile('[^א-ת]')
FIN=str.maketrans('ךםןףץ','כמנפצ')
def skel(t): return LET.sub('',NIK.sub('',t)).translate(FIN)
def loose(s): return s.replace('ו','').replace('י','')
def is_abbr(t):
    t=t.strip('.,:;()[]')
    return '"' in t or t.endswith("'") or '״' in t or t.endswith('׳')

def page_words(d,kind):
    """Words of one text in reading order. One rule here and in app.js: split every run on spaces."""
    out=[]; li=0
    for n,l in enumerate(d['lines']):
        if l['k']!=kind: continue
        for r in l['r']:
            for t in r[1].split():
                out.append({'t':t,'st':r[0],'cat':r[2] if len(r)>2 else None,'li':n,'kl':li})
        li+=1
    return out

# ---------- Gemara against Sefaria's vocalised text ----------
PUN='.,:;?!'
def s_tokens(segs):
    toks=[]
    for si,txt in enumerate(segs):
        txt=re.sub(r'<[^>]+>','',txt).replace('־',' ')
        for raw in txt.split():
            core=re.sub('[״"“”]','',raw).strip('–—-׳\'()[]')
            if not skel(core): continue
            toks.append({'raw':core,'sk':skel(core),'seg':si})
    return toks

def partition(letters,words):
    """Can the letters of an abbreviation be cut into pieces, each the start of the next word?"""
    @functools.lru_cache(None)
    def go(i,k):
        if k==len(words): return i==len(letters)
        w=words[k]
        for n in range(1,min(len(w),len(letters)-i)+1):
            if letters[i:i+n]==w[:n] and go(i+n,k+1): return True
            if letters[i:i+n]!=w[:n]: break
        return False
    return go(0,0)

def align(V,S):
    n,m=len(V),len(S); BAND=90; INF=1e9
    vs=[skel(v['t']) for v in V]; va=[is_abbr(v['t']) for v in V]
    def c1(i,j):
        a,b=vs[i],S[j]['sk']
        if not a: return 0.9
        if a==b: return 0
        if loose(a)==loose(b): return 0.1
        if va[i] and b.startswith(a): return 0.08
        if a[0]!=b[0] and a[-1]!=b[-1]: return 1.4
        return 1.5-1.2*difflib.SequenceMatcher(None,a,b).ratio()
    cost=[dict() for _ in range(n+1)]; back=[dict() for _ in range(n+1)]
    cost[0][0]=0
    for i in range(n+1):
        lo=max(0,int(i*m/max(n,1))-BAND); hi=min(m,int(i*m/max(n,1))+BAND)
        for j in range(lo,hi+1):
            c=cost[i].get(j)
            if c is None: continue
            def put(i2,j2,cc,how):
                if cc<cost[i2].get(j2,INF): cost[i2][j2]=cc; back[i2][j2]=(i,j,how)
            if i<n: put(i+1,j,c+(0.6 if not vs[i] else 1.0),'v')
            if j<m: put(i,j+1,c+1.0,'s')
            if i<n and j<m: put(i+1,j+1,c+c1(i,j),1)
            if i<n and va[i] and vs[i]:
                for k in range(2,6):
                    if j+k>m: break
                    if partition(vs[i],tuple(S[x]['sk'] for x in range(j,j+k))): put(i+1,j+k,c+0.05,k)
    # walk back
    res=[None]*n; i=n; j=min(cost[n],key=lambda x:cost[n][x]+abs(m-x))
    while (i,j)!=(0,0):
        pi,pj,how=back[i][j]
        if how not in('v','s'): res[pi]=(pj,j)
        i,j=pi,pj
    return res

def gemara_layer(d,sef):
    V=page_words(d,'g'); S=s_tokens(sef['he'])
    res=align(V,S)
    gw=[]; seg=0; stats={'exact':0,'abbr':0,'other':0,'none':0}
    # words that matched nothing take the passage of the next matched word
    segof=[None]*len(V)
    for i,r in enumerate(res):
        if r: segof[i]=S[r[0]]['seg']
    nxt=None
    for i in range(len(V)-1,-1,-1):
        if segof[i] is None: segof[i]=nxt if nxt is not None else (S[-1]['seg'] if S else 0)
        else: nxt=segof[i]
    for i,(v,r) in enumerate(zip(V,res)):
        t=v['t']; core=t.strip('.,:;'); tail=t[len(t.rstrip('.,:;')):]
        disp=None; exp=None
        if r:
            toks=S[r[0]:r[1]]; spun=''
            m=re.search('['+re.escape(PUN)+']+$',toks[-1]['raw'])
            if m: spun=m.group(0)
            body=' '.join(x['raw'].rstrip(PUN) for x in toks)
            if len(toks)==1 and skel(core)==toks[0]['sk'] and not is_abbr(core):
                disp=body+(tail or spun); stats['exact']+=1
            else:
                if is_abbr(core): exp=body; stats['abbr']+=1
                else: stats['other']+=1
                disp=core+(tail or spun)
        else: stats['none']+=1
        gw.append([segof[i],disp if disp and disp!=t else 0,exp or 0])
    return V,gw,stats

def clean_en(h):
    h=re.sub(r'<sup[^>]*>.*?</sup>','',h); h=re.sub(r'<i class="footnote">.*?</i>','',h)
    return re.sub(r'<(?!/?(b|i|br)\b)[^>]+>','',h).strip()
def clean_he(h):
    h=re.sub(r'<sup[^>]*>.*?</sup>','',h); h=re.sub(r'<i class="footnote">.*?</i>','',h)
    h=re.sub(r'<i data-[^>]*></i>','',h)
    h=re.sub(r'<(?!/?(b|br)\b)[^>]+>','',h)
    return re.sub(r'\s+',' ',h).strip()

# ---------- Rashi and Tosafos comments ----------
def comments(d,kind):
    W=page_words(d,kind); out=[]; cur=None
    head=lambda w:w['st'] in('rb','bigi')
    for i,w in enumerate(W):
        if head(w) and (i==0 or not head(W[i-1])):
            cur={'a':i,'dh':[]}; out.append(cur)
        if cur is None: cur={'a':0,'dh':[],'cont':1}; out.append(cur)   # runs on from the page before
        if head(w) and i==cur['a']+len(cur['dh']): cur['dh'].append(w['t'])
    for c,nx in zip(out,out[1:]+[None]): c['b']=nx['a'] if nx else len(W)
    # the large first word of the page's Tosafos stands outside the lines
    for n,bg in enumerate(d['bigs']):
        if bg['k']!=kind: continue
        near=[c for c in out if not c.get('cont') and W[c['a']]['st']=='rb' and abs(d['lines'][W[c['a']]['li']]['y']-bg['y'])<12]
        if near: near[0]['dh']=[bg['t']]+near[0]['dh']; near[0]['big']=n; continue
        # a heading of one word: the large word is all of it, and the comment's own words follow in the lines
        first={}
        for i,w in enumerate(W): first.setdefault(w['li'],i)
        cand=sorted((abs(d['lines'][li]['y']-bg['y']),i) for li,i in first.items() if d['lines'][li]['k']==kind)
        if cand and cand[0][0]<40:
            i=cand[0][1]; at=[c for c in out if c['a']==i and not c.get('cont')]
            if at: at[0]['dh']=[bg['t']]+at[0]['dh']; at[0]['big']=n
            else: out.append({'a':i,'dh':[bg['t']],'big':n}); out.sort(key=lambda c:c['a'])
        else: print('   note: a large first word found no comment',kind,bg['t'])
    for c,nx in zip(out,out[1:]+[None]): c['b']=nx['a'] if nx else len(W)
    return W,out

def sef_comments(pool,title):
    out=[]
    for pg,sef in pool:
        for l in sef['links']:
            if l['title']!=title or l['category']!='Commentary': continue
            m=re.search(r' (\d+[ab]):(\d+):(\d+)$',l['ref'])
            if not m: continue
            he=l['he'] if isinstance(l['he'],str) else ' '.join(l['he'])
            dh=clean_he(he).split(' - ')[0]
            if len(dh)>90: dh=dh.split('. ')[0]
            out.append({'pg':m.group(1),'seg':int(m.group(2))-1,'n':int(m.group(3)),'dh':dh})
    out.sort(key=lambda c:(int(c['pg'][:-1]),c['pg'][-1],c['seg'],c['n']))
    return out

def dh_words(dh):
    ws=[]
    for t in dh:
        s=skel(t)
        if s in('כו','וכו','וגו','גו'): break
        if s: ws.append(s)
    return ws

def same(a,b):
    """0 no, 1 near enough, 2 the same word."""
    if a==b: return 2
    if len(a)==1 or len(b)==1: return 1 if (b.startswith(a) or a.startswith(b)) else 0      # ר' for רבי
    if len(loose(a))>=2 and loose(a)==loose(b): return 1
    if abs(len(a)-len(b))<=2 and (b.startswith(a) or a.startswith(b) or b.endswith(a) or a.endswith(b)): return 1
    n=0
    while n<min(len(a),len(b)) and a[n]==b[n]: n+=1
    if n>=3 or (n>=2 and min(len(a),len(b))<=3): return 1
    return 1 if len(a)>3 and difflib.SequenceMatcher(None,a,b).ratio()>=0.75 else 0

def run_at(gsk,s,want):
    """How much of the comment's opening words stands in the Gemara from word s."""
    k=e=0; j=s; last=s
    while k<len(want) and j<len(gsk):
        q=same(want[k],gsk[j])
        if q: k+=1; e+=q==2; last=j; j+=1
        elif k>0 and j-last<=1: j+=1                 # one word of the Gemara passed over
        else: break
    return k,e,last+1

def find_target(gsk,want,lo,hi,after):
    """Where the comment's opening words stand: the fullest match, inside the passage Sefaria
    gives if it can be, and not before the comment that precedes it."""
    best=None
    for w,drop in ((want,0),(want[1:],1)):
        if not w: continue
        for s in range(len(gsk)):
            k,e,end=run_at(gsk,s,w)
            if not k: continue
            inseg=lo<=s<hi
            if k<min(2,len(w)) and not inseg: continue
            if len(w)==1 and drop: continue
            dist=0 if inseg else min(abs(s-lo),abs(s-hi))
            score=3*k+e+(4 if inseg else 0)+(1.5 if s>=after else 0)-min(dist,60)/20-2*drop-(0.001*s)
            if best is None or score>best[0]: best=(score,s,end,k,inseg)
    return best

def link_comments(page,d,kind,title,pool,G,gw):
    W,C=comments(d,kind); SC=sef_comments(pool,title)
    gsk=[skel(g['t']) for g in G]; segs=[x[0] for x in gw]
    used=set(); out=[]; rep=[]; prev=0; after=0
    for c in C:
        want=dh_words(c['dh']); key=''.join(want)
        tgt=None; off=None; how='none'
        if want:
            # the same comment on Sefaria, to learn which passage it belongs to
            def score(s):
                sw=dh_words(s['dh'].split()); n=len(want)
                return max(difflib.SequenceMatcher(None,key,''.join(x)).ratio() for x in (sw,sw[:n],sw[:n+1],sw[1:],sw[1:n+1]) )
            cand=[(score(s),-abs(i-prev),i) for i,s in enumerate(SC) if i not in used]
            cand=[x for x in cand if x[0]>=0.72]
            lo=hi=None
            if cand:
                r,_,i=max(cand); s=SC[i]; used.add(i); prev=i
                if s['pg']==page:
                    idx=[k for k,sg in enumerate(segs) if sg==s['seg']]
                    if idx: lo,hi=idx[0],idx[-1]+1
                else: off=s['pg']; how='other page'
            if off is None:
                f=find_target(gsk,want,lo if lo is not None else 0,hi if hi is not None else len(G),after)
                fx=FIX.get(f"{conf.M['slug']} {page} {kind} {' '.join(c['dh']).rstrip('.')}")
                if fx:
                    fw=[skel(x) for x in fx.split()]
                    at=[k for k in range(len(gsk)) if gsk[k:k+len(fw)]==fw]
                    if at: tgt=[at[0],at[0]+len(fw)]; how='sefaria+words'
                if tgt: pass
                elif f and (f[4] or f[3]>=2):
                    tgt=[f[1],f[2]]; how='sefaria+words' if lo is not None else 'words only'
                elif lo is not None: tgt=[lo,hi]; how='sefaria passage only'
                if tgt: after=tgt[0]
        elif c.get('cont'): how='continues'
        o={'a':c['a'],'b':c['b'],'n':len(c['dh'])-(1 if 'big' in c else 0)}
        if 'big' in c: o['big']=c['big']
        if tgt: o['g']=tgt
        if off: o['p']=off
        out.append(o)
        rep.append((how,' '.join(c['dh'])[:40],' '.join(g['t'] for g in G[tgt[0]:tgt[1]])[:60] if tgt else (off or '')))
    return W,out,rep

# ---------- references in brackets ----------
GEM={c:v for c,v in zip('אבגדהוזחטיכלמנסעפצקרשת',[1,2,3,4,5,6,7,8,9,10,20,30,40,50,60,70,80,90,100,200,300,400])}
def gem(s):
    s=s.replace('"','').replace("'",'')
    return sum(GEM.get(ch,0) for ch in s) if s and all(ch in GEM for ch in s) else 0
def there(en,p):
    """A page of the Talmud as a place on this site, if the site has it: this masechta, or another one."""
    m=conf.by_en(en.replace('_',' '))
    if not m or not conf.built(m) or m['slug'] in conf.HOLD or p not in conf.pages(m): return None
    return {'p':p} if m is conf.M else {'m':m['slug'],'p':p}
def parse_ref(txt):
    """'לקמן דף מו.' -> page in this masechta; 'גיטין דף כ:' or 'שמות כא' -> Sefaria."""
    t=re.sub(r'[()\[\]]','',txt).strip()
    t=re.sub(r'^(לקמן|לעיל|ע\'|עי\'|עיין|וע\'|לקמן בפרקין|לעיל בפרקין)\s+','',t)
    m=re.match(r'^(?:(.+?)\s+)?(?:דף\s+)?([א-ת]{1,3})([.:])(?:\s.*)?$',t)
    if m:
        name,dafl,am=m.group(1),gem(m.group(2)),('a' if m.group(3)=='.' else 'b')
        if name: name=re.sub(r'\s*דף$','',name).strip()
        if dafl:
            if not name or name in('שם',): return {'p':f'{dafl}{am}'} if not name else None
            if name in MASECHTOS:
                en=MASECHTOS[name]
                return there(en,f'{dafl}{am}') or {'u':f'https://www.sefaria.org/{en}.{dafl}{am}'}
    m=re.match(r'^(.+?)\s+([א-ת]{1,3})$',t)
    if m and m.group(1) in BOOKS and gem(m.group(2)):
        return {'u':f'https://www.sefaria.org/{BOOKS[m.group(1)]}.{gem(m.group(2))}'}
    return None

def find_refs(W):
    out=[]; i=0
    while i<len(W):
        if W[i]['t'].startswith('(') or W[i]['t'].startswith('['):
            j=i
            while j<len(W) and j-i<7 and not re.search(r'[)\]]',W[j]['t']): j+=1
            if j<len(W) and j-i<7:
                txt=' '.join(w['t'] for w in W[i:j+1]); txt=txt[:max(txt.rfind(')'),txt.rfind(']'))+1]
                r=parse_ref(txt)
                if r: out.append([i,j+1,r])
                i=j
        i+=1
    return out

# ---------- the margin ----------
def heb(n,geresh=True):
    s=''
    for v,c in ((400,'ת'),(300,'ש'),(200,'ר'),(100,'ק'),(90,'צ'),(80,'פ'),(70,'ע'),(60,'ס'),(50,'נ'),(40,'מ'),(30,'ל'),(20,'כ'),(10,'י'),(9,'ט'),(8,'ח'),(7,'ז'),(6,'ו'),(5,'ה'),(4,'ד'),(3,'ג'),(2,'ב'),(1,'א')):
        while n>=v: s+=c; n-=v
    s=s.replace('יה','טו').replace('יו','טז')
    if not geresh: return s
    return s[:-1]+'"'+s[-1] if len(s)>1 else s
SECT={'Even HaEzer':'אה"ע','Choshen Mishpat':'ח"מ',"Yoreh De'ah":'י"ד','Orach Chayim':'א"ח'}
RAMBAM_SHORT={'סנהדרין והעונשין המסורין להם':'סנהדרין','מלווה ולווה':'מלוה ולוה'}
def ein_text(links):
    """Sefaria's Ein Mishpat links for one place, worded as on the page."""
    parts=[]; tur={}; sa={}; order=[]
    for l in links:
        r=l['ref']
        m=re.match(r'Mishneh Torah, (.+) (\d+):(\d+)$',r)
        if m:
            he=re.sub(r'^משנה תורה, הלכות ','',l['sourceHeRef']).rsplit(' ',1)[0]
            he=RAMBAM_SHORT.get(he,he)
            order.append(('mt',he,int(m.group(2)),int(m.group(3)))); continue
        m=re.match(r'Sefer Mitzvot Gadol, (Positive|Negative) Commandments (\d+)',r)
        if m: order.append(('smag','עשין' if m.group(1)=='Positive' else 'לאוין',int(m.group(2)))); continue
        m=re.match(r'Tur, (.+) (\d+)$',r)
        if m: order.append(('tur',m.group(1),int(m.group(2)))); continue
        m=re.match(r'Shulchan Arukh, (.+) (\d+):(\d+)$',r)
        if m: order.append(('sa',m.group(1),int(m.group(2)),int(m.group(3)))); continue
    out=[]; i=0; lastbook=None; lastsect=None
    while i<len(order):
        o=order[i]
        if o[0]=='mt':
            L=heb(o[2],False); ch='פ"'+L if len(L)==1 else 'פ'+L[:-1]+'"'+L[-1]      # פ"ד, פכ"א
            if o[1]==lastbook: out.append(f"ו{ch} הל' {heb(o[3],False)}")
            else: out.append(("מיי' " if lastbook is None else 'ו')+f"{ch} מהל' {o[1]} הל' {heb(o[3],False)}")
            lastbook=o[1]
        elif o[0]=='smag': out.append(f'סמג {o[1]} {heb(o[2],False)}')
        elif o[0]=='tur':
            nx=order[i+1] if i+1<len(order) else None
            if nx and nx[0]=='sa' and nx[1]==o[1] and nx[2]==o[2]:
                if lastsect==o[1]: out.append(f"וסי' {heb(o[2],False)} סעיף {heb(nx[3],False)}")
                else: out.append(f"טוש\"ע {SECT.get(o[1],o[1])} סי' {heb(o[2],False)} סעיף {heb(nx[3],False)}")
                lastsect=o[1]; i+=1
            else: out.append(f'טור {SECT.get(o[1],o[1])} סי\' {heb(o[2],False)}')
        elif o[0]=='sa': out.append(f'ש"ע {SECT.get(o[1],o[1])} סי\' {heb(o[2],False)} סעיף {heb(o[3],False)}')
        i+=1
    return ' '.join(out)+':'

def short_ref(l):
    """'Yevamot 52a:9-10' -> 'יבמות נב.' as the Mesoras HaShas prints it."""
    r=l['ref']
    m=re.match(r'^(.+?) (\d+)([ab])(?::.*)?$',r)
    he=l['sourceHeRef']
    if m and l['category']=='Talmud':
        name=re.sub(r' [א-ת״׳]+ [אב](:.*)?$','',he)
        return f"{name} {heb(int(m.group(2)),False)}{'.' if m.group(3)=='a' else ':'}"
    return re.sub('[׳]','',he).replace('״','"')

def seg_of(anchor):
    m=re.search(r':(\d+)',anchor); return int(m.group(1))-1 if m else 0

def margin(page,sef,G,gw,d):
    first={}                                   # first Gemara word of each passage
    for i,x in enumerate(gw): first.setdefault(x[0],i)
    def at(seg): return first.get(seg,first.get(min(first,key=lambda s:abs(s-seg)),0))
    notes=[]
    # Ein Mishpat: one entry per place; neighbouring places with the same sources share an entry
    by={}
    for l in sef['links']:
        if 'ein mishpat' in l['type']: by.setdefault(seg_of(l['anchorRef']),[]).append(l)
    groups=[]
    for sg in sorted(by):
        key=tuple(l['ref'] for l in by[sg])
        if groups and groups[-1]['key']==key: groups[-1]['segs'].append(sg)
        else: groups.append({'key':key,'segs':[sg],'links':by[sg]})
    letter=0
    for g in groups:
        marks=[]
        for _ in g['segs']: letter+=1; marks.append(heb(letter,False))
        src=[]
        for l in g['links']:
            he=l['he'] if isinstance(l['he'],str) else ''
            if l['ref'].startswith(('Mishneh Torah','Shulchan Arukh')) and he:
                src.append({'t':re.sub('[׳]','',l['sourceHeRef']).replace('״','"'),'h':clean_he(he),'u':'https://www.sefaria.org/'+l['ref'].replace(' ','_')})
            else: src.append({'t':re.sub('[׳]','',l['sourceHeRef']).replace('״','"'),'u':'https://www.sefaria.org/'+l['ref'].replace(' ','_')})
        notes.append({'k':'ein','m':' '.join(marks),'t':ein_text(g['links']),'w':at(g['segs'][0]),'seg':g['segs'][0],'src':src})
    seen=set()
    for l in sef['links']:
        sg=seg_of(l['anchorRef'])
        if 'mesorat' in l['type']:
            t=short_ref(l)
            mk=re.match('^'+conf.M['en']+r' (\d+)([ab])',l['ref'])
            if mk:                                          # the print says above or below, not the masechta's name
                here=(int(page[:-1]),page[-1]); there_=(int(mk.group(1)),mk.group(2))
                t=('לקמן ' if there_>here else 'לעיל ')+t.replace(conf.M['he']+' ','')
            if (sg,t) in seen: continue
            seen.add((sg,t))
            o={'k':'mes','t':t,'w':at(sg),'seg':sg}
            m=re.match(r'^([A-Z][A-Za-z ]+?) (\d+[ab])',l['ref'])
            on=there(m.group(1),m.group(2)) if m else None
            if on: o.update(on)
            else: o['u']='https://www.sefaria.org/'+l['ref'].replace(' ','_')
            he=l['he'] if isinstance(l['he'],str) else ' '.join(x for x in l['he'] if isinstance(x,str))
            if he and len(he)<1500: o['h']=clean_he(he)
            notes.append(o)
        elif l['category']=='Tanakh' and re.search(r' \d+:\d+$',l['ref']):
            he=l['he'] if isinstance(l['he'],str) else ' '.join(l['he'])
            he=re.sub(r'&\w+;',' ',re.sub(r'<[^>]+>','',he)); he=re.sub('[\u0591-\u05af\u05bd\u05c0\u05c3]','',he).replace('\u05be',' ')
            he=re.sub(r'\[[^\]]*\]\s*\(([^)]*)\)',r'\1',he)          # where Sefaria shows read and written, keep the written
            # Torah Or lists the verses the Gemara quotes: keep a verse only if its words stand in the passage
            vw=[skel(x) for x in he.split() if skel(x)]; gs=[skel(g['t']) for g,x in zip(G,gw) if x[0]==sg]
            if not any(vw[a:a+2]==gs[b:b+2] for a in range(len(vw)-1) for b in range(len(gs)-1)): continue
            he=re.sub(r'\s+',' ',re.sub(r'[{}פס]\s*$','',he)).strip()
            book,rest=l['sourceHeRef'].rsplit(' ',1); ch=rest.split(':')[0]
            t=f"{book} {re.sub('[׳״]','',ch)}"
            if (sg,l['ref']) in seen: continue
            seen.add((sg,l['ref']))
            notes.append({'k':'tor','t':t,'h':he,'w':at(sg),'seg':sg,'u':'https://www.sefaria.org/'+l['ref'].replace(' ','_')})
    riz=[l for l in sef['links'] if l['title']=='Tosafot Ri HaZaken']
    riz.sort(key=lambda l:int(re.search(r':(\d+)$',l['ref']).group(1)))
    for l in riz:
        he=l['he'] if isinstance(l['he'],str) else ' '.join(l['he'])
        sg=seg_of(l['anchorRef'])
        notes.append({'k':'riz','h':clean_he(he),'w':at(sg),'seg':sg})
    notes.sort(key=lambda n:(n['w'],{'ein':0,'mes':1,'tor':2,'riz':3}[n['k']]))
    return notes

BACK=[('Ran','ר"ן'),('Rif','רי"ף'),('Rosh','רא"ש'),('Chidushei Halachot','מהרש"א'),('Chidushei Agadot','מהרש"א — חידושי אגדות'),('Yam shel Shelomoh','מהרש"ל — ים של שלמה')]
def back_of_book(sef,gw):
    first={}
    for i,x in enumerate(gw): first.setdefault(x[0],i)
    out=[]; seen=set()
    for title,he_title in BACK:
        ls=[l for l in sef['links'] if l['title']==title and l['category']=='Commentary']
        ls.sort(key=lambda l:(seg_of(l['anchorRef']),l['ref']))
        for l in ls:
            if l['ref'] in seen: continue
            seen.add(l['ref'])
            he=l['he'] if isinstance(l['he'],str) else ' '.join(x for x in l['he'] if isinstance(x,str))
            sg=seg_of(l['anchorRef'])
            ref=re.sub('[׳]','',l['sourceHeRef']).replace('״','"')
            ref=re.sub(r'^(רי"ף|פסקי הרא"ש על|חדושי הלכות על|חידושי אגדות על|ים של שלמה על)\s*','',ref)
            out.append({'s':he_title,'r':ref,'seg':sg,'w':first.get(sg,0),'h':clean_he(he),'u':'https://www.sefaria.org/'+l['ref'].replace(' ','_')})
    return out

def abbr_words(st,kind,W,done=None):
    """Spell out the abbreviations. Most mean one thing on a page; where a word means something
    else in its place (inside a reference, in Tosafos), it is kept for that word alone."""
    ax=st['ax'].setdefault(kind,{}); depth=0; prev=''
    for i,w in enumerate(W):
        t=w['t']
        opens=t.startswith(('(','[')); inref=depth>0 or opens
        core=t.strip('.,:;()[]')
        if is_abbr(core) and not (done and done[i]):
            e=expand(core,kind,prev,inref)
            if e:
                if core not in st['abbr']: st['abbr'][core]=e
                elif st['abbr'][core]!=e: ax[str(i)]=e
        if opens: depth=1
        if re.search(r'[)\]]',t): depth=0
        prev=core
STOP=set('you i we me my a an the of to in on at by or and is it be as he she his her its for with one not no that this who whom which what there their they them from into out up off any all are was were has have had been being will would shall may can'.split())
def stem(w):
    w=w.lower()
    for suf in ('ing','ed','es','s','e'):
        if w.endswith(suf) and len(w)-len(suf)>=3: return w[:-len(suf)]
    return w
_ens={}
def en_stems(t):
    if t not in _ens:
        if len(_ens)>400: _ens.clear()
        _ens[t]=set(stem(w) for w in re.findall(r"[A-Za-z]+",re.sub(r'<[^>]+>',' ',t)))
    return _ens[t]
_sef={}
def sef_load(p):
    import gzip
    f=conf.sef(p)
    if f not in _sef:
        with gzip.open(f,'rt',encoding='utf8') as fh: _sef[f]=json.load(fh)
        if len(_sef)>6: _sef.pop(next(iter(_sef)))
    return _sef[f]
def build(out,page,report=True):
    d=json.load(open(conf.data(out,page+'.json'),encoding='utf8'))
    S=sef_load
    sef=S(page)
    idx=json.load(open(conf.data(out,'index.json'),encoding='utf8'))
    names=[p['page'] for p in idx['pages']]; i=names.index(page)
    pool=[(p,S(p)) for p in names[max(0,i-1):i+2] if os.path.exists(conf.sef(p))]
    G,gw,stats=gemara_layer(d,sef)
    st={'page':page,'gw':gw,'segs':[{'he':re.sub(r'<[^>]+>','',h),'en':clean_en(e)} for h,e in zip(sef['he'],sef['en'])],'com':{},'refs':{},'abbr':{},'ax':{}}
    reps={}
    for kind,title in(('r','Rashi'),('t','Tosafot')):
        W,C,rep=link_comments(page,d,kind,title,pool,G,gw)
        st['com'][kind]=C; reps[kind]=rep
        st['refs'][kind]=find_refs(W)
        abbr_words(st,kind,W)
    st['refs']['g']=find_refs(G)
    abbr_words(st,'g',G,[x[2] for x in gw])    # Gemara abbreviations Sefaria did not spell out
    st['ax']={k:v for k,v in st['ax'].items() if v}
    st['notes']=margin(page,sef,G,gw,d)
    st['back']=back_of_book(sef,gw)
    st['src']={'he':sef['heVersion'],'en':sef['enVersion'],'license':sef['enLicense']}
    lex=os.path.join(ROOT,'sefaria','lexicon.json')
    if os.path.exists(lex):
        # Jastrow lists every word with these letters. Keep the entries whose vowels agree with
        # the word as Sefaria points it here, so that a different word of the same spelling is not shown.
        L=json.load(open(lex,encoding='utf8')); st['lex']={}
        vow=lambda t:re.sub('[^\u05b0-\u05bc\u05c1\u05c2\u05d0-\u05ea]','',t)
        lexp={}; st['lx']=[]
        for wi,(g,x) in enumerate(zip(G,gw)):
            k=skel(g['t'])
            if len(k)<3 or not L.get(k) or not x[1] or is_abbr(g['t']): continue
            v=vow(x[1]); cuts=[0]+[m.start() for m in re.finditer('[\u05d0-\u05ea]',v)][1:3]
            best=[]
            for head,gloss in L[k]:
                if not gloss: continue
                h=vow(re.sub(r'\s+[IVX]+$','',head))
                sim=max(difflib.SequenceMatcher(None,h,v[c:]).ratio() for c in cuts)
                if sim>=0.9: best.append((sim,head,gloss))
            # Show a meaning only where it is not in doubt: one entry fits, Jastrow does not number it
            # as one of several words spelled alike, and the English of this very passage uses the
            # same word. Jastrow lists every sense a spelling can have (לביאה is also a lioness);
            # the translation of the passage says which one is meant here.
            if len(best)==1 and not re.search(r'[IVX²³⁴*]',best[0][1]) and 'same' not in best[0][2] and len(best[0][2])>3 and k not in LEX_SKIP:
                en=en_stems(st['segs'][x[0]]['en']) if x[0] is not None and 0<=x[0]<len(st['segs']) else set()
                ok=[]
                for piece in re.split(r'[;,]',best[0][2]):
                    piece=piece.strip()
                    if re.search(r'[ʿăṭ?…]',piece) or len(piece)<2 or re.match(r'^(v|emph|fem|masc|Part.*|Imperat.*|Chald|const.*|adj|pl|plene|denom|halakhah|bram|locale|pak|yaba\w+|est qui|Gufa)$',piece,re.I): continue
                    ws=[stem(w) for w in re.findall(r"[A-Za-z]+",piece) if w.lower() not in STOP]
                    if ws and all(w in en for w in ws) and piece.lower() not in [o.lower() for o in ok]: ok.append(piece)
                if ok:
                    e=lexp.setdefault(k,[best[0][1],[]])
                    for o in ok:
                        if o not in e[1]: e[1].append(o)
                    st['lx'].append(wi)
        st['lex']={k:[[h,'; '.join(g[:3])]] for k,(h,g) in lexp.items()}
    os.makedirs(conf.data(out,'study'),exist_ok=True)
    json.dump(st,open(conf.data(out,'study',page+'.json'),'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
    if report:
        print(f"== {page}: {len(G)} Gemara words {stats}; passages {len(st['segs'])}; notes {len(st['notes'])}; back {len(st['back'])}")
        for kind in 'rt':
            hows={}
            for h,_,_ in reps[kind]: hows[h]=hows.get(h,0)+1
            print('  ',kind,len(reps[kind]),'comments',hows,'refs',len(st['refs'][kind]))
    return st,G,reps,d

if __name__=='__main__':
    out=sys.argv[1]; conf.use(sys.argv[2]); pages=sys.argv[3:] or [p for p in conf.pages() if os.path.exists(conf.sef(p))]   # usage: study.py <out> <masechta> [pages]
    for p in pages: build(out,p)
    f=conf.data(out,'index.json'); idx=json.load(open(f,encoding='utf8'))
    for p in idx['pages']:
        if p['page'] in pages: p['s']=1
    json.dump(idx,open(f,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
