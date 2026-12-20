# tails_apply.py : splits the answer off question segments that run past their last question mark
import sys,os,collections,json
import lib,seq,tails
WEAK=('niddah','keritot','meilah','tamid')
tails.CH=tuple(tails.CH)+('התם','אלא לאו','לימא','נימא','תימא','הרי','והתני','ורבנן','ואידך','ור\'','ורבי')
YES=('הא קמ"ל','הא קא משמע לן','הא קמשמע לן','ה"ק','הכי קאמר','הכי קתני','אין ה"נ','אין הכי נמי','אה"נ','מהו דתימא','סד"א','סלקא דעתך אמינא','איצטריך','אצטריך','קסבר','קסברי','לאפוקי','למעוטי',
     'א"ל','אמר ליה','אמר להו','לא צריכא','ל"צ','כגון','ל"ק','לא קשיא','משום','דאמר קרא','אמר קרא','כדתניא','כדתנן','כדאמר','כדרב','כדר\'','לכדתניא','לכדרב','מפני','לפי','כי אמר','כי קאמר','כי כתיב','כי תניא','כי איתמר',
     'אלא אי איתמר','אלא אימא','אימא','תני','תריץ','הב"ע','הכא במאי עסקינן','לעולם','מיבעי ליה','איידי','נהי','שאני','הני מילי','ה"מ','אמרי','ההוא','הא מני','מני')
def st(op,L): return any(op.startswith(x+' ') or op==x for x in L)
def decide(o,weak,d,prevcat):
    op=o['op']
    if o['cue'] and seq.NAME[o['cue']]!='question': return seq.NAME[o['cue']]
    if o['cue']: return None
    if st(op,('הא קמ"ל','הא קא משמע לן','הא קמשמע לן','הא לא קשיא')): return 'answer'
    if op.startswith('הא ') and not weak: return None
    if o['ch'] or st(op,('הא',)) and not st(op,('הא מני',)): return None
    qlast=o['before'].split()[-1].strip(':') if o['before'] else ''
    if qlast in('כיצד','בד"א','אמורים') and prevcat=='tannaic': return 'tannaic'
    w=op.split()
    if st(op,('א"ל','אמר ליה','אמר להו')) and any(x in('רב','רבי','רבינא',"ר'",'אביי','רבא','רבה','מר','רבן','שמואל') for x in w[1:4]): return None
    if weak or st(op,YES): return 'answer'
    return None
if __name__=='__main__':
    n=collections.Counter(); ch=[]
    slugs=sorted(f[:-5] for f in os.listdir('cache'))
    for s in slugs:
        weak=s in WEAK; byp=collections.defaultdict(list)
        for o in tails.find(s,5): byp[o['p']].append(o)
        for p,L in byp.items():
            d=lib.cache(s)[p]; stt=lib.parse(s,p); new=dict(stt); did=0
            for o in L:
                a0=max(a for a,_ in stt if a<o['t']); i=[a for a,_ in stt].index(a0)
                prev=stt[i-1][1] if i else None
                lab=decide(o,weak,d,prev)
                if lab and o['t'] not in new: new[o['t']]=lab; did+=1; n[s]+=1; ch.append((s,p,lab,o['before'],o['op']))
            if did and '--write' in sys.argv: lib.write(s,p,sorted(new.items()))
    print(sum(n.values()),dict(n)); json.dump(ch,open('tails_log.json','w'),ensure_ascii=False)
    import random; random.seed(1)
    for c in random.sample([c for c in ch if c[0] not in WEAK],40): print(c[0][:6],c[1],c[2][:4],'|',' '.join(c[3].split()[-3:]),'║',c[4])
