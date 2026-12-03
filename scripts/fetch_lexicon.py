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
    sef=json.load(open(os.path.join(ROOT,'sefaria',p+'.json'),encoding='utf8'))
    V=study.page_words(d,'g'); S=study.s_tokens(sef['he']); res=study.align(V,S)
    for v,r in zip(V,res):
        k=study.skel(v['t'])
        if not r or r[1]-r[0]!=1 or k in L or len(k)<2 or study.is_abbr(v['t']): continue
        tok=S[r[0]]
        todo.append((k,tok['raw'].rstrip('.,:;?!'),f"Kiddushin.{p}.{tok['seg']+1}"))
seen=set(); n=0
for k,voc,ref in todo:
    if k in seen: continue
    seen.add(k)
    try:
        u='https://www.sefaria.org/api/words/'+urllib.parse.quote(voc)+'?lookup_ref='+ref
        r=json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'kiddushin-daf-build/1.0'}),timeout=40).read())
    except Exception as e:
        print('skip',k,e,flush=True); time.sleep(2); continue
    ent=[]
    for e in r:
        if e.get('parent_lexicon')!='Jastrow Dictionary': continue
        t=text(' '.join(senses(e.get('content',{}),[])))
        if t: ent.append([e.get('headword',''),t[:260]])
    L[k]=ent[:8]; n+=1
    if n%40==0:
        json.dump(L,open(F,'w',encoding='utf8'),ensure_ascii=False); print(n,'of',len({t[0] for t in todo}),flush=True)
    time.sleep(0.25)
json.dump(L,open(F,'w',encoding='utf8'),ensure_ascii=False)
print('done',len(L),'words;',sum(1 for v in L.values() if v),'with an entry')
