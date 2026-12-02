import json,os,sys,time,urllib.request
out=sys.argv[1]  # usage: fetch.py <raw dir>
pages=[f"{d}{s}" for d in range(2,83) for s in "ab"]
for p in pages:
    f=os.path.join(out,p+'.json')
    if os.path.exists(f) and os.path.getsize(f)>500: continue
    for attempt in range(4):
        try:
            req=urllib.request.Request(f"https://talmud.dev/api/daf/Kiddushin/{p}",headers={'User-Agent':'kiddushin-daf-build/1.0'})
            data=urllib.request.urlopen(req,timeout=60).read()
            json.loads(data); open(f,'wb').write(data); break
        except Exception as e:
            print(p,'retry',attempt,e,flush=True); time.sleep(3+attempt*3)
    time.sleep(0.6)
print('done',len([x for x in os.listdir(out) if x.endswith('.json')]))
