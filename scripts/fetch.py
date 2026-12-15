# usage: fetch.py <masechta>     e.g. fetch.py gittin
# The page text with the Vilna line breaks, from the talmud.dev feed, into raw/<masechta>/.
# The masechta must be listed in build/conf.py. Pages already fetched are skipped.
import json,os,sys,time,urllib.request,urllib.parse
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','build'))
import conf
m=conf.use(sys.argv[1]); out=os.path.join(conf.ROOT,'raw',m['slug']); os.makedirs(out,exist_ok=True)
for p in conf.pages():
    f=os.path.join(out,p+'.json')
    if os.path.exists(f) and os.path.getsize(f)>500: continue
    for attempt in range(4):
        try:
            req=urllib.request.Request('https://talmud.dev/api/daf/'+urllib.parse.quote(m['en'])+'/'+p,headers={'User-Agent':'daf-build/1.0'})
            data=urllib.request.urlopen(req,timeout=60).read()
            json.loads(data); open(f,'wb').write(data); break
        except Exception as e:
            print(p,'retry',attempt,e,flush=True); time.sleep(4+4*attempt)
    else: print(p,'FAILED',flush=True)
    time.sleep(0.4)
print('done',len(os.listdir(out)),'pages')
