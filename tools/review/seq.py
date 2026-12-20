# seq.py : proposes changes (does not write). Rules read the Aramaic opening of a clause, and how Steinsaltz opens a passage.
import json,re,os,sys,collections,random
import lib
from cues import last_sentence
MK=re.compile(r'^[א-ת]{1,2}\]$')
def opening(ws):
    w=[x for x in ws if not MK.match(x) and x not in(':',)]
    if w and w[0].startswith("גמ'"): w=w[1:]
    return ' '.join(w[:6])
def heb_cue(t):
    st=lambda *a: any(t.startswith(x+' ') or t==x for x in a)
    if st('מיתיבי','איתיביה','ורמינהו','ורמינהי','מתקיף לה','מתיב','מותיב'): return 'Q','obj'
    if st('איבעיא להו','בעא מיניה','בעי מיניה','איבעיא ליה','בעו מיניה'): return 'I','ibaya'
    if st('ת"ר','תנו רבנן','תנן התם','תנא דבי') : return 'T','tr'
    if st('תניא','תנן') and not re.match(r'תניא (נמי|כוותי|כותי)',t): return 'T','tanya'
    if st('ת"ש','תא שמע'): return 'P','tsh'
    if st('והלכתא','והילכתא','הלכתא'): return 'H','hil'
    if st('לא קשיא','הכא במאי עסקינן','הב"ע','לא צריכא','אלא אמר'): return 'A','lk'
    if st('ההוא גברא','ההיא איתתא'): return 'M','hahu'
    if st('מנא הני מילי','מנה"מ','מנא ה"מ','מנלן','מה"מ','מאי טעמא','מ"ט','מנא לן'): return 'Q','mnlan'
    return None,None
def en_cue(lead):
    s=last_sentence(lead)
    if not s: return None,None
    t=s[-80:]
    if re.search(r'(gemara|talmud) (asks|raises a difficulty|raises an objection|challenges|questions|objects|raises a contradiction|raises another difficulty|further asks|continues to ask)\b[^.]{0,45}:?$',t): return 'Q','en-asks'
    if re.search(r'(gemara|talmud) (answers|responds|replies|resolves)\b[^.]{0,30}:?$',t): return 'A','en-answers'
    if re.search(r'gemara relates|the gemara cites (an|a related) incident',t): return 'M','en-relates'
    if re.search(r'dilemma (was|is) raised|raised a dilemma|raises a dilemma',t): return 'I','en-dilemma'
    if re.search(r'come and hear',t): return 'P','en-tsh'
    if re.search(r'^(§ )?the sages taught|the sages taught( in a baraita)? ?:?$',t): return 'T','en-tr'
    return None,None
NAME={'Q':'question','A':'answer','R':'rejection','M':'story','I':'inquiry','P':'proof','T':'tannaic','H':'ruling'}
COUNTER=('וליטעמיך','ולטעמיך','הכי השתא','מי סברת','ותסברא','ותיסברא','אטו','מידי','מי דמי','וכי','אדרבה','אי הכי','א"ה','אלא מעתה','והא','והרי','ומי','איני','ואימא','אימא','ודלמא','דלמא','ודילמא','דילמא','מאי','אלמה','אמאי','ואמאי','היכי','פשיטא','למימרא','לימא','ונימא','וליתני','וניתני','מכדי','ותו','אי','ואי')
def wrong(cue,rule,cur,t,c,d):
    """is the current colour wrong for this cue?"""
    isq=any('?' in (v or '') for v in d['v'][c['a']:c['b']])
    if rule=='obj': return cur not in('question','rejection')
    if rule=='ibaya': return cur!='inquiry'
    if rule in('tr','tanya'): return cur in('answer','statement','story','inquiry','verse','ruling','rejection')
    if rule=='tsh': return cur in('statement','tannaic','story','inquiry','verse','ruling')
    if rule=='hil': return cur!='ruling'
    if rule=='lk': return cur not in('answer','rejection')
    if rule=='hahu': return cur!='story'
    if rule=='mnlan': return cur=='tannaic' and (isq or len(t.split())<=3)
    if rule=='en-asks': return cur in('answer','statement','proof','verse','ruling') and isq
    if rule=='en-answers': return cur in('question','inquiry') and not isq and not any(t.startswith(x+' ') or t==x for x in COUNTER)
    if rule=='en-relates': return cur in('statement','answer','question','tannaic','proof','inquiry','verse','ruling','rejection')
    if rule=='en-dilemma': return cur not in('inquiry','story')
    if rule=='en-tsh': return cur in('statement','tannaic','inquiry','verse','ruling')
    if rule=='en-tr': return cur in('answer','statement','story','inquiry','verse','ruling','rejection','question')
    return False
def propose(slug,p):
    d=lib.cache(slug)[p]; old=lib.parse(slug,p); sset=dict(old)
    new=dict(old); ch=[]; over=None      # over: (label, revert_after_q, oldcat) while an inserted colour runs
    cl=d['cl']
    for ci,c in enumerate(cl):
        a=c['a']
        if a in sset: over=None
        cur=over[0] if over else lib.catat(old,a)
        if cur is None: continue
        if d['sty'][a] in('cap','had'): continue
        if cur=='story' and a not in sset and not over: 
            # inside a story only a new source or a ruling ends it
            pass
        t=opening(d['words'][a:c['b']])
        cue,rule=heb_cue(t)
        if not cue and c['segfirst']: cue,rule=en_cue(c['lead'])
        if cue and cur=='story' and rule in('en-asks','en-answers','mnlan','lk','en-tsh','tsh','obj','en-dilemma','ibaya','hil') : cue=None
        if cue and wrong(cue,rule,cur,t,c,d):
            lab=NAME[cue]; new[a]=lab
            ch.append(dict(slug=slug,p=p,li=d['li'][a]+1,a=a,rule=rule,old=cur,new=lab,ins=a not in sset,ws=' '.join(d['words'][a:c['b']][:10]),lead=' '.join(c['lead'][-8:])))
            base=lib.catat(old,a)
            over=(lab,cue=='Q',base if base in('answer','statement') else 'answer')
        # a question that was put in ends at its question mark: what follows answers it
        if over and over[1] and any('?' in (v or '') for v in d['v'][a:c['b']][-2:]) and ci+1<len(cl):
            nxt=cl[ci+1]['a']
            if nxt not in sset:
                new[nxt]=over[2]; over=(over[2],False,None)
    return sorted(new.items()),ch
if __name__=='__main__':
    slugs=sys.argv[1:] or sorted(f[:-5] for f in os.listdir('cache'))
    allc=[]
    for s in slugs:
        for p in lib.cache(s):
            st,ch=propose(s,p); allc+=ch
    json.dump(allc,open('prop.json','w'),ensure_ascii=False)
    cnt=collections.Counter((c['rule'],c['old'],c['new'],c['ins']) for c in allc)
    print(len(allc)); 
    for k,n in cnt.most_common(80): print(n,k)
