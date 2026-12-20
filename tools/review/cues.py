import re,json,sys,collections
def last_sentence(lead):
    s=' '.join(lead); parts=re.split(r' [.?!] ',' '+s+' ')
    return parts[-1].strip()
def lead_kind(lead):
    s=last_sentence(lead)
    if not s: return ''
    t=s[-70:]
    if re.search(r'(gemara|talmud) (asks|raises a difficulty|raises an objection|challenges|questions|objects|inquires|raises a contradiction|raises another difficulty|further asks|continues to ask)\b[^.]{0,40}:?$',t) or re.search(r'raises? an objection (to|from|against)[^.]{0,50}:?$',t): return 'Q'
    if re.search(r'(gemara|talmud) (answers|responds|replies|resolves)\b[^.]{0,30}:?$',t): return 'A'
    if re.search(r'(gemara|talmud) explains ?:?$',t): return 'a'      # weaker
    if re.search(r'(gemara|talmud) rejects[^.]{0,40}:?$',t) or re.search(r'refutes[^.]{0,30}:?$',t): return 'R'
    if re.search(r'gemara relates|incident',t): return 'M'
    if re.search(r'dilemma[^.]{0,40}:?$',t): return 'I'
    if re.search(r'come and hear|gemara suggests[^.]{0,30}:?$|proof[^.]{0,30}:?$',t): return 'P'
    if re.search(r'the sages taught|taught in a baraita|learned in a mishna|learned in the mishna|learn in a mishna|mishna (states|teaches)|baraita (states|teaches|continues)',t): return 'T'
    if re.search(r'halakha is in accordance|gemara concludes : the halakha|the gemara rules',t): return 'H'
    return ''
def heb_kind(ws):
    t=' '.join(ws[:5]).replace("גמ' ",'')
    t=re.sub(r'[\[\(][^\]\)]*[\]\)] ?','',t); t=re.sub(r'\b[א-ת]\] ?','',t).strip()
    st=lambda *a: any(t.startswith(x) for x in a)
    if st('מיתיבי','איתיביה','ורמינהו','ורמינהי','מתקיף','מתיב ','מותיב '): return 'Q'
    if st('איבעיא להו','בעא מיניה','בעי מיניה','איבעיא ליה'): return 'I'
    if st('ת"ר','תנו רבנן','תניא ','תנן התם','תנן ','תנא '): return 'T'
    if st('ת"ש','תא שמע'): return 'P'
    if st('והלכתא','והילכתא'): return 'H'
    if st('לא קשיא','הכא במאי עסקינן','הב"ע','לא צריכא','אלא אמר'): return 'A'
    if st('ההוא גברא','ההיא איתתא'): return 'M'
    if st('מנא הני מילי','מנה"מ','מנא ה"מ','מנלן','מה"מ','מאי טעמא','מ"ט'): return 'Q'
    return ''
NAME={'Q':'question','A':'answer','a':'answer','R':'rejection','M':'story','I':'inquiry','P':'proof','T':'tannaic','H':'ruling'}
OK={'Q':{'question','rejection'},'A':{'answer','rejection'},'a':{'answer','rejection','statement','proof','tannaic','verse','ruling','story','inquiry'},'R':{'rejection','question','answer'},'M':{'story'},'I':{'inquiry'},
    'P':{'proof','question','answer','tannaic','rejection'},'T':{'tannaic','proof','question'},'H':{'ruling'}}
OKH={'Q':{'question','rejection'},'I':{'inquiry'},'T':{'tannaic'},'P':{'proof','question','answer','rejection'},'H':{'ruling'},'A':{'answer'},'M':{'story'}}
def catat(starts,i):
    c=None
    for s,cat in starts:
        if s<=i: c=cat
        else: break
    return c
def flags(slug):
    D=json.load(open(f'cache/{slug}.json')); out=[]
    for p,d in D.items():
        st=d['starts']; sset={s for s,_ in st}
        for ci,c in enumerate(d['cl']):
            a=c['a']; ws=d['words'][a:c['b']]
            if d['sty'][a] in('gm','cap','had') and not ws[0].startswith('גמ'): continue
            if ws[0].startswith('גמ') and len(ws)>1: ws=ws; 
            g=catat(st,a)
            if g is None: continue
            # the colour of most of the clause
            hk=heb_kind(ws); lk=lead_kind(c['lead'])
            why=None
            if hk and g not in OKH[hk]: why='H'+hk
            elif lk and g not in OK[lk]: why='E'+lk
            if not why: continue
            if g=='story' and why[0]=='E' and why[1] in 'QAaRPI': continue
            if g=='story' and why in('HQ',) and hk=='Q' and ' '.join(ws[:2]) in('מאי טעמא','מ"ט'): continue
            out.append(dict(slug=slug,p=p,a=a,b=c['b'],li=d['li'][a]+1,g=g,why=why,atstart=a in sset,ws=' '.join(ws[:10]),lead=' '.join(c['lead'][-10:]),ci=ci))
    return out
if __name__=='__main__':
    import os
    slugs=sys.argv[1:] or sorted(f[:-5] for f in os.listdir('cache'))
    tot=collections.Counter(); per={}
    allf=[]
    for s in slugs:
        F=flags(s); allf+=F; per[s]=len(F)
        for f in F: tot[(f['g'],f['why'],f['atstart'])]+=1
    json.dump(allf,open('flags.json','w'),ensure_ascii=False)
    print(sum(per.values()),per)
    for k,n in tot.most_common(45): print(n,k)
