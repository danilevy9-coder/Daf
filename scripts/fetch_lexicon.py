# usage: fetch_lexicon.py 12a 12b ...   — Jastrow entries from Sefaria for the Gemara words of these pages.
# Writes sefaria/lexicon.json: { word without nikud : [[headword, definition], ...] }  (empty list = no entry found)
import json,os,re,sys,time,urllib.request,urllib.parse
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
sys.path.insert(0,os.path.join(ROOT,'build'))
import study
F=os.path.join(ROOT,'sefaria','lexicon.json')
L=json.load(open(F,encoding='utf8')) if os.path.exists(F) else {}
def senses(c,out):
    if isinstance(c,dict):
        if c.get('definition'): out.append(c['definition'])
        for s in c.get('senses',[]): senses(s,out)
    return out
def text(h):
    # Jastrow sets his English renderings in italics; keep those and leave the citations.
    out=[]
    for g in re.findall(r'<i>(.*?)</i>',h):
        g=re.sub(r'<[^>]+>','',g).strip(' ,;.')
        if re.search('[a-z]{3}',g) and g.lower() not in out and len(g)<90: out.append(g.lower() if g.isupper() else g)
    if out: return '; '.join(out[:6])
    # an entry with no italics: its opening words, up to the first citation
    p=re.sub(r'<[^>]+>','',h); p=re.sub(r'\([^)]*\)','',p)
    m=re.match(r"^[^A-Za-z]*((?:ch\.|h\.|m\.|f\.|pl\.|v\.|sam|same|pr\. n\.)?[ ,]*[a-z][a-z ,;’'-]{2,60}?)[.;—]",p.strip())
    return m.group(1).strip(' ,;') if m else ''
todo=[]
for p in sys.argv[1:]:
    d=json.load(open(os.path.join(ROOT,'public','data',p+'.json'),encoding='utf8'))
    sef=study.sef_load(p)
    V=study.page_words(d,'g'); S=study.s_tokens(sef['he']); res=study.align(V,S)
    for v,r in zip(V,res):
        k=study.skel(v['t'])
        # the site only shows a meaning for words of three letters and more
        if not r or r[1]-r[0]!=1 or k in L or len(k)<3 or k in study.LEX_SKIP or study.is_abbr(v['t']): continue
        tok=S[r[0]]
        todo.append((k,tok['raw'].rstrip('.,:;?!'),f"Kiddushin.{p}.{tok['seg']+1}"))
seen=set(); jobs=[]
for t in todo:
    if t[0] not in seen: seen.add(t[0]); jobs.append(t)
print(len(jobs),'words to look up',flush=True)
def look(job):
    k,voc,ref=job
    u='https://www.sefaria.org/api/words/'+urllib.parse.quote(voc)+'?lookup_ref='+ref
    for a in range(3):
        try:
            r=json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'kiddushin-daf-build/1.0'}),timeout=40).read()); break
        except Exception as e:
            time.sleep(2+3*a)
    else: return k,None
    ent=[]
    for e in r:
        if e.get('parent_lexicon')!='Jastrow Dictionary': continue
        t=text(' '.join(senses(e.get('content',{}),[])))
        if t: ent.append([e.get('headword',''),t[:260]])
    return k,ent[:8]
from concurrent.futures import ThreadPoolExecutor
n=0; miss=0
with ThreadPoolExecutor(10) as ex:
    for k,ent in ex.map(look,jobs):
        n+=1
        if ent is None: miss+=1
        else: L[k]=ent
        if n%200==0:
            json.dump(L,open(F,'w',encoding='utf8'),ensure_ascii=False); print(n,'of',len(jobs),'not reached',miss,flush=True)
json.dump(L,open(F,'w',encoding='utf8'),ensure_ascii=False)
print('done',len(L),'words;',sum(1 for v in L.values() if v),'with an entry; not reached',miss)
