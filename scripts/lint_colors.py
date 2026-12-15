# usage: lint_colors.py head|markers|long|kw  — sanity checks on the colour files
import sys,os,re,json,collections
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
sys.path.insert(0,S+'/build')
import layout as LY, colors as CL
import conf
conf.use(sys.argv[1]); pages=[p for p in conf.pages() if os.path.exists(conf.colors(p))]     # usage: lint_colors.py <masechta> head|markers|long|kw
LY.setsizes(conf.pages())
def segs(p):
    L=LY.layout(p); g=[l for l in L['lines'] if l['k']=='g']
    words=[]  # (text, style, line)
    for li,l in enumerate(g):
        for st,tx in [(r[0],r[1]) for r in l['r']]:
            for t in tx.split(): words.append((t,st,li+1))
    wn=[CL.norm(w[0]) for w in words]
    S_=CL.read(conf.colors(p)); pos=0; starts=[]
    for cat,anc in S_:
        for j in range(pos,len(wn)-len(anc)+1):
            if wn[j:j+len(anc)]==anc: break
        else: raise SystemExit(p+' anchor')
        if cat=='back':
            prev=[c for _,c in starts[:-1]] if starts else []
            cat=next((c for c in reversed(prev) if c!='verse'),None)
        elif cat=='none': cat=None
        starts.append((j,cat)); pos=j+1
    out=[]
    for n,(s,cat) in enumerate(starts):
        e=starts[n+1][0] if n+1<len(starts) else len(words)
        out.append((cat,s,e))
    return words,out,L
if __name__=='__main__':
    mode=sys.argv[2]
    stats=collections.defaultdict(list)
    for p in pages:
        words,sg,L=segs(p)
        if mode=='head':
            if sg[0][1]>0: print(p,'UNCOLOURED first',sg[0][1],'words:',' '.join(w[0] for w in words[:sg[0][1]][:12]))
        if mode=='long':
            for cat,s,e in sg:
                n=e-s; lim={'verse':22,'question':70,'inquiry':70,'rejection':60,'ruling':40,'answer':110,'proof':90,'statement':130,'story':400,'tannaic':230}.get(cat,9999)
                if n>lim: print(f"{p} {cat} {n}w l{words[s][2]}-{words[e-1][2]}: {' '.join(w[0] for w in words[s:s+7])} … {' '.join(w[0] for w in words[e-6:e])}")
        if mode=='markers':
            startset={s for _,s,_ in sg}; catof={}
            for cat,s,e in sg:
                for j in range(s,e): catof[j]=(cat,s)
            for j,(t,st,li) in enumerate(words):
                if st in('gm','cap','had'):
                    if j not in startset and not (j>0 and words[j-1][1]==st):
                        print(p,'marker not at segment start:',t,'line',li,catof.get(j))
                    elif j in startset and CL.norm(t).startswith('מתני') and catof[j][0]!='tannaic': print(p,'mishna not tannaic',li)
        if mode=='kw':
            startset={s for _,s,_ in sg}; catof={}
            for cat,s,e in sg:
                for j in range(s,e): catof[j]=(cat,s)
            wn=[CL.norm(w[0]) for w in words]
            KW=[(('מיתיבי',),'question'),(('איתיביה',),'question'),(('מתיב',),'question'),(('ורמינהו',),'question|tannaic'),(('מתקיף',),'question'),
                (('תנו','רבנן'),'tannaic'),(('ת"ר',),'tannaic'),(('תא','שמע'),'question|proof|answer'),(('ת"ש',),'question|proof|answer'),
                (('איבעיא','להו'),'inquiry'),(('בעי',),'inquiry'),(('בעא','מיניה'),'inquiry'),(('תיקו',),'*'),(('והלכתא',),'ruling'),(('והילכתא',),'ruling'),(('הלכה',),'ruling|statement|tannaic'),
                (('תניא',),'tannaic'),(('דתניא',),'tannaic'),(('והתניא',),'tannaic|question'),(('דתנן',),'tannaic'),(('והתנן',),'tannaic|question'),(('תנן',),'tannaic|question'),(('תניא','נמי','הכי'),'tannaic'),
                (('איתמר',),'statement'),(('גופא',),'statement|tannaic'),(('אלא','אמר'),'answer'),(('לא','צריכא'),'answer'),(('הכא','במאי','עסקינן'),'answer'),(('לא','קשיא'),'answer'),(('ל"ק',),'answer'),
                (('ההוא','גברא'),'story'),(('ההיא','איתתא'),'story'),(('מנא','הני','מילי'),'question'),(('מנלן',),'question'),(('מנה"מ',),'question'),(('מאי','טעמא'),'question'),(('מ"ט',),'question'),(('תיובתא',),'rejection|question'),(('פשיטא',),'question')]
            for j in range(len(wn)):
                for kw,ok in KW:
                    if tuple(wn[j:j+len(kw)])==kw:
                        cat,s=catof.get(j,(None,None))
                        if cat is None: continue
                        d=j-s
                        if ok=='*' or (cat in ok.split('|') and d<=3): continue
                        if cat in ok.split('|') and kw[0] in('הלכה','תניא','דתניא','דתנן','תנן','והתניא','והתנן','פשיטא','מנלן','מאי','מ"ט','תא','ת"ש','תיובתא','בעי'): continue
                        if d<=1 and cat in ok.split('|'): continue
                        print(f"{p} l{li if False else words[j][2]} [{cat}+{d}] {' '.join(kw)} :: {' '.join(w[0] for w in words[max(0,j-4):j+7])}")
