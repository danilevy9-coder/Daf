import json,re,html
from fontTools.ttLib import TTFont
import os,conf
FD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','public','fonts','')
class Font:
    def __init__(s,f):
        t=TTFont(FD+f); s.cmap=t.getBestCmap(); s.hmtx=t['hmtx'].metrics; s.upm=t['head'].unitsPerEm
        s.missing=set()
    def w(s,txt):
        tot=0
        for ch in txt:
            g=s.cmap.get(ord(ch))
            if g is None: s.missing.add(ch); g=s.cmap.get(ord('x')) or s.cmap.get(0x5d0)
            tot+=s.hmtx[g][0]
        return tot/s.upm
RASHI=Font('Mekorot-Rashi.ttf'); VILNA=Font('Mekorot-Vilna.ttf'); VB=Font('Mekorot-Vilna-Bold.ttf')
# style -> (font, size factor)
STY={'side':{'n':(RASHI,1),'rb':(RASHI,1),'sq':(VB,1.36),'big':(VB,1.45),'sm':(RASHI,.72)},
     'main':{'n':(VILNA,1),'gm':(VB,1.3),'cap':(VB,1.55),'sm':(VILNA,.72),'had':(VB,1.25)}}
FIXES=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fixes.json'),encoding='utf8'))
TOK=re.compile(r'(<[^>]+>|\r?\n)')
MARK=re.compile(r'((?<![^\s])[א-ת]\](?![^\s]))')
def parse(h,kind):
    """returns list of lines; line = list of (style,text)"""
    h=re.sub(r'(?<![<\w/])span class="',r'<span class="',h)
    lines=[[]]; stack=[]; prev_big=False
    for tok in TOK.split(h):
        if not tok: continue
        if tok in('\n','\r\n'): lines.append([]); continue
        if tok.startswith('<'):
            m=re.match(r'<(/?)(\w+)(?:[^>]*class="([^"]*)")?',tok)
            close,tag,c=m.group(1),m.group(2),m.group(3)
            if close:
                if stack: stack.pop()
            else: stack.append(c or 'div')
            continue
        c=next((x for x in reversed(stack) if x!='div'),None)
        txt=html.unescape(tok)
        if kind=='main':
            st={'shastitle4':'gm','gdropcap':'cap','ghadran':'had'}.get(c,'n')
        else:
            if c=='shastitle7': st='big'
            elif c=='five': st='rb'
            elif c=='mareimakom': st='sm'
            else: st='n'
        if txt.strip(): prev_big=(st=='big')
        # parenthesised refs -> small (tosafot has them unmarked)
        if st=='n' and kind!='main':
            for part in re.split(r'(\([^)]{1,40}\))',txt):
                if part: lines[-1].append(('sm' if part.startswith('(') else 'n',part))
        else: lines[-1].append((st,txt))
    out=[]
    for ln in lines:
        # trim
        t=''.join(x[1] for x in ln)
        if not t.strip(): continue
        lead=t.startswith(' ')
        ln=[(s,re.sub(r'\s+',' ',x)) for s,x in ln if x]
        # the small bracketed letters that point to the marginal glosses
        ln=[(('sm' if MARK.fullmatch(part) else s),part) for s,x in ln for part in (MARK.split(x) if s=='n' else [x]) if part]
        ln[0]=(ln[0][0],ln[0][1].lstrip()); ln[-1]=(ln[-1][0],ln[-1][1].rstrip())
        ln=[r for r in ln if r[1]]
        if kind=='main' and t.strip().startswith('הדרן עלך'): ln=[('had',x) for s,x in ln]   # the source marks only some of them
        out.append({'runs':ln,'lead':lead})
    # catchword: last line with leading space and <=2 words
    cw=None
    if out and out[-1]['lead'] and len(''.join(r[1] for r in out[-1]['runs']).split())<=2:
        cw=''.join(r[1] for r in out.pop()['runs'])
    return out,cw
def width(line,kind):
    S=STY['main' if kind=='main' else 'side']
    return sum(S[s][0].w(t)*S[s][1] for s,t in line['runs'])
_TAG=re.compile(r'<span class="([^"]*)">|</span>')
def mend(h):
    """A heading tag left open in the source (the next heading opens before it is closed) would set
    everything after it as a heading. If the heading's closing full stop is there, close it after
    that; otherwise the tag is a slip and is dropped."""
    for _ in range(40):
        st=[]; bad=None
        for m in _TAG.finditer(h):
            if m.group(0)=='</span>':
                if st: st.pop()
            else:
                if st and st[-1][1]=='five' and m.group(1)=='five': bad=(st[-1][0],m.start()); break
                st.append((m,m.group(1)))
        if not bad: return h
        o,nxt=bad; body=h[o.end():nxt]
        k=re.match(r'[^<]*?\.[ \t]*(\r?\n)?',body)
        if k and len(k.group(0).split())<=9: cut=o.end()+k.end(); h=h[:cut]+'</span>'+h[cut:]
        else: h=h[:o.start()]+h[o.end():]
    return h
def load(p):
    d=json.load(open(conf.raw(p))); r={}
    for k,kind in (('mainText','main'),('rashi','rashi'),('tosafot','tosafot')):
        h=d.get(k,{}).get('hebrew','') if isinstance(d.get(k),dict) else ''
        for a,b in FIXES.get(conf.M['slug'],{}).get(p,{}).get(kind,[]):
            if b not in h: h=h.replace(a,b,1)
        h=mend(h)
        L,cw=parse(h,kind)
        for l in L: l['w']=width(l,kind)
        r[kind]={'lines':L,'cw':cw}
    return r
