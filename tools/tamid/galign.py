# galign.py : line breaks of the Gemara column, by one alignment of the whole column's OCR words (in reading order)
# against the text.  Replaces the line-by-line matching of align.py/chain.py, which went wrong where a phrase repeats.
import csv,json,re,sys,statistics,difflib
from align import nw,sefw
from words import words
from pick import grams,sef,norm
def column(p):
    """the Gemara column: x-range and the OCR words in it, grouped into lines (top to bottom, right to left)"""
    S=grams(sef(p)); W=[w for w in words(p) if nw(w['t'])]
    # seed: tesseract fragments that read as the text
    from words import lines as frag
    F=[l for l in frag(p,hmin=14) if l['sc']>=0.7 and len(nw(l['t']))>=8]
    if not F: return None
    xs0=sorted(l['x0'] for l in F); xs1=sorted(l['x1'] for l in F)
    X0=xs0[max(0,len(xs0)//20)]; X1=xs1[min(len(xs1)-1,len(xs1)-1-len(xs1)//20)]
    ys=sorted(l['cy'] for l in F); Y0=ys[0]-14; Y1=ys[-1]+14
    hs=sorted(w['h'] for l in F for w in [l]) if False else None
    C=[w for w in W if X0-6<=(w['x0']+w['x1'])/2<=X1+6 and Y0<=(w['y0']+w['y1'])/2<=Y1 and w['h']>=13]
    C.sort(key=lambda w:(w['y0']+w['y1'])/2)
    L=[]
    for w in C:
        cy=(w['y0']+w['y1'])/2
        if L and abs(L[-1]['cy']-cy)<10: L[-1]['w'].append(w); L[-1]['cy']=statistics.mean((x['y0']+x['y1'])/2 for x in L[-1]['w'])
        else: L.append(dict(cy=cy,w=[w]))
    for l in L: l['w'].sort(key=lambda w:-w['x1'])
    return X0,X1,L
def sim(a,b):
    if a==b: return 1.0
    if not a or not b: return 0.0
    return difflib.SequenceMatcher(None,a,b,autojunk=False).ratio()
def align(O,S):
    """global alignment of OCR words O with text words S (both normalised). returns for each S index the O index or None"""
    n,m=len(O),len(S); NEG=-10**9
    import array
    D=[[0.0]*(m+1) for _ in range(n+1)]; B=[[0]*(m+1) for _ in range(n+1)]
    for i in range(1,n+1): D[i][0]=-0.4*i; B[i][0]=1
    for j in range(1,m+1): D[0][j]=-0.4*j; B[0][j]=2
    for i in range(1,n+1):
        oi=O[i-1]; Di=D[i]; Dp=D[i-1]; Bi=B[i]
        lo=max(1,int(i*m/n)-90); hi=min(m,int(i*m/n)+90)
        for j in range(1,m+1):
            if j<lo or j>hi: Di[j]=NEG; continue
            s=sim(oi,S[j-1]); sc=(2*s-1) if s>=0.5 else -0.6
            a=Dp[j-1]+sc; b=Dp[j]-0.4; c=Di[j-1]-0.4
            if a>=b and a>=c: Di[j]=a; Bi[j]=0
            elif b>=c: Di[j]=b; Bi[j]=1
            else: Di[j]=c; Bi[j]=2
    i,j=n,m; mp=[None]*m
    while i>0 or j>0:
        k=B[i][j]
        if k==0:
            if sim(O[i-1],S[j-1])>=0.5: mp[j-1]=i-1
            i-=1; j-=1
        elif k==1: i-=1
        else: j-=1
    return mp
def page(p,verbose=False):
    col=column(p)
    S=sefw(p); SN=[nw(w) for w in S]
    X0,X1,L=col
    O=[]; OL=[]
    for k,l in enumerate(L):
        for w in l['w']: O.append(nw(w['t'])); OL.append(k)
    mp=align(O,SN)
    # line of each text word: matched -> its OCR line; unmatched -> filled from neighbours
    line=[OL[o] if o is not None else None for o in mp]
    # an OCR line counts only if at least 2 text words (or 1 long one) landed on it
    cnt={}
    for j,k in enumerate(line):
        if k is not None: cnt[k]=cnt.get(k,0)+1
    line=[k if (k is not None and cnt[k]>=2) else None for k in line]
    # make it non-decreasing, fill the gaps
    last=None; 
    for j in range(len(line)):
        if line[j] is not None:
            if last is not None and line[j]<last: line[j]=None
            else: last=line[j]
    j=0; n=len(line)
    while j<n:
        if line[j] is None:
            a=j
            while j<n and line[j] is None: j+=1
            left=line[a-1] if a else None; right=line[j] if j<n else None
            if left is None: 
                for x in range(a,j): line[x]=right
            elif right is None or right==left:
                for x in range(a,j): line[x]=left
            else:
                # split the unmatched words between the two lines by how many OCR words each line has unmatched at its end / start
                usedL=[o for o in mp[:a] if o is not None and OL[o]==left]; usedR=[o for o in mp[j:] if o is not None and OL[o]==right]
                endL=sum(1 for o in range(len(O)) if OL[o]==left and o>max(usedL)) if usedL else 0
                startR=sum(1 for o in range(len(O)) if OL[o]==right and o<min(usedR)) if usedR else 0
                g=j-a; tot=endL+startR
                gl=round(g*endL/tot) if tot else g//2
                for x in range(a,a+gl): line[x]=left
                for x in range(a+gl,j): line[x]=right
        else: j+=1
    out=[]; cur=None
    for w,k in zip(S,line):
        if k!=cur: out.append([]); cur=k
        out[-1].append(w)
    matched=sum(1 for o in mp if o is not None)
    return out,matched,len(S),len(L)
if __name__=='__main__':
    for p in sys.argv[1:]:
        L,m,n,ol=page(p)
        print(f'== {p}: {len(L)} lines; OCR lines in column {ol}; matched {m}/{n} words')
        if '-v' in sys.argv:
            for l in L: print(len(' '.join(l)),' '.join(l))
def lens(L): return [len(' '.join(l)) for l in L]
def tidy(L):
    """a line much longer than the rest is two (or more) printed lines the OCR ran together: split it evenly"""
    import statistics
    X=lens(L); med=statistics.median(X); out=[]
    for i,l in enumerate(L):
        n=len(' '.join(l)); k=round(n/med)
        alone=(i==0 or X[i-1]<=1.3*med) and (i+1<len(L) and X[i+1]<=1.3*med)     # a run of long lines is the print running across the page
        if n>1.55*med and k>=2 and len(l)>=2*k and alone:
            per=n/k; cur=[]; acc=0; parts=[]
            for w in l:
                if cur and acc+len(w)/2>=per*(len(parts)+1) and len(parts)<k-1: parts.append(cur); cur=[]
                cur.append(w); acc+=len(w)+1
            parts.append(cur); out+=parts
        else: out.append(l)
    return out
def quality(L):
    import statistics
    x=lens(L); med=statistics.median(x)
    return dict(lines=len(L),short=sum(1 for v in x[:-1] if v<0.6*med),long=sum(1 for v in x if v>1.5*med),cv=round(statistics.pstdev(x)/statistics.mean(x),3))
