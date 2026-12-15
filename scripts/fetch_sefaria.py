# usage: fetch_sefaria.py <Sefaria name of the masechta> <out dir> 12a 12b ...   e.g. Gittin sefaria/gittin 2a 2b
# Study data from Sefaria's public API, trimmed to what the site uses:
# the vocalised and punctuated Aramaic, the English, and the links that stand
# for the notes on a Vilna page (Ein Mishpat, Mesoras HaShas, verses) and the
# commentaries printed with it.
import gzip,json,os,sys,time,urllib.request
name=sys.argv[1]; out=sys.argv[2]; pages=sys.argv[3:]
os.makedirs(out,exist_ok=True)
KEEP={'Rashi','Tosafot','Ran','Rif','Rosh','Chidushei Halachot','Chidushei Agadot','Yam shel Shelomoh','Tosafot Ri HaZaken'}
def get(url):
    for a in range(4):
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'kiddushin-daf-build/1.0'})
            return json.loads(urllib.request.urlopen(req,timeout=90).read())
        except Exception as e:
            print('retry',a,url,e,flush=True); time.sleep(3+3*a)
    raise RuntimeError('failed '+url)
for p in pages:
    f=os.path.join(out,p+'.json.gz')
    if os.path.exists(f): continue
    ref=name.replace(' ','_')+'.'+p
    try: he=get(f'https://www.sefaria.org/api/v3/texts/{ref}?version=hebrew%7CWilliam%20Davidson%20Edition%20-%20Vocalized%20Aramaic&return_format=text_only')
    except RuntimeError as e:
        print(p,'SKIPPED (no text on Sefaria)',flush=True); continue
    en=get(f'https://www.sefaria.org/api/v3/texts/{ref}?version=english%7CWilliam%20Davidson%20Edition%20-%20English')
    links=[]
    for l in get(f'https://www.sefaria.org/api/links/{ref}?with_text=1'):
        t=(l.get('collectiveTitle') or {}).get('en')
        if (l['category']=='Commentary' and t in KEEP) or 'ein mishpat' in l['type'] or 'mesorat' in l['type'] or l['category'] in('Tanakh','Talmud','Mishnah','Tosefta','Midrash'):
            o={k:l.get(k) for k in('ref','anchorRef','type','category','sourceHeRef','he')}|{'title':t or l['index_title']}
            tx=o['he'] if isinstance(o['he'],str) else ' '.join(x for x in (o['he'] or []) if isinstance(x,str))
            # keep only as much of each text as the site shows
            if t in('Rashi','Tosafot'): tx=tx[:160]                     # the opening words are all that is used
            elif l['category'] in('Talmud','Mishnah','Tosefta','Midrash'): tx=tx[:1500] if 'mesorat' in l['type'] else ''
            elif l['ref'].startswith(('Sefer Mitzvot Gadol','Tur,')): tx=''
            o['he']=tx; links.append(o)
    v=lambda d:d['versions'][0]
    d={'he':v(he)['text'],'heVersion':v(he)['versionTitle'],'heLicense':v(he).get('license'),
       'en':v(en)['text'],'enVersion':v(en)['versionTitle'],'enLicense':v(en).get('license'),'links':links}
    with gzip.open(f,'wt',encoding='utf8') as fh: json.dump(d,fh,ensure_ascii=False)
    print(p,'segments',len(d['he']),len(d['en']),'links',len(links),os.path.getsize(f)//1024,'KB',flush=True); time.sleep(1)
