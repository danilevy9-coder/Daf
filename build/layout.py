import sys,json,re,statistics
import os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import conf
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
    S_MAIN=(1-2*A-2*G)*W/q(nm,.90)
    S_SIDE=A*W/q(nar,.90) if nar else S_MAIN*0.8   # (Tamid is printed here without Rashi or Tosafos)
    return S_SIDE,S_MAIN
C_SIDE={'N':(12.4,17.0),'H':(23.5,29.5),'F':(48.0,1e9)}
C_MAIN={'N':(12.6,17.0),'H':(22.3,27.5),'F':(31.5,1e9)}
def seg(ws,C):
    """monotone N*,H*,F* segmentation"""
    n=len(ws); best=None
    # A line far too wide for the narrow column, alone among ordinary lines, is a line the source
    # has broken in the wrong place (see build/fixes.json), not the start of a wider block: the
    # block would go on. It stays in the narrow column, set tight, and the page keeps its shape.
    lone=set()
    if C is C_SIDE:
        mxN=C['N'][1]
        for i,w in enumerate(ws):
            if w>mxN*1.1 and i+3<n and all(ws[j]<=mxN*1.1 for j in (i+1,i+2,i+3)) and (i==0 or ws[i-1]<=mxN*1.1): lone.add(i)
    def cost(c,w,i):
        typ,mx=C[c]
        # a line a little over the widest of its kind is a tight line, not the start of a wider block
        if w>mx: return 4.0 if (c=='N' and C is C_SIDE and w<=mx*1.1) else 8.0 if (c=='N' and i in lone) else 1e6
        return max(0,(0.75*typ-w)/typ)
    pre={c:[0] for c in C}
    for c in C:
        for i,w in enumerate(ws): pre[c].append(pre[c][-1]+cost(c,w,i))
    for b1 in range(n+1):
        for b2 in range(b1,n+1):
            t=pre['N'][b1]+pre['H'][b2]-pre['H'][b1]+pre['F'][n]-pre['F'][b2]
            # on a tie keep a line in the narrower class: a lone last line is not a full-width line
            if best is None or t<best[0]-1e-9 or (abs(t-best[0])<=1e-9 and b1==best[1] and b2>best[2]): best=(t,b1,b2)
    _,b1,b2=best
    return ['N']*b1+['H']*(b2-b1)+['F']*(n-b2), best[0]
def classify_side(lines):
    ws=[l['w'] for l in lines]; n=len(ws)
    if n==0: return [],0
    top=ws[:4]
    hastop = sum(1 for w in top if w>17.0)>=2 or (n<=4 and max(top)>17.0)
    if hastop:
        k=min(4,n); full=sum(1 for w in top if w>30)>=2
        # (in some masechtos of Kodashim the block above the Gemara is five rows deep)
        if not full and n>=8 and ws[4]>18.7 and all(w<=18.7 for w in ws[5:8]): k=5
        tc=['F' if full else 'H']*k
        body,c=seg(ws[k:],C_SIDE)
        return ['T'+x for x in tc]+body,0
    if ws[0]>17.0:
        # A perek ends in the first rows: its last comment is set wide, a short closing line and the
        # הדרן follow, and the next perek's first comment begins in the narrow column before the
        # Gemara has started. The wide lines and what closes them are the top block; the rest is not.
        text=lambda l: ''.join(t for s,t in l['runs']).strip()
        k=min(4,n); tc=[]
        for i in range(k):
            t=text(lines[i])
            top = ws[i]>17.0 or t.startswith('הדרן עלך') or (i>0 and tc[i-1]=='TH' and not text(lines[i-1]).endswith(':') and not text(lines[i-1]).startswith('הדרן עלך'))
            if tc and tc[-1]=='N': top=False
            tc.append('TH' if top else 'N')
        if 'N' in tc and all(w<=17.0 for w,c in zip(ws[:k],tc) if c=='N'):
            body,c=seg(ws[k:],C_SIDE)
            return tc+body,0
    body,c=seg(ws,C_SIDE)
    return body,4
def _meas(lines,cls,want,size):
    """natural widths (px) of the lines of a class, leaving out lines beside a drop word"""
    skip=set()
    for i,l in enumerate(lines):
        if l['runs'][0][0]=='big': skip.add(i); skip.add(i+1)
    return [l['w']*size for i,l in enumerate(lines) if cls[i] in want and i not in skip]
def _q(vals,f,default,minn=5):
    if len(vals)<minn: return default
    v=sorted(vals); return v[min(len(v)-1,int(len(v)*f))]
def _share(a,b,total,lo,hi):
    wa=total*a/(a+b); wa=max(lo,min(hi,wa)); return wa,total-wa
def side_x(c,right,wd):
    if c in('F','TF'): return 0,W
    w=wd['T'] if c=='TH' else wd[c]
    return (W-w,W) if right else (0,w)
def _alone(page,r):
    """A page with the Gemara alone (Tamid, whose commentaries are not in the source): its lines are
    kept as they stand in the print, one under another, in the Gemara's column or, where the print
    runs the text across the page, in a wider measure."""
    M=r['main']['lines']; gw=(1-2*A-2*G)*W; out=[]
    nat=[sum(STY['main'][s_][0].w(t)*STY['main'][s_][1] for s_,t in l['runs'])*S_MAIN for l in M]
    cls=['F' if n>1.22*gw else 'N' for n in nat]
    for i in range(1,len(cls)-1):          # a lone line of one kind among the other is a short or tight line
        if cls[i]!=cls[i-1] and cls[i]!=cls[i+1]: cls[i]=cls[i-1]
    if len(cls)>1 and cls[-1]!=cls[-2] and cls[-1]=='F' and nat[-1]<1.35*gw: cls[-1]=cls[-2]
    # the measure of each run of wide lines: what its longer lines need
    meas=[gw]*len(M); i=0
    while i<len(M):
        j=i
        while j<len(M) and cls[j]==cls[i]: j+=1
        if cls[i]=='F':
            v=sorted(nat[i:j]); m=min(W,v[min(len(v)-1,int(len(v)*.8))]*1.0)
            for k in range(i,j): meas[k]=max(gw,m)
        i=j
    y=Y0
    for l,n,w in zip(M,nat,meas):
        it=mk('g',(W-w)/2,y,w,l['runs'],n,'N')
        if any(s_=='had' for s_,t in l['runs']): it['a']='c'; it['j']=0
        out.append(it); y+=GP
    cws=[]
    if r['main']['cw'] and out:
        last=out[-1]; cws.append({'k':'g','x':last['x']+0.06*last['w'],'y':y,'t':r['main']['cw']})
    rep={'gap':0,'squeezed':0,'stretched':0,'ok':0}
    for it in out:
        it.pop('_c',None); q_=it.pop('_q')
        if not it['j']: rep['gap']+=1
        elif q_>1.03: rep['squeezed']+=1
        elif q_<0.88: rep['stretched']+=1
        else: rep['ok']+=1
    return {'page':page,'lines':out,'bigs':[],'cws':cws,'box':None,'h':round(y+2.4*P,1),'f':1.0,'cols':(0,round(gw/W,3),0),'rep':rep,'info':{},'g':''.join(cls),'warn':[]}
def layout(page):
    amud=page[-1]; r=load(page); warn=[]
    if not r['rashi']['lines'] and not r['tosafot']['lines'] and conf.M.get('alone'): return _alone(page,r)
    kk={'rashi':'r','tosafot':'t'}
    # A page with one commentary only, where the print runs it down both sides of the Gemara: first
    # the column on its own side, then the column where the other commentary would stand. Each
    # column opens with its own wide lines, and that is how the second one is found.
    for one,other in (('rashi','tosafot'),('tosafot','rashi')):
        L1=r[one]['lines']
        L2=r[other]['lines']
        if L1 and len(L2)<=3 and L1[0]['w']>17.0:
            m=next((i for i in range(5,len(L1)-1) if L1[i]['w']>17.0 and L1[i+1]['w']>17.0 and L1[i-1]['w']<=17.0),None)
            # (wide lines at the foot of a single column are not a second column: narrow lines must follow them)
            if m and sum(1 for l in L1[m+4:m+10] if l['w']<=17.0)>=3 and all(l['w']<=17.0 for l in L1[m+4:m+7]):
                # (a few lines of the other commentary, when there are any, stand at the foot of that column)
                if L2:
                    r[other]={'lines':[dict(l,k=kk[one]) for l in L1[m:]]+L2,'cw':r[other]['cw']}
                else:
                    r[other]={'lines':L1[m:],'cw':r[one]['cw']}; kk[other]=kk[one]
                r[one]={'lines':L1[:m],'cw':None}
    out=[]; bigs=[]; cws=[]
    R=r['rashi']['lines']; T=r['tosafot']['lines']; M=r['main']['lines']
    rcls,roff=classify_side(R); tcls,toff=classify_side(T)
    gcls,_=seg([l['w'] for l in M],C_MAIN)
    # column measures taken from the text itself: in print every full line of a column
    # was set to the same width, so the longer lines show what that width was
    gapN=G*W; gapH=(1-2*H)*W
    mr=_q(_meas(R,rcls,{'N'},S_SIDE),.92,A*W); mt=_q(_meas(T,tcls,{'N'},S_SIDE),.92,A*W)
    mg=_q([l['w']*S_MAIN for i,l in enumerate(M) if gcls[i]=='N'],.92,(1-2*A-2*G)*W)
    sc=(W-2*gapN)/(mr+mg+mt); f=1.0   # type size is the same on every page
    sS=S_SIDE*f; sM=S_MAIN*f
    wd={'rashi':{'N':mr*sc},'tosafot':{'N':mt*sc}}; wg=mg*sc
    def half(cl,minn):
        a_=_q(_meas(R,rcls,{cl},sS),.75 if minn<3 else .9,None,minn); b_=_q(_meas(T,tcls,{cl},sS),.75 if minn<3 else .9,None,minn)
        if a_ and b_: return _share(a_,b_,W-gapH,0.42*W,0.56*W)
        return (max(0.35*W,min(W,a_)) if a_ and minn>=3 else H*W, max(0.35*W,min(W,b_)) if b_ and minn>=3 else H*W)
    wd['rashi']['T'],wd['tosafot']['T']=half('TH',2)
    wd['rashi']['H'],wd['tosafot']['H']=half('H',3)
    for key in ('T','H'):
        # where only one side had enough lines to be measured, the two halves can come out wider
        # than the page: the side that was not measured gives way
        over=wd['rashi'][key]+wd['tosafot'][key]-(W-gapH); c_='TH' if key=='T' else 'H'
        nr=sum(1 for c in rcls if c==c_); nt=sum(1 for c in tcls if c==c_)
        rows=lambda cls,off: {off+i for i,c in enumerate(cls) if c==c_}
        if rows(rcls,roff) & rows(tcls,toff) and wd['rashi'][key]+wd['tosafot'][key]>W: wd['rashi' if nr<=nt else 'tosafot'][key]-=over
    rashi_right = amud=='a'
    info={}
    # A commentary's closing lines that run the full width of the page stand below the last row of
    # the other commentary (and its catchword), however many rows its own column had.
    ends={'rashi':roff+len(R)+(1 if (r['rashi']['cw'] and R) else 0),'tosafot':toff+len(T)+(1 if (r['tosafot']['cw'] and T) else 0)}
    down={}
    for kind,cls,off,ocls,other in (('rashi',rcls,roff,tcls,'tosafot'),('tosafot',tcls,toff,rcls,'rashi')):
        ff=next((i for i,c in enumerate(cls) if c=='F'),None)
        down[kind]=max(0,ends[other]-(off+ff)) if ff is not None and 'F' not in ocls and ocls else 0
    for kind,L,cls,off,right in(('rashi',R,rcls,roff,rashi_right),('tosafot',T,tcls,toff,not rashi_right)):
        info[kind]={'cls':cls,'off':off,'n':len(L),'end':off+len(L),'endc':off+len(L)+(1 if (r[kind]['cw'] and L) else 0)}
        i=0
        while i<len(L):
            l=L[i]; x0,x1=side_x(cls[i],right,wd[kind]); y=Y0+(off+i+(down[kind] if cls[i]=='F' else 0))*P
            runs=[(('bigi' if (s_=='big' and n_>0) else s_),t_) for n_,(s_,t_) in enumerate(l['runs'])]
            if runs[0][0]=='big':
                word=runs[0][1].strip(); bw=VB.w(word)*BIGF*sS; gap=0.28*sS
                rest=runs[1:]
                restw=sum(( VB.w(t)*1.45 if s=='bigi' else STY['side'][s][0].w(t)*STY['side'][s][1]) for s,t in rest)*sS
                nxt=L[i+1] if i+1<len(L) else None
                drop = nxt is not None and cls[i+1]==cls[i] and nxt['runs'][0][0]!='big' and nxt['w']*sS <= (x1-x0)-bw*0.80
                if drop and rest:
                    bx = x1-bw if True else x0
                    bigs.append({'x':x1-bw,'y':y,'w':bw,'h':2*P,'t':word,'k':l.get('k',kk[kind])})
                    tw=(x1-x0)-bw-gap
                    out.append(mk(l.get('k',kk[kind]),x0,y,tw,rest,restw,cls[i]))
                    nl=L[i+1]; out.append(mk(nl.get('k',kk[kind]),x0,y+P,tw,nl['runs'],nl['w']*sS,cls[i+1]))
                    i+=2; continue
                else:
                    runs=[('bigi',runs[0][1])]+rest
            nat=sum(( VB.w(t)*1.45 if s=='bigi' else STY['side'][s][0].w(t)*STY['side'][s][1]) for s,t in runs)*sS
            out.append(mk(l.get('k',kk[kind]),x0,y,x1-x0,runs,nat,cls[i]))
            i+=1
        if r[kind]['cw'] and L:
            x0,x1=side_x(cls[-1],right,wd[kind])
            cws.append({'k':kk[kind],'x':x0+0.08*(x1-x0),'y':Y0+(off+len(L)+(down[kind] if cls[-1]=='F' else 0))*P,'t':r[kind]['cw']})
    # gemara
    L=M
    if (info['rashi']['n']==0) != (info['tosafot']['n']==0):
        return _single(page,r,out,bigs,cws,info,wd,gapN,sM,rashi_right,warn,f)
    ri,ti=info['rashi'],info['tosafot']
    start = max([4]+[sum(1 for c in i_['cls'] if c.startswith('T')) for i_ in (ri,ti)]) if (ri['n'] or ti['n']) else 0
    y=Y0+(start+0.55)*P if start else Y0
    def first_row(i_,want):
        for j,c in enumerate(i_['cls']):
            if c in want: return i_['off']+j
        return None
    lim=[]
    for i_ in (ri,ti):
        fr=first_row(i_,('H','F'))
        if fr is not None: lim.append(fr)
    limit_row=min(lim) if lim else None
    wright=wd['rashi' if rashi_right else 'tosafot']['N']; wleft=wd['tosafot' if rashi_right else 'rashi']['N']
    gl=[]; box=None
    if L and len(L[0]['runs'])==1 and L[0]['runs'][0][0]=='cap':
        # the opening word of the masechta stands alone in a decorated box above the Gemara
        xl,xr=wleft+gapN,W-wright-gapN; bw=(xr-xl)*0.82
        box={'x':round(xl+(xr-xl-bw)/2,1),'y':round(y,1),'w':round(bw,1),'h':round(7.6*P,1),'t':L[0]['runs'][0][1].strip()}
        y+=8.4*P; L=L[1:]; gcls=gcls[1:]
    for j,l in enumerate(L):
        c=gcls[j]
        xl,xr=wleft+gapN,W-wright-gapN
        if c=='H':
            vac = 'rashi' if ri['end']<=ti['end'] else 'tosafot'
            endrow=info[vac]['endc']   # the commentary's catchword keeps its own row, as in the print
            need=Y0+endrow*P+0.15*P
            if y<need: y=need
            if (vac=='rashi')==rashi_right: xr=W
            else: xl=0
        elif c=='F':
            endrow=max(ri['endc'] if not first_row(ri,('H','F')) else 0, ti['endc'] if not first_row(ti,('H','F')) else 0)
            need=Y0+endrow*P+0.15*P
            if y<need: y=need
            xl,xr=0,W
        runs=l['runs']
        nat=sum(STY['main'][s][0].w(t)*STY['main'][s][1] for s,t in runs)*sM
        it=mk('g',xl,y,xr-xl,runs,nat,c)
        if any(s=='had' for s,t in runs): it['a']='c'; it['j']=0
        gl.append(it); y+=GP
    gend=y
    if limit_row is not None and gl:
        lim_y=Y0+limit_row*P-0.1*P
        if r['main']['cw']: lim_y-=0.8*P   # leave a row for the Gemara's catchword
        if gend>lim_y:
            y0g=gl[0]['y']; ff=(lim_y-y0g)/(gend-y0g)
            if ff<0.9: warn.append(f'gemara compress {ff:.2f}')
            for it in gl: it['y']=y0g+(it['y']-y0g)*ff
            gend=lim_y
    out+=gl
    if r['main']['cw'] and gl:
        last=gl[-1]; cws.append({'k':'g','x':last['x']+0.06*last['w'],'y':gend,'t':r['main']['cw']})
    height=max([it['y'] for it in out]+[0])+2.4*P
    def hit(cw):
        for it in out:
            if abs(it['y']-cw['y'])<0.6*P and it['x']-5<cw['x']<it['x']+it['w']+5 and it['k']!=cw['k']: return True
            if it['k']==cw['k'] and abs(it['y']-cw['y'])<0.5*P and it['x']-5<cw['x']<it['x']+it['w']+5: return True
        return False
    cws=[c for c in cws if not hit(c)]
    for c in cws: height=max(height,c['y']+2*P)
    rects=[(it['x'],it['y'],it['x']+it['w'],it['y']+(GP if it['k']=='g' else P)*0.8,it['k']) for it in out]
    ov=0
    for a_ in range(len(rects)):
        for b_ in range(a_+1,len(rects)):
            x0,y0,x1,y1,k1=rects[a_]; u0,v0,u1,v1,k2=rects[b_]
            if k1!=k2 and x0<u1-2 and u0<x1-2 and y0<v1-2 and v0<y1-2: ov+=1
    if ov: warn.append(f'overlaps {ov}')
    if ov>=4 or any(w_.startswith('gemara compress') and float(w_.split()[-1])<0.8 for w_ in warn):
        was=', '.join(warn); height=repack(out,bigs,cws); del warn[:]
        for c in cws: height=max(height,c['y']+2*P)
        warn.append(f'set plainly ({was}); overlaps now {_overlaps(out)}')
    # A half-width line that is too long for its half, standing where the other commentary is still
    # in its narrow column (or has ended) and the Gemara is over: it takes the room that is free.
    for it in out:
        if it['k']=='g' or it.get('_c')!='H' or it['_q']<=1.04: continue
        row=[o for o in out if o is not it and abs(o['y']-it['y'])<0.5*P and o['k']!='g']
        if any(o['k']=='g' and o['y']-GP*0.8<it['y']<o['y']+GP*0.8 for o in out): continue
        if any(o.get('_c')!='N' for o in row): continue
        free=W-gapN-max([o['w'] for o in row]+[0])
        nat=it['_q']*it['w']; w=min(free,nat)
        if w>it['w']:
            if it['x']>1: it['x']=round(W-w,1)
            it['w']=round(w,1); it['_q']=nat/w
    # fill report
    rep={'gap':0,'squeezed':0,'stretched':0,'ok':0}
    for it in out:
        it.pop('_c',None)
        it.pop('_c',None); q_=it.pop('_q')
        if not it['j']: rep['gap']+=1
        elif q_>1.03: rep['squeezed']+=1
        elif q_<0.88: rep['stretched']+=1
        else: rep['ok']+=1
    return {'page':page,'lines':out,'bigs':bigs,'cws':cws,'box':box,'h':round(height,1),'f':round(f,4),'cols':(round(wd['rashi']['N']/W,3),round(wg/W,3),round(wd['tosafot']['N']/W,3)),'rep':rep,
            'info':{k:(''.join(c[-1] if not c.startswith('T') else c[1].lower() for c in v['cls']),v['off']) for k,v in info.items()},'g':''.join(gcls),'warn':warn}

def _single(page,r,out,bigs,cws,info,wd,gapN,sM,rashi_right,warn,f):
    """Only one commentary on the page: the Gemara takes the rest of the width beside it."""
    kind='rashi' if info['rashi']['n'] else 'tosafot'
    ci=info[kind]; right=(kind=='rashi')==rashi_right
    # width actually used by the commentary below its top block
    body=[it for it in out if it['k']==kind[0] and it['y']>=Y0+4*P-1 and it['w']<0.9*W]
    cw=max([it['w'] for it in body],default=A*W)
    M=r['main']['lines']; gcls,_=seg([l['w'] for l in M],C_MAIN)
    lacks=conf.M.get('lacks')   # a masechta whose second commentary is not in the source: its place is left empty
    start=4 if ci['cls'] and (ci['cls'][0]=='TF' or (lacks and ci['cls'][0]=='TH')) else 0
    wN=_q([l['w']*sM for j,l in enumerate(M) if gcls[j]=='N'],.92,(1-2*A-2*G)*W)
    wH=min(W,_q([l['w']*sM for j,l in enumerate(M) if gcls[j]=='H'],.92,(1-A-G)*W,1))
    y=Y0+(start+0.55)*P if start else Y0
    full_from=None
    for j,c in enumerate(ci['cls']):
        if c=='F' and full_from is None: full_from=ci['off']+j
    gl=[]
    for j,l in enumerate(M):
        c=gcls[j]
        if c=='F':
            need=Y0+ci['end']*P+0.15*P
            y=max(y,need); xl,xr=0,W
        else:
            xl,xr=(0,W-cw-gapN) if right else (cw+gapN,W)
            if lacks:
                # the Gemara keeps its own measure beside the commentary; a wider line reaches over the
                # commentary's column once that has ended, as in the print
                ww=wN if c=='N' else wH
                foot=Y0+ci['endc']*P+0.1*P
                if c!='N' and 0<foot-y<1.6*P: y=foot      # (wait for the commentary's catchword row)
                over = c!='N' and y>=Y0+ci['endc']*P-0.2*P
                if right: xr=W if over else W-cw-gapN; xl=max(0,xr-ww)
                else: xl=0 if over else cw+gapN; xr=min(W,xl+ww)
            if full_from is not None and y>Y0+full_from*P-0.2*P:
                xl,xr=0,W
        runs=l['runs']
        nat=sum(STY['main'][s_][0].w(t)*STY['main'][s_][1] for s_,t in runs)*sM
        it=mk('g',xl,y,xr-xl,runs,nat,c)
        if any(s_=='had' for s_,t in runs): it['a']='c'; it['j']=0
        gl.append(it); y+=GP
    # if the commentary's full-width lines start while the Gemara is still beside it, move them below
    gend=y
    if full_from is not None:
        fy=Y0+full_from*P
        if gend>fy:
            shift=gend-fy+0.3*P
            for it in out:
                if it['k']==kind[0] and it['y']>=fy-1: it['y']+=shift
            for c_ in cws:
                if c_['k']==kind[0] and c_['y']>=fy-1: c_['y']+=shift
    out=out+gl
    if r['main']['cw'] and gl:
        last=gl[-1]; cws.append({'k':'g','x':last['x']+0.06*last['w'],'y':gend,'t':r['main']['cw']})
    height=max([it['y'] for it in out]+[0])+2.4*P
    for c_ in cws: height=max(height,c_['y']+2*P)
    ov=_overlaps(out)
    if ov>=4 or any(w_.startswith('gemara compress') and float(w_.split()[-1])<0.8 for w_ in warn):
        was=', '.join(warn+[f'overlaps {ov}']); height=repack(out,bigs,cws); del warn[:]
        for c in cws: height=max(height,c['y']+2*P)
        warn.append(f'set plainly ({was})')
    rep={'gap':0,'squeezed':0,'stretched':0,'ok':0}
    for it in out:
        it.pop('_c',None); q_=it.pop('_q')
        if not it['j']: rep['gap']+=1
        elif q_>1.03: rep['squeezed']+=1
        elif q_<0.88: rep['stretched']+=1
        else: rep['ok']+=1
    rects=[(it['x'],it['y'],it['x']+it['w'],it['y']+(GP if it['k']=='g' else P)*0.8,it['k']) for it in out]
    ov=sum(1 for a_ in range(len(rects)) for b_ in range(a_+1,len(rects))
           if rects[a_][4]!=rects[b_][4] and rects[a_][0]<rects[b_][2]-2 and rects[b_][0]<rects[a_][2]-2 and rects[a_][1]<rects[b_][3]-2 and rects[b_][1]<rects[a_][3]-2)
    if ov: warn.append(f'overlaps {ov}')
    return {'page':page,'lines':out,'bigs':bigs,'cws':cws,'h':round(height,1),'f':round(f,4),'cols':(0,0,0),'rep':rep,
            'info':{k:(''.join(c[-1] if not c.startswith('T') else c[1].lower() for c in v['cls']),v['off']) for k,v in info.items()},'g':''.join(gcls),'warn':warn}

def _overlaps(out):
    rects=[(it['x'],it['y'],it['x']+it['w'],it['y']+(GP if it['k']=='g' else P)*0.8,it['k']) for it in out]
    return sum(1 for a_ in range(len(rects)) for b_ in range(a_+1,len(rects))
               if rects[a_][4]!=rects[b_][4] and rects[a_][0]<rects[b_][2]-2 and rects[b_][0]<rects[a_][2]-2 and rects[a_][1]<rects[b_][3]-2 and rects[b_][1]<rects[a_][3]-2)
def repack(out,bigs,cws):
    """A page the layout above could not set as the print has it (lines landing on each other, or
    the Gemara pressed into less room than it needs) is set again in a plain way: every line keeps
    its words, its width and its side, and the three texts are let down the page in turn so that
    nothing touches - the narrow columns first, then the Gemara's wide lines, then the wide lines
    of the commentaries. The page reads correctly line for line but is not the print's shape."""
    st={k:[it for it in out if it['k']==k] for k in 'rtg'}
    pitch={'r':P,'t':P,'g':GP}
    def prio(it):
        c=it.get('_c','N')
        if c.startswith('T'): return 0
        if c=='N': return 1
        return 2 if it['k']=='g' else 3
    big={}
    for b in bigs:
        for it in st.get(b['k'],[]):
            if abs(it['y']-b['y'])<1: big[id(it)]=b; break
    placed=[]      # (x0,x1,y0,y1,k)
    pos={k:0 for k in st}; cur={k:(st[k][0]['y'] if st[k] else 0) for k in st}; last={k:None for k in st}
    def cand(k):
        it=st[k][pos[k]]; x0,x1=it['x'],it['x']+it['w']; b=big.get(id(it)); h=pitch[k]
        if b: x0,x1=min(x0,b['x']),max(x1,b['x']+b['w'])
        y=cur[k]
        for (u0,u1,v0,v1,kk) in placed:
            if kk!=k and u0<x1-2 and x0<u1-2 and v1>y+0.5: y=max(y,v1)
        return y
    while any(pos[k]<len(st[k]) for k in st):
        live=[k for k in st if pos[k]<len(st[k])]
        pm=min(prio(st[k][pos[k]]) for k in live)
        k=min((k for k in live if prio(st[k][pos[k]])==pm),key=cand)
        it=st[k][pos[k]]; y=cand(k); oy=it['y']; b=big.get(id(it))
        it['y']=round(y,1); placed.append((it['x'],it['x']+it['w'],y,y+pitch[k],k))
        if b: b['y']=round(y,2); placed.append((b['x'],b['x']+b['w'],y,y+b['h'],k))
        pos[k]+=1
        if pos[k]<len(st[k]):
            d=st[k][pos[k]]['y']-oy
            cur[k]=y+(d if pitch[k]<=d<=3*pitch[k] else pitch[k])
        last[k]=y
    for c in cws:
        if last.get(c['k']) is not None: c['y']=last[c['k']]+pitch[c['k']]*(1.0 if c['k']!='g' else 1.0)
    return max([it['y'] for it in out]+[0])+2.4*P
def mk(k,x,y,w,runs,nat,cls):
    text=''.join(t for s,t in runs).rstrip()
    ratio=nat/w
    if text.lstrip().startswith('הדרן עלך'):
        return {'k':k,'x':round(x,1),'y':round(y,1),'w':round(w,1),'j':0,'a':'c','r':[[s,t] for s,t in runs],'_q':ratio,'_c':cls}
    if 'שייך לע"' in text and len(text.split())<=4:   # the printers' small note that a comment belongs to the other side
        return {'k':k,'x':round(x,1),'y':round(y,1),'w':round(w,1),'j':0,'a':'c','r':[['sm',t] for s,t in runs],'_q':ratio,'_c':cls}
    # a short line stays short only where a passage really ends; every other line fills its column
    j=1 if (ratio>=0.80 or (not text.endswith(':') and ratio>=0.60)) else 0
    return {'k':k,'x':round(x,1),'y':round(y,1),'w':round(w,1),'j':j,'r':[[s,t] for s,t in runs],'_q':ratio,'_c':cls}
if __name__=='__main__':
    conf.use(sys.argv[1])                     # usage: layout.py <masechta> [pages]
    print('sizes',setsizes(conf.pages()))
    import collections
    tot=collections.Counter()
    for p in sys.argv[2:] or conf.pages():
        L=layout(p); tot.update(L['rep']); print(p,'f',L['f'],'cols',L['cols'],L['rep'],L['warn'])
    print('TOTAL',dict(tot))
