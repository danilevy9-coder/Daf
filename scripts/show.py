# usage: show.py <page> ...   prints the Gemara lines and Sefaria's English segments (for colour coding)
import sys,json,re,os,urllib.request
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','build'))
from parse import load
strip=lambda s: re.sub(r'<[^>]+>','',s)
for p in sys.argv[1:]:
    r=load(p)
    print(f'===== {p} GEMARA')
    for i,l in enumerate(r['main']['lines']): print(i+1,''.join(t for s,t in l['runs']))
    cache=f'/home/claude/site/scans/sef{p}.json'
    if not os.path.exists(cache):
        req=urllib.request.Request(f"https://www.sefaria.org/api/v3/texts/Kiddushin.{p}?version=english",headers={'User-Agent':'kiddushin-daf-build/1.0'})
        open(cache,'wb').write(urllib.request.urlopen(req,timeout=60).read())
    d=json.load(open(cache))
    print(f'----- {p} EN')
    if os.environ.get('EN'):
        for i,e in enumerate(d['versions'][0]['text']): print(f'[{i+1}]',strip(e)[:170])
