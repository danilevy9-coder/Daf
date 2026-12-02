import sys,json,re,statistics
import os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from parse import load,STY,VB,RASHI,VILNA
W=925.0; MX=30.0; Y0=64.0; P=22.86; GP=1.133*P
A=0.2757; G=0.0243; H=0.4897
S_SIDE=None; S_MAIN=None
BIGF=1.75
def setsizes(pages):
    global S_SIDE,S_MAIN
    nar=[];nm=[]
    for p in pages:
        r=load(p)
        for k in('rashi','tosafot'): nar+=[l['w'] for l in r[k]['lines'] if 10<l['w']<15.5]
        nm+=[l['w'] for l in r['main']['lines'] if 10<l['w']<15.5]
    q=lambda v,f: sorted(v)[int(len(v)*f)]
    S_SIDE=A*W/q(nar,.90); S_MAIN=(1-2*A-2*G)*W/q(nm,.90)
    return S_SIDE,S_MAIN
C_SIDE={'N':(12.4,15.6),'H':(23.5,29.5),'F':(48.0,1e9)}
C_MAIN={'N':(12.6,15.8),'H':(22.3,27.5),'F':(31.5,1e9)}
def seg(ws,C):
    """monotone N*,H*,F* segmentation"""
    n=len(ws); best=None
    def cost(c,w):
        typ,mx=C[c]
        if w>mx: return 1e6
        return max(0,(0.75*typ-w)/typ)
    pre={c:[0] for c in C}
    for c in C:
        for w in ws: pre[c].append(pre[c][-1]+cost(c,w))
    for b1 in range(n+1):
        for b2 in range(b1,n+1):
            t=pre['N'][b1]+pre['H'][b2]-pre['H'][b1]+pre['F'][n]-pre['F'][b2]
            if best is None or t<best[0]-1e-9: best=(t,b1,b2)
    _,b1,b2=best
    return ['N']*b1+['H']*(b2-b1)+['F']*(n-b2), best[0]
def classify_side(lines):
    ws=[l['w'] for l in lines]; n=len(ws)
    if n==0: return [],0
    top=ws[:4]
    hastop = sum(1 for w in top if w>15.6)>=2 or (n<=4 and max(top)>15.6)
    if hastop:
        k=min(4,n); full=sum(1 for w in top if w>30)>=2
        tc=['F' if full else 'H']*k
        body,c=seg(ws[k:],C_SIDE)
        return ['T'+x for x in tc]+body,0
    body,c=seg(ws,C_SIDE)
    return body,4
def side_x(cls,inner,amud):
    right = (inner and amud=='a') or ((not inner) and amud=='b')
    c=cls[-1]
    if c=='F': return 0,W
    wd = A*W if c=='N' else H*W
    return (W-wd,W) if right else (0,wd)
def layout(page):
    amud=page[-1]; r=load(page); warn=[]
    out=[]; bigs=[]; cws=[]
    info={}
    for kind,inner in(('rashi',True),('tosafot',False)):
        L=r[kind]['lines']; cls,off=classify_side(L)
        info[kind]={'cls':cls,'off':off,'n':len(L),'end':off+len(L)}
        i=0
        while i<len(L):
            l=L[i]; x0,x1=side_x(cls[i],inner,amud); y=Y0+(off+i)*P
            runs=[(('bigi' if (s_=='big' and n_>0) else s_),t_) for n_,(s_,t_) in enumerate(l['runs'])]; indent=0
            if runs[0][0]=='big':
                word=runs[0][1].strip(); bw=VB.w(word)*BIGF*S_SIDE; gap=0.28*S_SIDE
                rest=runs[1:]
                restw=sum(STY['side'][s][0].w(t)*STY['side'][s][1] for s,t in rest)*S_SIDE
                nxt=L[i+1] if i+1<len(L) else None
                drop = nxt is not None and cls[i+1]==cls[i] and nxt['runs'][0][0]!='big' and nxt['w']*S_SIDE <= (x1-x0)-bw*0.80
                if drop and rest:
                    bigs.append({'x':x1-bw,'y':y,'w':bw,'h':2*P,'t':word,'k':kind[0]})
                    tw=(x1-x0)-bw-gap
                    out.append(mk(kind[0],x0,y,tw,rest,restw,cls[i]))
                    nl=L[i+1]; out.append(mk(kind[0],x0,y+P,tw,nl['runs'],nl['w']*S_SIDE,cls[i+1]))
                    i+=2; continue
                else:
                    runs=[('bigi',runs[0][1])]+rest
            nat=sum(( VB.w(t)*1.45 if s=='bigi' else STY['side'][s][0].w(t)*STY['side'][s][1]) for s,t in runs)*S_SIDE
            out.append(mk(kind[0],x0,y,x1-x0,runs,nat,cls[i]))
            i+=1
        if r[kind]['cw'] and L:
            x0,x1=side_x(cls[-1],inner,amud)
            cws.append({'k':kind[0],'x':x0+0.08*(x1-x0),'y':Y0+(off+len(L))*P,'t':r[kind]['cw']})
    # gemara
    L=r['main']['lines']; ws=[l['w'] for l in L]
    gcls,_=seg(ws,C_MAIN)
    ri,ti=info['rashi'],info['tosafot']
    start = 4 if (ri['n'] or ti['n']) else 0
    y=Y0+(start+0.55)*P if start else Y0
    def first_row(i_,want):
        for j,c in enumerate(i_['cls']):
            if c in want: return i_['off']+j
        return None
    # rows where commentaries go H/F below (must be below gemara normal part)
    lim=[]
    for i_ in (ri,ti):
        fr=first_row(i_,('H','F'))
        if fr is not None: lim.append(fr)
    limit_row=min(lim) if lim else None
    rashi_right = amud=='a'
    gl=[]
    for j,l in enumerate(L):
        c=gcls[j]
        xl,xr=(A+G)*W,(1-A-G)*W
        if c=='H':
            # extend into the column of the commentary that ended earlier
            vac = 'rashi' if ri['end']<=ti['end'] else 'tosafot'
            endrow=info[vac]['end']
            need=Y0+endrow*P+0.15*P
            if y<need: y=need
            if (vac=='rashi')==rashi_right: xr=W
            else: xl=0
        elif c=='F':
            endrow=max(ri['end'] if not first_row(ri,('H','F')) else 0, ti['end'] if not first_row(ti,('H','F')) else 0)
            need=Y0+endrow*P+0.15*P
            if y<need: y=need
            xl,xr=0,W
        runs=l['runs']
        nat=sum(STY['main'][s][0].w(t)*STY['main'][s][1] for s,t in runs)*S_MAIN
        it=mk('g',xl,y,xr-xl,runs,nat,c)
        if any(s=='had' for s,t in runs): it['a']='c'; it['j']=0
        gl.append(it); y+=GP
    gend=y
    if limit_row is not None and gl:
        lim_y=Y0+limit_row*P-0.1*P
        if gend>lim_y:
            y0g=gl[0]['y']; f=(lim_y-y0g)/(gend-y0g)
            if f<0.9: warn.append(f'gemara compress {f:.2f}')
            for it in gl: it['y']=y0g+(it['y']-y0g)*f
            gend=lim_y
    out+=gl
    if r['main']['cw'] and gl:
        last=gl[-1]; cws.append({'k':'g','x':last['x']+0.06*last['w'],'y':gend,'t':r['main']['cw']})
    height=max([it['y'] for it in out]+[0])+2.4*P
    # collisions for catchwords: drop cw overlapping a line
    def hit(cw):
        for it in out:
            if abs(it['y']-cw['y'])<0.8*P and it['x']-5<cw['x']<it['x']+it['w']+5 and it['k']!=cw['k']: return True
            if it['k']==cw['k'] and abs(it['y']-cw['y'])<0.5*P and it['x']-5<cw['x']<it['x']+it['w']+5: return True
        return False
    cws=[c for c in cws if not hit(c)]
    for c in cws: height=max(height,c['y']+2*P)
    # overlap check between commentary lines and gemara
    rects=[(it['x'],it['y'],it['x']+it['w'],it['y']+(GP if it['k']=='g' else P)*0.8,it['k']) for it in out]
    ov=0
    for a_ in range(len(rects)):
        for b_ in range(a_+1,len(rects)):
            x0,y0,x1,y1,k1=rects[a_]; u0,v0,u1,v1,k2=rects[b_]
            if k1!=k2 and x0<u1-2 and u0<x1-2 and y0<v1-2 and v0<y1-2: ov+=1
    if ov: warn.append(f'overlaps {ov}')
    return {'page':page,'lines':out,'bigs':bigs,'cws':cws,'h':round(height,1),'info':{k:(''.join(c[-1] if not c.startswith('T') else c[1].lower() for c in v['cls']),v['off']) for k,v in info.items()},'g':''.join(gcls),'warn':warn}
def mk(k,x,y,w,runs,nat,cls):
    j=1 if nat>=0.80*w else 0
    return {'k':k,'x':round(x,1),'y':round(y,1),'w':round(w,1),'j':j,'r':[[s,t] for s,t in runs]}
if __name__=='__main__':
    allp=[f"{d}{s}" for d in range(2,83) for s in "ab"]
    print('sizes',setsizes(allp))
    for p in sys.argv[1:]:
        L=layout(p); print(p,L['info'],'G:',L['g'],'h',L['h'],L['warn'],'bigs',len(L['bigs']),'cw',[c['t'] for c in L['cws']])
