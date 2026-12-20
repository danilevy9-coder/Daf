# pick the OCR lines that belong to the Gemara/Mishnah text (they match Sefaria's text)
import csv,json,re,sys
from collections import defaultdict
def norm(s): return re.sub(r'[^א-ת ]','',s.replace('ך','כ').replace('ם','מ').replace('ן','נ').replace('ף','פ').replace('ץ','צ'))
def grams(s,n=3):
    s=norm(s).replace(' ',''); return {s[i:i+n] for i in range(len(s)-n+1)}
def lines(p):
    rows=list(csv.DictReader(open(f'ocr/{p}.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE))
    L=defaultdict(list)
    for r in rows:
        if r['level']=='5' and r['text'].strip(): L[(int(r['block_num']),int(r['par_num']),int(r['line_num']))].append(r)
    out=[]
    for k,ws in L.items():
        x0=min(int(w['left']) for w in ws)/2;x1=max(int(w['left'])+int(w['width']) for w in ws)/2
        y0=min(int(w['top']) for w in ws)/2; y1=max(int(w['top'])+int(w['height']) for w in ws)/2
        out.append(dict(k=k,x0=x0,x1=x1,y0=y0,y1=y1,t=' '.join(w['text'] for w in reversed(sorted(ws,key=lambda w:int(w['left'])))),
                        h=sorted(int(w['height']) for w in ws)[len(ws)//2]/2))
    return out
def sef(p):
    t=json.load(open(f'sef/{p}.json'))['versions'][0]['text']
    f=lambda x:[y for z in x for y in (f(z) if isinstance(z,list) else [z])] if isinstance(x,list) else [x]
    return ' '.join(f(t))
if __name__=='__main__':
    p=sys.argv[1]; S=grams(sef(p))
    for l in sorted(lines(p),key=lambda l:(l['y0'],-l['x1'])):
        g=grams(l['t']); sc=len(g&S)/max(1,len(g))
        print(f"{sc:.2f} h{l['h']:4.1f} x{l['x0']:5.0f}-{l['x1']:5.0f} y{l['y0']:5.0f} {l['t'][:60]}")
