# Compares every line of every built page (public/data) with the source text (raw/).
# Only catchwords that had no room on the page should be reported.
import json,re,html,os,sys,collections,difflib
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
sys.path.insert(0,S+'/build'); import conf
conf.use(sys.argv[1]); slug=sys.argv[1]; pages=conf.pages()       # usage: check_text.py <masechta>
kmap={'mainText':'g','rashi':'r','tosafot':'t'}
fixes=json.load(open(S+'/build/fixes.json')).get(slug,{})
def rawlines(h):
    h=re.sub(r'<[^>]+>','',re.sub(r'(?<![<\w/])span class="[^"]*">','',h))
    return [t for t in (re.sub(r'\s+',' ',ln).strip() for ln in html.unescape(h).split('\n')) if t]
probs=[]; odd=[]; chars=collections.Counter(); cwbad=[]
allcw={}
for p in pages:
    d=json.load(open(S+f'/public/data/{slug}/{p}.json')); raw=json.load(open(S+f'/raw/{slug}/{p}.json'))
    allcw[p]=d['cws']
    bigw=collections.Counter()
    def addbig(o):
        if isinstance(o,str):
            for w in o.split(): bigw[w]+=1
        elif isinstance(o,dict):
            for v in o.values(): addbig(v)
        elif isinstance(o,list):
            for v in o: addbig(v)
    addbig(d['bigs']); addbig(d['cws']); addbig(d.get('box'))
    for rk,k in kmap.items():
        h=raw.get(rk,{}).get('hebrew','') if isinstance(raw.get(rk),dict) else ''
        for a,b in fixes.get(p,{}).get({'mainText':'main'}.get(rk,rk),[]): h=h.replace(a,b,1)
        R=rawlines(h)
        B=[re.sub(r'\s+',' ',''.join(r[1] for r in l['r'])).strip() for l in d['lines'] if l['k']==k]
        rt=' '.join(R).split(); bt=' '.join(B).split()
        sm=difflib.SequenceMatcher(None,rt,bt,autojunk=False)
        for tag,i1,i2,j1,j2 in sm.get_opcodes():
            if tag=='equal': continue
            if tag=='delete' and all(bigw[w]>0 for w in rt[i1:i2]):
                continue
            probs.append((p,k,tag,rt[max(0,i1-2):i2+2],bt[max(0,j1-2):j2+2]))
        # line-by-line: every built line must equal a raw line, apart from removed big/catch words
        Rset=R[:]; ri=0
        rest=None    # the second half of a source line that the build set as two lines (see parse.unmerge)
        for i,b in enumerate(B):
            if rest is not None:
                if b.split()==rest or (rest[-len(b.split()):]==b.split() and all(bigw[w]>0 for w in rest[:-len(b.split())])): rest=None; continue
                rest=None
            # find raw line that ends with same last word and starts with the same first word (after removing bigs)
            ok=False
            if k!='g':
                for j in range(ri,min(ri+3,len(R))):
                    rw=R[j].split(); bw=b.split()
                    if len(bw)<len(rw) and rw[:len(bw)]==bw and rw!=bw: ok=True; rest=rw[len(bw):]; ri=j+1; break
                    if rw==bw: break
                if ok: continue
            for j in range(ri,min(ri+3,len(R))):
                rw=R[j].split(); bw=b.split()
                if rw==bw or (rw[-len(bw):]==bw and all(bigw[w]>0 for w in rw[:-len(bw)])) : ok=True; ri=j+1; break
            if not ok: probs.append((p,k,'LINE',i+1,b[:60], R[ri][:60] if ri<len(R) else None))
            if re.search(r'[A-Za-z0-9\[\]\*\{\}<>&#@_=+|\\/]',b): odd.append((p,k,i+1,b[:100]))
        for ch in ''.join(B): chars[ch]+=1
print('PROBLEMS',len(probs))
for x in probs[:80]: print(' ',x)
print('ODD',len(odd))
for x in odd: print(' ',x)
print({c:n for c,n in chars.items() if not ('א'<=c<='ת') and c not in " "})
