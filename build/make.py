import sys,json,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import layout as LY
import colors as CL
HEB={1:'א',2:'ב',3:'ג',4:'ד',5:'ה',6:'ו',7:'ז',8:'ח',9:'ט',10:'י',20:'כ',30:'ל',40:'מ',50:'נ',60:'ס',70:'ע',80:'פ'}
def heb(n):
    if n==15: return 'טו'
    if n==16: return 'טז'
    t=(n//10)*10; u=n%10
    return (HEB[t] if t else '')+(HEB[u] if u else '')
PEREK=[(2,'a','האשה נקנית','ראשון'),(41,'a','האיש מקדש','שני'),(58,'b','האומר','שלישי'),(69,'a','עשרה יוחסין','רביעי')]
def perek(d,s):
    cur=PEREK[0]
    for p in PEREK:
        if (d,s)>(p[0],p[1]): cur=p
    return cur
def main(out,first,last):
    allp=[f"{d}{s}" for d in range(2,83) for s in "ab"]
    ss,sm=LY.setsizes(allp)
    pages=[f"{d}{s}" for d in range(first,last+1) for s in "ab"]
    idx=[]
    for p in pages:
        L=LY.layout(p); d=int(p[:-1]); s=p[-1]; pk=perek(d,s)
        cfile=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','colors',p+'.txt')
        cats=CL.apply(L['lines'],cfile) if os.path.exists(cfile) else []
        doc={'page':p,'daf':heb(d),'amud':s,'perek':pk[2],'perekNum':pk[3],'h':L['h'],'lines':L['lines'],'bigs':L['bigs'],'cws':L['cws']}
        if cats: doc['cats']=cats
        json.dump(doc,open(os.path.join(out,'data',p+'.json'),'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
        idx.append({'page':p,'daf':heb(d),'amud':s,**({'c':1} if cats else {})})
        if L['warn']: print('WARN',p,L['warn'])
    meta={'masechta':'קידושין','pages':idx,'cats':{k:{'he':v[0],'en':v[1]} for k,v in CL.CATS.items()},'geom':{'W':LY.W,'MX':LY.MX,'P':LY.P,'GP':LY.GP,'sSide':round(ss,3),'sMain':round(sm,3),'bigF':LY.BIGF}}
    json.dump(meta,open(os.path.join(out,'data','index.json'),'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
    print('wrote',len(pages),'pages; sizes',ss,sm)
if __name__=='__main__': main(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
