import re,sys,json
from align import segs,nw
def chain(p):
    S,R=segs(p)
    R.sort(key=lambda r:(r['b0'],r['y']))
    n=len(R); best=[r['m'] for r in R]; prev=[-1]*n
    for i in range(n):
        for j in range(i):
            if R[j]['b1']-1<=R[i]['b0'] and R[j]['b0']<R[i]['b0'] and R[j]['y']<R[i]['y'] and best[j]+R[i]['m']>best[i]:
                best[i]=best[j]+R[i]['m']; prev[i]=j
    i=max(range(n),key=lambda k:best[k]); C=[]
    while i>=0: C.append(R[i]); i=prev[i]
    C.reverse()
    # boundaries: line k covers S[start_k:start_{k+1}]
    starts=[]
    for k,c in enumerate(C):
        s=c['b0']
        if k: 
            pe=C[k-1]['b1']; lead=c['a0']; trail=C[k-1]['n']-C[k-1]['a1']
            gap=s-pe
            if gap>0:
                # give the gap words to the lines by how many words each had unmatched
                tot=lead+trail
                give_prev=round(gap*trail/tot) if tot else gap
                s=pe+give_prev
            elif gap<0: s=pe
        else: s=0
        starts.append(s)
    lines=[S[starts[k]:(starts[k+1] if k+1<len(starts) else len(S))] for k in range(len(C))]
    return S,C,lines,sum(c['m'] for c in C)
if __name__=='__main__':
    for p in sys.argv[1:]:
        S,C,L,m=chain(p)
        print(f'== {p}: {len(L)} lines, matched {m}/{len(S)} words')
        for c,l in zip(C,L): print(f"y{c['y']:5.0f} x{c['x0']:5.0f}-{c['x1']:5.0f} | {' '.join(l)}")
