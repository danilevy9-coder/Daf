import sys,re
sys.path.insert(0,'/home/claude/col'); sys.path.insert(0,'/home/claude/site/build')
import data,units,conf,show as S

def guess(t,g,q):
    t=t.replace("גמ' ",'').strip(); g=g or ''
    def st(*a): return any(t.startswith(x) for x in a)
    if st('תיקו'): return 'S'
    if st('ההוא מבעי','ההוא בדברי','ההוא ל','ההוא מיבעי'): return 'A'
    if st('אלא מעתה','אלא מאי','אלא אי','ואלא') or (st('אלא ') and q): return 'Q'
    if 'relates' in g or st('מעשה','ההוא ','הנהו ','זימנא'): return 'M'
    if st('איבעיא','בעי ','בעא ','בעו ','איבעית להו'): return 'I'
    if st('ת"ש','תא שמע','מסייע','מסתברא','תניא נמי','תנ"ה','ותניא נמי','שמע מינה','ש"מ'): return 'P'
    if st('מיתיבי','איתיביה','ורמינהו','ורמינהי','מתקיף','מתיב','איני','והא ','והאמר','והתניא','והתנן','ואי ','ואימא','אי הכי','א"ה'): return 'Q'
    if st('אמרי ','לא קשיא','הכא במאי','אלא ','כגון','שאני','התם ','ואיבעית אימא','ואב"א','איבעית אימא','אב"א'): return 'A'
    if st('לא ','הכי השתא','דלמא','דילמא','ותסברא','מי דמי','לעולם') or 'rejects' in g: return 'R' if not st('לעולם') else 'A'
    if q or re.search(r'\b(asks|challenges|objects|raises)\b',g): return 'Q'
    if re.search(r'\b(answers|responds|resolves)\b',g): return 'A'
    if st('דכתיב','שנאמר','שנא\'','אמר קרא','ת"ל','תלמוד לומר','דאמר קרא','כתיב','וכתיב','מאי קרא'): return 'V'
    if st('ת"ר','תנו רבנן','תניא','דתניא','דתנן','תנן','תנא','דת"ר','ותניא','תני','דתנו'): return 'T'
    if 'halakha' in g and 'mishna' not in g: return 'H'
    if 'baraita' in g or 'mishna' in g: return 'T'
    if st('אמר','א"ר','אמרו','ואמר','וא"ר','רב ','רבי ','ר\' ','ר"'): return 'S'
    return ''

if __name__=='__main__':
    slug=sys.argv[1]; conf.use(slug); units.walk(slug)
    allp=conf.pages(); pages=allp[allp.index(sys.argv[2]):allp.index(sys.argv[3])+1]
    sug=open('/tmp/sug.txt','w')
    for p in pages:
        W,C,U,out=S.show(slug,p); print('##',p); labs=[]
        for line in out:
            m=re.match(r'(\d+) (.*?)(\?)?(?: ‹(.*)›)?$',line)
            if not m: print(line); continue
            n,t,q,g=m.groups(); L=guess(t,g,q)
            if n=='0' and not L: L='S'
            if L: labs.append(n+L)
            print(f"{n}{L or '-'} {' '.join(t.split()[:5])}{'?' if q else ''}")
        sug.write(p+' '+' '.join(labs)+'\n')
