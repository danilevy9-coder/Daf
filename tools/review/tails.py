# tails.py : question segments that run on past their last question mark (the answer was never split off)
import lib,os,re,sys,json
import seq
CH=('אי','או דילמא','או דלמא','והתני','והתורה','והתני'+"'",'וכ"ת','דלמא','ודלמא','דילמא','ודילמא','וכו'+"'",'וחכ"א','אלא מעתה','הניחא','בשלמא','אי אמרת','והרי','מאי','מי','אמאי','והלא','ואמאי','וכי','אטו','ומי','ומאי','והא','והתניא','והתנן','והאמר','והכתיב','ורמינהו','ורמינהי','מיתיבי','אילימא','אי נימא','אלימא','דאי','דהא','דתניא','דתנן','דכתיב','שנאמר','דאמר','ועוד','ותו','וכי תימא','אי הכי','א"ה','קשיא','תיובתא','וליטעמיך','ולטעמיך')
def find(slug,minlen=5):
    out=[]
    for p,d in lib.cache(slug).items():
        st=lib.parse(slug,p); cl={c['a']:c for c in d['cl']}
        for i,(a,c) in enumerate(st):
            if c!='question': continue
            e=st[i+1][0] if i+1<len(st) else len(d['words'])
            v=d['v'][a:e]
            marks=[k for k,x in enumerate(v) if x and re.search(r'[?!]',x)]
            if not marks: continue
            t=a+marks[-1]+1
            while t<e and seq.MK.match(d['words'][t]): t+=1
            if e-t<minlen: continue
            if d['sty'][t] in('cap','had'): continue
            ws=[w for w in d['words'][t:e] if not seq.MK.match(w)]
            op=' '.join(ws[:6]); cue,rule=seq.heb_cue(op)
            ch=any(op.startswith(x+' ') or op==x for x in CH)
            lead=' '.join(cl[t]['lead'][-6:]) if t in cl else ''
            nxt=st[i+1][1] if i+1<len(st) else None
            out.append(dict(slug=slug,p=p,t=t,e=e,n=e-t,op=op,cue=cue,rule=rule,ch=ch,lead=lead,before=' '.join(d['words'][max(a,t-4):t]),nxt=nxt,isclause=t in cl))
    return out
if __name__=='__main__':
    for s in sys.argv[1:]:
        for o in find(s):
            print(o['slug'][:4],o['p'],o['t'],o['n'],'C' if o['ch'] else (o['rule'] or '.'),'|',o['before'],'║',o['op'],'‹'+o['lead']+'›','→'+(o['nxt'] or '')[:4])
