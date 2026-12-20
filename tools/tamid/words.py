import csv,json,re,sys
from pick import grams,sef,norm
def words(p):
    rows=list(csv.DictReader(open(f'ocr/{p}.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE))
    W=[]
    for r in rows:
        if r['level']=='5' and r['text'].strip():
            x=int(r['left'])/2;y=int(r['top'])/2;w=int(r['width'])/2;h=int(r['height'])/2
            W.append(dict(x0=x,x1=x+w,y0=y,y1=y+h,h=h,t=r['text'],c=float(r['conf'])))
    return W
def lines(p,hmin=15.5):
    S=grams(sef(p))
    W=[w for w in words(p) if w['h']>=hmin and w['y0']>150]
    W.sort(key=lambda w:(w['y0']+w['y1'])/2)
    L=[]
    for w in W:
        cy=(w['y0']+w['y1'])/2
        for l in L:
            if abs(l['cy']-cy)<9 and (w['x1']>l['x0']-40 and w['x0']<l['x1']+40):
                l['w'].append(w); l['x0']=min(l['x0'],w['x0']); l['x1']=max(l['x1'],w['x1']); break
        else: L.append(dict(cy=cy,x0=w['x0'],x1=w['x1'],w=[w]))
    out=[]
    for l in L:
        t=' '.join(w['t'] for w in sorted(l['w'],key=lambda w:-w['x1']))
        g=grams(t); sc=len(g&S)/max(1,len(g))
        if len(norm(t))>2: out.append(dict(cy=l['cy'],x0=l['x0'],x1=l['x1'],t=t,sc=sc))
    return out
if __name__=='__main__':
    for l in lines(sys.argv[1]): print(f"{l['sc']:.2f} x{l['x0']:5.0f}-{l['x1']:5.0f} y{l['cy']:5.0f} {l['t']}")
