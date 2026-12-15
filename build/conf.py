"""The masechtos on the site, and where the files of the one being built are kept.

Call use('gittin') before anything else; every other module reads conf.M."""
import os
ROOT=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
# perek: (daf, amud, name, number) - the amud on which the perek before it ends, so the
# running head changes on the page after, as in the print.
SHAS=[
 {'slug':'ketubot','he':'כתובות','en':'Ketubot','first':'2a','last':'112b','perek':[
   (2,'a','בתולה נשאת','ראשון'),(15,'b','האשה שנתארמלה','שני'),(28,'b','אלו נערות','שלישי'),(41,'b','נערה שנתפתתה','רביעי'),(54,'b','אף על פי','חמישי'),
   (65,'b','מציאת האשה','ששי'),(70,'a','המדיר','שביעי'),(77,'b','האשה שנפלו','שמיני'),(82,'b','הכותב','תשיעי'),(90,'a','מי שהיה נשוי','עשירי'),
   (95,'b','אלמנה ניזונת','אחד עשר'),(101,'b','הנושא','שנים עשר'),(104,'b','שני דייני','שלשה עשר')]},
 {'slug':'gittin','he':'גיטין','en':'Gittin','first':'2a','last':'90b','perek':[
   (2,'a','המביא גט','ראשון'),(15,'a','המביא תניין','שני'),(24,'a','כל הגט','שלישי'),(32,'a','השולח','רביעי'),(48,'b','הניזקין','חמישי'),
   (62,'a','האומר','ששי'),(67,'b','מי שאחזו','שביעי'),(77,'a','הזורק','שמיני'),(82,'a','המגרש','תשיעי')]},
 {'slug':'kiddushin','he':'קידושין','en':'Kiddushin','first':'2a','last':'82b','perek':[
   (2,'a','האשה נקנית','ראשון'),(41,'a','האיש מקדש','שני'),(58,'b','האומר','שלישי'),(69,'a','עשרה יוחסין','רביעי')]},
]
M=None
def use(slug):
    global M
    M=next(m for m in SHAS if m['slug']==slug)
    return M
def by_en(en): return next((m for m in SHAS if m['en']==en),None)
def key(p): return (int(p[:-1]),p[-1])
def pages(m=None):
    m=m or M; a,b=key(m['first']),key(m['last'])
    return [f"{d}{s}" for d in range(a[0],b[0]+1) for s in 'ab' if a<=(d,s)<=b]
def perek(p,m=None):
    m=m or M; cur=m['perek'][0]
    for x in m['perek']:
        if key(p)>(x[0],x[1]): cur=x
    return cur
def raw(p): return os.path.join(ROOT,'raw',M['slug'],p+'.json')
def colors(p): return os.path.join(ROOT,'colors',M['slug'],p+'.txt')
def sef(p,m=None): return os.path.join(ROOT,'sefaria',(m or M)['slug'],p+'.json.gz')
def data(out,*more): return os.path.join(out,'data',M['slug'],*more)
def built(m): return os.path.isdir(os.path.join(ROOT,'raw',m['slug']))
